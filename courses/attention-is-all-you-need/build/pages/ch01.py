"""Chapter 01: the job (sequence transduction), tokens, BPE, autoregressive generation."""

import re
from html import escape

from lib import course
from lib.core import bullets, callout, code_pair, eq, figure, html, menu, p, quiz, quote, rich, section, table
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


def corpus_figure(c) -> str:
    """The toy training data: four words with how often each appears, then the same words split into letters."""
    s = Svg(1000, 250, "The toy training text: four words and their counts, each split into letters plus an end marker")
    s.text(20, 18, "word in the training text", 13, "muted", anchor="start", weight=800)
    s.text(300, 18, "step 0: the same word as single letters, plus </w> (end of word)", 13, "muted", anchor="start", weight=800)
    for k, (word, freq) in enumerate(c["corpus"]):
        y = 38 + k * 52
        s.box(20, y, 120, 36, word, "orange_soft", "orange", 15)
        s.box(150, y + 4, 110, 28, f"appears {freq}×", "white", "line", 12, weight=700, r=14)
        x = 300
        for ch in list(word) + ["</w>"]:
            end = ch == "</w>"
            w = 46 if end else 30
            s.box(x, y + 3, w, 30, ch, "purple_soft" if end else "teal_soft", "purple" if end else "teal", 13, r=7)
            x += w + 6
    return s.render()


PIECE = re.compile(r"\[\[(.+?)\]\]")


def pc(tok: str) -> str:
    """One BPE piece as a small chip in the sans-serif text font, like the figures. A code font
    would draw the letter l almost like the digit 1, which made `l + o` read as `1 + o`."""
    cls = "piece end" if tok == "</w>" else "piece"
    return f'<span class="{cls}">{escape(tok)}</span>'


def pr(text: str) -> dict:
    """Kit rich text where [[x]] becomes a piece chip."""
    out, pos = [], 0
    for m in PIECE.finditer(text):
        out += [rich(text[pos:m.start()]), pc(m.group(1))]
        pos = m.end()
    out.append(rich(text[pos:]))
    return {"html": "".join(out)}


def chips(toks) -> str:
    return " ".join(pc(t) for t in toks)


def pair_html(a: str, b: str) -> str:
    return f"{pc(a)} + {pc(b)}"


def fig(svg: str, caption: str) -> dict:
    """figure() with [[piece]] chips allowed in the caption."""
    return html(f'<figure class="figure">{svg}<figcaption>{pr(caption)["html"]}</figcaption></figure>')


def _start(c):
    return [(list(w) + ["</w>"], f) for w, f in c["corpus"]]


def round1_rows(c):
    """Top pairs of round 1 with the words they occur in; counts re-added here and checked against the crate."""
    rows = []
    for pair, count in c["rounds"][0]["top"]:
        a, b = pair.split(" ")
        found = [(" ".join(s).replace(" </w>", "").replace(" ", ""), f) for s, f in _start(c)
                 if any(x == a and y == b for x, y in zip(s, s[1:]))]
        assert sum(f for _, f in found) == count, (pair, found, count)
        total = " + ".join(str(f) for _, f in found) + f" = {count}" if len(found) > 1 else str(count)
        rows.append([{"html": pair_html(a, b)}, " + ".join(f"{w} ({f}×)" for w, f in found),
                     f"**{total}**" if count == c["rounds"][0]["top"][0][1] else total])
    return rows


def round1_changes(c):
    before = _start(c)
    after = c["rounds"][0]["words"]
    return [[w, {"html": chips(b)}, {"html": chips(a) + (" ✨ changed" if a != b else " (unchanged)")}]
            for (w, _), (b, _f), (a, _g) in zip(c["corpus"], before, after)]


def rounds_rows(c):
    rows, prev = [], _start(c)
    for k, r in enumerate(c["rounds"], 1):
        a, b = r["merged"].split(" ")
        top = ",&nbsp;&nbsp; ".join(f'{pair_html(*p.split(" "))}:&nbsp;{n}' for p, n in r["top"][:4])
        changed = [f"{escape(w)}: {chips(after)}" for (w, _), (before, _f), (after, _g) in zip(c["corpus"], prev, r["words"]) if before != after]
        rows.append([str(k), {"html": top}, {"html": f"{pair_html(a, b)} → {pc(a + b)}"}, {"html": "<br>".join(changed)}])
        prev = r["words"]
    return rows


