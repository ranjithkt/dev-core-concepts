"""Chapter 17: BLEU, training cost, Tables 2, 3 and 4."""

import math

from lib import course, paper
from lib.core import bullets, callout, code_pair, eq, figure, menu, p, quiz, quote, section, table
from lib.svg import line_chart


def fmt_cost(v):
    if v is None:
        return "–"
    e = int(math.floor(math.log10(v)))
    return f"{v / 10 ** e:.1f} · 10^{e}"


PAIRS = [("the cat sat on the mat", "the cat is on the mat"), ("a dog is in the garden", "a dog is in the garden")]


def ngrams(words, n):
    return [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]


def clipped(cand, ref, n):
    """Matched (clipped) and total n-gram counts of one candidate against one reference."""
    c, r = ngrams(cand.split(), n), ngrams(ref.split(), n)
    matched = sum(min(c.count(g), r.count(g)) for g in set(c))
    return matched, len(c)


def bleu_rows(c):
    """Modified precisions for sentence 1 and for the corpus, n = 1..4, checked against the crate."""
    rows = []
    for n in range(1, 5):
        per = [clipped(cand, ref, n) for cand, ref in PAIRS]
        m1, t1 = per[0]
        mc, tc = sum(m for m, _ in per), sum(t for _, t in per)
        assert abs(m1 / t1 - c["first_sentence_alone"]["precisions"][n - 1]) < 1e-12
        assert abs(mc / tc - c["corpus"]["precisions"][n - 1]) < 1e-12
        unmatched = [" ".join(g) for g in ngrams(PAIRS[0][0].split(), n) if g not in ngrams(PAIRS[0][1].split(), n)]
        rows.append([str(n), f"{m1} / {t1} = {m1 / t1:.3f}", ", ".join(f"“{u}”" for u in unmatched) or "(none)", f"{mc} / {tc} = **{mc / tc:.3f}**"])
    return rows


def f1_example():
    """Labelled spans (label, start, end) of a gold and a predicted parse of a 4-word sentence: an illustration."""
    gold = {("S", 0, 4), ("NP", 0, 2), ("VP", 2, 4), ("PP", 3, 4)}
    pred = {("S", 0, 4), ("NP", 0, 2), ("VP", 2, 4), ("NP", 3, 4)}
    hit = len(gold & pred)
    prec, rec = hit / len(pred), hit / len(gold)
    return gold, pred, hit, prec, rec, 2 * prec * rec / (prec + rec)


