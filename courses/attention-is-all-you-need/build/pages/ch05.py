"""Chapter 05: embeddings, lookup as one-hot matmul, meaning as geometry, weight tying, sqrt(d_model)."""

import math

from lib import course
from lib.core import callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap


def lookup_figure(N) -> str:
    table = N["ch05"]["table"]
    vec = lambda r: "[" + ", ".join(f"{v:.2f}" for v in table[r]) + "]"
    s = Svg(1000, 260, "An embedding table: token id selects a row")
    s.text(90, 30, "token ids", 14, "muted", weight=800)
    for i, (tid, w) in enumerate([(5, "apple"), (0, "king")]):
        s.box(40, 60 + i * 80, 100, 44, f"id {tid}", "orange_soft", "orange", 15, sub=w)
    s.rect(330, 30, 340, 210, "white", "purple", 12, 2)
    s.text(500, 20, "embedding table E (vocab × d_model)", 13, "purple", weight=800)
    names = ["king", "queen", "man", "woman", "prince", "apple", "mango"]
    for r, n in enumerate(names):
        y = 40 + r * 28
        hl = r in (0, 5)
        s.rect(340, y, 320, 24, "purple_soft" if hl else "gray_soft", "purple" if hl else "line", 5, 1)
        s.text(352, y + 12, f"row {r}: {n}", 12, "ink", anchor="start", weight=700 if hl else 500, mono=True)
    s.arrow(140, 82, 338, 40 + 5 * 28 + 12, "coral", 2.2)
    s.arrow(140, 162, 338, 40 + 12, "coral", 2.2)
    s.arrow(662, 52, 780, 90, "teal", 2.2)
    s.arrow(662, 192, 780, 170, "teal", 2.2)
    s.box(780, 70, 190, 40, vec(0), "teal_soft", "teal", 12)
    s.box(780, 150, 190, 40, vec(5), "teal_soft", "teal", 12)
    s.text(875, 222, "vectors the model works with", 12, "muted", italic=True)
    return s.render()


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def gp(v: float) -> str:
    return f"({g(v)})" if v < 0 else g(v)


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def vec(v) -> str:
    return "(" + ", ".join(g(x) for x in v) + ")"


def cos(a, b) -> float:
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def sentence_rows(c, sentence=("king", "woman", "queen")):
    """A sentence turned into a matrix: each token's id picks its row of the toy table."""
    ids = [c["words"].index(w) for w in sentence]
    return [[str(i), w, str(t), vec(c["table"][t])] for i, (w, t) in enumerate(zip(sentence, ids))]


def onehot_rows(c, tid: int = 5):
    """one-hot(tid) times each column of E: every product is zero except the one at row tid."""
    table, oh = c["table"], c["one_hot_5"][0]
    assert oh.index(1.0) == tid
    rows = []
    for j in range(len(table[0])):
        col = [r[j] for r in table]
        val = sum(a * b for a, b in zip(oh, col))
        assert close(val, c["lookup_5"][0][j])
        rows.append([f"column {j + 1}", vec(col), f"only row {tid} survives: 1 × {g(col[tid])}", f"**{g(val)}**"])
    return rows


def analogy_rows(c):
    t = dict(zip(c["words"], c["table"]))
    res = [k - m + w for k, m, w in zip(t["king"], t["man"], t["woman"])]
    assert all(close(a, b) for a, b in zip(res, c["analogy"]))
    steps = [[f["name"], vec(f["v"])] for f in ({"name": "king", "v": t["king"]}, {"name": "− man", "v": t["man"]}, {"name": "+ woman", "v": t["woman"]})]
    steps.append(["**= result**", f"**{vec(res)}**"])
    sims = sorted(((w, cos(res, v)) for w, v in t.items() if w not in ("king", "man", "woman")), key=lambda x: -x[1])
    assert sims[0][0] == c["analogy_nearest"] and close(sims[0][1], c["analogy_cosine"])
    return res, steps, sims


def tied_rows(c):
    h = c["tied_h"][0]
    rows = []
    for w, e, lg, pr in zip(c["words"], c["table"], c["tied_logits"][0], c["tied_probs"]):
        v = sum(a * b for a, b in zip(h, e))
        assert close(v, lg)
        rows.append([w, vec(e), " + ".join(f"{g(a)}×{g(b)}" for a, b in zip(h, e)), f"**{g(v)}**", f"{pr:.3f}"])
    return rows


