//! The learning-rate schedule of section 5.3, equation 3.

// ANCHOR: transformer_lr
/// `lrate = d_model^-0.5 * min(step^-0.5, step * warmup^-1.5)`
///
/// Grows linearly for `warmup` steps, peaks at `step = warmup`, then decays like
/// `1 / sqrt(step)`. Step 0 gives 0 (`0^-0.5` is infinite and the min picks `0`).
pub fn transformer_lr(step: u64, d_model: usize, warmup: u64) -> f64 {
    let s = step as f64;
    let rising = s * (warmup as f64).powf(-1.5);
    let falling = s.powf(-0.5);
    (d_model as f64).powf(-0.5) * rising.min(falling)
}
// ANCHOR_END: transformer_lr

/// The peak learning rate, reached at `step = warmup`: `(d_model * warmup)^-0.5`.
pub fn peak_lr(d_model: usize, warmup: u64) -> f64 {
    (d_model as f64 * warmup as f64).powf(-0.5)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rises_linearly_then_decays() {
        let lr = |s| transformer_lr(s, 512, 4000);
        assert_eq!(lr(0), 0.0);
        assert!(
            (lr(2000) - lr(1000) * 2.0).abs() < 1e-15,
            "linear during warmup"
        );
        assert!(lr(4000) > lr(3999) && lr(4000) > lr(4001));
        assert!(
            (lr(16000) - lr(4000) / 2.0).abs() < 1e-15,
            "4x the steps, half the rate"
        );
    }

    #[test]
    fn peak_formula_matches_the_schedule() {
        assert!((transformer_lr(4000, 512, 4000) - peak_lr(512, 4000)).abs() < 1e-15);
        // 1 / sqrt(512 * 4000) = 1 / sqrt(2,048,000) ~ 0.000699
        assert!((peak_lr(512, 4000) - 0.000_698_77).abs() < 1e-8);
    }
}
