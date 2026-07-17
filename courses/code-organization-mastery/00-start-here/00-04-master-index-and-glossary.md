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

Because the course is being built out part by part, **some links point to lessons that don't exist yet**. That's intentional and fine — the map is drawn before all the roads are paved. 🛣️ As each Part lands, its links light up.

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

---

## 🔑 Quick glossary (the four organizing ideas)

- **Layer** — horizontal partition by *level of abstraction*; governed by the Dependency Rule. → [00-02](00-02-the-big-picture-map.md), [Part A](../part-a-layering/a-00-what-layers-are-and-why.md)
- **Module / Slice** — vertical partition by *capability/domain* (bounded context). → [00-02](00-02-the-big-picture-map.md), [a-02 #vertical-slice](../part-a-layering/a-02-architectural-styles-catalog.md#vertical-slice)
- **Design Pattern** — a named micro-solution that absorbs *one force*. → [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)
- **Lingo / Role concept** — a component's *job title*, usually a composition of patterns. → [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)
- **The 7-Lens Method** — the loop that produces all of the above from a requirement. → [00-03](00-03-the-decomposition-method.md)

---

[← Prev: The Decomposition Method](00-03-the-decomposition-method.md) · **00 · Start Here → Master Index & Glossary** · [Next: Part A — What Layers Are →](../part-a-layering/a-00-what-layers-are-and-why.md)
