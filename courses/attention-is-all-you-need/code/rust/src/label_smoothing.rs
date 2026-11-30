//! Label smoothing (section 5.4, Szegedy et al. 2016).

use crate::error::{Result, invalid};

// ANCHOR: smoothed_targets
/// The training target with label smoothing `eps`: keep `1 - eps` of the probability
/// on the correct token and spread `eps` evenly over the whole vocabulary.
/// (The same formula PyTorch uses for `CrossEntropyLoss(label_smoothing=eps)`.)
///
/// # Errors
/// [`crate::Error::InvalidArgument`] for a bad `target` or `eps` outside `[0, 1]`.
pub fn smoothed_targets(vocab: usize, target: usize, eps: f64) -> Result<Vec<f64>> {
    if target >= vocab {
        return Err(invalid(
            "target",
            format!("{target} not in a vocabulary of {vocab}"),
        ));
    }
    if !(0.0..=1.0).contains(&eps) {
        return Err(invalid("eps", format!("{eps} must be in [0, 1]")));
    }
    let share = eps / vocab as f64;
    Ok((0..vocab)
        .map(|i| {
            if i == target {
                1.0 - eps + share
            } else {
                share
            }
        })
        .collect())
}
// ANCHOR_END: smoothed_targets

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn five_tokens_eps_0_1() {
        let t = smoothed_targets(5, 2, 0.1).unwrap();
        assert!((t[2] - 0.92).abs() < 1e-12);
        assert!((t[0] - 0.02).abs() < 1e-12);
        assert!((t.iter().sum::<f64>() - 1.0).abs() < 1e-12);
    }

    #[test]
    fn eps_zero_is_one_hot() {
        assert_eq!(smoothed_targets(3, 0, 0.0).unwrap(), vec![1.0, 0.0, 0.0]);
    }
}
