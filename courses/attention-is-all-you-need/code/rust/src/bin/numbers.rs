//! Writes every number shown on the course pages to `raw/numbers.json`, and the tiny
//! model's weights to `raw/tiny_model.json` for the PyTorch cross-check.
//!
//! Run from `code/rust`: `cargo run --release --bin numbers -- ../../raw`

use attention_course::attention::{
    additive_scores, dot_product_attention_unscaled, scaled_dot_product_attention,
};
use attention_course::json::Json;
use attention_course::layers::{FeedForward, LayerNorm, dropout};
use attention_course::mask::Mask;
use attention_course::matrix::{Matrix, cosine_similarity, dot, norm};
use attention_course::multi_head::MultiHeadAttention;
use attention_course::params::{ParamConfig, count};
use attention_course::rng::SplitMix64;
use attention_course::transformer::{Config, Transformer};
use attention_course::{
    bleu, bpe, complexity, decoding, embedding, example, kv_cache, label_smoothing, mlp, modern,
    optim, positional, rnn, sampling, scaling, schedule, softmax,
};
use std::error::Error;
use std::path::{Path, PathBuf};

type Res<T> = Result<T, Box<dyn Error>>;

fn m(x: &Matrix) -> Json {
    Json::from(x)
}

fn v(x: &[f64]) -> Json {
    Json::from(x)
}

fn strs(x: &[String]) -> Json {
    Json::Arr(x.iter().map(|s| Json::from(s.as_str())).collect())
}

fn ch01() -> Json {
    let merges = bpe::learn_merges(&bpe::TOY_CORPUS, 10);
    let words = [
        "low", "lower", "newest", "widest", "lowest", "newer", "wider",
    ];
    let progress: Vec<Json> = (0..=merges.len())
        .map(|k| strs(&bpe::tokenize("newest", &merges[..k])))
        .collect();
    let lowest_progress: Vec<Json> = (0..=merges.len())
        .map(|k| strs(&bpe::tokenize("lowest", &merges[..k])))
        .collect();
    Json::obj([
        ("lowest_progress", Json::Arr(lowest_progress)),
        (
            "corpus",
            Json::Arr(
                bpe::TOY_CORPUS
                    .iter()
                    .map(|(w, f)| Json::Arr(vec![(*w).into(), (*f).into()]))
                    .collect(),
            ),
        ),
        (
            "merges",
            Json::Arr(
                merges
                    .iter()
                    .map(|(a, b)| Json::from(format!("{a} {b}")))
                    .collect(),
            ),
        ),
        (
            "tokenized",
            Json::obj(
                words
                    .iter()
                    .map(|w| (w.to_string(), strs(&bpe::tokenize(w, &merges))))
                    .collect::<Vec<_>>(),
            ),
        ),
        ("newest_progress", Json::Arr(progress)),
        (
            "rounds",
            Json::Arr(
                bpe::learn_merges_traced(&bpe::TOY_CORPUS, 10, 6)
                    .iter()
                    .map(|r| {
                        Json::obj([
                            (
                                "top",
                                Json::Arr(
                                    r.top_pairs
                                        .iter()
                                        .map(|((a, b), n)| {
                                            Json::Arr(vec![format!("{a} {b}").into(), (*n).into()])
                                        })
                                        .collect(),
                                ),
                            ),
                            (
                                "merged",
                                Json::from(format!("{} {}", r.merged.0, r.merged.1)),
                            ),
                            (
                                "words",
                                Json::Arr(
                                    r.words
                                        .iter()
                                        .map(|(s, f)| Json::Arr(vec![strs(s), (*f).into()]))
                                        .collect(),
                                ),
                            ),
                        ])
                    })
                    .collect(),
            ),
        ),
    ])
}

fn ch02() -> Res<Json> {
    let vecs: [(&str, [f64; 2]); 4] = [
        ("cat", [0.9, 0.3]),
        ("kitten", [0.85, 0.45]),
        ("car", [0.2, 0.95]),
        ("not-cat", [-0.9, -0.3]),
    ];
    let mut pairs = Vec::new();
    for (a, va) in &vecs {
        for (b, vb) in &vecs {
            if a < b {
                pairs.push(Json::obj([
                    ("a", Json::from(*a)),
                    ("b", Json::from(*b)),
                    ("dot", dot(va, vb)?.into()),
                    ("cosine", cosine_similarity(va, vb)?.into()),
                ]));
            }
        }
    }
    let a = Matrix::from_rows(&[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]);
    let b = Matrix::from_rows(&[[7.0, 8.0], [9.0, 10.0], [11.0, 12.0]]);
    let shape_err = Matrix::zeros(3, 4)
        .matmul(&Matrix::zeros(2, 2))
        .map_err(|e| e.to_string())
        .err()
        .unwrap_or_default();
    Ok(Json::obj([
        (
            "dot_123_456",
            dot(&[1.0, 2.0, 3.0], &[4.0, 5.0, 6.0])?.into(),
        ),
        (
            "vectors",
            Json::Arr(
                vecs.iter()
                    .map(|(n, x)| Json::obj([("name", Json::from(*n)), ("v", v(x))]))
                    .collect(),
            ),
        ),
        ("pairs", Json::Arr(pairs)),
        ("matmul_a", m(&a)),
        ("matmul_b", m(&b)),
        ("matmul_ab", m(&a.matmul(&b)?)),
        ("x", m(&example::x())),
        ("w_q", m(&example::w_q())),
        ("q", m(&example::x().matmul(&example::w_q())?)),
        ("shape_error", shape_err.into()),
        ("norm_34", norm(&[3.0, 4.0]).into()),
    ]))
}

