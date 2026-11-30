"""BLEU from scratch (chapter 17). In practice use `sacrebleu`, which also fixes the
tokenization so that scores from different papers are comparable."""

import math
from collections import Counter


def _ngrams(tokens, n):
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def clipped_counts(candidate, reference, n):
    cand, ref = _ngrams(candidate, n), _ngrams(reference, n)
    return sum(min(c, ref[g]) for g, c in cand.items()), sum(cand.values())


# ANCHOR: corpus_bleu
def corpus_bleu(pairs):
    """pairs: [(candidate_tokens, reference_tokens), ...] -> (score, precisions, bp)."""
    precisions = []
    for n in range(1, 5):
        matched = total = 0
        for cand, ref in pairs:
            m, t = clipped_counts(cand, ref, n)
            matched, total = matched + m, total + t
        precisions.append(matched / total if total else 0.0)
    c = sum(len(cand) for cand, _ in pairs)
    r = sum(len(ref) for _, ref in pairs)
    bp = 1.0 if c > r else (math.exp(1 - r / c) if c else 0.0)
    if min(precisions) == 0:
        return 0.0, precisions, bp
    return bp * math.exp(sum(math.log(p) for p in precisions) / 4), precisions, bp
# ANCHOR_END: corpus_bleu
