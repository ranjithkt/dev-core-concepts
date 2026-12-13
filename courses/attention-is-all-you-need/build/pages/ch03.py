"""Chapter 03: neurons, layers, activations, loss, gradient descent, backpropagation."""

import math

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


def g(v: float) -> str:
    return f"{v + 0.0:.4g}" if v != 0 else "0"  # never print -0


def gp(v: float) -> str:
    return f"({g(v)})" if v < 0 else g(v)


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return abs(a - b) < tol


def sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-z))


def line_step1(c):
    """Step 0 -> 1 of the line fit, point by point, re-derived and checked against the crate's table."""
    xs, ys, lr = c["line_xs"], c["line_ys"], c["line_lr"]
    w, b = c["line_table"][0]["w"], c["line_table"][0]["b"]
    n, rows, loss, dw, db = len(xs), [], 0.0, 0.0, 0.0
    for x, y in zip(xs, ys):
        pred = w * x + b
        err = pred - y
        rows.append([g(x), g(y), g(pred), g(err), g(err * err), f"2×{gp(err)}×{g(x)} = {g(2 * err * x)}", f"2×{gp(err)} = {g(2 * err)}"])
        loss += err * err / n
        dw += 2 * err * x / n
        db += 2 * err / n
    rows.append(["**mean**", "", "", "", f"**{g(loss)}** = loss", f"**{g(dw)}** = ∂L/∂w", f"**{g(db)}** = ∂L/∂b"])
    nw, nb = w - lr * dw, b - lr * db
    assert close(loss, c["line_table"][0]["loss"]) and close(nw, c["line_table"][1]["w"]) and close(nb, c["line_table"][1]["b"])
    return rows, dict(w=w, b=b, lr=lr, dw=dw, db=db, nw=nw, nb=nb, loss1=c["line_table"][1]["loss"])


def xor_forward(c, e: int):
    """Forward pass of the untrained XOR network for example e, unit by unit."""
    x, w1, b1, w2, b2 = c["xor_x"][e], c["xor_init_w1"], c["xor_init_b1"], c["xor_init_w2"], c["xor_init_b2"]
    hs = [math.tanh(sum(x[i] * w1[i][j] for i in range(len(x))) + b1[j]) for j in range(len(b1))]
    z2 = sum(h * w2[j][0] for j, h in enumerate(hs)) + b2
    p = sigmoid(z2)
    assert close(p, c["xor_init_preds"][e])
    return hs, z2, p


def forward_rows(c, e: int):
    x, w1, b1, w2 = c["xor_x"][e], c["xor_init_w1"], c["xor_init_b1"], c["xor_init_w2"]
    hs, z2, p = xor_forward(c, e)
    rows = []
    for j, h in enumerate(hs):
        z = sum(x[i] * w1[i][j] for i in range(len(x))) + b1[j]
        terms = " + ".join(f"{g(x[i])}×{gp(w1[i][j])}" for i in range(len(x))) + f" + {g(b1[j])}"
        rows.append([f"h{j + 1}", f"{terms} = {g(z)}", g(h), g(w2[j][0]), g(h * w2[j][0])])
    return rows, z2, p


def chain_rows(c, i: int = 1, j: int = 2):
    """dL/dW1[i][j] as the chain rule multiplied out for each training example, then summed;
    checked against the crate's backprop gradient."""
    xs, ys, w2 = c["xor_x"], c["xor_y"], c["xor_init_w2"]
    n, rows, total = len(ys), [], 0.0
    for e, (x, y) in enumerate(zip(xs, ys)):
        hs, _, p = xor_forward(c, e)
        d_out = (p - y) / n
        slope = 1 - hs[j] ** 2
        contrib = d_out * w2[j][0] * slope * x[i]
        total += contrib
        rows.append([f"({g(x[0])}, {g(x[1])})", g(y), g(p), g(d_out), g(w2[j][0]), g(slope), g(x[i]), f"**{g(contrib)}**"])
    assert close(total, c["xor_grad_w1"][i][j], 1e-15)
    return rows, total


