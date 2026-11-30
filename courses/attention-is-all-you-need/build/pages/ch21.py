"""Chapter 21: inference at scale: prefill and decode, KV cache, GQA memory, long context, FlashAttention,
sampling, speculative decoding, quantization, prompt caching."""

from lib import course
from lib.core import bullets, callout, code_pair, code_rust, eq, figure, figures, menu, p, quiz, quote, section, steps, table
from lib.svg import Svg, bar_chart, heatmap


def phases() -> str:
    s = Svg(1000, 230, "Serving an LLM: one parallel prefill pass over the prompt, then one decode pass per new token")
    s.text(220, 24, "⚡ prefill: the whole prompt in one pass (like training)", 14, "purple", weight=800)
    for i in range(6):
        s.box(30 + i * 66, 50, 58, 34, f"p{i + 1}", "purple_soft", "purple", 12)
    s.text(220, 108, "all prompt tokens in parallel: compute-bound, fast per token", 12, "muted", italic=True)
    s.text(720, 24, "🐢 decode: one token per pass", 14, "teal", weight=800)
    for i in range(5):
        x = 520 + i * 90
        s.box(x, 50, 70, 34, f"t{i + 1}", "teal_soft", "teal", 12)
        if i:
            s.arrow(x - 20, 67, x - 2, 67, "teal", 1.8)
    s.text(720, 108, "sequential: each step reads all weights + the KV cache: memory-bound", 12, "muted", italic=True)
    s.rect(30, 140, 940, 70, "yellow_soft", "yellow", 12, 1.5)
    s.text(500, 165, "“time to first token” ≈ prefill; “tokens per second” ≈ decode speed", 14, "ink", weight=800)
    s.text(500, 190, "the KV cache built during prefill is reused and extended at every decode step", 13, "muted")
    return s.render()


def cache_fig() -> str:
    s = Svg(1000, 250, "The KV cache grows by one row per generated token")
    for step in range(4):
        y = 20 + step * 56
        s.text(20, y + 18, f"step {step + 1}", 13, "purple", anchor="start", weight=800)
        for j in range(step + 1):
            new = j == step
            s.box(110 + j * 80, y, 70, 36, f"k{j + 1}, v{j + 1}", "teal_soft" if new else "gray_soft", "teal" if new else "line", 12)
        s.arrow(110 + (step + 1) * 80 + 6, y + 18, 110 + (step + 1) * 80 + 60, y + 18, "coral", 2)
        s.box(110 + (step + 1) * 80 + 64, y, 120, 36, f"q{step + 1} attends", "coral_soft", "coral", 12)
    s.text(780, 120, "new token: compute only its q, k, v", 13, "teal", anchor="start", weight=800)
    s.text(780, 140, "earlier keys and values: read from the cache", 13, "muted", anchor="start")
    return s.render()


def tiles() -> str:
    s = Svg(1000, 260, "FlashAttention computes the attention grid tile by tile in fast on-chip memory")
    s.text(160, 22, "naive: write the whole n × n grid to GPU memory", 13, "coral", weight=800)
    s.rect(40, 40, 240, 200, "coral_soft", "coral", 6, 1.6)
    s.text(160, 140, "n × n scores", 15, "coral", weight=800)
    s.text(160, 162, "(1 GiB per layer at 4K tokens, 32 heads, fp16)", 11, "muted")
    s.text(640, 22, "tiled: stream blocks of Q, K, V; keep a running softmax", 13, "teal", weight=800)
    for i in range(5):
        for j in range(5):
            on = (i, j) == (2, 1)
            s.rect(440 + j * 40, 40 + i * 40, 36, 36, "teal" if on else "teal_soft", "teal", 4, 1)
    s.arrow(650, 140, 740, 140, "ink", 2)
    s.box(740, 110, 220, 60, "one tile in SRAM", "yellow_soft", "yellow", 14, sub="exact same result, far less memory traffic")
    return s.render()


