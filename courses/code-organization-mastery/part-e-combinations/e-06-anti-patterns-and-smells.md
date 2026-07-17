---
title: "Anti-Patterns & Smells"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-06"
summary: "The defensive catalog: a dozen structural smells, each traced to the force it violates (cohesion, coupling, connascence) and the exact lens that would have caught it — ending in a reusable smell → lens cheat sheet."
---

[← Prev: Case: Notification Service](e-05-case-notification-service.md) · **E · Combinations → Anti-Patterns & Smells** · [Next: The Playbook →](e-07-the-playbook.md)

# 🦨 Anti-Patterns & Smells

Every other lesson in this course has been about walking a trail forward: requirements → lenses → a design where every box points back to the force that produced it. This lesson is the same trail read **backwards**. 🔙

A code smell is nothing more mystical than *a trail that was never walked*. Somebody skipped a lens, and the structure took its revenge. So this is the negative-space catalog: the traps that appear when you **don't** reason with the method — and, precisely, **which lens would have caught each one before it hatched**. 🥚

> 🧠 **The frame:** a smell is never "ugly for aesthetic reasons." It is always a measurable violation of one of the three gauges from [Cohesion, Coupling & Connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md) — low cohesion, high coupling, or nasty connascence (remember: **strength × distance = pain**). Name the violated force, and the fix names itself, because each force is the *output* of a specific lens in the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md). Miss the lens, get the smell.

Keep the [software-city](../00-start-here/00-02-the-big-picture-map.md) in your head as you read — floors are layers, districts are slices, tactics are patterns, job-titles are role names. Most of these smells are just *bad urban planning*. 🏙️

