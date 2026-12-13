"""Chapter 22: capstone: read the paper section by section, with links back; final quiz; what next."""

from html import escape

from lib import course
from lib.core import bullets, callout, cards, html, p, quiz, quote, rich, section, table


# For every part of the paper: what this course worked out by hand for it, and where (chapter, section).
WORKED = {
    "abstract": [("a whole sentence's probability as a chain of next-token probabilities", "01-the-job-tokens", "autoregressive"),
                 ("a BPE vocabulary learned from four words, then turned into ids", "01-the-job-tokens", "bpe"),
                 ("every step of a small RNN, and the vanishing gradient as a product of slopes", "06-before-2017", "problems")],
    "background": [("additive (Bahdanau) attention scores, term by term", "06-before-2017", "seq2seq"),
                   ("path lengths from word 1 to word 50: RNN, convolution, attention", "06-before-2017", "cnn")],
    "arch": [("one sentence pair through Figure 1, with every shape", "13-full-architecture", "figure1"),
             ("LayerNorm and Add & Norm, row by row", "11-ffn-residual-norm", "addnorm"),
             ("every parameter sum behind the 63 million", "13-full-architecture", "params")],
    "attention": [("all nine dot products of Q Kᵀ", "02-vectors-matrices", "transpose"),
                  ("softmax weights and blended outputs for every row", "07-qkv", "weights"),
                  ("the √d_k division row by row, and footnote 4 measured", "08-scaled-dot-product", "running")],
    "multihead": [("one recipe per output, from two inputs to 512", "02-vectors-matrices", "weights"),
                  ("head 2 of the running example, and the concatenation", "09-multi-head", "example"),
                  ("why 8 heads of 64 cost the same as 1 head of 512", "09-multi-head", "cost")],
    "uses": [("every row of the causal and padding masks through softmax", "10-masks-three-uses", "causal"),
             ("what each position sees, and could copy, during teacher forcing", "10-masks-three-uses", "teacher")],
    "ffn": [("the FFN miniature, detector by detector", "11-ffn-residual-norm", "ffn"),
            ("tied output logits as dot products with the embedding table", "05-embeddings", "tying"),
            ("the vector lengths behind the √512 scaling", "05-embeddings", "scale")],
    "pe": [("one encoding row, pair by pair", "12-positional-encoding", "formula"),
           ("the shift from position 3 to 8 as rotations", "12-positional-encoding", "relative")],
    "why": [("Table 1's formulas at n = 50 and d = 512", "14-why-self-attention", "table1")],
    "training": [("Adam's first step and equation 3, term by term", "15-training", "schedule"),
                 ("the label-smoothed loss, token by token", "15-training", "regularization")],
    "results": [("BLEU's n-gram counting", "17-results", "bleu"),
                ("greedy and beam search, traced step by step", "16-decoding", "beam"),
                ("the length-penalty flip", "16-decoding", "penalty")],
    "conclusion": [("why a big attention weight is not a big influence", "18-what-heads-learned", "caveats"),
                   ("RoPE rotating a query, and SwiGLU unit by unit", "19-decoder-only-and-modern-blocks", "rope"),
                   ("the KV cache and FlashAttention's running softmax", "21-inference-at-scale", "long")],
}


def reading(sid, kicker, title, question, quotes, plain, chapters):
    blocks = [p(question)]
    blocks.extend(quote(where, q) for where, q in quotes)
    blocks.append(p(*plain))
    if sid in WORKED:
        blocks.append(table(
            ["Worked out by hand in this course", "Where"],
            [[what, f"[Chapter {slug[:2]}, “{anchor}”]({slug}.html#{anchor})"] for what, slug, anchor in WORKED[sid]],
            note="How to use it: if a sentence above still feels abstract, open the worked example and redo one row with a calculator. If the numbers make sense, the sentence will too.",
        ))
    blocks.append(html('<p class="section-intro">' + rich("📚 Learned in: " + " · ".join(f"[{n}]({s}.html)" for n, s in chapters)) + "</p>"))
    return section(sid, kicker, title, *blocks)


