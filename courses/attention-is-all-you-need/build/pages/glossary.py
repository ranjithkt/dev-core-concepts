"""Reference page: glossary of every term, one plain sentence each, linked to its chapter."""

from lib import course
from lib.core import section, table

C = {s[1]: s[0] for s in course.CHAPTERS}

TERMS = [
    ("Ablation", "Removing or changing one component to measure what it contributes (Table 3).", "17"),
    ("Activation function", "A non-linear function applied element-wise between layers (ReLU, GELU, SiLU).", "03"),
    ("Adam", "An optimizer that adapts each parameter's step size using running averages of gradients and squared gradients.", "15"),
    ("Add & Norm", "LayerNorm(x + Sublayer(x)): a residual connection followed by layer normalisation.", "11"),
    ("Additive attention", "Bahdanau's scoring with a small network, tanh(qW₁ + kW₂) · v (row vectors q and k).", "06"),
    ("Anaphora resolution", "Working out what a pronoun refers to (Figure 4).", "18"),
    ("Attention", "A differentiable lookup: weights from query-key similarity, output = weighted sum of values.", "07"),
    ("Attention weight", "A share computed for one query and key in the current input, distinct from the learned weights that produced those vectors.", "07"),
    ("Autoregressive", "Generating one token at a time, each conditioned on the ones before.", "01"),
    ("Backpropagation", "Computing every gradient by applying the chain rule backwards through the network.", "03"),
    ("Batch", "The group of examples processed for one parameter update (about 25,000 + 25,000 tokens in the paper).", "15"),
    ("Beam search", "Decoding that keeps the k most probable partial outputs at each step.", "16"),
    ("BLEU", "A translation metric based on clipped n-gram precision and a brevity penalty.", "17"),
    ("Byte-pair encoding (BPE)", "A tokenizer built by repeatedly merging the most frequent adjacent symbol pair.", "01"),
    ("Causal mask", "A mask that stops each position from attending to later positions.", "10"),
    ("Checkpoint averaging", "Averaging the weights of the last few saved checkpoints into one model.", "16"),
    ("Constituency parsing", "Producing a sentence's phrase-structure tree (Table 4).", "17"),
    ("Context window", "The maximum number of tokens a model can attend over at once.", "21"),
    ("Cosine similarity", "The cosine of the angle between two nonzero vectors. Divide their dot product by the product of their lengths. See the [labelled triangle](chapters/02-vectors-matrices.html#cosine).", "02"),
    ("Cross-attention", "Attention whose queries come from one sequence and keys and values from another (decoder to encoder).", "10"),
    ("Cross-entropy", "The loss −log p(correct token).", "04"),
    ("Decoder", "The stack that generates the output sequence, attending to its own past and to the encoder.", "13"),
    ("Decoder-only model", "A Transformer without an encoder, trained to predict the next token (GPT, LLaMA).", "19"),
    ("Dot product", "Sum of element-wise products; a similarity score.", "02"),
    ("Dropout", "Randomly zeroing activations during training to reduce overfitting.", "11"),
    ("Embedding", "A learned vector for each token, stored as rows of a table.", "05"),
    ("Encoder", "The stack that turns the source sentence into contextual vectors (the memory).", "13"),
    ("Encoder-decoder", "An architecture with an encoder for the input and a decoder for the output.", "13"),
    ("Feed-forward network (FFN)", "The per-position two-layer network in every Transformer layer.", "11"),
    ("FlashAttention", "Exact attention computed in tiles to avoid storing the n × n score grid.", "21"),
    ("FLOPs", "Floating-point operations; used to measure training cost.", "17"),
    ("GELU", "A smooth ReLU-like activation used by BERT and GPT-2.", "19"),
    ("Gradient", "The vector of slopes of the loss with respect to each parameter.", "03"),
    ("Gradient descent", "Repeatedly moving parameters a small step against the gradient.", "03"),
    ("Greedy decoding", "Always picking the most probable next token (beam size 1).", "16"),
    ("Grouped-query attention (GQA)", "Several query heads sharing one key-value head to shrink the KV cache.", "21"),
    ("Head", "One of the parallel attention computations inside multi-head attention.", "09"),
    ("Hidden state", "An RNN's running summary vector.", "06"),
    ("Hyperparameter", "A setting chosen by people rather than learned (sizes, learning rate, dropout).", "03"),
    ("KV cache", "Stored keys and values of past tokens, reused at every generation step.", "21"),
    ("Label smoothing", "Training against a softened target that puts a little probability on every token.", "15"),
    ("Layer normalisation", "Normalising each token's vector to zero mean and unit variance, then scaling and shifting.", "11"),
    ("Learning rate", "The step size of each parameter update; scheduled by equation 3 in the paper.", "15"),
    ("Length penalty", "Dividing a hypothesis's log-probability by a length-based factor so beam search does not favour short outputs.", "16"),
    ("Logits", "Raw, unnormalised scores before softmax.", "04"),
    ("LSTM", "A gated recurrent network that preserves information over more steps.", "06"),
    ("Masking", "Setting forbidden attention scores to −∞ so they get zero weight.", "10"),
    ("Matrix multiplication", "Combining two matrices so each entry is a row-column dot product.", "02"),
    ("Mixture of experts (MoE)", "Many FFN experts with a router that activates only a few per token.", "20"),
    ("Multi-head attention", "Several attention heads in parallel over different learned projections, concatenated and projected.", "09"),
    ("One-hot vector", "A vector of zeros with a single 1 marking a token id.", "05"),
    ("Optimizer", "The rule that turns gradients into parameter updates (SGD, Adam).", "15"),
    ("Padding", "Filler tokens that make sequences in a batch the same length; masked out in attention.", "10"),
    ("Parameter", "A learned number in the model (a weight or bias).", "03"),
    ("Perplexity", "exp(average cross-entropy): an effective number of choices; lower is better.", "04"),
    ("Positional encoding", "Information about token position added to the embeddings.", "12"),
    ("Post-LN / Pre-LN", "LayerNorm after the residual addition (the paper) or before the sub-layer (most modern models).", "11"),
    ("Projection", "Multiplying by a learned weight matrix to map vectors into a new space.", "02"),
    ("Query, key, value", "The three roles of each token in attention: what it seeks, how it is matched, what it provides.", "07"),
    ("ReLU", "max(0, x): the activation used in the paper's FFN.", "03"),
    ("Residual connection", "Adding a sub-layer's input to its output, giving gradients a direct path.", "11"),
    ("RMSNorm", "LayerNorm without mean subtraction or shift; common in modern LLMs.", "19"),
    ("RNN", "A recurrent neural network that processes one token per step with a hidden state.", "06"),
    ("RoPE", "Rotary position embedding: rotate queries and keys by position so scores depend on relative distance.", "19"),
    ("Sampling (temperature, top-k, top-p)", "Choosing the next token at random from a reshaped distribution.", "21"),
    ("Scaled dot-product attention", "softmax(QKᵀ/√d_k)V, equation 1.", "08"),
    ("Scaling laws", "Empirical power laws linking loss to parameters, data and compute.", "20"),
    ("Self-attention", "Attention where queries, keys and values all come from the same sequence.", "07"),
    ("Seq2seq", "The encoder-decoder approach to sequence transduction (2014).", "06"),
    ("Sequence transduction", "Turning one sequence into another (translation, parsing).", "01"),
    ("Softmax", "Exponentiate and normalise scores into probabilities.", "04"),
    ("SwiGLU", "A gated feed-forward variant used by many modern LLMs.", "19"),
    ("Teacher forcing", "Training the decoder on the shifted true output instead of its own predictions.", "10"),
    ("Token", "A unit of text from the tokenizer's vocabulary (often a subword).", "01"),
    ("Transformer", "The attention-only encoder-decoder architecture introduced by the paper.", "13"),
    ("Vanishing gradient", "Gradients shrinking exponentially through many steps or layers.", "06"),
    ("Warmup", "Increasing the learning rate gradually at the start of training (4,000 steps in the paper).", "15"),
    ("Weight matrix", "For a dense map acting on a row, one row per input feature and one column per output feature. [Try changing the counts](chapters/02-vectors-matrices.html#weights).", "02"),
    ("Weight tying", "Using one matrix for the input embeddings and the output projection.", "05"),
    ("Word-piece", "A subword tokenizer similar to BPE, used for the paper's English-French model.", "01"),
]


def build(N) -> dict:
    groups = {}
    for term, meaning, num in sorted(TERMS, key=lambda t: t[0].lower()):
        groups.setdefault(term[0].upper(), []).append([f"**{term}**", meaning, f"[Ch {num}](chapters/{C[num]}.html)"])
    letters = sorted(groups)
    chunks = [letters[i : i + 6] for i in range(0, len(letters), 6)]
    sections = []
    for chunk in chunks:
        rows = [r for L_ in chunk for r in groups[L_]]
        sections.append(section(f"g-{chunk[0]}{chunk[-1]}", f"🔤 {chunk[0]} to {chunk[-1]}", f"Terms {chunk[0]} to {chunk[-1]}",
                                table(["Term", "Meaning", "Taught in"], rows), nav=f"{chunk[0]}–{chunk[-1]}".replace("–", "-")))
    return course.reference_page(
        "glossary", "Glossary", f"{len(TERMS)} terms, one sentence each",
        "Stuck on a word like “logits”? Find it by first letter or use Ctrl+F. Read the middle column for the short answer. If you want to see where those scores come from, follow the chapter link on the right. 📚",
        sections, "Glossaries: the original retrieval-augmented generation. 📚",
    )
