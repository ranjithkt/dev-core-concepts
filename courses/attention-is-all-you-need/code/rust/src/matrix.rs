//! A tiny row-major matrix of `f64`: just enough linear algebra for a Transformer.
//!
//! Real frameworks use n-dimensional tensors (batch x heads x sequence x features) on
//! GPUs in f32 or bf16. We use 2-D `f64` matrices so every number can be printed,
//! checked by hand, and compared exactly with PyTorch running in float64.
//!
//! Convention used everywhere in the course (and in the paper): **one row per token**.
//! A sentence of `n` tokens with `d` features each is an `n x d` matrix.

use crate::error::{Error, Result, shape};

/// A dense `rows x cols` matrix stored row by row.
#[derive(Clone, Debug, PartialEq)]
pub struct Matrix {
    rows: usize,
    cols: usize,
    /// Row-major storage: element `(r, c)` lives at `r * cols + c`.
    data: Vec<f64>,
}

impl Matrix {
    /// Wraps `data` (row-major) as a `rows x cols` matrix.
    ///
    /// # Errors
    /// [`Error::Shape`] when `data.len() != rows * cols`.
    pub fn new(rows: usize, cols: usize, data: Vec<f64>) -> Result<Self> {
        if rows * cols != data.len() {
            return Err(shape(
                "Matrix::new",
                format!(
                    "{rows}x{cols} needs {} values, got {}",
                    rows * cols,
                    data.len()
                ),
            ));
        }
        Ok(Self { rows, cols, data })
    }

    /// Builds a matrix from fixed-size rows.
    ///
    /// The const generic `C` makes ragged rows a *compile* error, so this cannot fail.
    pub fn from_rows<const C: usize>(rows: &[[f64; C]]) -> Self {
        Self {
            rows: rows.len(),
            cols: C,
            data: rows.iter().flatten().copied().collect(),
        }
    }

    /// A `rows x cols` matrix of zeros.
    pub fn zeros(rows: usize, cols: usize) -> Self {
        Self {
            rows,
            cols,
            data: vec![0.0; rows * cols],
        }
    }

    /// A matrix whose entry `(r, c)` is `f(r, c)`.
    pub fn from_fn(rows: usize, cols: usize, mut f: impl FnMut(usize, usize) -> f64) -> Self {
        let mut data = Vec::with_capacity(rows * cols);
        for r in 0..rows {
            for c in 0..cols {
                data.push(f(r, c));
            }
        }
        Self { rows, cols, data }
    }

    /// The `n x n` identity matrix.
    pub fn identity(n: usize) -> Self {
        Self::from_fn(n, n, |r, c| if r == c { 1.0 } else { 0.0 })
    }

    /// Number of rows (tokens, in our convention).
    pub fn rows(&self) -> usize {
        self.rows
    }

    /// Number of columns (features).
    pub fn cols(&self) -> usize {
        self.cols
    }

    /// `(rows, cols)`.
    pub fn shape(&self) -> (usize, usize) {
        (self.rows, self.cols)
    }

    /// Entry `(r, c)`.
    ///
    /// # Panics
    /// When `r` or `c` is out of range, exactly like slice indexing.
    pub fn get(&self, r: usize, c: usize) -> f64 {
        assert!(
            r < self.rows && c < self.cols,
            "index ({r}, {c}) out of range for {}x{}",
            self.rows,
            self.cols
        );
        self.data[r * self.cols + c]
    }

    /// Row `r` as a slice.
    ///
    /// # Panics
    /// When `r` is out of range.
    pub fn row(&self, r: usize) -> &[f64] {
        assert!(r < self.rows, "row {r} out of range for {} rows", self.rows);
        &self.data[r * self.cols..(r + 1) * self.cols]
    }

    /// All entries, row-major.
    pub fn as_slice(&self) -> &[f64] {
        &self.data
    }

    /// Copies the matrix into nested vectors (handy for printing and JSON).
    pub fn to_rows(&self) -> Vec<Vec<f64>> {
        (0..self.rows).map(|r| self.row(r).to_vec()).collect()
    }

    /// The transpose: rows become columns. Written `Kᵀ` in the paper.
    pub fn transpose(&self) -> Matrix {
        Matrix::from_fn(self.cols, self.rows, |r, c| self.get(c, r))
    }

    // ANCHOR: matmul
    /// Matrix product `self @ rhs`: (n x m) @ (m x p) = (n x p).
    ///
    /// Entry (i, j) is the dot product of row i of `self` with column j of `rhs`,
    /// so one matmul is really n * p dot products done in one go.
    pub fn matmul(&self, rhs: &Matrix) -> Result<Matrix> {
        if self.cols != rhs.rows {
            return Err(shape(
                "matmul",
                format!(
                    "({}x{}) @ ({}x{}): inner sizes {} and {} differ",
                    self.rows, self.cols, rhs.rows, rhs.cols, self.cols, rhs.rows
                ),
            ));
        }
        Ok(Matrix::from_fn(self.rows, rhs.cols, |i, j| {
            (0..self.cols).map(|k| self.get(i, k) * rhs.get(k, j)).sum()
        }))
    }
    // ANCHOR_END: matmul

