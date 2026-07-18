---
concept: Coupling (types — content → data/message, OO subclass/temporal, dynamic/semantic/logical, dimensions, fan-in/out)
source: Wikipedia — "Coupling (computer programming)"
url: https://en.wikipedia.org/wiki/Coupling_(computer_programming)
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Coupling (computer programming) — extracts (→ course b-05, cross-ref b-07 metrics)

Coupling = degree of interdependence between modules; "not binary but multi-dimensional." Invented with cohesion by **Larry Constantine** (Structured Design). Low coupling ↔ high cohesion.

## Procedural (structured-design) coupling types (high → low)
- **Content coupling (high)** — one module uses/branches into the code of another; violates information hiding.
- **Common coupling** — modules share global mutable data.
- **External coupling** — modules share an externally imposed data format, protocol, or device interface.
- **Control coupling** — one module controls another's flow by passing a "what-to-do" flag.
- **Stamp coupling (data-structured)** — a whole composite record is passed when only part is needed (e.g. a `UserProfile` returning the entire profile when one attribute is used → bandwidth + spurious re-test).
- **Data coupling** — modules share only elementary data via parameters (healthy default).

## Object-oriented additions (residual NEW vs v1 b-03)
- **Subclass coupling** — child↔parent relationship; child connected to parent, not vice-versa.
- **Temporal coupling** — two actions bundled into one module *just because they happen at the same time* (Fowler's runtime-order sense — distinct from temporal *cohesion*).

## Recent / measured coupling concepts
- **Dynamic coupling** — run-time evaluation; static metrics lose precision under heavy dynamic binding/inheritance (Arisholm, Briand, Føyen 2004).
- **Semantic coupling** — conceptual similarity via comments/identifiers (e.g. latent semantic indexing).
- **Logical (evolutionary / change) coupling** — entities that historically change together across the release history.

## Coupling dimensions (Gregor Hohpe, EIP)
Technology, Location, Topology, Data-Format & Type, Semantic, Conversation, Order, Temporal dependency.

## Module-coupling metric inputs (→ metrics file b-07)
Fan-out `w` = number of modules called; fan-in `r` = number of modules calling this one. Coupling(C) = 1 − 1/(di + 2·ci + do + 2·co + gd + 2·gc + w + r), ranging ~0.67 (low) → 1.0 (high).

## Coupling vs Connascence (Page-Jones)
Coupling = *what* is shared + how tightly (strength, scope). Connascence = a systematic framework measuring dependencies on **strength** (effort to refactor), **locality** (proximity), **degree** (how many components). Static (compile-time) vs dynamic (runtime). CoName weaker than CoMeaning; CoPosition is fragile.

Course dedup: content/common/external/control/stamp/data + message already in b-03#coupling; **subclass, temporal, dynamic, semantic, logical/evolutionary, afferent/efferent** are the expansion candidates.
