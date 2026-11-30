//! A tiny deterministic random number generator (SplitMix64).
//!
//! The crate has no dependencies, and the course needs the *same* "random" weights
//! every run so the numbers on the pages never change. SplitMix64 is ten lines,
//! fast, and good enough for initialising toy models (not for cryptography).

use crate::matrix::Matrix;

/// SplitMix64 state.
#[derive(Clone, Debug)]
pub struct SplitMix64 {
    state: u64,
}

impl SplitMix64 {
    /// A generator seeded with `seed`; equal seeds give equal sequences.
    pub fn new(seed: u64) -> Self {
        Self { state: seed }
    }

    /// The next 64 random bits.
    pub fn next_u64(&mut self) -> u64 {
        self.state = self.state.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.state;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    /// A uniform number in `[0, 1)` built from the top 53 bits (the f64 mantissa size).
    pub fn next_f64(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 / (1u64 << 53) as f64
    }

    /// A uniform number in `[-limit, limit)`.
    pub fn symmetric(&mut self, limit: f64) -> f64 {
        (2.0 * self.next_f64() - 1.0) * limit
    }

    /// A standard normal number (mean 0, variance 1) by the Box-Muller transform.
    pub fn normal(&mut self) -> f64 {
        let u1 = self.next_f64().max(f64::MIN_POSITIVE); // avoid ln(0)
        let u2 = self.next_f64();
        (-2.0 * u1.ln()).sqrt() * (2.0 * std::f64::consts::PI * u2).cos()
    }

    /// A `rows x cols` matrix with entries uniform in `[-limit, limit)`.
    pub fn matrix(&mut self, rows: usize, cols: usize, limit: f64) -> Matrix {
        Matrix::from_fn(rows, cols, |_, _| self.symmetric(limit))
    }

    /// Xavier/Glorot uniform initialisation: `limit = sqrt(6 / (fan_in + fan_out))`,
    /// which keeps activations from growing or shrinking layer after layer.
    pub fn xavier(&mut self, fan_in: usize, fan_out: usize) -> Matrix {
        let limit = (6.0 / (fan_in + fan_out) as f64).sqrt();
        self.matrix(fan_in, fan_out, limit)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn same_seed_same_numbers_different_seed_different_numbers() {
        let a: Vec<u64> = {
            let mut r = SplitMix64::new(7);
            (0..4).map(|_| r.next_u64()).collect()
        };
        let b: Vec<u64> = {
            let mut r = SplitMix64::new(7);
            (0..4).map(|_| r.next_u64()).collect()
        };
        let c: Vec<u64> = {
            let mut r = SplitMix64::new(8);
            (0..4).map(|_| r.next_u64()).collect()
        };
        assert_eq!(a, b);
        assert_ne!(a, c);
    }

    #[test]
    fn known_first_output_for_seed_zero() {
        // Reference value of SplitMix64 seeded with 0 (published test vector).
        assert_eq!(SplitMix64::new(0).next_u64(), 0xE220_A839_7B1D_CDAF);
    }

    #[test]
    fn floats_stay_in_range() {
        let mut r = SplitMix64::new(42);
        for _ in 0..1000 {
            let x = r.symmetric(0.5);
            assert!((-0.5..0.5).contains(&x));
        }
    }
}
