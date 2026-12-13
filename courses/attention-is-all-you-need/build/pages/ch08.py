"""Chapter 08: equation 1, the sqrt(d_k) scaling, footnote 4's variance argument, softmax saturation."""

import math

from lib import course
from lib.paper import TABLE3
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap, line_chart


def pipeline() -> str:
    s = Svg(1000, 200, "Scaled dot-product attention, as drawn in Figure 2 (left) of the paper, laid on its side")
    steps = [("Q, K", "inputs", "orange"), ("MatMul", "Q Kᵀ", "purple"), ("Scale", "÷ √d_k", "coral"), ("Mask", "optional", "muted"),
             ("SoftMax", "per row", "teal"), ("MatMul", "× V", "purple")]
    for i, (lab, sub, col) in enumerate(steps):
        x = 20 + i * 165
        fill = "gray_soft" if col == "muted" else f"{col}_soft"
        s.box(x, 60, 140, 64, lab, fill, col if col != "muted" else "line", 16, sub=sub)
        if i:
            s.arrow(x - 25, 92, x - 2, 92, "ink", 2)
    s.text(840, 150, "V joins here ⤴", 13, "teal", weight=800)
    s.text(500, 180, "output: n × d_v, one blended value vector per query", 13, "muted", italic=True)
    return s.render()


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def scaled_rows(c, tok, d_k: int = 2):
    """Every query row: raw scores, divided by sqrt(d_k), softmax; checked against the crate."""
    rows = []
    for t, raw, sc, w, uw in zip(tok, c["raw_scores"], c["scaled_scores"], c["weights"], c["unscaled_weights"]):
        mine = [r / math.sqrt(d_k) for r in raw]
        ex = [math.exp(z) for z in mine]
        assert all(close(a, b) for a, b in zip(mine, sc)) and all(close(e / sum(ex), ww) for e, ww in zip(ex, w))
        rows.append([t, vec(raw), vec(sc, lambda v: f"{v:.3f}"), vec(uw, lambda v: f"{v:.3f}"), f"**{vec(w, lambda v: f'{v:.3f}')}**"])
    return rows


def output_terms(c, v, i: int = 0):
    w, out = c["weights"][i], c["output"][i]
    got = [sum(w[j] * v[j][d] for j in range(len(w))) for d in range(len(out))]
    assert all(close(a, b) for a, b in zip(got, out))
    return " + ".join(f"{ww:.3f}×{vec(vv)}" for ww, vv in zip(w, v)), vec(out, lambda x: f"{x:.3f}")


def gap_rows(c, gaps=(0, 1, 2, 4, 6, 8, 10, 15, 20)):
    rows = []
    by_gap = {gap: (pw, d) for gap, pw, d in c["two_class_gradient"]}
    for gap in gaps:
        pw, d = by_gap[float(gap)]
        assert close(pw, 1 / (1 + math.exp(-gap))) and close(d, pw * (1 - pw))
        rows.append([g(gap), f"{pw:.6g}", f"{1 - pw:.3g}", f"**{d:.3g}**"])
    return rows


def sat_rows(su, ss, d_k: int = 64):
    rows = []
    for i, (a, pa, b, pb) in enumerate(zip(su["scores"], su["probs"], ss["scores"], ss["probs"])):
        assert close(a / math.sqrt(d_k), b, 1e-9)
        rows.append([f"k{i + 1}", f"{a:.2f}", f"{pa:.2g}", f"{b:.3f}", f"{pb:.3f}"])
    return rows


