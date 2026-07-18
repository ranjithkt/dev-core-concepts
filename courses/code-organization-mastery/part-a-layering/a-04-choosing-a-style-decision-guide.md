---
title: "Choosing a Style — Decision Guide"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-04"
summary: "A decision tree, a heuristics table, and a comparison chart for picking an architectural style from your forces — plus a blunt warning about cargo-culting microservices."
---

[← Prev: The Dependency Rule & Boundaries](a-03-the-dependency-rule-and-boundaries.md) · **A · Layering → Choosing a Style** · [Next: More Architectural Styles →](a-05-more-architectural-styles.md)

# 🧭 Choosing a Style — Decision Guide

You've met the twelve shapes ([a-02](a-02-architectural-styles-catalog.md)) and the rule that makes any of them honest ([a-03](a-03-the-dependency-rule-and-boundaries.md)). Now the question that actually shows up in your job: **which one do I pick — right now, for *this* system?** 🤔

The wrong way to answer is "whatever's trending on the conference circuit." The right way is to run [**Lens 7 — the Forces Check**](../00-start-here/00-03-the-decomposition-method.md): identify your top two -ilities and your team/scale constraints, and choose the style that *optimizes those forces* at a cost you can afford. This lesson turns that into a tree, a table, and a chart you can actually use. 🗺️

> 🧠 The meta-rule for this entire lesson: **you are choosing which forces to optimize and which costs to accept.** There is no "best" style, only "best for these forces." Anyone who names their favorite style before hearing your forces is selling something. 🛒

## 🌳 The decision tree

