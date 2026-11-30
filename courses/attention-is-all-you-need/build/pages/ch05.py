"""Chapter 05: embeddings, lookup as one-hot matmul, meaning as geometry, weight tying, sqrt(d_model)."""

from lib import course
from lib.core import callout, code_pair, eq, figure, figures, menu, p, quiz, quote, section, table
from lib.svg import Svg, bar_chart, heatmap


def lookup_figure() -> str:
    s = Svg(1000, 260, "An embedding table: token id selects a row")
    s.text(90, 30, "token ids", 14, "muted", weight=800)
    for i, (tid, w) in enumerate([(5, "apple"), (0, "king")]):
        s.box(40, 60 + i * 80, 100, 44, f"id {tid}", "orange_soft", "orange", 15, sub=w)
    s.rect(330, 30, 340, 210, "white", "purple", 12, 2)
    s.text(500, 20, "embedding table E (vocab × d_model)", 13, "purple", weight=800)
    names = ["king", "queen", "man", "woman", "prince", "apple", "mango"]
    for r, n in enumerate(names):
        y = 40 + r * 28
        hl = r in (0, 5)
        s.rect(340, y, 320, 24, "purple_soft" if hl else "gray_soft", "purple" if hl else "line", 5, 1)
        s.text(352, y + 12, f"row {r}: {n}", 12, "ink", anchor="start", weight=700 if hl else 500, mono=True)
    s.arrow(140, 82, 338, 40 + 5 * 28 + 12, "coral", 2.2)
    s.arrow(140, 162, 338, 40 + 12, "coral", 2.2)
    s.arrow(662, 52, 780, 90, "teal", 2.2)
    s.arrow(662, 192, 780, 170, "teal", 2.2)
    s.box(780, 70, 190, 40, "[0.95, 0.90, 0.05, 0.00]", "teal_soft", "teal", 12)
    s.box(780, 150, 190, 40, "[0.00, 0.00, 0.00, 0.95]", "teal_soft", "teal", 12)
    s.text(875, 222, "vectors the model works with", 12, "muted", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch05"]
    words = c["words"]
    sections = [
        section(
            "why", "🧲 Why embeddings", "A token id is a primary key, not a meaning",
            p(
                "After tokenization, “cat” is token 3891 or some such. That number is like a database primary key: it identifies a row but says nothing about the thing. Token 3891 is not “close to” 3892 in any useful sense. Neural networks need numbers that **mean** something, where similar things are close together. 🧭",
                "An **embedding** gives every token a learned vector. The embedding table is a matrix with one row per vocabulary entry: for the paper, 37,000 rows × 512 columns. Looking up a token is just reading its row.",
            ),
            figure(lookup_figure(), "Embedding lookup: the id picks a row; the row is the token's vector. (Toy 4-feature table from this chapter.)"),
            code_pair("matrix.rs", "gather_rows", "basics.py", "embedding"),
        ),
        section(
            "onehot", "1️⃣ Lookup is a matrix multiply", "One-hot vectors, and why nobody actually builds them",
            p(r"Mathematically, a lookup is a matrix product: write the token as a **one-hot** row vector (all zeros, a single 1 at its id) and multiply by the table $E$. The 1 selects exactly one row. For id 5 (“apple”) in our 7-word table:"),
            eq(r"\underbrace{[0,0,0,0,0,1,0]}_{\text{one-hot}(5)} \; E = E_{5} = [0, 0, 0, 0.95]"),
            p("This view matters for two reasons. It shows the embedding is just a linear layer (so backprop trains it like any weight matrix), and it explains weight tying below. In code, nobody multiplies by a 37,000-wide vector of zeros: you index the row. Same result, 37,000 times less work. 😅"),
        ),
        section(
            "geometry", "🗺️ Meaning as geometry", "A hand-made embedding to build intuition",
            p("Real embeddings have hundreds of unnamed features. To see the idea, here is a toy table with 4 named features: royalty, masculine, feminine, fruit."),
            figures(
                (heatmap(c["table"], words, ["royal", "masc", "fem", "fruit"], "Toy embedding table", cell=58, hi="purple"), "The toy table: 7 words × 4 features."),
                (heatmap(c["cosine"], words, [w[:5] for w in words], "Cosine similarity between every pair", cell=50, hi="teal"), "Cosine similarity of every pair (Chapter 02). Royals cluster, fruits cluster, the two clusters are near 0."),
            ),
            p(
                f"The famous party trick: take king − man + woman. Royalty stays, masculine is swapped for feminine. The nearest word (excluding the three inputs) is **{c['analogy_nearest']}**, with cosine similarity {c['analogy_cosine']:.3f}. 👑 With real learned embeddings (word2vec, 2013) this kind of arithmetic works approximately for many relations, which surprised everyone at the time.",
            ),
            callout("🧠 Learned, not designed", "Nobody picks the features in a real model. The table starts random and backprop adjusts it like any other weights (Chapter 03), so that tokens used in similar contexts drift toward similar vectors. After training, directions in the space often line up with meaningful properties, but no one labelled them."),
        ),
        section(
            "paper", "📄 Embeddings in the paper", "§3.4: learned, shared three ways, and multiplied by √d_model",
            quote("§3.4 Embeddings and Softmax", r"Similarly to other sequence transduction models, we use learned embeddings to convert the input tokens and output tokens to vectors of dimension dmodel. ... In our model, we share the same weight matrix between the two embedding layers and the pre-softmax linear transformation, similar to [30]. In the embedding layers, we multiply those weights by √dmodel."),
            p("Three facts packed into that paragraph:"),
            table(
                ["Fact", "Meaning"],
                [
                    ["Learned embeddings, dimension $d_{\\text{model}} = 512$", "One 512-number row per token, trained with everything else."],
                    ["One matrix shared three ways", "Encoder input embedding, decoder input embedding, and the final layer that produces logits all use the same $E$ (possible because the vocabulary is shared, Chapter 01)."],
                    ["Multiply by $\\sqrt{d_{\\text{model}}}$", "Embedding rows are scaled up by $\\sqrt{512} \\approx 22.6$ before the positional encoding is added."],
                ],
            ),
        ),
        section(
            "tying", "🔗 Weight tying", "Using the embedding table backwards to score the next token",
            p(
                r"At the top of the decoder sits a vector $h$ (512 numbers) that “describes” the next token. To score every vocabulary entry, the paper multiplies by the transpose of the embedding table: $\text{logits} = h E^T$. Entry $i$ is $h \cdot E_i$, the dot product of $h$ with token $i$'s embedding. **The token with the largest dot product wins**: mostly the one pointing in $h$'s direction, though a longer embedding also scores higher. Input and output speak the same geometric language.",
            ),
            eq(r"\text{logits} = h\,E^{T} \in \mathbb{R}^{1 \times V} \qquad P(\text{next token}) = \text{softmax}(h\,E^{T})"),
            figure(bar_chart([(w, v, "#6340a7" if w == "queen" else "#cdbbf1") for w, v in zip(words, c["tied_probs"])],
                             "Next-token probabilities from tied weights", w=760, h=300, y_label="probability", digits=2),
                   f"Toy demo: a hidden state h = {c['tied_h'][0]} (royal, feminine) scores every word by its dot product with that word's embedding. “queen” wins."),
            p(
                "Why tie? Two reasons the paper inherits from Press and Wolf (2016, reference [30]): it saves parameters (without tying, the base model would need two more 37,000 × 512 tables, about 38 million extra numbers, more than half the model again), and it tends to improve quality because the output layer benefits from everything the embeddings learned.",
            ),
            code_pair("transformer.rs", "logits", "transformer.py", "forward_by_hand",
                      note="Left: the Rust model's output layer is literally `h @ Eᵀ`. Right: the last line of the PyTorch forward pass does the same (`y @ E.T`). The full forward pass is Chapter 13."),
        ),
        section(
            "scale", "📏 Why multiply by √d_model?", "Balancing the token signal against the position signal",
            p(
                "The paper states the scaling but does not say why. Here is the usual explanation, which you can check with numbers. Embedding weights are typically initialised small, with a spread of about $1/\\sqrt{d_{\\text{model}}}$ per entry, so each embedding vector has a length of about 1. The positional encoding (Chapter 12) adds sines and cosines between −1 and 1 in every one of the 512 slots, so its length is $\\sqrt{256} = 16$.",
                f"Unscaled, the position signal would drown the token's identity. Multiplying by $\\sqrt{{512}} \\approx {c['sqrt_512']:.1f}$ brings the embedding up to a comparable size. Measured on random rows: embedding length {c['embed_norm_d512']:.3f}, scaled {c['embed_norm_scaled_d512']:.1f}, positional encoding {c['pe_norm_d512']:.1f}.",
            ),
            figure(bar_chart([("embedding (raw)", c["embed_norm_d512"], "#cdbbf1"), ("embedding × √512", c["embed_norm_scaled_d512"], "#6340a7"), ("positional encoding", c["pe_norm_d512"], "#006f69")],
                             "Vector lengths at d_model = 512", w=620, h=300, y_label="length (L2 norm)", digits=1),
                   "After scaling, word identity and position have similar strength when they are added together."),
            callout("🏷️ Label: interpretation", "This reasoning is the community's standard reading, not a claim from the paper. The paper only says “we multiply those weights by √dmodel”. In a trained model the embedding sizes drift anyway; the scaling sets a sensible starting balance."),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to represent a token, and whether to tie",
            menu([
                ("One-hot", "A 1 at the token's id, zeros elsewhere; no notion of similarity.", "Textbooks; mathematically inside every lookup.", False),
                ("Count-based (TF-IDF, co-occurrence + SVD)", "Vectors from word-count statistics.", "Classic search and topic models.", False),
                ("Pretrained static (word2vec, GloVe)", "Train embeddings once on a big corpus, then reuse them frozen.", "2013 to 2017 NLP models.", False),
                ("Learned end to end", "Random start, trained together with the whole model.", "This paper; every modern LLM.", True),
                ("Contextual", "A token's vector depends on its sentence (what the Transformer layers produce).", "The output of this paper's encoder; BERT made it famous.", "it produces them"),
            ], note="The paper's input embeddings are learned end to end; the vectors coming out of the encoder are contextual: “bank” gets a different vector in “river bank” and “bank account”."),
            menu([
                ("Tied input and output", "One matrix for the input embeddings and the output layer.", "This paper (all three uses), GPT-2, T5.", True),
                ("Untied", "A separate output matrix.", "Many large modern LLMs (for example LLaMA).", False),
            ], heading="To tie or not to tie"),
        ),
        section(
            "quiz", "❓ Quick check", "Embeddings",
            quiz(
                ("What shape is the paper's embedding table, and how many numbers is that?", "37,000 × 512 for English-German: about 18.9 million parameters, nearly a third of the 65M base model."),
                ("Why is “lookup = one-hot × table” useful to know if nobody computes it that way?", "It shows the embedding is an ordinary linear layer, trained by ordinary backprop, and it explains why the same matrix, transposed, can produce output logits."),
                ("With tied weights, which token gets the highest logit?", "The one whose embedding has the largest dot product with the decoder's final vector h: the token pointing most in h's direction (scaled by its length)."),
                ("Why multiply embeddings by √d_model?", "So that, when the positional encoding (length about 16 at d_model = 512) is added, the token's identity is not drowned out. This is the common interpretation; the paper does not explain it."),
            ),
        ),
    ]
    return course.chapter_page(
        "05-embeddings",
        paint="meaning as geometry",
        lede="Token ids are meaningless numbers; embeddings turn them into vectors where similar things sit close together. The paper uses one embedding table three times and scales it by √512, and by the end of this chapter you will know why both are clever. 🧲",
        learn=[
            "explain an embedding lookup as a row read and as a one-hot matmul",
            "explain weight tying and the logits = h Eᵀ trick",
            "justify the √d_model scaling with numbers",
        ],
        sections=sections,
        joke="King − man + woman = queen. Developer − coffee = undefined behaviour. ☕",
    )
