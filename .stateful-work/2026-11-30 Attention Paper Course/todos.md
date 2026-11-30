# todos.md

## Phase 0: Intake
- [x] Capture prompts #01-#07 verbatim
- [x] Read the whole paper (15 pages) from extracted text; note sections, equations, tables, figures, quirks
- [x] Inspect repo conventions and the work-summary kit (raw HTML blocks allowed: SVG + MathML feasible)
- [x] Language decided: both Rust and Python/PyTorch for every example (#06); Python fine where needed (#05)
- [x] Owner said go (#06): choices 1 and 2 OK, Part IV = 3 full chapters
- [x] Kit side task (#06, #07): backup to C:\Users\ranji\.agents\work-summary-kit.backup-2026-11-30 (6 files, hashes equal); zip found older (lost controls, navy); ported only the h1 .paint descender fix + h1 margin; re-rendered example + template; agent-artifacts commit ae479e0 pushed; WSL clone pulled

## Phase 1: Build pipeline
- [x] .venv with torch 2.15.0+cpu, numpy 2.5.5, latex2mathml 3.81.1 at courses/attention-is-all-you-need/.venv (gitignore still to add)
- [x] Rust crate modules (26): error, matrix, softmax, mask, attention, multi_head, positional, layers, rng, transformer, json, bpe, mlp, embedding, rnn, complexity, params, optim, schedule, label_smoothing, decoding, bleu, scaling, modern, kv_cache, sampling. cargo test: 89 passed; clippy -D warnings clean
- [x] example.rs (running example "the cat sat", d_model 4) + rng.normal + layers::dropout + src/bin/numbers.rs writing raw/numbers.json and raw/tiny_model.json (ran OK; key numbers sane; course .gitignore added)
- [x] Python mirror code/python/attention_course (tokenize_bpe, basics, learning, rnn, attention, layers, transformer, training, decoding, bleu, modern, scaling) + check_against_rust.py: 105 of 105 checks pass (log raw/check_against_rust.txt); tiny model logits match torch.nn.Transformer layers to 1.1e-15
- [x] Builder written: build/build.py (renders via kit, then scans em dash, navy hex/rgb, broken local links), build/lib/{core,course,svg,highlight,snippets}.py, build/course.css. Page modules live in build/pages/<index|chNN|paper_map|notation|glossary>.py with build(N) -> kit spec
- [x] pages/index.py + pages/ch00.py rendered; headless-Edge screenshot checked (diagrams, MathML eq, tables OK); fixed literal *asterisks*, flag emoji, cramped rotated label; build now scans for both
- [x] Write pages ch01..ch06 (M1 content), build (all clean except forward links), screenshots of ch01/ch02 checked (fixed char-row overflow); course README + root README row added
- [x] Commit + push M1: 2333a72 on main (82 files; .obsidian/ left untracked)
- [x] M2 pages ch07..ch13 written + built clean (build.py converts "NaN"/"Infinity" strings back to floats; lib/paper.py holds Tables 2-4 transcribed once)
- [x] Screenshot ch13 Figure 1 + ch12 heat map, fixed arrows through labels, dense heatmap pills, jagged wave; M2 pushed: 9c73e0c
- [x] M3: ch14-ch18 written, built clean, screenshots checked (ch16 tree OK; ch17 scatter edge labels and ch18 arcs fixed); accuracy fixes (eight authors, NIPS 2017); pushed 98f9f3a
- [x] M4: ch19-ch22 + paper-map, notation, glossary; all 27 pages build with 0 problems; pushed 0a3afe6
- [ ] Polish later: say "NIPS 2017 (now NeurIPS)" in index stats + ch06 timeline
- [ ] Rust crate attention_course (no deps, rust-engineering skill): Matrix type with shape-checked ops, stable softmax, masks, scaled dot-product, multi-head, sinusoidal PE, FFN, LayerNorm, dropout-free forward pass of a tiny encoder-decoder, LR schedule, param counter (65M/213M), label smoothing, greedy + beam search over a toy table; ANCHOR regions for page snippets; tests pin every page number; bin numbers writes raw/numbers.json
- [ ] Python mirror (PyTorch): same functions, ANCHOR regions; check_against_rust.py asserts agreement with raw/numbers.json (and with torch built-ins such as F.scaled_dot_product_attention, nn.MultiheadAttention)
- [ ] Builder: blocks (p, callout, code pair Rust|Python, quiz, paper quote), SVG helpers with fixed non-navy palette, MathML via latex2mathml, tiny syntax highlighter, nav (prev/next + TOC), course.css as extraCss; renders all pages via kit with zero warnings
- [ ] Checks script: navy scan over all generated HTML/SVG colors, em-dash scan, internal link check

## Phase 2-5: Content milestones (commit + push each, with .stateful-work)
- [ ] M1 index + 00-06: learner reads shapes like types, dot product = similarity, softmax/loss/perplexity, embeddings, RNN limits
- [ ] M2 07-13: QKV, eq. 1, footnote 4 derivation, multi-head, masks, FFN, Add & Norm, PE with linear-shift proof, full assembly + 65M count
- [ ] M3 14-18: Table 1, Adam + eq. 3 warmup, dropout, label smoothing, beam search, checkpoint averaging, Tables 2-4, Figures 3-5, paper quirks
- [ ] M4 19-22 + paper-map, notation, glossary: Part IV full content (3 chapters), capstone read-through, final quiz
- [ ] candle peek crate (small, compile-verified) or a stated reason it was dropped

## Phase 6: Verify and ship
- [x] Cross-check quotes + equations: 61/61 quotes verified (59 automatic vs PDF text + arXiv HTML text, 2 math-bearing ones by direct reading); eq 1, MultiHead, head_i, eq 2, PE, eq 3, Adam values all match the HTML LaTeX; eq 3 now uses step_num like the paper
- [~] Astra review-only child dispatched (T3 delegate_task, codex gpt-6.2-astra xhigh priority, role review). Folder: C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review. taskId node:delegated-task:command%3Amcp%3A871ade27-c1bb-45ab-b220-c826191add8b%3Adelegate-task%3Aaa4ae8d1-dbfb-4ce1-b651-55c6f7c853fa. Waiting for completion via next; then read its insights.md, verify each finding, fix, rebuild
- [ ] cargo test + clippy clean; Python check passes; render zero warnings; link, em-dash, navy scans; visual check of a few pages in a browser
- [ ] Update root README course table; commit + push with .stateful-work
