"""Chapter 01: the job (sequence transduction), tokens, BPE, autoregressive generation."""

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, menu, p, quiz, quote, section, table
from lib.svg import Svg


def chip_row(s: Svg, x: float, y: float, tokens, fill, stroke, size=13, gap=6, min_w=26) -> float:
    for tok in tokens:
        w = max(min_w, len(tok) * size * 0.62 + 16)
        s.box(x, y, w, 30, tok, fill, stroke, size, weight=700, r=8, sw=1.4)
        x += w + gap
    return x


def three_ways() -> str:
    s = Svg(1000, 300, "One sentence tokenized as characters, as words, and as subwords")
    rows = [
        ("🔡 characters", list("The cats are unbelievably fluffy"), "coral_soft", "coral", "tiny vocabulary (~100), very long sequences"),
        ("📖 words", ["The", "cats", "are", "unbelievably", "fluffy"], "orange_soft", "orange", "short sequences, but a huge vocabulary and no plan for unseen words"),
        ("🧩 subwords", ["The", "▁cat", "s", "▁are", "▁un", "believ", "ably", "▁fluff", "y"], "teal_soft", "teal", "the compromise: ~37,000 pieces, any word made of known characters can be spelled"),
    ]
    for i, (label, toks, f, st, note) in enumerate(rows):
        y = 26 + i * 92
        s.text(20, y + 15, label, 15, st, anchor="start", weight=800)
        toks = [t if t != " " else "␣" for t in toks]
        chip_row(s, 160, y, toks, f, st, 12 if i == 0 else 13, 2 if i == 0 else 6, 22 if i == 0 else 26)
        s.text(160, y + 52, f"{len(toks)} tokens · {note}", 12, "muted", anchor="start", italic=True)
    return s.render()


def merges_figure(N) -> str:
    prog = N["ch01"]["newest_progress"]
    merges = N["ch01"]["merges"]
    s = Svg(1000, 36 + 36 * len(prog), "How the word 'newest' changes as BPE merges are learned")
    s.text(20, 18, "merge learned", 13, "muted", anchor="start", weight=800)
    s.text(300, 18, "“newest” after that merge", 13, "muted", anchor="start", weight=800)
    last = None
    for k, toks in enumerate(prog):
        y = 32 + k * 36
        label = "start: characters" if k == 0 else f"#{k}: {merges[k - 1].replace(' ', ' + ')}"
        changed = last is not None and toks != last
        s.text(20, y + 15, label, 13, "purple" if changed else "muted", anchor="start", weight=700, mono=True)
        chip_row(s, 300, y, toks, "teal_soft" if changed or k == 0 else "gray_soft", "teal" if changed or k == 0 else "line", 13)
        last = toks
    return s.render()


def generation_loop() -> str:
    s = Svg(1000, 300, "Autoregressive generation: each step sees the source plus everything generated so far")
    steps = [(["<s>"], "Die"), (["<s>", "Die"], "Katze"), (["<s>", "Die", "Katze"], "saß"), (["<s>", "Die", "Katze", "saß"], "<eos>")]
    for i, (prefix, nxt) in enumerate(steps):
        y = 24 + i * 66
        s.text(20, y + 15, f"step {i + 1}", 14, "purple", anchor="start", weight=800)
        s.box(100, y, 190, 30, "📥 The cat sat (source)", "orange_soft", "orange", 12, weight=700, r=8)
        s.text(305, y + 15, "+", 18, "muted", weight=800)
        x = chip_row(s, 325, y, prefix, "teal_soft", "teal", 13)
        s.arrow(x + 6, y + 15, x + 74, y + 15, "coral", 2.4)
        s.text(x + 40, y - 2, "model", 11, "muted")
        chip_row(s, x + 82, y, [nxt], "yellow_soft", "yellow", 13)
        if i < 3:
            s.text(x + 82 + len(nxt) * 8 + 40, y + 15, "↩ appended to the input for the next step", 12, "muted", anchor="start", italic=True)
    return s.render()


