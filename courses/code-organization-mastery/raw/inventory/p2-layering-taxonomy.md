---
title: "P2 Taxonomy — Layering & Architecture (near-exhaustive backbone)"
course: "Code Organization Mastery"
scope: "Reference-expansion inventory for Part A (Layering). Styles, layering/dependency principles, deployment topologies, decision framing."
captured_by: "deep-thinker-executor (P2 taxonomy pass)"
captured_at: "2026-07-17 (ET)"
status: "inventory (NOT lessons) — dedup vs v1 a-00..a-04, cross-ref concepts owned by other Parts, proposed files a-05..a-08 + anchor contract"
kind: "taxonomy backbone"
---

# P2 Taxonomy — Layering & Architecture

Near-exhaustive enumeration of the architectural-styles / layering-principles / deployment-topology
universe, deduped against v1 Part A (`a-00`..`a-04`), with concepts owned by other Parts marked as
**cross-references** (not re-owned here), and NEW concepts grouped into proposed files
`a-05`..`a-08` with a GitHub-slug **anchor contract**.

This is an **inventory**, not lessons: intents are one line. Authors turn the proposed files into
lessons later; this backbone tells them *what exists, where it already lives, what is new, and where
each new thing should go*.

## Conventions & methodology

- **Table columns:** `Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL`.
- **Status values:** `v1: <file § section>` (already taught — dedup to existing home) · `v1-partial`
  (touched in v1, expand in a new file) · `NEW` (not in v1; propose to own in Part A) ·
  `cross-ref` (owned by another Part — do NOT own in Part A).
- **Dedup rule:** anything already in `a-00`..`a-04` (esp. the 12 styles in `a-02`) is referenced,
  never re-defined.
- **Cross-reference rule:** a concept that logically belongs to another Part is flagged `cross-ref`
  with its owning file#anchor as the "home"; Part A only *links* to it. (Package/component
  principles → Part B; Event Sourcing/ACL/Strangler → Part C; boundary role names → `d-02`; PoEAA
  DTO/Service-Layer/Layer-Supertype/Separated-Interface → `c-05`; Mapper → `d-04`; anti-patterns →
  `e-06`.) Some cross-ref targets **do not yet exist in v1** and are flagged `(not yet authored)`.
- **Anchor / slug rule (GitHub):** lowercase → drop punctuation (`& / ( ) . , + :`) → spaces to
  hyphens. v1 `a-02` *style* headings are emoji-free and slug cleanly (`#layered-n-tier`, …).
  Other v1 headings (`a-00/a-01/a-03/a-04`) carry emoji, so their GitHub slug gains a leading
  hyphen; to avoid citing a fragile slug we reference those as `<file> (§ Section)`.
  **All proposed `a-05`..`a-08` concept headings are emoji-free**, matching `a-02`, so their anchors
  are stable (listed in the Anchor Contract section).
- **Provenance (no fabrication):** 8 canonical pages were fetched and saved under
  `raw/docs/p2-*.md`; additional canonical URLs were confirmed by targeted WebSearch this session.
  A handful of famous-but-not-refetched canonical pages (e.g. Wikipedia CDN / Shared-nothing, Azure
  N-tier/Web-Queue-Worker/Big-Compute/Geode, Kubernetes overview, Fowler PoEAA catalog pages) are
  cited from established knowledge and flagged `†` for author spot-check before publication.

---

## Group 1 — Architectural styles (expand `a-02`'s 12 → ~30)

