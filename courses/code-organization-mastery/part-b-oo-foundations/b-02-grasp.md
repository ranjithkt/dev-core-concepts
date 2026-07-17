---
title: "GRASP: Assigning Responsibilities Well"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-02"
summary: "The nine GRASP patterns as the thinking tool behind Lens 5 — a checklist of questions for 'who should own this responsibility?', including why we invent role names (Engine, Repository) that aren't domain nouns at all."
---

[← Prev: SOLID](b-01-solid.md) · **B · OO Foundations → GRASP** · [Next: Cohesion, Coupling & Connascence →](b-03-cohesion-coupling-connascence.md)

# 🤝 GRASP: Assigning Responsibilities Well

SOLID told you what a *well-shaped* class looks like. But it left the hardest question unanswered: when you're staring at a brand-new responsibility — "someone has to calculate the order total" — **which object should own it?** Put it on the `Order`? The `Customer`? A new `TotalCalculator`? SOLID shrugs. That's a *responsibility-assignment* question, and it has its own toolkit: **GRASP** — General Responsibility Assignment Software Patterns, coined by Craig Larman.

GRASP is nine patterns, but don't file them next to Strategy and Adapter — they're a different *kind* of thing. The [Part C patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) are *tactics* (specific class arrangements). GRASP patterns are **principles for deciding where behavior goes** — they're the reasoning you run *before* you reach for a tactic. 🧭

That makes GRASP the beating heart of **Lens 5 (Responsibilities & Role Names)** in the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md). Lens 5 asks *"what is each component's one job, and what role name captures it?"* GRASP is literally the set of questions you ask to *answer* that. Read each pattern below as **a question you ask about a responsibility**, and the whole thing turns from nine memorized names into one habit: *"okay, who should own this — and why?"* 🎯

> 🧠 **The frame for the whole lesson:** every GRASP pattern is a rule for **minimizing future pain** — either by putting behavior where the data already lives (less coupling), or by *inventing* a home for behavior that has no natural owner (more cohesion). The last four patterns are especially about that invention — and they're why your codebase is full of `Engine`s and `Repository`s that the business has never heard of.

---

## Information Expert

**The question it answers:** *"Who has the data needed to fulfill this responsibility?"* — assign the responsibility to the class that already holds the information.

