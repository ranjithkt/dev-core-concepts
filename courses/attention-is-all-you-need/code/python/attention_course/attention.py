"""Attention in PyTorch (chapters 07 to 10): scaled dot-product, masks, multi-head."""

import math

import torch
import torch.nn.functional as F

# ANCHOR: running_example
x = torch.tensor([
    [1.0, 0.0, 1.0, 0.0],  # the
    [0.0, 2.0, 0.0, 1.0],  # cat
    [1.0, 1.0, 1.0, 1.0],  # sat
])
w_q = torch.tensor([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.0, 1.0]])
w_k = torch.tensor([[0.0, 1.0], [1.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
w_v = torch.tensor([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.0, 0.0]])
q, k, v = x @ w_q, x @ w_k, x @ w_v
# ANCHOR_END: running_example


# ANCHOR: scaled_dot_product_attention
def attention(q, k, v, mask=None):
    """softmax(Q K^T / sqrt(d_k)) V  (paper, equation 1). mask: True = allowed."""
    d_k = q.shape[-1]
    scores = q @ k.transpose(-2, -1) / math.sqrt(d_k)
    if mask is not None:
        scores = scores.masked_fill(~mask, float("-inf"))
    weights = torch.softmax(scores, dim=-1)
    return weights @ v, weights


# The built-in (fused, memory-efficient kernels on GPU) computes the same output:
# F.scaled_dot_product_attention(q, k, v, attn_mask=mask)  or  is_causal=True
# ANCHOR_END: scaled_dot_product_attention


# ANCHOR: masks
def causal_mask(n: int) -> torch.Tensor:
    """Lower-triangular True: position i may look at 0..=i."""
    return torch.tril(torch.ones(n, n, dtype=torch.bool))


def padding_mask(n_queries: int, n_keys: int, valid: int) -> torch.Tensor:
    return (torch.arange(n_keys) < valid).expand(n_queries, n_keys)
# ANCHOR_END: masks


def additive_scores(q, k, w_q, w_k, v_a):
    """Bahdanau attention: v^T tanh(q W_q + k W_k) for every (query, key) pair."""
    return torch.tanh((q @ w_q)[:, None, :] + (k @ w_k)[None, :, :]) @ v_a


# ANCHOR: multi_head
def multi_head(x_q, x_kv, w_q, w_k, w_v, w_o, heads, mask=None):
    """MultiHead(Q, K, V) = Concat(head_1..head_h) W_O, with one big matmul per projection.

    view + transpose turn (n, h * d_k) into (h, n, d_k): every head becomes a batch entry,
    so all heads run in parallel in one attention call. No Python loop over heads.
    """
    n_q, n_kv = x_q.shape[0], x_kv.shape[0]
    d_k, d_v = w_q.shape[1] // heads, w_v.shape[1] // heads
    q = (x_q @ w_q).view(n_q, heads, d_k).transpose(0, 1)  # (h, n_q, d_k)
    k = (x_kv @ w_k).view(n_kv, heads, d_k).transpose(0, 1)  # (h, n_kv, d_k)
    v = (x_kv @ w_v).view(n_kv, heads, d_v).transpose(0, 1)  # (h, n_kv, d_v)
    out, weights = attention(q, k, v, mask)  # (h, n_q, d_v), (h, n_q, n_kv)
    concat = out.transpose(0, 1).reshape(n_q, heads * d_v)  # Concat(head_1, ..., head_h)
    return concat @ w_o, weights
# ANCHOR_END: multi_head


# ANCHOR: multi_head_builtin
def multi_head_builtin(x_q, x_kv, w_q, w_k, w_v, w_o, heads):
    """torch.nn.MultiheadAttention loaded with our weights (it stores them transposed)."""
    d_model = w_q.shape[0]
    mha = torch.nn.MultiheadAttention(d_model, heads, bias=False, batch_first=True)
    with torch.no_grad():
        mha.in_proj_weight.copy_(torch.cat([w_q.T, w_k.T, w_v.T]))
        mha.out_proj.weight.copy_(w_o.T)
    out, avg_weights = mha(x_q[None], x_kv[None], x_kv[None], average_attn_weights=False)
    return out[0], avg_weights[0]
# ANCHOR_END: multi_head_builtin