def build(N) -> dict:
    c = N["ch08"]
    tok = ["the", "cat", "sat"]
    var = c["variance"]
    su, ss = c["saturation_unscaled"], c["saturation_scaled"]
    two = [(gap, d) for gap, _, d in c["two_class_gradient"]]
    terms, out0 = output_terms(c, N["ch07"]["v"])
    rows_b = [r for r in TABLE3 if r[0] in ("base", "(B)")]
    gap_u = sorted(su["scores"])[-1] - sorted(su["scores"])[-2]
    gap_s = sorted(ss["scores"])[-1] - sorted(ss["scores"])[-2]
    enc = N["ch14"]["encoder_layer_d512"]
    slopes = {gap: d for gap, _, d in c["two_class_gradient"]}
    slope0, slope10 = slopes[0.0], slopes[10.0]
    bleu_drop = rows_b[0][3] - min(r[3] for r in rows_b)
    key_width = len(N["ch07"]["k"][0])
    first_value = [row[0] for row in N["ch07"]["v"]]
    scaling_cases = []
    for label, divisor in [("No division", 1), ("Divide by the square root", math.sqrt(key_width)), ("Divide by the full width", key_width)]:
        scores = c["raw_scores"][0]
        numerators = [math.exp((s - max(scores)) / divisor) for s in scores]
        weights = [v / sum(numerators) for v in numerators]
        assert weights.index(max(weights)) == 1
        scaling_cases.append((label, divisor, weights, sum(w*v for w, v in zip(weights, first_value))))
    for case, expected in zip(scaling_cases, [N["ch07"]["unscaled_output"], c["output"]]):
        assert math.isclose(case[3], expected[0][0])
    assert scaling_cases[0][3] < scaling_cases[1][3] < scaling_cases[2][3]
    sections = [
        section(
            "equation", "⚖️ Equation 1", "Every symbol, named",
            p("In Chapter 07, “the” gave more weight to “cat” than to “sat”. A wider model adds up more terms in each dot product. **Should adding coordinates make attention more certain, even before the model has learned anything useful?** If the gaps between scores grow, softmax can give almost the entire mix to one word. Look for the division just before softmax that keeps this effect in check."),
            p("The authors call this operation **scaled dot-product attention** and number it equation 1 in section 3.2.1. Find $QK^T$ in the numerator. That's our familiar grid `S`. Each cell still starts as `score(Q[i], K[j])`. The new step divides every raw score by the same number before softmax sees the row."),
            p("Why does the divisor use the width of the key? Count what goes into **one** score. Each matched pair of coordinates contributes one product to its sum. A longer sentence gives us more scores. A wider key gives us more terms inside each score. The square root is correcting for the second effect."),
            eq(r"\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{Q K^{T}}{\sqrt{d_k}}\right) V", "(1)"),
            p("Read the subscripts as units. The number of questions is `n_q`. The number of candidate records is `n_k`. Each record pairs one key with one value. The key width `d_k` also fixes the query width. The value width `d_v` tells us the size of the answer. Different letters matter even when the toy numbers happen to match."),
            p("Read it from the inside out, the way the computer runs it: multiply $Q$ by $K^T$, divide every entry by $\\sqrt{d_k}$, softmax each row, multiply by $V$. In type-signature terms it is `fn attention(q: [n_q × d_k], k: [n_k × d_k], v: [n_k × d_v]) -> [n_q × d_v]`: one output row per query, as wide as a value."),
            table(
                ["Symbol", "Shape", "Meaning", "Seen in"],
                [
                    ["$Q$", "$n_q \\times d_k$", "queries, one row per position asking", "Ch 07"],
                    ["$K$", "$n_k \\times d_k$", "keys, one row per position being asked", "Ch 07"],
                    ["$V$", "$n_k \\times d_v$", "values, what each position hands over", "Ch 07"],
                    ["$QK^T$", "$n_q \\times n_k$", "every query dotted with every key", "Ch 02, 07"],
                    ["$d_k$", "a number (64 in the paper)", "the width of queries and keys", "§3.2.2"],
                    ["$\\sqrt{d_k}$", "a number (8 in the paper)", "the scaling factor: the subject of this chapter", "footnote 4"],
                    ["softmax", "applied per row", "scores to weights that sum to 1", "Ch 04"],
                    ["$(\\dots)\\,V$", "$n_q \\times d_v$", "weighted sum of values", "Ch 07"],
                ],
            ),
            figure(pipeline(), "The paper draws equation 1 as a small flowchart in its Figure 2 (left side); here it is laid on its side as a pipeline. How to read it: left to right is the order of computation; the grey box is optional. The mask step is the decoder's causal mask, or a padding mask when a batch contains padding (Chapter 10)."),
            quote("§3.2.1 Scaled Dot-Product Attention", "We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values."),
        ),
        section(
            "running", "🔢 The running example, scaled", "Same numbers as Chapter 07, plus one division",
            p("Keep the queries, keys and values fixed. Change just the division. Before looking at the new weights, make two predictions about the row for “the”. Will “cat” still win? Will it win by as much? 🐈"),
            p(r"Here $d_k = 2$, so every raw score is divided by $\sqrt{2} \approx 1.414$ before the softmax. All three rows, with the unscaled weights from Chapter 07 for comparison:"),
            table(
                ["Query", "Raw scores Q Kᵀ", "÷ √2", "Weights without scaling (Ch 07)", "Weights with scaling (equation 1)"],
                scaled_rows(c, tok),
                note=f"How to read a row: dividing shrinks every gap by the same factor, so the ranking never changes, but the exponential has less to exaggerate. In row “the” the gap between “cat” and “sat” shrinks from 2 to {2 / math.sqrt(2):.3f}, and the weight ratio from e² ≈ {c['unscaled_weights'][0][1] / c['unscaled_weights'][0][2]:.1f} to e^{2 / math.sqrt(2):.3f} ≈ {c['weights'][0][1] / c['weights'][0][2]:.1f}.",
            ),
            figures(
                (heatmap(c["raw_scores"], tok, tok, "Q Kᵀ", cell=60, digits=0, hi="purple"), "Raw scores"),
                (heatmap(c["scaled_scores"], tok, tok, "Q Kᵀ / √2", cell=60, digits=3, hi="purple"), "Scaled by 1/√d_k"),
                (heatmap(c["weights"], tok, tok, "softmax", cell=60, digits=3, hi="teal"), "Weights (rows sum to 1)"),
            ),
            p(f"The last step is unchanged from Chapter 07: blend the values with the new weights. Row “the”: {terms} = **{out0}**, a little less “cat” than before because the weights are a little less extreme."),
            figure(heatmap(c["output"], tok, ["out1", "out2"], "Attention(Q, K, V)", cell=70, digits=3, hi="teal"), "The final output of equation 1 for “the cat sat”. With $d_k = 2$ the difference is mild; with $d_k = 64$ it is dramatic, as the rest of this chapter shows."),
            p("**If “cat” still wins, why divide at all?** Try returning only the winning value. That program would give the same answer in every row below. Attention actually blends all the values. Let's compare the first coordinate it returns for “the” when we change only the divisor."),
            table(
                ["Scoring rule", "Cat share", "Sat share", "Output slot 1"],
                [[f"{label} ({divisor:.3f})", f"{w[1]:.1%}", f"{w[2]:.1%}", f"{out:.3f}"] for label, divisor, w, out in scaling_cases],
                note=f"The numbers in brackets are divisors. The first coordinates of the values for “the”, “cat” and “sat” are {vec(first_value)}. Giving less weight to “cat” lets more of the other two values through. The first two rows reproduce Chapters 07 and 08. The last row tests an alternative we devised for comparison.",
            ) | {"minWidth": 320},
            code_pair("attention.rs", "scaled_dot_product_attention", "attention.py", "scaled_dot_product_attention",
                      note="The Rust function keeps scores and weights so this course can draw them. PyTorch's built-in `F.scaled_dot_product_attention` returns only the output, and on a GPU it may dispatch to fused kernels such as FlashAttention, depending on device, data type and shapes (Chapter 21). The cross-check confirms all three agree here."),
        ),
        section(
            "footnote4", "🔍 Footnote 4", "Why wider random vectors give more spread in the scores",
            p("Why divide by $\\sqrt{d_k}$ at all, and why that number? Try a little experiment before looking at a trained model. Fill two vectors with independent random numbers. Repeat the comparison many times, then make the vectors wider. Does the **average** score move, or do the individual scores spread further apart? The authors' footnote 4 separates those questions."),
            quote("Footnote 4", "To illustrate why the dot products get large, assume that the components of q and k are independent random variables with mean 0 and variance 1. Then their dot product, q · k = Σ qi ki, has mean 0 and variance dk."),
            p("**The intuition first: a random walk.** Flip a coin 64 times and take a step forward for heads, back for tails. On average you end where you started, but you are rarely exactly there: the typical distance from the start is √64 = 8 steps. A dot product of random vectors is the same walk: 64 terms $q_i k_i$, each randomly positive or negative, adding up. The more terms, the further the sum typically wanders, growing like the square root of the count."),
            p("**How do we measure that wandering?** The mean tells us where the scores are centred. Positive and negative misses can cancel, so we square each distance from the mean before averaging. That average is the **variance**. Its square root, the **standard deviation**, puts the spread back in the original units. Read $E$ as the average over repeated draws."),
            p("The authors give each input coordinate mean zero and variance one to isolate what changes with the width. Independence lets us do the arithmetic below. Learned queries and keys need not obey those assumptions exactly."),
            bullets(
                r"**Mean.** Each term $q_i k_i$ has mean $E[q_i]\,E[k_i] = 0 \times 0 = 0$ (independence lets us multiply means). A sum of zero-mean terms has mean 0.",
                r"**Variance of one term.** For any number drawn at random, the variance is the mean of its square minus the square of its mean. Here $\text{Var}(q_i k_i) = E[q_i^2 k_i^2] - (E[q_i k_i])^2$. The last term is zero. Independence lets us split the first term into $E[q_i^2]\,E[k_i^2]$. Each coordinate has mean zero, so its mean square equals its variance. That gives $1 \times 1 = 1$.",
                r"**Variance of the sum.** Independent terms: variances add. $d_k$ terms of variance 1 give variance $d_k$, so the typical size (standard deviation) of $q \cdot k$ is $\sqrt{d_k}$.",
                r"**The fix.** Dividing by $\sqrt{d_k}$ divides the variance by $d_k$, back to 1, whatever the dimension. With $d_k = 64$ the paper divides by 8.",
            ),
            eq(r"\operatorname{Var}(q \cdot k) = \sum_{i=1}^{d_k} \operatorname{Var}(q_i k_i) = d_k \quad\Longrightarrow\quad \operatorname{Var}\!\left(\frac{q \cdot k}{\sqrt{d_k}}\right) = \frac{d_k}{d_k} = 1"),
            p("Do not trust algebra? Neither does the Rust crate. It draws 20,000 random pairs for each $d_k$ and measures:"),
            table(
                ["d_k", "measured mean of q·k", "measured variance of q·k", "typical size √variance (theory √d_k)", "variance after ÷ √d_k"],
                [[str(r["d_k"]), f"{r['mean']:.3f}", f"{r['variance']:.2f}", f"{math.sqrt(r['variance']):.2f} ({math.sqrt(r['d_k']):.2f})", f"{r['scaled_variance']:.3f}"] for r in var],
                note="How to read it: the mean stays near 0, the variance tracks d_k (theory: exactly d_k), and so the typical score size grows like √d_k: about 8 at the paper's d_k = 64. After scaling the variance sits at about 1 for every dimension.",
            ),
            figure(line_chart([
                {"label": "variance of q·k", "points": [(r["d_k"], r["variance"]) for r in var], "color": "coral", "markers": True},
                {"label": "after ÷ √d_k", "points": [(r["d_k"], r["scaled_variance"]) for r in var], "color": "teal", "markers": True},
            ], "Variance of dot products versus dimension", x_label="d_k (log scale)", y_label="variance (log scale)", x_log=True, y_log=True, legend="top-left"),
                "Both axes are logarithmic. Follow the coral line as the width doubles. The variance roughly doubles too, so the standard deviation grows like √d_k. The teal line shows the variance after scaling staying near one."),
            p("**Why stop at the square root?** Imagine making the queries and keys wider under the footnote's assumptions. The score spread grows like the square root of the width. Divide by the full width and the spread shrinks to the reciprocal of that square root. With enough coordinates, softmax would start by giving almost equal shares. The square root keeps the starting spread steady. The goal is to let training decide how sharp a preference should become."),
        ),
        section(
            "saturation", "🧊 When one score pulls too far ahead", "Softmax saturates and gradients vanish",
            p(
                "In exact arithmetic, adding the same constant to every score leaves softmax unchanged (Chapter 04). The danger is a **gap**. When one score pulls far ahead, one weight goes to almost exactly 1 and the rest to almost 0. The softmax **saturates**. In that regime, wiggling a score barely changes the output, so the learning signal reaching the queries and keys through those weights can become tiny. The value receiving most of the weight can still learn.",
                r"For two options with score gap $g$, the winner's probability is $p = 1/(1 + e^{-g})$ and its slope with respect to $g$ is $p(1 - p)$. Step by step:",
            ),
            table(
                ["Score gap g", "Winner's weight p", "Loser's weight 1 − p", "Slope p(1 − p): how much learning can move it"],
                gap_rows(c),
                note=f"How to read it: at a gap of 0 the two options share the weight and the slope is at its maximum, 0.25. Every extra point of gap multiplies the loser's weight, and the slope, by about e⁻¹ ≈ 0.37. By a gap of 10 the slope is about {slope0 / slope10:,.0f} times smaller than at 0: the gradient has all but vanished.",
            ),
            figure(line_chart([{"label": "slope p(1 − p)", "points": two, "color": "purple"}], "Gradient through a two-way softmax",
                              x_label="score gap between the two options", y_label="gradient", w=760, h=300),
                   "The gradient collapses as the gap grows. Unscaled dot products at d_k = 64 routinely produce gaps of 10 or more."),
            p(f"The experiment: one random query against 8 random keys, all with $d_k = 64$ standard-normal entries (exactly footnote 4's assumptions). Every score, before and after the division by √64 = 8:"),
            table(
                ["Key", "Unscaled score", "Unscaled weight", "Scaled score (÷ 8)", "Scaled weight"],
                sat_rows(su, ss),
                note=f"How to read it: the unscaled scores spread from {min(su['scores']):.1f} to {max(su['scores']):.1f}, exactly the ±8-ish spread footnote 4 predicts, and the top two are {gap_u:.1f} apart. Softmax hands the winner {su['max_p']:.4f} of the weight. Divided by 8, the gap is {gap_s:.2f}, the winner gets {ss['max_p']:.2f} and the others keep real shares.",
            ),
            figures(
                (bar_chart([(f"k{i + 1}", v, "#b83d50") for i, v in enumerate(su["probs"])], "Unscaled", w=460, h=280, y_label="weight", digits=2),
                 f"Without scaling: max weight {su['max_p']:.4f}, entropy {su['entropy']:.3f}, largest gradient entry {su['max_jacobian']:.4f}. Saturated. 🥶"),
                (bar_chart([(f"k{i + 1}", v, "#006f69") for i, v in enumerate(ss["probs"])], "Scaled by 1/8", w=460, h=280, y_label="weight", digits=2),
                 f"With ÷ √64: max weight {ss['max_p']:.3f}, entropy {ss['entropy']:.3f}, largest gradient entry {ss['max_jacobian']:.2f}. Alive and learning. 🌱"),
            ),
            p(f"**Entropy** (in the captions) measures how spread out a distribution is: 0 for all weight on one key, ln 8 ≈ {math.log(8):.2f} for an even split over 8 keys. The “largest gradient entry” is the biggest slope of any weight with respect to any score: {su['max_jacobian'] / ss['max_jacobian']:.1e} times smaller without scaling. That is the whole case for the division in one number."),
            quote("§3.2.1", "We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients. To counteract this effect, we scale the dot products by 1/√dk."),
            callout("🌡️ It is a temperature", r"Dividing scores by $\sqrt{d_k}$ is softmax with temperature $T = \sqrt{d_k}$ (Chapter 04). The paper picks the temperature that keeps scores at unit scale at initialisation. Training can still learn sharp attention when it is useful (Chapter 18's plots show some very sharp heads); it just does not start out frozen."),
        ),
        section(
            "additive", "🥊 Dot versus additive", "Why the paper did not just use Bahdanau's attention",
            p("Chapter 06 gave us another scoring rule, a small neural network. If dot products need this special handling, why bother with them? Look for the words **without scaling** in the authors' comparison. They change which versions of the two methods are being compared."),
            quote("§3.2.1", "While for small values of dk the two mechanisms perform similarly, additive attention outperforms dot product attention without scaling for larger values of dk [3]."),
            p(
                "Reference [3] (Britz et al. 2017) had found that unscaled dot-product attention fell behind additive attention at large dimensions. The saturation story explains why. Additive scores pass through tanh (Chapter 06), so each score is a sum of numbers between −1 and 1: bounded no matter how wide the vectors are (in Chapter 06's example they all landed between 1 and 2). Dot products have no such cap and grow like √d_k. The paper's fix gives dot products the same good behaviour with one division, and keeps their speed (one matmul).",
                "The paper's Table 3, the authors' list of experiments that change one setting at a time (Chapter 17 walks through all of it), tests the other direction in the rows it labels (B): what if the keys are **narrower**? Smaller $d_k$ means cheaper scores but a cruder match:",
            ),
            table(
                ["Model", "d_k", "Dev perplexity", "Dev BLEU", "Parameters (millions)"],
                [[r[0], str(r[1].get("d_k", 64)), f"{r[2]:.2f}", f"{r[3]:.1f}", str(r[4])] for r in rows_b],
                note=f"How to read it: lower perplexity and higher BLEU are better (Chapters 04 and 17). Shrinking d_k from 64 to 16 costs {bleu_drop:.1f} BLEU. The authors read this as “determining compatibility is not easy”, and suggest a more sophisticated compatibility function than the dot product might help.",
            ),
        ),
        section(
            "matrix", "🧮 All queries at once", "Why this is fast, and what it costs",
            p("A grid shape and the cost of building it answer different questions. In the next calculation, the first two factors count output cells. The third counts how many coordinate pairs go into each cell. That last factor affects the work but disappears from the result."),
            p("Can a GPU start working on the last query while it's still working on the first? Count the independent dot products, then look for the point where one operation really does need another one's result."),
            p(
                r"For a sentence of $n$ tokens, $QK^T$ is $n \times n$: $n^2$ dot products of length $d_k$, so about $n^2 d_k$ multiply-adds; weights $\times V$ costs about $n^2 d_v$ more. Within each of the two stages the entries are independent, so a GPU computes them in parallel (the second stage waits for the first stage's softmax). That $n^2$ is both the superpower (every pair connected in one step) and the cost that makes long contexts expensive (Chapters 14 and 21).",
                f"**Worked for one sentence.** A 25-token sentence in one base-model head: $QK^T$ is 25 × 25 × 64 = {25 * 25 * 64:,} multiply-adds, and weights × V the same again. Over 8 heads that is {2 * 25 * 25 * 64 * 8:,} per attention layer. The weight grid itself is just {25 * 25} numbers per head.",
            ),
            table(
                ["Sentence length n", "Q, K, V and output projections", "The n × n attention part", "Feed-forward", "Attention part's share"],
                [[f"{int(r['n']):,}", f"{r['projections']:,.0f}", f"{r['attention_matrix']:,.0f}", f"{r['feed_forward']:,.0f}", f"{r['attention_share']:.0%}"] for r in enc],
                note="Multiply-adds for one encoder layer of the base model, from the Rust crate (Chapter 14 builds the full comparison). How to read it: at sentence lengths like the paper's, the n × n part is a small slice of the work and the per-token layers dominate; at tens of thousands of tokens it takes over, which is why long-context models need the tricks of Chapter 21.",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to keep attention scores well-behaved",
            p("Our division left the winner in each row alone and changed the size of its lead. Some alternatives change the vectors going in. Others change how scores become weights. Look for where each method intervenes."),
            menu([
                ("No scaling", "Plain dot product.", "Luong et al. 2015.", "rejected: saturates at large d_k"),
                ("÷ √d_k", "Divide by the expected size of a random dot product.", "This paper; nearly every Transformer since.", True),
                ("÷ d_k", "Stronger scaling, motivated by how training dynamics change with width.", "μP (maximal update parametrisation, 2021 onward).", "came later"),
                ("Learned temperature", "Let the model learn the divisor.", "Some vision and retrieval models.", "came later"),
                ("QK-norm", "Normalise q and k (LayerNorm or RMSNorm) before the dot product.", "Some large 2023+ models, for training stability.", "came later"),
                ("Cosine attention", "Take the cosine of the angle between query and key, then apply a learned scale. This removes their lengths before scaling.", "Swin Transformer v2 (2021).", "came later"),
            ], note="The 2017 choice is the simplest that works, and it is still the default."),
        ),
        section(
            "quiz", "❓ Quick check", "Scaled dot-product attention",
            quiz(
                ("If d_k = 256 and q, k have independent, zero-mean, unit-variance entries, what is the standard deviation of q · k?", "√256 = 16. After dividing by √d_k it becomes 1."),
                ("Why can a saturated attention row make it hard to change where a query looks?", "When one weight is ≈ 1 and the rest ≈ 0, small changes to the scores barely change the weights, so the gradients flowing back through softmax are nearly zero."),
                ("What does dividing by √d_k correspond to, in Chapter 04's terms?", "Softmax with temperature √d_k: a flatter starting distribution."),
                ("The paper's d_k is 64. What exactly does it divide the scores by?", "√64 = 8."),
            ),
        ),
    ]
    return course.chapter_page(
        "08-scaled-dot-product",
        paint="and the √d_k mystery",
        lede="Equation 1 is Chapter 07 plus one division. That division has a footnote, and the footnote is a neat bit of probability: under the paper's assumptions the spread of the scores grows like √d_k. Large gaps can make softmax so certain that almost no learning signal gets through. We will prove it on paper and then by experiment. ⚖️",
        learn=[
            "read equation 1 symbol by symbol with shapes",
            "derive footnote 4's variance result and check it numerically",
            "explain softmax saturation and why scaling fixes it",
        ],
        sections=sections,
        joke="Dividing by √d_k: the paper's way of telling the dot products to calm down. 🧘",
    )
