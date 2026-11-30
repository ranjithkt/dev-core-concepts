"""Greedy and beam search over the toy language model (chapter 16)."""

import math

EOS = 0
TOY_VOCAB = ["<eos>", "the", "a", "cat", "dog", "sat"]


def toy_lm(prefix: tuple[int, ...]) -> list[float]:
    table = {
        (): [0.1, 0.5, 0.4, 0.0, 0.0, 0.0],
        (1,): [0.3, 0.0, 0.0, 0.4, 0.3, 0.0],
        (1, 3): [0.6, 0.0, 0.0, 0.0, 0.0, 0.4],
        (2,): [0.0, 0.0, 0.0, 0.9, 0.1, 0.0],
        (2, 3): [0.55, 0.0, 0.0, 0.0, 0.0, 0.45],
    }
    return table.get(tuple(prefix), [1.0, 0.0, 0.0, 0.0, 0.0, 0.0])


# ANCHOR: length_penalty
def length_penalty(length: int, alpha: float) -> float:
    """GNMT: ((5 + |Y|) / 6) ** alpha; score = log P(Y) / length_penalty."""
    return ((5 + length) / 6) ** alpha
# ANCHOR_END: length_penalty


# ANCHOR: beam_search
def beam_search(lm, beam: int, max_len: int, alpha: float):
    live = [((), 0.0)]  # (tokens, log-probability)
    finished = []
    for _ in range(max_len):
        candidates = [
            (tokens + (tok,), lp + math.log(p))
            for tokens, lp in live
            for tok, p in enumerate(lm(tokens))
            if p > 0
        ]
        candidates.sort(key=lambda c: (-c[1], c[0]))  # best first, deterministic ties
        live = []
        for tokens, lp in candidates[:beam]:
            (finished if tokens[-1] == EOS else live).append((tokens, lp))
        if not live:
            break
    return max(finished, key=lambda h: h[1] / length_penalty(len(h[0]), alpha), default=None)
# ANCHOR_END: beam_search


def words(tokens) -> str:
    return " ".join(TOY_VOCAB[t] for t in tokens)
