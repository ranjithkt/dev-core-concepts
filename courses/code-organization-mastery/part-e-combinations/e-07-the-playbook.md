---
title: "The Playbook"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-07"
summary: "The tear-out card: the whole course compressed to scannable tables — the 7-Lens checklist, force→pattern, responsibility→role-name, -ility→style, smell→lens, the worked-combo index, and the golden-rules creed — each cell linking back to the depth."
---

[← Prev: Anti-Patterns & Smells](e-06-anti-patterns-and-smells.md) · **E · Combinations → The Playbook** · [Next: Case: Real-Time Event-Streaming Analytics →](e-08-case-realtime-streaming-analytics.md)

# 📋 The Playbook

This is the one-page brain for when you're staring at a blank file and a fresh requirement. 🫥📄 Every other lesson taught you *why*; this one is the **tear-out card** you keep open while you design — pure lookup tables, terse guidance, and a link on every cell back to the chapter that earned it.

Keep the [software-city](../00-start-here/00-02-the-big-picture-map.md) in your head: **floors = layers, districts = slices, tactics = patterns, job-titles = role names.** 🏙️ And keep the mantra taped to your monitor:

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

**Jump to:** [The 7-Lens loop](#-the-7-lens-loop--the-checklist) · [Force → Pattern](#-force--pattern--quick-lookup) · [Responsibility → Role Name](#-responsibility--role-name--quick-lookup) · [-ilities → Style](#--ilities--architectural-style--quick-hint) · [Smell → Lens](#-smell--lens-that-catches-it) · [The combos](#-the-combos-we-built) · [The golden rules](#-the-golden-rules)

---

## 🧭 The 7-Lens loop — the checklist

Run them **in order**. Each lens asks one question and hands the next lens an artifact. The full method (with worked examples) lives in [The Decomposition Method](../00-start-here/00-03-the-decomposition-method.md).

| # | Lens | The one question | What it outputs (feeds ↓) |
| --- | --- | --- | --- |
| 1 | **Capabilities & Language** | What verbs/nouns does the domain speak — and which **top-2 -ilities** matter most? | A glossary + a ranked `[#1, #2]` -ility pair — your **compass** for every later call. |
| 2 | **Axes of Change** 🔀 | What varies **independently, for a different reason**? *(highest-leverage lens)* | A list of **seams** (+ a *parked-speculation* list). Feeds Lens 6 directly. |
| 3 | **Layers** 🏢 | What level of abstraction is this, and which way do dependencies point? | Floors + **ports** (domain depends on nothing; infra depends inward). |
| 4 | **Slices / Modules** 🏙️ | Which capability/district owns this — where does the language shift? | Vertical feature modules, each with a thin boundary. |
| 5 | **Responsibilities & Role Names** 💼 | What is each piece's **one job**? Name it. | A named cast. *Can't name it in one clause → it's doing too much.* |
| 6 | **Patterns** ♟️ | At each seam from Lens 2, which pattern absorbs *that* variation? | A pattern stamped on every seam. |
| 7 | **Forces Check** 🔁 | Did it deliver the top-2 -ilities? Split god-things **and** collapse speculation (YAGNI). | A confirmed design + a **"did NOT build (yet)"** ledger. Loops back into 3–6. |

```text
        ┌─ Lens 1 sets the compass: your top-2 -ilities ─┐
        ▼                                                │
  1 Language ─► 2 Axes of Change ─┐   (each axis = a seam)
                                  ▼
        ┌──► 3 Layers ─► 4 Slices ─► 5 Roles ─► 6 Patterns ──► 7 Forces Check
        │                                                            │
        └──────────── iterate 2–3× · split god-things & collapse ◄───┘
                       Lens 7 kicks back into 3–6 until the design stops moving
```

> 🧠 The line under all of it: **things that change together stay together; things that change for *different reasons* get separated.**

---

## ⚡ Force → Pattern — quick lookup

Feel the **force first**, *then* reach for the tool — never the reverse. The full "how to choose" discipline is [c-00](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md); *no force pushing for it ⇒ no pattern.*

**Creation — "how do I make it?"** ([c-01](../part-c-design-patterns/c-01-creational.md))

| You feel… | Reach for |
| --- | --- |
| A whole **family** of related objects must be built consistently | [Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) |
| A subclass/config should decide **which concrete type** to instantiate | [Factory Method](../part-c-design-patterns/c-01-creational.md#factory-method) |
| Too many optional params; assemble step-by-step, valid at the end | [Builder](../part-c-design-patterns/c-01-creational.md#builder) |
| Wiring collaborators; want testable seams at the composition root | [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) |
| Expensive objects worth reusing instead of re-creating | [Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool) |
| Exactly one shared instance (use *sparingly*) | [Singleton](../part-c-design-patterns/c-01-creational.md#singleton) |

**Structure — "how do I wire it together?"** ([c-02](../part-c-design-patterns/c-02-structural.md))

| You feel… | Reach for |
| --- | --- |
| Two **incompatible interfaces** must talk | [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) |
| Add / **stack** behavior without subclassing | [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) |
| Abstraction and implementation must **vary independently** | [Bridge](../part-c-design-patterns/c-02-structural.md#bridge) |
| One simple **door** over a messy subsystem | [Facade](../part-c-design-patterns/c-02-structural.md#facade) |
| Guard/lazy/remote **access** around a single object | [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) |
| Part-whole **trees** treated uniformly | [Composite](../part-c-design-patterns/c-02-structural.md#composite) |

**Behavior — "how does it act?"** ([c-03](../part-c-design-patterns/c-03-behavioral.md))

| You feel… | Reach for |
| --- | --- |
| Swap the algorithm — **pick one of N** | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) |
| Behavior depends on **internal state** + legal transitions | [State](../part-c-design-patterns/c-03-behavioral.md#state) |
| Many parts must **react when something changes** | [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) |
| Turn a request into an **object** (queue / undo / log) | [Command](../part-c-design-patterns/c-03-behavioral.md#command) |
| Try handlers **in order until one handles it** | [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) |
| Fixed skeleton, a few **varying steps** | [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) |
| Kill the `null` checks everywhere | [Null Object](../part-c-design-patterns/c-03-behavioral.md#null-object) |

**Domain (DDD tactical) — "how do I model it?"** ([c-04](../part-c-design-patterns/c-04-ddd-tactical-patterns.md))

| You feel… | Reach for |
| --- | --- |
| A value defined **only by its data**, carrying rules | [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) |
| A thing with **identity** and a lifecycle | [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) |
| A **consistency boundary** that guards invariants | [Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) |
| Collection-like access to stored aggregates | [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) |
| A composable **boolean rule** (run *all*, collect reasons) | [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) |
| Behavior that **spans entities** with no natural home | [Domain Service](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-service) |
| "Something happened" worth **announcing** | [Domain Event](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#domain-event) |

**Enterprise — "how does it cross boundaries?"** ([c-05](../part-c-design-patterns/c-05-enterprise-patterns.md))

| You feel… | Reach for |
| --- | --- |
| Money/amounts must **never drift** | [Money](../part-c-design-patterns/c-05-enterprise-patterns.md#money) |
| Many writes must **commit as one** | [Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) |
| A thin **use-case entry** over the domain | [Service Layer](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) |
| A flat **data shape** crossing a boundary (no behavior) | [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) |
| A result that **always answers** (no nulls) | [Special Case](../part-c-design-patterns/c-05-enterprise-patterns.md#special-case) |

**Messaging & concurrency — "how does it flow at scale?"** ([c-06](../part-c-design-patterns/c-06-messaging-and-concurrency.md))

| You feel… | Reach for |
| --- | --- |
| Save data **and** publish an event, atomically | [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) |
| A multi-step process that must **undo on failure** | [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) |
| Reads and writes have **different models/loads** | [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) |
| Rebuild state from an **append-only log** (audit/replay) | [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) |
| **Decoupled fan-out** to many subscribers | [Pub-Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) |
| A concurrency unit with **private state + mailbox** | [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) |
| Producers and consumers move at **different rates** | [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) |

**Resilience & integration — "how does it survive the real world?"** ([c-07](../part-c-design-patterns/c-07-resilience-and-integration.md))

| You feel… | Reach for |
| --- | --- |
| A **flaky** dependency times out / 5xxs | [Retry & Backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) *(only with idempotency!)* |
| Stop **hammering** a dependency that's clearly down | [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) |
| A call could **hang forever** | [Timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) |
| One misbehaving caller must **not sink the ship** | [Bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) |
| Cap the request **rate** | [Rate Limiter](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter) |
| Keep a **foreign/legacy** model out of your domain | [Anti-Corruption Layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) |
| Replace a legacy system **incrementally** | [Strangler Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) |

---

## 🏷️ Responsibility → Role Name — quick lookup

Finish the sentence *"its **one job** is to ____"* and this table hands you the job title. A precise role name is a **fence** that keeps unrelated work out. What each role *promises* is in [What Is a Role Name](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).

**Execution & orchestration** ([d-01](../part-d-lingo-concepts/d-01-execution-and-orchestration.md))

| Its one job is to… | Role name |
| --- | --- |
| Run reusable **core logic** you drive with inputs | [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) |
| Push data through **ordered stages** | [Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) |
| Hold the **script** — drive steps, compensate on failure | [Orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator) |
| Coordinate **peers** it doesn't own | [Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) |
| Decide **when** work runs | [Scheduler](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#scheduler) |
| Route a job to the **right worker** | [Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher) |

**Boundaries & access** ([d-02](../part-d-lingo-concepts/d-02-boundaries-and-access.md))

| Its one job is to… | Role name |
| --- | --- |
| Be the **one door** to an external system | [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) |
| Speak a **foreign API's dialect** | [Adapter](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role) / [Connector](../part-d-lingo-concepts/d-02-boundaries-and-access.md#connector) |
| Stand in **locally** for a remote service | [Client](../part-d-lingo-concepts/d-02-boundaries-and-access.md#client) / [Proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy) |
| Be the **interface the domain owns** | [Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port) |
| Supply a **configured dependency** | [Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) |

**Data & state** ([d-03](../part-d-lingo-concepts/d-03-data-and-state.md))

| Its one job is to… | Role name |
| --- | --- |
| Give **collection-like access** to stored aggregates | [Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository) |
| Do raw **put/get** persistence | [Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) |
| Serve **fast, possibly-stale** reads | [Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) |
| Keep an **append-only record** of what happened | [Ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger) / [Journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal) |
| Be one **transactional commit** boundary | [Unit of Work](../part-d-lingo-concepts/d-03-data-and-state.md#unit-of-work) |
| Hand out **reusable expensive** instances | [Pool](../part-d-lingo-concepts/d-03-data-and-state.md#pool) |

**Transformation & flow** ([d-04](../part-d-lingo-concepts/d-04-transformation-and-flow.md))

| Its one job is to… | Role name |
| --- | --- |
| Do the **real work** on each item/stream | [Processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) |
| Convert **A ↔ B** | [Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) / [Translator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#translator) |
| Check **validity**, collect reasons | [Validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) |
| Wrap a call with **cross-cutting** logic | [Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) / [Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) |
| Pick the **destination** | [Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) |
| Fold **many into one** | [Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) / [Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer) |

**Lifecycle & supervision** ([d-05](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md))

| Its one job is to… | Role name |
| --- | --- |
| Own a resource's **open→use→close** lifecycle | [Manager](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) *(the legit sense — not a junk drawer)* |
| **Keep children alive** / restart them | [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) |
| Handle **inbound requests**, shape the response | [Controller](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#controller) |
| Watch **health**, raise alarms | [Monitor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#monitor) / [Watchdog](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#watchdog) |
| **Wire the whole object graph** at startup | [Bootstrapper / Composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer) |
| **Host** the running app | [Host](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#host) / [Runtime](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#runtime) |

**Events & reactive** ([d-06](../part-d-lingo-concepts/d-06-events-and-reactive.md))

| Its one job is to… | Role name |
| --- | --- |
| **Raise** events | [Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter) / [Publisher](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber) |
| **React** to events | [Listener](../part-d-lingo-concepts/d-06-events-and-reactive.md#listener) / [Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) |
| **Carry messages** between parts | [Channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) / [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) |
| Be a **continuous flow** of values | [Stream](../part-d-lingo-concepts/d-06-events-and-reactive.md#stream) |
| Push **user-facing alerts** | [Notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) |

> ⚠️ If the best name you can find is `Manager`, `Helper`, `Util`, `Processor`-of-everything, `Data`, or `Info`, you probably haven't decided what it *does* yet. A vague name is [the gateway drug to a God Object](e-06-anti-patterns-and-smells.md#manageritis).

---

## 🏛️ -ilities → Architectural Style — quick hint

Lens 1 ranks your quality attributes; this table turns the **#1 -ility** into a *candidate* style to prototype. Browse the full [styles catalog (a-02)](../part-a-layering/a-02-architectural-styles-catalog.md) and run the [decision guide (a-04)](../part-a-layering/a-04-choosing-a-style-decision-guide.md) before you commit — and remember the arrow of dependency always points *inward* ([the Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)).

| Dominant quality attribute | Candidate style | Why it fits |
| --- | --- | --- |
| **Testability** / swap infrastructure freely | **Hexagonal** (Ports & Adapters) | Domain owns the ports; every I/O detail is a replaceable adapter at the edge. |
| **Maintainability** — protect a rich domain long-term | **Onion / Clean** | Concentric layers; dependencies point inward to a stable, framework-free core. |
| **Feature velocity + team autonomy**; change stays local | **Vertical Slice / Modular Monolith** | Cut by *capability*, not by horizontal layer — a feature lives in one district. |
| **Independent deploy & scale** per capability | **Microservices** | Only when org size + real scale justify the operational tax. Not a default. |
| **Read scalability** / reads and writes diverge hard | **CQRS** (+ [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) if you need audit/replay) | Separate models let the read side scale and shape itself independently. |
| **Throughput** on a data-transformation flow | **Pipes & Filters** | Compose independent stages; each [Processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) does one transform. |
| **Loose temporal coupling** among many producers/consumers | **Event-Driven** | Parts react to events via a [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus)/[Pub-Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub); no one holds the whole script. |
| **Third-party extensibility** | **Plugin / Microkernel** | A stable core + hot-swappable extensions behind a contract. |
| **Simplicity** / small app / ship today | **Layered (n-tier)** | The honest default. Don't summon a metropolis to serve a village. 🏘️ |

---

## 🦨 Smell → Lens that catches it

A smell is *a trail that was never walked* — a skipped lens taking its revenge. Name the violated force ([cohesion, coupling, or connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md)) and the fix names itself. Full catalog + before/afters in [Anti-Patterns & Smells](e-06-anti-patterns-and-smells.md#smell-to-lens-cheat-sheet).

| 🦨 Smell | Force it violates | Lens that catches it | Fix |
| --- | --- | --- | --- |
| [God Object](e-06-anti-patterns-and-smells.md#god-object) | Low cohesion + high coupling | **Lens 5** role-name test → **Lens 7** split | Name the real jobs → specialists + a [Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator) |
| [Anemic Domain Model](e-06-anti-patterns-and-smells.md#anemic-domain-model) | Low cohesion; connascence of meaning | **Lens 3** (domain holds behavior) | [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity)/[Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) owns its own invariants |
| [Manageritis](e-06-anti-patterns-and-smells.md#manageritis) | Low cohesion (vague name = open door) | **Lens 5** role names | Rename to a real role ([Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)/[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)/[Notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier)) |
| [Big Ball of Mud](e-06-anti-patterns-and-smells.md#big-ball-of-mud) | Total coupling, unbounded distance | **Lens 4** slices (+ **Lens 3** layers) | Carve districts; enforce the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) |
| [Lasagna](e-06-anti-patterns-and-smells.md#lasagna) | Coupling × ceremony (empty layers) | **Lens 3** → **Lens 7** collapse | [KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni); a layer must change abstraction level |
| [Ravioli](e-06-anti-patterns-and-smells.md#ravioli) | Fragmented behavior; cognitive coupling | **Lens 3 / 7** granularity dial | Group by cohesive behavior, not tiny chunks |
| [Circular Dependencies](e-06-anti-patterns-and-smells.md#circular-dependencies) | Bidirectional coupling; a cycle | **Lens 3** + Dependency Rule | Dependency Inversion — a [Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port) owned by the consumer |
| [Over-Engineering](e-06-anti-patterns-and-smells.md#over-engineering) | Speculative coupling/indirection | **Lens 2** (real vs speculative) → **Lens 7** | [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni); no pattern without a force |
| [Primitive Obsession](e-06-anti-patterns-and-smells.md#primitive-obsession) | Connascence of meaning + position | **Lens 5** (a value deserves a type) | [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)/newtype; illegal states unrepresentable |
| [Temporal Coupling](e-06-anti-patterns-and-smells.md#temporal-coupling) | Connascence of order (dynamic) | **Lens 7** connascence gauge | Type-state / [Builder](../part-c-design-patterns/c-01-creational.md#builder) — make misuse not compile |
| [Shotgun Surgery](e-06-anti-patterns-and-smells.md#shotgun-surgery) | Concept-level low cohesion; distance | **Lens 4** + **Lens 5** | Information Expert — gather the concept into one home |
| [Feature Envy](e-06-anti-patterns-and-smells.md#feature-envy) | Low cohesion + Demeter coupling | **Lens 5** responsibilities | Move the behavior to the data's owner |

---

## 🧱 The combos we built

Six worked runs of the loop — jump to the one whose *shape* matches your problem and read its **trail**.

| Case | What it teaches (the new tension) |
| --- | --- |
| [e-00 · The Method, End-to-End](e-00-the-method-end-to-end.md) | The tutorial level 🎮 — one fresh feature (coupon redemption) through all seven lenses *out loud*, with every rejected alternative. Same trigger ≠ same seam ([Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) vs [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification)); the [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) that got *deleted*. |
| [e-01 · URL Shortener](e-01-case-url-shortener.md) | The deceptively **tiny** domain 🔗 — where are the seams when the job is "make a short string"? [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) + cache-as-[Decorator](../part-c-design-patterns/c-02-structural.md#decorator), and the *art of not building* (no distributed cache, no CQRS). |
| [e-02 · Order Checkout](e-02-case-order-checkout.md) | The domain-rich case 🛒 — a rich [Aggregate](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#aggregate) + [Money](../part-c-design-patterns/c-05-enterprise-patterns.md#money) VO, [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)-behind-a-[Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) payments, and an orchestrated [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) that stays consistent under partial failure. Retry needs idempotency. |
| [e-03 · Market-Data Ingestion Pipeline](e-03-case-market-data-ingestion-pipeline.md) | Pipes, filters, and processors 📈 — Lens 6 goes *stage-shaped*; the [Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline)/[Processor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) roles in anger. |
| [e-04 · Trading Signal Engine](e-04-case-trading-signal-engine.md) | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)/[State](../part-c-design-patterns/c-03-behavioral.md#state)/[Observer](../part-c-design-patterns/c-03-behavioral.md#observer) under one roof ⚙️ — the case where an [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) role name is actually *earned*. |
| [e-05 · Notification Service](e-05-case-notification-service.md) | Channels, providers, and events 📣 — the reactive lens ([Pub-Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub), [Notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier)) in anger, with per-channel resilience. |

> 📖 How to use a case: **don't peek at "the design that fell out" first.** Read the brief, run the seven lenses yourself, write *your* trail — then compare. The gap between your trail and theirs is your next lesson.

---

## 📜 The golden rules

The creed, in one breath — every rule is a lens or a force in disguise:

- 🎯 **Force first, pattern second.** No force pushing for it ⇒ no pattern. Patterns are *answers to pressures*, not decorations. ([c-00](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md))
- 🔀 **Lens 2 is the money lens.** Find what varies for a *different reason*; each axis is a seam, and each seam names its own pattern.
- 🧭 **Rank your -ilities (top 2).** They break every tie — they pick your patterns *and* your style. You can't maximize all of them.
- 💼 **Name the role.** If you can't name a component's one job in a single clause, it's doing too much — split it. ([d-00](../part-d-lingo-concepts/d-00-what-is-a-role-name.md))
- 🧾 **The trail matters more than the code.** Every box must trace back to the lens that produced it. Can't trace it? You didn't design it — you decorated.
- 🔁 **Iterate with Lens 7 — both directions.** *Split* god-things **and** *collapse* speculation. Restraint is a design decision. ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni))
- 🎛️ **Design for change ≠ build for change.** Keep the *seam* (cheap); defer the second implementation until a real force arrives.
- 🧩 **Composition over inheritance.** Stack behaviors with [Decorators](../part-c-design-patterns/c-02-structural.md#decorator) and ports; don't grow a subclass tree. ([b-04](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance))
- 🔒 **Make illegal states unrepresentable.** Let the type system carry the invariant instead of a comment or a Slack thread. ([b-04 invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants), [value vs entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity))
- 🏙️ **Things that change together stay together;** things that change for different reasons get separated. This is the whole method in one sentence.

---

## 🎁 Takeaways

- 📋 **This card is a *lookup*, not a *recipe*.** It points you at the right tool fast — but the choosing still runs through the seven lenses. The tables shortcut *recall*, never *reasoning*.
- 🎯 **Every arrow points back to depth.** Force→pattern, responsibility→role, -ility→style, smell→lens — each cell links to the chapter that justifies it. When a row surprises you, follow the link.
- 🧭 **When you freeze at a blank file, start at Lens 1.** Verbs, nouns, top-2 -ilities. The compass comes first; the boxes fall out after.
- 🧾 **Keep the trail.** The deliverable of design isn't the diagram — it's the *reproducible reasoning* that produced it. That's the one thing this whole course was for.

You now have the workshop, the tools, the job-titles, five worked builds, a catalog of what goes wrong, and this one-page brain to tie it together. Go run the loop on a problem nobody has pre-solved for you. 🚀

> 🎓 **Want extra reps on harder shapes?** Three **advanced case studies** follow — each stresses a different corner of the reference-grade catalog: [**e-08 · Real-Time Event-Streaming Analytics**](e-08-case-realtime-streaming-analytics.md) (Enterprise Integration Patterns on a Kappa stream), [**e-09 · Multi-Region API Platform**](e-09-case-multi-region-api-platform.md) (cloud/gateway patterns), and [**e-10 · Distributed Job Scheduler**](e-10-case-distributed-job-scheduler.md) (concurrency patterns + the worker/agent lingo). Same loop, bigger machines. 🏗️

---

[← Prev: Anti-Patterns & Smells](e-06-anti-patterns-and-smells.md) · **E · Combinations → The Playbook** · [Next: Case: Real-Time Event-Streaming Analytics →](e-08-case-realtime-streaming-analytics.md)
