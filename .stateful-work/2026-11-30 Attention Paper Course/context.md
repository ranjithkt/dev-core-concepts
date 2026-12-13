------------------------------------------------------------
STATEFUL FOLDER: C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Paper Course

SAFETY NOTE (READ AFTER ANY MEMORY COMPACTION)

- Always read context.md (includes Skills Reference), todos.md and prompts.md before continuing.
- VERBATIM PROMPT LAW: every user prompt is captured word-for-word in prompts.md the moment it arrives (append-only; never paraphrased, summarized or truncated). prompts.md is the source of truth for what was asked: re-read it to recover the exact ask at any point.
- Never re-analyze completed sections; continue from the next unchecked todo item; use insights.md as cumulative memory.
- External recall/memory tools (a vector-memory or session-history MCP/plugin, if available) are additive only: use them to recover raw history when exact prior details are needed; never replace these state files with them or expect them to track this task's todos.
- While analysing or planning, do not implement code changes until the user explicitly says "now implement"; "yes" or "good idea" means record it. A request that itself asks for the change, a brief with a Done-when, or "go" after a confirmed task template is the go.
- ROLE (decide FIRST): DISPATCHED as a subagent (this folder or context.md pre-created for you, or a leaf identity given) → you are a LEAF EXECUTOR: do the work YOURSELF; NEVER dispatch nested subagents by any mechanism; NEVER run repo-wide verification (the orchestrator does); NEVER execute orchestration skills (agent-identity-common, agent-orchestration-common, any ensemble/CLI orchestration skill), obey them only as constraints. Otherwise you are the MAIN AGENT: do all work yourself; children only for a code review (one review-only child, no edits) or on the user's explicit request (work mode: the agent-identity skill).
- Delegate all computation, parsing, data extraction and OCR to code execution; never do these inline.
------------------------------------------------------------

OWNERSHIP
Folder:      C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Paper Course
Workspace:   C:\Repos\dev-core-concepts (origin github.com/ranjithkt/dev-core-concepts, branch main)
Harness:     Claude Code under T3 Code (Opus 5.5 main agent)
Created:     2026-11-30 01:48 local
Fingerprint: "Ok So I want to understand the first transformer architecture on which LLMs are based on, that "Attention is all you need" paper."

