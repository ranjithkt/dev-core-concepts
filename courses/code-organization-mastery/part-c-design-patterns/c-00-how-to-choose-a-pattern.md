---
title: "How to Choose a Pattern"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-00"
summary: "Pattern selection as the operational form of Lens 6 — name the force first, then look up the tactic that absorbs it, and know when the right move is no pattern at all."
---

[← Prev: Principles & Heuristics](../part-b-oo-foundations/b-04-principles-and-heuristics.md) · **C · Design Patterns → How to Choose a Pattern** · [Next: Creational Patterns →](c-01-creational.md)

# 🧭 How to Choose a Pattern

Welcome to the toolbox. 🧰 Parts C-01 through C-07 are shelves of **named tactics** — Strategy, Adapter, Observer, Circuit Breaker, sixty-odd of them. But a wall of shiny tools is a *trap*, not a gift. Hand someone a chrome socket set and they start looking for bolts to turn, and pretty soon they've "fixed" a perfectly good wooden chair with three lag bolts and a hose clamp. 🔧🪑

This lesson is the one that keeps you out of that trap. It is **not** a catalog — the catalogs come next. It teaches the *skill the catalog can't*: **how to pick**. And the entire skill compresses into one sentence you already met in [Lens 6](../00-start-here/00-03-the-decomposition-method.md):

> ♟️ **Start from the force, then pick the pattern — never the reverse.**

Everything below is that sentence, unfolded.

## 🎯 A pattern is an answer. What was the question?

Every good pattern exists because some **force** kept showing up and hurting people the same way. A force is a *pressure on your design* — a thing that varies, a shape that doesn't fit, a dependency that's too tight, a failure that cascades. The pattern is the **shape that absorbs that specific force** so the pain stops rippling through your code.

That means patterns are **answers**, and — like all answers — they are worthless, even harmful, without the **question**. The question is the force. So the selection procedure is *literally* the back half of the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md):

1. **Lens 2 — Axes of Change** already found your forces: the things that vary *independently*, the seams. 🔀
2. **Name the force precisely.** "The pricing algorithm changes per campaign" is a force. "We should use Strategy" is *not* a force — it's a premature answer. Say the *symptom*, in domain words.
3. **Lens 6 — look up the tactic** that was engineered to absorb *that* force. That's the table below. ⬇️
4. **Lens 7 — Forces Check.** Ask "does this force actually exist *yet*?" If nothing varies along that axis today and adding the seam later is cheap → **use no pattern**. A pattern for an imaginary force is the most expensive kind of decoration. 🎭

The failure everyone commits at least once: skipping straight to step 3 with a pattern they just learned and *hunting for an excuse to use it*. That's **cargo-culting** — building the runway and waiting for the plane. 🛫 Patterns chosen this way add indirection, ceremony, and new places for bugs to hide, while absorbing a force that was never pushing on anything.

## 🗂️ Name the force: the seven force families

Before the big table, here's the mental filing cabinet. Almost every force you'll feel drops into one of these drawers. Find the drawer first; it narrows the table from "sixty patterns" to "these three." 🗄️

| Drawer | The pressure you feel | Where the tactics live |
| --- | --- | --- |
| 🔀 **Variation** | "This *behavior/type* needs to change without me rewriting the caller." | [c-01](c-01-creational.md) creation · [c-03](c-03-behavioral.md) behavior |
| 🏗️ **Construction** | "Making this object is awkward, repetitive, or expensive." | [c-01 Creational](c-01-creational.md) |
| 🔌 **Foreign shape** | "I have to talk to something shaped *wrong* for me." | [c-02 Structural](c-02-structural.md) · [c-07](c-07-resilience-and-integration.md) |
| 🧱 **Structure** | "I have a swarm/tree of objects and need to treat it as one thing." | [c-02 Structural](c-02-structural.md) |
| 📣 **Communication** | "Who tells whom, when something happens?" | [c-03 Behavioral](c-03-behavioral.md) · [c-06](c-06-messaging-and-concurrency.md) |
| 💾 **State & persistence** | "Where does state live, and how does it move safely?" | [c-04](c-04-ddd-tactical-patterns.md) · [c-05](c-05-enterprise-patterns.md) · [c-06](c-06-messaging-and-concurrency.md) |
| 🛡️ **Resilience** | "The outside world is slow, flaky, and hostile." | [c-07 Resilience & Integration](c-07-resilience-and-integration.md) |

> 🧠 Tip: if you can't say which drawer your problem is in, you haven't named the force yet — you've named a *solution you're itching to use*. Go back to the symptom.

## 📖 The chooser: force → pattern lookup

