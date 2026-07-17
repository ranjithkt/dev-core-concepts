---
title: "The Big-Picture Map: Layers vs Modules vs Patterns vs Lingo"
course: "Code Organization Mastery"
part: "00 · Start Here"
lesson: "00-02"
summary: "The four organizing concepts are orthogonal — different questions about the same design, not competing choices. Here's how they stack."
---

[← Prev: Welcome & How to Use](00-01-welcome-and-how-to-use.md) · **00 · Start Here → The Big-Picture Map** · [Next: The Decomposition Method →](00-03-the-decomposition-method.md)

# 🗺️ The Big-Picture Map

If you've ever thought *"wait, is a Pipeline an alternative to using layers? Is a Repository a pattern or a layer or a…?"* — this lesson is the one that untangles it. Once you see that these are **four different questions**, not four items on a menu, most of your confusion evaporates. 🌫️➡️☀️

## 🏙️ The software city

Picture a codebase as a **city**. It helps to have one metaphor we reuse everywhere, so here it is:

- 🏢 **Floors of a building = Layers.** Higher floors are more abstract/stable (the business rules); the ground floor and basement are the volatile plumbing (databases, HTTP, vendors).
- 🏙️ **Districts = Modules / Slices.** The Billing district, the Auth district, the Checkout district. A district cuts *vertically* through every floor.
- ♟️ **Named tactics = Design Patterns.** A specific move you make at the class/object level to solve a recurring micro-problem.
- 💼 **Job titles on business cards = Lingo / Role concepts.** "Engine", "Pipeline", "Gateway". A title tells you what a component is *responsible for* — and it's usually a small *team of patterns* working under one title.

A component with a **job title** works on a **floor**, in a **district**, using **tactics**. Four independent facts about one thing. Keep that sentence; it's the whole lesson.

## The four concepts, crisply

### 1️⃣ Layer — *"what kind of code is this?"*

A **layer** is a **horizontal** slice by **level of abstraction / technical concern**, governed by a **dependency rule**. Classic floors, top (abstract, stable) to bottom (concrete, volatile):

- **Presentation** — talks to humans/other systems (UI, controllers, CLI).
- **Application** — orchestrates use cases; knows the *steps*, not the *details*.
- **Domain** — the pure business rules and language. No database, no HTTP. The crown jewels. 👑
- **Infrastructure** — the volatile plumbing: databases, message brokers, third-party APIs.

The rule that makes layering *mean* something: **dependencies point toward stability** — volatile code depends on stable code, never the reverse. (We devote all of [Part A](../part-a-layering/a-00-what-layers-are-and-why.md) to this, and the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) specifically.)

> 🧠 One-liner: *Layers separate code by **how abstract** it is.*

### 2️⃣ Module / Component / Slice — *"what capability does it serve?"*

A **module** (a.k.a. component, vertical slice, or — with more rigor — a *bounded context*) groups code by **domain capability**: Billing, Auth, Catalog, Checkout. A slice cuts **vertically** across the floors — the Checkout district has a bit of presentation, a bit of application, a bit of domain, a bit of infrastructure, all about *checkout*.

> 🧠 One-liner: *Slices separate code by **which feature/domain** it belongs to.*

Layers and slices are the **two axes of a grid**. Layers answer *"what kind of code."* Slices answer *"what is it about."* Every file lives at one (floor, district) intersection. (More in [Part A](../part-a-layering/a-01-from-requirements-to-layers.md) and the vertical-slice style in the [styles catalog](../part-a-layering/a-02-architectural-styles-catalog.md).)

### 3️⃣ Design Pattern — *"what recurring micro-problem does this solve?"*

A **design pattern** is a recurring, **named micro-solution** to a specific problem at the **class/object-interaction** level. Each good pattern **absorbs exactly one force** (one kind of variation or one awkward dependency):

- Algorithm needs to vary at runtime? → **Strategy**.
- Need to talk to a weirdly-shaped external API? → **Adapter**.
- One event, many interested parties? → **Observer**.
- A request that flows through a series of handlers? → **Chain of Responsibility**.

Patterns are *fine-grained*: a handful of classes. (The whole catalog and — crucially — [how to *choose* one](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) is [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md).)

> 🧠 One-liner: *A pattern is a **named tactic** that absorbs **one** force.*

### 4️⃣ Lingo / Role concept — *"what is this component's job?"*

A **lingo / role concept** is a **name for a component's role** that encodes intent: **Engine, Pipeline, Gateway, Repository, Coordinator, Manager, Supervisor…**. The name is a *promise* about scope and responsibility, and it's usually a **composition of patterns at a coarser grain**:

- **Engine** ≈ Strategy + Template Method + (sometimes) State — reusable core logic that runs rules to a result.
- **Pipeline** ≈ Pipes-and-Filters / Chain of Responsibility — data flowing through ordered stages.
- **Gateway** ≈ Adapter / Facade to an external system — your border checkpoint to the outside world.
- **Repository** ≈ a collection-like Facade over persistence — "give me the customer with this id," no SQL in sight.

