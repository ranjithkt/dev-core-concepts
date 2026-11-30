"""The course's table of contents and the page skeleton every chapter shares."""

from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
CSS = (COURSE / "build" / "course.css").read_text(encoding="utf-8")

PARTS = {
    "0": "Part 0 · Orientation",
    "I": "Part I · Foundations (zero ML assumed)",
    "II": "Part II · The Transformer, piece by piece",
    "III": "Part III · Why it works, how it was trained, what it scored",
    "IV": "Part IV · From the paper to the LLMs you use",
    "V": "Capstone",
}

# (slug, number, title, part, emoji, one-line teaser, paper sections)
CHAPTERS = [
    ("00-welcome", "00", "Welcome, and the paper in one picture", "0", "🗺️", "What the paper did, why it matters, how this course climbs to it.", "whole paper"),
    ("01-the-job-tokens", "01", "The job: translating sequences of tokens", "I", "🔤", "Sequence transduction, tokens, byte-pair encoding, one token at a time.", "§1, §3, §5.1"),
    ("02-vectors-matrices", "02", "Vectors and matrices for engineers", "I", "📐", "Shapes as types, the dot product as similarity, matmul as many dot products.", "notation everywhere"),
    ("03-neural-nets", "03", "Neural networks and learning in one chapter", "I", "🧠", "Layers, ReLU, loss, gradients, backprop: learning as walking downhill.", "§3.3, §5"),
    ("04-softmax-loss", "04", "Softmax, cross-entropy and perplexity", "I", "🎲", "Turning scores into probabilities and measuring how wrong they are.", "§3.2.1, §3.4, Table 3"),
    ("05-embeddings", "05", "Embeddings: tokens become vectors", "I", "🧲", "Lookup tables, meaning as geometry, and weight tying.", "§3.4"),
    ("06-before-2017", "06", "The world before 2017: RNNs and the first attention", "I", "🏚️", "Recurrence, LSTMs, seq2seq, Bahdanau attention, convolutions.", "§1, §2"),
    ("07-qkv", "07", "Attention as a soft dictionary lookup", "II", "🔍", "Queries, keys and values, with the running example.", "§3.2"),
    ("08-scaled-dot-product", "08", "Scaled dot-product attention", "II", "⚖️", "Equation 1 and the √d_k mystery, solved with footnote 4.", "§3.2.1, footnote 4"),
    ("09-multi-head", "09", "Multi-head attention", "II", "🐙", "Eight small heads instead of one big one, at the same cost.", "§3.2.2"),
    ("10-masks-three-uses", "10", "Masks, and the three jobs attention does", "II", "🎭", "No peeking at the future; self, masked self and cross attention.", "§3.1, §3.2.3"),
    ("11-ffn-residual-norm", "11", "Feed-forward, residuals, LayerNorm, dropout", "II", "🧱", "The plumbing around attention: Add & Norm.", "§3.1, §3.3, §5.4"),
    ("12-positional-encoding", "12", "Positional encoding", "II", "🌊", "Why order vanishes, and how sine waves bring it back.", "§3.5, Table 3 (E)"),
    ("13-full-architecture", "13", "Assembling Figure 1", "II", "🏗️", "One sentence through the whole model, and counting 65 million parameters.", "§3, §3.4, Figure 1"),
    ("14-why-self-attention", "14", "Why self-attention: Table 1 in Big-O", "III", "📊", "Complexity, parallelism and path length.", "§4, Table 1"),
    ("15-training", "15", "Training: data, Adam, warmup, regularization", "III", "🏋️", "Batches of 25,000 tokens, equation 3, dropout and label smoothing.", "§5"),
    ("16-decoding", "16", "Inference: greedy, beam search, length penalty", "III", "🔦", "How a probability machine writes a sentence.", "§6.1"),
    ("17-results", "17", "Reading the results: BLEU, FLOPs, Tables 2 to 4", "III", "🏆", "What 28.4 BLEU means and what every ablation row teaches.", "§6, Tables 2-4"),
    ("18-what-heads-learned", "18", "What the heads learned, and spot the bug", "III", "🔬", "Figures 3 to 5, interpretability caveats, and three slips in the paper.", "§4, Figures 3-5"),
    ("19-decoder-only-and-modern-blocks", "19", "From encoder-decoder to decoder-only LLMs", "IV", "🧬", "GPT, BERT, T5; Pre-LN, RMSNorm, SwiGLU, RoPE, GQA.", "beyond the paper"),
    ("20-scaling", "20", "Scaling: from 65 million to hundreds of billions", "IV", "🚀", "Scaling laws, compute budgets, data, MoE, and how chat models are made.", "beyond the paper"),
    ("21-inference-at-scale", "21", "Inference at scale: KV cache, long context, sampling", "IV", "⚡", "Why context costs n², FlashAttention, quantization, speculative decoding.", "beyond the paper"),
    ("22-capstone", "22", "Capstone: read the paper with me", "V", "🎓", "Section by section, every sentence linked to its chapter; the final quiz.", "whole paper"),
]