def build(N) -> dict:
    c = N["ch05"]
    words = c["words"]
    base = N["ch13"]["base"]
    vocab, d = 37_000, 512
    res, an_steps, sims = analogy_rows(c)
    roy = c["table"][words.index("queen")]
    apple, mango = (words.index(w) for w in ("apple", "mango"))
    fruit_score = cos(c["table"][apple], c["table"][mango])
    assert close(fruit_score, c["cosine"][apple][mango]) and close(fruit_score, 1.0)
    assert c["table"][apple] != c["table"][mango]
    sections = [
        section(
            "why", "🧲 Why embeddings", "A token id is a primary key, not a meaning",
            p(
                "After tokenization, “cat” is token 3891 or some such. That number is like a database primary key: it identifies a row but says nothing about the thing. Token 3891 is not “close to” 3892 in any useful sense. Neural networks need numbers that **mean** something, where similar things are close together. 🧭",
                "An **embedding** gives every token a learned vector. The embedding table is a matrix with one row per vocabulary entry and one column per number in a token's vector. In the paper's model that means one row for each of its roughly 37,000 vocabulary pieces (Chapter 01) and one column for each of the 512 numbers the authors gave every token (Chapter 02): a 37,000 × 512 table. Looking up a token is just reading its row.",
            ),
            p("Keep two row counts separate. The stored table needs a row for **every possible ID**. The result of a lookup needs a row for **each occurrence in this sentence**. If “cat” appears twice, both occurrences read the same stored row. You get two copies in the sentence without adding a single learned weight."),
            figure(lookup_figure(N), "Embedding lookup: the id picks a row; the row is the token's vector. How to read it: coral arrows go from an id to its row, teal arrows from the row to the vector the model receives. (Toy 4-feature table from this chapter.)"),
            p("**A whole sentence at once.** Look up every token and stack the rows, and the sentence becomes the matrix Chapter 02 called $X$, one row per token. With this chapter's toy table:"),
            table(
                ["Position", "Token", "Id (row number)", "Row of the table = the token's vector"],
                sentence_rows(c),
                note="How to read it: the result is a 3 × 4 matrix, ready for every layer that follows. Nothing has been computed yet; it is pure copying.",
            ),
            p(f"**At the paper's scale** the table is {vocab:,} × {d} = {vocab * d:,} learned numbers, {vocab * d / base['total']:.0%} of the whole base model by our count, or about {vocab * d * 4 / 1e6:.0f} MB in 32-bit floats. A 25-token sentence becomes a 25 × {d} matrix."),
            code_pair("matrix.rs", "gather_rows", "basics.py", "embedding"),
            p("**Try renumbering the vocabulary.** Swap the IDs of “apple” and “mango” and move their table rows with them. Looking up “apple” still returns exactly the old apple vector. Change the IDs alone and the model quietly reads mango features for “apple”. A tokenizer and its embedding table have to agree on the same row numbers."),
        ),
        section(
            "onehot", "1️⃣ Lookup is a matrix multiply", "One-hot vectors, and why nobody actually builds them",
            p("In Rust you'd fetch the row for “apple” with an index. Why would a maths paper describe the same lookup as a matrix multiplication? Try making a row of switches with only the “apple” switch on. Watching every other row disappear explains the notation, and why the code takes a shortcut. 🦀"),
            p(r"Mathematically, a lookup is a matrix product: write the token as a **one-hot** row vector (all zeros, a single 1 at its id) and multiply by the table $E$. The 1 selects exactly one row. For id 5 (“apple”) in our 7-word table:"),
            eq(r"\underbrace{[" + ",".join(f"{v:g}" for v in c["one_hot_5"][0]) + r"]}_{\text{one-hot}(5)} \; E = E_{5} = [" + ", ".join(f"{v:g}" for v in c["lookup_5"][0]) + "]"),
            p("Why it works, column by column: entry $j$ of the result is the one-hot vector dotted with column $j$ of $E$. Six of the seven products are 0 × something, so only row 5 survives:"),
            table(
                ["Result entry", "Column of E (one number per word)", "One-hot · column", "Value"],
                onehot_rows(c),
                note="How to read it: the result is exactly row 5 of the table, “apple”. Multiplying by a one-hot vector is a very expensive way to copy a row.",
            ),
            p(
                "This view matters for two reasons. It shows the embedding is just a linear layer, so backprop trains it like any weight matrix, and it explains weight tying below. A bonus consequence: because the gradient flows back through that one-hot vector, only the rows of tokens that actually appeared in a batch get updated in that step. A rare token's row only learns when the token shows up.",
                f"In code, nobody multiplies by a {vocab:,}-wide vector of zeros: you index the row. Same result, {vocab:,} times less work: {vocab * d:,} multiply-adds per token for the one-hot product against {d} copies for the lookup. 😅",
            ),
        ),
        section(
            "geometry", "🗺️ Meaning as geometry", "A hand-made embedding to build intuition",
            p("A lookup gives us a row of numbers. How could we tell whether those numbers capture anything useful? In this toy vocabulary we'll ask whether we can change one property of a word while keeping another. Can we start from “king”, keep the royalty and land near “queen”?"),
            p("Real embeddings have hundreds of unnamed features. To see the idea, here is a toy table with 4 named features: royalty, masculine, feminine, fruit."),
            figures(
                (heatmap(c["table"], words, ["royal", "masc", "fem", "fruit"], "Toy embedding table", cell=58, hi="purple"), "The toy table: 7 words × 4 features. How to read it: one row per word, darker = more of that feature."),
                (heatmap(c["cosine"], words, [w[:5] for w in words], "Cosine similarity between every pair", cell=50, hi="teal"), "Each cell is the actual cosine of the angle between the two word vectors. Follow one row across. The diagonal is 1 because a vector makes a zero-degree angle with itself. Scores near 0 mean nearly perpendicular directions in this toy table."),
            ),
            p(f"**Can cosine tell these fruits apart?** Read the “apple” row {vec(c['table'][apple])} and the “mango” row {vec(c['table'][mango])}. Only the fruit coordinate is active. They differ in length but point the same way, so their cosine is {fruit_score:.3f}. Excellent if the question is “fruit or royalty?” Useless if you're ordering a specific smoothie. 🥭 The toy table kept a difference in length. Choosing cosine deliberately discards that last clue."),
            p("The famous party trick: take king − man + woman. Feature by feature:"),
            table(["Step", "Vector (royal, masc, fem, fruit)"], an_steps,
                  note=f"How to read it: subtracting “man” removes most of the masculine feature, adding “woman” puts in the feminine one, and the royalty of “king” survives (it ends at {g(res[0])}). The small leftovers come from “man” and “woman” not being perfectly pure."),
            p("Which remaining word points most nearly in the direction of that result? Use [the triangle from Chapter 02](02-vectors-matrices.html#cosine). The largest cosine means the smallest angle. We leave the three input words out of the search."),
            table(["Word", "Cosine with king − man + woman"], [[f"**{w}**" if k == 0 else w, f"{v:.3f}"] for k, (w, v) in enumerate(sims)]),
            p(
                f"The nearest word is **{c['analogy_nearest']}**, with cosine similarity {c['analogy_cosine']:.3f}: queen's own vector is {vec(roy)}. 👑 With real learned embeddings (word2vec, 2013) this kind of arithmetic works approximately for many relations, which surprised everyone at the time.",
            ),
            callout("🧠 Learned, not designed", "Nobody picks the features in a real model. The table starts random and backprop adjusts it like any other weights (Chapter 03), so that tokens used in similar contexts drift toward similar vectors. After training, directions in the space often line up with meaningful properties, but no one labelled them."),
        ),
        section(
            "paper", "📄 Embeddings in the paper", "§3.4: learned, shared three ways, and multiplied by √d_model",
            p("So far we've used one table to read words. A translator has to read the English input, read the German prefix and score the next German piece. Would you allocate a separate table for each job? Watch for the word **share** in the authors' answer."),
            quote("§3.4 Embeddings and Softmax", r"Similarly to other sequence transduction models, we use learned embeddings to convert the input tokens and output tokens to vectors of dimension dmodel. ... In our model, we share the same weight matrix between the two embedding layers and the pre-softmax linear transformation, similar to [30]. In the embedding layers, we multiply those weights by √dmodel."),
            p("Three facts packed into that paragraph:"),
            table(
                ["Fact", "Meaning"],
                [
                    ["Learned embeddings, dimension $d_{\\text{model}} = 512$", "One 512-number row per token, trained with everything else."],
                    ["One matrix shared three ways", "Encoder input embedding, decoder input embedding, and the final layer that produces logits all use the same $E$ (possible because the vocabulary is shared, Chapter 01)."],
                    ["Multiply by $\\sqrt{d_{\\text{model}}}$", "Embedding rows are scaled up by $\\sqrt{512} \\approx 22.6$ before the positional encoding is added."],
                ],
            ),
            p("Put together, this is the path of every token into the model: id → row of $E$ → multiply by 22.6 → add the positional encoding of its position (Chapter 12) → the first encoder (or decoder) layer. The next two sections take the second and third facts apart."),
        ),
        section(
            "tying", "🔗 Weight tying", "Using the embedding table backwards to score the next token",
            p("Looking up an ID answers “what vector goes with this token?” At output time we have the reverse problem. **Given the decoder's vector, which vocabulary rows are good matches?** Chapter 02 already gave us the comparison. We can score every row with a dot product."),
            p(
                r"At the very top of the decoder (the half of the model that writes the translation) sits a vector $h$ of 512 numbers: the model's final description of what the next token should be. To turn it into a score for every vocabulary entry, the paper's authors multiply it by the transpose of the embedding table: $\text{logits} = h E^T$. Entry $i$ is $h \cdot E_i$, the dot product of $h$ with token $i$'s embedding. **The largest dot product gives the highest next-token probability.** For a fixed $h$, the direction and length of each vocabulary vector both matter. Chapter 16 shows why a decoder might still explore other choices. Input and output speak the same geometric language.",
            ),
            p(f"**Turn the table, keep the numbers.** Our example stores {len(words)} words with {len(c['table'][0])} features each. To score them all, turn the {len(words)} × {len(c['table'][0])} table sideways. Now one {len(c['table'][0])}-feature decoder row can meet {len(words)} candidate columns. For the paper's example, `(1 × {d}) @ ({d} × {vocab:,})` gives one score for each of roughly {vocab:,} pieces. The transpose changes the direction of access. It creates no new trainable numbers."),
            eq(r"\text{logits} = h\,E^{T} \in \mathbb{R}^{1 \times V} \qquad P(\text{next token}) = \text{softmax}(h\,E^{T})"),
            p(f"Worked on the toy table with a final decoder vector h = {vec(c['tied_h'][0])}: a lot of royalty, a lot of feminine. Every word's logit is the dot product of h with that word's row, then softmax (Chapter 04) turns the logits into probabilities:"),
            table(
                ["Word", "Its embedding (row of E)", "h · embedding, worked", "Logit", "Probability"],
                tied_rows(c),
                note="How to read it: each row is one dot product. Queen shares both of h's strong features and wins; king shares only royalty; the fruits share nothing and get logit 0, which softmax still turns into a small probability, because e^0 = 1 is not 0.",
            ),
            figure(bar_chart([(w, v, "#6340a7" if w == "queen" else "#cdbbf1") for w, v in zip(words, c["tied_probs"])],
                             "Next-token probabilities from tied weights", w=760, h=300, y_label="probability", digits=2),
                   f"The same probabilities as a chart. “queen” wins."),
            p(
                f"Why tie? The paper did not invent the trick; it cites an earlier study, Press and Wolf (2016, the paper's reference [30]), and inherits its two reasons. It saves parameters: without tying, the base model would need two more {vocab:,} × {d} tables, {(N['ch13']['untied_base_total'] - base['total']) / 1e6:.1f} million extra numbers, {(N['ch13']['untied_base_total'] - base['total']) / base['total']:.0%} of the model again. And it tends to improve quality, because the output layer benefits from everything the embeddings learned (and vice versa: every output prediction also trains the input table).",
            ),
            p("Think of two fields holding references to the same array versus two arrays that happen to start with identical contents. In the first case an update to the row for “queen” also changes the vector used to score “queen” on output. In the second, the two roles can drift apart. Tying saves storage and requires the two jobs to agree on a representation."),
            code_pair("transformer.rs", "logits", "transformer.py", "forward_by_hand",
                      note="Left: the Rust model's output layer is literally `h @ Eᵀ`. Right: the last line of the PyTorch forward pass does the same (`y @ E.T`). The full forward pass is Chapter 13."),
        ),
        section(
            "scale", "📏 Why multiply by √d_model?", "Balancing the token signal against the position signal",
            p(
                "The paper states the scaling but does not say why. Here is the usual explanation, which you can check with numbers. Two vectors get added together at the bottom of the model, the token's embedding and its positional encoding (Chapter 12), so their sizes should be comparable. Work out each length:",
            ),
            p("Read the square root as a multiplier for the whole row. Multiplying every coordinate by the same factor changes the arrow's length but keeps the number of slots fixed. In a moment we'll add another row of that same width to mark position. Chapter 12 explains why it comes in sine and cosine pairs."),
            table(
                ["Vector", "Each of its 512 entries", "Sum of the 512 squares", "Length (square root)"],
                [
                    ["Embedding row at the start of training", "small random numbers with variance 1/512 (standard deviation about 0.044)", "about 512 × 1/512 = 1", f"about 1 (measured: {c['embed_norm_d512']:.3f})"],
                    ["Positional encoding", "512 slots ÷ 2 slots per sine/cosine pair = 256 pairs", "every pair gives sin² + cos² = 1 exactly, so 256", f"exactly √256 = {c['pe_norm_d512']:g}"],
                    ["Embedding × √512", "the same entries times 22.6", "1 × 512 = 512", f"about √512 ≈ {c['sqrt_512']:.1f} (measured: {c['embed_norm_scaled_d512']:.1f})"],
                ],
                note=f"How to read it: the length is Pythagoras over 512 entries (Chapter 02). Unscaled, the position signal would be about {c['pe_norm_d512'] / c['embed_norm_d512']:.0f} times stronger than the word itself and would drown its identity; scaled, the word is about {c['embed_norm_scaled_d512'] / c['pe_norm_d512']:.1f} times the position. The measured values come from 2,000 random rows in the Rust crate.",
            ),
            figure(bar_chart([("embedding (raw)", c["embed_norm_d512"], "#cdbbf1"), ("embedding × √512", c["embed_norm_scaled_d512"], "#6340a7"), ("positional encoding", c["pe_norm_d512"], "#006f69")],
                             "Vector lengths at d_model = 512", w=620, h=300, y_label="length (L2 norm)", digits=1),
                   "After scaling, word identity and position have similar strength when they are added together."),
            callout("🏷️ Label: interpretation", "This reasoning is the community's standard reading, not a claim from the paper. The paper only says “we multiply those weights by √dmodel”. In a trained model the embedding sizes drift anyway; the scaling sets a sensible starting balance."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to represent a token, and whether to tie",
            p("There are two decisions here. How should a token get its starting vector? And once we've paid to store those vectors, which parts of the model should reuse them? Read the alternatives with the cost of a second vocabulary table in mind."),
            menu([
                ("One-hot", "A 1 at the token's id, zeros elsewhere; no notion of similarity.", "Textbooks; mathematically inside every lookup.", False),
                ("Count-based (TF-IDF, co-occurrence + SVD)", "Vectors from word-count statistics.", "Classic search and topic models.", False),
                ("Pretrained static (word2vec, GloVe)", "Train embeddings once on a big corpus, then reuse them frozen.", "2013 to 2017 NLP models.", False),
                ("Learned end to end", "Random start, trained together with the whole model.", "This paper; every modern LLM.", True),
                ("Contextual", "A token's vector depends on its sentence (what the Transformer layers produce).", "The output of this paper's encoder; BERT made it famous.", "it produces them"),
            ], note="The paper's input embeddings are learned end to end; the vectors coming out of the encoder are contextual: “bank” gets a different vector in “river bank” and “bank account”."),
            menu([
                ("Tied input and output", "One matrix for the input embeddings and the output layer.", "This paper (all three uses), GPT-2, T5.", True),
                ("Untied", "A separate output matrix.", "Many large modern LLMs (for example LLaMA).", False),
            ], heading="To tie or not to tie"),
        ),
        section(
            "quiz", "❓ Quick check", "Embeddings",
            quiz(
                ("Could two different vocabulary entries have cosine similarity 1?", "Yes. Look at apple and mango. Any two nonzero rows that are positive multiples of each other point in the same direction. Their IDs, lengths and dot products with another vector can still differ."),
                ("What shape is the paper's embedding table, and how many numbers is that?", "37,000 × 512 for English-German: about 18.9 million parameters, nearly a third of the 65M base model."),
                ("Why is “lookup = one-hot × table” useful to know if nobody computes it that way?", "It shows the embedding is an ordinary linear layer, trained by ordinary backprop, and it explains why the same matrix, transposed, can produce output logits."),
                ("With tied weights, which token gets the highest logit?", "The row with the largest dot product against the decoder's final vector h. Direction and length both matter, so the winner can differ from the nearest row by cosine."),
                ("Why multiply embeddings by √d_model?", "So that, when the positional encoding (length about 16 at d_model = 512) is added, the token's identity is not drowned out. This is the common interpretation; the paper does not explain it."),
            ),
        ),
    ]
    return course.chapter_page(
        "05-embeddings",
        paint="meaning as geometry",
        lede="Token ids are meaningless numbers; embeddings turn them into vectors where similar things sit close together. The paper uses one embedding table three times and scales it by √512, and by the end of this chapter you will know why both are clever. 🧲",
        learn=[
            "explain an embedding lookup as a row read and as a one-hot matmul",
            "explain weight tying and the logits = h Eᵀ trick",
            "justify the √d_model scaling with numbers",
        ],
        sections=sections,
        joke="King − man + woman = queen. Developer − coffee = undefined behaviour. ☕",
    )
