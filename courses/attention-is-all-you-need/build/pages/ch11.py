"""Chapter 11: position-wise FFN, residual connections, LayerNorm, Add & Norm, dropout."""

import math

from lib import course, paper
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap


def ffn_fig() -> str:
    s = Svg(1000, 260, "The position-wise feed-forward network: each token separately, 512 to 2048 to 512")
    for t, name in enumerate(["the", "cat", "sat"]):
        y = 30 + t * 70
        s.box(30, y, 120, 44, f"{name}: 512", "orange_soft", "orange", 13)
        s.arrow(150, y + 22, 210, y + 22, "ink", 1.8)
        s.box(210, y, 150, 44, "× W₁ + b₁", "purple_soft", "purple", 13)
        s.arrow(360, y + 22, 400, y + 22, "ink", 1.8)
        s.box(400, y - 6, 210, 56, "2048 numbers", "teal_soft", "teal", 13, sub="ReLU: negatives → 0")
        s.arrow(610, y + 22, 650, y + 22, "ink", 1.8)
        s.box(650, y, 150, 44, "× W₂ + b₂", "purple_soft", "purple", 13)
        s.arrow(800, y + 22, 840, y + 22, "ink", 1.8)
        s.box(840, y, 130, 44, "512", "orange_soft", "orange", 13)
    s.text(500, 244, "same W₁, W₂ for every position (within a layer); no token talks to another here", 13, "muted", italic=True)
    return s.render()


def residual_fig() -> str:
    s = Svg(1000, 260, "A residual connection adds the sub-layer's output to its input, then LayerNorm normalises the sum")
    s.box(40, 100, 120, 50, "x", "orange_soft", "orange", 18)
    s.arrow(160, 125, 300, 125, "ink", 2.2)
    s.box(300, 95, 220, 60, "Sublayer(x)", "purple_soft", "purple", 15, sub="attention or FFN")
    s.arrow(520, 125, 640, 125, "ink", 2.2)
    s.circle(665, 125, 24, "yellow_soft", "yellow", 2.2)
    s.text(665, 125, "+", 24, "ink", weight=800)
    s.path("M100,100 C100,30 665,30 665,100", "teal", sw=3, arrow=True)
    s.text(380, 40, "the residual “skip” path: x passes through untouched", 13, "teal", weight=800)
    s.arrow(689, 125, 760, 125, "ink", 2.2)
    s.box(760, 95, 200, 60, "LayerNorm", "coral_soft", "coral", 16, sub="per token")
    s.text(500, 215, "output = LayerNorm(x + Sublayer(x))", 17, "ink", mono=True, weight=800)
    s.text(500, 244, "if Sublayer outputs nothing useful, the addition still passes x through (LayerNorm then rescales it)", 12, "muted", italic=True)
    return s.render()


EPS = 1e-5  # LayerNorm epsilon (PyTorch's default; the paper does not state one)


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def gp(v: float) -> str:
    return f"({g(v)})" if v < 0 else g(v)


