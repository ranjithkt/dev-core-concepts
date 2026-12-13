"""Reference page: every symbol of the paper, its meaning, its value in the base model, and where it is taught."""

from lib import course
from lib.core import p, section, table

C = {s[1]: s[0] for s in course.CHAPTERS}


def L(*nums):
    return " · ".join(f"[Ch {n}](chapters/{C[n]}.html)" for n in nums)


def build(N) -> dict:
    sizes = [
        ["$N$", "number of identical layers in each stack", "6", L("13")],
        ["$d_{\\text{model}}$", "width of every token vector between sub-layers", "512 (big: 1024)", L("02", "13")],
        ["$d_{ff}$", "inner width of the feed-forward network", "2048 (big: 4096)", L("11")],
        ["$h$", "number of attention heads", "8 (big: 16)", L("09")],
        ["$d_k$", "width of queries and keys per head", "64", L("08", "09")],
        ["$d_v$", "width of values per head", "64", L("09")],
        ["$n$", "source length (tokens); also the sequence length in Table 1", "tens of tokens", L("01", "14")],
        ["$m$", "output length (tokens)", "tens of tokens", L("01")],
        ["$d$", "representation width in Table 1", "512", L("14")],
        ["$k$", "convolution kernel width (Table 1); also an offset in §3.5", "", L("12", "14")],
        ["$r$", "neighbourhood size of restricted self-attention", "", L("14")],
        ["$V$ (vocabulary)", "number of tokens in the vocabulary (not to be confused with the value matrix)", "≈ 37,000 (EN-DE)", L("01", "05")],
    ]
    vectors = [
        ["$x_1, \\dots, x_n$", "input symbols (source tokens or their vectors)", L("01")],
        ["$z = (z_1, \\dots, z_n)$", "the encoder's continuous representations (the memory)", L("01", "13")],
        ["$y_1, \\dots, y_m$", "output symbols, generated one at a time", L("01", "16")],
        ["$h_t$", "an RNN hidden state at step t (§1)", L("06")],
        ["$q, k, v$", "one query, key, value vector", L("07")],
        ["$Q, K, V$", "matrices of queries, keys, values (one row per position)", L("07", "08")],
        ["$W$", "Learned dense map. One row per input feature, one column per output feature. The sentence length counts uses of this map.", "[See the two widths](chapters/02-vectors-matrices.html#weights)"],
        ["$W_i^Q, W_i^K, W_i^V$", "per-head projection matrices ($d_{\\text{model}} \\times d_k$, $d_{\\text{model}} \\times d_v$)", L("09")],
        ["$W^O$", "output projection with one input per joined head feature and one output per model feature ($h d_v \\times d_{\\text{model}}$)", L("09")],
        ["$W_1, b_1, W_2, b_2$", "feed-forward weights and biases", L("11")],
        ["$PE_{(pos, 2i)}, PE_{(pos, 2i+1)}$", "positional encoding: sine in even dimensions, cosine in odd ones", L("12")],
        ["$pos$, $i$", "token position; index of a dimension pair", L("12")],
    ]
    ops = [
        ["$a \\cdot b$, $\\sum_i a_i b_i$", "dot product", L("02")],
        ["$AB$", "matrix product", L("02")],
        ["$K^T$", "transpose", L("02")],
        ["$\\mathbb{R}^{a \\times b}$", "the set of all $a$ by $b$ real matrices: read it as a type; $A \\in \\mathbb{R}^{a \\times b}$ says $A$ is one of them", L("02")],
        ["$\\text{softmax}$", "exponentiate and normalise each row into probabilities", L("04")],
        ["$\\max(0, \\cdot)$", "ReLU activation", L("03", "11")],
        ["$\\text{LayerNorm}(\\cdot)$", "per-token normalisation with learned scale and shift", L("11")],
        ["$\\text{Concat}(\\dots)$", "place matrices side by side", L("09")],
        ["$\\sqrt{d_k}$", "the attention scaling factor (8 in the paper)", L("08")],
        ["$-\\infty$", "masked score: becomes probability 0 after softmax", L("10")],
        ["$O(\\cdot)$", "Big-O: how cost grows with size", L("14")],
        ["$\\prod_t$", "product over steps (autoregressive factorisation)", L("01")],
        ["$\\odot$", "element-wise product (used in this course for LayerNorm, SwiGLU)", L("11", "19")],
    ]
    training = [
        ["$P_{drop}$", "dropout rate", "0.1 (big EN-DE: 0.3)", L("11", "15")],
        ["$\\epsilon_{ls}$", "label smoothing value", "0.1", L("15")],
        ["$\\beta_1, \\beta_2$", "Adam's averaging rates for gradients and squared gradients", "0.9, 0.98", L("15")],
        ["$\\epsilon$ (Adam)", "tiny constant in Adam's denominator", "$10^{-9}$", L("15")],
        ["lrate, step_num, warmup_steps", "learning rate, current step, warmup length (equation 3)", "warmup_steps = 4000", L("15")],
        ["$\\alpha$", "length penalty strength in beam search", "0.6 (parsing: 0.3)", L("16")],
        ["beam size", "hypotheses kept by beam search", "4 (parsing: 21)", L("16")],
        ["PPL", "perplexity, per word-piece", "4.92 base (dev)", L("04", "17")],
        ["BLEU", "translation quality score (×100)", "27.3 base, 28.4 big (EN-DE test)", L("17")],
        ["F1", "parsing score (harmonic mean of precision and recall)", "91.3 / 92.7", L("17")],
        ["FLOPs", "floating-point operations (training cost)", "3.3 · 10¹⁸ base", L("17", "20")],
    ]
    sections = [
        section("sizes", "📐 Sizes and hyper-parameters", "The numbers that define a model",
                p("When a shape looks wrong, ask what each number counts. The sentence length can change with the input. The model width and the width of one head are settings chosen when the model is built. Start with the row that describes the object you are measuring."),
                table(["Symbol", "Meaning", "Base model value", "Taught in"], sizes)),
        section("vectors", "🔣 Vectors and matrices", "What the letters stand for",
                p("To read an expression like QKᵀ, locate the queries and keys first. Imagine labelling the rows with tokens. The next table explains what that raised T does to the labels."),
                table(["Symbol", "Meaning", "Taught in"], vectors)),
        section("ops", "➗ Operations and notation", "The verbs of the math",
                p("Read a symbol as an instruction you could implement. For example, transposing the keys turns their token rows into columns so a matrix product can compare every query with every key."),
                table(["Notation", "Meaning", "Taught in"], ops)),
        section("training", "🏋️ Training, decoding and metrics", "The knobs and scores of §5 and §6",
                p("Before comparing two runs, distinguish what the authors set from what they measured. They chose a learning rate schedule, then measured perplexity and translation quality. A smaller perplexity and a larger BLEU score are improvements on the same evaluation."),
                table(["Symbol", "Meaning", "Value in the paper", "Taught in"], training),
                p("Tip: when a symbol in the paper looks unfamiliar, search this page for it first; every row links to the chapter that builds it up from scratch.")),
    ]
    return course.reference_page(
        "notation", "Notation cheat sheet", "every symbol, decoded",
        "Every symbol in the paper with its meaning, its value in the base model, and the chapter that explains it. Keep this open next to the PDF. 🔣",
        sections, "d_model, d_k, d_v, d_ff: the paper's favourite letter is d. Now you know why. 🔤",
    )
