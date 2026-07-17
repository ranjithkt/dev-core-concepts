---
title: "Case: Order Checkout"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-02"
summary: "The domain-rich case — model a cart-to-confirmation checkout with a rich Order aggregate, a Strategy-behind-a-Gateway payment seam, and an orchestrated Saga that stays consistent under partial failure when the payment provider misbehaves."
---

[← Prev: Case: URL Shortener](e-01-case-url-shortener.md) · **E · Combinations → Case: Order Checkout** · [Next: Case: Market-Data Ingestion Pipeline →](e-03-case-market-data-ingestion-pipeline.md)

# 🛒 Case: Order Checkout

The [URL shortener](e-01-case-url-shortener.md) was a *thin* domain wrapped in *thick* infrastructure — one verb, a hash, a lot of caching. Checkout is the mirror image: 🪞 the plumbing is ordinary, but the **domain is the whole point**, and the process has *steps that can fail halfway through while real money is moving.* This is the case where the [DDD tactical patterns](../part-c-design-patterns/c-04-ddd-tactical-patterns.md) stop being a museum tour and start earning their keep.

Here's the trap we're going to *not* fall into: it is extremely tempting to write `CheckoutService.PlaceOrder()` as one 300-line method that inserts a row, calls Stripe, decrements stock, and sends an email. It works in the demo. It works right up until Stripe times out *after* charging the card but *before* your `SaveChanges()` — and now you have a customer who paid for an order that doesn't exist. 😱 The city doesn't need a bigger method; it needs the right **districts, floors, and job-titles**, each traceable to a force. Let's derive them.

> **The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it.**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md) in order, argue with ourselves at each step, and let the design *fall out*.

---

## The brief

> A customer has a **cart**. They hit **checkout**. The system must **place an order**, **reserve inventory** for its lines, **charge payment**, and **confirm** the order — in that order. If any step fails, the system must **not** leave a half-finished mess: no reserved stock for an order that was never paid, no charge for an order that was never confirmed. New **payment methods** (card today; PayPal, store-credit, and "buy-now-pay-later" tomorrow) must slot in without surgery on the checkout flow. And the payment provider is **flaky** — it times out, it occasionally 500s, and network blips mean a charge you *think* failed might actually have succeeded.

Ranked **-ilities** (the two that dominate every decision below):

1. **🥇 Correctness / consistency.** Money and stock must never drift. A partial failure must land the system in a *legal* state — fully done or fully undone — never a torn one. This is non-negotiable; it outranks everything.
2. **🥈 Extensibility.** Adding a payment method (or an extra checkout step like fraud-scoring or tax) must be an *addition*, not an *edit* to a fragile core.

Everything that follows is these two forces, wearing patterns.

---

## Walking the lenses

### Lens 1 — Capabilities & Language

First we mine the brief for the **ubiquitous language** — the nouns become *types*, the verbs become *methods and steps* ([exactly the Lens 1 move](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity)).

| Nouns (→ types) | Verbs (→ behavior) |
| --- | --- |
| `Cart`, `Order`, `OrderLine`, `Customer`, `Product` | **place** an order, **add** a line |
| `Money`, `Reservation`, `Payment`, `Receipt` | **reserve** / **release** inventory |
| `PaymentMethod`, `IdempotencyKey`, `TransactionId` | **charge** / **refund** payment |
| `OrderStatus` (Draft → Placed → Paid → Confirmed / Cancelled) | **confirm**, **cancel** |

