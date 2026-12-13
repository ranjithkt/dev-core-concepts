"""Chapter 18: attention visualizations (Figures 3-5), interpretability caveats, and spot the bug."""

from lib import course
from lib.core import bullets, callout, figure, menu, p, quiz, quote, section, table
from lib.svg import Svg


FIG3 = "It is in this spirit that a majority of American governments have passed new laws since 2009 making the registration or voting process more difficult . <EOS>".split()
FIG4 = "The Law will never be perfect , but its application should be just - this is what we are missing , in my opinion . <EOS>".split()


def arcs(words, src_idx, targets, title, colors, top_label) -> str:
    """Words in a row; arcs from one source word to target words (one colour per head)."""
    n = len(words)
    w = 1000
    step = (w - 40) / n
    base = 190
    s = Svg(w, 250, title)
    xs = [20 + step * (i + 0.5) for i in range(n)]
    for i, word in enumerate(words):
        hl = i == src_idx or any(i in t for t, _ in targets)
        s.text(xs[i], base + 32, word, 12, "ink" if hl else "muted", weight=800 if hl else 500, rotate=-50)
    for k, ((tgts, strength), col) in enumerate(zip(targets, colors)):
        for t in tgts:
            x1, x2 = xs[src_idx], xs[t]
            hgt = 26 + abs(t - src_idx) * 5 + k * 22
            s.path(f"M{x1:.1f},{base} Q{(x1 + x2) / 2:.1f},{base - 2 * hgt:.1f} {x2:.1f},{base}", col, sw=strength, arrow=True)
        s.line(24, 46 + k * 20, 48, 46 + k * 20, col, 4)
        s.text(56, 46 + k * 20, f"head {chr(65 + k)}", 12, col, anchor="start", weight=800)
    s.circle(xs[src_idx], base + 2, 6, "coral", "white", 1.5)
    s.text(20, 18, top_label, 13, "muted", anchor="start", weight=800)
    return s.render()