fn ch03() -> Res<Json> {
    let xs = [0.0, 1.0, 2.0, 3.0];
    let ys: Vec<f64> = xs.iter().map(|x| 2.0 * x + 1.0).collect();
    let lr = 0.05;
    let (mut w, mut b) = (0.0, 0.0);
    let marks = [0usize, 1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000, 2000];
    let mut table = Vec::new();
    let mut curve = Vec::new();
    for step in 0..=2000usize {
        let (nw, nb, loss) = mlp::line_fit_step(w, b, &xs, &ys, lr)?;
        if marks.contains(&step) {
            table.push(Json::obj([
                ("step", step.into()),
                ("w", w.into()),
                ("b", b.into()),
                ("loss", loss.into()),
            ]));
        }
        if step <= 300 && step % 5 == 0 {
            curve.push(Json::Arr(vec![step.into(), loss.into()]));
        }
        w = nw;
        b = nb;
    }
    // The same fit with four step sizes: too small crawls, too big overshoots and diverges.
    let mut lr_compare = Vec::new();
    for rate in [0.01, 0.05, 0.2, 0.25] {
        let (mut w, mut b) = (0.0, 0.0);
        let mut points = Vec::new();
        for step in 0..=30usize {
            let (nw, nb, loss) = mlp::line_fit_step(w, b, &xs, &ys, rate)?;
            points.push(Json::Arr(vec![step.into(), loss.into()]));
            w = nw;
            b = nb;
        }
        lr_compare.push(Json::obj([
            ("lr", rate.into()),
            ("losses", Json::Arr(points)),
        ]));
    }
    let (x, y) = mlp::xor_data();
    let mut net = mlp::TinyMlp::random(2, 4, 11);
    let init = net.clone();
    let grads = net.gradients(&x, &y)?;
    let eps = 1e-6;
    let bump = |d: f64| {
        let mut n = init.clone();
        n.w1 = Matrix::from_fn(2, 4, |r, c| {
            init.w1.get(r, c) + if (r, c) == (1, 2) { d } else { 0.0 }
        });
        n.loss(&x, &y)
    };
    let numeric = (bump(eps)? - bump(-eps)?) / (2.0 * eps);
    let loss0 = net.loss(&x, &y)?;
    let mut xor_curve = vec![Json::Arr(vec![0usize.into(), loss0.into()])];
    for step in 1..=3000usize {
        net.step(&x, &y, 0.5)?;
        if step % 50 == 0 {
            xor_curve.push(Json::Arr(vec![step.into(), net.loss(&x, &y)?.into()]));
        }
    }
    let (_, preds) = net.forward(&x)?;
    let (_, preds0) = init.forward(&x)?;
    Ok(Json::obj([
        ("line_xs", v(&xs)),
        ("line_ys", v(&ys)),
        ("line_lr", lr.into()),
        ("line_table", Json::Arr(table)),
        ("line_curve", Json::Arr(curve)),
        ("lr_compare", Json::Arr(lr_compare)),
        ("xor_x", m(&x)),
        ("xor_y", v(&y)),
        ("xor_init_w1", m(&init.w1)),
        ("xor_init_b1", v(&init.b1)),
        ("xor_init_w2", m(&init.w2)),
        ("xor_init_b2", init.b2.into()),
        ("xor_init_loss", loss0.into()),
        ("xor_init_preds", v(&preds0)),
        ("xor_grad_w1", m(&grads.w1)),
        ("xor_grad_b1", v(&grads.b1)),
        ("xor_grad_w2", m(&grads.w2)),
        ("xor_grad_b2", grads.b2.into()),
        ("xor_numeric_w1_1_2", numeric.into()),
        ("xor_final_loss", net.loss(&x, &y)?.into()),
        ("xor_final_preds", v(&preds)),
        ("xor_curve", Json::Arr(xor_curve)),
    ]))
}

fn ch04() -> Res<Json> {
    let logits = [2.0, 1.0, 0.1];
    let big = [1000.0, 1001.0, 1002.0];
    let probs = [0.99, 0.9, 0.5, 0.1, 0.01];
    let temps = [0.5, 1.0, 2.0, 10.0];
    let mut by_temp = Vec::new();
    for t in temps {
        by_temp.push(Json::obj([
            ("t", t.into()),
            ("p", v(&softmax::softmax_with_temperature(&logits, t)?)),
        ]));
    }
    Ok(Json::obj([
        ("logits", v(&logits)),
        ("softmax", v(&softmax::softmax(&logits))),
        ("exps", v(&logits.map(f64::exp))),
        ("big", v(&big)),
        ("naive_big", v(&softmax::softmax_naive(&big))),
        ("stable_big", v(&softmax::softmax(&big))),
        ("log_softmax", v(&softmax::log_softmax(&logits))),
        ("ce_target0", softmax::cross_entropy(&logits, 0)?.into()),
        ("ce_target2", softmax::cross_entropy(&logits, 2)?.into()),
        (
            "neg_log",
            Json::Arr(
                probs
                    .iter()
                    .map(|p| Json::Arr(vec![(*p).into(), (-p.ln()).into()]))
                    .collect(),
            ),
        ),
        ("uniform4_ce", softmax::cross_entropy(&[0.0; 4], 0)?.into()),
        (
            "uniform4_ppl",
            softmax::perplexity(softmax::cross_entropy(&[0.0; 4], 0)?).into(),
        ),
        ("paper_base_ppl_nats", 4.92f64.ln().into()),
        ("paper_big_ppl_nats", 4.33f64.ln().into()),
        ("by_temperature", Json::Arr(by_temp)),
    ]))
}

fn ch05() -> Res<Json> {
    let table = embedding::toy_table();
    let names: Vec<Json> = embedding::TOY_WORDS
        .iter()
        .map(|(n, _)| Json::from(*n))
        .collect();
    let cos = Matrix::from_fn(7, 7, |i, j| {
        cosine_similarity(table.row(i), table.row(j)).unwrap_or(f64::NAN)
    });
    let get = |w: &str| {
        embedding::TOY_WORDS
            .iter()
            .find(|(n, _)| *n == w)
            .map(|x| x.1)
            .unwrap_or([0.0; 4])
    };
    let analogy: Vec<f64> = (0..4)
        .map(|i| get("king")[i] - get("man")[i] + get("woman")[i])
        .collect();
    let (near, near_cos) = embedding::nearest(&analogy, &["king", "man", "woman"])?;
    // Weight tying: score every word against a hidden state that "means" queen-ish.
    let h = Matrix::from_rows(&[[0.9, 0.1, 0.8, 0.0]]);
    let tied_logits = h.matmul(&table.transpose())?;
    // Why multiply by sqrt(d_model): compare sizes at d = 512.
    let d = 512usize;
    let mut rng = SplitMix64::new(512);
    let e = rng.matrix(2000, d, 3f64.sqrt() / (d as f64).sqrt());
    let mean_norm = (0..e.rows()).map(|r| norm(e.row(r))).sum::<f64>() / e.rows() as f64;
    let pe = positional::sinusoidal(100, d)?;
    let pe_norm = (0..pe.rows()).map(|r| norm(pe.row(r))).sum::<f64>() / pe.rows() as f64;
    Ok(Json::obj([
        ("words", Json::Arr(names)),
        ("table", m(&table)),
        ("cosine", m(&cos)),
        ("analogy", v(&analogy)),
        ("analogy_nearest", near.into()),
        ("analogy_cosine", near_cos.into()),
        ("one_hot_5", m(&embedding::one_hot(5, 7))),
        ("lookup_5", m(&embedding::one_hot(5, 7).matmul(&table)?)),
        ("tied_h", m(&h)),
        ("tied_logits", m(&tied_logits)),
        ("tied_probs", v(&softmax::softmax(tied_logits.row(0)))),
        ("embed_norm_d512", mean_norm.into()),
        (
            "embed_norm_scaled_d512",
            (mean_norm * (d as f64).sqrt()).into(),
        ),
        ("pe_norm_d512", pe_norm.into()),
        ("sqrt_512", (d as f64).sqrt().into()),
    ]))
}

