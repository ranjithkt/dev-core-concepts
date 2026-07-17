---
title: "The Method, End-to-End"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-00"
summary: "One fresh feature — coupon redemption — run through all seven lenses out loud, with every decision, dead-end, and rejected alternative, ending in the trail that makes the design defensible."
---

[← Prev: Events & Reactive](../part-d-lingo-concepts/d-06-events-and-reactive.md) · **E · Combinations → The Method, End-to-End** · [Next: Case: URL Shortener →](e-01-case-url-shortener.md)

# 🧭 The Method, End-to-End: Watch Me Think

Parts A through D handed you a fully-stocked workshop. 🧰 Part A gave you **floors** (layers), Part B the **structural physics** (cohesion, coupling, SOLID), Part C a wall of **power tools** (patterns), and Part D a rack of **job titles** (role names). You can now name every tool in the building.

Knowing the tools is not the same as knowing *which one to reach for*. A table saw is a magnificent machine and a terrible way to open an envelope. ✉️🪚 The skill that separates an architect from a pattern-hoarder is **deciding** — and deciding is a *process*, not a vibe.

This lesson is that process, performed live. We take **one** feature you've never seen us design, and we run it through the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md) **out loud** — every question, every intermediate scribble, every alternative we consider and throw away, and every place we catch ourselves over-building. The cases that follow (`e-01`…`e-05`) then repeat the loop on bigger and weirder problems. This one is the *tutorial level*. 🎮

> 🎯 **The one thing to internalize:** the output of good design isn't the boxes — it's the **trail** that leads to each box. By the end you should be able to point at any component and say *"that exists because Lens N found this force."* If you can't, you didn't design it; you guessed it.

## 🎟️ The feature on the table

Here's our specimen. No billing, no report exporter — something fresh:

> **Requirement.** *Shoppers type a **promo code** at checkout. The system must **validate** it (exists, still active, not past its usage limits, allowed for this cart), **compute** the discount — which comes in several flavors: percent off, a fixed amount off, free shipping, more each season — **enforce** both a global cap and a per-customer cap, and **record** the redemption. Marketing owns the codes and changes them constantly; a new discount flavor shows up almost every campaign.*

Read it twice. There's more design pressure hiding in "*a new discount flavor shows up almost every campaign*" than in the entire happy path. Let's find it, lens by lens.

## 🔁 The loop, restated (60 seconds)

Quick refresher — the [full method lives in 00-03](../00-start-here/00-03-the-decomposition-method.md), and the [city map in 00-02](../00-start-here/00-02-the-big-picture-map.md) is the world we'll speak in: **floors = layers, districts = slices, tactics = patterns, job-titles = role names.** 🏙️

1. **Capabilities & Language** — verbs, nouns, and the top-two *-ilities*.
2. **Axes of Change** — what varies independently? (Each axis = a candidate seam.) 🔀
3. **Layers** — stable vs. volatile, and which way dependencies point. 🏢
4. **Slices** — which capability/district does this live in? 🏙️
5. **Responsibilities & Role Names** — one job each; name it. 💼
6. **Patterns** — which tactic absorbs each seam from Lens 2? ♟️
7. **Forces Check** — cohesion, coupling, *-ilities*, YAGNI → split god-things *and* collapse speculation, then loop. 🔁

And the mantra underneath all of it, from the method itself:

> 🧠 *Things that change together stay together; things that change for different reasons get separated.*

Lenses in order. Go. 👇

## 🔬 Walking the seven lenses

### Lens 1 — Capabilities & Language

**The question I ask:** *What must this do, in whose words, and which qualities matter most?*

I underline the verbs — *redeem, validate, compute, enforce, record* — and the nouns — *promo code, discount, redemption, cart, customer, campaign, limit*. Then I write the **ubiquitous language** as a tiny glossary, and here I make my first real decision:

