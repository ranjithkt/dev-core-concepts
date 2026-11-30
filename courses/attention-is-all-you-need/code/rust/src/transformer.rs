//! The complete encoder-decoder Transformer of Figure 1, in inference mode (no dropout).
//!
//! Every piece is the one from the earlier chapters; this module only wires them up:
//! embeddings * sqrt(d_model) + positional encoding, N encoder layers, N decoder
//! layers, and a final linear layer that shares its weights with the embeddings.

use crate::error::{Result, invalid};
use crate::layers::{FeedForward, LayerNorm};
use crate::mask::Mask;
use crate::matrix::Matrix;
use crate::multi_head::MultiHeadAttention;
use crate::positional::sinusoidal;
use crate::rng::SplitMix64;

/// The hyper-parameters of Table 3 (plus a vocabulary size and a maximum length).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Config {
    /// Number of distinct tokens (37000 shared BPE tokens for English-German).
    pub vocab: usize,
    /// Width of every token vector, `d_model` (512 base, 1024 big).
    pub d_model: usize,
    /// Number of attention heads `h` (8 base, 16 big).
    pub heads: usize,
    /// Inner width of the feed-forward network, `d_ff` (2048 base, 4096 big).
    pub d_ff: usize,
    /// Layers per stack, `N` (6 in both).
    pub layers: usize,
    /// Longest sequence the positional-encoding table covers.
    pub max_len: usize,
}

/// One encoder layer: self-attention, then feed-forward, each wrapped in Add & Norm.
#[derive(Clone, Debug, PartialEq)]
pub struct EncoderLayer {
    /// Multi-head self-attention.
    pub self_attn: MultiHeadAttention,
    /// Position-wise feed-forward network.
    pub ffn: FeedForward,
    /// LayerNorm after the attention residual.
    pub norm1: LayerNorm,
    /// LayerNorm after the feed-forward residual.
    pub norm2: LayerNorm,
}

impl EncoderLayer {
    // ANCHOR: encoder_layer
    /// `x -> LayerNorm(x + SelfAttention(x)) -> LayerNorm(x + FFN(x))`  (section 3.1)
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `x` is not `n x d_model`.
    pub fn forward(&self, x: &Matrix, mask: Option<&Mask>) -> Result<Matrix> {
        let attended = self.self_attn.forward(x, x, mask)?.output;
        let x = self.norm1.forward(&x.add(&attended)?)?; // Add & Norm
        let fed = self.ffn.forward(&x)?;
        self.norm2.forward(&x.add(&fed)?) // Add & Norm
    }
    // ANCHOR_END: encoder_layer
}

/// One decoder layer: masked self-attention, encoder-decoder attention, feed-forward.
#[derive(Clone, Debug, PartialEq)]
pub struct DecoderLayer {
    /// Masked multi-head self-attention over the outputs produced so far.
    pub self_attn: MultiHeadAttention,
    /// Encoder-decoder ("cross") attention: queries from the decoder, keys and values
    /// from the encoder output.
    pub cross_attn: MultiHeadAttention,
    /// Position-wise feed-forward network.
    pub ffn: FeedForward,
    /// LayerNorm after the self-attention residual.
    pub norm1: LayerNorm,
    /// LayerNorm after the cross-attention residual.
    pub norm2: LayerNorm,
    /// LayerNorm after the feed-forward residual.
    pub norm3: LayerNorm,
}

impl DecoderLayer {
    // ANCHOR: decoder_layer
    /// Three sub-layers, each `LayerNorm(y + Sublayer(y))`.
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `y` or `memory` is not `* x d_model`.
    pub fn forward(&self, y: &Matrix, memory: &Matrix, causal: &Mask) -> Result<Matrix> {
        let a = self.self_attn.forward(y, y, Some(causal))?.output; // no peeking ahead
        let y = self.norm1.forward(&y.add(&a)?)?;
        let c = self.cross_attn.forward(&y, memory, None)?.output; // look at the source
        let y = self.norm2.forward(&y.add(&c)?)?;
        let f = self.ffn.forward(&y)?;
        self.norm3.forward(&y.add(&f)?)
    }
    // ANCHOR_END: decoder_layer
}

