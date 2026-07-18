---
title: P2 Taxonomy — Object-Oriented Design (near-exhaustive enumeration)
captured_by: research-p2 (taxonomy-ood synthesis)
captured_at: 2026-07-17 (ET)
status: complete taxonomy backbone — dedup vs v1 (b-00..b-04, c-01, c-04); NEW grouped into proposed files b-05..b-11
inputs: raw/docs/p2-*.md (7 canonical extracts) + course part-b-oo-foundations/b-00..b-04 (dedup baseline)
scope_note: This is an INVENTORY (1-line intents, dedup flags, proposed homes, provenance) — NOT lessons. No existing course files edited; b-05.. lessons are only PLANNED here.
---

# P2 — Object-Oriented Design Taxonomy Backbone

Oxford-dictionary-grade enumeration of the well-established OO / software-design **cohesion & coupling types, connascence forms, package principles, design metrics, laws & principles, object calisthenics, and OO relationships**. Each row is marked either **already covered in v1** (with its existing home) or **NEW** (with a proposed home in a planned file `b-05`..`b-11`).

## How to read the tables
- **Status** = `v1: <file>#<anchor>` (the concept already has a home in the shipped course — do NOT re-teach; the new file only cross-references or expands it) **or** `NEW` (no v1 home; a lesson is proposed).
- **Proposed home** = the planned `b-0N#anchor` where the concept's expanded treatment (or reference-table row) will live. v1-covered rows still get a proposed home when the new file provides an exhaustive reference table that lists them for completeness (a "dual home" — the *authoritative teaching* stays in v1).
- **Canonical source URL** = a real, verified page (see `raw/docs/p2-*.md` for captured extracts). No URL is fabricated.
- Anchors follow **GitHub slug rules**: lowercase, punctuation stripped, spaces → hyphens. Full ordered anchor contract is in the last section.

**v1 dedup baseline (do NOT re-propose as NEW):** b-00 pillars (`#encapsulation` `#abstraction` `#inheritance` `#polymorphism`) · b-01 SOLID (`#…-srp` `#…-ocp` `#…-lsp` `#…-isp` `#…-dip`) · b-02 GRASP (9 anchors incl. `#low-coupling` `#high-cohesion` `#protected-variations`) · b-03 (`#cohesion` 7 forms, `#coupling` 7 forms, `#connascence` 9 forms + strength/degree/locality) · b-04 (`#composition-over-inheritance` `#dry-kiss-yagni` `#law-of-demeter` `#tell-dont-ask` `#value-vs-entity` `#invariants`) · c-01 `#dependency-injection` · c-04 `#value-object` `#entity`.

---

## Group 1 — Cohesion types (structured-design ladder)

Source ground: `raw/docs/p2-cohesion-wikipedia.md`. The classic 7-level Constantine/Yourdon ladder is already enumerated in **b-03#cohesion**; the residual expansion is *informational* and *atomic/perfect* cohesion (and the OO "object cohesion" note).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Coincidental cohesion | Worst — parts grouped arbitrarily (a "Utilities" grab-bag). | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Logical cohesion | Same category of thing, selected by a flag (all "I/O ops"). | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Temporal cohesion | Grouped by the time they run (a boot/startup routine). | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Procedural cohesion | Grouped by a fixed execution sequence on unrelated data. | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Communicational cohesion | Grouped because they operate on the same data/record. | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Sequential cohesion | Output of one part feeds the next (pipeline stage). | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Functional cohesion | Best — all parts serve one well-defined task. | v1: b-03#cohesion | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Informational cohesion | Same data structure via separate entry points (Card & Glass). | NEW | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Atomic / perfect cohesion | An irreducible single task — cannot be decomposed further. | NEW | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |
| Object cohesion (note) | Informal OO restatement — a class whose methods all act on its own state. | NEW | b-05#the-cohesion-ladder | https://en.wikipedia.org/wiki/Cohesion_(computer_science) |

---

## Group 2 — Coupling types

