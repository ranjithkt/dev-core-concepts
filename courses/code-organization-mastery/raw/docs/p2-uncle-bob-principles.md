---
concept: Principles of OOD — SOLID (class) + package principles (REP, CCP, CRP, ADP, SDP, SAP)
source: Robert C. Martin (Uncle Bob) — "The Principles of OOD"
url: http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod
primary_source: R.C. Martin, Agile Software Development: Principles, Patterns, and Practices (Prentice Hall, 2002); "Granularity", C++ Report Nov-Dec 1996
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# The Principles of OOD — verbatim one-liners (→ course b-06; SOLID already in b-01)

The principles "focus very tightly on dependency management." First five are class-design (SOLID, already covered in course b-01). The next six are **package principles**.

## Class principles (SOLID) — DEDUP: already course b-01
- **SRP** — "A class should have one, and only one, reason to change."
- **OCP** — "You should be able to extend a class's behavior, without modifying it."
- **LSP** — "Derived classes must be substitutable for their base classes."
- **ISP** — "Make fine grained interfaces that are client specific."
- **DIP** — "Depend on abstractions, not on concretions."

## Package cohesion principles (what to put inside a package) — NEW → b-06
- **REP — Release/Reuse Equivalency Principle** — "The granule of reuse is the granule of release."
- **CCP — Common Closure Principle** — "Classes that change together are packaged together." (SRP for packages.)
- **CRP — Common Reuse Principle** — "Classes that are used together are packaged together." (ISP for packages.)

## Package coupling principles (relationships between packages) — NEW → b-06
- **ADP — Acyclic Dependencies Principle** — "The dependency graph of packages must have no cycles."
- **SDP — Stable Dependencies Principle** — "Depend in the direction of stability."
- **SAP — Stable Abstractions Principle** — "Abstractness increases with stability." (Ties to A + I = 1 main sequence; see package-metrics extract.)

Note (from the same page): Uncle Bob frames the **Law of Demeter** as a matter of dependencies / an OCP consequence ("system.trunk.line.lineCard.connect() knows about four classes"). Course dedup: LoD already at b-04#law-of-demeter.
