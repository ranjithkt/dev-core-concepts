# insights.md

## Intake (2026-12-11)
- Owner asked for confirmation of understanding first → task template sent; owner said "go" (#02) → defaults apply: location reports/llm-architecture-papers/, no code, no review child (owner did not say "with review").
- Gap: model knowledge ends June 2026; six months of releases (to 2026-12-11) need web research; the report must say which facts came from where.
- Closed frontier models do not publish architectures; the matrix needs three labels (confirmed, reported, undisclosed) so the owner never reads a guess as fact.
- "At that level" read as: papers whose idea is a building block inside the model plus a shorter tier of training-recipe papers.
- #03 "Tool loaded." logged verbatim; looks like a harness echo, no action.

## Research findings (web search, 2026-12-11; verify against primary sources before the report)
- Landscape as of Dec 2026 (secondary sources, need primary checks):
  - DeepSeek V4 (April 2026): Pro 1.6T total / 49B active, Flash 284B / 13B, 1M context; hybrid attention CSA (Compressed Sparse Attention) + HCA (Heavily Compressed Attention) alternating; mHC (Manifold-Constrained Hyper-Connections) replaces residual; Muon optimizer; keeps DeepSeekMoE + MTP. Model card PDF fe-static.deepseek.com/chat/transparency/deepseek-V4-model-card-EN.pdf; HF blog huggingface.co/blog/deepseekv4; arXiv 2606.19348 claimed ("DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence").
  - Qwen: Qwen3-Next (Sep 2025) introduced 3:1 Gated DeltaNet : gated attention hybrid + 512 experts; Qwen3.5 (Feb 2026, flagship 397B-A17B), Qwen3.6 (Apr 2026, 27B dense and 35B-A3B), Qwen3.8 (27B dense; Flash-Next 125B-A6B with "Qwen Sparse Attention" QSA); Qwen4 (Qwen4-Max Nov 16 2026?, Qwen4-35B-A3B Dec 3 2026 with n-gram embedding + MTP?) unverified.
  - Meta: Muse Spark (Apr 8 2026), proprietary, architecture withheld; "Muse Spark Open" 816B/42B claimed by one blog, unverified. Llama 4 (Apr 2025) is the last Llama with public architecture.
  - Gemma 4: arXiv 2607.02770 tech report; model card ai.google.dev/gemma/docs/core/model_card_4: sizes E2B, E4B, 12B, 26B A4B (MoE 128 experts, 8 active + 1 shared), 31B; local sliding window interleaved with global attention, last layer global; global layers unified K and V + "Proportional RoPE"; Per-Layer Embeddings on small models.
  - OpenAI: GPT-6 Astra (Sep 3 2026), Astra Pro; GPT-5.5, GPT-5.6 (Luna, Terra, Sol variants) earlier; architecture undisclosed. gpt-oss (Aug 2025) is OpenAI's open-weight with published architecture.
  - Anthropic: Claude 5 family: Mythos 5, Fable 5, Sonnet 5 (June 2026), Opus 5 (Jul 24 2026); later 5.x (environment shows Opus 5.5, Fable 5.2, Sonnet 5.5, Haiku 5.5); architecture undisclosed.
  - Google Gemini 4 Argon model card: sparse MoE transformer, multimodal, 1M context, TPUs, JAX + Pathways.
  - Kimi K3 (Moonshot): 2.8T / 104B active, 1M context, 3:1 Kimi Delta Attention : gated MLA, NoPE everywhere, Block Attention Residuals, Stable LatentMoE, 16 of 896 experts; repo github.com/MoonshotAI/Kimi-K3; K3.1 Pro later (Nov 2 2026?).
  - GLM-5 (Zhipu, arXiv 2602.15763): MoE 744B / 40B active, 256 experts, MLA + DeepSeek Sparse Attention; GLM-5.1 same arch; GLM-5.2 adds IndexShare DSA.
  - Others named: Tencent Hy4 (770B/49B), Thinking Machines Inkling 2 Small (594B/17B), Mistral Large 4 (~1T MoE), Nemotron 3.5 Super VL.
- arXiv API check (scratchpad scripts/arxiv.json): 84 of 84 ids found, titles/first authors/dates match. Engram = arXiv 2601.07372 (DeepSeek-AI + PKU, 2026-01-12), found by search, not yet in the API batch.
- Primary configs opened (HF config.json, 2026-12-11) → label "checked": DeepSeek V3 (MLA kv_lora 512, 256 experts top-8 + 1 shared, MTP 1, YaRN, noaux_tc), DeepSeek V4-Pro (hc_mult 4 + 20 Sinkhorn iters = mHC, 384 experts top-6 + 1 shared, compress_ratios 4/128 = CSA/HCA, index_topk 1024, sliding_window 128, MTP 1, YaRN to 1M), gpt-oss-120b (18 sliding 128 + 18 full alternating, GQA 64q/8kv, 128 experts top-4, YaRN x32), Mistral Large 4 (MLA, indexer top-2048 with shared indexers, NoPE every 4th layer, 128 experts top-4 + 1 shared, YaRN to 1M), Qwen3.5-397B (45 linear + 15 full = 3:1, attn_output_gate, GQA 32q/2kv, 512 experts top-10 + shared, MTP 1, partial RoPE 0.25), Kimi K3 and K3.1 Pro (full attn every 4th layer of 93 = 3:1 KDA, MLA with NoPE + output gate, 896 experts top-16 + 2 shared, activation "situ", no MTP), Tencent Hy4 (gated MLA + DSA with shared indexers, hc_mult 4, learnable attention sink, qk_norm, 256 experts top-8 + 1 shared), Amazon Ergo (GQA 64q/8kv, local window 512, 256 experts top-8).
- Gated or unreachable configs (marked "documented" via gallery/maker report instead): Qwen4, Muse Spark Open (gated 401), Nemotron 3, GLM-5, Gemma 4, MiniMax M4, Inkling 2, DeepSeek V4.1-Flash.
- Closed models as of 2026-12-11: OpenAI GPT-6 Astra (2026-09-03, system card covers safety, no architecture; blog rumors of MoE or looped depth unverified); Anthropic Claude 5 family (Mythos 5, Fable 5 / 5.1, Sonnet 5, Opus 5 2026-07-24; this session runs on Opus 5.5), no architecture published; Google Gemini 4 (Argon 2026-10-01 to partners, Hydrogen 2026-11-12, Neon, Carbon): model card says sparse MoE transformer, multimodal, 1M context; Meta Muse Spark (2026-04-08) proprietary, but Muse Spark Open 816B-A42B (2026-10-15) open; xAI Grok 4.6 (2026-08) ~1.5T per Musk, no tech report; last documented xAI arch = Grok-1 (MoE 8 experts top-2) and Grok 2.5 open weights.
- Gallery data for charts: KV cache per token (bf16) and active % per model from the fact sheets (scripts/gallery_models.json).
## Build (2026-12-11)
- Report: C:\Repos\dev-core-concepts\reports\llm-architecture-papers\ (build_report.py → spec.json → index.html via kit render.py with uv for math). Build prints papers=87, arxiv=85, models=21, gallery2026=103, MoE 78/103 (GLM-5.4 counted via fact-sheet decoder type; its one-line summary omits "active"), dense max 33B.
- Kit gotcha: a table cell given as a list renders as a Python list repr ("['a', 'b']"); cells must be one string or {html}. Fixed pcell.
- Headless Edge: --dump-dom gave 0 bytes; screenshots work with Start-Process --headless=new --user-data-dir=<scratch> --screenshot; a 26000px window shows tile artifacts and does not reach page end; crop with the attention course .venv Pillow.
- Content decisions: "every open model" (not "every model") since closed models are undisclosed; a dash cell = not listed in sources read, not proof of absence; Nemotron layer count 108 counts Mamba, attention and MoE layers separately (caption says so).
- Best secondary index: Sebastian Raschka's LLM Architecture Gallery (sebastianraschka.com/llm-architecture-gallery/, llms.txt dated 2026-11-30, 135 fact sheets). Use it for coverage, then confirm key facts in configs, model cards and papers.

## Close (2026-12-11)
- Delivered: reports/llm-architecture-papers/index.html (87 papers, 85 arXiv-verified; 21 open models + 6 closed families), commit ff3bcf4 pushed to main. No independent review run (owner did not ask); offered.

## Owner #04: half-width text (2026-12-11 19:30)
- Screenshot = ensemble tracker page (trader-news run registry), section type html; tracker lives in ~/Rust/ensemble-tracker (Windows link C:\Users\ranji\.agents\ensemble-tracker), repo github ranjithkt/Rust.
- Cause: single-card rows switch to CSS columns (3 x >= 340px) so field lists flow; every direct card child has break-inside: avoid; html control wraps all agent HTML in one div.free → one unbreakable block stays in column 1 (text ends at about one third of card width).
- Work-summary kit has a similar pattern only in decision-grid.stack .facts (columns 300px 3, each fact avoid-break); this report uses no decision cards.
- Edge headless --dump-dom gives 0 bytes; measuring via CDP (node 22 global WebSocket + fetch) on port 8090 works.

## #07 pre-edit assessment after handoff
- Scope and evidence: #04 describes early wrapping. The saved measurements show 408 of 1289 px used in example section 10. The affected registry section 2 is type html with a 1,063-character HTML body. The report is a separate renderer. Its bounded intro text is deliberate, so check actual clipping before changing anything there.
- Callers: make_tracker.py new/refresh embeds controls. On page load render builds cards for both forms of html input, then balance sets the card count across on load and resize. Fields, grid tables, prose and custom content have different break constraints.
- States: a narrow card naturally fits a single column. A wide card with one unbreakable content wrapper can leave two empty columns. Previous attempt adds height measurements in a resize loop, including unrelated large grids. Prefer a rule based on content type if the same case is fixed without forcing per-card layout.
- Failure and restart: copying an old scratch version back would lose concurrent updates. Refresh the latest registry using the official helper and verify data before/after. Reopening a standalone page must retain the correction. Never touch trading services, business logic or working data. Other staged code must stay intact.
- Test table:

| Case | Independent expected result |
| --- | --- |
| Original then refreshed The goal and short example | Reproduce wasted space on desktop, then use the available card width |
| Multiple items, custom tone, long text, resize and reload | Text retained in reading order, no horizontally clipped paragraphs or unexpected page scroll |
| Structured fields and grid | Preserve layout, table scroll and accessible text |
| Report on desktop and mobile | No clipped text or SVG labels |
| Same page refreshed twice | Identical bytes on second run and original embedded data intact |

- Python Playwright absent. Existing Node/Edge layout check is usable. Scratch contains temporary browser profile files and private copies, which must be removed before staging.

## Baseline evidence and approach
- Edge Node pipe transport timed out on Windows (Target.createTarget). The test now uses the first available reserved loopback port from Get-NetTCPConnection, 8090 this run. It checks hidden and offscreen text, SVG bounds, JSON-to-DOM text and custom card widths rather than counting the header circles as clipped text.
- Live The goal = 408 of 1287 usable pixels at 1400, 440/911 at 1024, 762/2350 at 2560. All 1,021 characters present. Early attempt spreads the same text into narrow newspaper columns and measures every card on resize. Its wide bounding rectangle hid the split in the prior checker. Avoid it by allowing internal columns only for multiple independent fields. A whole paragraph, plain or custom, needs the available width.
- Exact report = 2,115 rendered text nodes at 320/380/768/1024/1400/2560 and back to 1400. Zero clipping, offscreen or SVG findings. No report or work-summary kit change justified.
- Concurrent Rust worktree has 45 unrelated staged files, plus state updates. Keep non-state staging intact and out of the commit. Check deployment status and repository hooks before landing.

## Applied and verified
- Single CSS selector in ensemble-tracker/controls.css restricts internal columns to multiple sibling fields. No JS change needed. make_tracker.py refresh applied to the current registry and example. Their embedded JSON SHA-256 prefixes before and after matched (1d251a1e60c0fe4b and 31da9f14ee5dcab8). A second refresh produces identical bytes.
- Validated exact standalone pages with Edge at 1400, 380, 768, 1024, 2560, 320 and 1400 again. The goal used 1287/1287, 303/303, 655/655, 911/911, 2350/2350 and 243/243 usable pixels. All 1,021 characters intact. The example, LLM report and a fixture with custom-tone item lists, prose, fields and a scrollable table passed. Inspected actual desktop and mobile captures. The script checks text bounds without counting overflowing decorative circles.
- node --check and make_tracker.py check passed. Warnings: existing custom scoreboard in sample and older log stamp on run page. No data or operational status changes. Scanned 60 tracker colors and 109 report colors, zero forbidden colors or em dashes. Private copies, superseded test helpers and disposable Edge profiles removed, port 8090 free. Re-run via node scratch/layout_check.mjs <absolute tracker path> <absolute example path> <absolute report path> with Windows Node 22 and Edge.
- Repo rule requires all state folders on every commit. Rust has updates at root and trader-hub. The one staged state log is contained in its working copy. Keep the staged 44 product files separate using a path-limited commit and verify identical staged trader-news diff SHA-256 d677debc86e5f2c8363ad93c35fc112924b4f182d536aae4686387c4597ac02b. No deploy or install active.

## Completion Summary
- Fixed the tracker template and refreshed its example and the actual registry. Rust master equals origin/master at f08b0433eb. The owner's all-state rule included 709 root and nested state records. Verified that only controls.css and example.html changed outside state folders and the staged product diff hash stayed identical after push.
- The early wrapping came from applying field columns to prose. The report itself needs no changes. Tracker log age and sample custom control warnings predate this correction. Other saved copies of this standalone tracker would require their own refresh.
- New verification command in this task folder: node scratch/layout_check.mjs <tracker> <example> <report>. Node syntax and desktop, tablet, phone, resize and color tests passed. No open layout issue on the supplied case. A tab loaded before refresh needs a reload.

## #08 pre-edit analysis
- Why: earlier checks found text clipping, but a half-width paragraph can show every character. The owner supplied the exact report and the text at #kv, overriding #07's conclusion that the report needed no change.
- Source and callers: build_report.py calls the standard work-summary-kit renderer. It inlines base.css and controls.css into index.html. There is no per-report width rule. main.shell uses up to 2400px but main section > p limits body text to 1180px. The intro, bullets, diagram captions and remaining-work text also have independent limits.
- Twins and scope: remove prose limits in the main reading area. Keep grid structure, visual dimensions, content, mobile gutters, table scrolling and centered header/footer sizes. Do not stretch short lines or justify final lines.
- Lifecycle and failure: a single edit to index.html disappears on regeneration. Fix the source, bump version and rebuild the HTML using unchanged data. A stale Windows or WSL copy can reintroduce the issue. Verify both clones and a generic sync packet, without machine material.
- Test matrix:

| Input | Expected evidence |
| --- | --- |
| Original report, 2000 and wider | Reproduce 1180px text beside a wider table frame |
| Rebuilt report | Three KV paragraphs align with table, all independent text blocks use parent width, real text flows toward right edge |
| Narrow then desktop again | No page overflow, table scroll remains contained, widths restored |
| Report body and spec against HEAD | Same content, links and research |
| Kit examples and packet | Clean rendering, repeatable output and verified manifest |

## #08 measured result
- Baseline Edge at 2000px: 1937px table against three 1180px paragraphs. At 2560px: 2400px against 1180px. The old clipping check missed this.
- Removed the separate paragraph, intro, bullet, remaining text and diagram caption limits from shared base.css/controls.css. Retained shell, hero/footer, diagrams and table frames. Updated the width note and version 2026-12-11.1.
- Rebuilt all five examples and work-summary-template.html via uv with latex2mathml, plus the exact report via build_report.py. No warnings, spec and HTML bodies unchanged. Layout test now exercises 63 report text blocks, actual text rectangles and paragraph edges against the table. Widths 320, 380, 768, 1024, 1400, 2000, 2222, 2560 and back to 2000 all passed on the report and all examples. At 2000 all three widths now 1937px. At 2560 they use all 2400px. Inspected both desktop and mobile output.
- Corrected two test false positives: rotated SVG labels must be compared in screen coordinates, and a sample work item identifier AB#123456 is text, not a color. Style and paint colors pass and em dash count is zero.
- The sync packet preserves the receiving machine's local changes by identifying its base and requiring a merge if different. Deliver a validated generic archive outside Git.

## #08 Completion Summary
- Exact report and kit fixed. Change is in the template CSS, so regeneration keeps the width. The report has only style and generator metadata changes. Original spec SHA-256 03faa09a40c2a7af918504172cfa160fb85fc8190cddfe5c3ce7c76888c66abf matches the rebuilt spec. All 2,115 displayed text nodes remain.
- Windows and WSL agent-artifacts main and tag kit-sync/2026-12-11.1 at 35c0638. Packet built from kit-sync/2026-12-04.2 using build_packet.py --tag. Script checked patch reproduction. CheckOnly passed, all 15 manifest files matched, zip CRC and manifest verified for the packet in C:\Users\ranji\Downloads\work-summary-kit-sync-2026-12-11.1.zip. Generic notes only, no sensitive directory. No external transfer attempted.
- Closed test Edge, checked port free and removed captures and profile. Only the updated checker, four records and rebuilt report belong in this commit. Unrelated Obsidian files untouched.
