"""Chapter 02: vectors, dot products, matrices, matmul, projections, shapes as types."""

import math
import random

from lib import course, paper, score_grid, weight_demo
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


def cosine_triangle(a, b):
    """Rotate the drawing so a points right. The angle comes from the two original headings."""
    assert math.hypot(*a) > 0 and math.hypot(*b) > 0
    turn = math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])
    angle = abs(math.remainder(turn, math.tau))
    hyp = math.hypot(*b)
    adj = sum(x * y for x, y in zip(a, b)) / math.hypot(*a)
    opposite = abs(a[0] * b[1] - a[1] * b[0]) / math.hypot(*a)
    assert close(math.hypot(adj, opposite), hyp) and close(adj / hyp, math.cos(angle))
    return adj, opposite, hyp, angle


def triangle_figure(cat, candidate, triangle):
    """Two same-scale views. The dashed perpendicular lands at F on the cat baseline."""
    adj, opposite, hyp, angle = triangle
    s = Svg(440, 380, f"Angle between cat and {candidate}. OF is adjacent, OB is the hypotenuse.")

    def side(px, py, name, value, color, size=16):
        s.text(px, py - 13, name, size, color, weight=750)
        s.text(px, py + 13, f"{value:.6f}", size, color, weight=750)
    x, scale = 30, 270
    y = 166 + scale * opposite * 0.48
    foot, top = x + scale * adj, y - scale * opposite
    end = x + scale * math.hypot(*cat)
    on_tip = close(foot, end)
    s.text(16, 17, f"cat · {candidate}", 18, "ink", anchor="start", weight=800)
    s.text(424, 17, f"θ = {math.degrees(angle):.2f}°", 18, "purple", anchor="end", weight=800)
    s.path(f"M{x},{y} L{foot},{y} L{foot},{top} Z", "cream", fill="cream", sw=0)
    s.line(x, y, end, y, "muted", 2)
    s.line(foot, top, foot, y, "coral", 2.3, dash="5 4")
    s.path(f"M{foot-12},{y} v-12 h12", "muted", sw=1.6)
    s.line(x, y, foot, y, "teal", 4)
    s.line(x, y, foot, top, "purple", 4)
    r = 100 if on_tip else 46
    s.path(f"M{x+r},{y} A{r},{r} 0 0 0 {x+r*math.cos(angle)},{y-r*math.sin(angle)}", "purple", sw=2)
    s.text(x + (167 if on_tip else 60), y - (14 if on_tip else 35), "θ", 16, "purple", weight=800)
    for px, py in ((x, y), (foot, y), (foot, top)):
        s.circle(px, py, 4, "ink", "ink")
    s.text(x - 7, y + 14, "O", 15, "ink", weight=800)
    s.text(foot + 8, top - 13, f"B · {candidate}", 15, "purple", anchor="start", weight=800)
    s.text(foot + 7, y + 15, "F · cat" if on_tip else "F", 15, "teal", anchor="start", weight=800)
    if not on_tip:
        s.circle(end, y, 3, "muted", "muted")
        s.text(end + 9, y, "cat", 15, "muted", anchor="start", weight=700)
    mx, my = (x + foot) / 2, (y + top) / 2
    if on_tip:
        s.line(mx, my - 5, mx, my - 42, "purple", 1.5)
        side(mx, my - 69, "Hypotenuse OB", hyp, "purple")
    else:
        s.line(x + (foot - x) * 0.8, y - (y - top) * 0.8, 216, 99, "purple", 1.5)
        side(300, 99, "Hypotenuse OB", hyp, "purple")
        s.line(foot + 4, my, 226, my, "coral", 1.5)
    side(365 if on_tip else 300, my, "Opposite FB", opposite, "coral", 14)
    side(mx, y + 36, "Adjacent OF", adj, "teal")
    if on_tip:
        s.text(220, 295, "F lands exactly on the tip of cat.", 16, "muted", weight=600)
    s.text(220, 359, f"cos θ ≈ {adj:.6f} ÷ {hyp:.6f} ≈ {adj/hyp:.3f}", 16, "ink", weight=800)
    return s.render()


def dot_rows(N):
    """Every pair: products feature by feature, the dot product, the two lengths and the cosine,
    re-derived here and checked against the crate's matrix::dot and cosine_similarity."""
    vecs = {v["name"]: v["v"] for v in N["ch02"]["vectors"]}
    rows = []
    for pr in N["ch02"]["pairs"]:
        left, right = pr["a"], pr["b"]
        if right == "cat":
            left, right = right, left
        a, b = vecs[left], vecs[right]
        prods = [x * y for x, y in zip(a, b)]
        dot = sum(prods)
        la, lb = math.hypot(*a), math.hypot(*b)
        assert close(dot, pr["dot"]) and close(dot / (la * lb), pr["cosine"]), pr
        adj, _, hyp, angle = cosine_triangle(a, b)
        rows.append([f"{left} · {right}", f"{dot_terms(a, b)} = {ssum(prods)} = **{g(dot)}**",
                     f"{g(dot)} ÷ {la:.6f} ≈ {adj:.6f}", f"{hyp:.6f}",
                     f"**{pr['cosine']:.3f}**", f"{math.degrees(angle):.2f}°"])
    return rows


