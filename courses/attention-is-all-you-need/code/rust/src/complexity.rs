//! The cost formulas of Table 1 (section 4) as plain functions, so we can plug in
//! numbers and watch where self-attention wins and where it loses.

// ANCHOR: table1
/// Self-attention: every pair of `n` positions compares `d`-wide vectors: `n^2 d`.
pub fn self_attention_ops(n: f64, d: f64) -> f64 {
    n * n * d
}

/// Recurrent layer: `n` steps, each a `d x d` matrix-vector product: `n d^2`.
pub fn recurrent_ops(n: f64, d: f64) -> f64 {
    n * d * d
}
// ANCHOR_END: table1

/// Convolution with kernel width `k`: `k n d^2`.
pub fn convolution_ops(n: f64, d: f64, k: f64) -> f64 {
    k * n * d * d
}

/// Self-attention restricted to a window of `r` neighbours: `r n d`.
pub fn restricted_attention_ops(n: f64, d: f64, r: f64) -> f64 {
    r * n * d
}

/// Longest path between two positions through a stack of dilated convolutions:
/// `log_k(n)` layers.
pub fn convolution_path_length(n: f64, k: f64) -> f64 {
    n.ln() / k.ln()
}

/// Multiply-adds of one Transformer encoder layer on `n` tokens, split by part:
/// `(projections, attention_matrix, feed_forward)`.
/// * Q, K, V and output projections: `4 n d^2`
/// * `Q Kᵀ` and `weights @ V`: `2 n^2 d`
/// * feed-forward: `2 n d d_ff`
pub fn encoder_layer_ops(n: f64, d: f64, d_ff: f64) -> (f64, f64, f64) {
    (4.0 * n * d * d, 2.0 * n * n * d, 2.0 * n * d * d_ff)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn attention_beats_recurrence_exactly_when_n_is_below_d() {
        assert!(self_attention_ops(100.0, 512.0) < recurrent_ops(100.0, 512.0));
        assert_eq!(
            self_attention_ops(512.0, 512.0),
            recurrent_ops(512.0, 512.0)
        );
        assert!(self_attention_ops(4096.0, 512.0) > recurrent_ops(4096.0, 512.0));
    }

    #[test]
    fn log_path_for_kernel_3() {
        assert!((convolution_path_length(81.0, 3.0) - 4.0).abs() < 1e-12);
    }
}
