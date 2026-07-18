---
title: "More Architectural Styles"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-05"
summary: "Eighteen more named shapes — Broker, Blackboard, MVU/Elm, Lambda vs Kappa, Data Mesh, micro-frontends and the rest — as a skimmable reference sequel to the a-02 catalog: the intuition, forces, and tradeoffs of each, so you recognize it in the wild and know when to reach for it."
---

[← Prev: Choosing a Style: A Decision Guide](a-04-choosing-a-style-decision-guide.md) · **A · Layering → More Architectural Styles** · [Next: Layering & Dependency Principles →](a-06-layering-and-dependency-principles.md)

# 🏛️ More Architectural Styles

[a-02](a-02-architectural-styles-catalog.md) toured the **twelve** styles you'll meet on most whiteboards. This lesson is the **rest of the field guide** 📖 — eighteen more named shapes, from the venerable (Broker, Blackboard) to the modern (Data Mesh, micro-frontends) to the streaming-data wars (Lambda vs Kappa).

Treat it as a **dictionary, not a novel**: come to *look one up*, grab the intuition + forces + tradeoff, then jump to a combination chapter (Part E) when you need the full worked example. Most entries are deliberately terse; a few — **Blackboard**, **Model-View-Update**, and the **Lambda/Kappa** contrast — get the full a-02 treatment because the mechanism repays it.

> ⚠️ **Same rule as before.** A style is a *starting posture*, not a badge. And a-02 still owns the core twelve — we cross-*reference* them here, never redefine them. One concept you'll expect but won't find as a heading: **Event Sourcing** lives with the patterns in [c-06](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing); Lambda and Kappa merely share its immutable-log DNA.

## 🧭 A map before the territory

The eighteen aren't one list — they answer different questions. Rough grouping:

