"""Chapter 07: attention as a soft dictionary lookup; queries, keys, values on the running example."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, heatmap


def hard_vs_soft() -> str:
    s = Svg(1000, 330, "A hash-map lookup returns one value for an exact key; attention returns a weighted blend of all values")
    s.text(250, 24, "🗝️ HashMap::get: exact match, one value", 15, "orange", weight=800)
    s.box(40, 60, 130, 40, "query: “cat”", "orange_soft", "orange", 14)
    keys = [("“the”", "V_the"), ("“cat”", "V_cat"), ("“sat”", "V_sat")]
    for i, (k, v) in enumerate(keys):
        y = 46 + i * 50
        hit = i == 1
        s.box(250, y, 90, 36, k, "orange_soft" if hit else "gray_soft", "orange" if hit else "line", 13)
        s.box(360, y, 90, 36, v, "orange_soft" if hit else "gray_soft", "orange" if hit else "line", 13)
    s.arrow(170, 80, 248, 114, "orange", 2.5)
    s.arrow(450, 114, 480, 114, "orange", 2.5)
    s.text(490, 114, "V_cat", 15, "orange", anchor="start", weight=800)
    s.text(250, 210, "keys", 12, "muted")
    s.text(405, 210, "values", 12, "muted")
    s.text(750, 24, "🌫️ Attention: fuzzy match, blended values", 15, "purple", weight=800)
    s.box(540, 60, 130, 40, "query q", "purple_soft", "purple", 14)
    weights = [0.02, 0.88, 0.10]
    for i, w in enumerate(weights):
        y = 46 + i * 50
        s.box(730, y, 80, 36, f"k{i + 1}", "purple_soft", "purple", 13)
        s.box(830, y, 80, 36, f"v{i + 1}", "teal_soft", "teal", 13)
        s.path(f"M670,80 C700,80 700,{y + 18} 728,{y + 18}", "purple", sw=1 + w * 5, arrow=True)
        s.text(925, y + 18, f"× {w:.2f}", 13, "teal", anchor="start", weight=800)
    s.text(830, 210, "output = 0.02·v1 + 0.88·v2 + 0.10·v3", 14, "teal", weight=800, mono=True)
    s.text(500, 270, "Every key is scored against the query (dot product), the scores become weights (softmax),", 13, "muted", italic=True)
    s.text(500, 292, "and the output is the weighted average of the values. Nothing is ever “not found”; it just gets a tiny weight.", 13, "muted", italic=True)
    return s.render()


def roles() -> str:
    s = Svg(1000, 230, "Each token plays three roles, produced by three learned projections of the same vector")
    s.box(40, 85, 150, 60, "token vector x", "orange_soft", "orange", 15, sub="(a row of X)")
    for i, (name, mat, desc, col) in enumerate([
        ("query q = x W_Q", "W_Q", "what am I looking for?", "purple"),
        ("key k = x W_K", "W_K", "what do I offer as a label?", "coral"),
        ("value v = x W_V", "W_V", "what do I hand over if chosen?", "teal")]):
        y = 20 + i * 70
        s.arrow(190, 115, 360, y + 25, col, 2.2)
        s.text(*[(262, 58), (275, 102), (262, 178)][i], f"× {mat}", 13, col, weight=800)
        s.box(360, y, 240, 50, name, f"{col}_soft", col, 15)
        s.text(620, y + 25, desc, 14, col, anchor="start", weight=700)
    return s.render()


def blend(N) -> str:
    c = N["ch07"]
    w = c["unscaled_weights"][0]
    v = c["v"]
    out = c["unscaled_output"][0]
    s = Svg(1000, 220, "The output for 'the' is a weighted average of the three value vectors")
    toks = ["the", "cat", "sat"]
    for i in range(3):
        x = 40 + i * 230
        s.box(x, 40, 160, 48, f"v_{toks[i]} = ({v[i][0]:g}, {v[i][1]:g})", "teal_soft", "teal", 14)
        s.text(x + 80, 116, f"× {w[i]:.3f}", 16, "purple", weight=800)
        if i < 2:
            s.text(x + 195, 64, "+", 22, "muted", weight=800)
    s.text(740, 64, "=", 24, "muted", weight=800)
    s.box(770, 40, 200, 48, f"({out[0]:.3f}, {out[1]:.3f})", "purple_soft", "purple", 15)
    s.text(870, 116, "new vector for “the”", 13, "purple", weight=800)
    s.text(500, 180, "“the” ends up mostly made of “cat”: after attention, the article carries information about its noun.", 13, "muted", italic=True)
    return s.render()


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def recipe(w, j: int) -> str:
    """Column j of a weight matrix as a recipe over the input features f1..f4."""
    parts = [(f"f{r + 1}" if row[j] == 1 else f"{g(row[j])}·f{r + 1}") for r, row in enumerate(w) if row[j] != 0]
    return " + ".join(parts) if parts else "0"


def project(x, w):
    return [sum(x[r] * w[r][j] for r in range(len(w))) for j in range(len(w[0]))]


def proj_rows(c):
    """Q, K, V for every token, re-derived from X and the three weight matrices and checked against the crate."""
    rows = []
    for t, x, q, k, v in zip(c["tokens"], c["x"], c["q"], c["k"], c["v"]):
        got = [project(x, c[w]) for w in ("w_q", "w_k", "w_v")]
        assert all(close(a, b) for want, have in zip((q, k, v), got) for a, b in zip(want, have))
        rows.append([t, vec(x), f"**{vec(q)}**", f"**{vec(k)}**", f"**{vec(v)}**"])
    return rows


def score_rows(c, i: int):
    q, k, s = c["q"][i], c["k"], c["raw_scores"][i]
    rows = []
    for j, (t, kj) in enumerate(zip(c["tokens"], k)):
        val = sum(a * b for a, b in zip(q, kj))
        assert close(val, s[j])
        rows.append([t, vec(kj), " + ".join(f"{g(a)}×{g(b)}" for a, b in zip(q, kj)), f"**{g(val)}**"])
    return rows


def softmax_rows(c):
    rows = []
    for t, sc, w in zip(c["tokens"], c["raw_scores"], c["unscaled_weights"]):
        ex = [math.exp(z) for z in sc]
        tot = sum(ex)
        assert all(close(e / tot, ww) for e, ww in zip(ex, w))
        rows.append([t, vec(sc), vec(ex, lambda v: f"{v:.4g}"), f"{tot:.4g}", f"**{vec(w, lambda v: f'{v:.3f}')}**"])
    return rows


def output_rows(c):
    rows = []
    for t, w, out in zip(c["tokens"], c["unscaled_weights"], c["unscaled_output"]):
        got = [sum(w[j] * c["v"][j][d] for j in range(len(w))) for d in range(len(out))]
        assert all(close(a, b) for a, b in zip(got, out))
        terms = " + ".join(f"{ww:.3f}×{vec(vv)}" for ww, vv in zip(w, c["v"]))
        rows.append([t, terms, f"**{vec(out, lambda v: f'{v:.3f}')}**"])
    return rows


def build(N) -> dict:
    c = N["ch07"]
    tok = c["tokens"]
    w0 = c["unscaled_weights"][0]
    values = c["v"]
    winner = w0.index(max(w0))
    assert tok[winner] == "cat"
    swapped = values.copy()
    swapped[1], swapped[2] = swapped[2], swapped[1]

    def blend_first(rows):
        return [sum(w * x for w, x in zip(w0, col)) for col in zip(*rows)]

    original = blend_first(values)
    changed = blend_first(swapped)
    assert all(close(x, y) for x, y in zip(original, c["unscaled_output"][0]))
    assert changed[0] > original[0]
    sections = [
        section(
            "lookup", "🗝️ A dictionary, but fuzzy", "Attention is a soft hash-map lookup",
            p("The writer in Chapter 06 could look back at the reader's notes. Let's build that lookup. If you're translating “it”, where do you look for the clue that the cat was tired? A dictionary entry for “it” can't tell you. We need a lookup that uses **this sentence** and can draw on more than one word."),
            p(
                "You use dictionaries every day: `map.get(&key)` compares your key with stored keys and returns the value of the exact match, or nothing. Attention is the same idea made **soft**: compare the query with **every** key, turn the similarities into weights, and return a **weighted average of all the values**. No exact match needed, nothing ever “not found”, and (this is the important part) the whole thing is differentiable, so it can be learned with gradient descent (Chapter 03). 🌫️",
            ),
            figure(hard_vs_soft(), "Left: an ordinary lookup. Right: attention, with illustrative weights. How to read the right side: line thickness is the weight each key earns; the output mixes the values in those proportions. The paper's definition below says exactly this, in more formal words."),
            table(
                ["", "`HashMap::get(&key)`", "Attention"],
                [
                    ["Compares the query with", "keys, for equality", "every key, by a similarity score (a dot product)"],
                    ["Returns", "the one matching value, or `None`", "a weighted average of **all** values"],
                    ["A slightly different query", "misses completely", "gets a slightly different blend"],
                    ["Keys and values come from", "whatever you inserted", "learned projections of the tokens themselves"],
                    ["Can be trained with gradients?", "no: a miss has no slope", "yes: every weight changes smoothly with the query"],
                ],
                note="How to read it: the last two rows are why attention can be learned. A small change to the weight matrices changes the result a little, so gradient descent knows which way to turn every knob.",
            ),
            quote("§3.2 Attention", "An attention function can be described as mapping a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors. The output is computed as a weighted sum of the values, where the weight assigned to each value is computed by a compatibility function of the query with the corresponding key."),
            callout("🔍 Search-engine analogy", "Your search text is the **query**. Each web page has a title and keywords, its **key**, used for matching. What you actually read is the page content, its **value**. Separating key from value matters: what something is matched on is not always what it delivers."),
            p("The rest of this chapter computes attention by hand for “the cat sat” in three steps: **scores** (every query dotted with every key), **weights** (softmax along each row) and **blend** (a weighted sum of the values). First, where the queries, keys and values come from."),
        ),
        section(
            "roles", "🎭 Three roles per token", "Where Q, K and V come from",
            p("In “the cat sat”, imagine “the” asking “which noun follows me?” The label that helps find “cat” and the information we want to take from “cat” can be quite different. Think of a search box, an index and the record you fetch. Those are the jobs of the **query**, **key** and **value**. The model learns numbers for these jobs. Nobody types the English question into it."),
            p(
                "In **self-attention**, every token is at once a querier, a key and a value. Three learned matrices (Chapter 02's projections) produce the three roles from the same token vector:",
            ),
            p(f"**Three roles means three sets of recipes.** Each token has {len(c['x'][0])} input features. We want a query with {len(c['q'][0])} entries, so its matrix needs {len(c['x'][0])} rows and {len(c['q'][0])} columns. The key needs the same output width because `score(query, key)` pairs matching coordinates. We also chose {len(c['v'][0])} entries for the value so the arithmetic fits here. That last width is independent. The key finds the record, the value is its payload."),
            figure(roles(), "Three projections of the same input. How to read it: the same token vector goes down three arrows, each multiplied by its own weight matrix. During training, $W^Q$, $W^K$ and $W^V$ learn what to look for, what to advertise and what to hand over."),
            eq(r"Q = X W^{Q}, \qquad K = X W^{K}, \qquad V = X W^{V}", None,
               r"$X$ is $n \times d_{\text{model}}$ (one row per token). With $W^Q, W^K$ of size $d_{\text{model}} \times d_k$ and $W^V$ of size $d_{\text{model}} \times d_v$, $Q$ and $K$ are $n \times d_k$ and $V$ is $n \times d_v$. In words: $d_k$ is how many numbers each query and key gets, $d_v$ how many each value gets. They are the paper's names for two more dials, and the authors set both to 64, smaller than a token's 512 (Chapter 09 explains the 64)."),
            p("Our running example from Chapter 02, “the cat sat”, with hand-picked weights ($d_{\\text{model}} = 4$, $d_k = d_v = 2$). Read each weight matrix column as a recipe over the four input features (Chapter 02):"),
            table(
                ["Matrix", "Output feature 1 =", "Output feature 2 ="],
                [[f"$W^{m}$", recipe(c[w], 0), recipe(c[w], 1)] for m, w in (("Q", "w_q"), ("K", "w_k"), ("V", "w_v"))],
                note="How to read it: the query and key recipes use the same ingredients in opposite slots. A token strong in f1 and f3 asks with its first number; a token strong in f2 and f4 advertises in its first number. So they will match each other. That is the toy's built-in story: “the” (f1, f3) will look for “cat” (f2, f4).",
            ),
            p("Apply the three recipes to every row of $X$:"),
            table(
                ["Token", "Row of X (f1, f2, f3, f4)", "Query q = x W^Q", "Key k = x W^K", "Value v = x W^V"],
                proj_rows(c),
                note="How to read a row: each column is one token's row of X pushed through one recipe. Every value was re-derived here and checked against the crate.",
            ),
            figures(
                (heatmap(c["q"], tok, ["q1", "q2"], "Q", cell=56, digits=0, hi="purple"), "Q = X W^Q"),
                (heatmap(c["k"], tok, ["k1", "k2"], "K", cell=56, digits=0, hi="coral"), "K = X W^K"),
                (heatmap(c["v"], tok, ["v1", "v2"], "V", cell=56, digits=0, hi="teal"), "V = X W^V"),
            ),
            code_pair("example.rs", "running_example", "attention.py", "running_example",
                      note="The same running example in both languages. In the paper's model the W matrices are learned and 512 × 64 (512 numbers in, 64 out); here they are 4 × 2 and made of 0s and 1s so you can check every product by hand."),
        ),
        section(
            "scores", "🤝 Step 1: compatibility scores", "Every query against every key, in one matmul",
            p(
                r"Remember [`score(cat, candidate)`](02-vectors-matrices.html#matmul)? Keep that function. The first argument is now a query, the second a key. In `score(Q[i], K[j])`, keep $i$ fixed and vary $j$ to fill a row. Repeat for each query to get the raw score matrix `S = Q @ K.T`, written $QK^T$. With one query and one key per token, a sentence of $n$ tokens gives an $n \times n$ grid.",
                f"Trace `S[0, 1]` again. This is `score(Q[0], K[1])`, the query for “the” against the key for “cat”. Using the vectors above, `score({vec(c['q'][0])}, {vec(c['k'][1])})` returns **{g(c['raw_scores'][0][1])}**. In this example every token supplies both a query and a key, so the grid has {len(tok)} rows and {len(tok)} columns.",
            ),
            p(f"Row “the” worked out. Its query is {vec(c['q'][0])}; dot it with each key:"),
            table(
                ["Key of", "Key k", "q_the · k, worked", "Score"],
                score_rows(c, 0),
                note="How to read it: “the” asks with its first number only (its query is (2, 0)), so a key scores by its first number times 2. “cat” advertises 3 there and wins; “sat” offers 2; “the” itself offers 0. Chapter 02 worked out all nine entries.",
            ),
            figure(heatmap(c["raw_scores"], [f"q_{t}" for t in tok], [f"k_{t}" for t in tok], "Raw scores Q Kᵀ", cell=70, digits=0, hi="purple",
                           row_title="query (who asks)", col_title="key (who answers)"),
                   "Raw compatibility scores for all nine pairs. How to read it: the top row is the table above. Bigger and darker means a better match."),
            p(
                "In this toy the grid happens to be symmetric (the score of “the” asking about “cat” equals “cat” asking about “the”), only because of how $W^Q$ and $W^K$ were picked. In a trained model they differ: how much an article needs its noun is not how much the noun needs the article.",
                "**At the paper's scale** queries and keys have 64 numbers each. The paper also runs 8 of these attention calculations side by side, each with its own $W^Q$, $W^K$, $W^V$ (each one is called a **head**; Chapter 09 explains why 8 beat 1). So a 25-token sentence gives a 25 × 25 grid of 625 scores per head, per layer.",
            ),
        ),
        section(
            "weights", "⚖️ Step 2: scores become weights", "Softmax along each row",
            p("The row for “the” tells us that “cat” outranks “sat”. It doesn't yet tell us how to mix them. Raw scores can be negative and needn't add up to a whole. **How much of the mix should each word get?** This is the other job for Chapter 04's softmax."),
            p("**Which weights?** We loaded the learned query and key matrices before seeing the sentence. Now we are about to compute a fresh set of mixing shares from this sentence's scores. We call those shares attention weights. Changing the words can change every share without changing the model's stored parameters."),
            p("Each row goes through softmax (Chapter 04): positive weights that sum to 1. (For now we skip the paper's $\\sqrt{d_k}$ scaling; Chapter 08 adds it and explains why it is needed.) All three rows, step by step:"),
            table(
                ["Query row", "Scores", "e^score", "Row total", "Weights = e^score ÷ total"],
                softmax_rows(c),
                note=f"How to read it: each row is handled on its own. In row “the”, a 2-point gap between “cat” (6) and “sat” (4) becomes a ratio of e² ≈ {c['unscaled_weights'][0][1] / c['unscaled_weights'][0][2]:.1f} between their weights. Row “cat” has a tie at 6, so its weight splits evenly between “the” and “sat”. Rows sum to 1; columns do not have to.",
            ),
            figure(heatmap(c["unscaled_weights"], [f"the" if i == 0 else tok[i] for i in range(3)], tok, "Attention weights softmax(Q Kᵀ)", cell=70, digits=3, hi="purple",
                           row_title="query", col_title="attends to"),
                   "Each row is a probability distribution: “the” looks at “cat”; “cat” splits between “the” and “sat”; “sat” mostly looks at itself."),
            p("**Why normalise one row at a time?** In a meeting, give each person their own minute to divide among the speakers they want to hear. Adding someone who only listens shouldn't cut your minute in half. Likewise, adding another query with the same keys and values should leave your answer alone. A softmax over the whole grid would make those queries compete for a single budget."),
            p("These weights are the famous **attention maps** you see in papers and visualisation tools (Chapter 18 shows the paper's own): one grid per head, per layer, read row by row as “who listens to whom”."),
        ),
        section(
            "output", "🥣 Step 3: blend the values", "A weighted average of the value vectors",
            p("Try handing the row of weights to the next layer. It tells us where “the” looked, but it contains none of the features we went looking for. Now we fetch the **values**. Multiply each value vector by its share, then add the contributions one coordinate at a time."),
            p(f"One query has a share for each of the {len(tok)} candidates. Each candidate supplies {len(values[0])} value coordinates. Combine the first coordinates using those shares, then the second coordinates. That gives {len(values[0])} output numbers for that query. Repeat for all {len(tok)} queries. The answer keeps the **number of queries** and the **width of a value**."),
            p(r"Finally each token's output is the weighted sum of all value vectors, using its row of weights: output $=$ weights $\times V$, a $(n \times n)(n \times d_v) = n \times d_v$ matmul."),
            figure(blend(N), "Row “the” worked out. Same recipe for every row, all rows in one matrix multiplication."),
            p("All three rows, with every term:"),
            table(
                ["Token", "Weighted sum of the values v_the, v_cat, v_sat", "Output"],
                output_rows(c),
                note=f"How to read a row: multiply each value vector by that token's weight for it, then add. “the” is {w0[1]:.0%} made of “cat”'s value; “cat” is an even mix of “the” and “sat”. Every output was re-derived here and checked against the crate.",
            ),
            figure(heatmap(c["unscaled_output"], tok, ["out1", "out2"], "Output = weights × V", cell=70, digits=3, hi="teal"), "The new representation of each token: a context-aware mix of the values it paid attention to."),
            p(
                "That is self-attention. Each token's new vector is built from the tokens it found relevant. After one layer, “the” already carries information about “cat”; after six layers (the paper stacks $N = 6$ of them, Chapter 13), every token has had six rounds of gathering context from everyone else. These are **contextual embeddings**: the vector for “bank” in “river bank” ends up different from “bank” in “bank account”. 🏦🌊",
                "**At the paper's scale** the values are 64 numbers per token per head, and the 8 heads' outputs are glued back into 512 numbers (Chapter 09). The arithmetic per head is exactly these three tables.",
            ),
            p("**What if we deliver the right message to the wrong address?** Freeze the query and key vectors. Swap just the values stored under “cat” and “sat”, like swapping two records in a database while leaving the index untouched. Predict whether the attention map changes before looking at the output."),
            table(
                ["What changed?", "Weight on cat", "Cat value", "Output for “the”"],
                [
                    ["Original lookup", f"{w0[winner]:.3f}", vec(values[winner]), vec(original, lambda v: f"{v:.3f}")],
                    ["Swapped values", f"{w0[winner]:.3f}", vec(swapped[winner]), vec(changed, lambda v: f"{v:.3f}")],
                ],
                note="Compare the middle columns first. The cat key still wins. It now retrieves a different value, so the same weights produce a different answer. A picture of the weights alone cannot tell us what the head delivered.",
            ) | {"minWidth": 320},
            callout("💡 The whole algorithm, in one line", r"$\text{output} = \text{softmax}(QK^T)\,V$. Two matrix multiplications and a softmax, after the three projections that produced $Q$, $K$ and $V$. Chapter 08 adds a single division, and you have the formula the whole paper is built around (its equation 1). Most of the remaining 10 pages of the paper explain how to use it well. 😄"),
        ),
        section(
            "self-cross", "🪞 Self and cross", "Where queries, keys and values come from",
            p("We've let “the” look at words in its own English sentence. What changes when a German decoder that has written “Die” needs to consult the English word “cat”? We can reuse the scoring code. Change which sequence supplies the question and which supplies the records."),
            table(
                ["Kind", "Queries from", "Keys and values from", "Used in the paper"],
                [
                    ["Self-attention", "the sequence itself", "the same sequence", "encoder layers; decoder layers (masked)"],
                    ["Cross-attention (encoder-decoder)", "the decoder", "the encoder's output", "the middle sub-layer of every decoder layer"],
                ],
                note="Same function, different inputs. Chapter 10 covers all three uses in the paper and the masks they need.",
            ),
            p("In cross-attention the two sides can have different lengths, and the shapes say so. Translating “the cat sat” (3 source tokens) while the decoder has written 4 target positions:"),
            table(
                ["Matrix", "Comes from", "Shape"],
                [
                    ["$Q$", "the 4 decoder positions", "4 × $d_k$"],
                    ["$K$, $V$", "the 3 encoder outputs", "3 × $d_k$, 3 × $d_v$"],
                    ["$QK^T$ and the weights", "every target position against every source word", "4 × 3"],
                    ["Output", "one blended source summary per target position", "4 × $d_v$"],
                ],
                note="How to read it: each German position asks “which English words matter for me right now?” and gets back a mix of the English words' values. This is Bahdanau's 2014 attention (Chapter 06), done with dot products.",
            ),
            p("**Which side gets updated?** Count the queries. When German positions ask English positions for help, we need a result at each German position. Reverse the roles and we would have an answer for each English position instead. Both calculations can be legal. Only one plugs straight back into the German writer."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Flavours of attention",
            p("When someone names a type of attention, listen for three decisions. Where do the candidates come from? Which ones can the query see? Do we blend their values or pick a single one? Several labels can apply to the same operation."),
            menu([
                ("Soft attention", "Weighted average over all positions; differentiable.", "Bahdanau 2014; this paper; all Transformers.", True),
                ("Hard attention", "Pick one position (sampled); not differentiable, trained with reinforcement-learning tricks.", "Image captioning (Xu et al. 2015).", False),
                ("Global attention", "Look at every position.", "Luong 2015 “global”; this paper.", True),
                ("Local / windowed attention", "Look only at a window around a position.", "Luong 2015 “local”; §4 “restricted” self-attention; Longformer, Mistral.", "suggested as future work (§4, §7)"),
                ("Self-attention", "Q, K, V from the same sequence.", "Earlier “intra-attention” models; this paper's encoder and decoder.", True),
                ("Cross-attention", "Q from one sequence, K and V from another.", "Bahdanau 2014; this paper's decoder.", True),
            ], note="The paper uses soft, global attention in both self and cross form. Local attention appears only as a suggestion for very long inputs."),
        ),
        section(
            "quiz", "❓ Quick check", "Queries, keys, values",
            quiz(
                ("I changed only the value vectors. Should my attention heat map change in this calculation?", "No. The query and key vectors determine the map here. Changing the values can change the output even when the map is identical."),
                ("In one sentence, what does attention compute?", "For each query, a weighted average of the value vectors, where the weights come from (softmaxed) similarity scores between the query and each key."),
                ("Why have separate keys and values instead of matching on the values themselves?", "What a token should be matched on can differ from what it should contribute. Separate learned projections let the model decide both independently."),
                (r"If the sentence has $n = 10$ tokens, what is the shape of $QK^T$?", "10 × 10: one score for every (query, key) pair."),
                ("Row “cat” has weights of about 0.5 on “the” and 0.5 on “sat”. What is its output?", "About the average of v_the = (2, 0) and v_sat = (2, 1): (2, 0.5). The exact numbers are in the output heat map: 0.499 × (2, 0) + 0.001 × (0, 2) + 0.499 × (2, 1)."),
            ),
        ),
    ]
    return course.chapter_page(
        "07-qkv",
        paint="a soft dictionary lookup",
        lede="The central idea of the paper, without the scary notation: every token asks a question (query), every token advertises an answer label (key) and carries content (value). Match questions to labels, blend the contents. We will compute it by hand for “the cat sat”. 🔍",
        learn=[
            "explain attention as a differentiable, fuzzy dictionary lookup",
            "compute Q, K, V, the score grid, the weights and the output for a 3-token sentence",
            "tell self-attention from cross-attention",
        ],
        sections=sections,
        joke="A HashMap returns None. Attention returns 0.002 of something. Attention is more polite. 🎩",
    )
