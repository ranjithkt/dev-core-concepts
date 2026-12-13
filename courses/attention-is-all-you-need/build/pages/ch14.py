"""Chapter 14: Why self-attention (section 4, Table 1)."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, line_chart


def paths() -> str:
    s = Svg(1000, 380, "How many steps a signal needs between the first and last of 8 positions")
    xs = [80 + i * 120 for i in range(8)]
    # RNN
    s.text(20, 26, "🔁 recurrent: 7 hops (path O(n))", 14, "coral", anchor="start", weight=800)
    for i, x in enumerate(xs):
        s.circle(x, 56, 14, "coral_soft", "coral", 1.6)
        if i:
            s.arrow(xs[i - 1] + 14, 56, x - 14, 56, "coral", 1.8)
    # CNN pyramid k=2 dilated
    s.text(20, 112, "🧱 dilated convolution, k = 2: 3 layers (path O(log_k n))", 14, "purple", anchor="start", weight=800)
    base_y = 290
    levels = [xs]
    for lvl in range(1, 4):
        levels.append(xs)
    for lvl in range(4):
        y = base_y - lvl * 52
        for x in xs:
            s.circle(x, y, 9, "purple_soft", "purple", 1.2)
    for lvl in range(1, 4):
        y = base_y - lvl * 52
        step = 2 ** (lvl - 1)
        for i in range(8):
            if i - step >= 0:
                s.line(xs[i - step], y + 52 - 9, xs[i], y + 9, "purple", 0.8)
            s.line(xs[i], y + 52 - 9, xs[i], y + 9, "purple", 0.8)
    for lvl, (i, j) in enumerate([(0, 1), (1, 3), (3, 7)], start=1):
        y = base_y - lvl * 52
        s.line(xs[i], y + 52 - 9, xs[j], y + 9, "coral", 3)
    # self-attention
    s.text(20, 340, "⚡ self-attention: 1 step (path O(1))", 14, "teal", anchor="start", weight=800)
    s.path(f"M{xs[0]},{365} Q{(xs[0] + xs[7]) / 2},{320} {xs[7]},{365}", "teal", sw=3, arrow=True)
    for x in xs:
        s.circle(x, 368, 8, "teal_soft", "teal", 1.2)
    return s.render()


def formula_rows(n50, n: int = 50, d: int = 512, k: int = 3, r: int = 10):
    """Table 1's leading-order terms with n = 50, d = 512 plugged in, checked against the crate."""
    rows = [
        ("Self-attention", "n² pairs, each a d-long dot product", f"{n}² × {d}", n * n * d, n50["self_attention"], "1 (one hop)"),
        ("Recurrent", "n steps, each a d-vector times a d × d matrix", f"{n} × {d}²", n * d * d, n50["recurrent"], f"{n - 1} hops"),
        ("Convolution, k = 3", "n positions, each mixing k neighbours through a d × d matrix", f"{k} × {n} × {d}²", k * n * d * d, n50["convolution_k3"],
         f"about {n50['conv_path_contiguous_k3']:.0f} layers (n/k), or {n50['conv_path_dilated_k3']:.1f} dilated (log_k n)"),
        (f"Restricted attention, r = {r}", "n positions, each a dot product with r neighbours", f"{r} × {n} × {d}", r * n * d, n50["restricted_r10"], f"about {n // r} layers (n/r)"),
    ]
    assert all(abs(mine - crate) < 1e-6 for *_, mine, crate, _p in rows)
    assert abs(n50["conv_path_contiguous_k3"] - n / k) < 1e-12 and abs(n50["conv_path_dilated_k3"] - math.log(n, k)) < 1e-12
    return [[name, why, f"{worked} = {mine:,.0f}", path] for name, why, worked, mine, _c, path in rows]


