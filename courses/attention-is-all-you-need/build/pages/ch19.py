"""Chapter 19: from encoder-decoder to decoder-only LLMs; the modern block (Pre-LN, RMSNorm, SwiGLU, RoPE, GQA)."""

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap, line_chart


def family_tree() -> str:
    s = Svg(1000, 400, "The Transformer family tree, 2017 onward")
    s.box(390, 20, 220, 50, "Transformer (2017)", "purple_soft", "purple", 16, sub="encoder-decoder, translation")
    cols = [
        (60, "Encoder-only", "orange", ["BERT (2018)", "RoBERTa (2019)", "embedding / search models"]),
        (390, "Encoder-decoder", "purple", ["T5 (2019)", "BART (2019)", "Whisper (2022, speech)"]),
        (720, "Decoder-only", "teal", ["GPT (2018), GPT-2 (2019)", "GPT-3 (2020), PaLM (2022)", "LLaMA (2023), Mistral, ...", "Claude, Gemini, GPT-4 (*)"]),
    ]
    for x, title, col, items in cols:
        s.path(f"M500,70 C500,100 {x + 110},100 {x + 110},126", col, sw=2.5, arrow=True)
        s.box(x, 128, 220, 40, title, f"{col}_soft", col, 15)
        for i, it in enumerate(items):
            s.box(x + 10, 186 + i * 46, 200, 36, it, "white", col, 12, weight=600)
    s.text(500, 392, "(*) commercial models: built on decoder-only Transformers, exact recipes not published", 12, "muted", italic=True)
    return s.render()


