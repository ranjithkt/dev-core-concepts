---
title: R3a Consolidated Concept Inventory — Design Patterns (c-01 … c-07)
captured_by: research-r3a (synthesis)
captured_at: 2026-07-17 (ET)
status: complete concept-inventory — synthesized from the R3 evidence base for catalog authors
inputs: raw/coverage/r3-coverage.md · raw/docs/r3-*.md · raw/hubs/r3-*.md (+ 4 targeted WebSearches to fill exemplar gaps)
---

# R3a — Design-Patterns Concept Inventory

Consolidated reference for the **64 design patterns** assigned to course files `c-01`…`c-07`.
Synthesized from the already-gathered R3 evidence (see `raw/coverage/r3-coverage.md` for the
110-source provenance table, and `raw/docs/` + `raw/hubs/` for verbatim extracts). Every URL is
drawn from that gathered evidence, except four exemplar/reference gaps filled this session via
targeted WebSearch (Laminas Db → Table/Row Data Gateway; Joda-Money & JSR-354 → Money;
Boost.Asio → Proactor; microservices.io → Outbox). Nothing is fabricated; the one unfilled
exemplar (Strangler Fig) is marked honestly.

Per-pattern fields: **Intent** · **Force / when to use** · **Authoritative reference** ·
**Real-world exemplars** · **Maps to** · **Common misuse**.

Shared GoF exemplars: `iluwatar/java-design-patterns` (~94k★, the most comprehensive OSS GoF
catalog) and `DesignPatternsPHP/DesignPatternsPHP` (second-language corroboration) — cited by name
below with URLs.

---

## c-01 — Creational  → `c-01-creational.md`

### Factory Method
- **Intent:** Define an interface for creating an object but let subclasses decide which concrete class to instantiate.
- **Force / when to use:** When a class can't anticipate the concrete type it must create and wants to defer that choice to subclasses.
- **Authoritative reference:** https://refactoring.guru/design-patterns/factory-method
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-01` #factory-method
- **Common misuse:** Adding a factory-method layer where a plain constructor suffices (needless indirection).

### Abstract Factory
- **Intent:** Provide an interface for creating families of related objects without specifying their concrete classes.
- **Force / when to use:** When a whole family of products must stay mutually consistent and be swappable as a unit.
- **Authoritative reference:** https://refactoring.guru/design-patterns/abstract-factory
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-01` #abstract-factory
- **Common misuse:** Applying it to a single product family that never varies (over-engineering).

### Builder
- **Intent:** Separate construction of a complex object from its representation so the same steps can produce different representations.
- **Force / when to use:** When an object has many optional parts and constructors would telescope.
- **Authoritative reference:** https://refactoring.guru/design-patterns/builder
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-01` #builder
- **Common misuse:** A builder for a two-field object; builders that expose objects while still half-built/invalid.

### Prototype
- **Intent:** Create new objects by cloning an existing prototype instead of instantiating classes directly.
- **Force / when to use:** When object creation is costly or the concrete type is chosen at runtime.
- **Authoritative reference:** https://refactoring.guru/design-patterns/prototype
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-01` #prototype
- **Common misuse:** Shallow-cloning when a deep copy is required (shared mutable-state bugs).

