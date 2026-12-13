"""Chapter 10: masks (causal, padding), teacher forcing, and the three uses of attention."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, code_rust, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, heatmap


def three_uses() -> str:
    s = Svg(1000, 330, "The three uses of attention in the Transformer")
    panels = [
        ("🔍 Encoder self-attention", "every source token ↔ every source token", "purple", ["The", "cat", "sat"], ["The", "cat", "sat"], "all"),
        ("🙈 Decoder masked self-attention", "each target token ← itself and earlier ones", "teal", ["<s>", "Die", "Katze"], ["<s>", "Die", "Katze"], "causal"),
        ("🔗 Encoder-decoder attention", "target queries → source keys and values", "coral", ["<s>", "Die", "Katze"], ["The", "cat", "sat"], "cross"),
    ]
    for k, (title, sub, col, qs, ks, kind) in enumerate(panels):
        x0 = 20 + k * 330
        s.rect(x0, 10, 310, 310, f"{col}_soft", col, 14, 1.6)
        s.text(x0 + 155, 34, title, 14, col, weight=800)
        s.text(x0 + 155, 54, sub, 11, "muted")
        for i, t in enumerate(ks):
            s.box(x0 + 30 + i * 90, 250, 70, 34, t, "white", "orange" if kind == "cross" else col, 12)
        for i, t in enumerate(qs):
            s.box(x0 + 30 + i * 90, 90, 70, 34, t, "white", col, 12)
        s.text(x0 + 155, 140, "queries", 11, "muted")
        s.text(x0 + 155, 300, "keys / values" + (" (from the encoder)" if kind == "cross" else ""), 11, "muted")
        for i in range(3):
            for j in range(3):
                if kind == "causal" and j > i:
                    continue
                s.line(x0 + 65 + j * 90, 250, x0 + 65 + i * 90, 126, col, 1.4, arrow=True)
    return s.render()


def shifted() -> str:
    s = Svg(1000, 200, "Teacher forcing: the decoder input is the target shifted right by one position")
    inp = ["<s>", "Die", "Katze", "saß"]
    out = ["Die", "Katze", "saß", "<eos>"]
    s.text(20, 40, "decoder input", 14, "teal", anchor="start", weight=800)
    s.text(20, 150, "must predict", 14, "coral", anchor="start", weight=800)
    for i in range(4):
        x = 170 + i * 200
        s.box(x, 22, 120, 38, inp[i], "teal_soft", "teal", 15)
        s.box(x, 132, 120, 38, out[i], "coral_soft", "coral", 15)
        s.arrow(x + 60, 60, x + 60, 130, "ink", 2)
        s.text(x + 66, 96, f"position {i + 1}", 11, "muted", anchor="start")
    return s.render()


def g(v: float) -> str:
    if v == float("-inf"):
        return "−∞"
    return f"{v + 0.0:.3f}" if v != 0 else "0"


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def scaled_scores(N):
    """Q Kᵀ / √d_k for the 4-token example, from the crate's X and Chapter 07's projections."""
    x, wq, wk = N["ch10"]["x"], N["ch07"]["w_q"], N["ch07"]["w_k"]
    proj = lambda w: [[sum(r[i] * w[i][j] for i in range(len(w))) for j in range(len(w[0]))] for r in x]
    q, k = proj(wq), proj(wk)
    return [[sum(a * b for a, b in zip(qi, kj)) / math.sqrt(len(qi)) for kj in k] for qi in q]


def masked_rows(N, mask_key: str, weights_key: str):
    """Each query row: allowed keys, scores with forbidden ones set to -inf, softmax; checked against the crate."""
    c = N["ch10"]
    tok, rows = c["tokens"], []
    for t, sc, m, w in zip(tok, scaled_scores(N), c[mask_key], c[weights_key]):
        masked = [z if ok else float("-inf") for z, ok in zip(sc, m)]
        ex = [math.exp(z) if z != float("-inf") else 0.0 for z in masked]
        got = [e / sum(ex) for e in ex]
        assert all(close(a, b) for a, b in zip(got, w)), (t, got, w)
        allowed = ", ".join(tk for tk, ok in zip(tok, m) if ok)
        rows.append([t, allowed, vec(masked), vec(ex), f"**{vec(w)}**"])
    return rows


def build(N) -> dict:
    c = N["ch10"]
    tok = c["tokens"]
    src, tgt_in, tgt_out = ["The", "cat", "sat"], ["<s>", "Die", "Katze", "saß"], ["Die", "Katze", "saß", "<eos>"]
    n_s, n_t = len(src), len(tgt_in)
    # The padding note says the unpadded rows equal Chapter 08's three-token weights.
    assert all(abs(a - b) < 1e-12 for r4, r3 in zip(c['weights_padding'][:3], N['ch08']['weights']) for a, b in zip(r4[:3], r3))
    real_scores = N["ch08"]["scaled_scores"][0]
    denom = sum(math.exp(s) for s in real_scores)
    extras = (0, 1, len(real_scores))
    pad_demo = []
    for extra in extras:
        share = math.exp(real_scores[1]) / (denom + extra)
        pad_demo.append([str(extra), f"{share:.2%}", f"{c['weights_padding'][0][1]:.2%}", f"{extra/(denom+extra):.2%}"])
    assert math.isclose(math.exp(real_scores[1]) / denom, c["weights_padding"][0][1])
    assert c["weights_padding"][0][-1] == 0
    sections = [
        section(
            "three", "🎭 Three jobs", "The same attention function, wired three ways (§3.2.3)",
            p("When the translator is about to write “Katze”, it can read the whole English sentence and the German prefix “Die”. During training we also have the correct German answer on disk. **Which parts may reach the prediction?** In each panel, find the word asking the question and the positions it can consult."),
            p("**Which two sizes belong on the mask?** The mask answers “may this query use that key?” Give it a row per question and a column per candidate. It covers the score grid. It doesn't need a column per feature. Changing the token width would change the work in `score`, but leave the list of forbidden pairs intact."),
            figure(three_uses(), "Left: the encoder lets every source token see every other. Middle: the decoder lets each target token see only itself and earlier tokens. Right: decoder queries look at the encoder's output. How to read it: each line is one allowed (query, key) pair; the arrow points from the key that is read to the query that reads it."),
            table(
                ["Use", "Q from", "K, V from", "Mask", "Score grid shape"],
                [
                    ["Encoder self-attention", "previous encoder layer", "previous encoder layer", "padding only", "$n_{src} \\times n_{src}$"],
                    ["Decoder masked self-attention", "previous decoder layer", "previous decoder layer", "causal (+ padding)", "$n_{tgt} \\times n_{tgt}$"],
                    ["Encoder-decoder attention", "the same layer's masked self-attention output (after its Add & Norm)", "**final** encoder output", "padding of the source", "$n_{tgt} \\times n_{src}$"],
                ],
                note="During full-sequence training the self-attention grids are square; the cross-attention grid is n_tgt × n_src, rectangular whenever the two lengths differ. The paper's §3.2.3 says the cross-attention queries “come from the previous decoder layer”; in Figure 1 (and in our code) they are the output of the same layer's first Add & Norm, which itself started from the previous layer.",
            ),
            p(f"**Counted on a real pair.** Translating “{' '.join(src)}” while the decoder reads “{' '.join(tgt_in)}”: encoder self-attention connects {n_s} × {n_s} = {n_s * n_s} pairs; decoder masked self-attention connects only the lower triangle of {n_t} × {n_t}, {' + '.join(str(i) for i in range(1, n_t + 1))} = {n_t * (n_t + 1) // 2} pairs; encoder-decoder attention connects every target position to every source word, {n_t} × {n_s} = {n_t * n_s} pairs. Inside each decoder layer the order is: look back at the German written so far (masked self-attention), then consult the English (cross-attention), then think per token (the feed-forward layer, Chapter 11). All 6 decoder layers consult the same final encoder output."),
            p(f"For the example above, the decoder still has a {n_t} × {n_t} grid with {n_t*n_t} potential pairs. Only {n_t*(n_t+1)//2} are allowed. The remaining {n_t*(n_t-1)//2} are blocked. A dense implementation may still calculate those entries before masking them. **Grid size, allowed connections and arithmetic are three different counts.**"),
            quote("§3.2.3 Applications of Attention in our Model", "In \"encoder-decoder attention\" layers, the queries come from the previous decoder layer, and the memory keys and values come from the output of the encoder. This allows every position in the decoder to attend over all positions in the input sequence."),
        ),
        section(
            "teacher", "🧑‍🏫 Training in parallel", "Teacher forcing, and why it needs a mask",
            p(
                "At generation time the decoder works one token at a time (Chapter 01). At **training** time that would be painfully slow, and we already know the whole correct translation. So training feeds the entire target sentence in at once, shifted right by one position, and asks every position to predict the next token. All positions train in parallel, in one pass. This is called **teacher forcing**: like a teacher who, after every word, tells the student the correct word before asking for the next one. 🏎️",
            ),
            figure(shifted(), "Position 1 sees “<s>” and must predict “Die”; position 2 sees “<s> Die” and must predict “Katze”, and so on. How to read it: the top row is the decoder's input (the target with <s> in front and the last token dropped); each arrow points to what that position must predict."),
            table(
                ["Position", "Decoder input up to here (allowed to see)", "Must predict", "What it could copy without the mask"],
                [[str(i + 1), " ".join(tgt_in[: i + 1]), tgt_out[i], tgt_in[i + 1] if i + 1 < n_t else "(nothing: last position)"] for i in range(n_t)],
                note=f"How to read it: one training sentence gives {n_t} predictions from a single forward pass, and the loss is their average cross-entropy (Chapter 04). The last column shows the leak. At each position except the last, the very next input slot contains the answer that position is supposed to predict.",
            ),
            p("There is an obvious cheat: if position 2 could attend to position 3 of the input, it would see “Katze” and simply copy it. The model would ace training and be useless at generation, when the future does not exist yet. The mask removes the cheat. 🙈"),
            quote("§3.1 Encoder and Decoder Stacks", "We also modify the self-attention sub-layer in the decoder stack to prevent positions from attending to subsequent positions. This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for position i can depend only on the known outputs at positions less than i."),
            p("**Two common shortcuts solve different problems.** Shifting the labels makes the current input different from the answer. The mask hides the later slot that still contains the answer. Remove the shift and the visible diagonal gives the game away. Remove the mask and the answer is one slot to the right. You need both for this parallel training setup."),
        ),
        section(
            "causal", "🚧 The causal mask", "Minus infinity above the diagonal",
            p("We've found where a decoder could copy the answer. How can we block those positions and keep the fast matrix multiplication? Setting a forbidden score to zero is a trap. Chapter 04's softmax gives it a positive contribution because exp(0) is one. We need a score that contributes nothing."),
            p(r"Mechanically, the mask is applied to the scores, **before** the softmax: every forbidden (query $i$, key $j > i$) score is set to $-\infty$. Softmax turns $e^{-\infty}$ into exactly 0 (Chapter 04), so the future gets zero weight and the remaining weights still sum to 1. One precondition: every query must keep at least one allowed key. A row of all $-\infty$ makes softmax compute 0/0 (NaN in both our Rust and PyTorch code); the causal mask always leaves the diagonal, so this cannot happen with it alone."),
            eq(r"\text{scores}_{ij} = \begin{cases} \dfrac{q_i \cdot k_j}{\sqrt{d_k}} & j \le i \\ -\infty & j > i \end{cases}"),
            p("Our running example extended with a fourth token, “down”. Every row, worked: the scaled scores of Chapter 08 with the forbidden ones replaced by −∞, then softmax:"),
            table(
                ["Query", "Keys it may see", "Scaled scores after masking", "e^score", "Weights"],
                masked_rows(N, "causal", "weights_causal"),
                note="How to read a row: e^(−∞) = 0, so a masked key simply drops out of the total and the allowed keys share all the weight. “the” may only see itself, so its weight on itself is exactly 1; without the mask it put most of its weight on “cat” and “down”. Every row was re-derived here and checked against the crate.",
            ),
            figures(
                (heatmap(c["causal"], tok, tok, "Causal mask (1 = allowed)", cell=56, digits=0, hi="green"), "The mask: lower triangle allowed."),
                (heatmap(c["scores_causal"], tok, tok, "Scaled scores after masking", cell=56, digits=2, hi="purple"), "Masked scores: −∞ in the upper triangle."),
                (heatmap(c["weights_causal"], tok, tok, "Weights after softmax", cell=56, digits=3, hi="teal"), "Weights: zeros above the diagonal; each row still sums to 1."),
            ),
            p("In code the mask is usually a matrix of 0s (allowed) and −∞s (forbidden), or a very large negative number, simply **added** to the scores before the softmax. Adding 0 changes nothing; adding −∞ wipes the score out. It is built once per sequence length and reused by every head and every layer."),
            quote("§3.2.3", "We implement this inside of scaled dot-product attention by masking out (setting to −∞) all values in the input of the softmax which correspond to illegal connections."),
            code_pair("mask.rs", "causal", "attention.py", "masks"),
            code_rust("mask.rs", "apply_mask"),
            callout("🧪 Tested, not trusted", "The Rust test suite changes the last target token and checks that the logits at all earlier positions stay the same (to within 10⁻¹²), while those at the last position change (by more than 10⁻⁶). If the mask were wrong, the future would leak backwards and that test would fail."),
        ),
        section(
            "padding", "📦 The padding mask", "Batches are rectangles; sentences are not",
            p("Suppose we process a short sentence beside a longer one. An empty slot can still take a share of the softmax total. This time we want to hide **empty positions**, wherever they occur."),
            p(
                "Training batches stack many sentences into one tensor, which must be rectangular. Shorter sentences are filled with `<pad>` tokens (the paper's appendix shows attention plots, its Figures 3 to 5, where `<pad>` sits at the end of the sentences; Chapter 18 reads them). For example, a batch of two sentences of lengths 3 and 4 becomes a 2 × 4 grid:",
            ),
            table(
                ["Sentence", "Position 1", "Position 2", "Position 3", "Position 4", "Key mask"],
                [
                    ["A (3 tokens)", "the", "cat", "sat", "`<pad>`", "1 1 1 0"],
                    ["B (4 tokens)", "a", "dog", "ran", "away", "1 1 1 1"],
                ],
                note="How to read it: each sentence gets its own key mask; 0 marks a position that is padding. Sentence B needs no masking at all. (Illustrative sentences.)",
            ),
            p("Padding must not influence real tokens, so a **padding mask** hides the pad positions as keys. Below, the fourth token of our example is treated as padding, sentence A's situation. Every row, worked:"),
            table(
                ["Query", "Keys it may see", "Scaled scores after masking", "e^score", "Weights"],
                masked_rows(N, "padding", "weights_padding"),
                note="How to read it: the padded key gets −∞ in every row, so no real token takes anything from it. The first three rows are exactly Chapter 08's three-token result, as they should be: padding a sentence must not change it. The fourth row belongs to the padded position itself; its output is computed but thrown away, because the loss ignores padded positions.",
            ),
            figures(
                (heatmap(c["padding"], tok, tok, "Padding mask", cell=56, digits=0, hi="green"), "Key 4 is padding: hidden from every query."),
                (heatmap(c["weights_padding"], tok, tok, "Weights with padding mask", cell=56, digits=3, hi="teal"), "No weight ever lands on the padded column."),
                (heatmap(c["weights_both"], tok, tok, "Causal and padding together", cell=56, digits=3, hi="coral"), "Decoder self-attention in a batch uses both: a key is allowed only if both masks allow it."),
            ),
            p("**Would a zero vector be safe as padding?** Try a separate experiment. Keep the real scores from Chapter 08. Add a fake key and value consisting entirely of zeros. Its dot product is zero, but exp(0) contributes one to the denominator. The zero value adds nothing to the numerator. Can the extra slot still change the answer?"),
            table(
                ["Pads", "Cat share, no mask", "Cat share, masked", "Wasted if unmasked"],
                pad_demo,
                note=f"Follow the query from “the”. With one extra zero key, the unmasked denominator grows from {denom:.3f} to {denom+1:.3f}. The numerator for “cat” stays at {math.exp(real_scores[1]):.3f}. That explains the drop in its share. With the mask, every row gives the original share back.",
            ) | {"minWidth": 320},
            p("Run the same short sentence alone and beside a longer one with dropout off. The real token outputs should match up to rounding. If the translation changes just because its neighbour in the batch got longer, inspect the padding mask before blaming the model. 🕵️"),
            p("The paper does not spell the padding mask out, but the authors' published code (a Google library called tensor2tensor) uses one, and so does every library: PyTorch calls it `key_padding_mask`. Rows belonging to padded queries produce outputs that are simply ignored by the loss. To waste as little work as possible on padding, the paper batches sentences of similar length together (§5.1, Chapter 15)."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Mask patterns and the models that use them",
            p("To design a mask for a new task, finish this sentence first. “While predicting this token, it would count as cheating to see …” Then check which pattern below hides exactly that information."),
            menu([
                ("Bidirectional (no mask)", "Every token sees every token.", "This paper's encoder; BERT.", True),
                ("Causal", "Each token sees only itself and the past.", "This paper's decoder; GPT; almost every chat LLM.", True),
                ("Padding", "Hide `<pad>` keys.", "Any batch that contains padding (shown standalone in this chapter; our toy full model takes one sentence at a time and needs none).", True),
                ("Prefix-LM", "Bidirectional over a prompt prefix, causal after it.", "UniLM, T5 variants, PaLM-style experiments.", "came later"),
                ("Sliding window", "Each token sees only a window of nearby tokens.", "Mistral 7B (causal window); Longformer (two-sided window plus a few global tokens).", "close to §4's “restricted” attention"),
                ("Block-sparse / dilated", "Fixed sparse patterns to cut the n² cost.", "Sparse Transformer (2019), BigBird.", "came later"),
            ], note="In the paper: no causal mask in the encoder (only padding, when present), causal plus padding in the decoder, source padding in cross-attention."),
        ),
        section(
            "quiz", "❓ Quick check", "Masks",
            quiz(
                ("Could a padding value of zero still change a real token's output?", "Yes. Even a key with all zero entries gets a nonzero share from an ordinary softmax. That leaves less for the real tokens. A padding mask takes the slot out of the denominator."),
                ("Why is the mask applied before the softmax rather than to the weights after it?", "Setting scores to −∞ before softmax gives exactly zero weight and the remaining weights automatically renormalise to sum to 1. Zeroing after softmax would leave rows that no longer sum to 1."),
                ("What would happen if you trained the decoder without the causal mask?", "Each position could see the next target token in its input and copy it. Training loss would look great, but at generation time (no future available) the model would fail."),
                ("What is the shape of the score grid in encoder-decoder attention for a 7-token source and a 5-token target prefix?", "5 × 7: one row per target query, one column per source key."),
                ("Does the encoder use a causal mask?", "No. The whole source sentence is known in advance, so every source token may look at every other one (only padding is masked)."),
            ),
        ),
    ]
    return course.chapter_page(
        "10-masks-three-uses",
        paint="no peeking at the future",
        lede="The same attention function does three different jobs in the Transformer. One of them needs a blindfold: during training the decoder sees the whole answer, and a mask of minus infinities stops it from cheating. 🙈",
        learn=[
            "name the three uses of attention and where their Q, K, V come from",
            "explain teacher forcing and why it requires a causal mask",
            "apply causal and padding masks to a score grid by hand",
        ],
        sections=sections,
        joke="The causal mask: because spoilers ruin both movies and language models. 🍿",
    )