/// The whole model.
#[derive(Clone, Debug, PartialEq)]
pub struct Transformer {
    config: Config,
    /// `vocab x d_model`, shared by the encoder input, the decoder input and the output
    /// layer (section 3.4, "weight tying").
    embedding: Matrix,
    positional: Matrix,
    encoder: Vec<EncoderLayer>,
    decoder: Vec<DecoderLayer>,
}

impl Transformer {
    /// A model with deterministic random weights (same `seed`, same model).
    ///
    /// # Errors
    /// [`crate::Error::InvalidArgument`] for impossible configurations (odd `d_model`,
    /// heads not dividing `d_model`, zero sizes).
    pub fn random(config: Config, seed: u64) -> Result<Self> {
        if config.vocab == 0 || config.d_model == 0 || config.layers == 0 || config.max_len == 0 {
            return Err(invalid("config", format!("{config:?} has a zero size")));
        }
        let mut rng = SplitMix64::new(seed);
        let d = config.d_model;
        // Standard deviation d^-0.5 (uniform with limit sqrt(3) * d^-0.5), so that after
        // the * sqrt(d_model) scaling the embedding entries have unit size.
        let embedding = rng.matrix(config.vocab, d, 3f64.sqrt() / (d as f64).sqrt());
        let positional = sinusoidal(config.max_len, d)?;
        let mut encoder = Vec::with_capacity(config.layers);
        for _ in 0..config.layers {
            encoder.push(EncoderLayer {
                self_attn: MultiHeadAttention::random(d, config.heads, &mut rng)?,
                ffn: FeedForward::random(d, config.d_ff, &mut rng),
                norm1: LayerNorm::new(d),
                norm2: LayerNorm::new(d),
            });
        }
        let mut decoder = Vec::with_capacity(config.layers);
        for _ in 0..config.layers {
            decoder.push(DecoderLayer {
                self_attn: MultiHeadAttention::random(d, config.heads, &mut rng)?,
                cross_attn: MultiHeadAttention::random(d, config.heads, &mut rng)?,
                ffn: FeedForward::random(d, config.d_ff, &mut rng),
                norm1: LayerNorm::new(d),
                norm2: LayerNorm::new(d),
                norm3: LayerNorm::new(d),
            });
        }
        Ok(Self {
            config,
            embedding,
            positional,
            encoder,
            decoder,
        })
    }

    /// The configuration this model was built with.
    pub fn config(&self) -> Config {
        self.config
    }

    /// The shared embedding table.
    pub fn embedding(&self) -> &Matrix {
        &self.embedding
    }

    /// The encoder layers.
    pub fn encoder_layers(&self) -> &[EncoderLayer] {
        &self.encoder
    }

    /// The decoder layers.
    pub fn decoder_layers(&self) -> &[DecoderLayer] {
        &self.decoder
    }

    // ANCHOR: embed
    /// Token ids -> vectors: look up, multiply by sqrt(d_model), add position.
    ///
    /// # Errors
    /// [`crate::Error::TokenOutOfRange`] for unknown ids; [`crate::Error::InvalidArgument`]
    /// for empty or too-long sequences.
    pub fn embed(&self, ids: &[usize]) -> Result<Matrix> {
        if ids.is_empty() || ids.len() > self.config.max_len {
            return Err(invalid(
                "sequence",
                format!("length {} not in 1..={}", ids.len(), self.config.max_len),
            ));
        }
        let scale = (self.config.d_model as f64).sqrt();
        let tokens = self.embedding.gather_rows(ids)?.scale(scale);
        tokens.add(&self.positional.slice_rows(0, ids.len())?)
    }
    // ANCHOR_END: embed

    /// Runs the encoder stack over the source sentence.
    ///
    /// # Errors
    /// See [`Transformer::embed`].
    pub fn encode(&self, src: &[usize]) -> Result<Matrix> {
        let mut x = self.embed(src)?;
        for layer in &self.encoder {
            x = layer.forward(&x, None)?;
        }
        Ok(x)
    }

    /// Runs the decoder stack over the target prefix, attending to `memory`.
    ///
    /// # Errors
    /// See [`Transformer::embed`].
    pub fn decode(&self, memory: &Matrix, tgt: &[usize]) -> Result<Matrix> {
        let mut y = self.embed(tgt)?;
        let causal = Mask::causal(tgt.len());
        for layer in &self.decoder {
            y = layer.forward(&y, memory, &causal)?;
        }
        Ok(y)
    }

