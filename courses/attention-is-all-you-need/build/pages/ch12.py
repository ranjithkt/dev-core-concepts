"""Chapter 12: positional encoding."""

import math

from lib import course, paper
from lib.core import bullets, callout, code_pair, code_rust, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, heatmap, line_chart


def bag_of_words() -> str:
    s = Svg(1000, 190, "Without positions, self-attention cannot tell 'dog bites man' from 'man bites dog'")
    for k, words in enumerate([["dog", "bites", "man"], ["man", "bites", "dog"]]):
        y = 30 + k * 80
        for i, w in enumerate(words):
            s.box(40 + i * 120, y, 100, 40, w, "orange_soft", "orange", 15)
        s.arrow(420, y + 20, 520, y + 20, "ink", 2)
        s.text(470, y + 6, "attention", 11, "muted")
        for i, w in enumerate(words):
            s.box(540 + i * 120, y, 100, 40, f"{w}′", "purple_soft", "purple", 15)
    s.text(780, 176, "same vectors, just reordered: who bit whom is lost 🐕‍🦺🧍", 13, "coral", weight=800)
    return s.render()


def waves() -> str:
    s = Svg(1000, 300, "Each pair of dimensions is a sine and cosine wave of a different frequency")
    rows = [(0, "dims 0-1: wavelength 2π (fast)", "coral"), (4, "dims 8-9: slower", "purple"), (8, "dims 16-17: slower still", "teal")]
    d = 32
    for k, (i, lab, col) in enumerate(rows):
        y0 = 50 + k * 90
        s.text(20, y0 - 22, lab, 13, col, anchor="start", weight=800)
        s.line(20, y0 + 10, 980, y0 + 10, "line", 1)
        f = 1.0 / 10000 ** (2 * i / d)
        pts = " L".join(f"{20 + x * 9.6:.1f},{y0 + 10 - 28 * math.sin(x * f):.1f}" for x in [k / 8 for k in range(0, 801)])
        s.path("M" + pts, col, sw=2.4)
        for pos in range(0, 101, 10):
            s.circle(20 + pos * 9.6, y0 + 10 - 28 * math.sin(pos * f), 3, col, "white", 1)
    s.text(500, 292, "position 0 → 100 along the horizontal axis; dots every 10 positions", 12, "muted", italic=True)
    return s.render()


