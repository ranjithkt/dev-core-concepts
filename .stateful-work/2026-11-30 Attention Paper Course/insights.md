# insights.md

## Paper facts (from PDF v7 extraction, 2026-11-30)
- Sections: 1 Intro, 2 Background, 3 Architecture (3.1 stacks, 3.2 attention: 3.2.1 scaled dot-product eq. 1, 3.2.2 multi-head, 3.2.3 three uses; 3.3 FFN eq. 2; 3.4 embeddings + softmax, weight tying, x sqrt(d_model); 3.5 positional encoding), 4 Why self-attention (Table 1), 5 Training (5.1 data/BPE 37k shared vocab EN-DE, 32k word-piece EN-FR, 25k src + 25k tgt tokens per batch; 5.2 8x P100, base 100k steps 12 h 0.4 s/step, big 300k steps 3.5 days 1.0 s/step; 5.3 Adam b1 0.9 b2 0.98 eps 1e-9, eq. 3 warmup 4000; 5.4 residual dropout 0.1, label smoothing 0.1), 6 Results (Table 2 BLEU/FLOPs, Table 3 ablations A-E + big, Table 4 parsing F1), 7 Conclusion, appendix Figures 3-5 attention visualizations.
- Base config: N=6, d_model=512, d_ff=2048, h=8, d_k=d_v=64, P_drop=0.1, eps_ls=0.1, 65M params, dev PPL 4.92, BLEU 25.8. Big: d_model 1024, d_ff 4096, h 16, P_drop 0.3, 300k steps, 213M params, BLEU 26.4 dev.
- Footnote 4: q.k has mean 0, variance d_k when components independent, mean 0, variance 1; motivates 1/sqrt(d_k).
- Footnote 5: TFLOPS 2.8 / 3.7 / 6.0 / 9.5 for K80 / K40 / M40 / P100.
- Inference: beam 4, length penalty alpha 0.6, max output = input + 50; checkpoint averaging last 5 (base) / 20 (big) at 10-minute intervals. Parsing: 4 layers, d_model 1024, beam 21, alpha 0.3, max output input + 300.

## Paper quirks worth teaching (verified in extracted text)
- 5.4 says "three types of regularization" but describes two (residual dropout, label smoothing).
- 6.1 says the big EN-FR model reaches BLEU 41.0; abstract and Table 2 say 41.8.
- 5.1 cites BPE as [3] (Britz et al.) though BPE is [31] (Sennrich et al.).

