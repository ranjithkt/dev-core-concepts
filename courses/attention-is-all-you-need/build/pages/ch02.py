"""Chapter 02: vectors, dot products, matrices, matmul, projections, shapes as types."""

import math
import random

from lib import course
from lib.core import bullets, callout, code_pair, code_text, eq, figure, figures, menu, p, quiz, section, table
from lib.svg import Svg, heatmap


def vectors_figure(N) -> str:
    vecs = {v["name"]: v["v"] for v in N["ch02"]["vectors"]}
    s = Svg(700, 440, "Four 2-D word vectors drawn as arrows")
    ox, oy, sc = 350, 230, 190
    s.line(60, oy, 640, oy, "line", 1.5)
    s.line(ox, 20, ox, 420, "line", 1.5)
    colors = {"cat": "coral", "kitten": "orange", "car": "teal", "not-cat": "purple"}
    for name, (x, y) in vecs.items():
        s.arrow(ox, oy, ox + x * sc, oy - y * sc, colors[name], 3)
        dx = 10 if x >= 0 else -10
        s.text(ox + x * sc + dx, oy - y * sc - 10, f"{name} ({x}, {y})", 13, colors[name], anchor="start" if x >= 0 else "end", weight=800)
    s.text(640, oy + 18, "feature 1", 11, "muted", anchor="end")
    s.text(ox + 8, 28, "feature 2", 11, "muted", anchor="start")
    return s.render()


def strip_figure(d: int = 512, shown_head: int = 8, shown_tail: int = 2) -> str:
    """One token's vector drawn as a strip of numbered boxes: one box per dimension (illustrative values)."""
    rng = random.Random(2017)
    vals = [round(rng.uniform(-1, 1), 2) for _ in range(d)]
    s = Svg(1000, 200, "One token's vector: 512 numbers in a row, one per dimension")
    s.box(20, 70, 110, 44, "“cat”", "orange_soft", "orange", 16, sub="one token")
    s.arrow(132, 92, 156, 92, "ink", 2)
    cells = list(range(shown_head)) + [None] + list(range(d - shown_tail, d))
    x = 160
    for i in cells:
        if i is None:
            s.text(x + 57, 92, f"… {d - shown_head - shown_tail} more …", 13, "muted", weight=800)
            x += 120
            continue
        s.box(x, 70, 60, 44, f"{vals[i]:+.2f}", "teal_soft", "teal", 13, weight=700, r=7)
        s.text(x + 30, 134, f"dim {i + 1}", 11, "muted", weight=700)
        x += 66
    s.text(500, 30, "ONE vector = ONE point. Its 512 numbers are its 512 coordinates (one per dimension).", 14, "purple", weight=800)
    s.text(500, 172, "made-up values for illustration; a trained model learns them (Chapter 05)", 12, "muted", italic=True)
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
    s.text(780, 110, "= " + " + ".join(f"{a[0][k]:g}·{b[k][1]:g}" for k in range(len(b))), 16, "ink", mono=True, weight=700)
    s.text(780, 140, f"= {ab[0][1]:g}", 18, "purple", mono=True, weight=800)
    s.text(780, 190, "(n × m) @ (m × p) = (n × p)", 15, "muted", mono=True, weight=700)
    s.text(780, 214, "the inner sizes must match", 13, "muted", italic=True)
    return s.render()


def g(v: float) -> str:
    """A number as the page shows it: up to 4 significant digits, no float noise (0.7650000000000001 -> 0.765)."""
    return f"{v:.4g}"


def close(a: float, b: float) -> bool:
    return abs(a - b) < 1e-9


def gp(v: float) -> str:
    """A factor in a product: negatives in brackets, so 0.9×(-0.9) never reads as a subtraction."""
    return f"({g(v)})" if v < 0 else g(v)


def ssum(vals) -> str:
    """0.765 + 0.135, or -0.81 - 0.09: a sum written the way you would on paper."""
    out = g(vals[0])
    for v in vals[1:]:
        out += f" - {g(-v)}" if v < 0 else f" + {g(v)}"
    return out


