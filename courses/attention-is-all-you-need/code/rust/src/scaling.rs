//! Training-cost arithmetic: the paper's FLOP estimate (Table 2, footnote 5) and the
//! modern rules of thumb (chapter 20).

// ANCHOR: paper_flops
/// The paper's method: training time x number of GPUs x sustained single-precision
/// FLOPS per GPU (footnote 5: 9.5 TFLOPS assumed for a P100).
pub fn paper_training_flops(hours: f64, gpus: f64, tflops_per_gpu: f64) -> f64 {
    hours * 3600.0 * gpus * tflops_per_gpu * 1e12
}
// ANCHOR_END: paper_flops

// ANCHOR: six_nd
/// The modern rule of thumb: training costs about `6 * N * D` FLOPs for `N` parameters
/// and `D` training tokens (2 for the forward pass multiply-add, 4 for the backward).
pub fn six_n_d(params: f64, tokens: f64) -> f64 {
    6.0 * params * tokens
}
// ANCHOR_END: six_nd

/// Compute-optimal split from the Chinchilla paper (Hoffmann et al. 2022), using its
/// rule of thumb `D ~ 20 N`: with `C = 6 N D = 120 N^2`, `N = sqrt(C / 120)`.
/// Returns `(params, tokens)`.
pub fn chinchilla_split(compute: f64) -> (f64, f64) {
    let n = (compute / 120.0).sqrt();
    (n, 20.0 * n)
}

/// Mixture of experts: parameters stored versus parameters used per token.
/// Returns `(total, active)`.
pub fn moe_params(shared: f64, per_expert: f64, experts: f64, active_experts: f64) -> (f64, f64) {
    (
        shared + per_expert * experts,
        shared + per_expert * active_experts,
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reproduces_table_2_costs() {
        // base: 12 hours on 8 P100s; big: 3.5 days on 8 P100s (section 5.2)
        let base = paper_training_flops(12.0, 8.0, 9.5);
        let big = paper_training_flops(3.5 * 24.0, 8.0, 9.5);
        assert!(
            (base / 1e18 - 3.28).abs() < 0.01,
            "Table 2 says 3.3e18, got {base:e}"
        );
        assert!(
            (big / 1e19 - 2.30).abs() < 0.01,
            "Table 2 says 2.3e19, got {big:e}"
        );
    }

    #[test]
    fn chinchilla_split_round_trips() {
        let (n, d) = chinchilla_split(six_n_d(70e9, 1.4e12));
        assert!((n / 70e9 - 1.0).abs() < 1e-9);
        assert!((d / 1.4e12 - 1.0).abs() < 1e-9);
    }
}