> 🧠 One-liner: *Lingo is a **job title** — coarser than a pattern, and usually **made of** patterns.* (All of [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md) is dedicated to these.)

## 🧭 They're orthogonal — two pictures that prove it

"Orthogonal" just means these four vary **independently**. Changing the floor doesn't change the job title; changing the tactic doesn't change the district. Two pictures make this concrete.

### Picture A — the grid (Layers × Slices)

Layers are rows, slices are columns. Every component lives in exactly one cell:

```text
                 Checkout          Auth             Catalog        ← Slices (districts) →
              ┌────────────────┬────────────────┬────────────────┐
 Presentation │ CheckoutPage   │ LoginController│ ProductList     │
              ├────────────────┼────────────────┼────────────────┤
 Application  │ CheckoutService│ SignInService  │ SearchService   │
              ├────────────────┼────────────────┼────────────────┤
 Domain       │ PricingEngine  │ Credential     │ Product, Price  │
              ├────────────────┼────────────────┼────────────────┤
 Infrastructure│ StripeGateway │ OAuthGateway   │ SqlCatalogRepo  │
              └────────────────┴────────────────┴────────────────┘
      ↑ Layers (floors)
```

Inside each cell sit components. Each component gets a **job title** (lingo) and is **built from patterns**. The grid is where *layers* and *slices* live; *lingo* and *patterns* live *inside the cells*.

### Picture B — abstraction × granularity (where the four **concept-types** sit)

The same coordinate system, viewed as "how abstract" (vertical) vs "how big is the unit" (horizontal):

```text
  more abstract
      ▲
      │   ┌───────────────────────────────────────────────┐
      │   │  LAYER = a horizontal band across this whole    │  ← a Layer is a Y-band
 level│   │  chart at one abstraction level                 │     (any granularity)
  of  │   └───────────────────────────────────────────────┘
abstr.│        SLICE = a vertical band (one capability,
      │        cutting across abstraction levels)  ────────────► a Slice is an X/vertical region
      │
      │   • PATTERN ......... a few classes            (fine granularity, left)
      │   • LINGO/ROLE ...... a component = many patterns (coarser granularity, middle)
      ▼
  more concrete
      └───────────────────────────────────────────────────►  granularity: class → component → subsystem
```

Read it like this: **Layer** is a *band* on the abstraction axis. **Slice** is a *band* on the capability/granularity axis. **Pattern** is a *point* at fine granularity. **Lingo** is a *point* at coarser granularity (a bundle of patterns). Four things, different places, no overlap — they **combine**.

## 🔧 One canonical worked mapping (all four in one tiny design)

Requirement: *"At checkout, apply the customer's discounts, charge their card, and save the order."* Small — but watch all four concepts show up at once.

First, the **Domain floor** of the **Checkout district**: pure rules, no plumbing. Notice the **Strategy** pattern (interchangeable discount algorithms) living inside an **Engine** (the role name for reusable core logic):

```csharp
// DOMAIN floor · Checkout district — pure business rules, no DB/HTTP.
public sealed record Money(decimal Amount, string Currency);
public sealed record Cart(string CustomerId, decimal Subtotal);

// PATTERN: Strategy — each discount algorithm is swappable behind one interface.
public interface IDiscountPolicy
{
    Money Apply(Cart cart, Money runningTotal);
}

public sealed class PercentageOffPolicy(decimal fraction) : IDiscountPolicy
{
    public Money Apply(Cart cart, Money total) =>
        total with { Amount = total.Amount * (1 - fraction) };
}

// LINGO: "Engine" — reusable core logic that runs a set of rules to a result.
// Its guts are Strategy (the policies) + a simple fold over them.
public sealed class PricingEngine(IReadOnlyList<IDiscountPolicy> policies)
{
    public Money PriceCart(Cart cart)
    {
        var total = new Money(cart.Subtotal, "USD");
        foreach (var policy in policies)
            total = policy.Apply(cart, total); // each policy absorbs its own variation
        return total;
    }
}
```

Next, the **Application floor**: it knows the *steps* of the use case, and it defines **ports** — a **Repository** (collection-like facade over persistence) and a **Gateway** (border to an external payment system). Note it depends only on *abstractions*, never on Stripe directly:

