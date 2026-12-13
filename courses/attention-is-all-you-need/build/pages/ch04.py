"""Chapter 04: softmax, stability, temperature, cross-entropy, perplexity."""

import math
import sys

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


LABELS = ["cat", "dog", "car"]


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def softmax_rows(c):
    """Softmax of the example logits step by step, checked against the crate's exps and softmax."""
    lg, ex, pr = c["logits"], c["exps"], c["softmax"]
    total = sum(ex)
    rows = []
    for lab, z, e, p_ in zip(LABELS, lg, ex, pr):
        assert close(math.exp(z), e) and close(e / total, p_)
        rows.append([lab, g(z), f"e^{g(z)} = {g(e)}", f"{g(e)} ÷ {g(total)}", f"**{p_:.3f}**"])
    rows.append(["**total**", "", f"**{g(total)}**", "", f"**{sum(pr):.3f}**"])
    return rows, total


def stable_rows(c):
    big, st = c["big"], c["stable_big"]
    m = max(big)
    shifted = [z - m for z in big]
    ex = [math.exp(z) for z in shifted]
    tot = sum(ex)
    rows = []
    for z, sh, e, p_ in zip(big, shifted, ex, st):
        assert close(e / tot, p_)
        rows.append([g(z), f"e^{g(z)} = ∞", f"{g(z)} − {g(m)} = {g(sh)}", f"e^{g(sh)} = {g(e)}", f"{g(e)} ÷ {g(tot)} = **{p_:.4f}**"])
    return rows, m


def temp_rows(c):
    rows = []
    for r in c["by_temperature"]:
        t = r["t"]
        scaled = [z / t for z in c["logits"]]
        ex = [math.exp(z) for z in scaled]
        probs = [e / sum(ex) for e in ex]
        assert all(close(a, b) for a, b in zip(probs, r["p"]))
        ratio = r["p"][0] / r["p"][1]
        assert close(ratio, math.exp((c["logits"][0] - c["logits"][1]) / t), 1e-9)
        rows.append([g(t), ", ".join(g(z) for z in scaled), ", ".join(f"{v:.3f}" for v in r["p"]), f"{ratio:.2f}×"])
    return rows


def ce_rows(c):
    rows = []
    for i, lab in enumerate(LABELS):
        p_ = c["softmax"][i]
        loss = -math.log(p_)
        assert close(loss, -c["log_softmax"][i])
        grad = [q - (1 if j == i else 0) for j, q in enumerate(c["softmax"])]
        rows.append([lab, f"{p_:.3f}", f"−ln {p_:.3f} = **{loss:.3f}**", ", ".join(f"{v:+.3f}" for v in grad)])
    assert close(-math.log(c["softmax"][0]), c["ce_target0"]) and close(-math.log(c["softmax"][2]), c["ce_target2"])
    return rows


def toy_sentence(N, sentence: str = "the cat sat <eos>"):
    """Per-token probabilities of a sentence under Chapter 16's toy model (the same chain as Chapter 01)."""
    nodes = {r["path"]: r for r in N["ch16"]["tree"]}
    words = sentence.split()
    probs = [nodes[" ".join(words[: t + 1])]["p"] for t in range(len(words))]
    assert close(math.prod(probs), nodes[sentence]["cumulative"])
    return words, probs


