"""Chapter 06: RNNs, vanishing gradients, LSTMs, seq2seq, Bahdanau attention, CNN seq2seq."""

import math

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


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"


def vec(v) -> str:
    return "(" + ", ".join(g(x) for x in v) + ")"


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def rnn_rows(c):
    """Every RNN step: x_t W_x, h_{t-1} W_h, plus b, tanh; checked against the crate's states."""
    wx, wh, b = c["rnn_w_x"][0], c["rnn_w_h"], c["rnn_b"]
    h, rows = [0.0] * len(b), []
    for t, (x,) in enumerate(c["rnn_x"]):
        xw = [x * w for w in wx]
        hw = [sum(h[i] * wh[i][j] for i in range(len(h))) for j in range(len(b))]
        pre = [a + bb + cc for a, bb, cc in zip(xw, hw, b)]
        h = [math.tanh(z) for z in pre]
        assert all(close(a, bb) for a, bb in zip(h, c["rnn_states"][t]))
        rows.append([str(t + 1), g(x), vec(xw), vec(hw), vec(pre), f"**{vec(h)}**"])
    return rows


def vanish_rows(c, w: float = 0.9, h0: float = 0.5, show=(1, 2, 3, 4, 5, 10, 20, 50)):
    """The chain rule through time for h_t = tanh(w h_{t-1}): one local slope per step, multiplied up;
    checked against rnn::gradient_through_time at every step the crate exported."""
    marks = dict(c["vanish_w09"])
    h, grad, rows = h0, 1.0, []
    for t in range(1, max(show) + 1):
        h = math.tanh(w * h)
        slope = w * (1 - h * h)
        grad *= slope
        if t in marks:
            assert close(grad, marks[t])
        if t in show:
            rows.append([str(t), g(h), f"{g(w)} × (1 − {g(h)}²) = {g(slope)}", f"**{grad:.3g}**"])
    return rows


def additive_rows(c, q, k, tok, i: int = 0):
    """Bahdanau scores for query i against every key, term by term, then softmax into weights."""
    wq, wk, v = c["additive_w_q"], c["additive_w_k"], c["additive_v"]
    qp = [sum(q[i][r] * wq[r][j] for r in range(len(wq))) for j in range(len(v))]
    rows, scores = [], []
    for j, kj in enumerate(k):
        kp = [sum(kj[r] * wk[r][jj] for r in range(len(wk))) for jj in range(len(v))]
        pre = [a + b for a, b in zip(qp, kp)]
        sc = sum(vv * math.tanh(z) for vv, z in zip(v, pre))
        assert close(sc, c["additive_scores"][i][j])
        scores.append(sc)
        rows.append([tok[j], vec(kj), f"{vec(qp)} + {vec(kp)} = {vec(pre)}", vec([math.tanh(z) for z in pre]), f"**{g(sc)}**"])
    ex = [math.exp(z) for z in scores]
    weights = [e / sum(ex) for e in ex]
    return rows, qp, weights