fn ch06() -> Res<Json> {
    let x = Matrix::from_rows(&[[1.0], [0.5], [-1.0], [0.0]]);
    let w_x = Matrix::from_rows(&[[0.5, -0.3]]);
    let w_h = Matrix::from_rows(&[[0.8, 0.1], [-0.2, 0.7]]);
    let b = [0.0, 0.1];
    let states = rnn::rnn_forward(&x, &w_x, &w_h, &b)?;
    let steps = [1usize, 2, 5, 10, 20, 50];
    let vanish = |w: f64| {
        Json::Arr(
            steps
                .iter()
                .map(|&s| Json::Arr(vec![s.into(), rnn::gradient_through_time(w, 0.5, s).into()]))
                .collect(),
        )
    };
    let explode = Json::Arr(
        steps
            .iter()
            .map(|&s| Json::Arr(vec![s.into(), 1.5f64.powi(s as i32).into()]))
            .collect(),
    );
    let q = example::x().matmul(&example::w_q())?;
    let k = example::x().matmul(&example::w_k())?;
    let w1 = Matrix::from_rows(&[[1.0, 0.0], [0.0, 1.0]]);
    let w2 = Matrix::from_rows(&[[0.5, 0.0], [0.0, 0.5]]);
    let v_add = [1.0, 1.0];
    let add = additive_scores(&q, &k, &w1, &w2, &v_add)?;
    Ok(Json::obj([
        ("rnn_x", m(&x)),
        ("rnn_w_x", m(&w_x)),
        ("rnn_w_h", m(&w_h)),
        ("rnn_b", v(&b)),
        ("rnn_states", m(&states)),
        ("vanish_w09", vanish(0.9)),
        ("vanish_w05", vanish(0.5)),
        ("explode_linear_15", explode),
        ("additive_w_q", m(&w1)),
        ("additive_w_k", m(&w2)),
        ("additive_v", v(&v_add)),
        ("additive_scores", m(&add)),
        ("dot_scores", m(&q.matmul(&k.transpose())?)),
    ]))
}

fn ch07_08() -> Res<(Json, Json)> {
    let x = example::x();
    let (q, k, val) = (
        x.matmul(&example::w_q())?,
        x.matmul(&example::w_k())?,
        x.matmul(&example::w_v())?,
    );
    let unscaled = dot_product_attention_unscaled(&q, &k, &val)?;
    let scaled = scaled_dot_product_attention(&q, &k, &val, None)?;
    let ch07 = Json::obj([
        (
            "tokens",
            Json::Arr(example::TOKENS.iter().map(|t| Json::from(*t)).collect()),
        ),
        ("x", m(&x)),
        ("w_q", m(&example::w_q())),
        ("w_k", m(&example::w_k())),
        ("w_v", m(&example::w_v())),
        ("q", m(&q)),
        ("k", m(&k)),
        ("v", m(&val)),
        ("raw_scores", m(&q.matmul(&k.transpose())?)),
        ("unscaled_weights", m(&unscaled.weights)),
        ("unscaled_output", m(&unscaled.output)),
    ]);
    // Footnote 4: the variance of q . k grows like d_k.
    let mut rng = SplitMix64::new(4);
    let mut variance = Vec::new();
    for d_k in [1usize, 4, 16, 64, 256, 512, 1024] {
        let trials = 20000;
        let mut vals = Vec::with_capacity(trials);
        for _ in 0..trials {
            let a: Vec<f64> = (0..d_k).map(|_| rng.normal()).collect();
            let b: Vec<f64> = (0..d_k).map(|_| rng.normal()).collect();
            vals.push(dot(&a, &b)?);
        }
        let mean = vals.iter().sum::<f64>() / trials as f64;
        let var = vals.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / trials as f64;
        variance.push(Json::obj([
            ("d_k", d_k.into()),
            ("mean", mean.into()),
            ("variance", var.into()),
            ("scaled_variance", (var / d_k as f64).into()),
        ]));
    }
    // Saturation: one query against 8 keys at d_k = 64, with and without scaling.
    let d_k = 64;
    let qv: Vec<f64> = (0..d_k).map(|_| rng.normal()).collect();
    let keys: Vec<Vec<f64>> = (0..8)
        .map(|_| (0..d_k).map(|_| rng.normal()).collect())
        .collect();
    let raw: Vec<f64> = keys
        .iter()
        .map(|kk| dot(&qv, kk))
        .collect::<Result<_, _>>()?;
    let summarize = |scores: &[f64]| {
        let p = softmax::softmax(scores);
        let max_p = p.iter().copied().fold(0.0, f64::max);
        let entropy = -p
            .iter()
            .filter(|&&x| x > 0.0)
            .map(|x| x * x.ln())
            .sum::<f64>();
        // Softmax Jacobian J_ij = p_i (delta_ij - p_j); its largest entry bounds the gradient.
        let mut max_j: f64 = 0.0;
        for i in 0..p.len() {
            for j in 0..p.len() {
                let jij = p[i] * (if i == j { 1.0 } else { 0.0 } - p[j]);
                max_j = max_j.max(jij.abs());
            }
        }
        Json::obj([
            ("scores", v(scores)),
            ("probs", v(&p)),
            ("max_p", max_p.into()),
            ("entropy", entropy.into()),
            ("max_jacobian", max_j.into()),
        ])
    };
    let scaled_scores: Vec<f64> = raw.iter().map(|s| s / (d_k as f64).sqrt()).collect();
    let two_class: Vec<Json> = (0..=40)
        .map(|i| {
            let gap = i as f64 * 0.5;
            let p = 1.0 / (1.0 + (-gap).exp());
            Json::Arr(vec![gap.into(), p.into(), (p * (1.0 - p)).into()])
        })
        .collect();
    let ch08 = Json::obj([
        ("raw_scores", m(&q.matmul(&k.transpose())?)),
        ("scaled_scores", m(&scaled.scores)),
        ("weights", m(&scaled.weights)),
        ("output", m(&scaled.output)),
        ("unscaled_weights", m(&unscaled.weights)),
        ("variance", Json::Arr(variance)),
        ("saturation_unscaled", summarize(&raw)),
        ("saturation_scaled", summarize(&scaled_scores)),
        ("two_class_gradient", Json::Arr(two_class)),
    ]);
    Ok((ch07, ch08))
}