### 1a. Already in v1 (`a-02`) — DEDUP (reference existing home)

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| Layered / N-Tier | Horizontal layers, each depending only downward (presentation→business→data). | v1: a-02#layered-n-tier | a-02#layered-n-tier | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier |
| Hexagonal / Ports & Adapters | Domain core exposes ports it owns; adapters plug tech in. | v1: a-02#hexagonal-ports-and-adapters | a-02#hexagonal-ports-and-adapters | https://alistair.cockburn.us/hexagonal-architecture/ |
| Onion | Concentric domain-centric rings; all dependencies point inward. | v1: a-02#onion | a-02#onion | https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/ |
| Clean | Entities→Use-Cases→Adapters→Frameworks under the Dependency Rule. | v1: a-02#clean | a-02#clean | https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html |
| Vertical Slice | Organize by feature (front-to-back), not by technical layer. | v1: a-02#vertical-slice | a-02#vertical-slice | https://www.jimmybogard.com/vertical-slice-architecture/ |
| CQRS (as style) | Separate read model from write model. | v1: a-02#cqrs | a-02#cqrs | https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs |
| Event-Driven | Producers/consumers decoupled via events over a broker/bus. | v1: a-02#event-driven | a-02#event-driven | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven |
| Pipes & Filters | Staged, independent transforms connected by dumb pipes. | v1: a-02#pipes-and-filters | a-02#pipes-and-filters | https://learn.microsoft.com/en-us/azure/architecture/patterns/pipes-and-filters |
| Microkernel / Plugin | Minimal stable core + snap-in plug-ins at extension points. | v1: a-02#microkernel-plugin | a-02#microkernel-plugin | https://www.oreilly.com/radar/contrasting-architecture-patterns-with-design-patterns/ |
| Microservices / SOA | Independently deployable capability services owning their data. | v1: a-02#microservices-soa | a-02#microservices-soa | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices |
| MVC / MVVM / MVP | Presentation-floor separation of view/model/glue. | v1: a-02#mvc-mvvm-mvp | a-02#mvc-mvvm-mvp | https://martinfowler.com/eaaDev/uiArchs.html |
| Space-Based | In-memory data grid + processing units to dodge the DB bottleneck. | v1: a-02#space-based | a-02#space-based | https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/ |

