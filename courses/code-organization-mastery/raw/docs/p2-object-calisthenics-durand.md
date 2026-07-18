---
concept: Object Calisthenics — Jeff Bay's 9 rules
source: William Durand — "Object Calisthenics" (summarizing Jeff Bay, The ThoughtWorks Anthology)
url: https://williamdurand.fr/2013/06/03/object-calisthenics/
primary_source: Jeff Bay, "Object Calisthenics", in The ThoughtWorks Anthology (Pragmatic Bookshelf, 2008)
hub_or_docs: docs
captured_at: 2026-07-17 (ET)
captured_by: research-p2 (taxonomy-ood)
---

# Object Calisthenics — the 9 rules (→ course b-09)

Programming exercises formalized as 9 rules by **Jeff Bay**; goal = maintainability, readability, testability, comprehensibility. "Guides, not laws — find your balance."

1. **Only One Level Of Indentation Per Method** — extract nested loops/conditionals into methods (Fowler's Extract Method).
2. **Don't Use The ELSE Keyword** — prefer early return / guard clauses; or polymorphism (Null Object, State, Strategy) instead of if/else on a status.
3. **Wrap All Primitives And Strings** — encapsulate primitives with behavior into objects (avoids Primitive Obsession; DDD Value Objects like `Money`, `Hour`).
4. **First Class Collections** — any class holding a collection has no other member variables; the collection's behaviors (filter, apply-rule) get a home.
5. **One Dot Per Line** — don't chain calls across strangers (direct application of Law of Demeter); exempts Fluent Interfaces / Method Chaining (query builders).
6. **Don't Abbreviate** — if a name is too long/repeated, the real problem is duplication or an SRP violation, not the name.
7. **Keep All Entities Small** — no class over ~50 lines, no package over ~10 files (Durand: 50→150 is defensible).
8. **No Classes With More Than Two Instance Variables** — the hardest rule; forces high cohesion + decoupling; distinguishes classes that hold one state vs coordinate two.
9. **No Getters/Setters/Properties** — "Tell, Don't Ask"; accessors OK for display, but decisions based on an object's state belong *inside* the object.

Course dedup: rule 5 ≈ b-04#law-of-demeter; rule 9 ≈ b-04#tell-dont-ask; rule 3 ≈ b-04#invariants (make illegal states unrepresentable / value objects). All 9 rules as a *named set* are NEW → b-09; cross-reference the overlaps.