fn ch09() -> Res<Json> {
    let x = example::x();
    let (q2, k2, v2) = example::second_head();
    let w_q = Matrix::hconcat(&[example::w_q(), q2])?;
    let w_k = Matrix::hconcat(&[example::w_k(), k2])?;
    let w_v = Matrix::hconcat(&[example::w_v(), v2])?;
    let w_o = Matrix::identity(4);
    let mha = MultiHeadAttention::new(2, w_q.clone(), w_k.clone(), w_v.clone(), w_o)?;
    let out = mha.forward(&x, &x, None)?;
    let one_big = ParamConfig {
        heads: 1,
        d_k: 512,
        d_v: 512,
        ..ParamConfig::BASE
    };
    let rows_a: Vec<Json> = [(1usize, 512usize), (4, 128), (8, 64), (16, 32), (32, 16)]
        .iter()
        .map(|&(h, dk)| {
            let c = ParamConfig {
                heads: h,
                d_k: dk,
                d_v: dk,
                ..ParamConfig::BASE
            };
            Json::obj([
                ("h", h.into()),
                ("d_k", dk.into()),
                ("attention_block", count(&c).attention_block.into()),
            ])
        })
        .collect();
    Ok(Json::obj([
        ("w_q", m(&w_q)),
        ("w_k", m(&w_k)),
        ("w_v", m(&w_v)),
        ("head1_weights", m(&out.head_weights[0])),
        ("head2_weights", m(&out.head_weights[1])),
        ("output", m(&out.output)),
        ("one_head_512_block", count(&one_big).attention_block.into()),
        (
            "eight_heads_64_block",
            count(&ParamConfig::BASE).attention_block.into(),
        ),
        ("table3_rows_a", Json::Arr(rows_a)),
    ]))
}

fn ch10() -> Res<Json> {
    let x = Matrix::vconcat(&[example::x(), Matrix::from_rows(&[[0.0, 1.0, 0.0, 2.0]])])?; // + "down"
    let (q, k, val) = (
        x.matmul(&example::w_q())?,
        x.matmul(&example::w_k())?,
        x.matmul(&example::w_v())?,
    );
    let causal = Mask::causal(4);
    let padding = Mask::padding(4, 4, 3);
    let both = causal.and(&padding)?;
    let none = scaled_dot_product_attention(&q, &k, &val, None)?;
    let c = scaled_dot_product_attention(&q, &k, &val, Some(&causal))?;
    let p = scaled_dot_product_attention(&q, &k, &val, Some(&padding))?;
    let bth = scaled_dot_product_attention(&q, &k, &val, Some(&both))?;
    Ok(Json::obj([
        (
            "tokens",
            Json::Arr(
                ["the", "cat", "sat", "down"]
                    .iter()
                    .map(|t| Json::from(*t))
                    .collect(),
            ),
        ),
        ("x", m(&x)),
        ("causal", Json::from(causal.to_rows())),
        ("padding", Json::from(padding.to_rows())),
        ("both", Json::from(both.to_rows())),
        ("weights_none", m(&none.weights)),
        ("scores_causal", m(&c.scores)),
        ("weights_causal", m(&c.weights)),
        ("weights_padding", m(&p.weights)),
        ("weights_both", m(&bth.weights)),
    ]))
}

fn ch11() -> Res<Json> {
    let ffn = FeedForward::new(
        Matrix::from_rows(&[[2.0, -1.0]]),
        vec![-1.0, 0.0],
        Matrix::from_rows(&[[1.0], [1.0]]),
        vec![0.5],
    )?;
    let ffn_in = Matrix::from_rows(&[[3.0], [-2.0]]);
    let ln = LayerNorm::new(4);
    let rows = Matrix::from_rows(&[
        [2.0, 4.0, 6.0, 8.0],
        [20.0, 40.0, 60.0, 80.0],
        [1.0, 1.0, 1.0, 5.0],
    ]);
    let mut rng = SplitMix64::new(10);
    let ones = Matrix::from_fn(1, 10, |_, _| 1.0);
    let d01 = dropout(&ones, 0.1, &mut rng);
    let d05 = dropout(&ones, 0.5, &mut rng);
    let big = Matrix::from_fn(1, 100_000, |_, _| 1.0);
    let big_mean = dropout(&big, 0.1, &mut rng).as_slice().iter().sum::<f64>() / 100_000.0;
    // Add & Norm on the running example: x + Sublayer(x) with a made-up sublayer output.
    let x = example::x();
    let sub = Matrix::from_rows(&[
        [0.5, -0.5, 0.0, 1.0],
        [0.0, 0.0, 0.0, 0.0],
        [-1.0, 0.5, 0.5, 0.0],
    ]);
    let added = x.add(&sub)?;
    Ok(Json::obj([
        ("ffn_in", m(&ffn_in)),
        ("ffn_out", m(&ffn.forward(&ffn_in)?)),
        ("ln_rows", m(&rows)),
        ("ln_out", m(&ln.forward(&rows)?)),
        (
            "ln_13",
            m(&LayerNorm::new(2).forward(&Matrix::from_rows(&[[1.0, 3.0]]))?),
        ),
        ("dropout_p01", m(&d01)),
        ("dropout_p05", m(&d05)),
        ("dropout_mean_100k", big_mean.into()),
        ("addnorm_x", m(&x)),
        ("addnorm_sub", m(&sub)),
        ("addnorm_sum", m(&added)),
        ("addnorm_out", m(&ln.forward(&added)?)),
    ]))
}

fn ch12() -> Res<Json> {
    let small = positional::sinusoidal(6, 8)?;
    let heat = positional::sinusoidal(64, 32)?;
    let d = 512;
    let wl: Vec<Json> = [0usize, 1, 2, 64, 128, 192, 255]
        .iter()
        .map(|&i| {
            Json::obj([
                ("i", i.into()),
                ("frequency", positional::frequency(i, d).into()),
                ("wavelength", positional::wavelength(i, d).into()),
            ])
        })
        .collect();
    let pe8 = positional::sinusoidal(20, 8)?;
    let shifted = pe8
        .slice_rows(3, 4)?
        .matmul(&positional::shift_operator(5, 8)?)?;
    let target = pe8.slice_rows(8, 9)?;
    let sim_pe = positional::sinusoidal(81, 64)?;
    let sim: Vec<Json> = (0..=80)
        .map(|q| {
            Json::Arr(vec![
                q.into(),
                dot(sim_pe.row(40), sim_pe.row(q))
                    .unwrap_or(f64::NAN)
                    .into(),
            ])
        })
        .collect();
    Ok(Json::obj([
        ("pe_6x8", m(&small)),
        ("heat_64x32", m(&heat)),
        ("wavelengths_d512", Json::Arr(wl)),
        ("shift_m5_d8", m(&positional::shift_operator(5, 8)?)),
        ("pe3", m(&pe8.slice_rows(3, 4)?)),
        ("pe3_times_m5", m(&shifted)),
        ("pe8", m(&target)),
        ("shift_max_error", shifted.max_abs_diff(&target)?.into()),
        ("similarity_to_pos40_d64", Json::Arr(sim)),
    ]))
}

