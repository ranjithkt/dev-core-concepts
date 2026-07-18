---
title: "Master Concept Inventory (Research Provenance)"
course: "Code Organization Mastery"
scope: "raw/ research archive — auditable index of every mined concept"
concepts_indexed: 145
generated_from: "raw/inventory/r1-execution-and-data.md · r2-access-flow-events.md · r3a-patterns.md · r3b-styles-lifecycle.md"
---

# 🧾 Master Concept Inventory — Research Provenance

This is the **auditable, glance-able index of every concept mined during research** for *Code Organization Mastery* — all **145 concept-entries** across the four research inventories, each linked to (a) its **course home** (where the concept is taught) and (b) its **detailed research entry** (definition, pattern-DNA, real-world exemplars, pitfalls).

> 📌 The course-facing **single source of truth for navigation is [`00-04-master-index-and-glossary.md`](../00-start-here/00-04-master-index-and-glossary.md)**. *This* file is its **research-provenance counterpart**: the same concept set, but pointed at the evidence archive (`raw/inventory/`, `raw/coverage/`, `raw/docs/`, `raw/hubs/`) rather than at the lessons. See [`raw/README.md`](README.md) for archive structure, methodology, and the coverage tally.

## How to read this table

- **Concept** — the role name, pattern, or style as catalogued in research.
- **Category (cluster)** — one of the six lingo/role clusters, one of the seven design-pattern groups, or *Architectural Style*.
- **Course home** — the **canonical** `file#anchor` where the concept is (or will be) taught, per `00-04`. Anchors are GitHub-style slugs (`## Chain of Responsibility` → `#chain-of-responsibility`).
- **Detailed entry** — the research inventory file holding the concept's full write-up.