def vec(v, f=g) -> str:
    return "(" + ", ".join(f(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def ffn_rows(c):
    """The FFN miniature step by step, checked against the crate's output."""
    w1, b1, w2, b2 = c["ffn_w1"][0], c["ffn_b1"], [r[0] for r in c["ffn_w2"]], c["ffn_b2"][0]
    rows = []
    for (x,), (want,) in zip(c["ffn_in"], c["ffn_out"]):
        hidden = [x * w + b for w, b in zip(w1, b1)]
        relu = [max(0.0, h) for h in hidden]
        out = sum(r * w for r, w in zip(relu, w2)) + b2
        assert close(out, want)
        rows.append([g(x), " , ".join(f"{g(x)}×{gp(w)} + {gp(b)} = {g(h)}" for w, b, h in zip(w1, b1, hidden)),
                     vec(relu), f"{' + '.join(f'{g(r)}×{g(w)}' for r, w in zip(relu, w2))} + {g(b2)}", f"**{g(out)}**"])
    return rows


def ln_parts(row):
    mu = sum(row) / len(row)
    dev = [x - mu for x in row]
    var = sum(d * d for d in dev) / len(row)
    sd = math.sqrt(var + EPS)
    return mu, dev, var, sd, [d / sd for d in dev]


def ln_rows(rows, outs, labels):
    table = []
    for lab, row, want in zip(labels, rows, outs):
        mu, dev, var, sd, out = ln_parts(row)
        assert all(close(a, b, 1e-12) for a, b in zip(out, want))
        table.append([lab, vec(row), g(mu), vec(dev), g(var), f"{sd:.4f}", f"**{vec(out, lambda v: f'{v:.3f}')}**"])
    return table


def addnorm_rows(c, tok):
    rows = []
    for t, x, sub, sm, out in zip(tok, c["addnorm_x"], c["addnorm_sub"], c["addnorm_sum"], c["addnorm_out"]):
        added = [a + b for a, b in zip(x, sub)]
        assert all(close(a, b) for a, b in zip(added, sm))
        mu, _, var, _, normed = ln_parts(added)
        assert all(close(a, b) for a, b in zip(normed, out))
        rows.append([t, vec(x), vec(sub), vec(added), f"mean {g(mu)}, variance {g(var)}", f"**{vec(out, lambda v: f'{v:.2f}')}**"])
    return rows


def build(N) -> dict:
    c = N["ch11"]
    tok = ["the", "cat", "sat"]
    rows_d = paper.table3_rows("(D)")
    rows_c = paper.table3_rows("(C)")
    base_row = paper.TABLE3[0]
    pb = N["ch13"]["base"]
    dff = {r[1]["d_ff"]: r[3] for r in rows_c if "d_ff" in r[1]}
    no_drop = next(r for r in rows_d if r[1].get("P_drop") == 0.0)
    d01, d05 = c["dropout_p01"][0], c["dropout_p05"][0]
    places = 6 * 2 + 6 * 3 + 2
    slope, depth = 0.01, 12
    first, second = c["ln_rows"][:2]
    assert all(f"{a:.3f}" == f"{b:.3f}" for a, b in zip(*c["ln_out"][:2]))
    d, inner = paper.TABLE3_BASE["d_model"], paper.TABLE3_BASE["d_ff"]
    up_weights, down_weights = d * inner, inner * d
    assert up_weights + inner + down_weights + d == pb["feed_forward"]
    assert 2 * d == pb["layer_norm"]
    sections = [
        section(
            "ffn", "🧱 The feed-forward network", "Equation 2: a little two-layer network for each token",
            p("Attention has delivered a mix of clues to each position. Now what? Imagine a feature that should fire only when a word looks like a pronoun **and** its context suggests an animal. We need a way to combine features within a token now that attention has moved information between tokens. Chapter 03's little network can do that."),
            p("Every token goes through the same small neural network within a layer. The paper calls it the **position-wise feed-forward network**, FFN for short. Equation 2 describes what happens to one row."),
            p("Follow one token. [Chapter 02](02-vectors-matrices.html#weights) used one recipe per new feature. Here we do that **twice**. The first bank of recipes creates temporary features. ReLU keeps positive values and sets negative ones to zero, so the number of slots stays the same. A second bank uses those slots to write a row we can add to the original input. In the equation, each W holds the recipes and each b supplies one offset per output."),
            eq(r"\text{FFN}(x) = \max(0,\; x W_1 + b_1)\, W_2 + b_2", "(2)"),
            p(
                r"After attention has let tokens exchange information, every token goes through the same small neural network **on its own**. $W_1$ widens each token's 512 numbers to 2,048 (another of the authors' dials, which they call $d_{ff}$; four times the token width is a common rule of thumb, and their Table 3 also tries 1,024 and 4,096), ReLU zeroes the negatives (Chapter 03), $W_2$ shrinks it back to 512. Attention is the meeting where everyone shares notes; the FFN is each attendee going back to their desk to think about what they heard. 🗒️",
                "Why widen, then shrink? Think of the 2,048 middle numbers as 2,048 little **detectors**, each a weighted recipe over the token's 512 features (a column of $W_1$, Chapter 02). ReLU lets a detector speak only when its recipe comes out positive and silences it otherwise. $W_2$ then writes back a mix of whatever the detectors that fired have to say. More detectors means more patterns the layer can recognise.",
            ),
            p(f"**Derive the two shapes.** The authors picked {inner:,} temporary features. The shortcut requires {d} final features. For each row below, read the first number as how many inputs one recipe examines and the second as how many recipes we need."),
            table(
                ["Job", "Weight matrix", "Weights", "Biases"],
                [
                    ["Detect", f"{d} × {inner:,}", f"{up_weights:,}", f"{inner:,}"],
                    ["Write back", f"{inner:,} × {d}", f"{down_weights:,}", f"{d}"],
                ],
                note=f"The two weight counts match because the dimensions trade places. The two matrices are learned separately. Add the biases once per output feature to get {pb['feed_forward']:,} parameters. Applying them to a longer sentence adds work, not more parameters.",
            ) | {"minWidth": 320},
            figure(ffn_fig(), "Position-wise means per token: the three rows never mix inside the FFN. How to read it: each row is one token taking the same path left to right. Mixing across positions happens only in attention."),
            quote("§3.3 Position-wise Feed-Forward Networks", "While the linear transformations are the same across different positions, they use different parameters from layer to layer. Another way of describing this is as two convolutions with kernel size 1."),
            p("(“Convolutions with kernel size 1” is the same thing in convolution language: a convolution that looks at a window of just one position, sliding along the sentence, is exactly a per-token linear layer.)"),
            p(f"**A hand-checkable miniature**: $d_{{\\text{{model}}}} = 1$ and $d_{{ff}} = 2$, so two detectors. The weights, exported by the crate: $W_1$ = {vec(c['ffn_w1'][0])}, $b_1$ = {vec(c['ffn_b1'])}, $W_2$ = {vec([r[0] for r in c['ffn_w2']])} (one weight per detector), $b_2$ = {g(c['ffn_b2'][0])}. Two inputs, every step:"),
            table(
                ["Input x", "Detectors: x·W₁ + b₁", "ReLU", "Write back: ·W₂ + b₂", "Output"],
                ffn_rows(c),
                note="How to read it: for the input 3 only the first detector fires; for −2 only the second does. The same tiny network gives each input a different path through it, which is what a straight line (no ReLU) could never do. Computed by the crate and checked against PyTorch.",
            ),
            code_pair("layers.rs", "ffn_forward", "layers.py", "ffn"),
            callout("🏋️ Where the parameters live", f"Per encoder layer, the FFN has $2 \\times 512 \\times 2048$ weights plus biases, {pb['feed_forward']:,} numbers in our count: {pb['feed_forward'] / pb['attention_block']:.1f} times the attention block's {pb['attention_block']:,} (in a decoder layer the two attention blocks together roughly match the FFN). So FFNs hold a big share of the model's capacity; interpretability research often finds stored associations there, though a parameter count alone cannot prove where knowledge lives. Table 3 (C) agrees that width matters: $d_{{ff}} = 1024$ drops the BLEU to {dff[1024]}, $d_{{ff}} = 4096$ raises it to {dff[4096]} (base: {base_row[3]})."),
            p("**Check who can affect whom.** Hold the rows entering the feed-forward network fixed except for “cat”. Recompute just that block. The “sat” row stays unchanged because the same function is applied independently at each position. Change “cat” before a self-attention block instead and the “sat” row can change too. That is the practical difference between transforming a row and sharing information across rows."),
        ),
        section(
            "residual", "↪️ Residual connections", "Let information skip around each sub-layer",
            p("Suppose a row already carries a useful clue about “cat” and the next block has nothing to add to it. Should the block have to learn to copy that clue through every calculation? Give the original row a route around the block, and the block can focus on what needs to change. Follow the two paths to the plus sign."),
            figure(residual_fig(), "Each sub-layer's output is added to its own input: the residual connection of He et al. (2016, reference [11]). How to read it: the teal arc is the skip path; the sub-layer only contributes what it adds at the + sign."),
            p(
                "Deep networks used to get **worse** as you added layers: signals and gradients had to squeeze through every transformation, fading on the way (Chapter 06's problem, vertically this time). Residual connections, invented for image networks in 2015 and 2016, fix it with an addition: the input skips around the sub-layer, which only has to learn a **change** to its input. Gradients flow back through the addition without having to pass through the sub-layer. (In the paper's Post-LN layout they still pass through each LayerNorm; the Pre-LN layout of later models, Chapter 19, gives a completely uninterrupted path.) A Transformer layer stack is a highway with on-ramps, not a series of tunnels. 🛣️",
                r"**Why the gradient survives, in one line of calculus.** The slope of $x + f(x)$ with respect to $x$ is $1 + f'(x)$. Even if the sub-layer's own slope $f'(x)$ is tiny, the 1 from the skip path carries the signal through. " +
                f"Illustration: if every sub-layer had a slope of {slope}, a stack of {depth} sub-layers without skips would pass {slope}^{depth} = {slope ** depth:.0e} of the gradient back to the bottom; with skips each step multiplies by {1 + slope}, giving {(1 + slope) ** depth:.2f}. (Illustrative numbers; real slopes are matrices.)",
                "**Doing nothing is easy.** A sub-layer that has nothing useful to add can learn to output roughly zero, and then the addition passes the input through unchanged. The subsequent LayerNorm can still change it. Without the skip, “pass the input through” would have to be learned as an exact identity mapping, which is surprisingly hard for a stack of weight matrices and ReLUs.",
                r"Practical consequence: everything must have the same width so it can be added. That is why every sub-layer and the embeddings output $d_{\text{model}} = 512$ numbers per token (§3.1).",
            ),
        ),
        section(
            "layernorm", "📏 Layer normalisation", "Rescale each token's vector to a standard size",
            p(
                f"The skip connection just added two vectors. The result still fits in the same array, but its numbers can get much bigger. Imagine the next layer receives {vec(first)} for one token and {vec(second)} for another. The features rise in exactly the same pattern. **Should the second row have a much bigger effect just because its numbers are larger?**",
                "Remember how stretching the “cat” arrow changed its dot product in Chapter 02? Repeated additions can change the scale of the next layer's inputs, too. **LayerNorm** gives that layer a predictable starting point. Within each row, it asks how far each feature sits above or below the average, measured in units of that row's own spread. Then the model can learn how much to amplify or shift each feature.",
            ),
            p(f"Another square matrix here? No. LayerNorm calculates the mean and spread from the current row. Once it has rescaled that row, feature j gets its own learned multiplier and offset. That pair acts on just feature j. With {d} features we store {d} multipliers and {d} offsets, a total of {2*d:,}. The mean and spread get recomputed for every token."),
            eq(r"\text{LayerNorm}(x) = \gamma \odot \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta, \qquad \mu = \frac{1}{d}\sum_i x_i,\quad \sigma^2 = \frac{1}{d}\sum_i (x_i - \mu)^2", None,
               r"For **each token separately**: subtract the mean of its $d$ features, divide by their standard deviation, then apply a learned per-feature scale $\gamma$ and shift $\beta$. $\odot$ is element-wise multiplication; $\epsilon$ is a tiny constant against division by zero (the paper does not state it; we use PyTorch's $10^{-5}$)."),
            p("Three token vectors through it, every step (at the start of training $\\gamma$ is all 1s and $\\beta$ all 0s, so they change nothing yet):"),
            table(
                ["Row", "Input x", "Mean μ", "Deviations x − μ", "Variance σ²", "√(σ² + ε)", "Output (x − μ) ÷ √(σ² + ε)"],
                ln_rows(c["ln_rows"], c["ln_out"], ["row 1", "row 2", "row 3"]),
                note="How to read a row: centre the numbers on 0, measure their spread, divide by it. The variance is the average of the squared deviations. Every row was re-derived here and checked against the crate and `torch.nn.LayerNorm`.",
            ),
            figures(
                (heatmap(c["ln_rows"], ["row 1", "row 2", "row 3"], ["f1", "f2", "f3", "f4"], "Input rows", cell=58, digits=0, hi="orange"), "Three token vectors of very different sizes."),
                (heatmap(c["ln_out"], ["row 1", "row 2", "row 3"], ["f1", "f2", "f3", "f4"], "After LayerNorm", cell=58, digits=3, hi="teal", scale="div"), "Each row now has mean 0 and variance just under 1 (the tiny ε). With learned γ and β, the final output can have any mean and scale the model wants."),
            ),
            p("Look back at our two rows. Their outputs **match at the precision shown in the table**. Scaling up the input also scaled up its spread, so the division cancelled almost all of the change. The tiny ε in the denominator explains the small remaining difference. In the last row, the standout feature now tells us how many standard deviations it sits above that token's average."),
            code_pair("layers.rs", "layer_norm", "layers.py", "layer_norm"),
            quote("§3.1", "We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1]. That is, the output of each sub-layer is LayerNorm(x + Sublayer(x)), where Sublayer(x) is the function implemented by the sub-layer itself."),
            p("**At the paper's scale** the mean and variance are taken over each token's 512 features, and γ and β are 512 learned numbers each, so every LayerNorm adds 1,024 parameters: tiny next to the 1 to 2 million of the sub-layers it wraps."),
        ),
        section(
            "addnorm", "➕📏 Add & Norm", "What goes into the paper's Add & Norm box?",
            p("We have two operations and the order matters. If the input takes a shortcut, does it also bypass normalisation? Trace a row through the paper's version and watch which numbers go into the mean."),
            p("Put the two together and you get the box labelled “Add & Norm” in the paper's Figure 1, its one big diagram of the whole model (Chapter 13 assembles it). On the running example with a made-up sub-layer output, every step:"),
            table(
                ["Token", "x", "Sublayer(x)", "Add: x + Sublayer(x)", "Norm: statistics of the sum", "LayerNorm(x + Sublayer(x))"],
                addnorm_rows(c, tok),
                note="How to read it: “cat”'s sub-layer output is all zeros, the “nothing to add” case from the residual section, so its result is just LayerNorm of its own input. Every row was re-derived here and checked against the crate and PyTorch.",
            ),
            p(f"**Does the shortcut really copy the row?** For “cat”, the sub-layer contributes zero. At the plus sign, its first feature is still {c['addnorm_sum'][1][0]:g}. At the exit of the whole box it's {c['addnorm_out'][1][0]:.3f}. The addition preserved the input, then normalisation changed it. If your test expects the original row at the end of this box, it's testing the wrong boundary."),
            figures(
                (heatmap(c["addnorm_x"], tok, ["f1", "f2", "f3", "f4"], "x", cell=52, digits=1, hi="orange"), "x"),
                (heatmap(c["addnorm_sub"], tok, ["f1", "f2", "f3", "f4"], "Sublayer(x)", cell=52, digits=1, hi="purple", scale="div"), "Sublayer(x)"),
                (heatmap(c["addnorm_out"], tok, ["f1", "f2", "f3", "f4"], "LayerNorm(x + Sublayer(x))", cell=52, digits=2, hi="teal", scale="div"), "Add & Norm output"),
            ),
            code_pair("transformer.rs", "encoder_layer", "layers.py", "add_and_norm",
                      note="A complete encoder layer is two Add & Norm wrappers: one around self-attention, one around the FFN. The decoder layer (Chapter 13) has three."),
            callout("🔮 Post-LN versus Pre-LN", "The paper normalises **after** adding (Post-LN). Later work (Xiong et al. 2020) found that normalising **before** the sub-layer, `x + Sublayer(LayerNorm(x))`, trains deep stacks more stably and needs less warmup. GPT-2 onwards and most modern LLMs use Pre-LN, usually with RMSNorm (Chapter 19)."),
        ),
        section(
            "dropout", "🎲 Dropout", "Randomly switching off parts of the network while training",
            p("Suppose the network relies on one convenient clue in the training sentences. What happens when a new sentence lacks it? We can occasionally hide parts of the signal during training so the network gets practice making a prediction without them. 🎲"),
            p(
                "**Dropout** (an idea from Srivastava et al. 2014, which the paper cites as reference [33]) zeroes each number with a small probability during training. The paper calls that probability $P_{drop}$ and uses 0.1 for the base model: each number has a 1-in-10 chance of being switched off. It does this only during training, and scales the survivors by $1/(1 - P_{drop})$ so the average stays the same. The network cannot rely on any single feature, so it learns redundant, more general patterns. At inference time dropout is switched off. Think of a team where any member may be off sick on any given day: everyone has to understand enough of the others' work to cover.",
                f"**Worked.** With $P_{{drop}} = 0.1$ on ten 1s, the crate's seeded run zeroes {d01.count(0.0)} of them and scales the other {len(d01) - d01.count(0.0)} to 1/0.9 ≈ {1 / 0.9:.3f}: {', '.join(f'{v:.3g}' for v in d01)}. Their total is {sum(d01):.4g}, the same as before. "
                f"With $P_{{drop}} = 0.5$ the survivors are doubled: {', '.join(f'{v:.3g}' for v in d05)}, total {sum(d05):.4g}. On a tiny sample the total wobbles; over 100,000 entries at 0.1 the mean is {c['dropout_mean_100k']:.4f}.",
                r"**Why boost the survivors?** The multiplier is $1/(1 - P_{drop})$. Each number survives with probability $1 - P_{drop}$ and is then multiplied by $1/(1 - P_{drop})$, so its expected value is $(1 - P_{drop}) \times \frac{1}{1 - P_{drop}} = 1$ times its original value. The next layer sees the same average signal during training as it will at inference time, when nothing is dropped.",
            ),
            code_pair("layers.rs", "dropout", "layers.py", "dropout"),
            quote("§5.4 Regularization", "Residual Dropout: We apply dropout [33] to the output of each sub-layer, before it is added to the sub-layer input and normalized. In addition, we apply dropout to the sums of the embeddings and the positional encodings in both the encoder and decoder stacks. For the base model, we use a rate of Pdrop = 0.1."),
            p(f"Counting those places in the base model: 6 encoder layers × 2 sub-layers + 6 decoder layers × 3 sub-layers + 2 embedding sums = {places} dropout layers, all at 0.1. Did it matter? The authors checked: the rows labelled (D) in their Table 3 (experiments that change one setting at a time, Chapter 17) train the same model with other dropout rates:"),
            table(
                ["Table 3 row", "P_drop", "PPL (dev)", "BLEU (dev)"],
                [["base", "0.1", f"{base_row[2]:.2f}", f"{base_row[3]:.1f}"]] + [[r[0], str(r[1]["P_drop"]), f"{r[2]:.2f}", f"{r[3]:.1f}"] for r in rows_d if "P_drop" in r[1]],
                note=f"Without dropout the base model loses {base_row[3] - no_drop[3]:.1f} BLEU, consistent with overfitting. A rate of 0.2 is also slightly worse than 0.1. The big model used 0.3, and 0.1 for English-French (§6.1).",
            ),
            p("**One prediction or an average over many?** The rescaling compensates for the expected number of missing entries. It doesn't promise that a particular training pass preserves the total. During ordinary evaluation the random removal and its compensating scale both disappear. Leaving either one on changes the experiment."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Normalisation, its placement, and feed-forward variants",
            p("When comparing two Transformer diagrams, separate three decisions. How is a row rescaled? Does that happen before or after the shortcut rejoins? What operation transforms the features inside the row?"),
            menu([
                ("BatchNorm", "Normalise each feature across the batch.", "Image CNNs (2015).", "awkward for variable-length text"),
                ("LayerNorm", "Normalise each token across its features.", "This paper; BERT; GPT-2.", True),
                ("RMSNorm", "LayerNorm without the mean subtraction or β.", "LLaMA, most 2023+ LLMs.", "came later"),
                ("GroupNorm", "Normalise groups of features.", "Vision models.", False),
            ], heading="Normalisation layers"),
            menu([
                ("Post-LN", "LayerNorm(x + Sublayer(x)).", "This paper; original BERT.", True),
                ("Pre-LN", "x + Sublayer(LayerNorm(x)).", "GPT-2 onward, most LLMs.", "came later"),
                ("Sandwich / DeepNorm", "Extra norms or scaled residuals for very deep stacks.", "Research models (2021-2022).", "came later"),
            ], heading="Where the norm goes"),
            menu([
                ("ReLU FFN", "Two linear layers, ReLU between.", "This paper (eq. 2).", True),
                ("GELU FFN", "Same, with GELU.", "BERT, GPT-2, GPT-3.", "came later"),
                ("Gated (GLU / SwiGLU)", "Three matrices, one gating another.", "PaLM, LLaMA (Chapter 19).", "came later"),
                ("Mixture of experts", "Many FFNs; a router picks a few per token.", "Switch Transformer, Mixtral (Chapter 20).", "MoE predates the paper (Table 2's rival [32]); MoE inside Transformer FFNs came later"),
            ], heading="Feed-forward variants"),
        ),
        section(
            "quiz", "❓ Quick check", "The plumbing",
            quiz(
                ("The hidden width triples and the input and final widths stay fixed. Which bias grows?", "The first bias triples because each new hidden feature gets one offset. The second bias still has one offset per final feature. Both weight matrices triple in size."),
                ("What does “position-wise” mean for the FFN?", "The same two-layer network is applied to every token's vector independently; tokens do not interact inside it."),
                ("Why must every sub-layer output exactly d_model numbers per token?", "Because of the residual connections: x + Sublayer(x) only makes sense if both have the same shape."),
                ("LayerNorm turns (1, 2, 3, 4) and (10, 20, 30, 40) into what?", "Essentially the same vector, about (−1.34, −0.45, 0.45, 1.34) before γ and β (identical up to the tiny ε): LayerNorm removes the mean and the scale."),
                ("Where does §5.4 say the paper applies dropout?", "To each sub-layer's output before the residual addition and normalisation, and to the sum of embeddings and positional encodings, at rate 0.1 for the base model. (§6.3 also mentions attention dropout, for the parsing experiments.)"),
            ),
        ),
    ]
    return course.chapter_page(
        "11-ffn-residual-norm",
        paint="the plumbing around attention",
        lede="After attention moves clues between words, each position needs to use them and keep useful information for the next layer. We'll follow a token through the feed-forward network, the shortcut and normalisation, then see what changes during training. 🧱",
        learn=[
            "explain equation 2 and why the FFN holds most of each layer's parameters",
            "explain residual connections and LayerNorm, and compute LayerNorm by hand",
            "say where the paper applies dropout and what Table 3 (D) shows",
        ],
        sections=sections,
        joke="Add & Norm: the most relaxing box in Figure 1. It just adds things and calms them down. 🧘",
    )
