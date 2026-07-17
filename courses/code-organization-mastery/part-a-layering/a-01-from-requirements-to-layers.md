---
title: "From Requirements to Layers"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-01"
summary: "A concrete, repeatable procedure — narrated end-to-end on a real requirement — for turning words in a ticket into floors, ports, and slices you can defend."
---

[← Prev: What Layers Are & Why](a-00-what-layers-are-and-why.md) · **A · Layering → From Requirements to Layers** · [Next: Architectural Styles Catalog →](a-02-architectural-styles-catalog.md)

# 🔬 From Requirements to Layers

This is the lesson the whole course is pointed at. 🎯 [a-00](a-00-what-layers-are-and-why.md) told you *what* a layer is. Now you'll learn to **derive** layers from a requirement — to look at a paragraph of business English and reason your way to floors, ports, and slices *you can justify*. Not copy from a tutorial. **Derive.**

We're doing the deep-dive on **Lens 3 (Layers)** and **Lens 4 (Slices)** from the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md), with Lenses 1 and 2 as the on-ramp (you can't place code on floors until you know what the code *is* and *what varies*). The output isn't just a diagram — it's a **trail**, where every box is traceable back to a lens. That trail is the skill. 🧵

> 🧠 The mantra we keep returning to: *things that change together stay together; things that change for different reasons get separated.* Layering is that mantra applied to the *abstraction/volatility* axis.

## 🗺️ The procedure (run it in this order)

Here's the repeatable loop. Six steps produce five intermediate artifacts and one defensible design:

```text
  1. Extract        2. Find axes      3. Sort by        4. Place on      5. Draw ports    6. Cut slices
     capabilities,     of change         volatility        floors            at every         by capability
     nouns, -ilities   (what varies      (how often /      (abstraction      boundary          (Lens 4)
     (Lens 1)          independently?)    why change?)      + Dep. Rule)      crossing
        │                 (Lens 2)          │               (Lens 3)           │                 │
        ▼                    │              ▼                  │               ▼                 ▼
   [artifact 1]              ▼         [artifact 3:            ▼          [artifact 5:      final design
   verbs/nouns/         [artifact 2:   volatility table]  [artifact 4:    port list]       (code)
   -ilities             axes list]                         floor map]
```

Let's run it — slowly, out loud, with all the second-guessing left in — on one realistic requirement.

## 📜 The requirement

> **"At the end of each customer's monthly cycle, generate an invoice: charge them their plan's base fee plus metered usage, minus any account credits, then take payment from their card and email them a PDF invoice. We change pricing rules often and must not redeploy to do it. We may add PayPal alongside our current card processor. Finance must be able to verify every total, and we must never double-charge a customer."**

One paragraph. Looks like a pile of features. Watch it become an architecture. 🪄

## 1️⃣ Step 1 — Extract capabilities, nouns, and -ilities (Lens 1)

Underline every **verb** (candidate behaviors), every **noun** (candidate types), capture the **ubiquitous language** (their words, not ours), and — critically — list the **-ilities**, because *the qualities drive structure as much as the features do.*

> 📦 **Artifact 1 — the raw extraction**
>
> - **Verbs / capabilities:** *generate* invoice, *charge* base fee, *meter* usage, *apply* credits, *take* payment, *email* a PDF, *verify* totals.
> - **Nouns / candidate types:** `Customer`, `BillingCycle`, `Plan`, `UsageRecord`, `Credit`, `Invoice`, `LineItem`, `Money`, `Payment`, `PaymentProcessor`.
> - **Ubiquitous language:** they say **"cycle," "credit," "metered usage," "invoice,"** and **"processor."** Use *those* words in code. (If you name it `BillingJobExecutor` when finance says "the monthly cycle," every conversation now needs a translator. 🈳)
> - **-ilities, ranked for THIS system:**
>   1. **Evolvability** — "change pricing rules often, no redeploy." Load-bearing. 🏋️
>   2. **Reliability / correctness** — "never double-charge." This is money; bugs here are the [Knight Capital](https://en.wikipedia.org/wiki/Knight_Capital_Group) kind. 💸
>   3. **Auditability / testability** — "finance must verify every total." The math has to be inspectable and unit-testable without a live card processor.
>   4. Portability of the processor (PayPal "maybe") — real, but *speculative*. Note it; don't build for it yet (that's the Lens 7 check later).

**Why this step matters:** it converts fuzzy English into raw material and — via the -ilities — tells you *which structural pressures are real*. "No redeploy for pricing" isn't a feature; it's the sentence that will bend your whole domain toward a pluggable rules design.