fn tiny_config() -> Config {
    Config {
        vocab: 12,
        d_model: 8,
        heads: 2,
        d_ff: 16,
        layers: 2,
        max_len: 16,
    }
}

fn ch13() -> Res<Json> {
    let model = Transformer::random(tiny_config(), 2017)?;
    let (src, tgt) = ([3usize, 4, 5, 2], [1usize, 6, 7]);
    let src_emb = model.embed(&src)?;
    let memory = model.encode(&src)?;
    let dec = model.decode(&memory, &tgt)?;
    let logits = model.logits(&dec)?;
    let greedy = model.greedy_decode(&src, 1, 2, 6)?;
    let paper_rows: Vec<(&str, ParamConfig, Option<f64>)> = vec![
        ("base", ParamConfig::BASE, Some(65.0)),
        (
            "(B) d_k = 16",
            ParamConfig {
                d_k: 16,
                ..ParamConfig::BASE
            },
            Some(58.0),
        ),
        (
            "(B) d_k = 32",
            ParamConfig {
                d_k: 32,
                ..ParamConfig::BASE
            },
            Some(60.0),
        ),
        (
            "(C) N = 2",
            ParamConfig {
                layers: 2,
                ..ParamConfig::BASE
            },
            Some(36.0),
        ),
        (
            "(C) N = 4",
            ParamConfig {
                layers: 4,
                ..ParamConfig::BASE
            },
            Some(50.0),
        ),
        (
            "(C) N = 8",
            ParamConfig {
                layers: 8,
                ..ParamConfig::BASE
            },
            Some(80.0),
        ),
        (
            "(C) d_model = 256",
            ParamConfig {
                d_model: 256,
                d_k: 32,
                d_v: 32,
                ..ParamConfig::BASE
            },
            Some(28.0),
        ),
        (
            "(C) d_model = 1024",
            ParamConfig {
                d_model: 1024,
                d_k: 128,
                d_v: 128,
                ..ParamConfig::BASE
            },
            Some(168.0),
        ),
        (
            "(C) d_ff = 1024",
            ParamConfig {
                d_ff: 1024,
                ..ParamConfig::BASE
            },
            Some(53.0),
        ),
        (
            "(C) d_ff = 4096",
            ParamConfig {
                d_ff: 4096,
                ..ParamConfig::BASE
            },
            Some(90.0),
        ),
        ("big", ParamConfig::BIG, Some(213.0)),
    ];
    let rows: Vec<Json> = paper_rows
        .iter()
        .map(|(name, c, paper)| {
            let b = count(c);
            Json::obj([
                ("row", Json::from(*name)),
                ("ours_millions", (b.total as f64 / 1e6).into()),
                ("paper_millions", paper.map_or(Json::Null, Json::from)),
            ])
        })
        .collect();
    let base = count(&ParamConfig::BASE);
    let big = count(&ParamConfig::BIG);
    let breakdown = |b: &attention_course::params::ParamBreakdown| {
        Json::obj([
            ("embeddings", b.embeddings.into()),
            ("attention_block", b.attention_block.into()),
            ("feed_forward", b.feed_forward.into()),
            ("layer_norm", b.layer_norm.into()),
            ("encoder_layer", b.encoder_layer.into()),
            ("decoder_layer", b.decoder_layer.into()),
            ("total", b.total.into()),
        ])
    };
    let untied = count(&ParamConfig {
        tied_embeddings: false,
        ..ParamConfig::BASE
    });
    Ok(Json::obj([
        (
            "config",
            Json::obj([
                ("vocab", 12usize.into()),
                ("d_model", 8usize.into()),
                ("heads", 2usize.into()),
                ("d_ff", 16usize.into()),
                ("layers", 2usize.into()),
            ]),
        ),
        ("src", Json::from(src.to_vec())),
        ("tgt", Json::from(tgt.to_vec())),
        ("src_embedded", m(&src_emb)),
        ("memory", m(&memory)),
        ("decoder_out", m(&dec)),
        ("logits", m(&logits)),
        ("last_probs", v(&softmax::softmax(logits.row(2)))),
        ("greedy", Json::from(greedy)),
        ("base", breakdown(&base)),
        ("big", breakdown(&big)),
        ("untied_base_total", untied.total.into()),
        ("table3", Json::Arr(rows)),
    ]))
}

fn ch14() -> Json {
    let d = 512.0;
    let series: Vec<Json> = [
        8.0, 16.0, 32.0, 64.0, 128.0, 256.0, 512.0, 1024.0, 2048.0, 4096.0, 8192.0,
    ]
    .iter()
    .map(|&n| {
        Json::obj([
            ("n", n.into()),
            (
                "self_attention",
                complexity::self_attention_ops(n, d).into(),
            ),
            ("recurrent", complexity::recurrent_ops(n, d).into()),
            (
                "convolution_k3",
                complexity::convolution_ops(n, d, 3.0).into(),
            ),
            (
                "restricted_r32",
                complexity::restricted_attention_ops(n, d, 32.0).into(),
            ),
        ])
    })
    .collect();
    let layer: Vec<Json> = [50.0, 512.0, 4096.0, 32768.0]
        .iter()
        .map(|&n| {
            let (p, a, f) = complexity::encoder_layer_ops(n, d, 2048.0);
            Json::obj([
                ("n", n.into()),
                ("projections", p.into()),
                ("attention_matrix", a.into()),
                ("feed_forward", f.into()),
                ("attention_share", (a / (p + a + f)).into()),
            ])
        })
        .collect();
    Json::obj([
        (
            "n50",
            Json::obj([
                (
                    "self_attention",
                    complexity::self_attention_ops(50.0, d).into(),
                ),
                ("recurrent", complexity::recurrent_ops(50.0, d).into()),
                (
                    "convolution_k3",
                    complexity::convolution_ops(50.0, d, 3.0).into(),
                ),
                (
                    "restricted_r10",
                    complexity::restricted_attention_ops(50.0, d, 10.0).into(),
                ),
                (
                    "conv_path_dilated_k3",
                    complexity::convolution_path_length(50.0, 3.0).into(),
                ),
                ("conv_path_contiguous_k3", (50.0f64 / 3.0).into()),
            ]),
        ),
        ("series_d512", Json::Arr(series)),
        ("encoder_layer_d512", Json::Arr(layer)),
    ])
}