def blocks() -> str:
    s = Svg(1000, 470, "The 2017 decoder layer next to a typical 2024 decoder-only block")
    s.text(250, 24, "2017 decoder layer (Post-LN)", 15, "purple", weight=800)
    s.text(750, 24, "typical 2024 decoder-only block (Pre-LN)", 15, "teal", weight=800)
    left = [("Add & LayerNorm", "yellow_soft", "yellow"), ("Feed-forward (ReLU)", "white", "purple"), ("Add & LayerNorm", "yellow_soft", "yellow"),
            ("Cross-attention", "white", "purple"), ("Add & LayerNorm", "yellow_soft", "yellow"), ("Masked MHA + sinusoids at input", "white", "purple")]
    right = [("+ residual", "yellow_soft", "yellow"), ("SwiGLU feed-forward", "white", "teal"), ("RMSNorm", "coral_soft", "coral"),
             ("+ residual", "yellow_soft", "yellow"), ("Causal GQA attention with RoPE", "white", "teal"), ("RMSNorm", "coral_soft", "coral")]
    for col_items, x, col in [(left, 100, "purple"), (right, 600, "teal")]:
        for i, (lab, fill, st) in enumerate(col_items):
            y = 50 + i * 64
            s.box(x, y, 300, 44, lab, fill, st, 14)
            if i < len(col_items) - 1:
                s.arrow(x + 150, y + 64, x + 150, y + 46, "ink", 1.8)
        s.arrow(x + 150, 450, x + 150, 50 + 5 * 64 + 46, "ink", 1.8)
    s.text(250, 462, "no encoder? then no cross-attention", 12, "muted", italic=True)
    s.text(750, 462, "norm first, residual path stays clean", 12, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch19"]
    act = c["activations"]
    rope = c["rope_scores"]
    sections = [
        section(
            "tree", "🧬 What happened next", "One paper, three families",
            figure(family_tree(), "Within two years the architecture split three ways. Each family keeps the core you learned (attention, FFN, residuals, norms) and drops or keeps the encoder and decoder halves."),
            p(
                "**Encoder-only** models (BERT, 2018) keep just the left half of Figure 1: bidirectional self-attention over the whole input, trained by hiding words and predicting them. Great for understanding text (search, classification, embeddings), not for writing it.",
                "**Encoder-decoder** models keep the paper's full shape: T5 frames every task as text in, text out, and BART is trained as a denoiser that reconstructs corrupted text. Speech recognition (Whisper) is still encoder-decoder.",
                "**Decoder-only** models (the GPT line, then LLaMA and practically every chat model) keep just the right half, without cross-attention. This is the branch that became the LLMs you use every day. 🤖",
            ),
        ),
        section(
            "decoder-only", "➡️ Decoder-only", "Prompt and answer are one sequence",
            p(
                "Without an encoder there is nothing to cross-attend to, so the middle sub-layer of the decoder disappears. The prompt and the reply become **one** token sequence, processed with the causal mask of Chapter 10. The model's only job: predict the next token. Translation becomes “here is a German sentence: … English:” and the model continues the text.",
                "Why did this branch win for chat models? One simple objective (next-token prediction) works on any text the internet has to offer, with no labelled pairs needed. Every task can be phrased as a continuation (GPT-3, 2020, showed that big enough models learn tasks from a few examples in the prompt). And one stack of layers is simpler to scale and to serve (Chapter 21).",
            ),
            eq(r"P(t_1, \dots, t_T) = \prod_{i=1}^{T} P(t_i \mid t_1, \dots, t_{i-1})", None,
               "The same autoregressive factorisation as Chapter 01, without a separate source x: the prompt is simply the first tokens of the sequence."),
            callout("🔍 About Claude, GPT-4, Gemini", "Their developers describe them as Transformer-based language models, but the exact architectures (layer counts, attention variants, data, training recipes) are not published. Everything below about “modern blocks” comes from openly documented models such as LLaMA, Mistral and GPT-2/3."),
        ),
        section(
            "block", "🔧 The modern block", "Six swaps since 2017",
            figure(blocks(), "Left: the paper's decoder layer. Right: the block of a typical open 2024 decoder-only model. Same skeleton, different parts."),
            table(
                ["Part", "2017 paper", "Typical 2024 open LLM", "Why it changed"],
                [
                    ["Norm placement", "Post-LN: LayerNorm(x + Sublayer(x))", "Pre-LN: x + Sublayer(Norm(x))", "trains deep stacks stably with little warmup (Xiong et al. 2020)"],
                    ["Norm type", "LayerNorm", "RMSNorm", "cheaper, works as well"],
                    ["FFN activation", "ReLU, d_ff = 4 d", "SwiGLU, d_ff ≈ 8/3 d (often rounded up)", "consistently better quality per parameter (Shazeer 2020)"],
                    ["Positions", "sinusoids added at the input", "RoPE rotations inside attention", "relative positions, better long-context behaviour"],
                    ["Attention heads", "multi-head (8)", "grouped-query: e.g. 32 query heads sharing 8 KV heads", "a much smaller KV cache at inference (Chapter 21)"],
                    ["Biases, dropout", "FFN biases (eq. 2) and LayerNorm shifts; attention projections written without biases (implementations often add them); dropout 0.1", "usually no biases at all; little or no dropout in pretraining", "huge datasets rarely overfit; fewer parameters to tune"],
                ],
            ),
        ),
        section(
            "norms", "📏 RMSNorm", "LayerNorm minus the mean",
            eq(r"\text{RMSNorm}(x) = \gamma \odot \frac{x}{\sqrt{\frac{1}{d}\sum_i x_i^2 + \epsilon}}", None,
               "Divide by the root-mean-square, scale by γ. No mean subtraction, no β."),
            table(
                ["Input row", "LayerNorm", "RMSNorm"],
                [[", ".join(f"{v:g}" for v in c["norm_row"][0]), ", ".join(f"{v:.3f}" for v in c["layer_norm"][0]), ", ".join(f"{v:.3f}" for v in c["rms_norm"][0])]],
                note="LayerNorm centres the row (mean 0); RMSNorm only rescales it (with a positive γ, all positive stays all positive). In practice models trained with either work about equally well, and RMSNorm is cheaper.",
            ),
            code_pair("modern.rs", "rms_norm", "modern.py", "rms_norm"),
        ),
        section(
            "activations", "〰️ Smoother activations and SwiGLU", "From ReLU to gates",
            figure(line_chart([
                {"label": "ReLU (2017 paper)", "points": [(a[0], a[1]) for a in act], "color": "coral"},
                {"label": "GELU (BERT, GPT-2)", "points": [(a[0], a[2]) for a in act], "color": "purple", "dash": "6 4"},
                {"label": "SiLU / swish (inside SwiGLU)", "points": [(a[0], a[3]) for a in act], "color": "teal"},
            ], "Activation functions", x_label="input", y_label="output", h=340, legend="top-left"),
                "GELU and SiLU are smooth versions of ReLU that let small negative values through. Smoothness gives better-behaved gradients."),
            eq(r"\text{SwiGLU}(x) = \big(\text{SiLU}(x W_{\text{gate}}) \odot x W_{\text{up}}\big)\, W_{\text{down}}", None,
               r"Two parallel projections; one, passed through SiLU, gates the other element by element. Three matrices instead of two, so the hidden width is shrunk to about $\tfrac{8}{3}d$ to keep the parameter count equal."),
            p(f"Parameter check at $d = 4096$: a ReLU FFN with $d_{{ff}} = 4d$ has $2 \\cdot d \\cdot 4d$ = {c['ffn_params_relu_d4096']:,.0f} weights; SwiGLU with $d_{{ff}} = \\tfrac{{8}}{{3}}d$ has $3 \\cdot d \\cdot \\tfrac{{8}}{{3}}d$ = {c['ffn_params_swiglu_d4096']:,.0f}. The same budget, spent on a gate. That is the ideal: $\\tfrac{{8}}{{3}} \\times 4096$ is not a whole number, so real models round, for example LLaMA 7B's hidden width of 11,008 gives {3 * 4096 * 11008:,} weights, slightly more."),
            code_pair("modern.rs", "swiglu", "modern.py", "swiglu"),
        ),
        section(
            "rope", "🌀 RoPE", "Rotary position embeddings: Chapter 12's rotation, moved inside attention",
            p(
                r"Remember Chapter 12's discovery: shifting a sinusoidal encoding by $k$ positions is a rotation. **RoPE** (Su et al. 2021) uses that directly. Instead of adding a position vector to the input, it rotates each (pair of) query and key coordinates by an angle proportional to the token's position, just before the dot product. A rotation preserves length, and the dot product of two rotated vectors depends on their positions only through the **difference** of their rotation angles (it still depends on what the query and key contain, of course). So attention scores see relative positions, automatically.",
            ),
            eq(r"\text{RoPE}(q, m) \cdot \text{RoPE}(k, n) = f(q, k, m - n)", None, r"Rotate the query at position $m$ and the key at position $n$; for the same query and key vectors, the score depends on the positions only through $m - n$."),
            table(
                ["Query position m", "Key position n", "m − n", "Score after RoPE"],
                [[str(int(a)), str(int(b)), str(int(a - b)), f"{sc:.6f}"] for a, b, sc in rope],
                note="The same query and key vectors throughout: pairs with the same offset (5,2), (13,10), (105,102) score identically; change the offset and the score changes. Computed by `modern::rope` and confirmed by PyTorch.",
            ),
            code_pair("modern.rs", "rope", "modern.py", "rope",
                      note="Interleaved pairing (2i, 2i+1), matching Chapter 12. Several libraries instead pair dimension i with i + d/2 (“rotate half”); it is the same idea with the coordinates arranged differently, so weights trained one way need converting."),
        ),
        section(
            "sizes", "📐 Then and now", "The paper's base model next to a 2024 open model",
            table(
                ["", "Transformer base (2017)", "LLaMA 3 8B (2024, public config)"],
                [
                    ["Architecture", "encoder-decoder", "decoder-only"],
                    ["Layers", "6 + 6", "32"],
                    ["d_model", "512", "4,096"],
                    ["Attention heads", "8", "32 query heads, 8 key-value heads (GQA)"],
                    ["FFN", "ReLU, d_ff = 2,048", "SwiGLU, hidden width 14,336"],
                    ["Vocabulary", "~37,000 BPE (shared EN-DE)", "128,256 (byte-level BPE)"],
                    ["Positions", "sinusoidal", "RoPE"],
                    ["Context length", "no fixed limit stated; typical inputs were single sentences (tens of tokens)", "configured limit of 8,192 tokens (128K in LLaMA 3.1)"],
                    ["Parameters", "65 million", "8 billion"],
                    ["Training tokens", "~2.5 billion (target side)", "over 15 trillion"],
                ],
                note="The skeleton is recognisably the same: embeddings, stacked attention + FFN blocks with residuals and norms, a softmax over the vocabulary. Everything else is scale and the six swaps above.",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Architectures and their training objectives",
            menu([
                ("Encoder-decoder, translation pairs", "Supervised source → target.", "This paper.", True),
                ("Encoder-only, masked language modelling", "Select 15% of tokens to predict (most replaced by [MASK], some by random tokens, some left as they are).", "BERT, RoBERTa.", "came later"),
                ("Encoder-decoder, span corruption", "Replace spans with sentinels, generate them.", "T5.", "came later"),
                ("Decoder-only, next-token prediction", "Predict every next token of raw text.", "GPT line, LLaMA, most chat models.", "came later"),
                ("Prefix LM", "Bidirectional prompt, causal continuation.", "UniLM, some PaLM experiments.", "came later"),
            ], note="One architecture, five ways to train it. The decoder-only, next-token recipe is what scaled into today's assistants (Chapter 20)."),
        ),
        section(
            "quiz", "❓ Quick check", "From the paper to today",
            quiz(
                ("Which sub-layer of the paper's decoder disappears in a decoder-only model, and why?", "Encoder-decoder (cross) attention: with no encoder there is no memory to attend to. The prompt is part of the same sequence instead."),
                ("What does Pre-LN change compared with the paper's Post-LN?", "The norm is applied to the sub-layer's input, x + Sublayer(Norm(x)), so the residual path carries x unnormalised. Deep stacks train more stably and need less warmup."),
                ("Why is RoPE called relative, if each token is rotated by its absolute position?", "Because the dot product of a query rotated by m and a key rotated by n depends on the positions only through m − n: attention scores see relative distance (plus, of course, the content of the query and key)."),
                ("SwiGLU uses three matrices instead of two. How do models keep the parameter count the same?", "They shrink the hidden width from 4d to about 8/3 d: 3 × d × 8/3 d = 8d², the same as 2 × d × 4d."),
            ),
        ),
    ]
    return course.chapter_page(
        "19-decoder-only-and-modern-blocks",
        paint="decoder-only, and six swaps",
        lede="Beyond the paper, part 1: how the 2017 encoder-decoder became the decoder-only LLM behind every chatbot. Drop the encoder, keep the causal decoder, then swap six parts: Pre-LN, RMSNorm, SwiGLU, RoPE, grouped-query attention, fewer biases. All of it is built from things you already know. 🧬",
        learn=[
            "explain encoder-only, encoder-decoder and decoder-only models and what each is for",
            "list the six block-level changes since 2017 and the reason for each",
            "implement RMSNorm, SwiGLU and RoPE, and verify RoPE's relative-position property",
        ],
        sections=sections,
        joke="The Transformer in 2017: 65M parameters. In 2024: “just a small 8B model”. Inflation is wild. 💸",
    )