def build(N) -> dict:
    c = N["ch01"]
    sections = [
        section(
            "job", "🧳 The job", "Sequence in, sequence out",
            p(
                "Before any attention, a question: what is the machine for? The paper calls it **sequence transduction**: turn one sequence of symbols into another. English sentence in, German sentence out. The output can be longer or shorter than the input, and word order can change (“the black cat” is “le chat noir” in French: the adjective jumps behind the noun). 🐈‍⬛",
                "In code terms, the model is a function `fn translate(source: &[Token]) -> Vec<Token>`, except nobody writes its body by hand. It is learned from millions of example pairs. The paper's second task, **constituency parsing** (§6.3), uses the very same function shape: sentence in, bracketed parse tree out, written as a sequence of symbols.",
            ),
            quote("§3 Model Architecture", r"Here, the encoder maps an input sequence of symbol representations (x1, ..., xn) to a sequence of continuous representations z = (z1, ..., zn). Given z, the decoder then generates an output sequence (y1, ..., ym) of symbols one element at a time."),
            p(r"Notation you will see everywhere: the source has $n$ tokens $x_1, \dots, x_n$, the output has $m$ tokens $y_1, \dots, y_m$. The $z_i$ are vectors (Chapter 02), one per source token: the encoder's understanding of each word in context."),
        ),
        section(
            "tokens", "🔤 Tokens", "The model never sees letters or words, it sees tokens",
            p(
                "Computers need a finite menu of symbols. Three obvious choices, each with a problem:",
            ),
            figure(three_ways(), "Characters make sequences very long. Words make the vocabulary enormous and break on any word never seen in training. **Subwords** split rare words into frequent pieces (the ▁ marks “starts a new word”; this split is illustrative, not from a real tokenizer)."),
            p(
                "Subword tokenizers keep common words whole (“The”, “are”) and spell rare words from pieces (“un”, “believ”, “ably”). The vocabulary stays a manageable size, any word made of characters the tokenizer knows can still be written (byte-level BPE, below, extends that to any text at all), and pieces like “un” or “ably” carry meaning the model can reuse. 🧩",
                "If you have ever wondered why an LLM struggles to count the r's in “strawberry”: it may see something like “str” + “aw” + “berry”, not ten letters. Tokens are also what API bills and context windows are measured in. Now you know what you are paying for. 💸",
            ),
        ),
        section(
            "bpe", "🧪 Byte-pair encoding", "How a subword vocabulary is learned",
            p(
                "The paper used **byte-pair encoding** (BPE, Sennrich et al. 2015) for English-German. The algorithm is delightfully simple, a compression trick repurposed:",
            ),
            bullets(
                "Start with every word split into characters, plus an end-of-word marker `</w>`.",
                "Count every adjacent pair of symbols across the corpus (weighted by how often each word appears).",
                "Merge the most frequent pair into one new symbol, everywhere. Record the merge.",
                "Repeat until the vocabulary is the size you want (about 37,000 for the paper).",
            ),
            p(
                "Here is the toy corpus from the BPE paper: “low” ×5, “lower” ×2, “newest” ×6, “widest” ×3. The pair `e s` appears in newest (6) and widest (3): 9 times, the most. So it merges first. Watch the word “newest” get assembled:",
            ),
            figure(merges_figure(N), "Each row is one learned merge (left) and what “newest” looks like afterwards (right). Highlighted rows are the merges that changed this word. Computed by `bpe::learn_merges` in the Rust crate."),
            table(
                ["Word", "Tokens after 10 merges", "Comment"],
                [[f"`{w}`", " · ".join(f"`{t}`" for t in toks),
                  {"low": "frequent: one token", "newest": "frequent: one token", "lowest": "never seen, built from `low` + `est</w>` 🎉", "newer": "never seen, spelled from pieces", "wider": "never seen: mostly characters"}.get(w, "")]
                 for w, toks in c["tokenized"].items()],
                note="The unseen word “lowest” still gets a sensible two-piece spelling. That is the whole point: no word made of known characters is ever out of vocabulary.",
            ),
            code_pair("bpe.rs", "learn_merges", "tokenize_bpe.py", "learn_merges"),
            code_pair("bpe.rs", "apply_merges", "tokenize_bpe.py", "apply_merges",
                      note="Tokenizing a new word replays the merges in the order they were learned. Production BPE tokenizers (Hugging Face `tokenizers`, `tiktoken`, SentencePiece in BPE mode) do the same thing with faster data structures; SentencePiece's unigram mode works differently, scoring whole segmentations."),
        ),
        section(
            "paper-data", "📦 What the paper fed it", "Datasets and vocabularies (§5.1)",
            table(
                ["Task", "Training data", "Tokenizer", "Vocabulary"],
                [
                    ["English → German", "WMT 2014, about 4.5 million sentence pairs", "byte-pair encoding", "about 37,000 tokens, **shared** by both languages"],
                    ["English → French", "WMT 2014, 36 million sentences", "word-piece", "32,000 tokens"],
                    ["Constituency parsing", "WSJ Penn Treebank, about 40K sentences (plus 17M semi-supervised)", "(not specified)", "16K (WSJ only) / 32K"],
                ],
            ),
            quote("§5.1 Training Data and Batching", "Sentences were encoded using byte-pair encoding [3], which has a shared source-target vocabulary of about 37000 tokens."),
            callout("🐞 Spot the bug (preview)", "Reference [3] in the paper is Britz et al., “Massive exploration of neural machine translation architectures”. Byte-pair encoding for translation is reference [31], Sennrich et al. A tiny citation slip; Chapter 18 collects three of these."),
            p("Why a **shared** vocabulary? English and German share many subword pieces (names, numbers, “Computer”, “Hotel”). One table for both languages also lets the model use a single embedding matrix for input and output, a trick called weight tying (Chapter 05)."),
        ),
        section(
            "autoregressive", "🔁 One token at a time", "Autoregressive generation",
            figure(generation_loop(), "The decoder writes the translation one token per step. Each new token is appended to its own input. Generation stops when it emits the special end-of-sentence token."),
            p(
                "The paper's decoder is **auto-regressive**: “consuming the previously generated symbols as additional input when generating the next” (§3). Probability-wise, the model breaks the whole output into a chain of next-token guesses:",
            ),
            eq(r"P(y_1, \dots, y_m \mid x) = \prod_{t=1}^{m} P(y_t \mid y_1, \dots, y_{t-1}, x)", None,
               r"Read it as: the probability of the whole translation is the product of the probabilities of each token, given the source $x$ and all tokens before it. The $\prod$ is just multiplication in a loop, like `.product()`."),
            p(
                "This is also exactly how your chatbot writes replies: one token at a time, each conditioned on everything so far. Three special tokens show up in practice: `<s>` (start), `<eos>` (end of sentence, “I'm done”), and `<pad>` (filler to make a batch of sentences the same length; you can see `<pad>` in the paper's attention plots in Figures 3 to 5).",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Tokenizers, and ways to generate",
            menu([
                ("Characters", "One token per character (or byte).", "Some research models; robust to typos.", False),
                ("Words", "One token per whitespace word, plus `<unk>` for unknowns.", "Pre-2015 translation systems.", False),
                ("BPE", "Merge frequent pairs of symbols (Sennrich 2015).", "This paper's English-German model; GPT family.", True),
                ("WordPiece", "Like BPE, but merges chosen by likelihood gain (Schuster and Nakajima 2012, used in GNMT 2016).", "This paper's English-French model; BERT.", True),
                ("Unigram LM", "Start big, prune pieces that matter least (Kudo 2018), usually via SentencePiece.", "T5, many multilingual models.", "came later"),
                ("Byte-level BPE", "BPE over raw bytes, so any text, emoji included, is representable.", "GPT-2 onwards, `tiktoken`, LLaMA 3.", "came later"),
            ], note="The paper used two of the six: BPE for German, word-piece for French. Both split rare words into frequent pieces; they differ in how they pick merges."),
            menu([
                ("Autoregressive", "One token at a time, left to right, each conditioned on the previous ones.", "This paper, GPT, Claude, almost every chat LLM.", True),
                ("Non-autoregressive", "Predict all output tokens in parallel (faster, usually worse).", "Research since 2018 (for example Gu et al.).", "a later answer to §7's goal of “less sequential” generation"),
                ("Diffusion-style text", "Start from noise or masks, refine the whole sequence over several steps.", "Research and some recent code models.", "came later"),
            ], heading="Ways to produce the output sequence"),
        ),
        section(
            "quiz", "❓ Quick check", "Tokens and generation",
            quiz(
                ("Why not just use whole words as tokens?", "The vocabulary would be enormous (every inflection, name and typo) and any word not seen in training would be unknown. Subwords keep the vocabulary around 30 to 40 thousand while still spelling every word made of known characters (byte-level BPE covers any text)."),
                ("In the toy corpus, why is `e s` the first merge?", "It occurs in “newest” (6 times) and “widest” (3 times): 9 in total, tied with `s t` and `t </w>`. Ties go to the alphabetically smallest pair, `e s`."),
                (r"What does the product $\prod_t P(y_t \mid y_{<t}, x)$ mean in plain words?", "The probability of a whole output sentence is the product of the probabilities of each token given the source and all tokens before it. Generation picks tokens one by one using exactly these conditional probabilities."),
                ("Why did the paper use one shared vocabulary for English and German?", "The languages share many subword pieces, and a shared table allows one embedding matrix for the encoder input, decoder input and output layer (weight tying, Chapter 05)."),
            ),
        ),
    ]
    return course.chapter_page(
        "01-the-job-tokens",
        paint="tokens, and one at a time",
        lede="What the machine is for (turn one sequence into another), what it actually reads (tokens, not words), and how it writes (one token at a time, forever looking over its own shoulder). 🔤",
        learn=[
            "explain sequence transduction with the paper's own notation",
            "run byte-pair encoding by hand on a toy corpus",
            "write the autoregressive factorization and say what it means",
        ],
        sections=sections,
        joke="This chapter was 37,000 tokens long. Just kidding, we used BPE. 🧩",
    )
