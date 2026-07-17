---
title: "Enterprise Patterns (PoEAA)"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-05"
summary: "Eleven of Fowler's Patterns of Enterprise Application Architecture — the plumbing that moves your domain objects to and from the database — with the headline Data Mapper vs Active Record decision and how ORMs really track changes."
---

[← Prev: DDD Tactical Patterns](c-04-ddd-tactical-patterns.md) · **C · Design Patterns → Enterprise Patterns (PoEAA)** · [Next: Messaging & Concurrency Patterns →](c-06-messaging-and-concurrency.md)

# 🏦 Enterprise Patterns (PoEAA)

If [c-04](c-04-ddd-tactical-patterns.md) was about *modeling the business floors* of the software city 🏙️, this lesson is about the **back office and the basement plumbing** — how the crown-jewel domain objects on the upper floors actually get **saved to, and loaded from, the database** in the basement without dragging SQL up into the penthouse. 🚰

These are Martin Fowler's **Patterns of Enterprise Application Architecture** (**PoEAA**, 2002) — the vocabulary every ORM, every "service layer," and every "DTO" in your codebase is quietly built from. (Fowler keeps the whole catalog online at [martinfowler.com/eaaCatalog](https://martinfowler.com/eaaCatalog/).) We cover eleven of them, and two ideas do most of the heavy lifting:

- ♟️ **Data Mapper vs Active Record** — *the* persistence-strategy fork in the road. Get this one right and half your architecture arguments evaporate.
- 🔗 **Unit of Work + Identity Map** — the two patterns that, together, *are* the engine inside every ORM's change tracker.

In [7-Lens](../00-start-here/00-03-the-decomposition-method.md) terms most of these live at **Lens 3** (layers — keeping the domain floor away from the DB basement) and **Lens 2** (the *persistence-strategy* axis of change). Each entry follows the catalog template: **TL;DR → when/when-not → structure → a traceable example → related patterns → pitfalls → real-world exemplars → cross-refs.** C# leads; Rust shows up where it teaches something (Money, Lazy Load). Let's tour the back office. 🧾

## How to choose a persistence strategy

Before the entries, the map before the territory. 🗺️ Nine of these eleven are about *moving objects to and from storage*, and they sit on a spectrum from "the object saves itself" to "a whole separate layer does the mapping":