def dot_terms(a, b) -> str:
    return " + ".join(f"{gp(x)}×{gp(y)}" for x, y in zip(a, b))


def length_rows(N):
    rows = []
    for v in N["ch02"]["vectors"]:
        a, b = v["v"]
        sq = a * a + b * b
        rows.append([v["name"], f"({g(a)}, {g(b)})", f"√({gp(a)}² + {gp(b)}²) = √({g(a * a)} + {g(b * b)}) = √{g(sq)}", g(math.sqrt(sq))])
    return rows


def dot_rows(N):
    """Every pair: products feature by feature, the dot product, the two lengths and the cosine,
    re-derived here and checked against the crate's matrix::dot and cosine_similarity."""
    vecs = {v["name"]: v["v"] for v in N["ch02"]["vectors"]}
    rows = []
    for pr in N["ch02"]["pairs"]:
        a, b = vecs[pr["a"]], vecs[pr["b"]]
        prods = [x * y for x, y in zip(a, b)]
        dot = sum(prods)
        la, lb = math.hypot(*a), math.hypot(*b)
        assert close(dot, pr["dot"]) and close(dot / (la * lb), pr["cosine"]), pr
        reading = ("almost the same direction 😺" if pr["cosine"] > 0.9 else "opposite 🙃" if pr["cosine"] < -0.9
                   else "unrelated-ish" if abs(pr["cosine"]) < 0.6 else "somewhat related")
        rows.append([f"{pr['a']} · {pr['b']}", f"{dot_terms(a, b)} = {ssum(prods)} = **{g(dot)}**",
                     f"{g(dot)} ÷ ({g(la)} × {g(lb)})", f"**{pr['cosine']:.3f}**", reading])
    return rows


def matmul_rows(N):
    a, b, ab = N["ch02"]["matmul_a"], N["ch02"]["matmul_b"], N["ch02"]["matmul_ab"]
    rows = []
    for i in range(len(a)):
        for j in range(len(b[0])):
            col = [b[k][j] for k in range(len(b))]
            v = sum(x * y for x, y in zip(a[i], col))
            assert close(v, ab[i][j])
            rows.append([f"({i}, {j})", "(" + ", ".join(g(x) for x in a[i]) + ")", "(" + ", ".join(g(x) for x in col) + ")",
                         dot_terms(a[i], col), f"**{g(v)}**"])
    return rows


def projection_rows(N, tok):
    x, wq, q = N["ch02"]["x"], N["ch02"]["w_q"], N["ch02"]["q"]
    rows = []
    for t, xr, qr in zip(tok, x, q):
        cells = []
        for j in range(len(wq[0])):
            col = [wq[k][j] for k in range(len(wq))]
            v = sum(a * b for a, b in zip(xr, col))
            assert close(v, qr[j])
            cells.append(f"{dot_terms(xr, col)} = **{g(v)}**")
        rows.append([t, "(" + ", ".join(g(v) for v in xr) + ")", *cells, "(" + ", ".join(g(v) for v in qr) + ")"])
    return rows


def recipe(wq, j: int) -> str:
    """Column j of W read as a recipe: which input features it adds up, and with what weight."""
    parts = [(f"f{k + 1}" if w == 1 else f"{g(w)}·f{k + 1}") for k, w in enumerate(row[j] for row in wq) if w != 0]
    return " + ".join(parts) if parts else "0"


def qk_rows(N, tok):
    q, k, s = N["ch07"]["q"], N["ch07"]["k"], N["ch07"]["raw_scores"]
    rows = []
    for i, qi in enumerate(q):
        for j, kj in enumerate(k):
            v = sum(a * b for a, b in zip(qi, kj))
            assert close(v, s[i][j])
            rows.append([f"{tok[i]} (row {i})", f"{tok[j]} (column {j})", f"({g(qi[0])}, {g(qi[1])}) · ({g(kj[0])}, {g(kj[1])}) = {dot_terms(qi, kj)}", f"**{g(v)}**"])
    return rows