### Singleton
- **Intent:** Ensure a class has only one instance and provide a global access point to it.
- **Force / when to use:** When exactly one coordinating instance must exist (and only then).
- **Authoritative reference:** https://refactoring.guru/design-patterns/singleton
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-01` #singleton
- **Common misuse:** Hidden global mutable state that defeats testability; prefer a DI-scoped single instance.

### Object Pool
- **Intent:** Reuse a bounded set of expensive-to-create objects by borrowing and returning them rather than re-creating.
- **Force / when to use:** When instances are interchangeable and creation cost is high (connections, threads, buffers).
- **Authoritative reference:** https://refactoring.guru/pattern-object-pool
- **Real-world exemplars:** [autofac/Autofac.Pooling](https://github.com/autofac/Autofac.Pooling) · [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns)
- **Maps to:** `c-01` #object-pool
- **Common misuse:** Leaked/unreturned objects exhaust the pool; pooling cheap objects adds contention for no gain.

### Dependency Injection
- **Intent:** Supply a component's dependencies from outside (constructor/setter/interface) instead of having it construct or locate them (Inversion of Control).
- **Force / when to use:** When you need to decouple usage from construction for testability and swappable implementations.
- **Authoritative reference:** https://martinfowler.com/articles/injection.html
- **Real-world exemplars:** [autofac/Autofac](https://github.com/autofac/Autofac) · [google/guice](https://github.com/google/guice) · [google/wire](https://github.com/google/wire)
- **Maps to:** `c-01` #dependency-injection
- **Common misuse:** Service Locator masquerading as DI; over-injecting so constructors take a dozen dependencies (God-object smell).

---

## c-02 — Structural  → `c-02-structural.md`

### Adapter
- **Intent:** Convert a class's interface into another interface clients expect, so incompatible interfaces can collaborate.
- **Force / when to use:** When you must reuse an existing class whose interface doesn't match what the client needs.
- **Authoritative reference:** https://refactoring.guru/design-patterns/adapter
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP) · [CefGlue (.NET adapter for CEF)](https://gitlab.com/xiliumhq/chromiumembedded/cefglue)
- **Maps to:** `c-02` #adapter
- **Common misuse:** Adapter that leaks adaptee semantics or accretes business logic.

### Bridge
- **Intent:** Decouple an abstraction from its implementation so the two hierarchies can vary independently.
- **Force / when to use:** When both an abstraction and its implementation must change along independent axes.
- **Authoritative reference:** https://refactoring.guru/design-patterns/bridge
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-02` #bridge
- **Common misuse:** Confusing it with Adapter; introducing a bridge when the implementation never varies.

### Composite
- **Intent:** Compose objects into tree structures and let clients treat individual objects and compositions uniformly.
- **Force / when to use:** When clients should manipulate part-whole hierarchies through one interface.
- **Authoritative reference:** https://refactoring.guru/design-patterns/composite
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-02` #composite
- **Common misuse:** Forcing leaf and composite into one interface when their operations genuinely differ.

### Decorator
- **Intent:** Attach additional responsibilities to an object dynamically by wrapping it — a flexible alternative to subclassing.
- **Force / when to use:** When you must add/remove behavior at runtime without a subclass explosion.
- **Authoritative reference:** https://refactoring.guru/design-patterns/decorator
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-02` #decorator
- **Common misuse:** Deep wrapper stacks that obscure behavior and ordering.

### Facade
- **Intent:** Provide a unified, simplified interface to a set of interfaces in a complex subsystem.
- **Force / when to use:** When clients need a simple, stable entry point over messy internals.
- **Authoritative reference:** https://refactoring.guru/design-patterns/facade
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-02` #facade
- **Common misuse:** Facade that grows into a god-class or leaks subsystem types.

### Flyweight
- **Intent:** Share common intrinsic state across many fine-grained objects to fit more of them in memory.
- **Force / when to use:** When you have a vast number of similar objects and memory is the binding constraint.
- **Authoritative reference:** https://refactoring.guru/design-patterns/flyweight
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-02` #flyweight
- **Common misuse:** Applying it prematurely (complexity) or storing extrinsic state inside the flyweight.

### Proxy
- **Intent:** Provide a surrogate/placeholder for another object to control access to it (remote, virtual, protection, caching).
- **Force / when to use:** When access to an object must be controlled, deferred, or remoted transparently.
- **Authoritative reference:** https://refactoring.guru/design-patterns/proxy
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP) · [envoyproxy/envoy](https://github.com/envoyproxy/envoy)
- **Maps to:** `c-02` #proxy
- **Common misuse:** Hidden latency/failure modes; a proxy that accretes logic it shouldn't own.

---

## c-03 — Behavioral  → `c-03-behavioral.md`

### Chain of Responsibility
- **Intent:** Pass a request along a chain of handlers until one handles it, decoupling sender from receiver.
- **Force / when to use:** When more than one object may handle a request and the handler isn't known in advance.
- **Authoritative reference:** https://refactoring.guru/design-patterns/chain-of-responsibility
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-03` #chain-of-responsibility
- **Common misuse:** No handler handles the request (silent drop); brittle order-dependent chains.

### Command
- **Intent:** Encapsulate a request as an object, enabling parameterization, queuing, logging, and undo.
- **Force / when to use:** When operations must be queued, logged, undone, or otherwise treated as first-class values.
- **Authoritative reference:** https://refactoring.guru/design-patterns/command
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-03` #command
- **Common misuse:** Command objects that own business logic they should delegate to a receiver.

### Interpreter
- **Intent:** Define a representation for a grammar plus an interpreter that evaluates sentences in it.
- **Force / when to use:** When a simple, stable language/grammar must be evaluated repeatedly.
- **Authoritative reference:** https://refactoring.guru/design-patterns/catalog (original GoF pattern; no dedicated Refactoring.Guru page)
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Interpreter module)
- **Maps to:** `c-03` #interpreter
- **Common misuse:** Hand-rolling an interpreter for a grammar better served by a parser generator or expression library.