**Failure mode if skipped:** you invent vocabulary the business doesn't use, and you optimize for -ilities nobody asked for (a Kafka cluster to bill 500 customers 🙃) while missing the one that mattered (evolvable pricing).

## 2️⃣ Step 2 — Find the axes of change (Lens 2)

Now the highest-leverage question: *what varies **independently**?* Every independent axis is a candidate **seam** — a boundary that stops a change on one side from rippling to the other.

> 📦 **Artifact 2 — the axes of change**
>
> | Axis of variation | Changes for what reason? | How often? | ⇒ Seam? |
> | --- | --- | --- | --- |
> | **Pricing rules** (base + usage + credits) | *Business* policy changes | **Often** (explicit requirement) | ✅ strong seam |
> | **Payment processor** (card, maybe PayPal) | *Vendor/integration* reasons | Occasionally | ✅ seam |
> | **Invoice delivery** (email PDF; later webhook?) | *Channel* reasons | Occasionally | ✅ seam |
> | **Usage data source** (metering DB / events) | *Infrastructure* reasons | Rarely | ➖ soft seam |
> | **What an "invoice" fundamentally is** | Essentially never | Stable | ❌ no seam — this is the core |

The trick is asking, for each pair: *"could these change for **different reasons**?"* Pricing changes because Marketing invents a new plan; the processor changes because Finance signs a new vendor contract. **Different reasons ⇒ different seams.** That single discrimination is what separates architecture from a `switch` statement that grows forever.

**Why it matters:** Step 2's output is literally Step 5's input (each seam becomes a port) and later feeds pattern selection ([Lens 6](../00-start-here/00-03-the-decomposition-method.md) — e.g. the pricing seam → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)).

**Failure mode if skipped:** you hard-wire today's choices — `if (processor == "card")` sprinkled through the code, pricing math inlined into the controller — and the first new plan or processor is a shotgun-surgery weekend. 🔫🩹

## 3️⃣ Step 3 — Sort components by volatility (the sorting key for floors)

Layers are sorted by **abstraction + volatility**. So take every candidate component and ask the layer-defining question: *"how often, and for what reason, would this change?"* Stable, abstract policy sinks to the **core**; volatile, concrete detail floats to the **edge**.

> 📦 **Artifact 3 — the volatility table** (this is the heart of the derivation)
>
> | Component | What it does | Volatility (rate · reason) | ⇒ Floor |
> | --- | --- | --- | --- |
> | `Money`, `Invoice`, `LineItem` | Model the domain concepts | 🟢 Very low · concepts barely change | **Domain** |
> | `IPricingPolicy` + impls (`BaseFee`, `MeteredUsage`, `CreditsOff`) | The pricing rules | 🟡 Rules change often, but the *shape* (a policy) is stable | **Domain** (rules), behind a seam |
> | `InvoiceCalculator` | Fold policies into a total | 🟢 Low · pure arithmetic over policies | **Domain** |
> | `RunBillingCycleHandler` | Orchestrate calc→charge→save→email | 🟡 Medium · steps change if the *use case* changes | **Application** |
> | `IPaymentProcessor`, `IInvoiceRepository`, `IUsageReader`, `IInvoiceNotifier` (ports) | Contracts for detail | 🟢 Low · they're *abstractions* by design | **Application/Domain** (declared here) |
> | `StripeProcessor`, `PayPalProcessor` | Talk to a card vendor | 🔴 High · vendor's API, our contract with them | **Infrastructure** |
> | `SqlInvoiceRepository`, `SqlUsageReader` | Persistence | 🔴 High · schema, driver, DB choice | **Infrastructure** |
> | `PdfEmailNotifier` | Render + send | 🔴 High · PDF lib, SMTP, templates | **Infrastructure** |
> | `BillingController` / scheduled trigger | Kick off the cycle | 🟠 Medium · transport/UI churn | **Presentation** |

Notice the beautiful thing: **the pricing rules and the Stripe client are both "code," but they have opposite volatility profiles for opposite reasons.** That's *exactly* why they go on different floors. Volatility is the ruler that measures the height of each floor. 📏

**Why it matters:** this table *is* your layering, pre-code. Anyone can review it and argue with a single cell ("is `RunBillingCycleHandler` really Application?") without reading a line of C#. Cheap to change on paper; expensive to change in code.

**Failure mode if skipped:** you sort by *runtime call order* instead of volatility, so the DB client ends up "central" (everything calls it!) and your business rules end up depending on it — the classic inversion that makes the whole thing untestable.

