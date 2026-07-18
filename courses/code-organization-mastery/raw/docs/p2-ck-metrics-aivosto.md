---
concept: Chidamber & Kemerer OO metrics suite — WMC, DIT, NOC, CBO, RFC, LCOM (+ LCOM variants)
source: Aivosto Project Metrics Help — "Chidamber & Kemerer object-oriented metrics suite"
url: https://www.aivosto.com/project/help/pm-oo-ck.html
primary_source: Chidamber & Kemerer, "A Metrics Suite for Object Oriented Design", IEEE TSE 20(6), 1994 (MIT Sloan WP 1993)
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Chidamber & Kemerer (CK) OO metrics — extracts (→ course b-07)

Original CK suite = 6 per-class metrics: **WMC, DIT, NOC, CBO, RFC, LCOM1**. Later amended with RFC′, LCOM2, LCOM3, LCOM4 by other authors.

- **WMC — Weighted Methods per Class** = number of methods defined in the class (optionally weighted by complexity). High WMC → more faults, more app-specific, harder to reuse. Guides restructuring into smaller classes.
- **DIT — Depth of Inheritance Tree** = maximum inheritance path from the class to the root. Deeper → inherits more, more complex; recommended DIT ≤ 5. High DIT → more faults.
- **NOC — Number of Children** = number of immediate subclasses. Measures breadth (DIT measures depth). High NOC can indicate misuse of subclassing; high NOC + high WMC → poor design at top of hierarchy.
- **CBO — Coupling Between Object classes** = number of classes to which a class is coupled (uses or used-by; counted once). High CBO is undesirable (harms modularity/reuse, raises fault-proneness). Rule of thumb CBO > 14 too high.
- **RFC — Response For a Class** = |response set| = M + R, where M = methods in the class, R = remote methods directly called. **RFC′** = M + R′ (R′ = remote methods called recursively through the full call tree). Higher RFC → more complex, harder to test/debug.
- **LCOM1 — Lack of Cohesion of Methods** = the 6th CK metric; heavily critiqued, spawning alternatives:
  - **LCOM2 / LCOM3** — normalized reformulations based on method-attribute usage.
  - **LCOM4** — connected-components of the method/attribute graph (1 = cohesive; >1 = candidate to split). The most widely recommended cohesion metric today.

Reference values (NASA study) show higher CBO/WMC/LCOM1 correlate with lower quality.

Course use: WMC/DIT/NOC/CBO/RFC/RFC′/LCOM1..4 are the **CK-suite** rows in b-07; LCOM operationalizes b-03#cohesion; CBO operationalizes b-03#coupling; DIT/NOC operationalize the b-00 inheritance discussion.
