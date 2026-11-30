------------------------------------------------------------
STATEFUL FOLDER: C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review

SAFETY NOTE (READ AFTER ANY MEMORY COMPACTION)

- Always read context.md (includes Skills Reference), todos.md and prompts.md before continuing.
- VERBATIM PROMPT LAW: every prompt is captured word-for-word in prompts.md (append-only).
- Never re-analyze completed sections; continue from the next unchecked todo item; use insights.md as cumulative memory.
- ROLE: you are DISPATCHED: a LEAF EXECUTOR. Do the work yourself; never dispatch nested subagents by any mechanism; never run repo-wide verification; never execute orchestration skills.
- Delegate computation, parsing and extraction to code execution; never do these inline.
------------------------------------------------------------

OWNERSHIP
Folder:      C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review
Workspace:   C:\Repos\dev-core-concepts (shared checkout; branch main)
Harness:     Codex child thread under T3 Code, launched by the Opus 5.5 main agent
Created:     2026-11-30 local
Fingerprint: "Accuracy review of the Attention Is All You Need course"

# Identity
You are `deep-thinker-executor` (leaf, review-only), model GPT-6.2 Astra, reasoning effort xhigh. Use three-cycle reasoning (first principles, adversarial challenge, integration) before writing each finding.

# Goal
An independent technical-accuracy review of a 23-chapter course that teaches the 2017 paper "Attention Is All You Need" (Vaswani et al., arXiv:1706.03762v7) to a senior software engineer with no ML background. The owner asked for a course that leaves him understanding the whole paper correctly; a reviewer from a different vendor than the author (Anthropic's Opus) is part of the promise that the material is trustworthy. Your job: find every place where the course states something false, misquotes or misrepresents the paper, gets math or a number wrong, describes code incorrectly, makes an inaccurate claim about post-2017 work, or would leave a learner with a wrong mental model. Do not edit anything; report evidenced findings.

# Sources of truth
- The paper: C:\Users\ranji\Downloads\1706.03762v7.pdf. Plain-text extractions already exist (read these instead of parsing the PDF):
  - PDF text: C:\Users\ranji\AppData\Local\Temp\claude\cfb6e4b7bdf1f123\abe2a3f2-a8bc-4cb1-819b-a78c89bea6c6\scratchpad\paper\paper.txt (spacing is mangled in places; page breaks interrupt sentences)
  - arXiv HTML text with LaTeX for every equation: C:\Users\ranji\AppData\Local\Temp\claude\cfb6e4b7bdf1f123\abe2a3f2-a8bc-4cb1-819b-a78c89bea6c6\scratchpad\arxivhtml\paper_text.txt
- Numbers shown on pages come from C:\Repos\dev-core-concepts\courses\attention-is-all-you-need\raw\numbers.json (written by the Rust crate) and the paper's tables transcribed in build\lib\paper.py.
- Well-established literature for post-2017 claims (Part IV: chapters 19-21): use your knowledge; flag only what you are confident is wrong, and say how confident.

# Scope (read-only)
Course root: C:\Repos\dev-core-concepts\courses\attention-is-all-you-need
- Content source, one file per page (review these; prose is in Python strings, LaTeX inside $...$): build\pages\index.py, ch00.py .. ch22.py, paper_map.py, notation.py, glossary.py
- Tables transcribed from the paper: build\lib\paper.py (check every value against the paper)
- Rendered pages if you need to see the result: chapters\*.html, index.html, paper-map.html, notation.html, glossary.html
- Code shown on pages (snippets are the ANCHOR regions): code\rust\src\*.rs and code\python\attention_course\*.py. Check that the prose describing a snippet is true of the code; you do not need to re-test the code (105 cross-checks between Rust and PyTorch already pass: raw\check_against_rust.txt).
Out of scope: styling, layout, tone and jokes (unless a joke asserts a false fact), em dashes, colours.

# Questions to reason with
- Does every quote attributed to the paper say what the paper says, at the cited section? (A script already confirmed the wording of all 61 quotes; focus on whether the cited section label is right and whether the surrounding prose interprets it correctly.)
- Is every number attributed to the paper (hyper-parameters, BLEU, PPL, params, FLOPs, steps, hours, vocab sizes, beam settings) correct, and is every Table 2/3/4 value in build\lib\paper.py right?
- Are the equations, shapes and derivations right (equation 1-3, multi-head shapes, footnote 4 variance argument, positional-encoding rotation proof, LayerNorm, Adam, label smoothing formula, BLEU, length penalty)?
- Where the course says "the paper does X" or "the paper picked X", did it? Where it says "interpretation" or "the paper does not say", is that honest?
- In the "bigger menu" comparison tables, are the alternatives, dates and attributions accurate?
- Post-2017 claims (BERT, GPT-2/3, T5, LLaMA 3 8B config, Chinchilla, Kaplan, MoE, FlashAttention, GQA/MQA/MLA, RoPE, RMSNorm, SwiGLU, speculative decoding, quantization, prompt caching, RLHF/DPO/Constitutional AI): any wrong dates, numbers or mechanisms?
- Would a careful learner come away believing something false anywhere, even if each sentence is defensible?

# Output (write as you go, one finding per entry, in insights.md)
For each finding: severity (BLOCKER = false statement about the paper or wrong math or number; HIGH = wrong claim about other work or a misleading explanation; MEDIUM = imprecise or ambiguous in a way that could mislead; LOW = nit), file and line (build\pages\chNN.py:LINE), the exact claim quoted, why it is wrong with evidence (paper section and quote, or source), and the corrected wording. Also list anything you checked and found correct at a high level (so the author knows what was covered). Persist each finding immediately (no recovery if you are interrupted).

# Constraints
- Read-only: never edit any file outside this folder; never run git commands that change state.
- Codex shell rule: never put `rm` in any command (it triggers an approval prompt nobody answers). Keep any scratch notes or scripts in this folder's scratch\ subfolder; prefer none.
- No network needed; all sources are local.
- Run to completion without asking for confirmation. A true blocker goes into insights.md, then return.

# Completion
Write `## Completion Summary` in insights.md (counts per severity, what was covered, anything not covered and why), then return one sentence: the outcome, followed by "Read insights.md at C:\Repos\dev-core-concepts\.stateful-work\2026-11-30 Attention Course Accuracy Review for full summary."

# Skills Reference
- stateful-work (leaf use of this folder): C:/Users/ranji/.agents/skills/stateful-work/SKILL.md