## Decisions and feasibility
- Kit passes raw HTML blocks through: inline SVG and MathML are feasible; kit is light theme only.
- dotnet SDK 8.0.206 and cargo 1.93 present: C# (or Rust) companion feasible.
- Do not commit the paper PDF; link arXiv; short quotes with section refs only.
- Repo's other course is Markdown; owner asked for HTML (#01): new course uses HTML, root README gets a row + note.
- Language (#04, #05): Rust for every snippet and for number generation; framework peek boxes use candle (Hugging Face Rust framework, PyTorch-like API) since Python is not the only choice there; Python stays only as glue for the Python-only work-summary kit renderer. Verify candle API names against its docs at build time before quoting them.

## Kit zip finding (#06, #07), 2026-11-30
- C:\Users\ranji\.agents\work-summary-kit is a junction to C:\Repos\agent-artifacts\templates\work-summary-kit (git source of truth); editing it edits the repo.
- The zip (work-summary-kit.zip, dated 2026-11-27) is an OLDER kit line (render.py/README/controls.css from 2026-11-09): lacks blockers, shifts, compromises, timeline, progress ring, warnings list, centered nav; reintroduces navy (--ink #26304a, lede #46516a, th #3d2a6b, shadow rgba(70,57,98), chip.blue #1d3f8f).
- Only new, non-regressive styling: h1 bottom margin 30px + h1 .paint padding-bottom 0.3em / margin-bottom -0.3em (descender clipping fix). Ported it; agent-artifacts ae479e0 pushed; WSL clone pulled. Backup of pre-change kit: C:\Users\ranji\.agents\work-summary-kit.backup-2026-11-30.

## Build design decisions (2026-11-30)
- Rust crate code/rust (attention_course, edition 2024, no deps, f64 everywhere so PyTorch float64 matches; crate Error enum: Shape, TokenOutOfRange, InvalidArgument). Snippets for pages come from `// ANCHOR: name` / `// ANCHOR_END: name` regions (Python uses `# ANCHOR:`), so shown code is the tested code.
- Deterministic weights: SplitMix64 (seed 0 first output 0xE220A8397B1DCDAF asserted in test). Rust exports weights/inputs/outputs to raw/*.json via its own tiny JSON writer; Python loads them and recomputes with torch float64.
- BPE tie-break: highest count, ties to alphabetically smallest pair (same in Python). Toy corpus Sennrich: low 5, lower 2, newest 6, widest 3; first merges e s, es t, est </w>, l o.
- Label smoothing variant: (1 - eps) one-hot + eps/K uniform (Szegedy; same as PyTorch CrossEntropyLoss(label_smoothing)).
- LayerNorm eps 1e-5 (paper silent; PyTorch default). Post-LN as in the paper.
- Kit code blocks are charcoal #2e2a33 with #f4f1ea text: syntax colors must be light (L > 40%).

## Numbers from the crate (raw/numbers.json, 2026-11-30)
- Param counts (ours vs paper Table 3, millions): base 63.0 vs 65; B dk16 56.0 vs 58; B dk32 58.3 vs 60; N2 33.6 vs 36; N4 48.3 vs 50; N8 77.7 vs 80; d256 26.8 vs 28; d1024 163.8 vs 168; dff1024 50.5 vs 53; dff4096 88.2 vs 90; big 214.2 vs 213. Ours ~2M low for base-like rows: the paper's exact vocab/implementation extras are unknown; say so honestly on the page.
- Footnote 4 confirmed: var(q.k) ~ d_k (0.97..1013.8 for d_k 1..1024), scaled variance ~1.
- Saturation at d_k 64: unscaled max weight 0.9999, entropy 0.001, max softmax Jacobian 0.0001; scaled 0.504, 1.576, 0.25.
- Table 2 FLOPs reproduced: base 3.28e18 (paper 3.3e18), big 2.30e19 (paper 2.3e19); 6ND gives 1.95e18 / 1.92e19.
- Beam demo: greedy "the cat <eos>" p 0.12; beam 2 "a cat <eos>" p 0.198.
- LR peak 6.99e-4 (base), 4.94e-4 (big). Label smoothing optimal logit gap ln 46 = 3.83.
- KV cache 7B-class fp16: MHA 2 GiB at 4k tokens, GQA-8 0.5 GiB, MQA 0.0625 GiB; 128k tokens: 64 / 16 / 2 GiB.

## Page-building gotchas (2026-11-30)
- Kit inline syntax has **bold**, `code`, links, chips; NO single-asterisk italics (renders literal *x*). Build scan flags it.
- Flag emoji (regional indicators) render as letters on Windows: never use them. Build scan flags it.
- Headless screenshots: Start-Process msedge with --headless=new --user-data-dir=<scratch>\profile --window-size=1400,H --screenshot=...; crop with Pillow (installed in course .venv) to inspect details.
- Index page reads the Rust test count (#[test] occurrences) and the cross-check summary from raw/check_against_rust.txt: no hand-typed stats.
- Page modules: build/pages/chNN.py with build(N); course.chapter_page wraps hero (progress ring stop i+1 of 23), nav cards, footer joke.

## Accuracy decisions (2026-11-30)
- Authors: eight total; Aidan Gomez (U Toronto) "work performed while at Google Brain"; Illia Polosukhin "while at Google Research". Conference: NIPS 2017 (now NeurIPS).
- Avoid unverifiable hard numbers (citation counts); say "one of the most cited papers in computer science".
- Claude internals not public: say so wherever modern LLMs are discussed (Part IV).
- Public configs used in Part IV numbers: Llama-2-7B-like (32 layers, 32 heads, d_head 128); GQA 8 KV heads (Llama 3 8B); GPT-3 175B on 300B tokens; Chinchilla 70B on 1.4T; Llama 2 70B on 2T.
- Figures 3-5 are schematic redraws (illustrative arc strengths), labelled as such.

## Verification results (2026-11-30)
- Quotes: 61/61 verbatim (script scratchpad scripts/check_quotes.py vs PDF text + arXiv HTML text; 2 math-bearing quotes confirmed by reading).
- Equations 1, 2, 3, MultiHead, head_i, PE, Adam settings match arXiv HTML LaTeX.
- Rust: fmt, clippy -D warnings, 90 tests pass. Python cross-check 105/105 (raw/check_against_rust.txt).
- Phone width: headless Edge cannot go below ~500px window width; test phone layout with a 380px iframe wrapper (scratchpad shots/phone.html). Pages fit at 380px; kit tables (min-width 640) scroll inside .table-wrap.

## Completed Work: accuracy review (Astra 6.2, 2026-11-30)
- Child terminated normally with a Completion Summary; 74 findings (21 BLOCKER, 14 HIGH, 37 MEDIUM, 2 LOW). Reviewed each against the paper text, raw/numbers.json and code; all accepted (severity labels inflated, but every item was either a real error or a fair precision fix).
- Real errors fixed: hand-typed vanishing-gradient caption (said 1e-5; data 2.3e-3), "100,000x per bar" (actual 162,000x, 1.9x, 1.4x), "60% utilization" inference (unsupported), capstone mask wording (position i sees <= i), row/column convention in the PE shift check, parsing claim vs Table 4 (Luong 93.0 > 92.7: now a documented paper slip), t2t label-smoothing convention (0.9 / eps/(K-1), gap ln 36) now explained beside the PyTorch one.
- Lesson: every number in prose must be formatted from data, never typed; claims like "every", "always", "first", "only" need a check against counterexamples.

## Kit controls harvest (#12, 2026-11-30)
- Added to work-summary kit: code (lang highlight, label, theme), codepair, math + {{math:}}, quote, figure, chart (line/bar), heatmap, links; house checks for navy, asterisks, flags, broken local links. Not ported: menu (= table + chips), quiz (= details), course page skeleton, hand-drawn diagrams (= figure svg).
- Windows system Python (uv-managed 3.14) is PEP 668 externally managed: pip install refused; do not force. Math route: `uv run --no-project --with latex2mathml python render.py ...`; without it the kit falls back to LaTeX source + warning.
- Kit default code look changed from charcoal to the owner's white 3D light theme; `"theme": "dark"` restores charcoal per block.
- Kit link check runs per page, so multi-page builds that render pages in sequence must tolerate "broken local link" until all pages exist (course build.py now ignores it and checks links itself afterwards).

## BPE explanation lessons (#13, 2026-12-04)
- Owner could not follow the original BPE section: it showed results (merge list, progress figure, token table) without the process. Fix that worked: explicit steps (training text with word counts, count pairs weighted by frequency, merge the winner everywhere, repeat), each with the evidence table from traced Rust data.
- Toy rounds (Rust learn_merges_traced, ties alphabetical): e s 9; es t 9; est </w> 9; l o 7; lo w 7; e w 6; ew est</w> 6; n ewest</w> 6; low </w> 5; d est</w> 3. Round 1 ties: e+s, s+t, t+</w> all 9 (newest 6 + widest 3).
- Results after 10 rules: low -> low</w>; lower -> low e r </w>; newest -> newest</w>; widest -> w i dest</w>; lowest -> low est</w>; newer -> n ew e r </w>; wider -> letters.
- Single letters in a code font: l looks like 1 at body size (Consolas). Show letter pieces as sans-serif chips (course.css .piece, ch01 [[x]] markup).
- Kit table note given as a bare {"html"} loses its <p class="section-intro"> wrapper; pass a list (core._note).

## Expansion pass lessons (#14, 2026-12-04)
- Section inventory (scratchpad scripts/inventory.py): BPE 6,922 prose chars; most sections 300-1,500. Crop helper scripts/crop.py <png> <prefix> <slice_h> [start end].
- Worked tables computed in page code from crate data with asserts against crate results (ch02 dots/matmul/QK^T vs ch07 raw_scores; ch03 step 1 vs line_table, XOR forward vs init_preds, chain rule vs xor_grad_w1). New Rust exports only when a process is not reproducible (ch03 lr_compare, line_xs/ys/lr).
- Check log is NOT written by running the script: regenerate with `cd code/python && ../../.venv/Scripts/python check_against_rust.py > ../../raw/check_against_rust.txt` (README), then rebuild index (it shows the count). Now 119 of 119.
- f-string traps: LaTeX in a plain f-string (\a in \approx = bell; braces {-17} evaluate as Python). Use doubled braces/backslashes; build.py now flags control characters. Format numbers with g() that never prints -0 and brackets negatives in products ((-0.9)², 0.9×(-0.9)).
- latex2mathml does not support `\[4pt]` row spacing (rendered a literal “[4pt]” in ch10's cases equation); use a plain `\`. Grep pages for `pt]` when adding cases/aligned math.
- Scripted edits with non-raw Python strings turn 	 in 	imes into a TAB (a heredoc fix did not stick; the Edit tool did). build.py now flags tabs outside <pre> and control characters. Prefer the Edit tool or raw strings for LaTeX.
- Invalid escapes like \, in non-raw strings only warn (and .pyc caching hides the warning); build.py now compiles every build/*.py with SyntaxWarning as an error before building.
- Fact fixed (#14): the ch15 stat said a 25K-token batch is a few hundred sentence pairs; at ~25 tokens per sentence it is about 1,000 (assumption stated on the page).
- Valid escapes also break LaTeX silently: 	ext in an f-string is TAB+ext, and latex2mathml swallows the TAB (output scan cannot see it). build.py now walks the AST of build/pages and build/lib and fails on any string constant holding -
 (except newline). It found one more real bug (ch15 e^{logit gap}).
- Edit scripts: write them with the Write tool and use raw strings r'''...''' for every old/new snippet; heredoc scripts with non-raw strings mangled LaTeX (	heta, 	ext, pprox) several times. The build's AST guard catches what slips through.
- Multi-series log charts: give y_range with headroom and put the legend where the data is not (line_chart legend="bottom-left").

## Verification #14 (2026-12-04)
- All 27 pages build with 0 problems under the stricter checks; 91 Rust tests; 120/120 Python cross-checks; facts corrected on the way: ch15 batch size (~1,000 pairs, not a few hundred), ch16 37000^20 has 92 digits, ch17 d_model=1024 row also sets d_k=128, ch10 literal [4pt], ch14/15/17/19 LaTeX escapes.

## Owner confusion #15 (2026-12-09)
- 'a vector with 512 numbers' read as 512 points. Say explicitly: one token = one vector = one point; the count of numbers = dimensions = coordinates = features. Show a 2 -> 3 -> 512 table and a strip picture.

## Owner direction #16 (2026-12-09)
- Write for a reader who has NOT read the paper: introduce every paper setting or result as the authors' choice or measurement (what it controls, why that value or a shrug, where explained) at its first mention; the ch02 callout 'How this course talks about the paper' explains base/big, § and Table/Figure.
- Kit merge 2026-12-04 added prose caps (p 1180px, notes 880px) and limits (steps <= 8, sections <= 12). Course overrides the caps in course.css (owner wants full-width text); ch22 regrouped, index steps merged.

## Skill locations (#17, verified 2026-12-10)
- Claude Code official docs: skills load from ~/.claude/skills, project .claude/skills (and parents up to repo root), nested .claude/skills, --add-dir, plugins, managed settings, claude.ai synced; no ~/.agents/skills. A skill folder entry may be a symlink; the owner's junctions work.
- ~/.agents is not a git repo; ~/.agents/skills holds plain folders.
- Windows C:\Users\ranji\.claude\skills is itself a Junction to C:\Users\ranji\.cursor\skills-cursor (Cursor built-ins + one junction per ~/.agents skill; multi-model-review a SymbolicLink). WSL same: ~/.claude/skills -> ~/.cursor/skills-cursor, symlinks per skill. So one link per skill per OS serves Claude Code and Cursor.
- WSL ~/.agents/skills holds its own copies (byte-equal hashes with Windows); only book-capture-llm is Windows-only (also not linked for Claude). Nothing propagates Windows -> WSL automatically.
- Discovery per harness: Codex, dsh, Qwen, agy CLI scan ~/.agents/skills natively; T3 Antigravity instances get config/skills.json (folder entry) from sync-harness-rules; Gemini CLI 0.1.5 gets a name: description index in bindings/gemini.md via sync-harness-rules; Claude Code + Cursor need the per-skill link.
- agent-artifacts verdict: artifact-sync backs up and restores (both OS, separate snapshot trees) and records links in *.links.yaml; it never creates links for a new skill, never copies Windows skills to WSL, and has no Antigravity recipe (#19 correct for backup; skills discovery for Antigravity is fine). ~/.agents/bin has only agy-hook.mjs, bu.py, stateful-base, sync-harness-rules: no link-creation script.

## Sanity estimate (to verify by code later)
- Base params: tied 37k x 512 embedding about 18.9M + 6 encoder layers about 3.15M each + 6 decoder layers about 4.2M each, about 63M, close to the paper's 65M.

## #21 pre-edit notes (2026-12-11)
- Reader path: Chapter 02 #vectors draws cat, kitten, car and not-cat. #dot currently opens with a claim of importance and sigma. The attention use appears only after the math in the pair table note. Direct navigation skips even the picture.
- Source and twins: build/pages/ch02.py build(N) uses the crate's vectors and pairs. dot_rows checks products and cosines. build/build.py invokes the kit and emits chapters/02-vectors-matrices.html. Follow the numbers into #matrices and Chapter 07. Inspect other first blocks for missing purpose, exempt navigation and quizzes.
- Boundaries: #21 concerns teaching order. Preserve the tested math and distinguish a raw score, direction, and attention weight. A toy word match cannot stand in for learned query/key roles. If the story conflicts with the computed scores, follow the data.
- Restart: edit page sources, regenerate from the same inputs, verify before replacing generated pages. Reopen at #dot. Hand edits to HTML alone would disappear on rebuild.
- Future teaching: write-course calls for adding the lesson to explanation-craft. Aim at repeated missing motivation, use a concrete test for whether an opening needs work, respect the current reader's scope.

| Check | Evidence needed |
|---|---|
| Reading order | Prior example, concrete question, purpose, hand calculation before sigma, result interpreted |
| Fidelity | Scores computed from raw pairs, compare with crate output, keep units and scale distinct |
| Rendering | Existing build guards, no anchor loss, full-width and narrow screenshots |
| Delivery | Only intended content and state, track git results |

## #21 initial results
- Inspected 195 sections across 23 chapters by parsing generated HTML. Formula-first teaching sections in ch02, ch11 LayerNorm, ch19 RMSNorm, ch20 6ND and ch21 KV memory. Tables, figures and capstone passages with their own purpose are separate from the missing mathematical motivation.
- ch02 raw/numbers.json supplies cat, kitten, car. Stored pair car/cat reversed from the question. Both orders give 0.465, versus 0.9 for kitten. Kept raw score distinct from a probability, clarified learned query/key roles.
- Isolated build passed, Edge confirmed first content before formula at both widths. Phone view scrolls horizontally within the table, so reduce the first example's width. Existing HTML predates the current kit's removal of caps on body text. No kit edit.
- Windows and Debian explanation-craft both initially SHA256 e6852f5761bdf5664a6531e3d1969057f3044df1681ba5cb4009727e80a8f185.

## #21 Chapter 02 verification
- New table shows both candidates with coordinate products, intermediate sums and scores. Set the kit's per-table minWidth to 320. Verified in Edge at 380 and 2000 px, first table fits inside its wrapper, two rows, formula follows the table, chapter prose spans its container.
- Preserved #dot and original sum, added a relative-score quiz question. Existing course build passed without warning. No change to Rust or PyTorch implementations. Kit also removes obsolete prose caps.
- Lesson appended to write-course references/explanation-craft.md. Windows shared path, its Claude link and Debian file match (SHA256 eb4a5305b3c2a85b057be22f9ba1a3684626098180d5dc09165b0151dc50e058).
- Git index tracks CRLF for Python files. Used the CR-at-EOL whitespace check for those files, with no change to git configuration. Unrelated .obsidian left alone.

## #21 verification and delivery
- Chapter 02 pushed in 0d63b86. Parsed the section immediately after each heading across the 23 chapter files (195 sections). No display equation remains as a section's first block. No quizzes, maps or other chapters needed a preamble for this failure.
- Added reasons before LayerNorm (scale after addition), RMSNorm (what centring changes), 6ND (compare runs with the same compute budget), KV bytes (memory cost per cached pair). Fixed the LayerNorm statement about matching to six decimal places. Comparing the stored outputs produced -1.341639 and -1.341641 at six places. Table precision of three places is now asserted.
- Built all 27 pages privately with build/build.py and scanned the delivered 27 files with build.scan. Both passes clean, including anchors and palette. Rechecked both cat scores using decimal arithmetic. Edge at 2000 and 380 px confirmed full-width text, no page overflow, first example fits, and all five openings give context before notation. The longer equations retain the course's horizontal scrolling at phone width.
- No runtime or companion changes, new source quotations or dependencies. The existing numbers and in-page assertions cover these prose edits.

## #22/#23 pre-edit assessment
- Problem: a definition, a screenshot-friendly title or an author citation can all come before a reason to care. A formula-first scan misses these. Start from the learner's last concrete result and what remains unanswered, then pose a test the next example answers.
- Callers: a reader may go chapter by chapter, jump directly to an anchor, or follow a glossary or paper-map link. Course pages import lib.core controls, bind existing values from the companion JSON, and render through build/build.py. The chapter skeleton adds navigation. Nested Chapter 22 readings need their own purpose before a quotation.
- Twins: compare chapter leads, section openings, menus and worked transitions. The dot-product correction is the model. Use the same concrete story where useful, avoid repeated generic questions. Do not pad clear self-checks or navigation. No new syllabus, training runs or model behaviour.
- Data and states: current branch main at 8a12819. Prior pass addressed five equation-first openings. Chapters are checked in alongside their generator. Generated kit version can change shared styling, so compare outputs and verify widths. Keep all anchors, examples, code blocks and quotes.
- Restart: build from source in an isolated copy with the existing environment and check the output before copying back. On a failed page, fix the generator before publishing. If an old statement undermines the introduction, use the worked data and paper to correct that specific conflict. Preserve unrelated files.

|Check|Expected result|
|---|---|
|Reading route|Every new concept has a reason, example or concrete question before its machinery|
|Content|No broken anchor, lost quotation, example, equation or quiz|
|Build|Existing assertions, links, colour, syntax and kit guards green|
|Layout|Wide and phone rendering do not overflow the page or hide the introduction|
|Delivery|Only course edits and state, current branch and upstream in sync|

## #22/#23 first pass
- Local kit now 2026-12-11.2. Staged home and Chapters 00 to 06 passed build/build.py (8 pages). Check actual result when publishing. The 195 chapter sections include quizzes and navigation. Reference pages are lookup aids, so guide the reader to the right row without a lecture.
- The tired cat opens the welcome. From a token ID the learner needs a representation for comparisons, then a way to learn those numbers from examples. The same story carries into attention. The 37,000 BPE figure describes vocabulary size, not merge count.

## #22/#23 Transformer chapters
- The first batch edit stopped before writing because the matched text lacked the bold markup on saturates. Read the exact block, corrected the change, ran the complete batch and rebuilt ch03 plus ch07 to ch13 without warnings.
- Fixed supporting explanations where they would contradict a bridge. Softmax saturation depends on gaps, not simply large absolute scores. Each head can project the entire input. Add & Norm counts differ in the two stacks. The Chapter 03 XOR definition now precedes its first exercise.

## #22/#23 coverage
- First full pass: all 27 pages built cleanly. Compared 210 section bodies and the 12 individual capstone readings. No missing anchor. All 61 quotations, 81 code blocks, 142 SVGs and 103 disclosures unchanged, 187 tables present. One inline h reference reduced in the output explanation for weight tying, no change to the displayed equations. Restore that tie to the formula in the final pass.
- Clarify prefix reuse as a count of cached tokens rather than a promise of proportional time savings. Distinguish the conditional chance of cat after a from the joint path probability of a cat. One risk to recheck is whether a beam slot may already hold a finished sentence.

## #22/#23 first browser sweep
- Both beam_search implementations select the best k extensions before moving completed candidates out of the live list. Explained this timing, clarified conditional vs joint probability and exactly which next slot a teacher-forced decoder could copy.
- Private HTML against original: 133 of 210 section bodies changed. Original inline and displayed math preserved (615), as well as all 61 quotations, 81 code blocks, 142 SVGs, 103 details elements and 187 tables. All section ids stable. Full build passed.
- Edge tests exercised all 210 sections at 2000 px and 380 px. Only failure: ch08 document width 493 px at 380. Need inspect the specific cause, keep the normal checks.

## #22/#23 final checks
- Confirmed 493 px document width at 380 px in both old and new Chapter 08. A path typo stopped an initial comparison. A corrected comparison traced the extra width to an unbroken inline variance derivation in footnote 4. Split it into three expressions with explanations of expectation, variance and independence. No CSS, kit or screenshot workaround.
- Isolated build/build.py completed all 27 pages with zero problems. Original content comparison: 134 changed section bodies across 23 chapter and four additional pages, 210 sections in all. Chapter 02 #dot unchanged. Every section id, diagram, quoted block, code block, quiz disclosure and display formula retained. Chapter 08 now has three extra inline math fragments. All 12 read-along questions precede the relevant quotations.
- Headless Edge ran all 27 local pages at both 2000 and 380 px. No layout exceptions after fix. Opened quiz answers on 03, 16 and 22. Screenshots checked at both widths. Runtime companions unchanged. Verification of teaching flow needs a reading pass as well as syntax and layout checks.
- Lesson for write-course: scanning for a formula at the top misses definitions and visuals that describe a procedure before the need. Use concrete, different reading cues and cover both sides of the example.

## #22/#23 delivery
- Final comparison against 8a12819: 126 chapter section bodies plus 8 home/reference section bodies changed out of 210. Page introductions outside sections also changed, including the glossary. Original Chapter 02 #dot untouched. Preserved 36 displayed equations, 61 quotations, 81 code blocks, 142 SVGs, 187 tables, 103 expandable answers. Each of the 12 capstone readings opens with a question.
- 27 rendered pages matched the tested copies byte for byte. Rechecked links, colours and source guards on installed files. Rechecked chapter, reference and extra reading anchors. No port used. No companion implementations changed.
- Windows and Debian write-course explanation-craft now match at 55bdfb9bd4bec3bbada2b78ef3606191e193fa87fbbc49a42434a1e61b8b86a3. The pre-existing untracked .obsidian directory remains unrelated. Course commits d3aaced through 19b963a pushed in order with origin/main confirmed.

## #24 and #25 pre-edit assessment
- Reader enters ch02#dot or meets the term later in ch05, ch08 or the glossary. Original e870ca4 uses the dot-product identity but omits the triangle and does not distinguish the measurement from its interpretation. Its table labels de-emphasise the angle and can imply word meanings from arbitrary toy numbers. Chapter 12 uses cos for a different job.
- Flow: raw/numbers.json supplies four vectors and six Rust dot products/cosines. build/pages/ch02.py formats checked Rust values via the kit. Chapter 05 also ranks by cosine. Keep working definitions aligned. No new Rust or Python numerical example needed outside the course builder.
- For unequal nonzero vectors, use the first as direction and project the second onto it. The kitten projection is exactly the cat tip, an accident of these coordinates. A second pair is needed to rule out length division as a general rule. A zero vector has no direction. Negative scores imply a signed projection behind the start, and collinear vectors have no nondegenerate right triangle.
- Restart: retain source of truth and previous anchored section, regenerate from an isolated build. No changes to other users' work. Confirm the new anchor in delivered HTML. Verify rounded displays from full precision.

| Check | Expected |
|---|---|
| Before and after | Old section lacks adjacent and hypotenuse values. New section locates both and explains why the ratio is the actual cosine |
| Independent calculation | Directions from atan2 and triangle coordinates agree with all six stored values. First angle 9.462322 degrees, cosine 0.986394 |
| Edge cases | Sign, zero length and swapping arguments explained without treating cosine as probability |
| Layout | Legible labels, no overlap, working anchors, desktop and phone checks |
| Delivery | Source, rendered pages and state pushed on main |

## #24 and #25 numerical and visual checks
- Baseline e870ca4 lacked the numerical adjacent, hypotenuse and angle explanation. Same content test passes for the new #cosine section. Six stored pair scores agree with heading differences, signed projection divided by other length, and the cosine law from Euclidean distances. Perpendicular residual checked.
- Cat/kitten OF 0.948683, FB 0.158114, OB 0.961769. Actual angle 9.4623 degrees, cosine 0.986394. Cat/car OF 0.490153, OB 0.970824, cosine 0.504883. Keep cat as baseline in both drawings and in the visible table. Original car/cat order gives the same cosine and a different adjacent side.
- Full course build: 27 pages, no problems. Preserved original anchors, code, diagrams, questions and quotations. Initial Edge geometry test caught tight multiline bounds. Increased label separation and diagram height, repeated the same test. Check the latest run before deployment.

## #24/#25 completion
- Edge rerun passed at 2000, 740 and 380 CSS pixels with no label overlaps or clipped text. Checked new quiz and incoming links. Confirmed all five installed pages match tested versions and scanned them for links, colour and source issues.
- write-course explanation-craft lesson on Windows and Debian has matching SHA256 67222d5cd01770caf89ca386645929b241c446d8a1104ee44ea01467596cb47c. Clarify a mathematical name by mapping literal function to inputs, result and purpose. Show when coinciding values could suggest a false rule.
- No implementation or model changes. Cosine as angular similarity is distinguished from learned semantic interpretation, actual Transformer scaling and positional sines and cosines.

## #26 pre-edit assessment
- Baseline 3fc762b. Stretching the shared cat query changes scores but leaves the ordering fixed. The comparison menu also uses this example, missing why a reader might reject a ranking.
- Reader path: #dot sets up the candidates. #cosine and the menu need the decision. Chapter 05 and glossary link directly here. Compare a duplicated log's mix with the count of events. No general assumption that a learned length is confidence.
- Experiment: doubling car changes 0.465 to 0.93 and overtakes the unchanged kitten score 0.9. Both angles stay fixed. Keep the distinct role of attention.
- Restart: derive values via the existing data in build/pages/ch02.py and regenerate privately. Keep anchors and examples. Two command preflights caught incorrect quoting and a missing parenthesis before execution. Used literal prompt and simpler append.

|Check|Expected|
|---|---|
|Motivation|Show the ranking problem before the trigonometry|
|Numbers|Scaling the candidate flips raw ranking only, scaling query affects both scores|
|Delivery|Diagrams retained, math and navigation valid on wide and narrow screens|

## #26 delivery
- Original lead lacked a ranking failure. The new lead now shows 0.465 changing to 0.930 while the kitten stays at 0.900. The cosine of the direction difference remains about 0.505 against 0.986. Independently confirmed both scores by subtracting headings and taking cosine. Repeated with both candidates fixed and the query doubled. Only scaling the candidate flips the ranking.
- Private Chapter 02 build clean. All 27 delivered pages pass scan. Code, diagrams, formulas and anchor set unchanged. Edge showed the entire result table at 380 and 2000 px. New quiz answer toggled at both widths. Private scratch removed.
- Teaching lesson appended to write-course on Windows and WSL (matching hash 815cc6483be6e9448ea7cbc508970c61c643d8814ac6acbbfe4d02cfabdf4d2d). A change of score alone did not show why a user would care. Change the candidate to expose the decision.

## #27 before the first course edit
- Learner path: #26 isolated a change that flips a search result. A question alone leaves the purpose implicit. Extend that standard only where it helps. No filler for already-clear mechanisms, quizzes or navigation.
- Scope: parsed 176 remaining sections across 21 chapter files, including 21 navigation sections, 20 comparison menus and 21 quiz sections. The 12 grouped and standalone readings in the capstone share helper functions. Earlier material is outside #27.
- Sources: generate from build/pages/chNN.py with existing raw/numbers.json, paper tables and code snippets. Keep companion code unchanged unless a missing example requires it. Preserve numerical and pedagogical assumptions, especially toy data versus model claims. A single input change should expose why the outcome matters. Numerical examples should come from code.
- Risks and twins: a shared input scale can leave rankings intact, a zeroed value need not vanish from the normalisation, a shape that compiles can answer the wrong question, and measurements of different outcomes should not be interchanged. Inspect the chapters that reuse each mechanism and the last quiz.
- Restart: keep f86dda2 as baseline and render privately using the course environment. Compare actual chapter content against that commit, install only the verified files and preserve unrelated .obsidian. A failed example must be corrected before publishing.

|Check|Expected result|
|---|---|
|Purpose|A learner can name which outcome would change, identify its cost and recognise when the alternative matters|
|Examples|Verify numerical outcomes against existing data, using independent arithmetic where possible|
|Preservation|Before-cosine sections unchanged, all existing links, code, diagrams, paper quotes and worked tables retained|
|Delivery|Full build, layout and quiz checks across revised pages, newly edited sources and HTML pushed together|

## #27 foundations
- Chapter 02 separates a perpendicular projection from an arbitrary learned feature map. Chapter 03 compares zero average signed error with positive MSE and counting numerical evaluations versus shared backpropagation.
- Corrected Chapter 04's claim that adding one to a single logit multiplies its probability by e. It multiplies the unnormalised weight and pairwise probability ratio by e. The normalised share uses a changing denominator. Added the change to the existing example with an assertion.
- Chapter 05 uses the original apple and mango rows to show why a perfect cosine can still lose a distinction. Chapter 06 uses the two already computed score grids, which disagree on the highest-scoring candidate. Verified first five private builds.

## #27 core
- Swapped two value rows with the same query and keys to show why a heat map does not determine the output. Compared ordinary scores, square-root scaling and width scaling. Linked first two outputs to stored examples and verified the winner remains unchanged.
- Compared zero padding to excluding slots, and a zero sub-layer at the residual addition to the exit of the full normalised block. Distinguished a computable unseen position from a reliable prediction. Chapters 07 to 13 built cleanly.
- The preflight on the Part III and IV edit found three possible Adam table placements, so no writes occurred. Use the first moment equation as the unique anchor.

## #27 later chapters
- Linked evidence to decisions: arithmetic share across lengths, fixed prediction with different targets, same prediction model with different decoding scores, importance of Figure 3's lines versus intervention, centring after a shared offset, and one draw under three sampling rules. Used existing arrays and independent arithmetic.
- All pages generated with no builder warnings. Comparison script initially treated Python exponentiation and Rust format fields in code cards as escaped prose. Separate the exact code-block comparison from the prose check. A targeted scan also found literal bold markers around inline math in Chapter 11 and Chapter 15. Keep those expressions and separate markup from math.

## #27 checks
- Full build passed. Compared all 21 remaining chapter outputs against f86dda2. Exactly 80 section bodies changed (69 instructional or comparison sections and 11 quiz sections). Verified original 134 SVGs, 553 math fragments, 75 code blocks and 58 quoted blocks in these chapters. Added five tables and nine expandable questions. Earlier chapters and Chapter 02 through cosine unchanged.
- First Edge pass checked 42 chapter-width combinations and opened one answer per page at each width. Although tables scrolled inside their containers, some narrow views hid the result. Shortened labels across new tables, kept the arithmetic in their notes. Strengthened layout checks to verify each new table fits at 380 px. Clarified that apple and mango still differ in length before the cosine calculation.

## #27 verification and delivery
- Rebuilt all 27 pages in isolation after tightening the mobile table labels. No warnings. Compared original anchors and the complete ordered content of code, equations, SVGs and quotations in all affected chapters. Earlier #vectors, #dot and #cosine blocks remain byte-identical. Kept 165 original tables and all existing questions, with five new tables and nine extra quiz questions.
- Recomputed loss cancellation, normalised cat score 0.840, changed attention output 1.762, alternate width divisor output 0.589, unmasked share 76.89%, smoothed loss 0.8002, RMSNorm with offset 0.683. Matched outputs to the rendered pages. No changes to the companion implementations.
- Edge at 2000 and 380 px: all 21 pages checked at each width, 42 quiz opens and 18 screenshots. No page overflow or hidden comparison columns. Links and anchors rechecked after copying. Private build folder removed. Windows and Debian write-course lesson hash ea75e08c3ff5c319b0aa9a490ae93f8a13cfb3466f000e828a94b124d07f9f88.

## #27 completed
- PyTorch independently checked all 12 numeric rows from new tables in 07, 08, 10, 15 and 19 against their rendered cells. Cumulative probability lookup in 21 selected D, B, C with the same draw, matching the explanation.
- Main and origin/main both 339129c after 21 chapter commits, starting at 5c6c619. Only the unrelated pre-existing untracked .obsidian directory remains. Original companion code unchanged.

## #28 pre-edit assessment
- At 700d994 only #dot names score(cat, candidate). Neither call appears in #matmul. There is an intervening cosine example and a switch to the four-feature sentence, then unrelated integer grids with new axes. The word "question" needs an explicit input and a location in the result.
- Reader routes: sequential, direct #matmul, or Chapter 07/08 link. Keep the earlier numbers from raw/numbers.json in the generator. Use cat and car as questions, kitten and car as candidates. Cat row [0.9, 0.465], car row [0.5975, 0.9425]. The last dot is a squared length. Make the self-comparison intentional.
- Representation: one vector per row in storage. B holds candidate columns for the multiply only. The result row names the first argument, column names the second. The square toy can hide a transposition failure. Preserve rectangular case, Q and K with token counts distinct from feature counts, and original captions and math where still valid.
- Build flow: Chapter 02 via build/pages/ch02.py, shared core blocks, work-summary renderer. Page-specific selectable diagram must work offline without a service or a shared kit change. Keep arithmetic and mapping accessible without interaction too. Match the direct raw-score references in ch06 to ch08. Other uses of scores, such as beam search, have different semantics.
- Regression risks: generic integer values can look like word coordinates, or a row may be mistaken for a dot between whole matrices. Separate input labels, feature order and indices, explicitly call out later examples. Shape-only or screenshot-only checks cannot establish correct argument order. Preserve prior result in Git. Build privately and compare generated output before copying.
- Reusable rule: when the same computation is repackaged, carry a named input and result across each representation before changing data. The reader's two examples are the source. Apply only when roles match.

|Check|Expected result|
|---|---|
|Original versus new|Same score calls at both anchors. Second question changes only first argument|
|Numerical|Check named, rectangular and QKᵀ cells against independent PyTorch, including a wrong orientation control|
|Reading|Same axes for highlights and individual calls. Use keyboard and pointer at wide and mobile widths|
|Persistence|All anchors and prior examples still present, no new dependencies or service. Build, stage and push verified pages|

## #28 draft
- Added build/lib/score_grid.py, a Chapter 02-specific kit block with native radio inputs and scoped CSS. Chapter 02 keeps #dot, #cosine, #matrices, #matmul and #transpose. A separate #sentence introduces the changed four-feature example after the earlier score demonstration. The examples trace the same top right cell across toy, rectangular and attention inputs.
- PowerShell preflight caught a typographic apostrophe in the edit text. Switched to a Unicode escape. The in-memory edit then rejected its own delimiter check. Fixed the placeholder guard before writing anything and applied the validated edit.

## #28 first checks
- All four affected chapters built cleanly. Each of four selectable cells matched its formula, highlighted A row, B column and output position on desktop, tablet and phone. Arrow-key navigation passed. The first table and interactive grid fit narrow screens, and the two original COSINE drawings are untouched.
- Added concrete orientation check: if candidates stay in rows, the top-right result uses mixed features from kitten and car. Distinguish this wrong product from the correctly labelled output. The original rectangular diagram now has an explicit score call using the same indices.

## #28 verification
- Baseline 700d994 failed the same-call test at #dot and #matmul. The revised version passes there and at #transpose. PyTorch confirmed all four named cells, all four integer example cells and the nine QKᵀ entries plus scaling. Top right is 0.465, then 64 with fresh inputs, then 6 in the sentence example. Omitting the transpose gives 0.69 in the named grid.
- Original element comparison caught missing inline QKᵀ, i, j and n × n in Chapters 06 and 07. Restored them and repeated all checks. Full isolated build 27 pages, zero issues. Original maths, figures, code, quotations, quizzes and anchors retained. All links and colours scanned, no port used.
- Edge: 380px tap and 950/2000px mouse, all four selections, arrow keys and correct highlighted source row and candidate column. Verified the chapter links and the rendered mobile and desktop examples. Installed four byte-identical outputs and removed the scratch folder. Added the representation continuity lesson to write-course on Windows and Debian (matching SHA256 88941edb690d0738f838062fdb7c0b202676d912f68d94bccc98f6855bc38694).

## #29 before the first content edit
- Baseline f416cf7. Chapter 02 #matmul uses 512 × 512 before introducing weights. The first cost example uses a 25-token input. #sentence presupposes a weight. #projection finally defines one. The previous #cosine cost paragraph previews the per-head width without showing the choice.
- Reader knows feature coordinates and score(question, candidate). Keep the same row and replace a candidate by a column of coefficients. Trace one output and add a column independently of the inputs. A square map may change every coordinate. Doubling the token rows changes work, not the learned matrix. Distinguish learned parameters, activations and computed attention weights.
- Authority: v7 local PDF §3.1 gives model-width outputs for residual addition. §3.2.2 has per-head d_model × d_k or d_v and W^O of h*d_v × d_model. §3.3 gives inner width 2048. Check these against TABLE3_BASE and the existing companion. The base 512 input and 512 output are separate counts. W^O and packed queries may share a shape without sharing a job.
- Scope: Ch02 through the capstone, including reference and quiz links. Numeric facts with an existing adequate derivation stay put. Avoid generic intros. The next reader must be able to derive a first unexplained quantity. Verify from the same inputs if a nearby caption or table disagrees. No new training or code path needed.
- write-course: the unit rule alone allowed two individually named axes to appear combined without derivation. Put the general rule in the entry point and worked guidance in the craft reference on both OS. Respect controlling source and learner level, avoid repeating familiar derivations. Preserve other skill content and links.
- Build in a private copy only. Resume from the verified sources, retain the named score grid, cosine triangles, quotes and existing examples. Compare local content to the baseline before copying generated files. No server, no change to the kit.

|Check|Expected evidence|
|---|---|
|First-use order|Readable problem and example before the square matrix and operation counts|
|Counterexamples|Changing output width changes columns. Changing number of tokens changes rows and arithmetic but no learned weights|
|Arithmetic|Independent tensor products for the teaching examples, real projection and feed-forward counts agree with the paper and companion|
|Rendering|Earlier links and controls work, no page overflow, table and feature labels visible on desktop and phone|
|Delivery|Chapter sources and outputs pushed with the task record. Both skill copies equivalent|

## #29 primary example
- Weight recipes reuse score(cat, column). Change output count from one through three at fixed input width and change token count independently. Counts cross-check the companion parameter budget. Cost example now follows derivation and identifies the output projection.
- A read command hit quoting in the tool wrapper and was rerun. One refinement patch missed a changed string, so inspect the actual source and reapply only outstanding changes.

## #29 first results
- Checked six feature mixer states via click/touch at 2000, 940 and 380 CSS pixels, as well as keyboard, old score radio and weight table. All computed rows matched. Added explicit purpose to the heading after reviewing the first screenshots. Corrected runner order: the first example uses just cat and two outputs.
- Both SKILL.md copies SHA256 ee8f824c4e548d950ca923fcfa3f66615a7e239456cd9d05cc81e913d31a5710 and both craft references d3d92dc597b07e0dc39550941a57095d850114911549660b64cb8cf2dae1963d. Verified Claude and Cursor linked reads including Debian, with no new links or copied harness definitions.
- Ch03 to 08 now distinguish bias, examples, vocabulary vs positions, tied table orientation, input versus recurrent maps, independent value width, learned parameters versus mixing shares and score size versus work.

## #29 intermediate checks
- Ch02 through ch08 built with zero problems. Added a distinct role for each 512 in the packed per-head case and output mixer. Explained dense FFN counts, bias shapes, normalization vectors, masks and model history. The first batch preflight matched three tables in ch13 and wrote nothing. Scoped it to the stage table and reapplied.
- Private copy helper refreshed generated HTML from the baseline before a partial render of 09 to 15. That set built, but links from 09 and 15 to the new #weights anchor failed on the old Chapter 02 copy. Rebuild all chapters together before copying anything back. No link exemptions.

## #29 downstream
- Ch16 to ch22 and lookup pages now separate sequence candidates from parameter counts, trainable maps from computed attention shares and stored parameters from FLOPs and cached states. Preflight narrowed the insertion to the named long-context table after detecting two choices. Full render completed with 27 pages and zero problems, including the crosslinks from 09 and 15.
- The stronger preservation comparison noticed that moving the original ch02 real-scale examples reduced mentions of d_k and W^Q, W^K and W^V. Restore their exact names at their explanations before repeating the same checks.

## #29 verification progress
- Reintroduced the explanatory inline W^Q, W^K, W^V, d_k and h next to their actual jobs. Compared with f416cf7: first-use check fails before, passes now. All 27 rendered cleanly. Retained all old formula fragments, code, quotes, original diagrams and anchor targets.
- PyTorch independently checked all six toy outputs, four dense widths, head concatenation and counts for output projection (262144), attention block (1048576), FFN (2099712), LayerNorm (1024). Changing d_k to 16 saves 7077888 weights, matching the Chapter 13 companion model. Cache size check passed.
- Wide navigation test initially matched the existing ch07#weights link in ch22. That link genuinely points to Chapter 07 attention weights, whereas the new one points to ch02 learned weights. Rerunning with both document names and checking both independently.

## #29 layout results
- Final two-width sweep before polish: no overflow, 42 quiz interactions, 7 incoming feature-weight links per width, old Chapter 07 link reached too. All six mixer combinations via pointer and keyboard, earlier score lab independent, both new tables fit. Reviewed representative rendered sections. Screenshot of Chapter 21 showed the new dimensions ahead of the motivating question. Restored question-first order and gave the Chapter 19 summary fraction an early explanation.

## #29 completion
- Final counts supersede the pre-polish 59-section count. Rechecked 27 built pages and 60 revised/new section bodies after final edits. The first-use test was false at f416cf7 and true on the final page. Preserved original 612 inline/display math fragments, 134 SVGs, 75 code blocks and 58 quotes on revised pages, all previous anchors and 183 tables. Added five quiz answers. Reran Chapter 19 and 21 desktop and phone interactions after the final polish.
- Copied 23 verified pages back byte-for-byte and checked all links and colours in the actual course. No service or temporary build folder left. The lesson and rule in write-course are byte-equal between Windows and Debian for both changed files. The skill is user-level, outside the course repo.
- Pushed 03f55f9 through d7b70a0 in order. Verified origin/main. Pre-existing untracked .obsidian untouched.