```csharp
// APPLICATION floor · Checkout district — orchestrates the use case via ports.
public interface IOrderRepository        // LINGO: Repository (a port the domain owns)
{
    Task SaveAsync(Order order, CancellationToken ct);
}

public interface IPaymentGateway         // LINGO: Gateway (a port to the outside world)
{
    Task<PaymentResult> ChargeAsync(Money amount, string customerId, CancellationToken ct);
}

// LINGO: "Service/Coordinator" — one use case, orchestrating engine + gateway + repository.
public sealed class CheckoutService(PricingEngine pricing, IPaymentGateway payments, IOrderRepository orders)
{
    public async Task<Receipt> CheckoutAsync(Cart cart, CancellationToken ct)
    {
        var total   = pricing.PriceCart(cart);                                   // Domain rule
        var payment = await payments.ChargeAsync(total, cart.CustomerId, ct);    // out through a port
        var order   = Order.Placed(cart, total, payment.ConfirmationId);
        await orders.SaveAsync(order, ct);                                       // out through a port
        return Receipt.For(order);
    }
}
```

Finally, the **Infrastructure floor**: the volatile detail. Here the **Adapter** pattern earns its keep — translating *our* `Money`/contract into *Stripe's* shape and back — while wearing the **Gateway** job title:

```csharp
// INFRASTRUCTURE floor · Checkout district — the volatile vendor detail.
// PATTERN: Adapter — convert Stripe's API shape into our IPaymentGateway contract.
public sealed class StripePaymentGateway(StripeClient stripe) : IPaymentGateway
{
    public async Task<PaymentResult> ChargeAsync(Money amount, string customerId, CancellationToken ct)
    {
        // Adapter work: our Money -> Stripe's integer cents + currency, then Stripe's result -> ours.
        var charge = await stripe.CreateChargeAsync(customerId, ToCents(amount), amount.Currency, ct);
        return new PaymentResult(charge.Id, charge.Status == "succeeded");
    }

    private static long ToCents(Money m) => (long)(m.Amount * 100);
}
```

Now read the coordinates of every component — **four independent facts each**:

| Component | 🏢 Floor (Layer) | 🏙️ District (Slice) | 💼 Job title (Lingo) | ♟️ Tactic (Pattern) |
| --- | --- | --- | --- | --- |
| `IDiscountPolicy` + impls | Domain | Checkout | policy/rule | **Strategy** |
| `PricingEngine` | Domain | Checkout | **Engine** | Strategy + fold |
| `CheckoutService` | Application | Checkout | **Service / Coordinator** | orchestration |
| `IOrderRepository` | Application (port) | Checkout | **Repository** | Repository (DDD) |
| `IPaymentGateway` | Application (port) | Checkout | **Gateway** | port |
| `StripePaymentGateway` | Infrastructure | Checkout | **Gateway** (impl) | **Adapter** |

Same design, four orthogonal views. That's the whole idea. (We run this exact style of reasoning end-to-end on a full checkout in [`e-02`](../part-e-combinations/e-02-case-order-checkout.md).)

## 🚫 Myth-busting (the confusions that trip everyone up)

**Myth 1: "A Pipeline is an alternative to layering."** ❌
Nope — different axes. A **Pipeline is a job title** (lingo); **layering is a partition** (where code lives). You can absolutely have *"a **Pipeline** that lives in the **Application** layer of the **Orders** module, implemented with **Chain of Responsibility**."* That single component has all four coordinates at once. Asking "Pipeline **or** layers?" is like asking "is she a *manager* or does she work on the *third floor*?" — both, obviously. 🤷

**Myth 2: "Repository is a layer."** ❌
A Repository is a **role name** (and a DDD [pattern](../part-c-design-patterns/c-04-ddd-tactical-patterns.md)). Its *interface* usually lives high (domain/application floor); its *implementation* lives on the infrastructure floor. It's a job title that spans a boundary — not a floor itself.

**Myth 3: "Pick one: patterns *or* clean architecture."** ❌
Architecture (layers + slices) decides *where boxes go*; patterns decide *how a box is built inside*; lingo *names* the box. They're complementary tools for different granularities. Using all four together is the *normal*, healthy case — not a contradiction.

**Myth 4: "The role name is just flavor; call it whatever."** ❌
The name is a **constraint**. Calling something an `Engine` promises "reusable, rule-driven core logic." Calling it a `Manager` promises… honestly, often nothing (which is why `Manager` is a code smell we dissect in [Part D](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md)). A precise role name keeps a class from quietly growing into a 2,000-line swamp. 🐊

## 🎁 Takeaways

- Four **orthogonal** questions about the same design: **which floor** (Layer), **which district** (Slice), **which tactic** (Pattern), **which job title** (Lingo).
- Layers × Slices form a **grid**; components live in cells; each component is **named by role** and **built from patterns**.
- They **combine** — a Pipeline-in-a-layer-in-a-module-using-Chain-of-Responsibility is one component with four coordinates, not a contradiction.
- Get fluent in *all four questions* and "where does this code go?" stops being a guess.

Next, we turn these four questions into a **repeatable procedure** you run on every requirement: the 7-Lens Method. 🔬

---

[← Prev: Welcome & How to Use](00-01-welcome-and-how-to-use.md) · **00 · Start Here → The Big-Picture Map** · [Next: The Decomposition Method →](00-03-the-decomposition-method.md)
