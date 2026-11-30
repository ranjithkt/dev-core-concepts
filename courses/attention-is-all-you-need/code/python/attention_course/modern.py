"""Post-2017 pieces (chapter 19) and inference tricks (chapter 21)."""

import math

import torch
import torch.nn.functional as F

from .attention import attention, causal_mask


# ANCHOR: rms_norm
def rms_norm(x, gamma, eps=1e-5):
    """Built-in since PyTorch 2.4: F.rms_norm(x, (d,), gamma, eps) or torch.nn.RMSNorm(d)."""
    return x / torch.sqrt((x * x).mean(dim=-1, keepdim=True) + eps) * gamma
# ANCHOR_END: rms_norm


# ANCHOR: activations
relu = F.relu
gelu = lambda x: F.gelu(x, approximate="tanh")  # BERT, GPT-2
silu = F.silu  # x * sigmoid(x), a.k.a. swish; inside SwiGLU (LLaMA and friends)
# ANCHOR_END: activations


# ANCHOR: swiglu
def swiglu_ffn(x, w_gate, w_up, w_down):
    return (F.silu(x @ w_gate) * (x @ w_up)) @ w_down
# ANCHOR_END: swiglu


# ANCHOR: rope
def rope(x, positions, base=10000.0):
    """Rotate each (x_2i, x_2i+1) pair by pos * base^(-2i/d) (interleaved convention)."""
    d = x.shape[-1]
    i = torch.arange(0, d, 2)
    theta = torch.tensor(positions)[:, None] * base ** (-i / d)  # (n, d/2)
    cos, sin = torch.cos(theta), torch.sin(theta)
    a, b = x[..., 0::2], x[..., 1::2]
    out = torch.empty_like(x)
    out[..., 0::2] = a * cos - b * sin
    out[..., 1::2] = a * sin + b * cos
    return out
# ANCHOR_END: rope


def causal_self_attention(x, w_q, w_k, w_v):
    return attention(x @ w_q, x @ w_k, x @ w_v, causal_mask(x.shape[0]))[0]


# ANCHOR: kv_cache
def generate_with_cache(x, w_q, w_k, w_v):
    """One token at a time: project only the newest token, append its K and V to the cache."""
    k_cache = torch.empty(0, w_k.shape[1])
    v_cache = torch.empty(0, w_v.shape[1])
    outputs = []
    for t in range(x.shape[0]):
        x_t = x[t : t + 1]
        k_cache = torch.cat([k_cache, x_t @ w_k])  # grows by one row per token
        v_cache = torch.cat([v_cache, x_t @ w_v])
        out, _ = attention(x_t @ w_q, k_cache, v_cache)  # no mask: the cache is the past
        outputs.append(out)
    return torch.cat(outputs)
# ANCHOR_END: kv_cache


# ANCHOR: sampling
def top_k(probs, k):
    kept = torch.zeros_like(probs)
    idx = torch.topk(probs, k).indices
    kept[idx] = probs[idx]
    return kept / kept.sum()


def top_p(probs, p):
    sorted_p, idx = torch.sort(probs, descending=True, stable=True)
    keep = torch.cumsum(sorted_p, 0) - sorted_p < p  # keep while the mass *before* is < p
    kept = torch.zeros_like(probs)
    kept[idx[keep]] = probs[idx[keep]]
    return kept / kept.sum()


# In a generation loop: probs = torch.softmax(logits / temperature, -1)
#                       next_token = torch.multinomial(top_p(probs, 0.9), 1)
# ANCHOR_END: sampling


def kv_cache_bytes(layers, kv_heads, head_dim, tokens, bytes_per_value):
    return 2 * layers * kv_heads * head_dim * tokens * bytes_per_value
