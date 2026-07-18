---
concept: Cohesion (types ladder — coincidental → functional, + informational/atomic)
source: Wikipedia — "Cohesion (computer science)"
url: https://en.wikipedia.org/wiki/Cohesion_(computer_science)
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Cohesion (computer science) — verbatim/close extracts (→ course b-05)

Origin: coupling & cohesion invented by **Larry Constantine** (late 1960s, Structured Design); published in Stevens, Myers & Constantine (1974, *IBM Systems Journal*) and Yourdon & Constantine (1979). Cohesion is an **ordinal** measure ("high"/"low"); high cohesion correlates with loose coupling.

## Types of cohesion (worst → best)
1. **Coincidental cohesion (worst)** — parts grouped arbitrarily; only relationship is being grouped together (e.g. a "Utilities" class).
2. **Logical cohesion** — parts grouped because logically categorized to do the same *kind* of thing, even if different by nature; often selected by a flag (e.g. all mouse+keyboard input routines; bundling all models/views/controllers).
3. **Temporal cohesion** — parts grouped by the *time* they are processed (e.g. an exception-handler that closes files, writes an error log, and notifies the user).
4. **Procedural cohesion** — parts grouped because they always follow a certain *sequence of execution* (e.g. check file permissions, then open the file).
5. **Communicational / informational cohesion** — parts grouped because they operate on the *same data* (e.g. a module operating on the same record). Wikipedia merges communicational and informational here.
6. **Sequential cohesion** — output of one part is the input to another, assembly-line style (e.g. read data from a file, then process it).
7. **Functional cohesion (best)** — all parts contribute to a *single well-defined task* (e.g. lexical analysis of an XML string).
- **Perfect / atomic cohesion** — cannot be reduced further (a single indivisible task).

Constantine/Yourdon/McConnell note: first two levels are inferior; communicational & sequential are "very good"; functional is superior. The ranks are ordinal, not a steady linear scale.

## Informational cohesion (the residual NEW type vs v1 b-03)
Card & Glass's "informational cohesion" (a module whose components each operate on the same data structure but through **separate entry points**) is the recognized 8th type beyond the classic Constantine ladder; Wikipedia folds it into "communicational/informational". Course dedup: the 7 classic levels are already in b-03#cohesion; **informational cohesion** is the expansion candidate.