def build(N) -> dict:
    c = N["ch06"]
    states = c["rnn_states"]
    v09 = [(a, abs(b)) for a, b in c["vanish_w09"]]
    v05 = [(a, abs(b)) for a, b in c["vanish_w05"]]
    ex = [(a, b) for a, b in c["explode_linear_15"]]
    tok = ["the", "cat", "sat"]
    q, k = N["ch07"]["q"], N["ch07"]["k"]
    add_rows, add_qp, add_w = additive_rows(c, q, k, tok)
    paths = N["ch14"]["n50"]
    forget = 0.98
    in_width = len(c["rnn_x"][0])
    memory_width = len(states[0])
    assert len(c['rnn_w_x']) == in_width and len(c['rnn_w_h']) == memory_width
    assert all(len(row) == memory_width for row in c['rnn_w_x'] + c['rnn_w_h'])
    sections = [
        section(
            "rnn", "🔁 Recurrent networks", "Reading one token at a time, with a running summary",
            p("A lookup gives “bank” the same starting vector in “river bank” and “bank account”. A translator needs the neighbouring words to change how it reads that token. Before looking at the Transformer's solution, try the simplest implementation you might write, a loop that updates a running summary as each word arrives."),
            p(
                "Before 2017, the go-to architecture for sequences was the **recurrent neural network** (RNN). It walks along the sentence and keeps a **hidden state** $h_t$, a vector that summarises everything read so far. Each step mixes the new token into the summary using the same weights:",
            ),
            p("The new token and the old summary can have different widths. To **add** their contributions, though, both have to produce a row as wide as the next summary. That's why there are two weight matrices in the equation. One reads the token. The other reads yesterday's summary. Each writes into the same set of output slots."),
            eq(r"h_t = \tanh\!\big(x_t W_x + h_{t-1} W_h + b\big)", None,
               r"The paper's own introduction (§1) describes these models in exactly these terms: recurrent models “generate a sequence of hidden states $h_t$, as a function of the previous hidden state $h_{t-1}$ and the input for position $t$”."),
            p("Think of reading a novel while keeping a one-paragraph summary in your head, rewritten after every word. The summary is all you carry forward: you cannot look back at page 3, and you cannot start chapter 10 before finishing chapter 9."),
            figure(unrolled(), "The same cell applied at every step, passing its state to the right. How to read it: orange arrows bring in each input, coral arrows carry the summary to the next step, teal arrows are the states you can read out. Lovely for streaming; terrible for parallel hardware."),
            p(f"In this toy run the input carries {in_width} number and we chose {memory_width} memory slots. So the token map has shape {in_width} × {memory_width}. The summary map reads {memory_width} old slots and makes {memory_width} new ones, giving {memory_width} × {memory_width}. Repeating the loop {len(states)} times reuses both maps."),
            p(f"**Worked by hand.** A tiny RNN with a 1-number input and a 2-number state. Its weights: $W_x$ = {vec(c['rnn_w_x'][0])}, $W_h$ has rows {vec(c['rnn_w_h'][0])} and {vec(c['rnn_w_h'][1])}, $b$ = {vec(c['rnn_b'])}, and the state starts at $h_0$ = (0, 0). Every step does the same four things:"),
            table(
                ["Step t", "Input xₜ", "xₜ · W_x", "hₜ₋₁ · W_h", "Sum + b", "hₜ = tanh(sum)"],
                rnn_rows(c),
                note="How to read a row: the third column brings in the new token, the fourth brings in the old summary (row 1's is zero because h₀ = 0), the fifth adds them and the bias, and tanh squashes the result into −1 to 1. The last column is the next row's hₜ₋₁. Computed by `rnn::rnn_forward`, re-derived here, and checked against `torch.nn.RNN`.",
            ),
            p("**Can this reader tell which bank we mean yet?** At “bank” in “river bank”, the running state has already seen “river”. At “bank” in “bank account”, a left-to-right reader hasn't seen “account” yet. Its later state can use that clue, but the earlier row is already written. A backward pass over the input can bring in right-hand context when the full sentence is available."),
            code_pair("rnn.rs", "rnn_forward", "rnn.py", "rnn_forward",
                      note="Notice the loop in both languages. No amount of clever vectorisation removes it: step t needs h at step t − 1. In PyTorch, `torch.nn.RNN` hides the loop in C++ but cannot parallelise it across time."),
            p("**At the paper's scale:** the system the Transformer had to beat was Google's own RNN translator of the day, GNMT (the paper cites it as reference [38]). It used states of 1,024 numbers and stacked 8 LSTM layers on each side. A 50-token sentence meant 50 strictly ordered steps per layer, however many GPUs were available."),
        ),
        section(
            "problems", "😩 Two problems", "Sequential computation, and fading gradients",
            p("**Problem 1: no parallelism along the sentence.** A 50-token sentence needs 50 sequential steps, each waiting for the last. Within a step the GPU can still work on a whole batch of sentences at once, but the chain of steps cannot be shortened, and memory limits how large that batch can get. The paper's very first argument:"),
            quote("§1 Introduction", "This inherently sequential nature precludes parallelization within training examples, which becomes critical at longer sequence lengths, as memory constraints limit batching across examples."),
            p(r"**Problem 2: long-distance information fades.** To learn that word 2 influences word 50, the gradient must travel back through 48 steps, multiplying by a local slope at each one (the chain rule of Chapter 03). In a one-number RNN $h_t = \tanh(w\,h_{t-1})$ that slope is $w(1 - h_t^2)$: the weight times the slope of tanh. Step by step, for $w = 0.9$ and a start of $h_0 = 0.5$:"),
            table(
                ["Step t", "State hₜ", "Local slope w(1 − hₜ²)", "Influence of h₀ on hₜ (product so far)"],
                vanish_rows(c),
                note="How to read it: each row multiplies the previous influence by that step's slope. Every slope is below 1 (w is 0.9 and the tanh slope is at most 1), so the product shrinks geometrically, like compound interest in reverse. That is the **vanishing gradient**. With slopes above 1 it would grow geometrically instead: the **exploding gradient**.",
            ),
            figure(line_chart([
                {"label": "w = 0.9 with tanh (vanishing)", "points": v09, "color": "coral", "markers": True},
                {"label": "w = 0.5 with tanh (vanishing faster)", "points": v05, "color": "purple", "markers": True},
                {"label": "factor 1.5 per step (exploding)", "points": ex, "color": "teal", "markers": True},
            ], "How much the first state still influences the last", x_label="steps between the two positions", y_label="gradient size (log scale)", y_log=True),
                f"After 50 steps the influence of the first state has shrunk to about {v09[-1][1]:.1e} (w = 0.9) or {v05[-1][1]:.0e} (w = 0.5); with a factor of 1.5 per step it explodes to about {ex[-1][1]:.1e} instead. How to read it: on a log scale a steady factor per step is a straight line. Computed by `rnn::gradient_through_time`; the w = 0.9 series is verified with PyTorch autograd."),
            p("A gradient of 0.002 means the training signal from word 50 barely reaches word 1, so the network never learns that they were related. Exploding gradients are easier to patch (clip them to a maximum size); vanishing ones need a change of architecture."),
            quote("§4 Why Self-Attention", "The shorter these paths between any combination of positions in the input and output sequences, the easier it is to learn long-range dependencies [12]."),
            p("There are two different waits here. To **compute** the last state you need the preceding states in order. To **learn** from an error at the end, the correction has to travel back through those same steps. A perfect memory could help with the second problem and still leave the first one untouched."),
        ),
        section(
            "lstm", "🛤️ LSTMs and GRUs", "Gates as a partial fix",
            p("Suppose the first word tells us that the subject is plural. We may need that fact much later when choosing a verb. Rewriting the whole summary at every step puts it at risk. **Can we leave one item alone until we have a reason to change it?** Follow the horizontal memory path and look for the switches that decide what stays, what gets written and what gets read."),
            p("Why are the gates vectors? Imagine having to keep the subject's number while updating the current verb. A single switch for the whole memory would force both decisions together. A separate gate value at each memory slot lets the network keep one coordinate while replacing another."),
            figure(lstm(), "Long short-term memory (Hochreiter and Schmidhuber 1997, the paper's reference [13]) adds a memory “conveyor belt” whose updates are mostly additive, so gradients survive many more steps. The GRU (reference [7]) is a lighter two-gate cousin."),
            p(r"The LSTM keeps a second vector, the **cell state** $c_t$, and updates it with two element-wise multiplications ($\odot$, multiply matching entries) and an addition:"),
            eq(r"c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t \qquad h_t = o_t \odot \tanh(c_t)", None,
               r"$f_t$, $i_t$, $o_t$ are the forget, input and output gates: each is $\sigma(x_t W + h_{t-1} U + b)$, a sigmoid layer with its own weights, giving numbers between 0 (closed) and 1 (open). $\tilde{c}_t$ is the candidate new content, a tanh layer like the vanilla RNN's."),
            p(
                r"Why it helps: along the conveyor belt, the slope from $c_{t-1}$ to $c_t$ is just the forget gate $f_t$, with no squashing in between. The network can learn to hold the forget gate near 1 for information worth keeping.",
                f"Compare 50 steps: the vanilla RNN above multiplied slopes of about 0.7 to 0.9 and kept {v09[-1][1]:.1e} of the signal. A forget gate sitting at {forget} keeps {forget}^50 = {forget ** 50:.2f} of it, about {forget ** 50 / v09[-1][1]:.0f} times more. (Illustrative numbers: a real forget gate varies from step to step.)",
                "The price: four weight blocks (three gates plus the candidate) instead of one, so about four times the parameters and work of a vanilla RNN layer of the same size.",
            ),
            p("LSTMs and GRUs made RNNs practical for translation, and by 2016 they powered Google Translate (GNMT, reference [38], 8 LSTM layers per side). But they are still sequential: gates fix the fading, not the waiting."),
        ),
        section(
            "seq2seq", "🍾 Encoder-decoder and attention", "seq2seq (2014) and Bahdanau attention (2014)",
            p("Keeping a useful memory while reading is only half the interpreter's job. When the German writer reaches a name near the start of a long English sentence, what can it consult? Compare handing the writer one final summary with letting it look back at the notes for each word. That second option is where attention enters the story."),
            figure(seq2seq(), "Top: the 2014 sequence-to-sequence model squeezes the whole source sentence into one vector. Bottom: attention lets the decoder take a weighted look at every source position at every step."),
            p(
                "**Seq2seq** (Sutskever et al. 2014 and Cho et al. 2014, references [35] and [5]) introduced the encoder-decoder shape the Transformer keeps: one network reads the source, another writes the target. Early versions passed only the encoder's final state to the decoder, one fixed-size vector for the whole sentence. Long sentences did not fit through that keyhole. 🔑 Think of summarising a 50-word sentence into a single 1,000-number note and then translating from the note alone, never seeing the original again.",
                r"**Attention** for translation (Bahdanau, Cho and Bengio 2014, reference [2]) removed the keyhole: at every output step, the decoder scores every encoder state, softmaxes the scores into weights (Chapter 04), and takes the weighted average. (A soft, learned alignment had already appeared in Graves's 2013 handwriting generator, reference [10]; Bahdanau's version is the one that took over translation.) Their scoring function was a tiny neural network, now called **additive attention**: $\text{score}(q, k) = \tanh(qW_q + kW_k) \cdot v$, with row vectors $q$ and $k$ as everywhere in this course.",
            ),
            p(f"**Additive scores, worked.** Use the running example's queries and keys from Chapter 02, with toy weights: $W_q$ has rows {vec(c['additive_w_q'][0])} and {vec(c['additive_w_q'][1])}, $W_k$ has rows {vec(c['additive_w_k'][0])} and {vec(c['additive_w_k'][1])}, and $v$ = {vec(c['additive_v'])}. The query of “the” is {vec(q[0])}, so $qW_q$ = {vec(add_qp)}. Against every key:"),
            table(
                ["Key", "k", "qW_q + kW_k", "tanh of each entry", "Score = tanh(...) · v"],
                add_rows,
                note=f"How to read a row: project the query and the key, add, squash with tanh, then dot with v. Softmax turns the three scores into attention weights {', '.join(f'{w:.2f}' for w in add_w)}. Every score is a small neural network evaluated once per (query, key) pair.",
            ),
            figures(
                (heatmap(c["additive_scores"], tok, tok, "Additive attention scores", cell=60, hi="orange"), "Additive scores for all nine pairs: row = query, column = key. The table above is the top row."),
                (heatmap(c["dot_scores"], tok, tok, "Dot-product scores", cell=60, digits=0, hi="purple"), "This is Chapter 02's $QK^T$ grid. Each cell calls `score(Q[i], K[j])`. On the additive side the inputs go through a small network instead. The rows and columns keep the same meanings."),
            ),
            p(f"**Read just the first row of each grid.** For the same query from “the”, the additive rule favours “sat” ({c['additive_scores'][0][2]:.3f}) over “cat” ({c['additive_scores'][0][1]:.3f}). The dot product favours “cat” ({c['dot_scores'][0][1]:g}) over “sat” ({c['dot_scores'][0][2]:g}). Compare the winner **within** each grid. These rules use different scales, and the hand-picked weights are a demonstration, not a translation benchmark."),
            code_rust("attention.rs", "additive_scores"),
            p("There is a cost difference too. Dot-product scores for all pairs are one matrix multiplication; additive scores need a little network evaluated for every (query, key) pair, so a straightforward batched implementation builds an intermediate $n \\times n \\times$ (hidden size) array. In this example tanh keeps the additive scores in a narrow band, while the dot products spread out more, which matters again in Chapter 08. The paper's §3.2.1 makes exactly the cost argument for choosing dot products."),
            quote("§3.2.1 Scaled Dot-Product Attention", "While the two are similar in theoretical complexity, dot-product attention is much faster and more space-efficient in practice, since it can be implemented using highly optimized matrix multiplication code."),
        ),
        section(
            "cnn", "🧱 The convolution detour", "Parallel, but far-away words need many layers",
            p("Letting the writer look back helps it find a detail. The reader still has to finish one recurrent step before starting the next. Could we process all the words at once if each word initially looked only at its immediate neighbours?"),
            p(
                "In 2016 and 2017, ByteNet (reference [18]) and ConvS2S (Facebook, reference [9]) replaced recurrence with **convolutions**: each layer looks at a small window of neighbours, so all positions compute in parallel. The catch: to connect word 1 with word 50, the signal must climb through enough layers for the windows to overlap. That takes $O(n/k)$ layers for kernel width $k$, or $O(\\log_k n)$ with dilated (gappy) kernels.",
                "Picture a game of telephone. With a window of 3, layer 1 lets each word hear its immediate neighbours, layer 2 lets it hear neighbours of neighbours, and so on: the reach grows by a fixed amount per layer. Dilated kernels skip ahead (taps 1 apart, then 2 apart, then 4 apart, doubling per layer as in ByteNet), so the reach multiplies instead of adding.",
            ),
            table(
                ["Architecture", "Steps between word 1 and word 50", "Why"],
                [
                    ["RNN", "49 sequential steps", "the signal is passed along one position at a time"],
                    ["Convolution, kernel width 3 (ConvS2S-style)", f"about {paths['conv_path_contiguous_k3']:.0f} layers", "the reach grows by a window per layer: n / k"],
                    ["Dilated convolution, kernel width 3 (ByteNet-style)", f"about {paths['conv_path_dilated_k3']:.1f} layers", "the reach multiplies per layer: log base k of n"],
                    ["Self-attention (this paper)", "1 layer", "every position looks at every other position directly"],
                ],
                note="How to read it: fewer steps between two words means a shorter path for the gradient, the point of the §4 quote above. These are estimates from the paper's Table 1 (its side-by-side comparison of layer types, taken apart in Chapter 14) for n = 50, computed by the Rust crate.",
            ),
            quote("§2 Background", "In these models, the number of operations required to relate signals from two arbitrary input or output positions grows in the distance between positions, linearly for ConvS2S and logarithmically for ByteNet. ... In the Transformer this is reduced to a constant number of operations."),
            p("Self-attention also existed already, as “intra-attention” in reading-comprehension and summarisation models, almost always alongside an RNN (§1 notes a few exceptions, such as the decomposable attention model of Parikh et al., reference [27]). The paper's claim to fame is a full sequence-transduction model built on attention **alone**."),
            quote("§2 Background", "To the best of our knowledge, however, the Transformer is the first transduction model relying entirely on self-attention to compute representations of its input and output without using sequence-aligned RNNs or convolution."),
        ),
        section(
            "timeline", "🕰️ Timeline", "How we got to June 2017",
            p("The dates matter because attention was already helping translators before the Transformer arrived. As you scan the timeline, look for the change from **adding attention to a recurrent network** to **letting attention itself connect the words**."),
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
            p("Separate two questions that the timeline puts side by side. How do we carry a memory from one step to the next? If we can look back at several memories, how do we score them against what we need now?"),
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
            ], heading="Attention scoring functions", note="Five ways to score a query against a key. The authors picked a score they could compute efficiently for all pairs and used a square root to control its spread."),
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
