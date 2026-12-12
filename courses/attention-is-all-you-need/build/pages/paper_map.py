"""Reference page: every section, equation, table, figure, footnote and key reference of the paper,
mapped to the chapter that explains it."""

from lib import course
from lib.core import p, section, table


def ch(num_slug):
    num, slug = num_slug
    return f"[Ch {num}](chapters/{slug}.html)"


C = {s[1]: (s[1], s[0]) for s in course.CHAPTERS}


def link(*nums):
    return " · ".join(ch(C[n]) for n in nums)


def build(N) -> dict:
    rows = [
        ["Abstract", "the Transformer; results; generalises to parsing", link("00", "17")],
        ["§1 Introduction", "recurrence is sequential; attention-only proposal", link("00", "06")],
        ["§2 Background", "convolutional models and self-attention (end-to-end memory networks are only mentioned in passing; not covered further)", link("06", "14")],
        ["§3 Model Architecture (intro)", "encoder-decoder, auto-regressive generation", link("01", "13")],
        ["§3.1 Encoder and Decoder Stacks", "N = 6, two or three sub-layers, residual + LayerNorm, d_model = 512, decoder masking", link("10", "11", "13")],
        ["Figure 1", "the architecture diagram", link("00", "13")],
        ["§3.2 Attention", "query, key-value pairs, weighted sum of values", link("07")],
        ["Figure 2 (left)", "scaled dot-product attention pipeline", link("08")],
        ["§3.2.1 and equation (1)", "softmax(QKᵀ/√d_k)V; additive versus dot-product", link("06", "08")],
        ["Footnote 4", "variance of q · k is d_k (independent, zero-mean, unit-variance components)", link("08")],
        ["§3.2.2 and Figure 2 (right)", "multi-head attention, h = 8, d_k = d_v = 64", link("09")],
        ["§3.2.3", "three uses of attention; masking with −∞", link("10")],
        ["§3.3 and equation (2)", "position-wise feed-forward network, d_ff = 2048", link("03", "11")],
        ["§3.4", "learned embeddings, softmax, shared weights, × √d_model", link("04", "05", "13")],
        ["Table 1", "complexity, sequential operations, path length", link("14")],
        ["§3.5", "sinusoidal positional encoding, relative positions, learned alternative", link("12")],
        ["§4 Why Self-Attention", "three desiderata, n < d, restricted attention, interpretability", link("14", "18")],
        ["§5.1 Training Data and Batching", "WMT 2014, BPE 37K shared, word-piece 32K, 25K + 25K token batches", link("01", "15")],
        ["§5.2 Hardware and Schedule", "8 × P100; 100K steps / 12 h base; 300K steps / 3.5 days big", link("15")],
        ["§5.3 Optimizer and equation (3)", "Adam (0.9, 0.98, 10⁻⁹), warmup 4000, inverse square root decay", link("15")],
        ["§5.4 Regularization", "residual dropout 0.1, label smoothing 0.1", link("11", "15", "18")],
        ["Table 2", "BLEU and training FLOPs versus earlier models", link("17")],
        ["Footnote 5", "TFLOPS assumed per GPU type", link("17")],
        ["§6.1 Machine Translation", "28.4 / 41.8 BLEU, checkpoint averaging, beam 4, α = 0.6, max length + 50", link("16", "17")],
        ["§6.2 and Table 3", "ablations (A) to (E) and the big model", link("09", "11", "12", "13", "15", "17")],
        ["§6.3 and Table 4", "English constituency parsing, F1", link("17")],
        ["§7 Conclusion", "summary, future work, code link", link("22")],
        ["Figures 3, 4, 5 (appendix)", "attention visualisations: long-distance, anaphora, structure", link("18")],
        ["Author footnote (page 1)", "random author order; who did what", link("00", "18")],
    ]
    refs = [
        ["[1] Ba et al. 2016", "Layer normalization", link("11")],
        ["[2] Bahdanau et al. 2014", "additive attention for translation", link("06")],
        ["[3] Britz et al. 2017", "NMT architecture study (also mis-cited for BPE)", link("08", "18")],
        ["[5] Cho et al. 2014", "RNN encoder-decoder, GRU", link("06")],
        ["[9] Gehring et al. 2017", "ConvS2S", link("06", "14")],
        ["[11] He et al. 2016", "residual connections", link("11")],
        ["[12] Hochreiter et al. 2001", "gradient flow in recurrent nets", link("06")],
        ["[13] Hochreiter and Schmidhuber 1997", "LSTM", link("06")],
        ["[18] Kalchbrenner et al. 2017", "ByteNet", link("06", "14")],
        ["[20] Kingma and Ba 2015", "Adam", link("15")],
        ["[30] Press and Wolf 2016", "tied input and output embeddings", link("05")],
        ["[31] Sennrich et al. 2015", "byte-pair encoding for rare words", link("01")],
        ["[32] Shazeer et al. 2017", "mixture of experts", link("20")],
        ["[33] Srivastava et al. 2014", "dropout", link("11")],
        ["[35] Sutskever et al. 2014", "sequence to sequence learning", link("06")],
        ["[36] Szegedy et al. 2016", "label smoothing", link("15")],
        ["[38] Wu et al. 2016", "GNMT: word-pieces, length penalty", link("06", "16")],
    ]
    sections = [
        section("map", "🗺️ Section by section", "Where every part of the paper is explained",
                p("Reading the paper and stuck on a formula? Match its section, figure or equation number in the first column. For equation 1, for instance, follow the links to see how a query becomes a row of scores, then weights, then a new vector."),
                table(["Paper element", "What it covers", "Explained in"], rows,
                      note="Section numbers follow arXiv version 7 (2 August 2023). The capstone, [Chapter 22](chapters/22-capstone.html), walks through the same list with quotes.")),
        section("refs", "📚 References you met", "The papers the paper stands on",
                p("When the authors credit an earlier idea with a number in square brackets, that number points to their bibliography. Use the middle column to see what they borrowed and the last column to find the example in this course."),
                table(["Reference", "What it is", "Explained in"], refs)),
    ]
    return course.reference_page(
        "paper-map", "Paper map", "every part, every chapter",
        "Every section, equation, table, figure and footnote of “Attention Is All You Need”, and the chapter where it is taught. Use it as an index while reading the paper. 🧭",
        sections, "A map, so you never get lost between §3.2.1 and footnote 4 again. 🗺️",
    )