### Iterator
- **Intent:** Provide sequential access to an aggregate's elements without exposing its underlying representation.
- **Force / when to use:** When you need uniform traversal across differing collection types.
- **Authoritative reference:** https://refactoring.guru/design-patterns/iterator
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-03` #iterator
- **Common misuse:** Exposing internal structure through the iterator; mutating a collection mid-iteration.

### Mediator
- **Intent:** Encapsulate how a set of objects interact, so they refer to the mediator instead of each other (loose coupling).
- **Force / when to use:** When many objects communicate in complex ways you want to centralize.
- **Authoritative reference:** https://refactoring.guru/design-patterns/mediator
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [jbogard/MediatR](https://github.com/jbogard/MediatR)
- **Maps to:** `c-03` #mediator
- **Common misuse:** The mediator becomes a god object holding all the logic.

### Memento
- **Intent:** Capture and externalize an object's internal state so it can be restored later, without breaking encapsulation.
- **Force / when to use:** When you must snapshot/restore state for undo without exposing internals.
- **Authoritative reference:** https://refactoring.guru/design-patterns/memento
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns)
- **Maps to:** `c-03` #memento
- **Common misuse:** Unbounded memento history (memory); leaking internal state through the memento.

### Observer
- **Intent:** Define a one-to-many dependency so all dependents are notified automatically when the subject changes.
- **Force / when to use:** When a state change in one object must propagate to an open-ended set of dependents.
- **Authoritative reference:** https://refactoring.guru/design-patterns/observer
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (EIP relates Pub/Sub to Observer)
- **Maps to:** `c-03` #observer
- **Common misuse:** Lapsed-listener leak (never unsubscribed); update storms and re-entrancy hazards.

### State
- **Intent:** Let an object alter its behavior when its internal state changes — it appears to change its class.
- **Force / when to use:** When behavior depends on a mode and transitions should be explicit objects.
- **Authoritative reference:** https://refactoring.guru/design-patterns/state
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns)
- **Maps to:** `c-03` #state
- **Common misuse:** Giant conditionals instead of state objects; transition logic scattered across the codebase.

### Strategy
- **Intent:** Define a family of interchangeable algorithms, encapsulate each, and select among them at runtime.
- **Force / when to use:** When you need to swap algorithms/policies without changing the client.
- **Authoritative reference:** https://refactoring.guru/design-patterns/strategy
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-03` #strategy
- **Common misuse:** A strategy interface with a single implementation (needless abstraction).

### Template Method
- **Intent:** Define the skeleton of an algorithm in a base method, deferring specific steps to subclasses.
- **Force / when to use:** When several algorithms share a fixed skeleton but differ in a few steps.
- **Authoritative reference:** https://refactoring.guru/design-patterns/template-method
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns)
- **Maps to:** `c-03` #template-method
- **Common misuse:** Deep inheritance for behavior better composed via Strategy.

### Visitor
- **Intent:** Represent an operation to perform on elements of an object structure, letting you add operations without changing the elements.
- **Force / when to use:** When you must add new operations to a stable element hierarchy frequently.
- **Authoritative reference:** https://refactoring.guru/design-patterns/visitor
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns)
- **Maps to:** `c-03` #visitor
- **Common misuse:** Using it over a frequently-changing element hierarchy (every new element breaks every visitor).

### Null Object
- **Intent:** Provide an object with neutral "do-nothing" behavior as a stand-in for an absent collaborator, eliminating null checks.
- **Force / when to use:** When callers would otherwise scatter null checks for a missing dependency.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/specialCase.html (Special Case) · https://en.wikipedia.org/wiki/Null_object_pattern
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Null Object module)
- **Maps to:** `c-03` #null-object
- **Common misuse:** Silently masking genuine errors that should surface.

---

## c-04 — DDD Tactical  → `c-04-ddd-tactical.md`

Primary authoritative reference for c-04: **Evans DDD Reference** — https://www.domainlanguage.com/ddd/reference/ (Aggregate uses Fowler's bliki).

