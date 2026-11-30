"""Chapter 03: neurons, layers, activations, loss, gradient descent, backpropagation."""

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, line_chart


def neuron() -> str:
    s = Svg(760, 300, "One artificial neuron: weighted sum, plus bias, through an activation")
    xs = [("x₁", 60), ("x₂", 150), ("x₃", 240)]
    for name, y in xs:
        s.circle(70, y, 26, "orange_soft", "orange", 2)
        s.text(70, y, name, 16, "orange", weight=800)
        s.arrow(96, y, 300, 150, "muted", 1.8)
    s.text(190, 70, "× w₁", 14, "purple", weight=800)
    s.text(200, 140, "× w₂", 14, "purple", weight=800)
    s.text(190, 228, "× w₃", 14, "purple", weight=800)
    s.circle(340, 150, 44, "purple_soft", "purple", 2.5)
    s.text(340, 140, "Σ + b", 18, "purple", weight=800)
    s.text(340, 166, "weighted sum", 10, "muted")
    s.arrow(384, 150, 470, 150, "ink", 2)
    s.box(470, 120, 120, 60, "ReLU", "teal_soft", "teal", 16, sub="max(0, ·)")
    s.arrow(590, 150, 680, 150, "ink", 2)
    s.text(720, 150, "y", 20, "coral", weight=800)
    s.text(380, 270, "y = max(0, x₁w₁ + x₂w₂ + x₃w₃ + b)", 16, "ink", mono=True, weight=700)
    return s.render()


def chain() -> str:
    s = Svg(1000, 250, "Backpropagation: the forward pass computes values, the backward pass sends blame back through the same graph")
    nodes = [("X", "input", "orange"), ("z₁ = XW₁ + b₁", "linear", "purple"), ("h = tanh(z₁)", "activation", "purple"),
             ("z₂ = hW₂ + b₂", "linear", "purple"), ("p = σ(z₂)", "probability", "teal"), ("L = BCE(p, y)", "loss", "coral")]
    for i, (lab, sub, col) in enumerate(nodes):
        x = 20 + i * 165
        s.box(x, 70, 145, 56, lab, f"{col}_soft", col, 13, sub=sub)
        if i:
            s.arrow(x - 20, 88, x, 88, "ink", 2)
            s.line(x, 112, x - 20, 112, "coral", 2, dash="5 4", arrow=True)
    s.text(20, 40, "➡️ forward: compute every value, left to right", 14, "ink", anchor="start", weight=800)
    s.text(20, 170, "⬅️ backward: chain rule, right to left. Each box multiplies the incoming gradient by its own local slope.", 14, "coral", anchor="start", weight=800)
    s.text(20, 200, "dL/dW₁ = (how L changes with z₂) × (how z₂ changes with h) × (how h changes with z₁) × (how z₁ changes with W₁)", 13, "muted", anchor="start", mono=True)
    return s.render()


