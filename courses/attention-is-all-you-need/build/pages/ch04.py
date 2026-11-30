"""Chapter 04: softmax, stability, temperature, cross-entropy, perplexity."""

import math

from lib import course
from lib.core import callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, line_chart


def logits_to_probs(N) -> str:
    c = N["ch04"]
    logits, exps, probs = c["logits"], c["exps"], c["softmax"]
    s = Svg(1000, 300, "Softmax turns scores into probabilities: exponentiate, then divide by the total")
    labels = ["cat", "dog", "car"]
    cols = ["coral", "teal", "purple"]
    s.text(130, 26, "1️⃣ logits (any real number)", 14, "ink", weight=800)
    s.text(470, 26, "2️⃣ exp(logit) (always positive)", 14, "ink", weight=800)
    s.text(820, 26, "3️⃣ ÷ total = probability", 14, "ink", weight=800)
    for i in range(3):
        y = 60 + i * 74
        s.text(30, y + 22, labels[i], 15, cols[i], anchor="start", weight=800)
        s.rect(80, y, logits[i] / 2.2 * 150 + 4, 44, f"{cols[i]}_soft", cols[i], 6, 1.5)
        s.text(90 + logits[i] / 2.2 * 150 + 4, y + 22, f"{logits[i]:g}", 14, "ink", anchor="start", weight=700, mono=True)
        s.rect(400, y, exps[i] / 7.5 * 150 + 4, 44, f"{cols[i]}_soft", cols[i], 6, 1.5)
        s.text(410 + exps[i] / 7.5 * 150 + 4, y + 22, f"{exps[i]:.3f}", 14, "ink", anchor="start", weight=700, mono=True)
        s.rect(740, y, probs[i] * 180 + 4, 44, f"{cols[i]}_soft", cols[i], 6, 1.5)
        s.text(750 + probs[i] * 180 + 4, y + 22, f"{probs[i]:.3f}", 14, "ink", anchor="start", weight=800, mono=True)
    s.arrow(330, 140, 380, 140, "muted")
    s.arrow(675, 140, 725, 140, "muted")
    s.text(500, 290, f"total of the exps = {sum(exps):.3f}; the probabilities add up to {sum(probs):.3f}", 13, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch04"]
    neglog = [(p_, l) for p_, l in c["neg_log"]]
    curve = [(x / 100, -math.log(x / 100)) for x in range(1, 101)]
    temps = c["by_temperature"]
    sections = [
        section(
            "scores", "🎲 From scores to probabilities", "The model outputs scores; we want a probability distribution",
            p(
                "At the end of the Transformer, the decoder produces one raw score per vocabulary entry, 37,000 numbers called **logits**. They can be any real numbers: negative, huge, whatever. To pick the next token (and to train), we want a **probability distribution**: every value between 0 and 1, all adding up to 1. Enter softmax, the single most common function in deep learning. 🌟",
            ),
            eq(r"\text{softmax}(z)_i = \frac{e^{z_i}}{\sum_{j} e^{z_j}}", None,
               r"Exponentiate every score (making it positive and exaggerating differences), then divide by the total. $e \approx 2.718$; $e^{z}$ is `z.exp()`."),
            figure(logits_to_probs(N), "Worked example: logits (2, 1, 0.1) become probabilities (0.659, 0.242, 0.099). Bigger score, bigger share, and the biggest gets more than its linear share because of the exponential."),
            table(
                ["Property", "Why you care"],
                [
                    ["All outputs in (0, 1), summing to 1", "A proper probability distribution."],
                    ["Order preserved", "The largest logit always gets the largest probability."],
                    ["Adding a constant to all logits changes nothing", "$e^{z_i + c} / \\sum e^{z_j + c}$: the $e^c$ cancels. This is the stability trick below."],
                    ["A logit of $-\\infty$ gets probability exactly 0", "$e^{-\\infty} = 0$. This is how attention **masks** work (Chapter 10)."],
                    ["Exaggerates gaps", "Large logits dominate. Chapter 08 shows when this becomes a problem (and why the paper divides by $\\sqrt{d_k}$)."],
                ],
            ),
        ),
        section(
            "stable", "🧯 The overflow trap", "Why every library subtracts the maximum first",
            p(
                f"Feed softmax the logits ({', '.join(f'{v:g}' for v in c['big'])}) and compute it straight from the formula: $e^{{1000}}$ overflows `f64` to infinity, and infinity divided by infinity is `NaN`. The naive result is ({', '.join('NaN' if math.isnan(v) else f'{v:g}' for v in c['naive_big'])}). 💥 Subtract the largest logit first (allowed, by the shift property) and the biggest exponent becomes $e^0 = 1$: the stable result is {', '.join(f'{v:.4f}' for v in c['stable_big'])}, which is the same as softmax(0, 1, 2). Every library does this internally.",
            ),
            code_pair("softmax.rs", "softmax", "basics.py", "softmax"),
        ),
        section(
            "temperature", "🌡️ Temperature", "Dividing the logits to sharpen or flatten",
            p(r"Divide the logits by a **temperature** $T$ before softmax. $T < 1$ sharpens (the favourite gets even more), $T > 1$ flattens toward uniform. The paper does not use temperature, but your chatbot's “creativity” slider does (Chapter 21), and Chapter 08's $\sqrt{d_k}$ is secretly a temperature."),
            figures(*[(bar_chart([(lab, v, col) for lab, v, col in zip(["cat", "dog", "car"], row["p"], ["#b83d50", "#006f69", "#6340a7"])],
                                 f"Softmax at temperature {row['t']}", w=300, h=230, y_label="probability", digits=2), f"T = {row['t']:g}") for row in temps]),
        ),
        section(
            "cross-entropy", "🎯 Cross-entropy", "How wrong is a probability distribution?",
            p(r"Training needs a loss (Chapter 03). For “predict the next token”, the standard is **cross-entropy**: the negative log of the probability the model gave to the correct token."),
            eq(r"L = -\log p_{\text{correct}}", None, r"If the right answer got probability 1: loss 0. If it got 0.5: loss $\ln 2 \approx 0.693$. If it got 0.01: loss 4.6. Confidently wrong is punished hard."),
            figures(
                (line_chart([{"label": "−ln p", "points": curve, "color": "coral"}], "Cross-entropy as a function of the probability of the correct token",
                            w=520, h=320, x_label="probability given to the correct token", y_label="loss", y_range=(0, 4.8)),
                 "The loss curve: gentle near 1, a cliff near 0."),
            ),
            table(["Probability given to the right token", "Loss = −ln p"], [[f"{p_}", f"{l:.3f}"] for p_, l in neglog]),
            p(f"With logits (2, 1, 0.1): if the right token is the first, the loss is {c['ce_target0']:.3f}; if it is the third, {c['ce_target2']:.3f}. Averaged over every token of every sentence, this is the quantity behind perplexity (below). The paper's actual training loss is the same idea measured against label-smoothed targets (Chapter 15)."),
            code_pair("softmax.rs", "cross_entropy", "basics.py", "cross_entropy",
                      note="In practice you never compute softmax and then log: `log_softmax` does both stably in one go, and PyTorch's `F.cross_entropy` takes raw logits for that reason."),
        ),
        section(
            "perplexity", "😵‍💫 Perplexity", "The number in Table 3's “PPL” column",
            eq(r"\text{PPL} = \exp\!\Big(\frac{1}{T}\sum_{t=1}^{T} -\log p(y_t)\Big)", None,
               r"The exponential of the average cross-entropy over $T$ tokens."),
            p(
                f"Perplexity reads as an **effective number of choices**: a model that spreads probability uniformly over 4 tokens has cross-entropy ln 4 = {c['uniform4_ce']:.3f} and perplexity exactly {c['uniform4_ppl']:.0f}. Lower is better; 1 would mean perfect certainty.",
                f"The paper's base model reaches a development-set perplexity of **4.92** (Table 3): on average, as unsure as choosing among about 5 word-pieces, which is an average cross-entropy of ln 4.92 = {c['paper_base_ppl_nats']:.3f} nats per word-piece. The big model gets 4.33 ({c['paper_big_ppl_nats']:.3f} nats).",
            ),
            quote("Table 3 caption", "Listed perplexities are per-wordpiece, according to our byte-pair encoding, and should not be compared to per-word perplexities."),
            callout("⚠️ Apples and oranges", "Perplexity depends on the tokenizer: with smaller pieces there are more tokens per sentence and each is easier to guess. That is why the paper warns not to compare per-word-piece perplexity with per-word numbers from other papers."),
        ),
        section(
            "paper", "📄 Where softmax lives in the paper", "Two very different jobs",
            table(
                ["Where", "Over what", "Purpose"],
                [
                    ["Inside attention (§3.2.1, eq. 1)", "the scores of one query against all keys", "decide how much each position listens to each other position"],
                    ["At the very top (§3.4)", "all ~37,000 vocabulary entries", "turn the decoder output into next-token probabilities"],
                ],
            ),
            quote("§3.4 Embeddings and Softmax", "We also use the usual learned linear transformation and softmax function to convert the decoder output to predicted next-token probabilities."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to turn scores into a distribution",
            menu([
                ("Softmax", "exp then normalise; dense (every option gets some probability).", "Attention weights and the output layer of this paper; nearly everywhere.", True),
                ("Sigmoid per class", "Each score squashed independently; outputs need not sum to 1.", "Multi-label classification.", False),
                ("Sparsemax / entmax", "Like softmax but can give exactly zero to weak options.", "Research on sparse attention (2016 onward).", False),
                ("Hierarchical softmax", "A tree over the vocabulary: the probability of one given token costs about log(V) (the full distribution still costs V).", "word2vec; older language models with huge vocabularies.", False),
                ("Sampled softmax", "Normalise over a random subset of the vocabulary during training.", "Pre-subword translation systems with 100K+ words.", False),
            ], note="Subword vocabularies (Chapter 01) kept V around 37,000, small enough for a plain softmax, so the paper did not need the cheaper approximations."),
        ),
        section(
            "quiz", "❓ Quick check", "Softmax and friends",
            quiz(
                ("What is softmax(5, 5, 5)?", "(1/3, 1/3, 1/3). Equal logits give equal probabilities, whatever their value."),
                ("Why subtract the maximum logit before exponentiating?", "To avoid overflow: the shift does not change the result (it cancels), but it makes the largest exponent e⁰ = 1."),
                ("A model gives the correct token probability 0.25 every time. What are its cross-entropy and perplexity?", "Cross-entropy −ln 0.25 = ln 4 ≈ 1.386 nats; perplexity e^1.386 = 4. As unsure as a uniform choice among 4 tokens."),
                ("How do attention masks use softmax?", "Forbidden positions get score −∞; e^(−∞) = 0, so they receive exactly zero probability and contribute nothing."),
            ),
        ),
    ]
    return course.chapter_page(
        "04-softmax-loss",
        paint="probabilities and how wrong they are",
        lede="Softmax turns any scores into a probability distribution, cross-entropy measures how badly that distribution missed, and perplexity turns the miss into a friendly “number of choices”. Three tiny formulas you will meet in every chapter after this one. 🎲",
        learn=[
            "compute softmax by hand and explain the max-subtraction trick",
            "say what cross-entropy and perplexity measure, with units",
            "read the PPL column of Table 3 correctly",
        ],
        sections=sections,
        joke="Our perplexity reading this chapter started at 37,000 and is now about 4.92. Progress! 📉",
    )