- **Distribution & coordination:** Broker, Blackboard, Peer-to-Peer, Primary-Replica — *where does the truth live and who talks to whom?*
- **Presentation & interaction:** PAC, Model-View-Update, DCI, Naked Objects — *how is behavior arranged around the UI/domain?* (These compose *inside* a whole-system style, like a-02's MVC family.)
- **Message & rule driven:** Reactive/Actor systems, Interpreter/Rule-Engine — *concurrency & resilience, or behavior-as-data.*
- **Data flow & big data:** Pipeline/Dataflow, Lambda, Kappa, Data Mesh — *how does data move and who owns it?*
- **Service & delivery:** Micro-Frontends, Service-Based, SOA Governance, Web-Queue-Worker — *how coarse are the deployables, and how do they integrate?*

Keep that map in your head; several of these *combine* with the a-02 twelve rather than compete. Let's tour them. 🚌

---

## Broker

**🏙️ Intuition:** A **switchboard operator** ☎️. Clients don't know where servers live; they hand a request to the broker, which locates a provider, routes the call, and carries the result (or the fault) back. It decouples *who calls whom* from *who's actually there*.

**Shape:**

```text
   Client ──request──▶ [ Broker ] ──▶ Server
          ◀──result/fault── (finds provider, routes, returns) ──┘
```

**✅ Use when / 🚫 avoid:** use when many distributed components must find and call each other without hard-wired addresses (RPC middleware, message brokers, service registries). Avoid when a direct in-process call or one well-known endpoint is enough — a broker for two co-located objects is a switchboard for a one-room house.

**⚖️ Tradeoff:** location transparency + pluggable providers, paid for with a central hop that can bottleneck or fail (mitigate with clustering).

**Real systems:** CORBA/ORBs, gRPC name-resolution + load balancing, message brokers (RabbitMQ, ActiveMQ).

**See:** the [Broker role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker), [Event Driven](a-02-architectural-styles-catalog.md#event-driven), and [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus).

---

## Blackboard

**🏙️ Intuition:** A **war room with a big whiteboard** 🧠. No single expert can crack the problem, so specialists (a linguist, an acoustician, a cryptographer) gather around a **shared board**. Each watches for something it recognizes, writes a partial result, and a **control** loop decides who contributes next — until the board holds a solution. Ideal for problems with *no deterministic algorithm* and lots of partial, uncertain evidence.

**Shape:**

```text
   ┌──────────────── Blackboard (shared solution space) ────────────────┐
   │  raw input → hypotheses → partial solutions → final answer          │
   └────▲───────────▲───────────▲────────────────▲──────────────────────┘
        │           │           │                │      (each reads & writes)
   KS: segment  KS: phonemes  KS: words     KS: sentence     ← knowledge sources
        └───────────┴───────────┴────────────────┘
              [ Control ] picks the next knowledge source to run
```

**Sketch** — the control loop *is* the architecture; the knowledge sources are pluggable:

```csharp
// A knowledge source inspects the shared board, says whether it can help, and if so contributes.
public interface IKnowledgeSource
{
    bool CanContribute(Blackboard board);   // cheap "do I recognize anything yet?" test
    void Contribute(Blackboard board);      // write a new hypothesis / partial solution
}

public sealed class Controller(IReadOnlyList<IKnowledgeSource> sources)
{
    // While the board is unsolved, let the most promising source that CAN act, act.
    public Solution Solve(Blackboard board)
    {
        while (!board.IsSolved)
        {
            var next = sources.FirstOrDefault(ks => ks.CanContribute(board));
            if (next is null) break;        // stuck: no source can advance the board further
            next.Contribute(board);         // opportunistic — not a fixed pipeline order
        }
        return board.BestSolution();
    }
}
```

**What you're looking at:** the flow is **opportunistic**, not a fixed sequence — the controller keeps re-running whichever source now has something to say as the board fills in. **Takeaway:** knowledge sources stay independent and the *order emerges from the data* — that's the entire reason to pick Blackboard over a straight pipeline.

**✅ Use when:** hard interpretation problems assembled from many partial, heuristic contributions (speech recognition, sensor fusion, planning, signal interpretation). **🚫 Avoid when:** the steps are known and ordered — then it's just an over-engineered [pipeline](a-02-architectural-styles-catalog.md#pipes-and-filters).

**⚖️ Tradeoff:** superb for uncertain, multi-expert problems and trivial to add a new specialist; but the shared mutable board is a coupling magnet and the control strategy is genuinely hard to tune (and to debug — "who wrote *that*?").

**Real systems:** the classic **Hearsay-II** speech-understanding system; rule/expert systems; some sensor-fusion and autonomous-vehicle perception stacks.

**See:** its deterministic opposite [Pipeline and Dataflow](#pipeline-and-dataflow-architecture); the control loop is a coordinating [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) over independent sources.

---

## Peer-to-Peer

**🏙️ Intuition:** A **potluck, not a restaurant** 🥘. There's no kitchen everyone orders from — every guest both brings food and eats. Each node is *client and server*; there's no central authority and the network is the sum of its peers.

**Shape:**

```text
   Peer ◀───▶ Peer
     ▲  ╲   ╱  ▲
     │   ╳     │     every node serves AND consumes; no center
     ▼  ╱   ╲  ▼
   Peer ◀───▶ Peer
```

**✅ Use when / 🚫 avoid:** use for resilience and scale without a central owner — file sharing, blockchains, mesh/overlay networks. Avoid when you need strong consistency, simple authorization, or an authoritative source of truth — coordination among equals is *hard* (discovery, churn, trust).

**⚖️ Tradeoff:** no single point of failure + organic scaling, paid for with brutal problems: peer discovery, NAT traversal, consistency, and Sybil/trust attacks.

**Real systems:** BitTorrent, Bitcoin/Ethereum gossip, IPFS, Gnutella.

**See:** its centralized opposite [Primary-Replica](#primary-replica-master-slave); the deployment view in [Deployment Topologies](a-07-deployment-topologies.md).

---

## Primary-Replica (Master-Slave)

**🏙️ Intuition:** A **head office with branch offices** 🏢. One node is the authority (the *primary*) that accepts writes and streams changes to *replicas*, which serve reads and stand ready to take over. (The industry has largely retired "master/slave" for "primary/replica" — same shape, better name.)

**Shape:**

```text
   writes ─▶ [ Primary ] ──replicate──▶ [ Replica ] ─▶ reads
                     └──────────────▶ [ Replica ] ─▶ reads
```

**✅ Use when / 🚫 avoid:** use for read-heavy workloads needing horizontal *read* scaling + failover (databases, caches). Avoid when write throughput is the wall (all writes funnel through one node) or you need multi-writer / active-active.

**⚖️ Tradeoff:** simple, well-understood read scaling + high availability, paid for with replication lag (stale reads) and a promotion/failover story you *must* get right (beware split-brain 🧟).

**Real systems:** PostgreSQL streaming replication, Redis primary/replica, MySQL replication, Kafka partition leaders/followers.

**See:** the distributed-systems Leader-Follower pattern; contrast [Peer-to-Peer](#peer-to-peer); supervision kinship in [Actor systems](#reactive-and-actor-systems).

---

## Presentation-Abstraction-Control (PAC)

**🏙️ Intuition:** An **org chart of little MVC-ish teams** 🏗️. The UI is a *tree of agents*, each a triad: **Presentation** (its view), **Abstraction** (its data), **Control** (its glue). Crucially, agents talk **only through their Control parts** — never model-to-model — and a parent agent coordinates its children.

**Shape:**

```text
              [ Top agent  P–A–C ]
                 ╱ (via Control) ╲
     [ agent P–A–C ]        [ agent P–A–C ]
     agents talk only C↔C; each owns its own P + A
```

**✅ Use when / 🚫 avoid:** use for complex UIs decomposed into semi-independent, hierarchically-coordinated sub-apps. Avoid when a plain [MVC/MVVM/MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp) suffices — PAC's per-agent triads add real ceremony.

**⚖️ Tradeoff:** strong isolation of sub-applications and a clean coordination spine (the Control tree), paid for with heavy structure and indirection. Rarely named explicitly today — but its spirit lives on in **hierarchical component trees** (nested components with local state plus a coordinating parent).

**Real systems:** originated in early GUI/HCI research (Coutaz); echoes in modern hierarchical component frameworks.

**See:** the presentation-floor family [MVC/MVVM/MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp); its unidirectional cousin [Model-View-Update](#model-view-update-elm).

---

## Model-View-Update (Elm)

**🏙️ Intuition:** A **turn-based game loop for your UI** 🎲. There is one immutable **Model** (all state), a pure **view** that renders it, and a pure **update** that — given the current model and a **Message** ("something happened") — returns the *next* model. State flows one way, in a loop: `model → view → (message) → update → model'`. No hidden two-way binding, no scattered mutation; every change is a message you can log and replay.

**Shape:**

```text
   ┌──────────────── one-way loop ────────────────┐
   │                                               │
   Model ─▶ view(Model) ─renders─▶ UI ─emits─▶ Msg ┘
   ▲                                               │
   └──────────── update(Model, Msg) ◀──────────────┘
         (pure: same inputs → same next Model)
```

**Sketch** — the whole architecture is three pure pieces (Rust-flavored pseudocode, framework-agnostic):

```rust
// All application state lives in ONE immutable value.
#[derive(Clone)]
struct Model { count: i64 }

// Everything that can happen is an enumerated message — the ONLY way to change state.
enum Msg { Increment, Decrement, Reset }

// update is PURE: (state, event) -> next state. No I/O, and it never mutates the old model.
fn update(model: &Model, msg: Msg) -> Model {
    match msg {
        Msg::Increment => Model { count: model.count + 1 },
        Msg::Decrement => Model { count: model.count - 1 },
        Msg::Reset     => Model { count: 0 },
    }
}

// view is PURE: state -> what to show; it emits messages the runtime feeds back into update.
fn view(model: &Model) -> Vec<Widget> {
    vec![
        Widget::button("-", Msg::Decrement),
        Widget::label(model.count),
        Widget::button("+", Msg::Increment),
    ]
}
```

**What you're looking at:** because `update` is a pure `(Model, Msg) -> Model` reducer, the entire session is just a *fold over the list of messages*. **Takeaway:** that's why MVU apps get **time-travel debugging, trivial undo/redo, and deterministic replay** almost for free — and why every state change is exhaustive and greppable (the `Msg` enum).

**✅ Use when:** UIs where predictability, testability, and debuggability matter; anything you'd like to snapshot and replay. **🚫 Avoid when:** a tiny form (the message plumbing outweighs the payoff), or you're deep in a framework whose grain is two-way binding.

**⚖️ Tradeoff:** rock-solid predictability, paid for with boilerplate (one message per interaction) and the discipline of routing *all* change through `update`.

**Real systems:** **The Elm Architecture** (the origin), **Redux** (JS), Swift's **Composable Architecture**, and Flux-family stores generally.

**See:** that `update` function is a [Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer); the unidirectional contrast to [MVC/MVVM/MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp); the hierarchical cousin [PAC](#presentation-abstraction-control-pac).

---

## Data-Context-Interaction (DCI)

**🏙️ Intuition:** **Actors playing roles in a scene** 🎭. Objects hold *data* (what they durably are — an `Account`), but behavior for a use case lives in **roles** (`SourceAccount`, `DestinationAccount`) that objects *play* only inside a **context** (the "Transfer Money" scene). It separates stable data from what-the-system-does-right-now.

**Shape:**

```text
   Context: "Transfer Money"
     binds  Account #1 ─as▶ SourceAccount       ┐ roles carry the
            Account #2 ─as▶ DestinationAccount   ┘ interaction logic
     runs   source.transfer(amount, dest)   (behavior lives in the role, for this scene only)
```

**✅ Use when / 🚫 avoid:** use when you want use-case behavior to read like the mental model without smearing each scenario across your entity classes (fat-model relief). Avoid when your language/team has no clean way to attach roles at runtime — DCI without good tooling degrades into confusing indirection.

**⚖️ Tradeoff:** use cases become legible and entities stay lean, paid for with a role-binding mechanism most mainstream languages don't offer first-class (so it stays niche).

**Real systems:** formulated by **Trygve Reenskaug** (MVC's inventor) & **James Coplien** (the *Lean Architecture* book); limited framework support (experiments in Ruby, Scala, Qi4j/Polygene).

**See:** its emphasis-inverse neighbor [Naked Objects](#naked-objects); role-name thinking across [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).

---

## Naked Objects

**🏙️ Intuition:** **Skip the tailor — wear the domain as-is** 🧥. Instead of hand-building screens, you expose domain objects *directly*: the UI is auto-generated from their properties and methods (1:1 UI ↔ domain). All behavior lives in the objects; the viewer is generic.

**Shape:**

```text
   Domain objects (rich behavior) ──reflection──▶ Auto-generated UI
     Customer { PlaceOrder(); Suspend(); }          a form/action per method
```

**✅ Use when / 🚫 avoid:** use for internal/admin, domain-heavy line-of-business apps where a generic object viewer is fine and you *want* to force behaviorally rich objects (no anemic domain). Avoid when you need a crafted UX or public-facing polish — a generated UI is functional, not beautiful.

**⚖️ Tradeoff:** enforces a rich domain and eliminates presentation drudgery, paid for with a generic UI and total coupling of screens to object shape.

**Real systems:** the original **Naked Objects Framework** (Pawson & Matthews) and **Apache Isis → Apache Causeway**.

**See:** its counterpoint [DCI](#data-context-interaction-dci); the presentation family [MVC/MVVM/MVP](a-02-architectural-styles-catalog.md#mvc-mvvm-mvp).

---

## Reactive and Actor Systems

**🏙️ Intuition:** A city of **post-office boxes, not phone calls** 📬. Each **actor** has a private mailbox and its own state; you never call an actor or touch its data — you *send it a message*, and it processes them one at a time. Build a system from millions of these and you get the four **Reactive** properties: responsive, resilient, elastic, message-driven.

**Shape:**

```text
   Actor A ──msg──▶ [ mailbox ] Actor B ──msg──▶ [ mailbox ] Actor C
        (no shared memory; each actor drains its mailbox sequentially)
        Supervisor ▲ restarts failed children — "let it crash"
```

**⚙️ Forces it optimizes:** concurrency without locks (no shared mutable state), fault isolation + supervision ("let it crash" and restart), and location transparency (an actor may be local or remote).

**✅ Use when / 🚫 avoid:** use for high-concurrency, stateful, fault-tolerant systems — messaging backends, telecom, game servers, IoT fan-in. Avoid for simple synchronous request/response over shared transactional state — actor indirection buys nothing and complicates reasoning.

**⚖️ Tradeoff:** massive concurrency and resilience, paid for with eventual-consistency reasoning, message-ordering care, and harder debugging of emergent behavior.

**Real systems:** **Erlang/OTP** (the archetype), **Akka**, **Microsoft Orleans** (virtual actors), **Actix** (Rust); the **Reactive Manifesto** names the goals.

**See:** the [Actor pattern](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) and [Reactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor) in c-06; the event-first cousin [Event Driven](a-02-architectural-styles-catalog.md#event-driven).

---

## Interpreter and Rule-Engine Architecture

**🏙️ Intuition:** **Ship the rulebook as data, not as code** 📜. Instead of hard-coding behavior in `if`/`switch`, you represent it as a **grammar or a set of rules** and run it through an **engine/interpreter**. Business users (or config) change behavior without a redeploy.

**Shape:**

```text
   Rules/Grammar (data) ─▶ [ Engine / Interpreter ] ─▶ actions/decisions
     "when X and Y then Z"        evaluates against the current facts
```

**✅ Use when / 🚫 avoid:** use for volatile, externally-owned logic — pricing, eligibility, fraud checks, workflow conditions, DSLs, query languages. Avoid when the logic is simple and stable — a rule engine to hold three `if`s is a compiler for a coin flip. 🪙

**⚖️ Tradeoff:** behavior editable without code changes (even by non-devs), paid for with an engine to build/operate, harder debugging ("why did that rule fire?"), and rule-set sprawl.

**Real systems:** **Drools** (rules), **Roslyn** & **ANTLR** (compilers/interpreters), regex and `jq` engines, spreadsheet formula engines.

**See:** the GoF [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) pattern (its tactical core) and the [Engine role](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).

---

## Pipeline and Dataflow Architecture

**🏙️ Intuition:** **Pipes & Filters, grown up** 🏭. Where [a-02's Pipes and Filters](a-02-architectural-styles-catalog.md#pipes-and-filters) is a straight assembly line, dataflow generalizes it to a **directed graph** of stages with branching, fan-out/fan-in, and **backpressure** — often streaming, often parallel.

**Shape:**

```text
   source ─▶ parse ─┬▶ enrich ─┐
                    └▶ dedupe ─┴▶ join ─▶ sink   (a DAG, not just a line; backpressure flows upstream)
```

**✅ Use when / 🚫 avoid:** use for stream/batch data processing with branching topologies and flow control — ETL/ELT, log & market-data processing, media pipelines. Avoid for a simple linear transform (just use [Pipes and Filters](a-02-architectural-styles-catalog.md#pipes-and-filters)) or request/response logic.

**⚖️ Tradeoff:** composable, parallelizable, backpressure-aware throughput, paid for with graph-wiring complexity and harder end-to-end latency/debugging reasoning.

**Real systems:** Unix pipes (the ancestor), **TPL Dataflow**, **Apache Beam**, **GStreamer**, **Akka Streams**.

**See:** the base style [Pipes and Filters](a-02-architectural-styles-catalog.md#pipes-and-filters); the [Pipeline role](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline); the full worked case in [e-03](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Lambda Architecture

**🏙️ Intuition:** **Two kitchens, one menu** 👨‍🍳👨‍🍳. To get both *accurate* history and *fresh* now, you run a slow, correct **batch layer** over all data *and* a fast, approximate **speed layer** over just-arrived data, then merge both in a **serving layer** that queries hit. Batch eventually fixes what streaming approximated.

**Shape:**

```text
                       ┌─▶ Batch layer  (recompute from full immutable dataset) ─┐
   new data ─(append)─▶┤                                                          ├─▶ Serving ─▶ query
                       └─▶ Speed layer  (incremental, low-latency, approximate) ──┘
```

**✅ Use when / 🚫 avoid:** use when you need both low-latency views *and* provably-correct recomputable history, and the two may differ transiently (analytics over huge event volumes). Avoid when you can tolerate a single code path — because of the tradeoff below. ⤵️

**⚖️ Tradeoff:** accuracy + freshness together, paid for with the cardinal sin of **maintaining the same logic twice** (batch *and* stream), often in two different frameworks — drift between them is a perennial bug source. That exact pain is what Kappa reacts against.

**Real systems:** coined by **Nathan Marz**; classic **Storm + Hadoop** stacks at Twitter-era scale.

**See:** its answer, [Kappa Architecture](#kappa-architecture); the append-only-log kinship with [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing).

---

## Kappa Architecture

**🏙️ Intuition:** **One kitchen — and you can re-cook the whole menu** 🍳. Kappa deletes Lambda's batch layer: keep a **replayable, immutable log** (e.g. Kafka) as the source of truth and run a **single stream-processing path**. Need to "recompute history"? Just **replay the log** through a new version of the stream job. One codebase, not two.

**Shape:**

```text
   new data ─▶ [ immutable, replayable log ] ─▶ Stream processing ─▶ serving view
                        └── reprocess = replay the log through a new job version ──┘
```

**Contrast at a glance:**

```text
   Lambda: batch layer + speed layer + serving  →  accurate & fresh, but TWO code paths
   Kappa : one streaming path over a replay log  →  one code path; reprocess by replay
```

**✅ Use when / 🚫 avoid:** use when your logic is naturally streaming and a replayable log can stand in for "batch" via reprocessing (most modern event pipelines). Avoid when batch and real-time genuinely need *different* algorithms, or full replays are too slow/expensive at your volume — then Lambda's dedicated batch layer earns its keep.

**⚖️ Tradeoff:** one codebase and zero batch/stream drift, paid for with dependence on a durable replayable log and the cost/latency of large replays.

**Real systems:** articulated by **Jay Kreps** (LinkedIn); **Kafka + Kafka Streams / Flink** stacks.

**See:** what it replaces, [Lambda Architecture](#lambda-architecture); the log-as-truth idea in [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing).

---

## Data Mesh

**🏙️ Intuition:** **A farmers' market, not a central warehouse** 🧺. Instead of one monolithic data lake owned by one team, each business **domain owns its analytical data as a product** — discoverable, trustworthy, self-describing — served over a **self-serve platform** under **federated governance**. It applies microservices-style domain ownership to *analytics*.

**Shape:**

```text
   Domain A ─▶ Data Product A ┐
   Domain B ─▶ Data Product B ┼─▶ self-serve platform + federated governance ─▶ consumers
   Domain C ─▶ Data Product C ┘   (no central data monolith / bottleneck team)
```

**✅ Use when / 🚫 avoid:** use in large orgs where a central data team is the bottleneck and domains can own their data end-to-end. Avoid in a small org or at modest data volume — the four principles are heavy governance overhead for one team.

**⚖️ Tradeoff:** scales data ownership and kills the central bottleneck, paid for with real org change, platform investment, and governance discipline (a mesh without governance is just a swamp of silos 🐸).

**Real systems:** coined by **Zhamak Dehghani** (Thoughtworks); adopted at orgs like Zalando and JPMorgan.

**See:** the org-mirrors-architecture idea ([Conway's Law, a-04](a-04-choosing-a-style-decision-guide.md)); the streaming cousins [Kappa](#kappa-architecture)/[Lambda](#lambda-architecture); the service analog [Microservices/SOA](a-02-architectural-styles-catalog.md#microservices-soa).

---

## Micro-Frontends

**🏙️ Intuition:** **A mall of independent shops behind one storefront** 🛍️. Extend microservices to the browser: multiple teams build, test, and **deploy their slice of the UI independently**, and a shell composes them into one product at runtime (or build time).

**Shape:**

```text
   ┌──────── Shell / container app ────────┐
   │  [ team A widget ]  [ team B route ]   │  each independently built & deployed
   │  [ team C fragment ]                   │  composed at runtime / build time
   └────────────────────────────────────────┘
```

**✅ Use when / 🚫 avoid:** use when many teams must ship UI independently on one product, or you're decomposing a frontend monolith aligned to backend service boundaries. Avoid when a single small team owns the UI — composition/versioning overhead and bundle duplication outweigh the autonomy.

**⚖️ Tradeoff:** independent team delivery and tech-heterogeneity, paid for with runtime-integration complexity, payload bloat (duplicated dependencies), and cross-fragment consistency work.

**Real systems:** **single-spa**, **Webpack Module Federation**; used at Spotify, IKEA, Zalando.

**See:** the backend analog [Microservices/SOA](a-02-architectural-styles-catalog.md#microservices-soa); the deployment view in [a-07](a-07-deployment-topologies.md).

---

## Service-Based Architecture

**🏙️ Intuition:** **A few big departments, not a swarm of startups** 🏬. The pragmatic middle between a monolith and microservices: a *handful* of **coarse-grained, independently-deployable domain services** — often sharing a database and UI — instead of dozens of fine-grained ones. Most of the modularity win, far less of the distributed tax.

**Shape:**

```text
   UI ─▶ [ Orders service ] ─┐
        [ Billing service ] ─┼─▶ (often) a shared database
        [ Catalog service ] ─┘   coarse services; no per-service-DB mandate
```

**✅ Use when / 🚫 avoid:** use when you want deployment independence and clear domain boundaries *without* full microservices operational overhead — a very common, sane target. Avoid when you truly need per-service scaling/data isolation (go microservices) or there's no domain to split (stay a monolith).

**⚖️ Tradeoff:** much of microservices' modularity at a fraction of the complexity, paid for with a shared DB that can quietly re-couple services if you're not disciplined.

**Real systems:** catalogued by **Mark Richards** (*Software Architecture Patterns*); the everyday shape of many "we did SOA-lite" shops.

**See:** the fine-grained end [Microservices/SOA](a-02-architectural-styles-catalog.md#microservices-soa); the heavy ancestor [SOA Governance](#service-oriented-architecture-governance); the [Modular Monolith](a-07-deployment-topologies.md) it grows out of.

---

## Service-Oriented Architecture Governance

**🏙️ Intuition:** **The centralized bureaucracy microservices rebelled against** 🏛️. Classic enterprise SOA: services arranged into a taxonomy (business / enterprise / application / infrastructure), integrated through a smart **Enterprise Service Bus** that does routing, transformation, and orchestration — all under heavy central **governance**.

**Shape:**

```text
   Consumers ─▶ [ ══════ Enterprise Service Bus ══════ ] ─▶ services (business / app / infra)
                    (smart pipes: routing, transform, orchestration, policy)
```

**✅ Use when / 🚫 avoid:** use in large enterprises with many heterogeneous systems needing centralized integration, mediation, and policy enforcement. Avoid when you want team autonomy and independent deploys — the smart-ESB center becomes a bottleneck and a single point of change (microservices' "smart endpoints, dumb pipes" is the direct rebuttal).

**⚖️ Tradeoff:** strong central control, reuse, and mediation, paid for with a heavyweight ESB, governance drag, and hard coupling to the bus.

**Real systems:** the **ESB era** — Mule ESB, IBM WebSphere ESB, TIBCO, Oracle Service Bus.

**See:** its finer-grained descendant [Microservices/SOA](a-02-architectural-styles-catalog.md#microservices-soa); the middle path [Service-Based](#service-based-architecture); mediation lives in the [Broker](#broker) / [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus).

---

## Web-Queue-Worker

**🏙️ Intuition:** **A counter clerk and a back-room crew** 🧾. The **web** front end handles fast request/response and drops slow jobs onto a **queue**; a pool of **workers** pulls from the queue and does the heavy lifting (encode video, generate reports) off the request path. The classic PaaS shape.

**Shape:**

```text
   client ─▶ [ Web front end ] ─enqueue─▶ [ Queue ] ─dequeue─▶ [ Worker pool ]
                 (fast responses)                              (slow / async jobs)
```

**✅ Use when / 🚫 avoid:** use for an app with a mix of quick interactions and resource-intensive background work you want to scale independently. Avoid when everything is fast request/response (no queue needed) or you need complex service topologies (reach for microservices).

**⚖️ Tradeoff:** dead-simple async scaling and a responsive front end, paid for with eventual results (the client must poll or subscribe for completion) and queue/worker operational care.

**Real systems:** **Azure App Service + Storage Queue + WebJobs/Functions**; **Heroku web + worker dynos**; Sidekiq/Celery-style worker pools.

**See:** async decoupling via [Event Driven](a-02-architectural-styles-catalog.md#event-driven) and [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer); the deployment view in [a-07](a-07-deployment-topologies.md).

---

## 🧵 How they relate (and which of the eighteen to reach for)

- **Distribution & coordination:** [Broker](#broker) *routes*, [Blackboard](#blackboard) *shares a workspace*, [Peer-to-Peer](#peer-to-peer) *removes the center*, [Primary-Replica](#primary-replica-master-slave) *keeps one authority*. Pick by **where the truth lives**.
- **Presentation & interaction:** [PAC](#presentation-abstraction-control-pac), [MVU](#model-view-update-elm), [DCI](#data-context-interaction-dci), and [Naked Objects](#naked-objects) arrange behavior around the UI/domain — they compose *inside* a whole-system style, like a-02's MVC family.
- **Message / rule driven:** [Reactive/Actor](#reactive-and-actor-systems) for concurrency + resilience; [Interpreter/Rule-Engine](#interpreter-and-rule-engine-architecture) for behavior-as-data.
- **Data flow & big data:** [Pipeline/Dataflow](#pipeline-and-dataflow-architecture) generalizes a-02's Pipes & Filters; [Lambda](#lambda-architecture) vs [Kappa](#kappa-architecture) is the *batch+speed* vs *replayable-log* debate; [Data Mesh](#data-mesh) decentralizes ownership of the data itself.
- **Service & delivery:** [Web-Queue-Worker](#web-queue-worker) for async back-room work; and the granularity spectrum **[Service-Based](#service-based-architecture) → [Microservices](a-02-architectural-styles-catalog.md#microservices-soa) → [SOA Governance](#service-oriented-architecture-governance)** (finer on the left, heavier on the right).

Same discipline as [a-02](a-02-architectural-styles-catalog.md): **match forces to shape, and refuse the fashionable-but-wrong one.** Most of these *compose* with the twelve rather than replace them. The **deployment** view of several (micro-frontends, service-based, web-queue-worker) is picked up in [a-07](a-07-deployment-topologies.md); the **principles** that keep any of them honest are in [a-06](a-06-layering-and-dependency-principles.md).

## 🎁 Takeaways

- These eighteen extend [a-02](a-02-architectural-styles-catalog.md)'s twelve — same job: **name the shape, know its forces, know when to refuse it.**
- **Blackboard** = opportunistic experts around a shared board (uncertain problems); **MVU/Elm** = one-way `model → view → msg → update` loop (predictable, replayable UIs); **Lambda vs Kappa** = *two paths for accuracy + freshness* vs *one replayable-log path.*
- **Event Sourcing isn't here** — it's owned as a pattern in [c-06](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing); Lambda/Kappa merely share its immutable-log DNA.
- Service granularity is a spectrum: **Modular Monolith → Service-Based → Microservices → (heavy) SOA Governance.** Move right only under real, measured pressure ([a-04](a-04-choosing-a-style-decision-guide.md)).
- Most of these **compose** with a-02's styles and with each other; the *deployment* angle is [a-07](a-07-deployment-topologies.md), the *principles* are [a-06](a-06-layering-and-dependency-principles.md).

---

[← Prev: Choosing a Style: A Decision Guide](a-04-choosing-a-style-decision-guide.md) · **A · Layering → More Architectural Styles** · [Next: Layering & Dependency Principles →](a-06-layering-and-dependency-principles.md)
