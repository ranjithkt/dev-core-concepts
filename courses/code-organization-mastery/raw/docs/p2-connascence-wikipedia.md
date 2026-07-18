---
concept: Connascence (Page-Jones metric — strength/locality/degree; static & dynamic forms; contranascence)
source: Wikipedia — "Connascence"
url: https://en.wikipedia.org/wiki/Connascence
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Connascence — extracts (→ course b-05)

Connascence: a software-design metric introduced by **Meilir Page-Jones** quantifying the degree and type of dependency between components, evaluating **strength** (difficulty of change) and **locality** (proximity in the codebase), plus **degree** (how many components affected). Categorized **static** (analyzable at compile-time) vs **dynamic** (detectable at runtime).

## Forms (as documented / corroborated)
- Static: Connascence of **Name**, **Type**, **Meaning/Convention**, **Position**, **Algorithm**.
- Dynamic: Connascence of **Execution (order)**, **Timing**, **Value(s)**, **Identity**.
- CoName is the weakest/most resilient; CoMeaning stronger; CoPosition fragile (reordering breaks the interface). "Connascence types themselves exhibit a natural hierarchy of strength."

## Governing framing
"Dependencies with high strength, wide scope, and spanning distant boundaries are significantly harder to refactor" — i.e. **strength × distance = pain** (the b-03 mantra). Modern mitigations: dependency injection, interface-based programming.

## Contranascence (residual NEW vs v1 b-03)
Page-Jones also defined **contranascence** — the requirement that elements must *differ* (e.g. names in the same scope must not collide, or two modules must NOT share a form). It is the complement of connascence and is the expansion candidate here; the 9 connascence forms + strength/degree/locality are already in b-03#connascence.

Course dedup: all 9 forms + strength/degree/locality already in b-03; **contranascence** (and an explicit static/dynamic reference table) is the expansion.