    // ANCHOR: logits
    /// Decoder output -> one score per vocabulary entry, using the *same* matrix as
    /// the embeddings, transposed (weight tying, section 3.4).
    ///
    /// # Errors
    /// [`crate::Error::Shape`] when `h` is not `n x d_model`.
    pub fn logits(&self, h: &Matrix) -> Result<Matrix> {
        h.matmul(&self.embedding.transpose())
    }
    // ANCHOR_END: logits

    /// Source ids + target prefix -> next-token logits at every target position.
    ///
    /// # Errors
    /// See [`Transformer::embed`].
    pub fn forward(&self, src: &[usize], tgt: &[usize]) -> Result<Matrix> {
        let memory = self.encode(src)?;
        let h = self.decode(&memory, tgt)?;
        self.logits(&h)
    }

    // ANCHOR: greedy_decode
    /// Autoregressive generation: start with `bos`, repeatedly append the most likely
    /// next token, stop at `eos` or after `max_new` tokens. (The paper used beam
    /// search, chapter 16; greedy is the simplest special case, beam size 1.)
    ///
    /// # Errors
    /// See [`Transformer::embed`].
    pub fn greedy_decode(
        &self,
        src: &[usize],
        bos: usize,
        eos: usize,
        max_new: usize,
    ) -> Result<Vec<usize>> {
        let memory = self.encode(src)?; // the encoder runs once
        let mut out = vec![bos];
        for _ in 0..max_new {
            let logits = self.logits(&self.decode(&memory, &out)?)?;
            let last = logits.row(logits.rows() - 1);
            let next = argmax(last);
            out.push(next);
            if next == eos || out.len() >= self.config.max_len {
                break;
            }
        }
        Ok(out)
    }
    // ANCHOR_END: greedy_decode
}

/// Index of the largest entry (the first one on ties).
pub fn argmax(xs: &[f64]) -> usize {
    let mut best = 0;
    for (i, &x) in xs.iter().enumerate() {
        if x > xs[best] {
            best = i;
        }
    }
    best
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tiny() -> Transformer {
        let cfg = Config {
            vocab: 12,
            d_model: 8,
            heads: 2,
            d_ff: 16,
            layers: 2,
            max_len: 16,
        };
        Transformer::random(cfg, 2017).unwrap()
    }

    #[test]
    fn forward_gives_one_logit_row_per_target_position() {
        let m = tiny();
        let logits = m.forward(&[3, 4, 5, 2], &[1, 6, 7]).unwrap();
        assert_eq!(logits.shape(), (3, 12));
    }

    #[test]
    fn decoder_positions_cannot_see_the_future() {
        // Changing the last target token must not change the logits at earlier positions.
        let m = tiny();
        let a = m.forward(&[3, 4, 5], &[1, 6, 7]).unwrap();
        let b = m.forward(&[3, 4, 5], &[1, 6, 9]).unwrap();
        assert!(
            a.slice_rows(0, 2)
                .unwrap()
                .max_abs_diff(&b.slice_rows(0, 2).unwrap())
                .unwrap()
                < 1e-12
        );
        assert!(
            a.slice_rows(2, 3)
                .unwrap()
                .max_abs_diff(&b.slice_rows(2, 3).unwrap())
                .unwrap()
                > 1e-6
        );
    }

    #[test]
    fn every_source_token_can_influence_every_target_position() {
        let m = tiny();
        let a = m.forward(&[3, 4, 5], &[1, 6]).unwrap();
        let b = m.forward(&[3, 4, 8], &[1, 6]).unwrap();
        assert!(
            a.slice_rows(0, 1)
                .unwrap()
                .max_abs_diff(&b.slice_rows(0, 1).unwrap())
                .unwrap()
                > 1e-6
        );
    }

    #[test]
    fn unknown_tokens_and_empty_inputs_are_errors() {
        let m = tiny();
        assert!(m.forward(&[99], &[1]).is_err());
        assert!(m.forward(&[], &[1]).is_err());
    }

    #[test]
    fn greedy_decode_starts_with_bos_and_respects_the_budget() {
        let m = tiny();
        let out = m.greedy_decode(&[3, 4, 5], 1, 2, 5).unwrap();
        assert_eq!(out[0], 1);
        assert!(out.len() <= 6);
    }

    #[test]
    fn argmax_picks_the_first_maximum() {
        assert_eq!(argmax(&[0.1, 0.7, 0.7, 0.2]), 1);
    }
}