def build(N) -> dict:
    c = N["ch02"]
    x, wq, q = c["x"], c["w_q"], c["q"]
    tok = ["the", "cat", "sat"]
    vecs = {v["name"]: v["v"] for v in c["vectors"]}
    cat = vecs["cat"]
    matches = {p["b"] if p["a"] == "cat" else p["a"]: p
               for p in c["pairs"] if "cat" in (p["a"], p["b"])}
    kitten, car = matches["kitten"], matches["car"]
    assert kitten["dot"] > car["dot"]
    sections = [
        section(
            "vectors", "📏 Vectors", "A vector is a fixed-size array of numbers",
            p("Chapter 01 left us with token IDs. Suppose the IDs for “cat” and “car” happen to be neighbours. If we renumbered the vocabulary tomorrow, would a car suddenly grow whiskers? 🐈 An ID lets us **find** a token. To **compare** tokens, we need a description whose numbers can carry useful information. Each ID looks up one such description, called a vector. Chapter 05 shows how the lookup works."),
            p(
                "Mathematicians will be upset by this definition, so let us say it quietly: for this course a **vector** is a `[f64; d]`, a fixed-size array of $d$ numbers. How many numbers should each token get? That is a design choice, and the paper's authors simply made one: in their main model every token becomes a vector of **512** numbers. They call this size $d_{\\text{model}}$, “the dimension of the model”, and because every layer hands these vectors to the next one, 512 turns up everywhere you look. Nothing magic about it: more numbers give a token more room for nuance but cost more memory and compute, so it is a dial, and the authors also built a bigger model set to 1,024 (Chapter 17 compares the two). 🎛️ You can picture a vector as an arrow from the origin to **one point**: easy to draw when the vector has 2 numbers, impossible to draw when it has 512, but the idea is the same. 🧘",
                "Each number is a **feature**. In a toy example we might name them (“is it an animal?”, “is it small?”). In a trained model these features are learned from examples. A single slot may contribute to many patterns. Words used in similar ways can end up pointing in similar directions.",
            ),
            callout("📄 How this course talks about the paper", "You do not need to have read the paper. When this course quotes one of its numbers, it is a setting the authors chose for their experiments, not a law of nature, and it is introduced here the first time it matters, with the reason behind it (or an honest shrug). 🤷 Three habits to know: the paper describes **two** models, a **base** model behind most of its experiments and a **big** model with wider settings for its best results; “§3.2” means section 3.2 of the paper; and “Table 3” or “Figure 1” are the paper's own tables and figures, which this course walks through."),
            p("**512 is the number of dimensions, not the number of points.** One token is one vector, and one vector is one point (one arrow). The vector's length in numbers says how many coordinates you need to say where that point is, and that count is the number of dimensions of the space:"),
            table(
                ["Vector", "How many numbers", "Dimensions of the space", "What it pins down"],
                [
                    ["(3, 4)", "2", "2", "one point on a flat page: 3 steps right, 4 steps up"],
                    ["(3, 4, 2)", "3", "3", "one point in a room: 3 right, 4 forward, 2 up"],
                    ["a token in the paper", "512", "512", "one point in a space with 512 independent directions"],
                ],
                note="How to read it: every row describes exactly one point. Adding a number to the vector does not add a point; it adds a direction the point can move in. “Dimension”, “coordinate”, “feature” and “entry” all name the same thing here: one slot of the array.",
            ),
            figure(strip_figure(), "The same idea as a picture: “cat” becomes one row of 512 numbers. Dimension 1 holds the first number, dimension 512 the last. The arrows below are the same thing with only 2 slots, so they fit on the page."),
            p("And a sentence? Each token is its own point, so a 25-token sentence is **25 points**, each with **512 coordinates**: 25 rows of 512 numbers, the 25 × 512 matrix of the “Matrices” section below. The number of tokens can change from sentence to sentence; the 512 never does, because every token's vector has the same fixed size (the `d` in `[f64; d]`)."),
            figures(
                (vectors_figure(N), "Four toy word vectors with 2 features each. How to read it: four tokens, so four points (four arrows); each has 2 numbers, so the space has 2 dimensions. Every arrow starts at the centre; go right by the first number and up by the second (negative numbers go left and down). Cat and kitten point almost the same way; car points elsewhere; not-cat points the opposite way."),
            ),
            p(f"**Length and direction are two separate facts.** A vector has a **length** (also called its norm, written ‖v‖) and a **direction**. The length is Pythagoras: square every entry, add them up, take the square root. For (3, 4): 3² + 4² = 9 + 16 = 25, and √25 = {c['norm_34']:g}, the 3-4-5 triangle from school. The same recipe on our four arrows:"),
            table(
                ["Word", "Vector", "Length, worked", "Length"],
                length_rows(N),
                note="Compare “cat” and “not-cat”. Their arrows have the same length and point in opposite directions. If we kept only the lengths, our program would have just lost the difference. 🙃",
            ),
            p(f"**At the paper's scale** only the count changes: a token is 512 numbers instead of 2, its length is the square root of a sum of 512 squares, and the arrow lives in a 512-dimensional space nobody can draw. Every rule in this chapter works the same in any number of dimensions, which is why we can learn them in 2. In memory a 512-vector of `f64` is {512 * 8:,} bytes; GPUs usually store `f32`, half that."),
        ),
        section(
            "dot", "⚡ The dot product", "Which arrow is a better match for “cat”?",
            p(
                "In the drawing, “cat” and “kitten” point almost the same way. “Car” veers off. **How could a program compare those arrows using only their coordinates?** Imagine writing `score(cat, candidate)`. It takes two vectors and returns one number. We can call it for each candidate, even when there are far too many dimensions to draw. 📐",
                "**Why would a translator need scores?** Read “The cat sat on the mat because it was tired.” To make sense of “it”, you'd probably look back at “cat”. The Transformer has a way to use context like that, called **attention**. It scores how well each word fits what “it” is looking for, then uses those scores to decide how much information to take from each word.",
                f"Let's try the scoring part on our toy arrows. Start with “cat” ({g(cat[0])}, {g(cat[1])}) and “kitten” ({g(vecs['kitten'][0])}, {g(vecs['kitten'][1])}). **Multiply the first coordinates together, multiply the second coordinates together, then add the products.** The result is the **dot product**. The dot in “cat · kitten” stands for that whole operation.",
            ),
            table(
                ["Pair", "Multiply, then add", "Score"],
                [[f"cat · {name}", f"{dot_terms(cat, vecs[name])} = {ssum([a * b for a, b in zip(cat, vecs[name])])}",
                  f"**{g(matches[name]['dot'])}**"]
                 for name in ("kitten", "car")],
                note="Keep “cat” fixed and read across each row. The first coordinate gives “kitten” a big lead. “Car” gains ground on the second coordinate, but can’t catch up.",
            ) | {"minWidth": 320},
            p(
                f"**“Kitten” wins this comparison** because {g(kitten['dot'])} is larger than {g(car['dot'])}. Does that mean a {g(kitten['dot'] * 100)}% chance of kitten? 🐈 No. A score can be negative or greater than one. It only makes sense as a preference when you compare it with the other scores for the same question.",
                "Back to the tired cat. “It” and “cat” can go together even though they mean different things. For this comparison, the model learns to make two kinds of vector. A **query** describes what a token is looking for. A **key** describes what a candidate offers. Attention takes the dot product of the query for “it” with the key for “cat”, then with the key for “mat”, and so on. Chapter 07 shows how it turns those scores into weights.",
                r"**Now read the formula as a loop.** Call the two arrays $a$ and $b$. Both have $d$ entries. The index $i$ picks the same slot in each array. The big $\sum$ says “add up the products as $i$ runs from the first slot to the last”. That's the loop you just ran twice.",
            ),
            eq(r"a \cdot b = \sum_{i=1}^{d} a_i b_i = a_1 b_1 + a_2 b_2 + \dots + a_d b_d", None,
               rf"Try the same loop with one more slot. For $a = (1, 2, 3)$ and $b = (4, 5, 6)$, you get $1 \times 4 + 2 \times 5 + 3 \times 6 = 4 + 10 + 18 = {c['dot_123_456']:g}$."),
            p("**Why multiply, then add?** Look at one feature at a time. If both vectors are positive there, the product is positive: they agree. If both are negative, the product is positive again: they still agree. If one is positive and the other negative, the product is negative: they disagree. Big numbers make big products, so strong features count for more than weak ones. The sum then tallies the agreement over all features into one number."),
            p(
                r"**What if we care only about direction?** A longer arrow can get a bigger score without turning at all. For two nonzero arrows the geometry is $a \cdot b = \lVert a \rVert \, \lVert b \rVert \cos\theta$. The first two factors are the lengths. The last one, the cosine of the angle between the arrows, is 1 for the same direction, 0 for a right angle and −1 for opposite directions. Divide the dot product by both lengths to keep just that last part. That's **cosine similarity**. Try it on all four arrows:",
            ),
            table(
                ["Pair", "Dot product, feature by feature", "Cosine = dot ÷ (length × length)", "Cosine", "Reading"],
                dot_rows(N),
                note="Read the first row across. Divide the score you just computed by the two lengths from the Vectors section. Now compare “cat · not-cat”. Both coordinates disagree in sign, so both products are negative. Swapping the two arrows in any pair leaves the products unchanged, which is why “car · cat” matches “cat · car” above. The Rust crate computes both scores and the page checks each one.",
            ),
            p(f"**Try stretching the arrow.** Double the cat arrow to ({g(2 * cat[0])}, {g(2 * cat[1])}). "
              f"Its dot product with kitten doubles from {g(kitten['dot'])} to {g(2 * kitten['dot'])}, while the cosine stays {kitten['cosine']:.3f}. "
              "The paper's attention keeps this length effect. The authors divide by a different number, the square root of how many entries each query has. Chapter 08 explains why."),
            p(f"**At the paper's scale** attention does not compare the full 512-number vectors. The authors first shrink each token to 64 numbers for the comparison (a size they call $d_k$; Chapter 09 explains why 64), so an attention score is the dot product of two 64-number vectors: 64 multiplications, then the additions. A 25-token sentence needs 25 × 25 = {25 * 25:,} of them for one round of comparisons, and the paper's model runs 8 rounds side by side (called “heads”, Chapter 09) in each of its 6 stacked encoder layers (Chapter 13): {25 * 25 * 8 * 6:,} dot products before the decoder, the half that writes the translation, even starts. Your laptop does not break a sweat. 😎"),
            code_pair("matrix.rs", "dot", "basics.py", "dot"),
        ),
        section(
            "matrices", "🧮 Matrices", "A sentence is a matrix: one row per token",
            p(
                "So far our scoring function has taken a pair of vectors. To score a whole sentence, we need to keep track of **which vector belongs to which token**. Stack the vectors in sentence order and the row number does that bookkeeping for us.",
                "A **matrix** is a grid of numbers with a shape `rows × cols`. The paper's convention (and ours): **one row per token**. A sentence of $n$ tokens, each a $d_{\\text{model}}$-vector, is an $n \\times d_{\\text{model}}$ matrix. Our running example, used from here to Chapter 10, is the three-token sentence “the cat sat” with just 4 features per token:",
            ),
            figure(heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X: the running example", cell=56, digits=0, hi="orange"),
                   f"X has shape 3 × 4: three tokens, four features each. How to read it: one row per token, one column per feature, darker = bigger. Row “cat” is ({', '.join(g(v) for v in x[1])}). Small whole numbers so you can multiply along by hand."),
            p(
                f"**Indexes.** $X_{{ij}}$ (code: `x[i][j]`) is token $i$'s feature $j$. Math counts from 1 (the paper's $x_1$ is the first token); code counts from 0 (`x[0]`). The tables in this course use 0-based positions like the code, so `x[1][3]` = {g(x[1][3])} is feature 4 of “cat”.",
                "**Memory layout.** The crate's `Matrix` stores all `rows × cols` numbers in one flat `Vec<f64>`, row after row (**row-major**): element $(i, j)$ lives at index `i * cols + j`, the same layout as a C# `double[,]` or a C array. Reading along a row is a straight walk through memory, which is why “one row per token” is also the fast direction.",
            ),
            callout("🦀 Shapes are types", "Treat shapes like types. `(3 × 4) @ (4 × 2)` type-checks; `(3 × 4) @ (2 × 2)` is a type error. Our Rust crate checks shapes at run time and returns an error naming both shapes:",
                    f"`{c['shape_error']}`",
                    "PyTorch does the same (`RuntimeError: mat1 and mat2 shapes cannot be multiplied`). In Rust you can even put shapes into the type itself with const generics, `Matrix<const R: usize, const C: usize>`, so the mismatch fails at compile time. We do not, because sentence lengths are only known at run time."),
            p(f"**At the paper's scale** a 25-token sentence is a 25 × 512 matrix of {25 * 512:,} numbers. Each layer of the encoder, the part that reads the sentence, takes this matrix and gives back a matrix of the same shape."),
        ),
        section(
            "matmul", "✖️ Matrix multiplication", "Many dot products in one go",
            p("Remember calling our scoring function once for “kitten” and again for “car”? Suppose we have a whole list of questions and a whole list of candidates. We want **one score for every pair**. Put each question in a row of A and each candidate in a column of B. Matrix multiplication fills in the whole grid. Follow the coloured row and column below to see where one score lands."),
            figure(matmul_figure(N), "Entry (i, j) of the product is the dot product of row i of the left matrix with column j of the right one. How to read it: the coral row of A and the teal column of B produce the purple cell. A 2 × 3 times a 3 × 2 gives a 2 × 2."),
            eq(r"(AB)_{ij} = \sum_{k=1}^{m} A_{ik} B_{kj} \qquad A \in \mathbb{R}^{n \times m},\; B \in \mathbb{R}^{m \times p},\; AB \in \mathbb{R}^{n \times p}", None,
               r"$\mathbb{R}^{n \times m}$ is math for “an $n$ by $m$ grid of real numbers”: read it as the type `Matrix<n, m>`. The sum over $k$ walks along row $i$ of $A$ and down column $j$ of $B$ at the same time."),
            p("All four entries of A B, worked:"),
            table(
                ["Entry (i, j)", "Row i of A", "Column j of B", "Dot product, worked", "Value"],
                matmul_rows(N),
                note=f"Each output entry is one dot product. 2 rows × 2 columns = 4 dot products of 3 multiplications each: {2 * 3 * 2} multiply-adds. In general (n × m) @ (m × p) costs n × m × p multiply-adds, which is the number to remember when Chapter 14 compares costs.",
            ),
            p(
                "**Order matters.** A B is 2 × 2, but B A would be (3 × 2) @ (2 × 3) = 3 × 3: a different object entirely. Unlike ordinary numbers, A B and B A are usually not equal, and often only one of them type-checks.",
                "That one operation is the workhorse of the entire paper. GPUs are built to do it absurdly fast, which is why the authors kept saying their design is fast “since it can be implemented using highly optimized matrix multiplication code” (§3.2.1, the paper's section on attention). If you can phrase your algorithm as a big matmul, the hardware will love you. ❤️",
                f"**At the paper's scale:** the authors' model multiplies every token's 512 numbers by 512 × 512 weight matrices again and again (the next section shows what such a multiplication does). One of them, for a 25-token sentence, is (25 × 512) @ (512 × 512): {25 * 512 * 512:,} multiply-adds. The authors trained on NVIDIA P100 graphics cards, a 2016 design, and the paper assumes each manages about 9.5 trillion floating-point operations per second (its footnote 5). A multiply-add counts as two, so that whole multiplication is about {2 * 25 * 512 * 512 / 9.5e12 * 1e6:.1f} microseconds of arithmetic.",
            ),
            code_pair("matrix.rs", "matmul", "basics.py", "matmul",
                      note="The Rust version is the triple loop in disguise: `n × p` outputs, each a sum over `m` products. Real libraries use the same math with cache-friendly blocking and thousands of GPU threads."),
        ),
        section(
            "projection", "🔦 Projections", "Multiplying by a weight matrix is a learned transformation",
            p(
                "We said attention needs a query for “it” and a key for “cat”. So far we have just one vector per token. **How do we make different vectors for different jobs?** Use the same row-by-column operation again, this time with a column of instructions for building each new feature. That's a **projection**.",
                "Multiplying the sentence matrix by a weight matrix $W$ transforms every token vector at once: $XW$ applies the same linear map to each row. If $W$ is $4 \\times 2$, every 4-number token becomes a 2-number token. The numbers inside $W$ are **parameters**: knobs the model learns during training (Chapter 03). The paper is full of these, all named $W$ with decorations: $W^Q$, $W^K$, $W^V$, $W^O$, $W_1$, $W_2$.",
                f"**Read each column of W as a recipe.** Output feature $j$ is a weighted sum of the input features, with the weights taken from column $j$ of $W$. In our $W^Q$, column 1 is the recipe q1 = {recipe(wq, 0)} and column 2 is q2 = {recipe(wq, 1)}. A trained model's recipes mix every input feature with odd weights like 0.137 or -0.82; ours are 0s and 1s so you can follow along.",
                "Here is the first projection of our running example. $W^Q$ turns each token into a **query** (Chapter 07 explains what a query is for):",
            ),
            figures(
                (heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X", cell=50, digits=0, hi="orange"), "X (3 × 4)"),
                (heatmap(wq, ["f1", "f2", "f3", "f4"], ["q1", "q2"], "W_Q", cell=50, digits=0, hi="teal"), "W^Q (4 × 2): learned weights"),
                (heatmap(q, tok, ["q1", "q2"], "Q = X W_Q", cell=50, digits=0, hi="purple"), "Q = X W^Q (3 × 2)"),
            ),
            p("Every row of $Q$, worked. Each cell is the token's row of $X$ dotted with one column of $W^Q$:"),
            table(
                ["Token", "Row of X", "q1 = row · column 1", "q2 = row · column 2", "Row of Q"],
                projection_rows(N, tok),
                note=f"How to read it: q1 follows the recipe {recipe(wq, 0)}, q2 the recipe {recipe(wq, 1)}. “cat” has nothing in f1 and f3, so its q1 is 0. Every row was re-derived here and checked against the crate's Q.",
            ),
            p(
                f"**One recipe for every token.** The same $W^Q$ is used for “the”, “cat” and “sat”, and for every token of every sentence of any length. That is why a projection has a fixed number of parameters (here 4 × 2 = {len(wq) * len(wq[0])}) no matter how long the sentence is.",
                f"**At the paper's scale** the input is a 512-number token and each query has 64 numbers (the authors' $d_k$ again; Chapter 09 explains the 64), so one $W^Q$ holds 512 × 64 = {512 * 64:,} learned numbers. The paper's model has its own $W^Q$, $W^K$ and $W^V$ for each of the 8 heads in every attention block. Chapter 13 adds them all up, and the total is less scary than it sounds.",
            ),
        ),
        section(
            "transpose", "🔄 Transpose", "Turning rows into columns, and every pairwise dot product at once",
            p(
                "One last snag. We built a query for each token and can build a key the same way. Both tables store tokens in **rows**. Matrix multiplication pairs a row with a **column**. How do we turn each key into a column without changing any of its numbers?",
                r"The **transpose** $K^T$ flips a matrix over its diagonal: rows become columns. Why care? If $Q$ is $n \times d$ (one query per token) and $K$ is $n \times d$ (one key per token), then $Q K^T$ is $n \times n$ and entry $(i, j)$ is $q_i \cdot k_j$: **every pairwise dot product, in one matmul**. That is the opening move of attention. Remember this sentence; it is the whole trick of Chapter 07. 🎯",
                r"Step by step on the running example. Chapter 07 makes the **keys** with a second weight matrix $W^K$, exactly the way we just made $Q$; here they are ready-made:",
            ),
            figures(
                (heatmap(N["ch07"]["k"], tok, ["k1", "k2"], "K", cell=50, digits=0, hi="teal"), "K = X W^K (3 × 2): one key per token"),
                (heatmap([list(r) for r in zip(*N["ch07"]["k"])], ["k1", "k2"], tok, "K^T", cell=50, digits=0, hi="teal"), "Kᵀ (2 × 3): rows became columns"),
                (heatmap(N["ch07"]["raw_scores"], tok, tok, "Q K^T", cell=50, digits=0, hi="purple"), "Q Kᵀ (3 × 3): all scores"),
            ),
            p("All nine entries of $Q K^T$, worked:"),
            table(
                ["Query (row of Q)", "Key (row of K)", "q · k, worked", "Score"],
                qk_rows(N, tok),
                note="How to read it: the row says whose query is asking, the column whose key is being checked; a big score means a good match. The shapes type-check: (3 × 2) @ (2 × 3) = 3 × 3. Chapter 07 turns each row of these scores into attention weights. Every score was re-derived here and checked against the crate.",
            ),
            p(
                "**Transposing is (almost) free.** No numbers need to move: a transpose only swaps which index walks along rows and which along columns. PyTorch's `k.T` returns a view of the same memory with its strides swapped, and BLAS libraries take a “transpose this operand” flag instead of copying.",
                f"**At the paper's scale** a 25-token sentence gives a 25 × 25 score matrix for each head: {25 * 25:,} dot products of 64 numbers each. Double the sentence and the matrix quadruples; Chapter 14 is all about that square.",
            ),
            table(
                ["Symbol in the paper", "Shape in the paper's base model (n tokens)", "What it is"],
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
            p("Stretching the “cat” arrow changed its dot product with “kitten” even though the arrow still pointed the same way. Would you want that to change a search result? Keep that choice in mind as you compare scores that use length, scores that ignore it and methods that learn their own comparison."),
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
                ("A query gives one key a score of zero. Can that key still get the most attention?", "Yes. If all the other scores are negative, zero is the highest score. Attention compares the available scores for the same query. A score of zero does not switch a key off."),
                ("Two nonzero vectors have a dot product of 0. What does that mean geometrically?", "They are perpendicular (orthogonal). Neither has any component in the direction of the other."),
                (r"If $Q$ and $K$ are both $n \times d$, what is $Q K^T$ and what is in it?", r"An $n \times n$ matrix whose entry $(i, j)$ is the dot product $q_i \cdot k_j$: every query compared with every key, in one matmul."),
                ("Why is phrasing work as one big matrix multiplication good for speed?", "GPUs (and BLAS libraries) are designed for exactly that operation: thousands of independent multiply-adds run in parallel, with heavily optimised memory access."),
            ),
        ),
    ]
    return course.chapter_page(
        "02-vectors-matrices",
        paint="dot products all the way down",
        lede="How can a word like “it” use a clue from “cat” earlier in a sentence? We'll give each token an array of numbers, score one pair, then score all the pairs at once. Along the way, you'll learn to read a matrix shape like a type signature. 📐",
        learn=[
            "compute a dot product and say what its sign and size mean",
            "multiply matrices and predict the result's shape like a type checker",
            "explain why Q Kᵀ contains every pairwise comparison",
        ],
        sections=sections,
        joke="There are 10 kinds of people: those who check matrix shapes, and those who get RuntimeErrors. 🧮",
    )
