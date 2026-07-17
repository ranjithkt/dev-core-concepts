---
concept: DDD tactical patterns (Entity, Value Object, Aggregate, Repository, Domain Service, Domain Event, Specification, Factory) + Money/Special Case
source: Martin Fowler bliki (DDD_Aggregate) + Evans/Vernon DDD
url: https://martinfowler.com/bliki/DDD_Aggregate.html
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# DDD Tactical Patterns (→ course c-04)

Book anchors: Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software* (Addison-Wesley, 2003); Vaughn Vernon, *Implementing Domain-Driven Design* (2013). DDD Reference (Evans) freely available: https://www.domainlanguage.com/ddd/reference/

## Aggregate (verbatim, Fowler bliki) → c-04 #aggregate
URL: https://martinfowler.com/bliki/DDD_Aggregate.html
> "A DDD aggregate is a cluster of domain objects that can be treated as a single unit. An example may be an order and its line-items... An aggregate will have one of its component objects be the aggregate root. Any references from outside the aggregate should only go to the aggregate root. The root can thus ensure the integrity of the aggregate as a whole. Aggregates are the basic element of transfer of data storage... Transactions should not cross aggregate boundaries."

## The tactical building blocks (Evans DDD Reference) → c-04 anchors
- **Entity**: identity that runs through time and different states; equality by identity, not attributes. → #entity
- **Value Object**: describes a characteristic; no conceptual identity; immutable; equality by value. (Money is the archetypal Value Object.) → #value-object
- **Domain Service**: a significant domain operation that doesn't naturally belong to an Entity or Value Object; stateless. → #domain-service
- **Domain Event**: a record of something that happened in the domain that domain experts care about. → #domain-event
- **Repository**: "provides the illusion of an in-memory collection of all objects of that type"; mediates domain and data-mapping layers. (Also PoEAA/Fowler.) → #repository
- **Specification**: a predicate that determines if an object satisfies some criteria; composable (and/or/not) for selection, validation, and construction-to-order. → #specification
- **Factory (DDD)**: encapsulates creation of complex objects/aggregates so they are created in a valid state (distinct from GoF Factory Method/Abstract Factory in c-01). → #factory

## Real-world exemplars
- VaughnVernon/IDDD_Samples (Java) + IDDD_Samples_NET (C#) — official book sample bounded contexts (Event Sourcing, CQRS, Hibernate, RabbitMQ domain-event notifications).
- dotnet-architecture/eShopOnContainers Ordering microservice (Aggregate, Domain Events, Repository).
- ddd-by-examples/library (GitHub) — Specification + Aggregate examples.