fn ch15() -> Res<Json> {
    let curve = |d: usize| {
        Json::Arr(
            (0..=200u64)
                .map(|i| {
                    Json::Arr(vec![
                        (i * 500).into(),
                        schedule::transformer_lr(i * 500, d, 4000).into(),
                    ])
                })
                .collect(),
        )
    };
    let at: Vec<Json> = [1u64, 100, 1000, 4000, 10000, 50000, 100000]
        .iter()
        .map(|&s| {
            Json::Arr(vec![
                s.into(),
                schedule::transformer_lr(s, 512, 4000).into(),
            ])
        })
        .collect();
    let run = |which: &str| -> Res<Json> {
        let mut p = vec![1.0, 1.0];
        let mut pts = vec![Json::Arr(vec![
            p[0].into(),
            p[1].into(),
            optim::valley(&p).into(),
        ])];
        let mut mom = optim::Momentum::new(2, 0.05, 0.9);
        let mut adam = optim::Adam::paper(2, 0.1);
        for _ in 0..40 {
            let g = optim::valley_grad(&p);
            match which {
                "sgd" => optim::sgd_step(&mut p, &g, 0.18)?,
                "momentum" => mom.step(&mut p, &g)?,
                _ => adam.step(&mut p, &g)?,
            }
            pts.push(Json::Arr(vec![
                p[0].into(),
                p[1].into(),
                optim::valley(&p).into(),
            ]));
        }
        Ok(Json::Arr(pts))
    };
    let mut p = vec![0.0, 0.0];
    let mut adam = optim::Adam::paper(2, 0.1);
    adam.step(&mut p, &[1000.0, -0.001])?;
    let targets = label_smoothing::smoothed_targets(5, 2, 0.1)?;
    let gap = (targets[2] / targets[0]).ln();
    let logit_sets: Vec<(&str, [f64; 5])> = vec![
        ("very confident", [0.0, 0.0, 10.0, 0.0, 0.0]),
        (
            "calibrated to the smoothed target",
            [0.0, 0.0, gap, 0.0, 0.0],
        ),
        ("unsure", [0.0, 0.0, 1.0, 0.0, 0.0]),
    ];
    let one_hot = label_smoothing::smoothed_targets(5, 2, 0.0)?;
    let losses: Vec<Json> = logit_sets
        .iter()
        .map(|(name, l)| -> Res<Json> {
            Ok(Json::obj([
                ("name", Json::from(*name)),
                ("logits", v(l)),
                ("p_target", softmax::softmax(l)[2].into()),
                (
                    "hard_loss",
                    softmax::cross_entropy_soft(l, &one_hot)?.into(),
                ),
                (
                    "smoothed_loss",
                    softmax::cross_entropy_soft(l, &targets)?.into(),
                ),
            ]))
        })
        .collect::<Res<_>>()?;
    Ok(Json::obj([
        ("lr_base", curve(512)),
        ("lr_big", curve(1024)),
        ("lr_at", Json::Arr(at)),
        ("peak_base", schedule::peak_lr(512, 4000).into()),
        ("peak_big", schedule::peak_lr(1024, 4000).into()),
        ("path_sgd", run("sgd")?),
        ("path_momentum", run("momentum")?),
        ("path_adam", run("adam")?),
        ("adam_first_step", v(&p)),
        ("smoothed_targets", v(&targets)),
        ("smoothed_gap", gap.into()),
        ("smoothing_losses", Json::Arr(losses)),
        ("tokens_base", (100_000.0f64 * 25_000.0).into()),
        ("tokens_big", (300_000.0f64 * 25_000.0).into()),
    ]))
}

fn tree(prefix: Vec<usize>, prob: f64, out: &mut Vec<Json>) {
    let next = decoding::toy_lm(&prefix);
    for (tok, p) in next.iter().enumerate() {
        if *p <= 0.0 {
            continue;
        }
        let mut path = prefix.clone();
        path.push(tok);
        out.push(Json::obj([
            ("path", Json::from(decoding::words(&path))),
            ("depth", path.len().into()),
            ("p", (*p).into()),
            ("cumulative", (prob * p).into()),
            ("ends", (tok == decoding::EOS).into()),
        ]));
        if tok != decoding::EOS && path.len() < 5 {
            tree(path, prob * p, out);
        }
    }
}

fn ch16() -> Json {
    let pick = |beam: usize, alpha: f64| {
        decoding::beam_search(decoding::toy_lm, beam, 6, alpha).map_or(Json::Null, |h| {
            Json::obj([
                ("words", Json::from(decoding::words(&h.tokens))),
                ("prob", h.log_prob.exp().into()),
                ("log_prob", h.log_prob.into()),
            ])
        })
    };
    let mut nodes = Vec::new();
    tree(vec![], 1.0, &mut nodes);
    let lp: Vec<Json> = (1..=10usize)
        .map(|n| {
            Json::Arr(vec![
                n.into(),
                decoding::length_penalty(n, 0.0).into(),
                decoding::length_penalty(n, 0.6).into(),
                decoding::length_penalty(n, 1.0).into(),
            ])
        })
        .collect();
    let short = decoding::Hypothesis {
        tokens: vec![1, 0],
        log_prob: -2.0,
    };
    let long = decoding::Hypothesis {
        tokens: vec![1, 2, 3, 4, 5, 0],
        log_prob: -2.6,
    };
    let flip: Vec<Json> = [0.0, 0.3, 0.6, 1.0]
        .iter()
        .map(|&a| {
            Json::Arr(vec![
                a.into(),
                decoding::normalized_score(&short, a).into(),
                decoding::normalized_score(&long, a).into(),
            ])
        })
        .collect();
    Json::obj([
        (
            "vocab",
            Json::Arr(decoding::TOY_VOCAB.iter().map(|w| Json::from(*w)).collect()),
        ),
        ("tree", Json::Arr(nodes)),
        ("greedy", pick(1, 0.0)),
        ("beam2", pick(2, 0.0)),
        ("beam4", pick(4, 0.0)),
        ("beam4_alpha06", pick(4, 0.6)),
        ("length_penalty", Json::Arr(lp)),
        ("flip", Json::Arr(flip)),
    ])
}

