//! Multi-head attention (paper section 3.2.2).
//!
//! `MultiHead(Q, K, V) = Concat(head_1, ..., head_h) W^O`
//! `head_i = Attention(Q W_i^Q, K W_i^K, V W_i^V)`

use crate::attention::scaled_dot_product_attention;
use crate::error::{Result, invalid, shape};
use crate::mask::Mask;
use crate::matrix::Matrix;
use crate::rng::SplitMix64;

/// The learned weights of one multi-head attention sub-layer.
///
/// The paper writes `h` separate matrices `W_i^Q` of size `d_model x d_k`. Putting
/// them side by side gives one `d_model x (h * d_k)` matrix, which is how every real
/// implementation stores them: one big matmul instead of `h` small ones. Column block
/// `i` of `w_q` *is* the paper's `W_i^Q`.
#[derive(Clone, Debug, PartialEq)]
pub struct MultiHeadAttention {
    heads: usize,
    w_q: Matrix,
    w_k: Matrix,
    w_v: Matrix,
    w_o: Matrix,
}

/// The result of a multi-head attention call.
#[derive(Clone, Debug, PartialEq)]
pub struct MultiHeadOutput {
    /// `n_q x d_model`.
    pub output: Matrix,
    /// One `n_q x n_k` attention-weight grid per head (what the paper's appendix plots).
    pub head_weights: Vec<Matrix>,
}

impl MultiHeadAttention {
    /// Wraps the four projection matrices after checking that they fit together.
    ///
    /// Expected shapes: `w_q`, `w_k`: d_model x (h * d_k); `w_v`: d_model x (h * d_v);
    /// `w_o`: (h * d_v) x d_model.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] or [`crate::Error::InvalidArgument`] when they do not.
    pub fn new(heads: usize, w_q: Matrix, w_k: Matrix, w_v: Matrix, w_o: Matrix) -> Result<Self> {
        if heads == 0 {
            return Err(invalid("heads", "need at least one head"));
        }
        let d_model = w_q.rows();
        if w_k.rows() != d_model || w_v.rows() != d_model || w_o.cols() != d_model {
            return Err(shape(
                "MultiHeadAttention::new",
                "all projections must start or end at d_model",
            ));
        }
        if w_q.shape() != w_k.shape() {
            return Err(shape(
                "MultiHeadAttention::new",
                format!("W_Q {:?} vs W_K {:?}", w_q.shape(), w_k.shape()),
            ));
        }
        if w_q.cols() % heads != 0 || w_v.cols() % heads != 0 {
            return Err(invalid(
                "heads",
                format!(
                    "{} and {} columns do not split into {heads} heads",
                    w_q.cols(),
                    w_v.cols()
                ),
            ));
        }
        if w_o.rows() != w_v.cols() {
            return Err(shape(
                "MultiHeadAttention::new",
                format!("W_O has {} rows but heads give {}", w_o.rows(), w_v.cols()),
            ));
        }
        Ok(Self {
            heads,
            w_q,
            w_k,
            w_v,
            w_o,
        })
    }

    /// Random (Xavier) weights with the paper's choice `d_k = d_v = d_model / h`.
    ///
    /// # Errors
    /// [`crate::Error::InvalidArgument`] when `d_model` is not divisible by `heads`.
    pub fn random(d_model: usize, heads: usize, rng: &mut SplitMix64) -> Result<Self> {
        if heads == 0 || d_model % heads != 0 {
            return Err(invalid(
                "heads",
                format!("d_model = {d_model} must split evenly into {heads} heads"),
            ));
        }
        let w_q = rng.xavier(d_model, d_model);
        let w_k = rng.xavier(d_model, d_model);
        let w_v = rng.xavier(d_model, d_model);
        let w_o = rng.xavier(d_model, d_model);
        Self::new(heads, w_q, w_k, w_v, w_o)
    }

    /// Number of heads `h`.
    pub fn heads(&self) -> usize {
        self.heads
    }

    /// `d_k`, the per-head query/key width.
    pub fn d_k(&self) -> usize {
        self.w_q.cols() / self.heads
    }

    /// `d_v`, the per-head value width.
    pub fn d_v(&self) -> usize {
        self.w_v.cols() / self.heads
    }

    /// The four weight matrices `(W_Q, W_K, W_V, W_O)`, for export and inspection.
    pub fn weights(&self) -> (&Matrix, &Matrix, &Matrix, &Matrix) {
        (&self.w_q, &self.w_k, &self.w_v, &self.w_o)
    }

