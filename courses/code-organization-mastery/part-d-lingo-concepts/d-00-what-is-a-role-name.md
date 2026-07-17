---
title: "What Is a Role Name?"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-00"
summary: "Role names are a component's job title — the coarse, intent-carrying label (Engine, Gateway, Repository) that names a whole component's responsibility, and is usually a small team of design patterns working under one banner."
---

[← Prev: Resilience & Integration Patterns](../part-c-design-patterns/c-07-resilience-and-integration.md) · **D · Lingo & Role Concepts → What Is a Role Name?** · [Next: Execution & Orchestration →](d-01-execution-and-orchestration.md)

# 💼 What Is a Role Name?

Back in the [big-picture map](../00-start-here/00-02-the-big-picture-map.md) we handed every component a **business card**. On it: which **floor** it works on (Layer), which **district** (Slice), which **tactics** it uses (Patterns) — and, printed biggest of all, its **job title**. That job title is a **role name**, and it's the whole subject of Part D. 🪪

Part C was the toolbox — sixty-odd *tactics*. This Part zooms **out one notch**: from "which tool do I reach for?" to "**what is this component's job, and what do I call it?**" Because here's the thing nobody tells juniors: naming a class `Engine` vs `Manager` vs `Processor` is not decoration. It's a **design decision** — a promise about scope that either fights the class's natural urge to bloat, or throws the doors open and invites the swamp in. 🐊

This lesson is the conceptual on-ramp to the six catalogs that follow. By the end you'll know: what a role name actually *is*, why it's **orthogonal to** (yet **built from**) patterns, why the right name is the cheapest documentation you'll ever write, which names are red-flag "non-names," a repeatable way to **pick** the right title, and how to read the rest of Part D. Let's give some components their business cards. 🎬

## 🏙️ A component's job title

A **role name** is the name for a component's **role** — a label that announces the **one responsibility** that component holds. It's the direct output of [Lens 5 — Responsibilities & Role Names](../00-start-here/00-03-the-decomposition-method.md): *"what is each component's one job, and what role name captures it?"*

Think of the [software city](../00-start-here/00-02-the-big-picture-map.md) again. If patterns are the *moves* a worker knows, the role name is the **title on their business card** — `Pricing Engine`, `Payment Gateway`, `Order Repository`. You don't need to read the whole org chart to guess what someone titled "Gateway" does all day; the title *is* a compressed spec. A good role name does the same for a reader landing in your codebase cold at 2 a.m. 🌙

> 🧠 One-liner: *a role name is a **promise about responsibility** — a job title for a whole component, coarser than a pattern and usually **made of** patterns.*

Two properties make a name a genuine *role* name rather than a random noun:

- **It's a promise.** Calling something an `Engine` promises "reusable, rule-driven core logic that turns inputs into a result." Calling it a `Repository` promises "ask me for domain objects by identity; I hide the storage." The name **constrains** what may live inside — and a class that keeps a promise stays small and cohesive.
- **It's coarse-grained.** A role name titles a **whole component** (a subsystem, a class, a module), not a single method or a two-class trick. That coarseness is exactly why a role name is *usually a bundle of patterns* rather than one — which is the next section, and the single most important idea in Part D.

## 🧬 Role vs pattern: the orthogonality (and pattern-DNA)

Here's the mental unlock. A **design pattern** and a **role name** are *not* competing choices, and neither is "more advanced" than the other. They answer **different questions at different grains** — that's the orthogonality — and the role name is **assembled from** patterns — that's the composition. Hold both thoughts at once:

- A **pattern** is a *fine-grained tactic* — a handful of classes that absorbs **exactly one force** (one kind of variation, one awkward dependency). Picking one is [Lens 6](../00-start-here/00-03-the-decomposition-method.md). ([Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) absorbs "the algorithm varies"; [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) absorbs "the shape is foreign.")
- A **role name** is a *coarse-grained job title* — a name for a **whole component's** responsibility. Picking one is [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