This is the operational heart of the lesson. **Read down the "force" column until a row makes you nod**, then follow the link to the mechanics. It's problem-indexed on purpose — the [Master Index](../00-start-here/00-04-master-index-and-glossary.md) files patterns by *name*; this table files them by *the pain that sends you looking*. 🔍

### 🔀 Variation — "something needs to be swappable"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| An **algorithm/policy** must change at runtime (pricing rules, sort orders, discount logic) | **[Strategy](c-03-behavioral.md#strategy)** |
| Behavior depends on a **lifecycle mode** and transitions are explicit (draft → live → archived) | **[State](c-03-behavioral.md#state)** |
| Several algorithms share a **fixed skeleton** but differ in a step or two | **[Template Method](c-03-behavioral.md#template-method)** |
| A **subclass** should decide *which concrete type* to create | **[Factory Method](c-01-creational.md#factory-method)** |
| A whole **family of related products** must vary together (Light vs Dark widget kit) | **[Abstract Factory](c-01-creational.md#abstract-factory)** |
| You must add **new operations** to a *stable* object structure, often | **[Visitor](c-03-behavioral.md#visitor)** |

### 🏗️ Construction — "making the object is the problem"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| Construction is **step-by-step / many optional parts**; constructors are telescoping | **[Builder](c-01-creational.md#builder)** |
| Cheaper to **clone an existing instance** than build from scratch | **[Prototype](c-01-creational.md#prototype)** |
| A component shouldn't **build or locate its own collaborators** | **[Dependency Injection](c-01-creational.md#dependency-injection)** |
| Instances are **expensive** to create and interchangeable (connections, buffers) | **[Object Pool](c-01-creational.md#object-pool)** |
| Genuinely **exactly one** instance must exist (rare — read the ⚠️ first) | **[Singleton](c-01-creational.md#singleton)** (usually → DI) |

### 🔌 Foreign shape — "talking to something shaped wrong"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| An external interface's **shape** doesn't match what your client expects | **[Adapter](c-02-structural.md#adapter)** |
| A messy subsystem needs **one simple, stable door** | **[Facade](c-02-structural.md#facade)** |
| Access must be **controlled/deferred/remoted** (lazy load, guard, remote call) | **[Proxy](c-02-structural.md#proxy)** |
| A **legacy/foreign model** must not leak its concepts into your domain | **[Anti-Corruption Layer](c-07-resilience-and-integration.md#anti-corruption-layer)** |
| An **abstraction and its implementation** must vary on independent axes | **[Bridge](c-02-structural.md#bridge)** |

### 🧱 Structure — "a swarm or tree of objects"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| A **part-whole tree** where leaves and branches should be treated uniformly | **[Composite](c-02-structural.md#composite)** |
| Add/remove **behavior at runtime** without a subclass explosion | **[Decorator](c-02-structural.md#decorator)** |
| A **vast number** of similar objects is blowing your memory budget | **[Flyweight](c-02-structural.md#flyweight)** |

### 📣 Communication — "who tells whom, when"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| **One event, many reactions** (in-process) | **[Observer](c-03-behavioral.md#observer)** / (cross-process) **[Pub/Sub](c-06-messaging-and-concurrency.md#pub-sub)** |
| A request flows through **ordered handlers**, any of which may handle/stop it | **[Chain of Responsibility](c-03-behavioral.md#chain-of-responsibility)** |
| **Many-to-many** chatter you want centralized through a hub | **[Mediator](c-03-behavioral.md#mediator)** |
| Requests must be **first-class values** (queue, log, undo, replay) | **[Command](c-03-behavioral.md#command)** |
| **Producer and consumer rates differ** and need decoupling + backpressure | **[Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer)** |
| Isolated state + **async mailbox**, no shared-memory locks | **[Actor](c-06-messaging-and-concurrency.md#actor)** |

### 💾 State & persistence — "where state lives and how it moves"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| **Collection-like access** to aggregates, independent of storage tech | **[Repository](c-04-ddd-tactical-patterns.md#repository)** |
| Many changes in one business transaction must **commit atomically** | **[Unit of Work](c-05-enterprise-patterns.md#unit-of-work)** |
| **Snapshot & restore** an object's state (undo) without breaking encapsulation | **[Memento](c-03-behavioral.md#memento)** |
| A **reusable, composable business rule** (and/or/not) | **[Specification](c-04-ddd-tactical-patterns.md#specification)** |
| State as an **append-only log**; rebuild by replay (audit, time-travel) | **[Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing)** |
| **Read and write** models have diverged in shape or scale | **[CQRS](c-06-messaging-and-concurrency.md#cqrs)** |

### 🛡️ Resilience — "the outside world is hostile"

| The force (symptom) | Candidate tactic → home |
| --- | --- |
| A dependency keeps failing; **stop hammering it** and fail fast | **[Circuit Breaker](c-07-resilience-and-integration.md#circuit-breaker)** |
| Failures are **transient** and the call is safe to repeat | **[Retry and Backoff](c-07-resilience-and-integration.md#retry-and-backoff)** |
| An unbounded wait could **exhaust threads/connections** | **[Timeout](c-07-resilience-and-integration.md#timeout)** |
| One overloaded dependency must not **starve unrelated work** | **[Bulkhead](c-07-resilience-and-integration.md#bulkhead)** |
| You must **cap request rate** or enforce per-tenant quotas | **[Rate Limiter](c-07-resilience-and-integration.md#rate-limiter)** |

> 🍕 **Cross-cutting behavior** (logging, auth, caching, metrics) is its own recurring itch. It's usually absorbed by **wrapping**: a **[Decorator](c-02-structural.md#decorator)** or **[Proxy](c-02-structural.md#proxy)** around a single call, or a **[Chain of Responsibility](c-03-behavioral.md#chain-of-responsibility)** (a.k.a. *middleware*) around a whole request. Same force — "add behavior around the edges without touching the core" — three grains of the same tool.

## ⚖️ The other half of the skill: choosing *no* pattern

Selection isn't only "which pattern" — it's **whether**. [Lens 7](../00-start-here/00-03-the-decomposition-method.md) is a two-way gate: it splits god-objects that are doing too much, *and* it collapses speculative machinery that's absorbing forces nobody is applying. Under-building hurts. **Over-building hurts more**, because it looks like diligence. 🎭

Consider the humble task: *"Format a report as CSV."* One format. That's the whole requirement today.

Here's the **over-engineered** version — a pattern for a force that isn't there. It has a Strategy interface with *one* implementation, a factory to "choose" among the one, and a builder to assemble the one. It is an `if` statement in a three-piece suit:

```csharp
// ❌ OVER-PATTERNED: three tactics absorbing zero forces.
// One format exists and none is on the horizon — every abstraction below is pure ceremony.
public interface IReportFormatStrategy { string Format(Report r); }

public sealed class CsvReportFormatStrategy : IReportFormatStrategy
{
    public string Format(Report r) => string.Join("\n", r.Rows.Select(row => string.Join(",", row)));
}

public sealed class ReportFormatStrategyFactory
{
    // "Choosing" among a set of one. The switch has a single arm and a default that throws.
    public IReportFormatStrategy Create(string kind) => kind switch
    {
        "csv" => new CsvReportFormatStrategy(),
        _     => throw new NotSupportedException(kind),
    };
}

public sealed class ReportExporterBuilder
{
    private IReportFormatStrategy? _strategy;
    public ReportExporterBuilder WithFormat(string kind)
    {
        _strategy = new ReportFormatStrategyFactory().Create(kind);
        return this;
    }
    public string Export(Report r) => (_strategy ?? throw new InvalidOperationException()).Format(r);
}
```

And here's the **right-sized** version — the one a senior engineer actually ships. It absorbs exactly the forces that exist (none, beyond "turn a report into CSV text"):

```csharp
// ✅ RIGHT-SIZED: no force → no pattern. A plain, honest function.
public static class CsvReport
{
    public static string Format(Report report) =>
        string.Join("\n", report.Rows.Select(row => string.Join(",", row)));
}
```

**Takeaway:** the second version is not "less sophisticated" — it is *more* sophisticated, because it correctly read the forces and refused to pay for absent ones. The moment a *second* format genuinely appears, you promote `CsvReport` to a **[Strategy](c-03-behavioral.md#strategy)** in one small commit — and *now* the abstraction is earning its keep. That's the rhythm: **[YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) until the force arrives, then the pattern the instant it does.** A [Strategy with one implementation is an `if` wearing a costume](../00-start-here/00-03-the-decomposition-method.md). 👗

## 🏙️ Patterns compose into role names (the next zoom level)

Here's the payoff for holding two grains in your head at once. In the [software city](../00-start-here/00-02-the-big-picture-map.md), **patterns are the fine-grained tactics** (a few classes) and **role names / lingo are the coarser job titles** (a whole component). And the job title is *usually a small team of patterns working under one banner* — [Lens 5](../00-start-here/00-03-the-decomposition-method.md) picks the title; Lens 6 staffs it.

So when you finish choosing patterns, zoom out and ask: *"do these tactics add up to a nameable role?"* They usually do:

| Job title (Part D) | The patterns usually behind it |
| --- | --- |
| **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** | [Strategy](c-03-behavioral.md#strategy) + [Template Method](c-03-behavioral.md#template-method) — a reusable rule-runner |
| **[Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline)** | [Chain of Responsibility](c-03-behavioral.md#chain-of-responsibility) — data through ordered stages |
| **[Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)** | [Adapter](c-02-structural.md#adapter) + [Facade](c-02-structural.md#facade) — a guarded border to the outside |
| **[Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)** | a collection-[Facade](c-02-structural.md#facade) over persistence |
| **[Bootstrapper / Composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer)** | the [Dependency Injection](c-01-creational.md#dependency-injection) composition root |

You don't have to design at the "role" grain and the "pattern" grain in separate passes — but naming the role *out loud* is a fantastic sanity check. If your pile of patterns doesn't add up to a nameable job, either you've over-patterned (too many tactics, no coherent role) or you've found a component that needs splitting. [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md) is the whole book on those job titles.

## 🧭 How to read Parts C-01 … C-07

The rest of Part C is your **reference shelf**. You don't read it front-to-back like a novel — you *arrive* at an entry because the chooser above sent you. Every entry, in every file, follows the same template so you can scan it fast: **TL;DR → when to use / when NOT → structure → a complete example → related patterns → pitfalls & smells → real-world exemplars → cross-refs.**

The shelves, by force family:

- **[c-01 · Creational](c-01-creational.md)** — 🏗️ *construction* forces. Factory Method, Abstract Factory, Builder, Prototype, Singleton, Object Pool, Dependency Injection.
- **[c-02 · Structural](c-02-structural.md)** — 🔌🧱 *foreign-shape & structure* forces. Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy.
- **[c-03 · Behavioral](c-03-behavioral.md)** — 🔀📣 *variation & communication* forces. Strategy, State, Observer, Chain of Responsibility, Command, Template Method, and friends.
- **[c-04 · DDD Tactical](c-04-ddd-tactical-patterns.md)** — 💾 *modeling the domain*. Entity, Value Object, Aggregate, Repository, Specification, Domain Event. (Note: the DDD **[Factory](c-04-ddd-tactical-patterns.md#factory)** — "build a *valid aggregate*" — is a different animal from the GoF factories in c-01.)
- **[c-05 · Enterprise / PoEAA](c-05-enterprise-patterns.md)** — 💾 *app & persistence*. Service Layer, DTO, Unit of Work, Data Mapper, Money, and kin.
- **[c-06 · Messaging & Concurrency](c-06-messaging-and-concurrency.md)** — 📣 *events & scale*. Actor, Pub/Sub, Producer-Consumer, Saga, CQRS, Event Sourcing.
- **[c-07 · Resilience & Integration](c-07-resilience-and-integration.md)** — 🛡️ *hostile world*. Circuit Breaker, Retry/Backoff, Timeout, Bulkhead, Anti-Corruption Layer.

> 📌 The golden loop, one more time: **feel the pain → name the force → find the drawer → pick the tactic (or none) → check with Lens 7 → zoom out to the role name.** Do that and patterns stop being trivia you memorize and start being *moves you reach for* — the difference between a tourist with a phrasebook and someone who actually speaks the language. 🗣️

## 🎁 Takeaways

- **Patterns are answers; forces are the questions.** Always name the force (the symptom, in domain words) *before* naming the pattern. This is just [Lens 6](../00-start-here/00-03-the-decomposition-method.md) applied.
- **Use the seven force *drawers*** to shrink the search, then the **force→pattern table** to pick the tactic. It's problem-indexed; the [Master Index](../00-start-here/00-04-master-index-and-glossary.md) is name-indexed — use both.
- **"No pattern" is a valid, often *correct*, choice.** [Lens 7 / YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni): a pattern absorbing an absent force is expensive decoration. Promote a plain function to a pattern the instant the force actually shows up — not before.
- **Zoom out**: a good pile of patterns usually adds up to a **[role name](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)** (Lens 5). If it doesn't, you've probably over- or under-built.
- The rest of Part C is a **reference shelf** you *arrive at from a force*, never a checklist you apply top-down.

Next up, the first shelf: **[Creational patterns](c-01-creational.md)** — the tactics that absorb *construction* forces. 🏗️

---

[← Prev: Principles & Heuristics](../part-b-oo-foundations/b-04-principles-and-heuristics.md) · **C · Design Patterns → How to Choose a Pattern** · [Next: Creational Patterns →](c-01-creational.md)