def build(N) -> dict:
    c = N["ch17"]
    corpus = c["corpus"]
    alone = c["first_sentence_alone"]
    t2 = paper.TABLE2
    pts = [(r[3], r[1], r[0]) for r in t2 if r[1] is not None and r[3] is not None]
    t3 = paper.TABLE3
    b_rows = bleu_rows(c)
    logs = [math.log(v) for v in c["corpus"]["precisions"]]
    assert abs(c["corpus"]["brevity_penalty"] * math.exp(sum(logs) / 4) - c["corpus"]["score"]) < 1e-12
    hours_base, hours_big, gpus, tflops = 12, 3.5 * 24, 8, 9.5e12
    assert abs(hours_base * 3600 * gpus * tflops - c["flops_base"]) < 1e6 and abs(hours_big * 3600 * gpus * tflops - c["flops_big"]) < 1e6
    tok_base, tok_big = 2 * 2.5e9, 2 * 7.5e9  # source + target tokens seen
    assert abs(6 * 65e6 * tok_base - c["six_nd_base"]) < 1e6 and abs(6 * 213e6 * tok_big - c["six_nd_big"]) < 1e6
    f_gold, f_pred, f_hit, f_p, f_r, f_f1 = f1_example()
    wide = next(r for r in t3 if r[0] == "(C)" and r[1].get("d_model") == 1024)
    lessons = {
        "(A)": "heads (h changes together with d_k and d_v): 1 is clearly worse, too many also hurts (Ch 09)",
        "(B)": "smaller d_k hurts, at fewer parameters (Ch 08)",
        "(C)": "bigger mostly helps: wider d_model and d_ff improve both metrics; N = 8 improves perplexity but not BLEU (Ch 13, 20)",
        "(D)": "dropout matters; label smoothing trades perplexity for BLEU (Ch 11, 15)",
        "(E)": "learned positions tie with sinusoids (Ch 12)",
        "big": "best on both metrics, but it is bigger, uses more dropout and trains 3× longer (Ch 13)",
        "base": "the reference point",
    }

    def params(group, prm):
        if prm:
            return f"{prm}"
        if group in ("(A)", "(D)"):
            return "blank (= base, 65)"
        return "blank (≈ base + a position table)" if group == "(E)" else "blank"

    def change(d):
        return ", ".join(f"{k} = {v}" for k, v in d.items()) or "(base settings)"

    settings = paper.TABLE3_BASE
    short_key = min(r[1]["d_k"] for r in t3 if r[0] == "(B)")
    key_columns = settings["h"] * short_key
    saved_per_block = 2 * settings["d_model"] * (settings["h"] * settings["d_k"] - key_columns)
    block_count = 3 * settings["N"]
    smaller = next(r for r in N["ch13"]["table3"] if r["row"] == f"(B) d_k = {short_key}")
    assert math.isclose((N["ch13"]["base"]["total"] - block_count * saved_per_block)/1e6, smaller["ours_millions"])
    sections = [
        section(
            "bleu", "🏆 BLEU", "The score in Tables 2 and 3, explained",
            p("Beam search picked the sentence our model preferred. **Would a human translator agree?** To compare systems on thousands of sentences we need a repeatable test. Start by looking for words and short phrases they share with a human translation. A machine that just repeats “the” should get caught, too. 🕵️"),
            p("**BLEU** (Papineni et al. 2002) compares a machine translation with a human reference by counting shared word sequences (n-grams). It is crude, fast and reproducible, which is why every translation paper of the era reports it. Four ingredients:"),
            bullets(
                "**Modified n-gram precision** $p_n$ for $n = 1..4$: the fraction of the candidate's n-grams that also appear in the reference.",
                "**Clipping**: each candidate n-gram is credited at most as many times as it occurs in the reference, so “the the the the” cannot farm points.",
                "**Geometric mean** of $p_1..p_4$: all four must be decent; one zero kills the score.",
                "**Brevity penalty**: precision alone would reward very short outputs, so outputs shorter than the reference are penalised.",
            ),
            eq(r"\text{BLEU} = \text{BP} \cdot \exp\!\Big(\tfrac{1}{4}\sum_{n=1}^{4} \log p_n\Big), \qquad \text{BP} = \begin{cases} 1 & c > r \\ e^{\,1 - r/c} & c \le r \end{cases}", None,
               r"$c$ = total candidate length, $r$ = total reference length. Papers report BLEU × 100."),
            p("**A quick way to catch a bad metric.** Compare “dog bites man” with “man bites dog”. Every individual word is present and both lengths agree. Write down the neighbouring pairs. Neither “man bites” nor “bites dog” occurs in the reference “dog bites man”. This is why the score checks longer runs of words too. A fluent paraphrase can also lose phrase matches, so overlap has limits."),
            p(f"Clipping in action: the candidate “the the the the the the the” against the reference “the cat is on the mat” has 7 unigrams, all “the”, but only {c['clip_matched']} are credited (the reference has two “the”s): $p_1 = {c['clip_matched']}/{c['clip_total']}$."),
            p("**Counting, step by step.** For each n, list the candidate's n-grams and credit each one only as often as it appears in the reference. Sentence 1 has 6 words, so 6 unigrams, 5 bigrams, 4 trigrams and 3 four-grams:"),
            table(
                ["n", "Sentence 1: matched / total", "Sentence 1's n-grams with no match", "Both sentences together"],
                b_rows,
                note="How to read it: every unmatched n-gram contains “sat”, the one wrong word, so the damage grows with n: one wrong word spoils 1 of 6 unigrams but all 3 four-grams. For the corpus, matched and total counts are added across sentences first, then divided. Re-derived here and checked against the crate.",
            ),
            p(f"**Finishing the corpus score.** Candidate and reference both have {c['corpus']['candidate_len']} words, so BP = 1. The geometric mean of the four precisions is exp(¼ · ({' + '.join(f'ln {v:.3f}' for v in c['corpus']['precisions'])})) = exp(¼ · {sum(logs):.3f}) = {math.exp(sum(logs) / 4):.3f}, so BLEU = {c['corpus']['score'] * 100:.1f}. The brevity penalty matters for short outputs: “the cat” against the 6-word reference gets BP = e^(1 − 6/2) = {c['short_output']['brevity_penalty']:.3f}."),
            table(
                ["", "Candidate", "Reference"],
                [["sentence 1", "the cat sat on the mat", "the cat is on the mat"], ["sentence 2", "a dog is in the garden", "a dog is in the garden"]],
            ),
            table(
                ["", "p₁", "p₂", "p₃", "p₄", "BP", "BLEU"],
                [
                    ["sentence 1 alone"] + [f"{v:.3f}" for v in alone["precisions"]] + [f"{alone['brevity_penalty']:.3f}", f"{alone['score'] * 100:.1f}"],
                    ["both sentences (corpus)"] + [f"{v:.3f}" for v in corpus["precisions"]] + [f"{corpus['brevity_penalty']:.3f}", f"{corpus['score'] * 100:.1f}"],
                ],
                note="Sentence 1 alone scores 0: it has no 4-gram in common with its reference. That is why BLEU is computed over a whole test corpus (newstest2014 has about 3,000 sentences), never averaged per sentence.",
            ),
            code_pair("bleu.rs", "corpus_bleu", "bleu.py", "corpus_bleu",
                      note="Real evaluations use the `sacrebleu` package, which also standardises tokenization: BLEU numbers computed with different tokenizers are not comparable, a well-known headache of this era."),
        ),
        section(
            "table2", "🥇 Table 2: the headline", "Better translations at a fraction of the cost",
            p("Now we can ask whether the new architecture was worth training. Imagine choosing between two translators. One produces better text but costs far more to train. The interesting result would be a system that improves both numbers. Follow the English-German score and the training cost together."),
            p("Table 2 is the paper's headline result, the one that made people sit up. It puts the authors' two models (base and big) next to the best translation systems published before them, on the WMT 2014 test sentences for English-German and English-French, with two numbers each: quality (BLEU, the score just explained, higher is better) and how much computation the training took (FLOPs, lower is cheaper):"),
            table(
                ["Model", "BLEU EN-DE", "BLEU EN-FR", "Training cost EN-DE (FLOPs)", "Training cost EN-FR (FLOPs)"],
                [[f"**{m}**" if m.startswith("Transformer") else m, f"{de:g}" if de else "–", f"{fr:g}" if fr else "–", fmt_cost(cde), fmt_cost(cfr)] for m, de, fr, cde, cfr in t2],
                note="newstest2014. For the Transformer rows the paper prints one cost for both language pairs. Ensembles combine several models, which costs more to train and to run.",
            ),
            figure(line_chart(
                [{"label": "", "points": [(x, y)], "color": "#006f69" if name.startswith("Transformer") else "#b83d50", "markers": True} for x, y, name in pts],
                "English-German BLEU versus training cost", x_label="training FLOPs (log scale)", y_label="BLEU", x_log=True, legend=None,
                x_range=(1.5e18, 5e20), y_range=(24, 29),
                annotations=[(x, y, name.replace(" [", " [").split(" [")[0], "#006f69" if name.startswith("Transformer") else "#b83d50") for x, y, name in pts], h=380),
                "Higher and further left is better. Both Transformers score above every earlier model, ensembles included. The base model cost less to train than every earlier model with a reported cost; the big model cost less than the two ensembles, the same as GNMT + RL, and more than ConvS2S and MoE."),
            quote("§6.1", "On the WMT 2014 English-to-German translation task, the big transformer model (Transformer (big) in Table 2) outperforms the best previously reported models (including ensembles) by more than 2.0 BLEU, establishing a new state-of-the-art BLEU score of 28.4."),
            p(f"**Where the FLOP numbers come from.** Footnote 5: training time × number of GPUs × an assumed sustained 9.5 TFLOPS per P100. Reproduced by the crate: base 12 h × 3,600 s × 8 GPUs × 9.5 × 10¹² = {c['flops_base']:.2e} (Table 2: 3.3 · 10¹⁸); big 84 h × 3,600 × 8 × 9.5 × 10¹² = {c['flops_big']:.2e} (2.3 · 10¹⁹). The modern “6 × parameters × tokens” estimate (Chapter 20), counting source and target tokens, gives 6 × 65M × {tok_base:.1e} = {c['six_nd_base']:.2e} and 6 × 213M × {tok_big:.1e} = {c['six_nd_big']:.2e}: the same order of magnitude. Neither is a measurement: the paper multiplies hours by an assumed throughput, and 6ND is a decoder-only rule that here treats every parameter as active for every source and target token, which overcounts an encoder-decoder."),
            p("If you're choosing a model for a translation service, can you read the cheaper training entry as a promise of a faster reply? No. Those FLOPs cover training. Response time also depends on the model you serve, the length of the answer and the search from Chapter 16. The paper's cost column answers a training-budget question."),
            code_pair("scaling.rs", "paper_flops", "scaling.py", "flops"),
            callout("🐞 41.0 or 41.8?", "The abstract and Table 2 give the big model 41.8 BLEU on English-French. The text of §6.1 says “our big model achieves a BLEU score of 41.0”. One of them is a typo that survived to version 7 of the paper. It matters for one comparison: 41.8 beats the earlier English-French ensembles (41.16 and 41.29) while 41.0 would not; either value beats every earlier single model (best: 40.56). Chapter 18 lists it with two other slips."),
        ),
        section(
            "table3", "🧪 Table 3: the ablations", "What each design choice is worth",
            p("Table 2 compared entire systems. That can't tell us whether using several heads actually helped. **What if we kept the same training setup and changed just the number of heads?** An experiment that removes or changes part of a system to measure its effect is called an **ablation**. Check which other settings have to change with it before you credit a single knob."),
            p(f"**An experiment where the matrix stops being square.** Look at the narrower of the two trials in group (B). Keep the number of heads $h$ at {settings['h']} and the model width at {settings['d_model']}, but give each query and key only {short_key} coordinates. Together the heads need {settings['h']} × {short_key} = {key_columns} output columns per role. The packed query and key matrices are each {settings['d_model']} × {key_columns}. The value width hasn't changed, so the output mixer stays square. Chapter 02's two dimensions really can move independently."),
            p(f"**Try one row.** Row (C) with $d_{{\\text{{model}}}} = 1024$ widens the model. In that experiment the authors divide the new width evenly among the same eight heads, so they also set $d_k = d_v = {wide[1]['d_k']}$. Everything else is the base model. Its perplexity falls from {t3[0][2]} to {wide[2]} and its BLEU rises from {t3[0][3]} to {wide[3]}, at {wide[4]} million parameters instead of {t3[0][4]}: wider helps, at a price. Every row below reads the same way, against the base row."),
            p("Table 3 changes one setting, or one coupled group of settings, at a time and measures English-German quality on the development set (newstest2013), without checkpoint averaging. It is the paper's evidence for each choice you have learned:"),
            table(
                ["Group", "Change from base", "PPL (dev)", "BLEU (dev)", "Params (M)", "Lesson"],
                [[g, change(d), f"{ppl:.2f}", f"{bleu:.1f}", params(g, prm), lessons.get(g, "")] for g, d, ppl, bleu, prm in t3],
                note="Lower perplexity is better, higher BLEU is better. Base: N = 6, d_model = 512, d_ff = 2048, h = 8, d_k = d_v = 64, P_drop = 0.1, ε_ls = 0.1, 100K steps. “Blank” means the paper leaves the parameter cell empty; its caption says unlisted values equal the base model's, which is exact for rows (A) and (D), while learned positions (E) add a small position table the paper does not count separately.",
            ),
            figure(line_chart(
                [{"label": "", "points": [(ppl, bleu)], "color": "#6340a7", "markers": True} for _, _, ppl, bleu, _ in t3],
                "Every Table 3 row: perplexity versus BLEU", x_label="perplexity (dev, lower is better)", y_label="BLEU (dev)", legend=None, h=340,
                annotations=[(4.33, 26.4, "big", "#006f69"), (6.11, 23.7, "N = 2", "#b83d50"), (4.67, 25.3, "ε_ls = 0", "#a34f12"), (4.92, 25.8, "base", "#6340a7")]),
                "Mostly, lower perplexity goes with higher BLEU. The outlier is ε_ls = 0: better perplexity, worse BLEU, the label-smoothing story of Chapter 15."),
            p(f"**Check the count for the narrow key in (B).** The query and key maps each lose {settings['d_model']-key_columns} columns of {settings['d_model']} weights. Together they save {saved_per_block:,} weights per block. One block per encoder layer and two per decoder layer give {settings['N']} + 2 × {settings['N']} = {block_count} blocks. That's {saved_per_block*block_count:,} fewer weights by [our counting convention](13-full-architecture.html#params). The paper rounds its counts to millions."),
            quote("§6.2 Model Variations", "In Table 3 rows (B), we observe that reducing the attention key size dk hurts model quality. This suggests that determining compatibility is not easy and that a more sophisticated compatibility function than dot product may be beneficial. We further observe in rows (C) and (D) that, as expected, bigger models are better, and dropout is very helpful in avoiding over-fitting."),
            p("**Don't crown a winner across tables.** Table 3 asks which variant to pursue, using development sentences. Table 2 asks how the selected systems did on test sentences. Even a familiar-looking BLEU column can refer to different sentences and a different checkpoint recipe. Compare alternatives inside the same experiment."),
        ),
        section(
            "table4", "🌳 Table 4: parsing", "Does it work beyond translation?",
            p("Could the Transformer only translate? To check, the authors tried a quite different task in section 6.3, with almost no changes to the model. **Constituency parsing** turns a sentence into a tree of phrases, written as a bracketed sequence like `(S (NP The cat) (VP sat))`. The output is longer than the input and tightly structured, a different kind of challenge. The metric is **F1**: the harmonic mean of precision (how many predicted phrases are right) and recall (how many true phrases were found)."),
            p("Why switch metrics? A parser can copy every word perfectly and still attach a phrase to the wrong verb. The output we care about is **which span of words belongs together and what label it has**. Precision asks how many proposed spans were right. Recall asks how many required spans it found. F1 combines the two so that proposing only the easy spans doesn't earn a perfect score."),
            p("**F1 in miniature.** A parse is scored as a set of labelled spans: (phrase label, first word, last word). Suppose a 4-word sentence has the true spans below, and the parser gets one label wrong:"),
            table(
                ["", "Labelled spans (label, start, end)"],
                [["Gold tree", ", ".join(f"{l} {a}-{b}" for l, a, b in sorted(f_gold))], ["Predicted tree", ", ".join(f"{l} {a}-{b}" for l, a, b in sorted(f_pred))]],
                note=f"How to read it: {f_hit} of the {len(f_pred)} predicted spans are in the gold tree, so precision = {f_hit}/{len(f_pred)} = {f_p:.2f}; {f_hit} of the {len(f_gold)} gold spans were found, so recall = {f_r:.2f}. F1 = 2 × precision × recall ÷ (precision + recall) = {f_f1:.2f}, or {f_f1 * 100:.0f} in Table 4's units. (An illustration, not from the paper.)",
            ),
            table(
                ["Parser", "Training", "WSJ 23 F1"],
                [[f"**{m}**" if m.startswith("Transformer") else m, t_, f"{f1:g}"] for m, t_, f1 in paper.TABLE4],
            ),
            p("The authors used a 4-layer Transformer (instead of 6) with $d_{\\text{model}} = 1024$ and almost no task-specific tuning does very well. Trained on the WSJ alone (40K sentences) it reaches 91.3, behind only Dyer et al.'s discriminative Recurrent Neural Network Grammar (91.7), and ahead of the BerkeleyParser, in a small-data setting where RNN seq2seq models had failed. With semi-supervised data it reaches 92.7, the best semi-supervised entry. Two entries trained differently score higher: Luong et al.'s multi-task model (93.0) and Dyer et al.'s generative RNNG (93.3)."),
            quote("§6.3 English Constituency Parsing", "Our results in Table 4 show that despite the lack of task-specific tuning our model performs surprisingly well, yielding better results than all previously reported models with the exception of the Recurrent Neural Network Grammar [8]."),
            callout("🐞 The sentence and the table disagree", "The sentence says only the RNNG did better, but the paper's own Table 4 also lists Luong et al.'s multi-task parser at 93.0, above the Transformer's 92.7. A different training setup (multi-task) may be why the authors set it aside, but the paper does not say so. Chapter 18 counts this among the slips."),
        ),
        section(
            "menu", "🧭 The bigger menu", "How translation quality is measured",
            p("Suppose two translations use different words and both express the right idea. How much credit should the second one get? Look at what each metric actually compares. Some count shared pieces of text, some try to capture meaning, and the parsing experiment has a different target altogether."),
            menu([
                ("BLEU", "n-gram precision with clipping and a brevity penalty.", "This paper; most MT papers until about 2020.", True),
                ("chrF", "Character n-gram F-score; kinder to rich morphology.", "WMT shared tasks.", False),
                ("METEOR", "Matches stems and synonyms, weights recall.", "Older MT and captioning work.", False),
                ("TER", "Edits needed to turn the output into the reference.", "Post-editing studies.", False),
                ("COMET / BLEURT", "A neural model trained to predict human judgements.", "Today's WMT evaluations.", "came later"),
                ("Human evaluation", "People rate adequacy and fluency.", "The gold standard, slow and costly.", False),
            ], note="Six yardsticks; the paper uses BLEU for translation and F1 for parsing, plus perplexity during development."),
        ),
        section(
            "quiz", "❓ Quick check", "Results",
            quiz(
                ("Why does BLEU clip n-gram counts?", "So a candidate cannot score by repeating a word that appears once in the reference: each n-gram is credited at most as often as the reference contains it."),
                ("A model scores BLEU 0 on one sentence. Is it a terrible model?", "Not necessarily: a single missing 4-gram level zeroes a sentence's geometric mean. BLEU is meant for whole test sets."),
                ("How did the paper estimate training FLOPs?", "Training time × number of GPUs × an assumed sustained single-precision throughput per GPU (9.5 TFLOPS for a P100, footnote 5)."),
                ("Which Table 3 rows show that bigger models are better?", "Rows (C): more layers (N = 8), wider d_model (1024) and wider d_ff (4096) all improve perplexity, and the two wider settings also improve BLEU (N = 8 does not). The big model is best on both metrics, though it also differs in dropout and training length."),
            ),
        ),
    ]
    return course.chapter_page(
        "17-results",
        paint="BLEU, FLOPs and Tables 2 to 4",
        lede="What “28.4 BLEU” means, how the paper priced its training in FLOPs (and how to reproduce that number), what every row of the ablation table teaches, and whether the Transformer works beyond translation. Spoiler: yes. 🏆",
        learn=[
            "compute BLEU by hand and explain clipping and the brevity penalty",
            "read Table 2 and reproduce its training-cost numbers",
            "read every row of Table 3 and Table 4",
        ],
        sections=sections,
        joke="BLEU: the only score where 28.4 out of 100 gets you a standing ovation. 👏",
    )
