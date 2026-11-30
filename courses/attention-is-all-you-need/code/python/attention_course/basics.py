"""Vectors, matrices, softmax, cross-entropy and embeddings in PyTorch (chapters 02, 04, 05)."""

import math

import torch
import torch.nn.functional as F

# ANCHOR: dot
a = torch.tensor([1.0, 2.0, 3.0])
b = torch.tensor([4.0, 5.0, 6.0])
dot = a @ b  # same as torch.dot(a, b): 1*4 + 2*5 + 3*6 = 32
cos = F.cosine_similarity(a, b, dim=0)  # dot of the two vectors scaled to length 1
# ANCHOR_END: dot

# ANCHOR: matmul
A = torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])  # 2 x 3
B = torch.tensor([[7.0, 8.0], [9.0, 10.0], [11.0, 12.0]])  # 3 x 2
C = A @ B  # 2 x 2; torch.zeros(3, 4) @ torch.zeros(2, 2) raises a RuntimeError
# ANCHOR_END: matmul


def softmax_naive(x: torch.Tensor) -> torch.Tensor:
    e = torch.exp(x)
    return e / e.sum(dim=-1, keepdim=True)


# ANCHOR: softmax
def softmax(x: torch.Tensor) -> torch.Tensor:
    """Stable softmax over the last dimension; torch.softmax(x, dim=-1) does the same."""
    shifted = x - x.max(dim=-1, keepdim=True).values
    e = torch.exp(shifted)
    return e / e.sum(dim=-1, keepdim=True)
# ANCHOR_END: softmax


# ANCHOR: cross_entropy
def cross_entropy(logits: torch.Tensor, target: int) -> torch.Tensor:
    """-log p(correct). Built-in: F.cross_entropy(logits[None], torch.tensor([target]))."""
    return -torch.log_softmax(logits, dim=-1)[target]
# ANCHOR_END: cross_entropy


def perplexity(mean_cross_entropy: float) -> float:
    return math.exp(mean_cross_entropy)


TOY_WORDS = {
    "king": [0.95, 0.90, 0.05, 0.00],
    "queen": [0.95, 0.05, 0.90, 0.00],
    "man": [0.05, 0.85, 0.10, 0.05],
    "woman": [0.10, 0.05, 0.85, 0.05],
    "prince": [0.75, 0.85, 0.05, 0.00],
    "apple": [0.00, 0.00, 0.00, 0.95],
    "mango": [0.00, 0.00, 0.00, 0.90],
}

# ANCHOR: embedding
table = torch.tensor(list(TOY_WORDS.values()))  # vocab x d_model = 7 x 4
emb = torch.nn.Embedding.from_pretrained(table)  # a learnable lookup table in real models
rows = emb(torch.tensor([5, 0]))  # rows for "apple" and "king": a lookup, not a matmul
one_hot = F.one_hot(torch.tensor(5), num_classes=7).to(table.dtype)
same_row = one_hot @ table  # ...but mathematically the same as one-hot @ table
# ANCHOR_END: embedding


def nearest(query: torch.Tensor, exclude: set[str]) -> tuple[str, float]:
    best = ("", -math.inf)
    for word, vec in TOY_WORDS.items():
        if word in exclude:
            continue
        c = F.cosine_similarity(query, torch.tensor(vec), dim=0).item()
        if c > best[1]:
            best = (word, c)
    return best
