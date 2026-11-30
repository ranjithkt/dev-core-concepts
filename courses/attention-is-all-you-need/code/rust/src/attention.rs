//! Scaled dot-product attention (paper section 3.2.1, equation 1) and, for comparison,
//! the additive attention of Bahdanau et al. (2014) that came before it.

use crate::error::{Result, shape};
use crate::mask::Mask;
use crate::matrix::Matrix;
use crate::softmax::softmax_rows;

/// Everything attention computes, kept so the course can show each stage.
#[derive(Clone, Debug, PartialEq)]
pub struct Attention {
    /// `Q Kᵀ / sqrt(d_k)` after masking: how well each query matches each key.
    pub scores: Matrix,
    /// Softmax of each score row: how much each query takes from each value.
    pub weights: Matrix,
    /// `weights @ V`: each output row is a weighted average of the value rows.
    pub output: Matrix,
}

// ANCHOR: scaled_dot_product_attention
/// `Attention(Q, K, V) = softmax(Q Kᵀ / sqrt(d_k)) V`  (paper, equation 1)
///
/// Shapes (one row per token):
/// * `q`: n_q x d_k   (what each position is looking for)
/// * `k`: n_k x d_k   (what each position offers, used for matching)
/// * `v`: n_k x d_v   (what each position hands over when matched)
/// * result: n_q x d_v
pub fn scaled_dot_product_attention(
    q: &Matrix,
    k: &Matrix,
    v: &Matrix,
    mask: Option<&Mask>,
) -> Result<Attention> {
    let d_k = q.cols();
    if k.cols() != d_k {
        return Err(shape(
            "attention",
            format!("queries have d_k = {d_k} but keys have {}", k.cols()),
        ));
    }
    if k.rows() != v.rows() {
        return Err(shape(
            "attention",
            format!("{} keys but {} values", k.rows(), v.rows()),
        ));
    }
    // 1. Compatibility: one dot product per (query, key) pair, done as one matmul.
    let raw = q.matmul(&k.transpose())?;
    // 2. Scale by 1/sqrt(d_k) so the scores do not grow with the dimension.
    let scaled = raw.scale(1.0 / (d_k as f64).sqrt());
    // 3. Optional mask: forbidden pairs become -inf, i.e. probability 0 after softmax.
    let scores = match mask {
        Some(m) => m.apply(&scaled)?,
        None => scaled,
    };
    // 4. Softmax per row: each query's weights are positive and sum to 1.
    let weights = softmax_rows(&scores);
    // 5. Weighted sum of the values.
    let output = weights.matmul(v)?;
    Ok(Attention {
        scores,
        weights,
        output,
    })
}
// ANCHOR_END: scaled_dot_product_attention

/// The same as [`scaled_dot_product_attention`] without the `1/sqrt(d_k)` factor:
/// the "dot-product (multiplicative) attention" the paper compares against.
///
/// # Errors
/// [`crate::Error::Shape`] on incompatible shapes.
pub fn dot_product_attention_unscaled(q: &Matrix, k: &Matrix, v: &Matrix) -> Result<Attention> {
    // Undo the scale by pre-multiplying the queries by sqrt(d_k).
    let q_up = q.scale((q.cols() as f64).sqrt());
    scaled_dot_product_attention(&q_up, k, v, None)
}

// ANCHOR: additive_scores
/// Additive (Bahdanau) attention scores: `score(q, k) = tanh(q W_q + k W_k) · v`
/// (row vectors q and k, as everywhere in this crate).
///
/// A tiny one-hidden-layer network judges each (query, key) pair. It works well,
/// but it cannot be written as one big matrix multiply, so it is slower in practice:
/// the reason the Transformer chose dot products (section 3.2.1).
///
/// Shapes: `q` n_q x d, `k` n_k x d, `w_q` d x a, `w_k` d x a, `v` length a.
pub fn additive_scores(
    q: &Matrix,
    k: &Matrix,
    w_q: &Matrix,
    w_k: &Matrix,
    v: &[f64],
) -> Result<Matrix> {
    let qp = q.matmul(w_q)?; // n_q x a
    let kp = k.matmul(w_k)?; // n_k x a
    if qp.cols() != kp.cols() || qp.cols() != v.len() {
        return Err(shape(
            "additive_scores",
            format!("hidden sizes {} / {} / {}", qp.cols(), kp.cols(), v.len()),
        ));
    }
    Ok(Matrix::from_fn(q.rows(), k.rows(), |i, j| {
        (0..v.len())
            .map(|h| v[h] * (qp.get(i, h) + kp.get(j, h)).tanh())
            .sum()
    }))
}
// ANCHOR_END: additive_scores

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn hand_computed_single_query() {
        // q matches key 0 exactly; d_k = 2 so the raw score 1 becomes 1/sqrt(2).
        let q = Matrix::from_rows(&[[1.0, 0.0]]);
        let k = Matrix::from_rows(&[[1.0, 0.0], [0.0, 1.0]]);
        let v = Matrix::from_rows(&[[10.0, 0.0], [0.0, 10.0]]);
        let a = scaled_dot_product_attention(&q, &k, &v, None).unwrap();
        // weights = softmax([0.70711, 0]) = [e^0.70711 / (e^0.70711 + 1), ...]
        //         = [2.02811 / 3.02811, 1 / 3.02811] = [0.66976, 0.33024]
        assert!((a.weights.get(0, 0) - 0.66976).abs() < 1e-5);
        assert!((a.output.get(0, 0) - 6.6976).abs() < 1e-4);
        assert!((a.output.get(0, 1) - 3.3024).abs() < 1e-4);
    }

    #[test]
    fn each_weight_row_is_a_probability_distribution() {
        let x = Matrix::from_rows(&[[0.5, -1.0, 2.0], [1.5, 0.0, -0.5], [0.0, 1.0, 1.0]]);
        let a = scaled_dot_product_attention(&x, &x, &x, None).unwrap();
        for r in 0..3 {
            let s: f64 = a.weights.row(r).iter().sum();
            assert!((s - 1.0).abs() < 1e-12);
            assert!(a.weights.row(r).iter().all(|&w| w > 0.0));
        }
    }

    #[test]
    fn causal_mask_zeroes_every_future_weight() {
        let x = Matrix::from_rows(&[[0.5, -1.0], [1.5, 0.0], [0.0, 1.0]]);
        let a = scaled_dot_product_attention(&x, &x, &x, Some(&Mask::causal(3))).unwrap();
        for i in 0..3 {
            for j in (i + 1)..3 {
                assert_eq!(a.weights.get(i, j), 0.0);
            }
        }
        // The first token can only see itself.
        assert_eq!(a.output.row(0), x.row(0));
    }

    #[test]
    fn unscaled_attention_is_sharper_than_scaled() {
        let q = Matrix::from_rows(&[[1.0, 1.0, 1.0, 1.0]]);
        let k = Matrix::from_rows(&[[1.0, 1.0, 1.0, 1.0], [0.0, 0.0, 0.0, 0.0]]);
        let v = Matrix::identity(2);
        let scaled = scaled_dot_product_attention(&q, &k, &v, None).unwrap();
        let unscaled = dot_product_attention_unscaled(&q, &k, &v).unwrap();
        assert!(unscaled.weights.get(0, 0) > scaled.weights.get(0, 0));
    }

    #[test]
    fn shape_errors_name_the_problem() {
        let q = Matrix::zeros(1, 3);
        let k = Matrix::zeros(2, 4);
        let err = scaled_dot_product_attention(&q, &k, &k, None).unwrap_err();
        assert!(err.to_string().contains("d_k = 3"));
    }
}
