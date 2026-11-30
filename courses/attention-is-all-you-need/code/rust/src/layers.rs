//! The two small layers around attention: the position-wise feed-forward network
//! (section 3.3, equation 2) and layer normalisation (section 3.1, Ba et al. 2016).

use crate::error::{Result, shape};
use crate::matrix::Matrix;
use crate::rng::SplitMix64;

/// ReLU: `max(0, x)`. Negative in, zero out; positive in, unchanged.
pub fn relu(x: f64) -> f64 {
    x.max(0.0)
}

// ANCHOR: dropout
/// Inverted dropout (Srivastava et al. 2014), training only: zero each entry with
/// probability `p` and scale the survivors by `1 / (1 - p)`, so the expected value of
/// every entry is unchanged. At inference time dropout does nothing.
pub fn dropout(x: &Matrix, p: f64, rng: &mut SplitMix64) -> Matrix {
    let keep = 1.0 - p;
    Matrix::from_fn(x.rows(), x.cols(), |r, c| {
        if rng.next_f64() < p {
            0.0
        } else {
            x.get(r, c) / keep
        }
    })
}
// ANCHOR_END: dropout

/// `FFN(x) = max(0, x W1 + b1) W2 + b2`, applied to every position separately.
#[derive(Clone, Debug, PartialEq)]
pub struct FeedForward {
    w1: Matrix,
    b1: Vec<f64>,
    w2: Matrix,
    b2: Vec<f64>,
}

impl FeedForward {
    /// Wraps the weights after checking `w1`: d_model x d_ff and `w2`: d_ff x d_model.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when the pieces do not fit together.
    pub fn new(w1: Matrix, b1: Vec<f64>, w2: Matrix, b2: Vec<f64>) -> Result<Self> {
        if w1.cols() != w2.rows()
            || w1.rows() != w2.cols()
            || b1.len() != w1.cols()
            || b2.len() != w2.cols()
        {
            return Err(shape(
                "FeedForward::new",
                format!(
                    "W1 {:?}, b1 {}, W2 {:?}, b2 {}",
                    w1.shape(),
                    b1.len(),
                    w2.shape(),
                    b2.len()
                ),
            ));
        }
        Ok(Self { w1, b1, w2, b2 })
    }

    /// Random (Xavier) weights and zero biases.
    pub fn random(d_model: usize, d_ff: usize, rng: &mut SplitMix64) -> Self {
        Self {
            w1: rng.xavier(d_model, d_ff),
            b1: vec![0.0; d_ff],
            w2: rng.xavier(d_ff, d_model),
            b2: vec![0.0; d_model],
        }
    }

    /// `(W1, b1, W2, b2)` for export and inspection.
    pub fn weights(&self) -> (&Matrix, &[f64], &Matrix, &[f64]) {
        (&self.w1, &self.b1, &self.w2, &self.b2)
    }

    // ANCHOR: ffn_forward
    /// Every row (token) goes through the same two-layer network on its own:
    /// expand to d_ff (2048 in the paper), ReLU, shrink back to d_model (512).
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `x` is not `n x d_model`.
    pub fn forward(&self, x: &Matrix) -> Result<Matrix> {
        let hidden = x.matmul(&self.w1)?.add_row(&self.b1)?.map(relu);
        hidden.matmul(&self.w2)?.add_row(&self.b2)
    }
    // ANCHOR_END: ffn_forward
}

/// Layer normalisation over the features of each token.
#[derive(Clone, Debug, PartialEq)]
pub struct LayerNorm {
    gamma: Vec<f64>,
    beta: Vec<f64>,
    eps: f64,
}

impl LayerNorm {
    /// `gamma = 1`, `beta = 0`: the usual starting point. The paper does not give `eps`;
    /// we use PyTorch's default `1e-5` so both versions of the course code agree.
    pub fn new(d_model: usize) -> Self {
        Self {
            gamma: vec![1.0; d_model],
            beta: vec![0.0; d_model],
            eps: 1e-5,
        }
    }