fn ch17() -> Json {
    let s = |t: &'static str| t.split(' ').collect::<Vec<&str>>();
    let pairs = vec![
        (s("the cat sat on the mat"), s("the cat is on the mat")),
        (s("a dog is in the garden"), s("a dog is in the garden")),
    ];
    let corpus = bleu::corpus_bleu(&pairs);
    let alone = bleu::corpus_bleu(&pairs[..1]);
    let b2j = |b: &bleu::Bleu| {
        Json::obj([
            ("precisions", v(&b.precisions)),
            ("brevity_penalty", b.brevity_penalty.into()),
            ("candidate_len", b.candidate_len.into()),
            ("reference_len", b.reference_len.into()),
            ("score", b.score.into()),
        ])
    };
    let clip = bleu::clipped_counts(
        &s("the the the the the the the"),
        &s("the cat is on the mat"),
        1,
    );
    let short = bleu::corpus_bleu(&[(s("the cat"), s("the cat is on the mat"))]);
    Json::obj([
        ("corpus", b2j(&corpus)),
        ("first_sentence_alone", b2j(&alone)),
        ("short_output", b2j(&short)),
        ("clip_matched", clip.0.into()),
        ("clip_total", clip.1.into()),
        (
            "flops_base",
            scaling::paper_training_flops(12.0, 8.0, 9.5).into(),
        ),
        (
            "flops_big",
            scaling::paper_training_flops(84.0, 8.0, 9.5).into(),
        ),
        (
            "six_nd_base",
            scaling::six_n_d(65e6, 100_000.0 * 50_000.0).into(),
        ),
        (
            "six_nd_big",
            scaling::six_n_d(213e6, 300_000.0 * 50_000.0).into(),
        ),
    ])
}

fn ch19() -> Res<Json> {
    let row = Matrix::from_rows(&[[2.0, 4.0, 6.0, 8.0]]);
    let curves: Vec<Json> = (0..=80)
        .map(|i| {
            let x = -4.0 + i as f64 * 0.1;
            Json::Arr(vec![
                x.into(),
                x.max(0.0).into(),
                modern::gelu_tanh(x).into(),
                modern::silu(x).into(),
            ])
        })
        .collect();
    let q = Matrix::from_rows(&[[0.3, -1.2, 0.8, 0.5]]);
    let k = Matrix::from_rows(&[[1.1, 0.4, -0.7, 0.9]]);
    let score = |a: usize, b: usize| -> Res<f64> {
        Ok(dot(
            modern::rope(&q, &[a], 10000.0)?.row(0),
            modern::rope(&k, &[b], 10000.0)?.row(0),
        )?)
    };
    let pairs = [(5usize, 2usize), (13, 10), (105, 102), (5, 3), (2, 5)];
    let rope_scores: Vec<Json> = pairs
        .iter()
        .map(|&(a, b)| -> Res<Json> {
            Ok(Json::Arr(vec![a.into(), b.into(), score(a, b)?.into()]))
        })
        .collect::<Res<_>>()?;
    let mut rng = SplitMix64::new(19);
    let xs = rng.matrix(2, 4, 1.0);
    let (wg, wu, wd) = (
        rng.matrix(4, 6, 0.5),
        rng.matrix(4, 6, 0.5),
        rng.matrix(6, 4, 0.5),
    );
    let d = 4096.0f64;
    Ok(Json::obj([
        ("norm_row", m(&row)),
        ("layer_norm", m(&LayerNorm::new(4).forward(&row)?)),
        ("rms_norm", m(&modern::rms_norm(&row, &[1.0; 4], 1e-5)?)),
        ("activations", Json::Arr(curves)),
        ("rope_q", m(&q)),
        ("rope_k", m(&k)),
        ("rope_scores", Json::Arr(rope_scores)),
        ("rope_q_at_42", m(&modern::rope(&q, &[42], 10000.0)?)),
        ("swiglu_x", m(&xs)),
        ("swiglu_w_gate", m(&wg)),
        ("swiglu_w_up", m(&wu)),
        ("swiglu_w_down", m(&wd)),
        ("swiglu_out", m(&modern::swiglu_ffn(&xs, &wg, &wu, &wd)?)),
        ("ffn_params_relu_d4096", (2.0 * d * 4.0 * d).into()),
        (
            "ffn_params_swiglu_d4096",
            (3.0 * d * (8.0 / 3.0) * d).into(),
        ),
    ]))
}

fn ch20() -> Json {
    let models: Vec<(&str, f64, f64)> = vec![
        ("Transformer base (2017)", 65e6, 100_000.0 * 50_000.0),
        ("GPT-3 (2020)", 175e9, 300e9),
        ("Chinchilla (2022)", 70e9, 1.4e12),
        ("Llama 2 70B (2023)", 70e9, 2e12),
    ];
    let rows: Vec<Json> = models
        .iter()
        .map(|(n, p, t)| {
            Json::obj([
                ("model", Json::from(*n)),
                ("params", (*p).into()),
                ("tokens", (*t).into()),
                ("flops", scaling::six_n_d(*p, *t).into()),
                ("tokens_per_param", (t / p).into()),
            ])
        })
        .collect();
    let splits: Vec<Json> = [1e21, 1e23, 1e25]
        .iter()
        .map(|&c| {
            let (n, d) = scaling::chinchilla_split(c);
            Json::obj([
                ("compute", c.into()),
                ("params", n.into()),
                ("tokens", d.into()),
            ])
        })
        .collect();
    let (total, active) = scaling::moe_params(1e9, 5e9, 8.0, 2.0);
    Json::obj([
        ("models", Json::Arr(rows)),
        ("chinchilla_splits", Json::Arr(splits)),
        ("moe_total", total.into()),
        ("moe_active", active.into()),
        (
            "gpt3_over_base",
            (scaling::six_n_d(175e9, 300e9) / scaling::six_n_d(65e6, 5e9)).into(),
        ),
    ])
}

