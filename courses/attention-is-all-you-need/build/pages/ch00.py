"""Chapter 00: welcome, the paper in one picture, and the map of the course."""

import math

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, menu, p, quiz, quote, section, table
from lib.svg import Svg


def big_picture() -> str:
    s = Svg(1000, 540, "The Transformer translating 'The cat sat' into German, one token at a time")
    # encoder side
    for i, w in enumerate(["The", "cat", "sat"]):
        s.box(78 + i * 108, 470, 92, 38, w, "orange_soft", "orange", 15)
        s.arrow(124 + i * 108, 470, 124 + i * 108, 434, "orange")
    s.box(60, 390, 340, 44, "🧲 embeddings + 🌊 positions", "white", "orange", 14)
    s.arrow(230, 390, 230, 352, "ink")
    s.rect(60, 120, 340, 232, "purple_soft", "purple", 16, 2)
    s.text(230, 142, "🔁 Encoder × 6 layers", 16, "purple", weight=800)
    s.box(84, 170, 292, 42, "🧱 feed-forward", "white", "purple", 14)
    s.box(84, 236, 292, 42, "🔍 self-attention: every word", "white", "purple", 14, sub="looks at every other word")
    s.text(230, 318, "reads the whole sentence at once", 13, "muted", italic=True)
    # memory
    s.path("M400,200 C460,200 470,250 540,250", "purple", sw=3, arrow=True)
    s.text(468, 188, "memory 📦", 13, "purple", weight=800)
    s.text(468, 288, "one vector", 12, "muted")
    s.text(468, 303, "per source word", 12, "muted")
    # decoder side
    for i, w in enumerate(["<s>", "Die", "Katze"]):
        s.box(560 + i * 108, 470, 92, 38, w, "teal_soft", "teal", 15)
        s.arrow(606 + i * 108, 470, 606 + i * 108, 434, "teal")
    s.box(540, 390, 340, 44, "🧲 embeddings + 🌊 positions", "white", "teal", 14)
    s.arrow(710, 390, 710, 352, "ink")
    s.rect(540, 110, 340, 242, "teal_soft", "teal", 16, 2)
    s.text(710, 132, "🔁 Decoder × 6 layers", 16, "teal", weight=800)
    s.box(562, 150, 296, 40, "🧱 feed-forward", "white", "teal", 14)
    s.box(562, 206, 296, 52, "🔗 cross-attention: look at", "white", "teal", 14, sub="the source sentence")
    s.box(562, 274, 296, 52, "🙈 masked self-attention: look", "white", "teal", 14, sub="only at German written so far")
    s.arrow(710, 110, 710, 84, "ink")
    s.box(610, 44, 200, 40, "📊 linear + softmax", "yellow_soft", "yellow", 14)
    s.text(906, 30, "saß 81% · lag 7% · …", 13, "coral", anchor="end", weight=800)
    s.text(906, 50, "(illustrative numbers)", 11, "muted", anchor="end")
    s.path("M810,64 C950,64 960,90 960,250 L960,489 L894,489", "coral", sw=2.5, dash="7 5", arrow=True)
    s.text(905, 524, "🔁 the winner becomes the next input", 13, "coral", weight=800)
    s.text(230, 30, "Source: English", 16, "orange", weight=800)
    s.text(230, 54, "(the whole sentence, in parallel)", 13, "muted")
    s.text(300, 92, "⬇ encode once", 13, "muted", anchor="start")
    return s.render()


