"""Feed-forward, LayerNorm, dropout (chapter 11) and positional encoding (chapter 12)."""

import math

import torch
import torch.nn.functional as F


# ANCHOR: ffn
class FeedForward(torch.nn.Module):
    """FFN(x) = max(0, x W1 + b1) W2 + b2, applied to every position independently."""

    def __init__(self, d_model: int = 512, d_ff: int = 2048):
        super().__init__()
        self.linear1 = torch.nn.Linear(d_model, d_ff)  # expand 512 -> 2048
        self.linear2 = torch.nn.Linear(d_ff, d_model)  # shrink back 2048 -> 512

    def forward(self, x):  # x: (n, d_model); each row is processed on its own
        return self.linear2(F.relu(self.linear1(x)))
# ANCHOR_END: ffn


# ANCHOR: layer_norm
def layer_norm(x, gamma, beta, eps=1e-5):
    """Per row: subtract the mean, divide by the standard deviation, scale and shift.
    Built-in: torch.nn.LayerNorm(d_model) or F.layer_norm(x, (d_model,), gamma, beta, eps)."""
    mean = x.mean(dim=-1, keepdim=True)
    var = x.var(dim=-1, keepdim=True, unbiased=False)  # divide by d, not d - 1
    return (x - mean) / torch.sqrt(var + eps) * gamma + beta
# ANCHOR_END: layer_norm


# ANCHOR: add_and_norm
def add_and_norm(x, sublayer, norm):
    """The paper's wrapper around every sub-layer: LayerNorm(x + Sublayer(x))."""
    return norm(x + sublayer(x))
# ANCHOR_END: add_and_norm


# ANCHOR: dropout
drop = torch.nn.Dropout(p=0.1)  # zeroes 10% of entries, scales the rest by 1/0.9
drop.train()  # active while training...
drop.eval()  # ...and a no-op at inference time
# ANCHOR_END: dropout


# ANCHOR: sinusoidal
def sinusoidal(max_len: int, d_model: int) -> torch.Tensor:
    """PE(pos, 2i) = sin(pos / 10000^(2i/d)), PE(pos, 2i+1) = cos(pos / 10000^(2i/d))."""
    pos = torch.arange(max_len)[:, None]  # (max_len, 1)
    i = torch.arange(0, d_model, 2)  # 0, 2, 4, ...: the "2i" of the formula
    freq = torch.exp(-math.log(10000.0) * i / d_model)  # 1 / 10000^(2i/d), done in log space
    pe = torch.zeros(max_len, d_model)
    pe[:, 0::2] = torch.sin(pos * freq)  # even columns
    pe[:, 1::2] = torch.cos(pos * freq)  # odd columns
    return pe
# ANCHOR_END: sinusoidal


def shift_operator(k: int, d_model: int) -> torch.Tensor:
    """M_k with PE[pos + k] = PE[pos] @ M_k (block-diagonal 2x2 rotations)."""
    m = torch.zeros(d_model, d_model)
    for i in range(d_model // 2):
        theta = torch.tensor(k / 10000.0 ** (2 * i / d_model))
        s, c = 2 * i, 2 * i + 1
        m[s, s], m[c, s] = torch.cos(theta), torch.sin(theta)
        m[s, c], m[c, c] = -torch.sin(theta), torch.cos(theta)
    return m