This is the **default move**, the one you try first. If computing an order's total requires the line items, and the `Order` holds the line items, then `Order.Total()` is the obvious home. Dragging the line items *out* of the `Order` into some external `TotalCalculator` just so it can add them up is a code smell: you've separated data from the behavior that belongs to it, creating coupling and an [anemic model](b-04-principles-and-heuristics.md#tell-dont-ask).

```csharp
public sealed class Order
{
    private readonly List<LineItem> _lines;

    // Information Expert: Order owns the lines, so Order owns the total.
    // The data and the behavior that needs it live together — low coupling, high cohesion.
    public Money Total() => _lines.Aggregate(Money.Zero, (sum, line) => sum + line.Subtotal());
}

public sealed record LineItem(Product Product, int Quantity)
{
    // Same principle one level down: the line has the price and quantity, so it computes its subtotal.
    public Money Subtotal() => Product.Price * Quantity;
}
```

**When you'd override it:** Information Expert is a *default*, not a law. If honoring it would force a domain object to reach into the database or talk to a vendor (violating the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)), you *don't* pile that on the expert — you invent a home for it (see [Pure Fabrication](#pure-fabrication)). "The object with the data" is the first answer, checked against the other patterns.

---

## Creator

**The question it answers:** *"Who should be responsible for creating instances of class `X`?"*

Assign creation of `X` to a class `B` if `B` **aggregates**, **contains**, **records**, or **closely uses** `X`, or has the data to initialize it. An `Order` creates its own `LineItem`s because it contains them; it would be weird for a `Customer` or a random `Factory` to reach in and mint line items for someone else's order.

```csharp
public sealed class Order
{
    private readonly List<LineItem> _lines = new();

    // Creator: Order CONTAINS LineItems and has the data to build them, so Order creates them.
    public void AddProduct(Product product, int quantity) =>
        _lines.Add(new LineItem(product, quantity));   // creation lives with the container
}
```

**When you'd override it:** when construction is genuinely *complex* (many steps, validation, assembling a whole graph), creation earns its own home — a **Builder** or **Factory** ([c-01](../part-c-design-patterns/c-01-creational.md#factory-method)). Creator tells you the *default* owner; complexity is the force that promotes creation into a dedicated pattern.

---

## Controller

**The question it answers:** *"What first object beyond the UI layer receives and coordinates a system operation?"*

When a request arrives from outside (an HTTP call, a CLI command, a button click), *something* has to be the first non-UI object that catches it and orchestrates the response — without *being* the UI and without *being* the domain. That's the **Controller**: a use-case coordinator. Crucially, it should **delegate**, not *do* — it knows the *steps*, the domain objects do the *work*. A Controller that starts calculating totals and formatting emails itself is quietly mutating into a [god class](b-01-solid.md#single-responsibility-principle-srp).

```csharp
// Controller: the first non-UI object for the "checkout" system operation.
// It COORDINATES (knows the steps) and DELEGATES (domain does the work).
public sealed class CheckoutController(Cart cart, IPaymentGateway payments, IOrderRepository orders)
{
    public async Task<Receipt> Checkout(CustomerId customer, CancellationToken ct)
    {
        var order   = Order.FromCart(cart, customer);          // domain creates
        var total   = order.Total();                           // domain computes (Information Expert)
        var payment = await payments.Charge(total, customer, ct); // out through a port
        await orders.Save(order, ct);                          // out through a port
        return Receipt.For(order, payment);
    }
}
```

This is the [`Coordinator`/`Service` role name](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) from Part D — GRASP's Controller is *why that role name exists*.

---

## Low Coupling

**The question it answers:** *"Of the possible places to put this responsibility, which choice creates the fewest, weakest dependencies?"*

Coupling is how tightly one element is bound to others; the more an object knows about others, the more a change ripples. Low Coupling is an **evaluative** pattern — it doesn't hand you an owner, it *scores* the candidates. When two assignments both work, pick the one that leaves fewer arrows on the diagram. It's the same force [DIP](b-01-solid.md#dependency-inversion-principle-dip) serves at the class level, and we measure it precisely — including the sharper vocabulary of **connascence** — in [b-03](b-03-cohesion-coupling-connascence.md#coupling).

**The reasoning move:** whenever you're about to make object A call into object B, C, and D to get something done, ask *"could this responsibility live somewhere that already knows B, C, and D — so A only has to know one thing?"* Often the answer invents an [Indirection](#indirection).

---

## High Cohesion

**The question it answers:** *"Does this responsibility *belong* with the others already on this class — do they form one focused job?"*

Cohesion is how single-purpose a class is. High Cohesion is Low Coupling's partner: also **evaluative**, also a tie-breaker. If assigning a responsibility to `Order` would make `Order` also know about tax jurisdictions, currency exchange rates, and PDF rendering, that's *low* cohesion — the responsibility doesn't belong there even if `Order` happens to have some of the data. High Cohesion is [SRP](b-01-solid.md#single-responsibility-principle-srp) seen from the responsibility-assignment side, and we measure it (with the cohesion *types*, from coincidental to functional) in [b-03](b-03-cohesion-coupling-connascence.md#cohesion).

> 💡 Low Coupling and High Cohesion are the two GRASP patterns you consult on *every* decision — they're the forces the other seven are trying to satisfy. They're also exactly what **Lens 7 (Forces Check)** re-examines. GRASP and Lens 7 are looking at the same two dials from different ends of the process.

---

## Polymorphism

**The question it answers:** *"How should I handle behavior that varies by type — without a `switch` on a type tag?"*

When related alternatives differ by *kind* (payment methods, shipping rates, file formats), assign the varying behavior to the types themselves via a polymorphic operation, rather than testing the type in a conditional. This is the GRASP framing of the [Polymorphism pillar](b-00-oo-pillars-in-practice.md#polymorphism) and the engine of the [Strategy pattern](../part-c-design-patterns/c-03-behavioral.md#strategy). GRASP's contribution is to name it as a **responsibility-assignment decision**: *the responsibility for "how a credit-card payment behaves" belongs to the `CreditCardPayment` type, not to a central `if`.*

```csharp
// GRASP Polymorphism: each payment type OWNS its own behavior. No central switch.
public interface IPayment { PaymentResult Settle(Money amount); }

public sealed class CreditCardPayment(CardDetails card) : IPayment { public PaymentResult Settle(Money a) => /* ... */; }
public sealed class WalletPayment(WalletId wallet)      : IPayment { public PaymentResult Settle(Money a) => /* ... */; }
// New payment method? New class. The code that calls Settle() never changes. (Hello, OCP.)
```

---

## Pure Fabrication

**The question it answers:** *"This responsibility doesn't belong to *any* domain object — where do I put it without wrecking cohesion?"*

Here's where GRASP gets philosophically interesting. 🧠 Sometimes a responsibility has **no good domain home**. Saving an `Order` to a database is a real responsibility — but it's *not* the `Order`'s job (an `Order` shouldn't know SQL; that breaks the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) and tanks cohesion). So you **fabricate** a class that doesn't correspond to any noun in the business's vocabulary: a `Repository`.

That's the deep answer to a question beginners always ask: *"why is my codebase full of classes the business never mentions — `Repository`, `Engine`, `Mapper`, `Gateway`, `Service`?"* Because **Information Expert isn't always satisfiable without violating cohesion or the Dependency Rule**, so we *invent* homes for behavior. Those invented homes are [Pure Fabrications](../part-d-lingo-concepts/d-00-what-is-a-role-name.md), and Part D is an entire catalog of the good ones and what each *promises*.

```csharp
// PURE FABRICATION: "OrderRepository" is not a domain concept — the business never says
// "repository." We invented it so persistence has a cohesive home and Order stays pure.
public interface IOrderRepository
{
    void Save(Order order);
    Order? FindById(OrderId id);
}
```

> 🎭 This is the single most under-taught idea in OO: **your best class names are often *not* nouns from the requirement.** The requirement says "orders," "customers," "prices." Your codebase also needs `PricingEngine`, `OrderRepository`, `CheckoutCoordinator` — fabrications that exist purely to keep responsibilities cohesive and dependencies pointing the right way. Naming them well is [Lens 5](../00-start-here/00-03-the-decomposition-method.md); the vocabulary of role names is [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).

**When it's misused:** fabricating *too eagerly* — a `OrderTotalCalculationServiceManager` when `Order.Total()` (Information Expert) would do fine. Fabrication is the escape hatch for when the natural home is genuinely bad, not a license to scatter behavior into a fog of `Service` classes. That over-fabrication smell is exactly what [Lens 7](../00-start-here/00-03-the-decomposition-method.md) and the [anemic-domain anti-pattern](../part-e-combinations/e-06-anti-patterns-and-smells.md) catch.

---

## Indirection

**The question it answers:** *"How do I keep two things from depending on each other directly — so a change in one doesn't ripple to the other?"*

Introduce an **intermediate** object to mediate between two components, so they don't couple directly. This is the "add a level of indirection" move that fixes almost everything (and, over-applied, causes the *other* half of problems 😅). An [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) is Indirection between your code and a foreign API; a [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) is Indirection to an external system; a `Mediator` is Indirection between peers.

Indirection is the *mechanism* behind many Pure Fabrications: the reason we fabricate an `IOrderRepository` is to put an **indirection** between the domain and the database, so neither depends on the other directly — they both depend on the abstraction ([DIP](b-01-solid.md#dependency-inversion-principle-dip) again). Pure Fabrication says *"invent a home"*; Indirection says *"put it between them so they decouple."* They usually travel together.

> ⚠️ The over-application warning writes itself: *"All problems in computer science can be solved by another level of indirection… except the problem of too many levels of indirection."* Each hop you add is a hop the next reader has to trace. [Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter) and [KISS](b-04-principles-and-heuristics.md#dry-kiss-yagni) are the counter-forces.

---

## Protected Variations

**The question it answers:** *"Where are the points of predicted instability, and how do I wrap them so change doesn't ripple?"*

Identify the places likely to change, and build a **stable interface** around them. This is the grand unifying GRASP pattern — it's the *why* behind [OCP](b-01-solid.md#open-closed-principle-ocp), [DIP](b-01-solid.md#dependency-inversion-principle-dip), Polymorphism, and Indirection. All of them are *techniques* for achieving Protected Variations: you find an [axis of change (Lens 2)](../00-start-here/00-03-the-decomposition-method.md) and put a stable seam across it so the variation is quarantined.

```csharp
// PROTECTED VARIATIONS: tax rules vary by jurisdiction and change yearly.
// Wrap that instability behind a stable interface; the rest of the system is protected.
public interface ITaxPolicy { Money TaxFor(Order order); }

// 2026 rules, US-CA rules, EU-VAT rules… each a plug-in. Order and Checkout never change
// when the tax code does. The variation is trapped behind the seam.
public sealed class Checkout(ITaxPolicy tax)
{
    public Money GrandTotal(Order order) => order.Total() + tax.TaxFor(order);
}
```

**The reasoning move — and its restraint:** protect the variations that are *likely* (Lens 2's "varies now" or "plausibly soon"), and let [Lens 7's YAGNI](../00-start-here/00-03-the-decomposition-method.md) veto the speculative ones. A seam guarding a variation that never comes is just [over-engineering](b-04-principles-and-heuristics.md#dry-kiss-yagni) wearing a principle's badge. 🎗️

---

## 🧵 GRASP as the Lens-5 answer key

Line the nine up and you can see they aren't a random grab-bag — they're a **decision procedure**, running from "the obvious default" to "the sophisticated escape hatches," all refereed by two forces:

| GRASP pattern | The question it answers | Kind |
| --- | --- | --- |
| **Information Expert** | who has the data? (try this first) | default assignment |
| **Creator** | who contains/uses it, so should build it? | default assignment |
| **Controller** | who catches the system operation? | default assignment |
| **Polymorphism** | who owns behavior that varies by type? | assignment via types |
| **Pure Fabrication** | where does homeless behavior go? | *invent* a home |
| **Indirection** | how do I decouple two things? | *insert* a mediator |
| **Protected Variations** | how do I quarantine predicted change? | *wrap* the instability |
| **Low Coupling** | which choice adds the fewest dependencies? | **evaluative force** |
| **High Cohesion** | which choice keeps jobs focused? | **evaluative force** |

Run it as a loop: try **Information Expert / Creator / Controller** for the obvious owner; if that owner would break cohesion or the Dependency Rule, reach for **Pure Fabrication + Indirection** to invent a home; if the responsibility is about *change*, apply **Protected Variations** (via Polymorphism/OCP/DIP); and score every candidate against **Low Coupling + High Cohesion**. That *is* Lens 5 — and the low-coupling/high-cohesion scoring is the same dial [Lens 7](b-03-cohesion-coupling-connascence.md) turns.

And the biggest takeaway for reading real codebases: **the classes that aren't in the requirements are Pure Fabrications**, and they're features, not noise. When you see an `Engine`, a `Repository`, a `Coordinator` — that's a developer who reached Information Expert, found it wanting, and *fabricated a cohesive home*. Part D teaches you to name those homes well. 🏷️

## 🎁 Takeaways

- GRASP answers the question SOLID skips: **who should own this responsibility?** It's the thinking tool behind **Lens 5**.
- Try the **defaults first**: Information Expert (who has the data), Creator (who contains it), Controller (who catches the operation).
- When no domain object is a good home, **Pure Fabrication** invents one and **Indirection** decouples through it — this is *why* your codebase has `Repository`, `Engine`, `Gateway` that the business never named.
- **Protected Variations** is the umbrella over OCP/DIP/Polymorphism: wrap predicted change behind a stable seam (and let YAGNI veto the speculative ones).
- **Low Coupling** and **High Cohesion** aren't steps — they're the two forces that referee every choice, and they're exactly what **Lens 7** re-checks.

Next, we make Low Coupling and High Cohesion *precise* — with measurable types and the sharp vocabulary of **connascence** — so Lens 7 has real instruments, not just vibes. 📏

---

[← Prev: SOLID](b-01-solid.md) · **B · OO Foundations → GRASP** · [Next: Cohesion, Coupling & Connascence →](b-03-cohesion-coupling-connascence.md)
