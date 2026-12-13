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

## Follow-up #17: course-authoring skill from this course (2026-12-10)
- [x] Research: Claude Code official docs (code.claude.com/docs/en/skills, read fully) list ~/.claude/skills, .claude/skills, nested, --add-dir, plugin, managed, claude.ai synced; NO .agents path; symlinked skill folders are supported. Owner setup: canonical ~/.agents/skills (plain folders, not git); ~/.claude/skills/<name> junctions; Codex, Antigravity, dsh, Qwen discover ~/.agents/skills natively (bindings); Gemini CLI gets an index via ~/.agents/bin/sync-harness-rules
- [x] Owner confirmed (#18): name write-course; owner background in the skill; AI topics Rust + Python/PyTorch, non-AI Rust first then a topic-suited language; dense LLM language; report whether agent-artifacts really syncs skills
- [x] #19 Antigravity check: skills ARE onboarded (agy CLI scans ~/.agents/skills natively; T3 instance root has config/skills.json -> C:/Users/ranji/.agents/skills, written by sync-harness-rules; folder-level, so new skills appear with no step). Backup is NOT: artifact-sync has no antigravity recipe (harnesses/ lacks it; gemini recipe takes only ~/.gemini GEMINI.md, settings.json, oauth, accounts; ~/.gemini/config and ~/.gemini/antigravity-cli not captured; regenerable by sync-harness-rules except antigravity-cli/settings.json)
- [x] Write C:\Users\ranji\.agents\skills\write-course\SKILL.md (8.7 KB) + references/learner-profile.md (5.7 KB), explanation-craft.md (8.1 KB), build-pipeline.md (6.5 KB); description 1,200 chars, no angle brackets, no em dash, no e.g./i.e./bold/checkboxes (script check)
- [x] Mirror to WSL ~/.agents/skills/write-course: 4 files, sha256 equal to Windows
- [x] Links: Windows junction C:\Users\ranji\.cursor\skills-cursor\write-course -> C:\Users\ranji\.agents\skills\write-course (resolves via ~/.claude/skills too; Claude Code listed the skill live right after); WSL symlink ~/.cursor/skills-cursor/write-course -> ~/.agents/skills/write-course (resolves via ~/.claude/skills)
- [x] sync-harness-rules: Windows --check showed only gemini STALE (every antigravity file ok); `sync-harness-rules gemini` wrote GEMINI.md, write-course at line 323. WSL --check all ok; WSL has no Gemini CLI and no bindings/gemini.md (gemini target errors there by design: FileNotFoundError, nothing written). OpenCode consumes shared agents-skills (recipe); ZCode native .agents/skills (WSL binding)
- [x] Commit + push dev-core-concepts .stateful-work (39aa101 + close-out); course-style-preferences memory points to the skill; final report incl. agent-artifacts verdict (backup/restore + link records only; no auto-link of new skills, no Windows-WSL propagation, no Antigravity recipe)

## Follow-up #16: newcomer framing of paper facts + full-width text (2026-12-09)
Rule: assume the reader has NOT read the paper. First mention of a paper setting/result in a section → say it is the authors' choice/measurement, what it controls, why that value (or a shrug), where the course explains it; keep jokes. Tool: scratchpad scripts/paper_refs.py <course> chNN (lists trigger terms; * = first in chapter). Edit scripts via Write tool + raw strings.
- [x] Layout: kit merge (2026-12-04) capped prose at 1180px and notes at 880px; course.css now sets max-width none for main section > p, bullets, .section-intro
- [x] ch02 (512 as the authors' dial, 'How this course talks about the paper' callout: base/big, §, Table/Figure; 64/d_k, heads, layers, P100 introduced in place)
- [x] ch03 to ch18: first mentions framed (65M/steps/GPUs, FFN eq 2, hyperparameter names, 37,000 logits, d_k temperature, PPL/Table 3, embedding table dims, GNMT, d_k/d_v/heads/N, equation 1 + Figure 2 + footnote, 8 heads = 512/8, Table 3 (A)/(B)/(D), d_ff, P_drop, Figure 1, §3.5 formula, 65M check, §4 + Table 1, §5 data/hardware/eq 3, §6 settings, Table 2/4, appendix figures)
- [x] ch19 to ch21 (Figure 1 encoder half, big model, Table 1, then-and-now intro); ch22 kept as the read-along (assumes the paper open) but regrouped to 11 sections (kit max 12) with h3.reading-sub sub-headings; index 'how' steps 9 -> 8 (kit max 8)
- [x] Full rebuild 27 pages 0 problems; screenshots at 2000px (ch02, ch09, ch22); ch09 Figure 2 labels moved inside boxes; pushed; summary

## Follow-up #15: what does 512 mean (2026-12-09)
- [x] ch02 vectors: '512 = dimensions, not points' paragraph, 2/3/512 table, strip figure of one token's 512 numbers (illustrative), sentence = n points x 512 coordinates; reworded 'leap of faith'; fixed clipped labels in the arrow figure (svg 520 -> 700 wide); built 0 problems; screenshot checked; pushed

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
- [x] ch17: bleu (n-gram counting table per n with unmatched n-grams, asserted vs crate precisions for sentence 1 and corpus; corpus geometric mean + BP worked; short-output BP), table2 (FLOPs 12h x 3600 x 8 x 9.5e12 and 6ND with source+target tokens asserted), table3 (how to read one row, computed from TABLE3, notes d_k = 128 coupling), table4 (labelled-span F1 miniature). build.py: AST scan of pages/lib string constants for control chars caught a real ch15 bug (	ext -> TAB in an f-string)
- [x] ch18: fig3 (distance computed, how to read the paper's two-row plots), fig4 (German possessive table seine/ihre), fig5 (head-kinds table from follow-up studies), caveats (weight is not influence: 0.9 x small value vs 0.1 x big value), bugs (unchanged, already detailed)
- [x] ch19: tree/block (figure reading), decoder-only (one-sequence prompt+answer table), norms (RMSNorm worked asserted), activations (ReLU/GELU/SiLU value table, SwiGLU hidden-unit table asserted vs swiglu_out), rope (rotation to position 42 per pair asserted vs rope_q_at_42 + why only m-n survives), sizes (ratios computed). Guard caught two 	heta/	ext escapes during editing; fixed with chr() based replacements
- [x] ch20: growth (6ND asserted per model, GPU-years at 9.5 TFLOPS), six-nd (2+2+2 FLOPs per weight per token table), laws (C = 120N^2 derivation with the middle split, asserted), moe (1 + 8x5 / 1 + 2x5 asserted, illustrative top-2 router table), parallel (16 bytes/param ZeRO accounting: 70B -> 1.12 TB, >= 14 x 80 GB GPUs), post-training (unchanged, labelled beyond the paper)
- [x] ch21: phases (7B prefill vs decode FLOPs, memory-bound at assumed 1 TB/s), kv (n(n+1)/2 derivation asserted vs projection_cost), kv-memory (byte formula worked, asserted vs kv_cache_gib), long (score memory asserted; online softmax in two tiles with rescale, asserted vs probs), sampling (sorted running total table, top-k/top-p asserted, inverse-CDF samples asserted), speculative (illustrative min(1, p/q) table), quant (int8 miniature: scale, ints, dequant, max error), prompt-cache (10,000 + 200 tokens -> 98% prefill skipped)
- [x] ch22: every reading block gets a 'Worked out by hand in this course' table linking chapter#section anchors (all verified). build.py now checks page.html#anchor links land on an id
- [x] Final: 27 pages 0 problems (incl. new source-string, tab, control-char and anchor checks); cargo fmt/clippy clean, 91 tests; Python cross-check 120/120 (log regenerated); screenshots of ch01-17, 19, 21 at 1400px and ch07/ch21 at 380px; pushed; summary given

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

## Follow-up #21 (2026-12-11)
- [x] Locate the screenshot in the live chapter and identify the missing step between the vector picture and equation.
- [x] Carry the toy example through one comparison to the reason attention needs scores. Keep the formula, data checks, and #dot link working even if the learner jumps straight into the section.
- [x] Inspect other mechanism openings for the same omission and record the reusable lesson. Validate the generated pages and the reading order on wide and narrow screens.

- [x] #dot first build has the same picture, then the question, attention context and a checked two-row comparison before sigma. The scoring question continues into matrices, multiplication, projection and transpose.
- [x] Make small-screen scores visible at a glance, retest. Address the four other equation-first jumps and check affected chapter builds.

- [x] First worked table fits the phone viewport, both scores visible. Updated the correction log for future courses on Windows and WSL. Remaining math-first sections have separate checks below.

- [x] Follow-up #21 verified across all revised chapters. No changes required to the kit or companion examples.

## #22 and #23
- [x] Recover the full scope and locate transitions in all 23 chapters, including grouped capstone readings.
- [x] Connect the welcome, task, vector and learning examples so the reader knows which problem each step solves.
- [x] Trace the same thread through the Transformer, experiments, modern models and paper read-along. Check home and reference entry points.
- [x] Regenerate in a private copy, check data and links, compare preserved material, inspect layouts and publish verified pages.

- [x] Home and Chapter 00 to 06 first pass built without warnings. Added the missing purposes before the pictures, choices, definitions and equations, including the first vocabulary and vector examples.

- [x] Motivate the query/key/value split, blending, score scaling, multiple heads, masks, feed-forward layers and positioning. Carry the reader into the forward pass of the toy model.

- [x] Added reasons and concrete examples to the evidence, inference and modern model sections. All 12 capstone passages now open with a reading question. Home and lookup guides revised.
- [x] Validate examples, original quoted material, navigation and desktop/mobile rendering across all pages. Resolve teaching conflicts found in the comparison.

- [x] Cross-checked beam search against both companion implementations. All original content counts preserved, all 27 built successfully.
- [x] Resolve Chapter 08 phone overflow, the only failure among 54 page-width combinations. Repeat layout and delivery checks.

- [x] Fixed the already-present phone overflow in the variance derivation by explaining it in smaller steps. Final full build passed, including wide and phone checks. Verify copied files before staging.

- [x] Verified installed copies against the private build, cleaned scratch, pushed 23 chapter commits with front matter and references. No outstanding course edits.

## #24 and #25
- [x] Read the Chapter 02 source, table data and companion implementation. Capture the pre-edit gap and check the same terms across the book.
- [x] Explain the named angle, both sides and their numerical relationship to the original dot product. Guard against mistaking a coincidence for a general rule.
- [x] Verify the side calculations independently, rebuild and inspect the actual rendered examples at phone and wide widths, then publish changes.

- [x] Show OF and OB, perpendicular FB, actual cosine, full calculations and a second triangle that rules out using the whole baseline. Explain signed cases and attention.
- [x] Rebuild all 27 pages, compare the original and new presence of labelled numerical sides and verify six scores with an independent cosine-law calculation.

- [x] All browser checks passed after the label adjustment. Verified copied pages against isolated build, removed generated scratch, and propagated the lesson to write-course on Windows and WSL.

## #26
- [x] Reproduce previous explanation and compare stretching the shared query with stretching one candidate.
- [x] Introduce the need, demonstrate the ranking effect, and verify arithmetic, diagrams, links and layout before publishing.

- [x] Verified the different outcomes, preserved all existing diagrams and equations, checked the new table and quiz in Edge and copied back only the affected chapter.

## #27
- [x] Identify the remaining reading path and compare prior coverage with the decision exposed by #26.
- [x] Clarify practical choices in foundations and core attention, with consequences tied to the existing calculations.
- [x] Clarify what can be inferred from training, evaluation and modern inference examples, carrying choices into the capstone.
- [x] Verify the original and revised sections against the same checks. Build privately, compare technical content and anchors, inspect layouts, publish on main.

- [x] Clarified shape semantics, cancellation in loss, confidence and temperature, vocabulary identity, limits of cosine and direction of recurrent context. First five pages built cleanly.

- [x] Rebuilt core chapters. Demonstrate same weights with different values, unchanged winner with different output, extra padding changing real shares, and state versus learned parameters.

- [x] Compare training goals, search and evaluation choices, normalisation, capacity and sampling. Clarify the capstone and keep the original 15-question format.

- [x] Verified anchors, unchanged code and equations, retained illustrations, before/after example outcomes and working quizzes.
- [x] Recheck that the five new comparisons fit narrow screens in full, then publish verified outputs.

- [x] All five new comparisons fit at 380 and 2000 px. Matched the 21 installed chapters byte for byte. All 27 pages passed link and formatting scans.

- [x] All content commits pushed in order. PyTorch reconfirmed all twelve comparison rows from the installed pages and independently reproduced the sampling exercise.

## #28
- [x] Trace existing score notation, matrix shapes, raw vectors and later uses. Separate score from cosine and from the later learned projections.
- [x] Carry the same calls and values through the matrix example, expose which row and column create a chosen cell, and reconnect notation where the paper uses it.
- [x] Verify every new cell against independent multiplication, direct navigation, touch and keyboard interaction, phone and wide layouts, and preserved examples. Publish course and teaching lesson.

- [x] Carry score(question, candidate) through a row, grid and paper notation. Added a keyboard-accessible diagram without a server. Keep four-coordinate sentence data separate from scoring demonstration.
- [x] Verify the generated labels and figures in a browser and check the colour, keyboard operation, raw values, output cells and cross-chapter anchors.

- [x] Checked the first interactive version at 380, 950 and 2000 px, including tap, mouse and keyboard. Refine wrong-orientation and feature-count explanations.
- [x] Rebuild and check final arithmetic, viewports and retained chapter elements.

- [x] All numerical and reading checks passed. Four verified pages installed. Shared write-course lesson updated on both systems.

## #29
- [x] Locate the first unexplained square weight matrix, verify the projection rules in the supplied v7 PDF and survey downstream counts.
- [x] Build the chain from one familiar dot product to a learned map, intervening widths and sequence-independent weights.
- [x] Update both installed write-course copies with a general first-use rule and example. Apply it where downstream shapes, counts, storage or results otherwise appear by surprise.
- [x] Compare before and after, verify numerical claims and rendered controls across affected chapters, publish and check main.

- [x] Place a numeric derivation and a toy feature mixer before the first 512 × 512 calculation. Trace the actual output projection to v7 sections 3.1 and 3.2.2.
- [x] Check first-use ordering, default controls and names before delivering.

- [x] Derive weight count from one output and input features, vary token count separately, explain concrete base-model W^O and link learned weights to attention. Added general guidance on first use and deriving every axis to both shared skill installations.
- [x] Initial controls exercised in Edge, all six input/output configurations, existing score selection still works.

- [x] Clarify shapes and counts in ch09 to ch15. First pass built each file, but staged output for ch02 was stale during partial link checks.
- [x] Apply remaining changes and recheck the full set with fresh destinations.

- [x] Clarified later derivations, including variants that break square projection symmetry, cache sizes and changed meanings of symbols.
- [x] Cross-check all generated pages against baseline, numerical examples, skill contracts and interaction tests.

- [x] Rebuild the complete course, verify the first-use gap is closed and independently recalculate the numerical examples. All original mathematical elements preserved.
- [x] Confirm direct navigation to both chapters' weights anchors, then publish all verified source/page pairs and confirm remote parity.

- [x] Verify 23 affected pages on 2000px and 380px screens including quizzes, entering the weights lesson from 7 pages and following the distinct attention-weights link.
- [x] Recheck the last two prose refinements and publish the exact rendered files.

- [x] All final checks and installation complete. Published on main and confirmed upstream.