def build(N) -> dict:
    c = N["ch03"]
    line_pts = [(a, b) for a, b in c["line_curve"]]
    xor_pts = [(a, b) for a, b in c["xor_curve"]]
    rows = [[str(r["step"]), f"{r['w']:.4f}", f"{r['b']:.4f}", f"{r['loss']:.6f}"] for r in c["line_table"]]
    gw = c["xor_grad_w1"]
    s1_rows, s1 = line_step1(c)
    lr_series = [{"label": f"η = {r['lr']:g}", "points": [(a, b) for a, b in r["losses"]], "color": col}
                 for r, col in zip(c["lr_compare"], ["teal", "coral", "purple", "orange"])]
    lr_end = {r["lr"]: r["losses"][-1][1] for r in c["lr_compare"]}
    lr_steps = len(c["lr_compare"][0]["losses"]) - 1
    f_rows, f_z2, f_p = forward_rows(c, 1)
    ch_rows, ch_total = chain_rows(c)
    shapes = [len(c['xor_init_w1']) * len(c['xor_init_w1'][0]), len(c['xor_init_b1']), len(c['xor_init_w2']), 1]
    n_params = sum(shapes)
    # The prose below says the biases start at zero and that (0, 1) starts right but (1, 0) starts wrong.
    assert all(b == 0 for b in c['xor_init_b1']) and c['xor_init_b2'] == 0
    assert c['xor_init_preds'][1] > 0.5 > c['xor_init_preds'][2]
    midpoint = sum(c["line_ys"]) / len(c["line_ys"])
    misses = [midpoint - y for y in c["line_ys"]]
    flat_mse = sum(e * e for e in misses) / len(misses)
    assert sum(misses) == 0 and flat_mse > 0
    inputs, hidden = len(c["xor_init_w1"]), len(c["xor_init_w1"][0])
    outputs = len(c["xor_init_w2"][0])
    assert len(c["xor_init_w2"]) == hidden == len(c["xor_init_b1"])
    assert n_params == (inputs + 1) * hidden + (hidden + 1) * outputs
    sections = [
        section(
            "what", "🤖 What a neural network is", "A function with millions of knobs",
            p("We chose the numbers in the last chapter's weight matrix so the arithmetic would fit on a page. Try writing those numbers by hand for a translator that must handle sentences you've never seen. 😬 What if we gave it examples of good translations and let it adjust the numbers itself?"),
            p(
                "A neural network is a function whose behaviour is set by a big pile of numbers called **parameters** (or weights). Training is a robot turning those knobs, a tiny bit at a time, until the function's outputs stop being embarrassing on the training examples. That is genuinely all of it; the rest is details about which function and how to turn knobs efficiently. 🎛️",
                "Think of adjusting a shower with two taps you have never seen before. You try a setting, feel how wrong the temperature is, notice which way each tap makes it better, and turn each one a little in that direction. Repeat until it feels right. Training does exactly that, with millions of taps and a thermometer called the **loss**.",
            ),
            table(
                ["Move", "What happens", "In this chapter's line example"],
                [
                    ["1. Forward", "Run the function on some training examples with the current knob settings.", "predict y = w·x + b for four points"],
                    ["2. Loss", "Measure how wrong the outputs are with one number.", "the mean of the squared errors"],
                    ["3. Backward", "Work out, for every knob, which way to turn it and how strongly it matters (the slope).", "two slopes: one for w, one for b"],
                    ["4. Update", "Turn every knob a small step in its downhill direction.", "w and b each move a little"],
                ],
                note="One pass through the four moves is one training **step**. The rest of this chapter works through each move with real numbers.",
            ),
            p("How big did the paper go? The authors' main (“base”) model has about 65 million knobs, and training it meant running the four moves 100,000 times, about 12 hours on 8 graphics cards (their section 5.2, §5.2 for short). Same four moves as a shower, just with 65 million taps and a lot more patience. We will count those knobs ourselves in Chapter 13. Here we start with one neuron."),
        ),
        section(
            "neuron", "⚪ Neurons and layers", "Weighted sum, bias, activation",
            p("Let's zoom in on one adjustable part. Suppose a unit should light up when its inputs provide enough evidence for a pattern. Some clues should count more than others, and some should count against it. A dot product combines the clues. A **bias** shifts the point at which the unit responds. An **activation** decides what signal to pass on. Follow one input through the drawing."),
            p("Picture one column of the [weight matrix from Chapter 02](02-vectors-matrices.html#weights). That column makes one number. Give it a starting offset called a bias, then run the result through the activation. That's one neuron. Put several such columns next to each other and you have a layer. Each column gets its own bias because we shift each **output** once."),
            figure(neuron(), "One neuron: multiply each input by a weight, add them up, add a bias, then apply a non-linear activation. For a whole layer, one matrix multiplication computes the weighted sums for many neurons side by side. Each neuron still needs its bias and activation."),
            p(
                r"A **layer** of neurons is just $y = f(xW + b)$: a matrix multiply (Chapter 02), a bias vector added to every row, and an **activation function** $f$ applied element by element. The Transformer uses exactly this building block: every one of its layers contains a small network the authors call the “position-wise feed-forward network” (§3.3), which is just two such layers with ReLU in between. They write it as their equation 2:",
            ),
            eq(r"\text{FFN}(x) = \max(0,\; x W_1 + b_1)\, W_2 + b_2", "(2)",
               r"$\max(0, \cdot)$ is **ReLU**, the “rectified linear unit”: negative numbers become 0, positive ones pass through. Chapter 11 is all about this equation."),
            p(f"**Design the little network before counting it.** The rule is **exclusive OR** (XOR). It fires when exactly one switch is on. Give the network {inputs} switch values and ask for {outputs} probability that the rule fires. That fixes both ends. We chose {hidden} intermediate features, called hidden units. The first matrix therefore has {inputs} × {hidden} weights, the next {hidden} × {outputs}. Add {hidden} hidden biases and {outputs} output bias. That's {inputs*hidden} + {hidden*outputs} + {hidden} + {outputs} = **{n_params} trainable numbers**, however many training examples we feed it."),
            p(f"**A whole tiny network, worked by hand.** We can check every possible XOR input by hand. The hidden neurons use **tanh** (which squashes any number into −1 to 1), and the output neuron uses the **sigmoid** σ(z) = 1 / (1 + e^(−z)) (which squashes into 0 to 1, so the output reads as a probability). Here is its untrained, randomly initialised version on the input (0, 1). First the four hidden neurons:"),
            table(
                ["Hidden neuron", "Weighted sum: x₁×w + x₂×w + bias", "tanh of it", "Weight to the output", "Contribution"],
                f_rows,
                note=f"How to read a row: one neuron. Its weights are a column of $W_1$ (from the crate's random start). The input is (0, 1), so only the second weight matters, and with zero biases each sum is just that weight. Then the output neuron adds up the contributions plus its bias: z = {g(f_z2)}, and σ({g(f_z2)}) = **{g(f_p)}**.",
            ),
            p(f"So before any training the network says “{f_p:.0%} sure the answer is 1” for (0, 1). The right answer is 1, which is a lucky start; for (1, 0) it says {c['xor_init_preds'][2]:.0%}, which is wrong. Doing this for all four inputs at once is one matrix multiply: the 4 × 2 input matrix times the 2 × 4 weight matrix gives all 16 weighted sums in one go."),
            p("**What does the bias buy us?** Try feeding a detector all zeros. Changing the weights won't budge its dot product from zero. With a bias you can still decide whether the detector should fire in the absence of evidence. For ReLU, a negative bias also lets you insist on a minimum amount of evidence before any signal gets through."),
            callout("🤔 Why the activation function?", r"Without it, two layers collapse into one: $(xW_1)W_2 = x(W_1W_2)$, and a product of matrices is just another matrix. Stacking linear layers buys nothing. The non-linearity (ReLU, tanh, ...) between them is what lets deep networks bend their way around complicated patterns, like XOR below."),
        ),
        section(
            "loss", "📉 Loss and gradient descent", "Learning is walking downhill",
            p("Our untrained network made a guess. Imagine stopping the debugger right there. You know the correct answer, but which weight would you edit, and would you increase or decrease it? We'll work that out on a line with just a slope and an intercept, then use the same idea for the whole network."),
            p(
                r"To learn, we need a number that says how wrong the model is: the **loss**. Then we nudge every parameter in the direction that makes the loss smaller. The direction comes from the **gradient**: for each parameter, the slope of the loss with respect to it. Step size is the **learning rate** $\eta$ (eta):",
            ),
            eq(r"w \leftarrow w - \eta \, \frac{\partial L}{\partial w}", None,
               r"$\frac{\partial L}{\partial w}$ reads “how much the loss changes when $w$ wiggles”. Positive slope: decrease $w$. Negative slope: increase it. That is gradient descent."),
            p(f"The smallest possible example: fit a line $y = wx + b$ to the four points x = {', '.join(g(v) for v in c['line_xs'])} with targets {', '.join(g(v) for v in c['line_ys'])} (they really lie on $y = 2x + 1$). The loss is the **mean squared error**: for each point take the error (prediction minus target), square it so that misses in either direction count and big misses count a lot, then average. Start from $w = b = 0$ with $\\eta = {g(s1['lr'])}$."),
            p(f"🧪 **What goes wrong if we just average the errors?** Try a deliberately lazy predictor that always returns {midpoint:g}. Its errors on these same targets are {', '.join(f'{e:+g}' for e in misses)}. They average to zero. Apparently perfect, despite missing every point! Squaring first gives a mean of {flat_mse:g}, so the misses can no longer hide each other. Absolute values would also prevent cancellation. Squaring makes large misses count more heavily."),
            p("**Step 1, point by point.** With w = 0 and b = 0 every prediction is 0, so every error is minus the target. The slope columns say how the loss for that point changes when w or b wiggles: the squared error changes at 2 × error per unit of error, and the error changes at x per unit of w and at 1 per unit of b. Multiply those two (the chain rule, coming in the next section):"),
            table(
                ["x", "Target y", "Prediction w·x + b", "Error", "Error²", "Slope for w: 2·error·x", "Slope for b: 2·error"],
                s1_rows,
                note=(f"How to read it: each row is one training point; the last row averages them. Both slopes are negative: increasing w or b would reduce the loss. "
                      f"The update: w = {g(s1['w'])} − {g(s1['lr'])} × ({g(s1['dw'])}) = **{g(s1['nw'])}**, and b = {g(s1['b'])} − {g(s1['lr'])} × ({g(s1['db'])}) = **{g(s1['nb'])}**. "
                      f"Run the four points again with the new w and b and the loss is already {g(s1['loss1'])} instead of {g(c['line_table'][0]['loss'])}."),
            ),
            p("Repeat the same step over and over. The crate's numbers, step by step:"),
            figure(line_chart([{"label": "loss (mean squared error)", "points": line_pts, "color": "coral"}], "Loss while fitting a line",
                              x_label="gradient-descent step", y_label="loss", y_log=True, legend="top-right"),
                   "The loss drops fast, then keeps creeping toward zero. How to read it: the vertical axis is logarithmic, so each grid line is 10 times smaller than the one above; a straight downhill line means the loss shrinks by the same factor every step. Computed by `mlp::line_fit_step`."),
            table(["Step", "w", "b", "loss"], rows, note="After 2,000 steps $w$ and $b$ have landed on the true 2 and 1. Nobody told the code the answer; it walked downhill to it."),
            p(f"**How big a step?** The learning rate is a knob for the human, not the model. The same fit with four learning rates, {lr_steps} steps each:"),
            figure(line_chart(lr_series, "The same fit, four learning rates", x_label="step", y_label="loss", y_log=True, y_range=(1e-7, 1e4), legend="bottom-left"),
                   f"η = 0.01 crawls (loss {g(lr_end[0.01])} after {lr_steps} steps). η = 0.05 is steady ({g(lr_end[0.05])}). η = 0.2 overshoots the bottom of the valley along its steepest direction on every step, so the parameters zig-zag from side to side, yet each landing is lower than the last and it ends lowest ({g(lr_end[0.2])}). η = 0.25 overshoots so far that every step lands higher than the last: the loss climbs to {lr_end[0.25]:,.0f}. Training has diverged."),
            p("Real models live on that knife edge with millions of knobs at once. Chapter 15 shows the paper's answer: start with a tiny learning rate, warm it up, then slowly decay it."),
            code_pair("mlp.rs", "line_fit_step", "learning.py", "line_fit",
                      note="Left: the slopes written by hand, exactly the columns of the table above. Right: PyTorch's **autograd** records every operation on `w` and `b`, and `loss.backward()` computes the slopes for us. That is the superpower that made deep learning practical."),
        ),
        section(
            "backprop", "⛓️ Backpropagation", "The chain rule, applied to a whole network",
            p("In the line example we could follow a change in one weight straight to the error. In the XOR network, a weight in the first layer changes a hidden unit, which changes the prediction, which changes the loss. **How much of that final change came through this particular weight?** We can reuse the intermediate values we already computed and trace the effect backwards."),
            p(
                "A deep network is a chain of functions. To get the gradient for a weight deep inside, apply the calculus **chain rule**: multiply the local slopes along the path from the loss back to that weight. You already did it once: in the line fit, the slope for w was (slope of error² with respect to the error, 2·error) × (slope of the error with respect to w, x). **Backpropagation** does this for every weight in one backward sweep, reusing shared pieces. It costs about twice the forward pass, which is why the training-cost rule of thumb in Chapter 20 is “6 FLOPs per parameter per token”: 2 forward, 4 backward.",
            ),
            figure(chain(), "Our tiny network for XOR: 2 inputs, 4 hidden tanh units, 1 sigmoid output, binary cross-entropy loss. How to read it: black arrows compute values left to right; dashed coral arrows carry slopes back right to left."),
            p(
                "XOR (output 1 when exactly one input is 1) is the classic problem a single linear layer cannot solve, because no straight line separates the 1s from the 0s. A hidden layer with a non-linearity can. The loss here is **binary cross-entropy**: −ln(p) when the target is 1 and −ln(1 − p) when it is 0, so a confident wrong answer costs a lot (Chapter 04 explains it properly).",
            ),
            p("A weight has an address. In the first matrix, row index 1 means the second input and column index 2 means the third hidden unit. Its gradient has that same address. You need one slope per adjustable number to know how to change it, so the gradient array has the same shape as the weights it describes."),
            p(f"**One gradient, multiplied out by hand.** Take the weight from input x₂ to hidden neuron h3 (the crate calls it W1[1][2]). For each training example, the chain rule multiplies four local slopes along the path loss → output → h3 → that weight:"),
            table(
                ["Example (x₁, x₂)", "Target", "Prediction p", "Loss slope at the output: (p − y) ÷ 4", "× weight h3 → output", "× tanh slope at h3: 1 − h3²", "× input x₂", "Contribution"],
                ch_rows,
                note=(f"How to read a row: the first factor is how the loss reacts to the output (sigmoid and cross-entropy together have the famously simple slope p − y, and ÷ 4 because the loss averages 4 examples). "
                      f"Each next factor is one link of the chain. Examples where x₂ = 0 contribute nothing: an input that was 0 cannot have caused any error through this weight. "
                      f"Adding the contributions gives **{ch_total:.10f}**, the crate's backprop gradient below, and the finite-difference check agrees."),
            ),
            p(f"Why bother tracing every slope if nudging a weight already works? For each weight, evaluate the loss once a little above its current setting and once a little below. The difference divided by the gap estimates that slope. For our {n_params} parameters that's {2*n_params} evaluations per update. A useful independent test for a few weights, an expensive way to train a translator. Backpropagation shares the work."),
            p(f"Backpropagation computes all {n_params} such gradients ({' + '.join(str(k) for k in shapes)} parameters: $W_1$, $b_1$, $W_2$, $b_2$) in one sweep, sharing the common factors instead of recomputing them. Below, the Rust crate does it by hand; PyTorch does it with autograd; the cross-check script confirms they agree to about $10^{{-17}}$."),
            table(
                ["Check", "Value"],
                [
                    ["Initial loss (random weights)", f"{c['xor_init_loss']:.4f} (≈ ln 2 = 0.693: a coin flip)"],
                    ["Backprop: $\\partial L / \\partial W_1[1][2]$", f"{gw[1][2]:.10f}"],
                    ["Finite difference: nudge that weight by ±10⁻⁶", f"{c['xor_numeric_w1_1_2']:.10f}"],
                    ["Loss after 3,000 steps (η = 0.5)", f"{c['xor_final_loss']:.4f}"],
                    ["Predictions for (0,0), (0,1), (1,0), (1,1)", " · ".join(f"{v:.3f}" for v in c["xor_final_preds"]) + "  (targets 0, 1, 1, 0) 🎉"],
                ],
                note="The finite-difference check is how you test a hand-written gradient: wiggle the weight up and down by a tiny amount, watch the loss, and divide the change by the wiggle. The Rust test suite does exactly this.",
            ),
            code_pair("mlp.rs", "backprop", "learning.py", "autograd"),
            figure(line_chart([{"label": "XOR training loss", "points": xor_pts, "color": "purple"}], "XOR training loss",
                              x_label="step", y_label="binary cross-entropy", y_log=True),
                   "Learning XOR: slow start, a sudden “aha” as the hidden units find useful features, then polishing."),
            p("**At the paper's scale** nothing new happens, only more of it: 65 million gradients per step instead of 17, computed by the same backward sweep through attention, feed-forward layers and normalisation, then the same update rule (with Adam's refinements, Chapter 15)."),
        ),
        section(
            "words", "🗣️ The vocabulary of training", "Words the paper uses without defining",
            p("Suppose your XOR network gets every training example right. With a translator, you'd still want to know whether it works on sentences it has never seen. Read the vocabulary below with that test in mind. Which numbers does the model learn, which settings do we choose, and which examples are we allowed to consult when choosing them?"),
            table(
                ["Term", "Meaning", "In the paper"],
                [
                    ["parameters, weights", "The learned numbers ($W$, $b$).", "65M (base), 213M (big), Table 3"],
                    ["hyperparameters", "Settings chosen by humans, not learned: sizes, learning rate, dropout.", "layers N = 6, numbers per token d_model = 512, attention heads h = 8, warmup_steps = 4,000, dropout rate P_drop = 0.1 (each explained in its own chapter)"],
                    ["step", "One parameter update from one batch.", "the base model trained for 100,000 steps (§5.2)"],
                    ["batch", "The group of examples used for one step.", "each step learned from about 25,000 English and 25,000 German tokens (§5.1)"],
                    ["training / dev / test set", "Learn on train; tune choices on dev; report on test, once.", "standard news-article test sets from the yearly WMT translation competition: dev = the 2013 set (newstest2013), test = the 2014 set (newstest2014)"],
                    ["overfitting", "Memorising training data instead of learning patterns that generalise.", "fought with dropout and label smoothing (§5.4)"],
                    ["regularization", "Anything that discourages overfitting.", "§5.4, Chapter 15"],
                ],
                note="An analogy for the three data sets: the training set is the textbook exercises, the dev set is the practice exams you use to decide how to study, and the test set is the final exam, taken once. Peeking at the final to choose your study plan would make the grade meaningless; that is why papers report test scores only for the settings chosen on dev.",
            ),
            p("**A leak without a single training update.** Suppose you try several learning rates and publish whichever scored best on the test set. The test answers have influenced your choice even if the optimiser never read them. Make that choice on the development set and keep the test set for the final run."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Activation functions",
            p("The XOR network needed a bend between its two layers. The Transformer needs one too. Compare what each candidate does to a negative input and how much a small change in that input can still affect the output."),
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
                ("If we add one hidden unit to the XOR network, how many more parameters do we train?", f"It needs {inputs} incoming weights, a bias and {outputs} outgoing weight. That's {inputs+1+outputs} extra numbers. The output still has its existing bias."),
                ("A predictor's average signed error is zero. Can it still be wrong on every example?", "Yes. Overestimates can cancel underestimates. Inspect the individual errors or average their squares before declaring victory."),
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