### 1b. NEW styles → propose to own in `a-05`

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| Broker | Intermediary decouples distributed components; routes requests/results/exceptions (Many→One→Many). | NEW | a-05#broker | https://en.wikipedia.org/wiki/Broker_pattern |
| Blackboard | Specialist knowledge-sources collaborate through a shared global memory under a control loop. | NEW | a-05#blackboard | https://en.wikipedia.org/wiki/Blackboard_(design_pattern) |
| Peer-to-Peer | Symmetric nodes act as both client and server; no central authority. | NEW | a-05#peer-to-peer | https://en.wikipedia.org/wiki/Peer-to-peer |
| Primary-Replica (Master-Slave) | One authoritative node coordinates replication to followers. | NEW | a-05#primary-replica-master-slave | https://martinfowler.com/articles/patterns-of-distributed-systems/leader-follower.html |
| Presentation-Abstraction-Control (PAC) | Hierarchical tree of P/A/C agent-triads communicating only via control parts. | NEW | a-05#presentation-abstraction-control-pac | https://en.wikipedia.org/wiki/Presentation-abstraction-control |
| Model-View-Update (Elm / TEA) | Unidirectional loop: state → view → messages → update. | NEW | a-05#model-view-update-elm | https://guide.elm-lang.org/architecture/ |
| Data-Context-Interaction (DCI) | Separate domain data from use-case contexts and runtime roles. | NEW | a-05#data-context-interaction-dci | https://en.wikipedia.org/wiki/Data,_context_and_interaction |
| Naked Objects | Generate the UI directly from domain objects (1:1 UI↔domain). | NEW | a-05#naked-objects | https://en.wikipedia.org/wiki/Naked_objects |
| Reactive / Actor Systems | Responsive/resilient/elastic/message-driven; actors communicate only by async messages. | NEW | a-05#reactive-and-actor-systems | https://www.reactivemanifesto.org/ |
| Interpreter / Rule-Engine | Encode behavior as data (rules/grammar) executed by an engine. | NEW | a-05#interpreter-and-rule-engine-architecture | https://en.wikipedia.org/wiki/List_of_software_architecture_styles_and_patterns |
| Pipeline / Dataflow | Generalized dataflow of processing stages (superset of Pipes&Filters). | NEW (overlaps a-02#pipes-and-filters) | a-05#pipeline-and-dataflow-architecture | https://learn.microsoft.com/en-us/azure/architecture/patterns/pipes-and-filters |
| Lambda Architecture | Batch layer + speed layer + serving layer over an immutable master dataset. | NEW | a-05#lambda-architecture | https://en.wikipedia.org/wiki/Lambda_architecture |
| Kappa Architecture | Single streaming layer over a replayable log; reprocess by replay. | NEW | a-05#kappa-architecture | https://en.wikipedia.org/wiki/Lambda_architecture |
| Data Mesh | Domain-oriented decentralized data ownership; data-as-a-product + self-serve platform + federated governance. | NEW | a-05#data-mesh | https://martinfowler.com/articles/data-mesh-principles.html |
| Micro-Frontends | Independently deliverable frontend apps composed into one product. | NEW | a-05#micro-frontends | https://martinfowler.com/articles/micro-frontends.html |
| Service-Based Architecture | Coarse-grained domain services (often shared DB/UI) — hybrid of SOA and microservices. | NEW | a-05#service-based-architecture | https://www.oreilly.com/radar/contrasting-architecture-patterns-with-design-patterns/ |
| SOA Governance (ESB / orchestration-driven) | Enterprise/business/application/infra service taxonomy + orchestration engine (the heavier SOA that microservices react against). | NEW (deepens a-02#microservices-soa) | a-05#service-oriented-architecture-governance | https://www.oreilly.com/radar/contrasting-architecture-patterns-with-design-patterns/ |
| Web-Queue-Worker | Web front end + async queue + back-end worker for resource-intensive jobs. | NEW | a-05#web-queue-worker | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/web-queue-worker † |

### 1c. Style that is owned as a PATTERN elsewhere — CROSS-REF

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| Event Sourcing (as architecture) | Persist state as an append-only event log; rebuild by replay (marries CQRS). | cross-ref (pattern) | c-06#event-sourcing | https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing |

---

## Group 2 — Layering & dependency principles → propose hub `a-06`

`a-06` is a **principles hub**: it OWNS the few genuinely-new layering principles and consolidates
links to the many already owned in `a-03`/Part B/Part C.

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| The Dependency Rule | Source dependencies point only inward toward stable, higher-level policy. | v1: a-03 (§ The Dependency Rule) | a-03 (§ The Dependency Rule) | https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html |
| Dependency Inversion at boundaries | Invert the outward arrow via a port both sides depend on. | v1: a-03 (§ Dependency Inversion) + cross-ref | b-01#dependency-inversion-principle-dip | https://en.wikipedia.org/wiki/Dependency_inversion_principle |
| Ports & Adapters boundary | Port = need owned by the core; adapter = outer impl. | v1: a-03 (§ Ports & Adapters) + cross-ref | d-02#port | https://alistair.cockburn.us/hexagonal-architecture/ |
| Acyclic Dependencies Principle (ADP) | The component dependency graph must be a DAG (no cycles). | cross-ref (Part B, not yet authored) | Part B — component/package principles | https://en.wikipedia.org/wiki/Package_principles |
| Stable Dependencies Principle (SDP) | Depend in the direction of stability. | cross-ref (Part B, not yet authored) | Part B — component/package principles | https://en.wikipedia.org/wiki/Package_principles |
| Stable Abstractions Principle (SAP) | A component's abstractness should match its stability. | cross-ref (Part B, not yet authored) | Part B — component/package principles | https://en.wikipedia.org/wiki/Package_principles |
| Anti-Corruption Layer (boundary) | Translation boundary keeping a foreign model from leaking inward. | cross-ref | c-07#anti-corruption-layer | https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer |
| Open vs Closed Layers | A closed layer must be traversed; an open layer may be bypassed. | NEW | a-06#open-vs-closed-layers | https://www.oreilly.com/radar/contrasting-architecture-patterns-with-design-patterns/ |
| Relaxed vs Strict Layering | Strict: call only the adjacent layer; relaxed: call any lower layer. | NEW | a-06#relaxed-vs-strict-layering | https://martinfowler.com/bliki/PresentationDomainDataLayering.html |
| Dependency vs Call vs Data-Flow Direction | Compile-time dependency arrows ≠ runtime call order ≠ data-flow direction. | v1-partial: a-03 (§ The Dependency Rule) → expand | a-06#dependency-direction-vs-call-direction-vs-data-flow-direction | https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html |
| Published vs Public Interfaces | A published interface has a heavier change-cost contract than a merely-public one. | NEW | a-06#published-vs-public-interfaces | https://martinfowler.com/ieeeSoftware/published.pdf † |
| Layer Supertype | A base type providing common behavior to all types in a layer. | cross-ref (PoEAA → c-05, not yet authored) | c-05 — Layer Supertype (PoEAA) | https://martinfowler.com/eaaCatalog/layerSupertype.html † |
| Boundary / DTO Mapping | Map rich domain objects to inert DTOs at layer/process boundaries. | cross-ref | c-05#dto + d-04#mapper | https://martinfowler.com/eaaCatalog/dataTransferObject.html |
| Humble Object (at the boundary) | Push logic out of a hard-to-test edge into a testable collaborator. | cross-ref (Part C testing, not yet authored) | Part C — Humble Object | https://martinfowler.com/bliki/HumbleObject.html † |
| Separated Interface | Define an interface in a package separate from its implementation. | cross-ref (PoEAA → c-05, not yet authored) | c-05 — Separated Interface (PoEAA) | https://martinfowler.com/eaaCatalog/separatedInterface.html † |
| Architecture Sinkhole (anti-pattern) | Requests fall straight through layers doing no real work. | cross-ref (anti-patterns) | e-06 (anti-patterns & smells) | https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/ |

---

## Group 3 — Deployment / distribution topologies → propose `a-07`

Focus on the ORGANIZATIONAL/structural aspect (how many deployables, how they distribute), not ops
detail.

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| Monolith | Exactly one deployment unit (says nothing about internal quality). | NEW | a-07#monolith | https://www.kamilgrzybek.com/blog/posts/modular-monolith-primer |
| Modular Monolith | One deployable, strict internal module boundaries + contracts. | NEW | a-07#modular-monolith | https://www.kamilgrzybek.com/blog/posts/modular-monolith-primer |
| Client-Server | Requesting clients + responding servers across a network boundary. | NEW | a-07#client-server | https://en.wikipedia.org/wiki/Client%E2%80%93server_model |
| 2/3/N-Tier Deployment | Physical deployment tiers (browser→app server→DB); tiers ≠ layers. | NEW (builds on a-00 layers-vs-tiers) | a-07#two-tier-three-tier-and-n-tier-deployment | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier |
| Serverless / FaaS | BaaS + ephemeral event-triggered functions; no always-on server. | NEW | a-07#serverless-and-faas | https://martinfowler.com/articles/serverless.html |
| Service Mesh | Sidecar-proxy infra layer for microservice cross-cutting concerns. | NEW | a-07#service-mesh | https://www.thoughtworks.com/radar/platforms/istio |
| Cell-Based | Partition workload into isolated cells + thin router + control plane to bound blast radius. | NEW | a-07#cell-based | https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/what-is-a-cell-based-architecture.html |
| Edge / CDN | Push compute/content to network edge near users. | NEW | a-07#edge-and-cdn-topology | https://en.wikipedia.org/wiki/Content_delivery_network † |
| Sharded / Geode | Partition data/geo-distributed instances that own a subset of load. | NEW | a-07#sharded-and-geode-topology | https://learn.microsoft.com/en-us/azure/architecture/patterns/geodes † |
| Shared-Nothing | Independent nodes share no memory/disk; scale horizontally without contention. | NEW | a-07#shared-nothing | https://en.wikipedia.org/wiki/Shared-nothing_architecture † |
| Container / Orchestration Topology | Package units as containers scheduled by an orchestrator. | NEW (cross-ref d-05#container / d-05#runtime) | a-07#container-and-orchestration-topology | https://kubernetes.io/docs/concepts/overview/ † |
| Big Compute (HPC) | Fan work across hundreds/thousands of cores (parallel or tightly coupled). | NEW | a-07#big-compute-hpc | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/big-compute † |
| Microservices (deployment) | Independently deployable services (topology view). | cross-ref | a-02#microservices-soa | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices |
| Space-Based (deployment) | Replicated in-memory grid + processing units (topology view). | cross-ref | a-02#space-based | https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/ |
| Micro-Frontend deployment | Independently deployed frontend fragments (deployment view). | cross-ref | a-05#micro-frontends | https://martinfowler.com/articles/micro-frontends.html |
| Peer-to-Peer (deployment) | Decentralized symmetric-node distribution (topology view). | cross-ref | a-05#peer-to-peer | https://en.wikipedia.org/wiki/Peer-to-peer |
| Big Data (deployment) | Data-lake + batch/stream processing distribution (topology view; see Lambda/Kappa/Data Mesh). | cross-ref | a-05#lambda-architecture | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/big-data † |

---

## Group 4 — Architecture decision framing (optional, brief) → propose `a-08`

| Concept | 1-line intent | Status | Proposed home (file#anchor) | Canonical source URL |
| --- | --- | --- | --- | --- |
| Quality Attributes / the -ilities | The non-functional requirements (performance, scalability, availability, modifiability, testability, security, observability…) that drive structure. | NEW (extends 00-03 Lens 1) | a-08#quality-attributes-and-the-ilities | https://en.wikipedia.org/wiki/Software_architecture |
| Fitness Functions | Executable checks that continuously guard architectural characteristics. | NEW | a-08#fitness-functions | https://www.thoughtworks.com/radar/techniques/architectural-fitness-function † |
| Architecture Decision Records (ADR) | A dated record of a decision + context + rationale, kept as the single source of truth. | NEW | a-08#architecture-decision-records-adr | https://adr.github.io/ † |
| Architecture Views & the C4 Model | Multi-zoom views (context/container/component/code; 4+1) to document/communicate architecture. | NEW | a-08#architecture-views-and-the-c4-model | https://c4model.com/ |
| Architecture Evaluation (ATAM) | Trade-off-based method to evaluate an architecture against its quality attributes. | NEW | a-08#architecture-evaluation-atam | https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method † |
| Conway's Law | Systems mirror the communication structure of the org that builds them. | cross-ref | a-04 (§ don't cargo-cult microservices) | https://en.wikipedia.org/wiki/Conway%27s_law |
| Forces Check / -ility ranking | Rank top-2 -ilities, pick the style that optimizes them at affordable cost. | cross-ref | 00-03 (Lens 7) + a-04 | https://en.wikipedia.org/wiki/Software_architecture |

---

## Proposed new files & anchor contract (`a-05`..`a-08`)

Continues `a-0N` numbering after `a-04`. Each file uses **emoji-free `##` concept headings** (like
`a-02`) so anchors are stable. Ordered `## Heading → #slug` per file:

### `a-05-more-architectural-styles.md` (expands `a-02`; 18 concepts)

1. `## Broker` → `#broker`
2. `## Blackboard` → `#blackboard`
3. `## Peer-to-Peer` → `#peer-to-peer`
4. `## Primary-Replica (Master-Slave)` → `#primary-replica-master-slave`
5. `## Presentation-Abstraction-Control (PAC)` → `#presentation-abstraction-control-pac`
6. `## Model-View-Update (Elm)` → `#model-view-update-elm`
7. `## Data-Context-Interaction (DCI)` → `#data-context-interaction-dci`
8. `## Naked Objects` → `#naked-objects`
9. `## Reactive and Actor Systems` → `#reactive-and-actor-systems`
10. `## Interpreter and Rule-Engine Architecture` → `#interpreter-and-rule-engine-architecture`
11. `## Pipeline and Dataflow Architecture` → `#pipeline-and-dataflow-architecture`
12. `## Lambda Architecture` → `#lambda-architecture`
13. `## Kappa Architecture` → `#kappa-architecture`
14. `## Data Mesh` → `#data-mesh`
15. `## Micro-Frontends` → `#micro-frontends`
16. `## Service-Based Architecture` → `#service-based-architecture`
17. `## Service-Oriented Architecture Governance` → `#service-oriented-architecture-governance`
18. `## Web-Queue-Worker` → `#web-queue-worker`

### `a-06-layering-and-dependency-principles.md` (hub; OWNS 4, links the rest)

1. `## Open vs Closed Layers` → `#open-vs-closed-layers`
2. `## Relaxed vs Strict Layering` → `#relaxed-vs-strict-layering`
3. `## Dependency Direction vs Call Direction vs Data-Flow Direction` → `#dependency-direction-vs-call-direction-vs-data-flow-direction`
4. `## Published vs Public Interfaces` → `#published-vs-public-interfaces`
   - Cross-reference-only (linked, not owned): Dependency Rule & Ports (`a-03`), DIP
     (`b-01#dependency-inversion-principle-dip`), ADP/SDP/SAP (Part B), ACL
     (`c-07#anti-corruption-layer`), Layer Supertype / Separated Interface / DTO
     (`c-05`, `d-04#mapper`), Humble Object (Part C), Architecture Sinkhole (`e-06`).

### `a-07-deployment-topologies.md` (12 concepts)

1. `## Monolith` → `#monolith`
2. `## Modular Monolith` → `#modular-monolith`
3. `## Client-Server` → `#client-server`
4. `## Two-Tier, Three-Tier, and N-Tier Deployment` → `#two-tier-three-tier-and-n-tier-deployment`
5. `## Serverless and FaaS` → `#serverless-and-faas`
6. `## Service Mesh` → `#service-mesh`
7. `## Cell-Based` → `#cell-based`
8. `## Edge and CDN Topology` → `#edge-and-cdn-topology`
9. `## Sharded and Geode Topology` → `#sharded-and-geode-topology`
10. `## Shared-Nothing` → `#shared-nothing`
11. `## Container and Orchestration Topology` → `#container-and-orchestration-topology`
12. `## Big Compute (HPC)` → `#big-compute-hpc`
    - Cross-reference-only: Microservices (`a-02#microservices-soa`), Space-Based
      (`a-02#space-based`), Micro-Frontends (`a-05#micro-frontends`), Peer-to-Peer
      (`a-05#peer-to-peer`), Big Data (`a-05#lambda-architecture`).

### `a-08-architecture-decision-framing.md` (optional/brief; 5 concepts)

1. `## Quality Attributes and the Ilities` → `#quality-attributes-and-the-ilities`
2. `## Fitness Functions` → `#fitness-functions`
3. `## Architecture Decision Records (ADR)` → `#architecture-decision-records-adr`
4. `## Architecture Views and the C4 Model` → `#architecture-views-and-the-c4-model`
5. `## Architecture Evaluation (ATAM)` → `#architecture-evaluation-atam`
   - Cross-reference-only: Conway's Law + Forces Check (`a-04`, `00-03` Lens 7).

> **Anchor-collision check:** within each proposed file every slug is distinct; slugs across files
> live in separate namespaces (GitHub anchors are per-document), so no cross-file collision applies.
> No proposed slug duplicates an existing `a-02` style slug.
>
> **Nav note for authors:** inserting `a-05`..`a-08` shifts Part A's tail. Update the prev/next
> chain (`a-04` currently → Part B `b-00`; it should → `a-05` … `a-08` → `b-00`), the course
> `README.md` syllabus, and `00-04-master-index-and-glossary.md`. (Out of scope for this inventory —
> flagged only.)

---

## Count summary

The taxonomy enumerates **71 distinct concepts** across the four groups.

| Bucket | Count | Notes |
| --- | ---: | --- |
| Already in v1 (dedup to existing home) | 15 | 12 styles in `a-02`; 3 principles in `a-03` (Dependency Rule, Dependency Inversion, Ports & Adapters). |
| NEW — proposed to own in Part A (`a-05`..`a-08`) | 39 | a-05: 18 · a-06: 4 · a-07: 12 · a-08: 5. |
| Cross-reference only (owned by other Parts) | 17 | Event Sourcing (c-06); ADP/SDP/SAP (Part B); ACL (c-07); Layer Supertype / DTO / Separated Interface (c-05, d-04); Humble Object (Part C); Sinkhole (e-06); topology cross-refs to a-02/a-05 (Microservices, Space-Based, Micro-Frontends, P2P, Big Data); Conway's Law + Forces Check (a-04/00-03). |

**Per proposed file (NEW concepts owned):**

| File | NEW owned | Also consolidates (cross-ref links) |
| --- | ---: | --- |
| `a-05-more-architectural-styles.md` | 18 | Event Sourcing → c-06 |
| `a-06-layering-and-dependency-principles.md` | 4 | 9 cross-refs (ADP/SDP/SAP, DIP, ACL, Layer Supertype, DTO-mapping, Separated Interface, Humble Object, Sinkhole) + 3 v1 principles (a-03) |
| `a-07-deployment-topologies.md` | 12 | 5 cross-refs (Microservices, Space-Based, Micro-Frontends, P2P, Big Data) |
| `a-08-architecture-decision-framing.md` | 5 | 2 cross-refs (Conway's Law, Forces Check) |

**Styles specifically:** 12 (v1 `a-02`) + 18 (new `a-05`) = **30 architectural styles** (the
brief's 12→~30 target), plus 1 cross-ref (Event Sourcing) and topology-side styles owned in `a-07`.

**Group tallies:** Group 1 = 31 rows (12 v1 + 18 new + 1 cross-ref) · Group 2 = 16 rows (3 v1 + 4
new + 9 cross-ref) · Group 3 = 17 rows (12 new + 5 cross-ref) · Group 4 = 7 rows (5 new + 2
cross-ref).

**Honest gaps / flags (`†`):** famous canonical URLs not re-fetched this session (Azure
N-tier/Web-Queue-Worker/Big-Compute/Geode; Wikipedia CDN/Shared-nothing; Kubernetes overview; Fowler
PoEAA catalog pages: Layer Supertype / Separated Interface; Fowler published-interfaces PDF; Humble
Object bliki; Thoughtworks fitness-function; adr.github.io; ATAM) are cited from established
knowledge — **spot-check at author time**. Several cross-ref targets (ADP/SDP/SAP in Part B; Layer
Supertype / Separated Interface / Humble Object in Part C/testing) **do not yet exist in v1** and
must be authored in those Parts before the links resolve.

## Provenance

Fetched extracts (this pass) under `raw/docs/`:
`p2-azure-architecture-styles.md` · `p2-wikipedia-styles-and-patterns.md` ·
`p2-fowler-presentation-domain-data.md` · `p2-fowler-distributed-systems-patterns.md` ·
`p2-c4-model.md` · `p2-elm-architecture-tea.md` · `p2-modular-monolith-grzybek.md` ·
`p2-modern-and-classic-styles-provenance.md`. Additional canonical URLs confirmed via targeted
WebSearch (Data Mesh, Cell-based, Lambda/Kappa, Reactive Manifesto, Micro-frontends, Serverless,
Service Mesh, PAC, DCI, Naked Objects, Actor model, Broker, Blackboard, Service-Based). Nothing
fabricated; unverified-in-session canonical pages flagged `†`.
