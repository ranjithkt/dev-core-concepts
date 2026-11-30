"""The full model (chapter 13) twice: written out by hand, and as torch.nn.Transformer
loaded with the same weights. Both must agree with the Rust crate."""

import math

import torch

from .attention import multi_head
from .layers import layer_norm, sinusoidal


def _t(m):
    return torch.tensor(m)


def _ffn(x, f):
    return torch.relu(x @ _t(f["w1"]) + _t(f["b1"])) @ _t(f["w2"]) + _t(f["b2"])


def _mha(x_q, x_kv, a, heads, mask=None):
    return multi_head(x_q, x_kv, _t(a["w_q"]), _t(a["w_k"]), _t(a["w_v"]), _t(a["w_o"]), heads, mask)[0]


# ANCHOR: forward_by_hand
def forward_by_hand(model: dict, src: list[int], tgt: list[int]) -> torch.Tensor:
    """Figure 1, top to bottom, with the weights exported by the Rust crate."""
    cfg = model["config"]
    d, h, eps = cfg["d_model"], cfg["heads"], cfg["layer_norm_eps"]
    E = _t(model["embedding"])  # vocab x d_model, shared three ways (weight tying)
    pe = sinusoidal(cfg["max_len"], d)
    ones, zeros = torch.ones(d), torch.zeros(d)
    norm = lambda z: layer_norm(z, ones, zeros, eps)

    x = E[src] * math.sqrt(d) + pe[: len(src)]  # embed source
    for layer in model["encoder"]:
        x = norm(x + _mha(x, x, layer["self_attn"], h))
        x = norm(x + _ffn(x, layer["ffn"]))
    memory = x

    causal = torch.tril(torch.ones(len(tgt), len(tgt), dtype=torch.bool))
    y = E[tgt] * math.sqrt(d) + pe[: len(tgt)]  # embed target (shifted right)
    for layer in model["decoder"]:
        y = norm(y + _mha(y, y, layer["self_attn"], h, causal))
        y = norm(y + _mha(y, memory, layer["cross_attn"], h))
        y = norm(y + _ffn(y, layer["ffn"]))
    return y @ E.T  # logits: one score per vocabulary entry
# ANCHOR_END: forward_by_hand


# ANCHOR: forward_builtin
def forward_builtin(model: dict, src: list[int], tgt: list[int]) -> torch.Tensor:
    """The same model built from torch.nn.TransformerEncoder/Decoder layers.

    norm_first=False is the paper's Post-LN; no final stack norm (norm=None), no dropout,
    bias=False because every bias in our toy model is zero."""
    cfg = model["config"]
    d, h, d_ff, eps = cfg["d_model"], cfg["heads"], cfg["d_ff"], cfg["layer_norm_eps"]
    kw = dict(d_model=d, nhead=h, dim_feedforward=d_ff, dropout=0.0, activation="relu",
              layer_norm_eps=eps, batch_first=True, norm_first=False, bias=False)
    enc = torch.nn.TransformerEncoder(torch.nn.TransformerEncoderLayer(**kw), cfg["layers"], norm=None,
                                      enable_nested_tensor=False)
    dec = torch.nn.TransformerDecoder(torch.nn.TransformerDecoderLayer(**kw), cfg["layers"], norm=None)

    def load_mha(mha, a):
        mha.in_proj_weight.copy_(torch.cat([_t(a["w_q"]).T, _t(a["w_k"]).T, _t(a["w_v"]).T]))
        mha.out_proj.weight.copy_(_t(a["w_o"]).T)

    with torch.no_grad():
        for layer, w in zip(enc.layers, model["encoder"]):
            load_mha(layer.self_attn, w["self_attn"])
            layer.linear1.weight.copy_(_t(w["ffn"]["w1"]).T)
            layer.linear2.weight.copy_(_t(w["ffn"]["w2"]).T)
        for layer, w in zip(dec.layers, model["decoder"]):
            load_mha(layer.self_attn, w["self_attn"])
            load_mha(layer.multihead_attn, w["cross_attn"])
            layer.linear1.weight.copy_(_t(w["ffn"]["w1"]).T)
            layer.linear2.weight.copy_(_t(w["ffn"]["w2"]).T)
    enc.eval()
    dec.eval()

    E = _t(model["embedding"])
    pe = sinusoidal(cfg["max_len"], d)
    x = (E[src] * math.sqrt(d) + pe[: len(src)])[None]
    y = (E[tgt] * math.sqrt(d) + pe[: len(tgt)])[None]
    causal = torch.nn.Transformer.generate_square_subsequent_mask(len(tgt))  # -inf above diagonal
    with torch.no_grad():
        out = dec(y, enc(x), tgt_mask=causal)
    return out[0] @ E.T
# ANCHOR_END: forward_builtin


# ANCHOR: count_params
def count_params(vocab=37000, d_model=512, d_ff=2048, heads=8, d_k=64, d_v=64, layers=6, tied=True):
    attention = d_model * heads * d_k * 2 + d_model * heads * d_v + heads * d_v * d_model
    ffn = d_model * d_ff + d_ff + d_ff * d_model + d_model
    norm = 2 * d_model
    encoder_layer = attention + ffn + 2 * norm
    decoder_layer = 2 * attention + ffn + 3 * norm
    embeddings = (1 if tied else 3) * vocab * d_model
    return embeddings + layers * (encoder_layer + decoder_layer)
# ANCHOR_END: count_params
