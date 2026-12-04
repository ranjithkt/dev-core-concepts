//! Byte-pair encoding (BPE), the tokenizer family the paper used (section 5.1,
//! Sennrich et al. 2015): start from characters, repeatedly merge the most frequent
//! adjacent pair into a new symbol.

use std::collections::BTreeMap;

/// End-of-word marker, so "est" at the end of a word differs from "est" inside one.
pub const END_OF_WORD: &str = "</w>";

/// Splits a word into characters plus the end-of-word marker.
pub fn split_word(word: &str) -> Vec<String> {
    word.chars()
        .map(|c| c.to_string())
        .chain(std::iter::once(END_OF_WORD.to_string()))
        .collect()
}

fn pair_counts(words: &[(Vec<String>, usize)]) -> BTreeMap<(String, String), usize> {
    let mut counts = BTreeMap::new();
    for (symbols, freq) in words {
        for w in symbols.windows(2) {
            *counts.entry((w[0].clone(), w[1].clone())).or_insert(0) += freq;
        }
    }
    counts
}

fn merge_pair(symbols: &[String], pair: &(String, String)) -> Vec<String> {
    let mut out = Vec::with_capacity(symbols.len());
    let mut i = 0;
    while i < symbols.len() {
        if i + 1 < symbols.len() && symbols[i] == pair.0 && symbols[i + 1] == pair.1 {
            out.push(format!("{}{}", pair.0, pair.1));
            i += 2;
        } else {
            out.push(symbols[i].clone());
            i += 1;
        }
    }
    out
}

// ANCHOR: learn_merges
/// Learns up to `num_merges` merge rules from `(word, frequency)` pairs.
///
/// Each round counts every adjacent symbol pair (weighted by word frequency) and
/// merges the most frequent one everywhere. Ties go to the alphabetically smallest
/// pair, so the result is deterministic (and identical in the Python version).
pub fn learn_merges(corpus: &[(&str, usize)], num_merges: usize) -> Vec<(String, String)> {
    let mut words: Vec<(Vec<String>, usize)> =
        corpus.iter().map(|(w, f)| (split_word(w), *f)).collect();
    let mut merges = Vec::new();
    for _ in 0..num_merges {
        let counts = pair_counts(&words);
        // BTreeMap iterates pairs in alphabetical order; keep the first maximum.
        let Some((best, _)) = counts.iter().fold(
            None,
            |acc: Option<(&(String, String), usize)>, (p, &c)| match acc {
                Some((_, bc)) if bc >= c => acc,
                _ => Some((p, c)),
            },
        ) else {
            break; // every word is a single symbol: nothing left to merge
        };
        let best = best.clone();
        for (symbols, _) in &mut words {
            *symbols = merge_pair(symbols, &best);
        }
        merges.push(best);
    }
    merges
}
// ANCHOR_END: learn_merges

// ANCHOR: apply_merges
/// Tokenizes one word by replaying the learned merges in order.
pub fn tokenize(word: &str, merges: &[(String, String)]) -> Vec<String> {
    let mut symbols = split_word(word);
    for pair in merges {
        symbols = merge_pair(&symbols, pair);
    }
    symbols
}
// ANCHOR_END: apply_merges

/// The toy corpus from Sennrich et al. (2015), used in chapter 01.
pub const TOY_CORPUS: [(&str, usize); 4] = [("low", 5), ("lower", 2), ("newest", 6), ("widest", 3)];

/// One training round of [`learn_merges`], recorded so the course can show the work.
#[derive(Clone, Debug, PartialEq)]
pub struct MergeRound {
    /// The `top` most frequent pairs this round with their counts, highest first
    /// (ties alphabetical, the same order [`learn_merges`] uses to pick).
    pub top_pairs: Vec<((String, String), usize)>,
    /// The pair merged this round (always `top_pairs[0]`).
    pub merged: (String, String),
    /// Every corpus word, with its frequency, after this round's merge.
    pub words: Vec<(Vec<String>, usize)>,
}

/// [`learn_merges`] with a record of every round: the same merges, plus the evidence.
pub fn learn_merges_traced(
    corpus: &[(&str, usize)],
    num_merges: usize,
    top: usize,
) -> Vec<MergeRound> {
    let mut words: Vec<(Vec<String>, usize)> =
        corpus.iter().map(|(w, f)| (split_word(w), *f)).collect();
    let mut rounds = Vec::new();
    for _ in 0..num_merges {
        let mut ranked: Vec<((String, String), usize)> = pair_counts(&words).into_iter().collect();
        if ranked.is_empty() {
            break;
        }
        // Highest count first; the BTreeMap order already sorted ties alphabetically
        // and a stable sort keeps it.
        ranked.sort_by(|a, b| b.1.cmp(&a.1));
        let merged = ranked[0].0.clone();
        for (symbols, _) in &mut words {
            *symbols = merge_pair(symbols, &merged);
        }
        ranked.truncate(top);
        rounds.push(MergeRound {
            top_pairs: ranked,
            merged,
            words: words.clone(),
        });
    }
    rounds
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_merges_match_the_bpe_paper() {
        let merges = learn_merges(&TOY_CORPUS, 4);
        let as_str: Vec<String> = merges.iter().map(|(a, b)| format!("{a} {b}")).collect();
        assert_eq!(as_str, vec!["e s", "es t", "est </w>", "l o"]);
    }

    #[test]
    fn unseen_word_is_built_from_learned_pieces() {
        let merges = learn_merges(&TOY_CORPUS, 10);
        // "lowest" was never seen, but "low" and "est</w>" were.
        assert_eq!(tokenize("lowest", &merges), vec!["low", "est</w>"]);
    }

    #[test]
    fn traced_training_picks_the_same_merges_and_shows_the_counts() {
        let rounds = learn_merges_traced(&TOY_CORPUS, 10, 4);
        let merged: Vec<(String, String)> = rounds.iter().map(|r| r.merged.clone()).collect();
        assert_eq!(merged, learn_merges(&TOY_CORPUS, 10));
        // Round 1 by hand: "e s" occurs in newest (6 times) and widest (3 times) = 9.
        assert_eq!(
            rounds[0].top_pairs[0],
            (("e".to_string(), "s".to_string()), 9)
        );
        assert_eq!(rounds[0].words[2].0, vec!["n", "e", "w", "es", "t", "</w>"]);
    }

    #[test]
    fn stops_when_nothing_is_left_to_merge() {
        let merges = learn_merges(&[("ab", 1)], 10);
        assert_eq!(merges.len(), 2); // "a b" then "ab </w>"
    }
}