Source ground: `raw/docs/p2-coupling-wikipedia.md`. The 7 structured-design levels are in **b-03#coupling**; NEW = OO-specific and modern measured couplings. Afferent/efferent are listed here for taxonomy completeness but their teaching home is the metrics file (b-07).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Content coupling | Worst — one module reaches into another's internals. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Common coupling | Modules share global mutable state. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| External coupling | Shared externally imposed format / protocol / device. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Control coupling | Passing a flag that steers the callee's flow. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Stamp coupling | Passing a whole record when only one field is needed. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Data coupling | Sharing only elementary parameters (healthy default). | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Message coupling | Loosest — interact only via a stable interface/messages. | v1: b-03#coupling | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Subclass (inheritance) coupling | Child bound to its parent's implementation details. | NEW | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Temporal coupling | Two actions bound because they must happen together at runtime (Fowler). | NEW | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Dynamic coupling | Coupling measured at run time under dynamic binding/inheritance. | NEW | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Semantic coupling | Conceptual similarity via shared identifiers/comments. | NEW | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Logical / evolutionary (change) coupling | Entities that historically change together across releases. | NEW | b-05#the-coupling-ladder | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |
| Afferent coupling (Ca) | Inbound dependencies — a package's responsibility. | NEW | b-07#afferent-and-efferent-coupling-ca-ce | https://en.wikipedia.org/wiki/Software_package_metrics |
| Efferent coupling (Ce) | Outbound dependencies — a package's dependence on externalities. | NEW | b-07#afferent-and-efferent-coupling-ca-ce | https://en.wikipedia.org/wiki/Software_package_metrics |

---

## Group 3 — Connascence (Page-Jones)

Source ground: `raw/docs/p2-connascence-wikipedia.md`. All 9 forms + strength/degree/locality + static/dynamic framing are in **b-03#connascence**; the residual expansion is *contranascence* (and an explicit reference table).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Connascence of Name (CoN) | Multiple places must agree on a name (weakest; IDE-refactorable). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Type (CoT) | Multiple places must agree on a type (compiler-enforced). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Meaning / Convention (CoM) | Agree on the meaning of a value (the magic number/string). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Position (CoP) | Agree on the order of things (positional args). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Algorithm (CoA) | Agree on a particular algorithm (hash both sides). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Execution (CoE) | Order of execution matters (init before start). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Timing (CoTiming) | Timing matters (race conditions). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Value (CoV) | Several values must change together to stay consistent. | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Connascence of Identity (CoI) | Components must reference the exact same instance (strongest). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Static vs Dynamic classification | Compile-time-visible vs runtime-only connascence. | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Strength × Degree × Locality | The three assessment dimensions (strength × distance = pain). | v1: b-03#connascence | b-05#connascence-full-reference | https://en.wikipedia.org/wiki/Connascence |
| Contranascence | Complement — elements must DIFFER (e.g. avoid name clashes). | NEW | b-05#contranascence | https://en.wikipedia.org/wiki/Connascence |

---

## Group 4 — Package / module principles (Uncle Bob)

Source ground: `raw/docs/p2-uncle-bob-principles.md`, `raw/docs/p2-package-metrics-wikipedia.md`. None are in v1 → all NEW.

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Release-Reuse Equivalency Principle (REP) | The granule of reuse is the granule of release. | NEW | b-06#release-reuse-equivalency-principle-rep | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| Common Closure Principle (CCP) | Classes that change together are packaged together (SRP for packages). | NEW | b-06#common-closure-principle-ccp | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| Common Reuse Principle (CRP) | Classes that are used together are packaged together (ISP for packages). | NEW | b-06#common-reuse-principle-crp | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| Acyclic Dependencies Principle (ADP) | The package dependency graph must have no cycles. | NEW | b-06#acyclic-dependencies-principle-adp | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| Stable Dependencies Principle (SDP) | Depend in the direction of stability. | NEW | b-06#stable-dependencies-principle-sdp | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| Stable Abstractions Principle (SAP) | Abstractness should increase with stability. | NEW | b-06#stable-abstractions-principle-sap | http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod |
| The Main Sequence (A + I = 1) | The ideal balance line between abstractness and instability. | NEW | b-06#the-main-sequence | https://en.wikipedia.org/wiki/Software_package_metrics |

---

## Group 5 — OO design metrics (Chidamber-Kemerer + Martin)

