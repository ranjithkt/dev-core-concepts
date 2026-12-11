# 📜 The papers inside every LLM

Which research papers the architecture of today's LLMs is built from, explained in plain words, and which model uses which part, as of 11 Dec 2026.

➡️ Open [`index.html`](index.html) in a browser.

## What is here

| File | What it is |
|------|------------|
| `index.html` | The report, rendered with the work-summary kit |
| `build_report.py` | Builds `spec.json` from the research files and renders `index.html`; every number in the prose that comes from data is computed here |
| `spec.json` | The generated kit spec |
| `research/arxiv-verified.json` | Title, first author, date and author count for every arXiv id, fetched from the arXiv API |
| `research/gallery-index-2026-12-10.json` | Sebastian Raschka's LLM Architecture Gallery index (142 models), parsed |
| `research/gallery-fact-sheets.json` | 35 gallery fact sheets and concept pages, parsed (specs, related concepts, source links) |
| `research/configs/` | Model `config.json` files opened directly from Hugging Face on 11 Dec 2026 |
| `research/config-checks.txt` | The architecture fields read from those configs |

## Rebuild

```powershell
python build_report.py
```

The script calls the work-summary kit's `render.py` through `uv run --no-project --with latex2mathml` (for the one math block) when `uv` is installed. Set `WORK_SUMMARY_KIT` if the kit is not in `~/.agents/work-summary-kit`.

## Labels used in the model matrix

- ✅ config: the cell was read from the maker's `config.json` (in `research/configs/`).
- 📘 documented: the maker's report, model card or config as summarized by the Architecture Gallery.
- 🔎 press only: no maker documentation, only press reports.
- 🔒 undisclosed: the maker publishes no architecture.