def then_vs_now() -> str:
    s = Svg(1000, 330, "A recurrent network passes a note word by word; self-attention connects every pair of words directly")
    words = ["The", "animal", "didn't", "cross", "the", "street", "because", "it", "was", "tired"]
    xs = [70 + i * 96 for i in range(len(words))]
    s.text(20, 34, "🐢 RNN (before 2017): one step per word; word 8 hears about word 2 only through 6 hand-offs", 15, "coral", anchor="start", weight=800)
    for i, (x, w) in enumerate(zip(xs, words)):
        s.box(x - 40, 56, 80, 34, w, "coral_soft", "coral", 13)
        if i:
            s.arrow(xs[i - 1] + 40, 73, x - 40, 73, "coral")
        s.text(x, 106, f"step {i + 1}", 11, "muted")
    s.text(20, 160, "⚡ Self-attention (the paper): one step; 'it' looks straight at 'animal'", 15, "teal", anchor="start", weight=800)
    y = 290
    for i, (x, w) in enumerate(zip(xs, words)):
        s.box(x - 40, y - 17, 80, 34, w, "teal_soft", "teal", 13)
    # faint all-pairs arcs, plus the strong one from "it" to "animal"
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            x1, x2 = xs[i], xs[j]
            h = 20 + (j - i) * 9
            s.path(f"M{x1},{y - 17} Q{(x1 + x2) / 2},{y - 17 - h * 1.6} {x2},{y - 17}", "teal", sw=0.6, opacity=None)
    x1, x2 = xs[1], xs[7]
    s.path(f"M{x2},{y - 17} Q{(x1 + x2) / 2},{y - 130} {x1},{y - 17}", "coral", sw=3.2, arrow=True)
    s.text((x1 + x2) / 2, y - 92, "“it” → “animal” 🐘", 13, "coral", weight=800)
    return s.render()


