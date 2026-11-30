"""Chapter 06: RNNs, vanishing gradients, LSTMs, seq2seq, Bahdanau attention, CNN seq2seq."""

from lib import course
from lib.core import bullets, callout, code_pair, code_rust, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, heatmap, line_chart


def unrolled() -> str:
    s = Svg(1000, 250, "An RNN unrolled over four time steps")
    for t in range(4):
        x = 90 + t * 220
        s.box(x, 90, 120, 60, f"RNN cell", "coral_soft", "coral", 15, sub="same weights")
        s.box(x + 20, 190, 80, 36, f"x{t + 1}", "orange_soft", "orange", 14)
        s.arrow(x + 60, 190, x + 60, 152, "orange")
        s.arrow(x + 60, 90, x + 60, 46, "teal")
        s.text(x + 60, 30, f"h{t + 1}", 15, "teal", weight=800)
        if t < 3:
            s.arrow(x + 120, 120, x + 220, 120, "coral", 2.6)
            s.text(x + 170, 108, f"h{t + 1}", 13, "coral", weight=800)
    s.arrow(20, 120, 88, 120, "coral", 2.6)
    s.text(40, 108, "h0 = 0", 12, "coral", weight=700)
    s.text(500, 244, "each arrow → is a dependency: step t cannot start before step t − 1 finishes", 13, "muted", italic=True)
    return s.render()


def seq2seq() -> str:
    s = Svg(1000, 270, "Seq2seq with a single summary vector versus with attention")
    s.text(250, 22, "🍾 2014: everything squeezed through one vector", 14, "coral", weight=800)
    for i, w in enumerate(["The", "cat", "sat"]):
        s.box(30 + i * 110, 60, 90, 36, w, "orange_soft", "orange", 13)
        if i:
            s.arrow(120 + (i - 1) * 110, 78, 30 + i * 110, 78, "coral")
    s.arrow(340, 78, 400, 78, "coral", 3)
    s.circle(420, 78, 18, "coral", "coral")
    s.text(420, 112, "bottleneck", 12, "coral", weight=800)
    s.arrow(440, 78, 470, 78, "coral", 3)
    s.box(470, 60, 0.1, 36, "", "white", "white")
    s.text(560, 78, "decoder →", 13, "muted", weight=700)
    s.text(250, 152, "🔦 2014-2015: attention lets the decoder look back at every source state", 14, "teal", weight=800)
    for i, w in enumerate(["The", "cat", "sat"]):
        s.box(30 + i * 110, 200, 90, 36, w, "orange_soft", "orange", 13)
    s.box(640, 200, 120, 36, "Die Katze …", "teal_soft", "teal", 13)
    for i, wgt in enumerate([0.15, 0.7, 0.15]):
        s.path(f"M{75 + i * 110},200 Q{(75 + i * 110 + 700) / 2},{140 + i * 6} 700,200", "teal", sw=1 + wgt * 8, arrow=True)
    s.text(830, 218, "weights 0.15 · 0.70 · 0.15", 12, "teal", weight=800)
    s.text(830, 236, "(illustrative)", 11, "muted")
    return s.render()


