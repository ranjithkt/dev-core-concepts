"""Chapter 02: vectors, dot products, matrices, matmul, projections, shapes as types."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, code_text, eq, figure, figures, menu, p, quiz, section, table
from lib.svg import Svg, heatmap


def vectors_figure(N) -> str:
    vecs = {v["name"]: v["v"] for v in N["ch02"]["vectors"]}
    s = Svg(520, 440, "Four 2-D word vectors drawn as arrows")
    ox, oy, sc = 260, 230, 190
    s.line(40, oy, 500, oy, "line", 1.5)
    s.line(ox, 20, ox, 420, "line", 1.5)
    colors = {"cat": "coral", "kitten": "orange", "car": "teal", "not-cat": "purple"}
    for name, (x, y) in vecs.items():
        s.arrow(ox, oy, ox + x * sc, oy - y * sc, colors[name], 3)
        dx = 10 if x >= 0 else -10
        s.text(ox + x * sc + dx, oy - y * sc - 10, f"{name} ({x}, {y})", 13, colors[name], anchor="start" if x >= 0 else "end", weight=800)
    s.text(490, oy + 18, "feature 1", 11, "muted", anchor="end")
    s.text(ox + 8, 28, "feature 2", 11, "muted", anchor="start")
    return s.render()


def matmul_figure(N) -> str:
    a, b, ab = N["ch02"]["matmul_a"], N["ch02"]["matmul_b"], N["ch02"]["matmul_ab"]
    s = Svg(1000, 250, "Matrix multiplication: entry (i, j) is row i of A dotted with column j of B")
    cell = 46

    def grid(x0, y0, m, name, hl_row=None, hl_col=None, hl_cell=None, color="purple"):
        s.text(x0 + len(m[0]) * cell / 2, y0 - 16, name, 15, "ink", weight=800)
        for i, row in enumerate(m):
            for j, v in enumerate(row):
                on = (hl_row == i) or (hl_col == j) or (hl_cell == (i, j))
                s.rect(x0 + j * cell, y0 + i * cell, cell - 3, cell - 3, f"{color}_soft" if on else "white", color if on else "line", 6, 1.6 if on else 1)
                s.text(x0 + j * cell + cell / 2 - 1.5, y0 + i * cell + cell / 2 - 1.5, f"{v:g}", 15, "ink", weight=700, mono=True)

    grid(40, 60, a, "A (2 × 3)", hl_row=0, color="coral")
    s.text(200, 106, "@", 24, "muted", weight=800)
    grid(230, 40, b, "B (3 × 2)", hl_col=1, color="teal")
    s.text(350, 106, "=", 24, "muted", weight=800)
    grid(380, 60, ab, "A B (2 × 2)", hl_cell=(0, 1), color="purple")
    s.text(500, 210, "", 12)
    s.text(780, 80, "row 0 of A · column 1 of B", 14, "purple", weight=800)
    s.text(780, 110, "= 1·8 + 2·10 + 3·12", 16, "ink", mono=True, weight=700)
    s.text(780, 140, f"= {ab[0][1]:g}", 18, "purple", mono=True, weight=800)
    s.text(780, 190, "(n × m) @ (m × p) = (n × p)", 15, "muted", mono=True, weight=700)
    s.text(780, 214, "the inner sizes must match", 13, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch02"]
    x, wq, q = c["x"], c["w_q"], c["q"]
    tok = ["the", "cat", "sat"]
    pairs = c["pairs"]
    sections = [
        section(
            "vectors", "📏 Vectors", "A vector is a fixed-size array of numbers",
            p(
                "Mathematicians will be upset by this definition, so let us say it quietly: for this course a **vector** is a `[f64; d]`, a fixed-size array of $d$ numbers. In the paper every token becomes a vector with $d_{\\text{model}} = 512$ numbers. You can picture it as an arrow from the origin to a point, which works fine in 2 dimensions and requires a leap of faith in 512. 🧘",
                "Each number is a **feature**. In a toy example we might name them (“is it an animal?”, “is it small?”). In a trained model nobody names them; they are whatever helped the model reduce its loss. Similar things end up pointing in similar directions.",
            ),
            figures(
                (vectors_figure(N), "Four toy word vectors with 2 features each. Cat and kitten point almost the same way; car points elsewhere; not-cat points the opposite way."),
            ),
        ),
        section(
            "dot", "⚡ The dot product", "The single most important operation in this course",
            eq(r"a \cdot b = \sum_{i=1}^{d} a_i b_i = a_1 b_1 + a_2 b_2 + \dots + a_d b_d", None,
               r"Multiply matching entries, add them up. For $a = (1, 2, 3)$ and $b = (4, 5, 6)$: $4 + 10 + 18 = 32$."),
            p(
                r"Why it matters: the dot product measures **how much two vectors agree**. Geometrically, $a \cdot b = \lVert a \rVert \, \lVert b \rVert \cos\theta$, where $\theta$ is the angle between them and $\lVert a \rVert$ is the length. Same direction: big and positive. Perpendicular: zero. Opposite: negative. Divide out the lengths and you get the **cosine similarity**, a pure “same direction?” score between −1 and 1.",
            ),
            table(
                ["Pair", "Dot product", "Cosine similarity", "Reading"],
                [[f"{pr['a']} · {pr['b']}", f"{pr['dot']:.3f}", f"{pr['cosine']:.3f}",
                  "almost the same direction 😺" if pr["cosine"] > 0.9 else ("opposite 🙃" if pr["cosine"] < -0.9 else ("unrelated-ish" if abs(pr["cosine"]) < 0.6 else "somewhat related"))]
                 for pr in pairs],
                note="Computed by `matrix::dot` and `matrix::cosine_similarity` in the Rust crate. Attention (Chapter 07) uses exactly this dot product to decide which words should listen to which.",
            ),
            code_pair("matrix.rs", "dot", "basics.py", "dot"),
        ),
        section(
            "matrices", "🧮 Matrices", "A sentence is a matrix: one row per token",
            p(
                "A **matrix** is a grid of numbers with a shape `rows × cols`. The paper's convention (and ours): **one row per token**. A sentence of $n$ tokens, each a $d_{\\text{model}}$-vector, is an $n \\times d_{\\text{model}}$ matrix. Our running example, used from here to Chapter 10, is the three-token sentence “the cat sat” with just 4 features per token:",
            ),
            figure(heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X: the running example", cell=56, digits=0, hi="orange"), "X has shape 3 × 4: three tokens, four features each. Small whole numbers so you can multiply along by hand."),
            callout("🦀 Shapes are types", "Treat shapes like types. `(3 × 4) @ (4 × 2)` type-checks; `(3 × 4) @ (2 × 2)` is a type error. Our Rust crate checks shapes at run time and returns an error naming both shapes:",
                    f"`{c['shape_error']}`",
                    "PyTorch does the same (`RuntimeError: mat1 and mat2 shapes cannot be multiplied`). In Rust you can even put shapes into the type itself with const generics, `Matrix<const R: usize, const C: usize>`, so the mismatch fails at compile time. We do not, because sentence lengths are only known at run time."),
        ),
        section(
            "matmul", "✖️ Matrix multiplication", "Many dot products in one go",
            figure(matmul_figure(N), "Entry (i, j) of the product is the dot product of row i of the left matrix with column j of the right one. A 2 × 3 times a 3 × 2 gives a 2 × 2."),
            eq(r"(AB)_{ij} = \sum_{k=1}^{m} A_{ik} B_{kj} \qquad A \in \mathbb{R}^{n \times m},\; B \in \mathbb{R}^{m \times p},\; AB \in \mathbb{R}^{n \times p}", None,
               r"$\mathbb{R}^{n \times m}$ is math for “an $n$ by $m$ grid of real numbers”: read it as the type `Matrix<n, m>`."),
            p(
                "That one operation is the workhorse of the entire paper. GPUs are built to do it absurdly fast, which is why the authors kept saying their design is fast “since it can be implemented using highly optimized matrix multiplication code” (§3.2.1). If you can phrase your algorithm as a big matmul, the hardware will love you. ❤️",
            ),
            code_pair("matrix.rs", "matmul", "basics.py", "matmul",
                      note="The Rust version is the triple loop in disguise: `n × p` outputs, each a sum over `m` products. Real libraries use the same math with cache-friendly blocking and thousands of GPU threads."),
        ),
        section(
            "projection", "🔦 Projections", "Multiplying by a weight matrix is a learned transformation",
            p(
                "Multiplying the sentence matrix by a weight matrix $W$ transforms every token vector at once: $XW$ applies the same linear map to each row. If $W$ is $4 \\times 2$, every 4-number token becomes a 2-number token. The numbers inside $W$ are **parameters**: knobs the model learns during training (Chapter 03). The paper is full of these, all named $W$ with decorations: $W^Q$, $W^K$, $W^V$, $W^O$, $W_1$, $W_2$.",
                "Here is the first projection of our running example. $W^Q$ turns each token into a **query** (Chapter 07 explains what a query is for). Each row of $Q$ is that token's row of $X$ dotted with each column of $W^Q$:",
            ),
            figures(
                (heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X", cell=50, digits=0, hi="orange"), "X (3 × 4)"),
                (heatmap(wq, ["f1", "f2", "f3", "f4"], ["q1", "q2"], "W_Q", cell=50, digits=0, hi="teal"), "W^Q (4 × 2): learned weights"),
                (heatmap(q, tok, ["q1", "q2"], "Q = X W_Q", cell=50, digits=0, hi="purple"), "Q = X W^Q (3 × 2)"),
            ),
            p(r"Check one by hand: “the” is $(1, 0, 1, 0)$. Column 1 of $W^Q$ is $(1, 0, 1, 0)$, so $q_1 = 1 + 0 + 1 + 0 = 2$; column 2 is $(0, 1, 0, 1)$, so $q_2 = 0$. Row “the” of $Q$ is $(2, 0)$. ✅"),
        ),
        section(
            "transpose", "🔄 Transpose", "Turning rows into columns, and every pairwise dot product at once",
            p(
                r"The **transpose** $K^T$ flips a matrix over its diagonal: rows become columns. Why care? If $Q$ is $n \times d$ (one query per token) and $K$ is $n \times d$ (one key per token), then $Q K^T$ is $n \times n$ and entry $(i, j)$ is $q_i \cdot k_j$: **every pairwise dot product, in one matmul**. That is the opening move of attention. Remember this sentence; it is the whole trick of Chapter 07. 🎯",
            ),
            table(
                ["Symbol in the paper", "Shape (base model, sentence of n tokens)", "What it is"],
                [
                    ["$X$ (input to a layer)", "$n \\times 512$", "one 512-vector per token"],
                    ["$W_i^Q, W_i^K$", "$512 \\times 64$", "per-head query and key projections"],
                    ["$W_i^V$", "$512 \\times 64$", "per-head value projection"],
                    ["$W^O$", "$512 \\times 512$ (that is $h d_v \\times d_{\\text{model}}$)", "output projection after concatenating 8 heads"],
                    ["$Q K^T$", "$n \\times n$", "all pairwise query-key scores"],
                    ["$W_1$, $W_2$", "$512 \\times 2048$, $2048 \\times 512$", "the feed-forward layer's weights"],
                ],
                note="You do not need to understand these yet. Come back to this table after Chapter 09 and every row will make sense. That is a promise, not a threat.",
            ),
            callout("📦 Batches and tensors", "Real implementations stack many sentences into a **batch** and split attention into heads, so the arrays become 3-D or 4-D (`batch × heads × tokens × features`) and get called **tensors**. The math per sentence is exactly the 2-D math here; the extra dimensions just say “do this for many sentences at once”."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to measure similarity",
            menu([
                ("Dot product", "Sum of products; grows with length and alignment.", "Luong et al. 2015 (“dot” attention).", "almost: the paper scales it"),
                ("Scaled dot product", "Dot product divided by √d_k so its size does not grow with dimension.", "This paper; the standard choice in Transformers since.", True),
                ("Cosine similarity", "Dot product of unit-length vectors, between −1 and 1.", "Embedding search, retrieval, RAG.", False),
                ("Euclidean distance", "Straight-line distance between the points; smaller is more similar.", "k-nearest neighbours, clustering.", False),
                ("Bilinear (“general”)", "$q^T W k$: a learned matrix in the middle.", "Luong et al. 2015.", False),
                ("Additive (MLP)", "A tiny neural network scores each pair: $v^T \\tanh(W_1 q + W_2 k)$.", "Bahdanau et al. 2014, the first widely used attention for translation.", "compared in §3.2.1"),
            ], note="Six ways to ask “how similar are these two vectors?”. The paper picked the scaled dot product because it is a plain matmul (fast) and Chapter 08 shows why the scaling matters."),
        ),
        section(
            "quiz", "❓ Quick check", "Vectors and matrices",
            quiz(
                ("What is the shape of (5 × 512) @ (512 × 64)?", "5 × 64. The inner sizes (512) match and disappear; the outer sizes remain. Five tokens, each now a 64-number vector."),
                ("Two vectors have a dot product of 0. What does that mean geometrically?", "They are perpendicular (orthogonal): neither has any component in the direction of the other. For attention scores, it means “no particular match”."),
                (r"If $Q$ and $K$ are both $n \times d$, what is $Q K^T$ and what is in it?", r"An $n \times n$ matrix whose entry $(i, j)$ is the dot product $q_i \cdot k_j$: every query compared with every key, in one matmul."),
                ("Why is phrasing work as one big matrix multiplication good for speed?", "GPUs (and BLAS libraries) are designed for exactly that operation: thousands of independent multiply-adds run in parallel, with heavily optimised memory access."),
            ),
        ),
    ]
    return course.chapter_page(
        "02-vectors-matrices",
        paint="dot products all the way down",
        lede="The only math the Transformer really needs: arrays of numbers, the dot product as a similarity score, and matrix multiplication as many dot products at once. If you can read a shape like a type signature, you are 80% there. 📐",
        learn=[
            "compute a dot product and say what its sign and size mean",
            "multiply matrices and predict the result's shape like a type checker",
            "explain why Q Kᵀ contains every pairwise comparison",
        ],
        sections=sections,
        joke="There are 10 kinds of people: those who check matrix shapes, and those who get RuntimeErrors. 🧮",
    )