    // ANCHOR: multi_head_forward
    /// Runs multi-head attention.
    ///
    /// * self-attention: `forward(x, x, mask)`
    /// * encoder-decoder (cross) attention: `forward(decoder_x, encoder_output, None)`
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when the inputs are not `* x d_model`.
    pub fn forward(
        &self,
        x_q: &Matrix,
        x_kv: &Matrix,
        mask: Option<&Mask>,
    ) -> Result<MultiHeadOutput> {
        // Project once with the big matrices: Q = X W_Q, K = X W_K, V = X W_V.
        let q = x_q.matmul(&self.w_q)?;
        let k = x_kv.matmul(&self.w_k)?;
        let v = x_kv.matmul(&self.w_v)?;
        let (d_k, d_v) = (self.d_k(), self.d_v());

        let mut head_outputs = Vec::with_capacity(self.heads);
        let mut head_weights = Vec::with_capacity(self.heads);
        for i in 0..self.heads {
            // Column block i is head i's slice: exactly Q W_i^Q, K W_i^K, V W_i^V.
            let q_i = q.select_cols(i * d_k, (i + 1) * d_k)?;
            let k_i = k.select_cols(i * d_k, (i + 1) * d_k)?;
            let v_i = v.select_cols(i * d_v, (i + 1) * d_v)?;
            let head = scaled_dot_product_attention(&q_i, &k_i, &v_i, mask)?;
            head_outputs.push(head.output);
            head_weights.push(head.weights);
        }
        // Concat(head_1, ..., head_h) W_O
        let output = Matrix::hconcat(&head_outputs)?.matmul(&self.w_o)?;
        Ok(MultiHeadOutput {
            output,
            head_weights,
        })
    }
    // ANCHOR_END: multi_head_forward
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_head_with_identity_weights_is_plain_attention() {
        let x = Matrix::from_rows(&[[0.5, -1.0], [1.5, 0.0], [0.0, 1.0]]);
        let id = Matrix::identity(2);
        let mha = MultiHeadAttention::new(1, id.clone(), id.clone(), id.clone(), id).unwrap();
        let multi = mha.forward(&x, &x, None).unwrap();
        let single = scaled_dot_product_attention(&x, &x, &x, None).unwrap();
        assert!(multi.output.max_abs_diff(&single.output).unwrap() < 1e-12);
    }

    #[test]
    fn big_matrix_split_equals_separate_per_head_matrices() {
        let mut rng = SplitMix64::new(3);
        let mha = MultiHeadAttention::random(4, 2, &mut rng).unwrap();
        let x = rng.matrix(3, 4, 1.0);
        let fast = mha.forward(&x, &x, None).unwrap();

        // Paper-style: separate W_i^Q, W_i^K, W_i^V per head, then concat and W^O.
        let (wq, wk, wv, wo) = mha.weights();
        let mut heads = Vec::new();
        for i in 0..2 {
            let qi = x
                .matmul(&wq.select_cols(2 * i, 2 * i + 2).unwrap())
                .unwrap();
            let ki = x
                .matmul(&wk.select_cols(2 * i, 2 * i + 2).unwrap())
                .unwrap();
            let vi = x
                .matmul(&wv.select_cols(2 * i, 2 * i + 2).unwrap())
                .unwrap();
            heads.push(
                scaled_dot_product_attention(&qi, &ki, &vi, None)
                    .unwrap()
                    .output,
            );
        }
        let slow = Matrix::hconcat(&heads).unwrap().matmul(wo).unwrap();
        assert!(fast.output.max_abs_diff(&slow).unwrap() < 1e-12);
    }

    #[test]
    fn cross_attention_output_has_one_row_per_query() {
        let mut rng = SplitMix64::new(5);
        let mha = MultiHeadAttention::random(4, 2, &mut rng).unwrap();
        let decoder_x = rng.matrix(2, 4, 1.0);
        let encoder_out = rng.matrix(5, 4, 1.0);
        let out = mha.forward(&decoder_x, &encoder_out, None).unwrap();
        assert_eq!(out.output.shape(), (2, 4));
        assert_eq!(out.head_weights[0].shape(), (2, 5));
    }

    #[test]
    fn rejects_heads_that_do_not_divide_d_model() {
        let mut rng = SplitMix64::new(1);
        assert!(MultiHeadAttention::random(6, 4, &mut rng).is_err());
    }
}
