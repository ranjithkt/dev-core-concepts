//! Sinusoidal positional encoding (paper section 3.5).
//!
//! `PE(pos, 2i)   = sin(pos / 10000^(2i / d_model))`
//! `PE(pos, 2i+1) = cos(pos / 10000^(2i / d_model))`

use crate::error::{Result, invalid};
use crate::matrix::Matrix;

/// The angular frequency of dimension pair `i`: `1 / 10000^(2i / d_model)`.
pub fn frequency(i: usize, d_model: usize) -> f64 {
    1.0 / 10000f64.powf(2.0 * i as f64 / d_model as f64)
}

// ANCHOR: sinusoidal
/// The `max_len x d_model` table of positional encodings. Row `pos` is added to the
/// embedding of the token at position `pos`.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when `d_model` is odd (sin/cos come in pairs).
pub fn sinusoidal(max_len: usize, d_model: usize) -> Result<Matrix> {
    if d_model % 2 != 0 {
        return Err(invalid(
            "d_model",
            format!("{d_model} must be even: dimensions come in sin/cos pairs"),
        ));
    }
    Ok(Matrix::from_fn(max_len, d_model, |pos, dim| {
        let angle = pos as f64 * frequency(dim / 2, d_model);
        if dim % 2 == 0 {
            angle.sin()
        } else {
            angle.cos()
        }
    }))
}
// ANCHOR_END: sinusoidal

// ANCHOR: shift_operator
/// The matrix `M_k` with `PE(pos + k) = PE(pos) @ M_k` for *every* `pos`.
///
/// This is the paper's claim that "for any fixed offset k, PE_{pos+k} can be
/// represented as a linear function of PE_pos". Each (sin, cos) pair is rotated by the
/// angle `k * frequency`, using the angle-addition formulas:
/// `sin(a + b) = sin a cos b + cos a sin b`, `cos(a + b) = cos a cos b - sin a sin b`.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when `d_model` is odd.
pub fn shift_operator(k: usize, d_model: usize) -> Result<Matrix> {
    if d_model % 2 != 0 {
        return Err(invalid("d_model", format!("{d_model} must be even")));
    }
    let mut m = vec![0.0; d_model * d_model];
    for i in 0..d_model / 2 {
        let theta = k as f64 * frequency(i, d_model);
        let (s, c) = (2 * i, 2 * i + 1);
        // Row-vector convention: new_sin = sin*cos(theta) + cos*sin(theta)
        //                        new_cos = -sin*sin(theta) + cos*cos(theta)
        m[s * d_model + s] = theta.cos();
        m[c * d_model + s] = theta.sin();
        m[s * d_model + c] = -theta.sin();
        m[c * d_model + c] = theta.cos();
    }
    Matrix::new(d_model, d_model, m)
}
// ANCHOR_END: shift_operator

/// Wavelength of dimension pair `i`: `2 * pi / frequency`. Goes from `2 pi` (i = 0) up
/// towards `10000 * 2 pi` (the last pair), a geometric progression.
pub fn wavelength(i: usize, d_model: usize) -> f64 {
    2.0 * std::f64::consts::PI / frequency(i, d_model)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn position_zero_is_sin0_cos0_repeated() {
        let pe = sinusoidal(1, 6).unwrap();
        assert_eq!(pe.row(0), &[0.0, 1.0, 0.0, 1.0, 0.0, 1.0]);
    }

    #[test]
    fn first_pair_is_sin_and_cos_of_the_position_itself() {
        let pe = sinusoidal(4, 8).unwrap();
        assert!((pe.get(3, 0) - 3f64.sin()).abs() < 1e-12);
        assert!((pe.get(3, 1) - 3f64.cos()).abs() < 1e-12);
    }

    #[test]
    fn shift_operator_moves_every_position_by_k() {
        let d = 8;
        let pe = sinusoidal(40, d).unwrap();
        for k in [1, 5, 13] {
            let m = shift_operator(k, d).unwrap();
            for pos in [0, 3, 17, 26] {
                let here = pe.slice_rows(pos, pos + 1).unwrap();
                let there = pe.slice_rows(pos + k, pos + k + 1).unwrap();
                let moved = here.matmul(&m).unwrap();
                assert!(
                    moved.max_abs_diff(&there).unwrap() < 1e-9,
                    "k = {k}, pos = {pos}"
                );
            }
        }
    }

    #[test]
    fn wavelengths_run_from_2pi_towards_10000_2pi() {
        let d = 512;
        assert!((wavelength(0, d) - 2.0 * std::f64::consts::PI).abs() < 1e-9);
        let last = wavelength(d / 2 - 1, d);
        assert!(
            last < 10000.0 * 2.0 * std::f64::consts::PI
                && last > 9000.0 * 2.0 * std::f64::consts::PI
        );
    }

    #[test]
    fn odd_widths_are_rejected() {
        assert!(sinusoidal(3, 5).is_err());
    }
}
