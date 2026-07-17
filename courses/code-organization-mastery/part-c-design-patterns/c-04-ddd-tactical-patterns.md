---
title: "DDD Tactical Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-04"
summary: "The building blocks of a rich domain model — Entity, Value Object, Aggregate, Repository, Domain Service, Domain Event, Specification, and Factory — and how each furnishes the Domain floor."
---

[← Prev: Behavioral Patterns](c-03-behavioral.md) · **C · Design Patterns → DDD Tactical Patterns** · [Next: Enterprise Patterns (PoEAA) →](c-05-enterprise-patterns.md)

# 🏰 DDD Tactical Patterns

Every other pattern family in Part C tells you how to *build a box*. This one tells you what to put in the **best room in the building** — the [**Domain floor**](../part-a-layering/a-00-what-layers-are-and-why.md), the penthouse where the pure business rules live with no database, no HTTP, no vendor plumbing in sight. 👑 In the [software-city map](../00-start-here/00-02-the-big-picture-map.md) that floor is the crown jewels; **Domain-Driven Design's tactical patterns are the furniture, tools, and staff** you use to make it a *rich* model instead of a sad room full of data bags.

Here's the through-line for the whole file: back in [Lens 1](../00-start-here/00-03-the-decomposition-method.md) you underlined the **nouns** and **verbs** of the requirement and wrote down the **ubiquitous language**. DDD tactical patterns are where those nouns and verbs *become types*. A noun the business tracks over time → an **Entity**. A noun it only measures → a **Value Object**. A clump that must stay consistent → an **Aggregate**. A verb that's nobody's method → a **Domain Service**. This is [Lens 5 (role names)](../00-start-here/00-03-the-decomposition-method.md) and [Lens 6 (patterns)](../00-start-here/00-03-the-decomposition-method.md) applied *inside the domain*, and it's the natural next step after you've [derived your layers](../part-a-layering/a-01-from-requirements-to-layers.md).

## 🗺️ Two families before the tour

The eight patterns split cleanly into what your model is *made of* and how you *work with* it:

```text
  WHAT THE MODEL IS MADE OF          HOW YOU WORK WITH THE MODEL
  ┌───────────────────────┐         ┌───────────────────────────────┐
  │ Entity      (identity)│         │ Repository  (fetch/store roots)│
  │ Value Object (value)  │         │ Domain Service (homeless verb) │
  │ Aggregate   (boundary)│         │ Domain Event  (it happened)    │
  └───────────────────────┘         │ Specification (named rule)     │
                                     │ Factory       (valid birth)    │
                                     └───────────────────────────────┘
```

