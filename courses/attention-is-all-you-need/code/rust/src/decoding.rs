//! Turning next-token probabilities into a sentence: greedy search and beam search
//! with the GNMT length penalty (chapter 16, section 6.1).

/// End-of-sentence token id in the toy language model.
pub const EOS: usize = 0;

/// Words of the toy vocabulary, indexed by token id.
pub const TOY_VOCAB: [&str; 6] = ["<eos>", "the", "a", "cat", "dog", "sat"];

/// A hand-written language model: next-token probabilities after a given prefix.
/// Built so that greedy search walks into a trap that beam search avoids.
pub fn toy_lm(prefix: &[usize]) -> Vec<f64> {
    // ids: 0 <eos>, 1 the, 2 a, 3 cat, 4 dog, 5 sat
    match prefix {
        [] => vec![0.1, 0.5, 0.4, 0.0, 0.0, 0.0],
        [1] => vec![0.3, 0.0, 0.0, 0.4, 0.3, 0.0],
        [1, 3] => vec![0.6, 0.0, 0.0, 0.0, 0.0, 0.4],
        [2] => vec![0.0, 0.0, 0.0, 0.9, 0.1, 0.0],
        [2, 3] => vec![0.55, 0.0, 0.0, 0.0, 0.0, 0.45],
        _ => vec![1.0, 0.0, 0.0, 0.0, 0.0, 0.0], // everything else ends
    }
}

/// A finished or unfinished hypothesis.
#[derive(Clone, Debug, PartialEq)]
pub struct Hypothesis {
    /// Token ids (without a start token).
    pub tokens: Vec<usize>,
    /// Sum of log-probabilities of the tokens.
    pub log_prob: f64,
}

// ANCHOR: length_penalty
/// GNMT length penalty (Wu et al. 2016): `lp(Y) = ((5 + |Y|) / 6)^alpha`.
/// Final score = `log P(Y) / lp(Y)`. With `alpha = 0` nothing changes; larger `alpha`
/// forgives long outputs for having multiplied more probabilities together.
/// The paper used `alpha = 0.6` for translation.
pub fn length_penalty(len: usize, alpha: f64) -> f64 {
    ((5.0 + len as f64) / 6.0).powf(alpha)
}
// ANCHOR_END: length_penalty

/// Length-normalised score of a hypothesis.
pub fn normalized_score(h: &Hypothesis, alpha: f64) -> f64 {
    h.log_prob / length_penalty(h.tokens.len(), alpha)
}

// ANCHOR: beam_search
/// Beam search: keep the `beam` best partial sentences at every step instead of one.
///
/// Each step extends every live hypothesis by every possible next token, keeps the
/// `beam` most likely extensions overall, and retires those that ended with `<eos>`.
/// The winner is the finished hypothesis with the best length-normalised score.
/// Greedy search is the special case `beam = 1`.
pub fn beam_search(
    lm: impl Fn(&[usize]) -> Vec<f64>,
    beam: usize,
    max_len: usize,
    alpha: f64,
) -> Option<Hypothesis> {
    let mut live = vec![Hypothesis {
        tokens: vec![],
        log_prob: 0.0,
    }];
    let mut finished: Vec<Hypothesis> = Vec::new();
    for _ in 0..max_len {
        let mut candidates = Vec::new();
        for h in &live {
            for (tok, p) in lm(&h.tokens).into_iter().enumerate() {
                if p > 0.0 {
                    let mut tokens = h.tokens.clone();
                    tokens.push(tok);
                    candidates.push(Hypothesis {
                        tokens,
                        log_prob: h.log_prob + p.ln(),
                    });
                }
            }
        }
        // Most likely first; ties broken by token ids so the order is deterministic.
        candidates.sort_by(|a, b| {
            b.log_prob
                .total_cmp(&a.log_prob)
                .then_with(|| a.tokens.cmp(&b.tokens))
        });
        candidates.truncate(beam);
        live.clear();
        for c in candidates {
            if c.tokens.last() == Some(&EOS) {
                finished.push(c)
            } else {
                live.push(c)
            }
        }
        if live.is_empty() {
            break;
        }
    }
    finished
        .into_iter()
        .max_by(|a, b| normalized_score(a, alpha).total_cmp(&normalized_score(b, alpha)))
}
// ANCHOR_END: beam_search

/// Token ids to words for the toy vocabulary.
pub fn words(tokens: &[usize]) -> String {
    tokens
        .iter()
        .map(|&t| TOY_VOCAB.get(t).copied().unwrap_or("?"))
        .collect::<Vec<_>>()
        .join(" ")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn greedy_falls_into_the_trap() {
        let best = beam_search(toy_lm, 1, 5, 0.0).unwrap();
        assert_eq!(words(&best.tokens), "the cat <eos>");
        assert!((best.log_prob.exp() - 0.5 * 0.4 * 0.6).abs() < 1e-12);
    }

    #[test]
    fn beam_of_two_finds_the_better_sentence() {
        let best = beam_search(toy_lm, 2, 5, 0.0).unwrap();
        assert_eq!(words(&best.tokens), "a cat <eos>");
        assert!((best.log_prob.exp() - 0.4 * 0.9 * 0.55).abs() < 1e-12);
    }

    #[test]
    fn length_penalty_can_flip_a_ranking() {
        let short = Hypothesis {
            tokens: vec![1, 0],
            log_prob: -2.0,
        };
        let long = Hypothesis {
            tokens: vec![1, 2, 3, 4, 5, 0],
            log_prob: -2.6,
        };
        assert!(normalized_score(&short, 0.0) > normalized_score(&long, 0.0));
        assert!(normalized_score(&short, 0.6) < normalized_score(&long, 0.6));
    }
}