def lstm() -> str:
    s = Svg(1000, 230, "An LSTM cell: a conveyor belt of memory controlled by three gates")
    s.line(60, 60, 940, 60, "purple", 5, arrow=True)
    s.text(500, 36, "cell state cₜ: the memory conveyor belt 🛤️ (mostly additive updates, so gradients survive longer)", 13, "purple", weight=800)
    for i, (name, what, col) in enumerate([("forget gate", "how much old memory to keep", "coral"),
                                           ("input gate", "how much new information to write", "teal"),
                                           ("output gate", "how much memory to reveal as hₜ", "orange")]):
        x = 110 + i * 290
        s.box(x, 110, 220, 64, name, f"{col}_soft", col, 15, sub=what)
        s.arrow(x + 110, 110, x + 110, 66, col, 2)
    s.text(500, 214, "each gate is a sigmoid layer: 0 = closed, 1 = open. Still one step at a time.", 13, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch06"]
    states = c["rnn_states"]
    v09 = [(a, abs(b)) for a, b in c["vanish_w09"]]
    v05 = [(a, abs(b)) for a, b in c["vanish_w05"]]
    ex = [(a, b) for a, b in c["explode_linear_15"]]
    tok = ["the", "cat", "sat"]
    sections = [
        section(
            "rnn", "🔁 Recurrent networks", "Reading one token at a time, with a running summary",
            p(
                "Before 2017, the go-to architecture for sequences was the **recurrent neural network** (RNN). It walks along the sentence and keeps a **hidden state** $h_t$, a vector that summarises everything read so far. Each step mixes the new token into the summary using the same weights:",
            ),
            eq(r"h_t = \tanh\!\big(x_t W_x + h_{t-1} W_h + b\big)", None,
               r"The paper's §1 puts it in words: recurrent models “generate a sequence of hidden states $h_t$, as a function of the previous hidden state $h_{t-1}$ and the input for position $t$”."),
            figure(unrolled(), "The same cell applied at every step, passing its state to the right. Lovely for streaming; terrible for parallel hardware."),
            table(
                ["Step t", "Input xₜ", "Hidden state hₜ (2 numbers)"],
                [[str(t + 1), f"{c['rnn_x'][t][0]:g}", f"({states[t][0]:.4f}, {states[t][1]:.4f})"] for t in range(len(states))],
                note="A 2-unit RNN on a 4-step input, computed by `rnn::rnn_forward` and checked against `torch.nn.RNN`.",
            ),
            code_pair("rnn.rs", "rnn_forward", "rnn.py", "rnn_forward",
                      note="Notice the loop in both languages. No amount of clever vectorisation removes it: step t needs h at step t − 1. In PyTorch, `torch.nn.RNN` hides the loop in C++ but cannot parallelise it across time."),
        ),
        section(
            "problems", "😩 Two problems", "Sequential computation, and fading gradients",
            p("**Problem 1: no parallelism along the sentence.** A 50-token sentence needs 50 sequential steps, each waiting for the last. Within a step the GPU can still work on a whole batch of sentences at once, but the chain of steps cannot be shortened, and memory limits how large that batch can get. The paper's very first argument:"),
            quote("§1 Introduction", "This inherently sequential nature precludes parallelization within training examples, which becomes critical at longer sequence lengths, as memory constraints limit batching across examples."),
            p(r"**Problem 2: long-distance information fades.** To learn that word 2 influences word 50, the gradient must travel back through 48 steps, multiplying by a local slope at each one. In a one-number RNN $h_t = \tanh(w\,h_{t-1})$ that slope is $w(1 - h_t^2)$. Below 1, the product shrinks geometrically (the **vanishing gradient**); above 1 it can blow up (**exploding gradient**)."),
            figure(line_chart([
                {"label": "w = 0.9 with tanh (vanishing)", "points": v09, "color": "coral", "markers": True},
                {"label": "w = 0.5 with tanh (vanishing faster)", "points": v05, "color": "purple", "markers": True},
                {"label": "factor 1.5 per step (exploding)", "points": ex, "color": "teal", "markers": True},
            ], "How much the first state still influences the last", x_label="steps between the two positions", y_label="gradient size (log scale)", y_log=True),
                f"After 50 steps the influence of the first state has shrunk to about {v09[-1][1]:.1e} (w = 0.9) or {v05[-1][1]:.0e} (w = 0.5); with a factor of 1.5 per step it explodes to about {ex[-1][1]:.1e} instead. Computed by `rnn::gradient_through_time`; the w = 0.9 series is verified with PyTorch autograd."),
            quote("§4 Why Self-Attention", "The shorter these paths between any combination of positions in the input and output sequences, the easier it is to learn long-range dependencies [12]."),
        ),
        section(
            "lstm", "🛤️ LSTMs and GRUs", "Gates as a partial fix",
            figure(lstm(), "Long short-term memory (Hochreiter and Schmidhuber 1997, the paper's reference [13]) adds a memory “conveyor belt” whose updates are mostly additive, so gradients survive many more steps. The GRU (reference [7]) is a lighter two-gate cousin."),
            p("LSTMs and GRUs made RNNs practical for translation, and by 2016 they powered Google Translate (GNMT, reference [38], 8 LSTM layers per side). But they are still sequential: gates fix the fading, not the waiting."),
        ),
        section(
            "seq2seq", "🍾 Encoder-decoder and attention", "seq2seq (2014) and Bahdanau attention (2014)",
            figure(seq2seq(), "Top: the 2014 sequence-to-sequence model squeezes the whole source sentence into one vector. Bottom: attention lets the decoder take a weighted look at every source position at every step."),
            p(
                "**Seq2seq** (Sutskever et al. 2014 and Cho et al. 2014, references [35] and [5]) introduced the encoder-decoder shape the Transformer keeps: one network reads the source, another writes the target. Early versions passed only the encoder's final state to the decoder, one fixed-size vector for the whole sentence. Long sentences did not fit through that keyhole. 🔑",
                r"**Attention** for translation (Bahdanau, Cho and Bengio 2014, reference [2]) removed the keyhole: at every output step, the decoder scores every encoder state, softmaxes the scores into weights (Chapter 04), and takes the weighted average. (A soft, learned alignment had already appeared in Graves's 2013 handwriting generator, reference [10]; Bahdanau's version is the one that took over translation.) Their scoring function was a tiny neural network, now called **additive attention**: $\text{score}(q, k) = \tanh(qW_q + kW_k) \cdot v$, with row vectors $q$ and $k$ as everywhere in this course.",
            ),
            figures(
                (heatmap(c["additive_scores"], tok, tok, "Additive attention scores", cell=60, hi="orange"), "Additive scores on the running example's queries and keys (toy weights)."),
                (heatmap(c["dot_scores"], tok, tok, "Dot-product scores", cell=60, digits=0, hi="purple"), "Plain dot-product scores, $QK^T$, on the same queries and keys."),
            ),
            code_rust("attention.rs", "additive_scores"),
            p("Both rank the keys sensibly. The difference is cost in practice: dot-product scores for all pairs are one matrix multiplication; additive scores need a little network evaluated for every (query, key) pair. The paper's §3.2.1 makes exactly this argument for choosing dot products."),
            quote("§3.2.1 Scaled Dot-Product Attention", "While the two are similar in theoretical complexity, dot-product attention is much faster and more space-efficient in practice, since it can be implemented using highly optimized matrix multiplication code."),
        ),
        section(
            "cnn", "🧱 The convolution detour", "Parallel, but far-away words need many layers",
            p(
                "In 2016 and 2017, ByteNet (reference [18]) and ConvS2S (Facebook, reference [9]) replaced recurrence with **convolutions**: each layer looks at a small window of neighbours, so all positions compute in parallel. The catch: to connect word 1 with word 50, the signal must climb through enough layers for the windows to overlap. That takes $O(n/k)$ layers for kernel width $k$, or $O(\\log_k n)$ with dilated (gappy) kernels.",
            ),
            quote("§2 Background", "In these models, the number of operations required to relate signals from two arbitrary input or output positions grows in the distance between positions, linearly for ConvS2S and logarithmically for ByteNet. ... In the Transformer this is reduced to a constant number of operations."),
            p("Self-attention also existed already, as “intra-attention” in reading-comprehension and summarisation models, almost always alongside an RNN (§1 notes a few exceptions, such as the decomposable attention model of Parikh et al., reference [27]). The paper's claim to fame is a full sequence-transduction model built on attention **alone**."),
            quote("§2 Background", "To the best of our knowledge, however, the Transformer is the first transduction model relying entirely on self-attention to compute representations of its input and output without using sequence-aligned RNNs or convolution."),
        ),
        section(
            "timeline", "🕰️ Timeline", "How we got to June 2017",
            {"type": "timeline", "items": [
                {"when": "1997", "text": "LSTM (Hochreiter and Schmidhuber): gates to keep gradients alive. Reference [13]."},
                {"when": "2013", "text": "word2vec: learned word embeddings with arithmetic like king − man + woman ≈ queen (Chapter 05)."},
                {"when": "2014", "text": "Seq2seq (Sutskever; Cho): encoder-decoder RNNs for translation. GRU (Cho). Bahdanau's additive attention."},
                {"when": "2015", "text": "Luong et al.: simpler multiplicative (dot-product) attention variants. Byte-pair encoding for translation (Sennrich)."},
                {"when": "2016", "text": "GNMT: Google's production LSTM translator with word-pieces. Residual connections (He et al.) and LayerNorm (Ba et al.) published."},
                {"when": "2016 to 2017", "text": "ByteNet and ConvS2S: convolutional sequence models, parallel but with long paths."},
                {"when": "June 2017", "text": "“Attention Is All You Need” posted to arXiv; presented at NIPS 2017 (today's NeurIPS) in December. 🎉"},
            ]},
        ),
        section(
            "menu", "🧭 The bigger menu", "Recurrent cells and attention scoring functions",
            menu([
                ("Vanilla RNN", "One tanh layer per step.", "Textbooks; this chapter's demo.", False),
                ("LSTM", "Memory cell with forget, input and output gates.", "GNMT (2016), most 2014 to 2017 translation.", "the main rival"),
                ("GRU", "Two gates, no separate cell state; lighter LSTM.", "Many 2015 to 2017 models.", "cited, not used"),
                ("No recurrence", "Replace the whole idea with attention.", "This paper.", True),
            ], heading="Recurrent cells"),
            menu([
                ("Additive (concat)", r"$\tanh(qW_q + kW_k) \cdot v$, Bahdanau 2014.", "The first widely used attention for translation.", "compared, not used"),
                ("Dot", r"$q \cdot k$, Luong 2015.", "Simplest multiplicative attention.", "used, but scaled"),
                ("General (bilinear)", r"$q^T W k$, Luong 2015.", "Older NMT systems.", False),
                ("Location-based", "Score from the decoder state alone, ignoring keys.", "Luong 2015 variant.", False),
                ("Scaled dot", r"$q \cdot k / \sqrt{d_k}$.", "This paper (Chapter 08); the standard in Transformers.", True),
            ], heading="Attention scoring functions", note="Five ways to score a query against a key. The paper took the fastest one and fixed its one weakness with a square root."),
        ),
        section(
            "quiz", "❓ Quick check", "The world before",
            quiz(
                ("Why can't an RNN process the tokens of one sentence in parallel?", "Each hidden state depends on the previous one (h_t needs h_{t−1}), so the steps form a chain that must run in order."),
                ("What is the vanishing gradient problem, in one sentence?", "The gradient linking distant positions is a product of many per-step factors; if they are below 1 it shrinks exponentially, so the model barely learns long-range dependencies."),
                ("What bottleneck did attention remove from 2014 seq2seq models?", "The single fixed-size vector carrying the whole source sentence to the decoder. With attention the decoder can look at every encoder state directly."),
                ("Why did the paper choose dot-product over additive attention?", "Similar theoretical complexity, but dot products for all pairs are one matrix multiplication, which is much faster and more memory-efficient on real hardware."),
            ),
        ),
    ]
    return course.chapter_page(
        "06-before-2017",
        paint="RNNs and early attention",
        lede="To appreciate the Transformer, meet what it replaced: recurrent networks that read one word at a time, gates that kept their memory alive, the 2014 encoder-decoder, and the attention mechanism that rescued it. Spoiler: the villain is the word “sequential”. 🦹",
        learn=[
            "explain why RNNs cannot parallelise along a sentence",
            "show the vanishing gradient with numbers",
            "describe seq2seq, Bahdanau attention and the CNN alternatives the paper compares against",
        ],
        sections=sections,
        joke="RNNs: great at remembering the last thing you said, like a goldfish with a PhD. 🐟",
    )