fn ch21() -> Res<Json> {
    let mut rng = SplitMix64::new(21);
    let (wq, wk, wv) = (
        rng.matrix(4, 4, 0.8),
        rng.matrix(4, 4, 0.8),
        rng.matrix(4, 4, 0.8),
    );
    let x = rng.matrix(5, 4, 1.0);
    let full = kv_cache::causal_self_attention(&x, &wq, &wk, &wv)?;
    let mut cache = kv_cache::KvCache::default();
    let mut rows = Vec::new();
    for t in 0..5 {
        rows.push(kv_cache::attend_next(
            &x.slice_rows(t, t + 1)?,
            &wq,
            &wk,
            &wv,
            &mut cache,
        )?);
    }
    let cached = Matrix::vconcat(&rows)?;
    let gib = 1024.0f64.powi(3);
    let kv: Vec<Json> = [4096.0, 32768.0, 131072.0]
        .iter()
        .map(|&t| {
            Json::obj([
                ("tokens", t.into()),
                (
                    "mha_32_heads_gib",
                    (kv_cache::kv_cache_bytes(32.0, 32.0, 128.0, t, 2.0) / gib).into(),
                ),
                (
                    "gqa_8_heads_gib",
                    (kv_cache::kv_cache_bytes(32.0, 8.0, 128.0, t, 2.0) / gib).into(),
                ),
                (
                    "mqa_1_head_gib",
                    (kv_cache::kv_cache_bytes(32.0, 1.0, 128.0, t, 2.0) / gib).into(),
                ),
            ])
        })
        .collect();
    let cost: Vec<Json> = [100u64, 1000, 10000]
        .iter()
        .map(|&n| {
            let (a, b) = kv_cache::kv_projection_cost(n, 4096);
            Json::obj([
                ("n", n.into()),
                ("without_cache", (a as f64).into()),
                ("with_cache", (b as f64).into()),
            ])
        })
        .collect();
    let scores_bytes: Vec<Json> = [4096.0f64, 32768.0, 131072.0]
        .iter()
        .map(|&n| Json::Arr(vec![n.into(), (n * n * 32.0 * 2.0 / gib).into()]))
        .collect();
    let logits = [2.0, 1.0, 0.5, 0.2, -1.0];
    let base = softmax::softmax(&logits);
    let temps: Vec<Json> = [0.5, 1.0, 1.5]
        .iter()
        .map(|&t| -> Res<Json> {
            Ok(Json::obj([
                ("t", t.into()),
                ("p", v(&softmax::softmax_with_temperature(&logits, t)?)),
            ]))
        })
        .collect::<Res<_>>()?;
    Ok(Json::obj([
        ("x", m(&x)),
        ("w_q", m(&wq)),
        ("w_k", m(&wk)),
        ("w_v", m(&wv)),
        ("full", m(&full)),
        ("cached", m(&cached)),
        ("max_diff", cached.max_abs_diff(&full)?.into()),
        ("kv_cache_gib", Json::Arr(kv)),
        ("projection_cost_d4096", Json::Arr(cost)),
        (
            "attention_matrix_gib_32_heads_fp16",
            Json::Arr(scores_bytes),
        ),
        ("logits", v(&logits)),
        ("probs", v(&base)),
        ("temperatures", Json::Arr(temps)),
        ("top_k2", v(&sampling::top_k(&base, 2))),
        ("top_p08", v(&sampling::top_p(&base, 0.8))),
        (
            "samples",
            Json::Arr(
                [0.3, 0.7, 0.95]
                    .iter()
                    .map(|&u| Json::Arr(vec![u.into(), sampling::sample_index(&base, u).into()]))
                    .collect(),
            ),
        ),
    ]))
}

fn export_model() -> Res<Json> {
    let model = Transformer::random(tiny_config(), 2017)?;
    let mha = |a: &MultiHeadAttention| {
        let (q, k, vv, o) = a.weights();
        Json::obj([("w_q", m(q)), ("w_k", m(k)), ("w_v", m(vv)), ("w_o", m(o))])
    };
    let ffn = |f: &FeedForward| {
        let (w1, b1, w2, b2) = f.weights();
        Json::obj([("w1", m(w1)), ("b1", v(b1)), ("w2", m(w2)), ("b2", v(b2))])
    };
    let enc: Vec<Json> = model
        .encoder_layers()
        .iter()
        .map(|l| Json::obj([("self_attn", mha(&l.self_attn)), ("ffn", ffn(&l.ffn))]))
        .collect();
    let dec: Vec<Json> = model
        .decoder_layers()
        .iter()
        .map(|l| {
            Json::obj([
                ("self_attn", mha(&l.self_attn)),
                ("cross_attn", mha(&l.cross_attn)),
                ("ffn", ffn(&l.ffn)),
            ])
        })
        .collect();
    let c = model.config();
    Ok(Json::obj([
        (
            "config",
            Json::obj([
                ("vocab", c.vocab.into()),
                ("d_model", c.d_model.into()),
                ("heads", c.heads.into()),
                ("d_ff", c.d_ff.into()),
                ("layers", c.layers.into()),
                ("max_len", c.max_len.into()),
                ("layer_norm_eps", 1e-5.into()),
            ]),
        ),
        ("embedding", m(model.embedding())),
        ("encoder", Json::Arr(enc)),
        ("decoder", Json::Arr(dec)),
    ]))
}

/// Writes atomically: a crash mid-write never leaves a half-written file behind.
fn write_atomic(path: &Path, text: &str) -> Res<()> {
    let tmp = path.with_extension("json.tmp");
    std::fs::write(&tmp, text).map_err(|e| format!("writing {}: {e}", tmp.display()))?;
    std::fs::rename(&tmp, path)
        .map_err(|e| format!("renaming {} to {}: {e}", tmp.display(), path.display()))?;
    Ok(())
}

fn main() -> Res<()> {
    let out_dir = PathBuf::from(
        std::env::args()
            .nth(1)
            .unwrap_or_else(|| "../../raw".to_string()),
    );
    std::fs::create_dir_all(&out_dir)
        .map_err(|e| format!("creating {}: {e}", out_dir.display()))?;
    let (ch07, ch08) = ch07_08()?;
    let numbers = Json::obj([
        (
            "generated_by",
            Json::from("code/rust: cargo run --release --bin numbers"),
        ),
        ("ch01", ch01()),
        ("ch02", ch02()?),
        ("ch03", ch03()?),
        ("ch04", ch04()?),
        ("ch05", ch05()?),
        ("ch06", ch06()?),
        ("ch07", ch07),
        ("ch08", ch08),
        ("ch09", ch09()?),
        ("ch10", ch10()?),
        ("ch11", ch11()?),
        ("ch12", ch12()?),
        ("ch13", ch13()?),
        ("ch14", ch14()),
        ("ch15", ch15()?),
        ("ch16", ch16()),
        ("ch17", ch17()),
        ("ch19", ch19()?),
        ("ch20", ch20()),
        ("ch21", ch21()?),
    ]);
    write_atomic(&out_dir.join("numbers.json"), &numbers.render())?;
    write_atomic(&out_dir.join("tiny_model.json"), &export_model()?.render())?;
    println!(
        "wrote {} and {}",
        out_dir.join("numbers.json").display(),
        out_dir.join("tiny_model.json").display()
    );
    Ok(())
}
