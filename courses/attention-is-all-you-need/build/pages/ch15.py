"""Chapter 15: training (section 5): data, batching, hardware, Adam, warmup schedule, regularization."""

import math

from lib import course, paper
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, stats, table
from lib.svg import Svg, bar_chart, line_chart


def batching() -> str:
    s = Svg(1000, 240, "Batching sentences of similar length wastes less space on padding")
    s.text(250, 22, "🎲 random batch: lots of <pad>", 14, "coral", weight=800)
    s.text(750, 22, "📏 length-sorted batch: little <pad>", 14, "teal", weight=800)
    rnd = [3, 12, 5, 9, 2]
    srt = [9, 10, 9, 10, 9]
    for col, lens, x0, c1 in [(0, rnd, 40, "coral"), (1, srt, 540, "teal")]:
        mx = max(lens)
        for i, L in enumerate(lens):
            y = 40 + i * 36
            for t in range(mx):
                fill = f"{c1}_soft" if t < L else "gray_soft"
                s.rect(x0 + t * 34, y, 30, 28, fill, c1 if t < L else "line", 5, 1)
        waste = sum(mx - L for L in lens) / (mx * len(lens))
        s.text(x0 + mx * 17, 236, f"{waste:.0%} of the batch is padding", 13, c1, weight=800)
    return s.render()


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def first_steps(c):
    """The first step of each optimizer on f(x, y) = 5x² + 0.5y² from (1, 1), checked against the crate's paths."""
    x, y = 1.0, 1.0
    gx, gy = 10 * x, y
    sgd = (x - 0.18 * gx, y - 0.18 * gy)
    mom = (x - 0.05 * gx, y - 0.05 * gy)  # velocity starts at 0, so v = g on step 1
    adam = (x - 0.1 * gx / (abs(gx) + 1e-9), y - 0.1 * gy / (abs(gy) + 1e-9))  # bias-corrected m/sqrt(v) = sign(g)
    rows = []
    for name, worked, mine, path in (
        ("SGD, lr 0.18", "(1, 1) − 0.18 × (10, 1)", sgd, c["path_sgd"]),
        ("Momentum, lr 0.05, μ 0.9", "velocity = (10, 1); (1, 1) − 0.05 × (10, 1)", mom, c["path_momentum"]),
        ("Adam, lr 0.1", "(1, 1) − 0.1 × (sign 10, sign 1)", adam, c["path_adam"]),
    ):
        assert close(mine[0], path[1][0], 1e-9) and close(mine[1], path[1][1], 1e-9)
        end = path[-1]
        rows.append([name, worked, f"({g(mine[0])}, {g(mine[1])})", f"({end[0]:.3f}, {end[1]:.3f})", f"{end[2]:.2g}"])
    return rows


def adam_rows(c, grads=(1000.0, -0.001), lr=0.1, b1=0.9, b2=0.98, eps=1e-9):
    rows = []
    for gr, want in zip(grads, c["adam_first_step"]):
        m, v = (1 - b1) * gr, (1 - b2) * gr * gr
        mh, vh = m / (1 - b1), v / (1 - b2)
        step = lr * mh / (vh ** 0.5 + eps)
        assert close(0.0 - step, want, 1e-15)
        rows.append([g(gr), f"0.1 × {g(gr)} = {g(m)}", f"0.02 × ({g(gr)})² = {g(v)}" if gr < 0 else f"0.02 × {g(gr)}² = {g(v)}", f"{g(mh)}, {g(vh)}", f"**{-step:.4g}**"])
    return rows


def schedule_rows(c, d=512, warm=4000):
    rows = []
    for step, want in c["lr_at"]:
        a, b = step ** -0.5, step * warm ** -1.5
        lr = d ** -0.5 * min(a, b)
        assert close(lr, want, 1e-18)
        rows.append([f"{step:,}", f"{a:.3e}", f"{b:.3e}", "the peak (both equal)" if close(a, b, 1e-12) else "warming up" if b < a else "decaying", f"**{lr:.3e}**"])
    return rows


