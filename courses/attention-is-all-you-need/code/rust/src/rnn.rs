//! The recurrent networks the Transformer replaced (chapter 06).

use crate::error::Result;
use crate::matrix::Matrix;

// ANCHOR: rnn_forward
/// A plain (Elman) RNN: `h_t = tanh(x_t W_x + h_{t-1} W_h + b)`.
///
/// Look at the loop: step `t` needs `h_{t-1}`, so the steps cannot run in parallel.
/// That one data dependency is the bottleneck the paper attacks (section 1).
///
/// # Errors
/// [`crate::Error::Shape`] when the weights do not fit the inputs.
pub fn rnn_forward(x: &Matrix, w_x: &Matrix, w_h: &Matrix, b: &[f64]) -> Result<Matrix> {
    let hidden = w_h.cols();
    let mut h = Matrix::zeros(1, hidden); // h_0 = 0
    let mut states = Vec::with_capacity(x.rows());
    for t in 0..x.rows() {
        let x_t = x.slice_rows(t, t + 1)?;
        h = x_t
            .matmul(w_x)?
            .add(&h.matmul(w_h)?)?
            .add_row(b)?
            .map(f64::tanh);
        states.push(h.clone());
    }
    Matrix::vconcat(&states)
}
// ANCHOR_END: rnn_forward

// ANCHOR: vanishing
/// How much the last state still "feels" the first one in a 1-number RNN
/// `h_t = tanh(w * h_{t-1})`: the product of the per-step slopes
/// `w * (1 - h_t^2)` over `steps` steps (the chain rule through time).
/// Below 1 per step, it shrinks geometrically: the vanishing gradient.
pub fn gradient_through_time(w: f64, h0: f64, steps: usize) -> f64 {
    let mut h = h0;
    let mut grad = 1.0;
    for _ in 0..steps {
        h = (w * h).tanh();
        grad *= w * (1.0 - h * h);
    }
    grad
}
// ANCHOR_END: vanishing

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rnn_state_depends_on_the_whole_past() {
        let w_x = Matrix::from_rows(&[[0.5, -0.3]]);
        let w_h = Matrix::from_rows(&[[0.8, 0.1], [-0.2, 0.7]]);
        let b = [0.0, 0.1];
        let a = rnn_forward(&Matrix::from_rows(&[[1.0], [0.0], [0.0]]), &w_x, &w_h, &b).unwrap();
        let c = rnn_forward(&Matrix::from_rows(&[[-1.0], [0.0], [0.0]]), &w_x, &w_h, &b).unwrap();
        // Only the first input differs, yet the last state differs too.
        assert!((a.get(2, 0) - c.get(2, 0)).abs() > 1e-3);
    }

    #[test]
    fn first_step_by_hand() {
        let h = rnn_forward(
            &Matrix::from_rows(&[[2.0]]),
            &Matrix::from_rows(&[[0.5]]),
            &Matrix::from_rows(&[[0.9]]),
            &[0.0],
        )
        .unwrap();
        assert!((h.get(0, 0) - 1f64.tanh()).abs() < 1e-12); // tanh(2 * 0.5 + 0 * 0.9)
    }

    #[test]
    fn gradients_vanish_over_long_chains() {
        let short = gradient_through_time(0.9, 0.5, 5).abs();
        let long = gradient_through_time(0.9, 0.5, 50).abs();
        assert!(long < short / 100.0);
    }
}
