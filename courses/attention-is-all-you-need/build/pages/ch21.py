"""Chapter 21: inference at scale: prefill and decode, KV cache, GQA memory, long context, FlashAttention,
sampling, speculative decoding, quantization, prompt caching."""

import math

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


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def online_softmax_rows(logits, split: int):
    """FlashAttention's running softmax on one row, in two tiles (second tile first, so the max changes)."""
    tiles = [logits[split:], logits[:split]]
    m, total, rows = float("-inf"), 0.0, []
    for k, tile in enumerate(tiles, 1):
        new_m = max(m, max(tile))
        rescale = math.exp(m - new_m) if m != float("-inf") else 0.0
        total = total * rescale + sum(math.exp(z - new_m) for z in tile)
        rows.append([str(k), ", ".join(f"{z:g}" for z in tile), f"{new_m:g}",
                     "first tile" if k == 1 else f"old sum × e^({m:g} − {new_m:g}) = × {rescale:.4f}", f"{total:.4f}"])
        m = new_m
    direct = sum(math.exp(z - max(logits)) for z in logits)
    assert close(total, direct)
    return rows, m, total


def build(N) -> dict:
    c = N["ch21"]
    kv = c["kv_cache_gib"]
    cost = c["projection_cost_d4096"]
    att_mem = c["attention_matrix_gib_32_heads_fp16"]
    vocab = ["A", "B", "C", "D", "E"]
    bytes_per = [("fp32", 4), ("bf16 / fp16", 2), ("int8", 1), ("int4", 0.5)]
    d = 4096
    for r in cost:
        n = int(r["n"])
        assert close(r["with_cache"], n * 2 * d * d, 1) and close(r["without_cache"], n * (n + 1) // 2 * 2 * d * d, 1)
    layers, heads, d_head, fp16 = 32, 32, 128, 2
    for r in kv:
        assert close(r["mha_32_heads_gib"], 2 * layers * heads * d_head * r["tokens"] * fp16 / 2 ** 30)
    for n_tok, gib in att_mem:
        assert close(gib, n_tok * n_tok * heads * fp16 / 2 ** 30)
    on_rows, on_m, on_total = online_softmax_rows(c["logits"], 2)
    assert close(math.exp(c["logits"][0] - on_m) / on_total, c["probs"][0])
    order = sorted(range(5), key=lambda i: -c["probs"][i])
    cum, acc = [], 0.0
    for i in order:
        acc += c["probs"][i]
        cum.append(acc)
    keep_k = order[:2]
    assert all(close(c["top_k2"][i], c["probs"][i] / sum(c["probs"][j] for j in keep_k)) for i in keep_k)
    n_p = next(k for k, v in enumerate(cum, 1) if v >= 0.8)
    keep_p = order[:n_p]
    assert all(close(c["top_p08"][i], c["probs"][i] / cum[n_p - 1]) for i in keep_p)
    lo, ranges = 0.0, []
    for i, pr in enumerate(c["probs"]):
        ranges.append((lo, lo + pr))
        lo += pr
    for u, pick in c["samples"]:
        assert ranges[int(pick)][0] <= u < ranges[int(pick)][1]
    params7, prompt_tok, sys_tok, q_tok, bw = 7e9, 1000, 10_000, 200, 1e12
    weights = [0.12, -0.5, 0.33, 0.9]  # illustrative weights for the int8 example
    scale = max(abs(w) for w in weights) / 127
    q8 = [round(w / scale) for w in weights]
    deq = [q * scale for q in q8]
    drafts = [("the", 0.6, 0.7), ("cat", 0.5, 0.4), ("sat", 0.7, 0.8), ("up", 0.4, 0.05)]  # illustrative q (draft) and p (big)
    sample_u = c["samples"][-1][0]

    def draw_kept(probs):
        cumulative = 0.0
        for token, probability in zip(vocab, probs):
            cumulative += probability
            if sample_u < cumulative:
                return token
        raise AssertionError("Missing probability mass")

    draws = [draw_kept(c[key]) for key in ("probs", "top_k2", "top_p08")]
    assert draws[0] == vocab[int(c["samples"][-1][1])]
    assert len(set(draws)) == len(draws)
    assert heads * d_head == d
    pairs_per_token = layers * heads
    pair_bytes = 2 * d_head * fp16
    assert pairs_per_token * pair_bytes * kv[0]["tokens"] == kv[0]["mha_32_heads_gib"] * 2**30
    sections = [
        section(
            "phases", "⚡ Two phases", "Prefill, then decode",
            p("You paste a long file into a chat and wait. Then the first word appears and the reply starts streaming. Why can the pause before that first word feel so different from the pauses between words? The server knows the whole prompt up front. It only learns the next generated token after it chooses it. Those two situations give the GPU very different jobs."),
            figure(phases(), "Training processes whole sequences in parallel (Chapter 10). Generation can only do that for the prompt; after that it is one token at a time (Chapter 01)."),
            p(f"**The two phases in numbers**, for a 7B-parameter model (forward pass ≈ 2 FLOPs per parameter per token, Chapter 20). Prefilling a {prompt_tok:,}-token prompt is 2 × 7B × {prompt_tok:,} = {2 * params7 * prompt_tok:.1e} FLOPs, but all in one parallel pass: plenty of arithmetic for every weight read from memory. Each decode step is only 2 × 7B = {2 * params7:.1e} FLOPs, yet it must still read all {params7 * 2 / 2 ** 30:.0f} GiB of 16-bit weights. On a GPU that moves about 1 TB per second (an assumed round number), reading them takes about {params7 * 2 / bw * 1000:.0f} ms, so one sequence decodes at most about {bw / (params7 * 2):.0f} tokens per second, however fast the arithmetic units are. That is what memory-bound means, and why servers batch many users' decode steps together."),
            p("The paper's training was massively parallel; its inference (Chapter 16) was a sequential beam search over short sentences. For a chatbot with long prompts and long answers, inference becomes the expensive part, and the cost comparison in the paper's Table 1 (Chapter 14) explains most of the tricks below."),
        ),
        section(
            "kv", "🗄️ The KV cache", "Never recompute the past",
            p("The reply grows by one token. Does the decoder really need to work out the same information for the entire prefix again? Think of an append-only buffer. We can reuse an old calculation if appending text can't change its inputs. Chapter 10's causal mask gives us exactly that guarantee for earlier positions."),
            p(
                "At decode step t, the new token's query must attend to the keys and values of **all** previous tokens. Those keys and values never change (the causal mask means earlier tokens never see later ones). So store them: the **KV cache**. Each step computes q, k, v for the new token only, appends k and v to the cache, and attends over it.",
            ),
            figure(cache_fig(), "Each step adds one key-value row; the new query reads the whole cache. No mask needed: the cache holds only the current token and earlier ones."),
            p(f"Correctness check from the crate: feeding five given input vectors one at a time through cached attention gives the same outputs as full causal attention over all five at once (single head; maximum difference {c['max_diff']:.1e}; PyTorch agrees). A real generator would produce each next input itself; the attention arithmetic is the same."),
            code_pair("kv_cache.rs", "attend_next", "modern.py", "kv_cache"),
            p(f"**The example changes scale here.** The little cache above checked correctness. For the cost estimate, take a model {d:,} features wide using ordinary multi-head attention. All keys together have {d:,} coordinates per token, as do all values. Building each of those two rows takes one {d:,} × {d:,} map. That's why each new token costs 2 × {d:,}² multiply-adds for keys and values. This counts just those projections."),
            table(
                ["Tokens generated (d = 4,096)", "K, V projection work without a cache", "with a cache", "saving"],
                [[f"{r['n']:,}", f"{r['without_cache']:.2e}", f"{r['with_cache']:.2e}", f"{r['without_cache'] / r['with_cache']:,.0f}×"] for r in cost],
                note="How to read it: projecting one token's key and value costs 2 × 4,096² multiply-adds. Without a cache, step t re-projects all t tokens, so n steps cost (1 + 2 + … + n) = n(n + 1)/2 times that: quadratic. With a cache each token is projected once: n times. Every row re-checked against the crate.",
            ),
        ),
        section(
            "kv-memory", "💾 The price: memory", "How much GPU memory does a longer chat need?",
            p(
                "The cache saved us from recomputing old keys and values. Now we have to keep them somewhere. **If the model already fits on the GPU, why might a longer conversation still run out of memory?** Each new token adds another key and value for every head that stores its own pair, in every layer.",
                f"For this example we choose {layers} layers and {heads} query heads per layer. The two counts happen to be equal. One tells us how far a token travels up the stack. The other tells us how many views are made side by side. Split {d:,} features equally among {heads} heads and each gets **{d:,} ÷ {heads} = {d_head} numbers**. We initially keep a separate key and value for each head.",
                f"Start with one token in one layer. A single key and value each have {d_head} numbers in our example. At {fp16} bytes per number, the pair takes **{2 * d_head * fp16:,} bytes**. Multiply by the number of pairs each layer stores per token (the **KV heads**), then by the layers and the tokens. That gives the cache size for one conversation.",
            ),
            p(f"For **one more token** in this example, store {pairs_per_token:,} pairs across the whole stack. That's {pairs_per_token:,} × {pair_bytes} = {pairs_per_token*pair_bytes:,} bytes. When you see {int(kv[0]['tokens']):,} in the next example, it's the number of cached tokens. It happens to equal the model width here. Try doubling the conversation length and only the token count doubles."),
            eq(r"\text{KV bytes} = 2 \times \text{layers} \times \text{KV heads} \times d_{\text{head}} \times \text{tokens} \times \text{bytes per number}"),
            p(f"**For 4,096 tokens with {heads} KV heads**, that gives 2 (a key and a value) × {layers} layers × {heads} heads × {d_head} numbers × 4,096 tokens × {fp16} bytes = {2 * layers * heads * d_head * 4096 * fp16:,} bytes = {2 * layers * heads * d_head * 4096 * fp16 / 2 ** 30:g} GiB.",
              "Can we keep all the queries and store fewer pairs? **Grouped-query attention (GQA)** lets a group of query heads share one key and value per token. In the example below that cuts the cache to a quarter of its original size. **Multi-query attention (MQA)** has all the query heads share a single pair per token in each layer."),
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
            p("Sharing keys and values saves space in the cache. Does that also make reading a very long prompt cheap? Keep two objects separate. The cache holds a record for each token. The attention calculation compares pairs of tokens. Double the prompt and those two costs grow at different rates."),
            p("Long prompts hit three limits. **Compute**: prefill attention costs $O(n^2 d)$ (Chapter 14). **Memory**: the KV cache grows linearly (above). **Position range**: the positional scheme was trained up to some length; beyond it quality degrades (Chapter 12). Naively, the attention score grid alone needs:"),
            p(f"Price one layer's full score grid. For n tokens there are n query rows and n key columns. Each of the {heads} query heads produces its own grid, even when several share keys. At {fp16} bytes per score the total is n × n × {heads} × {fp16} bytes. We don't multiply by head width here because the dot product has already turned those coordinates into one score."),
            table(
                ["Tokens", "n × n scores, 32 heads, 16-bit, one layer"],
                [[f"{n:,.0f}", f"{g:,.1f} GiB"] for n, g in att_mem],
            ),
            p(f"**How the n × n grid can be skipped: a running softmax.** Softmax needs the row's maximum and the sum of exponentials, which seems to require the whole row first. It does not. Process the row in tiles, keep a running maximum and a running sum, and whenever a new tile raises the maximum, shrink the old sum by e^(old max − new max). Here is the row of logits ({', '.join(f'{z:g}' for z in c['logits'])}) in two tiles, the second tile first:"),
            table(
                ["Tile", "Scores in the tile", "Running max", "Adjusting the old sum", "Running sum of e^(score − max)"],
                on_rows,
                note=f"How to read it: after the last tile the sum, {on_total:.4f}, is exactly what you get from the whole row at once, so the first token's probability e^(2 − 2) ÷ {on_total:.4f} = {1 / on_total:.4f} matches the softmax of the sampling section below (checked). FlashAttention does this for whole blocks of rows, keeping each tile in fast on-chip memory, and accumulates the weighted values the same way.",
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
            p("We've worked out how to produce the next set of scores quickly. There's still a policy decision. When you ask for several ideas for a function name, always taking the highest score tends to give you the same suggestion. How can we allow variety while keeping an extremely unlikely token from spoiling the answer?"),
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
            p("**Worked on the same five tokens.** Sort by probability and keep a running total; top-k keeps the first k, top-p keeps the first ones whose running total reaches p, and both renormalise what they keep:"),
            table(
                ["Token", "Probability", "Running total (sorted)", "Top-k (k = 2)", "Top-p (p = 0.8)"],
                [[vocab[i], f"{c['probs'][i]:.3f}", f"{cum[r]:.3f}", f"{c['top_k2'][i]:.3f}" if c["top_k2"][i] else "dropped", f"{c['top_p08'][i]:.3f}" if c["top_p08"][i] else "dropped"] for r, i in enumerate(order)],
                note=f"How to read it: top-p needs {n_p} tokens because two only reach {cum[1]:.3f}, short of 0.8. Renormalising means dividing each kept probability by the kept total. Checked against the crate.",
            ),
            p("**Drawing the token.** Lay the probabilities end to end on a line from 0 to 1 and pick a uniform random number u: the token whose stretch contains u is the sample. " + "; ".join(f"u = {u:g} falls in {vocab[int(k)]}'s stretch {ranges[int(k)][0]:.3f} to {ranges[int(k)][1]:.3f}" for u, k in c["samples"]) + ". Likely tokens own long stretches, so they come up more often, but any token can."),
            p(f"**Replay exactly the same draw.** Keep the random number at {sample_u:g} and line up the surviving probabilities in vocabulary order. With the original distribution it lands on **{draws[0]}**. With top-k it lands on **{draws[1]}**. With top-p it lands on **{draws[2]}**. A fixed k limits the number of choices even on an uncertain step. A fixed p lets that number expand or shrink with the distribution. The boundaries moved when we removed candidates and shared out the remaining probability again."),
            code_pair("sampling.rs", "top_p", "modern.py", "sampling",
                      note="Temperature 0 (or greedy) makes a model deterministic in principle, though floating-point and batching effects on real servers can still introduce tiny variations."),
        ),
        section(
            "speculative", "🏎️ Speculative decoding", "Guess cheaply, verify in parallel",
            p("Sampling still leaves a wait after each generated token. Could a cheaper model guess a few tokens while the expensive model checks them in one batch? The tricky part is keeping the large model's probabilities even when the guesser is confidently wrong. Follow the first rejected guess in the example."),
            figure(spec_fig(), "A small model proposes several tokens; the large model scores all of them in one parallel pass (like prefill) and accepts them one by one until the first rejection."),
            table(
                ["Drafted token", "Draft model q(x)", "Big model p(x)", "Accept with probability min(1, p/q)"],
                [[f"`{w}`", f"{q:g}", f"{pp:g}", f"{min(1.0, pp / q):.3f}"] for w, q, pp in drafts],
                note="Illustrative numbers. How to read it: when the big model likes a drafted token at least as much as the draft did, it is always kept; when it likes it less, it is kept only sometimes; “up”, which the big model finds unlikely, is almost always rejected and replaced. On average the big model then emits several tokens per pass instead of one.",
            ),
            p("Decoding is slow because each big-model step does a full pass for one token. Checking k drafted tokens takes one big-model forward pass over k positions, because checking is parallel (Chapter 10's teacher-forcing trick, reused at inference). Each drafted token x is accepted with probability min(1, p(x)/q(x)), where p is the big model's probability and q the draft's; at the first rejection a replacement is sampled from the leftover probability mass, and if every draft passes, one bonus token comes for free. This rule (Leviathan et al. 2023; Chen et al. 2023) keeps the output distribution exactly that of the big model. With greedy decoding it reduces to “keep drafts while they match the big model's top choice”. Speedups of about 2 to 3× are commonly reported, depending on the draft model, batch size and hardware."),
            p("**Why stop at the first rejected token?** Our small model guessed “up”. If the replacement is “down”, any further guesses after “up” were made for the wrong prefix. Discard them. This also explains when drafting can lose time. If the very first guess keeps failing, we pay for drafts and parallel checks while making little progress."),
        ),
        section(
            "quant", "🗜️ Quantization", "Fewer bits per number",
            p("Earlier we priced the time it takes to read the model's weights from memory for each new token. If that read is the bottleneck, moving fewer bytes can help. **Quantization** stores each weight using a smaller set of possible values. Compare the memory saved in the table with the rounding error in the example below."),
            p("Read this as a storage calculation for the weights alone. Divide the bit width by eight to get bytes per number, multiply by the number of parameters, then divide by 2³⁰ to get GiB. Four bits per weight means packing two weights into a byte. A real file also needs information such as the scales used to reconstruct them."),
            table(
                ["Number format", "Bytes per parameter", "7B model weights"],
                [[name, f"{b:g}", f"{7e9 * b / 2 ** 30:,.1f} GiB"] for name, b in bytes_per],
                note="How to read it: weights × bytes per weight (1 GiB = 2³⁰ bytes). The paper priced its training with single-precision (32-bit) GPU throughput. Models are now usually trained in bf16 and often served in 8 or 4 bits, with careful methods (GPTQ, AWQ, ...) to limit the quality loss. When decoding is limited by memory traffic (common at small batch sizes) and efficient low-bit kernels exist, fewer bytes per weight means more tokens per second.",
            ),
            p(f"**Quantization in miniature (int8).** Take four weights {tuple(weights)}. Pick one scale for the group so the largest magnitude maps to 127, the biggest 8-bit value: scale = {max(abs(w) for w in weights):g} ÷ 127 = {scale:.6f}. Store round(w ÷ scale) as 8-bit integers: {tuple(q8)}. To use them, multiply back by the scale: {tuple(round(x, 4) for x in deq)}. The worst error is {max(abs(a - b) for a, b in zip(weights, deq)):.4f}, for a quarter of the memory of 32-bit floats. (Illustrative weights; real methods such as GPTQ and AWQ choose groups and scales more cleverly to protect the weights that matter most.)"),
            p("**Where can information disappear?** Imagine one weight in the group grows much larger while all the small weights stay fixed. The largest value sets the size of a rounding step. That step may now be wide enough to round several distinct small weights to the same integer. Fewer bytes help when memory traffic dominates, but you still have to test the result on the tasks you care about."),
        ),
        section(
            "prompt-cache", "♻️ Prompt caching", "Can the next request reuse the work from this one?",
            p("Your agent makes another request to the same model. The instructions and tool definitions are exactly the same, but the question at the end has changed. A causal model can't use that new ending to change the earlier keys and values. If the server still has them for the identical prefix, it can reuse them. That's **prompt caching**."),
            p(f"For example, an agent sends a {sys_tok:,}-token system prompt (instructions, tool schemas, skills) followed by a {q_tok}-token new question. Without caching, every request prefills {sys_tok + q_tok:,} tokens; with the prefix cached, only {q_tok}, so {sys_tok / (sys_tok + q_tok):.0%} of the input tokens reuse cached results. That percentage counts tokens. The time saved also depends on the work needed to read the cache and process the new question."),
            p(
                "Try changing the first line of the instructions instead. Now even unchanged later tokens can see a different prefix, so their old results may be wrong. This explains why a shared beginning matters more than how many words the two requests have in common.",
            ),
            callout("🧑‍💻 For your agents and skills", "When the order makes sense, keep stable instructions and tool definitions together at the start. Put the changing task details later. Actual reuse, discounts and expiry depend on the service. 💡"),
        ),
        section(
            "menu", "🧭 The bigger menu", "The inference toolbox",
            p("Start with the symptom. A long wait for the first token, slow streaming, running out of memory and getting the same boring answer are four different complaints. Use the first table for the work the machine does and the second for the choice it makes."),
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
                ("A server runs out of memory only when conversations get long. Should we start by shrinking the stored weights?", "Check what grows. The model weights stay fixed as the chat grows. The KV cache grows with the stored tokens, while temporary attention storage depends on the implementation. Shrinking weights can free room, but it won't change the growth rate of that cache."),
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