def build(N) -> dict:
    sections = [
        section(
            "why", "🌍 Why this paper", "How does “it” find the tired cat?",
            p("Take the sentence “The cat sat on the mat because it was tired.” Which one needs a nap? 😴 You skipped right past “mat” and went back to “cat”. A translation program needs a way to use clues from elsewhere in the sentence, too. **How can the words exchange those clues, and how long do they have to wait for them?** That's the engineering problem behind this paper."),
            p(
                "In June 2017 eight researchers from Google Brain and Google Research (one of them a University of Toronto student working at Google Brain) posted a paper with a title that sounds like a Beatles cover band: **“Attention Is All You Need.”** 🎸 Its footnote says the author order was **random**, which is the most engineer thing a paper has ever done.",
                "It introduced the **Transformer**: a way to process a sentence where every word looks at every other word in one step, instead of reading left to right like a person with a very short attention span. The paper only tested it on translation (English to German, English to French) and on parsing sentences. Then the rest of the field took it everywhere.",
                "The **T** in GPT stands for Transformer. BERT, T5, LLaMA, Gemini and Claude all descend from this design (Chapter 19 shows exactly what changed). The recipes of commercial models are not fully public, but the skeleton you will learn here is the shared ancestor of all of them. 🧬",
            ),
            callout("🧠 The one-sentence version",
                    "Replace “read the sentence word by word and pass a note forward” with “let every word ask every other word what it needs to know, all at once”, and repeat. The authors chose six layers for their main encoder. Everything else in the paper is engineering to make that work and train well."),
        ),
        section(
            "picture", "🖼️ The paper in one picture", "What happens when it translates “The cat sat”",
            p("Let's give the translator a smaller job. It has read “The cat sat” and written “Die”. To write “Katze” next, it needs both the English sentence and the German it has already produced. Follow those two inputs through the picture. The half that reads is the **encoder**. The half that writes is the **decoder**. You can ignore the other box names for now."),
            figure(big_picture(), "The whole Transformer at a glance. Left: the **encoder** reads the English sentence all at once. Right: the **decoder** writes German one token at a time, looking at what it has written so far and at the encoder's memory. Every box gets its own chapter."),
            p(
                "Read the picture bottom to top. Words become vectors (Chapter 05) with their positions mixed in (Chapter 12). The encoder's six layers let every English word gather context from every other one (Chapters 07 to 11). The decoder does the same over the German written so far, but with a blindfold over the future (Chapter 10), and it also peeks at the encoder's memory (cross-attention). A final layer scores every word in the vocabulary (Chapter 04), a token is chosen (Chapter 16; the picture shows the simplest rule, take the best one, while the paper's reported results use beam search, which keeps 4 candidate sentences alive), and it is fed back in to produce the next one. Repeat until the model says “I'm done” with an end-of-sentence token. 🏁",
            ),
        ),
        section(
            "then-now", "🐢 ➡️ ⚡ What it replaced", "Passing notes versus a group chat",
            p("That picture hides a scheduling decision. When the last word needs a clue from the first, do we pass a summary through every word in between, or let the last word look straight at the first? Trace the route in each drawing. Every handoff adds another step that has to wait."),
            figure(then_vs_now(), "Top: a recurrent network must process word 1 before word 2 before word 3, so training cannot run in parallel along the sentence, and information from early words fades over long distances. Bottom: self-attention links every pair of words directly in a single layer."),
            p(
                "Before 2017, most strong translation systems were **recurrent neural networks** (RNNs), with convolutional models just catching up (Chapter 06). An RNN reads one word per time step and carries a running summary forward. Two problems: it is **sequential** (step 8 waits for step 7, so a GPU can only parallelise across a batch of sentences, never along one sentence, and memory limits the batch), and information from far away words has to survive many hand-offs (it often does not). Chapter 06 shows both problems with numbers.",
                "The paper's bet: drop recurrence entirely and use only **attention**, a mechanism that lets each position pull information from every other position directly. The bet paid off: better translations, at a fraction of the training cost.",
            ),
            quote("§1 Introduction", "This inherently sequential nature precludes parallelization within training examples, which becomes critical at longer sequence lengths, as memory constraints limit batching across examples."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Where the Transformer sits among sequence models",
            p("The group chat is one way to move a clue across a sentence. What other routes could it take? Each chapter's **bigger menu** compares the authors' choice with alternatives. For this first one, trace how a word near the end could hear about a word near the beginning. Some of these designs came along after the paper."),
            menu([
                ("n-gram models", "Count how often word sequences occur; predict from the last few words.", "Classic statistical translation and phone keyboards before ~2014.", False),
                ("RNN / LSTM / GRU", "Read one token per step, carry a hidden state forward.", "Google Translate 2016 (GNMT), the paper's main rival.", "the baseline it beats"),
                ("CNN seq2seq", "Slide filters over the sentence; stack layers to see further.", "ByteNet, ConvS2S (Facebook, 2017).", "compared in Table 1 and 2"),
                ("Transformer", "Every position attends to every position; no recurrence, no convolution.", "This paper; then GPT, BERT, T5 and most modern LLMs.", True),
                ("State-space models", "A recurrence designed to train in parallel (Mamba, 2023).", "Research and some hybrid production models.", "came later"),
                ("Hybrids", "Mostly attention plus some recurrent or state-space layers.", "Several 2024 and later models.", "came later"),
            ], note="Six families; the paper invented one of them. Chapter 06 covers the rivals; Chapter 14 compares them with the paper's own Big-O table."),
        ),
        section(
            "map", "🗺️ The map", "Which chapter explains which part of the paper",
            p("The paper introduces the machine first and expects you to bring the maths. We'll learn the pieces in the order we need them. Use this table when you want to move between the two orders. A mark like **§3.2** means section 3.2 of the paper."),
            table(
                ["Paper section", "What it says", "Explained in"],
                [
                    ["Abstract, §1, §2", "The problem with recurrence; the idea of attention-only models.", "[Ch 01](01-the-job-tokens.html), [Ch 06](06-before-2017.html)"],
                    ["§3 intro, §3.1, Figure 1", "Encoder-decoder stacks, residuals, LayerNorm.", "[Ch 10](10-masks-three-uses.html), [Ch 11](11-ffn-residual-norm.html), [Ch 13](13-full-architecture.html)"],
                    ["§3.2, §3.2.1, eq. 1, footnote 4", "Scaled dot-product attention.", "[Ch 07](07-qkv.html), [Ch 08](08-scaled-dot-product.html)"],
                    ["§3.2.2, Figure 2", "Multi-head attention.", "[Ch 09](09-multi-head.html)"],
                    ["§3.2.3", "Three uses of attention, masking.", "[Ch 10](10-masks-three-uses.html)"],
                    ["§3.3, eq. 2", "Position-wise feed-forward networks.", "[Ch 11](11-ffn-residual-norm.html)"],
                    ["§3.4", "Embeddings, softmax, weight sharing, √d_model.", "[Ch 04](04-softmax-loss.html), [Ch 05](05-embeddings.html), [Ch 13](13-full-architecture.html)"],
                    ["§3.5", "Sinusoidal positional encoding.", "[Ch 12](12-positional-encoding.html)"],
                    ["§4, Table 1", "Why self-attention: complexity, parallelism, path length.", "[Ch 14](14-why-self-attention.html)"],
                    ["§5, eq. 3", "Data, hardware, Adam, warmup, dropout, label smoothing.", "[Ch 15](15-training.html)"],
                    ["§6.1, Table 2", "Translation results, beam search, training cost.", "[Ch 16](16-decoding.html), [Ch 17](17-results.html)"],
                    ["§6.2, Table 3", "Ablations: what each design choice is worth.", "[Ch 17](17-results.html)"],
                    ["§6.3, Table 4", "English constituency parsing.", "[Ch 17](17-results.html)"],
                    ["§7, Figures 3 to 5", "Conclusion; attention visualizations.", "[Ch 18](18-what-heads-learned.html)"],
                ],
                note="The full version, with every equation and table, lives on the [paper map](../paper-map.html) page.",
            ),
        ),
        section(
            "teaser", "🍿 A teaser", "The equation at the heart of it all",
            p("Imagine implementing that group chat. For a word like “it”, the program has to **score possible sources of context, turn the scores into shares and mix the information**. The authors squeeze those three jobs into the line below. For now, just look for the middle step, called `softmax`. We'll take the line apart and put it back together."),
            p("This is equation 1 of the paper, the scaled dot-product attention. Right now it probably looks like an alien license plate. By the end of Chapter 08 you will be able to explain every symbol in it, compute it by hand for a three-word sentence, and spot why the square root is there. 👽➡️😎"),
            eq(r"\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^{T}}{\sqrt{d_k}}\right) V", "(1)"),
            p("And this is the same equation as code. On the left, Rust written from scratch, every step spelled out. On the right, what you will see in real-world PyTorch. Do not read them closely yet; just notice that it is short. The whole revolution fits on a screen. 🖥️"),
            code_pair("attention.rs", "scaled_dot_product_attention", "attention.py", "scaled_dot_product_attention"),
        ),
        section(
            "how-to", "🧑‍🏫 How to use this course", "A few tips from your friendly neighbourhood textbook",
            bullets(
                "**Go in order the first time.** Part I builds the vocabulary; skipping it is like reading Rust's borrow checker errors without knowing what a reference is. Possible, but painful. 😬",
                "**Do the tiny numbers yourself.** The running example (“the cat sat”, 4 numbers per word) is small enough to multiply on paper. It is the fastest way to make the math stop being scary.",
                "**Run the code.** `cargo test` in `code/rust`, then break something on purpose and watch which test complains. Debuggers welcome.",
                "**Use the quizzes.** Every chapter ends with a few questions. Answers are hidden behind a click, honor system. 🤞",
                "**Lean on the reference shelf.** The [notation](../notation.html) page decodes every symbol; the [glossary](../glossary.html) every term.",
            ),
        ),
        section(
            "quiz", "❓ Quick check", "Three warm-up questions",
            quiz(
                ("What task did the paper mainly test the Transformer on?", "Machine translation (WMT 2014 English to German and English to French), plus English constituency parsing as a second task (§6.3). Not chatbots: those came later."),
                ("What did the Transformer remove that its predecessors relied on?", "Recurrence (and convolutions). The title is the thesis: attention alone is enough to model the relationships between words."),
                ("Why does reading one word per step make training slow?", "Each step depends on the previous step's result, so the steps along one sentence cannot run in parallel. A GPU is great at doing thousands of independent things at once; with a sequential chain it can only parallelise across a batch of sentences, and memory limits how big that batch can be."),
            ),
        ),
    ]
    return course.chapter_page(
        "00-welcome",
        paint="what we are about to build",
        lede="Meet the paper, see the whole machine in one picture, and get the map for the climb. No math yet. Well, one equation, but only to admire from a safe distance. 👀",
        learn=[
            "say in one sentence what the Transformer does differently",
            "point at every box of the architecture and name its chapter",
            "place the Transformer among the other sequence-model families",
        ],
        sections=sections,
        joke="Chapter 00, because every good engineer counts from zero. 🤓",
    )