def matmul_rows(N):
    a, b, ab = N["ch02"]["matmul_a"], N["ch02"]["matmul_b"], N["ch02"]["matmul_ab"]
    rows = []
    for i in range(len(a)):
        for j in range(len(b[0])):
            col = [b[k][j] for k in range(len(b))]
            v = sum(x * y for x, y in zip(a[i], col))
            assert close(v, ab[i][j])
            rows.append([f"S[{i}, {j}]", "(" + ", ".join(g(x) for x in a[i]) + ")", "(" + ", ".join(g(x) for x in col) + ")",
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
    kitten_tri = cosine_triangle(cat, vecs["kitten"])
    car_tri = cosine_triangle(cat, vecs["car"])
    adj, opposite, hyp, theta = kitten_tri
    cat_len = math.hypot(*cat)
    assert close(adj, cat_len) and 0 < car_tri[0] < cat_len
    assert close(adj / hyp, kitten["cosine"]) and close(car_tri[0] / car_tri[2], car["cosine"])
    longer_car = [2 * x for x in vecs["car"]]
    longer_dot = sum(x * y for x, y in zip(cat, longer_car))
    longer_cos = longer_dot / (cat_len * math.hypot(*longer_car))
    assert car["dot"] < kitten["dot"] < longer_dot
    assert close(longer_cos, car["cosine"]) and longer_cos < kitten["cosine"]
    questions, candidates = ("cat", "car"), ("kitten", "car")
    scores = [[math.fsum(a * b for a, b in zip(vecs[left], vecs[right], strict=True))
               for right in candidates] for left in questions]
    stored = {frozenset((p["a"], p["b"])): p["dot"] for p in c["pairs"]}
    for i, left in enumerate(questions):
        for j, right in enumerate(candidates):
            expected = math.hypot(*vecs[left])**2 if left == right else stored[frozenset((left, right))]
            assert close(scores[i][j], expected)
    assert q == N["ch07"]["q"] and tok == N["ch07"]["tokens"]
    first, second = ([g(value) for value in row] for row in scores)
    mixed = [vecs[name][1] for name in candidates]
    wrong = math.fsum(a * b for a, b in zip(cat, mixed, strict=True))
    assert not close(wrong, scores[0][1])
    example_row = [int(v) for v in c["matmul_a"][0]]
    example_col = [int(row[1]) for row in c["matmul_b"]]
    settings = paper.TABLE3_BASE
    width, heads = settings["d_model"], settings["h"]
    per_key, per_value = settings["d_k"], settings["d_v"]
    combined = heads * per_value
    assert width == combined and width == heads * per_key
    assert width * (heads * (2 * per_key + per_value) + combined) == N["ch13"]["base"]["attention_block"]
    n = 25  # Same illustrative sentence length throughout the chapter.
    square = combined * width
    recipes = weight_demo.RECIPES
    sample = weight_demo.outputs(cat)
    assert close(sample[0], cat[0] + cat[1]) and close(sample[1], cat[0] - cat[1])
    assert close(sample[2], cat[1])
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
            p("And a sentence? Each token is its own point, so a 25-token sentence is **25 points**, each with **512 coordinates**. Stack those rows and you get the 25 × 512 matrix in [the sentence example](02-vectors-matrices.html#sentence). The number of tokens can change from sentence to sentence. Each token still has the same fixed width in this model."),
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
                "In the drawing, “cat” and “kitten” point almost the same way. “Car” veers off. **How could a program compare those arrows using only their coordinates?** Imagine writing `score(cat, candidate)`. The first argument is the vector we are asking about. The second is the vector we are checking against it. Each call returns one number. We can call it for each candidate, even when there are far too many dimensions to draw. 📐",
                "**Why would a translator need scores?** Read “The cat sat on the mat because it was tired.” To make sense of “it”, you'd probably look back at “cat”. The Transformer has a way to use context like that, called **attention**. It scores how well each word fits what “it” is looking for, then uses those scores to decide how much information to take from each word.",
                f"Let's try the scoring part on our toy arrows. Start with “cat” ({g(cat[0])}, {g(cat[1])}) and “kitten” ({g(vecs['kitten'][0])}, {g(vecs['kitten'][1])}). **Multiply the first coordinates together, multiply the second coordinates together, then add the products.** The result is the **dot product**. From here on, `score(question, candidate)` means this raw dot product. Think of `cat` and `kitten` as variables holding those arrays.",
            ),
            table(
                ["Call", "Multiply, then add", "Score"],
                [[f"`score(cat, {name})`", f"{dot_terms(cat, vecs[name])} = {ssum([a * b for a, b in zip(cat, vecs[name])])}",
                  f"**{g(matches[name]['dot'])}**"]
                 for name in ("kitten", "car")],
                note="Read down the first column. Each call keeps the same first argument, “cat”, and supplies a different candidate. `score(cat, kitten)` is another way to write cat · kitten. The first coordinate gives “kitten” a lead that “car” can't make up on the second.",
            ) | {"minWidth": 320},
            p(f"**Keep these results together.** In candidate order `[kitten, car]`, the two calls give one row `[{first[0]}, {first[1]}]`. If we want to ask the same question about a different word, we can put its answers on the next row. That's the idea we'll use in [matrix multiplication](02-vectors-matrices.html#matmul)."),
            p(
                f"**“Kitten” wins this comparison** because {g(kitten['dot'])} is larger than {g(car['dot'])}. Does that mean a {g(kitten['dot'] * 100)}% chance of kitten? 🐈 No. A score can be negative or greater than one. It only makes sense as a preference when you compare it with the other scores for the same question.",
                "Back to the tired cat. “It” and “cat” can go together even though they mean different things. For this comparison, the model learns to make two kinds of vector. A **query** describes what a token is looking for. A **key** describes what a candidate offers. Attention takes the dot product of the query for “it” with the key for “cat”, then with the key for “mat”, and so on. Chapter 07 shows how it turns those scores into shares called **attention weights**. The shares depend on this sentence.",
                r"**Now read the formula as a loop.** Call the two arrays $a$ and $b$. Both have $d$ entries. The index $i$ picks the same slot in each array. The big $\sum$ says “add up the products as $i$ runs from the first slot to the last”. That's the loop you just ran twice.",
            ),
            eq(r"a \cdot b = \sum_{i=1}^{d} a_i b_i = a_1 b_1 + a_2 b_2 + \dots + a_d b_d", None,
               rf"Try the same loop with one more slot. For $a = (1, 2, 3)$ and $b = (4, 5, 6)$, you get $1 \times 4 + 2 \times 5 + 3 \times 6 = 4 + 10 + 18 = {c['dot_123_456']:g}$."),
            p("**Why multiply, then add?** Look at one feature at a time. If both vectors are positive there, the product is positive: they agree. If both are negative, the product is positive again: they still agree. If one is positive and the other negative, the product is negative: they disagree. Big numbers make big products, so strong features count for more than weak ones. The sum then tallies the agreement over all features into one number."),
        ),
        section(
            "cosine", "📐 Cosine similarity", "Should a longer arrow win?",
            p(
                "Imagine you're searching old incident reports for a failure like today's. For each report you count how often it mentions “timeout” and “retry”. Someone pastes the same log twice. Both counts double. **Should that report jump to the top of your search results?** Copy and paste would be a suspiciously effective search optimisation. 😏",
                "Draw those counts as an arrow. Its direction tells you the **mix** of timeouts and retries. Its length changes with the **amount** of text when you repeat the same log. If you want a similar mix, doubling every count should leave the match alone. That's what we mean by caring only about direction. If you're counting how many retries actually occurred, you need the counts too.",
                f"**Can length really change the winner?** Go back to the toy search for “cat”. Keep “cat” and “kitten” fixed. Double just the coordinates of “car” from ({g(vecs['car'][0])}, {g(vecs['car'][1])}) to ({g(longer_car[0])}, {g(longer_car[1])}). The arrow gets longer without turning even a little. Watch what happens to the dot product.",
            ),
            table(
                ["Candidate", "Original score", "After stretching only “car”"],
                [
                    ["kitten", f"**{kitten['dot']:.3f}**", f"{kitten['dot']:.3f}"],
                    ["car", f"{car['dot']:.3f}", f"**{longer_dot:.3f}**"],
                ],
                note=f"Read down each column. “Kitten” wins the first comparison. In the second, {dot_terms(cat, longer_car)} = {longer_dot:.3f}, so “car” wins entirely because we stretched it.",
            ) | {"minWidth": 320},
            p(
                "For this search we want “kitten” to keep winning. **What stayed the same when we stretched “car”?** Its angle to “cat”. A smaller angle means the arrows point more nearly the same way. We can turn that angle into a score where a larger number means a closer match.",
                "**Cosine similarity is the actual cosine of the angle between two nonzero vectors.** “Cosine” names the trigonometric function. “Similarity” tells you how we use its result. The closer the directions, the closer the score is to 1. We compare the vectors that represent the tokens, so the answer depends on the numbers we gave them.",
                "**Build the triangle.** Return to the original arrows. Put both tails at O and rotate the whole drawing until “cat” points right. The angle between the arrows stays the same. Call that angle θ (theta). From the tip B of “kitten”, drop a perpendicular to the line through “cat”. Call the landing point F. The little square at F marks a right angle.",
            ),
            figures(
                (triangle_figure(cat, "kitten", kitten_tri),
                 "Start at O. The teal segment OF runs along “cat”. The purple segment OB goes to “kitten”. Divide OF by OB. The dashed side FB closes the triangle."),
                (triangle_figure(cat, "car", car_tri),
                 "Keep the same “cat” baseline and move B to “car”. Now F falls short of the cat tip. Only the teal part counts as the adjacent side."),
            ),
            p(
                f"**Adjacent side OF ≈ {adj:.6f}.** This is the shadow of “kitten” along the direction of “cat”, also called its **projection** onto that direction. The original first coordinate of “kitten”, {g(vecs['kitten'][0])}, measures along the page's horizontal axis. OF measures along the cat arrow. Here F happens to land exactly at the cat tip. In the second drawing, OF is only {car_tri[0]:.6f}, even though the cat hasn't moved.",
                f"**Hypotenuse OB ≈ {hyp:.6f}.** It's the entire “kitten” arrow, the side across from the right angle at F. Its length comes from Pythagoras, √({g(vecs['kitten'][0])}² + {g(vecs['kitten'][1])}²). The dashed side **FB ≈ {opposite:.6f}** is opposite θ. Leave it out of the cosine ratio.",
            ),
            eq(r"\cos\theta = \frac{\text{adjacent}}{\text{hypotenuse}} = \frac{OF}{OB}", None,
               f"For “cat” and “kitten”, {adj:.6f} ÷ {hyp:.6f} ≈ **{kitten['cosine']:.6f}**. Rounded to three decimal places, that's **{kitten['cosine']:.3f}** in the table."),
            p(
                f"**Check it with a calculator.** In degree mode, cos({math.degrees(theta):.4f}°) ≈ {math.cos(theta):.6f}. The angle is about {math.degrees(theta):.2f} degrees. Its cosine is a number with no units. A score of {kitten['cosine']:.3f} tells us the arrows nearly line up. It doesn't tell us there's a {100 * kitten['cosine']:.1f}% chance the words mean the same thing.",
                "**How does the program find OF without drawing anything?** Imagine a ruler pointing along “cat”. To make a ruler one unit long, divide every coordinate of “cat” by its length. A dot product with that unit vector measures how far “kitten” reaches along the ruler. We can do the division after the dot product because every term shares the same divisor.",
            ),
            table(
                ["Step", "Using the original coordinates", "Result"],
                [
                    ["Measure the baseline arrow", f"‖cat‖ = √({g(cat[0])}² + {g(cat[1])}²)", f"{cat_len:.6f}"],
                    ["Find the adjacent side", f"OF = (cat · kitten) ÷ ‖cat‖ ≈ {g(kitten['dot'])} ÷ {cat_len:.6f}", f"{adj:.6f}"],
                    ["Measure the hypotenuse", f"OB = ‖kitten‖ = √({g(vecs['kitten'][0])}² + {g(vecs['kitten'][1])}²)", f"{hyp:.6f}"],
                    ["Take the cosine", f"OF ÷ OB ≈ {adj:.6f} ÷ {hyp:.6f}", f"**{kitten['cosine']:.6f}**"],
                ],
                note="Read down the last column. The first two entries match by coincidence. Try replacing “kitten” with “car” in the second step and you'll see why the distinction matters. We round only for display.",
            ),
            p("Combine those divisions. For any two nonzero vectors, call the baseline vector $a$ and the other vector $b$. The double bars mean length. This is the same right-triangle rule written in a form that works even when the vectors have hundreds of coordinates."),
            eq(r"\cos\theta = \frac{a \cdot b}{\lVert a\rVert\,\lVert b\rVert}", None,
               r"Equivalently, $a \cdot b = \lVert a\rVert\,\lVert b\rVert\cos\theta$. The code can compute the cosine directly with a dot product and two lengths. Use inverse cosine (acos) only if you want the angle back."),
            p(
                "**What if F lands behind O?** Then the angle is greater than 90° and the projection is negative. The physical length stays positive. The sign records which side of O the shadow falls on. At 90° the projection is zero. At 0° and 180° the arrows lie on one line, so the triangle flattens and the cosine is 1 and −1 respectively.",
                "A zero vector is different. It has no direction, so the angle is undefined and the formula would divide by zero. Our Rust implementation returns an error for that input.",
            ),
            table(
                ["Baseline · other", "Dot product, feature by feature", "Adjacent (signed OF) = dot ÷ baseline length", "Hypotenuse OB", "Cosine = OF ÷ OB", "Angle θ"],
                dot_rows(N),
                note="Use the first word as the baseline in each row. Compare “cat · kitten” with “cat · car”. The wider angle gives the smaller cosine. Swapping the words changes which arrow is the hypotenuse but leaves the angle and cosine unchanged. The build checks every score against the cosine of the angle between the original arrows.",
            ),
            p(f"**Did we fix the search?** Stretch “car” again. Its dot product doubles, but so does its length in the denominator. The two factors cancel. Its cosine stays {longer_cos:.3f}, so “kitten” still wins at {kitten['cosine']:.3f}. 🐈",
              f"**What if we stretched “cat” instead?** Both candidates would get twice their original dot products, {g(2 * kitten['dot'])} for “kitten” and {g(2 * car['dot'])} for “car”. The ranking would stay the same because “cat” is the common search term. Stretching just one candidate was the revealing test.",
              "**Should we always ignore length?** The log example had a specific reason to discard scale. In a learned vector, length can carry information the model uses. It has no universal meaning such as confidence. The choice depends on what you want the score to do.",
              "**Does the Transformer use this score?** The original paper uses **scaled dot-product attention**. It divides a query-key dot product by the square root of the number of entries in a query. Both arrow lengths still affect the score. Chapter 08 explains that choice. Chapter 05 uses cosine similarity to explore which word vectors point in similar directions."),
            p("That leaves a question. We can score a pair once we have the two vectors. Who makes a useful query and key from the original token features? We'll use the same dot product for that, too."),
            code_pair("matrix.rs", "dot", "basics.py", "dot"),
        ),
        section(
            "matrices", "🧮 Matrices", "Stack the inputs, one vector per row",
            p(
                "Let's go back to `score(cat, candidate)` with the **original** arrows. We asked “Which candidate matches cat better, kitten or car?” Now ask “Which candidate matches car better, kitten or car?” Only the first argument changes. Our questions are `[cat, car]` and our candidates are `[kitten, car]`.",
                "A **matrix** is a grid of numbers. Stack the vectors in each list as rows. Its **shape** is `rows × columns`. Here a row holds a whole vector and a column holds one coordinate across the list.",
            ),
            table(
                ["Index", "Questions · first argument", "Candidates · second argument"],
                [[str(i), f"**{left}** ({', '.join(g(v) for v in vecs[left])})",
                  f"**{right}** ({', '.join(g(v) for v in vecs[right])})"]
                 for i, (left, right) in enumerate(zip(questions, candidates, strict=True))],
                note="Read down each list independently. “Car” is allowed in both lists. An index tells us where a vector is stored. It doesn't restrict which candidate we can compare it with.",
            ) | {"minWidth": 320},
            p("**A trap for anyone reaching for `zip`.** Pairing only the entries on the same line would skip `score(cat, car)` and `score(car, kitten)`. We want every question against **every** candidate. Think of two nested loops, with the candidate loop starting over for each question."),
        ),
        section(
            "matmul", "✖️ Matrix multiplication", "Many dot products in one go",
            p(
                f"**One call gives one number.** Our [dot-product example](02-vectors-matrices.html#dot) gave `score(cat, kitten) = {first[0]}` and `score(cat, car) = {first[1]}`. We're using the original vectors and the raw dot product again. The cosine section asked a different question about those same arrows.",
                f"**One question gives one row.** Keep `cat` fixed and run `score(cat, candidate)` for each candidate in `[kitten, car]`. Put the answers side by side in that order and you get `[{first[0]}, {first[1]}]`.",
                f"**One more question gives one more row.** Change only the first argument. Call `score(car, candidate)` for each candidate in the same order and you get `[{second[0]}, {second[1]}]`. Stack the rows and call the result `S`.",
            ),
            table(
                ["Question", "Candidate · kitten", "Candidate · car"],
                [[f"**{left}**"] + [f"`score({left}, {right})` = **{g(scores[i][j])}**"
                                   for j, right in enumerate(candidates)]
                 for i, left in enumerate(questions)],
                note=f"Pick a row for the first argument and a column for the second. The top row is exactly the two answers from earlier. Bottom right is a real call too. `score(car, car)` multiplies each coordinate by itself and adds them, giving the squared length, {second[1]}.",
            ) | {"minWidth": 320},
            p(
                "**Where does matrix multiplication come in?** We just drew the answers. Now lay out the inputs so the computer can fill in those same cells. Call the question matrix `A`. Keep each question in a **row**. For the right-hand matrix `B`, turn each candidate into a **column**, preserving its coordinate order. That turn is called a **transpose**.",
                f"Start at `S[0, 1] = score(cat, car) = {first[1]}`. We count from zero, just like array indices. Read row 0 of A (“cat”) across and column 1 of B (“car”) down. Multiply the first coordinates (f1), multiply the second ones (f2), then add. **Select any score** to trace its call, or tab to the selected score and use the arrow keys. 🐈",
            ),
            score_grid.score_grid(questions, candidates, vecs, scores, g),
            p(
                "**Those four calls are the matrix multiplication.** Write `S = A @ B` to compute the whole grid. Write `S[i, j] = score(questions[i], candidates[j])` to explain one cell. The outer loop picks a question, the inner loop picks a candidate, and `score` walks their matching features.",
                f"**Why turn the candidates?** If both lists start out as rows, write `S = questions @ candidates.T`. The `.T` turns the candidate rows into the columns of B. Skip it and column 1 contains {g(mixed[0])} from “kitten” and {g(mixed[1])} from “car”. Now the top-right cell gives {dot_terms(cat, mixed)} = {g(wrong)} instead of {first[1]}. The shapes fit, the code runs, and you've scored a creature nobody asked for. 🐛",
            ),
            p(
                "**What changes with three features?** The next picture uses fresh whole numbers. There are still two questions and two candidates, so we still get four answers. Each call now multiplies three pairs of numbers.",
                f"Follow the same top-right cell. Read row 0 of A and column 1 of B as the two arguments in `S[0, 1] = score({example_row}, {example_col}) = {g(c['matmul_ab'][0][1])}`. That's where the purple number below comes from.",
            ),
            figure(matmul_figure(N), "The coral row supplies the first argument to `score`. The teal column supplies the second. The purple cell holds their answer. Read (2 × 3) @ (3 × 2) as two questions, three features each, two candidates."),
            p(r"**Translate the loop into the paper's notation.** In code `S[i, j] = score(questions[i], candidates[j])`. In the formula $i$ and $j$ still pick the row and column. Only $k$ moves while we compute this one answer. We write the product $AB$ in maths and `A @ B` in code. The formula counts from 1, so our code cell `S[0, 1]` is $(AB)_{1,2}$."),
            eq(r"(AB)_{ij} = \sum_{k=1}^{m} A_{ik} B_{kj} \qquad A \in \mathbb{R}^{n \times m},\; B \in \mathbb{R}^{m \times p},\; AB \in \mathbb{R}^{n \times p}", None,
               r"$\mathbb{R}^{n \times m}$ is math for “an $n$ by $m$ grid of real numbers”: read it as the type `Matrix<n, m>`. The sum over $k$ walks along row $i$ of $A$ and down column $j$ of $B$ at the same time."),
            p("Here are all four calls with the three-coordinate inputs. The left column uses code indices again."),
            table(
                ["S[i, j]", "Question · row i of A", "Candidate · column j of B", "score(question, candidate)", "Value"],
                matmul_rows(N),
                note=f"Each output entry is one dot product. 2 rows × 2 columns = 4 dot products of 3 multiplications each: {2 * 3 * 2} multiply-adds. In general (n × m) @ (m × p) costs n × m × p multiply-adds, which is the number to remember when Chapter 14 compares costs.",
            ),
            p(
                "**Order matters.** A B is 2 × 2, but B A would be (3 × 2) @ (2 × 3) = 3 × 3: a different object entirely. Unlike ordinary numbers, A B and B A are usually not equal, and often only one of them type-checks.",
                "That one operation is the workhorse of the entire paper. GPUs are built to do it absurdly fast, which is why the authors kept saying their design is fast “since it can be implemented using highly optimized matrix multiplication code” (§3.2.1, the paper's section on attention). If you can phrase your algorithm as a big matmul, the hardware will love you. ❤️",
                "So far each column of B held a candidate. What else could go in that slot? Try putting instructions for a calculation there. The same dot product can then build a new feature for a token.",
            ),
            code_pair("matrix.rs", "matmul", "basics.py", "matmul",
                      note="The Rust version is the triple loop in disguise: `n × p` outputs, each a sum over `m` products. Real libraries use the same math with cache-friendly blocking and thousands of GPU threads."),
        ),
        section(
            "weights", "🎛️ Feature weights", "How do weights turn old features into new ones?",
            p("**A token already has features. Why make more?** In “The cat sat on the mat because it was tired”, the vector for “it” needs to help find the animal it refers to. The vector for “cat” needs to help advertise a possible match. Those are different jobs. We can give the model a way to build new features from the ones it has. If all we wanted were the dot product of two ready-made vectors, we'd be done. We need weights here because we're asking the model to **build** the vectors first."),
            p(
                f"Let's practise the mechanics with deliberately simple rules. Take `cat = [{g(cat[0])}, {g(cat[1])}]`. We used `score(cat, candidate)` to compare words. This time we want two new features, the total of the coordinates and the gap between them. These toy rules illustrate the arithmetic. Training finds the useful rules for the translator.",
                "**Start with just the total.** A dot product already multiplies matching entries and adds them. Give it `[1, 1]` as the second argument. The first 1 says “take all of f1”. The other says “take all of f2”. Those multipliers are **weights**. Their job is to say how much of each input goes into one new feature.",
                f"`score(cat, [1, 1])` gives {dot_terms(cat, recipes[0][1])} = **{g(sample[0])}**. We used {len(cat)} weights for one output. Next try `score(cat, [1, −1])`. That gives {dot_terms(cat, recipes[1][1])} = **{g(sample[1])}**, the gap. Same input, different instructions. The two answers form a new row `[{g(sample[0])}, {g(sample[1])}]`.",
                "**Put the recipes side by side.** Just as each candidate got a column in B, each new feature gets a column in a **weight matrix** we'll call `W`. Each row of W belongs to an input feature. Each cell tells you how strongly that input contributes to that output. Read across the f2 row. Its +1 adds f2 to the sum and its −1 subtracts f2 from the gap.",
            ),
            weight_demo.matrices(vecs, g),
            p(
                "**Try changing just one thing.** Select one output and only the sum column remains. Select three and the extra recipe `[0, 1]` simply copies f2. Then add “car” to the input. X and Y gain a row, but W stays exactly the same. The model uses the same recipes for every token in this operation. A weight is one multiplier in W. A feature is one number in the input or output row.",
                f"**Why keep the same width if you're changing the features?** Compare `[{g(cat[0])}, {g(cat[1])}]` with `[{g(sample[0])}, {g(sample[1])}]`. Both rows fit the same array type. Inside, the coordinates now hold a sum and a gap. A square matrix can change every number. To copy the inputs instead, we could use `[1, 0]` and `[0, 1]` as our columns. The first keeps only f1, the second keeps only f2. The shape alone tells us nothing about which operation the weights perform.",
                "**Who writes the recipes?** We chose these easy ones so you can check them by eye. In the Transformer, training starts with initial values and adjusts the weights using errors on examples (Chapter 03). Once trained, this matrix can be reused across sentences. The input features change with the text. The learned weights belong to the model. Keep them separate from the attention weights mentioned earlier. Those are shares the model calculates for the current sentence.",
            ),
            callout("🦀 Read the function signature first",
                    "Imagine a function that takes `[input features]` and returns `[output features]`. A **dense** operation lets each output use every input. Give every input-output pair one weight, even when the value of a weight happens to be zero. So the matrix shape is **input features × output features**. A bias, introduced in Chapter 03, is a separate number per output when used."),
            p(
                f"**Where does the second {width} come from?** The authors chose {width} features per token for their base model. That tells us how many weights one recipe needs. It says nothing yet about how many recipes we want. Suppose the next part expects another {width}-feature row. We need {width} columns, each containing {width} weights. That's **{width} × {width} = {square:,} weights** in W. One token still comes out with only **{width} numbers**.",
                "Keep the input fixed below and change just the number of outputs. Each additional output costs one more column.",
            ),
            table(
                ["Outputs per token", "Shape of W", "Weights in W"],
                [[str(out), f"{width} × {out}", f"{width*out:,}"] for out in (1, per_key, width, settings["d_ff"])],
                note="Start at the top. One column produces one answer. Reading down the rows, only the output width changes. The first row is a thought experiment. The second makes a short query for attention. The third mixes the results from several heads. The last gives a layer more room to detect patterns before it shrinks the row again (Chapter 11).",
            ) | {"minWidth": 320},
            p(
                f"**Where does the paper actually use the square one?** The authors run {heads} attention calculations in parallel, called **heads**. For each token, each head returns {per_value} numbers. Joining those results gives {heads} × {per_value} = {combined} inputs to a final mixing step. That explains the **first {combined}**.",
                f"The authors want to add the mixed row back to the row that entered this attention block. That input had {width} numbers. To add the two rows coordinate by coordinate, the mixer must deliver {width} outputs. That's the **second {width}**. The paper calls this matrix $W^O$ in section 3.2.2. Chapter 09 shows the heads, and Chapter 11 shows the addition. A single head's query uses a different map, {width} inputs to {per_key} outputs.",
                f"**Now give it a sentence.** For an example with {n} tokens, `Y = X @ W` means multiplying `({n} × {combined}) @ ({combined} × {width})` to get a `{n} × {width}` result. W still stores {square:,} weights. Using those weights on {n} rows takes {n} × {square:,} = **{n*square:,} multiply-adds**. The {n} counts how often we use the matrix. It never becomes part of W.",
                f"**Why the hardware likes this.** The authors trained on NVIDIA P100 graphics cards. Their footnote 5 assumes about 9.5 trillion floating-point operations per second per card. Counting a multiply and an add separately gives {2*n*square:,} operations, or about {2*n*square/9.5e12*1e6:.1f} microseconds at that rate. That's an arithmetic estimate. It leaves out moving the data and starting the work.",
            ),
        ),
        section(
            "sentence", "🧮 The sentence matrix", "One row per token in “the cat sat”",
            p(
                "We can now get several features from a single row. Where will the questions and candidates for `score(question, candidate)` come from in a translator? Start with a single list, the tokens of the input sentence. Each token gets a row in a matrix called X. We'll make two different lists from X in a moment.",
                "A **matrix** is a grid of numbers with a shape `rows × cols`. The paper's convention (and ours): **one row per token**. A sentence of $n$ tokens, each a $d_{\\text{model}}$-vector, is an $n \\times d_{\\text{model}}$ matrix. We now switch to the sentence “the cat sat” and use four small whole numbers per token so we can follow every calculation through Chapter 10. The new “cat” row belongs to this example. It replaces the earlier two-coordinate toy arrow.",
            ),
            figure(heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X: the running example", cell=56, digits=0, hi="orange"),
                   f"X has shape 3 × 4: three tokens, four features each. How to read it: one row per token, one column per feature, darker = bigger. Row “cat” is ({', '.join(g(v) for v in x[1])}). Small whole numbers so you can multiply along by hand."),
            p(
                f"**Indexes.** $X_{{ij}}$ (code: `x[i][j]`) is token $i$'s feature $j$. Math counts from 1 (the paper's $x_1$ is the first token); code counts from 0 (`x[0]`). The tables in this course use 0-based positions like the code, so `x[1][3]` = {g(x[1][3])} is feature 4 of “cat”.",
                "**Memory layout.** The crate's `Matrix` stores all `rows × cols` numbers in one flat `Vec<f64>`, row after row (**row-major**): element $(i, j)$ lives at index `i * cols + j`, the same layout as a C# `double[,]` or a C array. Reading along a row is a straight walk through memory, which is why “one row per token” is also the fast direction.",
            ),
            p(f"Let's make a query with {len(q[0])} features from each row of {len(x[0])}. We need {len(q[0])} recipes with {len(x[0])} weights each. So W must be {len(x[0])} × {len(q[0])}. If a row of inputs has {len(x[0])} entries but a recipe supplies only {len(q[0])} weights, what would you multiply the remaining entries by? That's why the inner sizes have to match. The @ below is the same matrix multiplication you just used."),
            callout("🦀 Shapes are types", "Treat shapes like types. `(3 × 4) @ (4 × 2)` type-checks; `(3 × 4) @ (2 × 2)` is a type error. Our Rust crate checks shapes at run time and returns an error naming both shapes:",
                    f"`{c['shape_error']}`",
                    "PyTorch does the same (`RuntimeError: mat1 and mat2 shapes cannot be multiplied`). In Rust you can even put shapes into the type itself with const generics, `Matrix<const R: usize, const C: usize>`, so the mismatch fails at compile time. We do not, because sentence lengths are only known at run time."),
            p(f"**At the paper's scale** a 25-token sentence is a 25 × 512 matrix of {25 * 512:,} numbers. Each layer of the encoder, the part that reads the sentence, takes this matrix and gives back a matrix of the same shape."),
        ),
        section(
            "projection", "🔦 Projections", "Multiplying by a weight matrix is a learned transformation",
            p(
                "Which inputs should go into `score(question, candidate)` for this sentence? Attention calls the first vector a **query** and the second a **key**. We have only one row per token in X. **How do we make different vectors for different jobs?** Use the same row-by-column operation again, this time with a column of instructions for building each new feature. That's a **projection**.",
                "Multiplying the sentence matrix by a weight matrix $W$ transforms every token vector at once: $XW$ applies the same linear map to each row. If $W$ is $4 \\times 2$, every 4-number token becomes a 2-number token. The entries of $W$ are learned weights, also called **parameters**. The paper is full of these, all named $W$ with decorations: $W^Q$, $W^K$, $W^V$, $W^O$, $W_1$, $W_2$.",
                f"**Read each column of W as a recipe.** Output feature $j$ is a weighted sum of the input features, with the weights taken from column $j$ of $W$. In our $W^Q$, column 1 is the recipe q1 = {recipe(wq, 0)} and column 2 is q2 = {recipe(wq, 1)}. A trained model's recipes mix every input feature with odd weights like 0.137 or -0.82; ours are 0s and 1s so you can follow along.",
                "Here is the first projection of our running example. $W^Q$ turns each token into a **query** (Chapter 07 explains what a query is for):",
            ),
            p("The word **projection** is doing two jobs in this chapter. For cosine we measured a shadow along a particular line. Here each column asks a feature question such as “how much of f1 and f3 do I have together?” The columns can mix and rescale their inputs freely. We aren't dropping a perpendicular onto each column."),
            figures(
                (heatmap(x, tok, ["f1", "f2", "f3", "f4"], "X", cell=50, digits=0, hi="orange"), "X (3 × 4)"),
                (heatmap(wq, ["f1", "f2", "f3", "f4"], ["q1", "q2"], "W_Q", cell=50, digits=0, hi="teal"), "W^Q (4 × 2): two hand-picked recipes"),
                (heatmap(q, tok, ["q1", "q2"], "Q = X W_Q", cell=50, digits=0, hi="purple"), "Q = X W^Q (3 × 2)"),
            ),
            p(f"**Trace the top-right cell again.** In the candidate grid, `S[0, 1]` asked how well the first question matched the second candidate. In this calculation `Q[0, 1]` uses the row for “the” and the second recipe. `score({[int(v) for v in x[0]]}, {[int(r[1]) for r in wq]})` gives {g(q[0][1])}. This number becomes one coordinate of the question we'll ask later."),
            p("Every row of $Q$, worked. Each cell is the token's row of $X$ dotted with one column of $W^Q$:"),
            table(
                ["Token", "Row of X", "q1 = row · column 1", "q2 = row · column 2", "Row of Q"],
                projection_rows(N, tok),
                note=f"How to read it: q1 follows the recipe {recipe(wq, 0)}, q2 the recipe {recipe(wq, 1)}. “cat” has nothing in f1 and f3, so its q1 is 0. Every row was re-derived here and checked against the crate's Q.",
            ),
            p(
                f"**One recipe for every token.** The same $W^Q$ is used for “the”, “cat” and “sat”, and for every token of every sentence of any length. That is why a projection has a fixed number of parameters (here 4 × 2 = {len(wq) * len(wq[0])}) no matter how long the sentence is.",
                f"**At the paper's scale**, each query can use all {width} input features. The authors chose {heads} heads and gave each query {width} ÷ {heads} = {per_key} output features, a width they call $d_k$. One $W^Q$ therefore holds {width} × {per_key} = {width*per_key:,} learned numbers. Read the labels as job descriptions. $W^Q$ builds the question. $W^K$ builds the key with the same width $d_k$ so they can be compared. $W^V$ builds the content to retrieve, called a value. Chapter 09 explains the split.",
            ),
        ),
        section(
            "transpose", "🔄 Transpose", "Turning rows into columns, and every pairwise dot product at once",
            p(
                "We already know the operation. Replace `questions` with the query rows `Q`, and `candidates` with the key rows `K`. So `questions @ candidates.T` becomes `Q @ K.T`. The paper writes this as $QK^T$. We still compute `score(Q[i], K[j])` for each cell. The inputs are now projections of X. Our toy weights are hand-picked. A trained model learns those weights.",
                r"The **transpose** $K^T$ flips a matrix over its diagonal: rows become columns. Why care? If $Q$ is $n \times d$ (one query per token) and $K$ is $n \times d$ (one key per token), then $Q K^T$ is $n \times n$ and entry $(i, j)$ is $q_i \cdot k_j$: **every pairwise dot product, in one matmul**. That is the opening move of attention. Remember this sentence; it is the whole trick of Chapter 07. 🎯",
                r"Step by step on the running example. Chapter 07 makes the **keys** with a second weight matrix $W^K$, exactly the way we just made $Q$; here they are ready-made:",
            ),
            figures(
                (heatmap(N["ch07"]["k"], tok, ["k1", "k2"], "K", cell=50, digits=0, hi="teal"), "K = X W^K (3 × 2): one key per token"),
                (heatmap([list(r) for r in zip(*N["ch07"]["k"])], ["k1", "k2"], tok, "K^T", cell=50, digits=0, hi="teal"), "Kᵀ (2 × 3): rows became columns"),
                (heatmap(N["ch07"]["raw_scores"], tok, tok, "Q K^T", cell=50, digits=0, hi="purple"), "Q Kᵀ (3 × 3): all scores"),
            ),
            p("A useful debugging trick is to name the output axes before doing the multiplication. We want a row for each question and a column for each candidate. In QKᵀ the feature index disappears into each dot product. KᵀQ also multiplies successfully, but it sums over **tokens** and leaves a grid of feature pairs. Valid arithmetic, entirely the wrong question. 🙃"),
            p(f"**Trace the same cell again.** Row 0 now asks about “the” and column 1 checks “cat”. `S[0, 1] = score(Q[0], K[1])` uses {dot_terms(q[0], N['ch07']['k'][1])} = **{g(N['ch07']['raw_scores'][0][1])}**. That's a raw score. Chapter 07 turns a whole row into weights."),
            p("All nine entries of $Q K^T$, worked:"),
            table(
                ["Query (row of Q)", "Key (row of K)", "score(Q[i], K[j])", "S[i, j]"],
                qk_rows(N, tok),
                note="How to read it: the row says whose query is asking, the column whose key is being checked; a big score means a good match. The shapes type-check: (3 × 2) @ (2 × 3) = 3 × 3. Chapter 07 turns each row of these scores into attention weights. Every score was re-derived here and checked against the crate.",
            ),
            p(
                "**Transposing is (almost) free.** No numbers need to move: a transpose only swaps which index walks along rows and which along columns. PyTorch's `k.T` returns a view of the same memory with its strides swapped, and BLAS libraries take a “transpose this operand” flag instead of copying.",
                f"**At the paper's scale** a 25-token sentence gives a 25 × 25 score matrix for each head: {25 * 25:,} dot products of 64 numbers each. Double the sentence and the matrix quadruples; Chapter 14 is all about that square.",
            ),
            p(f"**Three grids with different jobs.** For {n} tokens, one head uses a learned {width} × {per_key} matrix to make queries. The resulting queries have shape {n} × {per_key}. Matching them against the keys gives {n} × {n} scores. Only the first of those grids is stored in the model. The others are calculated for this sentence."),
            p(f"The authors use {heads} heads in each of {settings['N']} encoder layers. With {n*n:,} pairs per head, that's {n*n*heads*settings['N']:,} dot products just for matching queries to keys in the encoder. A later chapter will also widen the token rows temporarily to {settings['d_ff']:,} features and bring them back. The final row of this reference table shows the two matrices for that round trip."),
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
            p("**Why do more axes appear in code?** Start with one score grid, with questions down the side and candidates across the top. Keep a separate grid for each attention head. If the program handles several sentences together, it also needs one set of grids per sentence. To locate one score you now give four indices, `sentence, head, question, candidate`. Those extra indices select a grid. They don't change the dot product inside it."),
            callout("📦 Batches and tensors", "Real implementations stack many sentences into a **batch** and split attention into heads, so the arrays become 3-D or 4-D (`batch × heads × tokens × features`) and get called **tensors**. The math per sentence is exactly the 2-D math here; the extra dimensions just say “do this for many sentences at once”."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to measure similarity",
            p("Remember how “car” overtook “kitten” when we stretched just the car arrow? Compare the scoring rules below by asking which ones would let that happen. A useful first test is whether doubling a candidate's coordinates should change the result."),
            menu([
                ("Dot product", "Sum of products; grows with length and alignment.", "Luong et al. 2015 (“dot” attention).", "almost: the paper scales it"),
                ("Scaled dot product", "Dot product divided by √d_k so its size does not grow with dimension.", "This paper; the standard choice in Transformers since.", True),
                ("Cosine similarity", "Cosine of the angle between nonzero vectors, from −1 to 1. Equal to their dot product after scaling each to unit length.", "Embedding search, retrieval, RAG.", False),
                ("Euclidean distance", "Straight-line distance between the points; smaller is more similar.", "k-nearest neighbours, clustering.", False),
                ("Bilinear (“general”)", "$q^T W k$: a learned matrix in the middle.", "Luong et al. 2015.", False),
                ("Additive (MLP)", "A tiny neural network scores each pair: $v^T \\tanh(W_1 q + W_2 k)$.", "Bahdanau et al. 2014, the first widely used attention for translation.", "compared in §3.2.1"),
            ], note="Six ways to ask “how similar are these two vectors?”. The paper picked the scaled dot product because it is a plain matmul (fast) and Chapter 08 shows why the scaling matters."),
        ),
        section(
            "quiz", "❓ Quick check", "Vectors and matrices",
            quiz(
                (f"A token has {width} features. Does that tell you how many weights its next dense map needs?", f"You also need the number of outputs. A single output needs {width} weights. A query with {per_key} outputs needs {width*per_key:,}. Producing {width} outputs needs {square:,}. Count biases separately."),
                (f"What happens to a {combined} × {width} weight matrix if we double the number of tokens?", f"It stays the same size. Its {square:,} learned numbers are shared across token positions. The output has twice as many rows and applying this particular map takes twice as many multiply-adds."),
                ("We add a third candidate and keep the same two questions. Which cells change?", "Append the new candidate as a column of B. The result gains one column with a call for each question. Every previous raw score stays put. Later, softmax will redistribute the weights when it sees the new candidate."),
                ("Which product gives a score for every pair of tokens, QKᵀ or KᵀQ?", "QKᵀ keeps both token axes. KᵀQ keeps both feature axes. With as many features as tokens, even the result sizes would look identical. Check what one cell sums over."),
                ("What is the shape of (5 × 512) @ (512 × 64)?", "5 × 64. The inner sizes (512) match and disappear; the outer sizes remain. Five tokens, each now a 64-number vector."),
                ("A query gives one key a score of zero. Can that key still get the most attention?", "Yes. If all the other scores are negative, zero is the highest score. Attention compares the available scores for the same query. A score of zero does not switch a key off."),
                ("A report contains the same log twice. Which score keeps the match unchanged when all its counts double, and why?", "Cosine similarity. All the counts grew in the same proportion, so the direction stayed the same. The raw dot product with a fixed query would double."),
                ("Why can't we just divide the length of “cat” by the length of “car” to get their cosine similarity?", f"The adjacent side ends at the perpendicular from the tip of “car”. Its length is {car_tri[0]:.6f}. Dividing that by the car hypotenuse {car_tri[2]:.6f} gives about {car['cosine']:.3f}. The cat tip was the landing point only in the kitten example."),
                ("Two nonzero vectors have a dot product of 0. What does that mean geometrically?", "They are perpendicular (orthogonal). Neither has any component in the direction of the other."),
                (r"If $Q$ and $K$ are both $n \times d$, what is $Q K^T$ and what is in it?", r"An $n \times n$ matrix whose entry $(i, j)$ is the dot product $q_i \cdot k_j$: every query compared with every key, in one matmul."),
                ("Why is phrasing work as one big matrix multiplication good for speed?", "GPUs (and BLAS libraries) are designed for exactly that operation: thousands of independent multiply-adds run in parallel, with heavily optimised memory access."),
            ),
        ),
    ]
    page = course.chapter_page(
        "02-vectors-matrices",
        paint="dot products all the way down",
        lede="How can a word like “it” use a clue from “cat” earlier in a sentence? We'll give each token an array of numbers, score one pair, then score all the pairs at once. Along the way, you'll learn to read a matrix shape like a type signature. 📐",
        learn=[
            "compute a dot product and say what its sign and size mean",
            "derive a weight matrix from the features a layer reads and the outputs it must produce",
            "multiply matrices and predict the result's shape like a type checker",
            "explain why Q Kᵀ contains every pairwise comparison",
        ],
        sections=sections,
        joke="There are 10 kinds of people: those who check matrix shapes, and those who get RuntimeErrors. 🧮",
    )
    page["extraCss"] += score_grid.CSS + weight_demo.CSS
    return page
