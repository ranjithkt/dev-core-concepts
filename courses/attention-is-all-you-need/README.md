# 🤖 Attention Is All You Need, explained

A textbook-style course that climbs from zero to the 2017 Transformer paper (Vaswani et al., [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)), one idea per chapter, with SVG diagrams, the math built up slowly, and every example in **Rust (from scratch)** and **Python (PyTorch)**.

➡️ **Open [`index.html`](index.html) in a browser to start.** The course is plain HTML pages (no server, no JavaScript); math is rendered with the browser's built-in MathML.

## 🗂️ Layout

| Path | What |
|---|---|
| `index.html` | Course home: promise, syllabus, how chapters work |
| `chapters/NN-*.html` | The chapters, Part 0 to the capstone |
| `paper-map.html`, `notation.html`, `glossary.html` | Reference shelf |
| `code/rust/` | `attention_course` crate: every building block from scratch, zero dependencies, with tests |
| `code/python/` | The same in PyTorch, plus `check_against_rust.py`, which cross-checks every number |
| `raw/` | Provenance: `numbers.json` (every number on the pages, written by the Rust crate), `tiny_model.json`, the latest cross-check log |
| `build/` | The page builder (Python glue around the work-summary kit); `build/pages/*.py` hold the chapter content |

## 🔁 Rebuild everything

```bash
cd code/rust && cargo test && cargo run --release --bin numbers -- ../../raw && cd ../..
python -m venv .venv
.venv/Scripts/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/pip install latex2mathml numpy pillow
cd code/python && ../../.venv/Scripts/python check_against_rust.py > ../../raw/check_against_rust.txt && cd ../..
.venv/Scripts/python build/build.py
```

On Linux or macOS use `.venv/bin/...`. The builder needs the work-summary kit at `~/.agents/work-summary-kit`.
