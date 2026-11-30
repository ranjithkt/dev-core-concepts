//! Neural networks and learning, from one neuron to a tiny two-layer network with
//! hand-written backpropagation (chapter 03).

use crate::error::{Result, invalid};
use crate::matrix::Matrix;
use crate::rng::SplitMix64;

/// One step of fitting `y = w x + b` by gradient descent on mean squared error.
/// Returns the new `(w, b)` and the loss *before* the step.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when `xs` and `ys` differ in length or are empty.
pub fn line_fit_step(w: f64, b: f64, xs: &[f64], ys: &[f64], lr: f64) -> Result<(f64, f64, f64)> {
    if xs.len() != ys.len() || xs.is_empty() {
        return Err(invalid(
            "data",
            format!("{} inputs and {} targets", xs.len(), ys.len()),
        ));
    }
    let n = xs.len() as f64;
    // ANCHOR: line_fit_step
    // loss = mean((w x + b - y)^2); its slopes with respect to w and b:
    let mut loss = 0.0;
    let (mut dw, mut db) = (0.0, 0.0);
    for (&x, &y) in xs.iter().zip(ys) {
        let err = w * x + b - y;
        loss += err * err / n;
        dw += 2.0 * err * x / n;
        db += 2.0 * err / n;
    }
    // Walk downhill: move each parameter against its slope.
    Ok((w - lr * dw, b - lr * db, loss))
    // ANCHOR_END: line_fit_step
}

/// The logistic sigmoid `1 / (1 + e^-x)`: squashes any number into (0, 1).
pub fn sigmoid(x: f64) -> f64 {
    1.0 / (1.0 + (-x).exp())
}

/// A 2-layer network: `p = sigmoid(tanh(X W1 + b1) W2 + b2)`.
#[derive(Clone, Debug, PartialEq)]
pub struct TinyMlp {
    /// inputs x hidden
    pub w1: Matrix,
    /// hidden
    pub b1: Vec<f64>,
    /// hidden x 1
    pub w2: Matrix,
    /// output bias
    pub b2: f64,
}

/// Gradients of the loss with respect to every parameter of [`TinyMlp`].
#[derive(Clone, Debug, PartialEq)]
pub struct MlpGrads {
    /// dL/dW1
    pub w1: Matrix,
    /// dL/db1
    pub b1: Vec<f64>,
    /// dL/dW2
    pub w2: Matrix,
    /// dL/db2
    pub b2: f64,
}