- Marketing says **"promo code"** and **"redeem."** My instinct was to call the type `Voucher` and the act a `CouponTransaction`. **Rejected.** 🚫 That's *my* vocabulary, not theirs; every standup would need a translator. The type is `PromoCode`, the record of a use is a `Redemption`, the thing a code grants is a `Discount`. Match the business or pay the tax forever.

Now the part beginners skip — the **-ilities**, ranked. I can't maximize all of them, so which *two* matter most *here*?

- **Evolvability** 🥇 — new discount flavors and new eligibility rules land every campaign. If adding "free shipping over $50" means editing eight files, we've failed.
- **Integrity / correctness** 🥈 — a code with a 100-use cap must never be redeemed 101 times, *even if two shoppers hit "apply" in the same millisecond.* Real money leaks otherwise.
- (Testability rides shotgun 🤝 — finance will want to prove the discount math without booting a database.)

**Artifact produced:** a glossary + a ranked pair `[evolvability, integrity]`. That pair is the compass for every later lens.

**If I'd skipped this:** I'd have built a distributed promo-cache for 200 orders a day (an -ility nobody asked for) while leaving the double-spend race wide open (the one that actually matters). *We turn language into types in [Part B](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md); the "which two -ilities" call is the whole game.*

### Lens 2 — Axes of Change