def merged(sid, kicker, title, *readings):
    """Several readings under one section, each keeping its own sub-heading (the kit allows at most 12 sections)."""
    blocks = []
    for r in readings:
        blocks.append(html(f'<h3 class="reading-sub">{escape(r["kicker"])} · {escape(r["title"])}</h3>'))
        blocks += r["blocks"]
    return section(sid, kicker, title, *blocks)


def build(N) -> dict:
    sections = [
        section(
            "how", "🎓 How to use this chapter", "Open the paper next to this page",
            p(
                "Open the paper itself: the [arXiv abstract page](https://arxiv.org/abs/1706.03762), the [HTML version](https://arxiv.org/html/1706.03762v7) or your PDF. Start with the question above each quotation. Read the corresponding passage in the paper and try answering before you read our explanation. Each block gives you a short quotation, a plain-language reading and a route back to the arithmetic. If any sentence still feels foggy, follow its link back. When you can read the paper without needing this page, you have finished the course. 🏁",
            ),
        ),
        merged("paper-intro", "📄 Abstract, §1 and §2", "The pitch, and who else was trying",
        reading("abstract", "📄 Abstract and §1", "The pitch",
                "You need to translate a sentence. What used to force a wait between one word and the next, and what do the authors say they can remove? Keep an eye on that claim as you read. The decoder will still have to generate a translation one token at a time.",
                [("Abstract", "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."),
                 ("§1 Introduction", "In this work we propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output.")],
                ["Most strong translation systems in 2017 were recurrent encoder-decoders with attention bolted on (convolutional ones were catching up). Recurrence forces step-by-step computation along each sentence, which limits parallelism. The paper keeps the attention and throws away the recurrence. Test the claim with one distinction. The English reader knows the whole input up front. The German writer still has to choose a word before it can use that word to choose the next one. The headline results (28.4 and 41.8 BLEU after 3.5 days on 8 GPUs) come later, in §6."],
                [("Ch 00", "00-welcome"), ("Ch 01", "01-the-job-tokens"), ("Ch 06", "06-before-2017")]),
        reading("background", "📄 §2", "Background: who else was trying",
                "If attention already existed, what did this paper contribute? As you read the history, trace how far a clue from the first word has to travel to reach the last one in each design.",
                [("§2 Background", "Self-attention, sometimes called intra-attention is an attention mechanism relating different positions of a single sequence in order to compute a representation of the sequence.")],
                ["Convolutional models (ByteNet, ConvS2S) already computed in parallel, but distant positions needed many layers to connect. Self-attention had been used before, almost always alongside an RNN. The novelty is a transduction model relying on it alone, with multi-head attention countering the “reduced effective resolution due to averaging”."],
                [("Ch 06", "06-before-2017"), ("Ch 09", "09-multi-head"), ("Ch 14", "14-why-self-attention")]),
        ),
        reading("arch", "📄 §3, §3.1, Figure 1", "The architecture",
                "Put a finger on the English input at the bottom of Figure 1. Follow it until information crosses into the German writer. Which boxes repeat, and which extra connection makes the output depend on the source?",
                [("§3.1", "The encoder is composed of a stack of N = 6 identical layers. Each layer has two sub-layers. The first is a multi-head self-attention mechanism, and the second is a simple, position-wise fully connected feed-forward network."),
                 ("§3.1", "That is, the output of each sub-layer is LayerNorm(x + Sublayer(x)), where Sublayer(x) is the function implemented by the sub-layer itself.")],
                ["The encoder and decoder each have six layers. Every sub-layer has a shortcut and a LayerNorm. The two rows meeting at each addition both have 512 entries, so the shapes match. The decoder adds cross-attention to the encoder output and masks its self-attention so input position i sees positions up to i only. Because the outputs are shifted right by one, that means it sees only the target tokens before the one it must predict, which makes training parallel and honest."],
                [("Ch 10", "10-masks-three-uses"), ("Ch 11", "11-ffn-residual-norm"), ("Ch 13", "13-full-architecture")]),
        merged("paper-attention", "📄 §3.2", "Attention: the formula, the heads and the three uses",
        reading("attention", "📄 §3.2, §3.2.1, equation 1, footnote 4", "Scaled dot-product attention",
                "Return to “the cat sat”. Imagine the query for “the” has already given “cat” the largest score. What still has to happen before the next layer receives anything from “cat”? Trace the score, the weight and the value separately.",
                [("§3.2", "An attention function can be described as mapping a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors."),
                 ("§3.2.1", "We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values.")],
                ["A soft dictionary lookup: queries are compared with keys by dot products, the scores become weights by softmax, and the output is a weighted average of the values. All queries at once: softmax(QKᵀ/√d_k)V. The division by √d_k keeps scores at unit scale because a d_k-term dot product of independent, zero-mean, unit-variance numbers has variance d_k (footnote 4); otherwise softmax tends to saturate and gradients shrink. The authors could compute the dot products for all pairs with one matrix multiplication.",
                 "**Try the wrong shortcut.** If a head returned just the winning value, dividing every score by the same positive number would change nothing. The real head blends values. In [Chapter 08](08-scaled-dot-product.html#running) the winner stays the same, yet the output moves. That's why the division matters."],
                [("Ch 02", "02-vectors-matrices"), ("Ch 04", "04-softmax-loss"), ("Ch 07", "07-qkv"), ("Ch 08", "08-scaled-dot-product")]),
        reading("multihead", "📄 §3.2.2, Figure 2", "Multi-head attention",
                "One blend can lose track of which clue came from which word. Find the step that lets each head ask a different question, then the step that puts the answers side by side. Which dimension gets smaller to make room?",
                [("§3.2.2", "Instead of performing a single attention function with dmodel-dimensional keys, values and queries, we found it beneficial to linearly project the queries, keys and values h times with different, learned linear projections to dk, dk and dv dimensions, respectively.")],
                ["Eight attention heads, each working in its own 64-dimensional projection, run in parallel; their outputs are concatenated and mixed by W^O. The projection budget matches one 512-wide head. Each head can learn a different pattern of attention.",
                 "Try deriving the shape of the mixer without looking at the table. Its input joins 8 sets of 64 features, which gives the first 512. Its output must fit the shortcut, which gives the other 512. Now change the number of tokens. The matrix stays put, and you simply use it on more rows."],
                [("Ch 09", "09-multi-head")]),
        reading("uses", "📄 §3.2.3", "Three uses of attention",
                "While the decoder predicts “Katze”, it may read the English source and the German prefix “Die”. During training the correct answer is already in the file. Which connections would let the decoder cheat, and where does the paper cut them?",
                [("§3.2.3", "We need to prevent leftward information flow in the decoder to preserve the auto-regressive property. We implement this inside of scaled dot-product attention by masking out (setting to −∞) all values in the input of the softmax which correspond to illegal connections.")],
                ["Encoder self-attention (everyone sees everyone), decoder self-attention (masked: each position sees itself and earlier positions) and encoder-decoder attention (decoder queries, encoder keys and values). The mask uses −∞ so softmax assigns exactly zero weight. A score of zero would still get a vote. Try the [extra empty slots](10-masks-three-uses.html#padding) if that seems like a small difference."],
                [("Ch 10", "10-masks-three-uses")]),
        ),
        merged("paper-rest-of-3", "📄 §3.3 to §3.5", "Feed-forward networks, embeddings and positions",
        reading("ffn", "📄 §3.3, equation 2, §3.4", "Feed-forward networks, embeddings and softmax",
                "The title gives attention all the credit. Try tracing a single token through the operations that are still needed to turn an ID into features, transform those features and score the next ID. Which of these operations can run on one row at a time?",
                [("§3.3", "In addition to attention sub-layers, each of the layers in our encoder and decoder contains a fully connected feed-forward network, which is applied to each position separately and identically."),
                 ("§3.4", "In our model, we share the same weight matrix between the two embedding layers and the pre-softmax linear transformation, similar to [30]. In the embedding layers, we multiply those weights by √dmodel.")],
                ["Each token passes through a 512 → 2048 → 512 ReLU network on its own. The middle width was a choice. The final width is constrained by the addition to the original row. Tokens become vectors through a learned embedding table, which is shared with the output layer (weight tying) and scaled by √512 (the paper does not say why; a common reading is that it keeps word identity from being swamped by the positional signal)."],
                [("Ch 03", "03-neural-nets"), ("Ch 05", "05-embeddings"), ("Ch 11", "11-ffn-residual-norm")]),
        reading("pe", "📄 §3.5", "Positional encoding",
                "Swap “dog” and “man” in “dog bites man”. With the same token IDs still present, what part of the input tells the encoder that the roles have changed? Then look for why the authors wanted a fixed shift to be easy to express.",
                [("§3.5", "We chose this function because we hypothesized it would allow the model to easily learn to attend by relative positions, since for any fixed offset k, PEpos+k can be represented as a linear function of PEpos.")],
                ["Attention is blind to order, so sine and cosine waves of geometrically spaced wavelengths are added to the embeddings. Shifting by k positions is a rotation of each sin/cos pair, a fixed linear map. Table 3 row E gives similar development scores for learned positions. The authors hoped the formula would also work on longer sequences. Producing a vector for a new position and translating well at that position are separate tests."],
                [("Ch 12", "12-positional-encoding")]),
        ),
        reading("why", "📄 §4, Table 1", "Why self-attention",
                "Imagine choosing a layer for a short sentence and then for a whole book. Read Table 1 once for the amount of arithmetic and again for the steps that must wait. Does a shorter path between words always mean less total work?",
                [("§4", "As noted in Table 1, a self-attention layer connects all positions with a constant number of sequentially executed operations, whereas a recurrent layer requires O(n) sequential operations.")],
                ["Three yardsticks: compute per layer (leading-order n²d versus nd²: cheaper when n < d, by these scaling terms), sequential steps (O(1) versus O(n)), and path length between any two positions (O(1) versus O(n) or O(log n)). Compared with recurrence, full self-attention has shorter paths and fewer sequential stages. As the input grows, its pair count can still dominate. Restricting attention to a neighbourhood saves work at the cost of direct connections."],
                [("Ch 14", "14-why-self-attention"), ("Ch 21", "21-inference-at-scale")]),
        reading("training", "📄 §5", "Training",
                "You can now run the network. Could you train it from the diagram alone? Follow one batch from sentence pairs to a weight update. Find what determines the size of that update early in training and what changes it later.",
                [("§5.2", "We trained our models on one machine with 8 NVIDIA P100 GPUs."),
                 ("§5.3", "This corresponds to increasing the learning rate linearly for the first warmup_steps training steps, and decreasing it thereafter proportionally to the inverse square root of the step number. We used warmup_steps = 4000.")],
                ["About 4.5M English-German sentence pairs with a shared 37K BPE vocabulary, batches of about 25,000 + 25,000 tokens grouped by length, 100,000 steps (12 hours) for the base model. Adam with β₂ = 0.98 and ε = 10⁻⁹, a warmup-then-inverse-square-root learning rate (equation 3), residual dropout 0.1 and label smoothing 0.1. In this experiment the model assigned less probability on average to the exact reference tokens but produced translations with better phrase overlap. See the [two ways to grade the same prediction](15-training.html#regularization)."],
                [("Ch 01", "01-the-job-tokens"), ("Ch 15", "15-training")]),
        reading("results", "📄 §6, Tables 2, 3, 4", "Results",
                "The authors claim better translations at lower training cost. Which numbers let you test that claim? Then separate two different questions. Which design choices helped, and did the same architecture work outside translation?",
                [("§6.1", "Even our base model surpasses all previously published models and ensembles, at a fraction of the training cost of any of the competitive models."),
                 ("§6.2", "While single-head attention is 0.9 BLEU worse than the best setting, quality also drops off with too many heads.")],
                ["New state of the art on English-German (28.4) and English-French (41.8) with beam search (beam 4, length penalty 0.6) and checkpoint averaging, at a fraction of competitors' training FLOPs. The ablations explore heads, key size, model size, dropout and label smoothing. A variant of the model also parses English competitively.",
                 "**Which table would settle a disagreement?** Use Table 2 to compare complete translation systems. Use Table 3 to check a change within this architecture on development data. Use Table 4 for phrase structure. You can't attribute the gap between two entire systems to one setting."],
                [("Ch 16", "16-decoding"), ("Ch 17", "17-results")]),
        reading("conclusion", "📄 §7 and the appendix", "Conclusion, future work, attention visualizations",
                "Draw a line between what the authors demonstrated in 2017 and what they hoped someone would try next. Which later developments from Chapters 19 to 21 answer those wishes? For the appendix plots, ask what you can infer from a large weight alone.",
                [("§7 Conclusion", "In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-attention."),
                 ("§7 Conclusion", "We plan to extend the Transformer to problems involving input and output modalities other than text and to investigate local, restricted attention mechanisms to efficiently handle large inputs and outputs such as images, audio and video. Making generation less sequential is another research goals of ours.")],
                ["Every item on that future-work list happened: images (Vision Transformer, 2020), audio (Whisper), local attention (sliding windows), faster generation (speculative decoding). And the appendix figures show heads that appear to track long-range links and pronoun references, patterns nobody programmed. (Yes, “another research goals” is in the original. We left it alone.)"],
                [("Ch 18", "18-what-heads-learned"), ("Ch 19", "19-decoder-only-and-modern-blocks"), ("Ch 20", "20-scaling"), ("Ch 21", "21-inference-at-scale")]),
        section(
            "final-quiz", "🏆 The final exam", "Fifteen questions across the whole paper",
            p("Close the paper for a moment. Try answering in your own words before opening each answer. If you remember a formula but can't say what problem it solves, revisit the matching worked example above. That's the useful part of getting a question wrong. 🎓"),
            quiz(
                ("What two things did the Transformer remove from earlier sequence models?", "Recurrence and convolutions."),
                ("Write equation 1 and give the shape of each matrix for n tokens with d_k = d_v = 64.", "softmax(QKᵀ/√d_k)V. Q, K, V are n × 64; QKᵀ is n × n; the output is n × 64."),
                ("Why divide by √d_k?", "If query and key components are independent with mean 0 and variance 1, their dot product has variance d_k; dividing by √d_k restores unit variance, so scores start at a sensible scale and softmax is much less likely to saturate (and kill its gradients)."),
                ("What do multiple heads buy, and what do they cost?", "Different heads can preserve different mixtures. In the paper the head widths shrink as the head count rises, keeping the projection budget fixed. Giving every head full width instead would increase that budget."),
                ("Name the three uses of attention in the model.", "Encoder self-attention, masked decoder self-attention, encoder-decoder attention."),
                ("Why does the decoder need a mask during training but the encoder does not?", "Training feeds the whole target at once (teacher forcing); without the mask a position could see the token it must predict. The source is fully known, so the encoder needs no causal mask."),
                ("Write the FFN and give its sizes in the base model.", "max(0, xW₁ + b₁)W₂ + b₂. Each of the 2048 temporary features reads 512 inputs, giving W₁ of shape 512 × 2048. Each final feature reads all 2048, giving W₂ of shape 2048 × 512. Each bias has one entry per output and the same maps serve every position."),
                ("What exactly is “Add & Norm”?", "LayerNorm(x + Sublayer(x)). If the sub-layer returns zero the addition leaves x alone, but LayerNorm still runs. Moving the norm inside the branch would change this result."),
                ("Why does the model need positional encodings, and what property motivated sinusoids?", "Self-attention ignores order; sinusoids make PE(pos + k) a linear function (rotation) of PE(pos), so relative offsets are easy to learn."),
                ("What three matrices share weights in §3.4, and by what are embeddings multiplied?", "The encoder input embedding, the decoder input embedding and the pre-softmax output layer; the embeddings are multiplied by √d_model."),
                ("From Table 1: when is self-attention cheaper per layer than a recurrent layer?", "By the table's leading-order terms, when the sequence length n is smaller than the representation width d (n²d < nd²)."),
                ("Describe the learning-rate schedule in one sentence.", "Linear warmup for 4,000 steps, then decay proportional to 1/√step, scaled by d_model^−0.5."),
                ("Why could the paper's label smoothing hurt perplexity yet help BLEU?", "Smoothing reduces the reward for total certainty on a single target. Perplexity grades probabilities on the reference tokens. BLEU scores phrase overlap in the generated text. The two measures can move in different directions, and in these experiments they did."),
                ("Which decoding settings did the paper use for translation?", "Beam search with beam size 4, length penalty α = 0.6, maximum output length input + 50, plus checkpoint averaging (5 for base, 20 for big)."),
                ("Name one slip in the paper.", "Any of: 41.0 vs 41.8 BLEU (§6.1 vs abstract and Table 2); BPE cited as [3] instead of [31] (§5.1); §6.3's “all previous models except the RNNG” while Table 4 also shows Luong et al.'s 93.0 above the Transformer's 92.7. (Bonus puzzle: “three types of regularization” under two headings in §5.4.)"),
            ),
        ),
        section(
            "next", "🚀 Where to go next", "Keep building",
            p("What would you like to be able to do without the book open? Pick the crate exercise to build something, the illustrated walkthrough to revisit a picture, or the implementation links to compare your mental model with working code."),
            cards(
                ("🦀 Extend the crate", "Add training", "Implement backprop for the attention layer in `code/rust` and train the tiny model to copy or reverse a sequence. You will need everything from Chapters 03, 08 and 15."),
                ("📓 The Annotated Transformer", "Harvard NLP", "[nlp.seas.harvard.edu/annotated-transformer](https://nlp.seas.harvard.edu/annotated-transformer/): the paper interleaved with a complete PyTorch implementation."),
                ("🎨 The Illustrated Transformer", "Jay Alammar", "[jalammar.github.io/illustrated-transformer](https://jalammar.github.io/illustrated-transformer/): a classic visual walkthrough, good as a second angle."),
                ("🧑‍💻 nanoGPT", "Andrej Karpathy", "[github.com/karpathy/nanoGPT](https://github.com/karpathy/nanoGPT): a small, readable decoder-only GPT you can train on a laptop or a single GPU."),
                ("📦 The original code", "tensor2tensor", "[github.com/tensorflow/tensor2tensor](https://github.com/tensorflow/tensor2tensor): linked from the paper's conclusion (now archived)."),
            ),
            callout("🎓 Certificate of completion", "This certifies that you have read “Attention Is All You Need”, understood every equation, counted 65 million parameters by hand (give or take 2 million), and found three slips and a puzzle in a famous paper. You may now explain Transformers at parties. Results at parties not guaranteed. 🥳"),
        ),
    ]
    return course.chapter_page(
        "22-capstone",
        paint="read the paper with me",
        lede="The finish line: read the real paper, section by section, with this page as your companion. Use each question to guide your reading, then check your answer against the quotation, the plain-language explanation and a worked example. Then a final exam, and where to go next. 🎓",
        learn=[
            "read every section of the paper and explain it in your own words",
            "pass the final exam across all sections",
            "pick a next project to keep the knowledge alive",
        ],
        sections=sections,
        joke="You made it! Your attention was, in fact, all you needed. 🎉",
    )