Source ground: `raw/docs/p2-ck-metrics-aivosto.md`, `raw/docs/p2-package-metrics-wikipedia.md`. None are in v1 → all NEW. (LCOM operationalizes b-03#cohesion; CBO operationalizes b-03#coupling; DIT/NOC operationalize b-00 inheritance.)

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Weighted Methods per Class (WMC) | Count (or complexity-sum) of a class's methods — size/effort proxy. | NEW | b-07#weighted-methods-per-class-wmc | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Depth of Inheritance Tree (DIT) | Longest inheritance path to the root — depth complexity. | NEW | b-07#depth-of-inheritance-tree-dit | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Number of Children (NOC) | Count of immediate subclasses — hierarchy breadth. | NEW | b-07#number-of-children-noc | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Coupling Between Objects (CBO) | Number of classes a class is coupled to. | NEW | b-07#coupling-between-objects-cbo | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Response For a Class (RFC / RFC′) | Size of the response set (methods + remote calls; RFC′ = full call tree). | NEW | b-07#response-for-a-class-rfc | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Lack of Cohesion of Methods (LCOM 1-4) | Method/attribute cohesion deficit; LCOM4 = connected components. | NEW | b-07#lack-of-cohesion-of-methods-lcom | https://www.aivosto.com/project/help/pm-oo-ck.html |
| Afferent Couplings (Ca) | Inbound dependency count (also a coupling type, Group 2). | NEW | b-07#afferent-and-efferent-coupling-ca-ce | https://en.wikipedia.org/wiki/Software_package_metrics |
| Efferent Couplings (Ce) | Outbound dependency count (also a coupling type, Group 2). | NEW | b-07#afferent-and-efferent-coupling-ca-ce | https://en.wikipedia.org/wiki/Software_package_metrics |
| Instability (I) | I = Ce / (Ce + Ca) — resilience to change (0 stable, 1 unstable). | NEW | b-07#instability-i | https://en.wikipedia.org/wiki/Software_package_metrics |
| Abstractness (A) | Ratio of abstract types to total types (0 concrete, 1 abstract). | NEW | b-07#abstractness-a | https://en.wikipedia.org/wiki/Software_package_metrics |
| Distance from the Main Sequence (D) | D = &#124;A + I − 1&#124; — balance of abstractness vs stability. | NEW | b-07#distance-from-the-main-sequence-d | https://en.wikipedia.org/wiki/Software_package_metrics |
| Fan-in / Fan-out | Count of callers / callees — environmental coupling inputs. | NEW | b-07#fan-in-and-fan-out | https://en.wikipedia.org/wiki/Coupling_(computer_programming) |

---

## Group 6 — Design laws & principles

Source ground: various (`raw/docs/p2-uncle-bob-principles.md` + verified public pages). Dedup vs b-01/b-02/b-04 is rigorous — common heuristics already have homes.

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| DRY (Don't Repeat Yourself) | One authoritative representation per piece of knowledge. | v1: b-04#dry-kiss-yagni | b-04#dry-kiss-yagni | https://en.wikipedia.org/wiki/Don%27t_repeat_yourself |
| KISS (Keep It Simple) | Prefer the simplest sufficient design. | v1: b-04#dry-kiss-yagni | b-04#dry-kiss-yagni | https://en.wikipedia.org/wiki/KISS_principle |
| YAGNI (You Aren't Gonna Need It) | Don't build for a future that hasn't arrived. | v1: b-04#dry-kiss-yagni | b-04#dry-kiss-yagni | https://en.wikipedia.org/wiki/You_aren%27t_gonna_need_it |
| Composition over Inheritance | Reuse via has-a assembly, not brittle is-a. | v1: b-04#composition-over-inheritance | b-04#composition-over-inheritance | https://en.wikipedia.org/wiki/Composition_over_inheritance |
| Law of Demeter / Least Knowledge | Talk only to immediate collaborators; no train wrecks. | v1: b-04#law-of-demeter | b-04#law-of-demeter | https://en.wikipedia.org/wiki/Law_of_Demeter |
| Tell-Don't-Ask | Send intent to the data's owner; don't pull state out to decide. | v1: b-04#tell-dont-ask | b-04#tell-dont-ask | https://martinfowler.com/bliki/TellDontAsk.html |
| Make illegal states unrepresentable / Invariants | Design types so invalid states can't be constructed. | v1: b-04#invariants | b-04#invariants | https://en.wikipedia.org/wiki/Class_invariant |
| Value vs Entity | Identity by contents vs identity over time. | v1: b-04#value-vs-entity | b-04#value-vs-entity | https://martinfowler.com/bliki/ValueObject.html |
| Protected Variations | Wrap predicted change behind a stable interface. | v1: b-02#protected-variations | b-02#protected-variations | https://en.wikipedia.org/wiki/GRASP_(object-oriented_design) |
| SOLID (as a set) | The five class-design principles. | v1: b-01 | b-01 | https://en.wikipedia.org/wiki/SOLID |
| GRASP (as a set) | The nine responsibility-assignment patterns. | v1: b-02 | b-02 | https://en.wikipedia.org/wiki/GRASP_(object-oriented_design) |
| Separation of Concerns (SoC) | Split a program into distinct, minimally-overlapping concerns. | NEW | b-08#separation-of-concerns-soc | https://en.wikipedia.org/wiki/Separation_of_concerns |
| Command-Query Separation (CQS) | A method either returns a value or causes an effect — never both. | NEW | b-08#command-query-separation-cqs | https://martinfowler.com/bliki/CommandQuerySeparation.html |
| Hollywood Principle / Inversion of Control | "Don't call us, we'll call you" — the framework drives the flow. | NEW | b-08#hollywood-principle-and-inversion-of-control-ioc | https://martinfowler.com/bliki/HollywoodPrinciple.html |
| Principle of Least Astonishment (POLA) | Behave the way users least expect to be surprised. | NEW | b-08#principle-of-least-astonishment-pola | https://en.wikipedia.org/wiki/Principle_of_least_astonishment |
| Robustness Principle (Postel's Law) | Be conservative in what you send, liberal in what you accept. | NEW | b-08#robustness-principle-postels-law | https://en.wikipedia.org/wiki/Robustness_principle |
| Curly's Law | Any piece of code should do one thing and one thing only. | NEW | b-08#curlys-law | https://blog.codinghorror.com/curlys-law-do-one-thing/ |
| Boy Scout Rule | Always leave the code cleaner than you found it. | NEW | b-08#the-boy-scout-rule | https://lawsofsoftwareengineering.com/laws/boy-scout-rule/ |
| Single Level of Abstraction Principle (SLAP) | A function operates at exactly one level of abstraction. | NEW | b-08#single-level-of-abstraction-principle-slap | https://www.oreilly.com/library/view/clean-code-a/9780135398586/ |
| Fail Fast | Detect and report errors immediately at the point of failure. | NEW | b-08#fail-fast | https://en.wikipedia.org/wiki/Fail-fast |
| Encapsulate What Varies | Isolate the volatile part behind a stable interface (GoF). | NEW | b-08#encapsulate-what-varies | https://en.wikipedia.org/wiki/Design_Patterns |
| Program to an Interface, Not an Implementation | Depend on abstractions, not concrete classes (GoF). | NEW | b-08#program-to-an-interface-not-an-implementation | https://en.wikipedia.org/wiki/Design_Patterns |
| Favor Immutability | Prefer objects that cannot change after construction. | NEW | b-08#favor-immutability | https://en.wikipedia.org/wiki/Immutable_object |
| Principle of Least Privilege | Grant each component only the access it needs. | NEW | b-08#principle-of-least-privilege | https://en.wikipedia.org/wiki/Principle_of_least_privilege |
| Principle of Least Commitment | Defer decisions/bindings; keep future options open. | NEW | b-08#principle-of-least-commitment | https://wiki.c2.com/?PrincipleOfLeastCommitment |
| Dependency Injection vs Dependency Inversion (note) | DI is a technique (supply deps); DIP is the principle (depend on abstractions). | NEW | b-08#dependency-injection-vs-dependency-inversion | https://en.wikipedia.org/wiki/Dependency_injection |
| How SOLID, GRASP & these laws relate (note) | Map of which principle powers which lens; overlaps and tensions. | NEW | b-08#how-solid-grasp-and-these-laws-relate | https://en.wikipedia.org/wiki/GRASP_(object-oriented_design) |

---

## Group 7 — Object Calisthenics (Jeff Bay, 9 rules)

Source ground: `raw/docs/p2-object-calisthenics-durand.md`. The 9-rule set is NEW → b-09; individual rules cross-reference existing homes (rule 5 ↔ Law of Demeter, rule 9 ↔ Tell-Don't-Ask, rule 3 ↔ Invariants).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| One Level of Indentation per Method | Extract nested loops/conditionals; one indent level per method. | NEW | b-09#one-level-of-indentation-per-method | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| Don't Use the ELSE Keyword | Prefer guard clauses / early return / polymorphism over if-else. | NEW | b-09#dont-use-the-else-keyword | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| Wrap All Primitives and Strings | Encapsulate primitives-with-behavior into types (kill Primitive Obsession). | NEW | b-09#wrap-all-primitives-and-strings | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| First-Class Collections | A class holding a collection holds nothing else; behaviors get a home. | NEW | b-09#first-class-collections | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| One Dot per Line | Don't chain through strangers (applied Law of Demeter). | NEW | b-09#one-dot-per-line | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| Don't Abbreviate | Long/repeated names signal duplication or an SRP violation, not the name. | NEW | b-09#dont-abbreviate | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| Keep All Entities Small | Small classes and packages (~50 lines / ~10 files). | NEW | b-09#keep-all-entities-small | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| No Classes With More Than Two Instance Variables | Forces high cohesion and decoupling. | NEW | b-09#no-classes-with-more-than-two-instance-variables | https://williamdurand.fr/2013/06/03/object-calisthenics/ |
| No Getters, Setters, or Properties | Tell-Don't-Ask: decisions on state live inside the object. | NEW | b-09#no-getters-setters-or-properties | https://williamdurand.fr/2013/06/03/object-calisthenics/ |

---

## Group 8 — OO relationships (UML)

Source ground: `raw/docs/` UML class-diagram references. The UML relationship taxonomy is NEW → b-10 (Inheritance is discussed in b-00 as a pillar, but the *relationship* forms + multiplicity/navigability are new).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Association | A structural "knows-a / uses" link between objects. | NEW | b-10#association | https://en.wikipedia.org/wiki/Class_diagram |
| Aggregation | Whole-part with independent lifetimes (hollow diamond). | NEW | b-10#aggregation | https://en.wikipedia.org/wiki/Class_diagram |
| Composition | Whole-part with exclusive/coincident lifetime (filled diamond). | NEW | b-10#composition | https://en.wikipedia.org/wiki/Class_diagram |
| Dependency | Transient "uses-a" (dashed arrow) — a parameter/return relationship. | NEW | b-10#dependency | https://en.wikipedia.org/wiki/Class_diagram |
| Generalization / Inheritance | Is-a subtype relationship (hollow triangle). | NEW | b-10#generalization-inheritance | https://en.wikipedia.org/wiki/Class_diagram |
| Realization / Implementation | A class implements an interface's contract (dashed triangle). | NEW | b-10#realization-implementation | https://en.wikipedia.org/wiki/Class_diagram |
| Multiplicity | Cardinality on an association end (1, 0..1, 0..*, 1..*). | NEW | b-10#multiplicity-and-navigability | https://en.wikipedia.org/wiki/Class_diagram |
| Navigability | The direction(s) an association can be traversed. | NEW | b-10#multiplicity-and-navigability | https://en.wikipedia.org/wiki/Class_diagram |

---

## Group 9 — Supporting OO concepts (optional file)

Source ground: canonical Wikipedia pages. Invariants and value/entity are dedup'd to b-04; the rest are NEW → b-11 (marked optional/lower-priority).

| Concept | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Class vs Object (instance) | Blueprint (class) vs a concrete instance at runtime. | NEW | b-11#class-vs-object | https://en.wikipedia.org/wiki/Class_(computer_programming) |
| Abstract Class vs Interface | Partial implementation + state vs a pure behavioral contract. | NEW | b-11#abstract-class-vs-interface | https://en.wikipedia.org/wiki/Abstract_type |
| Covariance and Contravariance | Direction subtyping is preserved through type parameters. | NEW | b-11#covariance-and-contravariance | https://en.wikipedia.org/wiki/Covariance_and_contravariance_(computer_science) |
| Mixins and Traits | Horizontal reuse of behavior without classical inheritance. | NEW | b-11#mixins-and-traits | https://en.wikipedia.org/wiki/Mixin |
| Delegation | Forward a responsibility to a held helper object. | NEW | b-11#delegation | https://en.wikipedia.org/wiki/Delegation_(object-oriented_programming) |
| Value vs Reference Semantics | Copy-and-compare-by-contents vs alias-and-compare-by-identity. | NEW | b-11#value-vs-reference-semantics | https://en.wikipedia.org/wiki/Value_type_and_reference_type |
| Invariants | Truths a type must always uphold (dedup — full treatment in v1). | v1: b-04#invariants | b-04#invariants | https://en.wikipedia.org/wiki/Class_invariant |

---

## Proposed new files & anchor contract (continues b-0N numbering)

Each planned file below lists its **exact ordered `## Heading → #slug`** anchors (GitHub slug rules; content headings are plain text so slugs are deterministic — decorative `🎁 Takeaways` / `🧵` sections are NOT anchor-contract targets, matching b-04's convention). No slug collides within a file.

### `b-05-cohesion-coupling-and-connascence-complete.md`
Exhaustive reference extending b-03 (which introduces & teaches the core ladders). Covers Groups 1-3.
- `## The Cohesion Ladder` → `#the-cohesion-ladder`
- `## The Coupling Ladder` → `#the-coupling-ladder`
- `## Connascence: Full Reference` → `#connascence-full-reference`
- `## Contranascence` → `#contranascence`

### `b-06-package-and-module-principles.md`
The six Uncle Bob package principles + the main sequence. Covers Group 4.
- `## Release-Reuse Equivalency Principle (REP)` → `#release-reuse-equivalency-principle-rep`
- `## Common Closure Principle (CCP)` → `#common-closure-principle-ccp`
- `## Common Reuse Principle (CRP)` → `#common-reuse-principle-crp`
- `## Acyclic Dependencies Principle (ADP)` → `#acyclic-dependencies-principle-adp`
- `## Stable Dependencies Principle (SDP)` → `#stable-dependencies-principle-sdp`
- `## Stable Abstractions Principle (SAP)` → `#stable-abstractions-principle-sap`
- `## The Main Sequence` → `#the-main-sequence`

### `b-07-oo-design-metrics.md`
CK suite + Martin package metrics + fan-in/out. Covers Group 5.
- `## Weighted Methods per Class (WMC)` → `#weighted-methods-per-class-wmc`
- `## Depth of Inheritance Tree (DIT)` → `#depth-of-inheritance-tree-dit`
- `## Number of Children (NOC)` → `#number-of-children-noc`
- `## Coupling Between Objects (CBO)` → `#coupling-between-objects-cbo`
- `## Response For a Class (RFC)` → `#response-for-a-class-rfc`
- `## Lack of Cohesion of Methods (LCOM)` → `#lack-of-cohesion-of-methods-lcom`
- `## Afferent and Efferent Coupling (Ca, Ce)` → `#afferent-and-efferent-coupling-ca-ce`
- `## Instability (I)` → `#instability-i`
- `## Abstractness (A)` → `#abstractness-a`
- `## Distance from the Main Sequence (D)` → `#distance-from-the-main-sequence-d`
- `## Fan-in and Fan-out` → `#fan-in-and-fan-out`

### `b-08-laws-and-principles-catalog.md`
The exhaustive law/principle catalog beyond b-04. Covers the NEW rows of Group 6.
- `## Separation of Concerns (SoC)` → `#separation-of-concerns-soc`
- `## Command-Query Separation (CQS)` → `#command-query-separation-cqs`
- `## Hollywood Principle and Inversion of Control (IoC)` → `#hollywood-principle-and-inversion-of-control-ioc`
- `## Principle of Least Astonishment (POLA)` → `#principle-of-least-astonishment-pola`
- `## Robustness Principle (Postel's Law)` → `#robustness-principle-postels-law`
- `## Curly's Law` → `#curlys-law`
- `## The Boy Scout Rule` → `#the-boy-scout-rule`
- `## Single Level of Abstraction Principle (SLAP)` → `#single-level-of-abstraction-principle-slap`
- `## Fail Fast` → `#fail-fast`
- `## Encapsulate What Varies` → `#encapsulate-what-varies`
- `## Program to an Interface, Not an Implementation` → `#program-to-an-interface-not-an-implementation`
- `## Favor Immutability` → `#favor-immutability`
- `## Principle of Least Privilege` → `#principle-of-least-privilege`
- `## Principle of Least Commitment` → `#principle-of-least-commitment`
- `## Dependency Injection vs Dependency Inversion` → `#dependency-injection-vs-dependency-inversion`
- `## How SOLID, GRASP, and These Laws Relate` → `#how-solid-grasp-and-these-laws-relate`

### `b-09-object-calisthenics.md`
Jeff Bay's 9 rules. Covers Group 7.
- `## One Level of Indentation per Method` → `#one-level-of-indentation-per-method`
- `## Don't Use the ELSE Keyword` → `#dont-use-the-else-keyword`
- `## Wrap All Primitives and Strings` → `#wrap-all-primitives-and-strings`
- `## First-Class Collections` → `#first-class-collections`
- `## One Dot per Line` → `#one-dot-per-line`
- `## Don't Abbreviate` → `#dont-abbreviate`
- `## Keep All Entities Small` → `#keep-all-entities-small`
- `## No Classes With More Than Two Instance Variables` → `#no-classes-with-more-than-two-instance-variables`
- `## No Getters, Setters, or Properties` → `#no-getters-setters-or-properties`

### `b-10-oo-relationships.md`
The UML relationship taxonomy + multiplicity/navigability. Covers Group 8.
- `## Association` → `#association`
- `## Aggregation` → `#aggregation`
- `## Composition` → `#composition`
- `## Dependency` → `#dependency`
- `## Generalization (Inheritance)` → `#generalization-inheritance`
- `## Realization (Implementation)` → `#realization-implementation`
- `## Multiplicity and Navigability` → `#multiplicity-and-navigability`

### `b-11-supporting-oo-concepts.md` (optional / lower priority)
Type-system supporting concepts. Covers the NEW rows of Group 9.
- `## Class vs Object` → `#class-vs-object`
- `## Abstract Class vs Interface` → `#abstract-class-vs-interface`
- `## Covariance and Contravariance` → `#covariance-and-contravariance`
- `## Mixins and Traits` → `#mixins-and-traits`
- `## Delegation` → `#delegation`
- `## Value vs Reference Semantics` → `#value-vs-reference-semantics`

---

## End count summary

| Group | Concepts listed | Already in v1 | NEW | Primary proposed file |
| --- | --- | --- | --- | --- |
| 1 · Cohesion types | 10 | 7 | 3 | b-05 |
| 2 · Coupling types | 14 | 7 | 7 (2 homed in b-07) | b-05 (+ b-07) |
| 3 · Connascence | 12 | 11 | 1 | b-05 |
| 4 · Package principles | 7 | 0 | 7 | b-06 |
| 5 · OO metrics | 12 | 0 | 12 | b-07 |
| 6 · Laws & principles | 27 | 11 | 16 | b-08 |
| 7 · Object Calisthenics | 9 | 0 | 9 | b-09 |
| 8 · OO relationships | 8 | 0 | 8 | b-10 |
| 9 · Supporting concepts | 7 | 1 | 6 | b-11 |
| **Totals** | **106** | **37** | **69** | b-05 … b-11 |

**Per proposed file (NEW concepts homed):**
- `b-05` (cohesion/coupling/connascence complete): **9** NEW (3 cohesion + 5 coupling + 1 connascence; Ca/Ce cross-listed here but homed in b-07).
- `b-06` (package & module principles): **7** NEW.
- `b-07` (OO design metrics): **12** NEW (includes Ca, Ce shared with Group 2).
- `b-08` (laws & principles catalog): **16** NEW (incl. 2 relationship/clarification notes).
- `b-09` (object calisthenics): **9** NEW.
- `b-10` (OO relationships): **8** NEW.
- `b-11` (supporting concepts, optional): **6** NEW.
- **NEW total: 67 concepts** across 7 proposed files (69 counting Ca/Ce once per group they appear in; homed once in b-07). Remaining **37** concepts already have authoritative homes in b-00…b-04 / b-01 / b-02 / c-01 / c-04 and are listed only for dedup completeness.

**Provenance / honesty notes:**
- All 7 `raw/docs/p2-*.md` extracts carry a real, verified source URL captured this session (Wikipedia cohesion/coupling/connascence/package-metrics, aivosto CK suite, William Durand object calisthenics, butunclebob Principles of OOD).
- Book-origin principles cite verified public pages: Curly's Law (Coding Horror), Hollywood/IoC (Fowler bliki), Boy Scout Rule (lawsofsoftwareengineering + Clean Code Ch.1), SLAP (Clean Code, O'Reilly), CQS (Fowler bliki), GoF principles (Wikipedia "Design Patterns").
- `https://wiki.c2.com/?PrincipleOfLeastCommitment` (Least Commitment) is the best-available canonical reference; it was NOT re-fetched this session — flag for author spot-check.
- "Object cohesion" (Group 1) is an informal OO restatement, not a formal Constantine ladder level — presented as a note, not padded as a distinct canonical metric.
