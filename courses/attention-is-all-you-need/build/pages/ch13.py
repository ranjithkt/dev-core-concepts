"""Chapter 13: Figure 1 assembled, a full forward pass with shapes, and the parameter count."""

import json
import math
import re

from lib import course, paper
from lib.core import bullets, callout, code_pair, code_rust, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap


def figure1() -> str:
    s = Svg(1000, 760, "The Transformer architecture, redrawn after Figure 1 of the paper")
    # encoder
    s.rect(70, 230, 330, 330, "purple_soft", "purple", 18, 2)
    s.text(50, 395, "N ×", 22, "purple", anchor="end", weight=800)
    s.box(100, 470, 270, 52, "Multi-Head Attention", "white", "purple", 15)
    s.box(100, 420, 270, 34, "Add & Norm", "yellow_soft", "yellow", 13)
    s.box(100, 320, 270, 52, "Feed Forward", "white", "purple", 15)
    s.box(100, 270, 270, 34, "Add & Norm", "yellow_soft", "yellow", 13)
    s.arrow(235, 470, 235, 456, "ink")
    s.arrow(235, 420, 235, 374, "ink")
    s.arrow(235, 320, 235, 306, "ink")
    s.path("M235,575 C80,575 80,437 98,437", "teal", sw=2, arrow=True)
    s.path("M235,405 C80,405 80,287 98,287", "teal", sw=2, arrow=True)
    s.text(235, 548, "Q = K = V = x", 11, "muted")
    s.arrow(235, 640, 235, 562, "ink")
    s.circle(235, 600, 14, "white", "ink")
    s.text(235, 600, "+", 18, "ink", weight=800)
    s.box(130, 660, 210, 40, "Input Embedding", "orange_soft", "orange", 14)
    s.text(385, 600, "〜 Positional Encoding", 13, "orange", anchor="start", weight=700)
    s.text(235, 730, "Inputs (source tokens)", 13, "ink", weight=800)
    s.arrow(235, 715, 235, 702, "ink")
    # decoder
    s.rect(560, 130, 330, 430, "teal_soft", "teal", 18, 2)
    s.text(910, 345, "× N", 22, "teal", anchor="start", weight=800)
    s.box(590, 480, 270, 52, "Masked Multi-Head Attention", "white", "teal", 14)
    s.box(590, 435, 270, 32, "Add & Norm", "yellow_soft", "yellow", 13)
    s.box(590, 340, 270, 52, "Multi-Head Attention", "white", "teal", 14, sub="Q from below · K, V from encoder")
    s.box(590, 295, 270, 32, "Add & Norm", "yellow_soft", "yellow", 13)
    s.box(590, 210, 270, 52, "Feed Forward", "white", "teal", 15)
    s.box(590, 165, 270, 32, "Add & Norm", "yellow_soft", "yellow", 13)
    s.arrow(725, 480, 725, 469, "ink")
    s.arrow(725, 435, 725, 394, "ink")
    s.arrow(725, 295, 725, 264, "ink")
    s.arrow(725, 210, 725, 199, "ink")
    s.path("M400,265 C480,265 480,366 588,366", "purple", sw=3, arrow=True)
    s.text(470, 250, "encoder output", 12, "purple", weight=800)
    s.text(470, 266, "(memory)", 12, "purple", weight=800)
    s.arrow(725, 640, 725, 562, "ink")
    s.circle(725, 600, 14, "white", "ink")
    s.text(725, 600, "+", 18, "ink", weight=800)
    s.box(620, 660, 210, 40, "Output Embedding", "orange_soft", "orange", 14)
    s.text(890, 625, "〜 Positional", 13, "orange", anchor="start", weight=700)
    s.text(890, 642, "Encoding", 13, "orange", anchor="start", weight=700)
    s.text(725, 730, "Outputs (shifted right)", 13, "ink", weight=800)
    s.arrow(725, 715, 725, 702, "ink")
    s.arrow(725, 165, 725, 120, "ink")
    s.box(640, 82, 170, 36, "Linear", "coral_soft", "coral", 14, sub=None)
    s.arrow(725, 82, 725, 64, "ink")
    s.box(640, 26, 170, 36, "Softmax", "coral_soft", "coral", 14)
    s.text(870, 44, "Output probabilities", 13, "coral", anchor="start", weight=800)
    s.text(470, 700, "🔗 the same embedding", 11, "muted")
    s.text(470, 714, "matrix, used 3 times", 11, "muted")
    return s.render()


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def vec(v, digits: int = 3) -> str:
    return "(" + ", ".join(f"{x + 0.0:.{digits}f}" for x in v) + ")"


