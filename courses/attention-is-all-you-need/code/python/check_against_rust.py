"""Cross-checks the Rust crate against PyTorch, number by number.

Run from this folder after `cargo run --release --bin numbers -- ../../raw` in code/rust:

    ..\\..\\.venv\\Scripts\\python.exe check_against_rust.py      (Windows)
    ../../.venv/bin/python check_against_rust.py                (Linux, macOS)

Every check compares a value the Rust code wrote to raw/numbers.json with the same value
computed here, by our PyTorch code and, where one exists, by a PyTorch built-in.
"""

import json
import math
import sys
from pathlib import Path

import torch
import torch.nn.functional as F

from attention_course import attention as att
from attention_course import basics, bleu, decoding, layers, learning, modern, rnn, scaling, training
from attention_course import tokenize_bpe as bpe
from attention_course import transformer as tf

RAW = Path(__file__).resolve().parents[2] / "raw"
N = json.loads((RAW / "numbers.json").read_text(encoding="utf-8"))
MODEL = json.loads((RAW / "tiny_model.json").read_text(encoding="utf-8"))
results: list[tuple[str, float, bool]] = []


def T(x):
    return torch.tensor(x)


def check(name: str, ours, rust, tol: float = 1e-9) -> None:
    a = torch.as_tensor(ours, dtype=torch.float64)
    b = torch.as_tensor(rust, dtype=torch.float64)
    diff = (a - b).abs().max().item() if a.numel() else 0.0
    ok = a.shape == b.shape and diff <= tol
    results.append((name, diff, ok))


def check_equal(name: str, ours, rust) -> None:
    results.append((name, 0.0 if ours == rust else math.inf, ours == rust))


# ch01: BPE
merges = bpe.learn_merges(bpe.TOY_CORPUS, 10)
check_equal("ch01 BPE merges", [f"{a} {b}" for a, b in merges], N["ch01"]["merges"])
check_equal("ch01 BPE tokenize", {w: bpe.tokenize(w, merges) for w in N["ch01"]["tokenized"]}, N["ch01"]["tokenized"])
# Recount every training round independently from the words Rust reports for the round before it.
words_before = [(bpe.split_word(w), f) for w, f in bpe.TOY_CORPUS]
for k, rnd in enumerate(N["ch01"]["rounds"], 1):
    counts = {}
    for symbols, freq in words_before:
        for pair in zip(symbols, symbols[1:]):
            counts[pair] = counts.get(pair, 0) + freq
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[: len(rnd["top"])]
    check_equal(f"ch01 BPE round {k} pair counts", [[f"{a} {b}", n] for (a, b), n in top], rnd["top"])
    words_before = [(s, f) for s, f in rnd["words"]]

# ch02: dot, cosine, matmul
check("ch02 dot 123.456", basics.dot, N["ch02"]["dot_123_456"])
check("ch02 matmul", basics.C, N["ch02"]["matmul_ab"])
for p in N["ch02"]["pairs"]:
    va = T(next(x["v"] for x in N["ch02"]["vectors"] if x["name"] == p["a"]))
    vb = T(next(x["v"] for x in N["ch02"]["vectors"] if x["name"] == p["b"]))
    check(f"ch02 cosine {p['a']}/{p['b']}", F.cosine_similarity(va, vb, dim=0), p["cosine"])

# ch03: learning, autograd versus hand-written backprop
w, b = learning.line_fit(2000)
check("ch03 line fit w after 2000 steps", w, 2.0, 1e-6)
c3 = N["ch03"]
for row in c3["lr_compare"]:
    # The same fit in float64 with this learning rate; the loss is measured before each step, as in Rust.
    xs, ys = T(c3["line_xs"]), T(c3["line_ys"])
    lw, lb, got = 0.0, 0.0, []
    for _ in range(len(row["losses"])):
        err = lw * xs + lb - ys
        got.append((err ** 2).mean().item())
        lw, lb = lw - row["lr"] * (2 * err * xs).mean().item(), lb - row["lr"] * (2 * err).mean().item()
    check(f"ch03 line fit losses with learning rate {row['lr']}", got, [l for _, l in row["losses"]], 1e-9)
