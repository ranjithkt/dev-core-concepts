"""Chapter 11: position-wise FFN, residual connections, LayerNorm, Add & Norm, dropout."""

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


def build(N) -> dict:
    c = N["ch11"]
    tok = ["the", "cat", "sat"]
    rows_d = paper.table3_rows("(D)")
    rows_c = paper.table3_rows("(C)")
    sections = [
        section(
            "ffn", "🧱 The feed-forward network", "Equation 2: a little two-layer network for each token",
            eq(r"\text{FFN}(x) = \max(0,\; x W_1 + b_1)\, W_2 + b_2", "(2)"),
            p(
                r"After attention has let tokens exchange information, every token goes through the same small neural network **on its own**. $W_1$ widens each 512-vector to $d_{ff} = 2048$ numbers, ReLU zeroes the negatives (Chapter 03), $W_2$ shrinks it back to 512. Attention is the meeting where everyone shares notes; the FFN is each attendee going back to their desk to think about what they heard. 🗒️",
            ),
            figure(ffn_fig(), "Position-wise means per token: the three rows never mix inside the FFN. Mixing across positions happens only in attention."),
            quote("§3.3 Position-wise Feed-Forward Networks", "While the linear transformations are the same across different positions, they use different parameters from layer to layer. Another way of describing this is as two convolutions with kernel size 1."),
            p(f"A hand-checkable miniature ($d_{{\\text{{model}}}} = 1$, $d_{{ff}} = 2$): with $W_1 = [2, -1]$, $b_1 = [-1, 0]$, $W_2 = [1, 1]^T$, $b_2 = 0.5$, the input 3 gives $\\text{{relu}}(5) + \\text{{relu}}(-3) + 0.5 = 5.5$ and the input −2 gives $\\text{{relu}}(-5) + \\text{{relu}}(2) + 0.5 = 2.5$. The crate agrees: {c['ffn_out'][0][0]:g} and {c['ffn_out'][1][0]:g}."),
            code_pair("layers.rs", "ffn_forward", "layers.py", "ffn"),
            callout("🏋️ Where the parameters live", r"Per encoder layer, the FFN has $2 \times 512 \times 2048 \approx 2.1$ million weights, twice the attention block's 1.05 million (in a decoder layer the two attention blocks together roughly match the FFN). So FFNs hold a big share of the model's capacity; interpretability research often finds stored associations there, though a parameter count alone cannot prove where knowledge lives. Table 3 (C) agrees that width matters: $d_{ff} = 1024$ drops the BLEU to 25.4, $d_{ff} = 4096$ raises it to 26.2."),
        ),
        section(
            "residual", "↪️ Residual connections", "Let information skip around each sub-layer",
            figure(residual_fig(), "Each sub-layer's output is added to its own input: the residual connection of He et al. (2016, reference [11])."),
            p(
                "Deep networks used to get **worse** as you added layers: signals and gradients had to squeeze through every transformation, fading on the way (Chapter 06's problem, vertically this time). Residual connections, invented for image networks in 2015 and 2016, fix it with an addition: the input skips around the sub-layer, which only has to learn a **change** to its input. Gradients flow back through the addition without having to pass through the sub-layer. (In the paper's Post-LN layout they still pass through each LayerNorm; the Pre-LN layout of later models, Chapter 19, gives a completely uninterrupted path.) A Transformer layer stack is a highway with on-ramps, not a series of tunnels. 🛣️",
                r"Practical consequence: everything must have the same width so it can be added. That is why every sub-layer and the embeddings output $d_{\text{model}} = 512$ numbers per token (§3.1).",
            ),
        ),
        section(
            "layernorm", "📏 Layer normalisation", "Rescale each token's vector to a standard size",
            eq(r"\text{LayerNorm}(x) = \gamma \odot \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta, \qquad \mu = \frac{1}{d}\sum_i x_i,\quad \sigma^2 = \frac{1}{d}\sum_i (x_i - \mu)^2", None,
               r"For **each token separately**: subtract the mean of its $d$ features, divide by their standard deviation, then apply a learned per-feature scale $\gamma$ and shift $\beta$. $\odot$ is element-wise multiplication; $\epsilon$ is a tiny constant against division by zero (the paper does not state it; we use PyTorch's $10^{-5}$)."),
            figures(
                (heatmap(c["ln_rows"], ["row 1", "row 2", "row 3"], ["f1", "f2", "f3", "f4"], "Input rows", cell=58, digits=0, hi="orange"), "Three token vectors of very different sizes."),
                (heatmap(c["ln_out"], ["row 1", "row 2", "row 3"], ["f1", "f2", "f3", "f4"], "After LayerNorm", cell=58, digits=3, hi="teal", scale="div"), "Each row now has mean 0 and variance just under 1 (the tiny ε). With learned γ and β, the final output can have any mean and scale the model wants."),
            ),
            p("Notice rows 1 and 2: (2, 4, 6, 8) and (20, 40, 60, 80) give the **same** output, identical to six decimal places (the tiny ε makes them differ in the seventh). LayerNorm keeps the shape of the vector, not its scale. That keeps activations from drifting larger or smaller as they pass through many layers, which makes training much more stable."),
            code_pair("layers.rs", "layer_norm", "layers.py", "layer_norm"),
            quote("§3.1", "We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1]. That is, the output of each sub-layer is LayerNorm(x + Sublayer(x)), where Sublayer(x) is the function implemented by the sub-layer itself."),
        ),
        section(
            "addnorm", "➕📏 Add & Norm", "The box that appears six times on each side of Figure 1",
            p("Put the two together and you get the “Add & Norm” box of Figure 1. On the running example with a made-up sub-layer output:"),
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
            p(
                "**Dropout** (Srivastava et al. 2014, reference [33]) zeroes each number with probability $P_{drop}$ during training and scales the survivors by $1/(1 - P_{drop})$ so the average stays the same. The network cannot rely on any single feature, so it learns redundant, more general patterns. At inference time dropout is switched off.",
                f"With $P_{{drop}} = 0.1$ on ten 1s, the crate's seeded run gives {', '.join(f'{v:.3g}' for v in c['dropout_p01'][0])}. Survivors become 1/0.9 ≈ 1.111. Over 100,000 entries the mean is {c['dropout_mean_100k']:.4f}: on average, nothing changes.",
            ),
            code_pair("layers.rs", "dropout", "layers.py", "dropout"),
            quote("§5.4 Regularization", "Residual Dropout: We apply dropout [33] to the output of each sub-layer, before it is added to the sub-layer input and normalized. In addition, we apply dropout to the sums of the embeddings and the positional encodings in both the encoder and decoder stacks. For the base model, we use a rate of Pdrop = 0.1."),
            table(
                ["Table 3 row", "P_drop", "PPL (dev)", "BLEU (dev)"],
                [["base", "0.1", "4.92", "25.8"]] + [[r[0], str(r[1]["P_drop"]), f"{r[2]:.2f}", f"{r[3]:.1f}"] for r in rows_d if "P_drop" in r[1]],
                note="Without dropout the base model loses 1.2 BLEU (overfitting); 0.2 is also slightly worse than 0.1. The big model used 0.3, and 0.1 for English-French (§6.1).",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Normalisation, its placement, and feed-forward variants",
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
        lede="Attention gets the fame, but every encoder layer also has a feed-forward network, two residual connections and two LayerNorms (decoder layers have three of each), plus some dropout. They are what lets you stack six layers (or ninety-six) without the whole thing falling over. 🧱",
        learn=[
            "explain equation 2 and why the FFN holds most of each layer's parameters",
            "explain residual connections and LayerNorm, and compute LayerNorm by hand",
            "say where the paper applies dropout and what Table 3 (D) shows",
        ],
        sections=sections,
        joke="Add & Norm: the most relaxing box in Figure 1. It just adds things and calms them down. 🧘",
    )