The [abstraction × granularity picture from 00-02](../00-start-here/00-02-the-big-picture-map.md) draws it exactly: a **pattern is a point at fine granularity**; a **role name is a point at coarser granularity** — a bundle. Asking "should this be a *Strategy* or an *Engine*?" is like asking "is she a *touch-typist* or a *managing editor*?" — different grains entirely. She's a managing editor **who** touch-types. Your component is an **Engine** *whose guts are* a Strategy or two. 🖋️

### Pattern-DNA: every job title has a genetic makeup

Because a role name titles a whole component, it's almost always **implemented by a small team of patterns working under one banner**. We call that team the role's **pattern-DNA** 🧬 — the tactics you'll reliably find when you crack the component open. This is the bridge [`c-00` promised on its way out](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md#patterns-compose-into-role-names-the-next-zoom-level): Lens 5 picks the title, Lens 6 **staffs** it.

| Job title (role name) | Its usual pattern-DNA 🧬 | Home |
| --- | --- | --- |
| **Engine** | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) (+ sometimes [State](../part-c-design-patterns/c-03-behavioral.md#state)) — a reusable rule-runner | [d-01 #engine](d-01-execution-and-orchestration.md#engine) |
| **Pipeline** | [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) — data through ordered stages | [d-01 #pipeline](d-01-execution-and-orchestration.md#pipeline) |
| **Gateway** | [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [Facade](../part-c-design-patterns/c-02-structural.md#facade), wrapped in resilience ([Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) / [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) / [Timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout)) — a guarded border to the outside | [d-02 #gateway](d-02-boundaries-and-access.md#gateway) |
| **Repository** | a collection-[Facade](../part-c-design-patterns/c-02-structural.md#facade) over persistence — "give me the customer with this id," no SQL in sight | [d-03 #repository](d-03-data-and-state.md#repository) |
| **Bootstrapper / Composer** | the [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) composition root — assembles the object graph once, at the edge | [d-05 #bootstrapper-composer](d-05-lifecycle-and-supervision.md#bootstrapper-composer) |

Read a row like a sentence: *"An **Engine** is what you call a component whose job is to run rules to a result, and inside it you'll find a **Strategy** (the swappable rules) driven by a **Template Method** (the fixed skeleton)."* The title is the *promise*; the DNA is the *machinery that keeps it*.

> 🎯 The payoff of holding both grains: naming the role **out loud is a sanity check on your patterns**. If your pile of tactics doesn't add up to a nameable job, you've probably over-patterned (ceremony with no coherent role) or found a component begging to be split. Conversely, if you slapped a title on a box with no matching DNA inside, the name is writing a check the code can't cash. 💸

## 📛 Why naming by role matters

"It's just a name, call it whatever" is [Myth #4 from 00-02](../00-start-here/00-02-the-big-picture-map.md), and it's expensive. Here's what a precise role name buys you:

- **It's the cheapest documentation on Earth.** 📄 A comment goes stale; a README rots in a folder no one opens. A *type name* is right there at every call site, every stack trace, every code-review diff — and the compiler keeps it honest. `PaymentGateway.ChargeAsync(...)` tells the reader "we're crossing a border to an external payment system" without a single line of prose.
- **It sets expectations and communicates intent.** A reader who sees `Repository` expects collection-like reads and writes and *no business rules*; a reader who sees `Engine` expects pure, testable logic and *no I/O*. The name pre-loads a mental model, so the reader spends their attention on your logic instead of decoding your architecture.
- **It guides where code belongs — i.e., it protects [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion).** This is the quiet superpower. When a teammate has a new line of code and asks "where does this go?", good role names *answer the question for them*: "it charges a card → the Gateway; it computes a discount → the Engine; it saves the order → the Repository." A well-named `PriceCalculator` **resists** having a `SendEmail()` method bolted on, because everyone can feel that the method doesn't match the promise. That resistance is [SRP](../part-b-oo-foundations/b-01-solid.md) enforced by vocabulary. 🛡️
- **A wrong or vague name actively misleads.** Name a class `Helper` and the next engineer, in good faith, adds their unrelated helper to it — the name *told* them to. Six months later it's 2,000 lines of unrelated static methods. The name didn't just fail to help; it **issued an invitation to the swamp**.

## 🚮 The non-name smells

Some names look like role names but carry **zero information about responsibility**. They're **non-names** — and every one of them is a junk-drawer magnet. 🧲 The usual suspects:

| Non-name | Why it says nothing | The tell |
| --- | --- | --- |
| **Manager** | "manages"… what? how? Every class "manages" something. | Grows to touch everything it "manages." (We autopsy it in [d-05 #manager](d-05-lifecycle-and-supervision.md#manager).) |
| **Helper** / **Util(s)** | "helps"… whom, with what? A dumping ground by definition. | Becomes a pile of unrelated static methods with no cohesion. |
| **Processor** | "processes"… input? into what? "Process" is a verb for *everything*. | Hides a use-case that deserves a real name (Validator? Mapper? Engine?). |
| **Data** / **Info** / **Object** | names the *category of noun*, not the *job*. | `CustomerData` next to `Customer` — one of them is lying. |
| **Handler**-of-everything | handling *one* event is fine; handling *all* of them is a god object. | One `Handler` with a 40-arm `switch`. |

The rule, printable and taped above your monitor:

> 🧠 **If you can't say what a component does *from its name alone*, the name is failing — and the component is probably doing too much.**

Non-names are the linguistic signature of a **god object**: low [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion), too many reasons to change, untestable, unowned. (The full rogues' gallery lives in [e-06 · Anti-patterns & smells](../part-e-combinations/e-06-anti-patterns-and-smells.md); the "keep it honest" heuristics are [b-04](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni).)

### The autopsy: one `Manager`, five jobs

Watch a non-name in the wild. `OrderManager` sounds responsible and important. It is, in fact, **five components in a trench coat** 🧥 — it prices, persists, charges, notifies, and logs. Five reasons to change; testing any one of them drags in a database *and* Stripe.

```csharp
// ❌ NON-NAME: "Manager" promises nothing, so five unrelated jobs drift in.
// Five reasons to change, zero of them testable in isolation.
public sealed class OrderManager
{
    public Money Price(Cart cart)                 { /* discount rules...      */ }
    public Task SaveAsync(Order order)            { /* SQL / EF Core...       */ }
    public Task<PaymentResult> ChargeAsync(Order o){ /* Stripe HTTP calls...   */ }
    public Task NotifyAsync(Order order)          { /* email + SMS...         */ }
    public void Log(string message)               { /* metrics + tracing...   */ }
}
```

Now give each job a real title. The moment you *try* to name them, the seams draw themselves — and each name comes pre-loaded with the pattern-DNA that fulfills its promise:

```csharp
// ✅ ROLE NAMES: each title states ONE job, and its pattern-DNA backs the promise.

// Engine (d-01): a reusable rule-runner. DNA: Strategy (the policies) + a fold. No I/O.
public sealed class OrderPricingEngine(IReadOnlyList<IDiscountPolicy> policies)
{
    public Money Price(Cart cart) =>
        policies.Aggregate(Money.FromSubtotal(cart), (total, policy) => policy.Apply(cart, total));
}

// Repository (d-03): a collection-facade over storage. DNA: Facade over persistence.
// Note what's ABSENT — no pricing, no HTTP. The name forbids them.
public interface IOrderRepository
{
    Task SaveAsync(Order order, CancellationToken ct);
    Task<Order?> FindAsync(OrderId id, CancellationToken ct);
}

// Emitter (d-06): announces that something happened; it does NOT know or care who listens.
// DNA: Observer / Pub-Sub. Decouples "it happened" from "here's what we do about it."
public sealed class OrderPlacedEmitter(IEnumerable<IOrderPlacedListener> listeners)
{
    public Task EmitAsync(OrderPlaced e, CancellationToken ct) =>
        Task.WhenAll(listeners.Select(l => l.OnOrderPlacedAsync(e, ct)));
}
```

A thin `CheckoutCoordinator` ([d-01](d-01-execution-and-orchestration.md#coordinator)) then wires these together — pricing via the Engine, charging through a `PaymentGateway` ([d-02](d-02-boundaries-and-access.md#gateway)), saving via the Repository, announcing via the Emitter — and *notification* becomes a `Listener` reacting to the emitted event, not a method buried in a blob. Five reasons to change became five components you can test, name, and own. That's the whole game. 🎯

Role names are about **responsibility, not syntax**, so they cross languages unchanged. The same three job titles in Rust — as a struct, a trait, and a struct — carry the identical promises:

```rust
// The same job titles in Rust — role names describe responsibility, not a language.
pub struct OrderPricingEngine {                 // Engine (d-01): pure rule-runner, no I/O
    policies: Vec<Box<dyn DiscountPolicy>>,
}

pub trait OrderRepository {                      // Repository (d-03): collection-facade over storage
    fn save(&self, order: &Order) -> anyhow::Result<()>;
    fn find(&self, id: OrderId) -> anyhow::Result<Option<Order>>;
}

pub struct OrderPlacedEmitter {                  // Emitter (d-06): announces; doesn't know who listens
    listeners: Vec<Box<dyn OrderPlacedListener>>,
}
```

## 🧭 How to choose a role name

Choosing a role name is the coarse-grained twin of [choosing a pattern](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md): where pattern selection is *"name the force, then pick the tactic,"* role selection is *"name the responsibility, then pick the title."* A five-step procedure that runs [Lens 5](../00-start-here/00-03-the-decomposition-method.md) with discipline:

1. **State the one responsibility in a single clause.** Finish *"its job is to ______"* — with **no "and."** "Its job is to compute the order's price." ✅  "Its job is to compute the price **and** save the order" 🚩 — that "and" is two components wearing one name.
2. **If you needed an "and," split first, name second.** Don't title a two-job blob; carve it, then name each piece. (This is what turned `OrderManager` into three real names above.)
3. **Match the responsibility to a cluster.** Is the job to *run/coordinate work*? *guard a border*? *hold state*? *reshape data*? *supervise lifecycle*? *announce/react to events*? Each maps to one of the six families below.
4. **Pick the tightest-fitting title in that cluster.** Prefer the *most specific* name whose promise you can keep. "Runs rules to a result" → `Engine`, not the vaguer `Processor`. Specific promises constrain scope; vague ones invite bloat.
5. **Verify the pattern-DNA actually backs the promise.** Crack the component open (Lens 6): are the patterns that *implement* this role really there? An `Engine` with no swappable rules is just a function with delusions of grandeur; a `Gateway` with no adapter/resilience is a raw client in a costume. If the DNA's missing, either the name is a lie or the component is empty — fix one.

### The six clusters at a glance

Part D is organized into **six role-name families**, one file each. Find your responsibility's family in step 3, then open that file for the specific titles and their DNA:

| Cluster | The job these names do | A few of the titles inside |
| --- | --- | --- |
| [**d-01 · Execution & Orchestration**](d-01-execution-and-orchestration.md) | *Run the work, and coordinate the steps.* ⚙️ | Engine, Pipeline, Orchestrator, Coordinator, Scheduler, Runner |
| [**d-02 · Boundaries & Access**](d-02-boundaries-and-access.md) | *Guard the border to another system.* 🚪 | Gateway, Client, Proxy, Provider, Driver, Port |
| [**d-03 · Data & State**](d-03-data-and-state.md) | *Hold state and hand it back on request.* 🗄️ | Repository, Store, Cache, Ledger, Registry, Session |
| [**d-04 · Transformation & Flow**](d-04-transformation-and-flow.md) | *Reshape data as it moves through.* 🔀 | Mapper, Serializer/Codec, Filter, Validator, Router |
| [**d-05 · Lifecycle & Supervision**](d-05-lifecycle-and-supervision.md) | *Own the birth, health, and death of things.* 🩺 | Supervisor, Monitor, Watchdog, Bootstrapper, Host (…and the infamous **Manager**) |
| [**d-06 · Events & Reactive**](d-06-events-and-reactive.md) | *Announce things, and react when they happen.* 📡 | Emitter, Publisher/Subscriber, Listener, Bus, Stream |

> 🍕 The clusters aren't watertight — a `Gateway` (d-02) often contains a `Client` and leans on resilience patterns, and a `Pipeline` (d-01) is full of `Filter`s (d-04). That overlap is *fine*: a component wears **one** primary title (its dominant responsibility) and collaborates with components wearing others. Pick the title for the job the component *leads with*.

## 📖 How to read Parts D-01 to D-06

Every role-name entry in the six catalogs follows the **same template as [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)**, so you can scan any of them fast. It's the reference format you already know — with one field promoted to **star billing**:

1. **TL;DR / intuition** — the promise, in one line (often via the city analogy). 🎯
2. **When to use / when NOT** — the promise the name makes, and where the title is the *wrong* fit.
3. **Structure** — the shape: participants and collaborators.
4. **Example** — a complete, traceable C#/Rust snippet you can follow end to end.
5. **⭐ Pattern-DNA** — **the star field for role names.** *Which design patterns implement this role*, each linked to its Part C home. This is what makes Part D more than a glossary: it connects every job title back to the tactics that fulfill it. It's the counterpart to Part C's "related patterns" field — the same idea, viewed from the coarser grain.
6. **Pitfalls & smells** — how the name gets misused (e.g. `Manager` as a non-name, an `Engine` with one hard-coded rule).
7. **Real-world exemplars** — named projects/frameworks that use the title this way.
8. **Cross-refs** — back to the Lens it serves and across to related roles and Part E cases.

So when you land on `Gateway` in [d-02](d-02-boundaries-and-access.md#gateway), the **Pattern-DNA** field is your first stop: it tells you a Gateway is [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [Facade](../part-c-design-patterns/c-02-structural.md#facade) + resilience, and links you straight to those tactics. Job title first, then the machinery that keeps its promise. 🧬

## 🎁 Takeaways

- A **role name is a component's job title** — a coarse-grained, intent-carrying label that names one responsibility. It's the output of [Lens 5](../00-start-here/00-03-the-decomposition-method.md) and the fourth business-card coordinate from [00-02](../00-start-here/00-02-the-big-picture-map.md).
- **Role names and patterns are orthogonal but composed.** Different grains answering different questions (job title vs tactic) — *and* the role is **built from** patterns. That composition is the role's **pattern-DNA** 🧬 (Engine = Strategy + Template Method; Gateway = Adapter + Facade + resilience).
- **The right name is the cheapest documentation you'll ever ship** — it sets expectations, communicates intent, and answers "where does this code go?" by protecting [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion).
- **Non-names** — `Manager`, `Helper`, `Util`, `Processor`, `Data` — carry no responsibility and become junk-drawer god objects. *If the name can't tell you what it does, it's doing too much.*
- **Choose a role** by naming the one responsibility → matching a cluster → picking the tightest title → verifying the pattern-DNA is actually inside.
- Part D has **six clusters** (d-01…d-06); every entry uses Part C's template with **Pattern-DNA as the star field**.

Now let's open the first drawer of business cards: the components that **run the work**. 🚂

---

[← Prev: Resilience & Integration Patterns](../part-c-design-patterns/c-07-resilience-and-integration.md) · **D · Lingo & Role Concepts → What Is a Role Name?** · [Next: Execution & Orchestration →](d-01-execution-and-orchestration.md)