    /// Element-wise sum of two same-shaped matrices (used by residual connections).
    ///
    /// # Errors
    /// [`Error::Shape`] when the shapes differ.
    pub fn add(&self, rhs: &Matrix) -> Result<Matrix> {
        if self.shape() != rhs.shape() {
            return Err(shape(
                "add",
                format!("{:?} + {:?}", self.shape(), rhs.shape()),
            ));
        }
        let data = self
            .data
            .iter()
            .zip(&rhs.data)
            .map(|(a, b)| a + b)
            .collect();
        Ok(Matrix {
            rows: self.rows,
            cols: self.cols,
            data,
        })
    }

    /// Adds `bias` to every row ("broadcasting", in NumPy and PyTorch speak).
    ///
    /// # Errors
    /// [`Error::Shape`] when `bias.len() != cols`.
    pub fn add_row(&self, bias: &[f64]) -> Result<Matrix> {
        if bias.len() != self.cols {
            return Err(shape(
                "add_row",
                format!("bias of length {} for {} columns", bias.len(), self.cols),
            ));
        }
        Ok(Matrix::from_fn(self.rows, self.cols, |r, c| {
            self.get(r, c) + bias[c]
        }))
    }

    /// Multiplies every entry by `s`.
    pub fn scale(&self, s: f64) -> Matrix {
        self.map(|x| x * s)
    }

    /// Applies `f` to every entry.
    pub fn map(&self, f: impl Fn(f64) -> f64) -> Matrix {
        Matrix {
            rows: self.rows,
            cols: self.cols,
            data: self.data.iter().map(|&x| f(x)).collect(),
        }
    }

    /// Columns `start..end` (used to split one big projection into attention heads).
    ///
    /// # Errors
    /// [`Error::Shape`] when the range is empty or past the last column.
    pub fn select_cols(&self, start: usize, end: usize) -> Result<Matrix> {
        if start >= end || end > self.cols {
            return Err(shape(
                "select_cols",
                format!("columns {start}..{end} of a {}-column matrix", self.cols),
            ));
        }
        Ok(Matrix::from_fn(self.rows, end - start, |r, c| {
            self.get(r, start + c)
        }))
    }

    /// Rows `start..end`.
    ///
    /// # Errors
    /// [`Error::Shape`] when the range is empty or past the last row.
    pub fn slice_rows(&self, start: usize, end: usize) -> Result<Matrix> {
        if start >= end || end > self.rows {
            return Err(shape(
                "slice_rows",
                format!("rows {start}..{end} of a {}-row matrix", self.rows),
            ));
        }
        Ok(Matrix {
            rows: end - start,
            cols: self.cols,
            data: self.data[start * self.cols..end * self.cols].to_vec(),
        })
    }

    /// Glues matrices side by side: the `Concat(head_1, ..., head_h)` of the paper.
    ///
    /// # Errors
    /// [`Error::Shape`] when `parts` is empty or the row counts differ.
    pub fn hconcat(parts: &[Matrix]) -> Result<Matrix> {
        let first = parts
            .first()
            .ok_or_else(|| shape("hconcat", "nothing to concatenate"))?;
        if let Some(bad) = parts.iter().find(|p| p.rows != first.rows) {
            return Err(shape(
                "hconcat",
                format!("row counts {} and {} differ", first.rows, bad.rows),
            ));
        }
        let cols = parts.iter().map(|p| p.cols).sum();
        let mut data = Vec::with_capacity(first.rows * cols);
        for r in 0..first.rows {
            for p in parts {
                data.extend_from_slice(p.row(r));
            }
        }
        Ok(Matrix {
            rows: first.rows,
            cols,
            data,
        })
    }

    /// Stacks matrices on top of each other (used to grow a KV cache).
    ///
    /// # Errors
    /// [`Error::Shape`] when `parts` is empty or the column counts differ.
    pub fn vconcat(parts: &[Matrix]) -> Result<Matrix> {
        let first = parts
            .first()
            .ok_or_else(|| shape("vconcat", "nothing to stack"))?;
        if let Some(bad) = parts.iter().find(|p| p.cols != first.cols) {
            return Err(shape(
                "vconcat",
                format!("column counts {} and {} differ", first.cols, bad.cols),
            ));
        }
        let data: Vec<f64> = parts.iter().flat_map(|p| p.data.iter().copied()).collect();
        Ok(Matrix {
            rows: data.len() / first.cols.max(1),
            cols: first.cols,
            data,
        })
    }