def build(N) -> dict:
    c = N["ch03"]
    line_pts = [(a, b) for a, b in c["line_curve"]]
    xor_pts = [(a, b) for a, b in c["xor_curve"]]
    rows = [[str(r["step"]), f"{r['w']:.4f}", f"{r['b']:.4f}", f"{r['loss']:.6f}"] for r in c["line_table"]]
    g = c["xor_grad_w1"]
    sections = [
        section(
            "what", "🤖 What a neural network is", "A function with millions of knobs",
            p(
                "A neural network is a function whose behaviour is set by a big pile of numbers called **parameters** (or weights). Training is a robot turning those knobs, a tiny bit at a time, until the function's outputs stop being embarrassing on the training examples. That is genuinely all of it; the rest is details about which function and how to turn knobs efficiently. 🎛️",
                "The paper's base model has about 65 million knobs. We will count them ourselves in Chapter 13. Here we start with one.",
            ),
        ),
        section(
            "neuron", "⚪ Neurons and layers", "Weighted sum, bias, activation",
            figure(neuron(), "One neuron: multiply each input by a weight, add them up, add a bias, then apply a non-linear activation. A layer is many neurons side by side, which is exactly a matrix multiplication."),
            p(
                r"A **layer** of neurons is just $y = f(xW + b)$: a matrix multiply (Chapter 02), a bias vector added to every row, and an **activation function** $f$ applied element by element. The paper's feed-forward network (§3.3) is two such layers with ReLU in between:",
            ),
            eq(r"\text{FFN}(x) = \max(0,\; x W_1 + b_1)\, W_2 + b_2", "(2)",
               r"$\max(0, \cdot)$ is **ReLU**, the “rectified linear unit”: negative numbers become 0, positive ones pass through. Chapter 11 is all about this equation."),
            callout("🤔 Why the activation function?", r"Without it, two layers collapse into one: $(xW_1)W_2 = x(W_1W_2)$, and a product of matrices is just another matrix. Stacking linear layers buys nothing. The non-linearity (ReLU, tanh, ...) between them is what lets deep networks bend their way around complicated patterns, like XOR below."),
        ),
        section(
            "loss", "📉 Loss and gradient descent", "Learning is walking downhill",
            p(
                r"To learn, we need a number that says how wrong the model is: the **loss**. Then we nudge every parameter in the direction that makes the loss smaller. The direction comes from the **gradient**: for each parameter, the slope of the loss with respect to it. Step size is the **learning rate** $\eta$ (eta):",
            ),
            eq(r"w \leftarrow w - \eta \, \frac{\partial L}{\partial w}", None,
               r"$\frac{\partial L}{\partial w}$ reads “how much the loss changes when $w$ wiggles”. Positive slope: decrease $w$. Negative slope: increase it. That is gradient descent."),
            p(r"The smallest possible example: fit a line $y = wx + b$ to four points that really lie on $y = 2x + 1$, using mean squared error as the loss, starting from $w = b = 0$ with $\eta = 0.05$."),
            figure(line_chart([{"label": "loss (mean squared error)", "points": line_pts, "color": "coral"}], "Loss while fitting a line",
                              x_label="gradient-descent step", y_label="loss", y_log=True, legend="top-right"),
                   "The loss drops fast, then keeps creeping toward zero (log scale on the vertical axis). Computed by `mlp::line_fit_step`."),
            table(["Step", "w", "b", "loss"], rows, note="After 2,000 steps $w$ and $b$ have landed on the true 2 and 1. Nobody told the code the answer; it walked downhill to it."),
            code_pair("mlp.rs", "line_fit_step", "learning.py", "line_fit",
                      note="Left: the slopes written by hand. Right: PyTorch's **autograd** records every operation on `w` and `b`, and `loss.backward()` computes the slopes for us. That is the superpower that made deep learning practical."),
        ),
        section(
            "backprop", "⛓️ Backpropagation", "The chain rule, applied to a whole network",
            p(
                "A deep network is a chain of functions. To get the gradient for a weight deep inside, apply the calculus **chain rule**: multiply the local slopes along the path from the loss back to that weight. **Backpropagation** does this for every weight in one backward sweep, reusing shared pieces. It costs about twice the forward pass, which is why the training-cost rule of thumb in Chapter 20 is “6 FLOPs per parameter per token”: 2 forward, 4 backward.",
            ),
            figure(chain(), "Our tiny network for XOR: 2 inputs, 4 hidden tanh units, 1 sigmoid output, binary cross-entropy loss."),
            p(
                "XOR (output 1 when exactly one input is 1) is the classic problem a single linear layer cannot solve, because no straight line separates the 1s from the 0s. A hidden layer with a non-linearity can. Below, the Rust crate computes every gradient by hand; PyTorch computes them with autograd; the cross-check script confirms they agree to about $10^{-17}$.",
            ),
            table(
                ["Check", "Value"],
                [
                    ["Initial loss (random weights)", f"{c['xor_init_loss']:.4f} (≈ ln 2 = 0.693: a coin flip)"],
                    ["Backprop: $\\partial L / \\partial W_1[1][2]$", f"{g[1][2]:.10f}"],
                    ["Finite difference: nudge that weight by ±10⁻⁶", f"{c['xor_numeric_w1_1_2']:.10f}"],
                    ["Loss after 3,000 steps (η = 0.5)", f"{c['xor_final_loss']:.4f}"],
                    ["Predictions for (0,0), (0,1), (1,0), (1,1)", " · ".join(f"{v:.3f}" for v in c["xor_final_preds"]) + "  (targets 0, 1, 1, 0) 🎉"],
                ],
                note="The finite-difference check is how you test a hand-written gradient: wiggle the weight, watch the loss, compare slopes. The Rust test suite does exactly this.",
            ),
            code_pair("mlp.rs", "backprop", "learning.py", "autograd"),
            figure(line_chart([{"label": "XOR training loss", "points": xor_pts, "color": "purple"}], "XOR training loss",
                              x_label="step", y_label="binary cross-entropy", y_log=True),
                   "Learning XOR: slow start, a sudden “aha” as the hidden units find useful features, then polishing."),
        ),
        section(
            "words", "🗣️ The vocabulary of training", "Words the paper uses without defining",
            table(
                ["Term", "Meaning", "In the paper"],
                [
                    ["parameters, weights", "The learned numbers ($W$, $b$).", "65M (base), 213M (big), Table 3"],
                    ["hyperparameters", "Settings chosen by humans, not learned: sizes, learning rate, dropout.", "$N$, $d_{\\text{model}}$, $h$, warmup_steps, $P_{drop}$"],
                    ["step", "One parameter update from one batch.", "100,000 steps for the base model (§5.2)"],
                    ["batch", "The group of examples used for one step.", "about 25,000 source + 25,000 target tokens (§5.1)"],
                    ["training / dev / test set", "Learn on train; tune choices on dev; report on test, once.", "dev = newstest2013, test = newstest2014"],
                    ["overfitting", "Memorising training data instead of learning patterns that generalise.", "fought with dropout and label smoothing (§5.4)"],
                    ["regularization", "Anything that discourages overfitting.", "§5.4, Chapter 15"],
                ],
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Activation functions",
            menu([
                ("Sigmoid", "Squashes to (0, 1); flat at both ends, so gradients vanish.", "Old networks; gates inside LSTMs; our XOR output.", False),
                ("tanh", "Squashes to (−1, 1); zero-centred sigmoid.", "RNNs (Chapter 06), our XOR hidden layer.", False),
                ("ReLU", "max(0, x): cheap, does not saturate for positive inputs.", "This paper's feed-forward network (eq. 2), CNNs.", True),
                ("GELU", "A smooth ReLU that lets small negatives leak through.", "BERT, GPT-2 and GPT-3.", "published 2016; adopted later"),
                ("SiLU / Swish", "x · sigmoid(x), another smooth ReLU.", "Inside SwiGLU.", "described 2017; adopted later"),
                ("SwiGLU", "A gated pair of projections, one controlling the other.", "LLaMA, PaLM, most 2023+ LLMs (Chapter 19).", "came later"),
            ], note="The paper picked ReLU, the simple default of 2017. Chapter 19 plots the newer ones side by side."),
        ),
        section(
            "quiz", "❓ Quick check", "Learning",
            quiz(
                ("Why do we need a non-linear activation between layers?", "Without it, stacked linear layers multiply out to a single linear layer, so depth adds nothing. The non-linearity lets the network represent curved decision boundaries such as XOR."),
                (r"In $w \leftarrow w - \eta\, \partial L/\partial w$, what happens if $\eta$ is far too large?", "Each step overshoots the bottom of the valley; the loss bounces around or blows up. Too small, and training crawls. Chapter 15 shows the paper's trick: start small, warm up, then decay."),
                ("How do you test a hand-written gradient?", "Finite differences: compute the loss with one parameter nudged up by a tiny δ and again nudged down by δ, subtract, and divide by 2δ (a centred difference). It should match the analytic gradient to many digits."),
                ("What does PyTorch's `loss.backward()` do?", "Runs backpropagation through the recorded computation graph and stores, in each parameter's `.grad`, the derivative of the loss with respect to that parameter."),
            ),
        ),
    ]
    return course.chapter_page(
        "03-neural-nets",
        paint="knobs, slopes and the chain rule",
        lede="Everything you need about neural networks to read the paper: a layer is a matmul plus a bend, a loss says how wrong you are, and gradient descent walks downhill using slopes computed by backpropagation. 🧠⛰️",
        learn=[
            "write a layer as y = f(xW + b) and explain why f must be non-linear",
            "describe gradient descent and the role of the learning rate",
            "explain backpropagation as the chain rule, and verify a gradient numerically",
        ],
        sections=sections,
        joke="Gradient descent: the only hiking trip where you hope to end up at the lowest point. ⛰️",
    )
