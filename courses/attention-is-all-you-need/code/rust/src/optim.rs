//! Optimizers: how a gradient becomes a weight update (chapter 15, section 5.3).

use crate::error::{Result, invalid};

fn check(params: &[f64], grads: &[f64]) -> Result<()> {
    if params.len() != grads.len() {
        return Err(invalid(
            "gradients",
            format!("{} gradients for {} parameters", grads.len(), params.len()),
        ));
    }
    Ok(())
}

/// Plain stochastic gradient descent: `p -= lr * g`.
///
/// # Errors
/// [`crate::Error::InvalidArgument`] when the slices differ in length.
pub fn sgd_step(params: &mut [f64], grads: &[f64], lr: f64) -> Result<()> {
    check(params, grads)?;
    for (p, g) in params.iter_mut().zip(grads) {
        *p -= lr * g;
    }
    Ok(())
}

/// SGD with momentum (PyTorch convention): `v = mu v + g; p -= lr v`.
#[derive(Clone, Debug)]
pub struct Momentum {
    lr: f64,
    mu: f64,
    velocity: Vec<f64>,
}

impl Momentum {
    /// A momentum optimizer for `n` parameters.
    pub fn new(n: usize, lr: f64, mu: f64) -> Self {
        Self {
            lr,
            mu,
            velocity: vec![0.0; n],
        }
    }

    /// One update.
    ///
    /// # Errors
    /// [`crate::Error::InvalidArgument`] when the slices do not match the optimizer.
    pub fn step(&mut self, params: &mut [f64], grads: &[f64]) -> Result<()> {
        check(params, grads)?;
        check(params, &self.velocity)?;
        for ((p, g), v) in params.iter_mut().zip(grads).zip(&mut self.velocity) {
            *v = self.mu * *v + g;
            *p -= self.lr * *v;
        }
        Ok(())
    }
}

/// Adam (Kingma and Ba, 2015), the optimizer of section 5.3.
#[derive(Clone, Debug)]
pub struct Adam {
    /// Learning rate (the paper changes it every step, equation 3).
    pub lr: f64,
    beta1: f64,
    beta2: f64,
    eps: f64,
    m: Vec<f64>,
    v: Vec<f64>,
    t: i32,
}

impl Adam {
    /// Adam for `n` parameters. The paper: `beta1 = 0.9, beta2 = 0.98, eps = 1e-9`.
    pub fn new(n: usize, lr: f64, beta1: f64, beta2: f64, eps: f64) -> Self {
        Self {
            lr,
            beta1,
            beta2,
            eps,
            m: vec![0.0; n],
            v: vec![0.0; n],
            t: 0,
        }
    }

    /// The paper's settings with learning rate `lr`.
    pub fn paper(n: usize, lr: f64) -> Self {
        Self::new(n, lr, 0.9, 0.98, 1e-9)
    }

    // ANCHOR: adam_step
    /// One Adam update for every parameter.
    ///
    /// * `m`: running average of gradients ("which way, on average?")
    /// * `v`: running average of squared gradients ("how big, usually?")
    /// * both start at 0, so early averages are too small: divide by `1 - beta^t`
    ///   ("bias correction")
    /// * step = `lr * m_hat / (sqrt(v_hat) + eps)`: roughly `lr` in size for every
    ///   parameter, whatever the scale of its gradient.
    ///
    /// # Errors
    /// [`crate::Error::InvalidArgument`] when the slices do not match the optimizer.
    pub fn step(&mut self, params: &mut [f64], grads: &[f64]) -> Result<()> {
        check(params, grads)?;
        check(params, &self.m)?;
        self.t += 1;
        let bc1 = 1.0 - self.beta1.powi(self.t);
        let bc2 = 1.0 - self.beta2.powi(self.t);
        for i in 0..params.len() {
            let g = grads[i];
            self.m[i] = self.beta1 * self.m[i] + (1.0 - self.beta1) * g;
            self.v[i] = self.beta2 * self.v[i] + (1.0 - self.beta2) * g * g;
            let m_hat = self.m[i] / bc1;
            let v_hat = self.v[i] / bc2;
            params[i] -= self.lr * m_hat / (v_hat.sqrt() + self.eps);
        }
        Ok(())
    }
    // ANCHOR_END: adam_step
}

/// The toy valley of chapter 15: `f(x, y) = 5 x^2 + 0.5 y^2`, steep in x, flat in y.
pub fn valley(p: &[f64]) -> f64 {
    5.0 * p[0] * p[0] + 0.5 * p[1] * p[1]
}

/// Gradient of [`valley`]: `(10 x, y)`.
pub fn valley_grad(p: &[f64]) -> Vec<f64> {
    vec![10.0 * p[0], p[1]]
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_adam_step_has_size_lr_whatever_the_gradient_scale() {
        // With bias correction, m_hat = g and v_hat = g^2 on step 1, so the step is
        // lr * g / |g| = lr * sign(g) (up to eps).
        let mut p = vec![0.0, 0.0];
        let mut adam = Adam::paper(2, 0.1);
        adam.step(&mut p, &[1000.0, -0.001]).unwrap();
        assert!((p[0] + 0.1).abs() < 1e-9);
        assert!((p[1] - 0.1).abs() < 1e-6);
    }

    #[test]
    fn sgd_moves_against_the_gradient() {
        let mut p = vec![1.0];
        sgd_step(&mut p, &[2.0], 0.25).unwrap();
        assert_eq!(p, vec![0.5]);
    }

    #[test]
    fn momentum_accumulates_velocity() {
        let mut p = vec![0.0];
        let mut opt = Momentum::new(1, 1.0, 0.9);
        opt.step(&mut p, &[1.0]).unwrap(); // v = 1,   p = -1
        opt.step(&mut p, &[1.0]).unwrap(); // v = 1.9, p = -2.9
        assert!((p[0] + 2.9).abs() < 1e-12);
    }

    #[test]
    fn all_three_reduce_the_valley_loss() {
        let start = vec![1.0, 1.0];
        let mut a = start.clone();
        let mut b = start.clone();
        let mut c = start.clone();
        let mut mom = Momentum::new(2, 0.05, 0.9);
        let mut adam = Adam::paper(2, 0.1);
        for _ in 0..50 {
            let (ga, gb, gc) = (valley_grad(&a), valley_grad(&b), valley_grad(&c));
            sgd_step(&mut a, &ga, 0.18).unwrap();
            mom.step(&mut b, &gb).unwrap();
            adam.step(&mut c, &gc).unwrap();
        }
        for p in [&a, &b, &c] {
            assert!(valley(p) < valley(&start));
        }
    }
}