REFERENCE = [
    ("paper-map", "🧭 Paper map", "Every section, equation, table and figure, and the chapter that explains it."),
    ("notation", "🔣 Notation cheat sheet", "Every symbol in the paper: d_model, d_k, h, N, d_ff, P_drop, ε_ls..."),
    ("glossary", "📚 Glossary", "Every term, one plain sentence each, with a link to where it is taught."),
]

TOTAL = len(CHAPTERS)


def chapter_href(slug: str, from_root: bool) -> str:
    return f"chapters/{slug}.html" if from_root else f"{slug}.html"


def ref_href(slug: str, from_root: bool) -> str:
    return f"{slug}.html" if from_root else f"../{slug}.html"


def index_of(slug: str) -> int:
    return next(i for i, ch in enumerate(CHAPTERS) if ch[0] == slug)


def nav_cards(slug: str) -> str:
    i = index_of(slug)
    cards = []
    if i > 0:
        p = CHAPTERS[i - 1]
        cards.append(f'<a href="{p[0]}.html"><small>⬅️ Previous · Chapter {p[1]}</small><strong>{p[4]} {p[2]}</strong></a>')
    cards.append('<a href="../index.html"><small>🏠 Course home</small><strong>Table of contents</strong></a>')
    if i + 1 < len(CHAPTERS):
        n = CHAPTERS[i + 1]
        cards.append(f'<a href="{n[0]}.html"><small>Next · Chapter {n[1]} ➡️</small><strong>{n[4]} {n[2]}</strong></a>')
    return f'<nav class="chapter-nav" aria-label="Chapter navigation">{"".join(cards)}</nav>'


def reference_page(slug: str, title: str, paint: str, lede: str, sections: list[dict], joke: str) -> dict:
    """A root-level reference page (paper map, notation, glossary) with links back into the course."""
    from .core import rich
    others = " · ".join(f"[{t}]({s}.html)" for s, t, _ in REFERENCE if s != slug)
    return {
        "title": title,
        "description": f"Attention Is All You Need, explained: {title}.",
        "extraCss": CSS,
        "hero": {
            "eyebrow": "📚 Reference shelf",
            "title": title,
            "paint": paint,
            "lede": {"html": f'<p class="lede">{rich(lede)}</p>'},
            "note": {
                "stamp": "📄 arXiv:1706.03762v7",
                "headline": "🧭 Navigate",
                "text": [{"html": rich("[🏠 Course home](index.html) · [🗺️ Chapter 00](chapters/00-welcome.html)")}, {"html": rich(others)}],
            },
        },
        "sections": sections,
        "footer": {"strong": "Attention Is All You Need, explained", "text": joke},
    }


def chapter_page(slug: str, paint: str, lede: str, learn: list[str], sections: list[dict], joke: str) -> dict:
    """Wraps a chapter's sections in the shared hero, navigation and footer."""
    from .core import rich
    i = index_of(slug)
    _, num, title, part, emoji, teaser, paper = CHAPTERS[i]
    prev_link = f"[⬅️ {CHAPTERS[i - 1][1]}]({CHAPTERS[i - 1][0]}.html) · " if i > 0 else ""
    next_link = f" · [{CHAPTERS[i + 1][1]} ➡️]({CHAPTERS[i + 1][0]}.html)" if i + 1 < len(CHAPTERS) else ""
    nav_section = {
        "id": "where-next", "nav": "Next ➡️", "kicker": "🧭 Keep climbing", "title": "Where to next",
        "blocks": [{"type": "html", "html": nav_cards(slug)}],
    }
    return {
        "title": f"Ch {num} · {title}",
        "description": f"Attention Is All You Need, explained. Chapter {num}: {title}. {teaser}",
        "extraCss": CSS,
        "hero": {
            "eyebrow": f"{emoji} {PARTS[part]} · Chapter {num}",
            "title": title,
            "paint": paint,
            "lede": {"html": f'<p class="lede">{rich(lede)}</p>'},
            "note": {
                "stamp": f"📄 Paper: {paper}",
                "progress": {"done": i + 1, "total": TOTAL, "label": f"Stop {i + 1} of {TOTAL} on the climb"},
                "headline": "🎯 By the end of this chapter you can",
                "text": [{"html": rich("• " + x)} for x in learn]
                + [{"html": rich(f"{prev_link}[🏠 Home](../index.html){next_link}")}],
            },
        },
        "sections": sections + [nav_section],
        "footer": {"strong": "Attention Is All You Need, explained", "text": joke},
    }