def spec_fig() -> str:
    s = Svg(1000, 220, "Speculative decoding: a small model drafts, the big model checks several tokens in one pass")
    s.box(30, 40, 200, 50, "small draft model", "orange_soft", "orange", 14, sub="fast, guesses 4 tokens")
    for i, (w, ok) in enumerate([("the", True), ("cat", True), ("sat", True), ("up", False)]):
        s.box(270 + i * 90, 47, 76, 36, w, "teal_soft" if ok else "coral_soft", "teal" if ok else "coral", 13)
    s.arrow(630, 65, 700, 65, "ink", 2)
    s.box(700, 40, 270, 50, "big model: one parallel pass", "purple_soft", "purple", 14, sub="accepts 3, replaces “up” with “down”")
    s.text(500, 140, "3 accepted + 1 replaced = 4 tokens from one big-model pass over 4 positions", 14, "ink", weight=800)
    s.text(500, 166, "a probabilistic acceptance rule keeps the output distribution exactly that of the big model", 12, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch21"]
    kv = c["kv_cache_gib"]
    cost = c["projection_cost_d4096"]
    att_mem = c["attention_matrix_gib_32_heads_fp16"]
    vocab = ["A", "B", "C", "D", "E"]
    bytes_per = [("fp32", 4), ("bf16 / fp16", 2), ("int8", 1), ("int4", 0.5)]
    sections = [
        section(
            "phases", "⚡ Two phases", "Prefill, then decode",
            figure(phases(), "Training processes whole sequences in parallel (Chapter 10). Generation can only do that for the prompt; after that it is one token at a time (Chapter 01)."),
            p("The paper's training was massively parallel; its inference (Chapter 16) was a sequential beam search over short sentences. For a chatbot with long prompts and long answers, inference becomes the expensive part, and the paper's Table 1 cost model explains most of the tricks below."),
        ),
        section(
            "kv", "🗄️ The KV cache", "Never recompute the past",
            p(
                "At decode step t, the new token's query must attend to the keys and values of **all** previous tokens. Those keys and values never change (the causal mask means earlier tokens never see later ones). So store them: the **KV cache**. Each step computes q, k, v for the new token only, appends k and v to the cache, and attends over it.",
            ),
            figure(cache_fig(), "Each step adds one key-value row; the new query reads the whole cache. No mask needed: the cache holds only the current token and earlier ones."),
            p(f"Correctness check from the crate: feeding five given input vectors one at a time through cached attention gives the same outputs as full causal attention over all five at once (single head; maximum difference {c['max_diff']:.1e}; PyTorch agrees). A real generator would produce each next input itself; the attention arithmetic is the same."),
            code_pair("kv_cache.rs", "attend_next", "modern.py", "kv_cache"),
            table(
                ["Tokens generated (d = 4,096)", "K, V projection work without a cache", "with a cache", "saving"],
                [[f"{r['n']:,}", f"{r['without_cache']:.2e}", f"{r['with_cache']:.2e}", f"{r['without_cache'] / r['with_cache']:,.0f}×"] for r in cost],
                note="Without a cache, step t re-projects all t tokens: quadratic total work. With it, each token is projected once: linear.",
            ),
        ),
        section(
            "kv-memory", "💾 The price: memory", "Why GQA and MQA exist",
            eq(r"\text{KV bytes} = 2 \times \text{layers} \times \text{KV heads} \times d_{\text{head}} \times \text{tokens} \times \text{bytes per number}"),
            table(
                ["Context length", "MHA: 32 KV heads", "GQA: 8 KV heads", "MQA: 1 KV head"],
                [[f"{r['tokens']:,.0f} tokens", f"{r['mha_32_heads_gib']:g} GiB", f"{r['gqa_8_heads_gib']:g} GiB", f"{r['mqa_1_head_gib']:g} GiB"] for r in kv],
                note="A 7B-class configuration: 32 layers, head width 128, 16-bit numbers, one sequence. Multiply by the number of concurrent users. The model weights themselves are about 13 GiB in 16-bit.",
            ),
            figure(bar_chart([("MHA (32)", kv[1]["mha_32_heads_gib"], "#b83d50"), ("GQA (8)", kv[1]["gqa_8_heads_gib"], "#6340a7"), ("MQA (1)", kv[1]["mqa_1_head_gib"], "#006f69")],
                             "KV cache for one 32K-token conversation", w=600, h=300, y_label="GiB", digits=2),
                   "Sharing key and value heads across query heads (Chapter 09's bigger menu) cuts the cache 4× (GQA-8) or 32× (MQA), at a small quality cost. That is why nearly every recent LLM uses GQA."),
            code_rust("kv_cache.rs", "kv_bytes"),
        ),
        section(
            "long", "📜 Long context", "Table 1's n² comes back",
            p("Long prompts hit three limits. **Compute**: prefill attention costs $O(n^2 d)$ (Chapter 14). **Memory**: the KV cache grows linearly (above). **Position range**: the positional scheme was trained up to some length; beyond it quality degrades (Chapter 12). Naively, the attention score grid alone needs:"),
            table(
                ["Tokens", "n × n scores, 32 heads, 16-bit, one layer"],
                [[f"{n:,.0f}", f"{g:,.1f} GiB"] for n, g in att_mem],
            ),
            figure(tiles(), "FlashAttention (Dao et al. 2022) never stores the full grid: it walks over tiles of K and V, keeping a running max and sum for the softmax, so it computes the same math as equation 1 (up to floating-point rounding) with a fraction of the memory traffic."),
            bullets(
                "**FlashAttention**: exact attention, tiled to live in fast on-chip memory. One of the backends PyTorch's `F.scaled_dot_product_attention` can choose on modern GPUs, depending on data type and shapes.",
                "**Sliding-window attention**: each token attends to the last few thousand tokens only, the “restricted self-attention” the paper proposed in §4.",
                "**RoPE scaling** (position interpolation, YaRN, ...): stretch RoPE's rotation frequencies so a model trained on 8K positions can handle 128K, plus some extra training.",
                "**Paged attention** (vLLM): store the KV cache in fixed-size pages like virtual memory, so many conversations share GPU memory with little waste (at most one partly filled page per sequence).",
            ),
        ),
        section(
            "sampling", "🎲 Sampling", "Why chat models are not deterministic",
            p(r"Translation wants the single best output (beam search, Chapter 16). Chat wants natural, varied text, so the next token is **sampled** from the predicted distribution, usually after reshaping it:"),
            figures(
                (bar_chart(list(zip(vocab, c["probs"], ["#6340a7"] * 5)), "softmax(logits)", w=300, h=240, digits=2), "Original distribution from logits (2, 1, 0.5, 0.2, −1)."),
                (bar_chart(list(zip(vocab, c["temperatures"][0]["p"], ["#b83d50"] * 5)), "temperature 0.5", w=300, h=240, digits=2), "T = 0.5: sharper (Chapter 04)."),
                (bar_chart(list(zip(vocab, c["temperatures"][2]["p"], ["#a34f12"] * 5)), "temperature 1.5", w=300, h=240, digits=2), "T = 1.5: flatter, more adventurous."),
            ),
            figures(
                (bar_chart(list(zip(vocab, c["top_k2"], ["#006f69"] * 5)), "top-k, k = 2", w=300, h=240, digits=2), "Top-k: keep the 2 best, renormalise."),
                (bar_chart(list(zip(vocab, c["top_p08"], ["#166744"] * 5)), "top-p, p = 0.8", w=300, h=240, digits=2), "Top-p (nucleus): keep the smallest set reaching 80%."),
            ),
            code_pair("sampling.rs", "top_p", "modern.py", "sampling",
                      note="Temperature 0 (or greedy) makes a model deterministic in principle, though floating-point and batching effects on real servers can still introduce tiny variations."),
        ),
        section(
            "speculative", "🏎️ Speculative decoding", "Guess cheaply, verify in parallel",
            figure(spec_fig(), "A small model proposes several tokens; the large model scores all of them in one parallel pass (like prefill) and accepts them one by one until the first rejection."),
            p("Decoding is slow because each big-model step does a full pass for one token. Checking k drafted tokens takes one big-model forward pass over k positions, because checking is parallel (Chapter 10's teacher-forcing trick, reused at inference). Each drafted token x is accepted with probability min(1, p(x)/q(x)), where p is the big model's probability and q the draft's; at the first rejection a replacement is sampled from the leftover probability mass, and if every draft passes, one bonus token comes for free. This rule (Leviathan et al. 2023; Chen et al. 2023) keeps the output distribution exactly that of the big model. With greedy decoding it reduces to “keep drafts while they match the big model's top choice”. Speedups of about 2 to 3× are commonly reported, depending on the draft model, batch size and hardware."),
        ),
        section(
            "quant", "🗜️ Quantization", "Fewer bits per number",
            table(
                ["Number format", "Bytes per parameter", "7B model weights"],
                [[name, f"{b:g}", f"{7e9 * b / 2 ** 30:,.1f} GiB"] for name, b in bytes_per],
                note="The paper priced its training with single-precision (32-bit) GPU throughput. Models are now usually trained in bf16 and often served in 8 or 4 bits, with careful methods (GPTQ, AWQ, ...) to limit the quality loss. When decoding is limited by memory traffic (common at small batch sizes) and efficient low-bit kernels exist, fewer bytes per weight means more tokens per second.",
            ),
        ),
        section(
            "prompt-cache", "♻️ Prompt caching", "Why providers discount repeated prompts",
            p(
                "If many requests start with the same long prefix (a system prompt, a big document, your agent's tool definitions and skills), the KV cache for that prefix is identical every time. Serving systems keep it around and skip the prefill for the shared part. That is what “prompt caching” in LLM APIs is: the KV cache of this chapter, reused across requests. It is why cached input tokens are cheaper and faster, and why putting the stable part of a prompt first and the changing part last pays off. 💡",
            ),
            callout("🧑‍💻 For your agents and skills", "Agents resend the same instructions every turn. With prompt caching, the stable prefix (system prompt, tool schemas, long skill files) is cached and only the new turn is computed. Reordering prompts so the unchanging part comes first is a free speed-up and cost cut."),
        ),
        section(
            "menu", "🧭 The bigger menu", "The inference toolbox",
            menu([
                ("KV cache", "Store past keys and values.", "Every autoregressive Transformer server.", "implicit in the decoder design"),
                ("MQA / GQA / MLA", "Fewer or compressed key-value heads.", "PaLM, LLaMA 2/3, Mistral, DeepSeek.", "came later"),
                ("FlashAttention", "Tiled exact attention.", "PyTorch SDPA, most stacks since 2022.", "came later"),
                ("Paged attention", "KV cache in pages; continuous batching.", "vLLM and others.", "came later"),
                ("Quantization", "8-bit and 4-bit weights and caches.", "Local and cloud serving.", "came later"),
                ("Speculative decoding", "Draft and verify.", "Many production servers.", "came later"),
                ("Prompt caching", "Reuse a shared prefix's KV cache across requests.", "LLM APIs.", "came later"),
            ], heading="Speed and memory"),
            menu([
                ("Beam search", "Keep the k best hypotheses.", "This paper; translation.", True),
                ("Greedy", "Argmax every step.", "Deterministic settings.", "beam size 1"),
                ("Temperature sampling", "Sample from softmax(z/T).", "An older idea; the norm for chat models.", False),
                ("Top-k / top-p", "Truncate the tail, then sample.", "GPT-2 onward.", "came later"),
            ], heading="Choosing the next token"),
        ),
        section(
            "quiz", "❓ Quick check", "Inference",
            quiz(
                ("Why can the KV cache be reused across decode steps?", "Because of the causal mask, earlier tokens never attend to later ones, so their keys and values never change once computed."),
                ("A 7B-class model with MHA needs 16 GiB of KV cache for a 32K-token conversation. What would GQA with 8 KV heads need?", "A quarter of that: 4 GiB (32 query heads share 8 key-value heads)."),
                ("Does FlashAttention change the model's output?", "Mathematically no: it computes equation 1, just in tiles that avoid writing the n × n grid to slow memory. Only floating-point rounding can differ, in the last bits."),
                ("Why are cached prompt tokens cheaper in LLM APIs?", "Their keys and values were already computed for a previous request with the same prefix, so the server skips most of the prefill work for them."),
            ),
        ),
    ]
    return course.chapter_page(
        "21-inference-at-scale",
        paint="KV cache, long context, sampling",
        lede="Beyond the paper, part 3: what it takes to serve these models. Prefill versus decode, the KV cache and its memory bill, why grouped-query attention exists, how FlashAttention tames the n² grid, sampling, speculative decoding, quantization, and the prompt caching your agents already benefit from. ⚡",
        learn=[
            "explain prefill versus decode and why decoding is memory-bound",
            "implement a KV cache and compute its size for MHA, GQA and MQA",
            "explain FlashAttention, sampling, speculative decoding, quantization and prompt caching",
        ],
        sections=sections,
        joke="KV cache: the model's way of saying “as I mentioned earlier” without actually re-reading everything. 🗄️",
    )