Notice the verbs come in **pairs**: reserve/**release**, charge/**refund**. That pairing is not decoration — it's the brief screaming "*every forward step needs an undo*," which is the seed of the [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) we'll reach in Lens 6. Write it down now; it pays off later.

**🔀 Alternative considered & rejected:** model checkout as a single capability — "create order" — a plain CRUD insert. Rejected immediately: it erases the *process* (four ordered steps), erases the *undo pairs*, and erases the consistency requirement, which is our #1 -ility. The moment the language has verbs that can *half-happen*, "one insert" is a lie.

### Lens 2 — Axes of Change

This is [the highest-leverage lens](../00-start-here/00-03-the-decomposition-method.md): *what varies independently?* Each independent axis is a candidate **seam**, and seams are where patterns go later (Lens 6). We separate **real** variation (things that will change soon, for known reasons) from **speculative** variation (things that *might* change — deferred to Lens 7).

| Axis of change | Real or speculative? | Becomes a seam? |
| --- | --- | --- |
| **Payment method/provider** (card, PayPal, store-credit…) | 🟢 Real — explicitly in the brief | **Yes** → payment seam |
| **The checkout process steps** (add fraud check, add tax) | 🟢 Real — flows always grow | **Yes** → process/saga seam |
| **Storage tech** (SQL now, maybe else) | 🟡 Semi-real | **Yes** → repository port |
| **Order's own business rules** (≥1 line, total = Σ lines) | 🔴 Stable — this is the *essence* | **No** — keep inside the domain, not a seam |
| **Event replay / full audit history** | ⚪ Speculative — nobody asked | **No (yet)** → defer to Lens 7 |

The two big green rows are the spine of the design. And note the red row: the *order invariants themselves don't vary* — so they belong **welded into the domain**, not hidden behind an abstraction. Not everything is a seam; over-abstracting the stable core is its own smell.

**🔀 Alternative considered & rejected:** bake the step sequence *inline* into one service method (`reserve(); charge(); confirm();`). Rejected: the process axis is *real* (steps will be added), and an inline sequence means every new step is open-heart surgery on a method that also owns compensation. A hard-coded happy path also has nowhere natural to hang the *undo* logic — you end up with nested try/catch pyramids. The variation wants a seam.

### Lens 3 — Layers (and the Dependency Rule)

Now we stack the pieces into **floors** and point every arrow **inward** per the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) — the domain must not know that Stripe, SQL, or HTTP exist.

```text
        ┌──────────────────────────────────────────────────────────┐
  🏢    │  DOMAIN floor  (knows NOTHING below it)                    │
 crown  │  Order (aggregate root) · OrderLine · Money (VO)           │
        │  Domain events: OrderPlaced / OrderPaid / OrderConfirmed   │
        │  PORTS (interfaces the domain OWNS):                       │
        │    IOrderRepository · IPaymentGateway · IInventory         │
        ├──────────────────────────────────────────────────────────┤
        │  APPLICATION floor  (orchestration, no business rules)     │
        │  CheckoutOrchestrator (the Saga) · UnitOfWork              │
        ├──────────────────────────────────────────────────────────┤
        │  INFRASTRUCTURE floor  (volatile details, implements ports)│
  🔌    │  SqlOrderRepository · StripeCardStrategy · PayPalStrategy  │
        │  ResilientPaymentGateway (retry+breaker) · OutboxPublisher │
        └──────────────────────────────────────────────────────────┘
                       arrows point UP (inward) ▲
```

The flaky Stripe SDK — the single least-trustworthy thing in the whole system — sits at the **very bottom**, behind a port the domain declared. That is not an accident; it's the Dependency Rule doing its job: *volatility lives low, and the arrow of dependency points away from it.*

**🔀 Alternative considered & rejected:** let the application service `new StripeClient()` directly (skip the port). Rejected — it drags a vendor dependency up into logic we want to unit-test without a network, and it welds our consistency-critical flow to one provider. The port stays; the SDK stays in the basement.

### Lens 4 — Slices / Modules

Floors are horizontal; now we cut **vertical districts** so a feature lives together (high [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion), low cross-district [coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling)):

- **`Ordering`** district — the `Order` aggregate, the place-order use case, the checkout orchestrator.
- **`Payments`** district — the gateway, the per-method strategies, the vendor adapters, the resilience decorators.
- **`Inventory`** district — reservations and releases.

Districts talk to each other **by id and by [domain event](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event)**, never by reaching into each other's aggregates (Aggregate rule #2: [reference other aggregates by identity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate)). `Ordering` doesn't import `Payments`' Stripe types; it holds an `IPaymentGateway` port.

**🔀 Alternative considered & rejected:** organize **horizontally only** — one `Models/` folder, one `Services/` folder, one `Repositories/` folder. Rejected: a single change ("add store-credit payments") then smears across four horizontal folders, which is textbook *low slice cohesion*. Districts keep the change local.

### Lens 5 — Responsibilities & Role Names

Give every box a **job title**. If you can't name it in one word, it's doing too much and needs splitting.

| Component | Role name (job title) | Its one job |
| --- | --- | --- |
| `Order` | **[Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) root** | Guard the order's invariants; be the only door in |
| `Money` | **[Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)** | Represent an amount safely; never drift |
| `CheckoutOrchestrator` | **[Orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator) / [Saga](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga)** | Drive the steps; compensate on failure |
| `PaymentGateway` | **[Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)** | One door to every payment provider |
| `StripeCardStrategy` | **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter) / [Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider)** | Speak one vendor's dialect |
| `OrderRepository` | **[Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)** | Fetch/store the aggregate as a unit |
| `UnitOfWork` | **[Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work)** | Commit order + outbox atomically |
| `ResilientPaymentGateway` | **Decorator** (still a Gateway outside) | Add retry/breaker without changing the seam |

The god-object that *almost* existed here was `CheckoutManager` — the 300-line method from the intro. The tell was the name: `Manager` is [a Part D smell](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager), a word we use when we haven't decided what the thing actually *does*. Splitting it by responsibility produced four honestly-named citizens above. **The unnameable blob became four nameable jobs — that's Lens 5 working.**

### Lens 6 — Patterns (absorb the variation)

Now we visit each seam from Lens 2 and ask: *which pattern absorbs this variation cleanly?*

**Seam A — the payment method varies → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) behind a [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway).** Each payment method is an interchangeable algorithm (a Strategy); the gateway is the single door the rest of the app sees; each strategy is an [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) to one vendor SDK. Adding "store credit" = **add a strategy, register it, done** — zero edits to the orchestrator or the domain. That's the #2 -ility (extensibility) satisfied *structurally*.

**Seam B — the process has steps that can fail → [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) with compensation.** This is the crux, so it gets its own sub-argument:

> **🥊 Orchestration vs Choreography — the rejected-alternative that matters most.**
>
> A saga can be run two ways. In **choreography**, there's no conductor: each service emits events, and the others react — `OrderPlaced` triggers inventory, whose `StockReserved` triggers payment, and so on. Flow is *emergent*. In **orchestration**, a central **coordinator** holds the script: it calls step 1, then step 2, and if step 3 throws, *it* runs the compensations for steps 2 and 1 in reverse.
>
> For **this** case we choose **orchestration**, and the deciding force is our #1 -ility. Correctness here *is* the compensation logic — "if the charge fails, release the reservation; if confirm fails, refund the charge." With orchestration that logic lives in **one auditable place** you can read top-to-bottom and test deterministically. With choreography, the *undo* path is smeared across event handlers in three districts, and a partial failure becomes a distributed detective story: *who was supposed to react to the failure event, and did they?* Choreography also risks event cycles and makes "did the whole thing finish?" genuinely hard to answer.
>
> Choreography is the *right* answer when steps are owned by **many autonomous teams/services** that must stay loosely coupled in time, and where no single team is allowed to hold the whole script. That's a real and common situation — just **not ours**. We're a modular monolith with one team owning a short, linear, money-critical flow. Orchestration wins. (When in doubt, re-read [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga): the pattern is the *sequence-with-compensation*; orchestration vs choreography is just *who holds the baton*.)

**Seam C — persistence must be atomic → [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) + [Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work), and events must publish reliably → [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox).** The `Order` aggregate is loaded/saved whole through its repository; the Unit of Work wraps the local DB work in one transaction. But "save the order **and** publish `OrderPlaced`" is two systems — so we don't publish directly; we write the event to an **outbox table inside the same transaction** and a relay ships it afterward. No transaction = no event; the two can never disagree.

**Seam D — the provider is flaky → [Retry & Backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) + [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + [Timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout), composed as decorators — with idempotency as the load-bearing detail.** We wrap the gateway in a **Decorator** that times out a hung call, retries transient failures with backoff, and trips a **circuit breaker** when Stripe is clearly down (so we fail fast instead of piling up). Composition order matters ([see c-07](../part-c-design-patterns/c-07-resilience-and-integration.md#composing-the-stability-patterns-order-matters)): breaker *outside* retry, so a storm of retries doesn't hammer a dead provider.
>
> **⚠️ The subtlety that separates a working checkout from a class-action lawsuit:** *retrying a charge is only safe if the charge is idempotent.* A network blip can drop the **response** to a charge that actually **succeeded**; a naïve retry then charges the customer twice. So every charge carries a deterministic **idempotency key** derived from the order, and the provider dedupes on it. Retry + idempotency are a package deal — never ship one without the other.

**Seam E — domain modeling → the [DDD tactical patterns](../part-c-design-patterns/c-04-ddd-tactical-patterns.md).** The `Order` is an [Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) built from the `OrderLine` [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) and the `Money` [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object); it's born through a [Factory](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#factory) method and it raises [Domain Events](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event).

> **🥊 Rich vs Anemic domain — the second rejected-alternative.**
>
> The **anemic** model makes `Order` a bag of public getters/setters and dumps *all* the rules into a fat `OrderService`: the service checks the line count, the service computes the total, the service decides whether a paid order may be cancelled. It feels "simple," and it is the single most common way to *fail our #1 -ility*. Why? Because invariants that live in a service **scatter and drift**: three call-sites set `Status = Paid` slightly differently, and one forgets to check that inventory was reserved first. Consistency by convention is consistency by luck.
>
> The **rich** model — the one we build — puts the rules *on the aggregate*: `Order.AddLine` enforces the ≤100-line rule, `Order.MarkPaid` refuses to run unless the order is `Placed`, and there is **no public setter for `Status` at all.** Illegal states become *unrepresentable*, not merely *discouraged*. That's [b-04 #invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) and [tell-don't-ask](../part-b-oo-foundations/b-04-principles-and-heuristics.md#tell-dont-ask) in action, and it's why the anemic version earns a spot in the [anti-patterns catalog](e-06-anti-patterns-and-smells.md). We keep the *thin* orchestration in a [Service Layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) (the `CheckoutOrchestrator` is the application boundary — it owns the transaction and the flow, not the rules) and the *thick* rules in the domain — the exact opposite of anemic.

### Lens 7 — Forces Check (did it hold? what did we over-build?)

Pressure-test against the two -ilities, then aggressively **cut** speculative machinery ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

- **Correctness ✅** — invariants on the aggregate (can't torn-state by construction) + saga compensation (torn-state is undone) + outbox (event ↔ data can't disagree) + idempotency (retries can't double-charge). Four independent guards on one -ility. Good.
- **Extensibility ✅** — new payment method = one new Strategy + one registration line. New checkout step = one new saga step with its own compensate. Neither touches the domain rules. Good.

**🧹 What we deliberately did NOT build (yet):**

- **Full [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) of the order.** Tempting (we already emit events!), but ES means an event store + rebuild-from-log + projections + versioning — real operational weight. Our consistency need is already met by aggregate + Unit of Work + outbox. We defer ES until someone actually needs temporal replay or audit-by-reconstruction. *Emitting domain events ≠ event-sourcing* — don't let the former stampede you into the latter.
- **[CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) read models.** No read-load pressure yet; a single model serves reads and writes fine. Add the split when query volume demands it, not before.
- **An external workflow engine** (Temporal/Camunda). A hand-rolled orchestrator handles four in-process steps cleanly. Revisit only if steps sprout long-running human waits or day-long timers.
- **A distributed saga across microservices.** We're a modular monolith: steps that *can* share a local DB transaction (place + reserve, if inventory is ours) simply do — no saga overhead there. We pay the saga's compensation tax **only** on the genuinely remote, non-transactional step: the payment charge.

That last bullet is the most important restraint: **a saga is a tax you pay only where a real transaction can't reach.** Don't spread it over steps that could just share a transaction.

---

## The design that fell out

Every box below traces back to a lens. That traceability *is* the deliverable.

```text
  Ordering district                     Payments district
  ┌───────────────────────┐             ┌───────────────────────────────┐
  │ CheckoutOrchestrator  │──IPayment──▶│ ResilientPaymentGateway (Deco) │
  │   (Saga · L6-B)       │  Gateway    │   Timeout→Retry→Breaker (L6-D) │
  │   steps + compensate  │  (port,L3)  │        │ decorates             │
  │        │              │             │        ▼                       │
  │        ▼              │             │ PaymentGateway (routes by      │
  │ Order (Aggregate·L5)  │             │   method — L6-A)               │
  │  invariants (L6-E)    │             │   ├─ StripeCardStrategy (Adapter)│
  │  raises DomainEvents  │             │   ├─ PayPalStrategy             │
  └────────┬──────────────┘             │   └─ StoreCreditStrategy        │
           │ via                        └───────────────────────────────┘
           ▼                             Inventory district
  ┌───────────────────────┐             ┌───────────────────────────────┐
  │ IOrderRepository +    │             │ IInventory (reserve / release) │
  │ UnitOfWork + Outbox   │             │   (compensable step · L1 pairs)│
  │  (L6-C, atomic commit)│             └───────────────────────────────┘
  └───────────────────────┘
```

| Component | Pattern / role | Produced by | Catalog link |
| --- | --- | --- | --- |
| `Order` | Aggregate + Entity + VO + Factory + Domain Events | Lens 6-E | [c-04](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) |
| `CheckoutOrchestrator` | Saga (orchestration) | Lens 2 (process axis) → 6-B | [c-06 #saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) |
| `IPaymentGateway` + strategies | Gateway + Strategy + Adapter | Lens 2 (payment axis) → 6-A | [c-03 #strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) · [d-02 #gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) |
| `ResilientPaymentGateway` | Decorator: Retry + Circuit Breaker + Timeout | Lens 2 (flaky provider) → 6-D | [c-07 #retry-and-backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) |
| `IOrderRepository` + `UnitOfWork` | Repository + Unit of Work | Lens 3 (storage) → 6-C | [c-05 #unit-of-work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) |
| Outbox | reliable event publish | Lens 6-C | [c-06 #outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) |

---

## The code

We'll show the **three seams that carry the combination** — the aggregate's invariants, the payment Strategy-behind-a-Gateway, and one saga step with compensation + resilience. (Not the whole app; the boring CRUD is left as an exercise. 😉)

### Seam 1 — the `Order` aggregate defends its own invariants

**What you're looking at:** the rich domain model from Lens 6-E. Note the **private constructor** (the only birth is the `Place` [Factory](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#factory)), the **guarded state transitions** (there is *no* public `Status` setter), and the **domain-event buffer** the [Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) drains after commit.

```csharp
// DOMAIN floor · Ordering district. Every rule that must ALWAYS hold lives here — not in a service.
public sealed class Order // aggregate ROOT
{
    private readonly List<OrderLine> _lines = new();
    private readonly List<IDomainEvent> _events = new();   // drained by the UnitOfWork after commit

    public OrderId Id { get; }
    public CustomerId CustomerId { get; }                   // another aggregate — referenced BY ID
    public OrderStatus Status { get; private set; }         // NO public setter: transitions go through methods
    public Money Total { get; private set; }
    public IReadOnlyList<OrderLine> Lines => _lines;
    public IReadOnlyList<IDomainEvent> Events => _events;

    private Order(OrderId id, CustomerId customer)          // private: no invalid births
    {
        Id = id;
        CustomerId = customer;
        Status = OrderStatus.Draft;
        Total = Money.Zero(Currency.Usd);
    }

    // DDD Factory: the ONLY way to create a placed order — guaranteed valid and in a legal start state.
    public static Order Place(CustomerId customer, IReadOnlyList<CartItem> items)
    {
        if (items.Count == 0)
            throw new DomainException("Cannot place an order with no lines."); // invariant at birth

        var order = new Order(OrderId.New(), customer);
        foreach (var item in items)
            order.AddLine(item.Product, item.Quantity, item.UnitPrice);

        order.Status = OrderStatus.Placed;
        order.Raise(new OrderPlaced(order.Id, customer, order.Total, DateTimeOffset.UtcNow));
        return order;
    }

    private void AddLine(ProductId product, int qty, Money unitPrice)
    {
        if (Status != OrderStatus.Draft)
            throw new DomainException("Cannot add lines to an order that is already placed.");
        if (qty <= 0)
            throw new DomainException("Line quantity must be positive.");
        if (_lines.Count >= 100)
            throw new DomainException("An order cannot exceed 100 lines."); // aggregate invariant (root defends it)

        _lines.Add(new OrderLine(product, qty, unitPrice));
        Total = _lines.Aggregate(Money.Zero(Currency.Usd), (sum, l) => sum.Add(l.Subtotal));
    }

    // State transitions are GUARDED — an illegal transition throws instead of silently corrupting.
    public void MarkPaid(TransactionId txn)
    {
        if (Status != OrderStatus.Placed)
            throw new DomainException($"Only a placed order can be paid (was {Status})."); // the guard IS the invariant
        Status = OrderStatus.Paid;
        Raise(new OrderPaid(Id, txn, DateTimeOffset.UtcNow));
    }

    public void Confirm()
    {
        if (Status != OrderStatus.Paid)
            throw new DomainException($"Only a paid order can be confirmed (was {Status}).");
        Status = OrderStatus.Confirmed;
        Raise(new OrderConfirmed(Id, DateTimeOffset.UtcNow));
    }

    // Compensation target: undoing a placed-but-not-confirmed order is a first-class domain operation.
    public void Cancel(string reason)
    {
        if (Status == OrderStatus.Confirmed)
            throw new DomainException("A confirmed order cannot be cancelled — refund instead.");
        Status = OrderStatus.Cancelled;
        Raise(new OrderCancelled(Id, reason, DateTimeOffset.UtcNow));
    }

    private void Raise(IDomainEvent e) => _events.Add(e);
    public void ClearEvents() => _events.Clear();
}
```

The payoff: because `Status` has no public setter and every transition method guards its precondition, **"confirm an unpaid order" is not a bug you can write** — it throws at the source. That is the #1 -ility (correctness) enforced by *construction*, not by *review*.

**Rust makes "illegal states unrepresentable" a compile-time promise.** Where C# guards transitions with runtime `if`s, Rust can encode the state *in the type* — the **typestate** pattern — so calling `.confirm()` on an unpaid order simply **does not compile**:

```rust
use std::marker::PhantomData;

// The four legal states, as zero-sized marker types.
pub struct Draft;
pub struct Placed;
pub struct Paid;
pub struct Confirmed;

// The state parameter S rides along in the type — there is no runtime `status` field to corrupt.
pub struct Order<S> {
    id: OrderId,
    customer: CustomerId,
    lines: Vec<OrderLine>,
    total: Money,
    _state: PhantomData<S>,
}

impl Order<Draft> {
    pub fn new(customer: CustomerId) -> Self {
        Order { id: OrderId::new(), customer, lines: Vec::new(),
                total: Money::zero(Currency::Usd), _state: PhantomData }
    }

    pub fn add_line(&mut self, product: ProductId, qty: u32, unit: Money) -> Result<(), DomainError> {
        if qty == 0 { return Err(DomainError::NonPositiveQty); }
        if self.lines.len() >= 100 { return Err(DomainError::TooManyLines); }
        self.lines.push(OrderLine::new(product, qty, unit));
        self.total = self.lines.iter().try_fold(Money::zero(Currency::Usd), |s, l| s.add(l.subtotal()))?;
        Ok(())
    }

    // `place` CONSUMES the Draft and returns a Placed — the Draft value no longer exists to misuse.
    pub fn place(self) -> Result<Order<Placed>, DomainError> {
        if self.lines.is_empty() { return Err(DomainError::EmptyOrder); }
        Ok(self.transition())
    }
}

impl Order<Placed> {
    // Only a Placed order exposes `mark_paid`; a Draft simply has no such method.
    pub fn mark_paid(self, _txn: TransactionId) -> Order<Paid> { self.transition() }
}

impl Order<Paid> {
    pub fn confirm(self) -> Order<Confirmed> { self.transition() }
}

impl<S> Order<S> {
    // Private state-swap: reuses the data, only the phantom marker changes.
    fn transition<T>(self) -> Order<T> {
        Order { id: self.id, customer: self.customer, lines: self.lines,
                total: self.total, _state: PhantomData }
    }
}

// order.confirm()  on an Order<Draft>  ->  compile error: method not found.
// The bug isn't caught at runtime — it cannot be written.
```

**Takeaway:** same invariant, two grains — C# guards each transition with a runtime precondition; Rust *deletes the illegal transitions from the type's API entirely* by consuming `self` and moving to the next state type. Pick per language; the goal — *an invalid order is unconstructible* — is identical.

### Seam 2 — payment methods as Strategies behind one Gateway

**What you're looking at:** Lens 6-A. The domain owns a one-method **port** (`IPaymentGateway`); the concrete `PaymentGateway` is a tiny **router** that picks a per-method [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy); each strategy is an [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) to one vendor. Adding a method touches *only this district*.

```csharp
// DOMAIN floor · the port the domain OWNS. It says WHAT (charge/refund), never WHICH vendor.
public interface IPaymentGateway
{
    Task<PaymentResult> ChargeAsync(PaymentInstruction instruction, CancellationToken ct);
    Task RefundAsync(TransactionId txn, Money amount, CancellationToken ct);   // the compensation door
}

// Value objects that cross the seam — note the idempotency key rides WITH the instruction (Seam D).
public sealed record PaymentInstruction(
    OrderId Order, Money Amount, PaymentMethod Method, IdempotencyKey Key);

public abstract record PaymentResult
{
    public sealed record Captured(TransactionId Txn) : PaymentResult;
    public sealed record Declined(string Reason)     : PaymentResult;   // a business "no" — do NOT retry
}
// Transient/technical failures (timeout, 503) throw PaymentTransientException — THAT is what the retry sees.

// One interchangeable algorithm per method — the Strategy contract.
public interface IPaymentMethodStrategy
{
    PaymentMethod Method { get; }
    Task<PaymentResult> ChargeAsync(PaymentInstruction i, CancellationToken ct);
    Task RefundAsync(TransactionId txn, Money amount, CancellationToken ct);
}

// The Gateway is a Router (Lens 5 role): it owns NO payment logic, it only dispatches to the right strategy.
public sealed class PaymentGateway : IPaymentGateway
{
    private readonly IReadOnlyDictionary<PaymentMethod, IPaymentMethodStrategy> _strategies;

    public PaymentGateway(IEnumerable<IPaymentMethodStrategy> strategies) =>
        _strategies = strategies.ToDictionary(s => s.Method);   // registered via DI — see c-01 #dependency-injection

    public Task<PaymentResult> ChargeAsync(PaymentInstruction i, CancellationToken ct) =>
        Strategy(i.Method).ChargeAsync(i, ct);

    public Task RefundAsync(TransactionId txn, Money amount, CancellationToken ct) =>
        // refund routing omitted for brevity; in practice the method is recovered from the stored transaction.
        _strategies.Values.First().RefundAsync(txn, amount, ct);

    private IPaymentMethodStrategy Strategy(PaymentMethod m) =>
        _strategies.TryGetValue(m, out var s) ? s
            : throw new DomainException($"No payment strategy registered for {m}.");
}

// INFRASTRUCTURE floor · one Adapter, speaking Stripe's dialect. New method = new class like this + one DI line.
public sealed class StripeCardStrategy(IStripeClient stripe) : IPaymentMethodStrategy
{
    public PaymentMethod Method => PaymentMethod.Card;

    public async Task<PaymentResult> ChargeAsync(PaymentInstruction i, CancellationToken ct)
    {
        // The idempotency key is handed to Stripe so a retried charge is deduped BY THE PROVIDER (Seam D).
        var resp = await stripe.CreateChargeAsync(new StripeCharge(
            AmountMinor: i.Amount.AmountMinor, Currency: i.Amount.Currency.ToString(),
            IdempotencyKey: i.Key.Value), ct);

        return resp.Outcome switch
        {
            StripeOutcome.Succeeded => new PaymentResult.Captured(new TransactionId(resp.ChargeId)),
            StripeOutcome.CardDeclined => new PaymentResult.Declined(resp.DeclineReason),
            // A 5xx/timeout is TRANSIENT — throw so the resilience decorator (not the caller) decides to retry.
            _ => throw new PaymentTransientException(resp.RawStatus),
        };
    }

    public Task RefundAsync(TransactionId txn, Money amount, CancellationToken ct) =>
        stripe.CreateRefundAsync(txn.Value, amount.AmountMinor, ct);
}
```

The extensibility -ility is now *visible*: `StoreCreditStrategy` and `PayPalStrategy` are new files that implement the same interface and get one registration line each. The `PaymentGateway`, the `CheckoutOrchestrator`, and the entire `Order` aggregate **never change**. That's a seam earning its keep.

### Seam 3 — the saga step: compensation + resilience wrapped around the charge

**What you're looking at:** first the resilience [Decorator](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) (Seam D) — it *is* an `IPaymentGateway`, so it drops in transparently — then the [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) that runs steps forward and compensates in reverse (LIFO) on failure.

```csharp
// INFRASTRUCTURE floor · a Decorator: same port in, resilience added. Composition order (c-07): Timeout→Retry→Breaker.
public sealed class ResilientPaymentGateway(
    IPaymentGateway inner, ICircuitBreaker breaker, ILogger<ResilientPaymentGateway> log) : IPaymentGateway
{
    public async Task<PaymentResult> ChargeAsync(PaymentInstruction i, CancellationToken ct)
    {
        // Breaker OUTSIDE retry: if Stripe is clearly down, fail fast — don't retry into a dead provider.
        return await breaker.ExecuteAsync(async () =>
        {
            const int maxAttempts = 3;
            for (var attempt = 1; ; attempt++)
            {
                try
                {
                    // SAFE to retry: the idempotency key inside `i` means a duplicate charge is deduped upstream.
                    return await inner.ChargeAsync(i, ct);
                }
                catch (PaymentTransientException) when (attempt < maxAttempts)
                {
                    var delay = TimeSpan.FromMilliseconds(200 * Math.Pow(2, attempt - 1)); // exponential backoff
                    log.LogWarning("Charge attempt {Attempt} for {Order} failed transiently; retrying in {Delay}.",
                        attempt, i.Order, delay);
                    await Task.Delay(delay, ct);
                }
            }
        }, ct);
    }

    public Task RefundAsync(TransactionId txn, Money amount, CancellationToken ct) =>
        inner.RefundAsync(txn, amount, ct);
}

// APPLICATION floor · a step knows how to DO its thing and how to UNDO it. That pairing is the saga's whole trick.
public interface ISagaStep
{
    Task ExecuteAsync(CheckoutContext ctx, CancellationToken ct);
    Task CompensateAsync(CheckoutContext ctx, CancellationToken ct);   // must be idempotent + best-effort
}

public sealed class ChargePaymentStep(IPaymentGateway payments) : ISagaStep
{
    public async Task ExecuteAsync(CheckoutContext ctx, CancellationToken ct)
    {
        // Deterministic key: same order ⇒ same key ⇒ retries (here or in the gateway) never double-charge.
        var instruction = new PaymentInstruction(
            ctx.Order.Id, ctx.Order.Total, ctx.Method, IdempotencyKey.ForOrder(ctx.Order.Id));

        var result = await payments.ChargeAsync(instruction, ct);
        switch (result)
        {
            case PaymentResult.Captured c:
                ctx.Transaction = c.Txn;
                ctx.Order.MarkPaid(c.Txn);      // domain guard runs here — Placed → Paid only
                break;
            case PaymentResult.Declined d:
                throw new CheckoutFailedException($"Payment declined: {d.Reason}"); // triggers compensation
            default:
                throw new InvalidOperationException("Unhandled payment result.");
        }
    }

    // Undo a successful charge. Guarded so compensating a step that never captured is a no-op (idempotent).
    public Task CompensateAsync(CheckoutContext ctx, CancellationToken ct) =>
        ctx.Transaction is { } txn
            ? payments.RefundAsync(txn, ctx.Order.Total, ct)
            : Task.CompletedTask;
}

// APPLICATION floor · the Orchestrator (Lens 5). Forward through steps; on ANY failure, compensate completed ones LIFO.
public sealed class CheckoutOrchestrator(
    IReadOnlyList<ISagaStep> steps, IOrderRepository orders, IUnitOfWork uow, ILogger<CheckoutOrchestrator> log)
{
    public async Task<OrderId> CheckoutAsync(CustomerId customer, IReadOnlyList<CartItem> cart,
                                             PaymentMethod method, CancellationToken ct)
    {
        var order = Order.Place(customer, cart);            // aggregate factory: valid or it throws
        await orders.AddAsync(order, ct);
        await uow.CommitAsync(ct);                          // Placed order + OrderPlaced event, atomically (outbox)

        var ctx = new CheckoutContext(order, method);
        var done = new Stack<ISagaStep>();                  // remember what to undo, newest first

        try
        {
            foreach (var step in steps)                     // reserve → charge → confirm
            {
                await step.ExecuteAsync(ctx, ct);
                done.Push(step);
            }
            await uow.CommitAsync(ct);                      // Confirmed + OrderConfirmed, atomically
            return order.Id;
        }
        catch (Exception ex)
        {
            log.LogError(ex, "Checkout failed for {Order}; compensating {Count} completed step(s).",
                order.Id, done.Count);

            while (done.Count > 0)                          // LIFO: undo in reverse order
            {
                var step = done.Pop();
                try { await step.CompensateAsync(ctx, ct); }
                catch (Exception cex)
                {
                    // A failed compensation is an operational alarm, not a swallow — the flow stays torn until fixed.
                    log.LogCritical(cex, "COMPENSATION FAILED for {Step} on {Order}.", step.GetType().Name, order.Id);
                }
            }
            ctx.Order.Cancel(ex.Message);
            await uow.CommitAsync(ct);                       // Cancelled + OrderCancelled, atomically
            throw;
        }
    }
}
```

Trace the consistency story end-to-end: the `Order` **cannot** enter an illegal state (Seam 1); the charge **cannot** double-bill under retry (Seam D idempotency); and if any step throws, the orchestrator **undoes the completed ones in reverse** and cancels the order — leaving the system fully done or fully undone, never torn. Four independent guards, one -ility. 🛡️

---

## The trail

Read this table as *the reasoning replayed backwards* — every component points at the lens/force that summoned it.

| Component / Pattern | The lens / force that produced it | Why it's there |
| --- | --- | --- |
| `Order` **[Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate)** (rich, guarded) | L1 language → L6-E; #1 -ility | Invariants welded to the root so torn state is unconstructible |
| `Money` **[Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)** | L1 noun with no lifecycle | Amounts never drift; no float bugs ([c-05 #money](../part-c-design-patterns/c-05-enterprise-patterns.md#money)) |
| **[Domain Events](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event)** + **[Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox)** | L1 "something happened"; L6-C | Reliable publish; event ↔ data can't disagree |
| **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** behind a **[Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)** ([Adapter](../part-c-design-patterns/c-02-structural.md#adapter)) | L2 payment axis → L6-A; #2 -ility | New method = add a class, edit nothing |
| **[Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga)** (orchestration) + compensation | L2 process axis → L6-B; #1 -ility | Central, auditable undo path for partial failure |
| **[Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff)** + **[Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker)** + idempotency | L2 flaky provider → L6-D | Survive blips without double-charging |
| **[Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)** + **[Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work)** | L3 storage seam → L6-C | Load/save the aggregate whole; commit atomically |
| `Ordering` / `Payments` / `Inventory` **districts** | L4 slices | Change stays local; cross-talk by id + events |

**🧹 Deliberately NOT built (from Lens 7):** full [event sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing), [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) read models, an external workflow engine, and a distributed cross-service saga. Each is a *real* pattern for a *bigger* problem than the brief describes — deferred until a force actually demands it. **Restraint is a design decision too.**

---

## Takeaways

- 🏰 **The domain is the crown jewel here — model it *rich*, not anemic.** Invariants belong *on* the aggregate ([b-04 #invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants)); the classic failure mode is dumping them into a fat service, which is exactly the [anemic-domain anti-pattern](e-06-anti-patterns-and-smells.md). C# guards transitions at runtime; Rust's typestate makes the illegal ones *not compile* — same goal, two grains.
- 🥊 **Orchestration vs choreography is a real fork, and the top -ility decides it.** When correctness *is* the compensation logic, a central [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) orchestrator keeps the undo path in one auditable place. Choreography is for many autonomous teams with loose temporal coupling — a different problem than a one-team monolith checkout.
- 🔌 **Variation → seam → pattern is the whole method.** Payment method varies → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) behind a [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway); process varies → Saga; provider is flaky → [Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) + [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker). Lens 2 does the heavy lifting; Lens 6 just names the tools.
- ⚠️ **Retry without idempotency is a bug with a lawsuit attached.** If you retry a charge, the charge *must* be deduped by a deterministic key — the two ship together, always.
- 🧹 **Lens 7 is where you say "no."** Emitting domain events is not [event sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing); needing atomic writes is not [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs). Pay the saga tax only on the step a real transaction can't reach. Defer the rest.
- 🧭 And the mantra, one more time: **the takeaway isn't the code — it's the trail.** Every box in the design map above points back at the lens that produced it. Reproduce *that* on your own problem and you don't need to memorize a single pattern.

---

[← Prev: Case: URL Shortener](e-01-case-url-shortener.md) · **E · Combinations → Case: Order Checkout** · [Next: Case: Market-Data Ingestion Pipeline →](e-03-case-market-data-ingestion-pipeline.md)