**The question I ask:** *What varies **independently** — for a **different reason** than everything around it?* (This is the highest-leverage lens; its output literally becomes Lens 6's input.)

Let me list the dimensions of variation and, for each, ask *"different reason?"*:

- **Discount computation** — percent / fixed / free-shipping / BOGO. Changes for **campaign** reasons. Every one is a *pick-exactly-one* computation. → **Seam A.**
- **Validation rules** — expiry, global cap, per-customer cap, cart eligibility (min spend, specific SKUs), customer eligibility (new-customers-only). Changes for **policy** reasons, and crucially it's a *run-them-all* set, not a pick-one. → **Seam B.**
- **Persistence** — where codes live, where redemptions are recorded. Changes for **infrastructure** reasons. → **Seam C.**

Here's a subtlety I only caught by asking the question honestly: Seam A and Seam B *both* "change when marketing changes something." A lazy reading merges them into one "promotions logic" blob. But they're different **shapes** of variation — **select one** (A) vs. **evaluate all and collect reasons** (B) — and that shape difference will demand *two different patterns* in Lens 6. Same trigger, different mechanics ⇒ still two seams. ✂️✂️

**Speculative axes** I explicitly *park* (Lens 7 will judge them): multi-region distributed reservation, a promo-code *generation* algorithm, an A/B campaign engine, multi-currency carts. They *could* vary someday. None varies *today*. Noted, not built.

**Artifact produced:** three real seams (A: benefit, B: rules, C: persistence) + a parked-speculation list.

**If I'd skipped this:** `if (kind == "percent") … else if …` sprayed across the codebase, and the first new flavor becomes a [shotgun-surgery](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md) weekend. 🔫🩹

### Lens 3 — Layers & the Dependency Rule

**The question I ask:** *What level of abstraction does each piece live at, and which way do dependencies point?* (Answer: always **toward stability**. 🚯)

Sorting the pieces by volatility:

- **Domain (deep, stable):** what a `PromoCode` *is*, what a `Redemption` *is*, the `Discount`/`Money` value objects, the **invariant** "never redeemed past its cap," and — this is the decision — *the discount math itself*. The rules of a percent-off are business knowledge, not plumbing.
- **Application (use-case):** the "redeem this code against this cart for this customer" orchestration — load, validate, compute, record.
- **Infrastructure (volatile edge):** the SQL that stores codes, the table that records redemptions, the clock that decides "expired."

**Alternative considered & rejected:** put the discount computation in the application service "because that's where the action is." **No.** 🙅 The *math* of a discount is a domain rule — it must be unit-testable in isolation and reusable outside this one use case. The application layer only *sequences*; it computes nothing. Keeping the math in the domain is what makes the **testability** -ility (our shotgun rider) real.

The Dependency Rule made concrete: the inner layers own **ports** — `IPromoCodeRepository`, `IRedemptionLedger`, a clock — and infrastructure *implements* them. The domain imports nothing framework-shaped. If `PromoCode` ever `using`s a SQL namespace, someone's on the wrong floor.

**Artifact produced:** three floors + the port list. **Feeds Lens 5** (the ports are about to get role names) and **Lens 6** (an [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) will sit behind each port).

**If I'd skipped this:** discount math welded to SQL — untestable, and every DB migration a heart attack. *This lens is all of [Part A](../part-a-layering/a-00-what-layers-are-and-why.md); the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) is its heart, [a-01](../part-a-layering/a-01-from-requirements-to-layers.md) is this exact requirements→layers move, and [a-04](../part-a-layering/a-04-choosing-a-style-decision-guide.md) helps pick the style.*

### Lens 4 — Slices & Modules

**The question I ask:** *Which capability/district owns this — and where does the language shift?*

Clustering Lens 1's verbs and nouns, they all speak one dialect: *codes, campaigns, benefits, redemptions.* That's not Checkout's dialect (*line items, totals, tax*) and not Catalog's (*SKUs, inventory*). So this is its own district: **Promotions.** 🏙️

The tell is a **language shift**: to Catalog, "code" means a product SKU; to Promotions, "code" means a discount string. When the same word means different things, you've found a bounded-context seam. Checkout *calls into* Promotions with a slim `CartSummary` and gets back a `Discount` — Promotions never learns what a "line item" is.

**Alternative considered & rejected:** just add three methods to the existing `CheckoutService`. **Rejected.** Promotions changes on the *campaign calendar*; checkout changes on the *payments/tax* cadence — different reasons, different rhythms, likely different teams. Cramming them together guarantees collisions. Different reasons to change ⇒ different district. (And **screaming architecture**: the folder is `Promotions/`, not `Services/`. 📣)

**Artifact produced:** a `Promotions` slice with a deliberately thin inbound boundary (`CartSummary` in, `Discount` out). **Feeds Lens 5.**

**If I'd skipped this:** promo logic smeared through Checkout, and nobody can find "the redemption code" because it doesn't live anywhere — it lives *everywhere*. *Vertical-slice and bounded-context styles are in [a-02](../part-a-layering/a-02-architectural-styles-catalog.md).*

### Lens 5 — Responsibilities & Role Names

**The question I ask:** *What is each piece's **one job**, and what role-name captures it?* (Can't name it in one clause? It's doing two jobs.)

Finishing "*its job is to ____*" for each candidate:

- *…sequence the redemption use case (load → validate → compute → record).* → **`RedemptionCoordinator`** — a [Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) / [Service Layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer). It orchestrates and **computes nothing itself.**
- *…decide one eligibility rule (true/false + why).* → each is a [Validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) rule.
- *…compute the discount for one flavor.* → a discount strategy (no grand title; it's a tactic — Lens 6).
- *…read promo codes from storage.* → **`PromoCodeRepository`** ([Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)).
- *…append redemptions and answer "how many times used?"* → **`RedemptionLedger`** — a [Ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger), because it's an append-only record of uses that also enforces the count. Perfect fit. 📒

**The rejected role-name I want you to see:** I first sketched a **`DiscountEngine`** — an [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) that "owns the discount logic." Sounds impressive. But when I wrote down its one job, it was… *"look up the right strategy and call it."* That's a **dictionary access wearing a costume.** 🎭 I'm parking it and letting Lens 7 decide whether it earns its keep. (Spoiler: it doesn't.)

And the anti-role we're avoiding: a `CouponManager` that validates *and* computes *and* records *and* logs — the [god object](../part-b-oo-foundations/b-01-solid.md). The word "Manager" *invites* that bloat; naming the real jobs prevents it.

**Artifact produced:** a named component list. **Feeds Lens 6** (each seam now has an owner asking for a pattern).

### Lens 6 — Patterns at the Seams

**The question I ask:** *At each seam from Lens 2, which pattern is engineered to absorb **that exact force**?* Force first, pattern second — never the reverse. 🚢🙅

**Seam A — benefit computation (pick one of N):** the force is "new flavor, no edits elsewhere." That's the textbook signature of **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)**. One `IDiscountStrategy` per flavor; add a class, register it, done — Open/Closed. ✅

**Seam B — validation (run all of N, collect every reason):** my Cycle-1 reflex was **[Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)**. I caught myself and **rejected it** — and this is the most important rejection in the lesson. CoR passes a request down a chain until *one* handler *handles it and stops*. But our UX needs **every** failure reason at once ("expired **and** over your limit"), not just the first. Short-circuiting is exactly wrong here. The right tool is a set of **[Specifications](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification)** — each rule a self-contained boolean domain policy — evaluated *all the way through*, accumulating reasons. (A validation *pipeline* that appends errors is the same idea under a different name; Specification is just the domain-precise label, and it composes with AND/OR for reuse.)

**Seam C — persistence:** a **[Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository)** behind the port (with an [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) to the real DB), and the **Ledger** for redemptions.

**The seam Lens 1 forced that isn't on the Lens-2 list — integrity:** "never redeemed past the cap under concurrency" is not a flavor of variation, it's a *correctness* force, and it needs a *different family* of pattern: a **transactional boundary**. A naive `count()` then `insert()` has a time-of-check/time-of-use race — two shoppers both read "99 used," both insert, now it's 101. 🐛 So the Ledger exposes an **atomic `TryReserve`** (a **[Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work)** / conditional insert) that re-checks the cap and appends in one indivisible step. 

That's the lesson inside the lesson: **our two top -ilities pulled in two different pattern families** — evolvability → Strategy + Specification; integrity → Unit-of-Work/atomic-reserve. Rank your -ilities and they *tell you* which tools to grab.

**Artifact produced:** a pattern at every seam. **Feeds Lens 7.**

**If I'd skipped this — in both directions:** under-patterning → a `switch` on flavor that grows forever; over-patterning → an `AbstractDiscountStrategyFactoryProvider` 🏭🤡 for a problem we don't have. Lens 7 catches the second. *[`c-00`](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) is the whole "choosing" discipline.*

### Lens 7 — Forces Check (split *and* collapse)

**The question I ask:** *Does this hold up — and did I over- or under-build?* This is the quality gate that runs in **both** directions.

Pressure-testing against the forces:

- **Cohesion / coupling.** The Coordinator only sequences; each Specification is one rule; each Strategy is one flavor. High cohesion. The Coordinator depends on *ports*, not concretes → low coupling. One [connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md) smell: the `BenefitKind`→strategy mapping is connascence-of-meaning on a key — I tighten it with a typed enum key rather than a magic string.
- **Did we deliver the top-2 -ilities?** Evolvability: new flavor = one Strategy class + one registry line; new rule = one Specification. ✅ Integrity: the atomic `TryReserve` closes the race. ✅
- **Testability:** discount math and rules run as pure domain objects, zero infrastructure. ✅ (The port we insisted on in Lens 3 is what buys this.)

Now the direction beginners forget — **collapse the speculation (YAGNI):** 🎭➡️🗑️

- **Kill `DiscountEngine`.** Interrogated in Lens 5, sentenced here: its whole body was `strategies[kind].Compute(...)`. A [dictionary is not an Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine). The Coordinator uses the strategy registry directly. If the selection logic ever grows real behavior, promoting it back to an Engine is a *one-class* refactor — cheap-later ⇒ **don't build it now.**
- **No distributed/multi-region reservation, no [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga).** A single DB transaction covers today's volume. We *keep the `IRedemptionLedger` port* as the seam we'd extend if that day comes — port stays, second implementation waits.
- **No promo-code generation subsystem** — codes arrive from marketing; not our job.
- **No configurable validation-framework** with priorities and dynamic ordering — a plain fold over the Specification list is enough.

And the *split* direction, confirmed: had we let the Coordinator compute discounts and write SQL, it'd be the `CouponManager` god object — the strategies and the Ledger are precisely that split, done up front.

**Iterate?** One more lap: Specification-set holds, Unit-of-Work boundary holds, Engine is gone, -ilities delivered. The design stops moving. **Settled.** 🧘

*The forces themselves are [b-03](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md); the heuristics — [DRY/KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni), [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) — are [b-04](../part-b-oo-foundations/b-04-principles-and-heuristics.md).*

## 🧩 The design that fell out

Seven lenses, one settled shape. Every box below carries the lens that put it there:

```text
Promotions  (Lens 4 · district)
└── Application floor  (Lens 3)
    └── RedemptionCoordinator ............ Coordinator role (Lens 5) — sequences only
        ├── IRedemptionRule[]  ........... Specification (Lens 6·seam B) — run ALL, collect ALL
        ├── IDiscountStrategy{kind}  ..... Strategy      (Lens 6·seam A) — pick ONE
        ├── IPromoCodeRepository  ........ Repository via port (Lens 3 + 6·seam C)
        └── IRedemptionLedger.TryReserve . Ledger + Unit of Work (Lens 1 integrity → Lens 6)
    └── Domain floor  (Lens 3)
        └── PromoCode (aggregate + invariant), Money/Discount (value objects)   (Lens 1 + 3)
```

| Piece | Role / Pattern | Catalog |
| --- | --- | --- |
| `PromoCode` | [Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) + [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) guarding its cap invariant | c-04 |
| `Money`, `Discount` | [Value Objects](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) ([Money](../part-c-design-patterns/c-05-enterprise-patterns.md#money)) | c-04 / c-05 |
| `RedemptionCoordinator` | [Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) / [Service Layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) | d-01 / c-05 |
| `IDiscountStrategy` + impls | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) | c-03 |
| `IRedemptionRule` set | [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) + [Validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) | c-04 / d-04 |
| `IPromoCodeRepository` | [Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository) behind a [Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port) | d-03 / d-02 |
| `IRedemptionLedger` | [Ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger) + [Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) | d-03 / c-05 |
| `RedemptionResult` | [Special Case](../part-c-design-patterns/c-05-enterprise-patterns.md#special-case) (carries reasons, never null) | c-05 |

## 💻 The code

Not the whole app — just the **three seams** that show the combination. Read each block as "the coordinates from the table, turned into code."

**1 · The domain core (Lens 3): what a code and a discount *are*.** Pure values, zero infrastructure — this is the testability the ports bought us.

```csharp
// --- Domain floor · Promotions slice ---
public sealed record Money(decimal Amount, string Currency)
{
    public static Money Zero(string currency) => new(0m, currency);
}

public enum BenefitKind { PercentageOff, FixedAmountOff, FreeShipping }

// A PromoCode is an aggregate: it carries the rules that guard its own invariant.
public sealed record PromoCode(
    string Code,
    BenefitKind Benefit,
    decimal BenefitValue,          // 15 => "15% off" or "$15 off", read per Benefit
    DateTimeOffset ExpiresAt,
    int GlobalLimit,
    int PerCustomerLimit);

// What Checkout hands across the district boundary (Lens 4) — nothing more.
public sealed record CartSummary(Money Subtotal, Money Shipping, IReadOnlyList<string> Skus, string CustomerId);

// The outcome of applying a benefit: an amount off, tagged with why.
public sealed record Discount(Money AmountOff, string Reason);
```

**2 · Seam A — Strategy (Lens 6):** each flavor is one class. Adding "BOGO" next season means *adding a file*, not editing these.

```csharp
public interface IDiscountStrategy
{
    BenefitKind Kind { get; }
    Discount Compute(PromoCode code, CartSummary cart);
}

public sealed class PercentageOffStrategy : IDiscountStrategy
{
    public BenefitKind Kind => BenefitKind.PercentageOff;
    public Discount Compute(PromoCode code, CartSummary cart)
    {
        var off = cart.Subtotal.Amount * (code.BenefitValue / 100m);
        return new Discount(new Money(off, cart.Subtotal.Currency), $"{code.BenefitValue}% off");
    }
}

public sealed class FreeShippingStrategy : IDiscountStrategy
{
    public BenefitKind Kind => BenefitKind.FreeShipping;
    public Discount Compute(PromoCode code, CartSummary cart)
        => new(cart.Shipping, "free shipping");
}
```

**3 · Seam B — Specification set (Lens 6):** each rule is independent; we run **all** of them and gather **every** reason. This is the shape Chain-of-Responsibility could not give us.

```csharp
// Snapshot of the counts a rule needs — read once, passed in (keeps rules pure & testable).
public sealed record RedemptionContext(DateTimeOffset Now, int GlobalUsed, int CustomerUsed);

public interface IRedemptionRule
{
    // null == satisfied; otherwise the human-readable reason it failed.
    string? CheckFailure(PromoCode code, CartSummary cart, RedemptionContext ctx);
}

public sealed class NotExpiredRule : IRedemptionRule
{
    public string? CheckFailure(PromoCode code, CartSummary cart, RedemptionContext ctx)
        => ctx.Now <= code.ExpiresAt ? null : $"code expired on {code.ExpiresAt:yyyy-MM-dd}";
}

public sealed class WithinGlobalLimitRule : IRedemptionRule
{
    public string? CheckFailure(PromoCode code, CartSummary cart, RedemptionContext ctx)
        => ctx.GlobalUsed < code.GlobalLimit ? null : "this code has reached its overall limit";
}

public sealed class WithinCustomerLimitRule : IRedemptionRule
{
    public string? CheckFailure(PromoCode code, CartSummary cart, RedemptionContext ctx)
        => ctx.CustomerUsed < code.PerCustomerLimit ? null : "you've already used this code the maximum number of times";
}
```

**4 · Seam C + integrity — the ports and the atomic reserve (Lens 3 + Lens 6).** The `TryReserve` is where the *integrity* -ility becomes real: re-check the cap and append the redemption in one indivisible step.

```csharp
// --- Ports owned by the inner layers; infrastructure implements them (Dependency Rule) ---
public interface IPromoCodeRepository
{
    Task<PromoCode?> FindAsync(string code, CancellationToken ct);
}

public sealed record Redemption(string Code, string CustomerId, Money AmountOff, DateTimeOffset RedeemedAt);

public interface IRedemptionLedger
{
    Task<int> CountGlobalAsync(string code, CancellationToken ct);
    Task<int> CountForCustomerAsync(string code, string customerId, CancellationToken ct);

    // Atomic: re-checks BOTH caps and appends in a single transaction.
    // false => a concurrent redemption exhausted the code between our read and our write.
    Task<bool> TryReserveAsync(Redemption redemption, int globalLimit, int perCustomerLimit, CancellationToken ct);
}
```

**5 · The Coordinator (Lens 5):** it *sequences* the three seams and computes nothing itself. Notice how thin it is — that thinness is the whole point.

```csharp
public sealed class RedemptionCoordinator(
    IPromoCodeRepository codes,
    IRedemptionLedger ledger,
    IReadOnlyDictionary<BenefitKind, IDiscountStrategy> strategies,
    IReadOnlyList<IRedemptionRule> rules,
    TimeProvider clock)
{
    public async Task<RedemptionResult> RedeemAsync(string code, CartSummary cart, CancellationToken ct)
    {
        var promo = await codes.FindAsync(code, ct);
        if (promo is null)
            return RedemptionResult.Rejected(new[] { "unknown promo code" });

        var ctx = new RedemptionContext(
            clock.GetUtcNow(),
            await ledger.CountGlobalAsync(code, ct),
            await ledger.CountForCustomerAsync(code, cart.CustomerId, ct));

        // Seam B: every rule, every reason — never stop at the first failure.
        var failures = rules
            .Select(rule => rule.CheckFailure(promo, cart, ctx))
            .OfType<string>()          // drop the nulls (satisfied rules)
            .ToArray();
        if (failures.Length > 0)
            return RedemptionResult.Rejected(failures);

        // Seam A: the flavor axis, absorbed by Strategy.
        var discount = strategies[promo.Benefit].Compute(promo, cart);

        // Integrity: the counts above are advisory; the ledger's reserve is the source of truth.
        var redemption = new Redemption(code, cart.CustomerId, discount.AmountOff, ctx.Now);
        var reserved = await ledger.TryReserveAsync(redemption, promo.GlobalLimit, promo.PerCustomerLimit, ct);
        return reserved
            ? RedemptionResult.Applied(discount)
            : RedemptionResult.Rejected(new[] { "that code was just exhausted — try another" });
    }
}

// Special Case: a result that always answers, so callers never null-check.
public sealed record RedemptionResult(bool Success, Discount? Discount, IReadOnlyList<string> Reasons)
{
    public static RedemptionResult Applied(Discount d) => new(true, d, Array.Empty<string>());
    public static RedemptionResult Rejected(IReadOnlyList<string> reasons) => new(false, null, reasons);
}
```

**Same reasoning, in Rust.** The syntax changes; the *trail* does not. Traits are our Strategy and Specification seams; the reserve still goes through a port.

```rust
// Seam A — Strategy: one implementor per flavor. New campaign benefit = new type.
pub trait DiscountStrategy {
    fn kind(&self) -> BenefitKind;
    fn compute(&self, code: &PromoCode, cart: &CartSummary) -> Discount;
}

pub struct PercentageOff;
impl DiscountStrategy for PercentageOff {
    fn kind(&self) -> BenefitKind { BenefitKind::PercentageOff }
    fn compute(&self, code: &PromoCode, cart: &CartSummary) -> Discount {
        let off = cart.subtotal * (code.benefit_value / 100.0);
        Discount { amount_off: off, reason: format!("{}% off", code.benefit_value) }
    }
}

// Seam B — Specification: each rule independent; the coordinator runs ALL and collects ALL.
pub trait RedemptionRule {
    fn check_failure(&self, code: &PromoCode, cart: &CartSummary, ctx: &RedemptionContext) -> Option<String>;
}

pub struct WithinGlobalLimit;
impl RedemptionRule for WithinGlobalLimit {
    fn check_failure(&self, code: &PromoCode, _cart: &CartSummary, ctx: &RedemptionContext) -> Option<String> {
        (ctx.global_used >= code.global_limit)
            .then(|| "this code has reached its overall limit".to_string())
    }
}

impl Redeemer {
    pub fn redeem(&self, code: &str, cart: &CartSummary) -> RedemptionResult {
        let Some(promo) = self.codes.find(code) else {
            return RedemptionResult::rejected(vec!["unknown promo code".into()]);
        };
        let ctx = self.context_for(&promo, cart);

        let failures: Vec<String> = self.rules.iter()
            .filter_map(|rule| rule.check_failure(&promo, cart, &ctx))   // run all, keep reasons
            .collect();
        if !failures.is_empty() {
            return RedemptionResult::rejected(failures);
        }

        let discount = self.strategies[&promo.benefit].compute(&promo, cart);
        let redemption = Redemption::new(code, &cart.customer_id, &discount);
        if self.ledger.try_reserve(&redemption, &promo) {           // atomic re-check + append
            RedemptionResult::applied(discount)
        } else {
            RedemptionResult::rejected(vec!["that code was just exhausted — try another".into()])
        }
    }
}
```

Same seams, same roles, same forces — different alphabet. That's the proof the *method* travels, not the syntax.

## 🧾 The trail

Here's the whole point of the lesson in one table. Cover the right two columns and you should be able to *derive* them from the left. That derivability **is** the skill. 🧠

| Component / Pattern | Lens / force that produced it | Why it exists |
| --- | --- | --- |
| `PromoCode` aggregate + `Money`/`Discount` VOs | Lens 1 (language) + Lens 3 (stable core) | the "never past the cap" invariant lives *with* the data it guards |
| `Promotions` slice (thin `CartSummary` boundary) | Lens 4 (capability + language shift) | campaigns change on a different cadence than checkout |
| `RedemptionCoordinator` (Coordinator) | Lens 5 (one job: sequence) | prevents the `CouponManager` god object |
| `IDiscountStrategy` + impls (Strategy) | Lens 2 seam A → Lens 6 | new flavor = new class, zero edits elsewhere |
| `IRedemptionRule` set (Specification) | Lens 2 seam B → Lens 6 | run *all* rules, return *every* failure reason |
| Ports + `PromoCodeRepository` | Lens 3 (Dependency Rule) | domain testable with zero infrastructure |
| `IRedemptionLedger.TryReserve` (Ledger + Unit of Work) | Lens 1 integrity -ility → Lens 6 | atomic check-and-append kills the double-spend race |

**What we deliberately did NOT build (Lens 7 / YAGNI):** 🗑️

- **No `DiscountEngine`** — it was a dictionary lookup in a costume; the registry *is* the seam. Promote it later if selection ever grows real logic (a one-class change).
- **No distributed/multi-region reservation or Saga** — one transaction covers today; the `IRedemptionLedger` *port* is the seam we'd extend, so the cost of adding it stays low.
- **No promo-code generation subsystem** — out of scope; codes come from marketing.
- **No configurable validation framework** — a plain fold over Specifications beats a config-driven pipeline nobody asked for.

And the line to tattoo on your monitor:

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

## 🙌 Now do it yourself

You just watched the loop. Watching isn't doing — so go run it on problems where the *forces are different* and see the method bend without breaking:

- **[e-01 · URL Shortener](e-01-case-url-shortener.md)** — deceptively tiny; where do the seams even *are* when the domain is "make a short string"? 🔗
- **[e-02 · Order Checkout](e-02-case-order-checkout.md)** — layers + DDD + patterns colliding; the aggregate and Money value-object get serious. 🛒
- **[e-03 · Market-Data Ingestion Pipeline](e-03-case-market-data-ingestion-pipeline.md)** — pipes, filters, and processors; Lens 6 goes stage-shaped. 📈
- **[e-04 · Trading Signal Engine](e-04-case-trading-signal-engine.md)** — Strategy/State/Observer under one roof; when an Engine role name *is* earned. ⚙️
- **[e-05 · Notification Service](e-05-case-notification-service.md)** — channels, providers, and events; the reactive lens in anger. 📣

Then see the loop *fail* — **[e-06 · Anti-Patterns & Smells](e-06-anti-patterns-and-smells.md)** is what your design becomes when you skip Lens 7 — and collect the whole thing on one page in **[e-07 · The Playbook](e-07-the-playbook.md)**. 📋

For each: don't peek at "the design that fell out" first. Read the brief, run the seven lenses yourself, write *your* trail — *then* compare. The gap between your trail and ours is exactly your next lesson.

## 🎯 Takeaways

- **Design is a process, not a talent.** Seven questions, in order, turn a paragraph into a defensible structure. 🔬
- **Lens 2 is the money lens.** Find the axes that vary for *different reasons*; each one is a seam, and each seam names its own pattern. 🔀
- **Rank your -ilities — they pick your patterns.** Here, evolvability summoned Strategy + Specification; integrity summoned Unit-of-Work. Different qualities, different pattern families. 🥇🥈
- **Same trigger ≠ same seam.** Discount flavors and validation rules both change "when marketing changes," but *select-one* and *run-all* are different shapes → different patterns. ✂️
- **Lens 7 cuts both ways.** It splits god-objects *and* deletes the `DiscountEngine` you were about to build for a future that isn't here. 🎭
- **Keep the trail, not just the code.** If you can't trace a box back to the lens that made it, you didn't design it — you decorated. 🧾

---

[← Prev: Events & Reactive](../part-d-lingo-concepts/d-06-events-and-reactive.md) · **E · Combinations → The Method, End-to-End** · [Next: Case: URL Shortener →](e-01-case-url-shortener.md)
