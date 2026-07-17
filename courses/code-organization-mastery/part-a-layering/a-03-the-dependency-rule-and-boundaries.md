---
title: "The Dependency Rule & Boundaries"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-03"
summary: "The one rule that turns folders into floors — source dependencies point only inward toward stable policy — plus Dependency Inversion, port ownership, and how to enforce boundaries in C# and Rust."
---

[← Prev: Architectural Styles Catalog](a-02-architectural-styles-catalog.md) · **A · Layering → The Dependency Rule & Boundaries** · [Next: Choosing a Style — Decision Guide →](a-04-choosing-a-style-decision-guide.md)

# 🧭 The Dependency Rule & Boundaries

In [a-00](a-00-what-layers-are-and-why.md) we warned you: folders named after layers **aren't** layers. In [a-02](a-02-architectural-styles-catalog.md) we said Hexagonal, Onion, and Clean are three dialects of *one sentence*. This lesson is that sentence, fully unpacked — the single rule that makes layering *mean* something, the mechanism (Dependency Inversion) that makes it possible, and the concrete ways you *enforce* it in C# and Rust so the compiler catches violations instead of a code reviewer at 5pm on a Friday. 🕔

## 📜 The Dependency Rule

> **Source-code dependencies may point only *inward*, toward higher-level policy. Nothing in an inner (more stable) layer may know anything about an outer (more volatile) layer.**

Restated in this course's vocabulary: **dependencies point toward stability.** The domain 👑 is the most stable thing you own, so *everything depends on it and it depends on nothing.* Your business rules must never import your database driver, your web framework, or your payment vendor's SDK.

Two clarifications that resolve most confusion:

- **Source dependency ≠ runtime call direction.** At runtime a request flows *down* — Presentation calls Application calls Domain, and the Domain's work eventually causes a database write. But the *compile-time `using`/`use` arrows* all point *inward*. The infrastructure calls the domain's *interface* and is *called back* through it; the domain never names the infrastructure. (This is why the [floor diagram in a-00](a-00-what-layers-are-and-why.md) has runtime flowing down but dependencies pointing up.)
- **"Higher-level policy" = more abstract, more stable, closer to *why the software exists*.** Pricing rules are higher-level than the Stripe client. The `Order` entity is higher-level than the SQL that stores it.

Why is this *the* rule? Because it's the mechanical guarantee behind every payoff from [a-00](a-00-what-layers-are-and-why.md): if the volatile stuff can't force the stable stuff to change, you get isolation of change, testability, replaceable infrastructure, and parallel teamwork *for free*. Break the rule and all four evaporate at once. 💥

## 🔄 Dependency Inversion: the enabler

There's an obvious objection: *"But my domain needs to save an order, and saving means the database. How can the domain not depend on the thing it needs?"*

The answer is the **Dependency Inversion Principle (DIP)** — the [D in SOLID](../part-b-oo-foundations/b-01-solid.md). It says:

1. High-level modules should not depend on low-level modules. **Both should depend on abstractions.**
2. Abstractions should not depend on details. **Details should depend on abstractions.**

The move is to **invert** the arrow. Instead of `Domain ──▶ Database` (domain reaches out), you introduce an interface — a **port** — and get `Database ──▶ IPort ◀── Domain`. The domain depends on an abstraction *it defines*; the database depends on that same abstraction to know what to implement. The concrete arrow that used to point *out* now points *in*. 🔁

```text
   ❌ Before (rule broken):     Domain ─────▶ SqlDatabase          (stable depends on volatile)

   ✅ After  (rule restored):   Domain ──▶ IOrderRepository ◀── SqlOrderRepository
                                (domain owns the port)   (infra implements it, depends inward)
```

That's the entire trick. Everything else — Hexagonal's doors, Onion's rings, Clean's circles — is bookkeeping around this one inversion.

## 🔑 Who *owns* the interface? (the part everyone gets backwards)

Here is the single most misunderstood point in all of layering, so read it twice:

> **The port is owned by the *consumer* (the inner, stable layer), not by the *implementor* (the outer, volatile layer).**