def rotation() -> str:
    s = Svg(560, 360, "Moving k positions rotates each sin/cos pair by a fixed angle")
    cx, cy, r = 280, 180, 130
    s.circle(cx, cy, r, "white", "line", 1.5)
    s.line(cx - 150, cy, cx + 150, cy, "line", 1)
    s.line(cx, cy - 150, cx, cy + 150, "line", 1)
    a, b = 0.6, 1.5
    s.arrow(cx, cy, cx + r * math.cos(a), cy - r * math.sin(a), "coral", 3)
    s.arrow(cx, cy, cx + r * math.cos(b), cy - r * math.sin(b), "teal", 3)
    s.path(f"M{cx + 50 * math.cos(a):.1f},{cy - 50 * math.sin(a):.1f} A50,50 0 0 0 {cx + 50 * math.cos(b):.1f},{cy - 50 * math.sin(b):.1f}", "purple", sw=2.5, arrow=True)
    s.text(cx + r * math.cos(a) + 12, cy - r * math.sin(a), "pos", 15, "coral", anchor="start", weight=800)
    s.text(cx + r * math.cos(b) + 10, cy - r * math.sin(b) - 10, "pos + k", 15, "teal", anchor="start", weight=800)
    s.text(cx + 62, cy - 60, "angle k·ωᵢ", 14, "purple", anchor="start", weight=800)
    s.text(cx + 140, cy + 18, "cos", 12, "muted")
    s.text(cx + 14, cy - 140, "sin", 12, "muted")
    s.text(cx, 345, "same rotation for every pos: a fixed matrix M_k", 13, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch12"]
    sim = [(q - 40, v) for q, v in c["similarity_to_pos40_d64"]]
    wl = c["wavelengths_d512"]
    row_e = paper.table3_rows("(E)")[0]
    sections = [
        section(
            "problem", "🔀 Attention cannot count", "Self-attention treats a sentence as a bag of words",
            p(
                "Look back at equation 1: every token is compared with every other by a dot product, and the results are summed. Nothing in it knows that “dog” came first and “man” came last. Shuffle the input rows and the output rows shuffle the same way, with exactly the same values (mathematicians call this **permutation equivariance**; it holds for self-attention with no mask and no position information, which is the situation here). For an RNN, order was built in (it reads left to right); for the Transformer, order must be injected. 🧩",
            ),
            figure(bag_of_words(), "Same three words, two meanings, identical attention outputs (just reordered). The model needs to be told where each word sits."),
            quote("§3.5 Positional Encoding", "Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some information about the relative or absolute position of the tokens in the sequence."),
        ),
        section(
            "formula", "🌊 Sines and cosines", "The paper's encoding: a different frequency for every pair of dimensions",
            eq(r"PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right)", None,
               r"$pos$ is the token's position (0, 1, 2, ...); $i$ numbers the dimension pairs (0 to 255 for $d_{\text{model}} = 512$). Even columns get a sine, odd columns the matching cosine."),
            p("Each position gets a 512-number vector, which is simply **added** to the token's embedding (after the √d_model scaling of Chapter 05). Same width, so addition works. Here are the first rows at $d_{\\text{model}} = 8$:"),
            figure(heatmap(c["pe_6x8"], [f"pos {i}" for i in range(6)], [f"{'sin' if j % 2 == 0 else 'cos'} {j // 2}" for j in range(8)], "PE for 6 positions, d_model = 8",
                           cell=64, digits=3, scale="div"), "Position 0 is (0, 1, 0, 1, ...) because sin 0 = 0 and cos 0 = 1. Coral is negative, teal positive."),
            figure(heatmap(c["heat_64x32"], None, None, "PE for 64 positions × 32 dimensions", cell=24, cell_h=9, show_values=False, scale="div",
                           row_title="position 0 → 63", col_title="dimension 0 → 31"),
                   "The whole pattern: left columns oscillate fast as the position grows, right columns barely move. Every row (position) is a unique fingerprint."),
            figure(waves(), "Three dimension pairs as waves along the position axis. Like the hands of a clock: seconds, minutes, hours. Together they pin down the position."),
            table(
                ["Pair i (d_model = 512)", "Frequency 1/10000^(2i/512)", "Wavelength (positions)"],
                [[str(r["i"]), f"{r['frequency']:.6g}", f"{r['wavelength']:,.1f}"] for r in wl],
                note="“The wavelengths form a geometric progression from 2π to 10000 · 2π” (§3.5): each pair's wavelength is a constant factor longer than the previous one. The last pair stops just short of 10000 · 2π (exactly 2π · 10000^(1 − 2/d_model)).",
            ),
            code_pair("positional.rs", "sinusoidal", "layers.py", "sinusoidal",
                      note="The PyTorch version computes 1/10000^(2i/d) as exp(−ln(10000) · 2i/d): the same number, the way most implementations write it."),
        ),
        section(
            "relative", "🔄 Relative positions for free", "Why sines and cosines, and not just the position number",
            quote("§3.5", "We chose this function because we hypothesized it would allow the model to easily learn to attend by relative positions, since for any fixed offset k, PEpos+k can be represented as a linear function of PEpos."),
            p(r"The proof is high-school trigonometry. Take one pair with frequency $\omega_i$. Moving from $pos$ to $pos + k$ adds the angle $k\omega_i$, and the angle-addition formulas say:"),
            eq(r"\begin{pmatrix} \sin(\omega(p+k)) \\ \cos(\omega(p+k)) \end{pmatrix} = \begin{pmatrix} \cos(\omega k) & \sin(\omega k) \\ -\sin(\omega k) & \cos(\omega k) \end{pmatrix} \begin{pmatrix} \sin(\omega p) \\ \cos(\omega p) \end{pmatrix}"),
            p(r"The matrix depends only on the offset $k$, not on $p$. Stack one such 2 × 2 rotation per pair along the diagonal and you get a fixed matrix $M_k$ with $PE_{pos+k} = M_k\, PE_{pos}$ for **every** position. A linear layer can learn to apply such a shift, so “look 3 tokens back” is a pattern the model can learn once and use anywhere."),
            figures((rotation(), "Each sin/cos pair is a point on a circle; moving k positions rotates it by k·ωᵢ."),),
            p(f"Checked numerically at $d_{{\\text{{model}}}} = 8$. The code stores encodings as **row** vectors and multiplies from the right, so it uses the transpose: $PE_3\\, M_5^T$ equals $PE_8$ to within {c['shift_max_error']:.1e} (floating-point noise). That is why the crate's `shift_operator` below builds each 2 × 2 block transposed."),
            code_rust("positional.rs", "shift_operator"),
            figure(line_chart([{"label": "PE(40) · PE(40 + offset)", "points": sim, "color": "purple"}], "Similarity of position 40 to nearby positions (d_model = 64)",
                              x_label="offset from position 40", y_label="dot product", h=320),
                   "Dot products between encodings peak at offset 0, are symmetric, and trend downward with distance, with small wobbles (they are sums of cosines, so the decline is not perfectly smooth). Nearby positions generally look more alike: useful raw material for attention."),
        ),
        section(
            "learned", "🎓 Learned or fixed?", "Table 3 row (E)",
            p(f"The authors also tried **learned** positional embeddings (a trainable table, one row per position, like the token embeddings). Result: perplexity {row_e[2]} and BLEU {row_e[3]}, against {paper.TABLE3[0][2]} and {paper.TABLE3[0][3]} for sinusoids. A tie. They kept the sinusoids for one reason:"),
            quote("§3.5", "We chose the sinusoidal version because it may allow the model to extrapolate to sequence lengths longer than the ones encountered during training."),
            callout("🔮 How it turned out", "A learned table simply has no row for position 600 if training stopped at 512, while sines can be computed for any position. In practice neither extrapolates well, which is why later models moved to relative schemes such as RoPE (Chapter 19) and ALiBi. RoPE, notably, reuses this chapter's rotation idea, but applies it to the queries and keys instead of adding it to the input."),
            callout("➕ Why add instead of concatenate?", "Adding mixes position into the same 512 numbers as meaning. It works because in high dimensions the model can learn to keep the two kinds of information in roughly separate directions, and concatenation would cost extra width in every layer. This is the common explanation, not something the paper argues."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to tell a Transformer where things are",
            menu([
                ("Sinusoidal absolute", "Fixed sin/cos vectors added to the input.", "This paper.", True),
                ("Learned absolute", "A trainable table of position vectors.", "Tested in Table 3 (E); BERT, GPT-2.", "tested: same quality"),
                ("Relative (Shaw et al. 2018)", "Learned vectors for clipped distances i − j inside attention.", "Shaw et al.; Transformer-XL (2019) uses a related but different relative scheme.", "came later"),
                ("T5 relative bias", "A learned scalar added to the score, per distance bucket.", "T5 (2019).", "came later"),
                ("RoPE", "Rotate queries and keys by position; scores depend on i − j.", "LLaMA, Mistral, most 2023+ LLMs.", "came later"),
                ("ALiBi", "Subtract a penalty proportional to distance from each score.", "BLOOM, MPT.", "came later"),
                ("None (NoPE)", "Rely on the causal mask alone to infer order.", "Research results for decoder-only models.", "came later"),
            ], note="Seven schemes; the paper used one and tested a second. Chapter 19 implements RoPE."),
        ),
        section(
            "quiz", "❓ Quick check", "Positional encoding",
            quiz(
                ("Why does the Transformer need positional encodings at all?", "Unmasked self-attention without position information is permutation-equivariant: it treats a sentence as an unordered set of tokens. (The encoder has no causal mask, so it would be completely blind to order.)"),
                ("What is the positional encoding of position 0?", "(0, 1, 0, 1, ...): sin(0) = 0 in even dimensions and cos(0) = 1 in odd ones."),
                ("What property motivated sines and cosines?", "For any fixed offset k, PE(pos + k) is a fixed linear function (a rotation) of PE(pos), so relative offsets are easy to learn."),
                ("Learned positions scored the same. Why keep sinusoids?", "The hope that a formula, unlike a fixed-size table, can extrapolate to longer sequences than seen in training."),
            ),
        ),
    ]
    return course.chapter_page(
        "12-positional-encoding",
        paint="order from sine waves",
        lede="Self-attention has no idea which word came first. The paper fixes that by adding a fingerprint of sine and cosine waves to every position, chosen so that “three tokens to the left” is a simple rotation. 🌊",
        learn=[
            "explain why attention needs position information",
            "compute sinusoidal encodings and describe their wavelengths",
            "prove that shifting by k positions is a fixed rotation",
        ],
        sections=sections,
        joke="Positional encoding: because “bites dog man” is not a sentence, it is a crime scene. 🐕",
    )
