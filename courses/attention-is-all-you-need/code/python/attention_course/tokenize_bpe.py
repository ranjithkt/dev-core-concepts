"""Byte-pair encoding (chapter 01), plain Python: no tensors needed for tokenizing.

Real projects use a library: Hugging Face `tokenizers`, `sentencepiece` or `tiktoken`.
"""

from collections import Counter

END_OF_WORD = "</w>"
TOY_CORPUS = [("low", 5), ("lower", 2), ("newest", 6), ("widest", 3)]


def split_word(word: str) -> list[str]:
    return list(word) + [END_OF_WORD]


def _merge_pair(symbols: list[str], pair: tuple[str, str]) -> list[str]:
    out, i = [], 0
    while i < len(symbols):
        if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == pair:
            out.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return out


# ANCHOR: learn_merges
def learn_merges(corpus: list[tuple[str, int]], num_merges: int) -> list[tuple[str, str]]:
    """Repeatedly merge the most frequent adjacent pair (ties: alphabetically smallest)."""
    words = [(split_word(w), f) for w, f in corpus]
    merges = []
    for _ in range(num_merges):
        counts = Counter()
        for symbols, freq in words:
            for pair in zip(symbols, symbols[1:]):
                counts[pair] += freq
        if not counts:
            break  # every word is one symbol already
        best = min(counts, key=lambda p: (-counts[p], p))
        words = [(_merge_pair(s, best), f) for s, f in words]
        merges.append(best)
    return merges
# ANCHOR_END: learn_merges


# ANCHOR: apply_merges
def tokenize(word: str, merges: list[tuple[str, str]]) -> list[str]:
    symbols = split_word(word)
    for pair in merges:
        symbols = _merge_pair(symbols, pair)
    return symbols
# ANCHOR_END: apply_merges
