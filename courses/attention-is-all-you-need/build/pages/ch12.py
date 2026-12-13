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


def g(v: float) -> str:
    return f"{v + 0.0:.4f}" if abs(v) > 1e-15 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def pe_row(pos: int, d: int):
    """The paper's formula, written out: one sin/cos pair per frequency 1/10000^(2i/d)."""
    out = []
    for i in range(d // 2):
        w = 1 / 10000 ** (2 * i / d)
        out += [math.sin(pos * w), math.cos(pos * w)]
    return out


def attention(x, wq, wk, wv):
    proj = lambda w: [[sum(r[i] * w[i][j] for i in range(len(w))) for j in range(len(w[0]))] for r in x]
    q, k, v = proj(wq), proj(wk), proj(wv)
    out = []
    for qi in q:
        sc = [sum(a * b for a, b in zip(qi, kj)) / math.sqrt(len(qi)) for kj in k]
        ex = [math.exp(z - max(sc)) for z in sc]
        w = [e / sum(ex) for e in ex]
        out.append([sum(w[j] * v[j][d] for j in range(len(v))) for d in range(len(v[0]))])
    return out


def order_rows(N):
    """Chapter 07's attention on 'the cat sat' and on the same rows reversed, without and with positions."""
    c7 = N["ch07"]
    tok, x = c7["tokens"], c7["x"]
    ws = (c7["w_q"], c7["w_k"], c7["w_v"])
    rev = list(reversed(range(len(x))))
    a = attention(x, *ws)
    b = attention([x[i] for i in rev], *ws)
    # Permutation equivariance: reversing the input only reverses the output rows.
    assert all(close(u, w) for i, j in enumerate(rev) for u, w in zip(a[j], b[i]))
    pe = [pe_row(p, len(x[0])) for p in range(len(x))]
    ap = attention([[u + w for u, w in zip(x[i], pe[i])] for i in range(len(x))], *ws)
    bp = attention([[u + w for u, w in zip(x[j], pe[i])] for i, j in enumerate(rev)], *ws)
    rows = []
    for i, t in enumerate(tok):
        j = rev.index(i)  # where token i sits in the reversed sentence
        rows.append([t, vec(a[i], lambda v: f"{v:.3f}"), vec(b[j], lambda v: f"{v:.3f}"), vec(ap[i], lambda v: f"{v:.3f}"), vec(bp[j], lambda v: f"{v:.3f}")])
    return rows


def pe_pairs(N, pos: int = 3, d: int = 8):
    want = N["ch12"]["pe_6x8"][pos]
    rows = []
    for i in range(d // 2):
        w = 1 / 10000 ** (2 * i / d)
        s_, c_ = math.sin(pos * w), math.cos(pos * w)
        assert close(s_, want[2 * i]) and close(c_, want[2 * i + 1])
        rows.append([str(i), f"1/10000^({2 * i}/{d}) = {w:g}", f"{pos} × {w:g} = {pos * w:g}", g(s_), g(c_)])
    return rows


def shift_rows(N, p0: int = 3, k: int = 5, d: int = 8):
    c = N["ch12"]
    start, want, via_m = c["pe3"][0], c["pe8"][0], c["pe3_times_m5"][0]
    rows = []
    for i in range(d // 2):
        w = 1 / 10000 ** (2 * i / d)
        s_, c_ = start[2 * i], start[2 * i + 1]
        sb, cb = math.sin(k * w), math.cos(k * w)
        ns, nc = s_ * cb + c_ * sb, c_ * cb - s_ * sb
        assert close(ns, want[2 * i], 1e-12) and close(nc, want[2 * i + 1], 1e-12) and close(ns, via_m[2 * i], 1e-12)
        rows.append([str(i), f"({g(s_)}, {g(c_)})", f"{k} × {w:g} = {k * w:g}", f"(**{g(ns)}**, **{g(nc)}**)", f"({g(want[2 * i])}, {g(want[2 * i + 1])})"])
    return rows


def build(N) -> dict:
    c = N["ch12"]
    sim = [(q - 40, v) for q, v in c["similarity_to_pos40_d64"]]
    sim_at = dict(c["similarity_to_pos40_d64"])
    for k in (0, 1, 5):
        assert close(sum(math.cos(k / 10000 ** (2 * i / 64)) for i in range(32)), sim_at[40 + k], 1e-9)
    wl = c["wavelengths_d512"]
    row_e = paper.table3_rows("(E)")[0]
    base = paper.TABLE3[0]
    sections = [
        section(
            "problem", "🔀 Attention cannot count", "Self-attention treats a sentence as a bag of words",
            p("“Dog bites man.” “Man bites dog.” Same vocabulary, very different afternoon. 🐕 We gave each word a vector, let the words exchange information and updated each row. **Which step told the encoder who bit whom?**"),
            p(
                "Look back at the paper's attention formula (its equation 1, Chapter 08): every token is compared with every other by a dot product, and the results are summed. Nothing in it knows that “dog” came first and “man” came last. Shuffle the input rows and the output rows shuffle the same way, with exactly the same values (mathematicians call this **permutation equivariance**; it holds for self-attention with no mask and no position information, which is the situation here). For an RNN, order was built in (it reads left to right); for the Transformer, order must be injected. 🧩",
            ),
            figure(bag_of_words(), "Same three words, two meanings, identical attention outputs (just reordered). The model needs to be told where each word sits."),
            p("**Seen in numbers.** Run Chapter 08's attention on “the cat sat” and on the same rows reversed, “sat cat the”. Then do both again after adding this chapter's positional encodings (at $d_{\\text{model}} = 4$):"),
            table(
                ["Token", "Output in “the cat sat”", "Output in “sat cat the”", "With positions: “the cat sat”", "With positions: “sat cat the”"],
                order_rows(N),
                note="How to read it: without positions, each word gets exactly the same output wherever it stands; the model literally cannot tell the two orders apart. With positions added, the same word gets a different output in each order, because its input now carries “I am first” or “I am last”. Computed here with Chapter 07's weights; the left two columns are Chapter 08's result.",
            ),
            quote("§3.5 Positional Encoding", "Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some information about the relative or absolute position of the tokens in the sequence."),
        ),
        section(
            "formula", "🌊 Sines and cosines", "The paper's encoding: a different frequency for every pair of dimensions",
            p("So how do you tell the model where each word sits? The authors' answer, in section 3.5 of the paper, is a fixed formula rather than anything learned: every position gets its own vector of sine and cosine waves, exactly as wide as a token (512 numbers in their base model), and it is simply added to the token's vector. Here is the formula; do not panic, the worked table right after it is friendlier than it looks: 🌊"),
            p("**Same cosine, different question.** Chapter 02 found the angle between two token vectors to compare their directions. Here the formula supplies an angle in radians from a position and a frequency. Its sine and cosine become two coordinates of a new vector. No pair of tokens is being compared yet."),
            p(f"**Count the pairs before reading the indices.** Adding two rows coordinate by coordinate requires equal widths. Each frequency contributes two coordinates, a sine and a cosine. A width of {len(c['pe_6x8'][0])} fits {len(c['pe_6x8'][0])//2} such pairs in our miniature. The paper's width of 512 fits {512//2} pairs. Pair i owns slots 2i and 2i + 1 because each earlier pair already used two slots."),
            eq(r"PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right)", None,
               r"$pos$ is the token's position (0, 1, 2, ...); $i$ numbers the dimension pairs (0 to 255 for $d_{\text{model}} = 512$). Even columns get a sine, odd columns the matching cosine."),
            p("**One row, worked.** Position 3 at $d_{\\text{model}} = 8$ has 4 pairs. Each pair has its own frequency; multiply it by the position to get an angle, then take the sine and cosine of that angle:"),
            table(
                ["Pair i", "Frequency", "Angle = position × frequency", "sin(angle) → column 2i", "cos(angle) → column 2i + 1"],
                pe_pairs(N),
                note="How to read it: the frequency shrinks by a factor of 10 per pair here (10000^(2/8) = 10), so pair 0 turns fast and pair 3 barely moves. The 8 numbers in the last two columns, interleaved, are row “pos 3” of the heat map below. Checked against the crate.",
            ),
            p("Each position gets a 512-number vector, which is simply **added** to the token's embedding (after the √d_model scaling of Chapter 05). Same width, so addition works. Here are the first rows at $d_{\\text{model}} = 8$:"),
            figure(heatmap(c["pe_6x8"], [f"pos {i}" for i in range(6)], [f"{'sin' if j % 2 == 0 else 'cos'} {j // 2}" for j in range(8)], "PE for 6 positions, d_model = 8",
                           cell=64, digits=3, scale="div"), "Position 0 is (0, 1, 0, 1, ...) because sin 0 = 0 and cos 0 = 1. Coral is negative, teal positive."),
            figure(heatmap(c["heat_64x32"], None, None, "PE for 64 positions × 32 dimensions", cell=24, cell_h=9, show_values=False, scale="div",
                           row_title="position 0 → 63", col_title="dimension 0 → 31"),
                   "The whole pattern: left columns oscillate fast as the position grows, right columns barely move. Every row (position) is a unique fingerprint."),
            p("**A binary counter, made smooth.** Count in binary: the last bit flips every step, the next every 2 steps, the next every 4, and together the bits spell out every number uniquely. The positional encoding is the same idea with smooth waves instead of hard bits: the first pairs swing fast, later ones ever more slowly, and the combination is different for every position. Smooth matters, because neighbouring positions then get similar vectors, which the dot products of attention can exploit."),
            figure(waves(), "Three dimension pairs as waves along the position axis. Like the hands of a clock: seconds, minutes, hours. Together they pin down the position."),
            table(
                ["Pair i (d_model = 512)", "Frequency 1/10000^(2i/512)", "Wavelength (positions)"],
                [[str(r["i"]), f"{r['frequency']:.6g}", f"{r['wavelength']:,.1f}"] for r in wl],
                note="“The wavelengths form a geometric progression from 2π to 10000 · 2π” (§3.5): each pair's wavelength is a constant factor longer than the previous one. The last pair stops just short of 10000 · 2π (exactly 2π · 10000^(1 − 2/d_model)). How to read it: the wavelength is how many positions it takes for that pair to come back to where it started.",
            ),
            code_pair("positional.rs", "sinusoidal", "layers.py", "sinusoidal",
                      note="The PyTorch version computes 1/10000^(2i/d) as exp(−ln(10000) · 2i/d): the same number, the way most implementations write it."),
            p("**Why give different pairs different speeds?** A clock with only a minute hand shows nearly the same reading again an hour later. A slower hour hand helps distinguish those readings. Likewise, a fast pair can change noticeably between neighbours while a slower pair is useful over a longer span. The combination gives the network clues at several scales."),
        ),
        section(
            "relative", "🔄 Relative positions for free", "Why sines and cosines, and not just the position number",
            p("Insert “Yesterday” at the start of the sentence. Every word moves, but “dog” is still one place before “bites”. We'd like the model to recognise that relationship wherever the pair lands. Watch for the authors' word **hypothesized**. Proving a property of the numbers leaves open how a trained head will use it."),
            quote("§3.5", "We chose this function because we hypothesized it would allow the model to easily learn to attend by relative positions, since for any fixed offset k, PEpos+k can be represented as a linear function of PEpos."),
            p(r"The useful fact is that we can shift a pair with a small rotation. Take one pair with frequency $\omega_i$. Moving from $pos$ to $pos + k$ adds the angle $k\omega_i$, and the angle-addition formulas say:"),
            p("Each rotation reads a sine and a cosine and writes a shifted sine and cosine. Two inputs, two outputs, so it needs a 2 × 2 matrix. This time the entries come from a formula for the shift. **A matrix does not have to contain trainable weights.** In this equation the pair stands upright as a column, so the matrix goes on the left. The row-vector version uses its transpose on the right."),
            eq(r"\begin{pmatrix} \sin(\omega(p+k)) \\ \cos(\omega(p+k)) \end{pmatrix} = \begin{pmatrix} \cos(\omega k) & \sin(\omega k) \\ -\sin(\omega k) & \cos(\omega k) \end{pmatrix} \begin{pmatrix} \sin(\omega p) \\ \cos(\omega p) \end{pmatrix}"),
            p(r"The matrix depends only on the offset $k$, not on $p$. Stack one such 2 × 2 rotation per pair along the diagonal and you get a fixed matrix $M_k$ with $PE_{pos+k} = M_k\, PE_{pos}$ for **every** position. A linear layer can learn to apply such a shift, so “look 3 tokens back” is a pattern the model can learn once and use anywhere."),
            figures((rotation(), "Each sin/cos pair is a point on a circle; moving k positions rotates it by k·ωᵢ."),),
            p("**Worked: from position 3 to position 8** ($k = 5$, $d_{\\text{model}} = 8$). For each pair, rotate the (sin, cos) point by the angle $5\\omega_i$ with the formula above, and compare with the encoding of position 8 computed directly:"),
            table(
                ["Pair i", "(sin, cos) at position 3", "Rotation angle 5ωᵢ", "Rotated", "PE at position 8, computed directly"],
                shift_rows(N),
                note="How to read it: the rotated column and the last column agree to every digit shown. The rotation only needed the offset 5, never the starting position 3: that is the whole point.",
            ),
            p(f"Checked numerically for the whole vector at $d_{{\\text{{model}}}} = 8$. The code stores encodings as **row** vectors and multiplies from the right, so it uses the transpose: $PE_3\\, M_5^T$ equals $PE_8$ to within {c['shift_max_error']:.1e} (floating-point noise). That is why the crate's `shift_operator` below builds each 2 × 2 block transposed."),
            code_rust("positional.rs", "shift_operator"),
            figure(line_chart([{"label": "PE(40) · PE(40 + offset)", "points": sim, "color": "purple"}], "Similarity of position 40 to nearby positions (d_model = 64)",
                              x_label="offset from position 40", y_label="dot product", h=320),
                   "Dot products between encodings peak at offset 0, are symmetric, and trend downward with distance, with small wobbles (they are sums of cosines, so the decline is not perfectly smooth). Nearby positions generally look more alike: useful raw material for attention."),
            p(f"**Why that curve has that shape.** Multiply out the dot product pair by pair: sin a sin b + cos a cos b = cos(a − b), so $PE_p \\cdot PE_{{p+k}} = \\sum_i \\cos(k\\omega_i)$. The chart shows a **dot product**. Each coordinate pair contributes a cosine, and the sum can exceed 1. Cosine similarity would also divide by both vector lengths. The position $p$ cancels out completely, so the dot product depends only on the offset $k$, which is why the curve is symmetric and would look the same around any position. At $k = 0$ every term is cos 0 = 1, giving {sim_at[40]:g} = the 32 pairs of $d_{{\\text{{model}}}} = 64$; at $k = 1$ the sum is {sim_at[41]:.4f}, exactly the chart's value (checked)."),
            p("**Try shifting just one end.** If both words move together, the difference between their positions stays the same. If only the second word moves, that difference changes. The formula lets a head use a cue about distance. It doesn't force the head to prefer nearby words, and these dot products between position vectors alone don't tell us the final attention weights."),
        ),
        section(
            "learned", "🎓 Learned or fixed?", "Could the model learn its own position table?",
            p("Chapter 05 stored a vector for every token ID. Why not do the same for position IDs and let training fill the rows? The authors tested that shortcut. In group (E) of Table 3, lower perplexity means better next-token prediction and higher BLEU means a closer match to human translations. Chapter 17 explains the scoring. Compare the two results here, then ask what happens at a position the model never saw in training."),
            p(f"The authors also tried **learned** positional embeddings (a trainable table, one row per position, like the token embeddings). Result: perplexity {row_e[2]} and BLEU {row_e[3]}, against {base[2]} and {base[3]} for sinusoids. Their scores were close. Here's the advantage the authors hoped for when they kept the sinusoids."),
            quote("§3.5", "We chose the sinusoidal version because it may allow the model to extrapolate to sequence lengths longer than the ones encountered during training."),
            table(
                ["", "Sinusoidal (the paper)", "Learned table (Table 3 row E)"],
                [
                    ["Parameters", "none: a formula", "one 512-number row per position, up to a maximum length fixed in advance"],
                    ["Position longer than any seen in training", "can be computed, though the model never saw it", "needs an allocated row, which may never have been trained"],
                    ["Relative shifts", "a fixed rotation, by construction", "whatever training happens to learn"],
                    ["Quality on the dev set", f"PPL {base[2]}, BLEU {base[3]}", f"PPL {row_e[2]}, BLEU {row_e[3]}"],
                ],
                note="How to read it: the last row gives very similar development scores. It does not test extrapolation. The first three rows are the reasons one might still prefer the formula.",
            ),
            callout("🔮 How it turned out", "Think of a fixed-size array versus a function. An index outside the allocated table fails. A spare row may exist but have received no training. The formula can return a vector for a new position, but the rest of the network may still use it badly. This is the gap between being able to run on a longer input and being able to translate it well. Later designs include RoPE (Chapter 19) and ALiBi. RoPE, notably, reuses this chapter's rotation idea, but applies it to the queries and keys instead of adding it to the input."),
            callout("➕ Why add instead of concatenate?", "Adding mixes position into the same 512 numbers as meaning. It works because in high dimensions the model can learn to keep the two kinds of information in roughly separate directions, and concatenation would cost extra width in every layer. This is the common explanation, not something the paper argues."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to tell a Transformer where things are",
            p("Some designs give a token its own address. Others tell a pair of tokens how far apart they are. Look for where the position information enters, in the input row or during the comparison."),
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
