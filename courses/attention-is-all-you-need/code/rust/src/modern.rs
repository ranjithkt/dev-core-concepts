//! Pieces that modern decoder-only LLMs swapped in after 2017 (chapter 19):
//! RMSNorm, GELU, SiLU/SwiGLU and rotary position embeddings (RoPE).

use crate::error::{Result, invalid, shape};
use crate::matrix::Matrix;
use crate::mlp::sigmoid;

// ANCHOR: rms_norm
/// RMSNorm (Zhang and Sennrich 2019): LayerNorm without the mean subtraction and
/// without `beta`. Divide each row by its root-mean-square, then scale by `gamma`.
/// Cheaper, and in practice just as good, so most recent LLMs use it.
///
/// # Errors
/// [`crate::Error::Shape`] when `gamma` does not match the row width.
pub fn rms_norm(x: &Matrix, gamma: &[f64], eps: f64) -> Result<Matrix> {
    if gamma.len() != x.cols() {
        return Err(shape(
            "rms_norm",
            format!("gamma of {} for {} features", gamma.len(), x.cols()),
        ));
    }
    let mut out = Vec::with_capacity(x.rows() * x.cols());
    for r in 0..x.rows() {
        let row = x.row(r);
        let rms = (row.iter().map(|v| v * v).sum::<f64>() / row.len() as f64 + eps).sqrt();
        out.extend(row.iter().zip(gamma).map(|(v, g)| v / rms * g));
    }
    Matrix::new(x.rows(), x.cols(), out)
}
// ANCHOR_END: rms_norm

/// GELU, tanh approximation (Hendrycks and Gimpel 2016): a smooth ReLU used by BERT
/// and GPT-2. `0.5 x (1 + tanh(sqrt(2/pi) (x + 0.044715 x^3)))`.
pub fn gelu_tanh(x: f64) -> f64 {
    let c = (2.0 / std::f64::consts::PI).sqrt();
    0.5 * x * (1.0 + (c * (x + 0.044715 * x.powi(3))).tanh())
}

/// SiLU, also called swish: `x * sigmoid(x)`.
pub fn silu(x: f64) -> f64 {
    x * sigmoid(x)
}

// ANCHOR: swiglu
/// SwiGLU feed-forward (Shazeer 2020): `(silu(x W_gate) * (x W_up)) W_down`, where `*`
/// is element-wise. One branch decides *how much* of the other passes through: a gate.
///
/// # Errors
/// [`crate::Error::Shape`] when the matrices do not fit.
pub fn swiglu_ffn(x: &Matrix, w_gate: &Matrix, w_up: &Matrix, w_down: &Matrix) -> Result<Matrix> {
    let gate = x.matmul(w_gate)?.map(silu);
    let up = x.matmul(w_up)?;
    if gate.shape() != up.shape() {
        return Err(shape(
            "swiglu_ffn",
            format!("gate {:?} vs up {:?}", gate.shape(), up.shape()),
        ));
    }
    let gated = Matrix::from_fn(gate.rows(), gate.cols(), |r, c| {
        gate.get(r, c) * up.get(r, c)
    });
    gated.matmul(w_down)
}
// ANCHOR_END: swiglu

// ANCHOR: rope
/// Rotary position embedding (Su et al. 2021), "interleaved" pairing.
///
/// Instead of *adding* a position vector, rotate each (x_2i, x_2i+1) pair of a query
/// or key by the angle `pos * base^(-2i/d)`. Rotations preserve length, and the dot
/// product of two rotated vectors depends only on the *difference* of their positions:
/// relative position for free.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] for an odd width or a wrong number of positions.
pub fn rope(x: &Matrix, positions: &[usize], base: f64) -> Result<Matrix> {
    let d = x.cols();
    if d % 2 != 0 {
        return Err(invalid("width", format!("{d} must be even for RoPE")));
    }
    if positions.len() != x.rows() {
        return Err(invalid(
            "positions",
            format!("{} positions for {} rows", positions.len(), x.rows()),
        ));
    }
    let mut out = x.as_slice().to_vec();
    for (r, &pos) in positions.iter().enumerate() {
        for i in 0..d / 2 {
            let theta = pos as f64 * base.powf(-2.0 * i as f64 / d as f64);
            let (s, c) = theta.sin_cos();
            let (a, b) = (x.get(r, 2 * i), x.get(r, 2 * i + 1));
            out[r * d + 2 * i] = a * c - b * s;
            out[r * d + 2 * i + 1] = a * s + b * c;
        }
    }
    Matrix::new(x.rows(), d, out)
}
// ANCHOR_END: rope

#[cfg(test)]
mod tests {
    use super::*;
    use crate::matrix::dot;

    #[test]
    fn rms_norm_by_hand() {
        // Row [3, 4]: rms = sqrt((9 + 16) / 2) = sqrt(12.5)
        let y = rms_norm(&Matrix::from_rows(&[[3.0, 4.0]]), &[1.0, 1.0], 0.0).unwrap();
        assert!((y.get(0, 0) - 3.0 / 12.5f64.sqrt()).abs() < 1e-12);
    }

    #[test]
    fn gelu_and_silu_are_smooth_relus() {
        assert!(gelu_tanh(-5.0).abs() < 1e-3 && (gelu_tanh(5.0) - 5.0).abs() < 1e-3);
        assert!(silu(-10.0).abs() < 1e-3 && (silu(10.0) - 10.0).abs() < 1e-3);
        assert!(
            gelu_tanh(-0.5) < 0.0,
            "unlike ReLU, small negatives leak through"
        );
    }

    #[test]
    fn rope_scores_depend_only_on_relative_position() {
        let q = Matrix::from_rows(&[[0.3, -1.2, 0.8, 0.5]]);
        let k = Matrix::from_rows(&[[1.1, 0.4, -0.7, 0.9]]);
        let score = |m: usize, n: usize| {
            dot(
                rope(&q, &[m], 10000.0).unwrap().row(0),
                rope(&k, &[n], 10000.0).unwrap().row(0),
            )
            .unwrap()
        };
        assert!((score(5, 2) - score(13, 10)).abs() < 1e-12);
        assert!((score(5, 2) - score(5, 3)).abs() > 1e-6);
    }

    #[test]
    fn rope_keeps_vector_length() {
        let q = Matrix::from_rows(&[[0.3, -1.2, 0.8, 0.5]]);
        let r = rope(&q, &[42], 10000.0).unwrap();
        let len = |m: &Matrix| m.row(0).iter().map(|v| v * v).sum::<f64>();
        assert!((len(&q) - len(&r)).abs() < 1e-12);
    }
}