The instinct is to put `IOrderRepository` next to `SqlOrderRepository` — "the interface goes with its implementation," right? **Wrong.** That leaves the abstraction on the infrastructure floor, so the domain must look *outward* to find it — the arrow points the wrong way again, just through an interface. 🙅

Instead: the **domain declares** `IOrderRepository` because the *domain* is the one that needs to save orders. It states its need as an abstraction. The infrastructure floor, which depends inward on the domain anyway, *implements* that need. The interface is a **requirement published by the core**, and the details **subscribe** to it. Ownership follows *need*, not *implementation*.

> 🧠 Mnemonic: *the port belongs to the floor that **uses** it, not the floor that **fills** it.*

*(Pragmatic variant: some teams put shared ports in a dedicated "Abstractions"/"Contracts" project. That's fine — **as long as that project has zero infrastructure dependencies and the ownership conceptually stays with the policy side.** If your "Abstractions" project references Entity Framework, you've just moved the leak, not fixed it.)*

## 🚪 Ports & Adapters, precisely

- A **port** is an interface expressing a *need* or a *capability* of the core (`IPaymentProcessor`, `IClock`, `IOrderRepository`). Owned by the inside. See the role name [Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port).
- An **adapter** is an outer-layer class that *implements* a port by translating between the core's contract and some external reality (`StripeProcessor`, `SystemClock`, `SqlOrderRepository`). It's usually the [Adapter pattern](../part-c-design-patterns/c-02-structural.md#adapter) wearing a role name like [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) or [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository).

The core is a socket; adapters are plugs. Change the plug (Stripe → PayPal, SQL → Mongo, real clock → frozen test clock) and the socket never notices. 🔌

## 🧪 Wrong → Right in C#: the leak and the fix

Let's make the leak visceral. Here's a domain entity that **breaks the rule** — it imports the persistence framework and does its own saving:

```csharp
// ❌ WRONG — DOMAIN floor importing infrastructure. The penthouse depends on the basement.
using Microsoft.EntityFrameworkCore;   // 🚨 a framework import in the domain — the smell

namespace Shop.Domain;

public sealed class Order
{
    public Guid Id { get; private set; }
    public decimal Total { get; private set; }

    // The domain now KNOWS about EF Core and a concrete DbContext. This is the leak.
    public async Task SaveAsync(ShopDbContext db)   // 🚨 domain method takes an infrastructure type
    {
        db.Orders.Add(this);
        await db.SaveChangesAsync();
    }
}
```

Why this hurts, concretely: you **can't unit-test** `Order` without a `DbContext` (so without a database or a heavy mock); you **can't swap** EF for Dapper or Postgres for SQLite without editing the domain; and every EF upgrade or schema tweak now **ripples up** into your business rules. The folders may say `Domain/`, but the dependency arrow says `mud`. 🪵

Now the **fix** — invert it. The domain declares a port; infrastructure implements it; a composition root wires them:

```csharp
// ✅ RIGHT — DOMAIN floor. Pure. Declares WHAT it needs as a port it OWNS. No framework imports.
namespace Shop.Domain;

public sealed class Order
{
    public Guid Id { get; }
    public Money Total { get; }
    private Order(Guid id, Money total) => (Id, Total) = (id, total);
    public static Order Place(Money total) => new(Guid.NewGuid(), total);   // rules only
}

// The PORT lives with the consumer (the domain), because the domain is what needs saving.
public interface IOrderRepository
{
    Task SaveAsync(Order order, CancellationToken ct);
    Task<Order?> FindAsync(Guid id, CancellationToken ct);
}
```

```csharp
// ✅ RIGHT — INFRASTRUCTURE floor. Depends INWARD on Shop.Domain; implements the port.
using Microsoft.EntityFrameworkCore;    // the framework import belongs HERE, on the volatile floor
using Shop.Domain;

namespace Shop.Infrastructure;

public sealed class EfOrderRepository(ShopDbContext db) : IOrderRepository
{
    public async Task SaveAsync(Order order, CancellationToken ct)
    {
        db.Orders.Add(order);
        await db.SaveChangesAsync(ct);
    }

    public async Task<Order?> FindAsync(Guid id, CancellationToken ct) =>
        await db.Orders.FindAsync([id], ct);
}
```

```csharp
// ✅ RIGHT — COMPOSITION ROOT (the Web/host project). The ONE place that knows everything,
// where the abstraction is bound to a concrete adapter. Swapping infra = one line here.
builder.Services.AddScoped<IOrderRepository, EfOrderRepository>();
// For a test, bind the same port to an in-memory fake — the domain is none the wiser:
// services.AddScoped<IOrderRepository, InMemoryOrderRepository>();
```

Same behavior at runtime — an order still lands in SQL — but now the arrows are right: `EfOrderRepository ──▶ IOrderRepository ◀── Order`. The domain is testable, the DB is swappable, and an EF upgrade can't touch your rules. That's the rule *enforced*, not just *hoped for*.

## 🦀 Wrong → Right, in Rust (traits + module boundaries)

Rust gives you the same story with even sharper teeth, because the **crate and module system enforces direction at compile time.**

The **wrong** version — a domain module reaching out to an infrastructure module:

```rust
// ❌ WRONG — domain module depends on the infra module. Arrow points outward.
mod infra { pub mod postgres { pub fn insert_order(/* … */) { /* sqlx … */ } } }

mod domain {
    use crate::infra::postgres;      // 🚨 domain reaching OUT to infrastructure

    pub struct Order { pub id: u64, pub total_cents: i64 }
    impl Order {
        pub fn place_and_save(total_cents: i64) -> Self {
            let order = Self { id: 0, total_cents };
            postgres::insert_order(/* … */);   // 🚨 domain now bound to Postgres
            order
        }
    }
}
```

The **right** version — the domain defines a trait (the port); infrastructure implements it; the domain never names the infra module:

```rust
// ✅ RIGHT — domain owns the PORT as a trait. It knows nothing about who implements it.
mod domain {
    pub struct Order { pub id: u64, pub total: Money }
    impl Order {
        pub fn place(total: Money) -> Self { Self { id: 0, total } }   // rules only
    }

    // Port owned by the consumer (domain). Infra will implement this.
    pub trait OrderRepository {
        fn save(&self, order: &Order) -> anyhow::Result<()>;
        fn find(&self, id: u64) -> anyhow::Result<Option<Order>>;
    }
}

// ✅ Infrastructure depends INWARD on `domain` and implements the trait.
mod infra {
    use crate::domain::{Order, OrderRepository};

    pub struct PgOrderRepository { /* pool, etc. */ }

    impl OrderRepository for PgOrderRepository {
        fn save(&self, _order: &Order) -> anyhow::Result<()> { /* sqlx write */ Ok(()) }
        fn find(&self, _id: u64) -> anyhow::Result<Option<Order>> { Ok(None) }
    }
}
```

The application then depends only on the **trait**, taking any implementor — the real Postgres repo in production, a fake in tests — via generics or a trait object:

```rust
// Application depends on the ABSTRACTION (`impl OrderRepository`), not a concrete type.
fn place_order<R: domain::OrderRepository>(repo: &R, total: Money) -> anyhow::Result<u64> {
    let order = domain::Order::place(total);
    repo.save(&order)?;          // through the port; impl is chosen at the composition root
    Ok(order.id)
}
```

## 🛡️ Enforcing boundaries (make the compiler your reviewer)

A rule you can only enforce by *remembering* it will be broken. Here's how to make violations *fail to compile* or *fail a test* — in rough order of strength:

**In C#:**

- **Separate projects + the project-reference DAG.** Put each layer in its own `.csproj`. `Shop.Domain` references *nothing* app-specific. `Shop.Application` references `Shop.Domain`. `Shop.Infrastructure` references `Shop.Domain` (+ `Application`). The `Shop.Web` composition root references all. Because `Shop.Domain` has **no reference** to `Shop.Infrastructure`, a domain file *physically cannot* `using Shop.Infrastructure` — the build fails. The reference graph *is* the Dependency Rule, enforced by the compiler. 🔒
- **`internal` + `InternalsVisibleTo`.** Mark adapters and implementation types `internal` so only their own assembly (and explicitly trusted test assemblies) can see them. Consumers get the port; they can't reach the concrete type even if tempted.
- **Architecture tests.** A test using a tool like NetArchTest/ArchUnitNET asserts "no type in `Shop.Domain` depends on `Microsoft.EntityFrameworkCore`," failing CI if someone sneaks a leak in. Belt *and* suspenders. 🧵

```csharp
// An architecture test — the rule, as an executable assertion that guards CI.
[Fact]
public void Domain_must_not_depend_on_infrastructure()
{
    var result = Types.InAssembly(typeof(Order).Assembly)
        .Should().NotHaveDependencyOn("Shop.Infrastructure")
        .And().NotHaveDependencyOn("Microsoft.EntityFrameworkCore")
        .GetResult();
    Assert.True(result.IsSuccessful, string.Join(", ", result.FailingTypeNames ?? []));
}
```

**In Rust:**

- **Crate boundaries.** Split into crates: a `domain` crate, an `application` crate, an `infrastructure` crate, a `bin`/composition crate. The `domain` crate's `Cargo.toml` simply **does not list** `sqlx`, `reqwest`, or the `infrastructure` crate as dependencies — so it *cannot* `use` them. Cargo also **forbids cyclic crate dependencies**, so `infrastructure → domain` is allowed but `domain → infrastructure` is structurally impossible. The dependency graph enforces the rule with zero discipline required. 🦀🔒
- **Module privacy.** Within a crate, use `pub(crate)`/`pub(super)` and plain (private) items so implementation details don't escape their module; expose only ports and constructors.
- **Feature flags.** Gate optional adapters behind `#[cfg(feature = "postgres")]` so the domain builds and tests without any infrastructure compiled in at all.

> 🧯 **The principle behind all of these:** don't rely on people *choosing* to point dependencies the right way. Arrange the **build graph** (project references / crate deps / visibility) so that pointing them the wrong way *doesn't compile*. A boundary the compiler enforces is a boundary; a boundary in a wiki is a wish. ✨

## 🧱 A note on Anti-Corruption Layers

When you integrate a messy external system, don't let its model seep across your boundary. An adapter that only translates shape is fine; but when an external model is *conceptually* corrosive (different, incompatible notion of "customer"), wrap it in an **[Anti-Corruption Layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer)** — a translation boundary that keeps *their* language out of *your* domain. It's the Dependency Rule applied at the *semantic* level: your core stays fluent in its own [ubiquitous language](../00-start-here/00-03-the-decomposition-method.md), and the foreign vocabulary is quarantined at the edge. 🧼

## 🎁 Takeaways

- **The Dependency Rule:** source dependencies point only inward, toward stable, higher-level policy. Runtime flow may go outward; *compile-time arrows* never do.
- **Dependency Inversion** is the enabler: introduce a port so `Detail ──▶ Abstraction ◀── Policy`, inverting the outward arrow.
- **The port is owned by the consumer** (the inner layer), not the implementor. Ownership follows *need*, not *implementation* — this is the bit almost everyone gets backwards.
- **Enforce boundaries with the build graph:** C# project references + `internal` + architecture tests; Rust crate boundaries + module privacy + feature flags. Make the wrong direction *fail to compile*.
- Guard *semantics*, not just structure, with an [Anti-Corruption Layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) at corrosive integrations.

You now have the concept (a-00), the derivation (a-01), the catalog (a-02), and the rule (a-03). The last piece is judgment: given all this, *which* shape do you actually pick? 🧭

---

[← Prev: Architectural Styles Catalog](a-02-architectural-styles-catalog.md) · **A · Layering → The Dependency Rule & Boundaries** · [Next: Choosing a Style — Decision Guide →](a-04-choosing-a-style-decision-guide.md)
