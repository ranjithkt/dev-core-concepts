"""Chapter 19: from encoder-decoder to decoder-only LLMs; the modern block (Pre-LN, RMSNorm, SwiGLU, RoPE, GQA)."""

import math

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


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def rms_parts(c):
    row = c["norm_row"][0]
    sq = [x * x for x in row]
    ms = sum(sq) / len(sq)
    rms = math.sqrt(ms + 1e-5)  # the crate's epsilon, as in LayerNorm
    out = [x / rms for x in row]
    assert all(close(a, b, 1e-12) for a, b in zip(out, c["rms_norm"][0]))
    return row, sq, ms, rms, out


def act_rows(c, xs=(-2.0, -0.5, 0.0, 0.5, 2.0)):
    by_x = {round(a[0], 6): a for a in c["activations"]}
    rows = []
    for x in xs:
        a = by_x[round(x, 6)]
        assert close(a[1], max(0.0, x)) and close(a[3], x / (1 + math.exp(-x)), 1e-12)
        rows.append([g(x), g(a[1]), f"{a[2]:.4f}", f"{a[3]:.4f}"])
    return rows


def silu(z: float) -> float:
    return z / (1 + math.exp(-z))


def swiglu_rows(c, r: int = 0):
    x, wg, wu, wd = c["swiglu_x"][r], c["swiglu_w_gate"], c["swiglu_w_up"], c["swiglu_w_down"]
    hidden = len(wg[0])
    gate = [sum(x[i] * wg[i][j] for i in range(len(x))) for j in range(hidden)]
    up = [sum(x[i] * wu[i][j] for i in range(len(x))) for j in range(hidden)]
    prod = [silu(a) * b for a, b in zip(gate, up)]
    out = [sum(prod[j] * wd[j][k] for j in range(hidden)) for k in range(len(wd[0]))]
    assert all(close(a, b, 1e-12) for a, b in zip(out, c["swiglu_out"][r]))
    rows = [[f"h{j + 1}", f"{gate[j]:.3f}", f"{silu(gate[j]):.3f}", f"{up[j]:.3f}", f"**{prod[j]:.4f}**"] for j in range(hidden)]
    return rows, out


