---
title: "Master Index & Glossary"
course: "Code Organization Mastery"
part: "00 · Start Here"
lesson: "00-04"
summary: "The single source of truth for where every concept is taught — patterns, OO principles, architectural styles, and role names, each linked to its home."
---

[← Prev: The Decomposition Method](00-03-the-decomposition-method.md) · **00 · Start Here → Master Index & Glossary** · [Next: Part A — What Layers Are →](../part-a-layering/a-00-what-layers-are-and-why.md)

# 🗂️ Master Index & Glossary

Welcome to mission control. 🛰️ This lesson is the **navigational spine** of the course — a categorized map of every concept and a direct link to the lesson (and section) where it's taught.

> 📌 **This page is the single source of truth for where each concept is taught.** If you ever wonder "which lesson covers the *Circuit Breaker*?" or "where do we explain *connascence*?" — start here. When you contribute a new concept, add it here *and* link it to its home file+anchor.

> 📚 **Looking for the exhaustive lookup?** This page is the *curated* map. For the full **Oxford-dictionary layer — every one of the 660 concepts, alphabetized and grouped** — head to the **[Reference wing](../reference/README.md)**: [A–Z Index](../reference/00-a-z-index.md) · [Patterns](../reference/patterns.md) · [OO](../reference/ood.md) · [Styles](../reference/styles.md) · [Lingo](../reference/lingo.md).

This index below lists the **home lesson** for each concept family. Where a section grew into a deep reference catalog (the `c-08…c-13`, `b-05…b-11`, `a-05…a-08`, `d-07…d-16` lessons), we point you to the lesson and let the [Reference wing](../reference/README.md) carry the full per-concept A–Z.

## 🧭 How to read this index

- Concepts are grouped by **category**, matching the four organizing ideas from [00-02](00-02-the-big-picture-map.md): **Design Patterns**, **OO Principles**, **Architectural Styles**, and **Lingo / Role Concepts**.
- Each entry links to its **home file** and, where useful, a **section anchor**.
- 🔗 **Anchor convention:** every concept is a heading whose anchor is its **lowercase, hyphenated slug** (GitHub style). `## Strategy` → `#strategy`; `## Chain of Responsibility` → `#chain-of-responsibility`; punctuation is dropped or hyphenated (`Pub/Sub` → `#pub-sub`, `Retry / Backoff` → `#retry-and-backoff`). Authors of future lessons should match these slugs so these deep links resolve.

## 🚀 Recommended reading path

1. **Start Here (this Part), in order:** [Welcome](00-01-welcome-and-how-to-use.md) → [Big-Picture Map](00-02-the-big-picture-map.md) → [Decomposition Method](00-03-the-decomposition-method.md) → this index (skim).
2. **Foundations:** [Part A — Layering](../part-a-layering/a-00-what-layers-are-and-why.md) → [Part B — OO Foundations](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md).
3. **Toolbox (reference-style):** [Part C — Design Patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) and [Part D — Lingo & Role Concepts](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).
4. **Combine it all:** [Part E — Combinations](../part-e-combinations/e-00-the-method-end-to-end.md), starting with the end-to-end method walk-through.

Impatient? 🏃 Read 00-01 → 00-02 → 00-03, then jump to [`e-00`](../part-e-combinations/e-00-the-method-end-to-end.md).

---

## ♟️ Design Patterns

The named tactics. Start with **[how to choose a pattern](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)** — reasoning first, catalog second.

### Creational — *object construction* → [`c-01`](../part-c-design-patterns/c-01-creational.md)

