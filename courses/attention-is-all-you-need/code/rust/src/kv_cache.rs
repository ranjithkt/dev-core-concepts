//! The KV cache: why generating token 1000 does not redo the work for tokens 1-999
//! (chapter 21).

use crate::attention::scaled_dot_product_attention;
use crate::error::Result;
use crate::mask::Mask;
use crate::matrix::Matrix;

/// Causal self-attention over the whole sequence at once (the training-time way).
///
/// # Errors
/// [`crate::Error::Shape`] on mismatched weights.
pub fn causal_self_attention(
    x: &Matrix,
    w_q: &Matrix,
    w_k: &Matrix,
    w_v: &Matrix,
) -> Result<Matrix> {
    let (q, k, v) = (x.matmul(w_q)?, x.matmul(w_k)?, x.matmul(w_v)?);
    Ok(scaled_dot_product_attention(&q, &k, &v, Some(&Mask::causal(x.rows())))?.output)
}

/// Keys and values of every token seen so far.
#[derive(Clone, Debug, Default)]
pub struct KvCache {
    keys: Option<Matrix>,
    values: Option<Matrix>,
}

impl KvCache {
    /// Number of cached tokens.
    pub fn len(&self) -> usize {
        self.keys.as_ref().map_or(0, Matrix::rows)
    }

    /// True when nothing is cached yet.
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
}

// ANCHOR: attend_next
/// Generation-time attention for one new token `x_t` (a `1 x d` row):
/// project only the new token, append its key and value to the cache, and let its
/// query look at everything cached. No mask is needed: the cache only holds the past.
///
/// # Errors
/// [`crate::Error::Shape`] on mismatched weights.
pub fn attend_next(
    x_t: &Matrix,
    w_q: &Matrix,
    w_k: &Matrix,
    w_v: &Matrix,
    cache: &mut KvCache,
) -> Result<Matrix> {
    let (q, k, v) = (x_t.matmul(w_q)?, x_t.matmul(w_k)?, x_t.matmul(w_v)?);
    let keys = match cache.keys.take() {
        Some(old) => Matrix::vconcat(&[old, k])?,
        None => k,
    };
    let values = match cache.values.take() {
        Some(old) => Matrix::vconcat(&[old, v])?,
        None => v,
    };
    let out = scaled_dot_product_attention(&q, &keys, &values, None)?.output;
    cache.keys = Some(keys);
    cache.values = Some(values);
    Ok(out)
}
// ANCHOR_END: attend_next

// ANCHOR: kv_bytes
/// Memory for a KV cache: 2 (keys and values) x layers x KV heads x head width x
/// tokens x bytes per number. Grows linearly with the context length.
pub fn kv_cache_bytes(
    layers: f64,
    kv_heads: f64,
    head_dim: f64,
    tokens: f64,
    bytes_per_value: f64,
) -> f64 {
    2.0 * layers * kv_heads * head_dim * tokens * bytes_per_value
}
// ANCHOR_END: kv_bytes

/// Multiply-adds spent on the K and V projections while generating `n` tokens of
/// width `d`: `(without cache, with cache)`. Without a cache, step t re-projects all t
/// tokens; with one, every token is projected once.
pub fn kv_projection_cost(n: u64, d: u64) -> (u64, u64) {
    let per_token = 2 * d * d;
    (per_token * n * (n + 1) / 2, per_token * n)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::rng::SplitMix64;

    #[test]
    fn cached_generation_equals_full_causal_attention() {
        let mut rng = SplitMix64::new(21);
        let (wq, wk, wv) = (
            rng.matrix(4, 4, 0.8),
            rng.matrix(4, 4, 0.8),
            rng.matrix(4, 4, 0.8),
        );
        let x = rng.matrix(5, 4, 1.0);
        let full = causal_self_attention(&x, &wq, &wk, &wv).unwrap();
        let mut cache = KvCache::default();
        let mut rows = Vec::new();
        for t in 0..5 {
            rows.push(
                attend_next(&x.slice_rows(t, t + 1).unwrap(), &wq, &wk, &wv, &mut cache).unwrap(),
            );
        }
        assert_eq!(cache.len(), 5);
        assert!(Matrix::vconcat(&rows).unwrap().max_abs_diff(&full).unwrap() < 1e-12);
    }

    #[test]
    fn cache_size_for_a_7b_class_model() {
        // 32 layers, 32 KV heads of width 128, 4096 tokens, 2-byte numbers -> 2 GiB
        let bytes = kv_cache_bytes(32.0, 32.0, 128.0, 4096.0, 2.0);
        assert_eq!(bytes, 2.0 * 1024.0 * 1024.0 * 1024.0);
    }

    #[test]
    fn caching_turns_quadratic_projection_work_linear() {
        let (without, with) = kv_projection_cost(1000, 512);
        assert_eq!(without / with, 1001 / 2);
    }
}
