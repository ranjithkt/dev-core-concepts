"""Chapter 09: multi-head attention."""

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
        s.text(x + 56, 304, "Linear", 14, "purple", weight=800)
        s.text(x + 56, 322, f"× h (W_i^{name})", 11, "muted")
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


def build(N) -> dict:
    c = N["ch09"]
    tok = ["the", "cat", "sat"]
    rows_a = paper.table3_rows("(A)")
    base = paper.TABLE3[0]
    heads_pts = sorted([(r[1]["h"], r[3]) for r in rows_a] + [(8, base[3])])
    ppl_pts = sorted([(r[1]["h"], r[2]) for r in rows_a] + [(8, base[2])])
    sections = [
        section(
            "why", "🐙 Why more than one head", "One softmax can only look one way at a time",
            p(
                "A single attention computes one set of weights per token, one weighted average. But a word has many relationships at once: “it” needs its antecedent (“the animal”), its verb (“was tired”), maybe a nearby adjective. Averaging all of that into one distribution blurs it. The paper's phrase: “With a single attention head, averaging inhibits this.” 🌀",
                "The fix: run several attentions in parallel, each with its own learned projections, so each can specialise (syntax, coreference, nearby words, ...). Then glue their outputs together. Like a code review with several reviewers who each check something different: security, style, performance. 🕵️🕵️‍♀️🕵️‍♂️",
            ),
            quote("§3.2.2 Multi-Head Attention", "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this."),
        ),
        section(
            "equations", "📐 The equations", "Project, attend in parallel, concatenate, project again",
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
            figure(figure2_right(), "Figure 2 (right) redrawn. The three inputs are projected h times; each head runs equation 1; the h outputs are concatenated and projected by W^O."),
            quote("§3.2.2", "In this work we employ h = 8 parallel attention layers, or heads. For each of these we use dk = dv = dmodel/h = 64. Due to the reduced dimension of each head, the total computational cost is similar to that of single-head attention with full dimensionality."),
        ),
        section(
            "cost", "💰 Same price, more views", "Why 8 heads of 64 cost the same as 1 head of 512",
            p(
                r"Each head works in a 64-wide subspace instead of 512. Projection weights: one head of width 512 needs $W^Q$, $W^K$, $W^V$ of $512 \times 512$; eight heads of width 64 need eight $512 \times 64$ matrices each, which is again $512 \times 512$ in total. Plus $W^O$. Identical parameter count; the attention arithmetic is also about the same ($8 \times n^2 \times 64 = n^2 \times 512$).",
            ),
            table(
                ["Heads h", "d_k = d_v", "Parameters of one attention block"],
                [[str(r["h"]), str(r["d_k"]), f"{r['attention_block']:,}"] for r in c["table3_rows_a"]],
                note="Computed by `params::count`: always 4 × 512 × 512 = 1,048,576. Table 3 rows (A) vary h “keeping the amount of computation constant”, exactly as here.",
            ),
        ),
        section(
            "example", "🔢 Two heads on “the cat sat”", "Different projections, different attention patterns",
            p("Our running example with $h = 2$: head 1 uses the Chapter 07 projections; head 2 uses different hand-picked ones. $d_{\\text{model}} = 4$, each head is 2 wide, and $W^O$ is the identity so you can see the concatenated heads directly:"),
            figures(
                (heatmap(c["head1_weights"], tok, tok, "Head 1 weights", cell=62, digits=3, hi="purple"), "Head 1: “the” looks at “cat”, “sat” looks at itself."),
                (heatmap(c["head2_weights"], tok, tok, "Head 2 weights", cell=62, digits=3, hi="coral"), "Head 2: a different pattern; everyone leans toward “sat”."),
            ),
            figure(heatmap(c["output"], tok, ["h1·1", "h1·2", "h2·1", "h2·2"], "Concat(head₁, head₂) W^O", cell=64, digits=3, hi="teal"),
                   "Output: columns 1-2 come from head 1, columns 3-4 from head 2 (W^O = I here; a learned W^O would mix them)."),
            code_pair("multi_head.rs", "multi_head_forward", "attention.py", "multi_head",
                      note="Two implementations of the same equations. Rust loops over heads and slices column blocks (readable). PyTorch reshapes to (heads, n, d_k) and runs all heads as one batched matmul (fast). The cross-check confirms both match `torch.nn.MultiheadAttention`."),
            figure(reshape(), "The reshape trick: one big projection, viewed as 8 slices, transposed so the head dimension acts like a batch dimension."),
            code_py("attention.py", "multi_head_builtin"),
        ),
        section(
            "table3a", "📊 How many heads?", "Table 3 rows (A)",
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
                ("With d_model = 512 and h = 8, what are d_k and d_v?", "512 / 8 = 64 each."),
                ("Why does going from 1 head to 8 not increase the parameter count?", "Each head projects to a 64-wide subspace instead of 512; eight 512 × 64 matrices add up to one 512 × 512. W^O stays 512 × 512 either way."),
                ("What is W^O for?", "After concatenating the heads (n × 512), W^O mixes their outputs into one representation per token, letting information found by different heads combine."),
                ("Why did 32 heads do worse than 16 in Table 3?", "The experiment does not isolate the cause (h, d_k and d_v change together), but a plausible contributor is that each head becomes only 16 wide, and rows (B) show that a small d_k hurts. There seems to be a sweet spot between many views and sharp views."),
            ),
        ),
    ]
    return course.chapter_page(
        "09-multi-head",
        paint="eight small heads beat one big one",
        lede="One attention gives each word one way of looking at the sentence. Multi-head attention gives it eight, for the same price. Here is how the projections are split, why the cost stays flat, and what Table 3 says about the right number of heads. 🐙",
        learn=[
            "write the multi-head equations and give every shape",
            "explain why h heads of width d/h cost the same as one head of width d",
            "read Table 3 rows (A)",
        ],
        sections=sections,
        joke="An octopus has eight arms and, it turns out, eight attention heads. Coincidence? Yes. 🐙",
    )