def smoothing_terms(c, which=0):
    r = c["smoothing_losses"][which]
    ex = [math.exp(z) for z in r["logits"]]
    probs = [e / sum(ex) for e in ex]
    q = c["smoothed_targets"]
    rows, total = [], 0.0
    for k, (qk, pk) in enumerate(zip(q, probs)):
        nl = -math.log(pk)
        total += qk * nl
        rows.append([f"token {k}{' ✔' if k == 2 else ''}", f"{qk:g}", f"{pk:.3g}", f"{nl:.3f}", f"{qk * nl:.4f}"])
    assert close(total, r["smoothed_loss"], 1e-12) and close(-math.log(probs[2]), r["hard_loss"], 1e-12)
    rows.append(["**total**", "1", "", "", f"**{total:.4f}**"])
    return rows, r


def build(N) -> dict:
    c = N["ch15"]
    rows_d = paper.table3_rows("(D)")
    per_batch, steps_base, steps_big, pairs, avg_len = 25_000, 100_000, 300_000, 4_500_000, 25
    assert per_batch * steps_base == c["tokens_base"] and per_batch * steps_big == c["tokens_big"]
    base_s, big_s = steps_base * 0.4, steps_big * 1.0
    sm_rows, sm_r = smoothing_terms(c)
    confident, calibrated = c["smoothing_losses"][:2]
    assert confident["hard_loss"] < calibrated["hard_loss"]
    assert confident["smoothed_loss"] > calibrated["smoothed_loss"]
    lengths = [avg_len, 2 * avg_len]
    assert per_batch % lengths[1] == 0
    sections = [
        section(
            "data", "📦 Data and batching", "§5.1: what went in, and how it was grouped",
            p("Chapter 13's tiny model could run, but its translations were nonsense. How do we supply enough examples to teach it anything useful? Start with the pairs of English and German sentences from Chapter 01. Before the model can update a single weight, we have to decide which pairs go into the same training step."),
            p("Section 5 of the paper is the training recipe: what went in, on what hardware, with which optimizer and which tricks. The ingredients first. The authors used the standard data sets of WMT 2014, a yearly machine-translation competition that gives everyone the same sentences to train and test on (Chapter 01):"),
            stats(
                ("4.5M", "English-German sentence pairs", "WMT 2014"),
                ("36M", "English-French sentences", "WMT 2014"),
                ("~37K", "shared BPE tokens (EN-DE)", "32K word-pieces for EN-FR"),
                ("25K + 25K", "source + target tokens per batch", "≈ 1,000 sentence pairs, if a sentence averages 25 tokens"),
            ),
            figure(batching(), "Grouping sentences by approximate length before batching keeps the padding (grey) small, so the GPUs spend their time on real tokens."),
            quote("§5.1", "Sentence pairs were batched together by approximate sequence length. Each training batch contained a set of sentence pairs containing approximately 25000 source tokens and 25000 target tokens."),
            p(f"**The arithmetic.** {per_batch:,} target tokens per step × {steps_base:,} steps = {per_batch * steps_base:.1e} target tokens seen. If a sentence averages about {avg_len} tokens (an assumption: the paper gives no average), the 4.5 million pairs hold about {pairs * avg_len / 1e6:.0f} million target tokens, so the base model read its training data about {per_batch * steps_base / (pairs * avg_len):.0f} times over. How to read the batching figure below: each row is one sentence, coloured cells are real tokens, grey cells are padding up to the longest sentence in the batch."),
            p(f"Batches are measured in **tokens**, not sentences, so each step does a similar amount of work. Over 100,000 steps the base model sees about {c['tokens_base']:.1e} target tokens; the big model, over 300,000 steps, about {c['tokens_big']:.1e}. Today's LLMs train on trillions (Chapter 20)."),
            p(f"**Try changing the mix of sentences.** At {lengths[0]} tokens each, a budget of {per_batch:,} target tokens holds {per_batch//lengths[0]:,} sentences. At {lengths[1]} tokens it holds {per_batch//lengths[1]:,}. Even with a fixed token budget the longer sentences have more possible pairs per token. Grouping similar lengths controls wasted padding. A token budget controls volume. Neither guarantees a constant time per batch."),
        ),
        section(
            "hardware", "🖥️ Hardware and schedule", "§5.2: one machine, eight GPUs",
            p("And how much computer did it take? Less than you would think. The authors trained on one machine with 8 NVIDIA P100 graphics cards, data-center GPUs from 2016. One “step” is one update of all the weights from one batch (Chapter 03):"),
            p("Read the hardware count separately from the time on a clock. An hour on eight GPUs consumes eight GPU-hours. To estimate elapsed time from the training loop, multiply the **number of updates** by **seconds per update**. Multiplying by the GPU count again gives total device time, which answers a different question."),
            table(
                ["Model", "GPUs", "Time per step", "Steps", "Wall clock"],
                [
                    ["base", "8 × NVIDIA P100", "≈ 0.4 s", "100,000", "12 hours"],
                    ["big", "8 × NVIDIA P100", "≈ 1.0 s", "300,000", "3.5 days"],
                ],
                note=f"The arithmetic: {steps_base:,} × 0.4 s = {base_s:,.0f} s ≈ {base_s / 3600:.1f} hours (the paper rounds to 12), and {steps_big:,} × 1.0 s = {big_s:,.0f} s ≈ {big_s / 86400:.1f} days. In GPU-hours: 8 × 12 = {8 * 12} for the base model and 8 × {3.5 * 24:g} = {8 * 3.5 * 24:g} for the big one. Throughput for the base model: {per_batch:,} target tokens every 0.4 s, about {per_batch / 0.4:,.0f} per second. A P100 (2016) is several generations older than today's datacenter GPUs; this was a small budget even then (Chapter 17 compares costs).",
            ),
        ),
        section(
            "adam", "🧭 The optimizer: Adam", "§5.3: a gradient step with momentum and per-parameter scaling",
            p("After a batch we have a slope for every weight. Imagine trying to walk along a narrow valley. A step long enough to make progress down the valley might send you straight across it and up the opposite wall. Could we adapt each direction separately using the slopes we've already seen?"),
            p(r"Plain gradient descent (Chapter 03) multiplies every slope by the same learning rate. A steep slope therefore gives a much bigger update than a shallow one. **Adam** (Kingma and Ba 2015, reference [20]) keeps two running averages per parameter and uses them to adapt each step:"),
            p("**Why keep two histories?** Suppose one gradient keeps pointing the same way, while another alternates between equally steep positive and negative slopes. Their squares are identical. The average of the signed slopes, however, tends to cancel for the second weight. Adam uses the signed history to pick a direction and the squared history to judge the size of a typical slope. One statistic cannot answer both questions."),
            p(f"Take just one cell in the [weight matrix](02-vectors-matrices.html#weights). It receives one gradient per update after the batch has been combined. Adam keeps a running average of that gradient and another of its square. Each stored weight has its own pair. For a {paper.TABLE3_BASE['d_model']} × {paper.TABLE3_BASE['d_model']} matrix, that's {2*paper.TABLE3_BASE['d_model']**2:,} history entries in addition to the weights. A larger batch changes the gradient estimate, not the number of histories."),
            eq(r"m_t = \beta_1 m_{t-1} + (1-\beta_1)\, g_t \qquad v_t = \beta_2 v_{t-1} + (1-\beta_2)\, g_t^2", None,
               r"$g_t$ is the gradient at step $t$. $m$ is a running average of gradients (momentum: which way, on average?); $v$ is a running average of squared gradients (how big, usually?)."),
            eq(r"\hat m_t = \frac{m_t}{1-\beta_1^t}, \quad \hat v_t = \frac{v_t}{1-\beta_2^t}, \qquad \theta_t = \theta_{t-1} - \text{lr} \cdot \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon}", None,
               r"Both averages start at 0, so early on they are too small; dividing by $1 - \beta^t$ corrects that (bias correction). The step is roughly lr in size whatever the scale of the gradient: steep and flat directions get similar progress."),
            table(
                ["Setting", "Paper", "Common default", "Effect"],
                [
                    ["$\\beta_1$", "0.9", "0.9", "momentum memory: about the last 10 steps"],
                    ["$\\beta_2$", "**0.98**", "0.999", "shorter memory for gradient sizes: adapts faster when they change"],
                    ["$\\epsilon$", "$10^{-9}$", "$10^{-8}$", "tiny constant avoiding division by zero"],
                ],
            ),
            figure(line_chart([
                {"label": "SGD (lr 0.18)", "points": [(a, b) for a, b, _ in c["path_sgd"]], "color": "coral", "markers": True},
                {"label": "momentum (lr 0.05, μ 0.9)", "points": [(a, b) for a, b, _ in c["path_momentum"]], "color": "purple", "markers": True},
                {"label": "Adam (lr 0.1, paper's β and ε)", "points": [(a, b) for a, b, _ in c["path_adam"]], "color": "teal", "markers": True},
            ], "Forty steps on the valley f(x, y) = 5x² + 0.5y², starting at (1, 1)", x_label="x (steep direction)", y_label="y (flat direction)", legend="bottom-left", h=380),
                "SGD bounces across the steep x-direction and creeps along the flat y-direction. Adam moves both coordinates at a similar pace. Trajectories from the Rust crate; PyTorch's `torch.optim` gives the same points to 10⁻¹⁶."),
            p("**The first step of each, worked.** The valley's gradient is (10x, y): ten times steeper across x than along y. From (1, 1) it is (10, 1):"),
            table(
                ["Optimizer", "First step from (1, 1)", "Lands at", "After 40 steps", "f after 40 steps"],
                first_steps(c),
                note="How to read it: SGD's step is proportional to the gradient, so it overshoots wildly in x (to −0.8) and barely moves in y. Adam divides each gradient by its own typical size, so both coordinates move by exactly lr = 0.1. Momentum is SGD with a running velocity. Checked against the crate's trajectories.",
            ),
            p("**Why Adam's first step depends mostly on the sign.** On step 1, $m_1 = 0.1 g$ and $v_1 = 0.02 g^2$; bias correction divides by $1 - 0.9 = 0.1$ and $1 - 0.98 = 0.02$, giving back exactly $g$ and $g^2$. When the gradient magnitude is large compared with the tiny constant ε, the first update has size close to the learning rate and goes against the sign of the gradient. Two parameters with gradients a million times apart, starting at 0 with lr = 0.1:"),
            table(
                ["Gradient g", "m₁ = (1 − β₁) g", "v₁ = (1 − β₂) g²", "After bias correction: m̂, v̂", "New value 0 − lr · m̂ / (√v̂ + ε)"],
                adam_rows(c),
                note="How to read it: both parameters move by 0.1, in the direction opposite to their gradient, even though one gradient is 1,000 and the other 0.001. That is Adam's per-parameter scaling in its purest form. Checked against the crate.",
            ),
            code_pair("optim.rs", "adam_step", "training.py", "optimizers"),
        ),
        section(
            "schedule", "📈 Warmup, then decay", "Equation 3, also known as the “Noam” schedule",
            p("Adam adjusts how strongly different weights respond to their gradients. There's still one control for the whole update. **How far should we move today?** Early on, Adam has very little history. Later, a large jump can undo a useful adjustment. The authors made that overall step size change as training progressed."),
            p("The learning rate is the step size of gradient descent (Chapter 03). The paper's equation 3 turns the number of updates so far into the learning rate for the next update."),
            p("The formula uses two different counters. The model width is fixed for the run and sets an overall scale. The step number counts weight updates, even when an update includes thousands of tokens. The authors chose how many updates to spend warming up. Watch where the growing term crosses the shrinking one."),
            eq(r"\text{lrate} = d_{\text{model}}^{-0.5} \cdot \min\!\left(\text{step\_num}^{-0.5},\; \text{step\_num} \cdot \text{warmup\_steps}^{-1.5}\right)", "(3)"),
            p(r"Read the min as two regimes. While step_num < warmup_steps (4,000), the second term is smaller: the rate **grows linearly**. After that, the first term takes over: the rate **decays like** $1/\sqrt{\text{step\_num}}$. The peak is at step 4,000. The $d_{\text{model}}^{-0.5}$ factor gives wider models smaller rates."),
            figure(line_chart([
                {"label": "base, d_model = 512", "points": c["lr_base"], "color": "teal"},
                {"label": "big, d_model = 1024", "points": c["lr_big"], "color": "purple"},
            ], "Learning rate over training (equation 3, warmup 4,000)", x_label="training step", y_label="learning rate",
                vlines=[(4000, "warmup ends", "#b83d50")], x_fmt=lambda v: f"{v / 1000:g}K", y_fmt=lambda v: f"{v * 1e4:g}e-4"),
                f"Peak learning rate {c['peak_base']:.2e} (base) and {c['peak_big']:.2e} (big). This schedule ships in tensor2tensor as “noam”, after co-author Noam Shazeer."),
            table(
                ["Step", "step^−0.5", "step × 4000^−1.5", "Which term is smaller", "× 512^−0.5 = learning rate"],
                schedule_rows(c),
                note="How to read a row: equation 3 takes the smaller of the two middle columns and multiplies it by 512^−0.5 ≈ 0.0442. Before step 4,000 the linear term is smaller (warming up); after it the inverse square root is (decaying); at step 4,000 they are equal. Every row was re-derived here and checked against the crate.",
            ),
            p(f"**A restart bug you can spot in these numbers.** Imagine restoring the weights at the peak but accidentally resetting the schedule to its first step. The learning rate would be {c['peak_base']/c['lr_at'][0][1]:,.0f} times smaller. Loading trained weights into the matching architecture is enough to make predictions with the same tokenizer. To continue the optimisation, also restore the update count and Adam's running estimates."),
            code_pair("schedule.rs", "transformer_lr", "training.py", "transformer_lr"),
            callout("🤔 Why warm up?", "At the start the weights are random and Adam's running averages are based on very few gradients, so its step sizes are unreliable; big steps then can push a Post-LN Transformer into a bad region it never recovers from. A slow start lets things settle. Later research (Xiong et al. 2020) tied the need for warmup to the Post-LN placement of LayerNorm (Chapter 11)."),
        ),
        section(
            "regularization", "🛡️ Regularization", "§5.4: dropout and label smoothing",
            p("A translator can get extremely good at reproducing the exact sentences it trained on. We'd rather it handle a sentence it has never seen. Chapter 11 made some clues temporarily unavailable. Now try changing what counts as a perfect answer. Should the model be pushed to put every last bit of probability on the single wording in the training file?"),
            p("Recap of dropout (Chapter 11): $P_{drop} = 0.1$ on every sub-layer output and on the embedding-plus-position sums. The second ingredient is new: **label smoothing** (Szegedy et al. 2016, reference [36])."),
            p(r"Normally the training target is one-hot: probability 1 on the correct next token. Label smoothing moves a little probability, $\epsilon_{ls} = 0.1$, from the correct token and spreads it over the whole vocabulary. The model is then rewarded for being confident, but not **infinitely** confident."),
            eq(r"q'(k) = (1 - \epsilon_{ls})\,\mathbb{1}[k = y] + \frac{\epsilon_{ls}}{K}", None, r"$K$ is the vocabulary size, $y$ the correct token. With $K = 5$ and $\epsilon_{ls} = 0.1$: 0.92 on the right token, 0.02 on each other one."),
            figure(bar_chart([(f"token {i}{' ✔' if i == 2 else ''}", v, "#006f69" if i == 2 else "#9fd9d1") for i, v in enumerate(c["smoothed_targets"])],
                             "Smoothed target, vocabulary of 5, correct token 2", w=620, h=280, y_label="target probability", digits=2),
                   "The training target with ε_ls = 0.1."),
            table(
                ["Prediction", "Logits", "p(correct)", "Loss vs one-hot target", "Loss vs smoothed target"],
                [[r["name"], "(" + ", ".join(f"{v:.2f}" for v in r["logits"]) + ")", f"{r['p_target']:.3f}", f"{r['hard_loss']:.4f}", f"{r['smoothed_loss']:.4f}"] for r in c["smoothing_losses"]],
                note=f"With one-hot targets, more confidence is always better. With smoothing, the best prediction puts exactly 0.92 on the right token (a logit gap of ln 46 ≈ {c['smoothed_gap']:.2f}), and the very confident prediction is penalised.",
            ),
            p(f"**Why the very confident prediction is penalised, token by token.** The smoothed loss is the cross-entropy against the smoothed target: Σ q'(k) · (−ln p(k)). For the logits ({', '.join(f'{v:g}' for v in sm_r['logits'])}):"),
            table(
                ["Token", "Target q'(k)", "Prediction p(k)", "−ln p(k)", "q'(k) × (−ln p(k))"],
                sm_rows,
                note=f"How to read it: the right token costs almost nothing, but each wrong token, given a probability of about 0.00005, costs about 10 nats, and the target insists on 0.02 of it. Four of them add up to the {sm_r['smoothed_loss']:.2f}. Re-derived and checked against the crate.",
            ),
            p(f"**Where ln 46 comes from.** Cross-entropy against a target is smallest when the prediction equals the target. So the best prediction puts 0.92 on the right token and 0.02 on each other one. Softmax probabilities are in the ratio $e^{{\\text{{logit gap}}}}$ (Chapter 04), so the gap must be ln(0.92 / 0.02) = ln 46 = {c['smoothed_gap']:.3f}, exactly the “calibrated” row of the table above."),
            p("**Which prediction would the optimiser prefer?** Hold the two predictions fixed and change only the target used to grade them. The smaller loss wins."),
            table(
                ["Correct token probability", "Loss without smoothing", "Loss with smoothing"],
                [[f"{r['p_target']:.2%}", f"{r['hard_loss']:.4f}", f"{r['smoothed_loss']:.4f}"] for r in (confident, calibrated)],
                note="Read down each loss column separately. The nearly certain answer wins without smoothing. With smoothing, giving almost no probability to the alternatives becomes expensive. Both predictions would still pick the same next token.",
            ) | {"minWidth": 320},
            code_pair("label_smoothing.rs", "smoothed_targets", "training.py", "label_smoothing"),
            callout("⚖️ Two conventions, same idea", f"The paper only says ε_ls = 0.1. The demo above (and PyTorch) spreads ε over **all** K tokens, so the target gets 1 − ε + ε/K = 0.92. The authors' own tensor2tensor code puts exactly 1 − ε = 0.9 on the target and ε/(K − 1) = 0.025 on each other token (for K = 5), so its best logit gap is ln 36 ≈ {math.log(36):.2f} instead of ln 46 ≈ {math.log(46):.2f}. With a 37,000-token vocabulary the two are practically identical."),
            quote("§5.4", "Label Smoothing: During training, we employed label smoothing of value ϵls = 0.1 [36]. This hurts perplexity, as the model learns to be more unsure, but improves accuracy and BLEU score."),
            table(
                ["Table 3 row", "ε_ls", "PPL (dev)", "BLEU (dev)"],
                [["base", "0.1", "4.92", "25.8"]] + [[r[0], str(r[1]["eps_ls"]), f"{r[2]:.2f}", f"{r[3]:.1f}"] for r in rows_d if "eps_ls" in r[1]],
                note="For this experiment, removing smoothing helps the probabilities assigned to the reference tokens on average but hurts phrase overlap in the generated translations. The two columns measure different outcomes. This is an observed trade-off, not a promise for every model.",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Optimizers, schedules and regularizers",
            p("Suppose a training run goes wrong. The updates may point in unhelpful directions, the steps may be too large, or the model may improve only on examples it has seen. Those are different problems. The three comparisons below show which part of the recipe you could change for each."),
            menu([
                ("SGD", "Step against the gradient.", "Classic; still common in vision.", False),
                ("SGD + momentum", "Keep a running velocity.", "ResNets.", False),
                ("AdaGrad / RMSProp", "Per-parameter step sizes from squared gradients.", "Earlier NLP; RMSProp in RL.", False),
                ("Adam", "Momentum + RMSProp + bias correction.", "This paper (β₂ = 0.98, ε = 10⁻⁹).", True),
                ("AdamW", "Adam with weight decay applied separately (Loshchilov and Hutter 2017).", "Standard for LLM training today.", "came later"),
                ("Adafactor", "Memory-light Adam variant (Shazeer and Stern 2018).", "T5, PaLM.", "came later"),
            ], heading="Optimizers"),
            menu([
                ("Constant", "Same rate throughout.", "Quick experiments.", False),
                ("Step decay", "Drop the rate by a factor at fixed epochs.", "Image classifiers.", False),
                ("Linear warmup + inverse square root", "Equation 3.", "This paper (“noam”).", True),
                ("Linear warmup + cosine decay", "Warm up, then follow a half cosine down.", "GPT-3, LLaMA.", "came later"),
                ("Warmup-stable-decay", "Warm up, hold, then decay quickly at the end.", "Several 2024 LLMs.", "came later"),
            ], heading="Learning-rate schedules"),
            menu([
                ("Dropout", "Randomly zero activations.", "This paper (residual dropout).", True),
                ("Label smoothing", "Soften the one-hot target.", "This paper (ε = 0.1).", True),
                ("Weight decay", "Pull weights toward zero.", "AdamW; most LLMs.", False),
                ("Checkpoint averaging", "Average the last few saved weight snapshots.", "This paper, §6.1 (Chapter 16).", True),
                ("Early stopping", "Stop when dev quality stops improving.", "Everywhere.", False),
            ], heading="Regularizers", note="The paper announces “three types of regularization” under two headings; Chapter 18 discusses how the count might work."),
        ),
        section(
            "quiz", "❓ Quick check", "Training",
            quiz(
                ("At what step does equation 3 peak, and with what value for the base model?", f"At step = warmup_steps = 4,000: 1/√(512 × 4000) ≈ {c['peak_base']:.2e}."),
                ("Why does Adam's first step have size ≈ lr regardless of the gradient?", "After bias correction, m̂ = g and v̂ = g² on step 1, so the step is lr · g/|g| = lr · sign(g) (up to ε)."),
                ("Label smoothing made perplexity worse but BLEU better. Why is that not a contradiction?", "Perplexity measures confidence in the reference token; smoothing deliberately keeps the model a bit unsure, so perplexity rises. BLEU measures translation quality, which improves because the model generalises better."),
                ("Why batch by approximate length?", "Sentences in a batch are padded to the longest one; similar lengths mean little padding and little wasted computation."),
            ),
        ),
    ]
    return course.chapter_page(
        "15-training",
        paint="data, Adam, warmup, smoothing",
        lede="A model that can run still needs to learn. Follow one batch of translations from the training files to a change in the weights, then see how the authors tried to make that change useful on new sentences. 🏋️",
        learn=[
            "explain the batching and hardware setup and the tokens seen",
            "write Adam's update and say what β₁, β₂, ε do",
            "draw equation 3's schedule and explain label smoothing's effect on Table 3",
        ],
        sections=sections,
        joke="Warmup: also recommended before running, lifting, and asking an LLM to do your taxes. 🏃",
    )