All eight are **domain** concepts — even the Repository, whose *interface* lives up here on the Domain floor while its *implementation* slips down to Infrastructure (we'll make that split painfully explicit). Grab a coffee ☕ and let's furnish the penthouse.

---

## Entity

**🎯 TL;DR:** A thing the business tracks by *who it is*, not *what it holds*. New haircut, new address, new job — you're still the same citizen with the same ID. Its **identity persists even as every attribute changes**. 🪪

**✅ When to use / 🚫 when NOT:** Use when the object must be **tracked and distinguished across time and state changes** — a `Customer`, an `Order`, an `Account`. Do *not* reach for an Entity when you only care about the value (a money amount, a date range) — that's a [Value Object](#value-object), and slapping an id on everything is a smell.

**🧬 Structure:** a **stable identity** field + mutable state + behavior that guards its own invariants. Equality is defined by **identity**, never by attributes.

Here's an `Order` entity — watch that equality compares *identity*, not contents:

```csharp
// DOMAIN floor · Orders district. Identity is assigned once and never changes.
public sealed class Order
{
    private readonly List<OrderLine> _lines = new();

    public OrderId Id { get; }                     // identity — the thing that IS the order
    public OrderStatus Status { get; private set; }
    public IReadOnlyList<OrderLine> Lines => _lines;

    public Order(OrderId id)
    {
        Id = id;
        Status = OrderStatus.Draft;
    }

    public void AddLine(ProductId product, int quantity)
    {
        if (Status != OrderStatus.Draft)
            throw new InvalidOperationException("Cannot modify a placed order.");
        _lines.Add(new OrderLine(product, quantity));
    }

    // Two Orders are the SAME order iff their identities match — never mind the contents.
    public override bool Equals(object? obj) => obj is Order other && other.Id == Id;
    public override int GetHashCode() => Id.GetHashCode();
}
```

**Takeaway:** identity — not attributes — defines an entity, and equality follows identity. Rust makes that idea a *type-level* commitment: don't `#[derive(PartialEq)]` on the whole struct; implement it on the id alone.

```rust
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
pub struct OrderId(u64);

pub struct Order {
    id: OrderId,          // stable identity
    status: OrderStatus,  // mutable state
    lines: Vec<OrderLine>,
}

impl PartialEq for Order {
    fn eq(&self, other: &Self) -> bool {
        self.id == other.id // identity equality, not field-by-field
    }
}
impl Eq for Order {}
```

**🧬 Pattern-DNA / related:** the exact opposite of a [Value Object](#value-object); it lives inside an [Aggregate](#aggregate), is stored via a [Repository](#repository), and is born through a [Factory](#factory).

**🐛 Pitfalls & smells:** equality by attributes (two different customers both named "John Smith" silently collapse into one 😱); the **anemic entity** — all getters/setters and zero behavior, with the logic leaked out to services (see [Domain Service](#domain-service) pitfalls).

**🌍 Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers).

**🔗 Cross-refs:** [Lens 1 — language → nouns become types](../00-start-here/00-03-the-decomposition-method.md); the identity-vs-value distinction is [b-04 #value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity).

---

## Value Object

**🎯 TL;DR:** Defined entirely by *what it is*, not *which one* — two $5 bills are interchangeable, and nobody tracks "bill #4471". **Immutable, compared by value.** 💵

**✅ When to use / 🚫 when NOT:** Use for descriptive concepts with **no lifecycle** — `Money`, `EmailAddress`, `DateRange`, `Color`. Do *not* use when you must track a specific instance over time (that's an [Entity](#entity)).

**🧬 Structure:** immutable; **all fields participate in equality**; it **validates itself at construction** so an invalid instance simply cannot exist; every "mutation" returns a *new* instance.

This is the pattern where the C#-vs-Rust contrast genuinely *teaches*, so here's both. In C#, a `record` hands you value-equality and immutability for free — precisely the VO contract:

```csharp
// `record` gives value-equality for free; the constructor makes an invalid Money impossible.
public sealed record Money
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency)
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount));
        if (string.IsNullOrWhiteSpace(currency)) throw new ArgumentException("Currency required.");
        Amount = amount;
        Currency = currency;
    }

    public Money Add(Money other)
    {
        if (other.Currency != Currency)
            throw new InvalidOperationException("Cannot add different currencies.");
        return new Money(Amount + other.Amount, Currency); // new instance (validated), never mutate
    }
}
```

In Rust you reach for a **newtype with private fields + a smart constructor**, plus an **enum for a closed set** — so the compiler makes illegal states unrepresentable (there is no way to name the currency "USB"):

```rust
// A closed set of currencies — the type system forbids anything else.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Currency { Usd, Eur, Gbp }

// Compared by value (derive PartialEq); fields private so the ONLY way to obtain one
// is the validating constructor — an invalid Money cannot be constructed.
#[derive(Clone, Copy, PartialEq)]
pub struct Money {
    amount_minor: i64, // minor units (cents) — money is never a float
    currency: Currency,
}

impl Money {
    pub fn new(amount_minor: i64, currency: Currency) -> Result<Self, MoneyError> {
        if amount_minor < 0 {
            return Err(MoneyError::Negative);
        }
        Ok(Self { amount_minor, currency })
    }

    pub fn add(self, other: Money) -> Result<Money, MoneyError> {
        if self.currency != other.currency {
            return Err(MoneyError::CurrencyMismatch);
        }
        Money::new(self.amount_minor + other.amount_minor, self.currency)
    }
}
```

**Takeaway:** C# reaches for `record`; Rust reaches for a private-field newtype + enum + a `Result`-returning constructor. Same three guarantees — value equality, immutability, no invalid instance — each expressed in its language's grain.

**🧬 Pattern-DNA / related:** the opposite of an [Entity](#entity). `Money` is the archetypal value object *and* a PoEAA pattern, so its full treatment (rounding, allocation) lives at [c-05 #money](c-05-enterprise-patterns.md#money) — this entry just cross-references it.

**🐛 Pitfalls & smells:** giving a VO identity or mutability; representing money as `float`/`double` (💸 rounding bugs); a "value object" that carries a database id (it's secretly an entity).

**🌍 Real-world exemplars:** [JodaOrg/joda-money](https://github.com/JodaOrg/joda-money) (Money as a VO) · [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples).

**🔗 Cross-refs:** [b-04 #value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity); self-validation is exactly [b-04 #invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants); [Lens 1](../00-start-here/00-03-the-decomposition-method.md).

---

## Aggregate

**🎯 TL;DR:** A **consistency boundary** drawn around a clump of objects, with one object — the **root** — as the only public door. A walled compound 🏰 you may enter *only* through the gate; transactions stop at the wall.

**✅ When to use / 🚫 when NOT:** Use when several objects must uphold an **invariant together** (an order plus its lines must keep the total and line-count consistent). Do *not* build oversized aggregates — they cause lock contention; when two things *don't* share an invariant, they belong to two aggregates.

**🧬 Structure — the boundary rules (memorize these four):**

1. **The root is the only entry point.** Outside code holds a reference to the root, never to an internal member.
2. **One transaction = one aggregate.** Reference *other* aggregates by their **identity (id)**, not by object reference.
3. **The root enforces the invariants** for the whole cluster on every change.
4. **Keep it small** — favor id references over deep object graphs.

Here `Money` is the value object from above and `OrderLine` is an internal entity; watch the root defend the invariant and reference another aggregate by id:

```csharp
public sealed class Order // aggregate ROOT
{
    private readonly List<OrderLine> _lines = new(); // internal — never exposed for mutation
    public OrderId Id { get; }
    public CustomerId CustomerId { get; }   // another aggregate, referenced BY ID (rule 2)
    public Money Total { get; private set; }

    public void AddLine(ProductId product, int qty, Money unitPrice)
    {
        if (_lines.Count >= 100)
            throw new DomainException("An order cannot exceed 100 lines."); // invariant at the root (rule 3)

        _lines.Add(new OrderLine(product, qty, unitPrice));
        Total = _lines.Aggregate(Money.Zero("USD"), (sum, line) => sum.Add(line.Subtotal));
    }
}
```

**Takeaway:** every change goes *through the root*; the root is where the cluster's truth is defended; you reach neighboring aggregates by id, so one transaction never sprawls across boundaries.

**🧬 Pattern-DNA / related:** an aggregate is *built from* [Entities](#entity) and [Value Objects](#value-object); it is fetched/stored as a unit by a [Repository](#repository) (one repository per root) and created by a [Factory](#factory). Choosing the boundary is a [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion) decision.

**🐛 Pitfalls & smells:** the "God aggregate" that swallows half the model (lock contention, memory); reaching into internal members from outside the root; modifying multiple aggregates in one transaction.

**🌍 Real-world exemplars:** [dotnet-architecture/eShopOnContainers (Ordering)](https://github.com/dotnet-architecture/eShopOnContainers) · [ddd-by-examples/library](https://github.com/ddd-by-examples/library) · [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples). Authoritative shape: [Fowler's DDD_Aggregate](https://martinfowler.com/bliki/DDD_Aggregate.html).

**🔗 Cross-refs:** [Lens 2 — a consistency boundary is an axis-of-change seam](../00-start-here/00-03-the-decomposition-method.md); [Repository](#repository); [Factory](#factory).

---

## Repository

**🎯 TL;DR:** A *pretend* in-memory collection of aggregates — `orders.Add(order)`, `orders.FindById(id)` — with all the SQL hidden behind the curtain. 🗄️

**✅ When to use / 🚫 when NOT:** Use to give the domain **collection-like access to aggregates** without knowing the storage tech. Do *not* use it for arbitrary reporting queries (that's a read model — see [CQRS](c-06-messaging-and-concurrency.md#cqrs)), and do *not* make one-per-table.

**🧭 Interface-ownership — the whole point of this entry:** the **interface belongs to the domain/application** (the inner floors *declare the collection they need*); the **implementation lives in Infrastructure**. Dependencies point **inward** — the domain never imports the database driver ([a-03, the Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)). That's exactly why the [big-picture map](../00-start-here/00-02-the-big-picture-map.md) calls a Repository "a port the domain owns," and why "Repository is a layer" is a myth: it's a *role* whose interface sits high and whose implementation sits low.

**🧬 Structure:** one repository **per aggregate root**; methods speak the domain (`FindUnpaidOlderThan`), return whole aggregates, and never leak `IQueryable`/ORM types.

The interface lives on the Domain floor:

```csharp
// DOMAIN floor · Orders district — the domain declares the collection it wants.
public interface IOrderRepository
{
    Task<Order?> FindByIdAsync(OrderId id, CancellationToken ct);
    Task AddAsync(Order order, CancellationToken ct);
    // Domain-meaningful query — NOT a leaky IQueryable handed to callers.
    Task<IReadOnlyList<Order>> FindUnpaidOlderThanAsync(DateOnly cutoff, CancellationToken ct);
}
```

…and the implementation lives a few floors down, depending inward on that interface:

```csharp
// INFRASTRUCTURE floor — the volatile detail implements the domain's port.
public sealed class SqlOrderRepository(OrdersDbContext db) : IOrderRepository
{
    public async Task<Order?> FindByIdAsync(OrderId id, CancellationToken ct) =>
        await db.Orders.Include(o => o.Lines).FirstOrDefaultAsync(o => o.Id == id, ct);

    public async Task AddAsync(Order order, CancellationToken ct)
    {
        db.Orders.Add(order);
        await db.SaveChangesAsync(ct);
    }

    public async Task<IReadOnlyList<Order>> FindUnpaidOlderThanAsync(DateOnly cutoff, CancellationToken ct) =>
        await db.Orders.Where(o => !o.IsPaid && o.PlacedOn < cutoff).ToListAsync(ct);
}
```

**Takeaway:** same interface, two floors — the arrow points inward, so swapping SQL for Mongo (or a fake in tests) never touches the domain. In Rust the port is a `trait` in the domain crate and the impl lives in an infra crate, so the **crate graph enforces the Dependency Rule at compile time**.

**🧬 Pattern-DNA / related:** a Repository is a [GRASP Pure Fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication) — an *invented* home for storage access — wearing the [Repository role name](../part-d-lingo-concepts/d-03-data-and-state.md#repository). It often collaborates with a [Unit of Work](c-05-enterprise-patterns.md#unit-of-work) and sits *above* the lower-level [Data Mapper](c-05-enterprise-patterns.md#data-mapper).

**🐛 Pitfalls & smells:** one repository per *table* instead of per *aggregate*; leaking `IQueryable`/ORM entities through the interface; a "repository" that's really a generic DAO with an `ExecuteSql` method.

**🌍 Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) · [DesignPatternsPHP (More/Repository)](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**🔗 Cross-refs:** [a-03 the Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md); [d-03 #repository role name](../part-d-lingo-concepts/d-03-data-and-state.md#repository); [b-02 #pure-fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication); [Lens 3](../00-start-here/00-03-the-decomposition-method.md) + [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

---

## Domain Service

**🎯 TL;DR:** A home for domain logic that belongs to **no single entity or value object** — a verb with no obvious noun-owner. 🧑‍⚖️

**✅ When to use / 🚫 when NOT:** Use when an operation **spans multiple aggregates and belongs to none** (transferring funds touches two `Account`s; pricing needs external tax rules). Do *not* use it for logic that clearly belongs on an entity — that hollows the entity into an anemic model — and don't let it become a catch-all `OrderManager`.

**🧬 Structure:** **stateless**; named after a domain **activity** (a verb: `TransferFunds`, `AllocateInventory`); operates on domain objects; lives on the **Domain floor** (distinct from an *application* service, which orchestrates use cases — [c-05 #service-layer](c-05-enterprise-patterns.md#service-layer)).

```csharp
// DOMAIN floor — this belongs to NEITHER Account, so it's a domain service, not a method on one.
public sealed class MoneyTransferService
{
    public void Transfer(Account from, Account to, Money amount)
    {
        from.Withdraw(amount); // each entity still guards its OWN invariant...
        to.Deposit(amount);    // ...the service only coordinates the two aggregates
    }
}
```

**Takeaway:** the entities keep their behavior; the service owns *only* the sliver that is nobody's single responsibility. If you find yourself moving *everything* here, stop — that's the anemic-domain trap.

**🧬 Pattern-DNA / related:** this is [GRASP Pure Fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication) in the flesh — the invented home you reach for when [Information Expert](../part-b-oo-foundations/b-02-grasp.md) has no good answer. Do not confuse it with the [Application Service Layer](c-05-enterprise-patterns.md#service-layer), which lives a floor up and owns transactions/orchestration.

**🐛 Pitfalls & smells:** the **anemic domain model** (dumping all logic into services until entities are just data bags); naming it `Manager`/`Helper` (a [Part D](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) smell).

**🌍 Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples).

**🔗 Cross-refs:** [b-02 #pure-fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication); [Lens 5](../00-start-here/00-03-the-decomposition-method.md); [c-05 #service-layer](c-05-enterprise-patterns.md#service-layer); [Entity](#entity).

---

## Domain Event

**🎯 TL;DR:** A record that *something the business cares about happened* — past tense, immutable: `OrderPlaced`, `PaymentFailed`. 📣

**✅ When to use / 🚫 when NOT:** Use when other parts of the system must **react to a business-significant occurrence** without the originator knowing who's listening (decoupling). Do *not* emit raw CRUD change-logs ("row updated") as domain events, and do *not* stuff infrastructure concerns inside them.

**🧬 Structure:** an **immutable value with a past-tense name** carrying *what* happened, *when*, and the relevant **ids** (not whole aggregates); raised by the aggregate and published *after* the transaction commits (often via the [Outbox](c-06-messaging-and-concurrency.md#outbox)).

```csharp
// Immutable, past-tense, carries ids (not whole aggregates) + when it happened.
public sealed record OrderPlaced(
    OrderId OrderId,
    CustomerId CustomerId,
    Money Total,
    DateTimeOffset OccurredOn);
```

Rust models a **closed family** of events as an `enum`, which turns "handle every kind of event" into a compile-time obligation via exhaustive matching:

```rust
// An unknown/unhandled event variant is literally unrepresentable.
pub enum OrderEvent {
    Placed { order: OrderId, total: Money },
    Cancelled { order: OrderId, reason: CancelReason },
    Shipped { order: OrderId, tracking: TrackingId },
}
```

**Takeaway:** an event is a *fact in the past tense*; the enum form makes exhaustive handling a compiler-enforced promise rather than a code-review hope.

**🧬 Pattern-DNA / related:** published via [Pub/Sub](c-06-messaging-and-concurrency.md#pub-sub) or an [Outbox](c-06-messaging-and-concurrency.md#outbox); consumers wear the [Publisher/Subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber) role; a stream of them is the substance of [Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing).

**🐛 Pitfalls & smells:** command-shaped names (`PlaceOrder` is a *command*; `OrderPlaced` is an *event*); infra types (HTTP requests, DB rows) leaking into the payload; treating CRUD diffs as domain events.

**🌍 Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples) (domain-event notifications via RabbitMQ) · [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers).

**🔗 Cross-refs:** [c-06 #pub-sub](c-06-messaging-and-concurrency.md#pub-sub) + [c-06 #outbox](c-06-messaging-and-concurrency.md#outbox); [d-06 #publisher-subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber); [Lens 2](../00-start-here/00-03-the-decomposition-method.md).

---

## Specification

**🎯 TL;DR:** A business rule you can **name, reuse, and snap together like LEGO** — `isPremium.And(isNotDelinquent)`. 🧩

**✅ When to use / 🚫 when NOT:** Use when selection/validation rules must be **named, reused across places, and combined** (and/or/not) — e.g. "eligible for free shipping." Do *not* use it for a one-off condition in a single spot ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) — a spec with one use is just an `if` in a costume 🎭), and never smuggle query/persistence details inside (it kills composability).

**🧬 Structure:** an interface with `IsSatisfiedBy(candidate)` plus combinators `And`/`Or`/`Not` that **return new specifications** — that's what makes them compose.

```csharp
public interface ISpecification<T>
{
    bool IsSatisfiedBy(T candidate);
}

// The combinators are themselves specifications — the source of their composability.
public sealed class AndSpec<T>(ISpecification<T> a, ISpecification<T> b) : ISpecification<T>
{
    public bool IsSatisfiedBy(T c) => a.IsSatisfiedBy(c) && b.IsSatisfiedBy(c);
}
public sealed class OrSpec<T>(ISpecification<T> a, ISpecification<T> b) : ISpecification<T>
{
    public bool IsSatisfiedBy(T c) => a.IsSatisfiedBy(c) || b.IsSatisfiedBy(c);
}
public sealed class NotSpec<T>(ISpecification<T> inner) : ISpecification<T>
{
    public bool IsSatisfiedBy(T c) => !inner.IsSatisfiedBy(c);
}

public static class SpecExtensions
{
    public static ISpecification<T> And<T>(this ISpecification<T> a, ISpecification<T> b) => new AndSpec<T>(a, b);
    public static ISpecification<T> Or<T>(this ISpecification<T> a, ISpecification<T> b)  => new OrSpec<T>(a, b);
    public static ISpecification<T> Not<T>(this ISpecification<T> a)                      => new NotSpec<T>(a);
}

// A concrete, named business rule:
public sealed class FreeShippingSpec(Money threshold) : ISpecification<Order>
{
    public bool IsSatisfiedBy(Order o) => o.Total.IsAtLeast(threshold);
}

// Compose named rules into a bigger one that reads like a sentence:
//   var eligible = new FreeShippingSpec(Money.Of(50, "USD"))
//       .And(new DomesticSpec())
//       .And(new FraudFlaggedSpec().Not());
```

**Takeaway:** each rule is a first-class, named object; `And`/`Or`/`Not` combine them without ever touching their internals — the same rule then serves validation, selection, and construction-to-order.

**🧬 Pattern-DNA / related:** structurally a [Composite](c-02-structural.md#composite) of boolean rules; it shades into [Strategy](c-03-behavioral.md#strategy) when a whole rule is swapped at runtime.

**🐛 Pitfalls & smells:** specs that build SQL/`IQueryable` inside `IsSatisfiedBy` (persistence leak — keep querying in the [Repository](#repository)); a specification with exactly one caller (write the `if`).

**🌍 Real-world exemplars:** [ddd-by-examples/library](https://github.com/ddd-by-examples/library).

**🔗 Cross-refs:** [c-02 #composite](c-02-structural.md#composite); [c-03 #strategy](c-03-behavioral.md#strategy); [Lens 6](../00-start-here/00-03-the-decomposition-method.md); [b-04 #dry-kiss-yagni](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni).

---

## Factory

**🎯 TL;DR:** The domain's assembly line for **valid** aggregates — hand it the raw parts, get back an object *guaranteed* to satisfy its invariants (or a clear failure). 🏭

> **⚠️ Read this first — DDD Factory ≠ the GoF creational factories.** A **DDD Factory** exists to produce a *valid aggregate/value object*; its job is **validity and invariant-enforcement at birth**, and it speaks the ubiquitous language. That is a *different concern* from the [GoF Factory Method](c-01-creational.md#factory-method) and [Abstract Factory](c-01-creational.md#abstract-factory) in [c-01](c-01-creational.md), whose job is to decide **which concrete class** to instantiate (construction mechanics / polymorphic wiring). One-liner: ***DDD Factory cares about* validity*; a GoF factory cares about* which type**. They can coexist — just never conflate them.

**✅ When to use / 🚫 when NOT:** Use when constructing a valid aggregate is complex enough that a plain constructor would be either too dumb (no validation) or too crowded (invariants across parts, reconstitution from storage). Do *not* add one for a trivial object a constructor handles fine — `new Money(amount, currency)` needs no factory.

**🧬 Structure:** a **static factory method on the aggregate** *or* a dedicated factory type that takes primitives/VOs, enforces invariants, and returns a fully-formed aggregate — or a `Result`/throws on invalid input. The real constructor is **private**, so the validating door is the *only* door.

```csharp
public sealed class Order
{
    private Order(OrderId id, CustomerId customer) { /* private — no invalid births */ }

    // DDD Factory: the ONLY way to create an Order, guaranteed valid + in a legal start state.
    public static Order Place(CustomerId customer, IReadOnlyList<(ProductId Product, int Qty)> items)
    {
        if (items.Count == 0)
            throw new DomainException("An order must have at least one line."); // invariant at birth

        var order = new Order(OrderId.New(), customer);
        foreach (var (product, qty) in items)
            order.AddLine(product, qty);
        return order; // callers cannot obtain a half-built Order
    }
}
```

**Takeaway:** the factory is the guardian of "*you cannot create an invalid aggregate*"; because the constructor is private, there's no back door. Idiomatic Rust gets the same guarantee for free: a private-field struct plus an associated `fn` returning `Result<Order, DomainError>` makes "invalid `Order`" unconstructible.

**🧬 Pattern-DNA / related:** a Factory *builds* the [Aggregate](#aggregate); its GoF cousins ([Factory Method](c-01-creational.md#factory-method), [Abstract Factory](c-01-creational.md#abstract-factory), [Builder](c-01-creational.md#builder) for step-by-step construction) live in [c-01](c-01-creational.md). **Contrast with the [Repository](#repository):** a Factory *creates brand-new* aggregates; a Repository *retrieves/reconstitutes existing* ones.

**🐛 Pitfalls & smells:** conflating it with GoF creational factories; a public constructor that lets clients bypass the factory and build invalid states; a "factory" that only forwards to a constructor (needless ceremony).

**🌍 Real-world exemplars:** [vaughnvernon/iddd_samples](https://github.com/vaughnvernon/iddd_samples).

**🔗 Cross-refs:** [c-01 #factory-method](c-01-creational.md#factory-method) + [c-01 #abstract-factory](c-01-creational.md#abstract-factory) + [c-01 #builder](c-01-creational.md#builder); [Aggregate](#aggregate); [Repository](#repository); [Lens 6](../00-start-here/00-03-the-decomposition-method.md).

---

## 🧭 How to choose among these

When you're staring at a domain and unsure which tool fits, ask the question in the left column:

| If you're asking… | Reach for | Don't confuse it with |
| --- | --- | --- |
| "Is it tracked by identity over time?" → yes | **Entity** | Value Object (equality by value) |
| "Do I only care about the value, and is it immutable?" → yes | **Value Object** | Entity (has a lifecycle + id) |
| "What group must stay consistent under one transaction?" | **Aggregate** (+ root) | a lone Entity (no shared invariant) |
| "How do I fetch/store whole aggregates?" | **Repository** (one per root) | Data Mapper / DAO ([c-05](c-05-enterprise-patterns.md#data-mapper)); a read model ([CQRS](c-06-messaging-and-concurrency.md#cqrs)) |
| "Whose method is this? …honestly, nobody's." | **Domain Service** | Application Service ([c-05](c-05-enterprise-patterns.md#service-layer)) — orchestrates use cases |
| "Something happened that others should react to." | **Domain Event** | a Command (imperative, present tense) |
| "A named rule I'll reuse and combine." | **Specification** | a one-off `if` (YAGNI) |
| "Make a *valid* aggregate from raw parts." | **Factory** (DDD) | GoF Factory Method / Abstract Factory ([c-01](c-01-creational.md)) — picks a *type* |

## 🎁 Takeaways

- DDD tactical patterns **furnish the [Domain floor](../part-a-layering/a-00-what-layers-are-and-why.md)** — they turn the nouns and verbs from [Lens 1](../00-start-here/00-03-the-decomposition-method.md) into a *rich* model, not a room full of anemic data bags.
- **Entity vs Value Object** is the fork you make most often: identity-over-time ([Entity](#entity)) vs equality-by-value-and-immutable ([Value Object](#value-object)). It's the same distinction as [b-04 #value-vs-entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity).
- **Aggregates draw the consistency boundary:** one root as the only door, one transaction per aggregate, neighbors referenced by id.
- **Repository is a port the domain owns** — interface high (Domain), implementation low (Infrastructure), arrow pointing inward per the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md).
- **Domain Service** is [Pure Fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication) for homeless verbs; **Domain Events** announce facts in the past tense; **Specifications** make rules composable; **Factories** guarantee valid births — and the DDD Factory is *not* a [GoF creational factory](c-01-creational.md#factory-method).
- Watch all of this run end-to-end on a real order flow in [e-02 — Order Checkout](../part-e-combinations/e-02-case-order-checkout.md) and a rules-heavy engine in [e-04 — Trading Signal Engine](../part-e-combinations/e-04-case-trading-signal-engine.md).

---

[← Prev: Behavioral Patterns](c-03-behavioral.md) · **C · Design Patterns → DDD Tactical Patterns** · [Next: Enterprise Patterns (PoEAA) →](c-05-enterprise-patterns.md)