    /// Learned scale and shift with an explicit epsilon.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `gamma` and `beta` differ in length.
    pub fn with_params(gamma: Vec<f64>, beta: Vec<f64>, eps: f64) -> Result<Self> {
        if gamma.len() != beta.len() {
            return Err(shape(
                "LayerNorm::with_params",
                format!("gamma {} vs beta {}", gamma.len(), beta.len()),
            ));
        }
        Ok(Self { gamma, beta, eps })
    }

    /// Epsilon added to the variance before the square root.
    pub fn eps(&self) -> f64 {
        self.eps
    }

    // ANCHOR: layer_norm
    /// For each row: subtract its mean, divide by its standard deviation, then apply
    /// the learned per-feature scale `gamma` and shift `beta`.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `x` does not have `gamma.len()` columns.
    pub fn forward(&self, x: &Matrix) -> Result<Matrix> {
        let d = self.gamma.len();
        if x.cols() != d {
            return Err(shape(
                "LayerNorm::forward",
                format!("{} features, expected {d}", x.cols()),
            ));
        }
        let mut out = Vec::with_capacity(x.rows() * d);
        for r in 0..x.rows() {
            let row = x.row(r);
            let mean = row.iter().sum::<f64>() / d as f64;
            let var = row.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / d as f64;
            let inv_std = 1.0 / (var + self.eps).sqrt();
            out.extend((0..d).map(|c| (row[c] - mean) * inv_std * self.gamma[c] + self.beta[c]));
        }
        Matrix::new(x.rows(), d, out)
    }
    // ANCHOR_END: layer_norm
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn relu_clips_negatives_only() {
        assert_eq!(relu(-2.0), 0.0);
        assert_eq!(relu(3.5), 3.5);
    }

    #[test]
    fn ffn_treats_each_position_independently() {
        let mut rng = SplitMix64::new(9);
        let ffn = FeedForward::random(4, 8, &mut rng);
        let x = rng.matrix(3, 4, 1.0);
        let all = ffn.forward(&x).unwrap();
        let only_row_1 = ffn.forward(&x.slice_rows(1, 2).unwrap()).unwrap();
        assert!(
            all.slice_rows(1, 2)
                .unwrap()
                .max_abs_diff(&only_row_1)
                .unwrap()
                < 1e-12
        );
    }

    #[test]
    fn ffn_hand_example() {
        // d_model = 1, d_ff = 2: hidden = relu([2x - 1, -x]); out = hidden . [1, 1] + 0.5
        let ffn = FeedForward::new(
            Matrix::from_rows(&[[2.0, -1.0]]),
            vec![-1.0, 0.0],
            Matrix::from_rows(&[[1.0], [1.0]]),
            vec![0.5],
        )
        .unwrap();
        let out = ffn.forward(&Matrix::from_rows(&[[3.0], [-2.0]])).unwrap();
        // x = 3: relu(5) + relu(-3) + 0.5 = 5.5 ; x = -2: relu(-5) + relu(2) + 0.5 = 2.5
        assert_eq!(out, Matrix::from_rows(&[[5.5], [2.5]]));
    }

    #[test]
    fn layer_norm_gives_zero_mean_unit_variance_rows() {
        let ln = LayerNorm::new(4);
        let y = ln
            .forward(&Matrix::from_rows(&[
                [1.0, 2.0, 3.0, 4.0],
                [10.0, 10.0, 10.0, 14.0],
            ]))
            .unwrap();
        for r in 0..2 {
            let row = y.row(r);
            let mean = row.iter().sum::<f64>() / 4.0;
            let var = row.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / 4.0;
            assert!(mean.abs() < 1e-12);
            assert!((var - 1.0).abs() < 1e-4, "variance {var}");
        }
    }

    #[test]
    fn layer_norm_hand_example() {
        // Row [1, 3]: mean 2, variance 1, so (x - 2) / sqrt(1 + eps) ~ [-1, 1].
        let y = LayerNorm::new(2)
            .forward(&Matrix::from_rows(&[[1.0, 3.0]]))
            .unwrap();
        assert!((y.get(0, 0) + 1.0).abs() < 1e-5);
        assert!((y.get(0, 1) - 1.0).abs() < 1e-5);
    }
}