## 4️⃣ Step 4 — Place components on floors + apply the Dependency Rule (Lens 3)

Now lift the table into floors and draw the arrows. The **[Dependency Rule](a-03-the-dependency-rule-and-boundaries.md)** is non-negotiable: **source dependencies point only toward stability** — the volatile floors depend on the stable floors, never the reverse.

> 📦 **Artifact 4 — the floor map**
>
> ```text
>  🎤 PRESENTATION   BillingController / Scheduler ─────────┐
>                                                           │ calls
>  🎬 APPLICATION    RunBillingCycleHandler                 ▼
>                    declares ports: IPaymentProcessor, IInvoiceRepository,
>                                    IUsageReader, IInvoiceNotifier
>                          │ uses (depends inward)   ▲ implemented-by (points inward)
>                          ▼                         │
>  👑 DOMAIN         Money · Invoice · LineItem · IPricingPolicy · InvoiceCalculator
>                          ▲                         │
>                          │ depends inward          │ implements the ports
>  🔌 INFRASTRUCTURE  StripeProcessor · SqlInvoiceRepository · SqlUsageReader · PdfEmailNotifier
> ```
>
> Every arrow points **up/in** toward the Domain. Infrastructure depends on the ports; the Domain depends on *nobody*. 👑

The subtle, essential move: the ports (`IPaymentProcessor`, …) are **declared by the Application/Domain** — the *consumer* — and merely *implemented* by Infrastructure. The domain says "I need someone who can charge a card"; it does not care, or know, that Stripe answered. That's **Dependency Inversion**, and it's what lets the arrow from `StripeProcessor` point *inward* instead of the domain reaching *out*. (Full treatment: [a-03](a-03-the-dependency-rule-and-boundaries.md).)

**Why it matters:** this is the step that delivers your top -ilities. Reliability & auditability come from a domain you can test in isolation; evolvability of the processor comes from it being a swappable adapter behind a port.

**Failure mode if skipped:** you draw the boxes but let an arrow leak downward (domain → SQL), and now the penthouse depends on the basement. Congratulations, you built a [big ball of mud](a-03-the-dependency-rule-and-boundaries.md) with nice folder names.

## 5️⃣ Step 5 — Draw ports at every boundary crossing

A **port** is an interface you place *exactly where a stable floor needs something a volatile floor will provide*. One port per seam from Step 2. This is where "layers" stop being a drawing and become *compilable contracts*.

> 📦 **Artifact 5 — the port list** (each traces to a Step-2 seam)
>
> | Port | Seam it guards (from Step 2) | Owned by | Implemented by |
> | --- | --- | --- | --- |
> | `IPaymentProcessor` | payment processor axis | Application | `StripeProcessor` (today), `PayPalProcessor` (later) |
> | `IInvoiceRepository` | persistence axis | Application | `SqlInvoiceRepository` |
> | `IUsageReader` | usage-source axis | Application | `SqlUsageReader` |
> | `IInvoiceNotifier` | delivery-channel axis | Application | `PdfEmailNotifier` |
> | `IPricingPolicy` | **pricing-rules axis** (the load-bearing one) | Domain | `BaseFeePolicy`, `MeteredUsagePolicy`, `CreditsPolicy` |

The pricing seam is special: it lives *inside* the Domain (pricing is business policy, not infrastructure), but it's still a **port** — a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) interface — because that's how we honor "change pricing often, no redeploy." New plan? New `IPricingPolicy` implementation, register it, done. The rest of the building doesn't move. 🧩

## 6️⃣ Step 6 — Cut slices by capability (Lens 4)

Layers answer *"what kind of code."* **Slices** answer *"what is it about."* Cluster the verbs/nouns from Step 1 into capability groups, and draw a **module boundary** wherever the language shifts meaning.

Here, essentially everything speaks **one** language — cycles, invoices, credits, processors — so it's a single **Billing** slice (a bounded context) that cuts vertically through all four floors:

```text
                     Billing  slice  (one district, four floors)
              ┌──────────────────────────────────────────────┐
 Presentation │ BillingController / Scheduler                 │
 Application  │ RunBillingCycleHandler  (+ the 4 ports)       │
 Domain       │ Invoice · Money · InvoiceCalculator · Policy  │
 Infrastructure│ Stripe · SqlInvoiceRepo · SqlUsageReader · Pdf│
              └──────────────────────────────────────────────┘
```