def rope_rows(c, pos: int = 42):
    q, want = c["rope_q"][0], c["rope_q_at_42"][0]
    d = len(q)
    rows = []
    for i in range(d // 2):
        theta = 10000 ** (-2 * i / d)
        ang = pos * theta
        a, b = q[2 * i], q[2 * i + 1]
        ra, rb = a * math.cos(ang) - b * math.sin(ang), a * math.sin(ang) + b * math.cos(ang)
        assert close(ra, want[2 * i], 1e-12) and close(rb, want[2 * i + 1], 1e-12)
        rows.append([str(i), f"({g(a)}, {g(b)})", f"{pos} × {theta:g} = {ang:g}", f"(**{ra:.4f}**, **{rb:.4f}**)", f"{math.hypot(a, b):.4f} → {math.hypot(ra, rb):.4f}"])
    return rows


def build(N) -> dict:
    c = N["ch19"]
    act = c["activations"]
    rope = c["rope_scores"]
    r_row, r_sq, r_ms, r_rms, r_out = rms_parts(c)
    sw_rows, sw_out = swiglu_rows(c)
    prompt = ["Translate", "to", "German", ":", "The", "cat", "sat", ".", "German", ":"]
    answer = ["Die", "Katze", "saß", ".", "<eos>"]
    offset_cases = []
    for offset in (0, sum(r_row) / len(r_row)):
        row = [x + offset for x in r_row]
        mean = sum(row) / len(row)
        spread = math.sqrt(sum((x-mean)**2 for x in row)/len(row) + 1e-5)
        rms = math.sqrt(sum(x*x for x in row)/len(row) + 1e-5)
        offset_cases.append((row, (row[0]-mean)/spread, row[0]/rms))
    assert math.isclose(offset_cases[0][1], c["layer_norm"][0][0])
    assert math.isclose(offset_cases[0][2], c["rms_norm"][0][0])
    assert math.isclose(offset_cases[0][1], offset_cases[1][1])
    assert not math.isclose(offset_cases[0][2], offset_cases[1][2])
    model_in = len(c["swiglu_x"][0])
    middle = len(c["swiglu_w_up"][0])
    assert all(len(c[key]) == model_in and all(len(r) == middle for r in c[key]) for key in ("swiglu_w_up","swiglu_w_gate"))
    assert len(c["swiglu_w_down"]) == middle and len(c["swiglu_w_down"][0]) == model_in
    assert 2*4096*(4*4096) == c["ffn_params_relu_d4096"] == c["ffn_params_swiglu_d4096"]
    sections = [
        section(
            "tree", "🧬 What happened next", "One paper, three families",
            p("So far we've built a translator with a reader and a writer. For sentiment analysis we might need only a verdict after reading a review. To autocomplete code we need a writer that can continue a prefix. Which half of the translator would you keep for each? That choice explains the branches below. 🌳"),
            figure(family_tree(), "How to read it: top to bottom is time and lineage; each column is one family with famous members. Within two years the architecture split three ways. Each family keeps the core you learned (attention, FFN, residuals, norms) and drops or keeps the encoder and decoder halves."),
            p(
                "**Encoder-only** models (BERT, 2018) keep just the left half of the paper's Figure 1, the encoder (Chapter 13): bidirectional self-attention over the whole input, trained by hiding words and predicting them. Great for understanding text (search, classification, embeddings), not for writing it.",
                "**Encoder-decoder** models keep the paper's full shape: T5 frames every task as text in, text out, and BART is trained as a denoiser that reconstructs corrupted text. Speech recognition (Whisper) is still encoder-decoder.",
                "**Decoder-only** models (the GPT line, then LLaMA and practically every chat model) keep just the right half, without cross-attention. This is the branch that became the LLMs you use every day. 🤖",
            ),
        ),
        section(
            "decoder-only", "➡️ Decoder-only", "Prompt and answer are one sequence",
            p("Here's the apparent paradox. We took away the reader, yet a chatbot still has to read your prompt. **Where does the prompt go?** Try putting the user's message and the assistant's reply in one buffer. At the point where the reply starts, all the prompt tokens are already to its left."),
            p(
                "Without an encoder there is nothing to cross-attend to, so the middle sub-layer of the decoder disappears. The prompt and the reply become **one** token sequence, processed with the causal mask of Chapter 10. The model's only job: predict the next token. Translation becomes “here is a German sentence: … English:” and the model continues the text.",
                "Why did this branch win for chat models? One simple objective (next-token prediction) works on any text the internet has to offer, with no labelled pairs needed. Every task can be phrased as a continuation (GPT-3, 2020, showed that big enough models learn tasks from a few examples in the prompt). And one stack of layers is simpler to scale and to serve (Chapter 21).",
            ),
            p("**One sequence, worked.** The translation task as a decoder-only model sees it (an illustrative prompt format):"),
            table(
                ["Positions", "Tokens", "Role", "May look at"],
                [
                    [f"1 to {len(prompt)}", " ".join(prompt), "prompt (given)", "itself and everything before it"],
                    [f"{len(prompt) + 1} to {len(prompt) + len(answer)}", " ".join(answer), "answer (generated one at a time)", "the whole prompt and the answer so far"],
                ],
                note=f"How to read it: one causal mask (Chapter 10) covers all {len(prompt) + len(answer)} positions. The encoder's job, reading the English, is now done by the same layers that write the German: the prompt tokens are simply earlier positions. In training on such examples, the loss is often counted only on the answer tokens.",
            ),
            eq(r"P(t_1, \dots, t_T) = \prod_{i=1}^{T} P(t_i \mid t_1, \dots, t_{i-1})", None,
               "The same autoregressive factorisation as Chapter 01, without a separate source x: the prompt is simply the first tokens of the sequence."),
            callout("🔍 About Claude, GPT-4, Gemini", "Their developers describe them as Transformer-based language models, but the exact architectures (layer counts, attention variants, data, training recipes) are not published. Everything below about “modern blocks” comes from openly documented models such as LLaMA, Mistral and GPT-2/3."),
        ),
        section(
            "block", "🔧 The modern block", "Six swaps since 2017",
            p("Removing the separate reader explains why cross-attention disappears. It doesn't explain the other differences you'll see in modern model code. Put a finger on the bottom of each stack and follow one token upward. Notice whether it meets normalisation before or after attention. That's the first of several changes we can make independently."),
            figure(blocks(), "How to read it: data flows from the bottom up in both stacks. Left: the paper's decoder layer. Right: the block of a typical open 2024 decoder-only model. Same skeleton, different parts."),
            p("One entry in the comparison deserves a quick derivation. Call the width of a token d. The original feed-forward block uses two weight matrices joining d features to 4d and back. A gated block adds a third matrix. To keep a similar number of weights, we shrink the intermediate width to two thirds of 4d, or about 8d/3. We'll do the multiplication in the activation example below."),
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
            p("**Separate placement from the choice of norm.** Give the sub-layer a simple job for a moment, returning all zeros. In the original Post-LN block the result is still Norm(x). In a Pre-LN block the result at the addition is exactly x. This little test isolates the shortcut even if both implementations use the same normalisation function."),
        ),
        section(
            "norms", "📏 RMSNorm", "Can we rescale a row without centring it?",
            p(
                f"Take Chapter 11's row {vec(r_row)}. LayerNorm first subtracts the average, so the smaller entries become negative. What if the next layer just needs the numbers kept at a manageable scale? **Can we keep every positive entry positive while we rescale the row?**",
                "RMSNorm does that by measuring the size of the entries relative to zero. Square the entries, average those squares and take the square root. That's the **root mean square** (RMS). Divide the row by that size, with a tiny adjustment for safety, then apply a learned multiplier to each feature. We'll use multipliers of one so you can see what the division does.",
            ),
            eq(r"\text{RMSNorm}(x) = \gamma \odot \frac{x}{\sqrt{\frac{1}{d}\sum_i x_i^2 + \epsilon}}", None,
               "Divide by the root-mean-square, scale by γ. No mean subtraction, no β."),
            p(f"**Worked**, on the row {vec(r_row)} that Chapter 11 fed to LayerNorm: square every entry {vec(r_sq)}, average them ({g(r_ms)}), take the square root ({r_rms:.4f}), divide: {vec(r_out, lambda v: f'{v:.3f}')}. LayerNorm would first have subtracted the mean 5; RMSNorm skips that step, so the output keeps the row's sign pattern and is not centred on 0."),
            table(
                ["Input row", "LayerNorm", "RMSNorm"],
                [[", ".join(f"{v:g}" for v in c["norm_row"][0]), ", ".join(f"{v:.3f}" for v in c["layer_norm"][0]), ", ".join(f"{v:.3f}" for v in c["rms_norm"][0])]],
                note="For the neutral scale and shift used here, the LayerNorm result is centred at zero. RMSNorm rescales the original entries and preserves their signs. A learned multiplier can change that behaviour.",
            ),
            p("**Try adding the same offset to every entry.** Think of sensors whose readings all jumped by the same amount. Is that jump a calibration error or a signal you need? Add the original mean to each entry for the second row. Use the same two rules with the learned multipliers set to one and shifts to zero."),
            table(
                ["Input", "LayerNorm, first feature", "RMSNorm, first feature"],
                [[vec(row), f"{centred:.3f}", f"{rms:.3f}"] for row, centred, rms in offset_cases],
                note="Subtracting the mean removes a shared offset exactly. RMSNorm changes the scale but still sees that offset. Whether that helps the model is a question for a trained comparison.",
            ) | {"minWidth": 320},
            code_pair("modern.rs", "rms_norm", "modern.py", "rms_norm"),
        ),
        section(
            "activations", "〰️ Smoother activations and SwiGLU", "From ReLU to gates",
            p("In Chapter 11, a detector just below zero went completely silent. Two slightly different negative inputs gave exactly the same output. **What would change if we let a small signal through?** Follow the curves just to the left of zero. Then we'll use one of those curves to control how much of a second signal gets through."),
            figure(line_chart([
                {"label": "ReLU (2017 paper)", "points": [(a[0], a[1]) for a in act], "color": "coral"},
                {"label": "GELU (BERT, GPT-2)", "points": [(a[0], a[2]) for a in act], "color": "purple", "dash": "6 4"},
                {"label": "SiLU / swish (inside SwiGLU)", "points": [(a[0], a[3]) for a in act], "color": "teal"},
            ], "Activation functions", x_label="input", y_label="output", h=340, legend="top-left"),
                "GELU and SiLU are smooth versions of ReLU that let small negative values through. Smoothness gives better-behaved gradients."),
            table(
                ["Input", "ReLU max(0, x)", "GELU", "SiLU x · σ(x)"],
                act_rows(c),
                note="How to read it: for big positive inputs all three pass the input through; for big negative ones all three give about 0. The difference is near 0, where ReLU has a hard corner and the other two bend smoothly, and even dip slightly below 0. Values from the crate; ReLU and SiLU re-derived here.",
            ),
            p("Now give each hidden feature a volume control. One projection proposes a feature value. A second projection of the same input, passed through SiLU, supplies a multiplier for it. This is a **gate**. Unlike a simple on/off switch, the multiplier can even reverse the sign. Follow the two branches until they meet at the element-by-element multiplication."),
            p(f"**Follow the shapes of the miniature below.** Our token row has {model_in} coordinates. We chose {middle} intermediate features. To gate each feature with its own number, the up branch and the gate branch each need {model_in} × {middle} weights. Multiplying corresponding entries keeps {middle} slots. A final {middle} × {model_in} matrix returns us to the original width."),
            eq(r"\text{SwiGLU}(x) = \big(\text{SiLU}(x W_{\text{gate}}) \odot x W_{\text{up}}\big)\, W_{\text{down}}", None,
               r"Two parallel projections; one, passed through SiLU, gates the other element by element. Three matrices instead of two, so the hidden width is shrunk to about $\tfrac{8}{3}d$ to keep the parameter count equal."),
            p("**Check the fraction in the comparison table.** Ignore biases and compare weights only. The old design uses two maps between d and 4d, costing 8d² weights. Give the gated version a hidden width m. Its two outward maps and one return map cost 3dm. Set the budgets equal and divide by 3d to get m = 8d/3. That's a budget choice. Nothing in the gate demands that particular width."),
            p(f"For a larger example, choose a model width of $d = 4096$. This is the width used in the LLaMA 7B example below. A ReLU FFN with $d_{{ff}} = 4d$ has $2 \\cdot d \\cdot 4d$ = {c['ffn_params_relu_d4096']:,.0f} weights; SwiGLU with $d_{{ff}} = \\tfrac{{8}}{{3}}d$ has $3 \\cdot d \\cdot \\tfrac{{8}}{{3}}d$ = {c['ffn_params_swiglu_d4096']:,.0f}. The same budget, spent on a gate. That is the ideal: $\\tfrac{{8}}{{3}} \\times 4096$ is not a whole number, so real models round, for example LLaMA 7B's hidden width of 11,008 gives {3 * 4096 * 11008:,} weights, slightly more."),
            p(f"**One row through SwiGLU**, with the crate's small random weights ($d = 4$, hidden width 6). Each hidden unit computes a gate and an “up” value from the same input row, squashes the gate with SiLU, and multiplies:"),
            table(
                ["Hidden unit", "Gate x·W_gate", "SiLU(gate)", "Up x·W_up", "SiLU(gate) × up"],
                sw_rows,
                note=f"How to read it: a gate near 0 or negative mostly shuts its unit (SiLU of a negative number is small), however large the “up” value is; a positive gate lets it through. That is the “gated” in gated linear unit. The last column times $W_{{\\text{{down}}}}$ gives the output row {vec(sw_out, lambda v: f'{v:.4f}')}, re-derived here and checked against the crate.",
            ),
            code_pair("modern.rs", "swiglu", "modern.py", "swiglu"),
        ),
        section(
            "rope", "🌀 RoPE", "Rotary position embeddings: Chapter 12's rotation, moved inside attention",
            p("“Dog bites man” still needs word order after all these changes. Could we tell attention how far apart two words are right when it compares them? A useful test is to move both words forward by the same amount. Their separation should stay the same."),
            p(
                r"Remember Chapter 12's discovery: shifting a sinusoidal encoding by $k$ positions is a rotation. **RoPE** (Su et al. 2021) uses that directly. Instead of adding a position vector to the input, it rotates each (pair of) query and key coordinates by an angle proportional to the token's position, just before the dot product. A rotation preserves length, and the dot product of two rotated vectors depends on their positions only through the **difference** of their rotation angles (it still depends on what the query and key contain, of course). So attention scores see relative positions, automatically.",
            ),
            eq(r"\text{RoPE}(q, m) \cdot \text{RoPE}(k, n) = f(q, k, m - n)", None, r"Rotate the query at position $m$ and the key at position $n$; for the same query and key vectors, the score depends on the positions only through $m - n$."),
            p(f"**Worked: rotating a query to position 42.** With $d = 4$ there are two coordinate pairs, with rotation speeds θ₀ = 1 and θ₁ = 0.01 (the same 10000^(−2i/d) frequencies as Chapter 12). Each pair turns by position × θᵢ:"),
            table(
                ["Pair i", "Query pair", "Angle = 42 × θᵢ", "Rotated pair", "Length before → after"],
                rope_rows(c),
                note="How to read it: each pair is a point on a circle that turns by its angle, using the rotation of Chapter 12 (x cos a − y sin a, x sin a + y cos a). The last column shows the length never changes: RoPE moves directions, not sizes. Checked against the crate.",
            ),
            p(r"**Why only the difference survives.** For one pair, a dot product is |q| · |k| · cos(angle between them). Rotating the query by $m\theta$ and the key by $n\theta$ changes the angle between them by $(m - n)\theta$, whatever $m$ and $n$ are separately. Sum over the pairs and the whole score depends on the positions only through $m - n$:"),
            table(
                ["Query position m", "Key position n", "m − n", "Score after RoPE"],
                [[str(int(a)), str(int(b)), str(int(a - b)), f"{sc:.6f}"] for a, b, sc in rope],
                note="The same query and key vectors throughout: pairs with the same offset (5,2), (13,10), (105,102) score identically; change the offset and the score changes. Computed by `modern::rope` and confirmed by PyTorch.",
            ),
            code_pair("modern.rs", "rope", "modern.py", "rope",
                      note="Interleaved pairing (2i, 2i+1), matching Chapter 12. Several libraries instead pair dimension i with i + d/2 (“rotate half”); it is the same idea with the coordinates arranged differently, so weights trained one way need converting."),
            p("What was held fixed in that test? The query and key **before** rotation. If you insert a word into a real prompt, earlier layers can change the contents of both vectors. Keeping their separation the same preserves the relative rotation. It doesn't promise the same prediction for a different prompt."),
        ),
        section(
            "sizes", "📐 Then and now", "The paper's base model next to a 2024 open model",
            p("How much changed in seven years? Here is the paper's base model, with the settings you met chapter by chapter, next to an openly documented 2024 model whose makers published its configuration, so we can compare real numbers instead of rumours:"),
            p("A model name such as “8B” gives an approximate count of learned numbers across the whole network. It doesn't tell you how many features one token carries. For that, find the model width. Then read the head counts and intermediate width as separate architecture choices, just as you did for the original Transformer."),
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
                note=f"The skeleton is recognisably the same: embeddings, stacked attention + FFN blocks with residuals and norms, a softmax over the vocabulary. Everything else is scale and the six swaps above: {4096 // 512}× wider, about {8e9 / 65e6:.0f}× more parameters and about {15e12 / 2.5e9:,.0f}× more training tokens.",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Architectures and their training objectives",
            p("Two models can use nearly identical blocks and still be trained for very different jobs. Try hiding a word in the middle of a sentence, then try cutting the sentence off at that word. What information can the model use in each case?"),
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
        lede="The original Transformer translated a sentence. A chat model can translate, explain a compiler error or continue a story with the same operation. We'll follow the changes that let one stack of layers read a prompt and write a reply. 🧬",
        learn=[
            "explain encoder-only, encoder-decoder and decoder-only models and what each is for",
            "list the six block-level changes since 2017 and the reason for each",
            "implement RMSNorm, SwiGLU and RoPE, and verify RoPE's relative-position property",
        ],
        sections=sections,
        joke="The Transformer in 2017: 65M parameters. In 2024: “just a small 8B model”. Inflation is wild. 💸",
    )