net = learning.TinyMlp(c3["xor_init_w1"], c3["xor_init_b1"], c3["xor_init_w2"], c3["xor_init_b2"])
x, y = T(c3["xor_x"]), T(c3["xor_y"])
loss, net = learning.xor_gradients(net, x, y)
check("ch03 XOR initial loss", loss, c3["xor_init_loss"])
check("ch03 dL/dW1: Rust backprop vs autograd", net.hidden.weight.grad.T, c3["xor_grad_w1"])
check("ch03 dL/db1: Rust backprop vs autograd", net.hidden.bias.grad, c3["xor_grad_b1"])
check("ch03 dL/dW2: Rust backprop vs autograd", net.out.weight.grad.T, c3["xor_grad_w2"])
check("ch03 dL/db2: Rust backprop vs autograd", net.out.bias.grad[0], c3["xor_grad_b2"])
net = learning.train_xor(learning.TinyMlp(c3["xor_init_w1"], c3["xor_init_b1"], c3["xor_init_w2"], c3["xor_init_b2"]), x, y)
with torch.no_grad():
    check("ch03 XOR predictions after 3000 SGD steps", net(x), c3["xor_final_preds"], 1e-8)

# ch04: softmax family
c4 = N["ch04"]
check("ch04 softmax", basics.softmax(T(c4["logits"])), c4["softmax"])
check("ch04 softmax vs torch.softmax", torch.softmax(T(c4["logits"]), -1), c4["softmax"])
check("ch04 stable softmax of 1000s", basics.softmax(T(c4["big"])), c4["stable_big"])
check_equal("ch04 naive softmax overflows to NaN", [str(v) for v in basics.softmax_naive(T(c4["big"])).tolist()], ["nan"] * 3)
check("ch04 cross-entropy target 0", basics.cross_entropy(T(c4["logits"]), 0), c4["ce_target0"])
check("ch04 cross-entropy vs F.cross_entropy", F.cross_entropy(T([c4["logits"]]), T([2])), c4["ce_target2"])
for row in c4["by_temperature"]:
    check(f"ch04 temperature {row['t']}", torch.softmax(T(c4["logits"]) / row["t"], -1), row["p"])

# ch05: embeddings
c5 = N["ch05"]
check("ch05 one-hot @ table == lookup", basics.same_row, c5["lookup_5"][0])
check("ch05 nn.Embedding lookup", basics.rows[0], c5["lookup_5"][0])
word, cosv = basics.nearest(T(c5["analogy"]), {"king", "man", "woman"})
check_equal("ch05 king - man + woman", word, c5["analogy_nearest"])
check("ch05 analogy cosine", cosv, c5["analogy_cosine"])
check("ch05 tied logits", T(c5["tied_h"]) @ T(c5["table"]).T, c5["tied_logits"])

# ch06: RNN
c6 = N["ch06"]
args6 = (T(c6["rnn_x"]), T(c6["rnn_w_x"]), T(c6["rnn_w_h"]), T(c6["rnn_b"]))
check("ch06 RNN by hand", rnn.rnn_forward(*args6), c6["rnn_states"])
check("ch06 RNN vs torch.nn.RNN", rnn.rnn_builtin(*args6), c6["rnn_states"])
for steps, g in c6["vanish_w09"]:
    check(f"ch06 vanishing gradient, {steps} steps (autograd)", rnn.gradient_through_time(0.9, 0.5, steps), g, 1e-12)
check("ch06 additive scores", att.additive_scores(att.q, att.k, T(c6["additive_w_q"]), T(c6["additive_w_k"]), T(c6["additive_v"])), c6["additive_scores"])

# ch07-08: attention
c7, c8 = N["ch07"], N["ch08"]
check("ch07 Q = X W_Q", att.q, c7["q"])
check("ch07 raw scores Q K^T", att.q @ att.k.T, c7["raw_scores"])
out, wts = att.attention(att.q, att.k, att.v)
check("ch08 attention weights", wts, c8["weights"])
check("ch08 attention output", out, c8["output"])
check("ch08 vs F.scaled_dot_product_attention", F.scaled_dot_product_attention(att.q, att.k, att.v), c8["output"])

# ch09: multi-head
c9 = N["ch09"]
x3 = att.x
wq9, wk9, wv9 = T(c9["w_q"]), T(c9["w_k"]), T(c9["w_v"])
mh_out, mh_w = att.multi_head(x3, x3, wq9, wk9, wv9, torch.eye(4), heads=2)
check("ch09 multi-head output", mh_out, c9["output"])
check("ch09 head 1 weights", mh_w[0], c9["head1_weights"])
check("ch09 head 2 weights", mh_w[1], c9["head2_weights"])
bi_out, bi_w = att.multi_head_builtin(x3, x3, wq9, wk9, wv9, torch.eye(4), heads=2)
check("ch09 vs torch.nn.MultiheadAttention", bi_out, c9["output"])
check("ch09 head 2 weights vs torch.nn.MultiheadAttention", bi_w[1], c9["head2_weights"])