def first_embedding(c):
    """Stage 1 by hand: row src[0] of the exported embedding table, times sqrt(d_model), plus PE(0)."""
    model = json.loads((course.COURSE / "raw" / "tiny_model.json").read_text(encoding="utf-8"))
    d, tid = c["config"]["d_model"], c["src"][0]
    row = model["embedding"][tid]
    pe = []
    for i in range(d // 2):
        w = 1 / 10000 ** (2 * i / d)
        pe += [math.sin(0 * w), math.cos(0 * w)]
    out = [r * math.sqrt(d) + q for r, q in zip(row, pe)]
    assert all(close(a, b) for a, b in zip(out, c["src_embedded"][0]))
    return tid, row, pe, out


def softmax(v):
    ex = [math.exp(z - max(v)) for z in v]
    return [e / sum(ex) for e in ex]


def build(N) -> dict:
    c = N["ch13"]
    cfg = c["config"]
    base, big = c["base"], c["big"]
    log = (course.COURSE / "raw" / "check_against_rust.txt").read_text(encoding="utf-8")
    m = re.search(r"ch13 logits: torch\.nn\.Transformer layers vs Rust\s+max diff (\S+)", log)
    torch_diff = m.group(1) if m else "see raw/check_against_rust.txt"
    t3 = c["table3"]
    n_s, n_t = 25, 25
    tid, emb_row, pe0, emb_out = first_embedding(c)
    probs = softmax(c["logits"][-1])
    assert all(close(a, b) for a, b in zip(probs, c["last_probs"]))
    top = sorted(range(len(probs)), key=lambda j: -probs[j])[:3]
    assert max(probs) < 0.25  # the note says no token gets even a quarter
    enc = base["attention_block"] + base["feed_forward"] + 2 * base["layer_norm"]
    dec = 2 * base["attention_block"] + base["feed_forward"] + 3 * base["layer_norm"]
    tot = base["embeddings"] + 6 * (enc + dec)
    assert (enc, dec, tot) == (base["encoder_layer"], base["decoder_layer"], base["total"])
    ffn_parts = (512 * 2048, 2048, 2048 * 512, 512)
    assert sum(ffn_parts) == base["feed_forward"]
    model_width = paper.TABLE3_BASE["d_model"]
    head_count = paper.TABLE3_BASE["h"]
    query_width = paper.TABLE3_BASE["d_k"]
    value_width = paper.TABLE3_BASE["d_v"]
    projection_sizes = [model_width*head_count*query_width]*2 + [model_width*head_count*value_width]*2
    assert sum(projection_sizes) == base["attention_block"]
    assert len(c["decoder_out"]) == len(c["logits"]) == len(c["tgt"])
    assert len(c["logits"][0]) == cfg["vocab"]
    sections = [
        section(
            "figure1", "🏗️ Figure 1, assembled", "Every box is a chapter you have already read",
            p("We're ready to answer the question we left in Chapter 00. The model has already written “Die”. Where can it find the English clue it needs to write “Katze”? Follow the source sentence up the left stack, across to the right stack and finally to the next-token scores. That route is the reason the diagram has two towers."),
            p("This is our redraw of Figure 1 in the paper. If a box still looks mysterious, the table underneath points to the chapter where you worked through it. 🖼️"),
            figure(figure1(), "Redrawn after the paper's Figure 1. How to read it: data flows from the bottom up, the source on the left and the target on the right. Left: the encoder layer, repeated N = 6 times. Right: the decoder layer, repeated N = 6 times. Teal curves are residual connections (only drawn on the encoder side to keep it readable)."),
            table(
                ["Box", "What it does", "Chapter"],
                [
                    ["Input / Output Embedding", "token ids → 512-vectors, × √512; one shared matrix", "[05](05-embeddings.html)"],
                    ["Positional Encoding (+)", "add the sine/cosine position fingerprint", "[12](12-positional-encoding.html)"],
                    ["Multi-Head Attention (encoder)", "every source token gathers context from every other", "[07](07-qkv.html), [08](08-scaled-dot-product.html), [09](09-multi-head.html)"],
                    ["Masked Multi-Head Attention", "target tokens gather context from earlier target tokens", "[10](10-masks-three-uses.html)"],
                    ["Multi-Head Attention (decoder, middle)", "cross-attention: target queries, source keys and values", "[10](10-masks-three-uses.html)"],
                    ["Feed Forward", "per-token two-layer network, 512 → 2048 → 512", "[11](11-ffn-residual-norm.html)"],
                    ["Add & Norm", "LayerNorm(x + Sublayer(x))", "[11](11-ffn-residual-norm.html)"],
                    ["Linear + Softmax", "h Eᵀ, then probabilities over the vocabulary", "[04](04-softmax-loss.html), [05](05-embeddings.html)"],
                    ["“Outputs (shifted right)”", "teacher forcing during training; generated prefix at inference", "[10](10-masks-three-uses.html), [16](16-decoding.html)"],
                ],
            ),
            p(f"**The journey of one sentence pair**, bottom to top, with the base model's shapes for a {n_s}-token source and a {n_t}-token target:"),
            table(
                ["Step", "Where in Figure 1", "What happens", "Shape"],
                [
                    ["1", "bottom left", "look up each source token's row of the shared table, × √512, + positional encoding", f"{n_s} × 512"],
                    ["2", "left tower, 6 times", "self-attention (every source token with every other), Add & Norm, feed-forward, Add & Norm", f"{n_s} × 512 in, {n_s} × 512 out"],
                    ["3", "purple arrow", "the final encoder output becomes the memory, computed once", f"{n_s} × 512"],
                    ["4", "bottom right", "the target, shifted right, embedded the same way with the same table", f"{n_t} × 512"],
                    ["5", "right tower, 6 times", "masked self-attention, cross-attention into the memory, feed-forward, each with Add & Norm", f"{n_t} × 512 in, {n_t} × 512 out"],
                    ["6", "Linear", "multiply by the transposed embedding table: one score per vocabulary entry", f"{n_t} × 37,000"],
                    ["7", "Softmax", "each row becomes a probability distribution over the next token", f"{n_t} × 37,000"],
                ],
                note="How to read it: every block keeps the width at 512, so blocks can be stacked and residuals added; only the very last step widens to the vocabulary. During training all target positions run at once (teacher forcing); during generation steps 4 to 7 repeat once per new token.",
            ),
            quote("§3.1 Encoder and Decoder Stacks", "Encoder: The encoder is composed of a stack of N = 6 identical layers. Each layer has two sub-layers. ... Decoder: The decoder is also composed of a stack of N = 6 identical layers. In addition to the two sub-layers in each encoder layer, the decoder inserts a third sub-layer, which performs multi-head attention over the output of the encoder stack."),
            callout("🧷 One subtle wiring detail", "Every decoder layer's cross-attention reads the **final** encoder output, not the output of the encoder layer at the same depth. The encoder runs once per source sentence; its output (the “memory”) is then reused by all six decoder layers, at every generation step."),
            p("**What does “identical layers” mean here?** Imagine constructing a list of blocks by calling the same constructor for each one. The shapes and operations match, but each instance owns its weights. Reusing one instance at every depth would force weight sharing and change the parameter count. Within a layer the same feed-forward weights really are reused across positions."),
        ),
        section(
            "forward", "🚶 One sentence through the whole model", "A tiny Transformer with every shape tracked",
            p("The diagram tells us what should connect. Let's check that a real input can travel through it. Follow the source IDs into the encoder and watch where the decoder first uses the result. The last decoder row should give one score per vocabulary entry. With untrained weights, a sensible shape is good news even if the translation is utter nonsense. 🧪"),
            p(f"Our crate builds the complete model at toy size: vocabulary {cfg['vocab']}, $d_{{\\text{{model}}}} = {cfg['d_model']}$, $h = {cfg['heads']}$, $d_{{ff}} = {cfg['d_ff']}$, $N = {cfg['layers']}$, random (untrained) weights from a fixed seed. Source ids {c['src']}, target prefix {c['tgt']}:"),
            p(f"Before you read the trace, predict the last shape. We supplied {len(c['src'])} source positions, so the encoder stores {len(c['src'])} rows. The decoder has {len(c['tgt'])} positions, so it asks {len(c['tgt'])} questions of that memory. Each final decoder row has {cfg['d_model']} features. Matching it against {cfg['vocab']} vocabulary rows gives `({len(c['tgt'])} × {cfg['d_model']}) @ ({cfg['d_model']} × {cfg['vocab']})`. Expect **{len(c['tgt'])} × {cfg['vocab']} logits**. The source length has disappeared from that last shape."),
            table(
                ["Stage", "Shape", "Notes"],
                [
                    ["source ids", f"{len(c['src'])}", "4 tokens"],
                    ["embed × √d_model + PE", f"{len(c['src_embedded'])} × {len(c['src_embedded'][0])}", "Chapter 05 + 12"],
                    ["encoder (2 layers)", f"{len(c['memory'])} × {len(c['memory'][0])}", "the memory"],
                    ["target ids (shifted right)", f"{len(c['tgt'])}", "starts with the start token"],
                    ["decoder (2 layers, causal + cross)", f"{len(c['decoder_out'])} × {len(c['decoder_out'][0])}", "one vector per target position"],
                    ["logits = h Eᵀ", f"{len(c['logits'])} × {len(c['logits'][0])}", "one score per vocabulary entry, per position"],
                    ["softmax of the last row", f"{len(c['last_probs'])}", "next-token distribution"],
                ],
            ),
            p(f"**Stage 1 by hand.** The first source id is {tid}. Its row of the (random) embedding table is {vec(emb_row)}; times $\\sqrt{{{cfg['d_model']}}}$ and plus the positional encoding of position 0, {vec(pe0, 0)}, it becomes {vec(emb_out)}, exactly the first row the crate feeds into the encoder (checked)."),
            figures(
                (heatmap(c["memory"], [f"src {i}" for i in range(len(c["memory"]))], [str(j) for j in range(cfg["d_model"])], "Encoder output (memory)", cell=40, digits=2, scale="div"), "Memory: 4 source tokens × 8 features, after two encoder layers. Each row has mean ≈ 0 (it just came out of a LayerNorm)."),
                (heatmap(c["logits"], [f"pos {i}" for i in range(len(c["logits"]))], [str(j) for j in range(cfg["vocab"])], "Logits", cell=40, digits=1, scale="div"), "Logits: 3 target positions × 12 vocabulary entries."),
            ),
            p("**The last stage by hand.** Softmax turns the last row of logits into the next-token distribution (Chapter 04). The three most likely tokens:"),
            table(
                ["Token id", "Logit", "Probability"],
                [[str(j), f"{c['logits'][-1][j]:.3f}", f"{probs[j]:.3f}"] for j in top],
                note=f"How to read it: the probabilities over all {cfg['vocab']} tokens sum to 1; these are the top three, re-derived from the logits and checked against the crate. Untrained, the model spreads its bets: no token gets even a quarter.",
            ),
            code_pair("transformer.rs", "embed", "transformer.py", "forward_builtin",
                      note=f"Left: the Rust embedding step. Right: the same model assembled from PyTorch's own `nn.TransformerEncoderLayer` and `nn.TransformerDecoderLayer`, loaded with the Rust weights. The cross-check measures a maximum logit difference of **{torch_diff}** between them: our from-scratch Transformer and PyTorch's built-in one are the same machine."),
            code_rust("transformer.rs", "decoder_layer"),
            p(f"**Stop at this breakpoint.** With the English source fixed, append a German token to the prefix. The encoder's memory stays {len(c['memory'])} rows long. The decoder now has {len(c['tgt'])+1} input positions, up from {len(c['tgt'])}. Its new last row supplies the next prediction. If your encoder had to read the German token to do that, the two stacks would be wired backwards."),
            p("**Generating.** Greedy decoding (Chapter 16) runs the whole decoder again for every new token: feed the prefix, take the most likely next token, append it, repeat."),
            table(
                ["Step", "Prefix fed to the decoder", "Most likely next token"],
                [[str(i + 1), ", ".join(str(t) for t in c["greedy"][: i + 1]), str(c["greedy"][i + 1])] for i in range(len(c["greedy"]) - 1)],
                note="How to read it: each row's output becomes part of the next row's input, exactly the autoregressive loop of Chapter 01. The encoder's memory is computed once and reused by every step.",
            ),
            p(f"So the greedy decode of this **untrained** model, starting from token 1, is {c['greedy']}. It babbles, enthusiastically and with full confidence. That is what random weights do; training (Chapter 15) is what turns this machine into a translator. 🦜"),
            code_rust("transformer.rs", "greedy_decode"),
        ),
        section(
            "params", "🔢 Counting 65 million parameters", "Where the knobs live",
            p("If the sentence were twice as long, we'd have more rows to process. Would we need twice as many learned weights? Count each stored matrix once, even if we use it at every position or in several places."),
            p("The paper claims its base model has about 65 million parameters (its Table 3). Let us check that by counting, using the authors' settings gathered from the earlier chapters: 512 numbers per token ($d_{\\text{model}}$, Chapter 02), 2,048 in the middle of each feed-forward network ($d_{ff}$, Chapter 11), 8 attention heads ($h$, Chapter 09), 6 layers on each side ($N$), a vocabulary of about 37,000 pieces (Chapter 01) and one embedding table shared three ways (Chapter 05). First count one attention block, then combine the parts."),
            p(f"**Where does the 4 come from?** We need query, key and value projections, plus an output mixer. For queries, {head_count} heads each want {query_width} outputs, so we pack {head_count*query_width} columns alongside each other. Each column reads {model_width} inputs. Keys and values have the same budget here. The mixer reads {head_count} × {value_width} returned features and writes {model_width}. Count the four maps once to get {sum(projection_sizes):,} weights. Multiplying by the head count again would count those same columns twice."),
            table(
                ["Piece", "Formula", "Parameters"],
                [
                    ["Embedding table (used three ways, counted once)", "37,000 × 512", f"{base['embeddings']:,}"],
                    ["One attention block", "4 × 512 × 512 ($W^Q, W^K, W^V, W^O$)", f"{base['attention_block']:,}"],
                    ["One FFN", "512·2048 + 2048 + 2048·512 + 512", f"{base['feed_forward']:,}"],
                    ["One LayerNorm", "2 × 512 (γ and β)", f"{base['layer_norm']:,}"],
                    ["Encoder layer", "attention + FFN + 2 LayerNorms", f"{base['encoder_layer']:,}"],
                    ["Decoder layer", "2 attentions + FFN + 3 LayerNorms", f"{base['decoder_layer']:,}"],
                    ["**Total**", "embeddings + 6 × (encoder + decoder layer)", f"**{base['total']:,}**"],
                ],
                note=f"Positional encodings are formulas, not parameters: 0. Without weight tying the total would be {c['untied_base_total']:,}.",
            ),
            p("The additions behind the table, every one re-checked against the crate:"),
            table(
                ["Sum", "Worked", "Result"],
                [
                    ["One FFN", " + ".join(f"{v:,}" for v in ffn_parts) + " (W₁, b₁, W₂, b₂)", f"{base['feed_forward']:,}"],
                    ["Encoder layer", f"{base['attention_block']:,} + {base['feed_forward']:,} + 2 × {base['layer_norm']:,}", f"{enc:,}"],
                    ["Decoder layer", f"2 × {base['attention_block']:,} + {base['feed_forward']:,} + 3 × {base['layer_norm']:,}", f"{dec:,}"],
                    ["Whole model", f"{base['embeddings']:,} + 6 × ({enc:,} + {dec:,})", f"**{tot:,}**"],
                ],
                note=f"How to read it: the attention blocks here count only the four weight matrices; the FFN counts its biases. In memory, {tot:,} numbers take {tot * 4 / 1e6:.0f} MB as 32-bit floats. Training needs several times that: a gradient for every number, plus Adam's two running averages (Chapter 15).",
            ),
            figure(bar_chart([("embeddings", base["embeddings"] / 1e6, "#a34f12"), ("6 encoder layers", 6 * base["encoder_layer"] / 1e6, "#6340a7"), ("6 decoder layers", 6 * base["decoder_layer"] / 1e6, "#006f69")],
                             "Base model parameters by part (millions)", w=640, h=300, y_label="millions", digits=1),
                   "A third each, roughly: vocabulary, encoder, decoder (the decoder is bigger: an extra attention per layer)."),
            code_pair("params.rs", "count_params", "transformer.py", "count_params"),
            table(
                ["Table 3 row", "Our count (M)", "Paper (M)", "Gap"],
                [[r["row"], f"{r['ours_millions']:.1f}", f"{r['paper_millions']:g}", f"{r['ours_millions'] - r['paper_millions']:+.1f}"] for r in t3],
                note="Our arithmetic lands within about 1 to 4 million of every count in Table 3, big model included (214.2 vs 213). The paper does not list exactly what it counted: the real vocabulary size after BPE (“about 37000”), biases in the attention projections, and other implementation details of tensor2tensor would each move these numbers slightly. The orders of magnitude and every trend match.",
            ),
            callout("🤓 Honesty note", "We could have tweaked the vocabulary size until our base count said exactly 65 million. We did not: the paper only says “about 37000 tokens”, and guessing a number to make a table match is how bugs hide. Close and explained beats exact and fudged."),
            p("**Which numbers survive a request?** Save the trained model and open it tomorrow. The word table and projection weights must come back. The grid of scores for yesterday's sentence can be thrown away. A longer sentence makes a larger grid while using exactly the same learned weights. That distinction will matter again when a long chat runs out of memory."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Encoder-decoder and its cousins",
            p("Now that you can trace both halves, try removing one. A classifier needs a good reading of its input. A text generator needs to continue a prefix. Which parts of the translator would you keep for each job?"),
            menu([
                ("Encoder-decoder", "Bidirectional encoder for the input, causal decoder with cross-attention for the output.", "This paper; T5; BART; Whisper.", True),
                ("Encoder-only", "Just the left half; outputs contextual vectors, no generation.", "BERT (2018), embedding and classification models.", "came later"),
                ("Decoder-only", "Just the right half, without cross-attention; the prompt and the answer share one causal sequence.", "GPT family, LLaMA, Claude-style chat models (Chapter 19).", "came later"),
                ("Prefix-LM", "Decoder-only, but the prompt part is bidirectional.", "UniLM, some T5 and PaLM experiments.", "came later"),
            ], note="Chapter 19 explains why the field converged on decoder-only for chat models, and what else changed inside the block."),
        ),
        section(
            "quiz", "❓ Quick check", "The whole machine",
            quiz(
                ("How many attention sub-layers does the base Transformer have in total?", "6 in the encoder (one per layer) + 12 in the decoder (two per layer) = 18, each with 8 heads."),
                ("Which encoder layer's output does decoder layer 3 attend to?", "The final (6th) encoder layer's output, the memory. Every decoder layer uses the same memory."),
                ("Why is the decoder layer larger than the encoder layer?", "It has an extra multi-head attention (cross-attention) and an extra LayerNorm: about 4.2M parameters versus 3.15M."),
                ("What fraction of the base model is the embedding table?", "About 18.9M of 63M by our count: roughly 30%."),
            ),
        ),
    ]
    return course.chapter_page(
        "13-full-architecture",
        paint="every box, wired up",
        lede="Time to assemble Figure 1 from the parts of Chapters 04 to 12, push a real (tiny) sentence through the whole model while watching every shape, check our Rust output against PyTorch on the same inputs, and count the paper's 65 million parameters by hand. 🏗️",
        learn=[
            "redraw Figure 1 from memory and name each box's chapter",
            "trace the shapes of a forward pass from token ids to probabilities",
            "count the base model's parameters and explain where they live",
        ],
        sections=sections,
        joke="Figure 1 has 21 boxes and 1 meme-worthy arrow labelled “shifted right”. Now you know why it shifts. ➡️",
    )
