"""Chapter 01: the job (sequence transduction), tokens, BPE, autoregressive generation."""

import math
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


THREE_WAYS = [
    ("🔡 characters", list("The cats are unbelievably fluffy"), "coral_soft", "coral", "tiny vocabulary (~100), very long sequences"),
    ("📖 words", ["The", "cats", "are", "unbelievably", "fluffy"], "orange_soft", "orange", "short sequences, but a huge vocabulary and no plan for unseen words"),
    ("🧩 subwords", ["The", "▁cat", "s", "▁are", "▁un", "believ", "ably", "▁fluff", "y"], "teal_soft", "teal", "the compromise: ~37,000 pieces, any word made of known characters can be spelled"),
]


def tradeoff_rows(N):
    """Vocabulary size against sequence length for the example sentence: table rows of 512 numbers
    per vocabulary entry, and n x n attention pairs per sentence."""
    d_model, sizes = 512, [("Characters", 100, "about 100"), ("Words", 500_000, "say 500,000 (every form of every word)"), ("Subwords, as in the paper", 37_000, "about 37,000")]
    assert 37_000 * d_model == N["ch13"]["base"]["embeddings"]
    rows = []
    for (name, v, label), (_, toks, *_r) in zip(sizes, THREE_WAYS):
        n = len(toks)
        rows.append([name, label, f"{v * d_model:,}", str(n), f"{n * n:,}"])
    return rows


def three_ways() -> str:
    s = Svg(1000, 300, "One sentence tokenized as characters, as words, and as subwords")
    for i, (label, toks, f, st, note) in enumerate(THREE_WAYS):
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


def toy_vocab(c):
    """The toy tokenizer's vocabulary: the letters seen in training plus </w>, then one new piece per rule."""
    letters = sorted({ch for w, _ in c["corpus"] for ch in w}) + ["</w>"]
    learned = [m.replace(" ", "") for m in c["merges"]]
    return letters, learned


def vocab_figure(c) -> str:
    letters, learned = toy_vocab(c)
    s = Svg(1000, 200, "The toy vocabulary: every piece gets an id, letters first, then the pieces learned by the rules in order")
    rows = [("the letters seen in training, plus </w>", letters, 0, "teal_soft", "teal"),
            ("the 10 pieces learned by the rules, in order", learned, len(letters), "yellow_soft", "yellow")]
    for r, (label, toks, start, fill, stroke) in enumerate(rows):
        y = 34 + r * 88
        s.text(20, y - 13, label, 13, "muted", anchor="start", weight=800)
        x = 20
        for k, tok in enumerate(toks):
            w = max(30, len(tok) * 8 + 14)
            s.box(x, y, w, 30, tok, "purple_soft" if tok == "</w>" else fill, "purple" if tok == "</w>" else stroke, 13, weight=700, r=7)
            s.text(x + w / 2, y + 46, f"id {start + k}", 11, "muted", weight=700)
            x += w + 8
    return s.render()


def ids_rows(c):
    letters, learned = toy_vocab(c)
    ids = {tok: i for i, tok in enumerate(letters + learned)}
    return [[w, {"html": chips(c["tokenized"][w])}, ", ".join(str(ids[t]) for t in c["tokenized"][w])] for w in ("lowest", "newer")]


