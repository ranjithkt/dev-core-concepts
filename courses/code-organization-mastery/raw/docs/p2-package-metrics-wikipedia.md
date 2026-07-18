---
concept: Software package metrics (Martin) — Ca, Ce, A, I, D, dependency cycles
source: Wikipedia — "Software package metrics"
url: https://en.wikipedia.org/wiki/Software_package_metrics
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Software package metrics — extracts (→ course b-07; support b-06 package principles)

Defined by **Robert C. Martin** in *Agile Software Development: Principles, Patterns, and Practices* (2002). A "package" = a group of related classes.

- **Number of classes and interfaces** — indicator of the package's extensibility.
- **Afferent couplings (Ca)** — number of classes *in other packages* that depend upon classes within this package (signals *inward*); indicator of the package's **responsibility**.
- **Efferent couplings (Ce)** — number of classes in other packages that classes in this package depend upon (signals *outward*); indicator of the package's **dependence on externalities**.
- **Abstractness (A)** = (abstract classes + interfaces) / total classes. Range 0..1 (0 = fully concrete, 1 = fully abstract).
- **Instability (I)** = Ce / (Ce + Ca). Range 0..1 (0 = maximally stable, 1 = maximally unstable). Indicator of resilience to change.
- **Distance from the main sequence (D)** = |A + I − 1|. Perpendicular distance from the idealized line A + I = 1. D=0 is optimally balanced. Ideal packages are either abstract+stable (I=0, A=1) or concrete+unstable (I=1, A=0).
- **Package dependency cycles** — reported with the hierarchical paths of packages participating in cycles (ties to the Acyclic Dependencies Principle).

"See also: Dependency inversion principle — a method to reduce coupling (Martin 2002:127)."

Course use: Ca, Ce, A, I, D are the **Martin metrics** rows in b-07; the main-sequence (A+I=1) balance + cycles directly ground the SDP/SAP/ADP package-coupling principles in b-06.