**How to read each entry:** the smell (what you see) → why it hurts (which force) → the lens that catches it (+ the heuristic) → a short before → after. The [cheat sheet](#smell-to-lens-cheat-sheet) at the bottom is the reusable takeaway.

---

## God Object

🦸 **The smell.** One class that knows everything and does everything. `OrderManager` is 3,000 lines, has 60 methods, holds 25 fields, and reaches into pricing, tax, inventory, email, and the database. Opening it takes a deep breath; scrolling it takes a coffee. In the city, it's the one building that is *simultaneously* the power plant, the city hall, the hospital, and the sewage works. 🏢💥

**Why it hurts.** Two forces at once. **Cohesion is rock-bottom** (coincidental — it's a junk drawer of unrelated jobs), and **coupling is maxed** (everything depends on it, and it depends on everything, so it's the hub of a hairball). Its blast radius is the whole app: touch it, and every caller holds its breath.

**Which lens catches it.** **Lens 5 — Responsibilities & Role Names** is the tripwire: try to give it *one* job title. If the honest answer is "well, it manages the orders and also prices them and also emails people and also…", you've failed the naming test — and *"if you can't name it, it's doing too much."* **Lens 7 (Forces Check)** then does the splitting. The governing heuristics are [High Cohesion](../part-b-oo-foundations/b-02-grasp.md#high-cohesion) and SRP.

**Before → after.**

```csharp
// BEFORE: one deity, no name that fits
class OrderManager {
    void PriceOrder(...) { }
    void ApplyTax(...) { }
    void ReserveStock(...) { }
    void SendConfirmationEmail(...) { }
    void Save(...) { }
    // ...55 more methods
}

// AFTER: each responsibility gets a real role name (d-00), a Coordinator wires them
class PricingEngine        { Money Price(Cart cart); }
class TaxCalculator        { Money Tax(Money net, Region r); }
class InventoryRepository  { void Reserve(Sku sku, int qty); }
class OrderConfirmation    { void Notify(Order order); }   // a Notifier role
class OrderCoordinator {                                   // orchestrates the above
    Order Place(Cart cart) { /* price → tax → reserve → save → notify */ }
}
```

The deity becomes a neighborhood of named specialists coordinated by an [Orchestrator/Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) — each with a [role name](../part-d-lingo-concepts/d-00-what-is-a-role-name.md) that *forbids* it from accreting unrelated work.

---

## Anemic Domain Model

🩸 **The smell.** Your "domain objects" are bags of public getters and setters with no behavior. `Order` is a struct-in-disguise; every rule about orders lives in a fat `OrderService` that reaches in and mutates it from the outside. The nouns are hollow; the verbs all emigrated to a service layer.

**Why it hurts.** **Low cohesion** — the data and the rules that govern the data live in different buildings. And **connascence of meaning sprayed everywhere**: every service that touches `order.Status` must independently know the rules ("you can't ship an unpaid order"), so those rules get duplicated and drift. Worst of all, [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) can't be enforced, because anyone can set any field to anything — illegal states are freely representable.

**Which lens catches it.** **Lens 3 — Layers**: the domain layer is supposed to *hold behavior*, not just shuttle data. The DDD tactical patterns are the cure — an [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) or [Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) owns and protects its own invariants. Heuristics: [Tell, Don't Ask](../part-b-oo-foundations/b-04-principles-and-heuristics.md#tell-dont-ask) and [Information Expert](../part-b-oo-foundations/b-02-grasp.md#information-expert) — the object that *has* the data should *host* the behavior.

**Before → after.**

```csharp
// BEFORE: anemic — the service reaches in and hopes for the best
order.Status = OrderStatus.Shipped;   // did anyone check it was paid? who knows.

// AFTER: the aggregate guards its own invariant
class Order {
    public OrderStatus Status { get; private set; }   // setter is private
    public void Ship() {
        if (Status != OrderStatus.Paid)
            throw new InvalidOperationException("cannot ship an unpaid order");
        Status = OrderStatus.Shipped;
    }
}
```

The rule now has exactly one home. The service *tells* (`order.Ship()`) instead of *asking-then-poking*.

---

## Manageritis

🏷️ **The smell.** Every class is a `Manager`, `Helper`, `Util`, `Processor`, `Data`, or `Info`. `UserManager`, `DataHelper`, `OrderProcessor`, `StuffUtil`. These are non-names — job titles that describe no job. "Manager" is what you call the box when you don't know what's in it yet, and then never rename.

**Why it hurts.** A non-name is a **cohesion smell wearing a disguise**. A real role name *constrains* scope: nobody adds password-hashing to something called `SessionCache`, because it obviously doesn't belong. But `UserManager` welcomes *anything* user-adjacent — so it silently grows into a [God Object](#god-object). The vague name is the open door; low cohesion walks right in. 🚪

**Which lens catches it.** **Lens 5 — Responsibilities & Role Names**, via the role-name test in [What Is a Role Name](../part-d-lingo-concepts/d-00-what-is-a-role-name.md). If the name is `Manager`/`Helper`/`Util`, ask "what does it *actually* do?" and rename to the specific role: [Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository), [Processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) *(when it truly transforms a stream)*, [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine). Note the honest exception: [Manager](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) is a *legitimate* role when a thing genuinely owns the **lifecycle/ownership** of a resource (a `ConnectionManager` that opens, pools, and closes). The smell is `Manager`-as-junk-drawer, not `Manager`-as-lifecycle.

**Before → after.**

```
BEFORE                          AFTER  (each verb finds its real role)
UserManager                     UserRepository        (loads/saves users)
 ├─ CreateUser()                PasswordHasher        (hashes/verifies)
 ├─ HashPassword()              SessionCache          (holds live sessions)
 ├─ CacheSession()              SignupService         (the create-user use case)
 └─ SendWelcomeEmail()          WelcomeNotifier       (sends the email)
```

Four real names that each refuse to grow beyond their title.

---

## Big Ball of Mud

🫙 **The smell.** No discernible architecture. Everything talks to everything, there are no modules and no layers, and the folder structure is `src/` with 200 files that all `import` each other. You change a label in the UI and a nightly batch job explodes. The city has no zoning: a smelter next to a kindergarten next to a nightclub. 🏭🏫

**Why it hurts.** **Coupling is total and cohesion is unenforced.** Connascence sprawls with *unlimited distance* — and since **strength × distance = pain**, unlimited distance means unlimited pain. Nothing can be tested, deployed, or understood in isolation, because there is no "isolation" — there are no boundaries to isolate along.

**Which lens catches it.** **Lens 4 — Slices / Modules** is the missing step (there are no vertical feature boundaries), compounded by **Lens 3 — Layers** (no horizontal levels either). The structural cure is the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md): carve districts, give each a public front door, and make the dependencies point one way.

**Before → after.**

```
BEFORE: no districts            AFTER: slices (Lens 4) + layers (Lens 3)
src/                            src/
  everything.ts                   billing/       (api → domain → infra)
  more_stuff.ts                   catalog/       (api → domain → infra)
  (200 files, all ⇄ all)         notifications/ (api → domain → infra)
                                  shared-kernel/ (only stable, inward-facing types)
```

Once districts exist and roads run one direction, a change stays local instead of rippling through the whole city.

---

## Lasagna

🍝 **The smell.** *Too many layers*, and most of them do nothing. A single call travels `Controller → Service → Manager → Handler → Helper → Repository → DAO`, where five of those seven links just rename their argument and forward it. Layers for layers' sake.

**Why it hurts.** **Coupling multiplied by ceremony.** A one-field change has to be threaded through every pass-through layer (a mini [shotgun surgery](#shotgun-surgery)), and the same [connascence of algorithm](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence) is echoed at each hop. Indirection is a real tool — but here it buys *nothing*, and you pay the reading tax on every trace.

**Which lens catches it.** **Lens 3 — Layers**: a layer must mark a genuine change in *level of abstraction*. A layer that only forwards is not a level — it's noise. **Lens 7** then collapses the empty ones. Heuristics: [KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) — indirection must *earn its keep*.

**Before → after.**

```
BEFORE: 7 layers, 5 of them pass-through     AFTER: 3 layers that each mean something
Controller → Service → Manager → Handler     Api        (translate transport ↔ domain)
   → Helper → Repository → DAO                Domain     (the actual rules)
                                              Infra      (persistence, I/O — via ports)
```

Three floors that each change the level of abstraction beat seven that mostly repaint it.

---

## Ravioli

🥟 **The smell.** The mirror image of the God Object, over-corrected. Decomposition taken so far that you have hundreds of one-method classes — `AddOneToNumberProvider`, `NumberIncrementStrategyFactory` — and to read a single code path you open forty files. Each tiny object is *locally* fine and *globally* incomprehensible.

**Why it hurts.** Per-class cohesion looks "high," but the **behavior is fragmented**: understanding one flow means reassembling scattered crumbs, which is high *cognitive* coupling — [connascence of algorithm](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence) smeared across dozens of files with terrible locality. Navigation cost explodes; the design is "flexible" in a way nobody asked for.

**Which lens catches it.** **Lens 3 / Lens 7 — the granularity dial.** Ravioli and [Lasagna](#lasagna) are the same knob turned the wrong way: decomposition should stop at *meaningful* units, not atomize past them. Heuristic: [KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) — don't split what has no reason to vary independently.

**Before → after.**

```csharp
// BEFORE: twelve micro-classes to compute a price (each with one method)
new BasePriceProvider(); new DiscountApplierStrategy(); new TaxAdderService(); /* ... */

// AFTER: one cohesive policy with private helpers — flow readable top to bottom
class PricingPolicy {
    public Money Price(Cart cart) {
        var net = BasePrice(cart);          // private
        net = ApplyDiscounts(net, cart);    // private
        return AddTax(net, cart.Region);    // private
    }
}
```

Group by *cohesive behavior*, not by "smallest possible chunk."

---

## Circular Dependencies

🔄 **The smell.** `A` needs `B`, and `B` needs `A`. Module `orders` imports `billing`; `billing` imports `orders`. In C# you get initialization-order landmines; in Rust the compiler simply refuses (and, refreshingly, tells you to your face). Two districts whose only roads loop back into each other. 🛣️

**Why it hurts.** It **violates the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)**: dependencies must point one direction, inward toward stable abstractions. A cycle means the two modules are secretly *one* tangled unit — you can't build, test, or reason about either alone. It's [high coupling](../part-b-oo-foundations/b-02-grasp.md#low-coupling) with no escape hatch.

**Which lens catches it.** **Lens 3 — Layers** plus the Dependency Rule, resolved with **Dependency Inversion**: break the cycle by introducing a port (an interface) owned by the *consumer*, or by hoisting the shared type down into a lower layer both depend on. The seam is then wired with [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection).

**Before → after.**

```
BEFORE:  orders ⇄ billing              AFTER:  orders → IPaymentPort ← billing
(orders calls billing;                 (orders' domain OWNS the port interface;
 billing calls back into orders)        billing IMPLEMENTS it; the arrow now
                                         points one way — inward)
```

Invert the nasty back-edge into an interface the domain owns, and the cycle straightens into a line.

---

## Over-Engineering

🔮 **The smell.** Speculative generality and premature abstraction: `AbstractSingletonProxyFactoryBean`. A [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) interface with *exactly one* implementation. A config-driven plugin system for a feature that will only ever have one case. `<T>`-everything "for future flexibility." Architecture astronautics — building the on-ramp for traffic that never comes. 🚀

**Why it hurts.** Every speculative seam is **coupling and indirection you pay for *today*** to absorb a variation that may never arrive. Readers pay the abstraction tax on every trace; the [connascence of algorithm](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence) just hides behind needless indirection instead of disappearing. You bought insurance for an accident that isn't going to happen.

**Which lens catches it.** **Lens 2 — Axes of Change** is the guard: a seam is justified *only* by **real** variation, and speculative variation must be **deferred**. **Lens 7** then *collapses* speculative generality on sight. Heuristics: [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) and [How to Choose a Pattern](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) — *never add a pattern without a force pushing for it.* (A [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) with one impl or an [Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) that builds one product family is pattern cosplay.)

**Before → after.**

```csharp
// BEFORE: an interface + factory + DI for a single, never-varying behavior
interface IShippingStrategy { Money Cost(Parcel p); }
class StandardShipping : IShippingStrategy { /* the only impl, ever */ }
class ShippingStrategyFactory { IShippingStrategy Create() => new StandardShipping(); }

// AFTER: just do the thing; add the seam the DAY a second carrier appears
Money ShippingCost(Parcel p) => Money.Of(p.Weight * 0.5m);
```

The seam is cheap to add later and expensive to carry now — so carry it *later*.

---

## Primitive Obsession

🔢 **The smell.** Money is a `decimal`, an email is a `string`, a user id is a bare `int`, a quantity is an `int`. The rules that make a value *valid* are scattered wherever the primitive is used. And signatures like `Transfer(decimal amount, string currency, string from, string to)` invite the classic 3 a.m. bug: two `string` args silently transposed.

**Why it hurts.** **Connascence of meaning** (what does this `string` *mean*?) plus **connascence of position** (transposable same-typed args) sprayed across the whole codebase. The validation that should live in one place gets duplicated at every use site, so cohesion craters and the rules drift out of sync.

**Which lens catches it.** **Lens 5 — Responsibilities & Role Names**: a value that carries rules deserves its own *type* — a [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object). Heuristics: [Value vs Entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity) and *make illegal states unrepresentable*. The canonical example even has its own pattern: [Money](../part-c-design-patterns/c-05-enterprise-patterns.md#money).

**Before → after.**

```rust
// BEFORE: two bare strings, trivially swappable, validated who-knows-where
fn transfer(amount: f64, currency: &str, from: &str, to: &str) { /* ... */ }

// AFTER: newtypes make the meaning (and the validity) part of the type
struct Money { minor_units: i64, currency: Currency }   // constructed valid, or not at all
struct AccountId(Uuid);
fn transfer(amount: Money, from: AccountId, to: AccountId) { /* can't swap Money & AccountId */ }
```

The compiler now rejects the transposition that used to reach production.

---

## Temporal Coupling

⏱️ **The smell.** Methods that must be called in a hidden order, or it breaks. `conn.Init(); conn.Configure(); conn.Open(); conn.Send(x);` — forget one, or reorder two, and you get a null, a panic, or corrupt state. The correct sequence lives only in a senior engineer's head (and a Slack thread from 2019).

**Why it hurts.** This is **[connascence of order](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence)** — one of the *dynamic* forms, which are the nastiest, because it is **invisible in the type signature** and only detonates at runtime. Callers are coupled to an implicit protocol nothing in the API tells them about.

**Which lens catches it.** **Lens 7 — Forces Check**, reading the connascence gauge from [b-03](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md). The fix is to make misuse *impossible*: a constructor that establishes all invariants at once, a [Builder](../part-c-design-patterns/c-01-creational.md#builder) that hands back a ready-to-use object, or a type-state ([State](../part-c-design-patterns/c-03-behavioral.md#state)) design that encodes the order in the types themselves. Turn *connascence of order* into *connascence of type* — which the compiler checks for free.

**Before → after.**

```rust
// BEFORE: must call open() before send() — nothing stops you from getting it wrong
let mut c = Connection::new(addr);
c.open()?;            // forget this and send() panics
c.send(&msg)?;

// AFTER: type-state — send() only exists on an already-open connection
let open: OpenConnection = Connection::new(addr).open()?;  // the ONLY way to get one
open.send(&msg)?;                                          // ordering enforced by types
```

You can no longer call `send` in the wrong order, because in the wrong order the method doesn't exist.

---

## Shotgun Surgery

🔫 **The smell.** One conceptual change forces edits in a dozen scattered places. Add a field to "order" and you touch 14 files across 6 folders. Change the sales-tax rule and you hunt it down in eight copies. The change you want to make and the code that implements it are inversely located.

**Why it hurts.** A single responsibility has been **smeared across many modules** — so the *concept* has low cohesion even if each class looks tidy — and every one of those modules is coupled to the same detail. It's connascence with *awful* locality: huge distance, so (**strength × distance = pain**) huge pain, every single time the concept changes.

**Which lens catches it.** **Lens 4 — Slices** and **Lens 5 — Responsibilities**: the concept has no single home, so give it one. Heuristic: [Information Expert](../part-b-oo-foundations/b-02-grasp.md#information-expert) — gather the scattered rule into the one module that owns that information, restoring [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion).

**Before → after.**

```
BEFORE: the tax rate lives in 8 files      AFTER: one home, one edit
CartService     (rate hardcoded)           class TaxPolicy {
CheckoutService (rate hardcoded)             Money Apply(Money net, Region r);
InvoicePrinter  (rate hardcoded)           }  // every caller asks TaxPolicy;
ReportBuilder   (rate hardcoded)              // changing the rate touches ONE file
... 4 more ...
```

---

## Feature Envy

😍 **The smell.** A method sits in class `A` but spends all its time rummaging through class `B`'s data. `ShippingService.IsEligible(order)` reaches through `order.Customer.Address.Country` and `order.Customer.Tier` to make its decision. The method is more interested in another object's guts than in its own.

**Why it hurts.** Behavior placed *away* from the data it uses is **low cohesion + high coupling** at once. It usually drags a Law-of-Demeter train-wreck (`a.b.c.d`) along with it, which leaks `B`'s internal structure across the boundary — [connascence of structure](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#connascence) where there should be an opaque wall. Change `Customer`'s shape and the envious method three modules away breaks.

**Which lens catches it.** **Lens 5 — Responsibilities & Role Names**: [Information Expert](../part-b-oo-foundations/b-02-grasp.md#information-expert) says the class that *owns the data* should *own the behavior*. Heuristics: [Tell, Don't Ask](../part-b-oo-foundations/b-04-principles-and-heuristics.md#tell-dont-ask) and [Law of Demeter](../part-b-oo-foundations/b-04-principles-and-heuristics.md#law-of-demeter) — move the method to the data's home.

**Before → after.**

```csharp
// BEFORE: the service reaches through three dots into another object's insides
class ShippingService {
    bool IsEligibleForFreeShipping(Order o) =>
        o.Customer.Address.Country == "US" && o.Customer.Tier == Tier.Gold;
}

// AFTER: the behavior moves to the object that has the data
class Order {
    public bool IsEligibleForFreeShipping() =>
        Customer.IsDomestic && Customer.Tier == Tier.Gold;   // ask Customer, don't grope it
}
```

The method goes home to the data, the train-wreck disappears, and `Customer` can change its internals in peace.

---

## Smell-to-lens cheat sheet

The reusable takeaway 📇 — one row per smell: the force it violates, the lens that would have caught it, and the heuristic that fixes it. (The [Playbook](e-07-the-playbook.md) leans on this table.)

| 🦨 Smell | Force it violates | Lens that catches it | Heuristic / fix |
|---|---|---|---|
| [God Object](#god-object) | Low cohesion + high coupling | **Lens 5** role-name test → **Lens 7** split | High Cohesion / SRP → named specialists + a coordinator |
| [Anemic Domain Model](#anemic-domain-model) | Low cohesion; connascence of meaning | **Lens 3** (domain holds behavior) | Tell Don't Ask; Entity/Aggregate owns its invariants |
| [Manageritis](#manageritis) | Low cohesion (vague name = open door) | **Lens 5** role names | Rename to a real role (Repository/Engine/Notifier) |
| [Big Ball of Mud](#big-ball-of-mud) | Total coupling, unbounded distance | **Lens 4** slices (+ **Lens 3** layers) | Carve districts; enforce the Dependency Rule |
| [Lasagna](#lasagna) | Coupling × ceremony (empty layers) | **Lens 3** layers → **Lens 7** collapse | KISS/YAGNI; a layer must change abstraction level |
| [Ravioli](#ravioli) | Fragmented behavior; cognitive coupling | **Lens 3 / 7** granularity dial | KISS; group by cohesive behavior, not tiny chunks |
| [Circular Dependencies](#circular-dependencies) | Bidirectional coupling; cycle | **Lens 3** + Dependency Rule | Dependency Inversion — a port owned by the consumer |
| [Over-Engineering](#over-engineering) | Speculative coupling/indirection | **Lens 2** (real vs speculative) → **Lens 7** collapse | YAGNI; no pattern without a force |
| [Primitive Obsession](#primitive-obsession) | Connascence of meaning + position | **Lens 5** (a value deserves a type) | Value Object / newtype; illegal states unrepresentable |
| [Temporal Coupling](#temporal-coupling) | Connascence of order (dynamic) | **Lens 7** connascence gauge | Type-state / builder — turn order-connascence into type-connascence |
| [Shotgun Surgery](#shotgun-surgery) | Concept-level low cohesion; distance | **Lens 4** + **Lens 5** | Information Expert — gather the concept into one home |
| [Feature Envy](#feature-envy) | Low cohesion + Demeter coupling | **Lens 5** responsibilities | Information Expert; move behavior to the data owner |

---

## 🎁 Takeaways

- **A smell is a trail that was never walked.** Every one of these traps is a specific lens that got skipped, and the structure charged interest. Read the smell, name the missing lens, walk it now.
- **Name the force, and the fix names itself.** Reduce every smell to one of the three gauges — [low cohesion, high coupling, or bad connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md) — and the remedy stops being taste and becomes mechanics.
- **The two extremes have the same cause.** [God Object](#god-object) ↔ [Ravioli](#ravioli), and [Lasagna](#lasagna) ↔ under-layering, are the *same dial* set wrong. Decomposition is a target you can overshoot, not a direction you push forever.
- **Vague names are the gateway drug.** [Manageritis](#manageritis) is how a `UserManager` quietly becomes a God Object. A precise [role name](../part-d-lingo-concepts/d-00-what-is-a-role-name.md) is a fence that keeps unrelated work out.
- **Push the cost of speculation to the future.** [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) isn't laziness — a seam is cheap to add the day a real [axis of change](../00-start-here/00-03-the-decomposition-method.md) appears, and expensive to carry every day before then.
- **When in doubt, make misuse impossible.** [Primitive Obsession](#primitive-obsession) and [Temporal Coupling](#temporal-coupling) both dissolve when you let the type system carry the invariant instead of a comment or a Slack thread.

[← Prev: Case: Notification Service](e-05-case-notification-service.md) · **E · Combinations → Anti-Patterns & Smells** · [Next: The Playbook →](e-07-the-playbook.md)