| Pattern | Absorbs (the force) | Home |
| --- | --- | --- |
| Factory Method | subclass decides which type to create | [c-01 #factory-method](../part-c-design-patterns/c-01-creational.md#factory-method) |
| Abstract Factory | families of related products vary together | [c-01 #abstract-factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) |
| Builder | complex, step-by-step construction | [c-01 #builder](../part-c-design-patterns/c-01-creational.md#builder) |
| Prototype | create by cloning an existing instance | [c-01 #prototype](../part-c-design-patterns/c-01-creational.md#prototype) |
| Singleton | exactly one instance (use sparingly ⚠️) | [c-01 #singleton](../part-c-design-patterns/c-01-creational.md#singleton) |
| Object Pool | reuse expensive-to-create objects | [c-01 #object-pool](../part-c-design-patterns/c-01-creational.md#object-pool) |
| Dependency Injection | who supplies collaborators | [c-01 #dependency-injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) |

### Structural — *composition & adaptation* → [`c-02`](../part-c-design-patterns/c-02-structural.md)

| Pattern | Absorbs (the force) | Home |
| --- | --- | --- |
| Adapter | foreign interface shape | [c-02 #adapter](../part-c-design-patterns/c-02-structural.md#adapter) |
| Bridge | vary abstraction and implementation independently | [c-02 #bridge](../part-c-design-patterns/c-02-structural.md#bridge) |
| Composite | treat trees and leaves uniformly | [c-02 #composite](../part-c-design-patterns/c-02-structural.md#composite) |
| Decorator | add behavior without subclassing | [c-02 #decorator](../part-c-design-patterns/c-02-structural.md#decorator) |
| Facade | simplify a complex subsystem | [c-02 #facade](../part-c-design-patterns/c-02-structural.md#facade) |
| Flyweight | share memory across many small objects | [c-02 #flyweight](../part-c-design-patterns/c-02-structural.md#flyweight) |
| Proxy | control/stand-in for access | [c-02 #proxy](../part-c-design-patterns/c-02-structural.md#proxy) |

### Behavioral — *interaction & responsibility* → [`c-03`](../part-c-design-patterns/c-03-behavioral.md)

| Pattern | Absorbs (the force) | Home |
| --- | --- | --- |
| Chain of Responsibility | request through ordered handlers (Pipeline guts) | [c-03 #chain-of-responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) |
| Command | requests as first-class objects | [c-03 #command](../part-c-design-patterns/c-03-behavioral.md#command) |
| Interpreter | evaluate a little language | [c-03 #interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) |
| Iterator | traverse without exposing internals | [c-03 #iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) |
| Mediator | many-to-many coordination via a hub | [c-03 #mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) |
| Memento | capture/restore state | [c-03 #memento](../part-c-design-patterns/c-03-behavioral.md#memento) |
| Observer | one event, many reactions | [c-03 #observer](../part-c-design-patterns/c-03-behavioral.md#observer) |
| State | behavior varies by lifecycle state | [c-03 #state](../part-c-design-patterns/c-03-behavioral.md#state) |
| Strategy | interchangeable algorithms | [c-03 #strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) |
| Template Method | fixed skeleton, varying steps | [c-03 #template-method](../part-c-design-patterns/c-03-behavioral.md#template-method) |
| Visitor | new operations over a stable structure | [c-03 #visitor](../part-c-design-patterns/c-03-behavioral.md#visitor) |
| Null Object | a do-nothing default instead of `null` | [c-03 #null-object](../part-c-design-patterns/c-03-behavioral.md#null-object) |

### DDD Tactical — *modeling the domain* → [`c-04`](../part-c-design-patterns/c-04-ddd-tactical-patterns.md)

| Pattern | Role | Home |
| --- | --- | --- |
| Entity | identity over time | [c-04 #entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) |
| Value Object | equality by value, immutable | [c-04 #value-object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) |
| Aggregate | consistency boundary + root | [c-04 #aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) |
| Repository | collection-like facade over persistence | [c-04 #repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) |
| Domain Service | domain logic that isn't an entity's job | [c-04 #domain-service](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-service) |
| Domain Event | something meaningful happened | [c-04 #domain-event](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event) |
| Specification | reusable, composable business rules | [c-04 #specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) |
| Factory (DDD) | create valid aggregates | [c-04 #factory](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#factory) |

### Enterprise / PoEAA — *app & persistence patterns* → [`c-05`](../part-c-design-patterns/c-05-enterprise-patterns.md)

| Pattern | Role | Home |
| --- | --- | --- |
| Service Layer | app's use-case boundary | [c-05 #service-layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) |
| DTO | data-shuttle across a boundary | [c-05 #dto](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) |
| Unit of Work | track changes, commit atomically | [c-05 #unit-of-work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) |
| Data Mapper | map objects ↔ tables, decoupled | [c-05 #data-mapper](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper) |
| Active Record | object carries its own persistence | [c-05 #active-record](../part-c-design-patterns/c-05-enterprise-patterns.md#active-record) |
| Table Data Gateway | one object per table | [c-05 #table-data-gateway](../part-c-design-patterns/c-05-enterprise-patterns.md#table-data-gateway) |
| Row Data Gateway | one object per row | [c-05 #row-data-gateway](../part-c-design-patterns/c-05-enterprise-patterns.md#row-data-gateway) |
| Identity Map | one in-memory instance per identity | [c-05 #identity-map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) |
| Lazy Load | defer loading until needed | [c-05 #lazy-load](../part-c-design-patterns/c-05-enterprise-patterns.md#lazy-load) |
| Money | model currency correctly 💰 | [c-05 #money](../part-c-design-patterns/c-05-enterprise-patterns.md#money) |
| Special Case | a polymorphic stand-in for edge cases | [c-05 #special-case](../part-c-design-patterns/c-05-enterprise-patterns.md#special-case) |

### Messaging & Concurrency → [`c-06`](../part-c-design-patterns/c-06-messaging-and-concurrency.md)

| Pattern | Role | Home |
| --- | --- | --- |
| Actor | isolated state + message mailbox | [c-06 #actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) |
| Reactor | demultiplex & dispatch events (sync) | [c-06 #reactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor) |
| Proactor | dispatch on completion (async) | [c-06 #proactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#proactor) |
| Producer-Consumer | decouple production from consumption | [c-06 #producer-consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) |
| Pub/Sub | broadcast to interested subscribers | [c-06 #pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) |
| Message Bus | shared channel + routing | [c-06 #message-bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) |
| Saga | long-running, compensatable transaction | [c-06 #saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) |
| Outbox | reliable event publication w/ the DB write | [c-06 #outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) |
| CQRS | separate read and write models | [c-06 #cqrs](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) |
| Event Sourcing | state as an append-only event log | [c-06 #event-sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) |

### Resilience & Integration → [`c-07`](../part-c-design-patterns/c-07-resilience-and-integration.md)

| Pattern | Role | Home |
| --- | --- | --- |
| Circuit Breaker | stop hammering a failing dependency | [c-07 #circuit-breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) |
| Bulkhead | isolate failures to one compartment | [c-07 #bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) |
| Retry / Backoff | absorb transient faults | [c-07 #retry-and-backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) |
| Timeout | bound how long you wait | [c-07 #timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) |
| Rate Limiter / Throttle | cap request rate | [c-07 #rate-limiter](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter) |
| Anti-Corruption Layer | keep a foreign model out of yours | [c-07 #anti-corruption-layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) |
| Sidecar | attach helper capability alongside | [c-07 #sidecar](../part-c-design-patterns/c-07-resilience-and-integration.md#sidecar) |
| Ambassador | out-of-process proxy for remote calls | [c-07 #ambassador](../part-c-design-patterns/c-07-resilience-and-integration.md#ambassador) |
| Strangler Fig | incrementally replace a legacy system 🌳 | [c-07 #strangler-fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) |

### 📖 Extended pattern catalogs (reference-grade)

The lessons above are the *teaching* set. These add near-exhaustive **reference** breadth — full per-pattern lists live in **[reference/patterns.md](../reference/patterns.md)**.

| Lesson | Covers | Home |
| --- | --- | --- |
| GoF Variants & Lesser-Known | Multiton, RAII, Fluent Interface, Service Locator, Type Object, Extension Object, Marker, Balking… (19) | [`c-08`](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md) |
| Enterprise / PoEAA (remainder) | Query Object, Layer Supertype, Front/Page Controller, Registry, Gateway family, Embedded Value, Serialized LOB… (38) | [`c-09`](../part-c-design-patterns/c-09-enterprise-poeaa-remainder.md) |
| Enterprise Integration Patterns | Content-Based Router, Aggregator, Splitter, Message Filter, Normalizer, Wire Tap, Dead Letter… (59) | [`c-10`](../part-c-design-patterns/c-10-enterprise-integration-patterns.md) |
| Cloud & Distributed | Cache-Aside, Leader Election, Materialized View, Health Endpoint, Sharding, Sidecar/Ambassador senses… (32) | [`c-11`](../part-c-design-patterns/c-11-cloud-and-distributed.md) |
| Concurrency Patterns | Worker Pool, Read-Write Lock, Future/Promise, Active Object, Monitor Object, Thread-Local, Double-Checked… (29) | [`c-12`](../part-c-design-patterns/c-12-concurrency-patterns.md) |
| Functional & Reactive | Either/Result, Function Composition, Currying, Observable/Reactive Streams, Backpressure, Lens, Trampoline… (31) | [`c-13`](../part-c-design-patterns/c-13-functional-and-reactive.md) |

---

## 🧱 OO Principles

The rules that keep designs honest — and the forces Lens 7 checks against.

| Concept | What it governs | Home |
| --- | --- | --- |
| The Four Pillars (Encapsulation, Abstraction, Inheritance, Polymorphism) | OO fundamentals in practice | [b-00](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md) |
| **SOLID** — SRP, OCP, LSP, ISP, DIP | class-level design principles | [b-01](../part-b-oo-foundations/b-01-solid.md) |
| **GRASP** — Information Expert, Creator, Controller, Low Coupling, High Cohesion, Polymorphism, Pure Fabrication, Indirection, Protected Variations | responsibility assignment | [b-02](../part-b-oo-foundations/b-02-grasp.md) |
| Cohesion | do a component's parts belong together? | [b-03 #cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion) |
| Coupling | how tightly are components bound? | [b-03 #coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling) |
| Connascence | *what kind* of change binds two things | [b-03 #connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence) |
| Composition over Inheritance | prefer "has-a" to brittle "is-a" | [b-04 #composition-over-inheritance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance) |
| DRY / KISS / YAGNI | anti-duplication, simplicity, restraint | [b-04 #dry-kiss-yagni](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) |
| Law of Demeter | "don't talk to strangers" | [b-04 #law-of-demeter](../part-b-oo-foundations/b-04-principles-and-heuristics.md#law-of-demeter) |
| Tell-Don't-Ask | send commands, don't interrogate state | [b-04 #tell-dont-ask](../part-b-oo-foundations/b-04-principles-and-heuristics.md#tell-dont-ask) |
| Value vs Entity | identity-by-value vs identity-over-time | [b-04 #value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity) |
| Invariants | truths a type must always uphold | [b-04 #invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) |

### 📖 Extended OO reference (reference-grade)

Deeper catalogs behind the teaching set above — full per-concept lists in **[reference/ood.md](../reference/ood.md)**.

| Lesson | Covers | Home |
| --- | --- | --- |
| Cohesion, Coupling & Connascence — Complete | the full cohesion & coupling ladders, all 9 connascence forms, contranascence | [`b-05`](../part-b-oo-foundations/b-05-cohesion-coupling-and-connascence-complete.md) |
| Package & Module Principles | REP, CCP, CRP, ADP, SDP, SAP + the Main Sequence | [`b-06`](../part-b-oo-foundations/b-06-package-and-module-principles.md) |
| OO Design Metrics | LCOM, CBO, DIT, NOC, RFC, WMC, instability/abstractness (I/A/D)… | [`b-07`](../part-b-oo-foundations/b-07-oo-design-metrics.md) |
| Laws & Principles Catalog | CQS, DIP vs DI, Hollywood, Postel, LoD, Least Astonishment, Conway… | [`b-08`](../part-b-oo-foundations/b-08-laws-and-principles-catalog.md) |
| Object Calisthenics | the 9 drills (one dot, no ELSE, wrap primitives, first-class collections…) | [`b-09`](../part-b-oo-foundations/b-09-object-calisthenics.md) |
| OO Relationships | association, aggregation, composition, dependency, generalization, realization | [`b-10`](../part-b-oo-foundations/b-10-oo-relationships.md) |
| Supporting OO Concepts | covariance/contravariance, value vs reference semantics, delegation, mixins/traits… | [`b-11`](../part-b-oo-foundations/b-11-supporting-oo-concepts.md) |

---

## 🏛️ Architectural Styles

The shapes a whole system's layers + slices can take. Catalog is [`a-02`](../part-a-layering/a-02-architectural-styles-catalog.md); the **[decision guide](../part-a-layering/a-04-choosing-a-style-decision-guide.md)** helps you choose.

| Style | One-line intuition | Home |
| --- | --- | --- |
| Layered / N-Tier | classic horizontal floors | [a-02 #layered-n-tier](../part-a-layering/a-02-architectural-styles-catalog.md#layered-n-tier) |
| Hexagonal / Ports & Adapters | domain in the middle, adapters at edges | [a-02 #hexagonal-ports-and-adapters](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) |
| Onion | dependencies point inward to the domain | [a-02 #onion](../part-a-layering/a-02-architectural-styles-catalog.md#onion) |
| Clean | use-case-centric concentric circles | [a-02 #clean](../part-a-layering/a-02-architectural-styles-catalog.md#clean) |
| Vertical Slice | organize by feature, not by layer | [a-02 #vertical-slice](../part-a-layering/a-02-architectural-styles-catalog.md#vertical-slice) |
| CQRS | split read and write paths | [a-02 #cqrs](../part-a-layering/a-02-architectural-styles-catalog.md#cqrs) |
| Event-Driven | components react to events | [a-02 #event-driven](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven) |
| Pipes & Filters | data flows through stages | [a-02 #pipes-and-filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) |
| Microkernel / Plugin | small core + plug-ins | [a-02 #microkernel-plugin](../part-a-layering/a-02-architectural-styles-catalog.md#microkernel-plugin) |
| Microservices / SOA | independently deployable services | [a-02 #microservices-soa](../part-a-layering/a-02-architectural-styles-catalog.md#microservices-soa) |
| MVC / MVVM / MVP | presentation-layer separation flavors | [a-02 #mvc-mvvm-mvp](../part-a-layering/a-02-architectural-styles-catalog.md#mvc-mvvm-mvp) |
| Space-Based | scale via in-memory data grid | [a-02 #space-based](../part-a-layering/a-02-architectural-styles-catalog.md#space-based) |

### 📖 Extended layering & architecture reference (reference-grade)

More styles, principles, topologies, and decision tooling — full lists in **[reference/styles.md](../reference/styles.md)**.

| Lesson | Covers | Home |
| --- | --- | --- |
| More Architectural Styles | Blackboard, Model-View-Update (Elm), Lambda vs Kappa, Broker, Peer-to-Peer, C4-ish… (18) | [`a-05`](../part-a-layering/a-05-more-architectural-styles.md) |
| Layering & Dependency Principles | dependency vs call vs data-flow direction, Stable Dependencies, acyclic layers | [`a-06`](../part-a-layering/a-06-layering-and-dependency-principles.md) |
| Deployment Topologies | Modular Monolith, Serverless/FaaS, Cell-Based, Service Mesh, Sidecar deployment… (12) | [`a-07`](../part-a-layering/a-07-deployment-topologies.md) |
| Architecture Decision Framing | ADRs (with template), fitness functions, trade-off sliders, the 7-Lens tie-in | [`a-08`](../part-a-layering/a-08-architecture-decision-framing.md) |

---

## 💼 Lingo / Role Concepts

The job titles. What each name *promises*, and which patterns usually live behind it. Start with **[what a role name is](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)**.

### Execution & Orchestration → [`d-01`](../part-d-lingo-concepts/d-01-execution-and-orchestration.md)

[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) ·
[Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) ·
[Orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator) ·
[Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) ·
[Scheduler](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#scheduler) ·
[Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher) ·
[Runner](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner) ·
[Executor](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#executor) ·
[Workflow](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#workflow) ·
[Saga](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga)

### Boundaries & Access → [`d-02`](../part-d-lingo-concepts/d-02-boundaries-and-access.md)

[Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) ·
[Facade-service](../part-d-lingo-concepts/d-02-boundaries-and-access.md#facade-service) ·
[Client](../part-d-lingo-concepts/d-02-boundaries-and-access.md#client) ·
[Proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy) ·
[Broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker) ·
[Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) ·
[Connector](../part-d-lingo-concepts/d-02-boundaries-and-access.md#connector) ·
[Adapter-role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role) ·
[Driver](../part-d-lingo-concepts/d-02-boundaries-and-access.md#driver) ·
[Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port)

### Data & State → [`d-03`](../part-d-lingo-concepts/d-03-data-and-state.md)

[Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository) ·
[Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) ·
[Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) ·
[Pool](../part-d-lingo-concepts/d-03-data-and-state.md#pool) ·
[Ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger) ·
[Journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal) ·
[Unit-of-Work](../part-d-lingo-concepts/d-03-data-and-state.md#unit-of-work) ·
[Context](../part-d-lingo-concepts/d-03-data-and-state.md#context) ·
[Session](../part-d-lingo-concepts/d-03-data-and-state.md#session) ·
[Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) ·
[Catalog](../part-d-lingo-concepts/d-03-data-and-state.md#catalog) ·
[Snapshot](../part-d-lingo-concepts/d-03-data-and-state.md#snapshot)

### Transformation & Flow → [`d-04`](../part-d-lingo-concepts/d-04-transformation-and-flow.md)

[Processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) ·
[Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) ·
[Translator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#translator) ·
[Serializer / Codec](../part-d-lingo-concepts/d-04-transformation-and-flow.md#serializer-codec) ·
[Filter](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter) ·
[Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) ·
[Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) ·
[Validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) ·
[Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer) ·
[Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) ·
[Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) ·
[Resolver](../part-d-lingo-concepts/d-04-transformation-and-flow.md#resolver) ·
[Normalizer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer)

### Lifecycle & Supervision → [`d-05`](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md)

[Manager](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) ·
[Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) ·
[Controller](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#controller) ·
[Monitor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#monitor) ·
[Watchdog](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#watchdog) ·
[Governor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#governor) ·
[Sentinel](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#sentinel) ·
[Bootstrapper / Composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer) ·
[Host](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#host) ·
[Kernel](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#kernel) ·
[Runtime](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#runtime) ·
[Container](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#container) ·
[Assembler](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#assembler)

### Events & Reactive → [`d-06`](../part-d-lingo-concepts/d-06-events-and-reactive.md)

[Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter) ·
[Publisher / Subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber) ·
[Listener](../part-d-lingo-concepts/d-06-events-and-reactive.md#listener) ·
[Observer-role](../part-d-lingo-concepts/d-06-events-and-reactive.md#observer-role) ·
[Sink / Source](../part-d-lingo-concepts/d-06-events-and-reactive.md#sink-source) ·
[Channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) ·
[Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) ·
[Signal](../part-d-lingo-concepts/d-06-events-and-reactive.md#signal) ·
[Notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) ·
[Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) ·
[Stream](../part-d-lingo-concepts/d-06-events-and-reactive.md#stream)

### 📖 Extended role-name clusters (reference-grade)

Ten more clusters — the bulk of the ~200-name vocabulary. Full per-name lists in **[reference/lingo.md](../reference/lingo.md)**.

| Cluster | A few of the names | Home |
| --- | --- | --- |
| Construction & Assembly | Builder-role, Factory-role, Injector, Loader, Composer, Provisioner… | [`d-07`](../part-d-lingo-concepts/d-07-construction-and-assembly.md) |
| Parsing, Encoding & Formatting | Parser, Tokenizer, Lexer, Encoder/Decoder, Formatter, Marshaller, Renderer… | [`d-08`](../part-d-lingo-concepts/d-08-parsing-encoding-and-formatting.md) |
| Analysis, Decision & Computation | Analyzer, Evaluator, Comparator, Calculator, Estimator, Classifier, Solver… | [`d-09`](../part-d-lingo-concepts/d-09-analysis-decision-and-computation.md) |
| Collection, Buffering & Structure | Buffer, Ring Buffer, Accumulator, Batch, Window, Queue-role, Index… | [`d-10`](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md) |
| Workers, Jobs & Agents | Worker, Job, Task, Agent, Daemon, Reaper, Poller, Cron… | [`d-11`](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md) |
| Guarding, Access-Control & Policy | Guard, Authorizer, Validator-role, Policy, Sentinel-role, Filter-guard, Limiter… | [`d-12`](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md) |
| Wrapping, Indirection & Test Doubles | Wrapper, Shim, Surrogate, Decorator-role, Null Object, Dummy/Stub/Spy/Mock/Fake… | [`d-13`](../part-d-lingo-concepts/d-13-wrapping-indirection-and-test-doubles.md) |
| Observation, Metrics & Reporting | Monitor-role, Meter, Gauge, Counter, Tracer, Reporter, Health Check… | [`d-14`](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md) |
| Movement, Sync & Traversal | Syncer, Pump, Mover, Replicator, Walker, Traverser, Crawler, Iterator-role… | [`d-15`](../part-d-lingo-concepts/d-15-movement-sync-and-traversal.md) |
| Distribution & Routing | Load Balancer, Fan-Out/Fan-In, Sharder, Partitioner, Splitter-role, Multiplexer… | [`d-16`](../part-d-lingo-concepts/d-16-distribution-and-routing.md) |

---

## 🧪 Worked cases (see the method in action)

The reasoning muscle is built by *watching the loop run* and *running it yourself*. Part E is where that happens:

| Case | Home |
| --- | --- |
| The method, end-to-end (narrated) | [e-00](../part-e-combinations/e-00-the-method-end-to-end.md) |
| URL shortener | [e-01](../part-e-combinations/e-01-case-url-shortener.md) |
| Order checkout | [e-02](../part-e-combinations/e-02-case-order-checkout.md) |
| Market-data ingestion pipeline | [e-03](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md) |
| Trading signal engine | [e-04](../part-e-combinations/e-04-case-trading-signal-engine.md) |
| Notification service | [e-05](../part-e-combinations/e-05-case-notification-service.md) |
| Anti-patterns & smells | [e-06](../part-e-combinations/e-06-anti-patterns-and-smells.md) |
| The playbook (quick reference) | [e-07](../part-e-combinations/e-07-the-playbook.md) |
| *Advanced:* Real-time event-streaming analytics (EIP / Kappa) | [e-08](../part-e-combinations/e-08-case-realtime-streaming-analytics.md) |
| *Advanced:* Multi-region API platform (cloud / gateway) | [e-09](../part-e-combinations/e-09-case-multi-region-api-platform.md) |
| *Advanced:* Distributed job scheduler (concurrency / workers) | [e-10](../part-e-combinations/e-10-case-distributed-job-scheduler.md) |

---

## 🔑 Quick glossary (the four organizing ideas)

- **Layer** — horizontal partition by *level of abstraction*; governed by the Dependency Rule. → [00-02](00-02-the-big-picture-map.md), [Part A](../part-a-layering/a-00-what-layers-are-and-why.md)
- **Module / Slice** — vertical partition by *capability/domain* (bounded context). → [00-02](00-02-the-big-picture-map.md), [a-02 #vertical-slice](../part-a-layering/a-02-architectural-styles-catalog.md#vertical-slice)
- **Design Pattern** — a named micro-solution that absorbs *one force*. → [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)
- **Lingo / Role concept** — a component's *job title*, usually a composition of patterns. → [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)
- **The 7-Lens Method** — the loop that produces all of the above from a requirement. → [00-03](00-03-the-decomposition-method.md)

---

[← Prev: The Decomposition Method](00-03-the-decomposition-method.md) · **00 · Start Here → Master Index & Glossary** · [Next: Part A — What Layers Are →](../part-a-layering/a-00-what-layers-are-and-why.md)
