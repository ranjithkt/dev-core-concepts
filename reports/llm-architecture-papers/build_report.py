#!/usr/bin/env python3
"""Build the "papers inside every LLM" report.

Reads the research trail in ./research (arXiv metadata checked against the arXiv API,
the Architecture Gallery index, the model config files we opened) and writes spec.json,
then renders index.html with the work-summary kit. Numbers that come from data are
computed here, never typed into the prose by hand.

Run:  python build_report.py        (needs uv for the one math block; falls back to python)
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "research"
KIT = pathlib.Path(os.environ.get("WORK_SUMMARY_KIT", pathlib.Path.home() / ".agents" / "work-summary-kit"))

ARXIV = json.loads((RES / "arxiv-verified.json").read_text(encoding="utf-8"))
GALLERY = json.loads((RES / "gallery-index-2026-12-10.json").read_text(encoding="utf-8"))
SHEETS = json.loads((RES / "gallery-fact-sheets.json").read_text(encoding="utf-8"))


def cfg(name: str) -> dict:
    d = json.loads((RES / "configs" / f"{name}.json").read_text(encoding="utf-8"))
    return d.get("text_config", d)


C = {n: cfg(n) for n in ("deepseek-v3", "deepseek-v4-pro", "gpt-oss-120b", "mistral-large-4", "qwen3.5-397b",
                         "kimi-k3", "kimi-k3.1-pro", "tencent-hy4", "amazon-ergo")}

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fmt_int(n: int) -> str:
    return f"{n:,}"


def month_year(iso: str) -> str:
    y, m = iso[:4], int(iso[5:7])
    return f"{MONTHS[m - 1]} {y}"


# ---------------------------------------------------------------------------
# Paper registry. arXiv entries take title, first author and date from the
# verified arXiv metadata; the few papers that are not on arXiv carry them here.
# ---------------------------------------------------------------------------
P: dict[str, dict] = {}


def who_of(a: dict) -> str:
    fa = a["first_author"].strip()
    if a["first_author"].startswith(" ") or "Team" in fa or fa in ("NVIDIA", "MiniMax", "DeepSeek-AI"):
        return fa
    sur = fa.split()[-1]
    return sur if a["n_authors"] == 1 else f"{sur} et al."


def add(key, nick, arxiv=None, sec=None, one="", title=None, who=None, date=None, url=None):
    if arxiv:
        a = ARXIV[arxiv]
        title, who, date, url = a["title"], who_of(a), a["published"], f"https://arxiv.org/abs/{arxiv}"
    P[key] = {"nick": nick, "arxiv": arxiv, "title": title, "who": who, "date": date, "url": url,
              "sec": sec, "one": one}


# Skeleton
add("bahdanau", "Bahdanau attention", "1409.0473", "skeleton", "first neural attention (for translation)")
add("vaswani", "The Transformer", "1706.03762", "skeleton", "self-attention only; the block every LLM still stacks")
add("resnet", "ResNet", "1512.03385", "skeleton", "residual connections")
add("layernorm", "LayerNorm", "1607.06450", "skeleton", "per-token normalization")
add("gpt1", "GPT-1", None, "skeleton", "decoder-only next-token pre-training",
    title="Improving Language Understanding by Generative Pre-Training", who="Radford et al.", date="2018-06-11",
    url="https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf")
add("gpt2", "GPT-2", None, "skeleton", "scale plus prompting: zero-shot tasks",
    title="Language Models are Unsupervised Multitask Learners", who="Radford et al.", date="2019-02-14",
    url="https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf")
add("gpt3", "GPT-3", "2005.14165", "skeleton", "175B parameters; in-context (few-shot) learning")
add("bert", "BERT", "1810.04805", "skeleton", "encoder-only masked-token training")
add("t5", "T5", "1910.10683", "skeleton", "encoder-decoder, every task as text to text")
add("palm", "PaLM", "2204.02311", "skeleton", "SwiGLU, RoPE and multi-query attention at 540B")
add("llama", "LLaMA", "2302.13971", "skeleton", "the open recipe: pre-norm RMSNorm, SwiGLU, RoPE")
# Standard kit
add("bpe", "BPE subwords", "1508.07909", "kit", "byte-pair-encoding subword tokens")
add("sentencepiece", "SentencePiece", "1808.06226", "kit", "language-independent tokenizer on raw text")
add("rope", "RoPE", "2104.09864", "kit", "rotary position embeddings")
add("alibi", "ALiBi", "2108.12409", "kit", "distance penalty instead of position vectors")
add("nope", "NoPE", "2305.19466", "kit", "no positional encoding at all")
add("pi", "Position Interpolation", "2306.15595", "kit", "squeeze long positions into the trained range")
add("yarn", "YaRN", "2309.00071", "kit", "frequency-aware RoPE stretching for long context")
add("preln", "Pre-LN analysis", "2002.04745", "kit", "why normalizing before each sublayer trains stably")
add("rmsnorm", "RMSNorm", "1910.07467", "kit", "cheaper normalization: scale only")
add("qknorm", "QK-Norm", "2010.04245", "kit", "normalize queries and keys")
add("vit22b", "ViT-22B", "2302.05442", "kit", "QK layer norm kept a 22B model stable")
add("gelu", "GELU", "1606.08415", "kit", "smooth activation")
add("glu", "SwiGLU (GLU variants)", "2002.05202", "kit", "gated feed-forward layers")
# KV cache
add("mqa", "Multi-query attention", "1911.02150", "kv", "one shared key/value head")
add("gqa", "Grouped-query attention", "2305.13245", "kv", "groups of query heads share key/value heads")
add("mla", "MLA (DeepSeek-V2)", "2405.04434", "kv", "cache one small latent per token")
add("cla", "Cross-layer attention", "2405.12981", "kv", "neighbouring layers share one KV cache")
add("sparsetf", "Sparse Transformer", "1904.10509", "kv", "local and strided attention patterns")
add("longformer", "Longformer", "2004.05150", "kv", "sliding window plus global tokens")
add("mistral7b", "Mistral 7B", "2310.06825", "kv", "sliding-window attention in an open model")
add("sinks", "Attention sinks", "2309.17453", "kv", "keep the first tokens as attention sinks")
add("gated", "Gated attention", "2505.06708", "kv", "sigmoid gate on each head's output")
add("flash1", "FlashAttention", "2205.14135", "kv", "exact attention computed in on-chip tiles")
add("flash2", "FlashAttention-2", "2307.08691", "kv", "better parallelism for FlashAttention")
add("flash3", "FlashAttention-3", "2407.08608", "kv", "asynchrony and FP8 on Hopper GPUs")
add("paged", "PagedAttention (vLLM)", "2309.06180", "kv", "KV cache stored in pages for serving")
# Long context
add("nsa", "Native Sparse Attention", "2502.11089", "long", "trainable, hardware-aligned sparse attention")
add("dsv32", "DeepSeek-V3.2 (DSA)", "2512.02556", "long", "DeepSeek Sparse Attention: indexer picks top tokens")
add("indexcache", "IndexCache", "2603.12201", "long", "reuse one layer's sparse selection in the next layers")
add("dsv4", "DeepSeek-V4 (CSA/HCA)", "2606.19348", "long", "compressed sparse plus heavily compressed attention")
add("linattn", "Linear attention", "2006.16236", "long", "attention as a fixed-size running memory")
add("mamba", "Mamba", "2312.00752", "long", "selective state-space layers")
add("mamba2", "Mamba-2", "2405.21060", "long", "state-space duality: SSMs as structured attention")
add("deltanet", "DeltaNet (parallel)", "2406.06484", "long", "delta-rule memory that overwrites old associations")
add("gdn", "Gated DeltaNet", "2412.06464", "long", "delta rule plus a forget gate")
add("minimax01", "Lightning attention (MiniMax-01)", "2501.08313", "long", "linear-attention hybrid at 456B scale")
add("kimilinear", "Kimi Linear (KDA)", "2510.26692", "long", "Kimi Delta Attention with per-channel gates")
add("nemo3super", "Nemotron 3 Super", "2604.12374", "long", "hybrid Mamba-2 and attention with Latent MoE")
# MoE
add("moe2017", "Sparsely-gated MoE", "1701.06538", "moe", "router activates a few experts per input")
add("gshard", "GShard", "2006.16668", "moe", "top-2 MoE inside Transformers, sharded over chips")
add("switch", "Switch Transformer", "2101.03961", "moe", "top-1 routing to a trillion parameters")
add("dsmoe_speed", "DeepSpeed-MoE", "2201.05596", "moe", "fast MoE systems; a fixed MLP beside the routed expert")
add("mixtral", "Mixtral", "2401.04088", "moe", "open 8-expert, top-2 model")
add("deepseekmoe", "DeepSeekMoE", "2401.06066", "moe", "many small experts plus shared experts")
add("auxfree", "Aux-loss-free balancing", "2408.15664", "moe", "balance experts with a bias, not a loss")
add("dsv3", "DeepSeek-V3", "2412.19437", "moe", "671B MoE with MLA, MTP and aux-loss-free routing")
# Frontier 2026
add("hyper", "Hyper-connections", "2409.19606", "frontier", "several parallel residual streams")
add("mhc", "mHC", "2512.24880", "frontier", "hyper-connections constrained to doubly stochastic mixing")
add("attnres", "Attention Residuals", "2603.15031", "frontier", "learned attention over earlier layers' outputs")
add("engram", "Engram", "2601.07372", "frontier", "n-gram lookup memory: a second axis of sparsity")
add("mtp", "Multi-token prediction", "2404.19737", "frontier", "predict several future tokens at once")
add("specdec", "Speculative decoding", "2211.17192", "frontier", "draft tokens cheaply, verify them in one pass")
add("universal", "Universal Transformers", "1807.03819", "frontier", "reuse the same layers in a loop")
# Training
add("kaplan", "Scaling laws", "2001.08361", "training", "loss falls as a power law in size, data and compute")
add("chinchilla", "Chinchilla", "2203.15556", "training", "compute-optimal: scale data with parameters")
add("adamw", "AdamW", "1711.05101", "training", "the default optimizer")
add("muon", "Muon at scale", "2502.16982", "training", "orthogonalized-momentum optimizer for LLMs")
add("kimik2", "Kimi K2 (MuonClip)", "2507.20534", "training", "MuonClip optimizer for a 1T MoE")
add("christiano", "RL from human preferences", "1706.03741", "training", "learn a reward from human comparisons")
add("ppo", "PPO", "1707.06347", "training", "the RL algorithm behind classic RLHF")
add("instructgpt", "InstructGPT", "2203.02155", "training", "SFT, reward model, PPO: the ChatGPT recipe")
add("cai", "Constitutional AI", "2212.08073", "training", "AI feedback guided by written principles")
add("dpo", "DPO", "2305.18290", "training", "preference tuning without a reward model")
add("cot", "Chain-of-thought", "2201.11903", "training", "write the reasoning steps before the answer")
add("grpo", "GRPO (DeepSeekMath)", "2402.03300", "training", "RL without a critic: compare a group of answers")
add("r1", "DeepSeek-R1", "2501.12948", "training", "reasoning learned through RL with checkable rewards")
add("llama3", "Llama 3 herd", "2407.21783", "training", "15T-token training of 8B to 405B models")
add("vit", "ViT", "2010.11929", "training", "images as patches fed to a Transformer")
add("clip", "CLIP", "2103.00020", "training", "align images and text in one space")
# Model reports behind matrix rows
add("gemma3", "Gemma 3 report", "2503.19786", "matrix", "5 local : 1 global attention, QK-Norm")
add("qwen3", "Qwen3 report", "2505.09388", "matrix", "GQA with QK-Norm, MoE without shared experts")
add("olmo3", "OLMo 3 report", "2512.13961", "matrix", "fully open model with sliding-window layers")
add("glm5", "GLM-5 report", "2602.15763", "matrix", "MLA plus DeepSeek Sparse Attention in a 744B MoE")
add("step35", "Step 3.5 Flash report", "2602.10604", "matrix", "MoE with sliding-window layers and MTP")
add("trinity", "Trinity Large report", "2602.17004", "matrix", "gated attention with sliding windows")
add("gemma4", "Gemma 4 report", "2607.02770", "matrix", "Gemma 4 family: local/global attention, p-RoPE, MoE variant")

SEC_NAMES = {"skeleton": "2. Skeleton", "kit": "3. Standard kit", "kv": "4. KV cache diet", "long": "5. Long context",
             "moe": "6. Mixture of Experts", "frontier": "7. 2026 frontier", "matrix": "8. Who uses what",
             "training": "9. Training"}


def pcell(key: str) -> str:
    # Table cells take one string (a list would print as text), so name, date and link share one line.
    p = P[key]
    return f"**{p['nick']}** ({month_year(p['date'])}): [{p['title']}]({p['url']}), {p['who']}"


def rows_for(spec: list[tuple]) -> list[list]:
    return [[pcell(k), prob, idea, used] for k, prob, idea, used in spec]


PAPER_COLS = ["Paper", "Problem it fixed", "The idea, in plain words", "How 2026 LLMs use it"]

# ---------------------------------------------------------------------------
# Numbers computed from the research files
# ---------------------------------------------------------------------------
g2026 = [g for g in GALLERY if g["date"] >= "2026-01-01"]
N26 = len(g2026)
TECH = [
    ("Mixture of Experts", r"\bactive\b"),
    ("Grouped-query attention (GQA)", r"GQA|[Gg]rouped-query"),
    ("Sliding-window attention", r"sliding-window|sliding window|\bSWA\b"),
    ("Learned sparse or compressed attention", r"Sparse Attention|\bDSA\b|\bQSA\b|\bMSA2?\b|\bCSA2?\b|\bHCA\b|\bLSA\b|sparse GQA|sparse attention|sparse indexing"),
    ("Gated attention", r"[Gg]ated (?:GQA|MLA|attention|HCA)"),
    ("QK-Norm", r"QK-Norm|Q/K RMSNorm|Q/K L2|QK norm"),
    ("Linear or state-space layers", r"DeltaNet|Delta Attention|Mamba|Lightning Attention"),
    ("Multi-head latent attention (MLA)", r"\bMLA\b|latent attention"),
    ("NoPE layers", r"NoPE"),
    ("Multi-token prediction (MTP)", r"\bMTP\b"),
]
DECODER = {m["title"].removesuffix(" Architecture"): m["spec"].get("Decoder type", "") for m in SHEETS["models"].values()}


def has(g: dict, name: str, rx: str) -> bool:
    # One-line summaries omit "active" for a few MoE models (GLM-5.4); the fact sheet's decoder type fixes that.
    if name == "Mixture of Experts" and "MoE" in DECODER.get(g["name"], ""):
        return True
    return bool(re.search(rx, g["rest"]))


PREV = {name: sum(1 for g in g2026 if has(g, name, rx)) for name, rx in TECH}
DENSE26 = N26 - PREV["Mixture of Experts"]


def gal(name: str) -> dict:
    hits = [g for g in GALLERY if g["name"] == name]
    if len(hits) != 1:
        raise SystemExit(f"gallery entry not found exactly once: {name!r} ({len(hits)})")
    return hits[0]


def kv_kib(g: dict) -> float:
    m = re.search(r"KV cache \(bf16\): ([\d.]+) (KiB|MiB|B)\b", g["rest"])
    v = float(m.group(1))
    return v * 1024 if m.group(2) == "MiB" else (v / 1024 if m.group(2) == "B" else v)


def active_pct(g: dict) -> float:
    return float(re.search(r"\(([\d.]+)% active\)", g["rest"]).group(1))


def scale(g: dict) -> str:
    return g["rest"].split(";")[0].strip()


def size_b(g: dict) -> float:
    m = re.match(r"~?([\d.]+)(B|M)", scale(g))
    return float(m.group(1)) / (1000 if m.group(2) == "M" else 1)


DENSE_MAX = max(size_b(g) for g in g2026 if not has(g, "Mixture of Experts", r"\bactive\b"))
PARAM_RATIO_V4_GPT2 = 1.6e12 / 1.5e9  # V4-Pro 1.6T total vs GPT-2 XL 1.5B (gallery fact sheets)


KV_MODELS = [("GPT-2 XL 1.5B", "GPT-2 XL"), ("Llama 3 8B", "Llama 3 8B"), ("Gemma 3 27B", "Gemma 3 27B"),
             ("OLMo 3 32B", "OLMo 3 32B"), ("GPT-OSS 120B", "gpt-oss-120b"), ("DeepSeek V3", "DeepSeek V3"),
             ("Mistral Large 4", "Mistral Large 4"), ("MiniMax M4 2.74T-A66B", "MiniMax M4"),
             ("Qwen3.5 397B", "Qwen3.5 397B"), ("Kimi K3", "Kimi K3"),
             ("Nemotron 3 Ultra 550B-A55B", "Nemotron 3 Ultra"), ("DeepSeek V4-Pro", "DeepSeek V4-Pro")]
KV_ROWS = []
for gname, label in KV_MODELS:
    g = gal(gname)
    KV_ROWS.append({"label": label, "sub": f"{scale(g)} · {g['date'][:4]}", "value": round(kv_kib(g), 2)})
kv = {r["label"]: r["value"] for r in KV_ROWS}
KV_RATIO = kv["GPT-2 XL"] / kv["DeepSeek V4-Pro"]

ACT_MODELS = [("DeepSeek V4-Pro", "DeepSeek V4-Pro"), ("Kimi K3", "Kimi K3"), ("MiniMax M4 2.74T-A66B", "MiniMax M4"),
              ("Inkling 2 Small", "Inkling 2 Small"), ("Qwen3.5 397B", "Qwen3.5 397B"), ("GLM-5 744B", "GLM-5"),
              ("Mistral Large 4", "Mistral Large 4"), ("Muse Spark Open 816B-A42B", "Muse Spark Open"),
              ("Tencent Hy4 770B-A49B", "Tencent Hy4"), ("GPT-OSS 120B", "gpt-oss-120b"),
              ("Amazon Ergo 1.1T-A55B", "Amazon Ergo"), ("Llama 4 Maverick", "Llama 4 Maverick"),
              ("DeepSeek V3", "DeepSeek V3"), ("Nemotron 3 Ultra 550B-A55B", "Nemotron 3 Ultra"),
              ("Grok 2.5 270B", "Grok 2.5")]
ACT_ROWS, ACT26 = [], {}
for gname, label in ACT_MODELS:
    g = gal(gname)
    ACT_ROWS.append({"label": label, "sub": f"{scale(g).split(' (')[0]} · {g['date'][:7]}", "value": active_pct(g)})
    if g["date"] >= "2026-01-01":
        ACT26[label] = active_pct(g)
ACT_OUT = {k: v for k, v in ACT26.items() if v >= 10}
ACT_LO = min(v for k, v in ACT26.items() if k not in ACT_OUT)
ACT_HI = max(v for k, v in ACT26.items() if k not in ACT_OUT)
ACT_OUT_TXT = ", ".join(f"{k} at {v:g}%" for k, v in ACT_OUT.items())

# Config facts
v4 = C["deepseek-v4-pro"]
v4_main = v4["compress_ratios"][: v4["num_hidden_layers"]]
V4_CSA, V4_HCA = v4_main.count(4), v4_main.count(128)
assert V4_CSA + V4_HCA == v4["num_hidden_layers"], "unexpected V4 compress ratios"
q35 = C["qwen3.5-397b"]
Q35 = Counter(q35["layer_types"])
oss = C["gpt-oss-120b"]
OSS = Counter(oss["layer_types"])
k3 = C["kimi-k3"]
K3_FULL = len(k3["linear_attn_config"]["full_attn_layers"])
K3_KDA = k3["num_hidden_layers"] - K3_FULL
ml4 = C["mistral-large-4"]
ML4_NOPE = ml4["no_rope_layers"].count(0)
hy4 = C["tencent-hy4"]
ergo = C["amazon-ergo"]


def rope_ext(c: dict):
    rs = c.get("rope_scaling") or c.get("rope_parameters")
    return rs["original_max_position_embeddings"], rs["factor"], c["max_position_embeddings"]


YARN_ROWS = []
for name, key in (("DeepSeek V3", "deepseek-v3"), ("gpt-oss-120b", "gpt-oss-120b"),
                  ("DeepSeek V4-Pro", "deepseek-v4-pro"), ("Mistral Large 4", "mistral-large-4")):
    orig, fac, mx = rope_ext(C[key])
    prod = int(orig * fac)
    YARN_ROWS.append([name, fmt_int(orig), f"× {fac:g}", fmt_int(prod),
                      {"text": f"{fmt_int(mx)} ✓" if prod == mx else f"{fmt_int(mx)} (differs)", "cls": "ok" if prod == mx else "warn"}])

VOCABS = {n: C[k]["vocab_size"] for n, k in (("DeepSeek V3 and V4", "deepseek-v4-pro"), ("gpt-oss", "gpt-oss-120b"),
                                             ("Mistral Large 4", "mistral-large-4"), ("Qwen3.5", "qwen3.5-397b"))}
assert C["deepseek-v3"]["vocab_size"] == C["deepseek-v4-pro"]["vocab_size"]
TOPK_SHARE = 2048 / 1048576 * 100  # percent of a 1M-token history read by a top-2,048 selection
LLAMA3_TOK_PER_PARAM = 15e12 / 8e9
CHIN_TOK_PER_PARAM = 1.4e12 / 70e9

# RMSNorm count across the downloaded fact sheets (2025 or later)
sheet_recent = [m for m in SHEETS["models"].values() if m["spec"].get("Release date", "") >= "2025-01-01"]
RMS_N = sum(1 for m in sheet_recent if "RMSNorm" in m["related"])
RMS_TOTAL = len(sheet_recent)

# ---------------------------------------------------------------------------
# Model matrix (open weights). Label: cfg = we opened the config file;
# doc = documented by the maker (config, report, model card) as summarized by the
# Architecture Gallery; cells say "–" when neither source lists the feature.
# ---------------------------------------------------------------------------
LBL = {"cfg": "{{green:✅ config}}", "doc": "{{teal:📘 documented}}", "press": "{{orange:🔎 press only}}",
       "closed": "{{gray:🔒 undisclosed}}", "cfgdoc": "{{green:✅ config}} {{teal:📘 gallery}}"}
NA = {"text": "–", "cls": "na"}


def ok(t: str) -> dict:
    return {"text": t, "cls": "ok"}


def c_(t):
    return NA if t in (None, "", "-") else ok(t)


MODELS = [
    # name, maker·date, size, layers, positions, attention, window, sparse, linear, gated, qknorm, moe, mtp, extras, label
    ("DeepSeek V4-Pro", "DeepSeek · 2026-04-24", "1.6T / 49B", v4["num_hidden_layers"], "RoPE, YaRN to 1M",
     "MLA-style, 1 KV head", f"{v4['sliding_window']} tokens", f"{V4_CSA} CSA (4→1, top-{v4['index_topk']}) + {V4_HCA} HCA (128→1)", None,
     None, None, f"{v4['num_experts_per_tok']} of {v4['n_routed_experts']} + {v4['n_shared_experts']} shared",
     f"{v4['num_nextn_predict_layers']} MTP layer", f"mHC: {v4['hc_mult']} streams, {v4['hc_sinkhorn_iters']} Sinkhorn steps", "cfg"),
    ("DeepSeek V4.1-Flash", "DeepSeek · 2026-09-10", "552B + 196B Engram / 8 to 16B", 40, "RoPE",
     "MLA-style, KV shared across layers", "yes", "CSA2", None, None, None, "MoE",
     "3 draft layers (DSpark)", "single-pass mHC, 196B Engram, causal encoder-decoder", "doc"),
    ("Qwen4 35B-A3B", "Alibaba · 2026-12-03", "35B (+20B n-gram, +2B MTP) / 3B", 40, "RoPE",
     "GQA 16 q / 2 kv", None, "10 QSA (4-token blocks)", "30 Gated DeltaNet", "yes", "yes", "MoE",
     "MTP (2B)", "gated residuals (4 streams), n-gram embeddings", "doc"),
    ("Qwen3.5 397B-A17B", "Alibaba · 2026-02-16", "397B / 17B", q35["num_hidden_layers"],
     f"partial RoPE ({int(q35['rope_parameters']['partial_rotary_factor'] * 100)}% of dims)",
     f"GQA {q35['num_attention_heads']} q / {q35['num_key_value_heads']} kv", None, None,
     f"{Q35['linear_attention']} Gated DeltaNet", "yes" if q35.get("attn_output_gate") else None, None,
     f"{q35['num_experts_per_tok']} of {q35['num_experts']} + shared", f"{q35['mtp_num_hidden_layers']} MTP layer", None, "cfg"),
    ("Kimi K3 / K3.1 Pro", "Moonshot · 2026-07-27 / 11-04", "2.8T / 104B", k3["num_hidden_layers"], "NoPE",
     "MLA (gated)", None, "K3.1 Pro: DSA in the MLA layers", f"{K3_KDA} Kimi Delta Attention",
     "yes" if k3.get("mla_use_output_gate") else None, None,
     f"{k3['num_experts_per_token']} of {k3['num_experts']} + {k3['num_shared_experts']} shared (latent)",
     "none" if k3["num_nextn_predict_layers"] == 0 else "yes",
     "Block Attention Residuals, ShortConv, SiTU activation", "cfgdoc"),
    ("GLM-5 family (5 to 5.4)", "Z.ai · 2026-02-11 to 11-23", "744B / 40B (GLM-5)", 78, None,
     "MLA", "5.4: 128 tokens (2nd pass)", "DSA; IndexShare from 5.2", None, None, None, "8 of 256 (GLM-5)",
     None, "5.4 runs 28 middle layers twice, gated residuals", "doc"),
    ("MiniMax M4", "MiniMax · 2026-12-03", "2.74T / 66B", 68, "RoPE, YaRN to 1M",
     "MQA (shared KV)", None, "MSA2: 128 blocks of 16 tokens", None, None, "yes", "4 of 384 + 1 shared", None, None, "doc"),
    ("Mistral Large 4", "Mistral · 2026-10-29", "1T / 52B", ml4["num_hidden_layers"],
     f"RoPE, YaRN to 1M; NoPE in {ML4_NOPE} layers", "MLA", None,
     f"DSA-style top-{ml4['index_topk']}, shared indexers", None, None, None,
     f"{ml4['num_experts_per_tok']} of {ml4['n_routed_experts']} + {ml4['n_shared_experts']} shared", None,
     "KV sharing", "cfg"),
    ("Tencent Hy4", "Tencent · 2026-11-20", "770B / 49B", hy4["num_hidden_layers"], "RoPE (mRoPE)",
     "MLA (gated)", None, f"DSA top-{hy4['index_topk']}, shared indexers", None,
     "yes" if hy4.get("gated_mla") else None, "yes" if hy4.get("qk_norm") else None,
     f"{hy4['num_experts_per_tok']} of {hy4['n_routed_experts']} + {hy4['n_shared_experts']} shared",
     "separate 5-layer drafter", f"hyper-connections ({hy4['hc_mult']} streams), learned attention sink", "cfg"),
    ("Muse Spark Open", "Meta · 2026-10-15", "816B / 42B", 62, "RoPE local, NoPE global",
     "GQA (gated)", "3 local : 1 global", None, None, "yes", "yes (scaleless)", "8 of 256, latent", None, None, "doc"),
    ("Gemma 4 31B (and 26B-A4B)", "Google · 2026-04-02", "30.7B dense (25.2B / 3.8B)", 60,
     "RoPE local, p-RoPE global", "GQA, unified K/V on global", "5 local : 1 global", None, None, None, "yes",
     "26B-A4B: 8 of 128 + 1 shared", None, "per-layer embeddings and KV sharing in E2B/E4B", "doc"),
    ("Nemotron 3 Ultra", "NVIDIA · 2026-06-04", "550B / 55B", 108, "NoPE", "GQA (12 layers)", None, None,
     "48 Mamba-2", None, None, "latent MoE (8,192 → 2,048)", "yes", None, "doc"),
    ("Amazon Ergo", "Amazon · 2026-12-01", "1.1T / 55B", ergo["num_hidden_layers"], "RoPE local, NoPE global",
     f"GQA {ergo['num_attention_heads']} q / {ergo['num_key_value_heads']} kv",
     f"3 local : 1 global ({ergo['local_attention_window']} tokens)", None, None, None, "yes",
     f"{ergo['num_experts_per_tok']} of {ergo['num_experts']} + shared", None, "ReLU² experts", "cfgdoc"),
    ("Inkling 2 Small", "Thinking Machines · 2026-11-12", "594B / 17B", 48, "learned relative-position bias",
     "GQA (gated)", "5 local : 1 global", None, None, "yes", "Q/K clipping", "MoE", "5-layer draft (DSpark)",
     "Attention Residuals, ShortConv", "doc"),
    ("Xiaomi MiMo-V2.6-Pro", "Xiaomi · 2026-09-21", "1.02T / 42B", 70, "RoPE", "GQA", "6 local : 1 global (128 tokens)",
     None, None, None, None, "8 of 384, no shared", "yes", None, "doc"),
    ("gpt-oss-120b", "OpenAI · 2025-08-04", "117B / 5.1B", oss["num_hidden_layers"],
     f"RoPE, YaRN × {oss['rope_scaling']['factor']:g}", f"GQA {oss['num_attention_heads']} q / {oss['num_key_value_heads']} kv",
     f"1 local : 1 global ({oss['sliding_window']} tokens)", None, None, None, None,
     f"{oss['num_experts_per_tok']} of {oss['num_local_experts']}", None, "learned attention sinks (model card)", "cfg"),
    ("OLMo 3 32B", "Ai2 · 2025-11-20", "32B dense", 64, "RoPE, YaRN on global layers", "GQA", "3 local : 1 global",
     None, None, None, "yes", "dense", None, "post-norm placement", "doc"),
    ("Llama 4 Maverick", "Meta · 2025-04-05", "400B / 17B", 48, "RoPE local, NoPE global", "GQA",
     "3 chunked : 1 global", None, None, None, None, "128 experts, every other layer", None, None, "doc"),
    ("DeepSeek V3 (baseline)", "DeepSeek · 2024-12-26", "671B / 37B", C["deepseek-v3"]["num_hidden_layers"],
     f"RoPE, YaRN × {C['deepseek-v3']['rope_scaling']['factor']}", "MLA", None, None, None, None, None,
     f"{C['deepseek-v3']['num_experts_per_tok']} of {C['deepseek-v3']['n_routed_experts']} + 1 shared",
     "1 MTP layer", "aux-loss-free routing", "cfg"),
    ("Llama 3 8B (baseline)", "Meta · 2024-04-18", "8B dense", 32, "RoPE", "GQA", None, None, None, None, None,
     "dense", None, None, "doc"),
    ("GPT-2 XL (baseline)", "OpenAI · 2019-11-05", "1.5B dense", 48, "learned absolute", "MHA", None, None, None,
     None, None, "dense", None, "LayerNorm, GELU", "doc"),
]
LAYERS = [m[3] for m in MODELS]
L_MIN = min(MODELS, key=lambda m: m[3])
L_MAX = max(MODELS, key=lambda m: m[3])


def matrix_attention():
    rows = []
    for m in MODELS:
        name, _, _, _, pos, att, win, sp, lin, gate, qk, *_rest, lbl = m
        rows.append([f"**{name}**", c_(pos), c_(att), c_(win), c_(sp), c_(lin), c_(gate), c_(qk), LBL[lbl]])
    return rows


def matrix_body():
    rows = []
    for m in MODELS:
        name, maker, size, layers, *_mid, moe, mtp, extras, lbl = m
        moe_cell = {"text": moe, "cls": "na"} if moe == "dense" else c_(moe)
        mtp_cell = {"text": "none", "cls": "na"} if mtp == "none" else c_(mtp)
        rows.append([f"**{name}**", maker, size, str(layers), moe_cell, mtp_cell, c_(extras), LBL[lbl]])
    return rows


# ---------------------------------------------------------------------------
# Section content
# ---------------------------------------------------------------------------
def p(*paras):
    return {"type": "p", "text": list(paras)}


def table(cols, rows, heading=None, note=None, min_width=None):
    b = {"type": "table", "columns": cols, "rows": rows}
    if heading:
        b["heading"] = heading
    if note:
        b["note"] = note
    if min_width:
        b["minWidth"] = min_width
    return b


TIMELINE_KEYS = ["bahdanau", "vaswani", "gpt1", "mqa", "gpt2", "rmsnorm", "kaplan", "glu", "gpt3", "switch", "rope",
                 "cot", "instructgpt", "flash1", "llama", "gqa", "mamba", "mixtral", "deepseekmoe", "mtp", "mla",
                 "gdn", "dsv3", "r1", "nsa", "gated", "kimilinear", "dsv32", "mhc", "engram", "attnres", "dsv4"]
timeline_rows = [[month_year(P[k]["date"]), f"[**{P[k]['nick']}**]({P[k]['url']})", P[k]["one"], P[k]["who"]]
                 for k in sorted(TIMELINE_KEYS, key=lambda k: P[k]["date"])]

prev_rows = [{"label": name, "sub": f"{PREV[name]} of {N26} models", "value": round(PREV[name] / N26 * 100, 1)}
             for name, _ in TECH]

sections = []

# Summary -------------------------------------------------------------------
n_arxiv = sum(1 for v in P.values() if v["arxiv"])
sections.append({
    "id": "summary", "nav": "Summary", "unnumbered": True,
    "kicker": "🎯 The 60-second version · read this, skim the rest",
    "title": "Summary",
    "blocks": [
        {"type": "quickref", "items": [
            ["As of", "11 Dec 2026 (newest model in the table: 3 Dec 2026)"],
            ["Papers", f"{len(P)} papers and reports, {n_arxiv} with arXiv ids, every id checked against the arXiv API"],
            ["Models", f"{len(MODELS)} open-weight models in the matrix, 6 closed families in their own table"],
            ["Labels", "✅ config: we opened the maker's config file · 📘 documented: maker's report, card or config via the Architecture Gallery · 🔎 press only · 🔒 undisclosed"],
            ["Main sources", "arXiv, Hugging Face configs, maker reports and model cards, Sebastian Raschka's LLM Architecture Gallery (updated 10 Dec 2026)"],
            ["Research files", "`research/` next to this page: verified arXiv metadata, gallery index, config files"],
        ]},
        {"type": "list", "items": [
            "**Same skeleton since 2017.** Every open model in this report is a stack of Transformer blocks ([Vaswani et al.](https://arxiv.org/abs/1706.03762)) trained, GPT-style, to predict the next token. What changed is the parts inside each block.",
            "**The 2023 starter kit is everywhere.** RoPE positions, RMSNorm before each sublayer, SwiGLU feed-forward layers and grouped-query attention: the LLaMA recipe. "
            f"{RMS_N} of the {RMS_TOTAL} fact sheets we downloaded for 2025 and 2026 models list RMSNorm.",
            f"**Mixture of Experts won.** {PREV['Mixture of Experts']} of the {N26} open models the Architecture Gallery added for 2026 are MoE. The 2026 flagships in section 6 run only {ACT_LO:g}% to {ACT_HI:g}% of their weights per token ({ACT_OUT_TXT} is the exception).",
            f"**Attention is rationed now.** To reach 1M-token windows, 2026 models read less history: sliding windows ({PREV['Sliding-window attention']} of {N26}), learned sparse or compressed attention ({PREV['Learned sparse or compressed attention']}), linear or state-space layers ({PREV['Linear or state-space layers']}).",
            "**2026 opened new fronts.** The residual path (mHC in DeepSeek V4, Attention Residuals in Kimi K3), lookup memory (Engram-style n-gram tables) and multi-token prediction.",
            "**Closed models stay closed.** OpenAI (GPT-6 Astra) and Anthropic (Claude 5 family) publish no architecture. Google's Gemini 4 card says \"sparse mixture-of-experts transformer\" and nothing more.",
            "**Training papers are half the story.** Scaling laws, RLHF and DPO, and GRPO-style reasoning RL shape every model, though they are not architecture (section 9).",
        ]},
    ],
})

# 1 Anatomy -----------------------------------------------------------------
sections.append({
    "id": "anatomy", "nav": "Anatomy",
    "kicker": "🧬 One forward pass · the parts list, with receipts",
    "title": "Anatomy of a 2026 LLM",
    "intro": "Follow one prompt through any open model in this report. Each box is one part, and the note beside it names the paper that invented it. The 2017 plan is intact. What changed is what fills each box.",
    "blocks": [
        {"type": "flow", "label": "Forward pass of a 2026 decoder-only LLM with the paper behind each part",
         "caption": f"One forward pass. Steps 3 to 6 form one block. The models in section 8 list between {L_MIN[3]} ({L_MIN[0].replace(' (baseline)', '')}) and {L_MAX[3]} ({L_MAX[0]}) layers; NVIDIA counts Nemotron's Mamba-2, attention and MoE layers separately.",
         "steps": [
             {"title": "1. Text to tokens", "text": "split text into subword pieces from a fixed vocabulary",
              "note": {"title": "Papers", "text": "BPE 2015, SentencePiece 2018"}},
             {"title": "2. Tokens to vectors", "text": "an embedding table maps each token id to a vector",
              "note": {"title": "Papers", "text": "Transformer 2017; 2026: n-gram memory (Engram)"}},
             {"title": "3. Normalize", "text": "RMSNorm rescales the vector before the sublayer",
              "note": {"title": "Papers", "text": "RMSNorm 2019, Pre-LN 2020"}},
             {"title": "4. Attention", "text": "each token reads earlier tokens; RoPE marks positions",
              "note": {"title": "Papers", "text": "Transformer 2017, RoPE 2021, GQA 2023, MLA 2024, sparse and linear attention 2024 to 2026"}},
             {"title": "5. Residual add", "text": "the sublayer output is added to its input",
              "note": {"title": "Papers", "text": "ResNet 2015; 2026: mHC, Attention Residuals"}},
             {"title": "6. Feed-forward or experts", "text": "SwiGLU MLP, or a router picks a few of hundreds of experts",
              "note": {"title": "Papers", "text": "SwiGLU 2020, MoE 2017, DeepSeekMoE 2024"}},
             {"title": "7. Repeat the block", "text": "steps 3 to 6 run once per layer"},
             {"title": "8. Next token", "text": "score every vocabulary entry, pick one, append, repeat", "tone": "good",
              "note": {"title": "Papers", "text": "GPT 2018; MTP 2024 and speculative decoding 2022 for speed"}},
         ]},
        table(["When", "Paper", "What it added", "First author"], timeline_rows,
              heading=f"🗓️ {len(timeline_rows)} key papers in date order (first-version dates)"),
    ],
})

# 2 Skeleton ----------------------------------------------------------------
sections.append({
    "id": "skeleton", "nav": "Skeleton",
    "kicker": "🦴 2014 to 2023 · the bones nobody has replaced",
    "title": "The skeleton: the Transformer and the decoder-only bet",
    "intro": "Everything else in this report is an upgrade kit bolted onto these papers. Know these and the rest is \"same thing, but cheaper\".",
    "blocks": [
        p("**Attention, the plain version.** Before 2017, language models read text one word at a time with recurrent networks. In 2014 Bahdanau and colleagues let a translator look back at every input word and take a weighted mix of the useful ones. They called it attention. In 2017 Vaswani and colleagues dropped the recurrent network and kept only attention. Every token makes three vectors: a **query** (what am I looking for?), a **key** (what do I contain?) and a **value** (what do I hand over?). Each token compares its query with every key, turns the scores into weights with softmax, and takes the weighted sum of the values:"),
        {"type": "math", "latex": r"\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^{T}}{\sqrt{d_k}}\right)V",
         "note": "Q, K and V hold the queries, keys and values of all tokens; dividing by the square root of the key size keeps the scores in a range softmax handles well."},
        p("**Tiny example.** In \"The cat sat because it was tired\", the token `it` compares its query with the keys of the earlier tokens. A trained model gives `cat` a high weight, so `it` takes in mostly the cat's value vector. Multi-head attention runs several of these comparisons in parallel, each with its own query, key and value projections.",
          "**The decoder-only bet.** The 2017 Transformer had an encoder (reads the input) and a decoder (writes the output), built for translation. GPT-1 kept only the decoder and trained it on one job: predict the next token of ordinary text. GPT-2 and GPT-3 showed that scaling this up yields zero-shot and then few-shot ability. Chat LLMs settled on decoder-only, and every open model in section 8 is decoder-only, with one 2026 exception noted below."),
        table(PAPER_COLS, rows_for([
            ("bahdanau", "Translators squeezed a whole sentence into one fixed vector, so long sentences lost detail.",
             "While writing each output word, score every input word and take a weighted mix of the useful ones.",
             "The idea LLMs are built on. The Transformer kept attention and dropped the recurrent network around it."),
            ("vaswani", "Recurrent networks read one token at a time, so training could not run in parallel and long-range links faded.",
             "Self-attention only. Multi-head attention, a feed-forward layer per block, residual connections, LayerNorm, sinusoidal positions.",
             "The block every model here stacks dozens of times. 2026 models swap its parts (sections 3 to 7) and keep the plan."),
            ("resnet", "Very deep networks trained worse than shallow ones.",
             "Add each layer's input back to its output (x + f(x)), so a layer learns a correction and gradients get a shortcut.",
             "Every Transformer sublayer sits on a residual path. mHC and Attention Residuals (section 7) are the first serious redesigns of it."),
            ("layernorm", "Activations drift in scale from layer to layer, which slows training.",
             "For each token vector: subtract the mean, divide by the standard deviation, apply a learned scale and shift.",
             "In the original Transformer and GPT-2. Most models now use the cheaper RMSNorm (section 3)."),
            ("gpt1", "Each language task needed its own labelled data and model.",
             "Pre-train a Transformer decoder to predict the next token on plain text, then fine-tune per task.",
             "Next-token pre-training of a decoder-only stack is still step one for every LLM here."),
            ("gpt2", "Fine-tuning per task was still needed.",
             "Scale the same decoder to 1.5B parameters on web text; it starts doing tasks from a prompt alone (zero-shot).",
             "Showed that scale plus prompting can replace task-specific models. GPT-2 XL is the 2019 baseline row in section 8."),
            ("gpt3", "Models still needed weight updates to learn a new task.",
             "At 175B parameters, examples placed in the prompt are enough (in-context, few-shot learning).",
             "Few-shot prompts and long system prompts rely on this. GPT-3 also alternated dense and locally banded sparse attention layers."),
            ("palm", "Training a 540B dense model efficiently across thousands of chips.",
             "SwiGLU feed-forward, RoPE, multi-query attention and parallel attention and feed-forward branches.",
             "Showed SwiGLU, RoPE and MQA hold up at frontier scale."),
            ("llama", "The strongest models were closed.",
             "Decoder-only with pre-norm RMSNorm, SwiGLU and RoPE, trained longer on public data only; the 13B model beat GPT-3 on most benchmarks.",
             "The template for open models: Llama, Qwen, Mistral, Gemma, DeepSeek and others start from this kit."),
        ])),
        table(["Family", "Paper", "What it is good at", "Where it is in 2026"], [
            ["Encoder-only", pcell("bert"), "understanding text: classification, search embeddings", "embedding and retrieval models; not chat LLMs, which must generate left to right"],
            ["Encoder-decoder", pcell("t5"), "text in, text out: translation, summarization", "translation and speech models; the Architecture Gallery lists DeepSeek V4.1-Flash (Sep 2026) as a causal encoder-decoder, a rare return"],
            ["Decoder-only", pcell("gpt1"), "generating text one token at a time", "every chat LLM in this report"],
        ], heading="🍽️ The bigger menu: three ways to build a Transformer"),
    ],
})

# 3 Standard kit ------------------------------------------------------------
vocab_txt = ", ".join(f"{fmt_int(v)} ({n})" for n, v in VOCABS.items())
sections.append({
    "id": "kit", "nav": "Standard kit",
    "kicker": "🧰 The 2023 starter pack · now in every open model, like USB-C",
    "title": "The standard kit: tokens, positions, normalization, feed-forward",
    "intro": "LLaMA (Feb 2023) packaged four upgrades on top of GPT's decoder. Almost every open model since starts here, then customizes. Think of it as the default car before the optional extras.",
    "blocks": [
        p("**Tokens.** A model sees numbered pieces of text, not words. Byte-pair encoding starts from single characters and keeps merging the most frequent neighbouring pair into a new piece until the vocabulary is full. Common words become one token; rare words split into a few. SentencePiece learns pieces straight from raw text, spaces included, so it also works for languages written without spaces. Vocabularies in the configs we opened: " + vocab_txt + " entries.",
          "**Positions.** Attention on its own ignores order: \"dog bites man\" and \"man bites dog\" contain the same tokens. The 2017 paper added sine waves to the embeddings and GPT-2 learned one position vector per slot. **RoPE** instead rotates each query and key by an angle that grows with the token's position. The dot product of two rotated vectors then depends on how far apart the tokens are, which is the information attention needs. **NoPE** layers drop explicit positions entirely and rely on the causal mask (each token sees only earlier ones) to sense order. Several 2026 models mix RoPE layers with NoPE layers.",
          "**Longer windows.** A RoPE model breaks on positions longer than it saw in training. Position Interpolation squeezes the new range into the old one. YaRN stretches only the slow-turning RoPE dimensions and leaves the fast ones, which encode short distances, alone. The table below recomputes each model's window from its own config: trained window × YaRN factor.",
          "**Normalization.** LayerNorm subtracts each vector's mean and divides by its spread. RMSNorm skips the mean and divides by the root mean square, which is cheaper and works as well. Putting the norm **before** each sublayer (pre-norm) keeps the residual path clean and makes training stable. **QK-Norm** also normalizes queries and keys inside attention so their dot products cannot blow up.",
          "**Feed-forward.** After attention, every token passes on its own through a small two-layer network. GLU variants run two projections side by side: one goes through an activation and multiplies the other element by element, like a learned dimmer switch. With the Swish activation this is **SwiGLU**. Configs show it as `hidden_act: silu` (DeepSeek, gpt-oss, Mistral, Qwen). In MoE models every expert is one of these blocks."),
        table(PAPER_COLS, rows_for([
            ("bpe", "Word vocabularies cannot handle new words; characters make sequences too long.",
             "Start from characters and repeatedly merge the most frequent neighbouring pair into a new symbol.",
             "Every model here uses a subword tokenizer of this family."),
            ("sentencepiece", "Tokenizers assumed spaces between words, which fails for Chinese, Japanese and code.",
             "Learn subword units directly from raw text, treating spaces as ordinary symbols.",
             "Used by Llama 1 and 2, Gemma and many multilingual models."),
            ("rope", "Added position vectors handled long inputs poorly.",
             "Rotate queries and keys by a position-dependent angle so attention scores depend on relative distance.",
             "The default since 2023: DeepSeek, Qwen, Mistral, gpt-oss, Gemma, Llama, Tencent Hy4 configs all set `rope_theta`."),
            ("alibi", "Models trained on short inputs failed on longer ones.",
             "No position vectors; subtract a penalty from attention scores that grows with distance.",
             "Used by BLOOM and MPT in 2022 and 2023; RoPE won."),
            ("nope", "Do decoders need explicit positions at all?",
             "Showed a decoder with no positional encoding learns order from the causal mask and can generalize to longer inputs.",
             f"Mixed with RoPE in 2025 and 2026: Llama 4 and Amazon Ergo (global layers), Mistral Large 4 ({ML4_NOPE} of {ml4['num_hidden_layers']} layers), Muse Spark Open; Kimi K3 uses NoPE throughout."),
            ("pi", "A RoPE model breaks beyond its trained length.",
             "Rescale positions so the longer range fits into the trained range, then fine-tune briefly.",
             "First cheap context extension; YaRN replaced it in most models."),
            ("yarn", "Plain interpolation blurs the short-distance position signal.",
             "Stretch low-frequency RoPE dimensions, keep high-frequency ones, and adjust attention temperature.",
             "In the configs of DeepSeek V3 and V4, gpt-oss and Mistral Large 4 (`rope_scaling` type yarn)."),
            ("preln", "Post-norm Transformers needed careful learning-rate warm-up or they diverged.",
             "Explained why putting the norm before each sublayer (as GPT-2 did) trains stably without warm-up.",
             "Standard in nearly every model; OLMo 3 and Gemma deliberately use other placements."),
            ("rmsnorm", "LayerNorm's mean subtraction costs time and adds little.",
             "Divide each vector by its root mean square; keep only the learned scale.",
             f"Listed for {RMS_N} of {RMS_TOTAL} downloaded 2025 and 2026 fact sheets."),
            ("qknorm", "Query-key dot products can grow huge, saturating softmax and spiking the loss.",
             "Normalize queries and keys before the dot product.",
             "OLMo 2 and 3, Qwen3, Gemma 3 and 4, MiniMax, Amazon Ergo, Tencent Hy4 (`qk_norm: true`)."),
            ("vit22b", "A 22B vision Transformer diverged in training.",
             "Layer-normalized queries and keys kept attention logits bounded at 22B parameters.",
             "The paper LLM reports usually cite for QK-Norm at scale."),
            ("gelu", "ReLU's hard cut-off at zero.",
             "A smooth activation that weights each input by how likely a Gaussian falls below it.",
             "GPT-2 and BERT; the gate inside Gemma's GeGLU."),
            ("glu", "The plain two-layer feed-forward network.",
             "Two parallel projections; one, after an activation, gates the other element by element (SwiGLU, GeGLU).",
             "The feed-forward block of nearly every model here, including each expert in MoE layers."),
        ])),
        table(["Model", "Trained window (tokens)", "YaRN factor", "Window after stretching", "Config `max_position_embeddings`"],
              YARN_ROWS, heading="🧮 YaRN, recomputed from each config",
              note="Trained window = `original_max_position_embeddings`; factor = `rope_scaling.factor` (Mistral: `rope_parameters`). Files in `research/configs/`."),
    ],
})

# 4 KV cache ----------------------------------------------------------------
sections.append({
    "id": "kv", "nav": "KV cache diet",
    "kicker": "🍔 Attention on a diet · the KV cache is the real memory hog",
    "title": "Attention on a diet: shrinking the KV cache",
    "intro": "Here's the secret villain of long chats: the model's own notes about everything it has read so far.",
    "blocks": [
        p("**The problem.** While writing, a model keeps the keys and values of every earlier token so it does not recompute them. This is the KV cache. It grows with every token, every layer and every key/value head. In a long conversation the cache, not the weights, fills the GPU. Most attention papers since 2019 either shrink the cache or read less of it.",
          f"**Tiny example.** In the 2017 design each query head has its own key head and value head. gpt-oss-120b's config lists {oss['num_attention_heads']} query heads but only {oss['num_key_value_heads']} key/value heads. Every {oss['num_attention_heads'] // oss['num_key_value_heads']} query heads share one pair, so the cache is {oss['num_attention_heads'] // oss['num_key_value_heads']} times smaller than full multi-head attention would need. That is grouped-query attention. Multi-head latent attention goes further and stores one compressed vector per token ({C['deepseek-v3']['kv_lora_rank']} numbers in DeepSeek V3's config) that is expanded back into keys and values when needed.",
          "**Reading less instead of storing less.** Sliding-window layers look only at the last few hundred or thousand tokens, with a full \"global\" layer every few layers so information still travels far. FlashAttention changes none of the math. It computes the same attention in tiles that stay in fast on-chip memory, which is why long contexts became affordable to train."),
        table(PAPER_COLS, rows_for([
            ("mqa", "Decoding was slowed by reading large per-head key/value caches from memory.",
             "All query heads share a single key head and value head.",
             "PaLM; Gemma 4 E2B; MiniMax M4 uses shared-KV MQA inside its sparse attention."),
            ("gqa", "MQA saves memory but can lose quality.",
             "Groups of query heads share one key/value head; existing models can be converted with a little extra training.",
             f"The most common 2026 choice. Ratios in configs: gpt-oss {oss['num_attention_heads']}:{oss['num_key_value_heads']}, Qwen3.5 {q35['num_attention_heads']}:{q35['num_key_value_heads']}, Amazon Ergo {ergo['num_attention_heads']}:{ergo['num_key_value_heads']}."),
            ("mla", "Even GQA's cache is large at 100K+ tokens.",
             "Compress each token's keys and values into one small latent vector, cache only the latent, expand it inside attention.",
             f"DeepSeek V3 and V4, Kimi K2 and K3, Mistral Large 3 and 4, GLM-5, Tencent Hy4 (`kv_lora_rank: {ml4['kv_lora_rank']}` in the Mistral, Kimi and Hy4 configs)."),
            ("cla", "Every layer stores its own cache.",
             "Let neighbouring layers share one key/value cache.",
             "Gemma 4 E2B and E4B, DeepSeek V4.1-Flash, Mistral Large 4."),
            ("sparsetf", "Full attention cost grows with the square of the length.",
             "Fixed sparse patterns: a local window plus strided positions.",
             "Ancestor of sliding windows; GPT-3 alternated dense and banded sparse layers."),
            ("longformer", "Documents of thousands of tokens did not fit full attention.",
             "Sliding-window attention for most tokens plus a few global tokens that see everything.",
             "The local-plus-global split in Gemma, gpt-oss, OLMo 3, Muse Spark Open, Amazon Ergo, MiMo."),
            ("mistral7b", "Small models needed long context cheaply.",
             "A 4,096-token sliding window with a rolling cache; stacked layers still pass information further back.",
             f"Popularized sliding windows in open models; today's windows are smaller: {oss['sliding_window']} tokens in gpt-oss and DeepSeek V4, {ergo['local_attention_window']} in Amazon Ergo (configs)."),
            ("sinks", "Models pile attention onto the first tokens; dropping them from a window cache breaks generation.",
             "Keep a few \"sink\" tokens (or a learned sink) alongside the recent window.",
             "gpt-oss (learned sink per head, model card), Tencent Hy4 (`learnable_sink: true`)."),
            ("gated", "Attention sinks and loss spikes in large models.",
             "Multiply each head's output by a learned sigmoid gate computed from the token itself.",
             "Qwen3-Next and Qwen3.5 (`attn_output_gate`), Kimi K3 (`mla_use_output_gate`), Tencent Hy4 (`gated_mla`), Muse Spark Open, Inkling 2."),
            ("flash1", "Attention was slow because a huge score matrix moved to and from GPU memory.",
             "Compute exact attention in tiles that stay in fast on-chip memory; never store the full matrix.",
             "Not an architecture change: the reason long-context training is affordable. Standard in training stacks."),
            ("flash2", "FlashAttention left GPU cores idle.", "Reorganize the work for better parallelism across and within heads.",
             "The default kernel generation for most 2024 training runs."),
            ("flash3", "Newer GPUs offered asynchrony and FP8 that FlashAttention-2 did not use.",
             "Overlap data movement and math on Hopper GPUs and support FP8.", "Hopper-era training and serving."),
            ("paged", "Serving many chats wasted GPU memory on fragmented caches.",
             "Store the KV cache in fixed-size pages, like an operating system's virtual memory.",
             "vLLM and most serving engines."),
        ])),
        {"type": "chart", "kind": "hbar", "sort": "desc", "unit": "KiB",
         "y": "KV cache per token, whole model, bf16 (KiB): lower means more context fits",
         "rows": KV_ROWS,
         "caption": f"Values from the Architecture Gallery fact sheets (its formula, logical bf16 cache per token). DeepSeek V4-Pro has about {PARAM_RATIO_V4_GPT2:,.0f} times GPT-2 XL's parameters but caches {KV_RATIO:.0f} times less per token."},
    ],
})

# 5 Long context ------------------------------------------------------------
pattern_rows = [
    ["Qwen3.5 397B-A17B", "🟩🟩🟩🟥", f"{Q35['linear_attention']} Gated DeltaNet + {Q35['full_attention']} gated attention", LBL["cfg"]],
    ["Kimi K3", "🟩🟩🟩🟥", f"{K3_KDA} Kimi Delta Attention + {K3_FULL} gated MLA (K3.1 Pro: the MLA layers become DSA 🟪)", LBL["cfg"]],
    ["Qwen4 35B-A3B", "🟩🟩🟩🟪", "30 Gated DeltaNet + 10 Qwen Sparse Attention", LBL["doc"]],
    ["Nemotron 3 Ultra", "🟩🟩🟩🟩🟥", "48 Mamba-2 + 12 GQA (MoE layers not shown)", LBL["doc"]],
    ["DeepSeek V4-Pro", "🟫🟫 then 🟪🟫 repeating", f"{V4_CSA} CSA + {V4_HCA} HCA, each with a {v4['sliding_window']}-token raw window", LBL["cfg"]],
    ["Mistral Large 4 · Tencent Hy4", "🟪🟪🟪🟪", f"{ml4['num_hidden_layers']} and {hy4['num_hidden_layers']} layers, all with a top-2,048 indexer", LBL["cfg"]],
    ["Gemma 4 31B", "🟨🟨🟨🟨🟨🟥", "50 sliding-window + 10 global", LBL["doc"]],
    ["Muse Spark Open", "🟨🟨🟨🟥", "46 sliding-window + 16 global", LBL["doc"]],
    ["gpt-oss-120b", "🟨🟥", f"{OSS['sliding_attention']} sliding-window ({oss['sliding_window']} tokens) + {OSS['full_attention']} full", LBL["cfg"]],
    ["Llama 3 8B (2024)", "🟥🟥🟥🟥", "32 full attention", LBL["doc"]],
]
sections.append({
    "id": "long", "nav": "Long context",
    "kicker": "🔭 One million tokens · or: how to read a library without reading it",
    "title": "Long context: sparse, compressed and linear attention",
    "intro": "Full attention compares every token with every earlier token, so its work grows with the square of the context: 10 times more context means 100 times more attention work. 1M-token windows (listed in the DeepSeek V4, Kimi K3, Mistral Large 4, Tencent Hy4 and Amazon Ergo configs) need a cheat. There are three.",
    "blocks": [
        p(f"**Route 1: learned sparse attention.** A small, cheap \"indexer\" scores every earlier token for the current one. Real attention then runs only on the winners: the top 2,048 tokens in DeepSeek V3.2, Mistral Large 4 and Tencent Hy4 (`index_topk` in the configs). At 1M tokens that is about {TOPK_SHARE:.1f}% of the history. IndexCache and IndexShare let later layers reuse an earlier layer's picks instead of rescoring.",
          f"**Route 2: compress the history.** DeepSeek V4 squeezes old tokens before attending. CSA layers pool every 4 tokens into one entry and an indexer picks the top {v4['index_topk']}. HCA layers pool 128 tokens into one entry and read all of them. Both keep the last {v4['sliding_window']} tokens uncompressed. V4-Pro's config interleaves {V4_CSA} CSA and {V4_HCA} HCA layers. DeepSeek's report puts V4-Pro at 27% of V3.2's per-token compute and 10% of its KV cache at 1M tokens (whole-model numbers).",
          "**Route 3: linear and state-space layers.** Instead of keeping every past key and value, keep one fixed-size memory matrix. Each new token writes a small update into it and reads from it, so memory is the same at token 10 and at token 1,000,000. The delta rule (DeltaNet) first erases what the memory currently returns for a key, then writes the new value, so old associations get overwritten instead of piling up. Gated DeltaNet adds a forget gate, and Kimi Delta Attention makes that gate per channel. A fixed memory cannot recall everything exactly, so hybrids keep one full-attention layer every few layers."),
        table(PAPER_COLS, rows_for([
            ("nsa", "Earlier sparse-attention methods were not trainable end to end or ran slowly on real GPUs.",
             "Hardware-aligned sparse attention, compressed blocks plus selected blocks plus a window, trained from the start.",
             "Direct ancestor of DeepSeek Sparse Attention."),
            ("dsv32", "Long-context cost in a 671B model.",
             "DeepSeek Sparse Attention: a lightning indexer scores past tokens, attention reads only the top 2,048.",
             "GLM-5, Mistral Large 4, Tencent Hy4, Kimi K3.1 Pro, ERNIE 5.5, GigaChat 4."),
            ("indexcache", "Every sparse layer pays for its own indexer.",
             "Reuse one layer's selected tokens in the following layers.",
             f"GLM-5.2 (IndexShare), Tencent Hy4 and Mistral Large 4 (`indexer_types` marks layers as full or shared)."),
            ("dsv4", "Reaching 1M tokens at acceptable cost.",
             "Compressed Sparse Attention (4 to 1, then top-k) interleaved with Heavily Compressed Attention (128 to 1), plus mHC and MTP.",
             "DeepSeek V4-Pro and V4-Flash; ERNIE 5.5 Flash adopts HCA."),
            ("linattn", "Softmax attention's cost grows with the square of the length.",
             "Rewrite attention as a running sum: a fixed-size state updated per token, like a recurrent network.",
             "The ancestor of every linear layer below."),
            ("mamba", "Linear models forgot too much to compete with attention.",
             "State-space layers whose update depends on the input (selective), with a fast scan on GPUs.",
             "Hybrid models such as Jamba and Nemotron-H."),
            ("mamba2", "Mamba was hard to run on matrix-multiply hardware.",
             "State-space duality: SSMs written as a structured form of attention; faster, bigger states.",
             "Nemotron 3 (Nano, Super, Ultra) and Nemotron 3.5: mostly Mamba-2 layers with a few attention layers."),
            ("deltanet", "Linear attention keeps adding to memory and never corrects it.",
             "The delta rule: erase the old value for a key before writing the new one; trained in parallel over the sequence.",
             "Base of Gated DeltaNet and Kimi Delta Attention."),
            ("gdn", "DeltaNet could not forget; Mamba-2 could not overwrite precisely.",
             "Combine the delta rule with Mamba-2's decay gate.",
             "Qwen3-Next, Qwen3.5, 3.6, 3.8 and Qwen4 (3 Gated DeltaNet : 1 attention), Ai2's Olmicro and DR-Tulu2."),
            ("minimax01", "Running a linear-attention hybrid at frontier scale.",
             "Lightning attention (an efficient linear attention) with a softmax layer every eighth layer, 456B parameters.",
             "MiniMax-01 and M1; InclusionAI's Ling 2.5 and 2.6. MiniMax's later models moved to sparse attention."),
            ("kimilinear", "Gated DeltaNet's gate is coarse: one value per head.",
             "Kimi Delta Attention: a per-channel forget gate; 3 KDA layers per MLA layer.",
             "Kimi Linear, Kimi K3 and K3.1 Pro, Ling 3, Solar Open 2, AliceAI, GLM-5.3-Flash."),
            ("nemo3super", "Hybrid models had not been shown at large MoE scale.",
             "Mostly Mamba-2 layers, a few GQA layers with NoPE, Latent MoE and MTP.",
             "Nemotron 3 Super, Ultra and 3.5."),
        ])),
        table(["Model", "One repeating group of layers", "Layer counts", "Label"], pattern_rows,
              heading="🧱 Layer patterns: 🟥 full attention · 🟨 sliding window · 🟪 sparse or compressed · 🟫 heavily compressed · 🟩 linear or state-space"),
    ],
})

# 6 MoE ---------------------------------------------------------------------
sections.append({
    "id": "moe", "nav": "Mixture of Experts",
    "kicker": "🧑‍🍳 Mixture of Experts · 384 chefs, 6 cook your order",
    "title": "Mixture of Experts: a big model that runs like a small one",
    "intro": f"The one idea every big 2026 open model agrees on. {PREV['Mixture of Experts']} of the {N26} open models the gallery added this year are MoE. The {DENSE26} dense holdouts are all small: the largest has {DENSE_MAX:g}B parameters.",
    "blocks": [
        p(f"**The idea.** In a dense model every weight works on every token. An MoE layer replaces the single feed-forward network with many smaller ones (experts) plus a tiny router. The router scores the experts for each token and only the top few run. Their outputs are mixed using the router scores. Knowledge capacity grows with the total parameter count, while cost per token follows the active count.",
          f"**Tiny example from a real config.** Each MoE layer in DeepSeek V4-Pro has {v4['n_routed_experts']} routed experts. The router picks {v4['num_experts_per_tok']} per token, and {v4['n_shared_experts']} shared expert always runs. The Architecture Gallery puts the result at 49B active out of 1.6T parameters.",
          "**The two headaches.** Load balance: a lazy router sends everything to a few favourite experts. Stability: routing decisions jump around during training. Most of the papers below fix one of the two."),
        table(PAPER_COLS, rows_for([
            ("moe2017", "Bigger networks know more but cost more per input.",
             "Thousands of experts with a trainable gate that activates the top few per input, plus a load-balancing loss (in LSTM language models).",
             "The core idea behind every MoE row in section 8."),
            ("gshard", "MoE had to work inside Transformers across many chips.",
             "Replace every other feed-forward layer with a top-2 MoE layer and spread the experts across devices (600B-parameter translation model).",
             "Expert parallelism: still how MoE models are trained and served."),
            ("switch", "Top-2 routing was complex and communication-heavy.",
             "Send each token to a single expert; simpler and stable up to a trillion parameters.",
             "Proved MoE scales; modern models went back to several small experts per token."),
            ("dsmoe_speed", "MoE inference was slow and memory-hungry.",
             "Efficient MoE systems, plus a fixed MLP that every token uses beside its routed expert.",
             "An early form of the shared expert."),
            ("mixtral", "Strong open models were dense.",
             "8 experts per layer, 2 active per token: 47B total, 13B active, matching or beating Llama 2 70B.",
             "Made MoE the default for open models."),
            ("deepseekmoe", "A few big experts each end up learning a jumble of topics.",
             "Fine-grained experts (many small ones, more of them per token) plus shared experts every token uses.",
             f"The 2026 default. Configs: DeepSeek V4-Pro {v4['n_routed_experts']} + {v4['n_shared_experts']}, Kimi K3 {k3['num_experts']} + {k3['num_shared_experts']}, Qwen3.5 {q35['num_experts']} + shared, Tencent Hy4 {hy4['n_routed_experts']} + {hy4['n_shared_experts']}, Mistral Large 4 {ml4['n_routed_experts']} + {ml4['n_shared_experts']}."),
            ("auxfree", "Balancing losses fight the main training objective.",
             "Add a per-expert bias to the router scores and nudge it after each step; no extra loss.",
             "`topk_method: noaux_tc` in the DeepSeek V3, V4-Pro and Kimi K3 configs."),
            ("dsv3", "Training a 671B MoE cheaply and stably.",
             "MLA, DeepSeekMoE, aux-loss-free balancing, multi-token prediction and FP8 training in one model.",
             "The open template that Kimi K2, Mistral Large 3 and others closely follow."),
            ("nemo3super", "Experts at full model width cost memory bandwidth.",
             "Latent MoE: project the token into a narrower space (4 times smaller), run the chosen experts there, project back.",
             "Nemotron 3 and 3.5; Kimi K3's Stable LatentMoE (7,168 to 3,584); Muse Spark Open (8,192 to 4,096)."),
        ])),
        {"type": "chart", "kind": "hbar", "sort": "asc", "unit": "%",
         "y": "Share of parameters active per token (%)", "rows": ACT_ROWS,
         "caption": f"Active share as listed in the Architecture Gallery fact sheets. The 2026 models here run {ACT_LO:g}% to {ACT_HI:g}% of their weights per token, except {ACT_OUT_TXT}; Grok 2.5 (2025) shows the older, coarser style."},
    ],
})

# 7 Frontier ----------------------------------------------------------------
sections.append({
    "id": "frontier", "nav": "2026 frontier",
    "kicker": "🛸 2026's new toys · residual streams, n-gram memory, layers on repeat",
    "title": "The 2026 frontier: residual streams, memory and multi-token output",
    "intro": "For years nearly all the action was in attention and the feed-forward layer. In 2026 three more parts of the block got redesigned: the residual path, the embedding (now a giant lookup memory), and the output (more than one token at a time).",
    "blocks": [
        p(f"**The residual path.** A block normally adds its output to one running vector, the residual stream. Hyper-connections keep several streams side by side and learn how to read from, write to and mix them. mHC adds a safety rail: the mixing matrix must be doubly stochastic, with every row and column summing to 1, so mixing can only move signal around and never amplify it. DeepSeek V4's config sets `hc_mult: {v4['hc_mult']}` (four streams) and `hc_sinkhorn_iters: {v4['hc_sinkhorn_iters']}`. Tencent Hy4's config also sets `hc_mult: {hy4['hc_mult']}`. Attention Residuals take a different route: each layer takes a learned, attention-weighted mix of earlier layers' outputs instead of their plain sum.",
          "**Lookup memory.** Engram adds a huge hashed table of n-gram embeddings (short token sequences). Looking up memory is a second kind of sparsity beside MoE, and the table can live in ordinary CPU memory. The idea: early layers stop rebuilding common phrases by computation.",
          "**More than one token.** Multi-token prediction trains extra heads to predict tokens 2, 3 and further ahead. Training gets a denser signal, and at inference the extra head drafts tokens that the main model checks in one pass (speculative decoding). The output is the same as normal decoding, only faster."),
        table(PAPER_COLS, rows_for([
            ("hyper", "One residual stream forces a trade-off between gradient flow and layers becoming too similar.",
             "Several parallel residual streams with learned read, write and mixing weights.",
             "The basis of mHC."),
            ("mhc", "Unconstrained hyper-connections can amplify signals over many layers and destabilize training.",
             "Constrain stream mixing to doubly stochastic matrices (rows and columns sum to 1) using Sinkhorn iterations.",
             "DeepSeek V4 and V4.1 (single-pass variant), Tencent Hy4, ERNIE 5.5 Flash."),
            ("attnres", "Plain residuals add every earlier update with the same weight of 1.",
             "Each layer attends over earlier layers' outputs (in blocks of layers) and mixes them with learned weights.",
             "Kimi K3 and K3.1 Pro (8 blocks), Thinking Machines' Inkling 2."),
            ("engram", "Models spend early layers re-deriving fixed phrases and facts.",
             "Hashed n-gram lookup tables as conditional memory, sized against MoE by a scaling law.",
             "DeepSeek V4.1-Flash (196B Engram), Tencent Hy4-flash (63.5B), n-gram embeddings in Qwen3.8-Flash-Next and Qwen4, n-gram tables in LongCat-2.5."),
            ("mtp", "Next-token training gives one learning signal per position; decoding emits one token per step.",
             "Extra heads predict several future tokens; better sample efficiency and free draft tokens.",
             f"DeepSeek V3 and V4 (`num_nextn_predict_layers: {v4['num_nextn_predict_layers']}`), Qwen3.5 (`mtp_num_hidden_layers: {q35['mtp_num_hidden_layers']}`), Qwen4, Step-5, Nemotron 3 and 3.5, MiMo."),
            ("specdec", "Large models emit one token per full forward pass.",
             "A cheap draft proposes several tokens; the large model verifies them in one pass, keeping the output distribution unchanged.",
             "How MTP layers and built-in drafters (Tencent Hy4, Inkling 2, DeepSeek V4.1) speed up serving."),
            ("universal", "Depth is fixed by the parameter count.",
             "Apply the same layers repeatedly (a loop), giving more computation without more weights.",
             "GLM-5.4 runs 28 middle layers twice (Z.ai); small looped models such as Ouro. Press reports that GPT-6 Astra loops are unconfirmed."),
        ])),
        table(["Change", "Source", "Used by"], [
            ["Gated residuals (four residual streams with learned gates)", "Qwen model cards and code; no paper", "Qwen3.8-Flash-Next, Qwen4 35B-A3B, GLM-5.4"],
            ["Qwen Sparse Attention (selects 4-token blocks)", "[Qwen3.8-Flash-Next technical report](https://github.com/QwenLM/Qwen3.8-Flash-Next/blob/main/tech_report.pdf), via the Architecture Gallery", "Qwen3.8-Flash-Next, Qwen4"],
            ["MiniMax Sparse Attention 2 (pooled index, 16-token blocks)", "[MiniMax M4 technical report](https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax_M4_Technical_Report.pdf)", "MiniMax M4"],
            ["Per-layer embeddings, p-RoPE, unified K/V on global layers", "[Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4) and [technical report](https://arxiv.org/abs/2607.02770)", "Gemma 4"],
        ], heading="🧪 New 2026 parts documented only by their makers (no standalone paper yet)"),
    ],
})

# 8 Matrix ------------------------------------------------------------------
closed_rows = [
    ["**GPT-6 Astra** (and Astra Pro)", "OpenAI · 2026-09-03",
     "The launch post and system card cover capability and safety, not architecture. Blogs claim MoE or looped depth, contradict each other and cite no OpenAI source.",
     LBL["closed"], "[openai.com/index/gpt-6-astra](https://openai.com/index/gpt-6-astra/)"],
    ["**GPT-5.x** (5.5, 5.6 Luna, Terra, Sol)", "OpenAI · 2026",
     "Undisclosed. OpenAI's only recent published architecture is gpt-oss (matrix above).", LBL["closed"], "gpt-oss [model card](https://cdn.openai.com/pdf/419b6906-9da6-406c-a19d-1bb078ac7637/oai_gpt-oss_model_card.pdf)"],
    ["**Claude 5 family** (Mythos 5, Fable 5, Sonnet 5, Opus 5 and later 5.x)", "Anthropic · from Jun 2026",
     "Announcements and system cards describe behaviour, safety and pricing. No architecture.", LBL["closed"],
     "[anthropic.com/news/claude-opus-5](https://www.anthropic.com/news/claude-opus-5)"],
    ["**Gemini 4** (Argon, Hydrogen, Neon, Carbon)", "Google · from Oct 2026",
     "Argon's model card: a sparse mixture-of-experts transformer, natively multimodal (text, vision, audio), up to 1M tokens, trained on TPUs with JAX and Pathways. No sizes or layer details.",
     "{{teal:📘 high level only}}", "[Gemini 4 Argon model card](https://deepmind.google/models/model-cards/gemini-4-argon/)"],
    ["**Muse Spark**", "Meta · 2026-04-08",
     "Proprietary; press reports Meta withheld architecture and code. Its open sibling Muse Spark Open is documented (matrix above).", LBL["closed"],
     "[Muse Spark Open fact sheet](https://sebastianraschka.com/llm-architecture-gallery/models/muse-spark-open-816b-a42b/)"],
    ["**Grok 4.x**", "xAI · 2026",
     "No architecture report. Parameter counts (about 1.5T for Grok 4.6) come from Elon Musk's statements in press coverage. Last documented xAI designs: Grok-1 (2024, 314B MoE) and the Grok 2.5 open weights (270B MoE with GQA).",
     LBL["press"], "[Grok-1 release](https://x.ai/news/grok-os)"],
]
sections.append({
    "id": "matrix", "nav": "Who uses what",
    "kicker": "🗺️ Who uses what · the matrix you actually came for",
    "title": "Which model uses which architecture",
    "intro": "Two tables, one row per model: the attention side and the body (size, experts, extras). Green cells say what the model uses. A dash means neither the config nor the maker's documentation we read lists the feature. That is not proof the model lacks it.",
    "blocks": [
        {"type": "callout", "title": "How to read the label column:",
         "text": "✅ config = we opened the maker's `config.json` on 11 Dec 2026 (files in `research/configs/`). 📘 documented = the maker's report, model card or config as summarized by the [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/); some configs were gated or timed out for us. Rows with both rely on the gallery for the cells the config does not show."},
        table(["Model", "Positions", "Attention", "Local window", "Sparse or compressed", "Linear or SSM layers", "Gated attention", "QK-Norm", "Label"],
              matrix_attention(), heading="🎯 Attention side", min_width=1240),
        table(["Model", "Maker · released", "Size (total / active)", "Layers", "MoE: experts per token", "MTP or draft", "Extras", "Label"],
              matrix_body(), heading="🏋️ Body: size, experts and extras", min_width=1200),
        {"type": "chart", "kind": "hbar", "sort": "desc", "unit": "%",
         "y": f"Share of the {N26} open models the Architecture Gallery added for 2026 whose one-line summary mentions each technique (%)",
         "rows": prev_rows,
         "caption": "Computed by `build_report.py` from the gallery index dated 10 Dec 2026 with keyword matches. One-line summaries leave details out, so read these as lower bounds (QK-Norm and MTP especially)."},
        {"type": "callout", "tone": "warn", "title": "The closed models:",
         "text": "This page was written by Claude Opus 5.5, which has no idea what its own architecture is either. Nobody told it. 🙃 Here is what each closed lab actually says."},
        table(["Model", "Maker · released", "What the maker discloses", "Label", "Source"], closed_rows,
              heading="🔒 Closed frontier models"),
    ],
})

# 9 Training ----------------------------------------------------------------
sections.append({
    "id": "training", "nav": "Training",
    "kicker": "🏋️ Not architecture, but in every model · the gym routine",
    "title": "How they are trained: the papers behind the recipe",
    "intro": "Architecture is the body; these papers are the training plan. No model here ships without most of them.",
    "blocks": [
        p(f"**How big, how long.** Scaling laws showed that loss falls smoothly as model size, data and compute grow, so labs can plan runs on paper first. Chinchilla showed models were undertrained: its 70B model on 1.4T tokens ({CHIN_TOK_PER_PARAM:.0f} tokens per parameter) beat much larger ones. Because inference cost now matters more, models train far past that point. Llama 3 8B saw about 15T tokens, roughly {LLAMA3_TOK_PER_PARAM:,.0f} per parameter.",
          "**From text predictor to assistant.** InstructGPT's three steps (supervised examples, a reward model trained on human rankings, then PPO reinforcement learning) became the ChatGPT recipe. Constitutional AI replaced many human labels with AI feedback guided by written principles. DPO skips the reward model and tunes directly on preference pairs.",
          "**Reasoning.** Chain-of-thought prompting showed that writing out steps improves answers. GRPO (from DeepSeekMath) removed PPO's critic network by comparing a group of answers to the same question. DeepSeek-R1 showed that RL with checkable rewards (math answers, passing tests) makes long reasoning appear on its own. The gallery's summary of DeepSeek's V4 report lists SFT, GRPO with verifiers, and on-policy distillation."),
        table(PAPER_COLS, rows_for([
            ("kaplan", "Nobody knew how to split a compute budget between model size and data.",
             "Loss follows power laws in parameters, data and compute.", "Every lab sizes runs with fitted scaling laws."),
            ("chinchilla", "Big models were trained on too little data.",
             "For a fixed budget, grow data in step with parameters (about 20 tokens per parameter).",
             "Ended the parameter race; small models now train far beyond 20 tokens per parameter."),
            ("adamw", "Weight decay inside Adam behaved oddly.", "Decouple weight decay from the gradient update.",
             "The default optimizer for most LLM training."),
            ("muon", "Adam needs lots of memory and tuning at scale.",
             "Muon: orthogonalize the momentum update of each weight matrix; scaled to LLMs by Moonshot.",
             "Kimi models (MuonClip in Kimi K2)."),
            ("kimik2", "Muon became unstable at 1T scale.", "MuonClip: clip query-key logits during Muon training.",
             "Kimi K2 and its successors."),
            ("christiano", "Hard-to-specify goals cannot be written as a reward.",
             "Learn a reward model from human comparisons of two outputs, then optimize against it.",
             "The root of RLHF."),
            ("ppo", "Policy-gradient RL was unstable.", "Clip each update so the policy changes only a little per step.",
             "The RL step in classic RLHF."),
            ("instructgpt", "Pre-trained models followed instructions poorly.",
             "SFT on demonstrations, a reward model on human rankings, then PPO.",
             "The blueprint of chat assistants."),
            ("cai", "Human labelling of harmful outputs does not scale.",
             "The model critiques and revises its own answers against a written constitution; AI feedback trains the preference model.",
             "Anthropic's Claude models; AI-feedback methods across the industry."),
            ("dpo", "RLHF's reward model and PPO loop are complex and unstable.",
             "Turn preference pairs into a simple classification-style loss on the policy itself.",
             "Widely used for preference tuning, including Llama 3's post-training."),
            ("cot", "Models answered multi-step problems in one jump.", "Show worked reasoning steps in the prompt.",
             "Reasoning modes in every frontier model."),
            ("grpo", "PPO needs a critic network as large as the model.",
             "Score a group of sampled answers and use each answer's advantage over the group average.",
             "DeepSeek-R1 and V4, and many open reasoning models."),
            ("r1", "Could reasoning be learned without human-written chains of thought?",
             "Large-scale RL with rule-checkable rewards; long reasoning emerges, then is distilled into smaller models.",
             "The template for 2025 and 2026 reasoning training."),
            ("llama3", "Documenting a full frontier training run in the open.",
             "Dense models from 8B to 405B on about 15T tokens, with DPO post-training.",
             "Reference numbers for data scale and post-training."),
            ("vit", "Images needed convolutional networks.", "Cut an image into patches and feed them to a Transformer as tokens.",
             "Vision encoders of multimodal LLMs."),
            ("clip", "Vision models needed fixed label sets.", "Train image and text encoders so matching pairs land close together.",
             "Image encoders that feed pictures into chat models."),
        ])),
    ],
})

# 10 Remaining --------------------------------------------------------------
sections.append({
    "id": "remaining", "nav": "Remaining",
    "kicker": "🛬 Remaining work · no rug-sweeping department",
    "title": "Remaining work and next steps",
    "intro": "Here's what this report can't tell you, and why.",
    "blocks": [
        {"type": "remaining", "pill": "3 limits",
         "title": "The research is done; three gaps cannot be closed from public sources today.",
         "summary": "None of them blocks reading the report.",
         "items": [
             ["Closed architectures", "OpenAI, Anthropic and xAI publish no architecture for their frontier models, and Google publishes one line. Those rows stay 🔒 until the makers say more."],
             ["Gallery-only rows", "Configs for Qwen4, Muse Spark Open, Gemma 4, GLM-5, MiniMax M4, Inkling 2 and Nemotron 3 were gated or timed out on 11 Dec 2026, so those cells rest on the Architecture Gallery's reading of the makers' files (label 📘)."],
             ["No independent review yet", "Nobody has fact-checked this report independently. You did not ask for one; one Sol 6.2 pass is ready if you want it."],
         ]},
        {"type": "steps", "heading": "👉 Your next steps", "items": [
            {"title": "Read sections 1, 6 and 8 first", "text": "The anatomy, Mixture of Experts and the matrix answer the question in ten minutes.", "meta": "Owner: you"},
            {"title": "Say \"with review\" for a fact-check", "text": "An independent pass on every table cell, like the 74-issue review of the attention course.", "meta": "Owner: you · optional"},
            {"title": "Say \"make it a course\" to go deeper", "text": "Any section can become a textbook chapter with worked numbers and Rust plus PyTorch code.", "meta": "Owner: you · optional"},
        ]},
    ],
})

# Appendix ------------------------------------------------------------------
app_rows = []
for k, v in sorted(P.items(), key=lambda kv: kv[1]["date"]):
    ref = f"[{v['arxiv']}](https://arxiv.org/abs/{v['arxiv']})" if v["arxiv"] else f"[PDF]({v['url']})"
    app_rows.append([f"**{v['nick']}**", v["title"], v["who"], v["date"], ref, SEC_NAMES[v["sec"]]])
sections.append({
    "id": "appendix", "nav": "Appendix", "unnumbered": True,
    "kicker": "🗄️ Receipts · for the skeptic in you",
    "title": "Appendix",
    "blocks": [
        {"type": "fold", "summary": f"📚 All {len(P)} papers in this report, oldest first ({n_arxiv} verified against the arXiv API)", "blocks": [
            table(["Paper", "Title", "First author", "First version", "Link", "Section"], app_rows,
                  note="Titles, first authors and dates come from the arXiv API (research/arxiv-verified.json). GPT-1 and GPT-2 are OpenAI PDFs, not on arXiv.")]},
        {"type": "fold", "summary": "🔬 How this report was checked", "blocks": [
            {"type": "list", "ordered": True, "items": [
                "Web search for every major model family released up to 11 Dec 2026, including closed models.",
                "Downloaded the LLM Architecture Gallery index (142 models, updated 10 Dec 2026) and 35 fact sheets, and parsed them with code (`research/gallery-*.json`).",
                f"Queried the arXiv API for all {n_arxiv} arXiv ids; every title, first author and date matched (`research/arxiv-verified.json`).",
                "Opened 9 model config files from Hugging Face and read the architecture fields directly (`research/configs/`, summary in `research/config-checks.txt`).",
                "Checked that the cited PDFs and pages answer (HTTP 200) on 11 Dec 2026; Hugging Face pages that timed out are cited through the gallery instead.",
                "Every number in the prose that comes from data is computed by `build_report.py`, not typed by hand.",
                "Not done: an independent reviewer pass (see Remaining work).",
            ]}]},
        {"type": "fold", "summary": "📖 Glossary", "blocks": [
            table(["Term", "Meaning"], [
                ["Token", "A piece of text (often part of a word) with an id in the vocabulary"],
                ["Embedding", "The vector a token id is turned into"],
                ["Query, key, value", "Three vectors per token: what it looks for, what it offers for matching, what it hands over"],
                ["Head", "One independent attention computation; models run dozens in parallel"],
                ["KV cache", "Stored keys and values of earlier tokens, kept so they are not recomputed"],
                ["Residual stream", "The running vector each layer adds its output to"],
                ["Dense model", "Every weight works on every token"],
                ["MoE", "Mixture of Experts: a router runs a few expert networks per token"],
                ["Active parameters", "Weights actually used for one token in an MoE model"],
                ["Context window", "How many tokens the model can see at once"],
                ["Sliding window", "Attention limited to the most recent tokens"],
                ["Linear attention", "Attention replaced by a fixed-size running memory"],
                ["SSM", "State-space model, such as Mamba: another fixed-memory sequence layer"],
                ["MTP", "Multi-token prediction: extra heads that guess tokens further ahead"],
                ["RLHF", "Reinforcement learning from human feedback"],
            ])]},
        {"type": "links", "items": [
            {"href": "../../courses/attention-is-all-you-need/index.html", "tag": "📘 Course", "title": "Attention Is All You Need, explained",
             "text": "The 2017 paper from zero, with Rust and PyTorch."},
            {"href": "https://sebastianraschka.com/llm-architecture-gallery/", "tag": "🖼️ Gallery", "title": "LLM Architecture Gallery",
             "text": "Diagrams and fact sheets for 142 models."},
            {"href": "research/config-checks.txt", "tag": "🧾 Receipts", "title": "Config checks",
             "text": "The architecture fields we read from each config."},
        ]},
    ],
})

spec = {
    "title": "The papers inside every LLM",
    "description": "Which research papers the architecture of 2026 LLMs rests on, explained simply, and which model uses which part.",
    "numbered": True,
    "hero": {
        "eyebrow": "📜 Field guide · as of 11 Dec 2026",
        "title": "The papers inside every LLM",
        "paint": "2017 skeleton, 2026 organs",
        "lede": "Every open model here is still the 2017 Transformer at heart. Most of its parts have been swapped for upgrades, each from its own paper. Here is the parts list, who invented each part, and which models use it.",
        "note": {"stamp": f"{n_arxiv} arXiv ids verified",
                 "headline": "Still a Transformer. Now with experts, compressed memory and extra residual streams.",
                 "text": f"{len(P)} papers, {len(MODELS)} open models, 6 closed families. ✅ = checked in a real config file; 🔒 = the lab won't say. 🕵️"},
    },
    "sections": sections,
    "footer": {"strong": "Built by Claude Opus 5.5 on 11 Dec 2026",
               "text": "Every arXiv id checked against arXiv; every ✅ cell read from a real config file. The closed models stayed closed despite our best puppy eyes. 🐶🔒"},
}

out_spec = HERE / "spec.json"
out_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"papers={len(P)} arxiv={n_arxiv} models={len(MODELS)} gallery2026={N26} dense2026={DENSE26}")
print("prevalence:", {k: v for k, v in PREV.items()})
print(f"kv ratio GPT-2 XL / V4-Pro = {KV_RATIO:.1f}; V4 CSA={V4_CSA} HCA={V4_HCA}; K3 KDA={K3_KDA} full={K3_FULL}; ML4 NoPE={ML4_NOPE}")
print(f"layers min {L_MIN[0]}={L_MIN[3]} max {L_MAX[0]}={L_MAX[3]}; RMSNorm {RMS_N}/{RMS_TOTAL}")

render = KIT / "render.py"
cmd = (["uv", "run", "--no-project", "--with", "latex2mathml", "python", str(render), str(out_spec), str(HERE / "index.html")]
       if shutil.which("uv") else [sys.executable, str(render), str(out_spec), str(HERE / "index.html")])
sys.exit(subprocess.call(cmd))