Start at the top. Follow the first branch that matches your dominant force. (Most real systems will land on *several* leaves at once — that's fine; styles [combine](a-02-architectural-styles-catalog.md), and later branches refine earlier ones rather than overriding them.)

```text
START: what is the DOMINANT force for THIS system?
│
├─ 1. "The domain is thin CRUD; ship it fast, small team."
│        └─▶ Layered N-Tier   (keep it simple; you can grow into hexagonal later)
│
├─ 2. "The domain is rich/valuable; I must test rules in isolation & swap infrastructure."
│        └─▶ Hexagonal / Onion / Clean   (the inward-pointing family — pick the dialect your team likes)
│              └─ want explicit, named use-cases + shared vocabulary? ─▶ Clean
│              └─ think in domain-centric rings?                       ─▶ Onion
│              └─ want symmetric driving/driven adapters?              ─▶ Hexagonal
│
├─ 3. "Feature teams own features end-to-end; 'where's the X code?' keeps hurting."
│        └─▶ Vertical Slice   (organize by feature; run it OVER a hexagonal core)
│
├─ 4. "Reads and writes have very different shapes/scale."
│        └─▶ CQRS   (split read/write models; add Event Sourcing only if you need the log)
│
├─ 5. "Many independent reactions to the same occurrence; loose coupling across subsystems."
│        └─▶ Event Driven   (pub/sub + a broker; make consumers idempotent)
│
├─ 6. "The work is a linear transformation of data through stages."
│        └─▶ Pipes and Filters   (a Pipeline of independent filters)
│
├─ 7. "Third parties / other teams must extend behavior without touching the core."
│        └─▶ Microkernel / Plugin   (small stable core + plug-in contract)
│
├─ 8. "I have REAL pressure: independent deploy cadence, team autonomy at scale, or
│       genuinely divergent scaling per capability — and I can pay the ops tax."
│        └─▶ Microservices / SOA   (boundaries = bounded contexts; see the warning below ⚠️)
│              └─ but first, seriously: could a MODULAR MONOLITH do this? ─▶ usually YES
│
├─ 9. "Extreme, spiky throughput at low latency; the central database IS the bottleneck."
│        └─▶ Space Based   (in-memory data grid + processing units; async DB writer)
│
└─ 10. (Always, for the UI floor, orthogonally): pick an MVC / MVVM / MVP flavor
         to match your UI framework — it composes with any choice above.

Then LOOP (Lens 7): did the chosen shape deliver your top-2 -ilities without over-building?
   • over-built (ceremony for imaginary futures)?  ─▶ collapse a seam, drop a style
   • under-built (a god-component, untestable core)? ─▶ add a boundary/port
Re-decide until it settles.
```

Two things to notice. First, the tree branches on **forces**, not on preferences — every leaf is reached by a *need*. Second, most branches are **compatible**: a mature system is often "vertical slices (3) over a hexagonal core (2), with CQRS (4) on the read-heavy module and events (5) between contexts." Choosing a style is rarely picking *one*; it's assembling a *coherent stack*. 🥞

## 📋 Heuristics table: situation → style

When you don't want to walk the tree, scan this. Each row maps a *recognizable situation* to a recommended style and the **force** that drives the choice:

| If your situation is… | The driving force (-ility) | Reach for… |
| --- | --- | --- |
| Small team, CRUD-ish app, ship this quarter | simplicity, time-to-market | [Layered N-Tier](a-02-architectural-styles-catalog.md#layered-n-tier) |
| Rich business rules, must unit-test without a DB | testability, evolvability | [Hexagonal](a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) / [Onion](a-02-architectural-styles-catalog.md#onion) / [Clean](a-02-architectural-styles-catalog.md#clean) |
| Will swap vendors/DB/transport; multiple entry points | replaceability, portability | [Hexagonal](a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) |
| Feature teams; "find the checkout code" is hard | cohesion, team velocity | [Vertical Slice](a-02-architectural-styles-catalog.md#vertical-slice) |
| Read load ≫ write load, or divergent read/write models | scalability, performance | [CQRS](a-02-architectural-styles-catalog.md#cqrs) |
| One event → many independent reactions | decoupling, extensibility | [Event Driven](a-02-architectural-styles-catalog.md#event-driven) |
| Multi-stage data transformation / ETL / ingestion | composability, modularity | [Pipes and Filters](a-02-architectural-styles-catalog.md#pipes-and-filters) |
| Product's value is user/3rd-party extensions | extensibility without core change | [Microkernel Plugin](a-02-architectural-styles-catalog.md#microkernel-plugin) |
| Independent deploy + team autonomy at real scale | deployability, autonomy | [Microservices SOA](a-02-architectural-styles-catalog.md#microservices-soa) ⚠️ |
| DB is the throughput wall; low-latency spikes | elastic scalability, latency | [Space Based](a-02-architectural-styles-catalog.md#space-based) |
| Any non-trivial UI | presentation separation, testable UI | [MVC / MVVM / MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp) |

Remember the ranking discipline from [Lens 1](../00-start-here/00-03-the-decomposition-method.md): **you cannot maximize every -ility.** Pick the top two for *this* system and let the rest be "good enough." A style that nails testability and evolvability but costs some raw performance is the *right* call for a domain-heavy app — and the *wrong* one for a latency-critical hot path. Same styles, different forces, opposite decisions. That's not inconsistency; that's engineering. ⚖️

## ⚠️ The big one: don't cargo-cult microservices

This deserves its own soapbox, because it's the most expensive mistake in the catalog. 📦🙅

**Cargo-culting** is copying a ritual because a successful group did it, without the conditions that made it work. Netflix and Amazon run thousands of microservices — so a five-person startup splits its app into fifteen services and… reinvents suffering. Here's why it usually backfires:

- **Conway's Law bites.** *"Organizations design systems that mirror their communication structure."* If you have three teams, you get three natural service seams — not fifteen. Cut services along your **org and bounded-context** lines, not along nouns you happened to think of. Splitting `Order`, `OrderItem`, and `OrderStatus` into three services isn't architecture; it's a group project with network calls. 🌐😱
- **You often build a *distributed monolith*** — services so chatty and co-deployed that you pay *all* the distributed-systems tax (network latency, partial failure, [circuit breakers](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker), [retries](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff), eventual consistency, distributed tracing) and get *none* of the independence (you still can't deploy one without the others). Worst of both worlds. 💀
- **The ops tax is real and permanent.** Each service wants its own pipeline, DB, dashboards, on-call, and versioned contracts. Multiply by N. That budget comes straight out of *building features.*

**The prescription:** start with a **modular monolith** — one deployable, but with strict internal boundaries ([the Dependency Rule](a-03-the-dependency-rule-and-boundaries.md) + [vertical slices](a-02-architectural-styles-catalog.md#vertical-slice) + clean bounded contexts). You get most of the isolation with none of the network. Then **extract a service only when a specific, measured pressure demands it**: this module needs to scale independently, or a separate team needs an independent deploy cadence, or it has a genuinely different availability requirement. Extraction is easy *if* your boundaries were already clean — which is the whole point of Part A. 🎯 (The [Strangler Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) pattern is how you extract incrementally.)

> 🧠 Rule of thumb: *Microservices are a solution to an **organizational-scale** problem, not a code-tidiness problem. If your reason is "clean code," you want a modular monolith. If your reason is "these two teams keep blocking each other's deploys," now we're talking.*

## 📊 Comparison at a glance

One chart to hold the tradeoffs side by side. "Coupling unit" = the thing that changes together; "main cost" = what you pay for the primary benefit:

| Style | Primary force optimized | Coupling / unit of change | Best at scale of… | Main cost you accept |
| --- | --- | --- | --- | --- |
| [Layered N-Tier](a-02-architectural-styles-catalog.md#layered-n-tier) | simplicity, familiarity | technical layer | small–medium | invites downward leak; features scattered |
| [Hexagonal](a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) | testability, replaceability | the domain core | any (domain-heavy) | interface + wiring ceremony |
| [Onion](a-02-architectural-styles-catalog.md#onion) | domain purity | concentric rings | medium–large | over-structure for tiny apps |
| [Clean](a-02-architectural-styles-catalog.md#clean) | framework independence, explicit use-cases | use case | medium–large | DTO/port ceremony at boundaries |
| [Vertical Slice](a-02-architectural-styles-catalog.md#vertical-slice) | feature cohesion, velocity | one feature | any | must manage the shared kernel |
| [CQRS](a-02-architectural-styles-catalog.md#cqrs) | read/write scalability | read vs write model | medium–large | duplicate models, eventual consistency |
| [Event Driven](a-02-architectural-styles-catalog.md#event-driven) | decoupling, extensibility | an event contract | medium–huge | implicit flow, eventual consistency |
| [Pipes and Filters](a-02-architectural-styles-catalog.md#pipes-and-filters) | composability | one filter/stage | any (data flows) | linear; awkward for branching/shared state |
| [Microkernel Plugin](a-02-architectural-styles-catalog.md#microkernel-plugin) | extensibility | a plug-in | any | plug-in contract is a hard API to change |
| [Microservices SOA](a-02-architectural-styles-catalog.md#microservices-soa) | independent deploy, autonomy | a service (bounded context) | large orgs | full distributed-systems + ops tax |
| [Space Based](a-02-architectural-styles-catalog.md#space-based) | elastic throughput, low latency | a processing unit | huge/spiky | in-memory consistency + heavy infra |
| [MVC / MVVM / MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp) | presentation separation | a view + its glue | any UI | ceremony on trivial UIs |

## 🔁 Tie it back to Lens 7 (and iterate)

Choosing isn't a one-shot decision — it's the [Forces Check](../00-start-here/00-03-the-decomposition-method.md) run on the *whole system shape*. After you pick, interrogate:

- **Did the shape deliver my top-2 -ilities?** If you chose Hexagonal for testability but still can't test the core without a DB, a port is missing — fix it, don't blame the style.
- **Did I over-build?** A microkernel with two hard-coded plug-ins, CQRS on a to-do app, or fifteen services for five people are all speculative ceremony. [Collapse](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) it.
- **Did I under-build?** A "layered" app whose domain imports the DB is one leak away from a big ball of mud. [Add the boundary](a-03-the-dependency-rule-and-boundaries.md).

Then loop. The design is *done* when it stops changing under the forces — not when it matches a diagram from a blog post. 🌀

## 🎁 Takeaways

- **Choose from forces, not fashion.** Rank your top-2 -ilities + team/scale constraints, then pick the style that optimizes those at an affordable cost (that's [Lens 7](../00-start-here/00-03-the-decomposition-method.md)).
- Use the **tree** to branch on your dominant force, the **heuristics table** to pattern-match situations, and the **comparison chart** to weigh costs.
- **Styles combine.** The common sane stack: *vertical slices over a hexagonal core, CQRS where reads/writes diverge, events between contexts.*
- **Do not cargo-cult microservices.** Default to a **modular monolith** with clean boundaries; extract services only under measured organizational/scale pressure (Conway's Law, not code tidiness).
- The decision is **iterative** — re-run the Forces Check and adjust until the shape stops moving.

You can now define a layer, *derive* layers from a requirement, name the shape they form, enforce the rule that keeps them honest, and *choose* a style on purpose. 🏢 The next four lessons round out Part A's reference shelf — [more architectural styles](a-05-more-architectural-styles.md), the [layering & dependency principles](a-06-layering-and-dependency-principles.md) that keep the shapes honest, [deployment topologies](a-07-deployment-topologies.md), and how to [frame and record the decision](a-08-architecture-decision-framing.md) — before we go one floor deeper into the OO principles that keep the code *inside* those boxes clean. 🧱

---

[← Prev: The Dependency Rule & Boundaries](a-03-the-dependency-rule-and-boundaries.md) · **A · Layering → Choosing a Style** · [Next: More Architectural Styles →](a-05-more-architectural-styles.md)