def build(N) -> dict:
    c = N["ch14"]
    n50 = c["n50"]
    ser = c["series_d512"]
    layer = c["encoder_layer_d512"]
    width = 512
    hidden = 2048
    for item in layer:
        length = int(item["n"])
        assert item["projections"] == 4 * length * width**2
        assert item["attention_matrix"] == 2 * length**2 * width
        assert item["feed_forward"] == 2 * length * width * hidden
    sections = [
        section(
            "desiderata", "📊 Three things to compare", "§4 sets up a fair fight",
            p("Why should anyone believe attention alone is enough? Section 4 of the paper, titled “Why Self-Attention”, is the authors' engineering argument, and it is refreshingly un-mystical: it compares a self-attention layer with a recurrent layer and a convolutional layer, all mapping a sequence of $n$ vectors of width $d$ to another such sequence. Three yardsticks:"),
            table(
                ["Yardstick", "Question", "Why it matters"],
                [
                    ["Complexity per layer", "How many multiply-adds does one layer cost?", "Raw compute bill."],
                    ["Sequential operations", "How many steps must happen one after another?", "Parallelism: GPUs need independent work."],
                    ["Maximum path length", "How many layers or steps must a signal cross between two positions?", "Long-range learning: short paths, easy gradients (Chapter 06)."],
                ],
            ),
            p("In everyday terms: complexity is the size of the bill; sequential operations is how long the queue is when there is only one checkout (more cashiers do not help if every customer must wait for the one before); maximum path length is how many people a message passes through in a game of telephone before it reaches the other end. A good layer is cheap, has no queue and passes messages directly."),
            quote("§4 Why Self-Attention", "One key factor affecting the ability to learn such dependencies is the length of the paths forward and backward signals have to traverse in the network. The shorter these paths between any combination of positions in the input and output sequences, the easier it is to learn long-range dependencies [12]."),
        ),
        section(
            "table1", "🧾 Table 1, translated", "Big-O for each layer type",
            p("The paper squeezes that argument into its Table 1: one row per kind of layer, one column per yardstick, written in Big-O notation (how a cost grows as the inputs grow, ignoring constant factors, the same notation you use for algorithms). Here it is with a plain-English column added:"),
            table(
                ["Layer type", "Complexity per layer", "Sequential operations", "Maximum path length", "Plain English"],
                [
                    ["Self-attention", "$O(n^2 \\cdot d)$", "$O(1)$", "$O(1)$", "every pair compared at once; any two tokens one hop apart"],
                    ["Recurrent", "$O(n \\cdot d^2)$", "$O(n)$", "$O(n)$", "a $d \\times d$ matmul per step, n steps in a row"],
                    ["Convolutional", "$O(k \\cdot n \\cdot d^2)$", "$O(1)$", "$O(\\log_k n)$", "parallel, but distant tokens need a stack of layers"],
                    ["Self-attention (restricted)", "$O(r \\cdot n \\cdot d)$", "$O(1)$", "$O(n/r)$", "attend only to r neighbours: cheaper, longer paths"],
                ],
                note="n = sequence length, d = representation width, k = convolution kernel size, r = neighbourhood size. From the paper's Table 1.",
            ),
            p("**How can a square amount of work take a constant number of steps?** Imagine filing a job for every pair of tokens. Each job can start as soon as the queries and keys are ready. Doubling the sentence gives four times as many jobs, but no job needs the score from the preceding pair. The table counts dependencies along the sentence. A real GPU still has a finite number of workers, and each softmax still has to combine a row of numbers."),
            p("**Where each formula comes from**, with a 50-token sentence and $d = 512$ plugged in:"),
            table(
                ["Layer", "Count the work", "Worked for n = 50, d = 512", "Steps between word 1 and word 50"],
                formula_rows(n50),
                note="How to read it: each “count the work” line multiplies how many things happen by how much each one costs. Big-O keeps only these leading terms and drops constants (Chapter 08 counted the full multi-head layer, projections included). Every value was re-derived here and checked against the crate.",
            ),
            figure(paths(), "Maximum path length, drawn for 8 positions. How to read it: follow the thick line from the first position to the last. The recurrent chain needs n − 1 hops, a dilated convolution about log₂ n layers, self-attention one."),
            code_pair("complexity.rs", "table1", "scaling.py", "table1"),
        ),
        section(
            "numbers", "🔢 Plug in real numbers", "Where self-attention wins, and where it loses",
            p("A table of growth rates tells us what happens as sentences get longer. It doesn't yet tell us what to choose for a translation job. Imagine fixing the model width and gradually increasing the sentence length. **At what point does comparing every pair of tokens cost more than updating a running summary?**"),
            p(f"A typical 2017 translation sentence has a few dozen BPE tokens. Plug $n = 50$ and the paper's $d = 512$ (the numbers per token of its base model, Chapter 02) into Table 1's leading-order formulas (they describe how cost **scales**, not exact operation counts): self-attention ~{n50['self_attention']:,.0f}, a recurrent layer ~{n50['recurrent']:,.0f} ({n50['recurrent'] / n50['self_attention']:.0f}× more), a kernel-3 convolution ~{n50['convolution_k3']:,.0f}. By these measures self-attention is the cheapest **and** the most parallel **and** has the shortest paths. That is the paper's whole argument in one line. (A full multi-head layer also pays for its projections; the table further down counts everything.)"),
            quote("§4", "In terms of computational complexity, self-attention layers are faster than recurrent layers when the sequence length n is smaller than the representation dimensionality d, which is most often the case with sentence representations used by state-of-the-art models in machine translations."),
            p(r"**Where the crossover sits.** Self-attention costs $n^2 d$ and recurrence $n d^2$. Divide both by $n d$: the comparison becomes $n$ against $d$. By these leading terms, self-attention is cheaper when the sentence is shorter than the model is wide. With $d = 512$: at $n = 50$ the ratio $d/n$ is about 10, the factor above; at $n = 512$ the two tie; at $n = 4{,}096$ recurrence is 8 times cheaper, at least by these leading terms."),
            figure(line_chart([
                {"label": "self-attention n²d", "points": [(r["n"], r["self_attention"]) for r in ser], "color": "teal", "markers": True},
                {"label": "recurrent nd²", "points": [(r["n"], r["recurrent"]) for r in ser], "color": "coral", "markers": True},
                {"label": "convolution k·n·d² (k = 3)", "points": [(r["n"], r["convolution_k3"]) for r in ser], "color": "purple", "markers": True},
                {"label": "restricted attention r·n·d (r = 32)", "points": [(r["n"], r["restricted_r32"]) for r in ser], "color": "orange", "markers": True, "dash": "6 4"},
            ], "Leading-order cost per layer (Table 1 formulas) at d = 512", x_label="sequence length n (log scale)", y_label="cost proxy (log scale)", x_log=True, y_log=True,
                vlines=[(512, "n = d = 512", "#59647c")], legend="top-left"),
                "By the leading-order terms, self-attention is cheaper than recurrence below n = d and the n² term takes over above it. Restricted attention stays linear in n. These are scaling proxies: the exact crossover on real hardware depends on constants, projections and kernels."),
            p("**Why do the next columns have different multipliers?** For n tokens, each of the three packed projections and the output mixer from Chapter 09 uses its d × d weights n times. The pairwise part visits every query-key pair twice, first to score the match and later to blend the values. In this base model the widths across heads sum to d for both jobs. The feed-forward part visits each token twice, once going from d to the hidden width and once coming back. Count these separately to see which operation grows fastest."),
            table(
                ["n (tokens)", "projections 4nd²", "attention matrix 2n²d", "feed-forward 2n·d·d_ff", "attention-matrix share"],
                [[f"{r['n']:,.0f}", f"{r['projections']:.2e}", f"{r['attention_matrix']:.2e}", f"{r['feed_forward']:.2e}", f"{r['attention_share']:.1%}"] for r in layer],
                note="These are multiply-add counts at d = 512 and d_ff = 2048. The projections and feed-forward columns grow with n. Comparing and blending pairs grows with n². The last column gives the share spent on those pairs.",
            ),
            p(f"**Where would you spend an optimisation sprint?** At {layer[0]['n']:g} tokens, the pairwise attention work is {layer[0]['attention_share']:.1%} of the listed multiply-adds. Even making that part free would leave {1-layer[0]['attention_share']:.1%} of the arithmetic. At {layer[-1]['n']:,.0f} tokens the same part takes {layer[-1]['attention_share']:.1%}. Same code, different bottleneck. These counts help you decide what to profile first. They can't predict wall-clock time by themselves."),
            callout("📈 2017 versus 2026", "In 2017, n (tens of tokens) was far below d (512), so the n² term was a non-issue. Today's LLMs read prompts of 100,000+ tokens with d in the thousands: n ≫ d, and attention's quadratic cost dominates. The same Table 1 explains both why the Transformer won and why long context is expensive."),
        ),
        section(
            "conv", "🧱 Convolutions and restricted attention", "The fine print of §4",
            p("Once the sentence is long enough, the expensive part is letting every position reach every other one. Could we save work by reading just a neighbourhood? Try passing a clue from the first word to the last under that rule. Each layer is cheaper, but the clue may need several hops. The window sizes below tell us what we pay for each saving."),
            bullets(
                r"A convolution with kernel width $k < n$ connects only nearby positions; linking all pairs needs $O(n/k)$ stacked layers (contiguous kernels) or $O(\log_k n)$ (dilated kernels, as in ByteNet).",
                r"Convolutions cost about $k$ times a recurrent layer. **Separable** convolutions cut that to $O(k \cdot n \cdot d + n \cdot d^2)$, and the paper notes that even with $k = n$ this equals the cost of a self-attention layer plus a feed-forward layer: “the approach we take in our model”.",
                r"What “separable” means: split the convolution into two cheap parts. First a **depthwise** step: each of the $d$ features is slid over its $k$ neighbours on its own, with no mixing between features ($k \cdot n \cdot d$). Then a **pointwise** step: at each position, one $d \times d$ matrix mixes the features ($n \cdot d^2$). Set $k = n$ and the first part is $n^2 d$, the shape of self-attention's mixing across positions; the second is $n d^2$, the shape of the per-token feed-forward layer. The Transformer layer is that same two-part recipe, with the fixed window replaced by learned, content-dependent attention weights.",
                r"For very long inputs, attention could be **restricted** to a window of $r$ neighbours: cost $O(r \cdot n \cdot d)$, path length $O(n/r)$. The authors “plan to investigate this approach further in future work”, and the field did (sliding-window attention, Chapter 21).",
            ),
            quote("§4", "As side benefit, self-attention could yield more interpretable models. We inspect attention distributions from our models and present and discuss examples in the appendix."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to make attention cheaper for long sequences",
            p("A full score grid can be expensive both to compute and to keep in memory. Which problem is your program hitting? Skipping pairs saves arithmetic. Computing every pair in smaller blocks can save memory while preserving the same attention calculation."),
            menu([
                ("Full (dense) attention", "Every pair: O(n²) compute and memory.", "This paper; most models up to a few thousand tokens.", True),
                ("Restricted / sliding window", "Attend to the r nearest tokens.", "§4 proposal; Longformer, Mistral 7B.", "proposed as future work"),
                ("Fixed sparse patterns", "Strided and block patterns.", "Sparse Transformer (2019), BigBird (2020).", "came later"),
                ("Low-rank (Linformer)", "Compress keys and values along the sequence.", "Linformer (2020).", "came later"),
                ("Linear attention", "Replace softmax with a kernel so the cost is O(n).", "Katharopoulos et al. (2020), Performer.", "came later"),
                ("FlashAttention", "Exact attention, computed in tiles so the n × n grid never sits in slow memory.", "Nearly every 2023+ training and inference stack.", "came later"),
                ("State-space models", "Linear-time recurrences that train in parallel.", "Mamba (2023) and hybrids.", "came later"),
            ], note="Seven answers to “n² is too much”. Only FlashAttention keeps exactly the paper's math; the others change the model."),
        ),
        section(
            "quiz", "❓ Quick check", "Table 1",
            quiz(
                ("Our layer's arithmetic grew when we doubled the input. Does that contradict the O(1) sequential-operations column?", "No. A larger set of independent comparisons can still have the same number of dependent stages along the sequence. The hardware has to execute the extra work."),
                ("For n = 100 and d = 1024, which is cheaper per layer by Table 1's formulas: self-attention or recurrence?", "Self-attention: n²d ≈ 1.0 × 10⁷ versus nd² ≈ 1.05 × 10⁸. By these leading-order terms self-attention wins whenever n < d (real layers add projection costs to both)."),
                ("Why does the number of sequential operations matter so much?", "Sequential steps cannot run in parallel. A recurrent layer needs n of them; self-attention needs a constant number, so all positions are computed at once on a GPU."),
                ("What is the maximum path length through one self-attention layer, and why does it help learning?", "1: any two positions are connected directly. Short paths mean gradients do not fade through long chains (the vanishing-gradient problem of Chapter 06)."),
                ("What does restricted attention trade away?", "Path length: with a window of r, distant positions need about n/r layers to connect, in exchange for O(r·n·d) instead of O(n²·d) compute."),
            ),
        ),
    ]
    return course.chapter_page(
        "14-why-self-attention",
        paint="Table 1 in Big-O",
        lede="Which layer would you choose for a short translation? Would you choose the same one for a whole book? Section 4 compares the arithmetic, the steps that have to wait and the distance a clue has to travel. 📊",
        learn=[
            "read every cell of Table 1 and explain it in plain words",
            "compute where self-attention beats recurrence (n < d) and why",
            "explain why the same table makes long contexts expensive today",
        ],
        sections=sections,
        joke="O(1) sequential operations: the only time “it depends” is not the answer. 📈",
    )
