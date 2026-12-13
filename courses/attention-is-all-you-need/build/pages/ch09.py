"""Chapter 09: multi-head attention."""

import math

from lib import course, paper
from lib.core import bullets, callout, code_pair, code_py, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap, line_chart


def figure2_right() -> str:
    s = Svg(1000, 470, "Multi-head attention, after Figure 2 (right) of the paper")
    for i, name in enumerate(["V", "K", "Q"]):
        x = 230 + i * 200
        s.box(x, 410, 80, 40, name, "orange_soft", "orange", 16)
        s.arrow(x + 40, 410, x + 40, 372, "orange")
        for layer in range(3):
            s.rect(x - 20 + layer * 8, 320 - layer * 8, 120, 50, "white", "purple", 8, 1.6)
        s.text(x + 56, 324, "Linear", 14, "purple", weight=800)
        s.text(x + 56, 341, f"× h (W_i^{name})", 11, "muted")
    s.text(840, 300, "h = 8 different", 13, "purple", anchor="start", weight=800)
    s.text(840, 318, "projections per input", 13, "purple", anchor="start", weight=800)
    for i in range(3):
        s.arrow(330 + i * 200 - 40 + 30, 296, 500, 250, "purple", 1.4)
    for layer in range(4):
        s.rect(320 + layer * 10, 196 - layer * 10, 340, 54, "teal_soft", "teal", 10, 1.6)
    s.text(520, 180, "Scaled dot-product attention", 15, "teal", weight=800)
    s.text(520, 200, "× h heads, in parallel", 12, "muted")
    s.arrow(520, 140, 520, 118, "ink", 2)
    s.box(400, 76, 240, 42, "Concat", "yellow_soft", "yellow", 15, sub="h × d_v = 512 wide")
    s.arrow(520, 76, 520, 56, "ink", 2)
    s.box(430, 14, 180, 42, "Linear (W^O)", "coral_soft", "coral", 15)
    s.text(60, 220, "each head gets its own", 13, "muted", anchor="start")
    s.text(60, 238, "64-wide view of Q, K, V", 13, "muted", anchor="start")
    return s.render()


def reshape() -> str:
    s = Svg(1000, 230, "Splitting one 512-wide projection into 8 heads of 64, the way real code does it")
    s.text(130, 24, "Q = X W_Q: n × 512", 14, "ink", weight=800)
    s.rect(30, 40, 200, 140, "purple_soft", "purple", 8, 1.6)
    for k in range(1, 8):
        s.line(30 + k * 25, 40, 30 + k * 25, 180, "purple", 1, dash="3 3")
    s.text(130, 200, "columns 0-63 are head 1, 64-127 head 2, ...", 12, "muted")
    s.arrow(250, 110, 330, 110, "ink", 2.4)
    s.text(290, 96, "view", 12, "muted", mono=True)
    s.text(470, 24, "n × 8 × 64", 14, "ink", weight=800)
    for k in range(8):
        s.rect(350 + k * 30, 40 + k * 6, 60, 110, "white", "purple", 6, 1.2)
    s.arrow(620, 110, 700, 110, "ink", 2.4)
    s.text(660, 96, "transpose", 12, "muted", mono=True)
    s.text(840, 24, "8 × n × 64", 14, "ink", weight=800)
    for k in range(8):
        s.rect(720 + k * 12, 40 + k * 12, 140, 70, "teal_soft", "teal", 6, 1.2)
    s.text(840, 200, "8 independent attention problems: one batched matmul", 12, "muted")
    return s.render()


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def cols(w, start: int, width: int):
    return [row[start:start + width] for row in w]


def mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def softmax(v):
    ex = [math.exp(z - max(v)) for z in v]
    return [e / sum(ex) for e in ex]


def head(N, idx: int, width: int = 2):
    """One head of the two-head example: its column block of W_Q, W_K, W_V, then equation 1."""
    c, x = N["ch09"], N["ch07"]["x"]
    q, k, v = (mm(x, cols(c[w], idx * width, width)) for w in ("w_q", "w_k", "w_v"))
    scores = [[sum(a * b for a, b in zip(qi, kj)) / math.sqrt(width) for kj in k] for qi in q]
    weights = [softmax(r) for r in scores]
    out = mm(weights, v)
    return q, k, v, scores, weights, out