# ch10: masks
c10 = N["ch10"]
x4 = T(c10["x"])
q4, k4, v4 = x4 @ att.w_q, x4 @ att.w_k, x4 @ att.w_v
check("ch10 causal mask", att.causal_mask(4).to(torch.float64), c10["causal"])
check("ch10 causal weights", att.attention(q4, k4, v4, att.causal_mask(4))[1], c10["weights_causal"])
check("ch10 padding weights", att.attention(q4, k4, v4, att.padding_mask(4, 4, 3))[1], c10["weights_padding"])
check("ch10 causal + padding weights", att.attention(q4, k4, v4, att.causal_mask(4) & att.padding_mask(4, 4, 3))[1], c10["weights_both"])
check("ch10 causal vs F.sdpa(is_causal=True)", F.scaled_dot_product_attention(q4, k4, v4, is_causal=True), att.attention(q4, k4, v4, att.causal_mask(4))[0])

# ch11: layer norm, add & norm
c11 = N["ch11"]
rows = T(c11["ln_rows"])
check("ch11 layer norm", layers.layer_norm(rows, torch.ones(4), torch.zeros(4)), c11["ln_out"])
check("ch11 layer norm vs torch.nn.LayerNorm", torch.nn.LayerNorm(4)(rows).detach(), c11["ln_out"])
ffn = layers.FeedForward(1, 2).double()
with torch.no_grad():  # nn.Linear stores W transposed: weight is (out, in)
    ffn.linear1.weight.copy_(T(c11["ffn_w1"]).T)
    ffn.linear1.bias.copy_(T(c11["ffn_b1"]))
    ffn.linear2.weight.copy_(T(c11["ffn_w2"]).T)
    ffn.linear2.bias.copy_(T(c11["ffn_b2"]))
    check("ch11 FFN miniature with the exported weights", ffn(T(c11["ffn_in"])), c11["ffn_out"])
check("ch11 add & norm", layers.layer_norm(T(c11["addnorm_x"]) + T(c11["addnorm_sub"]), torch.ones(4), torch.zeros(4)), c11["addnorm_out"])
drop = torch.nn.Dropout(0.1)
drop.train()
torch.manual_seed(0)
check("ch11 dropout keeps the mean (100k samples, statistical)", drop(torch.ones(100_000)).mean(), 1.0, 0.01)

# ch12: positional encoding
c12 = N["ch12"]
check("ch12 PE 6 x 8", layers.sinusoidal(6, 8), c12["pe_6x8"], 1e-12)
check("ch12 PE heat map 64 x 32", layers.sinusoidal(64, 32), c12["heat_64x32"], 1e-12)
check("ch12 shift operator M_5", layers.shift_operator(5, 8), c12["shift_m5_d8"], 1e-12)
pe20 = layers.sinusoidal(20, 8)
check("ch12 PE[3] @ M_5 == PE[8]", pe20[3] @ layers.shift_operator(5, 8), pe20[8], 1e-12)

# ch13: the whole model, three ways
c13 = N["ch13"]
check("ch13 logits: hand-written PyTorch vs Rust", tf.forward_by_hand(MODEL, c13["src"], c13["tgt"]), c13["logits"])
check("ch13 logits: torch.nn.Transformer layers vs Rust", tf.forward_builtin(MODEL, c13["src"], c13["tgt"]), c13["logits"])
check("ch13 base parameter count", tf.count_params(), c13["base"]["total"], 0)
check("ch13 big parameter count", tf.count_params(d_model=1024, d_ff=4096, heads=16), c13["big"]["total"], 0)

# ch14, ch17, ch20: arithmetic
check("ch14 n=50 self-attention ops", scaling.self_attention_ops(50, 512), N["ch14"]["n50"]["self_attention"], 0)
check("ch17 base FLOPs (Table 2)", scaling.paper_training_flops(12, 8, 9.5), N["ch17"]["flops_base"], 1e3)
check("ch17 6ND base", scaling.six_n_d(65e6, 5e9), N["ch17"]["six_nd_base"], 1e3)
check("ch20 Chinchilla split 1e23", scaling.chinchilla_split(1e23)[0], N["ch20"]["chinchilla_splits"][1]["params"], 1e-3)