def build(N) -> dict:
    c = N["ch04"]
    neglog = [(p_, l) for p_, l in c["neg_log"]]
    curve = [(x / 100, -math.log(x / 100)) for x in range(1, 101)]
    temps = c["by_temperature"]
    sm_rows, sm_total = softmax_rows(c)
    st_rows, st_max = stable_rows(c)
    f64_max_exp = math.log(sys.float_info.max)
    words, tprobs = toy_sentence(N)
    tlosses = [-math.log(q) + 0.0 for q in tprobs]  # + 0.0 turns -0.0 (from ln 1) into 0.0
    tmean = sum(tlosses) / len(tlosses)
    vocab = 37_000
    n_tok, layers, heads = 25, 6, 8
    raised = c["exps"].copy()
    raised[0] *= math.e
    new_cat, new_dog = [v / sum(raised) for v in raised[:2]]
    old_cat, old_dog = c["softmax"][:2]
    assert math.isclose(new_cat / new_dog, math.e * old_cat / old_dog)
    assert new_cat < math.e * old_cat
    cool, warm = (next(row["p"] for row in temps if row["t"] == t) for t in (0.5, 2))
    assert cool[0] > warm[0] > warm[1] > cool[1]
    assert cool.index(max(cool)) == warm.index(max(warm)) == 0
    sections = [
        section(
            "scores", "🎲 From scores to probabilities", "The model outputs scores; we want a probability distribution",
            p(
                "The XOR exercise had a single yes-or-no answer. A translator has to assign odds across a whole vocabulary. How can we do that when the network gives us only scores? At the very end of the Transformer, the half that writes the translation (the **decoder**) produces one raw score for every entry in its vocabulary. The paper's English-German vocabulary has about 37,000 pieces (Chapter 01's byte-pair encoding chose them), so that is 37,000 numbers every time it picks a word. They are called **logits**. They can be any real numbers: negative, huge, whatever. To pick the next token (and to train), we want a **probability distribution**: every value between 0 and 1, all adding up to 1. Enter softmax, the single most common function in deep learning. 🌟",
                "Why not just divide each score by the total? Because scores can be negative, and a negative “probability” is nonsense; and because the total of (1, −1) is 0, and nobody wants to divide by that. The fix is to make every score positive first, in a way that keeps the order.",
            ),
            p(f"**Where did all those scores come from?** Each vocabulary entry is a candidate for the same next position. Give it one column to compare with the decoder's final row, exactly like `score(cat, candidate)`. With a {vocab:,}-entry vocabulary, a single position needs {vocab:,} answers. Softmax takes that many numbers in and returns the same number of shares. Chapter 05 shows where those columns are stored."),
            eq(r"\text{softmax}(z)_i = \frac{e^{z_i}}{\sum_{j} e^{z_j}}", None,
               r"Exponentiate every score (making it positive and exaggerating differences), then divide by the total. $e \approx 2.718$; $e^{z}$ is `z.exp()`."),
            figure(logits_to_probs(N), f"Worked example: logits ({', '.join(g(z) for z in c['logits'])}) become probabilities ({', '.join(f'{q:.3f}' for q in c['softmax'])}). How to read it: left to right are the three steps; bar lengths are to scale within each column. The largest score gets the largest share. To see how much larger, compare two entries in the last column."),
            p("The same three steps as a table, with every intermediate number:"),
            table(
                ["Token", "Logit", "Step 1: exponentiate", "Step 2: divide by the total", "Probability"],
                sm_rows,
                note=(f"How to read it: column 3 makes every score positive, column 4 shares out 1 in proportion. "
                      f"Adding 1 to one logit multiplies its **unnormalised weight** by e, because e^(z+1) = e × e^z. The total changes too. "
                      f"Cat's logit is 1 above dog's, so cat is {c['softmax'][0] / c['softmax'][1]:.3f} times as likely. Differences in logits become ratios of probabilities."),
            ),
            p(f"**Try changing only “cat”.** Raise its logit by one and leave “dog” and “car” alone. Multiplying the old probability by e would give {math.e * old_cat:.3f}, more than the entire probability budget! Once we divide by the new total, “cat” rises from {old_cat:.3f} to {new_cat:.3f}. The ratio of cat to dog probabilities goes from {old_cat/old_dog:.3f} to {new_cat/new_dog:.3f}. It's this **ratio** that grows by e."),
            table(
                ["Property", "Why you care"],
                [
                    ["All outputs in (0, 1), summing to 1", "A proper probability distribution."],
                    ["Order preserved", "The largest logit always gets the largest probability."],
                    ["Adding a constant to all logits changes nothing", "$e^{z_i + c} / \\sum e^{z_j + c}$: the $e^c$ cancels. This is the stability trick below."],
                    ["A logit of $-\\infty$ gets probability exactly 0", "$e^{-\\infty} = 0$. This is how attention **masks** work (Chapter 10)."],
                    ["Exaggerates gaps", "A large lead over other logits can concentrate almost all the weight on one option. Chapter 08 shows when this becomes a problem (and why the paper divides its attention scores by a fixed number, $\\sqrt{d_k}$)."],
                ],
            ),
            p(f"**At the paper's scale** the output softmax runs over {vocab:,} logits for every position the decoder writes: {vocab:,} exponentials, one sum, {vocab:,} divisions. The arithmetic is the same as for our three."),
        ),
        section(
            "stable", "🧯 The overflow trap", "Why every library subtracts the maximum first",
            p(
                f"Feed softmax the logits ({', '.join(f'{v:g}' for v in c['big'])}) and compute it straight from the formula: $e^{{1000}}$ overflows `f64` to infinity, and infinity divided by infinity is `NaN`. The naive result is ({', '.join('NaN' if math.isnan(v) else f'{v:g}' for v in c['naive_big'])}). 💥",
                f"How big is too big? The largest `f64` is about 1.8 × 10^308, and e^x passes it at x = ln(1.8 × 10^308) ≈ {f64_max_exp:.1f}. So e^709 is fine and e^710 is already infinity. Logits in the thousands are unusual, but a long run of training can produce them, and in `f16` (half precision) e^x overflows at just x ≈ 11.1.",
                "The fix uses the property from the table above: subtracting the same number from every logit changes nothing. Subtract the largest one, and the biggest exponent becomes e^0 = 1 while all the others are below 1. Nothing can overflow any more:",
            ),
            table(
                ["Logit", "Naive: exponentiate directly", "Stable step 1: subtract the max", "Step 2: exponentiate", "Step 3: divide by the total"],
                st_rows,
                note=f"How to read it: the second column is what goes wrong; the last three are what every library does instead. The result equals softmax(0, 1, 2), because ({', '.join(g(v) for v in c['big'])}) and (0, 1, 2) differ only by a constant. The same trick, written as log-sum-exp, keeps log-probabilities stable too.",
            ),
            code_pair("softmax.rs", "softmax", "basics.py", "softmax"),
        ),
        section(
            "temperature", "🌡️ Temperature", "Dividing the logits to sharpen or flatten",
            p("Keep the scores fixed. Sometimes you want the favourite to win almost every draw. Sometimes you want plausible alternatives to get a real chance. **Can you change those odds without retraining the model or changing which token ranks first?** 🌡️"),
            p(r"Divide the logits by a positive number called the **temperature** $T$ before softmax. $T < 1$ sharpens (the favourite gets even more), $T > 1$ flattens toward uniform. You may have met temperature as a sampling setting in a chatbot (Chapter 21). The paper uses the same mathematical trick for another purpose. Inside attention it divides every score by a fixed number, $\sqrt{d_k}$, which is a temperature by another name (Chapter 08)."),
            p("Why it works: dividing by $T$ stretches or squeezes the **gaps** between logits, and the previous section showed that gaps become probability ratios. Our three logits at four temperatures:"),
            table(
                ["T", "Logits ÷ T", "Probabilities (cat, dog, car)", "How many times likelier cat is than dog"],
                temp_rows(c),
                note="How to read it: cat's logit is 1 above dog's, so after dividing by T the gap is 1/T, and cat is e^(1/T) times as likely. As T heads to 0 the favourite takes everything (that is greedy picking); as T grows, everything heads toward one third each.",
            ),
            figures(*[(bar_chart([(lab, v, col) for lab, v, col in zip(LABELS, row["p"], ["#b83d50", "#006f69", "#6340a7"])],
                                 f"Softmax at temperature {row['t']}", w=300, h=230, y_label="probability", digits=2), f"T = {row['t']:g}") for row in temps]),
            p("The paper uses exactly this trick inside attention (Chapter 08). Its attention compares vectors of 64 numbers each (a size the authors call $d_k$) and divides every score by $\\sqrt{d_k} = \\sqrt{64} = 8$ before the softmax. Reason: dot products of 64-number vectors produce big gaps, and without the division the softmax would be far too sharp to learn from. A temperature of 8, chosen by the shape of the model, not by a mood. 🌡️"),
            p(f"**Would changing the temperature change the word you see?** It depends on the very next line of code. If it picks the largest probability, “cat” wins in every row. If it draws a random token using those probabilities, the chance of “cat” goes from {cool[0]:.1%} in the first row to {warm[0]:.1%} at T = 2. Inside attention the model uses the shares themselves, so even keeping the winner fixed can change what reaches the next layer."),
        ),
        section(
            "cross-entropy", "🎯 Cross-entropy", "How wrong is a probability distribution?",
            p("Imagine the correct next word is “Katze”. Two translators both rank it first. One is almost certain, while the other barely prefers it to “Hund”. Giving both a tick for the right answer throws away that difference. We need a training signal that rewards the model for assigning more probability to the correct word."),
            p(r"Chapter 03 called this penalty a **loss**. For a single correct next token, the usual choice is **cross-entropy**: the negative log of the probability the model gave to the correct token."),
            eq(r"L = -\log p_{\text{correct}}", None, r"If the right answer got probability 1: loss 0. If it got 0.5: loss $\ln 2 \approx 0.693$. If it got 0.01: loss 4.6. Confidently wrong is punished hard."),
            p(
                "Why a log? Two reasons. First, the probability of a whole sentence is a product of per-token probabilities (Chapter 01), and the log turns that product into a sum, so the loss of a sentence is just the sum of its tokens' losses. Second, the curve below: it barely cares about the difference between 0.9 and 0.99, but goes through the roof as the probability of the right answer approaches 0.",
                "Minimising this loss is the same as maximising the probability the model gives to the training data, which is the textbook definition of fitting a probability model (“maximum likelihood”).",
            ),
            figures(
                (line_chart([{"label": "−ln p", "points": curve, "color": "coral"}], "Cross-entropy as a function of the probability of the correct token",
                            w=520, h=320, x_label="probability given to the correct token", y_label="loss", y_range=(0, 4.8)),
                 "The loss curve: gentle near 1, a cliff near 0. How to read it: find the probability the model gave the right token on the horizontal axis; the height is the loss."),
            ),
            table(["Probability given to the right token", "Loss = −ln p"], [[f"{p_}", f"{l:.3f}"] for p_, l in neglog]),
            p(f"Go back to the two translators. Borrow the leading probabilities from the temperature table. Here the unit of loss is called a **nat** because we're using natural logarithms. If “Katze” is correct, giving it probability {cool[0]:.3f} costs {(-math.log(cool[0])):.3f} nats. Giving it {warm[0]:.3f} costs {(-math.log(warm[0])):.3f}. Both would choose the same word. Now imagine the correct word was the runner-up. The more confident translator would pay **{(-math.log(cool[1])):.3f}** nats instead of **{(-math.log(warm[1])):.3f}**. This is why confidence helps only when it is deserved."),
            p(f"**Worked on our three logits.** The model's distribution is ({', '.join(f'{q:.3f}' for q in c['softmax'])}). The loss depends on which token was actually right:"),
            table(
                ["If the right token is", "Its probability", "Loss", "Slope of the loss for each logit (cat, dog, car)"],
                ce_rows(c),
                note="How to read the last column: it is the gradient training uses, and it has a famously simple form: the softmax probabilities minus 1 at the right token. The right token's logit gets a negative slope (gradient descent pushes it up, by 1 − p); every other logit gets a positive slope equal to its probability (pushed down). It is the same p − y you met for the sigmoid in Chapter 03.",
            ),
            p(f"Averaged over every token of every sentence, this is the quantity behind perplexity (below). The paper's actual training loss is the same idea measured against label-smoothed targets (Chapter 15)."),
            code_pair("softmax.rs", "cross_entropy", "basics.py", "cross_entropy",
                      note="In practice you never compute softmax and then log: `log_softmax` does both stably in one go, and PyTorch's `F.cross_entropy` takes raw logits for that reason."),
        ),
        section(
            "perplexity", "😵‍💫 Perplexity", "The number in Table 3's “PPL” column",
            p("Suppose a translator faced a choice between two equally likely words at every step. You could describe its uncertainty in plain English. Real predictions give different odds to different words. Can we still express the average difficulty as an equivalent number of equally likely choices?"),
            p("The paper reports a friendlier version of the same number for every model variant it tried: **perplexity**, in the “PPL” column of its Table 3 (the table of experiments where the authors change one setting at a time, Chapter 17). It is just the exponential of the average loss:"),
            eq(r"\text{PPL} = \exp\!\Big(\frac{1}{T}\sum_{t=1}^{T} -\log p(y_t)\Big)", None,
               r"The exponential of the average cross-entropy over $T$ tokens."),
            p(f"**Worked on a whole sentence.** The toy model from Chapter 01 wrote “{' '.join(words)}” with these per-token probabilities. Take the loss of each token, average, exponentiate:"),
            table(
                ["Token", "Probability the model gave it", "Loss −ln p"],
                [[f"`{w}`", f"{q:g}", f"{l:.3f}"] for w, q, l in zip(words, tprobs, tlosses)] + [["**average**", "", f"**{tmean:.3f}**"]],
                note=f"Perplexity = e^{tmean:.3f} = **{math.exp(tmean):.2f}**. How to read it: on average the toy model was as unsure as someone choosing between {math.exp(tmean):.2f} equally likely options at every step. It also equals (1 ÷ {math.prod(tprobs):g}) to the power 1/{len(words)}, where {math.prod(tprobs):g} is the whole sentence's probability: perplexity is the per-token “one in how many”.",
            ),
            p(
                f"Perplexity reads as an **effective number of choices**: a model that spreads probability uniformly over 4 tokens has cross-entropy ln 4 = {c['uniform4_ce']:.3f} and perplexity exactly {c['uniform4_ppl']:.0f}. Lower is better; 1 would mean perfect certainty.",
                f"So what did the paper measure? Its base model (the main one) reaches a perplexity of **4.92** on the development set, the held-out English-German sentences the authors used to compare their design choices (Table 3): on average, as unsure as choosing among about 5 word-pieces, which is an average cross-entropy of ln 4.92 = {c['paper_base_ppl_nats']:.3f} nats per word-piece. The big model gets 4.33 ({c['paper_big_ppl_nats']:.3f} nats).",
                f"For scale: a model that knows nothing and guesses uniformly among all {vocab:,} pieces has perplexity {vocab:,} (cross-entropy ln {vocab:,} = {math.log(vocab):.2f} nats). The base model is about {vocab / 4.92:,.0f} times less perplexed than that. In bits (log base 2 instead of e), 4.92 is {math.log2(4.92):.2f} bits per word-piece: a bit over two yes-or-no questions per token.",
            ),
            quote("Table 3 caption", "Listed perplexities are per-wordpiece, according to our byte-pair encoding, and should not be compared to per-word perplexities."),
            p("Here's the trap. Split one difficult word into a predictable stem and an almost certain suffix. You've added an easy prediction to the average. The average loss per piece can fall even if the probability of the complete word stays the same. Check what counts as one prediction before comparing columns."),
            callout("⚠️ Apples and oranges", "Perplexity depends on the tokenizer: with smaller pieces there are more tokens per sentence and each is easier to guess. That is why the paper warns not to compare per-word-piece perplexity with per-word numbers from other papers."),
        ),
        section(
            "paper", "📄 Where softmax lives in the paper", "Two very different jobs",
            p("You've now seen scores in two places. In Chapter 02 a word such as “it” scored other positions in the sentence. Here the decoder scored possible next tokens. The same softmax loop works for both. Before reading each row, ask **what gets a share of the total**."),
            table(
                ["Where", "Over what", "Purpose"],
                [
                    ["Inside attention (§3.2.1, eq. 1)", "the scores of one query against all keys", "decide how much each position listens to each other position"],
                    ["At the very top (§3.4)", "all ~37,000 vocabulary entries", "turn the decoder output into next-token probabilities"],
                ],
            ),
            quote("§3.4 Embeddings and Softmax", "We also use the usual learned linear transformation and softmax function to convert the decoder output to predicted next-token probabilities."),
            p("Count the rows and the width separately. A query in a sentence asks about **positions**. A writer choosing the next token asks about **vocabulary entries**. The same word appearing twice gives two positions to look at, but it still has only one ID in the vocabulary. The row width depends on which question you're asking."),
            p(f"**How many softmaxes for one sentence pair?** Take a {n_tok}-token source and a {n_tok}-token target in the base model. Each encoder layer has one attention block. Each decoder layer has two, one reading the prefix and one consulting the source. Each head normalises one row per query. So each of those three types runs {layers} layers × {heads} heads × {n_tok} rows = {layers * heads * n_tok:,} small softmaxes over {n_tok} scores; that is {3 * layers * heads * n_tok:,} in all. The top of the decoder then runs {n_tok} big ones over {vocab:,} logits each. Small and many inside, few and huge at the top."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to turn scores into a distribution",
            p("When you have a score for every option, ordinary softmax is easy to use. What if you want some options to receive exactly zero weight, or the vocabulary is too large to score cheaply? The alternatives below solve different versions of that problem."),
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
                ("I added one to every logit and got the same probabilities. Did softmax ignore my change?", "Yes. Every exponential and their sum grew by the same factor. Raise just one logit and its share grows because the other terms didn't grow with it."),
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
