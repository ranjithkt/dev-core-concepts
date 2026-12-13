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
    for r in models:
        assert abs(6 * r["params"] * r["tokens"] - r["flops"]) < 1e6
    for r in splits:
        assert abs(math.sqrt(r["compute"] / 120) - r["params"]) < 1e-3 * r["params"] and abs(20 * r["params"] - r["tokens"]) < 1e-3 * r["tokens"]
    shared, expert, n_exp, k = 1e9, 5e9, 8, 2
    assert shared + n_exp * expert == c["moe_total"] and shared + k * expert == c["moe_active"]
    scores = [0.1, -0.5, 2.0, 0.3, -1.0, 1.5, 0.0, -0.2]  # an illustrative router output for one token
    ex = [math.exp(z) for z in scores]
    probs = [e / sum(ex) for e in ex]
    top = sorted(range(len(probs)), key=lambda i: -probs[i])[:k]
    gates = {i: probs[i] / sum(probs[j] for j in top) for i in top}
    p100 = 9.5e12
    big_n, bytes_per = 70e9, 16
    mid = splits[1]
    sections = [
        section(
            "growth", "🚀 From 65 million to hundreds of billions", "The same architecture, scaled up by a factor of thousands",
            p("We just compared the parts inside two models. Now imagine scaling up the same design. A parameter count tells you how many numbers you need to store. It can't tell you how often training will use them. Follow both the model size and the amount of text through the table."),
            p("The paper's larger model (the one it calls “big”, behind its best results) had 213 million parameters and trained for 3.5 days on 8 GPUs. Three years later GPT-3 had 175 billion. The architecture barely changed (Chapter 19); what changed was scale: parameters, data and compute, all growing together."),
            p("**A change of notation.** In the 2017 architecture, N counted layers. In this training-cost estimate, N counts learned parameters and D counts training tokens, including repeated visits. The last column uses an estimate of six arithmetic operations for one parameter on one token. We'll derive that factor next. These estimates let us compare the arithmetic. Timing a real run also requires hardware and utilisation data."),
            table(
                ["Model", "Parameters", "Training tokens", "Tokens per parameter", "Training compute ≈ 6ND (FLOPs)"],
                [[r["model"], f"{r['params']:.3g}", f"{r['tokens']:.3g}", f"{r['tokens_per_param']:.1f}", f"{r['flops']:.2e}"] for r in models],
                note=f"How to read it: the last column is 6 × the second × the third (next section), re-checked here for every row. Public figures from each model's paper. GPT-3 used about {c['gpt3_over_base']:,.0f} times the training compute of the paper's base model. For the 2017 row, tokens = 100,000 steps × 50,000 source and target tokens per batch.",
            ),
            p(f"**What those FLOPs mean in GPU time.** At the paper's assumed 9.5 TFLOPS per P100, GPT-3's {models[1]['flops']:.2e} FLOPs would take {models[1]['flops'] / p100 / 3600 / 24 / 365:,.0f} GPU-years; the 2017 base model's {models[0]['flops']:.2e} take {models[0]['flops'] / p100 / 3600:,.0f} GPU-hours. Newer GPUs are much faster, but the gap is why frontier training runs use thousands of them at once (see the section on training on thousands of GPUs below)."),
            figure(bar_chart([(r["model"].split(" (")[0], r["flops"], col) for r, col in zip(models, ["#6340a7", "#b83d50", "#006f69", "#a34f12"])],
                             "Training compute (FLOPs, log scale)", w=760, h=320, y_label="FLOPs", log=True, y_fmt=lambda v: f"{v:.1e}"),
                   f"From the 2017 base model to GPT-3 is a factor of about {models[1]['flops'] / models[0]['flops']:,.0f}; the next two bars differ by only {models[2]['flops'] / models[1]['flops']:.1f}× and {models[3]['flops'] / models[2]['flops']:.1f}×. Log scale, or the 2017 bar would be invisible."),
        ),
        section(
            "six-nd", "🧮 The 6ND rule", "How to estimate a training bill on a napkin",
            p(
                "Where did the last column of that table come from? Suppose you're comparing two proposed training runs. One uses twice as many parameters but trains on half as many tokens. **Which run needs more arithmetic?** You'd like an estimate before someone books a datacentre. 🧾",
                "In a dense model, most weights do work for every token. Doubling the weights roughly doubles that work per token. Halving the tokens cancels the increase, so these runs come out about even. To estimate the total, multiply the number of weights by the number of tokens and the work one weight does for one token during training.",
            ),
            eq(r"C \approx 6 \cdot N \cdot D", None, r"$C$ = training FLOPs, $N$ = parameters, $D$ = training tokens."),
            p(
                r"Why 6? For a dense decoder, approximate the main weight matrices by one multiply-add per weight per token in the forward pass. That's 2 FLOPs per weight per token. Backpropagation (Chapter 03) costs about twice the forward pass: 4 more. Total about 6. Attention's own $n^2$ term is ignored; it is small unless contexts are very long (Chapter 14).",
                f"Rough comparison with the paper (Chapter 17): 6 × 65M × 5 billion tokens = {N['ch17']['six_nd_base']:.2e} FLOPs, versus the paper's GPU-hours estimate of 3.3e18. Same order of magnitude, but neither measures how busy the GPUs were: the paper multiplies hours by an assumed throughput, and here 6ND overcounts an encoder-decoder by treating all 65M parameters as active for every source and target token (the encoder only sees source tokens, the decoder only target tokens).",
            ),
            table(
                ["Pass", "Work for one weight w and one token", "FLOPs per weight per token"],
                [
                    ["Forward", "multiply w by its input and add to a sum (one multiply-add)", "2"],
                    ["Backward, to the input", "multiply w by the incoming gradient, to pass blame further back (Chapter 03)", "2"],
                    ["Backward, to the weight", "multiply the input by the incoming gradient, to get w's own gradient", "2"],
                    ["**Total**", "", "**6**"],
                ],
                note="How to read it: the table follows a weight in a dense matrix. The estimate neglects smaller operations such as updating the optimiser once per batch, and is less suitable for a model that activates only a subset of its weights.",
            ),
            code_pair("scaling.rs", "six_nd", "scaling.py", "flops"),
        ),
        section(
            "laws", "📉 Scaling laws", "Loss falls smoothly and predictably with scale",
            p("The last calculation left a choice open. If two runs cost roughly the same, should we train a larger model on less text or a smaller one on more? To decide, we need some evidence about how much each choice reduces prediction error. That's what the curves called **scaling laws** try to capture."),
            p(
                "Kaplan et al. (OpenAI, 2020) trained many Transformer language models of different sizes and found that test loss falls as a **power law** in model size, data and compute, over many orders of magnitude: double the compute, get a predictable improvement. That turned model building from guesswork into budgeting. 📈",
                "Hoffmann et al. (DeepMind, 2022, the “Chinchilla” paper) refined it: for a fixed compute budget, parameters and data should grow together, roughly **20 training tokens per parameter**. Many earlier giant models (GPT-3 included, 1.7 tokens per parameter) had been under-trained. Chinchilla (70B parameters, 1.4T tokens) beat much larger models with the same compute.",
            ),
            eq(r"C = 6ND, \quad D \approx 20N \;\Longrightarrow\; N \approx \sqrt{C / 120}, \quad D \approx 20\sqrt{C / 120}"),
            p(f"The derivation is one substitution: put $D = 20N$ into $C = 6ND$ to get $C = 120N^2$, then take the square root. For a budget of {mid['compute']:.0e} FLOPs: N = √({mid['compute']:.0e} / 120) ≈ {mid['params']:.2e} parameters and D = 20N ≈ {mid['tokens']:.2e} tokens, the middle row below (checked against the crate)."),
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
            "moe", "🧑‍🔬 Mixture of experts", "Can a token use just part of a larger model?",
            p("The training estimate assumed that most weights work on every token. What if the network had several feed-forward blocks to choose from but ran only a few for each token? Think of a dispatcher selecting handlers for one request. Count the handlers you installed separately from the ones you actually called."),
            p(f"What shape does the dispatcher need? Give each expert one candidate column, just as we did for words. With {n_exp} experts, one token gets {n_exp} routing scores. The router keeps {k} experts for this token. Changing how many experts run changes the work, while the number of columns still counts **all** the available experts."),
            figure(moe_fig(), "An MoE layer replaces the single FFN with many expert FFNs and a small router. Each token visits only the top-k experts, and the output is their sum weighted by the router's gate values gᵢ."),
            p("**How the router chooses**, for one token (illustrative scores): it scores all 8 experts, softmaxes the scores (Chapter 04), keeps the top 2 and rescales their two probabilities to sum to 1. Those are the gates gᵢ:"),
            table(
                ["Expert", "Router score", "Softmax probability", "Chosen?", "Gate gᵢ"],
                [[str(i + 1), f"{sc:g}", f"{pr:.3f}", "yes" if i in gates else "", f"**{gates[i]:.3f}**" if i in gates else ""] for i, (sc, pr) in enumerate(zip(scores, probs))],
                note=f"How to read it: experts {top[0] + 1} and {top[1] + 1} run on this token and their outputs are mixed {gates[top[0]]:.0%} to {gates[top[1]]:.0%}; the other six do no work at all. The figure above highlights the same two experts. Real routers also add tricks to keep the load balanced across experts.",
            ),
            p(
                f"Example: 1B shared parameters plus 8 experts of 5B each, 2 active per token: 1 + 8 × 5 = {c['moe_total'] / 1e9:.0f}B parameters stored, but only 1 + 2 × 5 = {c['moe_active'] / 1e9:.0f}B used per token, {c['moe_active'] / c['moe_total']:.0%} of the parameters active. That fraction describes which weights participate. Routing and communication also cost time.",
                "Fun connection: “MoE [32]” in the paper's Table 2 is Shazeer et al. 2017, “Outrageously large neural networks”, an RNN with mixture-of-experts layers. Noam Shazeer co-authored both papers. Later the Switch Transformer (2021), GShard, Mixtral (2023) and DeepSeek-V3 (2024) put MoE inside Transformer FFNs.",
            ),
            p(f"**Which number belongs in a memory estimate?** If the server keeps every expert resident, it must store all {c['moe_total']/1e9:.0f} billion parameters in this example even though one token uses {c['moe_active']/1e9:.0f} billion. The next token can choose a different pair. For arithmetic, count the active paths. For capacity planning, count all the weights you must keep available."),
        ),
        section(
            "parallel", "🖥️🖥️🖥️ Training on thousands of GPUs", "How one model is spread over a datacenter",
            p("Splitting the arithmetic among experts still leaves us with the problem of storing all their weights. Even a dense model can exceed a single GPU's memory before it processes a sentence. If you had more GPUs, would you divide up the input examples, the matrices or the stack of layers? The diagram shows what each choice makes the GPUs exchange."),
            figure(parallel_fig(), "Big runs combine all three, plus sharding the optimizer state (ZeRO / FSDP) and training in 16-bit (bf16) arithmetic."),
            p(f"**Turn numbers into bytes first.** Eight bits make a byte. In the following mixed-precision estimate, a 16-bit copy takes two bytes and a 32-bit copy takes four. For each parameter we budget two small entries (working weight and gradient) and three large ones (a more precise weight and Adam's two histories). That gives 2 × 2 + 3 × 4 = {bytes_per} bytes before any token data enters."),
            p(f"**Why one GPU cannot hold it.** A common accounting for training with Adam in mixed precision is about {bytes_per} bytes per parameter: 2 for the 16-bit weights, 2 for their gradients, and 12 for Adam's 32-bit master weights and two running averages. For a {big_n / 1e9:.0f}B-parameter model that is {big_n * bytes_per / 1e12:.2f} TB before a single activation is stored; an 80 GB GPU holds {80e9 / bytes_per / 1e9:.0f}B parameters' worth at most, so the state alone must be spread over at least {math.ceil(big_n * bytes_per / 80e9)} GPUs. (A standard estimate from the ZeRO paper, 2019; exact numbers vary by setup.)"),
            p(
                "The paper trained on one machine. A frontier model's weights, gradients and Adam's two running averages (Chapter 15) do not even fit on one GPU, let alone the compute. Notice how well the architecture splits: attention heads are independent (Chapter 09) and every layer is a few big matmuls, so tensor parallelism is natural. The Transformer is not only fast on one GPU, it is friendly to thousands of them. That is a big part of why it, and not an RNN, was the one that scaled.",
            ),
            p("Try the smallest possible batch. If the weights alone won't fit on one GPU, giving each GPU a different training example still leaves each one with an oversized copy. Splitting one matrix or placing different layers on different GPUs can solve that problem. It also means partial results must travel between devices. Now the cost of moving those results matters."),
        ),
        section(
            "post-training", "🎓 From pretrained model to assistant", "Pretraining, fine-tuning, preference training",
            p("Ask a text completion model “How do I reverse a list?” A plausible continuation is another question from a programming forum. You wanted an answer, preferably one that compiles. 😅 How do we teach a model that already predicts text to respond as a helpful assistant? Follow what counts as a good prediction at each stage."),
            steps(
                ("1. Pretraining", "Next-token prediction (Chapter 19) on trillions of tokens of web text, books and code. The model learns language, facts and reasoning patterns, but it only continues text; it is not yet a helpful assistant."),
                ("2. Supervised fine-tuning (SFT)", "Continue training on curated examples of prompts and good responses. Same loss (cross-entropy, Chapter 04), different data."),
                ("3. Preference training", "Teach the model which of two responses is better. RLHF (InstructGPT, 2022): train a reward model on human preferences, then optimise the language model against it with reinforcement learning (PPO). DPO (2023): a simpler loss that skips the separate reward model. Constitutional AI (Anthropic, 2022): AI feedback guided by a written set of principles."),
                ("4. Evaluation and safety testing", "Benchmarks, red-teaming, and checks before release."),
            ),
            callout("🏷️ Beyond the paper", "None of this is in the 2017 paper, which trained supervised translation models (base and big, two language pairs, many variants) and parsers, with no assistant-style post-training. It is included because it is the bridge from “Transformer” to the assistants you use. The underlying network is still the stack you have just learned."),
            p("**Use the same prompt twice.** For “How do I reverse a list?”, a demonstration supplies a complete answer to imitate. A preference example might show two correct answers and favour the one that warns about mutating the input. One teaches by showing an example. The other distinguishes between plausible replies. Passing a unit test is a separate check that neither label guarantees."),
        ),
        section(
            "menu", "🧭 The bigger menu", "What to scale, and how to post-train",
            p("A larger model and a better-behaved assistant are different goals. The first table compares ways of spending a training budget. The second asks what kind of feedback can teach the behaviour you want."),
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
