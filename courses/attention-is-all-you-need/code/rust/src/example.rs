//! The running example used from chapter 02 to chapter 10: the three-token sentence
//! "the cat sat" with hand-picked 4-number embeddings and hand-picked projection
//! matrices, small enough to multiply out on paper.

use crate::matrix::Matrix;

/// The tokens of the running example.
pub const TOKENS: [&str; 3] = ["the", "cat", "sat"];

// ANCHOR: running_example
/// X: one row per token, `d_model = 4` features each.
pub fn x() -> Matrix {
    Matrix::from_rows(&[
        [1.0, 0.0, 1.0, 0.0], // the
        [0.0, 2.0, 0.0, 1.0], // cat
        [1.0, 1.0, 1.0, 1.0], // sat
    ])
}

/// W_Q: turns each token into a query, "what am I looking for?" (4 -> d_k = 2).
pub fn w_q() -> Matrix {
    Matrix::from_rows(&[[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.0, 1.0]])
}

/// W_K: turns each token into a key, "what do I offer?" (4 -> d_k = 2).
pub fn w_k() -> Matrix {
    Matrix::from_rows(&[[0.0, 1.0], [1.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
}

/// W_V: turns each token into a value, "what do I hand over?" (4 -> d_v = 2).
pub fn w_v() -> Matrix {
    Matrix::from_rows(&[[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.0, 0.0]])
}
// ANCHOR_END: running_example

/// A second head for chapter 09, with different (equally hand-picked) projections.
pub fn second_head() -> (Matrix, Matrix, Matrix) {
    (
        Matrix::from_rows(&[[0.0, 1.0], [1.0, 0.0], [0.0, 0.0], [1.0, 1.0]]),
        Matrix::from_rows(&[[1.0, 1.0], [0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]),
        Matrix::from_rows(&[[0.0, 1.0], [1.0, 0.0], [0.0, 1.0], [1.0, 0.0]]),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn projections_by_hand() {
        // the = [1,0,1,0] -> q = [1+1, 0] = [2, 0]
        let q = x().matmul(&w_q()).unwrap();
        assert_eq!(q, Matrix::from_rows(&[[2.0, 0.0], [0.0, 3.0], [2.0, 2.0]]));
        let k = x().matmul(&w_k()).unwrap();
        assert_eq!(k, Matrix::from_rows(&[[0.0, 2.0], [3.0, 0.0], [2.0, 2.0]]));
        let v = x().matmul(&w_v()).unwrap();
        assert_eq!(v, Matrix::from_rows(&[[2.0, 0.0], [0.0, 2.0], [2.0, 1.0]]));
    }
}