# ch15: training
c15 = N["ch15"]
check("ch15 learning-rate schedule, 201 steps 0..100k",
      [training.transformer_lr(step) for step, _ in c15["lr_base"]], [lr for _, lr in c15["lr_base"]], 1e-15)
for name in ["sgd", "momentum", "adam"]:
    check(f"ch15 {name} path vs torch.optim", training.run_optimizer(name), [p[:2] for p in c15[f"path_{name}"]], 1e-12)
check("ch15 smoothed targets", training.smoothed_targets(5, 2, 0.1), c15["smoothed_targets"])
for row in c15["smoothing_losses"]:
    check(f"ch15 smoothed loss vs CrossEntropyLoss(label_smoothing): {row['name']}", training.smoothed_loss(T(row["logits"]), 2, 0.1), row["smoothed_loss"])

# ch16: decoding
c16 = N["ch16"]
for key, beam, alpha in [("greedy", 1, 0.0), ("beam2", 2, 0.0), ("beam4", 4, 0.0), ("beam4_alpha06", 4, 0.6)]:
    tokens, lp = decoding.beam_search(decoding.toy_lm, beam, 6, alpha)
    check_equal(f"ch16 {key} words", decoding.words(tokens), c16[key]["words"])
    check(f"ch16 {key} log-prob", lp, c16[key]["log_prob"], 1e-12)

# ch17: BLEU
s = str.split
score, precisions, bp = bleu.corpus_bleu([(s("the cat sat on the mat"), s("the cat is on the mat")), (s("a dog is in the garden"), s("a dog is in the garden"))])
check("ch17 corpus BLEU", score, N["ch17"]["corpus"]["score"], 1e-12)
check("ch17 precisions", precisions, N["ch17"]["corpus"]["precisions"], 1e-12)

# ch19: modern blocks
c19 = N["ch19"]
row = T(c19["norm_row"])
check("ch19 RMSNorm", modern.rms_norm(row, torch.ones(4)), c19["rms_norm"])
check("ch19 RMSNorm vs F.rms_norm", F.rms_norm(row, (4,), torch.ones(4), 1e-5), c19["rms_norm"])
xs = T([a[0] for a in c19["activations"]])
check("ch19 GELU (tanh)", modern.gelu(xs), [a[2] for a in c19["activations"]], 1e-12)
check("ch19 SiLU", modern.silu(xs), [a[3] for a in c19["activations"]], 1e-12)
check("ch19 SwiGLU", modern.swiglu_ffn(T(c19["swiglu_x"]), T(c19["swiglu_w_gate"]), T(c19["swiglu_w_up"]), T(c19["swiglu_w_down"])), c19["swiglu_out"])
for m_, n_, sc in c19["rope_scores"]:
    qr = modern.rope(T(c19["rope_q"]), [m_])
    kr = modern.rope(T(c19["rope_k"]), [n_])
    check(f"ch19 RoPE score q@{m_} k@{n_}", (qr @ kr.T)[0, 0], sc, 1e-12)

# ch21: KV cache and sampling
c21 = N["ch21"]
args21 = (T(c21["x"]), T(c21["w_q"]), T(c21["w_k"]), T(c21["w_v"]))
check("ch21 full causal attention", modern.causal_self_attention(*args21), c21["full"])
check("ch21 cached generation == full", modern.generate_with_cache(*args21), c21["full"], 1e-12)
probs = torch.softmax(T(c21["logits"]), -1)
check("ch21 top-k 2", modern.top_k(probs, 2), c21["top_k2"])
check("ch21 top-p 0.8", modern.top_p(probs, 0.8), c21["top_p08"])
check("ch21 KV cache GiB (MHA, 4096 tokens)", modern.kv_cache_bytes(32, 32, 128, 4096, 2) / 2**30, c21["kv_cache_gib"][0]["mha_32_heads_gib"], 0)

failed = [r for r in results if not r[2]]
width = max(len(r[0]) for r in results)
for name, diff, ok in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}  max diff {diff:.2e}")
print(f"\n{len(results) - len(failed)} of {len(results)} checks passed; torch {torch.__version__}")
sys.exit(1 if failed else 0)
