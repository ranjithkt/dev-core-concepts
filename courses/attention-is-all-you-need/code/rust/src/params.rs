//! Counting the parameters of the paper's models (chapter 13, Table 3).

/// Everything that decides the parameter count.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ParamConfig {
    /// Vocabulary size (37000 shared BPE tokens for English-German).
    pub vocab: usize,
    /// `d_model`
    pub d_model: usize,
    /// `d_ff`
    pub d_ff: usize,
    /// `h`
    pub heads: usize,
    /// `d_k` per head
    pub d_k: usize,
    /// `d_v` per head
    pub d_v: usize,
    /// `N` layers per stack
    pub layers: usize,
    /// One matrix shared by both embeddings and the output layer (section 3.4).
    pub tied_embeddings: bool,
    /// Bias vectors in the attention projections (the paper's equations have none).
    pub attention_bias: bool,
}

impl ParamConfig {
    /// The base model of Table 3.
    pub const BASE: ParamConfig = ParamConfig {
        vocab: 37000,
        d_model: 512,
        d_ff: 2048,
        heads: 8,
        d_k: 64,
        d_v: 64,
        layers: 6,
        tied_embeddings: true,
        attention_bias: false,
    };

    /// The big model of Table 3.
    pub const BIG: ParamConfig = ParamConfig {
        d_model: 1024,
        d_ff: 4096,
        heads: 16,
        d_k: 64,
        d_v: 64,
        ..ParamConfig::BASE
    };
}

/// Where the parameters live.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ParamBreakdown {
    /// The embedding table(s), including an untied output layer if any.
    pub embeddings: usize,
    /// One multi-head attention block (W_Q, W_K, W_V, W_O and optional biases).
    pub attention_block: usize,
    /// One feed-forward block (W1, b1, W2, b2).
    pub feed_forward: usize,
    /// One LayerNorm (gamma and beta).
    pub layer_norm: usize,
    /// One encoder layer: attention + FFN + 2 LayerNorms.
    pub encoder_layer: usize,
    /// One decoder layer: 2 attentions + FFN + 3 LayerNorms.
    pub decoder_layer: usize,
    /// Everything.
    pub total: usize,
}

// ANCHOR: count_params
/// Adds up every weight matrix and bias vector of the encoder-decoder Transformer.
/// Positional encodings are sine waves, not parameters, so they count zero.
pub fn count(c: &ParamConfig) -> ParamBreakdown {
    let (d, h) = (c.d_model, c.heads);
    let attention_weights = d * h * c.d_k * 2 + d * h * c.d_v + h * c.d_v * d; // W_Q, W_K, W_V, W_O
    let attention_biases = if c.attention_bias {
        h * c.d_k * 2 + h * c.d_v + d
    } else {
        0
    };
    let attention_block = attention_weights + attention_biases;
    let feed_forward = d * c.d_ff + c.d_ff + c.d_ff * d + d; // W1, b1, W2, b2
    let layer_norm = 2 * d; // gamma, beta
    let encoder_layer = attention_block + feed_forward + 2 * layer_norm;
    let decoder_layer = 2 * attention_block + feed_forward + 3 * layer_norm;
    let tables = if c.tied_embeddings { 1 } else { 3 }; // source, target, output layer
    let embeddings = tables * c.vocab * d;
    let total = embeddings + c.layers * (encoder_layer + decoder_layer);
    ParamBreakdown {
        embeddings,
        attention_block,
        feed_forward,
        layer_norm,
        encoder_layer,
        decoder_layer,
        total,
    }
}
// ANCHOR_END: count_params

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn base_attention_block_is_four_512_by_512_matrices() {
        assert_eq!(count(&ParamConfig::BASE).attention_block, 4 * 512 * 512);
    }

    #[test]
    fn base_feed_forward_by_hand() {
        assert_eq!(
            count(&ParamConfig::BASE).feed_forward,
            512 * 2048 + 2048 + 2048 * 512 + 512
        );
    }

    #[test]
    fn base_lands_near_the_papers_65_million() {
        let total = count(&ParamConfig::BASE).total as f64 / 1e6;
        assert!((60.0..66.0).contains(&total), "{total}M");
    }

    #[test]
    fn untied_embeddings_triple_the_table() {
        let tied = count(&ParamConfig::BASE);
        let untied = count(&ParamConfig {
            tied_embeddings: false,
            ..ParamConfig::BASE
        });
        assert_eq!(untied.total - tied.total, 2 * 37000 * 512);
    }
}