> ✅ **All parts are now live.** Parts A–E are fully authored and every course-home link below resolves (verified by a fence-aware link sweep: 0 broken across the course). This inventory covers the **145 deeply-validated (≥3-exemplar)** concepts from research rounds 1–3; the course was later expanded to **660 concepts** total — for the exhaustive A–Z surface see the **[reference wing](../reference/README.md)** and the [Phase-2 provenance](README.md#-phase-2--reference-grade-expansion).

> 🔁 **Intentional duplicates:** several names appear in more than one cluster/group because they are genuinely distinct there — e.g. **Saga** (role `d-01` vs pattern `c-06`), **Proxy** (`d-02` vs `c-02`), **Repository** (`d-03` vs `c-04`), **Unit of Work** (`d-03` vs `c-05`), **CQRS** (style `a-02` vs pattern `c-06`), and the role/pattern pairs Adapter, Facade, Observer, Pub/Sub. Each is listed under every category it belongs to.

---

## 🗂️ Execution / Orchestration → cluster `d-01`

Detailed research entries: [`inventory/r1-execution-and-data.md`](inventory/r1-execution-and-data.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Engine | Execution/Orchestration | [d-01 #engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Pipeline | Execution/Orchestration | [d-01 #pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Orchestrator | Execution/Orchestration | [d-01 #orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Coordinator | Execution/Orchestration | [d-01 #coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Scheduler | Execution/Orchestration | [d-01 #scheduler](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#scheduler) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Dispatcher | Execution/Orchestration | [d-01 #dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Runner | Execution/Orchestration | [d-01 #runner](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Executor | Execution/Orchestration | [d-01 #executor](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#executor) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Workflow | Execution/Orchestration | [d-01 #workflow](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#workflow) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Saga | Execution/Orchestration | [d-01 #saga](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |

---

## 🗄️ Data / State → cluster `d-03`

Detailed research entries: [`inventory/r1-execution-and-data.md`](inventory/r1-execution-and-data.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Repository | Data/State | [d-03 #repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Store | Data/State | [d-03 #store](../part-d-lingo-concepts/d-03-data-and-state.md#store) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Cache | Data/State | [d-03 #cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Pool | Data/State | [d-03 #pool](../part-d-lingo-concepts/d-03-data-and-state.md#pool) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Ledger | Data/State | [d-03 #ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Journal | Data/State | [d-03 #journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Unit-of-Work | Data/State | [d-03 #unit-of-work](../part-d-lingo-concepts/d-03-data-and-state.md#unit-of-work) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Context | Data/State | [d-03 #context](../part-d-lingo-concepts/d-03-data-and-state.md#context) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Session | Data/State | [d-03 #session](../part-d-lingo-concepts/d-03-data-and-state.md#session) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Registry | Data/State | [d-03 #registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Catalog | Data/State | [d-03 #catalog](../part-d-lingo-concepts/d-03-data-and-state.md#catalog) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Snapshot | Data/State | [d-03 #snapshot](../part-d-lingo-concepts/d-03-data-and-state.md#snapshot) | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |

---

## 🚪 Boundaries / Access → cluster `d-02`

Detailed research entries: [`inventory/r2-access-flow-events.md`](inventory/r2-access-flow-events.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Gateway | Boundaries/Access | [d-02 #gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Facade-service | Boundaries/Access | [d-02 #facade-service](../part-d-lingo-concepts/d-02-boundaries-and-access.md#facade-service) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Client | Boundaries/Access | [d-02 #client](../part-d-lingo-concepts/d-02-boundaries-and-access.md#client) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Proxy | Boundaries/Access | [d-02 #proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Broker | Boundaries/Access | [d-02 #broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Provider | Boundaries/Access | [d-02 #provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Connector | Boundaries/Access | [d-02 #connector](../part-d-lingo-concepts/d-02-boundaries-and-access.md#connector) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Adapter-role | Boundaries/Access | [d-02 #adapter-role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Driver | Boundaries/Access | [d-02 #driver](../part-d-lingo-concepts/d-02-boundaries-and-access.md#driver) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Port | Boundaries/Access | [d-02 #port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |

---

## 🔀 Transformation / Flow → cluster `d-04`

Detailed research entries: [`inventory/r2-access-flow-events.md`](inventory/r2-access-flow-events.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Processor | Transformation/Flow | [d-04 #processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Mapper | Transformation/Flow | [d-04 #mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Translator | Transformation/Flow | [d-04 #translator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#translator) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Serializer / Codec | Transformation/Flow | [d-04 #serializer-codec](../part-d-lingo-concepts/d-04-transformation-and-flow.md#serializer-codec) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Filter | Transformation/Flow | [d-04 #filter](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Interceptor | Transformation/Flow | [d-04 #interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Middleware | Transformation/Flow | [d-04 #middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Validator | Transformation/Flow | [d-04 #validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Reducer | Transformation/Flow | [d-04 #reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Aggregator | Transformation/Flow | [d-04 #aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Router | Transformation/Flow | [d-04 #router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Resolver | Transformation/Flow | [d-04 #resolver](../part-d-lingo-concepts/d-04-transformation-and-flow.md#resolver) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Normalizer | Transformation/Flow | [d-04 #normalizer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |

---

## 📡 Events / Reactive → cluster `d-06`

Detailed research entries: [`inventory/r2-access-flow-events.md`](inventory/r2-access-flow-events.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Emitter | Events/Reactive | [d-06 #emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Publisher / Subscriber | Events/Reactive | [d-06 #publisher-subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Listener | Events/Reactive | [d-06 #listener](../part-d-lingo-concepts/d-06-events-and-reactive.md#listener) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Observer-role | Events/Reactive | [d-06 #observer-role](../part-d-lingo-concepts/d-06-events-and-reactive.md#observer-role) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Sink / Source | Events/Reactive | [d-06 #sink-source](../part-d-lingo-concepts/d-06-events-and-reactive.md#sink-source) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Channel | Events/Reactive | [d-06 #channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Bus | Events/Reactive | [d-06 #bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Signal | Events/Reactive | [d-06 #signal](../part-d-lingo-concepts/d-06-events-and-reactive.md#signal) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Notifier | Events/Reactive | [d-06 #notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Handler | Events/Reactive | [d-06 #handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Stream | Events/Reactive | [d-06 #stream](../part-d-lingo-concepts/d-06-events-and-reactive.md#stream) | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |

---

## ♟️ Design Pattern — Creational → `c-01`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Factory Method | Design Pattern (Creational) | [c-01 #factory-method](../part-c-design-patterns/c-01-creational.md#factory-method) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Abstract Factory | Design Pattern (Creational) | [c-01 #abstract-factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Builder | Design Pattern (Creational) | [c-01 #builder](../part-c-design-patterns/c-01-creational.md#builder) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Prototype | Design Pattern (Creational) | [c-01 #prototype](../part-c-design-patterns/c-01-creational.md#prototype) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Singleton | Design Pattern (Creational) | [c-01 #singleton](../part-c-design-patterns/c-01-creational.md#singleton) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Object Pool | Design Pattern (Creational) | [c-01 #object-pool](../part-c-design-patterns/c-01-creational.md#object-pool) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Dependency Injection | Design Pattern (Creational) | [c-01 #dependency-injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🧩 Design Pattern — Structural → `c-02`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Adapter | Design Pattern (Structural) | [c-02 #adapter](../part-c-design-patterns/c-02-structural.md#adapter) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Bridge | Design Pattern (Structural) | [c-02 #bridge](../part-c-design-patterns/c-02-structural.md#bridge) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Composite | Design Pattern (Structural) | [c-02 #composite](../part-c-design-patterns/c-02-structural.md#composite) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Decorator | Design Pattern (Structural) | [c-02 #decorator](../part-c-design-patterns/c-02-structural.md#decorator) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Facade | Design Pattern (Structural) | [c-02 #facade](../part-c-design-patterns/c-02-structural.md#facade) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Flyweight | Design Pattern (Structural) | [c-02 #flyweight](../part-c-design-patterns/c-02-structural.md#flyweight) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Proxy | Design Pattern (Structural) | [c-02 #proxy](../part-c-design-patterns/c-02-structural.md#proxy) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🎭 Design Pattern — Behavioral → `c-03`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Chain of Responsibility | Design Pattern (Behavioral) | [c-03 #chain-of-responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Command | Design Pattern (Behavioral) | [c-03 #command](../part-c-design-patterns/c-03-behavioral.md#command) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Interpreter | Design Pattern (Behavioral) | [c-03 #interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Iterator | Design Pattern (Behavioral) | [c-03 #iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Mediator | Design Pattern (Behavioral) | [c-03 #mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Memento | Design Pattern (Behavioral) | [c-03 #memento](../part-c-design-patterns/c-03-behavioral.md#memento) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Observer | Design Pattern (Behavioral) | [c-03 #observer](../part-c-design-patterns/c-03-behavioral.md#observer) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| State | Design Pattern (Behavioral) | [c-03 #state](../part-c-design-patterns/c-03-behavioral.md#state) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Strategy | Design Pattern (Behavioral) | [c-03 #strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Template Method | Design Pattern (Behavioral) | [c-03 #template-method](../part-c-design-patterns/c-03-behavioral.md#template-method) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Visitor | Design Pattern (Behavioral) | [c-03 #visitor](../part-c-design-patterns/c-03-behavioral.md#visitor) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Null Object | Design Pattern (Behavioral) | [c-03 #null-object](../part-c-design-patterns/c-03-behavioral.md#null-object) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🏰 Design Pattern — DDD Tactical → `c-04`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Entity | Design Pattern (DDD) | [c-04 #entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Value Object | Design Pattern (DDD) | [c-04 #value-object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Aggregate | Design Pattern (DDD) | [c-04 #aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Repository | Design Pattern (DDD) | [c-04 #repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Domain Service | Design Pattern (DDD) | [c-04 #domain-service](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-service) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Domain Event | Design Pattern (DDD) | [c-04 #domain-event](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Specification | Design Pattern (DDD) | [c-04 #specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Factory (DDD) | Design Pattern (DDD) | [c-04 #factory](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#factory) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🏢 Design Pattern — Enterprise / PoEAA → `c-05`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Service Layer | Design Pattern (Enterprise) | [c-05 #service-layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| DTO | Design Pattern (Enterprise) | [c-05 #dto](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Unit of Work | Design Pattern (Enterprise) | [c-05 #unit-of-work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Data Mapper | Design Pattern (Enterprise) | [c-05 #data-mapper](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Active Record | Design Pattern (Enterprise) | [c-05 #active-record](../part-c-design-patterns/c-05-enterprise-patterns.md#active-record) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Table Data Gateway | Design Pattern (Enterprise) | [c-05 #table-data-gateway](../part-c-design-patterns/c-05-enterprise-patterns.md#table-data-gateway) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Row Data Gateway | Design Pattern (Enterprise) | [c-05 #row-data-gateway](../part-c-design-patterns/c-05-enterprise-patterns.md#row-data-gateway) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Identity Map | Design Pattern (Enterprise) | [c-05 #identity-map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Lazy Load | Design Pattern (Enterprise) | [c-05 #lazy-load](../part-c-design-patterns/c-05-enterprise-patterns.md#lazy-load) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Money | Design Pattern (Enterprise) | [c-05 #money](../part-c-design-patterns/c-05-enterprise-patterns.md#money) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Special Case | Design Pattern (Enterprise) | [c-05 #special-case](../part-c-design-patterns/c-05-enterprise-patterns.md#special-case) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 📨 Design Pattern — Messaging / Concurrency → `c-06`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Actor | Design Pattern (Messaging) | [c-06 #actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Reactor | Design Pattern (Messaging) | [c-06 #reactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Proactor | Design Pattern (Messaging) | [c-06 #proactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#proactor) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Producer-Consumer | Design Pattern (Messaging) | [c-06 #producer-consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Pub/Sub | Design Pattern (Messaging) | [c-06 #pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Message Bus | Design Pattern (Messaging) | [c-06 #message-bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Saga | Design Pattern (Messaging) | [c-06 #saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Outbox | Design Pattern (Messaging) | [c-06 #outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| CQRS | Design Pattern (Messaging) | [c-06 #cqrs](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Event Sourcing | Design Pattern (Messaging) | [c-06 #event-sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🛡️ Design Pattern — Resilience / Integration → `c-07`

Detailed research entries: [`inventory/r3a-patterns.md`](inventory/r3a-patterns.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Circuit Breaker | Design Pattern (Resilience) | [c-07 #circuit-breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Bulkhead | Design Pattern (Resilience) | [c-07 #bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Retry / Backoff | Design Pattern (Resilience) | [c-07 #retry-and-backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Timeout | Design Pattern (Resilience) | [c-07 #timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Rate Limiter / Throttle | Design Pattern (Resilience) | [c-07 #rate-limiter](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Anti-Corruption Layer | Design Pattern (Resilience) | [c-07 #anti-corruption-layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Sidecar | Design Pattern (Resilience) | [c-07 #sidecar](../part-c-design-patterns/c-07-resilience-and-integration.md#sidecar) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Ambassador | Design Pattern (Resilience) | [c-07 #ambassador](../part-c-design-patterns/c-07-resilience-and-integration.md#ambassador) | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Strangler Fig | Design Pattern (Resilience) | [c-07 #strangler-fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) | [r3a-patterns.md](inventory/r3a-patterns.md) |

---

## 🏛️ Architectural Style → `a-02`

Detailed research entries: [`inventory/r3b-styles-lifecycle.md`](inventory/r3b-styles-lifecycle.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Layered / N-Tier | Architectural Style | [a-02 #layered-n-tier](../part-a-layering/a-02-architectural-styles-catalog.md#layered-n-tier) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Hexagonal / Ports & Adapters | Architectural Style | [a-02 #hexagonal-ports-and-adapters](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Onion | Architectural Style | [a-02 #onion](../part-a-layering/a-02-architectural-styles-catalog.md#onion) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Clean | Architectural Style | [a-02 #clean](../part-a-layering/a-02-architectural-styles-catalog.md#clean) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Vertical Slice | Architectural Style | [a-02 #vertical-slice](../part-a-layering/a-02-architectural-styles-catalog.md#vertical-slice) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| CQRS | Architectural Style | [a-02 #cqrs](../part-a-layering/a-02-architectural-styles-catalog.md#cqrs) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Event-Driven | Architectural Style | [a-02 #event-driven](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Pipes & Filters | Architectural Style | [a-02 #pipes-and-filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Microkernel / Plugin | Architectural Style | [a-02 #microkernel-plugin](../part-a-layering/a-02-architectural-styles-catalog.md#microkernel-plugin) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Microservices / SOA | Architectural Style | [a-02 #microservices-soa](../part-a-layering/a-02-architectural-styles-catalog.md#microservices-soa) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| MVC / MVVM / MVP | Architectural Style | [a-02 #mvc-mvvm-mvp](../part-a-layering/a-02-architectural-styles-catalog.md#mvc-mvvm-mvp) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Space-Based | Architectural Style | [a-02 #space-based](../part-a-layering/a-02-architectural-styles-catalog.md#space-based) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |

---

## 🩺 Lifecycle / Supervision → cluster `d-05`

Detailed research entries: [`inventory/r3b-styles-lifecycle.md`](inventory/r3b-styles-lifecycle.md)

| Concept | Category (cluster) | Course home | Detailed entry |
| --- | --- | --- | --- |
| Manager | Lifecycle/Supervision | [d-05 #manager](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Supervisor | Lifecycle/Supervision | [d-05 #supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Controller | Lifecycle/Supervision | [d-05 #controller](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#controller) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Monitor | Lifecycle/Supervision | [d-05 #monitor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#monitor) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Watchdog | Lifecycle/Supervision | [d-05 #watchdog](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#watchdog) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Governor | Lifecycle/Supervision | [d-05 #governor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#governor) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Sentinel | Lifecycle/Supervision | [d-05 #sentinel](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#sentinel) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Bootstrapper / Composer | Lifecycle/Supervision | [d-05 #bootstrapper-composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Host | Lifecycle/Supervision | [d-05 #host](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#host) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Kernel | Lifecycle/Supervision | [d-05 #kernel](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#kernel) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Runtime | Lifecycle/Supervision | [d-05 #runtime](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#runtime) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Container | Lifecycle/Supervision | [d-05 #container](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#container) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Assembler | Lifecycle/Supervision | [d-05 #assembler](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#assembler) | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |

---

## 📊 Counts by category

| Category | Cluster / group | Concepts | Detailed entry |
| --- | --- | --- | --- |
| Execution/Orchestration | `d-01` | 10 | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Data/State | `d-03` | 12 | [r1-execution-and-data.md](inventory/r1-execution-and-data.md) |
| Boundaries/Access | `d-02` | 10 | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Transformation/Flow | `d-04` | 13 | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Events/Reactive | `d-06` | 11 | [r2-access-flow-events.md](inventory/r2-access-flow-events.md) |
| Design Pattern (Creational) | `c-01` | 7 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (Structural) | `c-02` | 7 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (Behavioral) | `c-03` | 12 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (DDD) | `c-04` | 8 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (Enterprise) | `c-05` | 11 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (Messaging) | `c-06` | 10 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Design Pattern (Resilience) | `c-07` | 9 | [r3a-patterns.md](inventory/r3a-patterns.md) |
| Architectural Style | `a-02` | 12 | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| Lifecycle/Supervision | `d-05` | 13 | [r3b-styles-lifecycle.md](inventory/r3b-styles-lifecycle.md) |
| **TOTAL** | — | **145** | — |

*Provenance & coverage tallies for the sources behind these concepts: see [`raw/README.md`](README.md) and the three [`raw/coverage/`](coverage/) reports.*