def build(N) -> dict:
    c = N["ch09"]
    tok = ["the", "cat", "sat"]
    rows_a = paper.table3_rows("(A)")
    base = paper.TABLE3[0]
    heads_pts = sorted([(r[1]["h"], r[3]) for r in rows_a] + [(8, base[3])])
    ppl_pts = sorted([(r[1]["h"], r[2]) for r in rows_a] + [(8, base[2])])
    h1, h2 = head(N, 0), head(N, 1)
    for (want, got) in ((c["head1_weights"], h1[4]), (c["head2_weights"], h2[4]), (N["ch08"]["weights"], h1[4])):
        assert all(close(a, b) for ra, rb in zip(want, got) for a, b in zip(ra, rb))
    concat = [a + b for a, b in zip(h1[5], h2[5])]
    assert all(close(a, b) for ra, rb in zip(concat, c["output"]) for a, b in zip(ra, rb))
    d, h, n = 512, 8, 25
    per_head = 3 * d * (d // h)
    w_o = d * d
    assert h * per_head + w_o == c["eight_heads_64_block"] == c["one_head_512_block"]
    single = sorted(rows_a, key=lambda r: r[1]["h"])[0]
    blend = [0.5 * a + 0.5 * b for a, b in zip((1, 0), (0, 1))]
    per_key, per_value = paper.TABLE3_BASE["d_k"], paper.TABLE3_BASE["d_v"]
    assert h * per_key == h * per_value == d
    assert d * h * per_key == w_o and h * per_value * d == w_o
    sections = [
        section(
            "why", "🐙 Why more than one head", "What gets lost when we blend several clues?",
            p(
                "A single attention computes one set of weights per token, one weighted average. But a word has many relationships at once: “it” needs its antecedent (“the animal”), its verb (“was tired”), maybe a nearby adjective. Averaging all of that into one distribution blurs it. The paper's phrase: “With a single attention head, averaging inhibits this.” 🌀",
                "The fix: run several attentions in parallel, each with its own learned projections, so each can specialise (syntax, coreference, nearby words, ...). Then glue their outputs together. Like a code review with several reviewers who each check something different: security, style, performance. 🕵️🕵️‍♀️🕵️‍♂️",
            ),
            p(f"**Why averaging blurs, in numbers.** Suppose “it” needs two things: the noun's value (1, 0) and the verb's value (0, 1). One head that splits its attention 50/50 returns their average, {vec(blend)}: half a noun and half a verb, and nothing downstream can tell which half came from where. Two heads, one locked on each, return (1, 0) and (0, 1), and gluing them side by side gives (1, 0, 0, 1): both facts intact, in separate slots. (Illustrative numbers; real heads learn their focus.)"),
            quote("§3.2.2 Multi-Head Attention", "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this."),
            p("**Try swapping the two clues.** A half-and-half average is unchanged by the swap. In a concatenated result the first pair of entries and the second pair trade places. A later layer can tell the two cases apart if we keep the answers separate long enough."),
        ),
        section(
            "equations", "📐 The equations", "Project, attend in parallel, concatenate, project again",
            p("If we ran the same attention function several times on the same inputs with the same weights, we'd get copies of the same answer. Each head needs its **own learned way of forming queries, keys and values**. How much room should we give each head before we join their answers?"),
            p("Where do the paper's 8 heads and 64 numbers come from? Start with the authors' choice of how many heads to run. They chose $h = 8$ heads and divided the output width evenly among them. That gives 512 ÷ 8 = 64 numbers per head, the $d_k = d_v = 64$ you met in Chapter 07. **Every head can use all 512 input features** when it builds its own 64-number vectors. Why 8? They compared 1, 4, 8, 16 and 32 heads. The 8-head and 16-head variants tied on development BLEU at the reported precision (Table 3 below). We'll read the authors' two equations in section 3.2.2 after accounting for the sizes."),
            p(
                f"**Track one job at a time.** One head builds queries with a [weight matrix like the one in Chapter 02](02-vectors-matrices.html#weights). Its rows read {d} existing features. Its columns make {per_key} new query features. Lay the {h} heads' query matrices side by side and you get {d} × ({h} × {per_key}) = **{d} × {h*per_key}**. One big multiplication gives the same answers as the smaller ones. The columns are still grouped by head.",
                f"**A different square matrix appears at the exit.** Each head has now retrieved {per_value} value features. Join those answers horizontally, keeping one row per token. That supplies {h} × {per_value} = {h*per_value} inputs to the output mixer. Its {d} columns make a new row the right width for the shortcut. This matrix has the same shape as the combined query weights. It learns a different job.",
                "Read $W^O$ as the output mixer. The letter O means output. In the paper's next formula the inputs named Q, K and V still need their head-specific projections. In Chapter 07 those names already referred to the projected rows, so we could go straight to scoring.",
            ),
            eq(r"\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h)\, W^{O}"),
            eq(r"\text{head}_i = \text{Attention}(Q W_i^{Q},\; K W_i^{K},\; V W_i^{V})"),
            table(
                ["Piece", "Shape in the paper", "What it does"],
                [
                    ["$W_i^Q, W_i^K$", "$512 \\times 64$ each, for $i = 1..8$", "head $i$'s private query and key projection"],
                    ["$W_i^V$", "$512 \\times 64$", "head $i$'s private value projection"],
                    ["$\\text{head}_i$", "$n \\times 64$", "one ordinary scaled dot-product attention (Chapter 08)"],
                    ["Concat", "$n \\times 512$", "8 heads × 64 columns, side by side"],
                    ["$W^O$", "$512 \\times 512$", "mixes the heads' findings back into one 512-vector per token"],
                ],
            ),
            figure(figure2_right(), "Figure 2 (right) redrawn. How to read it: bottom to top. The three inputs are projected h times (the stacked boxes); each head runs equation 1; the h outputs are concatenated and projected by W^O."),
            p(f"**The shapes for one real sentence**, {n} tokens through one multi-head self-attention layer of the base model:"),
            table(
                ["Step", "Shape", "Notes"],
                [
                    ["Input X", f"{n} × {d}", "one row per token"],
                    ["Head i's Q, K, V = X W_i", f"{n} × {d // h} each", f"{h} heads, each with its own three {d} × {d // h} matrices"],
                    ["Head i's scores Q Kᵀ / √64", f"{n} × {n}", "Chapter 08's equation 1, inside each head"],
                    ["Head i's output", f"{n} × {d // h}", "weights × V"],
                    ["Concat of all heads", f"{n} × {h * (d // h)}", f"{h} blocks of {d // h} columns, side by side"],
                    ["× W^O", f"{n} × {d}", "back to the model width, ready for the next sub-layer"],
                ],
                note="How to read it: the input and output have the same shape, so the layer can be stacked. In between, the work splits into 8 independent problems and joins again.",
            ),
            quote("§3.2.2", "In this work we employ h = 8 parallel attention layers, or heads. For each of these we use dk = dv = dmodel/h = 64. Due to the reduced dimension of each head, the total computational cost is similar to that of single-head attention with full dimensionality."),
        ),
        section(
            "cost", "💰 Same price, more views", "Why eight heads can fit the same projection budget",
            p("Eight calls to a function sounds suspiciously like eight times the bill. 🧾 Count two things separately. How many learned weights do we store, and how many numbers do we multiply for each pair of tokens? The width of each head matters for both."),
            p(
                r"Each head works in a 64-wide subspace instead of 512. Projection weights: one head of width 512 needs $W^Q$, $W^K$, $W^V$ of $512 \times 512$; eight heads of width 64 need eight $512 \times 64$ matrices each, which is again $512 \times 512$ in total. Plus $W^O$. The arithmetic, both ways:",
            ),
            table(
                ["", "8 heads of 64", "1 head of 512"],
                [
                    ["Q, K, V projections", f"8 × 3 × {d} × {d // h} = {h * per_head:,}", f"3 × {d} × {d} = {3 * d * d:,}"],
                    ["W^O", f"{d} × {d} = {w_o:,}", f"{d} × {d} = {w_o:,}"],
                    ["Total parameters", f"**{h * per_head + w_o:,}**", f"**{3 * d * d + w_o:,}**"],
                    [f"Score arithmetic for n = {n}", f"8 × {n}² × {d // h} = {h * n * n * (d // h):,}", f"{n}² × {d} = {n * n * d:,}"],
                ],
                note="How to read it: splitting the width among heads moves the same numbers around; it does not add any. More heads do mean more weight grids and more softmax rows. Equal projection counts do not promise identical runtime or memory use.",
            ),
            table(
                ["Heads h", "d_k = d_v", "Parameters of one attention block"],
                [[str(r["h"]), str(r["d_k"]), f"{r['attention_block']:,}"] for r in c["table3_rows_a"]],
                note=f"Computed by `params::count`: always 4 × 512 × 512 = {4 * d * d:,}. Table 3 rows (A) vary h “keeping the amount of computation constant”, exactly as here.",
            ),
            p(f"**What if we kept every head full width?** The saving comes from sizing each projection, not from running them simultaneously. Give each of the {h} heads its own {d}-wide query matrix and the queries alone need {h*d*d:,} weights, versus {h*per_head//3:,} in the split design. Parallel execution can shorten a wait. It can't make those extra weights disappear."),
        ),
        section(
            "example", "🔢 Two heads on “the cat sat”", "Different projections, different attention patterns",
            p("Can different projections really change where a token looks? Keep “the cat sat” exactly as it was. In the two grids below, follow the row for “the” and find its largest entry each time. Only the feature recipes have changed."),
            p("Our running example with $h = 2$: head 1 uses the Chapter 07 projections; head 2 uses different hand-picked ones. $d_{\\text{model}} = 4$, each head is 2 wide, and $W^O$ is the identity so you can see the concatenated heads directly. In code the two heads live in one 4 × 4 matrix per role: columns 1-2 belong to head 1, columns 3-4 to head 2."),
            p("**Head 1** is exactly Chapter 08's computation, same weights to the last digit. **Head 2**, worked out: its queries, keys and values are the last two columns of $XW^Q$, $XW^K$, $XW^V$:"),
            table(
                ["Token", "Head 2 query", "Head 2 key", "Head 2 value", "Head 2 scores ÷ √2 (against the, cat, sat)", "Head 2 weights"],
                [[t, vec(q), vec(k), vec(v), vec(sc, lambda x: f"{x:.3f}"), vec(w, lambda x: f"{x:.3f}")] for t, q, k, v, sc, w in zip(tok, *h2[:5])],
                note=f"How to read a row: the same three steps as Chapters 07 and 08, with head 2's own projections. “sat”'s key {vec(h2[1][2])} is big in both slots, so whatever a query asks for, “sat” offers the most of it, and every row leans toward “sat”. Re-derived here and checked against the crate.",
            ),
            figures(
                (heatmap(c["head1_weights"], tok, tok, "Head 1 weights", cell=62, digits=3, hi="purple"), "Head 1: “the” looks at “cat”, “sat” looks at itself."),
                (heatmap(c["head2_weights"], tok, tok, "Head 2 weights", cell=62, digits=3, hi="coral"), "Head 2: a different pattern; everyone leans toward “sat”."),
            ),
            p(f"Read across “the”. Head 1 sends {c['head1_weights'][0][1]:.1%} to “cat”, while head 2 gives “cat” only {c['head2_weights'][0][1]:.1%} and favours “sat” at {c['head2_weights'][0][2]:.1%}. The input token didn't change. In a trained model, each head learns its own comparison. Here we chose the two projections ourselves to make the difference visible."),
            p(f"**Concatenate.** Each token's output is its head 1 output followed by its head 2 output. For “the”: {vec(h1[5][0], lambda x: f'{x:.3f}')} from head 1 and {vec(h2[5][0], lambda x: f'{x:.3f}')} from head 2 give the 4-number row {vec(concat[0], lambda x: f'{x:.3f}')}."),
            figure(heatmap(c["output"], tok, ["h1·1", "h1·2", "h2·1", "h2·2"], "Concat(head₁, head₂) W^O", cell=64, digits=3, hi="teal"),
                   "Output: columns 1-2 come from head 1, columns 3-4 from head 2 (W^O = I here; a learned W^O would mix them, so that later layers can combine what different heads found)."),
            code_pair("multi_head.rs", "multi_head_forward", "attention.py", "multi_head",
                      note="Two implementations of the same equations. Rust loops over heads and slices column blocks (readable). PyTorch reshapes to (heads, n, d_k) and runs all heads as one batched matmul (fast). The cross-check confirms both match `torch.nn.MultiheadAttention`."),
            figure(reshape(), "The reshape trick: one big projection, viewed as 8 slices, transposed so the head dimension acts like a batch dimension. How to read it: no numbers are copied; only the way the same memory is indexed changes."),
            code_py("attention.py", "multi_head_builtin"),
        ),
        section(
            "table3a", "📊 How many heads?", "Table 3 rows (A)",
            p("Did the authors just pick 8 and hope? No: their Table 3, a list of experiments that each change one setting of the base model (Chapter 17 walks through all of it), has a group of rows labelled (A) that tries other head counts. Every row splits the same 512 numbers, so the cost stays the same and only the split changes:"),
            table(
                ["Heads h", "d_k = d_v", "Dev perplexity", "Dev BLEU"],
                [[str(r[1].get("h", 8)), str(r[1].get("d_k", 64)), f"{r[2]:.2f}", f"{r[3]:.1f}"] for r in sorted([base] + rows_a, key=lambda r: r[1].get("h", 8))],
                note=f"How to read it: every row has the same parameter count and about the same compute (previous section); only the split changes. Lower perplexity and higher BLEU are better. One head scores {base[3] - single[3]:.1f} BLEU below the base model's 8.",
            ),
            figures(
                (line_chart([{"label": "BLEU (dev)", "points": heads_pts, "color": "teal", "markers": True}], "BLEU versus number of heads",
                            w=480, h=300, x_label="heads h (log scale)", y_label="BLEU", x_log=True, x_ticks=[1, 4, 8, 16, 32]),
                 "Higher is better. One head is clearly worse; 8 and 16 tie; 32 drops again."),
                (line_chart([{"label": "perplexity (dev)", "points": ppl_pts, "color": "coral", "markers": True}], "Perplexity versus number of heads",
                            w=480, h=300, x_label="heads h (log scale)", y_label="PPL", x_log=True, x_ticks=[1, 4, 8, 16, 32]),
                 "Lower is better. The same story from the other side."),
            ),
            quote("§6.2 Model Variations", "While single-head attention is 0.9 BLEU worse than the best setting, quality also drops off with too many heads."),
            p("Why does 32 hurt? The table cannot isolate the cause, because rows (A) change $h$, $d_k$ and $d_v$ together. A plausible contributor: each head is then only 16 wide, and Table 3 (B) shows that shrinking $d_k$ (at 8 heads) hurts, as if a 16-number query and key were not enough to judge compatibility well. More heads means more views, but each view may get blurrier. 🔍"),
        ),
        section(
            "menu", "🧭 The bigger menu", "Variants of multi-head attention",
            p("Our heads have separate queries, keys and values. Could several heads ask different questions about the same stored keys and values? The answer affects how much memory a long chat uses, as we'll see in Chapter 21."),
            menu([
                ("Single-head", "One attention, full width.", "Bahdanau, Luong.", "tested in Table 3 (A): 0.9 BLEU worse"),
                ("Multi-head (MHA)", "h heads, each with its own Q, K, V projections.", "This paper; BERT; GPT-2 and GPT-3.", True),
                ("Multi-query (MQA)", "Many query heads share one key head and one value head.", "Shazeer 2019, a co-author of this paper; PaLM.", "came later"),
                ("Grouped-query (GQA)", "Query heads share keys and values in small groups.", "LLaMA 2 70B, LLaMA 3, Mistral (2023+).", "came later"),
                ("Multi-head latent (MLA)", "Keys and values compressed into a small latent vector.", "DeepSeek-V2 and V3 (2024).", "came later"),
            ], note="MQA, GQA and MLA exist to shrink the KV cache during generation; Chapter 21 shows the memory numbers."),
        ),
        section(
            "quiz", "❓ Quick check", "Multi-head attention",
            quiz(
                (f"Both the packed query matrix and the final mixer have shape {d} × {d}. Are they the same weights?", f"No. The query matrix produces {h} sets of {per_key} question features. The other takes {h} sets of {per_value} returned features and mixes them into the next {d}-feature row. Matching sizes don't imply shared parameters."),
                ("With d_model = 512 and h = 8, what are d_k and d_v?", "512 / 8 = 64 each."),
                ("Why does going from 1 head to 8 not increase the parameter count?", "Each head projects to a 64-wide subspace instead of 512; putting eight 512 × 64 matrices side by side gives the same number of weights as one 512 × 512 matrix. W^O stays 512 × 512 either way."),
                ("What is W^O for?", "After concatenating the heads (n × 512), W^O mixes their outputs into one representation per token, letting information found by different heads combine."),
                ("Why did 32 heads do worse than 16 in Table 3?", "The experiment does not isolate the cause (h, d_k and d_v change together), but a plausible contributor is that each head becomes only 16 wide, and rows (B) show that a small d_k hurts. There seems to be a sweet spot between many views and sharp views."),
            ),
        ),
    ]
    return course.chapter_page(
        "09-multi-head",
        paint="eight small heads beat one big one",
        lede="One head gives each word a single mix of clues. Can “it” keep track of both a noun and a verb without blending them together? The authors use eight heads in their base model. We'll check what each one sees and what the extra views cost. 🐙",
        learn=[
            "write the multi-head equations and give every shape",
            "explain why h heads of width d/h cost the same as one head of width d",
            "read Table 3 rows (A)",
        ],
        sections=sections,
        joke="An octopus has eight arms and, it turns out, eight attention heads. Coincidence? Yes. 🐙",
    )