/// The four XOR examples: inputs and targets.
pub fn xor_data() -> (Matrix, Vec<f64>) {
    (
        Matrix::from_rows(&[[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]),
        vec![0.0, 1.0, 1.0, 0.0],
    )
}

impl TinyMlp {
    /// Random (Xavier) weights, zero biases.
    pub fn random(inputs: usize, hidden: usize, seed: u64) -> Self {
        let mut rng = SplitMix64::new(seed);
        Self {
            w1: rng.xavier(inputs, hidden),
            b1: vec![0.0; hidden],
            w2: rng.xavier(hidden, 1),
            b2: 0.0,
        }
    }

    /// Hidden activations `h` and output probabilities `p`, one row per example.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `x` does not have `w1.rows()` columns.
    pub fn forward(&self, x: &Matrix) -> Result<(Matrix, Vec<f64>)> {
        let h = x.matmul(&self.w1)?.add_row(&self.b1)?.map(f64::tanh);
        let z = h.matmul(&self.w2)?;
        let p = (0..z.rows())
            .map(|r| sigmoid(z.get(r, 0) + self.b2))
            .collect();
        Ok((h, p))
    }

    /// Mean binary cross-entropy `-mean(y log p + (1 - y) log(1 - p))`.
    ///
    /// # Errors
    /// See [`TinyMlp::forward`].
    pub fn loss(&self, x: &Matrix, y: &[f64]) -> Result<f64> {
        let (_, p) = self.forward(x)?;
        Ok(-p
            .iter()
            .zip(y)
            .map(|(p, y)| y * p.ln() + (1.0 - y) * (1.0 - p).ln())
            .sum::<f64>()
            / y.len() as f64)
    }

    // ANCHOR: backprop
    /// Backpropagation written out by hand: the chain rule, applied from the loss back
    /// to every weight. PyTorch's `loss.backward()` computes exactly these numbers.
    ///
    /// # Errors
    /// See [`TinyMlp::forward`].
    pub fn gradients(&self, x: &Matrix, y: &[f64]) -> Result<MlpGrads> {
        let n = y.len() as f64;
        let (h, p) = self.forward(x)?;
        // Sigmoid + binary cross-entropy have a famously simple joint slope: (p - y).
        let dz2 = Matrix::new(
            p.len(),
            1,
            p.iter().zip(y).map(|(p, y)| (p - y) / n).collect(),
        )?;
        let w2 = h.transpose().matmul(&dz2)?; // dL/dW2 = hᵀ dz2
        let b2 = dz2.as_slice().iter().sum(); // dL/db2 = sum of dz2
        let dh = dz2.matmul(&self.w2.transpose())?; // send the error back through W2
        // tanh'(z) = 1 - tanh(z)^2 = 1 - h^2
        let dz1 = Matrix::from_fn(h.rows(), h.cols(), |r, c| {
            dh.get(r, c) * (1.0 - h.get(r, c).powi(2))
        });
        let w1 = x.transpose().matmul(&dz1)?; // dL/dW1 = Xᵀ dz1
        let b1 = (0..dz1.cols())
            .map(|c| (0..dz1.rows()).map(|r| dz1.get(r, c)).sum())
            .collect();
        Ok(MlpGrads { w1, b1, w2, b2 })
    }
    // ANCHOR_END: backprop

    /// One gradient-descent step: every parameter moves `lr` times its gradient downhill.
    ///
    /// # Errors
    /// See [`TinyMlp::forward`].
    pub fn step(&mut self, x: &Matrix, y: &[f64], lr: f64) -> Result<()> {
        let g = self.gradients(x, y)?;
        self.w1 = self.w1.add(&g.w1.scale(-lr))?;
        self.b1 = self.b1.iter().zip(&g.b1).map(|(b, d)| b - lr * d).collect();
        self.w2 = self.w2.add(&g.w2.scale(-lr))?;
        self.b2 -= lr * g.b2;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn line_fit_walks_to_the_true_line() {
        let xs = [0.0, 1.0, 2.0, 3.0];
        let ys: Vec<f64> = xs.iter().map(|x| 2.0 * x + 1.0).collect();
        let (mut w, mut b) = (0.0, 0.0);
        for _ in 0..2000 {
            let (nw, nb, _) = line_fit_step(w, b, &xs, &ys, 0.05).unwrap();
            w = nw;
            b = nb;
        }
        assert!(
            (w - 2.0).abs() < 1e-6 && (b - 1.0).abs() < 1e-6,
            "w = {w}, b = {b}"
        );
    }

    #[test]
    fn gradients_match_finite_differences() {
        // Independent check of backprop: nudge one weight, watch the loss move.
        let (x, y) = xor_data();
        let net = TinyMlp::random(2, 4, 11);
        let g = net.gradients(&x, &y).unwrap();
        let eps = 1e-6;
        let mut up = net.clone();
        up.w1 = Matrix::from_fn(2, 4, |r, c| {
            net.w1.get(r, c) + if (r, c) == (1, 2) { eps } else { 0.0 }
        });
        let mut down = net.clone();
        down.w1 = Matrix::from_fn(2, 4, |r, c| {
            net.w1.get(r, c) - if (r, c) == (1, 2) { eps } else { 0.0 }
        });
        let numeric = (up.loss(&x, &y).unwrap() - down.loss(&x, &y).unwrap()) / (2.0 * eps);
        assert!(
            (numeric - g.w1.get(1, 2)).abs() < 1e-8,
            "numeric {numeric} vs backprop {}",
            g.w1.get(1, 2)
        );
        let mut up_b2 = net.clone();
        up_b2.b2 += eps;
        let mut down_b2 = net.clone();
        down_b2.b2 -= eps;
        let numeric_b2 =
            (up_b2.loss(&x, &y).unwrap() - down_b2.loss(&x, &y).unwrap()) / (2.0 * eps);
        assert!((numeric_b2 - g.b2).abs() < 1e-8);
    }

    #[test]
    fn training_learns_xor() {
        let (x, y) = xor_data();
        let mut net = TinyMlp::random(2, 4, 11);
        let before = net.loss(&x, &y).unwrap();
        for _ in 0..3000 {
            net.step(&x, &y, 0.5).unwrap();
        }
        let (_, p) = net.forward(&x).unwrap();
        assert!(net.loss(&x, &y).unwrap() < before / 10.0);
        for (p, y) in p.iter().zip(&y) {
            assert!((p - y).abs() < 0.2, "prediction {p} for target {y}");
        }
    }
}
