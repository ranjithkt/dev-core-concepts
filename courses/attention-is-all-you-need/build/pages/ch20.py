"""Chapter 20: scaling: compute, scaling laws, data, mixture of experts, parallel training, post-training."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, steps, table
from lib.svg import Svg, bar_chart, line_chart


def moe_fig() -> str:
    s = Svg(1000, 300, "A mixture-of-experts layer: a router sends each token to a few of many feed-forward experts")
    s.box(40, 120, 120, 50, "token x", "orange_soft", "orange", 15)
    s.arrow(160, 145, 230, 145, "ink", 2)
    s.box(230, 115, 130, 60, "router", "yellow_soft", "yellow", 15, sub="scores experts")
    for i in range(8):
        y = 20 + i * 34
        on = i in (2, 5)
        s.box(480, y, 170, 28, f"expert {i + 1} (an FFN)", "teal_soft" if on else "gray_soft", "teal" if on else "line", 12)
        if on:
            s.arrow(360, 145, 478, y + 14, "teal", 2.4)
            s.arrow(650, y + 14, 760, 145, "teal", 2.4)
    s.circle(780, 145, 20, "yellow_soft", "yellow", 2)
    s.text(780, 145, "Σ", 16, "ink", weight=800)
    s.text(780, 185, "Σ gᵢ · Eᵢ(x)", 12, "muted", weight=700)
    s.text(780, 200, "(gates from the router)", 11, "muted")
    s.arrow(800, 145, 860, 145, "ink", 2)
    s.box(860, 120, 110, 50, "output", "purple_soft", "purple", 15)
    s.text(500, 292, "all 8 experts are stored; only 2 run for this token (top-2 routing)", 12, "muted", italic=True)
    return s.render()


def parallel_fig() -> str:
    s = Svg(1000, 250, "Three ways to spread training over many GPUs")
    items = [
        ("📦 Data parallel", "every GPU holds the whole model, sees different batches, gradients are averaged", "orange"),
        ("✂️ Tensor parallel", "each matmul is split across GPUs (attention heads split naturally!)", "purple"),
        ("🏭 Pipeline parallel", "GPU 1 runs layers 1-8, GPU 2 layers 9-16, ... like an assembly line", "teal"),
    ]
    for i, (t, d, col) in enumerate(items):
        x = 20 + i * 330
        s.rect(x, 20, 310, 210, f"{col}_soft", col, 14, 1.6)
        s.text(x + 155, 46, t, 15, col, weight=800)
        for g in range(4):
            s.box(x + 20 + g * 70, 80, 60, 50, f"GPU {g + 1}", "white", col, 12)
        words = d.split(" ")
        lines, cur = [], ""
        for w_ in words:
            if len(cur) + len(w_) > 34:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        for k, ln in enumerate(lines):
            s.text(x + 155, 160 + k * 18, ln, 12, "ink")
    return s.render()


def build(N) -> dict:
    c = N["ch20"]
    models = c["models"]
    splits = c["chinchilla_splits"]
    sections = [
        section(
            "growth", "🚀 From 65 million to hundreds of billions", "The same architecture, scaled up by a factor of thousands",
            p("The paper's big model had 213 million parameters and trained for 3.5 days on 8 GPUs. Three years later GPT-3 had 175 billion. The architecture barely changed (Chapter 19); what changed was scale: parameters, data and compute, all growing together."),
            table(
                ["Model", "Parameters", "Training tokens", "Tokens per parameter", "Training compute ≈ 6ND (FLOPs)"],
                [[r["model"], f"{r['params']:.3g}", f"{r['tokens']:.3g}", f"{r['tokens_per_param']:.1f}", f"{r['flops']:.2e}"] for r in models],
                note=f"Public figures from each model's paper. GPT-3 used about {c['gpt3_over_base']:,.0f} times the training compute of the paper's base model. For the 2017 row, tokens = 100,000 steps × 50,000 source and target tokens per batch.",
            ),
            figure(bar_chart([(r["model"].split(" (")[0], r["flops"], col) for r, col in zip(models, ["#6340a7", "#b83d50", "#006f69", "#a34f12"])],
                             "Training compute (FLOPs, log scale)", w=760, h=320, y_label="FLOPs", log=True, y_fmt=lambda v: f"{v:.1e}"),
                   f"From the 2017 base model to GPT-3 is a factor of about {models[1]['flops'] / models[0]['flops']:,.0f}; the next two bars differ by only {models[2]['flops'] / models[1]['flops']:.1f}× and {models[3]['flops'] / models[2]['flops']:.1f}×. Log scale, or the 2017 bar would be invisible."),
        ),
        section(
            "six-nd", "🧮 The 6ND rule", "How to estimate a training bill on a napkin",
            eq(r"C \approx 6 \cdot N \cdot D", None, r"$C$ = training FLOPs, $N$ = parameters, $D$ = training tokens."),
            p(
                r"Why 6? For a decoder-only model, every parameter takes part in one multiply-add per token in the forward pass: 2 FLOPs per parameter per token. Backpropagation (Chapter 03) costs about twice the forward pass: 4 more. Total about 6. Attention's own $n^2$ term is ignored; it is small unless contexts are very long (Chapter 14).",
                f"Rough comparison with the paper (Chapter 17): 6 × 65M × 5 billion tokens = {N['ch17']['six_nd_base']:.2e} FLOPs, versus the paper's GPU-hours estimate of 3.3e18. Same order of magnitude, but neither measures how busy the GPUs were: the paper multiplies hours by an assumed throughput, and here 6ND overcounts an encoder-decoder by treating all 65M parameters as active for every source and target token (the encoder only sees source tokens, the decoder only target tokens).",
            ),
            code_pair("scaling.rs", "six_nd", "scaling.py", "flops"),
        ),
        section(
            "laws", "📉 Scaling laws", "Loss falls smoothly and predictably with scale",
            p(
                "Kaplan et al. (OpenAI, 2020) trained many Transformer language models of different sizes and found that test loss falls as a **power law** in model size, data and compute, over many orders of magnitude: double the compute, get a predictable improvement. That turned model building from guesswork into budgeting. 📈",
                "Hoffmann et al. (DeepMind, 2022, the “Chinchilla” paper) refined it: for a fixed compute budget, parameters and data should grow together, roughly **20 training tokens per parameter**. Many earlier giant models (GPT-3 included, 1.7 tokens per parameter) had been under-trained. Chinchilla (70B parameters, 1.4T tokens) beat much larger models with the same compute.",
            ),
            eq(r"C = 6ND, \quad D \approx 20N \;\Longrightarrow\; N \approx \sqrt{C / 120}, \quad D \approx 20\sqrt{C / 120}"),
            table(
                ["Compute budget (FLOPs)", "Compute-optimal parameters", "Compute-optimal tokens"],
                [[f"{r['compute']:.0e}", f"{r['params']:.3g}", f"{r['tokens']:.3g}"] for r in splits],
            ),
            figure(line_chart([
                {"label": "parameters N", "points": [(r["compute"], r["params"]) for r in splits], "color": "purple", "markers": True},
                {"label": "tokens D", "points": [(r["compute"], r["tokens"]) for r in splits], "color": "teal", "markers": True},
            ], "Chinchilla rule of thumb: both grow as √C", x_label="compute C (FLOPs)", y_label="count", x_log=True, y_log=True, legend="top-left"),
                "Straight lines on log-log axes: a 100× bigger budget means 10× more parameters and 10× more data."),
            callout("🧠 Why many newer small models break the rule", "The 20:1 rule minimises **training** cost for a given quality. If a model will serve billions of requests, a smaller model trained on far more data (LLaMA 3 8B: about 15 trillion tokens, roughly 1,900 per parameter) is cheaper to **run**. Training compute is paid once; inference compute is paid forever."),
        ),
        section(
            "moe", "🧑‍🔬 Mixture of experts", "More parameters without more compute per token",
            figure(moe_fig(), "An MoE layer replaces the single FFN with many expert FFNs and a small router. Each token visits only the top-k experts, and the output is their sum weighted by the router's gate values gᵢ."),
            p(
                f"Example: 1B shared parameters plus 8 experts of 5B each, 2 active per token: {c['moe_total'] / 1e9:.0f}B parameters stored, but only {c['moe_active'] / 1e9:.0f}B used per token. Knowledge capacity of a big model, compute bill of a small one (memory bill of the big one, though).",
                "Fun connection: “MoE [32]” in the paper's Table 2 is Shazeer et al. 2017, “Outrageously large neural networks”, an RNN with mixture-of-experts layers. Noam Shazeer co-authored both papers. Later the Switch Transformer (2021), GShard, Mixtral (2023) and DeepSeek-V3 (2024) put MoE inside Transformer FFNs.",
            ),
        ),
        section(
            "parallel", "🖥️🖥️🖥️ Training on thousands of GPUs", "How one model is spread over a datacenter",
            figure(parallel_fig(), "Big runs combine all three, plus sharding the optimizer state (ZeRO / FSDP) and training in 16-bit (bf16) arithmetic."),
            p(
                "The paper trained on one machine. A frontier model's weights, gradients and Adam's two running averages (Chapter 15) do not even fit on one GPU, let alone the compute. Notice how well the architecture splits: attention heads are independent (Chapter 09) and every layer is a few big matmuls, so tensor parallelism is natural. The Transformer is not only fast on one GPU, it is friendly to thousands of them. That is a big part of why it, and not an RNN, was the one that scaled.",
            ),
        ),
        section(
            "post-training", "🎓 From pretrained model to assistant", "Pretraining, fine-tuning, preference training",
            steps(
                ("1. Pretraining", "Next-token prediction (Chapter 19) on trillions of tokens of web text, books and code. The model learns language, facts and reasoning patterns, but it only continues text; it is not yet a helpful assistant."),
                ("2. Supervised fine-tuning (SFT)", "Continue training on curated examples of prompts and good responses. Same loss (cross-entropy, Chapter 04), different data."),
                ("3. Preference training", "Teach the model which of two responses is better. RLHF (InstructGPT, 2022): train a reward model on human preferences, then optimise the language model against it with reinforcement learning (PPO). DPO (2023): a simpler loss that skips the separate reward model. Constitutional AI (Anthropic, 2022): AI feedback guided by a written set of principles."),
                ("4. Evaluation and safety testing", "Benchmarks, red-teaming, and checks before release."),
            ),
            callout("🏷️ Beyond the paper", "None of this is in the 2017 paper, which trained supervised translation models (base and big, two language pairs, many variants) and parsers, with no assistant-style post-training. It is included because it is the bridge from “Transformer” to the assistants you use. The underlying network is still the stack you have just learned."),
        ),
        section(
            "menu", "🧭 The bigger menu", "What to scale, and how to post-train",
            menu([
                ("Parameters", "Wider and deeper stacks.", "From 65M (this paper) to hundreds of billions.", "65M / 213M"),
                ("Data", "More training tokens.", "From billions to tens of trillions.", "~2.5B to 7.5B target tokens"),
                ("Compute", "FLOPs = 6ND.", "From 10¹⁸ to above 10²⁵.", "3.3e18 / 2.3e19"),
                ("Context length", "Longer inputs.", "From sentences to 100K+ tokens (Chapter 21).", "sentences"),
                ("Sparsity (MoE)", "More parameters, same compute per token.", "Switch, Mixtral, DeepSeek.", "only as a rival in Table 2"),
            ], heading="Dimensions of scale"),
            menu([
                ("Supervised fine-tuning", "Learn from example responses.", "Every assistant model.", False),
                ("RLHF", "Reward model from human preferences + reinforcement learning.", "InstructGPT (2022), many chat models.", False),
                ("DPO and relatives", "Direct preference optimisation, no separate reward model.", "Many open models since 2023.", False),
                ("Constitutional AI / RLAIF", "AI-generated feedback guided by written principles.", "Anthropic (2022).", False),
            ], heading="Post-training methods", note="None of these appear in the 2017 paper; they are how its architecture became an assistant."),
        ),
        section(
            "quiz", "❓ Quick check", "Scaling",
            quiz(
                ("Estimate the training compute of a 7B-parameter model trained on 2 trillion tokens.", "6 × 7e9 × 2e12 = 8.4e22 FLOPs."),
                ("What did the Chinchilla paper change about how models are sized?", "For a fixed compute budget, parameters and training tokens should scale together (about 20 tokens per parameter); many earlier large models had too few tokens for their size."),
                ("Why train a small model on far more than 20 tokens per parameter?", "Inference cost scales with model size and is paid on every request, so a smaller, longer-trained model can be cheaper overall even if training is less compute-efficient."),
                ("What does a mixture-of-experts layer trade?", "It stores many expert FFNs (more parameters and memory) but runs only a few per token, so compute per token stays small."),
            ),
        ),
    ]
    return course.chapter_page(
        "20-scaling",
        paint="from 65 million to hundreds of billions",
        lede="Beyond the paper, part 2: what happened when people scaled the same architecture up by a factor of thousands. Napkin math for training cost, the scaling laws that made it predictable, mixture of experts, training across thousands of GPUs, and the steps that turn a pretrained model into an assistant. 🚀",
        learn=[
            "estimate training compute with C ≈ 6ND and explain the 6",
            "explain scaling laws and the Chinchilla 20-tokens-per-parameter rule, and when to break it",
            "describe MoE, parallel training and post-training (SFT, RLHF, DPO, Constitutional AI)",
        ],
        sections=sections,
        joke="Scaling laws: the rare law that engineers obey voluntarily. 📏",
    )