*When would a second slice appear?* The instant the language forks. If "account" starts meaning one thing to **Billing** (a payment relationship) and another to **Auth** (a login identity), that's a bounded-context seam — split into `Billing/` and `Accounts/` districts. Prefer [**screaming architecture**](a-02-architectural-styles-catalog.md#vertical-slice): top-level folders should shout `Billing/`, not `Controllers/`. More on this in the [vertical-slice style](a-02-architectural-styles-catalog.md#vertical-slice).

## 🧑‍💻 The design, in code

Now assemble the artifacts into code. Read this as *"the volatility table and port list, compiled."* First the **Domain floor** — the pricing seam as a Strategy, folded by a pure calculator:

```csharp
// DOMAIN floor · Billing slice — pure rules. No processor, no DB, no PDF.
public sealed record Money(decimal Amount, string Currency = "USD")
{
    public static Money Zero(string ccy = "USD") => new(0m, ccy);
    public Money Plus(Money other) => this with { Amount = Amount + other.Amount };
}

public sealed record BillingContext(string CustomerId, string Plan, decimal MeteredUnits, Money Credits);

// PORT (inside the domain): the pricing seam from Step 2. Strategy pattern —
// each rule is swappable so pricing changes without touching the calculator.
public interface IPricingPolicy
{
    Money Apply(BillingContext ctx, Money runningTotal);
}

public sealed class BaseFeePolicy(IReadOnlyDictionary<string, Money> planFees) : IPricingPolicy
{
    public Money Apply(BillingContext ctx, Money total) => total.Plus(planFees[ctx.Plan]);
}

public sealed class MeteredUsagePolicy(Money perUnit) : IPricingPolicy
{
    public Money Apply(BillingContext ctx, Money total) =>
        total.Plus(perUnit with { Amount = perUnit.Amount * ctx.MeteredUnits });
}

public sealed class CreditsPolicy : IPricingPolicy
{
    // Credits reduce the total but never below zero — an invariant that belongs in the domain.
    public Money Apply(BillingContext ctx, Money total) =>
        total with { Amount = Math.Max(0m, total.Amount - ctx.Credits.Amount) };
}

// A pure, order-sensitive fold over the policies → the auditable total finance asked for.
public sealed class InvoiceCalculator(IReadOnlyList<IPricingPolicy> policies)
{
    public Invoice Build(BillingContext ctx)
    {
        var total = ctx.MeteredUnits >= 0
            ? policies.Aggregate(Money.Zero(), (running, p) => p.Apply(ctx, running))
            : throw new ArgumentOutOfRangeException(nameof(ctx.MeteredUnits));
        return Invoice.For(ctx.CustomerId, total);
    }
}
```

