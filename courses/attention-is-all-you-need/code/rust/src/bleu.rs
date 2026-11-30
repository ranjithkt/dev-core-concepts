//! BLEU (Papineni et al. 2002), the translation score in Tables 2 and 3 (chapter 17).

use std::collections::BTreeMap;

fn ngrams(tokens: &[&str], n: usize) -> BTreeMap<Vec<String>, usize> {
    let mut counts = BTreeMap::new();
    if tokens.len() >= n {
        for w in tokens.windows(n) {
            *counts
                .entry(w.iter().map(|s| s.to_string()).collect())
                .or_insert(0) += 1;
        }
    }
    counts
}

/// Clipped n-gram matches and total candidate n-grams for one sentence pair.
/// "Clipped": a candidate n-gram is credited at most as often as it appears in the
/// reference, so "the the the the" cannot farm points from one "the".
pub fn clipped_counts(candidate: &[&str], reference: &[&str], n: usize) -> (usize, usize) {
    let cand = ngrams(candidate, n);
    let refr = ngrams(reference, n);
    let matched = cand
        .iter()
        .map(|(g, c)| (*c).min(*refr.get(g).unwrap_or(&0)))
        .sum();
    let total = cand.values().sum();
    (matched, total)
}

/// Corpus BLEU details.
#[derive(Clone, Debug, PartialEq)]
pub struct Bleu {
    /// Modified precisions p_1..p_4.
    pub precisions: [f64; 4],
    /// Brevity penalty.
    pub brevity_penalty: f64,
    /// Total candidate length.
    pub candidate_len: usize,
    /// Total reference length.
    pub reference_len: usize,
    /// The final score in [0, 1] (papers report it times 100).
    pub score: f64,
}

// ANCHOR: corpus_bleu
/// Corpus-level BLEU-4 with one reference per sentence:
/// `BLEU = BP * exp( (log p1 + log p2 + log p3 + log p4) / 4 )`,
/// `BP = 1` if the output is longer than the references, else `exp(1 - r / c)`.
pub fn corpus_bleu(pairs: &[(Vec<&str>, Vec<&str>)]) -> Bleu {
    let mut precisions = [0.0; 4];
    for n in 1..=4 {
        let (mut m, mut t) = (0, 0);
        for (cand, refr) in pairs {
            let (mm, tt) = clipped_counts(cand, refr, n);
            m += mm;
            t += tt;
        }
        precisions[n - 1] = if t == 0 { 0.0 } else { m as f64 / t as f64 };
    }
    let c: usize = pairs.iter().map(|(cand, _)| cand.len()).sum();
    let r: usize = pairs.iter().map(|(_, refr)| refr.len()).sum();
    let brevity_penalty = if c > r {
        1.0
    } else if c == 0 {
        0.0
    } else {
        (1.0 - r as f64 / c as f64).exp()
    };
    let score = if precisions.contains(&0.0) {
        0.0 // one empty n-gram level zeroes the geometric mean
    } else {
        brevity_penalty * (precisions.iter().map(|p| p.ln()).sum::<f64>() / 4.0).exp()
    };
    Bleu {
        precisions,
        brevity_penalty,
        candidate_len: c,
        reference_len: r,
        score,
    }
}
// ANCHOR_END: corpus_bleu

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn clipping_stops_repetition_cheats() {
        let cand = vec!["the"; 7];
        let refr = vec!["the", "cat", "is", "on", "the", "mat"];
        assert_eq!(clipped_counts(&cand, &refr, 1), (2, 7));
    }

    #[test]
    fn perfect_match_scores_one() {
        let s = vec!["a", "b", "c", "d", "e"];
        let b = corpus_bleu(&[(s.clone(), s)]);
        assert!((b.score - 1.0).abs() < 1e-12);
    }

    #[test]
    fn short_output_pays_the_brevity_penalty() {
        let b = corpus_bleu(&[(
            vec!["a", "b", "c", "d"],
            vec!["a", "b", "c", "d", "e", "f", "g", "h"],
        )]);
        assert!((b.brevity_penalty - (1.0f64 - 2.0).exp()).abs() < 1e-12);
    }
}