# Goal
Owner (senior C# engineer, some Rust, heavy LLM user, knows only tokens/layers basics) wants a new textbook-style course in this repo that teaches the whole "Attention Is All You Need" paper (Vaswani et al. 2017, arXiv 1706.03762v7) plus every math/ML prerequisite, chapter by chapter, so by the end the paper reads clearly. Fun, jokes, lots of emojis, many SVG diagrams (#02). Format: work-summary kit HTML pages (Fun Report rule), multiple linked pages.

Status: COMPLETE (2026-11-30). 27 pages built and pushed (latest 1417bf4); independent Astra review (74 findings) applied. Kit side-task done (#06, #07): backup made, zip found older, only styling fix ported (see insights). Open follow-ups: none required; optional ideas in the final summary. Follow-ups #09-#12 done (light white 3D code cards, kit controls harvest). #13 (2026-12-04): owner reading the course; Chapter 01 BPE section rewritten step by step with traced Rust data and sans-serif piece chips. #14 (2026-12-04): every mechanism section of ch01-22 expanded to the BPE level (worked tables from crate data with asserts, how-to-read notes, toy-to-paper scale); new Rust exports (ch03 lr_compare/line inputs, ch06 additive weights, ch11 FFN weights), Python checks 120/120; build.py gained source-string, tab, control-char and anchor checks. COMPLETE. #15/#16 (2026-12-09): ch02 explains 512 = dimensions; every chapter from ch02 introduces paper facts for a reader who has not read the paper; text spans the full page width (course.css overrides the kit's prose caps). #17/#18/#19 (2026-12-10): user-level skill write-course distilled from prompts #01-#18 at C:\Users\ranji\.agents\skills\write-course (SKILL.md + references learner-profile, explanation-craft, build-pipeline), mirrored to WSL, linked for Claude Code + Cursor on both OS, Gemini CLI index refreshed; Antigravity discovers it natively (CLI) or via skills.json (T3 instance); agent-artifacts backs up but does not link or propagate new skills and has no Antigravity recipe.

# Agreed decisions (owner #04, #05, #06, #07)
- Every code example in BOTH Rust (from scratch, no deps, the learner's "happiness" version) and Python with PyTorch (the version found everywhere) (#06). Choice 2 OK: small candle (Rust framework) peek boxes in a few key chapters, compile-verified in a separate crate; drop them if candle cannot build, and say so.
- Choice 1 OK: Rust companion crate, forward pass only; it is the single source of every worked number (numbers JSON), with tests pinning them. Python/PyTorch companion recomputes the same numbers and asserts agreement (cross-language check).
- Choice 3: Part IV = 3 FULL chapters (decoder-only + modern block changes; scaling; inference tricks), never reduced content (#06).
- Python allowed where needed (#05): page builder glue (kit is Python-only), PyTorch companion, latex2mathml for equations.
- Comparative perspective (#08): every concept the paper picks gets a "bigger menu" box: the family of alternatives (how many exist, one line each), which one(s) the paper used, why, and what later work switched to. Examples: attention scoring (additive, dot, scaled dot, general/bilinear, cosine), normalization (BatchNorm, LayerNorm, RMSNorm, GroupNorm), activations (sigmoid, tanh, ReLU, GELU, SwiGLU), positional schemes (sinusoidal, learned, relative, RoPE, ALiBi), tokenizers (word, char, BPE, WordPiece, Unigram, byte-level), optimizers (SGD, momentum, AdaGrad, RMSProp, Adam, AdamW), LR schedules, regularizers, decoding (greedy, beam, temperature/top-k/top-p), architectures (encoder-only, decoder-only, encoder-decoder), sequence models (RNN/LSTM/GRU, CNN, Transformer, SSM), metrics (BLEU, chrF, METEOR, COMET).

# Course layout (courses/attention-is-all-you-need/)
- index.html (home, syllabus, how to use), paper-map.html, notation.html, glossary.html, chapters/NN-slug.html (00-22).
- code/rust/ (crate attention_course, no deps; examples per chapter via ANCHOR regions; bin numbers -> raw/numbers.json), code/rust-candle/ (optional peek crate), code/python/ (PyTorch mirror + check_against_rust.py, requirements.txt).
- build/ (Python glue: build.py, helpers for blocks, SVG, MathML, syntax highlight, ANCHOR snippet extraction, nav; chapter content modules; course.css injected as kit extraCss). Generated specs not committed.
- raw/ (provenance: numbers.json, paper section map).
- .venv (gitignored) for torch + latex2mathml.

# Syllabus (23 chapters)
- Part 0: 00 Welcome and map.
- Part I Foundations: 01 the task (translation, tokens, BPE, autoregressive); 02 vectors and matrices; 03 neural nets and learning; 04 softmax, cross-entropy, perplexity; 05 embeddings; 06 before 2017 (RNN, LSTM, seq2seq, Bahdanau, CNNs).
- Part II Transformer: 07 QKV; 08 scaled dot-product + footnote 4; 09 multi-head; 10 masks + 3 uses; 11 FFN, residual, LayerNorm, dropout; 12 positional encoding; 13 full assembly + param count.
- Part III: 14 why self-attention (Table 1); 15 training (Adam, eq. 3, label smoothing, batching); 16 inference (beam search, length penalty, checkpoint averaging); 17 results (BLEU, FLOPs, Tables 2-4); 18 what heads learned (Figs 3-5) + paper bugs.
- Part IV: 19 decoder-only and modern block (Pre-LN, RMSNorm, GELU/SwiGLU, RoPE, GQA); 20 scaling (scaling laws, compute, MoE, pretraining to instruction tuning/RLHF); 21 inference tricks (KV cache, n^2 context, FlashAttention, quantization, sampling, speculative decoding, prompt caching). Claude internals not public: say so.
- 22 Capstone: read the paper together + final quiz.

# Sources
- Paper PDF (authoritative): C:\Users\ranji\Downloads\1706.03762v7.pdf. Extracted text: scratchpad paper\paper.txt (may vanish; re-extract with pypdf).
- Paper HTML (owner #03, clean equations): https://arxiv.org/html/1706.03762v7
- Kit: C:\Users\ranji\.agents\work-summary-kit (junction to C:\Repos\agent-artifacts\templates\work-summary-kit); backup C:\Users\ranji\.agents\work-summary-kit.backup-2026-11-30.
- Repo conventions: root README.md; existing course code-organization-mastery is Markdown; this course is HTML per owner (#01).

# Skills Reference
- agent-identity-common (main agent, do work yourself, review child only).
- stateful-work (this folder).
- rust-engineering (load before writing the Rust crate).
- Fun Report rule: work-summary kit for every page; no em dashes; no navy (scan SVG/CSS colors by code).
- Visible Children and Roster Rule for the review child (T3 delegate_task, Astra serviceTier priority, xhigh).

- write-course (owner corrections), powershell-syntax-gotchas (Windows commands).

## Active follow-up #21 (2026-12-11, Codex under T3)
Reader hit Chapter 02 #dot with no reason to learn the operation. Use the preceding arrows to pose a scoring problem, walk the comparison, explain the attention use before symbols. Preserve generated-page anchors and the course style. Check other openings for the same jump and record the teaching lesson per write-course. This follow-up supersedes old build placeholders, covered by checked milestones above.

Status #21: Chapter 02 regenerated from private copy with work-summary kit 2026-12-11.1. Edge checks use file URLs at 2000 and 380 px. No server. Course-wide first-block scan identified the other four formula-first openings.

Chapter 02 verified at both widths. Follow-up covers other equation-first sections only. write-course explanation-craft lesson appended on Windows and Debian.

Status #21 complete. Built 27 pages without warnings in an isolated copy. Delivered only regenerated Chapters 02, 11, 19, 20 and 21. Teaching lesson synced to both shared skill installations.

## #22 and #23 (2026-12-11) whole-course introductions
#23 extends #22 to all sections before Chapter 02 #dot as well. See the course through the eyes of a first-time reader. Improve openings that skip the reason for a concept, including prose, diagrams, tables, comparisons and capstone passages. Preserve useful explanations, examples and course layout. Use write-course, stateful-work, agent-identity-common, powershell-syntax-gotchas.

Whole-course inventory: 195 chapter sections and 15 home/reference sections. First pass through home and Chapters 00 to 06 connects the words in a sentence to tokenization, representation, learning and context. Private builds use reading-copy-22, removed before staging.

Chapters 07 to 13 revised and built using the local course pipeline. Recheck the full set after Part III, Part IV and the capstone.

All page sources drafted. Private full build clean. Checking continuity and retained material before delivering the generated files.

First browser sweep found a phone-only overflow in Chapter 08. Resolve in course content if supported and repeat verification.

Final #22/#23 revision covers 134 of 210 section bodies plus page leads. All 23 chapters and home, notation, glossary and paper map rebuilt. Work-summary kit 2026-12-11.2. No local port.

Status #22/#23 complete. All 27 pages installed, checked and pushed to main through 19b963a. Shared write-course lesson on Windows and WSL now covers introductions to prose, diagrams, comparisons and quotations.

## #24 and #25 (2026-12-13) cosine similarity
Explain whether the Chapter 02 comparison computes the actual trigonometric cosine. Label the adjacent side and hypotenuse with their names, values and construction in the exact cat/kitten example. Preserve #dot and build a reachable explanation. Use write-course, agent-identity-common, stateful-work and powershell-syntax-gotchas.

Chapter 02 #cosine added. Dot product, signed adjacent side, hypotenuse, angle and actual cosine checked against full-precision toy data. Follow-up reminders in ch05, ch08, ch12 and glossary.

Status #24/#25: Ready and verified. Chapter 02 #cosine labels both right triangles and explains the first row at full precision. References in Chapter 05, Chapter 08, Chapter 12 and glossary are consistent. No local server.

## #26 (2026-12-13) motivation for direction
Explain why the cosine section isolates direction, when length distorts a ranking and when magnitude matters. Preserve Chapter 02's triangles and examples.

Status #26 complete. Chapter 02 #cosine gives a duplicated-log search example and a controlled ranking change. No local server.

## #27 (2026-12-13) explain the decisions after cosine similarity
Reader requests the same depth of clarification from Chapter 02 #matrices through Chapter 22. Baseline f86dda2. Read all remaining headings, opening and closing explanations, related tables and questions. Preserve earlier sections. Apply write-course and the existing course build contract.

First pass complete through Chapter 06. Baseline and private build outputs remain separate for final checks. No server used.

Chapters 07 to 13 built with checked score, head, masking and shape examples. Remaining work includes Chapters 14 to 22 and the full reading checks.

Part III, IV and capstone changes drafted. Initial full build clean, stricter content comparison caught visible markup in a pair of existing maths passages.

Before/after comparison covers 176 remaining sections, with 80 changed across 21 chapters. All 27 pages built. First layout checks passed, then mobile screenshots showed room to improve the five new comparison tables.

Revised 80 of 176 sections from matrices through the capstone. All 21 chapter sources and HTML files ready. Tested against f86dda2 and copied only those verified outputs.

Status #27 complete. All 21 revised chapters published on main through 339129c, independently checked. No action needed before reading.

## #28 (2026-12-13) keep score(cat, candidate) through matrix multiplication
The reader wants a single convention across the two Chapter 02 screenshots. Carry scalar calls into a row and a labelled score grid, then map the diagram and the later QKᵀ notation back to the same arguments. Baseline 700d994. Skills: agent-identity-common, stateful-work, write-course, powershell-syntax-gotchas.

Chapter 02 uses two fixed lists through a new interactive score grid. The separate sentence example now follows the rectangular example. Chapters 06 to 08 reconnect the arguments to Q and K.

First interaction pass complete. Added orientation counterexample and carried the same coordinate through the original whole-number example.

Status #28 verified. Chapter 02 #matmul contains the selectable score grid, with the same convention in Chapters 06, 07 and 08. Retained the original integer example, diagrams and cosine lesson.

## #29 (2026-12-13) derive dimensions before using them
Explain where 512 × 512 comes from, update write-course, apply principle from Chapter 02 through the rest of the course. Baseline f416cf7, owner's local v7 paper, prior score-grid convention, build/lib/paper.py, raw data and existing kit. Skills: write-course, stateful-work, agent-identity-common, powershell-syntax-gotchas.

Chapter 02 #weights now follows #matmul and precedes #sentence. New private render passed. Final edits, skill and downstream pass pending.

Ch02 example wired into source. write-course entry point and explanation-craft updated in both homes. Downstream pass applied through ch08, remaining ch09 to ch22 and lookup aids.

Through ch15: explained projection widths, storage versus compute, mask geometry, hidden units and the training state for each weight. Validate using complete build with all cross-linked targets.

Draft through the remaining chapters, capstone, notation page and glossary complete. Full build restored all cross-links. Check inline symbol continuity, formula equivalence and layout before delivery.

Full 27-page build and baseline comparison passed. 59 revised/new section bodies including 21 chapters and two reference aids. Rechecking link navigation at both screen sizes.

Full before/after and device checks passed. After reviewing screenshots, give the memory problem before the cache dimensions and derive the gated width before the first summary table.

Status #29 complete. Feature-weight lesson at Chapter 02 #weights. 60 section bodies revised or added in 23 pages from Chapter 02 through Chapter 22, glossary and notation. All 21 chapter commits published through d7b70a0. Both write-course installations updated.
