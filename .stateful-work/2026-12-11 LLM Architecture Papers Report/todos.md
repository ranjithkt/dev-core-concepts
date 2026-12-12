# todos.md

## Phase 0: intake
- [x] Create state folder, capture prompt #01
- [x] Owner confirms the task template: "go" (#02) → defaults: reports/llm-architecture-papers/, no code, no review child

## Phase 1: research (web, primary sources first)
- [x] Landscape scan: web searches (DeepSeek V4, Qwen, Meta Muse, Gemma 4, GPT-6 Astra, Claude 5, Gemini 4 Argon, Kimi K3, GLM-5, Grok)
- [x] Gallery index (Raschka, updated 2026-12-10, 142 models) and 35 fact sheets parsed → research/gallery-*.json
- [x] Attention-mechanism distribution page: .md companion 404s → prevalence computed by the build script from the gallery index instead
- [x] Paper canon: 84 arXiv ids + Engram 2601.07372 verified by arXiv API (research/arxiv-verified.json, 85 entries)
- [x] Closed models: disclosures collected (insights.md)
- [x] Primary configs: 9 saved to research/configs/; links checked with curl (20 URLs)
- [x] Research trail in reports/llm-architecture-papers/research/

## Phase 2: build the report
- [x] Read kit sensitive/README.md and README
- [x] build_report.py → spec.json → index.html: hero, summary, anatomy flow + paper timeline table, skeleton, standard kit (+ YaRN recompute table), KV cache (+ KV chart), long context (+ layer pattern table), MoE (+ active % chart), 2026 frontier, who-uses-what (2 matrices, prevalence chart, closed table), training, remaining, appendix (87 papers, method, glossary, links)
- [x] Render: no kit warnings (em dash, navy, layout checks pass)
- [x] Desktop screenshots (1400px, 14 segments via CSS offset) and phone (380px iframe) checked; fixed list-in-cell bug, matrix minWidth, emoji square colors, "every open model" wording, Nemotron layer-count caption, GLM-5.4 MoE count

## Phase 3: close
- [x] Add report row to repo README + report README
- [x] Commit + push: ff3bcf4 on main (pulled first, already up to date)
- [x] Completion summary to owner

## Phase 4: owner #04 "texts stop halfway" (screenshot)
- [x] Identify screenshot source: ensemble tracker (~/Rust/ensemble-tracker, controls.js html control, intro "A custom card. The agent got creative"), not the work-summary kit or this report
- [x] Root cause: tracker controls.css `.cards[data-cols="1"] > .card { columns: 3 340px }` + `.card > * { break-inside: avoid }`; html card has one child div.free → all text in column 1, columns 2-3 empty

### Verification and delivery
- [x] Recover saved measurements for the old tracker example and initial fix at 1400, 2560 and 380 px. Verify report and exact live input separately below.
- [x] Check The goal before the change at six widths and on resize. Confirm the LLM report reads correctly.
- [x] Fix the cause in shared tracker controls, refresh template outputs and the exact page without changing JSON. Validate rendering, colors and reproducibility.
- [x] Deliver the CSS and tracker outputs on Rust master (f08b0433eb). Verify upstream and staged product diff unchanged. Include the checker and closeout records in the dev-core-concepts main commit.

## #08 report width
- [x] Trace screenshot text and widths through generator and shared CSS.
- [x] Measure the original paragraphs against the adjacent table, then update the kit so matching text uses the available width.
- [x] Rebuild the five examples, standalone template and exact report. Check the same geometry, content identity, phone scrolling and colors.
- [x] Push the kit, pull in WSL, tag and validate a generic packet. Push report and records, preserving unrelated files.
