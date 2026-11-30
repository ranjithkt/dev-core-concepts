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


def build(N) -> dict:
    c = N["ch15"]
    rows_d = paper.table3_rows("(D)")
    sections = [
        section(
            "data", "📦 Data and batching", "§5.1: what went in, and how it was grouped",
            stats(
                ("4.5M", "English-German sentence pairs", "WMT 2014"),
                ("36M", "English-French sentences", "WMT 2014"),
                ("~37K", "shared BPE tokens (EN-DE)", "32K word-pieces for EN-FR"),
                ("25K + 25K", "source + target tokens per batch", "≈ a few hundred sentence pairs"),
            ),
            figure(batching(), "Grouping sentences by approximate length before batching keeps the padding (grey) small, so the GPUs spend their time on real tokens."),
            quote("§5.1", "Sentence pairs were batched together by approximate sequence length. Each training batch contained a set of sentence pairs containing approximately 25000 source tokens and 25000 target tokens."),
            p(f"Batches are measured in **tokens**, not sentences, so each step does a similar amount of work. Over 100,000 steps the base model sees about {c['tokens_base']:.1e} target tokens; the big model, over 300,000 steps, about {c['tokens_big']:.1e}. Today's LLMs train on trillions (Chapter 20)."),
        ),
        section(
            "hardware", "🖥️ Hardware and schedule", "§5.2: one machine, eight GPUs",
            table(
                ["Model", "GPUs", "Time per step", "Steps", "Wall clock"],
                [
                    ["base", "8 × NVIDIA P100", "≈ 0.4 s", "100,000", "12 hours"],
                    ["big", "8 × NVIDIA P100", "≈ 1.0 s", "300,000", "3.5 days"],
                ],
                note="100,000 × 0.4 s ≈ 11 hours, consistent with the paper's “12 hours”. A P100 (2016) is several generations older than today's datacenter GPUs; this was a small budget even then (Chapter 17 compares costs).",
            ),
        ),
        section(
            "adam", "🧭 The optimizer: Adam", "§5.3: a gradient step with momentum and per-parameter scaling",
            p(r"Plain gradient descent (Chapter 03) takes the same step size for every parameter. That is bad when some directions are steep and others flat: it zig-zags across the steep ones and crawls along the flat ones. **Adam** (Kingma and Ba 2015, reference [20]) keeps two running averages per parameter and uses them to adapt each step:"),
            eq(r"m_t = \beta_1 m_{t-1} + (1-\beta_1)\, g_t \qquad v_t = \beta_2 v_{t-1} + (1-\beta_2)\, g_t^2", None,
               r"$g_t$ is the gradient at step $t$. $m$ is a running average of gradients (momentum: which way, on average?); $v$ is a running average of squared gradients (how big, usually?)."),
            eq(r"\hat m_t = \frac{m_t}{1-\beta_1^t}, \quad \hat v_t = \frac{v_t}{1-\beta_2^t}, \qquad \theta_t = \theta_{t-1} - \text{lr} \cdot \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon}", None,
               r"Both averages start at 0, so early on they are too small; dividing by $1 - \beta^t$ corrects that (bias correction). The step is roughly lr in size whatever the scale of the gradient: steep and flat directions get similar progress."),
            table(
                ["Setting", "Paper", "Common default", "Effect"],
                [
                    ["$\\beta_1$", "0.9", "0.9", "momentum memory: about the last 10 steps"],
                    ["$\\beta_2$", "**0.98**", "0.999", "shorter memory for gradient sizes: adapts faster when they change"],
                    ["$\\epsilon$", "**$10^{-9}$**", "$10^{-8}$", "tiny constant avoiding division by zero"],
                ],
            ),
            figure(line_chart([
                {"label": "SGD (lr 0.18)", "points": [(a, b) for a, b, _ in c["path_sgd"]], "color": "coral", "markers": True},
                {"label": "momentum (lr 0.05, μ 0.9)", "points": [(a, b) for a, b, _ in c["path_momentum"]], "color": "purple", "markers": True},
                {"label": "Adam (lr 0.1, paper's β and ε)", "points": [(a, b) for a, b, _ in c["path_adam"]], "color": "teal", "markers": True},
            ], "Forty steps on the valley f(x, y) = 5x² + 0.5y², starting at (1, 1)", x_label="x (steep direction)", y_label="y (flat direction)", legend="bottom-left", h=380),
                "SGD bounces across the steep x-direction and creeps along the flat y-direction. Adam moves both coordinates at a similar pace. Trajectories from the Rust crate; PyTorch's `torch.optim` gives the same points to 10⁻¹⁶."),
            code_pair("optim.rs", "adam_step", "training.py", "optimizers"),
        ),
        section(
            "schedule", "📈 Warmup, then decay", "Equation 3, also known as the “Noam” schedule",
            eq(r"\text{lrate} = d_{\text{model}}^{-0.5} \cdot \min\!\left(\text{step\_num}^{-0.5},\; \text{step\_num} \cdot \text{warmup\_steps}^{-1.5}\right)", "(3)"),
            p(r"Read the min as two regimes. While step_num < warmup_steps (4,000), the second term is smaller: the rate **grows linearly**. After that, the first term takes over: the rate **decays like** $1/\sqrt{\text{step\_num}}$. The peak is at step 4,000. The $d_{\text{model}}^{-0.5}$ factor gives wider models smaller rates."),
            figure(line_chart([
                {"label": "base, d_model = 512", "points": c["lr_base"], "color": "teal"},
                {"label": "big, d_model = 1024", "points": c["lr_big"], "color": "purple"},
            ], "Learning rate over training (equation 3, warmup 4,000)", x_label="training step", y_label="learning rate",
                vlines=[(4000, "warmup ends", "#b83d50")], x_fmt=lambda v: f"{v / 1000:g}K", y_fmt=lambda v: f"{v * 1e4:g}e-4"),
                f"Peak learning rate {c['peak_base']:.2e} (base) and {c['peak_big']:.2e} (big). This schedule ships in tensor2tensor as “noam”, after co-author Noam Shazeer."),
            table(["Step", "Learning rate (base)"], [[f"{s_:,}", f"{lr:.3e}"] for s_, lr in c["lr_at"]]),
            code_pair("schedule.rs", "transformer_lr", "training.py", "transformer_lr"),
            callout("🤔 Why warm up?", "At the start the weights are random and Adam's running averages are based on very few gradients, so its step sizes are unreliable; big steps then can push a Post-LN Transformer into a bad region it never recovers from. A slow start lets things settle. Later research (Xiong et al. 2020) tied the need for warmup to the Post-LN placement of LayerNorm (Chapter 11)."),
        ),
        section(
            "regularization", "🛡️ Regularization", "§5.4: dropout and label smoothing",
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
            code_pair("label_smoothing.rs", "smoothed_targets", "training.py", "label_smoothing"),
            callout("⚖️ Two conventions, same idea", f"The paper only says ε_ls = 0.1. The demo above (and PyTorch) spreads ε over **all** K tokens, so the target gets 1 − ε + ε/K = 0.92. The authors' own tensor2tensor code puts exactly 1 − ε = 0.9 on the target and ε/(K − 1) = 0.025 on each other token (for K = 5), so its best logit gap is ln 36 ≈ {math.log(36):.2f} instead of ln 46 ≈ {math.log(46):.2f}. With a 37,000-token vocabulary the two are practically identical."),
            quote("§5.4", "Label Smoothing: During training, we employed label smoothing of value ϵls = 0.1 [36]. This hurts perplexity, as the model learns to be more unsure, but improves accuracy and BLEU score."),
            table(
                ["Table 3 row", "ε_ls", "PPL (dev)", "BLEU (dev)"],
                [["base", "0.1", "4.92", "25.8"]] + [[r[0], str(r[1]["eps_ls"]), f"{r[2]:.2f}", f"{r[3]:.1f}"] for r in rows_d if "eps_ls" in r[1]],
                note="Exactly as advertised: without smoothing the perplexity is better (4.67) but BLEU is worse (25.3). Perplexity rewards confidence; BLEU rewards good translations.",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Optimizers, schedules and regularizers",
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
        lede="How the model learned to translate: batches of 25,000 tokens, eight 2016-era GPUs, Adam with slightly unusual settings, a learning rate that warms up for 4,000 steps and then decays, and two regularizers that stop it from memorising. 🏋️",
        learn=[
            "explain the batching and hardware setup and the tokens seen",
            "write Adam's update and say what β₁, β₂, ε do",
            "draw equation 3's schedule and explain label smoothing's effect on Table 3",
        ],
        sections=sections,
        joke="Warmup: also recommended before running, lifting, and asking an LLM to do your taxes. 🏃",
    )
