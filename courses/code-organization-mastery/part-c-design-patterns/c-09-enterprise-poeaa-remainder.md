---
title: "Enterprise Patterns — The Rest of the PoEAA Catalog"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-09"
summary: "Fowler's PoEAA as a dictionary — the 38 enterprise patterns not already taught in c-04/c-05, spanning Domain Logic, O/R mapping, Web Presentation, Distribution, Offline Concurrency, Session State, and Base, each matched to the force it absorbs with real ORM and web-framework exemplars."
---

[← Prev: GoF Variants & Lesser-Known Patterns](c-08-gof-variants-and-lesser-known.md) · **C · Design Patterns → Enterprise Patterns (PoEAA Remainder)** · [Next: Enterprise Integration Patterns →](c-10-enterprise-integration-patterns.md)

# 🏛️ Enterprise Patterns — The Rest of the PoEAA Catalog

Martin Fowler's *Patterns of Enterprise Application Architecture* (2002) names ~51 moves. v1 [c-05](c-05-enterprise-patterns.md) already taught the famous 11, and [c-04](c-04-ddd-tactical-patterns.md) owns Repository & Value Object — so this chapter mops up the **other 38**: the long tail nobody prints on a poster but every ORM quietly implements. It's a **dictionary** — come to look one up (intent, when-to-reach, pattern-DNA, pitfall), then jump to a case for the full worked version. Only three entries get code (**Query Object**, **Layer Supertype**, **Front Controller vs Page Controller**); the rest are one dense card each. 🏛️