### Entity
- **Intent:** A domain object defined by a continuous identity through time and state changes, not by its attributes.
- **Force / when to use:** When the thing must be tracked and distinguished across changes (a customer, an order).
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers)
- **Maps to:** `c-04` #entity
- **Common misuse:** Equality by attributes instead of identity; anemic entities with no behavior.

### Value Object
- **Intent:** An immutable object with no identity, defined and compared entirely by its attributes (Money is the archetype).
- **Force / when to use:** When you care about *what* something is, not *which one* it is.
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [JodaOrg/joda-money](https://github.com/JodaOrg/joda-money) (Money as VO)
- **Maps to:** `c-04` #value-object
- **Common misuse:** Giving value objects identity or mutability.

### Aggregate
- **Intent:** A cluster of entities/value objects treated as one consistency unit, accessed only through its aggregate root; transactions don't cross aggregate boundaries.
- **Force / when to use:** When a group of objects must maintain invariants together under a single transaction.
- **Authoritative reference:** https://martinfowler.com/bliki/DDD_Aggregate.html
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [eShopOnContainers (Ordering)](https://github.com/dotnet-architecture/eShopOnContainers) · [ddd-by-examples/library](https://github.com/ddd-by-examples/library)
- **Maps to:** `c-04` #aggregate
- **Common misuse:** Oversized aggregates (lock contention); referencing internal members from outside the root.

### Repository
- **Intent:** Provide the illusion of an in-memory collection of aggregates, mediating between the domain and the data-mapping layer.
- **Force / when to use:** When the domain needs collection-like access to aggregates independent of storage tech.
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [DesignPatternsPHP (More/Repository)](https://github.com/DesignPatternsPHP/DesignPatternsPHP)
- **Maps to:** `c-04` #repository
- **Common misuse:** One repository per table instead of per aggregate; leaking ORM/`IQueryable` through the interface.

### Domain Service
- **Intent:** A stateless domain operation that doesn't naturally belong to a single entity or value object.
- **Force / when to use:** When an operation spans multiple aggregates/entities and belongs to none of them.
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples)
- **Maps to:** `c-04` #domain-service
- **Common misuse:** Dumping all logic into services, hollowing entities into an anemic domain model.

### Domain Event
- **Intent:** A record of something meaningful that happened in the domain, that domain experts care about.
- **Force / when to use:** When other parts of the system must react to a business-significant occurrence.
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) (domain-event notifications via RabbitMQ) · [eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers)
- **Maps to:** `c-04` #domain-event
- **Common misuse:** Leaking infrastructure concerns into events; treating raw CRUD change logs as domain events.

### Specification
- **Intent:** A composable predicate object that tests whether an object satisfies criteria (for selection, validation, and construction-to-order).
- **Force / when to use:** When selection/validation rules must be named, reused, and combined (and/or/not).
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [ddd-by-examples/library](https://github.com/ddd-by-examples/library)
- **Maps to:** `c-04` #specification
- **Common misuse:** Specifications that smuggle in persistence/query details, defeating their composability.

### Factory (DDD)
- **Intent:** Encapsulate creation of complex aggregates/objects so they are always produced in a valid state (distinct from GoF Factory Method / Abstract Factory in c-01).
- **Force / when to use:** When constructing a valid aggregate is complex enough to warrant its own encapsulation.
- **Authoritative reference:** https://www.domainlanguage.com/ddd/reference/
- **Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples)
- **Maps to:** `c-04` #factory
- **Common misuse:** Confusing it with GoF creational factories; letting clients assemble aggregates in invalid states.

---

## c-05 — Enterprise / PoEAA  → `c-05-enterprise-poeaa.md`

### Service Layer
- **Intent:** Define an application's boundary as a layer of services that establishes available operations and coordinates the response, controlling transactions.
- **Force / when to use:** When multiple clients need one transactional API over the domain logic.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/serviceLayer.html
- **Real-world exemplars:** [gitlab-org/gitlab](https://gitlab.com/gitlab-org/gitlab) (Service Objects) · [eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers)
- **Maps to:** `c-05` #service-layer
- **Common misuse:** Thin pass-through services (no coordination), or fat services collapsing into a transaction-script god.

### DTO (Data Transfer Object)
- **Intent:** An object that carries data across a process/layer boundary to reduce the number of remote calls.
- **Force / when to use:** When crossing process/layer boundaries where chatty fine-grained calls are costly.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/dataTransferObject.html
- **Real-world exemplars:** [eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) (ViewModels/BFF) · [AutoMapper](https://github.com/AutoMapper/AutoMapper) (maps entities↔DTOs)
- **Maps to:** `c-05` #dto
- **Common misuse:** Using DTOs as domain models (anemic), or leaking entities across the boundary instead of DTOs.

### Unit of Work
- **Intent:** Maintain a list of objects affected by a business transaction and coordinate writing out changes and resolving concurrency, committing atomically.
- **Force / when to use:** When many changes in one business transaction must commit as a single atomic batch.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/unitOfWork.html
- **Real-world exemplars:** [dotnet/efcore](https://github.com/dotnet/efcore) (DbContext) · [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (Session) · [doctrine/orm](https://github.com/doctrine/orm) (UnitOfWork)
- **Maps to:** `c-05` #unit-of-work
- **Common misuse:** A UoW spanning too much work (lock contention/memory); sharing one across threads.

### Data Mapper
- **Intent:** A layer of mappers that moves data between objects and a database while keeping them (and the mapper) independent.
- **Force / when to use:** When domain objects must stay ignorant of the database entirely.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/dataMapper.html
- **Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) · [dotnet/efcore](https://github.com/dotnet/efcore) · [doctrine/orm](https://github.com/doctrine/orm)
- **Maps to:** `c-05` #data-mapper
- **Common misuse:** Leaking DB schema/types into domain objects, defeating the independence the pattern exists for.

### Active Record
- **Intent:** An object that wraps a database row, encapsulates DB access, and adds domain logic on that data.
- **Force / when to use:** When a simple domain maps almost 1:1 to tables and directness beats layering.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/activeRecord.html
- **Real-world exemplars:** [rails/rails](https://github.com/rails/rails) (`ActiveRecord::Base`) · [gitlab-org/gitlab](https://gitlab.com/gitlab-org/gitlab)
- **Maps to:** `c-05` #active-record
- **Common misuse:** Fat models mixing persistence + rich business rules; hard to unit-test without a database.

### Table Data Gateway
- **Intent:** An object that acts as a gateway to a database table — one instance handles all rows in the table.
- **Force / when to use:** When you want a thin object-oriented wrapper over table-level CRUD.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/tableDataGateway.html
- **Real-world exemplars:** [laminas/laminas-db](https://github.com/laminas/laminas-db) (`TableGateway`) · [docs: Table Gateways](https://docs.laminas.dev/laminas-db/table-gateway/)
- **Maps to:** `c-05` #table-data-gateway
- **Common misuse:** Putting domain logic into the gateway (it should stay a thin data-access surface).

### Row Data Gateway
- **Intent:** An object that acts as a gateway to a single record — one instance per row, with `save`/`delete`.
- **Force / when to use:** When you want an object-oriented handle to one row's persistence.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/rowDataGateway.html
- **Real-world exemplars:** [laminas/laminas-db](https://github.com/laminas/laminas-db) (`RowGateway`) · [docs: Row Gateways](https://docs.laminas.dev/laminas-db/row-gateway/)
- **Maps to:** `c-05` #row-data-gateway
- **Common misuse:** Adding domain behavior to the row (which turns it into Active Record).

### Identity Map
- **Intent:** Ensure each object is loaded only once per transaction by keeping loaded objects in a map and reusing them.
- **Force / when to use:** When the same record could otherwise be loaded multiple times per transaction.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/identityMap.html
- **Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (first-level cache) · [dotnet/efcore](https://github.com/dotnet/efcore) (change tracker)
- **Maps to:** `c-05` #identity-map
- **Common misuse:** A long-lived identity map that grows unbounded (memory) or serves stale objects.

### Lazy Load
- **Intent:** An object that doesn't hold all its data but knows how to fetch it on first access.
- **Force / when to use:** When eagerly loading a full object graph would be wasteful.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/lazyLoad.html
- **Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (lazy proxies) · [dotnet/efcore](https://github.com/dotnet/efcore)
- **Maps to:** `c-05` #lazy-load
- **Common misuse:** N+1 query explosions; access outside the session (e.g. `LazyInitializationException`).

### Money
- **Intent:** A value type combining amount + currency that performs arithmetic and rounding safely (avoids floating-point money bugs).
- **Force / when to use:** Whenever monetary amounts are represented — always prefer a Money type over raw numbers.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/money.html
- **Real-world exemplars:** [JodaOrg/joda-money](https://github.com/JodaOrg/joda-money) · [JavaMoney/jsr354-ri](https://github.com/JavaMoney/jsr354-ri) (Moneta, JSR-354 RI)
- **Maps to:** `c-05` #money
- **Common misuse:** Representing money as `float`/`double`; mixing currencies without explicit conversion.

### Special Case
- **Intent:** A subclass that provides special behavior for particular cases (the basis of the Null Object pattern).
- **Force / when to use:** When specific edge or absent cases recur and deserve their own polymorphic type.
- **Authoritative reference:** https://martinfowler.com/eaaCatalog/specialCase.html
- **Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Null Object / Special Case)
- **Maps to:** `c-05` #special-case
- **Common misuse:** Special cases that silently mask real errors.

---

## c-06 — Messaging / Concurrency  → `c-06-messaging-concurrency.md`

### Actor
- **Intent:** Model concurrency as isolated actors that own private state and communicate only via asynchronous, one-at-a-time messages (no shared memory or locks).
- **Force / when to use:** When you need scalable concurrency without shared-memory locking.
- **Authoritative reference:** https://doc.akka.io/libraries/akka-core/current/typed/actors.html
- **Real-world exemplars:** [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) · [dotnet/orleans](https://github.com/dotnet/orleans) · [actix/actix](https://github.com/actix/actix)
- **Maps to:** `c-06` #actor
- **Common misuse:** Sharing mutable state across actors; blocking inside an actor's message loop.

### Reactor
- **Intent:** A single-threaded event loop that demultiplexes incoming events and dispatches them to registered handlers (synchronous non-blocking I/O).
- **Force / when to use:** When one thread must service many concurrent connections via non-blocking I/O.
- **Authoritative reference:** https://en.wikipedia.org/wiki/Reactor_pattern
- **Real-world exemplars:** [netty/netty](https://github.com/netty/netty) (`NioEventLoopGroup`) · [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Reactor)
- **Maps to:** `c-06` #reactor
- **Common misuse:** Running blocking work inside a handler (stalls the entire event loop).

### Proactor
- **Intent:** Like Reactor but for asynchronous I/O — the application initiates an operation and the OS notifies on *completion*, dispatching the completion handler.
- **Force / when to use:** When you want maximum async throughput using OS completion-based I/O.
- **Authoritative reference:** https://www.boost.org/doc/libs/latest/doc/html/boost_asio/overview/core/async.html
- **Real-world exemplars:** [boostorg/asio](https://github.com/boostorg/asio) (Proactor via `io_context`) · Windows I/O Completion Ports (IOCP)
- **Maps to:** `c-06` #proactor
- **Common misuse:** Assuming completion ordering; mishandling completion-handler/buffer lifetime and ownership.

### Producer-Consumer
- **Intent:** Decouple the rate of production from consumption via a bounded buffer/queue between producers and consumers.
- **Force / when to use:** When production and consumption rates differ and must be decoupled with backpressure.
- **Authoritative reference:** https://www.enterpriseintegrationpatterns.com/patterns/messaging/CompetingConsumers.html
- **Real-world exemplars:** [LMAX-Exchange/disruptor](https://github.com/LMAX-Exchange/disruptor) (lock-free ring buffer)
- **Maps to:** `c-06` #producer-consumer
- **Common misuse:** Unbounded queues (OOM); no backpressure, so one slow consumer collapses the system.

### Pub/Sub
- **Intent:** Broadcast an event to all interested subscribers through a channel, fully decoupling publishers from subscribers.
- **Force / when to use:** When many consumers must react to events without any coupling to the publisher.
- **Authoritative reference:** https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html
- **Real-world exemplars:** [rabbitmq/rabbitmq-server](https://github.com/rabbitmq/rabbitmq-server) · [apache/kafka](https://github.com/apache/kafka) · [google/guava EventBus](https://github.com/google/guava/wiki/EventBusExplained)
- **Maps to:** `c-06` #pub-sub
- **Common misuse:** Assuming global ordering/exactly-once; smuggling schema coupling through payloads.

### Message Bus
- **Intent:** A shared messaging infrastructure + common message structure that lets separate applications work together in a decoupled way.
- **Force / when to use:** When many heterogeneous applications must integrate over shared messaging.
- **Authoritative reference:** https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBus.html
- **Real-world exemplars:** [MassTransit/MassTransit](https://github.com/MassTransit/MassTransit) · [apache/camel](https://github.com/apache/camel)
- **Maps to:** `c-06` #message-bus
- **Common misuse:** Turning the bus into a business-logic hub ("smart bus, dumb services").

### Saga
- **Intent:** Maintain data consistency across services in a long-running transaction via a sequence of local transactions with compensating actions (no distributed 2PC).
- **Force / when to use:** When a business transaction spans services and a distributed 2PC lock isn't viable.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/saga
- **Real-world exemplars:** [MassTransit/MassTransit](https://github.com/MassTransit/MassTransit) (saga state machine)
- **Maps to:** `c-06` #saga
- **Common misuse:** Missing idempotency or wrong compensation ordering; putting irreversible steps before the pivot.

### Outbox
- **Intent:** Atomically update the database and enqueue a message by writing the message to an outbox table in the same transaction; a relay later publishes it.
- **Force / when to use:** When a DB write and a message publish must be atomic without a 2PC transaction.
- **Authoritative reference:** https://microservices.io/patterns/data/transactional-outbox.html
- **Real-world exemplars:** [debezium/debezium](https://github.com/debezium/debezium) (CDC outbox event router)
- **Maps to:** `c-06` #outbox
- **Common misuse:** Non-idempotent consumers (relay is at-least-once); never relaying/purging the outbox table.

### CQRS
- **Intent:** Separate read operations from write operations using distinct models/interfaces.
- **Force / when to use:** When read and write workloads have very different models or scaling needs.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs
- **Real-world exemplars:** [AxonFramework/AxonFramework](https://github.com/AxonFramework/AxonFramework) · [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) (Persistence.Query projections)
- **Maps to:** `c-06` #cqrs
- **Common misuse:** Applying CQRS to simple CRUD (needless complexity); not communicating eventual-consistency assumptions.

### Event Sourcing
- **Intent:** Persist state as an append-only sequence of events; current state is rebuilt by replaying them.
- **Force / when to use:** When you need a full audit trail, temporal queries, or rebuildable state.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing
- **Real-world exemplars:** [EventStore/EventStore](https://github.com/EventStore/EventStore) · [AxonFramework/AxonFramework](https://github.com/AxonFramework/AxonFramework)
- **Maps to:** `c-06` #event-sourcing
- **Common misuse:** No snapshots → slow rebuilds; mutating/deleting past events; unversioned event schemas.

---

## c-07 — Resilience / Integration  → `c-07-resilience-integration.md`

### Circuit Breaker
- **Intent:** Detect repeated failures to a remote dependency and "open" to fail fast for a period, preventing cascading failures, then probe to recover.
- **Force / when to use:** When a failing dependency could otherwise cascade and exhaust callers.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker
- **Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) · [Netflix/Hystrix](https://github.com/Netflix/Hystrix)
- **Maps to:** `c-07` #circuit-breaker
- **Common misuse:** Thresholds/timeouts mistuned so it never opens (or never closes); no fallback path.

### Bulkhead
- **Intent:** Isolate resources into separate pools so a failure or overload in one doesn't sink the whole system (cell-based isolation).
- **Force / when to use:** When one overloaded dependency must not starve unrelated work.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead
- **Real-world exemplars:** [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) · [App-vNext/Polly](https://github.com/App-vNext/Polly) · [Netflix/Hystrix](https://github.com/Netflix/Hystrix)
- **Maps to:** `c-07` #bulkhead
- **Common misuse:** One shared pool for everything (defeats isolation); pools sized without measurement.

### Retry / Backoff
- **Intent:** Transparently retry transient failures, ideally with exponential backoff and jitter.
- **Force / when to use:** When failures are frequently transient and the operation is safe to repeat.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/retry
- **Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j)
- **Maps to:** `c-07` #retry-and-backoff
- **Common misuse:** Retrying non-idempotent or non-transient failures; retry storms (no backoff — pair with Circuit Breaker).

### Timeout
- **Intent:** Bound how long a caller waits for an operation, releasing resources on expiry instead of blocking indefinitely.
- **Force / when to use:** When an unbounded wait could exhaust threads/connections.
- **Authoritative reference:** https://github.com/App-vNext/Polly (Timeout strategy; MS Learn recommends pairing Timeout with Retry/Circuit Breaker)
- **Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) (Timeout) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (TimeLimiter)
- **Maps to:** `c-07` #timeout
- **Common misuse:** Missing or too-long timeouts causing thread-pool exhaustion; not cancelling the underlying work on expiry.

### Rate Limiter / Throttle
- **Intent:** Control the rate/volume of resource consumption to protect a service, shedding or delaying excess load.
- **Force / when to use:** When you must protect a resource from overload or enforce per-tenant quotas.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/throttling
- **Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) (RateLimiter) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (ratelimiter)
- **Maps to:** `c-07` #rate-limiter
- **Common misuse:** A global limit with no per-tenant fairness; throttling silently without signalling callers (no 429 / Retry-After).

### Anti-Corruption Layer
- **Intent:** Insert a facade/adapter/translation layer between your model and a legacy or external system so foreign concepts don't corrupt your domain (Evans).
- **Force / when to use:** When integrating with a legacy/external model you don't want leaking into your domain.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer
- **Real-world exemplars:** [eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) (bounded-context integration; ACL is illustrated at the seam, not a standalone repo)
- **Maps to:** `c-07` #anti-corruption-layer
- **Common misuse:** An ACL that leaks the legacy model through anyway; letting it ossify instead of shrinking as legacy is retired.

### Sidecar
- **Intent:** Deploy a component into a separate co-located process/container to add capabilities (proxying, telemetry, config) without changing the app.
- **Force / when to use:** When cross-cutting capabilities should be co-deployed but decoupled from the application.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar
- **Real-world exemplars:** [envoyproxy/envoy](https://github.com/envoyproxy/envoy) (service-mesh sidecar proxy)
- **Maps to:** `c-07` #sidecar
- **Common misuse:** A chatty sidecar adding latency; putting business logic into the sidecar.

### Ambassador
- **Intent:** A helper (often a sidecar) that sends network requests on behalf of a consumer service — a client-side proxy for resilience, routing, and monitoring.
- **Force / when to use:** When client-side connectivity concerns should be offloaded from the application code.
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/ambassador
- **Real-world exemplars:** [envoyproxy/envoy](https://github.com/envoyproxy/envoy) (used as ambassador/edge proxy)
- **Maps to:** `c-07` #ambassador
- **Common misuse:** Duplicating logic that belongs in a shared gateway; hiding failures from the consumer.

### Strangler Fig
- **Intent:** Incrementally migrate a legacy system by routing functionality to new services behind a facade until the old system is "strangled" out.
- **Force / when to use:** When you must migrate a legacy system incrementally with low risk (no big-bang rewrite).
- **Authoritative reference:** https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig
- **Real-world exemplars:** exemplar: (gap — none verified in gathered evidence; a migration approach, not a standalone single-pattern repo)
- **Maps to:** `c-07` #strangler-fig
- **Common misuse:** The facade/router becomes permanent; migrating with no clean seam so old and new implementations diverge.

---

## Cross-cutting notes for catalog authors
- **GoF exemplar leverage:** `iluwatar/java-design-patterns` covers every c-01/c-02/c-03 pattern (plus Reactor, Circuit Breaker, Saga, CQRS, Event Sourcing) as runnable modules; `DesignPatternsPHP` corroborates the classic groups in a second language. Cite the pattern-specific Refactoring.Guru page as the authoritative reference and iluwatar as the exemplar.
- **DDD Factory vs GoF Factory:** `c-04` #factory (valid-aggregate construction, Evans) is distinct from `c-01` #factory-method / #abstract-factory (GoF object creation). Keep them separated in the catalog.
- **Money is dual-nature:** it is both a PoEAA pattern (`c-05` #money) and the archetypal DDD Value Object (`c-04` #value-object). The dedicated entry lives in c-05; the VO entry cross-references it.
- **Resilience libraries overlap:** Polly and resilience4j each implement Circuit Breaker, Retry, Timeout, Bulkhead, and Rate Limiter — they recur as exemplars across all of c-07. MS Learn cloud-design-patterns is the authoritative catalog; Hystrix is historical (maintenance mode, recommends resilience4j).
- **Reactor ↔ Proactor:** same demultiplex-and-dispatch shape; Reactor dispatches on readiness (sync I/O, netty), Proactor dispatches on completion (async I/O, Boost.Asio / Windows IOCP).
- **Honesty note:** All exemplar URLs are from the gathered R3/R2 evidence or the four targeted WebSearches recorded in `insights.md`. The only unfilled exemplar is Strangler Fig (marked as a gap). Several c-06/c-07 references were sourced from MS Learn / EIP / Akka / Wikipedia per the R3 provenance table (`raw/coverage/r3-coverage.md`); `canonical`-flagged rows there remain flagged for auditor spot-check.
