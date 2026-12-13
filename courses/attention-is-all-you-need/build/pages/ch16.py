"""Chapter 16: greedy search, beam search, length penalty, checkpoint averaging (section 6.1)."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, code_py, eq, figure, menu, p, quiz, quote, section, table
from lib.svg import Svg, line_chart


def tree_svg(N) -> str:
    c = N["ch16"]
    nodes = {n["path"]: n for n in c["tree"]}
    children: dict[str, list[str]] = {"": []}
    for path in nodes:
        parent = " ".join(path.split(" ")[:-1])
        children.setdefault(parent, []).append(path)
        children.setdefault(path, [])
    ys: dict[str, float] = {}
    counter = [0]

    def place(path):
        kids = children.get(path, [])
        if not kids:
            ys[path] = counter[0]
            counter[0] += 1
            return ys[path]
        vals = [place(k) for k in kids]
        ys[path] = sum(vals) / len(vals)
        return ys[path]

    place("")
    rows = counter[0]
    h = 40 + rows * 46
    s = Svg(1000, h, "The toy language model's full tree of continuations, with greedy and beam paths highlighted")
    greedy = c["greedy"]["words"]
    beam = c["beam2"]["words"]
    X = lambda d: 40 + d * 200
    Y = lambda v: 30 + v * 46
    s.box(X(0) - 30, Y(ys[""]) - 17, 70, 34, "start", "gray_soft", "line", 13)

    def on(path, target):
        return target == path or target.startswith(path + " ")

    for path, n in nodes.items():
        d = n["depth"]
        parent = " ".join(path.split(" ")[:-1])
        px = X(d - 1) + (40 if d > 1 else 40)
        g, b = on(path, greedy), on(path, beam)
        col = "coral" if g and not b else ("teal" if b and not g else ("purple" if g and b else "line"))
        s.line(px + 60 if d > 1 else X(0) + 40, Y(ys[parent]), X(d) - 2, Y(ys[path]), col, 3 if (g or b) else 1.2)
        word = path.split(" ")[-1]
        fill = "teal_soft" if b else ("coral_soft" if g else ("yellow_soft" if n["ends"] else "white"))
        s.box(X(d), Y(ys[path]) - 18, 100, 36, f"{word}", fill, col if (g or b) else "line", 13, sub=f"p {n['p']:.2f} · Π {n['cumulative']:.3f}")
    s.text(990, 20, "coral: greedy path · teal: beam (size 2) winner", 12, "muted", anchor="end", weight=800)
    return s.render()


def beam_trace(c, k: int):
    """Beam search over the toy tree, step by step, mirroring decoding::beam_search (finished hypotheses
    take beam slots; ties broken by token ids). Returns table rows and the best finished sentence."""
    tree, vocab = {r["path"]: r for r in c["tree"]}, c["vocab"]

    def children(prefix):
        return [(path.split()[-1], r["p"]) for path, r in tree.items() if path.split()[:-1] == prefix]

    live, finished, rows, step = [([], 0.0)], [], [], 0
    while live:
        step += 1
        cands = [(h + [w], lp + math.log(pw)) for h, lp in live for w, pw in children(h)]
        cands.sort(key=lambda cnd: (-cnd[1], [vocab.index(w) for w in cnd[0]]))
        kept = cands[:k]
        live = [cnd for cnd in kept if cnd[0][-1] != "<eos>"]
        finished += [cnd for cnd in kept if cnd[0][-1] == "<eos>"]
        fmt = lambda cnd: f"`{' '.join(cnd[0])}` {math.exp(cnd[1]):.3f}"
        rows.append([str(step), ", ".join(fmt(cnd) for cnd in cands), ", ".join(fmt(cnd) for cnd in kept),
                     ", ".join(fmt(cnd) for cnd in finished) or "(none yet)"])
    best = max(finished, key=lambda cnd: cnd[1])
    return rows, " ".join(best[0]), math.exp(best[1])


def lp(length: int, alpha: float) -> float:
    return ((5 + length) / 6) ** alpha


def flip_rows(c):
    table = {int(r[0]): r[1:] for r in c["length_penalty"]}
    rows = []
    for alpha, short, long_ in c["flip"]:
        ls, ll = lp(2, alpha), lp(6, alpha)
        assert abs(-2.0 / ls - short) < 1e-12 and abs(-2.6 / ll - long_) < 1e-12
        if alpha in (0.0, 0.6, 1.0):
            col = {0.0: 0, 0.6: 1, 1.0: 2}[alpha]
            assert abs(table[2][col] - ls) < 1e-12 and abs(table[6][col] - ll) < 1e-12
        rows.append([f"{alpha:g}", f"{ls:.3f}", f"−2.0 ÷ {ls:.3f} = {short:.3f}", f"{ll:.3f}", f"−2.6 ÷ {ll:.3f} = {long_:.3f}",
                     "**short**" if short > long_ else "**long**"])
    return rows


def build(N) -> dict:
    c = N["ch16"]
    lp = c["length_penalty"]
    flip = c["flip"]
    traces = {k: beam_trace(c, k) for k in (1, 2, 4)}
    for k, key in ((1, "greedy"), (2, "beam2"), (4, "beam4")):
        assert traces[k][1] == c[key]["words"] and abs(traces[k][2] - c[key]["prob"]) < 1e-12
    digits = 20 * math.log10(37_000)
    assert c["beam2"]["words"] == c["beam4"]["words"]
    assert abs(c["beam2"]["prob"] - c["beam4"]["prob"]) < 1e-12
    sections = [
        section(
            "problem", "🔦 From probabilities to a sentence", "The decoder gives a distribution; we need words",
            p(
                r"At every step the decoder hands us a probability for each of 37,000 tokens (Chapter 04). We want the output sentence with the highest total probability $\prod_t P(y_t \mid y_{<t}, x)$ (Chapter 01). Trying every sentence is hopeless: 37,000 choices per position, so $37000^{20}$ sentences of length 20. We need a search strategy. 🔍",
                f"How hopeless? 37,000^20 is a number with {math.floor(digits) + 1} digits (about 10^{math.floor(digits)}). There are roughly 10^80 atoms in the observable universe. Even checking a billion sentences per second would not get through a noticeable fraction before the Sun burns out.",
            ),
            figure(tree_svg(N), "A hand-made language model over a 6-word vocabulary (`decoding::toy_lm`). How to read it: each path from the left is a possible sentence; each box shows the word, its probability given the words before it (p), and the probability of the whole path so far (Π, the running product). Yellow boxes end the sentence. The same model generated Chapter 01's chain-rule example."),
            p("**Which dimension is the beam?** Before we consider a whole tree of possibilities, look at just one decoding step. A single live prefix gives one row of next-token probabilities. With k live prefixes we get k rows, each with one column per vocabulary entry. The beam size limits how many promising extensions we keep. It changes how many rows we process, while the same model weights and vocabulary serve them all."),
        ),
        section(
            "greedy", "🏃 Greedy search", "Always take the best next token",
            p("If searching every complete sentence is impossible, try the cheapest shortcut. Whenever the tree forks, keep only the most likely branch. Follow “the” down the tree and keep an eye on the branch that starts with “a”. We're about to delete it. 🙈"),
            p("Greedy search takes the single most likely token at each step and never looks back. Step by step on the tree (each candidate shows its whole-path probability):"),
            table(
                ["Step", "Candidates (extensions of what we kept)", "Kept", "Finished"],
                traces[1][0],
                note=f"How to read it: at each step only one sentence survives. Result: **{c['greedy']['words']}** with probability {c['greedy']['prob']:.3f}, re-derived here and checked against the crate.",
            ),
            p(f"But look at the tree: “a” was slightly less likely at step 1, yet after “a” the next word “cat” is very likely (0.9), and **{c['beam2']['words']}** has probability {c['beam2']['prob']:.3f}, much better. Greedy made a locally best choice that was globally worse. Every engineer has done this with a deadline. ⏰"),
        ),
        section(
            "beam", "🔦 Beam search", "Keep the k best partial sentences",
            p("Greedy search kept “the” and discarded “a”. What would it have cost to keep “a” alive for just one more step? We'd have had to try continuations for two prefixes instead of one. **Beam search** gives each round a fixed number of slots for promising candidates. Now replay the same tree and see when the early runner-up takes the lead."),
            bullets(
                "Start with an empty prefix. The **beam size** k is the most candidates we'll keep from each round.",
                "Extend each live prefix by every possible next token and rank the extensions by total log-probability.",
                "Keep the best k extensions overall. Then move any that end in `<eos>` to the finished list. Each one used a slot in this round, so fewer prefixes may go into the next round.",
                "Stop when nothing is left to extend (or a length limit is hit); return the best finished sentence. (If nothing has finished by the limit, our functions return nothing; real systems usually fall back to the best unfinished hypothesis.)",
            ),
            p(f"Take the toy vocabulary of {len(c['vocab'])} tokens. With two live prefixes there are at most 2 × {len(c['vocab'])} = {2*len(c['vocab'])} next-token choices to score. Some have zero probability in this toy tree. We compare extensions across **both rows together**, then keep the best two overall. There is no guarantee that each prefix keeps a descendant."),
            p("The same tree with k = 2, every step:"),
            table(
                ["Step", "Candidates (all extensions of the beam)", "Kept (the 2 best)", "Finished so far"],
                traces[2][0],
                note=f"How to read it: at step 2, “a cat” (0.36) overtakes “the cat”. It was the prefix “a” that greedy threw away at step 1. A sentence finished in step 3 after winning a slot, so step 4 starts with just one prefix to extend. The best finished sentence is **{c['beam2']['words']}** ({c['beam2']['prob']:.3f}); with k = 4 the search also finds {c['beam4']['words']}. Checked against the crate.",
            ),
            p("Greedy is the width-one case here. With the paper's width of 4 the decoder can keep several competing prefixes. That means extra work, but the number of live prefixes changes and their computations can run together. Four slots do not imply four times the elapsed time."),
            p(f"**When is a wider search worth it?** On this tree, going from greedy to width two raises the best finished path's probability from {c['greedy']['prob']:.3f} to {c['beam2']['prob']:.3f}. Doubling the width again finds {c['beam4']['words']} at {c['beam4']['prob']:.3f}. You spent more search effort for the same winner. Even a perfect search would only find what this model likes best. Chapter 17 asks how well that matches a human translation."),
            code_pair("decoding.rs", "beam_search", "decoding.py", "beam_search",
                      note="Log-probabilities are added instead of multiplying probabilities: same ranking, no underflow after 50 tokens of 0.1 × 0.1 × ..."),
        ),
        section(
            "penalty", "📏 The length penalty", "Stopping beam search from loving short answers",
            p("Keeping several candidates fixed the early mistake with “a”. It also gave the search another choice. When should it stop writing? Compare ending a translation now with adding a perfectly reasonable extra word and ending it later. Even a good extra word has a price."),
            p("Extending a hypothesis multiplies in another probability below 1, so any continuation of a prefix scores lower than the prefix itself. Unchecked, beam search therefore tends to prefer translations that stop early. The fix the paper borrowed from Google's GNMT translator (the RNN system of Chapter 06, the paper's reference [38]): divide the log-probability by a length penalty."),
            eq(r"\text{score}(Y) = \frac{\log P(Y \mid X)}{lp(Y)}, \qquad lp(Y) = \frac{(5 + |Y|)^{\alpha}}{(5 + 1)^{\alpha}}", None,
               r"$\alpha = 0$: no penalty. Larger $\alpha$: long outputs are forgiven more. The paper uses $\alpha = 0.6$."),
            table(
                ["Length |Y|", "lp, α = 0", "lp, α = 0.6", "lp, α = 1"],
                [[str(int(r[0])), f"{r[1]:.3f}", f"{r[2]:.3f}", f"{r[3]:.3f}"] for r in lp],
            ),
            p("Why the 5? It flattens the penalty for very short outputs, so the first few tokens are not over-rewarded (the constant comes from GNMT). Worked: a 2-token hypothesis with log-probability −2.0 versus a 6-token one with −2.6, for four values of α:"),
            table(
                ["α", "lp(2)", "Short: score", "lp(6)", "Long: score", "Winner (higher score)"],
                flip_rows(c),
                note="How to read it: both log-probabilities are negative, so dividing by a bigger lp brings a score closer to 0, which is better. The long hypothesis has the bigger lp, so it gains more as α grows; somewhere between 0.3 and 0.6 it overtakes the short one. Checked against the crate.",
            ),
            figure(line_chart([
                {"label": "short (2 tokens, log P = −2.0)", "points": [(r[0], r[1]) for r in flip], "color": "coral", "markers": True},
                {"label": "long (6 tokens, log P = −2.6)", "points": [(r[0], r[2]) for r in flip], "color": "teal", "markers": True},
            ], "Length-normalised score versus α (higher is better)", x_label="α", y_label="score", w=760, h=320, legend="bottom-left"),
                "At α = 0 the short hypothesis wins; by α = 0.6 the long one has overtaken it."),
            p("The two sentences kept their original probabilities. **We changed the ranking rule.** Look at the row where the longer one first overtakes the shorter one. That can rescue an answer that stopped too early. It can also reward needless words, so choose the strength on held-out translations where you can judge both errors."),
            code_pair("decoding.rs", "length_penalty", "decoding.py", "length_penalty"),
        ),
        section(
            "paper", "📄 The paper's inference settings", "§6.1 and §6.3",
            p("So which knobs did the authors actually turn? Section 6.1 of the paper gives the settings for translation, and section 6.3 those for parsing, a second task they tried to show the model is not a one-trick translator (Chapter 17). They say they chose these values by trying a few on the development sentences:"),
            table(
                ["Setting", "Translation", "Parsing (§6.3)"],
                [
                    ["Beam size", "4", "21"],
                    ["Length penalty α", "0.6", "0.3"],
                    ["Maximum output length", "input length + 50 (stop early when possible)", "input length + 300"],
                    ["Checkpoint averaging", "base: last 5 checkpoints, written at 10-minute intervals; big: last 20", "(not stated)"],
                ],
            ),
            quote("§6.1 Machine Translation", "For the base models, we used a single model obtained by averaging the last 5 checkpoints, which were written at 10-minute intervals. For the big models, we averaged the last 20 checkpoints. We used beam search with a beam size of 4 and length penalty α = 0.6 [38]. These hyperparameters were chosen after experimentation on the development set."),
            p("Reading the table for a typical 30-token English sentence: beam search keeps 4 hypotheses, may write up to 80 tokens, and ranks finished translations with α = 0.6. For the base model, the authors averaged five snapshots from the end of a 12-hour run. Consecutive saves were ten minutes apart."),
            callout("🧮 Checkpoint averaging", "Training saves the weights regularly (every 10 minutes for the base model). Instead of using only the last snapshot, the paper averages the last 5 (base) or 20 (big) element by element. Late in training the weights wander around a good region; averaging lands nearer its centre, like a cheap ensemble with zero extra inference cost. Table 3 rows were measured without it."),
            p("**Why average checkpoints before decoding?** An ensemble runs several models for each prediction and combines their answers. Here we combine corresponding weights once, then run a single model. In a nonlinear network those two procedures can give different answers. The saving comes from doing the extra work once, before any sentence arrives."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to turn a model into text",
            p("If an agent runs the same prompt twice, would you prefer the same output or a different idea each time? The model can hand us the same probabilities in both cases. What we do with them determines how much of that variety survives."),
            menu([
                ("Greedy", "Take the argmax every step.", "Fast baselines; deterministic chat settings (temperature 0).", "beam size 1"),
                ("Beam search", "Keep the k best partial outputs.", "This paper (k = 4); translation and speech systems.", True),
                ("Sampling with temperature", "Draw the next token at random from softmax(z/T).", "An older idea (for example char-RNN text samplers, 2015); the norm for chat LLMs (Chapter 21).", False),
                ("Top-k / top-p sampling", "Sample only from the k most likely tokens, or the smallest set covering probability p.", "GPT-2 onwards (Chapter 21).", "came later"),
                ("Diverse / constrained beam", "Force variety or required words into the beam.", "Research and production translation.", False),
                ("Speculative decoding", "A small model drafts, the big one verifies several tokens at once.", "Fast LLM serving (Chapter 21).", "came later"),
            ], note="Translation wants the single best output, so beam search. Chat wants variety, so sampling. The model is the same; the search is not."),
        ),
        section(
            "quiz", "❓ Quick check", "Decoding",
            quiz(
                ("Why not just compute the probability of every possible output?", "There are vocabulary^length candidates (37,000^20 for 20 tokens): astronomically many. Search approximates the best."),
                ("What is greedy search in beam-search terms?", "Beam search with beam size 1."),
                ("Without a length penalty, what kind of output does beam search tend to favour, and why?", "Short outputs, because extending a hypothesis by another token multiplies its probability by a number below 1."),
                ("What does checkpoint averaging cost at inference time?", "Nothing: the averaged weights form a single model of the same size."),
            ),
        ),
    ]
    return course.chapter_page(
        "16-decoding",
        paint="greedy, beam and length penalty",
        lede="A trained model only gives next-token probabilities. Turning them into a sentence is a search problem, and the obvious greedy answer walks into traps. Meet beam search, the length penalty and the paper's checkpoint-averaging trick. 🔦",
        learn=[
            "run greedy and beam search by hand on a probability tree",
            "explain the length penalty and its α",
            "list the paper's inference settings and why checkpoint averaging helps",
        ],
        sections=sections,
        joke="Greedy search: picks “the” because it looked good at the time. Relatable. 🍕",
    )
