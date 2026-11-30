//! Attention masks: which key positions each query position is allowed to see.

use crate::error::{Result, shape};
use crate::matrix::Matrix;

/// A boolean grid: `allows(i, j)` is true when query `i` may attend to key `j`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Mask {
    rows: usize,
    cols: usize,
    allowed: Vec<bool>,
}

impl Mask {
    // ANCHOR: causal
    /// The decoder's "no peeking at the future" mask: position `i` sees `0..=i`.
    /// Drawn as a lower-triangular grid.
    pub fn causal(n: usize) -> Mask {
        let allowed = (0..n).flat_map(|i| (0..n).map(move |j| j <= i)).collect();
        Mask {
            rows: n,
            cols: n,
            allowed,
        }
    }
    // ANCHOR_END: causal

    /// A padding mask: every query may see only the first `valid_keys` keys
    /// (the rest are `<pad>` tokens added to make a batch rectangular).
    pub fn padding(n_queries: usize, n_keys: usize, valid_keys: usize) -> Mask {
        let allowed = (0..n_queries)
            .flat_map(|_| (0..n_keys).map(move |j| j < valid_keys))
            .collect();
        Mask {
            rows: n_queries,
            cols: n_keys,
            allowed,
        }
    }

    /// Both masks must allow a pair (logical AND), for example causal plus padding.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when the grids differ in size.
    pub fn and(&self, other: &Mask) -> Result<Mask> {
        if (self.rows, self.cols) != (other.rows, other.cols) {
            return Err(shape(
                "Mask::and",
                format!(
                    "{}x{} and {}x{}",
                    self.rows, self.cols, other.rows, other.cols
                ),
            ));
        }
        let allowed = self
            .allowed
            .iter()
            .zip(&other.allowed)
            .map(|(a, b)| *a && *b)
            .collect();
        Ok(Mask {
            rows: self.rows,
            cols: self.cols,
            allowed,
        })
    }

    /// May query `i` look at key `j`?
    ///
    /// # Panics
    /// When `(i, j)` is outside the grid.
    pub fn allows(&self, i: usize, j: usize) -> bool {
        assert!(
            i < self.rows && j < self.cols,
            "({i}, {j}) outside a {}x{} mask",
            self.rows,
            self.cols
        );
        self.allowed[i * self.cols + j]
    }

    /// `(rows, cols)`.
    pub fn shape(&self) -> (usize, usize) {
        (self.rows, self.cols)
    }

    // ANCHOR: apply_mask
    /// Sets every forbidden score to `-inf`, so softmax gives it probability 0.
    /// This is the paper's "masking out (setting to -inf) all values in the input of
    /// the softmax which correspond to illegal connections" (section 3.2.3).
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when the mask and score grids differ in size.
    pub fn apply(&self, scores: &Matrix) -> Result<Matrix> {
        if scores.shape() != self.shape() {
            return Err(shape(
                "Mask::apply",
                format!("mask {:?} on scores {:?}", self.shape(), scores.shape()),
            ));
        }
        Ok(Matrix::from_fn(scores.rows(), scores.cols(), |i, j| {
            if self.allows(i, j) {
                scores.get(i, j)
            } else {
                f64::NEG_INFINITY
            }
        }))
    }
    // ANCHOR_END: apply_mask

    /// The grid as rows of 0/1 (for printing and JSON).
    pub fn to_rows(&self) -> Vec<Vec<f64>> {
        (0..self.rows)
            .map(|i| {
                (0..self.cols)
                    .map(|j| if self.allows(i, j) { 1.0 } else { 0.0 })
                    .collect()
            })
            .collect()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn causal_mask_is_lower_triangular() {
        let m = Mask::causal(3);
        assert_eq!(
            m.to_rows(),
            vec![
                vec![1.0, 0.0, 0.0],
                vec![1.0, 1.0, 0.0],
                vec![1.0, 1.0, 1.0]
            ]
        );
    }

    #[test]
    fn padding_hides_trailing_keys_for_every_query() {
        let m = Mask::padding(2, 4, 3);
        assert!(m.allows(1, 2));
        assert!(!m.allows(0, 3));
    }

    #[test]
    fn apply_puts_minus_infinity_on_forbidden_cells_only() {
        let s = Matrix::from_rows(&[[1.0, 2.0], [3.0, 4.0]]);
        let masked = Mask::causal(2).apply(&s).unwrap();
        assert_eq!(masked.get(0, 1), f64::NEG_INFINITY);
        assert_eq!(masked.get(1, 0), 3.0);
    }

    #[test]
    fn and_combines_causal_and_padding() {
        let both = Mask::causal(3).and(&Mask::padding(3, 3, 2)).unwrap();
        assert!(
            !both.allows(2, 2),
            "padding forbids key 2 even though causal allows it"
        );
        assert!(both.allows(2, 1));
    }
}