**Already covered — cross-linked, not repeated:** [Service Layer](c-05-enterprise-patterns.md#service-layer), [Data Transfer Object](c-05-enterprise-patterns.md#dto), [Unit of Work](c-05-enterprise-patterns.md#unit-of-work), [Data Mapper](c-05-enterprise-patterns.md#data-mapper), [Active Record](c-05-enterprise-patterns.md#active-record), [Table Data Gateway](c-05-enterprise-patterns.md#table-data-gateway), [Row Data Gateway](c-05-enterprise-patterns.md#row-data-gateway), [Identity Map](c-05-enterprise-patterns.md#identity-map), [Lazy Load](c-05-enterprise-patterns.md#lazy-load), [Money](c-05-enterprise-patterns.md#money), [Special Case](c-05-enterprise-patterns.md#special-case) (all c-05); [Repository](c-04-ddd-tactical-patterns.md#repository), [Value Object](c-04-ddd-tactical-patterns.md#value-object) (c-04).

---

**🧠 Domain Logic — where the business rules live.** Three rival ways to organize the logic behind a request. Pick by how rich and interwoven the rules are.

## Transaction Script
🎯 **Organize business logic as one straight-line procedure per request/action.** Reach for it on simple, CRUD-ish or reporting logic with few rules; avoid once rules multiply and scripts start copy-pasting each other. **DNA:** a service method over a [Table Data Gateway](c-05-enterprise-patterns.md#table-data-gateway). *Looks like:* `PlaceOrderScript.Run(cmd)`. **Pitfall:** duplicated logic as complexity grows. **See:** [Domain Model](#domain-model).

## Domain Model
🎯 **An object graph where behavior *and* data live together on rich domain objects.** Reach for it when rules are complex and interwoven; avoid for thin CRUD (overkill). **DNA:** Entities + [Value Objects](c-04-ddd-tactical-patterns.md#value-object) + [Domain Services](c-04-ddd-tactical-patterns.md#domain-service), persisted via [Data Mapper](c-05-enterprise-patterns.md#data-mapper). *Looks like:* `order.AddLine(item, qty)`. **Pitfall:** an anemic model (all getters/setters, no behavior). **See:** [c-04 · DDD Tactical Patterns](c-04-ddd-tactical-patterns.md).

## Table Module
🎯 **One class handles the business logic for *all* rows of a table, working over a Record Set.** Reach for it in tabular, DataSet-style apps (classic .NET); avoid when each instance needs distinct behavior. **DNA:** a class wrapping a [Record Set](#record-set). *Looks like:* `OrdersModule.CalcTax(orders)`. **Pitfall:** confused with Domain Model — Table Module has one instance per *table*, not per *row*. **See:** [Domain Model](#domain-model).

---

**🗃️ Object-Relational Structural — how objects map to tables.** The mechanics of turning a graph of objects into rows and foreign keys. Your ORM implements almost all of these for you; the value is *recognizing* them.

## Identity Field
🎯 **Store the database primary key as a field on the in-memory object** so you can round-trip it to its row. Present in every mapped object; the choice is natural vs surrogate key. **DNA:** the anchor for [Identity Map](c-05-enterprise-patterns.md#identity-map) & [Data Mapper](c-05-enterprise-patterns.md#data-mapper). *Looks like:* `public Guid Id { get; }` (EF Core `Id`, Hibernate `@Id`). **Pitfall:** leaking a DB surrogate into domain identity. **See:** [Layer Supertype](#layer-supertype).

## Foreign Key Mapping
🎯 **Map an object reference to a foreign-key column** so associations survive persistence. Use for one-to-many / many-to-one links; a join table handles many-to-many. **DNA:** Identity Field on both ends. *Looks like:* EF Core navigation + `CustomerId`, Hibernate `@ManyToOne`. **Pitfall:** N+1 loads — pair with [Lazy Load](c-05-enterprise-patterns.md#lazy-load) or fetch eagerly on purpose. **See:** [Association Table Mapping](#association-table-mapping).

## Association Table Mapping
🎯 **Represent a many-to-many association as its own join table of key pairs.** Use when both sides link to many; skip the extra table if the link itself carries data (make it an entity). **DNA:** two [Foreign Key Mappings](#foreign-key-mapping). *Looks like:* EF Core skip-navigation many-to-many, Hibernate `@JoinTable`. **Pitfall:** needing attributes on the link later → refactor to a full entity. **See:** [Foreign Key Mapping](#foreign-key-mapping).

## Dependent Mapping
🎯 **Let one class own the DB mapping for a child that has no life of its own** (loaded/saved only through its owner). Use for owned collections; avoid if the child is queried independently. **DNA:** the owner drives the child's [Data Mapper](c-05-enterprise-patterns.md#data-mapper). *Looks like:* EF Core `OwnsMany`, Hibernate `@ElementCollection`. **Pitfall:** sharing a dependent between two owners. **See:** [Embedded Value](#embedded-value).

## Embedded Value
🎯 **Flatten a small value object into columns of its owner's table** (no separate table). Use for Money, Address, DateRange; avoid when the value must be queried standalone. **DNA:** a [Value Object](c-04-ddd-tactical-patterns.md#value-object) mapped inline. *Looks like:* EF Core `OwnsOne`, Hibernate `@Embeddable`. **Pitfall:** column-name collisions across two embedded values. **See:** [Serialized LOB](#serialized-lob).

## Serialized LOB
🎯 **Persist an object graph as a single serialized blob** (JSON/XML/binary) in one large column. Use for rarely-queried sub-graphs; avoid when you must filter or sort by inner fields. **DNA:** one column + a converter. *Looks like:* EF Core `HasConversion`→JSON, Postgres `jsonb`. **Pitfall:** the blob becomes un-queryable and hostile to schema migration. **See:** [Embedded Value](#embedded-value).

## Single Table Inheritance
🎯 **Map a whole class hierarchy to one table** with a discriminator column and nullable columns for subtype fields. Use for shallow hierarchies with few subtype fields; avoid when subtypes diverge widely (sparse nulls). **DNA:** discriminator + [Inheritance Mappers](#inheritance-mappers). *Looks like:* EF Core **TPH** (default), Hibernate `SINGLE_TABLE`, Rails STI. **Pitfall:** a swamp of nullable columns. **See:** [Class Table Inheritance](#class-table-inheritance).

## Class Table Inheritance
🎯 **One table per class in the hierarchy, joined on a shared key.** Use when subtypes differ a lot and you value normalization; avoid if the join cost hurts. **DNA:** Identity Field shared across joined tables. *Looks like:* EF Core **TPT**, Hibernate `JOINED`. **Pitfall:** every load becomes a multi-join. **See:** [Concrete Table Inheritance](#concrete-table-inheritance).

## Concrete Table Inheritance
🎯 **One table per *concrete* class, each carrying all inherited columns** (no shared base table). Use when subtypes are queried independently; avoid when you query across the whole hierarchy (needs UNION). **DNA:** duplicated columns, no base table. *Looks like:* EF Core **TPC**, Hibernate `TABLE_PER_CLASS`. **Pitfall:** polymorphic queries and shared keys get awkward. **See:** [Class Table Inheritance](#class-table-inheritance).

## Inheritance Mappers
🎯 **A structure of mapper objects that hides *which* inheritance-mapping scheme you chose** from the rest of the code. Use to keep hierarchy-persistence logic in one place. **DNA:** a [Mapper](#mapper) per class coordinating with its parent's mapper. *Looks like:* an ORM's internal inheritance strategy (you rarely hand-write this). **Pitfall:** hand-rolling it instead of leaning on the ORM. **See:** the three inheritance entries above.

## Metadata Mapping
🎯 **Describe object↔table mapping as data/config, not hand-written code**, and let the ORM generate the plumbing. Use always with an ORM; hand-map only tiny edge cases. **DNA:** attributes or fluent config read at startup. *Looks like:* EF Core `OnModelCreating`/data annotations, Hibernate XML or annotations. **Pitfall:** metadata drifting from the real schema. **See:** [Query Object](#query-object).

---

**🔎 Query.** One first-class pattern for building queries as composable objects rather than string soup.

## Query Object
🎯 **Represent a query as a first-class, composable object** instead of scattering SQL/LINQ everywhere. Reach for it when queries are built up conditionally or reused across call sites; avoid for one-off trivial reads. **DNA:** built on [Metadata Mapping](#metadata-mapping); a close cousin of the [Specification](c-04-ddd-tactical-patterns.md#specification). *Exemplars:* Hibernate Criteria API, EF Core LINQ expression trees.

```csharp
// A Query Object encapsulates a query as a first-class, composable value.
public sealed class OrderQuery
{
    private readonly List<Expression<Func<Order, bool>>> _criteria = new();

    public OrderQuery ForCustomer(CustomerId id) { _criteria.Add(o => o.CustomerId == id); return this; }
    public OrderQuery PlacedAfter(DateTime when) { _criteria.Add(o => o.PlacedAt > when);  return this; }
    public OrderQuery OverAmount(decimal min)    { _criteria.Add(o => o.Total >= min);      return this; }

    public IQueryable<Order> ApplyTo(IQueryable<Order> source) =>
        _criteria.Aggregate(source, (q, c) => q.Where(c)); // fold predicates onto the ORM query
}

// The repository stays ignorant of the specific filter combination:
var query   = new OrderQuery().ForCustomer(id).PlacedAfter(cutoff).OverAmount(500m);
var results = query.ApplyTo(db.Orders).ToList();
```

**Pitfall:** re-implementing your ORM's query API for no gain — use it only where composition genuinely pays.

---

**🖥️ Web Presentation — turning requests into pages.** A controller decides, a view renders. The choices below are *which controller topology* crossed with *which view technique*.

## Model View Controller
🎯 **Split a UI into Model (state), View (render), and Controller (input handling)** so each varies independently. Reach for it for interactive UIs and web apps; the web "Model 2" flavor routes each request through a controller to a view. **DNA:** Controller + a Template/Transform View over a [Domain Model](#domain-model). *Looks like:* ASP.NET Core MVC, Spring MVC, Rails. **Pitfall:** fat controllers holding business logic — push it into the model.
> ⚠️ **Name clash:** this is Fowler's web-presentation (Model 2) MVC. The *architectural* MVC/MVP/MVVM family lives at [a-02 · Architectural Styles](../part-a-layering/a-02-architectural-styles-catalog.md).

## Page Controller
🎯 **One controller object per logical page or action.** Reach for it in simple sites where each page's behavior is distinct; avoid when shared concerns (auth, nav) must be applied uniformly. **DNA:** one handler → one Template View. *Looks like:* ASP.NET Web Forms code-behind, a Rails action, a single MVC action method. **Pitfall:** copy-pasted cross-cutting logic across pages → switch to Front Controller. **See:** [Front Controller](#front-controller).

## Front Controller
🎯 **Funnel every request through one central handler** that runs shared concerns once, then dispatches to a per-action command. Reach for it when many actions share auth/logging/routing; avoid for a two-page site. **DNA:** one dispatcher + a command per action + [Application Controller](#application-controller) for flow. *Exemplars:* Spring `DispatcherServlet`, ASP.NET Core middleware + routing.

```csharp
// Page Controller: ONE handler per page/action — simple, but shared concerns
// (auth, logging) get copy-pasted into every handler.
public sealed class OrderPageController
{
    public IResult Handle(HttpRequest req) { Authenticate(req); /* load + render order */ return Results.Ok(); }
}

// Front Controller: ONE central handler receives EVERY request, runs shared
// concerns once, then dispatches to the right command.
public sealed class FrontController
{
    private readonly IReadOnlyDictionary<string, ICommand> _commands;
    public IResult Handle(HttpRequest req)
    {
        Authenticate(req);                        // shared concern, written ONCE
        return _commands[req.Path].Execute(req);  // dispatch to a per-action command
    }
}
```

**Pitfall:** the dispatcher swelling into a god-object — keep per-action logic inside the commands.

## Template View
🎯 **Render a page by embedding markers in the target markup** and filling them at request time. Reach for it for mostly-static pages with dynamic bits; keep heavy logic out of the template. **DNA:** a view engine over a view model. *Looks like:* Razor, JSP, Thymeleaf, ERB, Handlebars. **Pitfall:** scriptlet soup — logic leaking into the template. **See:** [Transform View](#transform-view).

## Transform View
🎯 **Render by *transforming* domain data element-by-element into output** rather than filling a page template. Reach for it for XML/format pipelines and multiple output shapes; avoid when designers must edit HTML directly. **DNA:** a transform function per element. *Looks like:* XSLT, a JSON serializer with per-type writers. **Pitfall:** hard for non-programmers to restyle. **See:** [Template View](#template-view).

## Two Step View
🎯 **Render in two passes: domain → logical page model, then logical → final HTML.** Reach for it when you need site-wide consistent theming or several output formats; avoid for a single simple skin. **DNA:** an intermediate presentation model between data and a Template/Transform View. *Looks like:* a logical "screen" model themed at the end; CMS theming. **Pitfall:** over-engineering a single-theme site. **See:** [Template View](#template-view).

## Application Controller
🎯 **A dedicated object for screen-flow and navigation logic** — what page comes next and which action is legal now. Reach for it for wizards and state-driven UIs; avoid when the flow is trivial. **DNA:** a state machine feeding a Front/Page Controller. *Looks like:* Spring Web Flow, a checkout-wizard controller. **Pitfall:** flow logic smeared across page controllers instead of centralized. **See:** [Front Controller](#front-controller).

---

**📡 Distribution — talking across a process boundary.** Network calls are expensive and chatty; coarsen the interface.

## Remote Facade
🎯 **Put a coarse-grained facade over fine-grained domain objects** so remote callers make one chunky call instead of many chatty ones. Reach for it at process/network boundaries; avoid in-process (needless indirection). **DNA:** a facade returning [DTOs](c-05-enterprise-patterns.md#dto). *Looks like:* a gRPC/WCF service, an EJB Session Bean, a BFF endpoint. **Pitfall:** leaking domain objects across the wire. **See:** [Service Layer](c-05-enterprise-patterns.md#service-layer).

---

**🔒 Offline Concurrency — safe edits across many requests.** A *business* transaction spans several *system* transactions; these stop two users from clobbering each other's work.

## Optimistic Offline Lock
🎯 **Detect conflicts at commit time via a version stamp** — let concurrent edits proceed, reject the loser. Reach for it when conflicts are rare; avoid when they're frequent (constant retries). **DNA:** a version column checked on update. *Looks like:* EF Core `[Timestamp]`/rowversion, Hibernate `@Version`. **Pitfall:** forgetting to surface the conflict to the user. **See:** [Pessimistic Offline Lock](#pessimistic-offline-lock).

## Pessimistic Offline Lock
🎯 **Prevent conflicts by acquiring an exclusive lock before editing.** Reach for it when conflicts are likely or costly to redo; avoid when it kills concurrency or risks deadlock. **DNA:** a lock table or `SELECT … FOR UPDATE`. *Looks like:* explicit row locks, a lock-manager table. **Pitfall:** forgotten locks → stuck records; needs timeouts. **See:** [Optimistic Offline Lock](#optimistic-offline-lock).

## Coarse-Grained Lock
🎯 **Lock a whole group of related objects with a single lock** (usually on the aggregate root). Reach for it to keep an aggregate consistent under offline edits; avoid if fine-grained concurrency matters. **DNA:** a shared version/lock on the [Aggregate](c-04-ddd-tactical-patterns.md#aggregate) root. *Looks like:* one rowversion on the root guarding all its children. **Pitfall:** locking too much → contention. **See:** [Optimistic Offline Lock](#optimistic-offline-lock).

## Implicit Lock
🎯 **Let framework/base code acquire locks automatically** so application developers can't forget. Reach for it to make locking foolproof; avoid when you need per-case control. **DNA:** locking wired into a [Layer Supertype](#layer-supertype) or interceptor. *Looks like:* an ORM interceptor stamping versions on save. **Pitfall:** hidden locking causing surprising contention. **See:** [Layer Supertype](#layer-supertype).

---

**🎫 Session State — where to keep the half-finished conversation.** Three places to stash per-user state between requests, each trading scalability against simplicity.

## Client Session State
🎯 **Keep session data on the client** between requests. Reach for it for maximum server scalability/statelessness; avoid for large or sensitive/tamperable state. **DNA:** serialized state carried in the round-trip. *Looks like:* cookies, hidden form fields, a signed JWT, browser `localStorage`. **Pitfall:** trusting client data — you must sign/validate it. **See:** [Server Session State](#server-session-state).

## Server Session State
🎯 **Keep session data in the server's memory**, keyed by a session id. Reach for it for simplicity and rich objects; avoid when scaling out without sticky sessions. **DNA:** an in-process store + an id cookie. *Looks like:* `HttpSession`, in-memory `ISession` behind a sticky load balancer. **Pitfall:** breaks under horizontal scaling or node loss. **See:** [Database Session State](#database-session-state).

## Database Session State
🎯 **Persist session data to a shared store** so any node can serve any request. Reach for it for scale-out and failover; avoid the extra I/O for tiny state. **DNA:** a session table or cache keyed by id. *Looks like:* ASP.NET Core distributed cache (SQL/Redis), a `sessions` table. **Pitfall:** store latency on every request; needs eviction. **See:** [Client Session State](#client-session-state).

---

**🧱 Base Patterns — the primitives everything else is built from.** Small, foundational moves that recur throughout the catalog.

## Gateway
🎯 **Wrap access to an external system or resource behind a simple, domain-friendly interface.** Reach for it to isolate third-party/API/hardware quirks and make them mockable; avoid needless wrapping of stable in-process code. **DNA:** an interface + adapter; specialized as [Table Data Gateway](c-05-enterprise-patterns.md#table-data-gateway) / [Row Data Gateway](c-05-enterprise-patterns.md#row-data-gateway). *Looks like:* `IPaymentGateway` over Stripe. **Pitfall:** a leaky wrapper that re-exposes the vendor's types.
> ⚠️ **Name clash:** PoEAA **Gateway** ([#gateway](#gateway), here) ≠ EIP [Messaging Gateway](c-10-enterprise-integration-patterns.md#messaging-gateway) ≠ cloud [API Gateway](c-11-cloud-and-distributed.md#api-gateway) ≠ the role-name [d-02 · Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway).

## Service Stub
🎯 **Replace a real external service with a controllable stand-in** for testing/dev. Reach for it when the real dependency is slow, costly, or unreliable in tests; avoid when a real integration test is the point. **DNA:** an alternate [Gateway](#gateway) implementation. *Looks like:* WireMock, an in-memory fake, a canned-response test double. **Pitfall:** the stub drifting from real service behavior. **See:** [Gateway](#gateway).

## Record Set
🎯 **An in-memory, tabular representation of query results** (rows & columns) that UI and logic bind to. Reach for it in tabular/data-grid apps; avoid inside a rich Domain Model (prefer objects). **DNA:** the data behind a [Table Module](#table-module). *Looks like:* ADO.NET `DataSet`/`DataTable`, a copied JDBC `ResultSet`. **Pitfall:** passing untyped rows deep into business logic. **See:** [Table Module](#table-module).

## Mapper
🎯 **An object that sets up communication between two subsystems that stay ignorant of each other.** Reach for it to decouple two modules that must not depend on one another; avoid when a direct call is fine. **DNA:** a mediator holding both sides; [Data Mapper](c-05-enterprise-patterns.md#data-mapper) is the object↔DB specialization. *Looks like:* AutoMapper, a hand-written translation object. **Pitfall:** the mapper becoming a dumping ground.
> ⚠️ **Name clash:** PoEAA **Mapper** ([#mapper](#mapper), here) ≠ EIP [Messaging Mapper](c-10-enterprise-integration-patterns.md#messaging-mapper) ≠ the persistence specialization [Data Mapper](c-05-enterprise-patterns.md#data-mapper) (linked as a sibling, not redefined).

## Layer Supertype
🎯 **A single base class per layer holding behavior common to all its types** (identity, equality, audit fields). Reach for it when every type in a layer shares plumbing; avoid forcing unrelated types under one base. **DNA:** an abstract base carrying shared state + hooks; anchor for [Identity Field](#identity-field) and [Implicit Lock](#implicit-lock). *Exemplars:* an `Entity`/`AggregateRoot` base, `DbContext`-tracked base entities.

```csharp
// Layer Supertype: one base per layer carrying behavior common to ALL its types.
// Here every persistent Entity shares its identity and identity-based equality.
public abstract class Entity<TId> : IEquatable<Entity<TId>>
    where TId : notnull
{
    public TId Id { get; protected init; } = default!;

    public bool Equals(Entity<TId>? other) =>
        other is not null && GetType() == other.GetType() && Id.Equals(other.Id);

    public override bool Equals(object? obj) => Equals(obj as Entity<TId>);
    public override int GetHashCode() => HashCode.Combine(GetType(), Id);
}

public sealed class Order : Entity<Guid> { /* ...only Order-specific state + behavior... */ }
```

**Pitfall:** a bloated base that accretes unrelated helpers — keep it to what *every* type truly shares.

## Separated Interface
🎯 **Define an interface in one package and its implementation in another** so callers depend only on the abstraction. Reach for it to invert a dependency across a boundary (ports & adapters); avoid for trivially co-located code. **DNA:** the Dependency Inversion Principle made physical. *Looks like:* a `Ports` assembly with `IEmailSender`, impl in `Infrastructure`. **Pitfall:** interface bloat / one-impl-forever ceremony. **See:** [a-03 · The Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md).

## Registry
🎯 **A well-known object others use to find shared services or objects** by name/key. Reach for it when threading a dependency everywhere is impractical; avoid it as a hidden global (prefer DI). **DNA:** a static/scoped lookup = Service Locator. *Looks like:* a service locator, `IServiceProvider` used directly, a config registry. **Pitfall:** hidden coupling and hard-to-test globals. **See:** [Plugin](#plugin).

## Plugin
🎯 **Choose an implementation at configuration time, not compile time**, and link it in dynamically. Reach for it when behavior must vary per deployment/customer; avoid when one impl suffices. **DNA:** a [Separated Interface](#separated-interface) resolved via config + a [Registry](#registry). *Looks like:* a DI-container binding, MEF, `IServiceProvider` factories, assembly plugins. **Pitfall:** config sprawl and runtime wiring errors. **See:** [Registry](#registry).

---

## 🎁 Takeaways
- PoEAA is a **map, not a mandate**: most O/R structural patterns are already implemented by your ORM — recognize them, don't hand-roll them.
- Pick domain-logic style by **rule richness**: Transaction Script (thin) → Table Module (tabular) → Domain Model (rich).
- Web presentation is a **controller topology** (Page vs Front) crossed with a **view technique** (Template vs Transform vs Two Step).
- Offline concurrency is about **business transactions spanning many system transactions** — reach for Optimistic first, Pessimistic when conflicts bite.
- Session state trades **scalability vs simplicity**: Client → Server → Database as you scale out.
- Mind the **name minefield**: Gateway, Mapper, and MVC mean different things in EIP, cloud, and role-name land — always link the right anchor.

[← Prev: GoF Variants & Lesser-Known Patterns](c-08-gof-variants-and-lesser-known.md) · **C · Design Patterns → Enterprise Patterns (PoEAA Remainder)** · [Next: Enterprise Integration Patterns →](c-10-enterprise-integration-patterns.md)