def build(N) -> dict:
    mk = FIG3.index("making")
    more, diff = FIG3.index("more"), FIG3.index("difficult")
    its = FIG4.index("its")
    law, app = FIG4.index("Law"), FIG4.index("application")
    # Weight is not influence: one query's output is the weighted sum of the values (Chapter 07).
    weights, values = (0.9, 0.1), ((0.01, 0.0), (5.0, 5.0))
    contrib = [tuple(w * v for v in val) for w, val in zip(weights, values)]
    vec = lambda t: "(" + ", ".join(f"{x + 0.0:.4g}" for x in t) + ")"
    sections = [
        section(
            "fig3", "🔬 Figure 3: a long-distance dependency", "Encoder self-attention, layer 5 of 6",
            p("A translation score tells us how well the finished system performed. It can't tell us whether a word actually used a clue from the far end of a sentence. Chapter 07 gave us a grid of weights. Let's pick one row from a trained model and look for a strong connection that skips several words."),
            p("At the very end of the paper, after the references, the authors added three figures that show what some attention heads ended up doing once training was over. Each one draws the attention weights of Chapter 07 for one English sentence, taken from the fifth of the encoder's six layers. Nobody told the heads to do any of this, which is exactly why the pictures are fun. 🔬 First, Figure 3:"),
            p("These plots use the word **weight** in a different sense from the numbers you load with a model. A projection weight says how one input feature helps form an output feature. A line here connects a question position to a candidate position. Its thickness comes from the share computed for this sentence, in this head, in this layer. The authors could draw different lines for another sentence using exactly the same learned matrices."),
            figure(arcs(FIG3, mk, [([more, diff], 3.2), ([diff], 2.2), ([more, diff], 1.6), ([mk + 1, diff], 1.2)],
                        "Several heads attend from 'making' to the distant 'more difficult'",
                        ["#b83d50", "#006f69", "#6340a7", "#a34f12"], "From “making”: one colour per head (schematic redraw of the paper's Figure 3)"),
                   "Schematic redraw of Figure 3: many heads, from the word “making”, attend to “more … difficult” several words away, completing the phrase “making … more difficult”. Arc thickness is illustrative, not the paper's exact weights."),
            quote("Figure 3 caption", "An example of the attention mechanism following long-distance dependencies in the encoder self-attention in layer 5 of 6. Many of the attention heads attend to a distant dependency of the verb ‘making’, completing the phrase ‘making...more difficult’."),
            p(f"This is Table 1's “maximum path length O(1)” in action: “making” and “difficult” are {diff - mk} tokens apart, and one attention hop connects them. An RNN would have needed {diff - mk} hand-offs."),
            p("**Reading the paper's own plots.** The appendix draws the sentence twice, one copy above the other. Each line runs from a word in the top copy (the query, the word doing the looking) to a word in the bottom copy (the key it looks at); each head has its own colour, and a stronger line means a bigger attention weight. Our redraws keep only the lines from one word, as arcs over a single copy, so they stay readable."),
            p("Cover the thickness of the lines and look only at the endpoints. A long connection tells you which positions can exchange information directly. Uncover the thickness and you learn how strongly this head weighted that route for this sentence. Neither observation tells you what the final translation would have been without it."),
        ),
        section(
            "fig4", "🎯 Figure 4: who is “its”?", "Which noun does the pronoun point back to?",
            p("Back to our tired cat. You knew what “it” referred to even with another noun in the way. In the authors' example, try the same exercise with “its application”. **Whose application?** Predict the word you'd look back at before following the lines. Working out what a pronoun refers to is called **anaphora resolution**."),
            p("Figure 4 zooms in on two heads of the same layer, and on a single word of a new sentence, the pronoun “its”:"),
            p("**How much of the grid are we looking at?** Pick the row whose query comes from “its”. Every column is a possible word for it to draw information from. Repeat for another head and you get another row with the same column labels. That is why the two pictures can disagree even though the sentence never changed."),
            figure(arcs(FIG4, its, [([law], 4.5), ([law, app], 2.4)], "From 'its', one head attends sharply to 'Law'; another splits between 'Law' and 'application'",
                        ["#b83d50", "#006f69"], "From “its”: heads 5 and 6 of layer 5 (schematic)"),
                   "“its application” refers to the Law's application. In the paper's plot, head 5's attention from “its” lands almost entirely on “Law”, and head 6 splits between “Law” and “application”. Very sharp, concentrated attention."),
            quote("Figure 4 caption", "Two attention heads, also in layer 5 of 6, apparently involved in anaphora resolution. Top: Full attentions for head 5. Bottom: Isolated attentions from just the word ‘its’ for attention heads 5 and 6. Note that the attentions are very sharp for this word."),
            table(
                ["English", "What “its” refers to", "German", "Why it matters"],
                [
                    ["the Law … its application", "das Gesetz (neuter)", "seine Anwendung", "neuter possessor → “sein-”"],
                    ["the rule … its application", "die Regel (feminine)", "ihre Anwendung", "feminine possessor → “ihr-”"],
                    ["the treaty … its application", "der Vertrag (masculine)", "seine Anwendung", "masculine possessor → “sein-”"],
                ],
                note="How to read it: the English word “its” is identical in every row, but the German word depends on what “its” points back to. A translator that does not resolve the pronoun has to guess. (The ending “-e” in both comes from Anwendung, which is feminine.)",
            ),
            p("The training examples supplied translations without marking those pronoun links. A plausible reason it emerged: resolving “its” helps the translation (in German the possessive's stem follows the possessor, “sein-” for das Gesetz, while its ending follows the noun it modifies). The figure shows the pattern, though, not proof of why it was learned or whether the model needs it. Remember Chapter 08: the √d_k scaling makes attention start soft, but training can still make it this sharp. 🎯"),
        ),
        section(
            "fig5", "🌳 Figure 5: heads with different jobs", "Structure without supervision",
            p("One head seemed to pick out a pronoun's partner. Does every head in that layer do the same thing? Hold the sentence and layer fixed, change just the head and compare which groups of words get linked."),
            p("Figure 5 shows two more heads from that layer, side by side on the same sentence, attending in clearly different patterns. The authors' caption says it best:"),
            quote("Figure 5 caption", "Many of the attention heads exhibit behaviour that seems related to the structure of the sentence. We give two such examples above, from two different heads from the encoder self-attention at layer 5 of 6. The heads clearly learned to perform different tasks."),
            table(
                ["Kind of head", "Where it puts its weight", "Example"],
                [
                    ["Positional", "the previous or the next token", "each word looks one step left"],
                    ["Syntactic", "a grammatical partner", "a verb looks at its direct object; a noun at its determiner"],
                    ["Coreference", "an earlier mention of the same thing", "“its” looks at “Law” (Figure 4)"],
                    ["Broad", "spread thinly over the whole sentence", "a kind of sentence-wide average"],
                    ["Delimiter", "punctuation or `<EOS>`", "often a “nothing useful here” resting place"],
                ],
                note="Kinds of heads that follow-up studies reported in trained Transformers (Clark et al. 2019 on BERT, among others). How to read it: these are descriptions of observed weight patterns, not jobs anyone assigned.",
            ),
            p("This is the payoff of Chapter 09: eight heads per layer, each free to specialise. Follow-up studies (for example Clark et al. 2019 on BERT) found heads that track direct objects, determiners of nouns, the next or previous token, and so on. The `<pad>` tokens visible at the end of the paper's plots are the padding of Chapter 10."),
        ),
        section(
            "caveats", "⚠️ How much to trust attention pictures", "Pretty is not the same as explained",
            p("If we erased the strongest line in a plot, would the translation change? A thick line tells us how much weight a head assigned. To infer its effect, we'd also need to know what travelled down that line and what the rest of the network did with it."),
            bullets(
                "Attention weights show where one head, in one layer, pulled information from. The residual stream (Chapter 11) and the FFNs also move and transform information, so a single heat map is only part of the story.",
                "Later research argued both ways: Jain and Wallace (2019), “Attention is not Explanation”; Wiegreffe and Pinter (2019), “Attention is not not Explanation”. Best summary: attention maps are evidence about a mechanism, not a full explanation of a prediction.",
                "Modern **mechanistic interpretability** (circuits, induction heads, sparse features) traces information through whole networks rather than reading single heat maps. Your favourite LLM labs publish a lot of it.",
                "The paper is careful too: “apparently involved”, “seems related”. Good scientific hedging. 🎩",
            ),
            p(f"**A big weight is not the same as a big influence.** A query's output is the weighted sum of the values (Chapter 07). Suppose it gives weight {weights[0]} to a key whose value is {vec(values[0])} and {weights[1]} to one whose value is {vec(values[1])}. The contributions are {vec(contrib[0])} and {vec(contrib[1])}: the key with the small weight dominates the output, because its value is large. A heat map of the weights alone would point at the wrong word. (Illustrative numbers.)"),
            p("**Two different experiments.** Set a value vector to zero while holding its weight fixed. You remove its contribution from this head's sum. Mask the same key before softmax instead and the other keys also receive larger shares. If the outputs differ, check which experiment you actually ran. To test a claim about a translated word, carry the change through the remaining layers and compare that word's predicted probability."),
            quote("§4", "Not only do individual attention heads clearly learn to perform different tasks, many appear to exhibit behavior related to the syntactic and semantic structure of the sentences."),
        ),
        section(
            "bugs", "🐞 Spot the bug", "Three slips (and one puzzle) found by reading the paper closely",
            p("We just checked what the pictures can support. Let's apply the same standard to the prose. When a sentence says a model beat the competition, find its row in the results table and check every score above it. The authors left us a surprisingly good code-review exercise. 🐞"),
            p("Here are the passages to compare in version 7 of the paper (August 2023)."),
            table(
                ["Where", "What it says", "What is off"],
                [
                    ["§6.1 vs abstract and Table 2", "§6.1: “our big model achieves a BLEU score of 41.0”", "The abstract and Table 2 both say 41.8 for English-French."],
                    ["§5.1 Training Data", "“Sentences were encoded using byte-pair encoding [3]”", "Reference [3] is Britz et al. (architecture exploration). Byte-pair encoding is reference [31], Sennrich et al."],
                    ["§6.3 vs Table 4", "“better results than all previously reported models with the exception of the Recurrent Neural Network Grammar”", "Table 4 also lists Luong et al.'s multi-task parser at 93.0, above the Transformer's 92.7 (a different training setup, which the text does not mention)."],
                    ["🧩 Puzzle: §5.4 Regularization", "“We employ three types of regularization during training:”", "Two headings follow (Residual Dropout, Label Smoothing). The dropout heading covers two placements (sub-layer outputs, embedding sums), and §6.3 also mentions attention dropout, so the intended count of three is ambiguous rather than clearly wrong."],
                ],
                note="The main conclusions survive all of them. One ranking does depend on the 41.0 vs 41.8 slip: with 41.8 the big model also beats the earlier English-French ensembles, with 41.0 it would not. Reading carefully means checking claims against tables, and citations against the bibliography.",
            ),
            callout("😂 Bonus trivia from the first page", "The footnote says the eight authors are listed in random order and describes everyone's contribution: Jakob proposed replacing RNNs with self-attention, Noam proposed scaled dot-product attention, multi-head attention and the parameter-free position representation, and so on. A refreshingly honest credits section. 🎬"),
        ),
        section(
            "menu", "🧭 The bigger menu", "Ways to look inside a Transformer",
            p("Choose the question before choosing a tool. Drawing the weights can tell you where a head looked. If you want to know whether that head mattered to a prediction, look for a method that changes something and runs the model again."),
            menu([
                ("Attention visualisation", "Plot one head's weights as arcs or a heat map.", "This paper's appendix; BertViz.", True),
                ("Probing classifiers", "Train a small model to read a property (say, part of speech) from hidden vectors.", "Adi et al. 2016; applied to Transformers in “BERTology” from 2019.", False),
                ("Attribution methods", "Gradient-based scores of input importance.", "Saliency maps; integrated gradients (March 2017); applied to Transformers later.", False),
                ("Ablation", "Remove a head or layer and measure the damage.", "Michel et al. 2019 (“Are sixteen heads really better than one?”).", "Table 3 does it for design choices"),
                ("Mechanistic interpretability", "Reverse-engineer circuits and features.", "Induction heads, sparse autoencoders.", "came later"),
            ]),
        ),
        section(
            "quiz", "❓ Quick check", "Heads and bugs",
            quiz(
                ("If two inputs produced the same attention weights in one head, must its outputs match?", "Only if the weighted sums of the values match as well. In Chapter 07 swapping two values under fixed keys left the weights untouched and changed the output."),
                ("Why does Figure 3 illustrate Table 1's path-length column?", "“making” and “difficult” are several tokens apart, yet one attention hop connects them directly: path length O(1)."),
                ("What is anaphora resolution?", "Working out what a pronoun or similar expression refers to, such as “its” → “the Law”."),
                ("Name one reason a single attention map does not fully explain a prediction.", "Information also flows through the residual stream and feed-forward layers, and through other heads and layers; one map shows one head's mixing in one layer."),
                ("Which of the paper's reported numbers disagrees with itself?", "English-French BLEU of the big model: 41.8 in the abstract and Table 2, 41.0 in the text of §6.1."),
            ),
        ),
    ]
    return course.chapter_page(
        "18-what-heads-learned",
        paint="and spot the bug",
        lede="The appendix of the paper shows attention heads doing things nobody programmed: linking a verb to words seven tokens away, apparently resolving pronouns, tracking sentence structure. Then we put on our code-reviewer hats and find three slips (and one puzzle) in the paper itself. 🔬🐞",
        learn=[
            "explain what Figures 3, 4 and 5 show and which chapter predicts each",
            "state the limits of reading attention maps",
            "name the three slips (and the puzzle) in the paper",
        ],
        sections=sections,
        joke="We found three bugs in one of the most cited papers in computer science. Our code-review rates are very reasonable. 🐞",
    )
