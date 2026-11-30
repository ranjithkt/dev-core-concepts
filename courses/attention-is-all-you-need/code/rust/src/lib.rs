//! # attention_course
//!
//! Every building block of the 2017 Transformer ("Attention Is All You Need",
//! Vaswani et al., arXiv:1706.03762), written from scratch with zero dependencies so
//! you can read it, step through it in a debugger, and check every number printed on
//! the course pages.
//!
//! Map from course chapters to modules:
//!
//! | Chapter | Module |
//! |---|---|
//! | 01 tokens and BPE | [`bpe`] |
//! | 02 vectors and matrices | [`matrix`] |
//! | 03 neural networks and learning | [`mlp`] |
//! | 04 softmax, cross-entropy, perplexity | [`softmax`] |
//! | 05 embeddings | [`embedding`] |
//! | 06 RNNs and the world before 2017 | [`rnn`], [`attention::additive_scores`] |
//! | 07-08 scaled dot-product attention | [`attention`] |
//! | 09 multi-head attention | [`multi_head`] |
//! | 10 masks | [`mask`] |
//! | 11 feed-forward, LayerNorm | [`layers`] |
//! | 12 positional encoding | [`positional`] |
//! | 13 the full model, parameter counts | [`transformer`], [`params`] |
//! | 14 complexity (Table 1) | [`complexity`] |
//! | 15 training: Adam, warmup, label smoothing | [`optim`], [`schedule`], [`label_smoothing`] |
//! | 16 decoding: greedy and beam search | [`decoding`] |
//! | 17 BLEU and training cost | [`bleu`], [`scaling`] |
//! | 19 modern blocks: RMSNorm, GELU, SwiGLU, RoPE | [`modern`] |
//! | 20 scaling | [`scaling`] |
//! | 21 inference: KV cache, sampling | [`kv_cache`], [`sampling`] |
//!
//! Everything uses `f64` so results match PyTorch running in `float64` exactly enough
//! to compare digit by digit. Real models train in f32, bf16 or smaller.

pub mod attention;
pub mod bleu;
pub mod bpe;
pub mod complexity;
pub mod decoding;
pub mod embedding;
pub mod error;
pub mod example;
pub mod json;
pub mod kv_cache;
pub mod label_smoothing;
pub mod layers;
pub mod mask;
pub mod matrix;
pub mod mlp;
pub mod modern;
pub mod multi_head;
pub mod optim;
pub mod params;
pub mod positional;
pub mod rng;
pub mod rnn;
pub mod sampling;
pub mod scaling;
pub mod schedule;
pub mod softmax;
pub mod transformer;

pub use error::{Error, Result};
pub use matrix::Matrix;
