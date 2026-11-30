"""Chapter 08: equation 1, the sqrt(d_k) scaling, footnote 4's variance argument, softmax saturation."""

import math

from lib import course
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


def build(N) -> dict:
    c = N["ch08"]
    tok = ["the", "cat", "sat"]
    var = c["variance"]
    su, ss = c["saturation_unscaled"], c["saturation_scaled"]
    two = [(g, d) for g, _, d in c["two_class_gradient"]]
    sections = [
        section(
            "equation", "⚖️ Equation 1", "Every symbol, named",
            eq(r"\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{Q K^{T}}{\sqrt{d_k}}\right) V", "(1)"),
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
            figure(pipeline(), "The paper's Figure 2 (left) as a pipeline. The mask step is optional: the decoder's causal mask, or a padding mask when a batch contains padding (Chapter 10)."),
            quote("§3.2.1 Scaled Dot-Product Attention", "We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values."),
        ),
        section(
            "running", "🔢 The running example, scaled", "Same numbers as Chapter 07, plus one division",
            p(r"Here $d_k = 2$, so every raw score is divided by $\sqrt{2} \approx 1.414$ before the softmax. Watch the weights get a little less extreme:"),
            figures(
                (heatmap(c["raw_scores"], tok, tok, "Q Kᵀ", cell=60, digits=0, hi="purple"), "Raw scores"),
                (heatmap(c["scaled_scores"], tok, tok, "Q Kᵀ / √2", cell=60, digits=3, hi="purple"), "Scaled by 1/√d_k"),
                (heatmap(c["weights"], tok, tok, "softmax", cell=60, digits=3, hi="teal"), "Weights (rows sum to 1)"),
            ),
            table(
                ["Query", "Unscaled weights (Ch 07)", "Scaled weights (equation 1)"],
                [[t, " · ".join(f"{v:.3f}" for v in a), " · ".join(f"{v:.3f}" for v in b)] for t, a, b in zip(tok, c["unscaled_weights"], c["weights"])],
                note="Same ranking, softer distribution. With d_k = 2 the difference is mild; with d_k = 64 it is dramatic, as the experiment below shows.",
            ),
            figure(heatmap(c["output"], tok, ["out1", "out2"], "Attention(Q, K, V)", cell=70, digits=3, hi="teal"), "The final output of equation 1 for “the cat sat”."),
            code_pair("attention.rs", "scaled_dot_product_attention", "attention.py", "scaled_dot_product_attention",
                      note="The Rust function keeps scores and weights so this course can draw them. PyTorch's built-in `F.scaled_dot_product_attention` returns only the output, and on a GPU it may dispatch to fused kernels such as FlashAttention, depending on device, data type and shapes (Chapter 21). The cross-check confirms all three agree here."),
        ),
        section(
            "footnote4", "🔍 Footnote 4", "Why dot products grow with the dimension",
            p("The paper justifies the scaling in one footnote. Let us unpack it slowly, because it is the only piece of probability in the whole architecture."),
            quote("Footnote 4", "To illustrate why the dot products get large, assume that the components of q and k are independent random variables with mean 0 and variance 1. Then their dot product, q · k = Σ qi ki, has mean 0 and variance dk."),
            bullets(
                r"**Mean.** Each term $q_i k_i$ has mean $E[q_i]\,E[k_i] = 0 \times 0 = 0$ (independence lets us multiply means). A sum of zero-mean terms has mean 0.",
                r"**Variance of one term.** $\text{Var}(q_i k_i) = E[q_i^2 k_i^2] - (E[q_i k_i])^2 = E[q_i^2]\,E[k_i^2] - 0 = 1 \times 1 = 1$.",
                r"**Variance of the sum.** Independent terms: variances add. $d_k$ terms of variance 1 give variance $d_k$, so the typical size (standard deviation) of $q \cdot k$ is $\sqrt{d_k}$.",
                r"**The fix.** Dividing by $\sqrt{d_k}$ divides the variance by $d_k$, back to 1, whatever the dimension. With $d_k = 64$ the paper divides by 8.",
            ),
            eq(r"\operatorname{Var}(q \cdot k) = \sum_{i=1}^{d_k} \operatorname{Var}(q_i k_i) = d_k \quad\Longrightarrow\quad \operatorname{Var}\!\left(\frac{q \cdot k}{\sqrt{d_k}}\right) = \frac{d_k}{d_k} = 1"),
            p("Do not trust algebra? Neither does the Rust crate. It draws 20,000 random pairs for each $d_k$ and measures:"),
            table(
                ["d_k", "measured mean of q·k", "measured variance of q·k", "variance after ÷ √d_k"],
                [[str(r["d_k"]), f"{r['mean']:.3f}", f"{r['variance']:.2f}", f"{r['scaled_variance']:.3f}"] for r in var],
                note="Variance tracks d_k (theory: exactly d_k); after scaling it sits at about 1 for every dimension.",
            ),
            figure(line_chart([
                {"label": "variance of q·k", "points": [(r["d_k"], r["variance"]) for r in var], "color": "coral", "markers": True},
                {"label": "after ÷ √d_k", "points": [(r["d_k"], r["scaled_variance"]) for r in var], "color": "teal", "markers": True},
            ], "Variance of dot products versus dimension", x_label="d_k (log scale)", y_label="variance (log scale)", x_log=True, y_log=True, legend="top-left"),
                "Unscaled scores spread out like √d_k; scaled scores stay put."),
        ),
        section(
            "saturation", "🧊 Why big scores are bad", "Softmax saturates and gradients vanish",
            p(
                "So scores get big. Why care? Because softmax exaggerates gaps (Chapter 04). With large scores, one weight goes to almost exactly 1 and the rest to almost 0: the softmax **saturates**. In that regime, wiggling a score barely changes the output, so the gradient (Chapter 03) is almost zero, and learning stalls.",
                r"For two options with score gap $g$, the winner's probability is $p = 1/(1 + e^{-g})$ and its slope with respect to $g$ is $p(1 - p)$. At $g = 0$ the slope is 0.25, the maximum. At $g = 10$ it is about 0.00005.",
            ),
            figure(line_chart([{"label": "slope p(1 − p)", "points": two, "color": "purple"}], "Gradient through a two-way softmax",
                              x_label="score gap between the two options", y_label="gradient", w=760, h=300),
                   "The gradient collapses as the gap grows. Unscaled dot products at d_k = 64 routinely produce gaps of 10 or more."),
            p(f"The experiment: one random query against 8 random keys, all with $d_k = 64$ standard-normal entries (exactly footnote 4's assumptions)."),
            figures(
                (bar_chart([(f"k{i + 1}", v, "#b83d50") for i, v in enumerate(su["probs"])], "Unscaled", w=460, h=280, y_label="weight", digits=2),
                 f"Without scaling: max weight {su['max_p']:.4f}, entropy {su['entropy']:.3f}, largest gradient entry {su['max_jacobian']:.4f}. Saturated. 🥶"),
                (bar_chart([(f"k{i + 1}", v, "#006f69") for i, v in enumerate(ss["probs"])], "Scaled by 1/8", w=460, h=280, y_label="weight", digits=2),
                 f"With ÷ √64: max weight {ss['max_p']:.3f}, entropy {ss['entropy']:.3f}, largest gradient entry {ss['max_jacobian']:.2f}. Alive and learning. 🌱"),
            ),
            quote("§3.2.1", "We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients. To counteract this effect, we scale the dot products by 1/√dk."),
            callout("🌡️ It is a temperature", r"Dividing scores by $\sqrt{d_k}$ is softmax with temperature $T = \sqrt{d_k}$ (Chapter 04). The paper picks the temperature that keeps scores at unit scale at initialisation. Training can still learn sharp attention when it is useful (Chapter 18's plots show some very sharp heads); it just does not start out frozen."),
        ),
        section(
            "additive", "🥊 Dot versus additive", "Why the paper did not just use Bahdanau's attention",
            quote("§3.2.1", "While for small values of dk the two mechanisms perform similarly, additive attention outperforms dot product attention without scaling for larger values of dk [3]."),
            p("Reference [3] (Britz et al. 2017) had found that unscaled dot-product attention fell behind additive attention at large dimensions. The paper's explanation is the saturation story above, and its fix keeps the speed of dot products (one matmul, Chapter 06) while removing the weakness. Table 3 rows (B) later show that shrinking $d_k$ hurts quality, which the authors read as “determining compatibility is not easy”."),
        ),
        section(
            "matrix", "🧮 All queries at once", "Why this is fast, and what it costs",
            p(
                r"For a sentence of $n$ tokens, $QK^T$ is $n \times n$: $n^2$ dot products of length $d_k$, so about $n^2 d_k$ multiply-adds; weights $\times V$ costs about $n^2 d_v$ more. Within each of the two stages the entries are independent, so a GPU computes them in parallel (the second stage waits for the first stage's softmax). That $n^2$ is both the superpower (every pair connected in one step) and the cost that makes long contexts expensive (Chapters 14 and 21).",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to keep attention scores well-behaved",
            menu([
                ("No scaling", "Plain dot product.", "Luong et al. 2015.", "rejected: saturates at large d_k"),
                ("÷ √d_k", "Divide by the expected size of a random dot product.", "This paper; nearly every Transformer since.", True),
                ("÷ d_k", "Stronger scaling, motivated by how training dynamics change with width.", "μP (maximal update parametrisation, 2021 onward).", "came later"),
                ("Learned temperature", "Let the model learn the divisor.", "Some vision and retrieval models.", "came later"),
                ("QK-norm", "Normalise q and k (LayerNorm or RMSNorm) before the dot product.", "Some large 2023+ models, for training stability.", "came later"),
                ("Cosine attention", "Use cosine similarity times a learned scale.", "Swin Transformer v2 (2021).", "came later"),
            ], note="The 2017 choice is the simplest that works, and it is still the default."),
        ),
        section(
            "quiz", "❓ Quick check", "Scaled dot-product attention",
            quiz(
                ("If d_k = 256 and q, k have independent, zero-mean, unit-variance entries, what is the standard deviation of q · k?", "√256 = 16. After dividing by √d_k it becomes 1."),
                ("Why does a saturated softmax stop learning?", "When one weight is ≈ 1 and the rest ≈ 0, small changes to the scores barely change the weights, so the gradients flowing back through softmax are nearly zero."),
                ("What does dividing by √d_k correspond to, in Chapter 04's terms?", "Softmax with temperature √d_k: a flatter starting distribution."),
                ("The paper's d_k is 64. What exactly does it divide the scores by?", "√64 = 8."),
            ),
        ),
    ]
    return course.chapter_page(
        "08-scaled-dot-product",
        paint="and the √d_k mystery",
        lede="Equation 1 is Chapter 07 plus one division. That division has a footnote, and the footnote is a neat bit of probability: dot products grow like √d_k, big scores freeze softmax, frozen softmax stops learning. We will prove it on paper and then by experiment. ⚖️",
        learn=[
            "read equation 1 symbol by symbol with shapes",
            "derive footnote 4's variance result and check it numerically",
            "explain softmax saturation and why scaling fixes it",
        ],
        sections=sections,
        joke="Dividing by √d_k: the paper's way of telling the dot products to calm down. 🧘",
    )
