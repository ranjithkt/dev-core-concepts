------------------------------------------------------------
STATEFUL FOLDER: C:\Repos\dev-core-concepts\.stateful-work\2026-12-11 LLM Architecture Papers Report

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
Folder:      C:\Repos\dev-core-concepts\.stateful-work\2026-12-11 LLM Architecture Papers Report
Workspace:   C:\Repos\dev-core-concepts
Harness:     Claude Code (under T3 Code)
Created:     2026-12-11 08:30
Fingerprint: "List me all the research papers on which the core architecture of all latest LLM models are based on"

## Goal (status: delivered, follow-up on layout)
Research, then deliver one HTML report (work-summary kit) that:
- lists the research papers the core architecture of today's LLMs rests on (Attention Is All You Need level: the papers whose ideas sit inside the model), each with a plain basic explanation of what it introduced and how an LLM uses it;
- maps current models (as of 2026-12-11) to the architecture pieces they use, with a source per claim.

## Key constraints and facts
- Knowledge cutoff June 2026; today 2026-12-11 → models released after mid-2026 must come from web research, not memory.
- Closed models (OpenAI GPT, Anthropic Claude, Google Gemini, xAI Grok current) publish little architecture → every model cell labelled confirmed (maker's paper or model card) / reported (credible third party) / undisclosed; never guessed.
- Report, not a course → no Rust/PyTorch companion code unless owner asks (course-style memory applies to courses).
- Owner rules: work-summary kit (`C:\Users\ranji\.agents\work-summary-kit`, read its sensitive/README.md then README first), fun sarcastic tone with emojis, no em dashes, no navy, location = owner's choice (proposed `C:\Repos\dev-core-concepts\reports\llm-architecture-papers\`).
- Git: stay on main, pull --no-rebase before push, commit .stateful-work with the work.

## Skills Reference
- stateful-work (C:\Users\ranji\.agents\skills\stateful-work\SKILL.md)
- agent-identity-common (C:\Users\ranji\.agents\skills\agent-identity-common\SKILL.md): do all work myself; children only for review or on explicit request
- work-summary kit: C:\Users\ranji\.agents\work-summary-kit (README, sensitive/README.md, example.json templates)
- dataviz skill if a chart is drawn
- Memory: course-style-preferences, attention-course-lessons (kit gotchas: no single-asterisk italics, flag emoji, math needs uv latex2mathml, phone-width check in 380px iframe)

## Layout follow-up (#04 to #07)
- Owner asks to correct text that wraps early in the screenshot. Source: ~/Rust/ensemble-tracker/controls.css and controls.js, inlined into example.html and ~/Rust/.stateful-work/2026-11-20 Trader News Bot Build/registry.html (The goal, #sec-2). Only presentation is in scope. Preserve embedded data and concurrent work.
- Separate LLM report: reports/llm-architecture-papers/index.html. Change only on a demonstrated defect. Tracker uses its own template.
- Evidence: tracker README, repo AGENTS and NORTH-STAR, Edge checks via port 8090 (task-only temporary profile). Skills also include powershell-syntax-gotchas. Resumed in Codex under T3.
- Complete: CSS and refreshed output pushed on Rust master, f08b0433eb. Verified live file and report in Edge at six widths. No report content or trading changes. This repository keeps the checker and task records on main.

## #08 report width
Owner #08 supplies file:///C:/Repos/dev-core-concepts/reports/llm-architecture-papers/index.html, screenshot Section 4 #kv. Paragraphs must use the same horizontal space as tables. No changes to the tracker or research. Kit C:\Repos\agent-artifacts\templates\work-summary-kit, Windows and WSL main, report on main. Kit README and sync builder README own template renders and versioned packet. Test with scratch/layout_check.mjs on Edge, temporary port 8090 when free.
Complete. Report rebuilt and viewed in Edge. Kit 2026-12-11.1 at 35c0638 in both clones. Verified local transfer ZIP in Downloads. No additional report changes needed.
