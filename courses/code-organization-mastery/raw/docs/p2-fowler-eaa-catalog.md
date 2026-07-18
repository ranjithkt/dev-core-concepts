---
source_url: https://martinfowler.com/eaaCatalog/
captured_by: p2-taxonomy (deep-thinker-executor)
captured_at: 2026-07-17 (ET)
purpose: FULL PoEAA catalog (family 2). Each pattern has its own stable martinfowler.com/eaaCatalog/<slug>.html page.
---

# Fowler — Catalog of Patterns of Enterprise Application Architecture (full)

Grouped exactly as on the catalog page. **Bold** = already in v1 c-05 (dedup).

## Domain Logic
- Transaction Script — organizes business logic by procedures, one per request.
- Domain Model — object model of the domain with both behavior and data.
- Table Module — one instance handling business logic for all rows of a table/view.
- **Service Layer** (v1 c-05 #service-layer)

## Data Source Architectural
- **Table Data Gateway** (v1 c-05 #table-data-gateway)
- **Row Data Gateway** (v1 c-05 #row-data-gateway)
- **Active Record** (v1 c-05 #active-record)
- **Data Mapper** (v1 c-05 #data-mapper)

## Object-Relational Behavioral
- **Unit of Work** (v1 c-05 #unit-of-work)
- **Identity Map** (v1 c-05 #identity-map)
- **Lazy Load** (v1 c-05 #lazy-load)

## Object-Relational Structural
- Identity Field — store DB ID in the in-memory object.
- Foreign Key Mapping — map an object association to a FK reference.
- Association Table Mapping — map a many-to-many association via a link table.
- Dependent Mapping — one class maps a child class.
- Embedded Value — map a VO into several columns of the owner's table.
- Serialized LOB — persist an object graph as a serialized LOB.
- Single Table Inheritance — one table for a whole hierarchy.
- Class Table Inheritance — one table per class in a hierarchy.
- Concrete Table Inheritance — one table per concrete class.
- Inheritance Mappers — structure for mappers over inheritance hierarchies.

## Object-Relational Metadata Mapping
- Metadata Mapping — hold ORM details in metadata.
- Query Object — an object representing a DB query (interpreter over criteria).
- Repository — collection-like interface over the mapping layer. (NOTE: v1 covers Repository in DDD c-04 #repository; the PoEAA sense is a near-duplicate → dedup to c-04.)

## Web Presentation
- Model View Controller — split UI into model/view/controller roles.
- Page Controller — one controller per page/action.
- Front Controller — one controller for all requests.
- Template View — render by embedding markers in a page.
- Transform View — transform domain data element-by-element into output.
- Two Step View — logical page first, then rendered.
- Application Controller — centralized screen-flow/navigation.

## Distribution
- Remote Facade — coarse-grained facade over fine-grained objects for network efficiency.
- **DTO / Data Transfer Object** (v1 c-05 #dto)

## Offline Concurrency
- Optimistic Offline Lock — detect conflict at commit, roll back.
- Pessimistic Offline Lock — allow one transaction at a time to touch data.
- Coarse-Grained Lock — one lock for a set of related objects.
- Implicit Lock — framework/layer-supertype acquires locks.

## Session State
- Client Session State — session state on the client.
- Server Session State — serialized session state on the server.
- Database Session State — session state as committed DB data.

## Base Patterns
- Gateway — encapsulate access to an external system/resource.
- Service Stub — replace problematic services during testing.
- Record Set — in-memory representation of tabular data.
- Mapper — set up communication between two independent objects.
- Layer Supertype — supertype for all types in a layer.
- Separated Interface — interface defined in a separate package from impl.
- Registry — well-known object for finding common objects/services.
- Value Object (PoEAA) — small immutable object compared by value (money/date-range). (NOTE: v1 covers Value Object in DDD c-04 #value-object → dedup.)
- **Money** (v1 c-05 #money)
- **Special Case** (v1 c-05 #special-case)
- Plugin — link classes at configuration time, not compile time.
