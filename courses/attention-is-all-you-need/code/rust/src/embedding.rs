//! Embeddings: token ids to vectors (chapter 05).

use crate::error::Result;
use crate::matrix::{Matrix, cosine_similarity};

/// A hand-made 4-feature "embedding" so the geometry is readable.
/// Features: [royalty, masculine, feminine, is-a-fruit]. Real embeddings learn
/// hundreds of features that nobody named.
pub const TOY_WORDS: [(&str, [f64; 4]); 7] = [
    ("king", [0.95, 0.90, 0.05, 0.00]),
    ("queen", [0.95, 0.05, 0.90, 0.00]),
    ("man", [0.05, 0.85, 0.10, 0.05]),
    ("woman", [0.10, 0.05, 0.85, 0.05]),
    ("prince", [0.75, 0.85, 0.05, 0.00]),
    ("apple", [0.00, 0.00, 0.00, 0.95]),
    ("mango", [0.00, 0.00, 0.00, 0.90]),
];

/// The toy table as a `7 x 4` matrix (row `i` = word `i` of [`TOY_WORDS`]).
pub fn toy_table() -> Matrix {
    Matrix::from_rows(&TOY_WORDS.map(|(_, v)| v))
}

/// The word whose vector has the highest cosine similarity to `query`, skipping
/// the words in `exclude`.
///
/// # Errors
/// Only for zero vectors (cosine similarity undefined).
pub fn nearest(query: &[f64], exclude: &[&str]) -> Result<(&'static str, f64)> {
    let mut best = ("", f64::NEG_INFINITY);
    for (word, v) in TOY_WORDS {
        if exclude.contains(&word) {
            continue;
        }
        let c = cosine_similarity(query, &v)?;
        if c > best.1 {
            best = (word, c);
        }
    }
    Ok(best)
}

// ANCHOR: one_hot
/// A one-hot row vector: all zeros except a 1 at `id`.
/// `one_hot(id) @ E` picks row `id` of `E`: an embedding lookup is a matmul with a
/// one-hot vector, done the cheap way.
pub fn one_hot(id: usize, vocab: usize) -> Matrix {
    Matrix::from_fn(1, vocab, |_, c| if c == id { 1.0 } else { 0.0 })
}
// ANCHOR_END: one_hot

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn king_minus_man_plus_woman_is_closest_to_queen() {
        let v = |w: &str| TOY_WORDS.iter().find(|(n, _)| *n == w).unwrap().1;
        let q: Vec<f64> = (0..4)
            .map(|i| v("king")[i] - v("man")[i] + v("woman")[i])
            .collect();
        let (word, _) = nearest(&q, &["king", "man", "woman"]).unwrap();
        assert_eq!(word, "queen");
    }

    #[test]
    fn one_hot_times_table_is_a_row_lookup() {
        let table = toy_table();
        let looked_up = one_hot(5, 7).matmul(&table).unwrap();
        assert_eq!(looked_up, table.gather_rows(&[5]).unwrap());
    }
}