def merges_figure(N, word: str = "newest") -> str:
    prog = N["ch01"][f"{word}_progress"]
    merges = N["ch01"]["merges"]
    s = Svg(1000, 36 + 36 * len(prog), f"How the word '{word}' changes as the learned merges are applied in order")
    s.text(20, 18, "merge rule (in the order learned)", 13, "muted", anchor="start", weight=800)
    s.text(300, 18, f"“{word}” after applying the rules so far", 13, "muted", anchor="start", weight=800)
    last = None
    for k, toks in enumerate(prog):
        y = 32 + k * 36
        label = "start: characters" if k == 0 else f"#{k}: {merges[k - 1].replace(' ', ' + ')}"
        changed = last is not None and toks != last
        s.text(20, y + 15, label, 13, "purple" if changed else "muted", anchor="start", weight=700)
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
                "We want a vocabulary of reusable **pieces**: whole words when they are common, smaller chunks when they are rare. The paper used **byte-pair encoding** (BPE, Sennrich et al. 2015) to learn those pieces from data, for English-German. The whole idea in one sentence: **start from single letters, and keep gluing together the two neighbouring pieces that appear side by side most often in the training text.** Every glue step creates one new piece. Do it 37,000 times and you have the paper's vocabulary. 🧩",
                "Think of a phone keyboard that learns your habits: if you type “th” constantly, it would make sense to give “th” its own key. Then maybe “the”. BPE does exactly that, automatically, by counting. Below is the full process on a tiny example, every number computed by the Rust crate (and re-counted by Python).",
            ),
            p(pr(f"**Step 1: the training text.** Real training uses millions of sentences. To keep it small, the BPE paper's example "
                 f"pretends the entire training text contains just four distinct words, repeated: “low” 5 times, “lower” 2 times, "
                 f"“newest” 6 times and “widest” 3 times ({sum(f for _, f in c['corpus'])} words in total). Order and sentences do not "
                 f"matter for BPE, only which words occur and how often. Each word starts out split into single letters, plus a special "
                 f"end marker [[</w>]]:")),
            fig(corpus_figure(c), "The starting point: every letter is its own piece. The marker [[</w>]] means “the word ends here”, so the learned pieces can tell a word-ending “est” (as in newest) from an “est” in the middle of a word (as in “estimate”)."),
            p("**Step 2: count neighbouring pairs.** Look at every two pieces that sit next to each other inside a word, and count how often that pair occurs in the whole training text. A word that appears 6 times contributes 6 to the count of each of its pairs. Round 1's top pairs:"),
            table(
                ["Pair of neighbours", "Where it occurs", "Count"],
                round1_rows(c),
                note=[pr("Three pairs tie at 9. The rule in our code: on a tie, take the alphabetically first pair, so [[e]] + [[s]] wins. (Any fixed tie rule works; it only has to be the same every time.)")],
            ),
            p(pr("**Step 3: merge the winner everywhere.** Wherever [[e]] is directly followed by [[s]], replace the two pieces with one new piece [[es]]. That is one learned rule: [[e]] + [[s]] → [[es]]. After round 1 the words look like this (only newest and widest contain e followed by s, so only they change):")),
            table(
                ["Word", "Before round 1", "After round 1"],
                round1_changes(c),
            ),
            p("**Step 4: repeat.** Count again on the new pieces, merge the new winner, record the rule, and so on. Each round adds one piece to the vocabulary. Here are all ten rounds; the last column shows only the words that changed in that round:"),
            table(
                ["Round", "Top neighbour pairs (count)", "Rule learned", "Words that changed"],
                rounds_rows(c),
                note="Rounds 1 to 3 build the common ending “est” + end of word, which appears 9 times. Rounds 4 and 5 build “low” (7 times: low and lower). Rounds 6 to 8 finish “newest” as one piece, because it is the most frequent word. The output of training is this ordered list of 10 rules, nothing else.",
            ),
            fig(merges_figure(N), "The same story from one word's point of view. Read it top to bottom: each row is one rule, in the order it was learned; the chips show how “newest” is split after that rule. Teal rows changed the word; grey rows (like [[l]] + [[o]]) did not touch it because “newest” has no l followed by o."),
            p(pr("**Using the rules on new text.** To tokenize any word, even one never seen in training, split it into letters plus [[</w>]] and apply the learned rules **in the order they were learned**. Here is “lowest”, which is not in the training text at all:")),
            fig(merges_figure(N, "lowest"), "Rule 1 ([[e]] + [[s]]) applies, then [[es]] + [[t]], then [[est]] + [[</w>]], then [[l]] + [[o]] and [[lo]] + [[w]]. The remaining rules find nothing to merge. Result: two pieces, [[low]] [[est</w>]], both learned from other words. 🎉"),
            table(
                ["Word", "Pieces after applying all 10 rules", "Why"],
                [[w, {"html": chips(toks)},
                  pr({"low": "in training 5 times: became one piece (rule 9)", "lower": "the “er” ending appeared only twice, so no rule was learned for it (yet)",
                      "newest": "the most frequent word: one piece (rules 6 to 8)", "widest": "[[est</w>]] is shared, and [[dest</w>]] was learned too (rule 10), but [[w]] and [[i]] stay letters",
                      "lowest": "never seen, yet built from two learned pieces 🎉", "newer": "never seen: [[ew]] is a learned piece, the rest are letters", "wider": "never seen, and no rule fits: all letters"}[w])]
                 for w, toks in c["tokenized"].items()],
                note="Each chip is one piece, and each piece becomes one token for the model. Common words end up as one token, rare words as a few, and a word made of known letters can always be spelled somehow. With more rounds, “lower” would eventually earn its own piece too.",
            ),
            callout("📏 From toy to the paper", "Same algorithm, bigger numbers: the paper ran it on about 4.5 million sentence pairs (English and German together) until it had about 37,000 pieces. Frequent words (“the”, “Haus”) become one token; rare ones (“unbelievably”) become a few. The model only ever sees the resulting token ids."),
            p("The same algorithm as code. Training (count pairs, merge the most frequent, record the rule, repeat):"),
            code_pair("bpe.rs", "learn_merges", "tokenize_bpe.py", "learn_merges"),
            p("And tokenizing (split into letters, then replay the rules in the order they were learned):"),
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