| Your situation | Reach for | Why |
| --- | --- | --- |
| Simple domain, ~1:1 with tables, speed beats purity | **[Active Record](#active-record)** | the object carries its own CRUD — least ceremony |
| You just want a thin OO wrapper over table/row SQL, ~no domain logic | **[Table](#table-data-gateway)** / **[Row Data Gateway](#row-data-gateway)** | isolates SQL without pretending to be a domain |
| Rich domain that must stay database-*ignorant* (DDD) | **[Data Mapper](#data-mapper)** (usually via an ORM) | domain purity + testability |
| Many writes in one business transaction must commit atomically | **[Unit of Work](#unit-of-work)** | one transaction, all tracked changes |
| The same record could be loaded many times per transaction | **[Identity Map](#identity-map)** | one in-memory instance per identity |
| An object graph is expensive and you may not need all of it | **[Lazy Load](#lazy-load)** | defer the fetch until first access |

> 🧠 The last three — **Unit of Work, Identity Map, Lazy Load** — rarely stand alone. They *ride along* inside a Data Mapper / ORM. The two that remain — **[Service Layer](#service-layer)** and **[DTO](#dto)** — aren't about storage at all; they're about **boundaries**: the front door of the application and the shipping container that crosses it. 📦

---

## Service Layer

**TL;DR** 🛎️ The **reception desk for the whole Application floor** — a thin layer of services whose methods *are* your use cases, each one owning a transaction and coordinating the domain, gateways, and repositories to fulfill it.

**✅ When to use:** multiple clients (web, CLI, a queue consumer) need **one coordinated, transactional API** over the domain; you want a single place that says "these are the operations this app supports." **🚫 When NOT:** when it degrades to a **thin pass-through** that just forwards to a repository (it earns nothing), or bloats into a **fat transaction-script god** that swallows all the business rules the domain should own.

**Structure:** one service class per capability; each public method = one use case; the method opens/commits the [Unit of Work](#unit-of-work) and delegates *rules* to the domain, *I/O* to ports.

Here's a service method as the transactional boundary for "place an order" — notice it *coordinates* but doesn't *compute the rules*:

```csharp
// APPLICATION floor — a Service Layer method = one use case, owning the transaction boundary.
public sealed class OrderService(IOrderRepository orders, IPaymentGateway payments, IUnitOfWork uow)
{
    public async Task<Receipt> PlaceOrderAsync(PlaceOrderCommand cmd, CancellationToken ct)
    {
        var order   = Order.Place(cmd.CustomerId, cmd.Lines);          // the DOMAIN does the rules
        var payment = await payments.ChargeAsync(order.Total, cmd.CustomerId, ct);  // out through a port
        order.MarkPaid(payment.ConfirmationId);
        await orders.AddAsync(order, ct);
        await uow.CommitAsync(ct);       // one atomic boundary for the entire use case
        return Receipt.For(order);
    }
}
```

**Takeaway:** the service knows the *steps* of the use case and the *transaction*; the domain knows the *rules*. That division is the whole point.

**Pattern-DNA / related:** this is the classic **Application-layer boundary**; its role name is **Service / Coordinator** ([d-01 #coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator)). It almost always wraps a [Unit of Work](#unit-of-work) and returns [DTOs](#dto), not entities.

**Pitfalls & smells:** 🐌 *anemic pass-through* (delete it and inline the repo call — nothing lost); 🐘 *fat service* that becomes a 2,000-line transaction script with the domain hollowed out beneath it.

**Real-world exemplars:** [gitlab-org/gitlab](https://gitlab.com/gitlab-org/gitlab) (its "Service Objects" convention) · [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) (application services per bounded context).

**Cross-refs:** the Application floor is [Part A · a-01](../part-a-layering/a-01-from-requirements-to-layers.md); role name in [d-01 #coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md) (responsibilities & role names). Worked end-to-end in [e-02](../part-e-combinations/e-02-case-order-checkout.md).

---

## DTO

**TL;DR** 📦 A **Data Transfer Object** is a shipping container for data crossing a boundary — flat, serializable, **behavior-free**. Its only job is to move a batch of fields in one trip so you don't make a dozen chatty fine-grained calls.

**✅ When to use:** crossing a **process or layer boundary** (an API response, a message payload, a view model) where fine-grained round-trips are costly, or where the wire shape must differ from the domain shape. **🚫 When NOT:** as your **domain model** (that gives you an anemic, behavior-less domain), and never **leak entities across the boundary** in a DTO's place — that couples every client to your schema.

**Structure:** a flat bag of primitives/records; a **Mapper** converts entity → DTO (and back).

```csharp
// A DTO is a flat, serializable bag — data only, no behavior, no invariants.
public sealed record OrderDto(string Id, string CustomerName, decimal Total, string Currency,
                              IReadOnlyList<LineDto> Lines);
public sealed record LineDto(string Sku, int Qty, decimal UnitPrice);

// A Mapper flattens the rich domain Entity into the wire-shaped DTO (by hand here; AutoMapper automates it).
public static class OrderMapper
{
    public static OrderDto ToDto(Order order) => new(
        order.Id.Value,
        order.Customer.Name,                       // flattened — the boundary doesn't want the Customer graph
        order.Total.Amount, order.Total.Currency,  // Money unpacked into wire-friendly primitives
        order.Lines.Select(l => new LineDto(l.Sku, l.Qty, l.UnitPrice.Amount)).ToList());
}
```

**Takeaway:** the `Order` **entity** enforces invariants and behavior; the `OrderDto` is **inert data**. That contrast — behavior-and-identity vs data-only — is exactly the [value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity) distinction, seen from the boundary.

**Pattern-DNA / related:** the converter is a **Mapper** ([d-04 #mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper)); DTOs are the natural *output* of a [Service Layer](#service-layer) and the *read shape* in CQRS.

**Pitfalls & smells:** 🎭 DTO-as-domain-model (all data, no rules); 🕳️ leaking [entities](c-04-ddd-tactical-patterns.md#entity) straight onto the wire, so a schema change breaks every consumer.

**Real-world exemplars:** [eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) (ViewModels / BFF aggregation) · [AutoMapper](https://github.com/AutoMapper/AutoMapper) (maps entities ↔ DTOs).

**Cross-refs:** the Mapper role ([d-04 #mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper)); contrast with [Value Object](c-04-ddd-tactical-patterns.md#value-object) and [Entity](c-04-ddd-tactical-patterns.md#entity); [value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity).

---

## Unit of Work

**TL;DR** 📋 A moving crew that **writes down every box it touched** and moves them all in **one trip**: it tracks the objects a business transaction changed and commits them **atomically**, resolving concurrency along the way.

**✅ When to use:** many inserts/updates/deletes in one business transaction must **commit as a single atomic batch** (and you want change-tracking rather than manual `SQL` bookkeeping). **🚫 When NOT:** a Unit of Work that **spans too much work** invites lock contention and memory bloat; and **never share one across threads** — it's a per-transaction scratchpad.

**Structure:** registers objects as *new / dirty / removed*; `Commit()` flushes all of them inside one DB transaction.

You rarely hand-write this, because **an ORM's context *is* a Unit of Work**. Here's the concept, then the reality:

```csharp
// The pattern: track what changed, commit it all in ONE transaction.
public interface IUnitOfWork
{
    void RegisterNew(object entity);
    void RegisterDirty(object entity);
    void RegisterRemoved(object entity);
    Task CommitAsync(CancellationToken ct);     // flush every tracked change atomically
}

// The reality: EF Core's DbContext IS a Unit of Work — you never call the methods above by hand.
await using var db = new ShopDbContext();
var order = await db.Orders.FindAsync(orderId);   // loaded -> now tracked
order.MarkShipped();                              // mutation auto-detected as "Modified"
db.Orders.Add(newOrder);                          // staged as "Added"
await db.SaveChangesAsync(ct);                    // UoW commit: one UPDATE + one INSERT, one transaction
```

**Takeaway:** you *mutate objects*; the Unit of Work figures out the minimal set of writes and commits them together. `SaveChanges` / `flush` is the "move all the boxes now" button.

**Pattern-DNA / related:** the change-tracking half of an ORM. Its partner is the [Identity Map](#identity-map) (which guarantees *one* instance per record so tracking is coherent) — together they're the [ORM tie](#identity-map) called out below. Role name: [Unit-of-Work](../part-d-lingo-concepts/d-03-data-and-state.md#unit-of-work).

**Pitfalls & smells:** ⏳ a too-long-lived UoW (unbounded tracked set → memory + lock contention); 🧵 sharing one across threads (it's not thread-safe).

**Real-world exemplars:** [dotnet/efcore](https://github.com/dotnet/efcore) (`DbContext`) · [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (`Session`) · [doctrine/orm](https://github.com/doctrine/orm) (`UnitOfWork`). Authoritative reference: [martinfowler.com/eaaCatalog/unitOfWork.html](https://martinfowler.com/eaaCatalog/unitOfWork.html).

**Cross-refs:** partners with [Identity Map](#identity-map); wrapped by a [Service Layer](#service-layer); usually implemented by a [Data Mapper](#data-mapper)/ORM.

---

## Data Mapper

**TL;DR** 🈳 A **bilingual translator** between the object world and the table world — a separate mapper layer moves data both ways, and **neither the domain object nor the database learns the other's language**.

**✅ When to use:** a **rich domain** that must stay **completely database-ignorant** (the DDD default) — no SQL, no ORM attributes, no persistence base class polluting your business rules. **🚫 When NOT:** trivial CRUD where the mapping ceremony buys nothing over letting the object save itself.

**Structure:** the domain object is a plain object; a distinct **Mapper** (or ORM) reads rows into it and writes it back out.

```csharp
// DOMAIN: a plain object that knows NOTHING about the database — no SQL, no attributes, no base class.
public sealed class Customer
{
    public CustomerId Id { get; }
    public string Name { get; private set; }
    public Money CreditLimit { get; private set; }
    public void Rename(string name) => Name = name;      // pure behavior — no persistence in sight
}

// INFRASTRUCTURE: a separate Mapper moves data between Customer and the `customers` table.
public sealed class CustomerMapper(IDbConnection db)
{
    public Customer? Find(CustomerId id) { /* SELECT ... FROM customers WHERE id=@id  ->  new Customer(...) */ }
    public void Insert(Customer c)       { /* INSERT INTO customers (...) VALUES (...) */ }
    public void Update(Customer c)       { /* UPDATE customers SET ... WHERE id=@id */ }
}
```

**Takeaway:** `Customer` is unit-testable in total isolation — no database, no mocks — because *only the mapper* touches SQL. That purity is the entire reason the pattern exists.

**Pattern-DNA / related:** the foundation of every heavyweight ORM; pairs with [Unit of Work](#unit-of-work) + [Identity Map](#identity-map) + [Lazy Load](#lazy-load). A [Repository](c-04-ddd-tactical-patterns.md#repository) usually sits *on top of* a Data Mapper, giving the domain a collection-like facade. **The decision of Data Mapper vs [Active Record](#active-record) is spelled out in the next entry.** ⚔️

**Pitfalls & smells:** 🕳️ leaking DB schema/types (nullable columns, generated ids, `IQueryable`) up into the domain object — that quietly defeats the independence the pattern buys you.

**Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) · [dotnet/efcore](https://github.com/dotnet/efcore) · [doctrine/orm](https://github.com/doctrine/orm). Authoritative reference: [martinfowler.com/eaaCatalog/dataMapper.html](https://martinfowler.com/eaaCatalog/dataMapper.html).

**Cross-refs:** the fork vs [Active Record](#active-record); rides with [Unit of Work](#unit-of-work) / [Identity Map](#identity-map) / [Lazy Load](#lazy-load); serves [Lens 3](../00-start-here/00-03-the-decomposition-method.md) (keep the domain off the DB floor).

---

## Active Record

**TL;DR** 🚗 A **self-driving row**: the object *is* a table row and knows how to `Save()`, `Find()`, and `Delete()` itself — persistence and (some) domain logic bundled into one class.

**✅ When to use:** a **simple domain that maps ~1:1 to tables**, where directness and rapid development beat layering (CRUD apps, admin panels, most Rails/Laravel apps). **🚫 When NOT:** a **rich domain** — Active Record welds business rules to the schema, breeds fat models, and makes unit-testing hard because every object drags a database with it.

**Structure:** object = row columns + `Save()/Find()/Delete()` + a little domain behavior, typically via a persistence base class.

```csharp
// The object IS the row: it holds the columns AND knows how to persist itself.
public sealed class User : ActiveRecord<User>
{
    public int Id { get; set; }
    public string Email { get; set; } = "";
    public bool IsActive { get; set; }

    public void Deactivate() => IsActive = false;   // a little domain logic lives right here on the row

    // Save()/Delete() (instance) and Find(id)/Where(...) (static) are inherited from the base.
}

// Usage reads like the table talks back:
var user = User.Find(42);
user.Deactivate();
user.Save();                                        // the object writes its own UPDATE
```

**Takeaway:** wonderfully direct for simple data — and the coupling is *invisible until it hurts*, which is exactly when your domain has grown rich enough to want a [Data Mapper](#data-mapper).

**⚔️ The big decision — Data Mapper vs Active Record.** This is the persistence fork every project faces. Same job (objects ↔ tables), opposite philosophies:

| | **Active Record** | **Data Mapper** |
| --- | --- | --- |
| Where persistence lives | *inside* the object (`user.Save()`) | in a *separate* mapper layer |
| Domain purity | coupled to the schema | database-*ignorant* (pure) |
| Best for | simple, ~1:1 CRUD; rapid dev | rich domains, DDD, high testability |
| Unit-testing the domain | needs a DB (or heavy mocks) | trivial — the domain has no DB |
| ORM archetypes | **Rails `ActiveRecord::Base`, Laravel Eloquent** | **EF Core, Hibernate, Doctrine** (Data Mapper-*ish*) |

> 🧭 Rule of thumb: **start Active Record** for a thin CRUD app; **reach for Data Mapper** the moment your domain has real invariants you want to test without a database. Note EF Core & Hibernate are "Data Mapper-*ish*" — their entities aren't 100% persistence-ignorant (navigation properties, change-tracking hooks), but the *shape* is Data Mapper: a separate context/session does the mapping.

**Pitfalls & smells:** 🐘 fat models mixing persistence with rich business rules; 🧪 "can't test without spinning up a database."

**Real-world exemplars:** [rails/rails](https://github.com/rails/rails) (`ActiveRecord::Base` — the canonical implementation) · [gitlab-org/gitlab](https://gitlab.com/gitlab-org/gitlab) (models atop Rails AR). Authoritative reference: [martinfowler.com/eaaCatalog/activeRecord.html](https://martinfowler.com/eaaCatalog/activeRecord.html).

**Cross-refs:** the fork vs [Data Mapper](#data-mapper); its thinner, logic-free cousin is [Row Data Gateway](#row-data-gateway); serves [Lens 2](../00-start-here/00-03-the-decomposition-method.md) (the persistence-strategy axis).

---

## Table Data Gateway

**TL;DR** 🗄️ **One clerk per filing cabinet**: a single object that holds *all* the SQL for *one table*, exposing table-level `find`/`insert`/`update`/`delete` and returning plain records.

**✅ When to use:** you want a thin, object-oriented **wrapper over table CRUD** — isolating SQL from the rest of the code — without pretending to be a domain model; pairs naturally with a [Table Module](https://martinfowler.com/eaaCatalog/tableModule.html) or [DTO](#dto)-based read path. **🚫 When NOT:** as a home for domain logic — it must stay a thin data-access surface.

**Structure:** *one instance for the whole table*; methods take/return simple records or DTOs.

```csharp
// One gateway instance serves the WHOLE table; methods are table-level CRUD returning plain records.
public sealed class PersonGateway(IDbConnection db)
{
    public PersonRecord? FindById(int id)      { /* SELECT * FROM person WHERE id=@id */ }
    public IEnumerable<PersonRecord> FindAll() { /* SELECT * FROM person */ }
    public int Insert(string name, int age)    { /* INSERT INTO person (...) VALUES (...); return new id */ }
    public void Update(int id, string name)    { /* UPDATE person SET name=@name WHERE id=@id */ }
}

public sealed record PersonRecord(int Id, string Name, int Age);   // inert data, no behavior
```

**Takeaway:** all the SQL for `person` lives in exactly one place, and callers deal in plain records — no ORM, no magic.

**Pattern-DNA / related:** wears the **Gateway** role name ([d-02 #gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)); contrast its per-row sibling, [Row Data Gateway](#row-data-gateway).

**Pitfalls & smells:** ⚠️ business logic creeping into the gateway (it should stay data-access only).

**Real-world exemplars:** [laminas/laminas-db](https://github.com/laminas/laminas-db) (`TableGateway`) · [docs: Table Gateways](https://docs.laminas.dev/laminas-db/table-gateway/). Authoritative reference: [martinfowler.com/eaaCatalog/tableDataGateway.html](https://martinfowler.com/eaaCatalog/tableDataGateway.html).

**Cross-refs:** per-row cousin [Row Data Gateway](#row-data-gateway); Gateway role ([d-02 #gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)); lighter alternative to a [Data Mapper](#data-mapper).

---

## Row Data Gateway

**TL;DR** 📁 **One clerk per folder**: an object that represents a *single row*, holds that row's columns, and can persist just itself — with **no domain logic whatsoever**.

**✅ When to use:** you want an object-oriented handle to **one row's persistence** (`insert`/`update`/`delete`) while keeping business rules elsewhere. **🚫 When NOT:** the instant you add domain behavior — because that turns it into an [Active Record](#active-record).

**Structure:** one instance per row; a separate *finder* loads rows into these objects.

```csharp
// One instance per ROW: it holds that row's columns and persists just itself — but has NO domain logic.
public sealed class PersonRow(IDbConnection db)
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public int Age { get; set; }

    public void Insert() { /* INSERT this row */ }
    public void Update() { /* UPDATE this row WHERE id=Id */ }
    public void Delete() { /* DELETE this row WHERE id=Id */ }
}
// A finder loads rows into PersonRow objects. Add a business method like Promote()? Congratulations —
// you just built an Active Record. That one added method is the ENTIRE difference between the two.
```

**Takeaway:** Row Data Gateway is Active Record **minus the domain logic**. Keeping that line bright is the whole discipline of the pattern.

**Pattern-DNA / related:** the per-row form of the **Gateway** role ([d-02 #gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)); one behavior-method away from [Active Record](#active-record).

**Pitfalls & smells:** 🎭 adding domain behavior to the row (silent drift into Active Record).

**Real-world exemplars:** [laminas/laminas-db](https://github.com/laminas/laminas-db) (`RowGateway`) · [docs: Row Gateways](https://docs.laminas.dev/laminas-db/row-gateway/). Authoritative reference: [martinfowler.com/eaaCatalog/rowDataGateway.html](https://martinfowler.com/eaaCatalog/rowDataGateway.html).

**Cross-refs:** table-scoped sibling [Table Data Gateway](#table-data-gateway); the line to [Active Record](#active-record).

---

## Identity Map

**TL;DR** 🎫 A **coat-check for loaded objects**: the same ticket (identity) always returns the same coat (instance). Load a record twice in one transaction and you get the *very same object*, not two copies.

**✅ When to use:** within one transaction, the same record could otherwise be **loaded multiple times** — the map dedupes it, saving reads and preventing two divergent in-memory copies of one row. **🚫 When NOT:** as a long-lived cache — a map that outlives its transaction grows unbounded and starts serving **stale** objects.

**Structure:** a `Dictionary<Id, Entity>` consulted *before* every load.

```csharp
// Load-once-per-transaction: the map guarantees ONE in-memory instance per identity.
public sealed class IdentityMap<T> where T : class
{
    private readonly Dictionary<object, T> _loaded = new();

    public T GetOrAdd(object id, Func<T> load) =>
        _loaded.TryGetValue(id, out var existing) ? existing            // same id -> same object
                                                  : _loaded[id] = load();
}
```

**🔗 The ORM tie (the other half of Unit of Work).** This tiny map is exactly what an ORM's change tracker *is*: **EF Core's change tracker** and **Hibernate's first-level cache** are Identity Maps — load `customer 42` twice within one `DbContext`/`Session` and you get the *same instance*. That identity guarantee is *why* the [Unit of Work](#unit-of-work) can track changes coherently: there's only ever one object per row to mark dirty. **Identity Map + Unit of Work = the engine inside every ORM's `DbContext`/`Session`.** ⚙️

**Pitfalls & smells:** 💾 an unbounded, long-lived map (memory leak); 🥫 serving stale objects after the transaction should have ended.

**Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (first-level cache) · [dotnet/efcore](https://github.com/dotnet/efcore) (change tracker). Authoritative reference: [martinfowler.com/eaaCatalog/identityMap.html](https://martinfowler.com/eaaCatalog/identityMap.html).

**Cross-refs:** partners with [Unit of Work](#unit-of-work); lives inside a [Data Mapper](#data-mapper)/ORM.

---

## Lazy Load

**TL;DR** 🍰 **Order dessert only when asked**: an object that doesn't hold all its data up front but knows how to **fetch it on first access** — deferring (or entirely avoiding) an expensive load.

**✅ When to use:** eagerly loading a whole object graph would be wasteful and you often don't need the far edges of it (a customer's full order history, an order's line items). **🚫 When NOT:** when it triggers **N+1 query storms** (lazily loading inside a loop), or when access happens **outside the session** (Hibernate's infamous `LazyInitializationException`).

**Structure:** four common flavors — *lazy initialization*, *virtual proxy*, *value holder*, *ghost*. Rust makes the value-holder shape especially clean with `OnceCell`/`Lazy`:

```rust
use std::cell::OnceCell;

// A "ghost" Order that doesn't load its (expensive) line items until someone actually asks for them.
struct Order {
    id: OrderId,
    lines: OnceCell<Vec<Line>>,   // OnceCell defers the fetch to first access, then caches it
    repo: LineRepo,
}

impl Order {
    fn lines(&self) -> &[Line] {
        // Hit the DB only on the FIRST call; every later call returns the cached vec.
        self.lines.get_or_init(|| self.repo.load_lines(self.id))
    }
}
```

**Takeaway:** the caller writes `order.lines()` and neither knows nor cares that the first call quietly hit the database. In C#, `Lazy<T>` (thread-safe) or an ORM's virtual proxy does the identical job.

**Pattern-DNA / related:** a Lazy Load is usually a **virtual [Proxy](c-02-structural.md#proxy)** — a stand-in that materializes the real thing on demand. It rides inside [Data Mapper](#data-mapper)/ORMs alongside the [Identity Map](#identity-map).

**Pitfalls & smells:** 💥 N+1 queries (measure your ORM's SQL!); ⛓️ access after the session/context is disposed.

**Real-world exemplars:** [hibernate/hibernate-orm](https://github.com/hibernate/hibernate-orm) (lazy proxies) · [dotnet/efcore](https://github.com/dotnet/efcore) (lazy-loading proxies). Authoritative reference: [martinfowler.com/eaaCatalog/lazyLoad.html](https://martinfowler.com/eaaCatalog/lazyLoad.html).

**Cross-refs:** implemented as a [Proxy](c-02-structural.md#proxy); coexists with [Identity Map](#identity-map) inside an ORM.

---

## Money

**TL;DR** 💸 **Never represent money as a `float`.** A Money value type bundles an **amount + a currency** and performs arithmetic and rounding *safely* — refusing to silently mix currencies or leak binary floating-point error into someone's bank balance.

**✅ When to use:** *always*, the moment a monetary amount appears in your model — prefer a Money type over a raw number every single time. **🚫 When NOT:** there's essentially no "when not" — but don't over-model it either; a value type with guarded arithmetic is enough.

**Structure:** `{ amount, currency }` + operators that guard the currency + an **explicit rounding** policy. C# first (decimal), then the Rust newtype (integer minor units — no float anywhere):

```csharp
// Money = amount + currency, with arithmetic that refuses to mix currencies and rounds explicitly.
public readonly record struct Money(decimal Amount, string Currency)
{
    public static Money operator +(Money a, Money b)
    {
        if (a.Currency != b.Currency)
            throw new InvalidOperationException($"cannot add {b.Currency} to {a.Currency}");
        return a with { Amount = a.Amount + b.Amount };
    }

    // Banker's rounding (half-to-even) to the currency's minor unit — never trust binary float here.
    public Money Round(int decimals = 2) =>
        this with { Amount = Math.Round(Amount, decimals, MidpointRounding.ToEven) };
}
```

```rust
// Store integer MINOR units (cents) — there is no float anywhere, so rounding error can't sneak in.
#[derive(Clone, Copy, PartialEq, Eq)]
struct Money { minor_units: i64, currency: Currency }

impl Money {
    // Adding two Moneys is fallible: mismatched currencies must NOT silently combine.
    fn checked_add(self, other: Money) -> Option<Money> {
        (self.currency == other.currency)
            .then(|| Money { minor_units: self.minor_units + other.minor_units, currency: self.currency })
    }
}
```

**Takeaway:** the type makes the two classic money bugs *unrepresentable* — you can't lose a penny to float rounding (decimal / integer cents), and you can't accidentally add USD to EUR (guarded arithmetic). This is a fan favorite for good reason. 🏆

**Pattern-DNA / related:** Money is the **archetypal DDD [Value Object](c-04-ddd-tactical-patterns.md#value-object)** — immutable, equality-by-value, no identity. That's why it also appears in [c-04](c-04-ddd-tactical-patterns.md#value-object); the [value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity) principle is its foundation.

**Pitfalls & smells:** 🩸 `float`/`double` for money (silent rounding drift); ➕ unguarded cross-currency arithmetic; forgetting to pin a **rounding mode**.

**Real-world exemplars:** [JodaOrg/joda-money](https://github.com/JodaOrg/joda-money) · [JavaMoney/jsr354-ri](https://github.com/JavaMoney/jsr354-ri) (Moneta, the JSR-354 reference implementation). Authoritative reference: [martinfowler.com/eaaCatalog/money.html](https://martinfowler.com/eaaCatalog/money.html).

**Cross-refs:** it's a [Value Object](c-04-ddd-tactical-patterns.md#value-object); [value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity); serves [Lens 1](../00-start-here/00-03-the-decomposition-method.md) (language → types). Used in the [checkout case](../part-e-combinations/e-02-case-order-checkout.md).

---

## Special Case

**TL;DR** 🎭 Instead of returning `null` (and scattering `if (x == null)` everywhere), return a **polymorphic stand-in** that behaves sanely for the missing/edge case — `NullCustomer`, `UnknownProduct`, `UnpaidInvoice`. Fowler's Special Case is the *parent* of the well-known Null Object pattern.

**✅ When to use:** a specific **absent or edge case recurs** and deserves its own type so callers can stay polymorphic and drop the null checks. **🚫 When NOT:** when it would **silently mask a genuine error** that should surface loudly (a missing customer that indicates a bug shouldn't quietly become a guest).

**Structure:** a dedicated implementation of the same interface providing neutral behavior:

```csharp
public interface ICustomer
{
    string Name { get; }
    Money Discount(Money price);
    bool IsRegistered { get; }
}

// The "no customer" case gets its own polymorphic type — callers never null-check.
public sealed class NullCustomer : ICustomer
{
    public string Name => "Guest";
    public Money Discount(Money price) => price;   // guests get no discount, but the call still works
    public bool IsRegistered => false;
}
```

**Takeaway:** `customer.Discount(price)` always works, whether `customer` is a real one or the `NullCustomer` — the branch on "is it there?" moves *out of every call site* and *into one type*.

> 🦀 **Rust aside:** idiomatic Rust often skips Special Case entirely — `Option<Customer>` plus `match`, or a dedicated enum variant, models "absent" directly in the type system, so the compiler forces you to handle it. Special Case is most valuable in languages where `null` is the default "absent."

**Pattern-DNA / related:** the **[Null Object](c-03-behavioral.md#null-object)** pattern is Special Case's most common form (a do-nothing neutral instance). Special Case generalizes it to *any* meaningful edge case, not just "nothing."

**Pitfalls & smells:** 🙈 a special case that hides real errors (use it for *expected* absence, not to swallow bugs).

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Null Object / Special Case module). Authoritative reference: [martinfowler.com/eaaCatalog/specialCase.html](https://martinfowler.com/eaaCatalog/specialCase.html).

**Cross-refs:** its famous child, [Null Object](c-03-behavioral.md#null-object); relates to [Strategy](c-03-behavioral.md#strategy) (polymorphic behavior selection).

---

## 🎁 Takeaways

- **PoEAA is the back-office of the software city** — how domain objects on the upper floors reach the database in the basement without SQL leaking upward. 🏦
- **The headline decision is Data Mapper vs Active Record.** Active Record (the object saves itself) is perfect for simple ~1:1 CRUD — *Rails, Eloquent*. Data Mapper (a separate layer maps) keeps a rich domain pure and testable — *EF Core, Hibernate, Doctrine (Data Mapper-ish)*. Start simple; graduate to Data Mapper when your domain earns it.
- **Unit of Work + Identity Map are the engine inside every ORM.** The Identity Map guarantees one instance per record; the Unit of Work tracks what changed and commits atomically. Together they *are* EF Core's `DbContext` / Hibernate's `Session`. [Lazy Load](#lazy-load) rides along to defer expensive fetches.
- **Boundary patterns:** a [Service Layer](#service-layer) is the transactional front door (one method per use case); [DTOs](#dto) are the inert containers that cross it — never your domain model.
- **Money is non-negotiable:** amount + currency, decimal or integer minor units, explicit rounding, guarded arithmetic — *never* a `float`. It's the archetypal [Value Object](c-04-ddd-tactical-patterns.md#value-object).
- **Special Case** turns "is it there?" checks into polymorphism; [Null Object](c-03-behavioral.md#null-object) is its everyday form (and Rust's `Option`/enums often make it unnecessary).

Next, we leave the database behind and wire components together *in motion* — the messaging and concurrency patterns. 📬

---

[← Prev: DDD Tactical Patterns](c-04-ddd-tactical-patterns.md) · **C · Design Patterns → Enterprise Patterns (PoEAA)** · [Next: Messaging & Concurrency Patterns →](c-06-messaging-and-concurrency.md)
