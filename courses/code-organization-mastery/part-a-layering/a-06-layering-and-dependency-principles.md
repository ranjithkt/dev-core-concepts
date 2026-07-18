---
title: "Layering & Dependency Principles"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-06"
summary: "The knobs that make layering actually mean something — open vs closed layers, relaxed vs strict layering, the three 'directions' everyone conflates (dependency vs call vs data-flow), and published vs public interfaces — plus a map to the dependency principles that live in other Parts."
---

[← Prev: More Architectural Styles](a-05-more-architectural-styles.md) · **A · Layering → Layering & Dependency Principles** · [Next: Deployment Topologies →](a-07-deployment-topologies.md)

# 🧭 Layering & Dependency Principles

You already have the big rule: [a-03](a-03-the-dependency-rule-and-boundaries.md) taught you that **source dependencies point inward toward stable policy**, and the [styles catalog](a-02-architectural-styles-catalog.md) showed you the shapes that rule produces. This lesson is the **hub of fine print** — the handful of principles that decide *how strict* your floors really are, *which way* the arrows actually point (there are three kinds, and people mix them up constantly 😵‍💫), and *how much a change costs* once someone outside your module depends on you.

This is [**Lens 3 — Layers**](../00-start-here/00-03-the-decomposition-method.md) at full resolution: not just "put stable code deep and volatile code at the edge," but the exact dials — **open/closed**, **relaxed/strict**, **direction**, **published/public** — that a senior engineer turns on purpose. And because every dial trades one force against another (isolation vs indirection, safety vs velocity), each one is ultimately a [**Lens 7 — Forces Check**](../00-start-here/00-03-the-decomposition-method.md) 🎛️.

**a-06 is a *hub*, not a warehouse.** It **owns** four genuinely-new principles (below) and then hands you a **map** to the many dependency principles that are *owned by other Parts* — DIP, the package principles, Anti-Corruption Layer, Layer Supertype, DTO mapping, and friends. Own four; know where the rest live. Let's turn the dials. 🎚️

---

## Open vs Closed Layers

**🏙️ Intuition:** In our software city, a **closed** floor is one the elevator **must stop at** — every trip through the building passes through it (think: security screening on every floor). An **open** floor is one the express elevator may **skip** — it's there if you want it, but you're allowed to blow right past it. 🛗

**The principle** (from the POSA *Layers* pattern): a layer is **closed** if a request *must* pass through it to reach the layer beneath — each layer knows only the layer directly below, giving you **maximum isolation and substitutability**. A layer is **open** if upper layers are *permitted to bypass it* and call further down. You deliberately open a layer that exists only as an *optional convenience* — a shared "services-sideways" layer, a caching layer, a utilities layer — where forcing every caller to traverse it would produce nothing but meaningless pass-through methods.

**✅ Use closed when:** you want each layer to be independently swappable and change-isolated. This is the **default**, and it's what makes "replace the persistence layer without touching the domain" true.

**✅ Open a layer when:** it's a genuine cross-cutting convenience (shared kernel, caching, logging helpers) and mandatory traversal would only manufacture do-nothing forwarders — the classic road to the [Architecture Sinkhole](#principles-that-live-elsewhere).

**Shape:**

```text
   Presentation  ─┐
                  │  (closed: must pass through the next layer down)
   Application   ─┤────────────────┐
                  │                 │  Shared Services  ◀── OPEN: any layer above may
   Domain        ─┘◀────────────────┘  (bypassable)          call it directly, or skip it
```

**⚠️ Pitfall:** open *everything* and "layers" become decoration — nobody can tell who may call whom, and your isolation guarantee evaporates. Keep a layer closed *unless you can name the reason it's open* ("it's a shared utility with no state of its own").