def chain_rows(N, sentence: str = "the cat sat <eos>"):
    """The chain rule, step by step, on Chapter 16's toy model: each step's next-token distribution,
    the chosen token's probability and the running product, checked against the crate's totals."""
    tree = N["ch16"]["tree"]
    words, rows, prod, logsum = sentence.split(), [], 1.0, 0.0
    for t, w in enumerate(words):
        prefix = " ".join(words[:t])
        options = [(r["path"].split()[-1], r["p"]) for r in tree if r["depth"] == t + 1 and r["path"].startswith(prefix)]
        assert abs(sum(p for _, p in options) - 1) < 1e-12, (prefix, options)
        p_w = dict(options)[w]
        prod *= p_w
        logsum += math.log(p_w)
        node = next(r for r in tree if r["path"] == " ".join(words[: t + 1]))
        assert abs(node["cumulative"] - prod) < 1e-12, (node, prod)
        dist = ", ".join(f"`{o}` {p:g}" for o, p in sorted(options, key=lambda op: -op[1]))
        rows.append([str(t + 1), f"`{prefix}`" if prefix else "(nothing yet)", dist, f"`{w}`", f"{p_w:g}", f"{prod:.3g}"])
    return rows, prod, logsum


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
                "In code terms, the model is a function `fn translate(source: &[Token]) -> Vec<Token>`, except nobody writes its body by hand. It is learned from millions of example pairs. Once we have that interface, we can try a different job. Can the writer describe the grammar of the source sentence? The authors tested this too. Their second task, **constituency parsing** (section 6.3), uses the same function shape: sentence in, bracketed parse tree out, written as a sequence of symbols. For “The cat sat” the target looks roughly like `(S (NP DT NN) (VP VBD))`: a sentence made of a noun phrase (determiner + noun) and a verb phrase (a past-tense verb).",
            ),
            p("**How the machine is split.** Think of a human interpreter. First they listen to the whole English sentence and form an understanding of it, word by word but with the whole sentence in mind: that is the **encoder**. Then they speak German one word at a time, at every word glancing back at their understanding of the source and at what they have already said: that is the **decoder**. Chapters 07 to 13 build both halves; this chapter is about the symbols that go in and come out."),
            quote("§3 Model Architecture", r"Here, the encoder maps an input sequence of symbol representations (x1, ..., xn) to a sequence of continuous representations z = (z1, ..., zn). Given z, the decoder then generates an output sequence (y1, ..., ym) of symbols one element at a time."),
            p(r"That sentence, decoded on the example this course follows from chapter to chapter (the source has $n$ tokens $x_1, \dots, x_n$, the output has $m$ tokens $y_1, \dots, y_m$):"),
            table(
                ["Symbol", "What it is", "In the example"],
                [
                    [r"$x_1, \dots, x_n$", "the source tokens, all known up front", "`The` `cat` `sat`, so $n = 3$"],
                    [r"$z_1, \dots, z_n$", "the encoder's output: one vector (a list of numbers, Chapter 02) per source token, each describing that word **in the context of the whole sentence**", "The authors chose 512 numbers per token for their main model, called the base model. Here that gives 3 rows of 512 numbers. Chapter 02 explains why we use rows."],
                    [r"$y_1, \dots, y_m$", "the output tokens, produced one at a time", "`Die` `Katze` `saß` `<eos>`, so $m = 4$ (the last token means “done”)"],
                ],
                note=r"Nothing forces $m = n$. “Thank you very much” (4 words) becomes “Vielen Dank” (2 words). The decoder simply keeps going until it produces `<eos>`.",
            ),
            p("**Where the function body comes from.** From examples: about 4.5 million pairs of (English sentence, German translation). Training nudges the model's numbers until, for each pair, the model gives the real translation a high probability. Chapter 03 shows how that nudging works and Chapter 04 how “high probability” is measured. Nobody ever tells the model a grammar rule."),
        ),
        section(
            "tokens", "🔤 Tokens", "What belongs in the translator's vocabulary?",
            p(
                "What goes in the `Token` slot of our translation function? Take “The cats are unbelievably fluffy”. If our dictionary knows “believe” but has never seen “unbelievably”, we still want to read the word. A **token** is one piece the model can look up by ID. It could be a letter, a word or part of a word. Watch what happens to the same sentence under each choice.",
            ),
            figure(three_ways(), "Characters make sequences very long. Words make the vocabulary enormous and break on any word never seen in training. **Subwords** split rare words into frequent pieces (the ▁ marks “starts a new word”; this split is illustrative, not from a real tokenizer)."),
            p("**Two costs pull in opposite directions.** Every entry in the vocabulary needs its own row in the model's embedding table (Chapter 05): 512 learned numbers per entry in the paper's base model. And every token in a sentence is one more position that attention compares with every other position (Chapter 14), so that work grows with the square of the sentence length. The same example sentence under each choice:"),
            table(
                ["Choice", "Vocabulary entries", "Embedding table (entries × 512)", "Tokens in the example", "Attention pairs (tokens × tokens)"],
                tradeoff_rows(N),
                note=(f"How to read it: left columns are the cost of the vocabulary, right columns the cost of each sentence. "
                      f"Our count of the whole base model is about {N['ch13']['base']['total'] / 1e6:.0f} million numbers (Chapter 13): "
                      f"a word vocabulary would need {500_000 * 512 / N['ch13']['base']['total']:.1f} times that for its table alone, "
                      f"while characters make the example {len(THREE_WAYS[0][1]) / len(THREE_WAYS[2][1]):.1f} times longer than subwords and its attention "
                      f"{len(THREE_WAYS[0][1]) ** 2 / len(THREE_WAYS[2][1]) ** 2:.0f} times more work. Subwords sit in the sweet spot."),
            ),
            p(
                "Subword tokenizers keep common words whole (“The”, “are”) and spell rare words from pieces (“un”, “believ”, “ably”). The vocabulary stays a manageable size, any word made of characters the tokenizer knows can still be written (byte-level BPE, below, extends that to any text at all), and pieces like “un” or “ably” carry meaning the model can reuse. 🧩",
                "**From text to what the model reads.** Tokenizing is the first step of a short pipeline: text → pieces (the tokenizer) → ids (a plain dictionary lookup, like a `Dictionary<string, int>`) → vectors (the embedding table, Chapter 05). The network itself only ever sees ids, and from Chapter 05 on, the vectors they stand for. The next section builds a tiny tokenizer from scratch and ends with real ids.",
                "If you have ever wondered why an LLM struggles to count the r's in “strawberry”: it may see something like “str” + “aw” + “berry”, not ten letters. Tokens are also what API bills and context windows are measured in. Now you know what you are paying for. 💸",
            ),
        ),
        section(
            "bpe", "🧪 Byte-pair encoding", "How a subword vocabulary is learned",
            p(
                "We want a vocabulary of reusable **pieces**: whole words when they are common, smaller chunks when they are rare. The paper used **byte-pair encoding** (BPE, Sennrich et al. 2015) to learn those pieces from data, for English-German. The whole idea in one sentence: **start from single letters, and keep gluing together the two neighbouring pieces that appear side by side most often in the training text.** Every glue step creates one new piece. The authors report about 37,000 vocabulary entries for English and German together. That count includes the starting pieces as well as pieces made by merging. 🧩",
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
            p("**Step 5: from pieces to ids.** The model does not read the pieces either; it reads numbers. The final vocabulary is every starting letter plus every learned piece, each given an id, the same way GPT-2's tokenizer lists its 256 starting bytes first and then its learned merges in order:"),
            fig(vocab_figure(c), f"The whole toy vocabulary: {sum(len(x) for x in toy_vocab(c))} pieces with ids {0} to {sum(len(x) for x in toy_vocab(c)) - 1}. Teal: the letters that occur in the training text, plus [[</w>]]. Yellow: one new piece per rule, in the order learned. The ids are just positions in this list, like an enum."),
            table(
                ["Word", "Pieces", "What the model receives"],
                ids_rows(c),
                note="Tokenizing is now complete: text in, a list of ids out. Chapter 05 turns each id into a vector of numbers, and everything after that is arithmetic.",
            ),
            callout("📏 From toy to the paper", "Same algorithm, bigger numbers: the paper ran it on about 4.5 million sentence pairs (English and German together) until it had about 37,000 pieces. A frequent word can become a single piece, while a rarer one can still be spelled with several pieces. The model only ever sees the resulting token ids."),
            p("The same algorithm as code. Training (count pairs, merge the most frequent, record the rule, repeat):"),
            code_pair("bpe.rs", "learn_merges", "tokenize_bpe.py", "learn_merges"),
            p("And tokenizing (split into letters, then replay the rules in the order they were learned):"),
            code_pair("bpe.rs", "apply_merges", "tokenize_bpe.py", "apply_merges",
                      note="Tokenizing a new word replays the merges in the order they were learned. Production BPE tokenizers (Hugging Face `tokenizers`, `tiktoken`, SentencePiece in BPE mode) do the same thing with faster data structures; SentencePiece's unigram mode works differently, scoring whole segmentations."),
        ),
        section(
            "paper-data", "📦 What the paper fed it", "Datasets and vocabularies (§5.1)",
            p("Our tiny vocabulary depended on which words we counted. Change the text and a different pair might win the very first merge. **What text did the authors actually have, and which sentences did they keep away from the model to test it later?** That distinction matters as much as the choice of tokenizer."),
            p("**WMT** is the yearly Workshop (now Conference) on Machine Translation. Its shared task hands every research group the same training data and the same held-out test sentences, so that scores from different papers can be compared: a standardized exam. One training example is simply a sentence and its human translation, such as “The cat sat on the mat.” and “Die Katze saß auf der Matte.”. The paper reports its final scores on the 2014 test set (newstest2014) and tunes its design choices on the 2013 one (newstest2013, Table 3)."),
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
            p("Why a **shared** vocabulary? The BPE rules were learned on English and German text together, so pieces the two languages have in common (names, numbers, “Computer”, “Hotel”) exist once instead of twice. One table for both languages also lets the model use a single embedding matrix for the encoder input, the decoder input and the output layer, a trick called weight tying (Chapter 05)."),
            p(f"**What that buys, in numbers** (our parameter count, Chapter 13): the shared table holds {N['ch13']['base']['embeddings']:,} numbers, "
              f"{N['ch13']['base']['embeddings'] / N['ch13']['base']['total']:.0%} of the whole base model. "
              f"With three separate tables the model would have {N['ch13']['untied_base_total']:,} numbers instead of {N['ch13']['base']['total']:,}: "
              f"{(N['ch13']['untied_base_total'] - N['ch13']['base']['total']) / 1e6:.1f} million more, two extra tables of the same size."),
        ),
        section(
            "autoregressive", "🔁 One token at a time", "Autoregressive generation",
            p("We now have a way to turn a finished sentence into IDs. At translation time there's a small inconvenience. The German sentence doesn't exist yet. 😅 Start with the English source and a special start symbol. Ask for the next token, append it to the German prefix and ask again. Watch how “Die” moves from the output of one step to the input of the next."),
            figure(generation_loop(), "The decoder writes the translation one token per step. Each new token is appended to its own input. Generation stops when it emits the special end-of-sentence token."),
            p(
                "The paper's decoder is **auto-regressive**: “consuming the previously generated symbols as additional input when generating the next” (§3). Probability-wise, the model breaks the whole output into a chain of next-token guesses:",
            ),
            eq(r"P(y_1, \dots, y_m \mid x) = \prod_{t=1}^{m} P(y_t \mid y_1, \dots, y_{t-1}, x)", None,
               r"Read it as: the probability of the whole translation is the product of the probabilities of each token, given the source $x$ and all tokens before it. The $\prod$ is just multiplication in a loop, like `.product()`."),
            p("**The chain, worked by hand.** The paper's English-German model has about 37,000 possible next tokens, so here is a toy model with six (`<eos>`, `the`, `a`, `cat`, `dog`, `sat`), the same one Chapter 16 uses for beam search. At each step it gives every possible next token a probability; we pick one, multiply its probability into the running total, append it, and ask again:"),
            table(
                ["Step", "Tokens so far", "The model's next-token probabilities", "Chosen", "P(chosen)", "Running product"],
                chain_rows(N)[0],
                note=(r"How to read a row: the model looks at the tokens so far and answers with a full distribution that sums to 1 (tokens with probability 0 are left out). "
                      r"The last column is the formula's $\prod$ after that step, so P(“the cat sat `<eos>`”) = "
                      + " × ".join(r[4] for r in chain_rows(N)[0]) + f" = {chain_rows(N)[1]:g}. "
                      r"Here there is no source sentence, so $x$ drops out; a translation model computes the same chain with the English sentence as extra input."),
            ),
            p(
                "**Why the formula is exact.** It is the chain rule of probability, P(A and B) = P(A) × P(B given A), applied once per token. No approximation is involved. The only modelling choice is that one network computes every factor.",
                f"**Why real systems add logs instead.** Every factor is below 1, so long products shrink fast. A 2,000-token reply in which every token had probability 0.5 has total probability $0.5^{{2000}} \\approx 10^{{{2000 * math.log10(0.5):.0f}}}$: "
                f"too small even for a 64-bit float, which rounds it to exactly {0.5 ** 2000:g}. So in practice we add log-probabilities instead of multiplying: here {' + '.join('ln ' + r[4] for r in chain_rows(N)[0])} = {chain_rows(N)[2]:.3f}, "
                f"the same as ln {chain_rows(N)[1]:g}. Chapter 04 meets this sum as cross-entropy, and Chapter 16 uses it to compare candidate translations.",
                "**Writing versus training.** When writing, the steps must run one after another: step 3 needs the token chosen at step 2. When training, the correct German sentence is already known, so the model can compute every factor of the product at once, in parallel, as long as each position is stopped from peeking at the tokens after it. That no-peeking rule is the mask of Chapter 10, and the parallel training it allows is a big part of why the Transformer trained so fast.",
            ),
            p(
                "This is also exactly how your chatbot writes replies: one token at a time, each conditioned on everything so far. Three special tokens show up in practice: `<s>` (start), `<eos>` (end of sentence, “I'm done”), and `<pad>` (filler to make a batch of sentences the same length; you can see `<pad>` in the paper's attention plots in Figures 3 to 5).",
            ),
        ),
        section(
            "menu", "🧭 The bigger menu", "Tokenizers, and ways to generate",
            p("You can change what counts as a piece of text without changing how the translator writes its answer. The first comparison changes the pieces. The second changes whether the writer waits for its previous choice."),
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
