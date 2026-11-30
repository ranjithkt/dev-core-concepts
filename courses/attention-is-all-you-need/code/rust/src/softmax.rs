//! Softmax, log-softmax, cross-entropy and perplexity.
//!
//! Softmax turns any list of real numbers ("scores", "logits") into a probability
//! distribution: every output is in (0, 1) and they add up to 1.

use crate::error::{Result, invalid};
use crate::matrix::Matrix;

/// Softmax straight from the formula `exp(x_i) / sum_j exp(x_j)`.
///
/// Kept only to show why nobody uses it: `exp(1000.0)` is `inf` in f64, and
/// `inf / inf` is `NaN`.
pub fn softmax_naive(xs: &[f64]) -> Vec<f64> {
    let exps: Vec<f64> = xs.iter().map(|x| x.exp()).collect();
    let sum: f64 = exps.iter().sum();
    exps.iter().map(|e| e / sum).collect()
}

// ANCHOR: softmax
/// Numerically stable softmax.
///
/// Subtracting the largest score changes nothing mathematically (the factor
/// `exp(-max)` cancels between top and bottom of the fraction), but now the biggest
/// exponent is `exp(0) = 1`, so nothing can overflow.
///
/// A score of `-inf` gets probability exactly 0: that is how masking works.
/// A row where *every* score is `-inf` is undefined and returns `NaN`, like PyTorch.
pub fn softmax(xs: &[f64]) -> Vec<f64> {
    let max = xs.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let exps: Vec<f64> = xs.iter().map(|&x| (x - max).exp()).collect();
    let sum: f64 = exps.iter().sum();
    exps.iter().map(|e| e / sum).collect()
}
// ANCHOR_END: softmax

/// Softmax applied to each row on its own (each query gets its own distribution).
pub fn softmax_rows(m: &Matrix) -> Matrix {
    let mut data = Vec::with_capacity(m.rows() * m.cols());
    for r in 0..m.rows() {
        data.extend(softmax(m.row(r)));
    }
    Matrix::new(m.rows(), m.cols(), data).expect("softmax keeps the shape: rows * cols values")
}

/// Softmax with a temperature: divide the scores by `t` first.
/// `t < 1` sharpens the distribution, `t > 1` flattens it.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when `t` is not a positive finite number.
pub fn softmax_with_temperature(xs: &[f64], t: f64) -> Result<Vec<f64>> {
    if !(t.is_finite() && t > 0.0) {
        return Err(invalid(
            "temperature",
            format!("{t} must be positive and finite"),
        ));
    }
    Ok(softmax(&xs.iter().map(|x| x / t).collect::<Vec<_>>()))
}

/// `log(softmax(xs))`, computed without ever forming tiny probabilities.
pub fn log_softmax(xs: &[f64]) -> Vec<f64> {
    let max = xs.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let log_sum = xs.iter().map(|&x| (x - max).exp()).sum::<f64>().ln();
    xs.iter().map(|&x| x - max - log_sum).collect()
}

// ANCHOR: cross_entropy
/// Cross-entropy loss for one prediction: `-log p(correct token)`.
///
/// 0 when the model puts all probability on the right answer; grows without bound
/// as that probability goes to 0. Training minimises its average.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when `target` is not an index into `logits`.
pub fn cross_entropy(logits: &[f64], target: usize) -> Result<f64> {
    if target >= logits.len() {
        return Err(invalid(
            "target",
            format!("{target} is not one of {} classes", logits.len()),
        ));
    }
    Ok(-log_softmax(logits)[target])
}
// ANCHOR_END: cross_entropy

/// Cross-entropy against a *soft* target distribution (used by label smoothing):
/// `-sum_i target_i * log p_i`.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when the lengths differ.
pub fn cross_entropy_soft(logits: &[f64], target: &[f64]) -> Result<f64> {
    if logits.len() != target.len() {
        return Err(invalid(
            "target",
            format!("{} probabilities for {} logits", target.len(), logits.len()),
        ));
    }
    Ok(-log_softmax(logits)
        .iter()
        .zip(target)
        .map(|(lp, t)| t * lp)
        .sum::<f64>())
}

/// Perplexity: `exp(average cross-entropy)`. Reads as "the model is as unsure as if it
/// picked uniformly among this many tokens".
pub fn perplexity(mean_cross_entropy: f64) -> f64 {
    mean_cross_entropy.exp()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn softmax_of_zero_and_ln2_is_one_third_two_thirds() {
        // exp(0) = 1, exp(ln 2) = 2, total 3.
        let p = softmax(&[0.0, 2f64.ln()]);
        assert!((p[0] - 1.0 / 3.0).abs() < 1e-12);
        assert!((p[1] - 2.0 / 3.0).abs() < 1e-12);
    }

    #[test]
    fn softmax_ignores_a_constant_shift() {
        let a = softmax(&[1.0, 2.0, 3.0]);
        let b = softmax(&[101.0, 102.0, 103.0]);
        for (x, y) in a.iter().zip(&b) {
            assert!((x - y).abs() < 1e-12);
        }
    }

    #[test]
    fn naive_softmax_overflows_where_stable_one_does_not() {
        let big = [1000.0, 1001.0, 1002.0];
        assert!(softmax_naive(&big).iter().all(|p| p.is_nan()));
        let stable = softmax(&big);
        assert!((stable.iter().sum::<f64>() - 1.0).abs() < 1e-12);
    }

    #[test]
    fn minus_infinity_gets_exactly_zero_probability() {
        let p = softmax(&[0.0, f64::NEG_INFINITY]);
        assert_eq!(p, vec![1.0, 0.0]);
    }

    #[test]
    fn uniform_logits_cost_ln_of_the_class_count() {
        let loss = cross_entropy(&[0.0; 4], 2).unwrap();
        assert!((loss - 4f64.ln()).abs() < 1e-12);
        assert!((perplexity(loss) - 4.0).abs() < 1e-9);
    }

    #[test]
    fn soft_cross_entropy_with_one_hot_equals_hard_cross_entropy() {
        let logits = [0.3, -1.2, 2.0];
        let hard = cross_entropy(&logits, 2).unwrap();
        let soft = cross_entropy_soft(&logits, &[0.0, 0.0, 1.0]).unwrap();
        assert!((hard - soft).abs() < 1e-12);
    }

    #[test]
    fn temperature_must_be_positive() {
        assert!(softmax_with_temperature(&[1.0], 0.0).is_err());
    }
}