**🌍 Exemplars:** the *Layers* pattern in Buschmann et al., *Pattern-Oriented Software Architecture, Vol. 1*; Mark Richards discusses open/closed layers explicitly in [Software Architecture Patterns](https://www.oreilly.com/radar/contrasting-architecture-patterns-with-design-patterns/) (O'Reilly).

**🔗 See:** [Relaxed vs Strict Layering](#relaxed-vs-strict-layering) (the same dial, viewed as "how far may I skip"), and the sinkhole risk in [Part E · e-06](../part-e-combinations/e-06-anti-patterns-and-smells.md).

---

## Relaxed vs Strict Layering

**🏙️ Intuition:** **Strict** layering is taking the stairs **one floor at a time** — a layer may call only the layer immediately below it. **Relaxed** layering is an **express elevator to any lower floor** — a layer may call *any* layer beneath it, not just its neighbor. 🪜🆚🛗

This is the same knob as open/closed, viewed from the caller's seat: **strict layering ⇔ every layer is closed**; **relaxed layering ⇔ lower layers are effectively open to being skipped.** (Fowler calls the relaxed form "layering with a bypass" in [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html).)

**✅ Use strict when:** you want maximal isolation — any layer can be replaced or reasoned about knowing only its immediate neighbor. The cost is **pass-through boilerplate**: a query that a Presentation layer could answer straight from a read model instead trudges through an Application delegate that adds nothing.

**✅ Use relaxed when:** the trivial delegations outweigh the isolation they buy. A common, sane example: **reads** go relaxed (a controller queries a read model directly — CQRS-lite 🎯) while **writes** stay strict (commands go through the Application layer that enforces invariants).

**Looks like:**

```csharp
// STRICT: the query is forced through an Application delegate that adds nothing but a hop.
public sealed class GetInvoiceController(InvoiceAppService app)          // Presentation → Application only
{
    public InvoiceDto Get(Guid id) => app.GetInvoice(id);                // app just forwards to the read store
}

// RELAXED: reads skip the do-nothing delegate and hit the read model directly.
public sealed class GetInvoiceController(IInvoiceReadStore reads)         // Presentation → (skips App) → Data
{
    public InvoiceDto Get(Guid id) => reads.Summary(id);                  // one fewer hop, one more coupling
}
```

**⚠️ Pitfall:** relaxed layering that nobody polices erodes into a [Big Ball of Mud](../part-e-combinations/e-06-anti-patterns-and-smells.md) where every layer reaches into every other; strict layering applied to value-free layers bloats into a sinkhole of forwarders. The choice is a **[Lens 7](../00-start-here/00-03-the-decomposition-method.md) forces call**, not a religion.

**🌍 Exemplars:** Fowler, [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html); most web stacks ship *relaxed* by default (controllers freely reach a read side for queries).

**🔗 See:** [Open vs Closed Layers](#open-vs-closed-layers) (same knob), [a-03](a-03-the-dependency-rule-and-boundaries.md) (the inward-arrow rule that governs *dependencies* even when *calls* are relaxed).

---

## Dependency Direction vs Call Direction vs Data-Flow Direction

> 🚩 **The flagship confusion of this whole Part.** "Which way do the arrows point?" has **three different answers**, and conflating them is why people argue past each other about layering. [a-03](a-03-the-dependency-rule-and-boundaries.md) flagged two of them in a single bullet; here we put all **three** on the table, side by side, in code.

**🏙️ Intuition:** in a building, three completely different things "flow": the **blueprint's reference lines** (which room's design assumes which other room exists), the **path a visitor walks** (reception → office → archive), and the **paperwork** they hand over and get back. Those are three different diagrams of the *same* building. Software has the exact same three:

- **Dependency direction** — the **compile-time** `using`/`use` arrows. *Which module's source names which other module.* Governed by the [Dependency Rule](a-03-the-dependency-rule-and-boundaries.md): **points inward, toward stable policy.**
- **Call direction** — the **runtime** control flow. *Who invokes whom when a request executes.* A request enters at the edge, flows **down** through the layers, and the domain then **calls back out** through a port to make infrastructure do work.
- **Data-flow direction** — *where the values travel.* Input arrives as a command/query and flows **in** to the domain; results flow **out** to the caller; fetched rows flow **in**, effects flow **out**. In event/callback flows it can even run *opposite* to the call that triggered it.

**The three, on one stack:**

```text
   (A) DEPENDENCY (compile-time)        (B) CALL (runtime)              (C) DATA-FLOW (values)

   Presentation ─┐                      Presentation                    request DTO ─┐ in
   Application  ─┤─▶ Domain             │ 1. call in                                 ▼
   Infra ───────┘   (all point at       ▼ 2. call down                 Application → Domain
                     the stable core)   Application                                  │
                                        ▼ 3. run rules                 Domain result │ out
   Domain owns IPort;                   Domain ──4. call OUT──▶ Infra   ◀── DTO ◀─────┘
   Infra DEPENDS INWARD to implement it  (through the port it owns)     rows flow back IN, up
```

Read it as: **(A) arrows all point to the Domain. (B) control walks down and then out through the port. (C) data goes in as a request and comes back out as a result.** The Domain **depends on** nothing outward, yet at runtime it **calls** outward (through an interface it owns) and **receives data** back inward. All three coexist without contradiction — because they are answering different questions.

Here's the whole thing in **C#** — one use case, annotated with all three axes:

```csharp
// (A) DEPENDENCY: this file names ONLY the port it owns — never a concrete vendor/DB type.
namespace Shop.Application;

public sealed record PriceQuote(decimal Amount, string Currency);   // (C) data that flows OUT

public interface IRateProvider { decimal RateFor(string currency); } // the PORT — owned inward

public sealed class QuotePrice(IRateProvider rates)                  // depends on the abstraction, not the impl
{
    public PriceQuote Handle(string currency, decimal usd)           // (C) data flows IN: (currency, usd)
    {
        var rate = rates.RateFor(currency);   // (B) CALL points OUT to infra; (C) rate flows back IN
        return new PriceQuote(usd * rate, currency);  // (C) result flows OUT to the caller
    }
}
```

```csharp
// (A) DEPENDENCY points INWARD: Infrastructure references Application to implement the port.
// (B) At runtime the domain CALLS this; the compile-time arrow still points the other way. 🔁
namespace Shop.Infrastructure;
using Shop.Application;

public sealed class HttpRateProvider(HttpClient http) : IRateProvider
{
    public decimal RateFor(string currency) => /* fetch from an FX API */ 0.92m;
}
```

The same story in **Rust**, where the crate/module graph makes the *dependency* direction physically unbreakable while calls and data still move the other way:

```rust
mod app {
    pub struct PriceQuote { pub amount: f64, pub currency: String }        // (C) flows OUT

    pub trait RateProvider { fn rate_for(&self, currency: &str) -> f64; }  // the PORT — owned inward

    // (A) `app` names no infra type. (B) the call goes OUT through the trait. (C) data in → out.
    pub fn quote_price<R: RateProvider>(rates: &R, currency: &str, usd: f64) -> PriceQuote {
        let rate = rates.rate_for(currency);          // (B) call OUT; (C) `rate` flows back IN
        PriceQuote { amount: usd * rate, currency: currency.to_string() }  // (C) result flows OUT
    }
}

mod infra {
    use crate::app::RateProvider;                     // (A) infra DEPENDS INWARD on `app`
    pub struct HttpRates;
    impl RateProvider for HttpRates {                 // (B) runtime: `app` calls back into here
        fn rate_for(&self, _currency: &str) -> f64 { 0.92 }   // real fetch elided
    }
}
```

**Summary table** (pin this to your wall 📌):

| Axis | When it's fixed | Which way | Governed by |
| --- | --- | --- | --- |
| **Dependency** | Compile time (`using`/`use`, crate deps) | **Inward**, toward stable policy | [The Dependency Rule](a-03-the-dependency-rule-and-boundaries.md) + [DIP](../part-b-oo-foundations/b-01-solid.md#dependency-inversion-principle-dip) |
| **Call** | Runtime (control flow) | In at the edge, **down**, then **out** through a port | The port/adapter wiring |
| **Data-flow** | Runtime (values) | **In** as command/query, **out** as result | The DTOs / return values |

**⚠️ Pitfall:** "but the domain *calls* the database, so it *depends* on it!" — no. It calls an **interface it owns**; the *dependency* arrow (compile-time) points from the database **into** the domain. Watching data flow *down* and concluding dependencies point *down* is the single most common layering mistake. Dependency ≠ call ≠ data-flow. 🧠

**🔗 See:** [a-03](a-03-the-dependency-rule-and-boundaries.md) owns the Dependency Rule and port ownership; the [Port role name](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port) lives in Part D; the inversion mechanism is [DIP](../part-b-oo-foundations/b-01-solid.md#dependency-inversion-principle-dip).

---

## Published vs Public Interfaces

**🏙️ Intuition:** a **public** door is one anyone *inside your building* may use — you can move it, widen it, or wall it up whenever you like, because you control everyone who walks through it. A **published** address is the one **printed on business cards handed out across the city** 📇 — change it and you owe the world a deprecation notice, a forwarding sign, and a grace period. **Same visibility keyword, wildly different cost of change.**

**The principle** (Martin Fowler, *Public versus Published Interfaces*): an interface being **public** merely means *other code can reach it*. An interface being **published** means *you have committed to it for consumers you cannot change in lockstep* — another team, another repository, an external download. Publishing is a **promise, not a keyword**: it raises the cost of every future change and drags in versioning and deprecation obligations.

Why it belongs in a layering lesson: the **layer/module boundary is exactly where "public" quietly becomes "published."** Inside one deployable you refactor a public API at will. The moment a *different* binary or team depends on it, a breaking change costs coordination — and a [SemVer](https://semver.org/) major.

**Language grounding — the distinction is real, and tools enforce it:**

- **Rust:** `pub` on an item of a library crate = **published** (your public API surface; a breaking change to it demands a major version bump). `pub(crate)` = *public-but-internal* — visible across your crate, **not** part of the published surface. The tool [`cargo-semver-checks`](https://github.com/obi1kenobi/cargo-semver-checks) mechanically flags when a change to your **published** `pub` API would break downstream crates.
- **C#:** a `public` type in an assembly other people consume is **published**; keep a type public-to-you-but-not-published with `internal` (plus `[InternalsVisibleTo]` for your own tests). The [Roslyn public-API analyzers](https://github.com/dotnet/roslyn-analyzers) literally track your published surface in `PublicAPI.Shipped.txt` (published — breaking it is an error) vs `PublicAPI.Unshipped.txt` (public but not yet committed) — a ledger of "published vs merely public."

**✅ Use when:** draw the **published** boundary *deliberately and small* — expose the minimum, keep everything else `internal` / `pub(crate)`. Widen (publish) an interface only once it's stable enough to promise.

**⚠️ Pitfall:** treating every `public`/`pub` as free to change → you shatter downstream consumers on a Tuesday. The opposite, **over-publishing** (leaking internals into your public surface) → you can never refactor without a major bump. Both are the *same* failure: not distinguishing *accessible* from *committed*.

**🌍 Exemplars:** Martin Fowler, [*Public versus Published Interfaces*](https://martinfowler.com/ieeeSoftware/published.pdf) (IEEE Software); [`cargo-semver-checks`](https://github.com/obi1kenobi/cargo-semver-checks); the [Roslyn public-API analyzers](https://github.com/dotnet/roslyn-analyzers).

**🔗 See:** [Separated Interface](../part-c-design-patterns/c-09-enterprise-poeaa-remainder.md#separated-interface) (physically place a published port away from its impl), the package principles below (a *published component's* stability & abstractness), and [Lens 7](../00-start-here/00-03-the-decomposition-method.md) (publishing is a modifiability-vs-reach tradeoff).

---

## 🎚️ Choosing among the layering knobs

The first two principles are the **same dial** — "how much may a caller skip?" — and the second two are about **arrows and contracts**. A quick decision hint:

| If you want… | Turn the dial to… | Accept the cost of… |
| --- | --- | --- |
| Maximum isolation / swappability | **Closed / Strict** (default) | Pass-through boilerplate (watch for the sinkhole) |
| Fewer do-nothing hops for a shared utility | **Open** that one layer | Weaker "who-calls-whom" guarantees |
| Less indirection on reads while writes stay safe | **Relaxed** reads, strict writes | Upper layers coupling to more lower layers |
| To refactor freely later | Keep the **published** surface tiny (`internal`/`pub(crate)`) | Slightly more wiring at the boundary |

Default to **closed + strict + a small published surface**, then *open/relax/publish on purpose* when [Lens 7](../00-start-here/00-03-the-decomposition-method.md) says the indirection costs more than the isolation buys. 🎛️

---

## Principles that live elsewhere

This is the hub's other half: the dependency principles you'll reach for constantly, but which are **owned by other Parts** (so they're defined once, not duplicated here). Here's the map. 🗺️

| Principle | Lives in | Why it's there (one line) |
| --- | --- | --- |
| **The Dependency Rule & Ports/Adapters** | [a-03](a-03-the-dependency-rule-and-boundaries.md) | The inward-arrow rule + who *owns* the port (the consumer, not the implementor). |
| **Dependency Inversion Principle (DIP)** | [b-01](../part-b-oo-foundations/b-01-solid.md#dependency-inversion-principle-dip) | The SOLID principle that *lets* the arrow point inward — both sides depend on an abstraction. |
| **ADP / SDP / SAP + the Main Sequence** | [b-06](../part-b-oo-foundations/b-06-package-and-module-principles.md) | Layering at the *package/component* scale: keep the dependency graph a DAG, depend toward stability, match abstractness to stability. |
| **Anti-Corruption Layer** | [c-07](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) | A translation boundary that stops a foreign model leaking inward — the Dependency Rule at the *semantic* level. |
| **Layer Supertype** | [c-09](../part-c-design-patterns/c-09-enterprise-poeaa-remainder.md#layer-supertype) | A base type holding behavior common to all types in a layer. |
| **Separated Interface** | [c-09](../part-c-design-patterns/c-09-enterprise-poeaa-remainder.md#separated-interface) | Define the interface in a package separate from its implementation — how you *physically* enforce port ownership. |
| **DTO & Data Mapper** | [c-05](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) · [c-05](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper) · [Mapper role](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) | How data crosses a layer/process boundary without dragging the domain (or the DB schema) along with it. |
| **Humble Object** | *(not yet homed in this course)* | Push logic out of a hard-to-test edge (a view, controller, or gateway) into a plain, testable collaborator, so the boundary itself stays thin. |
| **Architecture Sinkhole** | [e-06](../part-e-combinations/e-06-anti-patterns-and-smells.md) | What closed/strict layering degrades into when the layers add no value — requests fall straight through do-nothing forwarders (the *Lasagna* smell). |

> 🧭 **How to use this map:** when a design question is really about *dependencies between components* (not floors within one), you're in [b-06](../part-b-oo-foundations/b-06-package-and-module-principles.md) territory (ADP/SDP/SAP). When it's about *what crosses a boundary*, it's DTO/Data Mapper ([c-05](../part-c-design-patterns/c-05-enterprise-patterns.md#dto)) and the Anti-Corruption Layer ([c-07](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer)). When it's about *who owns the abstraction*, you're back in [a-03](a-03-the-dependency-rule-and-boundaries.md). This lesson just owns the four dials you turn *within* a layered design.

---

## 🎁 Takeaways

- **Open vs Closed / Relaxed vs Strict are one dial:** *how far may a caller skip?* Default **closed + strict** (max isolation); **open** a layer or go **relaxed** only when the pass-through boilerplate costs more than the isolation buys — a [Lens 7](../00-start-here/00-03-the-decomposition-method.md) call. Over-relaxing → Big Ball of Mud; over-closing value-free layers → the [sinkhole](../part-e-combinations/e-06-anti-patterns-and-smells.md).
- **Three directions, not one:** **dependency** (compile-time, points inward), **call** (runtime, goes down then out through a port), **data-flow** (in as a request, out as a result). The domain *depends on* nothing outward yet *calls* outward through a port it owns — dependency ≠ call ≠ data-flow.
- **Public ≠ Published:** *accessible* is cheap to change; *committed-to for outside consumers* is expensive. Keep the **published** surface small (`internal` / `pub(crate)`), and let tools like `cargo-semver-checks` and the Roslyn public-API analyzers guard it.
- **a-06 is a hub:** it owns those four dials and *maps* you to the dependency principles owned elsewhere — DIP ([b-01](../part-b-oo-foundations/b-01-solid.md#dependency-inversion-principle-dip)), the package principles ([b-06](../part-b-oo-foundations/b-06-package-and-module-principles.md)), ACL ([c-07](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer)), Layer Supertype / Separated Interface ([c-09](../part-c-design-patterns/c-09-enterprise-poeaa-remainder.md#layer-supertype)), DTO/Data Mapper ([c-05](../part-c-design-patterns/c-05-enterprise-patterns.md#dto)).

Next, we take these floors *out of the building* and ask where they actually **run** — one process, many services, functions, or the edge. 🚀

---

[← Prev: More Architectural Styles](a-05-more-architectural-styles.md) · **A · Layering → Layering & Dependency Principles** · [Next: Deployment Topologies →](a-07-deployment-topologies.md)