Next the **Application floor** — the use-case steps plus the four ports it *owns*. This is the class that encodes "never double-charge": it checks for an existing paid invoice before charging (an *idempotency* guard, our #2 -ility, made structural):

```csharp
// APPLICATION floor · Billing slice — orchestrates the cycle via ports it declares.
public interface IUsageReader { Task<BillingContext> LoadAsync(string customerId, CancellationToken ct); }
public interface IInvoiceRepository
{
    Task<Invoice?> FindForCycleAsync(string customerId, CancellationToken ct);  // idempotency lookup
    Task SaveAsync(Invoice invoice, CancellationToken ct);
}
public interface IPaymentProcessor { Task<PaymentResult> ChargeAsync(Money amount, string customerId, CancellationToken ct); }
public interface IInvoiceNotifier  { Task SendAsync(Invoice invoice, CancellationToken ct); }

public sealed class RunBillingCycleHandler(
    IUsageReader usage, InvoiceCalculator calculator,
    IInvoiceRepository invoices, IPaymentProcessor processor, IInvoiceNotifier notifier)
{
    public async Task<Invoice> HandleAsync(string customerId, CancellationToken ct)
    {
        // Reliability requirement made structural: if this cycle already billed, stop. No double-charge.
        if (await invoices.FindForCycleAsync(customerId, ct) is { IsPaid: true } already)
            return already;

        var ctx     = await usage.LoadAsync(customerId, ct);        // in through a port
        var invoice = calculator.Build(ctx);                        // pure domain — testable, auditable
        var payment = await processor.ChargeAsync(invoice.Total, customerId, ct); // out through a port
        var paid    = invoice.MarkPaid(payment.ConfirmationId);
        await invoices.SaveAsync(paid, ct);                         // out through a port
        await notifier.SendAsync(paid, ct);                         // out through a port
        return paid;
    }
}
```

And the **Rust flavor** of the same seams — because the reasoning is language-independent. Traits are the ports; the pricing Strategy is a trait object; the handler composes over them:

```rust
// Billing slice — ports as traits (Rust flavor). Domain owns them; infra implements them.
pub trait PricingPolicy {                              // the pricing seam (Strategy)
    fn apply(&self, ctx: &BillingContext, running: Money) -> Money;
}
pub trait PaymentProcessor {                           // the processor seam
    fn charge(&self, amount: Money, customer: &str) -> anyhow::Result<PaymentResult>;
}
pub trait InvoiceRepository {                           // the persistence seam
    fn find_for_cycle(&self, customer: &str) -> anyhow::Result<Option<Invoice>>;
    fn save(&self, invoice: &Invoice) -> anyhow::Result<()>;
}

pub struct InvoiceCalculator { policies: Vec<Box<dyn PricingPolicy>> }

impl InvoiceCalculator {
    pub fn build(&self, ctx: &BillingContext) -> Invoice {
        let total = self.policies.iter()
            .fold(Money::zero(), |running, p| p.apply(ctx, running)); // same fold, same reasoning
        Invoice::for_customer(&ctx.customer_id, total)
    }
}
```

## 🧯 Step 7 in spirit — the Forces Check (don't skip it)

Before you ship the design, run [Lens 7](../00-start-here/00-03-the-decomposition-method.md): did you over- or under-build?

- **PayPal was speculative.** The requirement said "*may* add PayPal." So we **keep the `IPaymentProcessor` port** (cheap, and it earns its keep for testing with a fake) but we **do not build `PayPalProcessor` today**. A `Strategy`/port with one real implementation is fine *when a second is genuinely likely*; building the second one now would be [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) speculation. Adding it later is a one-class change — exactly the payoff of having drawn the port.
- **Can finance verify totals without infrastructure?** Yes — `InvoiceCalculator` is pure; feed it a `BillingContext`, assert the `Money`. ✅ Auditability delivered.
- **Is the pricing seam real or a costume?** Real — the requirement explicitly says rules change often. Keep the Strategy. (Contrast: if pricing were "one flat fee, forever," the policy interface would be [an `if` in a cape](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) and we'd collapse it.)

Iterate lenses 2–6 until the design stops changing. Two laps here and it settles. 🌀

## 🧾 The trail (the actual deliverable)

Here's the whole point in one table — **every box traceable to a lens**:

| Design decision | Justified by | Artifact |
| --- | --- | --- |
| A `Billing` slice, one bounded context | Lens 4 — one ubiquitous language | Artifact 6 (slice map) |
| Domain has `Invoice`/`Money`/`InvoiceCalculator`, no IO | Lens 3 — lowest volatility | Artifact 3 (volatility table) |
| `IPricingPolicy` as a Strategy in the domain | Lens 2 pricing seam + Lens 6 pattern match | Artifacts 2 & 5 |
| `IPaymentProcessor`/`IInvoiceRepository`/… ports | Lens 2 seams → Lens 3 boundary crossings | Artifact 5 (port list) |
| Idempotency check in the handler | Lens 1 -ility #2 (never double-charge) | Artifact 1 (-ilities) |
| **No** `PayPalProcessor` yet | Lens 7 — YAGNI on speculative variation | Forces check |

The value was never the code — plenty of people can write a billing handler. The value is that you can **point at any line and name the lens that put it there.** That's what lets you defend a design in review, adapt it when requirements shift, and *invent* it on a blank page. 🧠✨

## 🎁 Takeaways

- Deriving layers is a **procedure**, not a vibe: extract (L1) → axes of change (L2) → volatility sort (L3) → floors + Dependency Rule (L3) → ports at seams → slices (L4) → forces check (L7).
- The **volatility table** is your layering before any code — cheap to review, cheap to argue with.
- **Every seam becomes a port**, declared by the *consumer* (inner floor) and implemented by the *detail* (outer floor). That's Dependency Inversion in action ([a-03](a-03-the-dependency-rule-and-boundaries.md)).
- Match patterns to seams *from the force*, never the reverse: the pricing axis → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy); the vendor axis → a [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)/[Adapter](../part-c-design-patterns/c-02-structural.md#adapter) behind a port.
- The deliverable is the **trail** — each box justified by a lens — not the diagram.

Next: a catalog of the named *shapes* this reasoning can produce — layered, hexagonal, onion, clean, vertical-slice, and more — so you recognize (and choose) them on sight. 🏛️

---

[← Prev: What Layers Are & Why](a-00-what-layers-are-and-why.md) · **A · Layering → From Requirements to Layers** · [Next: Architectural Styles Catalog →](a-02-architectural-styles-catalog.md)
