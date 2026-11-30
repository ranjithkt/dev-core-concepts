//! Sampling strategies for chat-style generation (chapter 21): instead of always
//! taking the best token, draw one at random from a reshaped distribution.

fn renormalize(mut p: Vec<f64>) -> Vec<f64> {
    let s: f64 = p.iter().sum();
    if s > 0.0 {
        for x in &mut p {
            *x /= s;
        }
    }
    p
}

fn order_by_probability(probs: &[f64]) -> Vec<usize> {
    let mut idx: Vec<usize> = (0..probs.len()).collect();
    idx.sort_by(|&a, &b| probs[b].total_cmp(&probs[a]).then(a.cmp(&b)));
    idx
}

// ANCHOR: top_k
/// Top-k: keep the `k` most likely tokens, zero the rest, renormalise.
pub fn top_k(probs: &[f64], k: usize) -> Vec<f64> {
    let keep = &order_by_probability(probs)[..k.min(probs.len())];
    renormalize(
        (0..probs.len())
            .map(|i| if keep.contains(&i) { probs[i] } else { 0.0 })
            .collect(),
    )
}
// ANCHOR_END: top_k

// ANCHOR: top_p
/// Top-p ("nucleus", Holtzman et al. 2019): keep the smallest set of most likely tokens
/// whose probabilities add up to at least `p`, zero the rest, renormalise.
pub fn top_p(probs: &[f64], p: f64) -> Vec<f64> {
    let mut kept = vec![0.0; probs.len()];
    let mut total = 0.0;
    for i in order_by_probability(probs) {
        kept[i] = probs[i];
        total += probs[i];
        if total >= p {
            break;
        }
    }
    renormalize(kept)
}
// ANCHOR_END: top_p

/// Inverse-CDF sampling: walk the cumulative sum until it passes `u` in `[0, 1)`.
/// Feeding a fixed `u` makes the "random" choice reproducible for the course.
pub fn sample_index(probs: &[f64], u: f64) -> usize {
    let mut acc = 0.0;
    for (i, p) in probs.iter().enumerate() {
        acc += p;
        if u < acc {
            return i;
        }
    }
    probs.len().saturating_sub(1)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn top_k_keeps_the_two_largest() {
        let p = top_k(&[0.1, 0.5, 0.3, 0.1], 2);
        assert!((p[1] - 0.625).abs() < 1e-12 && (p[2] - 0.375).abs() < 1e-12);
        assert_eq!(p[0], 0.0);
    }

    #[test]
    fn top_p_keeps_the_smallest_sufficient_nucleus() {
        let p = top_p(&[0.1, 0.5, 0.3, 0.1], 0.75);
        // 0.5 alone < 0.75; 0.5 + 0.3 = 0.8 >= 0.75 -> keep tokens 1 and 2
        assert!(p[0] == 0.0 && p[3] == 0.0);
        assert!((p[1] - 0.625).abs() < 1e-12);
    }

    #[test]
    fn inverse_cdf_sampling() {
        let p = [0.2, 0.5, 0.3];
        assert_eq!(sample_index(&p, 0.1), 0);
        assert_eq!(sample_index(&p, 0.6), 1);
        assert_eq!(sample_index(&p, 0.95), 2);
    }
}
