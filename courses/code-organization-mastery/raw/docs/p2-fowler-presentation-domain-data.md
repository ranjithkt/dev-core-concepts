# Extract — Martin Fowler: Presentation Domain Data Layering (PDDL)

Source URL: https://martinfowler.com/bliki/PresentationDomainDataLayering.html
Captured: 2026-07-17 (ET) via WebFetch. Real source.

## Core
- The most common modularization of an information-rich program: three broad layers —
  **presentation (UI)**, **domain logic (business)**, **data access**.
- Composite view: PDDL = presentation-domain + domain-data. Chief benefit = **reduced scope of
  attention**; secondary benefits = substitutability and testability (seams for TestDoubles).

## Layering nuances relevant to the taxonomy
- **Relaxed / more-than-3 layers:** common variations add a **Service Layer** between domain and
  presentation, or split presentation via a **Presentation Model**. "More layers doesn't break the
  essential pattern." (Supports Open-vs-Closed / Relaxed-vs-Strict layering entries.)
- **Dependency direction:** dependencies "generally run top to bottom" (presentation→domain→data).
  A key variation: introduce a **Mapper** so the **domain does not depend on its data sources** —
  "this approach is often referred to as a **Hexagonal Architecture**." (Boundary/DTO mapping.)
- **Logical layers ≠ physical tiers:** all three layers can run on a laptop, or be split across
  desktop + DB server, or rich client + **Backend-For-Frontend (BFF)** (BFF treated as a
  presentation layer). [Reinforces v1 a-00 layers-vs-tiers.]
- **Granularity:** PDDL should be applied at *relatively small granularity*; once a layer grows,
  don't keep PDDL as the top-level modules — split the top level into **domain-oriented modules**
  that are *internally* layered. (Cites Simon Brown; "teams should be full-stack, not layer-siloed"
  — the layer-team AntiPattern.)
