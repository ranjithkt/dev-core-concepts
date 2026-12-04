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
- [x] Astra review returned (completed normally, Completion Summary present): 74 findings (21 BLOCKER, 14 HIGH, 37 MEDIUM, 2 LOW) in C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review\insights.md. Triage: all 74 accepted as valid or worth tightening (severities inflated; most are precision fixes). Real errors: #15 hand-typed vanishing caption, #28 paper's parsing claim vs Table 4, #25 t2t label-smoothing convention, #32 utilization inference, #31 bar ratio claim, #36 capstone mask wording, #22 row/column convention
- [~] Fixes applied so far: ch00 (#4 #10 #12 #73), ch01 (#1 #2 #14 #58 #66), ch02 (#3 #10), ch03 (#11 #13), ch04 (#7 #67), ch05 (#5), ch06 (#3 #10 #12 #15 #45, title), attention.rs doc (#45), ch07 (#6), ch08 (#8 #37 #44 #65), ch09 (#9), ch10 (#16 #17 #18 #46 #53 #60 #66 #74), ch11 (#19 #20 #21 #42 #49 #69), ch12 (#22 #23 #47 #48), ch14 (#24), ch15 (#25 #49), ch16 (#26 #41 #55 #70), lib/paper.py + ch17 (#27 #28 #29 #32 #50 #72). ch18 (#39 #40 #49 #72, bugs table now 3 slips + 1 puzzle incl. #28 parsing), ch19 (#19 #30 #51 #52 #61 #62 #71). ch20 (#31 #32 #59 #63), ch21 (#33 #34 #35 #41 #54 #64 #65), ch22 (#3 #24 #36 #37 #38 #39 #73 + Q15), index (#43 #57), paper_map (#37 #56), notation (#68), glossary (#45)
- [x] All 74 fixes applied; new numbers derived by code (#15 caption from data, #31 ratios, #51 11,008 example, #25 ln 36/ln 46); verification rerun: fmt/clippy/90 tests OK, 27 pages 0 problems, quotes 59/61 automatic + 2 known math cases
- [~] (old) Astra review-only child dispatched (T3 delegate_task, codex gpt-6.2-astra xhigh priority, role review). Folder: C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review. taskId node:delegated-task:command%3Amcp%3A871ade27-c1bb-45ab-b220-c826191add8b%3Adelegate-task%3Aaa4ae8d1-dbfb-4ce1-b651-55c6f7c853fa. Waiting for completion via next; then read its insights.md, verify each finding, fix, rebuild
- [x] cargo fmt + clippy clean; 90/90 Rust tests; 105/105 Python checks; 27 pages render with zero warnings and pass link, em-dash, navy, asterisk, flag scans; visual checks of ch00-02, 07-08, 12-13, 16-19, 21 at 1400px and ch08 + index at a true 380px phone width (iframe test; the 420px window clip was a headless minimum-width artifact); pushed 05aabc1
- [x] Review fixes pushed 1417bf4; index.html opened for the owner; final summary given

## Follow-up #14: expand every thin mechanism section to the BPE level (2026-12-04)
Pattern (ref: ch01 bpe): plain-words goal + analogy; step by step on tiny numbers with every intermediate value shown (tables); how-to-read line for every figure/table; why the result comes out so; toy -> paper scale; code pair kept. Numbers: crate data; intermediate arithmetic computed in build code from crate data with asserts that it reproduces the crate result; new Rust exports + Python checks only when the process is not reproducible from existing data. Skip: quiz, menu, map, where-next, tips. Inventory script: scratchpad scripts/inventory.py (BPE prose 6,922 chars; most sections 300-1,500). Push after each chapter (owner reads in order).
- [x] ch01 rest: job (symbol table on the running example, interpreter analogy, m != n, where the body comes from), tokens (trade-off table: vocab rows x 512 vs n^2 pairs, pipeline text->pieces->ids->vectors), bpe step 5 (toy vocabulary figure with ids, lowest/newer -> ids), paper-data (WMT, newstest2013/2014, shared-table share 30% and untied +37.9M), autoregressive (chain-rule table on ch16 toy LM asserted vs crate cumulative, exactness, logs + underflow 10^-602, writing vs training). build.py now scans control characters
- [x] ch02: vectors (length worked per arrow, direction vs length, scale), dot (why multiply-then-add, every pair worked feature by feature + cosine, length demo, scale), matrices (how to read X, indexes 0/1-based, row-major layout, scale), matmul (figure line computed, all 4 entries worked, cost n*m*p, order matters, P100 microseconds), projection (columns as recipes, every Q row worked, one recipe for all tokens, scale), transpose (K, K^T, QK^T heatmaps + all 9 scores worked vs ch07 crate data, transpose is a view, n^2)
- [x] ch03: what (shower analogy, four-move training step table, scale), neuron (untrained XOR net forward pass for (0,1) unit by unit, asserted vs crate preds), loss (MSE defined, step 1 point by point -> -17/-8 -> w 0.85 b 0.4 asserted, log-axis reading, NEW Rust lr_compare 0.01/0.05/0.2/0.25 + Python check -> 119/119), backprop (chain rule recalled from line fit, dL/dW1[1][2] multiplied out per example and summed = crate gradient, 17 params computed, scale), words (train/dev/test exam analogy)
- [x] ch04: scores (why not divide, step table e^z / total asserted, +1 logit = x e rule, scale), stable (f64 limit ln max 709.8, f16 11.1, naive vs stable step table), temperature (gap stretching, table logits/T + ratio e^(1/T) asserted), cross-entropy (why log, max likelihood, per-target loss + gradient softmax - onehot), perplexity (toy sentence per-token losses -> 1.88, uniform 37k baseline, bits), paper (softmax counts for a 25+25 sentence pair)
- [x] ch05: why (lookup figure vectors computed, sentence -> X rows table, scale 18.9M/30%/76MB), onehot (eq computed, column-by-column table asserted vs lookup_5, sparse row gradients, 37,000x cost), geometry (heatmap reading, king-man+woman feature table + cosine ranking asserted), paper (token path id->row->x22.6->+PE), tying (logits worked per word asserted vs tied_logits, savings 37.9M/60% computed), scale (length table: var 1/512 -> 1, sin^2+cos^2 -> 16, x sqrt512 -> 22.6, ratios)
- [x] ch06: rnn (novel-summary analogy, every RNN step worked asserted vs rnn_states, GNMT scale), problems (vanishing chain table w=0.9 asserted vs vanish_w09, chart reading, clipping vs architecture), lstm (cell-state equations, forget-gate slope, 0.98^50 illustration, 4x params), seq2seq (keyhole analogy, NEW Rust export additive_w_q/w_k/v + Python check uses them, additive row worked + softmax weights, tanh squashing), cnn (telephone analogy, path table from ch14 n50: 49 / ~17 / ~3.6 / 1)
- [x] ch07: lookup (HashMap vs attention table, 3-step roadmap), roles (W^Q/W^K/W^V recipes table + toy story, Q/K/V per token asserted), scores (row 'the' worked, symmetric-by-accident note, scale), weights (softmax per row with e^score/total asserted, e^2 ratio, attention maps), output (all rows weighted sums asserted, scale 64/8 heads), self-cross (4x3 cross-attention shape table)
- [x] ch08: equation (inside-out reading, type signature), running (all rows raw/÷√2/weights asserted, gap ratio e^2 -> e^1.414, row 'the' output asserted), footnote4 (random-walk coin analogy, why mean0/var1, sd column), saturation (gap table from two_class_gradient asserted, 8-key score table unscaled vs ÷8 asserted, entropy + jacobian ratio), additive (tanh-bounded vs unbounded dot, Table 3 (B) rows from lib.paper with computed BLEU drop), matrix (25-token worked cost, ch14 encoder_layer_d512 share table)
- [x] ch09: why (averaging-blurs toy (1,0)+(0,1)), equations (25-token shape walk table, figure reading), cost (8x64 vs 1x512 params + score arithmetic, asserted vs crate block), example (head 2 Q/K/V/scores/weights worked from column blocks, head1 == ch08 weights asserted, concat asserted vs output), table3a (rows (A) table with computed BLEU gap)
- [x] ch10: three (figure reading, pair counts 9/10/12 for a real pair, decoder layer order), teacher (teacher analogy, position table input/predict/leak), causal (every row masked + e^score + weights asserted vs crate, additive mask matrix in code, FIXED pre-existing [4pt] literal in cases eq), padding (batch rectangle table, every row worked asserted, rows 1-3 == ch08 asserted, similar-length batching)
- [x] ch11: ffn (detector intuition, kernel-size-1 note, NEW Rust export ffn_w1/b1/w2/b2 + Python check -> 120/120, miniature step table asserted, param callout computed from ch13 + Table 3 (C)), residual (1 + f' gradient line, 0.01^12 vs 1.01^12 illustration, doing-nothing-is-easy), layernorm (mean/deviation/variance/sd table for 3 rows asserted, row 3 reading, 1,024 params), addnorm (step table asserted, cat = zero sublayer), dropout (team analogy, p0.1/p0.5 worked totals, expectation proof, 32 places, Table 3 (D) drop computed)
- [x] ch12: problem (permutation equivariance shown: ch08 attention on reversed order, without vs with PE at d=4, asserted), formula (pos-3 row worked per pair asserted vs pe_6x8, binary-counter analogy, wavelength reading), relative (3->8 rotation per pair asserted vs pe8 and pe3_times_m5, PE.PE = sum cos(k w) asserted at k=0,1,5 vs similarity data), learned (sinusoidal vs learned comparison table)
- [x] ch13: figure1 (how-to-read, 7-step journey table with 25+25 base shapes), forward (stage 1 by hand from raw/tiny_model.json embedding row x sqrt8 + PE(0) asserted, last-stage top-3 softmax asserted, greedy steps table), params (FFN/encoder/decoder/total sums asserted, 252 MB f32 + Adam note)
- [x] ch14: desiderata (bill/queue/telephone analogies), table1 (count-the-work table with n=50,d=512 asserted vs n50 incl. paths), numbers (ratio computed, n<d crossover derived), conv (depthwise + pointwise separable explanation -> attention + FFN). FIXED: 	imes became TAB in source; build.py now flags tabs outside <pre>
- [x] ch15: data (25k x 100k = 2.5e9 asserted, ~22 epochs at an assumed 25 tokens/sentence, stat corrected to ~1,000 pairs/batch, batching figure reading), hardware (seconds/hours/days, GPU-hours 96/672, 62,500 tokens/s), adam (first step per optimizer asserted vs paths, Adam step 1 bias-correction table asserted vs adam_first_step), schedule (eq 3 term table asserted vs lr_at, peak tie), regularization (smoothed loss per token asserted, ln 46 derivation). build.py: source_problems() compiles build/*.py with SyntaxWarning as error
- [x] ch16: problem (37000^20 = 92 digits vs 10^80 atoms, tree reading), greedy (k=1 trace table asserted vs crate), beam (k=2 trace table mirroring decoding::beam_search incl. finished-takes-slot + id tie-break, asserted vs beam2/beam4), penalty (why +5, flip table lp/scores asserted vs flip + length_penalty), paper (30-token reading, last 50 minutes of a 12-hour run)
- [ ] ch17: bleu, table2, table3, table4
- [ ] ch18: fig3, fig4, fig5, caveats, bugs
- [ ] ch19: decoder-only, block, norms, activations, rope, sizes
- [ ] ch20: growth, six-nd, laws, moe, parallel, post-training
- [ ] ch21: phases, kv, kv-memory, long, sampling, speculative, quant, prompt-cache
- [ ] ch22: capstone read-through (check each part points back to the expanded chapters)
- [ ] Final: full build 0 problems, cargo test + Python check, screenshots of every expanded chapter, push, summary

## Follow-up #13: Chapter 01 BPE section unclear to the owner (2026-12-04)
- [x] Rust: bpe::learn_merges_traced (top pairs, merged pair, words after each round) + test; numbers.rs exports ch01 rounds + lowest_progress; cargo fmt/clippy clean, 91 tests
- [x] Python check recounts every round's pair counts from the previous round's words: 115/115
- [x] ch01 BPE section rewritten as Steps 1-4 (training text + counts figure, round-1 pair table with sums, before/after merge table, 10-round table, newest + lowest progress figures with how-to-read captions, results table with a Why column, toy-to-paper callout, code lead-ins)
- [x] Screenshot check found a code-font l looking like digit 1: pieces now render as sans-serif .piece chips ([[x]] markup via pr()); merge-rule labels in figures use sans too
- [x] core.table/menu notes always passed as a list so raw-HTML notes (math, chips) keep the kit's section-intro style (fixed ch03's math note too)
- [x] 27 pages rebuilt, 0 problems
- [x] Commit + push with .stateful-work (28e505a); ch01 reopened; BPE explained in chat

## Follow-up #12: harvest course controls into the work-summary kit (agent-artifacts templates/work-summary-kit)
- [x] render.py (stdlib only; latex2mathml optional): code (lang highlight rust/python/csharp/js/ts/json/bash/powershell, label, theme light default | dark), codepair, math (latex | mathml, tag, note) + inline {{math:...}}, quote, figure (svg | src | chart | heatmap; items row), chart (line | bar; log ticks 1-2-5 when < 3 decades), heatmap, links; house-check warnings (navy, literal asterisks, flag emoji, broken local links)
- [x] controls.css: light white 3D code cards + dark variant, code-pair, eq, quote-block, figure, link cards (no navy)
- [x] README controls table + inline syntax + checks + uv command for math; example.json 'visuals' section using every new control; example.html + ../work-summary-template.html re-rendered via uv with latex2mathml; screenshots checked; warnings spec (5 warnings) and 6 error specs behave as designed
- [x] course build.py: ignores the kit's "broken local link" warning (re-checks after full build); course rebuilt 0 problems; ch01 screenshot unchanged
- [x] commit + push agent-artifacts (pull WSL clone) and dev-core-concepts
- Not ported (reason): menu = table + chips; quiz = details; chapter skeleton = course-specific; hand-drawn diagrams = figure with svg

## Follow-up #11: 3D shadow like the tables
- [x] pre.code uses the kit's --shadow token (0 22px 55px rgba(76,54,117,0.13)) and 18px radius, same as .table-wrap; accent edges kept; code-pair gap 22px; 27 pages rebuilt 0 problems; screenshot checked; committed + pushed

## Follow-up #10: pure white code background
- [x] pre.code background #ffffff, border #d6cfc3, soft shadow added to keep the Rust/Python edge accents; 27 pages rebuilt 0 problems; ch01 screenshot checked; committed + pushed

## Follow-up #09: light code theme
- [x] course.css: pre.code light (#fdfbf7 bg, ink text), token colours deep and saturated (kw #b0284a, str #1d6b3a, com #6b655b, num #00706a, ty #6a3fb0, fn #9a4a00, mac/dec #b23c86), all >= 4.5:1 contrast and navy-free (checked by script); Rust cards coral accent, Python teal (core.py adds lang-<lang> class); 27 pages rebuilt 0 problems; screenshot of ch01 code pair checked
- [x] Commit + push
- [ ] Update root README course table; commit + push with .stateful-work