    // ANCHOR: gather_rows
    /// Picks rows by index: an embedding lookup is exactly this.
    ///
    /// # Errors
    /// [`Error::TokenOutOfRange`] when an id is not a row of the table.
    pub fn gather_rows(&self, ids: &[usize]) -> Result<Matrix> {
        let mut data = Vec::with_capacity(ids.len() * self.cols);
        for &id in ids {
            if id >= self.rows {
                return Err(Error::TokenOutOfRange {
                    token: id,
                    vocab: self.rows,
                });
            }
            data.extend_from_slice(self.row(id));
        }
        Ok(Matrix {
            rows: ids.len(),
            cols: self.cols,
            data,
        })
    }
    // ANCHOR_END: gather_rows

    /// Largest absolute element-wise difference (for tests and cross-checks).
    ///
    /// # Errors
    /// [`Error::Shape`] when the shapes differ.
    pub fn max_abs_diff(&self, other: &Matrix) -> Result<f64> {
        if self.shape() != other.shape() {
            return Err(shape(
                "max_abs_diff",
                format!("{:?} vs {:?}", self.shape(), other.shape()),
            ));
        }
        Ok(self
            .data
            .iter()
            .zip(&other.data)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0, f64::max))
    }
}

// ANCHOR: dot
/// The dot product: multiply matching entries, add them up.
/// Big when two vectors point the same way, zero when they are unrelated (orthogonal),
/// negative when they point in opposite directions.
pub fn dot(a: &[f64], b: &[f64]) -> Result<f64> {
    if a.len() != b.len() {
        return Err(shape(
            "dot",
            format!("lengths {} and {} differ", a.len(), b.len()),
        ));
    }
    Ok(a.iter().zip(b).map(|(x, y)| x * y).sum())
}
// ANCHOR_END: dot

/// Euclidean length `sqrt(a · a)`.
pub fn norm(a: &[f64]) -> f64 {
    a.iter().map(|x| x * x).sum::<f64>().sqrt()
}

/// Cosine similarity: the dot product of the two vectors scaled to length 1.
///
/// # Errors
/// [`Error::Shape`] on different lengths; [`Error::InvalidArgument`] for a zero vector.
pub fn cosine_similarity(a: &[f64], b: &[f64]) -> Result<f64> {
    let (na, nb) = (norm(a), norm(b));
    if na == 0.0 || nb == 0.0 {
        return Err(crate::error::invalid(
            "vector",
            "cosine similarity of a zero vector is undefined",
        ));
    }
    Ok(dot(a, b)? / (na * nb))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn matmul_matches_the_textbook_2x2_example() {
        let a = Matrix::from_rows(&[[1.0, 2.0], [3.0, 4.0]]);
        let b = Matrix::from_rows(&[[5.0, 6.0], [7.0, 8.0]]);
        // 1*5+2*7=19, 1*6+2*8=22, 3*5+4*7=43, 3*6+4*8=50
        assert_eq!(
            a.matmul(&b).unwrap(),
            Matrix::from_rows(&[[19.0, 22.0], [43.0, 50.0]])
        );
    }

    #[test]
    fn matmul_rejects_mismatched_inner_sizes() {
        let a = Matrix::zeros(2, 3);
        let b = Matrix::zeros(4, 5);
        assert!(matches!(
            a.matmul(&b),
            Err(Error::Shape { op: "matmul", .. })
        ));
    }

    #[test]
    fn transpose_swaps_rows_and_columns() {
        let a = Matrix::from_rows(&[[1.0, 2.0, 3.0]]);
        assert_eq!(a.transpose(), Matrix::from_rows(&[[1.0], [2.0], [3.0]]));
    }

    #[test]
    fn hconcat_then_select_cols_round_trips() {
        let a = Matrix::from_rows(&[[1.0, 2.0], [3.0, 4.0]]);
        let b = Matrix::from_rows(&[[5.0], [6.0]]);
        let ab = Matrix::hconcat(&[a.clone(), b.clone()]).unwrap();
        assert_eq!(ab, Matrix::from_rows(&[[1.0, 2.0, 5.0], [3.0, 4.0, 6.0]]));
        assert_eq!(ab.select_cols(0, 2).unwrap(), a);
        assert_eq!(ab.select_cols(2, 3).unwrap(), b);
    }

    #[test]
    fn gather_rows_is_a_lookup_and_rejects_unknown_ids() {
        let table = Matrix::from_rows(&[[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]]);
        assert_eq!(
            table.gather_rows(&[2, 0]).unwrap(),
            Matrix::from_rows(&[[2.0, 2.0], [0.0, 0.0]])
        );
        assert_eq!(
            table.gather_rows(&[3]),
            Err(Error::TokenOutOfRange { token: 3, vocab: 3 })
        );
    }

    #[test]
    fn dot_and_cosine_follow_geometry() {
        assert_eq!(dot(&[1.0, 0.0], &[0.0, 1.0]).unwrap(), 0.0);
        let c = cosine_similarity(&[1.0, 1.0], &[2.0, 2.0]).unwrap();
        assert!((c - 1.0).abs() < 1e-12);
        let opposite = cosine_similarity(&[1.0, 0.0], &[-3.0, 0.0]).unwrap();
        assert!((opposite + 1.0).abs() < 1e-12);
    }
}
