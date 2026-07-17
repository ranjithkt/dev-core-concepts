---
title: "Case: Trading Signal Engine"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-04"
summary: "The flagship Engine case — turn a stream of market data into trading decisions with pluggable indicators, per-symbol rolling state, and a pluggable combine rule, then prove the payoff by driving the SAME engine from two callers (live trading and backtest) with zero changes to the core."
---

[← Prev: Case: Market-Data Ingestion Pipeline](e-03-case-market-data-ingestion-pipeline.md) · **E · Combinations → Case: Trading Signal Engine** · [Next: Case: Notification Service →](e-05-case-notification-service.md)

# 🏎️ Case: Trading Signal Engine

Remember the itch that started this whole course? *"I've got some core logic that gets reused across a bunch of top layers, and everyone keeps telling me to shove it into a `SomeEngine` — but what actually **makes** something an Engine, and how do I keep it from rotting into a 2,000-line `if`-pyramid?"* 🎯 This is the case that answers it head-on. If [Order Checkout](e-02-case-order-checkout.md) was about a rich domain and [the ingestion pipeline](e-03-case-market-data-ingestion-pipeline.md) was about ordered stages, **this** one is about a *reusable core* — the single most abused, misunderstood role name in our whole [software city](../00-start-here/00-02-the-big-picture-map.md).

Here's the trap we will *not* fall into: writing a `SignalService.Compute(bar)` that hard-codes an EMA crossover, then an RSI check, then a breakout rule, all inline, all reaching into a shared `Dictionary<string, double>` of "state," called only from the live-trading loop. It demos beautifully. Then someone asks, *"can we backtest this on five years of history?"* — and you discover the only way is to **copy the math into a second file** that drifts from the first within a week, so your backtest is now cheerfully validating a strategy you're **not actually running**. 😱 That is not a smaller-method problem; it's a *wrong-role* problem. The city needs an **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** — a domain-blind machine you *feed* rules and *drive* from many layers. Let's derive exactly why, and exactly how.

> **The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it.**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md) in order, argue with ourselves at each step, and let the Engine *fall out*.

---

## The brief

> Market data arrives as a **stream of bars** (per symbol, one OHLCV bar per interval). For each incoming bar the system must **update that symbol's rolling state**, run a set of **indicators / rules** over it (EMA crossover, RSI threshold, breakout, and *new ones we'll invent most weeks*), each producing a **sub-signal**, then **combine** those sub-signals into one **decision** (Buy / Sell / Hold, with a confidence score) and **emit** it downstream. Each symbol keeps its **own** rolling history — AAPL's window must never leak into MSFT's. Adding a new strategy must be a pure **addition** — no surgery on the core. And — the kicker — the **exact same signal logic** must run in **live trading** (bars from a websocket, decisions routed to a broker) *and* in **backtest** (bars replayed from history, decisions recorded to a file), with a guarantee they compute *identically*.

Ranked **-ilities** (the two forces behind every decision below):

1. **🥇 Extensibility.** New indicators and new combine-rules land *all the time*. Adding one must be "write a new class, register it, done" — the core, the other strategies, and the callers stay untouched. This is the dominant force; the whole shape bends toward it.
2. **🥈 Correctness.** Per-symbol state must never cross-contaminate; indicators must see the right ordered history (no lookahead); and — the sharp edge — **live and backtest must produce byte-identical decisions from identical input**, because a backtest that computes differently from live is worse than no backtest at all (it lies with confidence).

Notice how tightly these two braid together: the *reason* we obsess over a single reusable core (extensibility) is *also* what delivers correctness (one implementation can't disagree with itself). Hold that thought — it's the punchline.

---

## Walking the lenses

### Lens 1 — Capabilities & Language

Mine the brief for the **ubiquitous language** — nouns become *types*, verbs become *steps* (the [Lens 1 move](../00-start-here/00-03-the-decomposition-method.md)).

| Nouns (→ types) | Verbs (→ behavior) |
| --- | --- |
| `Bar` (OHLCV), `Symbol`, `MarketDataStream` | **feed** a bar into the core |
| `Indicator` / `Rule`, `SubSignal` (direction + confidence) | **update** the symbol's rolling state |
| `Decision` (Buy/Sell/Hold + score), `RollingState` / `Window` | **evaluate** each indicator against the state |
| `DecisionPolicy` (the combine rule), `SignalSink` | **combine** sub-signals into a decision |
| `LiveFeed`, `HistoryReplay` (the two drivers) | **emit** the decision downstream |

Two things jump out of the language. First, the verbs form a **fixed pipeline of four**: *update → evaluate → combine → emit* — always that order, every bar. Second, the nouns split cleanly into **"the machine"** (the thing that runs the four steps) and **"the definitions"** (the indicators, the combine rule, the sink) that the machine is *fed*. That split — *stable mechanism vs. injected definitions* — is the tell-tale fingerprint of an [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine), and we've found it before writing a line of code. Write it down; it decides Lens 5.

**🔀 Alternative considered & rejected:** treat this as one capability — `computeSignal(bar) -> Decision` — a single pure function. Rejected: it erases *per-symbol state* (where does AAPL's window live between calls?) and it erases the *machine/definitions* split (the indicator set is now baked into the function body). The moment the language has "*a set of rules we keep adding to*" and "*state that persists per symbol across bars*," one function is a fib.

### Lens 2 — Axes of Change

This is [the highest-leverage lens](../00-start-here/00-03-the-decomposition-method.md): *what varies independently?* Each real axis is a candidate **seam** (patterns go there in Lens 6); each stable thing must **not** become a seam (over-abstracting the essence is its own smell).

| Axis of change | Real or speculative? | Becomes a seam? |
| --- | --- | --- |
| **The set of indicators/rules** (EMA, RSI, breakout, +weekly) | 🟢 Real — this IS the #1 -ility | **Yes** → per-indicator **Strategy** seam |
| **How sub-signals combine** (majority vote, weighted, veto) | 🟢 Real — combine logic evolves | **Yes** → **Aggregator** seam |
| **Where decisions go** (broker, results file, dashboard) | 🟢 Real — many consumers | **Yes** → **emit / Observer** seam |
| **The driver / data source** (live websocket vs history replay) | 🟢 Real — *the reuse-across-layers axis* | **Yes** → the **caller** varies (the payoff!) |
| **Per-symbol rolling state shape** | 🟡 Semi-real | Internal to the engine (a **Context**), not a public seam |
| **The evaluate skeleton** (update→evaluate→combine→emit *order*) | 🔴 **Stable — this is the essence** | **No** — weld it into the engine |
| **Persist state across restarts / distributed / hot-reload rules** | ⚪ Speculative — nobody asked | **No (yet)** → defer to Lens 7 |

Stare at the two red-and-green extremes, because together they *are* the Engine:

- The **green "set of indicators" row** is the volatile part → it gets **injected as definitions**.
- The **red "evaluate skeleton" row** is the stable part → it gets **welded into the core** as the fixed run-loop.

A component that is *a fixed skeleton driving injected, pluggable behaviors* has a name, and we'll say it out loud in Lens 5. 🏎️

**🔀 Alternative considered & rejected:** make the *skeleton itself* configurable too — let callers pass in "run evaluate before update" or swap the loop for a DAG. Rejected hard, and the deciding force is our **#2 -ility**: if the live path and the backtest path can run *different* skeletons, they can *disagree*, and a backtest that disagrees with live is the exact catastrophe the brief forbids. The skeleton is the **one thing that must never vary**. Keeping it fixed isn't a limitation — it's the load-bearing guarantee. (This is [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) foreshadowed: *the base owns the order, you fill the steps.*)

### Lens 3 — Layers (and the Dependency Rule)

Stack the pieces into **floors** and point every arrow **inward** per the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md). The question that settles everything here: *where does the engine live?*

```text
   ┌──────────────────────────────────────────────────────────────────────┐
   │  APPLICATION floor  (the drivers — each OWNS a top layer)              │
   │   LiveTradingRunner  ·  BacktestRunner  ·  ResearchNotebook            │
   │        │  both feed bars into ▼      both depend INWARD ▼              │
   ├────────┼───────────────────────────────────────────────────────────── ┤
🏎️ │  DOMAIN floor  (knows NOTHING below/around it — no websockets, no DB)  │
   │   SignalEngine  (the reusable core)                                    │
   │   PORTS it owns:  trait Indicator · trait DecisionPolicy · SignalSink  │
   │   Value types:  Bar · SubSignal · Decision · SymbolContext            │
   ├──────────────────────────────────────────────────────────────────────┤
   │  INFRASTRUCTURE floor  (volatile details, implement the ports)         │
🔌 │   AlpacaLiveFeed · CsvHistoryReplay (⇐ e-03 pipeline outputs)          │
   │   BrokerRouterSink · ResultsRecorderSink · DashboardSink               │
   └──────────────────────────────────────────────────────────────────────┘
                      arrows point UP / INWARD ▲ toward the Engine
```

The decisive move: the `SignalEngine` sits in the **domain core**, and **both** the live app and the backtest app depend *inward* on it. That single shared, inward-pointing dependency is *literally a picture of "a reusable core across layers."* The engine can't `use` a broker SDK or a websocket client, because those live on the floor *below* it — which is exactly why the same engine binary can be linked into a broker-connected live process *and* a file-reading backtest process without dragging one's dependencies into the other.

**🔀 Alternative considered & rejected:** put the engine *inside* the live-trading application (that's where it's "used first," after all). Rejected on the Dependency Rule: the backtest layer would then have to depend on the *live-trading app* to reuse the logic — inheriting the broker SDK, the websocket client, the whole live rig — or, more likely, **copy the engine**. Both outcomes kill the #2 -ility. Volatile drivers depend on the stable core, never the reverse. The engine belongs in the basement-that's-actually-the-crown: the shared domain.

### Lens 4 — Slices / Modules

Floors are horizontal; now cut **vertical modules** so a feature lives together and the reuse boundary becomes *physical* (high [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion), low [coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling)). In a Rust workspace these are literally **crates**:

- **`signal-engine`** crate — the core, the `Indicator`/`DecisionPolicy`/`SignalSink` traits, the `SymbolContext`. Depends on *nothing* trading-vendor-specific.
- **`indicators`** crate — the concrete strategies (EMA, RSI, breakout). Grows every week; depends only on `signal-engine`'s trait.
- **`live-trading`** binary — the live runner + broker sink. Depends on `signal-engine` + `indicators` + broker SDK.
- **`backtest`** binary — the replay runner + results sink. Depends on `signal-engine` + `indicators` + file IO.

That crate graph is the *proof of reuse you can point a compiler at*: `cargo build -p signal-engine` succeeds with **zero** broker or websocket dependencies present. If it didn't, the engine wouldn't really be reusable — it'd be entangled. The module boundary keeps us honest.

**🔀 Alternative considered & rejected:** one big `trading` crate with everything in `src/`. Rejected: you could no longer compile or unit-test the engine without the broker SDK in scope, the reuse boundary would be invisible (nothing *stops* the engine from `use`-ing a websocket type), and every new indicator would rebuild the world. Separate crates make the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) *mechanically enforced*, not merely aspirational.

### Lens 5 — Responsibilities & Role Names (why "Engine," not "Service")

Give every box a **job title**. This is the lens the whole case exists for, so we spend real words on the star.

The core runs a fixed loop over a set of injected, pluggable behaviors and is driven by multiple callers. Line that up against the catalog's definition of an [**Engine**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine): *"a reusable core that you drive by feeding it definitions… it owns the run loop… a fixed execution skeleton ([Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)) that iterates over injected, pluggable behaviors ([Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy))."* That is our component to the letter. It's an **Engine**. ✅

But *why not just a `SignalService`?* This is worth nailing, because "Service" is the default reflex and it's **wrong here**. Run the three tests:

| Test | A **Service** | Our core → an **Engine** |
| --- | --- | --- |
| **Stable mechanism + injected definitions?** | No — it bakes its logic in and *is* the logic | **Yes** — fixed skeleton, indicators fed as definitions |
| **Reused, unchanged, across many top layers?** | No — typically called from one layer above | **Yes** — live *and* backtest *and* research drive the same core |
| **Domain-blind along its axis of variation?** | No — it knows the specific business steps | **Yes** — it knows *bars→signals*, but not *which* indicators |

A `SignalService` that hard-codes EMA-then-RSI-then-breakout fails all three: adding a strategy edits the service (fails #1/extensibility), backtest must copy it (fails #2/correctness), and the specific rules are welded into the type (fails #3). **The role name isn't decoration — picking "Engine" over "Service" is what forces the reusable shape that delivers both -ilities.**

> **🧠 The subtle bit that separates a real Engine from a vanity one.** The catalog warns that "an engine should stay *generic*; the moment it knows about *your* specific business rules, it's just a service in a fast car costume 🤡." Fair — so is a "Trading **Signal** Engine" cheating, since it clearly knows about *trading*? No, and the resolution is precise: **"domain-blind" is relative to the engine's axis of variation, not absolute.** A [pricing engine](../00-start-here/00-02-the-big-picture-map.md) knows about carts and money but is *policy*-blind; a rules engine knows about facts but is *rule*-blind; our signal engine knows the *shape* "bars in, decisions out" but is **indicator-blind and combine-rule-blind**. The test that matters: if you ever find yourself writing `if symbol == "AAPL"` or `if rsi > 70` **inside** the engine, you've broken the title — that logic belongs in an injected `Indicator`. Keep the specific rules *out* of the core and it's a genuine Engine.

The rest of the cast, each a one-word job:

| Component | Role name (job title) | Its one job |
| --- | --- | --- |
| `SignalEngine` | **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** | Own the fixed run-loop; stay domain-blind |
| `Indicator` (EMA, RSI…) | **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** | One interchangeable rule/algorithm |
| the evaluate loop | **[Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)** | Fix the step order; forbid reordering |
| `SymbolContext` | **[Context](../part-d-lingo-concepts/d-03-data-and-state.md#context)** / **[State](../part-c-design-patterns/c-03-behavioral.md#state)** | Hold *one* symbol's rolling window |
| `IndicatorRegistry` | **[Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry)** | Map name → indicator (composition only) |
| `DecisionPolicy` | **[Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator)** / **[Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer)** | Fold sub-signals → one decision |
| `SignalSink` | **[Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter)** / **[Observer](../part-c-design-patterns/c-03-behavioral.md#observer)** | Publish decisions; engine stays blind to consumers |
| `LiveTradingRunner`, `BacktestRunner` | **[Runner](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner)** | Pump bars into the engine; own one top layer |

The god-object we *dodged* was `SignalManager` — and the tell was the name. [`Manager` is a Part D smell](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager): the word we reach for when we haven't decided what the thing actually *does*. Naming it honestly (`Engine` + `Strategy` + `Aggregator` + `Emitter`) split one blob into five nameable jobs. **The unnameable becomes nameable — that's Lens 5 working.**

### Lens 6 — Patterns (absorb the variation)

Visit each seam from Lens 2 and ask: *which pattern absorbs this variation cleanly?* The first two seams together *build* the Engine.

**Seam A — the set of indicators varies → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) per indicator, discovered via a [Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry).** Each indicator is one interchangeable algorithm behind a one-method trait. The engine holds a `Vec<Box<dyn Indicator>>` and *folds* over it — it never names a concrete indicator. Adding "MACD divergence" = **add a struct, register it, done**; the engine and every other indicator are untouched. That's the #1 -ility satisfied *structurally*.

**Seam B — the evaluate order must NOT vary → [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) skeleton.** The engine's `on_bar` *is* the template method: `update → evaluate → aggregate → emit`, a fixed sequence the caller cannot reorder. Callers fill the *steps* (which indicators, which combine rule, which sink); the engine owns the *order and control flow* (warmup gating, short-circuits). And here's the equation the catalog gives us: **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) = [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) (Seam A) + [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) (Seam B).** Seam A gives it the pluggability; Seam B gives it the reusable spine. Combine them and the role name is *forced*.

**Seam C — each symbol needs isolated rolling state → a per-symbol [Context](../part-d-lingo-concepts/d-03-data-and-state.md#context) (with [State](../part-c-design-patterns/c-03-behavioral.md#state)-machine indicators where needed).** The engine keeps a `HashMap<Symbol, SymbolContext>`; each `SymbolContext` is a ring buffer of that symbol's recent bars. Indicators receive `&SymbolContext` and read it — they cannot see any *other* symbol's context, so AAPL can't contaminate MSFT *by construction*. That's the #2 -ility, enforced by the data model rather than by discipline.

**Seam D — sub-signals must combine into one decision → an [Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) / [Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer)… that is *itself* a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy).** The combine rule ("weighted vote today, unanimous-or-veto tomorrow") is *also* an axis of change, so we don't hard-code the fold — we inject a `DecisionPolicy`. It reduces `&[SubSignal]` to one `Decision`. Two patterns stacked on one seam: an Aggregator by *role*, a Strategy by *pluggability*.

**Seam E — decisions must reach many consumers → [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) / [Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter).** The engine emits each `Decision` to a `SignalSink` and is utterly blind to who listens. Live → a broker-routing sink; backtest → a results-recording sink; research → a JSON sink; a dashboard → a [signal](../part-d-lingo-concepts/d-06-events-and-reactive.md#signal) sink. Decoupling the engine from consumers is what lets *the same engine* serve *every* layer.

**Seam F — the driver varies (live vs backtest) → NOT a pattern *inside* the engine.** This is the important non-move. The variation here is *who pumps the bars in and who consumes the decisions out* — and that's the **caller's** job, resolved by the ports at Seams C/E, not by any machinery inside the core. The engine exposes exactly one entry point (`on_bar`) and the caller drives it. **That restraint is the whole payoff:** because the driver lives *outside*, swapping live for backtest changes *zero* lines of the engine.

### Lens 7 — Forces Check (did it hold? what did we over-build?)

Pressure-test against the two -ilities, then aggressively **cut** speculative machinery ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

- **Extensibility ✅** — new indicator = one new `Indicator` impl + one registration line. New combine rule = one new `DecisionPolicy`. New consumer = one new `SignalSink`. Every growth vector is an *addition*; the core is closed to modification, open to extension.
- **Correctness ✅** — per-symbol `Context` isolation makes cross-contamination unrepresentable; the fixed [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) skeleton means indicators always see ordered history (no lookahead); and — the headline — **there is exactly ONE engine implementation, so live and backtest cannot disagree.** The extensibility force and the correctness force are satisfied by *the same structural decision* (a single reusable core). That convergence is the sign the design is right.

> **🥊 Registry vs Dependency Injection — the rejected-alternative that matters most here.** It's tempting to make `IndicatorRegistry` a **global mutable singleton** that indicators self-register into at startup, and have the engine *pull* from it. Convenient — and a testability landmine: global mutable state means test order matters, two engine instances fight over one registry, and the engine's real dependencies become invisible (hidden [connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md) of the worst kind). We reject the global-pull model. Instead the **Registry lives only at the composition root** — it's a *lookup table used once* to translate config strings into `Box<dyn Indicator>` — and the built `Vec` is then **injected** into the engine via its constructor ([DI](../part-c-design-patterns/c-01-creational.md#dependency-injection)). The engine depends on *the set it was handed*, not on a global. Registry for *discovery at the edge*; DI for *the engine's actual dependency*. Best of both, smell of neither.

**🧹 What we deliberately did NOT build (yet):**

- **Incremental indicator state (a running EMA/RSI carried across bars).** Our indicators recompute from the `SymbolContext` window each bar — simpler, obviously-correct, and trivially stateless (a pure function of the window can't leak state). Incremental accumulators are a *performance* optimization that adds per-indicator mutable state and its attendant reset/warmup bugs. We defer it until profiling on real symbol counts demands it — [correctness before performance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni). When we do add it, it slots behind the *same* `Indicator` trait, so the engine never notices.
- **Premature over-abstraction of indicators.** No `IndicatorLifecycle` with `onInit`/`onWarmup`/`onReset`/`onTeardown` hooks, no indicator dependency graph, no per-indicator threading. The brief needs *one* varying method (`evaluate`); a one-method trait is the honest seam. Speculative hooks are [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) weight that makes every new indicator harder, not easier — the opposite of the #1 -ility.
- **A strategy DSL / [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter).** Configuring indicators from a scripting language is a real thing *rules engines* grow into — but our strategies are code we compile and test. Defer until non-engineers must author strategies at runtime.
- **A distributed / multi-node engine and persistent cross-restart state.** We're one process per feed; a `HashMap` of contexts in memory is plenty. Sharding by symbol across nodes and snapshotting state to survive restarts are real patterns for a *bigger* problem than the brief describes.

That last cluster is the discipline: **an Engine earns its keep by staying small and generic.** Every speculative hook you bolt on is a step back toward the God-engine the catalog warns about.

---

## The design that fell out

Every box traces to a lens. That traceability *is* the deliverable — and the fan-in shape is the "reusable core across layers" argument made visible.

```text
   live-trading layer            backtest layer             research layer
   ┌──────────────────┐         ┌───────────────────┐      ┌────────────────┐
   │ LiveTradingRunner│         │ BacktestRunner    │      │ ResearchRunner │
   │  + BrokerSink    │         │  + ResultsSink    │      │  + JsonSink    │   (Runners · L5)
   └────────┬─────────┘         └────────┬──────────┘      └───────┬────────┘
            │ on_bar()                   │ on_bar()                │ on_bar()
            └───────────────┬────────────┴────────────┬───────────┘
                            ▼        the SAME core     ▼
              ┌──────────────────────────────────────────────────────┐
        🏎️    │  SignalEngine   (DOMAIN core · Engine · L5)           │
              │  Template-Method skeleton (L6-B):                     │
              │     update ─▶ evaluate ─▶ aggregate ─▶ emit           │
              │   ├─ Vec<dyn Indicator>   Strategy (L6-A)             │
              │   │     built via Registry, INJECTED (L7)             │
              │   ├─ HashMap<Symbol,SymbolContext>  State/Context (L6-C)│
              │   ├─ DecisionPolicy   Aggregator/Reducer (L6-D)       │
              │   └─ SignalSink   Emitter/Observer (L6-E)             │
              └───────────────────────▲──────────────────────────────┘
                                      │ feeds bars
              ┌───────────────────────┴──────────────────────────────┐
              │  Market-Data Ingestion Pipeline (e-03)                │  ← two combos compose
              └───────────────────────────────────────────────────────┘
```

| Component | Pattern / role | Produced by | Catalog link |
| --- | --- | --- | --- |
| `SignalEngine` | Engine (= Strategy + Template Method) | L1 machine/defs split → L5 → L6-A+B | [d-01 #engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) |
| `Indicator` impls | Strategy | L2 indicator axis → L6-A | [c-03 #strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) |
| `on_bar` loop | Template Method | L2 stable-skeleton row → L6-B | [c-03 #template-method](../part-c-design-patterns/c-03-behavioral.md#template-method) |
| `SymbolContext` | Context / State | L2 per-symbol state → L6-C | [d-03 #context](../part-d-lingo-concepts/d-03-data-and-state.md#context) · [c-03 #state](../part-c-design-patterns/c-03-behavioral.md#state) |
| `IndicatorRegistry` | Registry (edge only) | L5 lookup + L7 DI tradeoff | [d-03 #registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) |
| `DecisionPolicy` | Aggregator / Reducer (+ Strategy) | L2 combine axis → L6-D | [d-04 #aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) |
| `SignalSink` | Emitter / Observer | L2 sink axis → L6-E | [d-06 #emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter) · [c-03 #observer](../part-c-design-patterns/c-03-behavioral.md#observer) |
| `LiveTradingRunner` / `BacktestRunner` | Runner | L2 driver axis → L5 | [d-01 #runner](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner) |
| upstream `Bar` stream | Pipeline (composed in) | Lens 3 input floor | [e-03 pipeline case](e-03-case-market-data-ingestion-pipeline.md) |

---

## The code

We'll show the **four seams that carry the combination** — the Strategy indicators, the per-symbol Context, the Engine's Template-Method skeleton, and (the whole point) the *same engine driven by two callers*. Rust leads because trait objects make the Strategy/Engine grain crisp; a compact C# rendering follows to show the shape is language-agnostic. (All timestamps are US Eastern — the market's timezone — never bare or UTC.)

### Seam A + C — indicators as Strategies over a per-symbol Context

**What you're looking at:** the value-language from Lens 1, the per-symbol rolling [Context](../part-d-lingo-concepts/d-03-data-and-state.md#context) (Seam C), and the one-method `Indicator` [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) trait (Seam A) with two concrete rules. Note the indicators are **pure functions of the context** — they hold no cross-bar state of their own, so they physically *cannot* leak one symbol's data into another.

```rust
use std::collections::VecDeque;
use chrono::DateTime;
use chrono_tz::Tz; // market time is US Eastern — see the project's timezone rule

pub type Symbol = String;

#[derive(Clone, Copy)]
pub struct Bar {
    pub ts: DateTime<Tz>, // bar close time, ET
    pub open: f64,
    pub high: f64,
    pub low: f64,
    pub close: f64,
    pub volume: f64,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Direction { Buy, Sell, Hold }

/// One indicator's vote: a direction plus how strongly it believes it (0.0..=1.0).
#[derive(Clone, Copy)]
pub struct SubSignal {
    pub direction: Direction,
    pub confidence: f64,
}

/// The combined output the engine emits per bar.
pub struct Decision {
    pub symbol: Symbol,
    pub ts: DateTime<Tz>,
    pub direction: Direction,
    pub score: f64,                 // signed conviction, negative = sell-side
    pub reasons: Vec<&'static str>, // which indicators drove it (auditability)
}

/// Seam C — ONE symbol's rolling state. The engine owns one per symbol; indicators only ever
/// receive a shared reference, so AAPL's window is unreachable from MSFT's evaluation.
pub struct SymbolContext {
    pub symbol: Symbol,
    window: VecDeque<Bar>,
    capacity: usize,
}

impl SymbolContext {
    pub fn new(symbol: Symbol, capacity: usize) -> Self {
        Self { symbol, window: VecDeque::with_capacity(capacity), capacity }
    }

    fn push(&mut self, bar: Bar) {
        if self.window.len() == self.capacity {
            self.window.pop_front(); // ring-buffer: drop the oldest bar
        }
        self.window.push_back(bar);
    }

    pub fn len(&self) -> usize { self.window.len() }
    pub fn closes(&self) -> impl Iterator<Item = f64> + '_ { self.window.iter().map(|b| b.close) }
}

/// Seam A — the axis "the set of rules varies" becomes this one-method Strategy trait.
/// `Send + Sync` so the same set can be shared across the live async runtime and a threaded backtest.
pub trait Indicator: Send + Sync {
    fn name(&self) -> &'static str;
    fn warmup(&self) -> usize; // bars required before this indicator is allowed to speak
    fn evaluate(&self, ctx: &SymbolContext) -> SubSignal;
}

/// Concrete Strategy #1 — fast/slow EMA crossover.
pub struct EmaCrossover { pub fast: usize, pub slow: usize }

impl Indicator for EmaCrossover {
    fn name(&self) -> &'static str { "ema_crossover" }
    fn warmup(&self) -> usize { self.slow }

    fn evaluate(&self, ctx: &SymbolContext) -> SubSignal {
        let closes: Vec<f64> = ctx.closes().collect();
        let (fast, slow) = (ema(&closes, self.fast), ema(&closes, self.slow));
        let spread = (fast - slow) / slow; // relative gap; sign = which way we've crossed
        let confidence = (spread.abs() * 50.0).min(1.0);
        let direction = if spread > 0.0 { Direction::Buy }
                        else if spread < 0.0 { Direction::Sell }
                        else { Direction::Hold };
        SubSignal { direction, confidence }
    }
}

/// Concrete Strategy #2 — RSI mean-reversion thresholds.
pub struct RsiThreshold { pub period: usize, pub oversold: f64, pub overbought: f64 }

impl Indicator for RsiThreshold {
    fn name(&self) -> &'static str { "rsi_threshold" }
    fn warmup(&self) -> usize { self.period + 1 }

    fn evaluate(&self, ctx: &SymbolContext) -> SubSignal {
        let closes: Vec<f64> = ctx.closes().collect();
        let rsi = rsi(&closes, self.period);
        if rsi <= self.oversold {
            SubSignal { direction: Direction::Buy, confidence: (self.oversold - rsi) / self.oversold }
        } else if rsi >= self.overbought {
            SubSignal { direction: Direction::Sell, confidence: (rsi - self.overbought) / (100.0 - self.overbought) }
        } else {
            SubSignal { direction: Direction::Hold, confidence: 0.0 }
        }
    }
}

// Small, honest math helpers. Recomputed from the window each bar (see Lens 7: correctness before
// the incremental-state optimization).
fn ema(closes: &[f64], period: usize) -> f64 {
    let k = 2.0 / (period as f64 + 1.0);
    closes.iter().copied().fold(closes[0], |prev, price| price * k + prev * (1.0 - k))
}

fn rsi(closes: &[f64], period: usize) -> f64 {
    let (mut gains, mut losses) = (0.0, 0.0);
    for pair in closes.windows(2).rev().take(period) {
        let change = pair[1] - pair[0];
        if change >= 0.0 { gains += change } else { losses -= change }
    }
    if losses == 0.0 { return 100.0; }
    let rs = (gains / period as f64) / (losses / period as f64);
    100.0 - 100.0 / (1.0 + rs)
}
```

Adding "MACD divergence" is now *visible*: it's a new struct implementing `Indicator`, and **nothing else in this file changes.** That's the #1 -ility living in the type system.

### Seam D + E — the combine rule (Aggregator-that-is-a-Strategy) and the emit seam

**What you're looking at:** the [Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) that folds many sub-signals into one decision (and is itself injected, because the combine rule varies — Seam D), plus the [Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter)/[Observer](../part-c-design-patterns/c-03-behavioral.md#observer) port the engine publishes through without knowing who listens (Seam E).

```rust
/// Seam D — reduce many sub-signals to one decision. Injected, because "how we combine" is an axis of change.
pub trait DecisionPolicy: Send + Sync {
    fn combine(&self, symbol: &Symbol, ts: DateTime<Tz>, subs: &[(&'static str, SubSignal)]) -> Decision;
}

/// A confidence-weighted vote: each Buy adds +confidence, each Sell subtracts it; thresholds gate the call.
pub struct WeightedVote { pub buy_threshold: f64, pub sell_threshold: f64 }

impl DecisionPolicy for WeightedVote {
    fn combine(&self, symbol: &Symbol, ts: DateTime<Tz>, subs: &[(&'static str, SubSignal)]) -> Decision {
        let mut score = 0.0;
        let mut reasons = Vec::new();
        for (name, s) in subs {
            match s.direction {
                Direction::Buy  => { score += s.confidence; reasons.push(*name); }
                Direction::Sell => { score -= s.confidence; reasons.push(*name); }
                Direction::Hold => {}
            }
        }
        let direction = if score >= self.buy_threshold { Direction::Buy }
                        else if score <= -self.sell_threshold { Direction::Sell }
                        else { Direction::Hold };
        Decision { symbol: symbol.clone(), ts, direction, score, reasons }
    }
}

/// Seam E — the engine emits here and is BLIND to the concrete consumer. Same engine → any sink.
pub trait SignalSink: Send + Sync {
    fn on_signal(&self, decision: &Decision);
}
```

### Seam B — the Engine core: a Template-Method skeleton over injected definitions

**What you're looking at:** the star. The `SignalEngine` owns the four-step [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) skeleton and the per-symbol state; every varying piece (`indicators`, `policy`, `sink`) was **handed in** at construction. Read `on_bar` top-to-bottom: it contains **zero** references to any concrete indicator, any concrete sink, or the word "AAPL." That domain-blindness is what earns the name [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).

```rust
use std::collections::HashMap;

pub struct SignalEngine {
    indicators: Vec<Box<dyn Indicator>>, // injected definitions — the volatile part (Seam A)
    policy: Box<dyn DecisionPolicy>,     // injected combine rule (Seam D)
    sink: Box<dyn SignalSink>,           // injected emit seam (Seam E)
    contexts: HashMap<Symbol, SymbolContext>, // per-symbol state the engine OWNS (Seam C)
    window_capacity: usize,
}

impl SignalEngine {
    pub fn new(
        indicators: Vec<Box<dyn Indicator>>,
        policy: Box<dyn DecisionPolicy>,
        sink: Box<dyn SignalSink>,
        window_capacity: usize,
    ) -> Self {
        Self { indicators, policy, sink, contexts: HashMap::new(), window_capacity }
    }

    /// The ONE entry point a caller pumps — and the fixed skeleton (Template Method).
    /// The four steps and their order are the engine's job; callers can never reorder them.
    pub fn on_bar(&mut self, symbol: Symbol, bar: Bar) {
        // 1. UPDATE this symbol's rolling state (create its context on first sighting).
        let cap = self.window_capacity;
        let ctx = self.contexts
            .entry(symbol.clone())
            .or_insert_with(|| SymbolContext::new(symbol.clone(), cap));
        ctx.push(bar);

        // 2. EVALUATE each indicator (Strategy) against THIS symbol's state; the engine owns
        //    the control flow (warmup gating), the strategies own the math.
        let mut subs: Vec<(&'static str, SubSignal)> = Vec::with_capacity(self.indicators.len());
        for indicator in &self.indicators {
            if ctx.len() < indicator.warmup() { continue; } // not enough history yet — skip, don't guess
            subs.push((indicator.name(), indicator.evaluate(ctx)));
        }
        if subs.is_empty() { return; } // still warming up across the board

        // 3. AGGREGATE the sub-signals into one decision (Aggregator/Reducer).
        let decision = self.policy.combine(&symbol, bar.ts, &subs);

        // 4. EMIT downstream (Observer/Emitter) — blind to who consumes it.
        self.sink.on_signal(&decision);
    }
}
```

### The payoff — the SAME engine, driven by two callers

**What you're looking at:** the argument the entire case is built to make. Two [Runners](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner) — one live, one backtest — construct the **identical** engine (same indicators, same policy, same window) and differ *only* in the driver that pumps bars and the [sink](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter) that consumes decisions. Both feed the engine through the exact same `on_bar` call. Because there is *one* implementation of the math, backtest cannot drift from live — the #2 -ility, delivered by the reusable core rather than by hoping two copies stay in sync.

```rust
/// Build the strategy set from config — the Registry is used HERE, at the composition root only,
/// to turn config strings into boxed strategies. The engine is then handed the built Vec (DI).
fn build_indicators(cfg: &Config, registry: &IndicatorRegistry) -> Vec<Box<dyn Indicator>> {
    cfg.enabled_indicators.iter().map(|spec| registry.make(spec)).collect()
}

/// CALLER 1 — LIVE. Bars stream from the websocket feed; decisions route to the broker.
pub async fn run_live(cfg: &Config, registry: &IndicatorRegistry, mut feed: AlpacaLiveFeed, broker: Broker) {
    let mut engine = SignalEngine::new(
        build_indicators(cfg, registry),          // ← same indicators
        Box::new(WeightedVote { buy_threshold: 0.6, sell_threshold: 0.6 }), // ← same policy
        Box::new(BrokerRouterSink::new(broker)),  // ← DIFFERENT sink (live routes to broker)
        cfg.window_capacity,
    );
    while let Some((symbol, bar)) = feed.next_bar().await {
        engine.on_bar(symbol, bar);               // ← IDENTICAL call
    }
}

/// CALLER 2 — BACKTEST. Bars replay from history (deterministic order); decisions record to a file.
pub fn run_backtest(cfg: &Config, registry: &IndicatorRegistry, history: Vec<(Symbol, Bar)>, out: &Path) {
    let mut engine = SignalEngine::new(
        build_indicators(cfg, registry),          // ← same indicators
        Box::new(WeightedVote { buy_threshold: 0.6, sell_threshold: 0.6 }), // ← same policy
        Box::new(ResultsRecorderSink::new(out)),  // ← DIFFERENT sink (backtest records to file)
        cfg.window_capacity,
    );
    for (symbol, bar) in history {                 // the replay ordering IS the e-03 pipeline's output
        engine.on_bar(symbol, bar);               // ← IDENTICAL call
    }
}
```

Trace the reuse story: the two functions differ in *four* tokens — the driver (`feed` vs `history`), the loop (`while`/`await` vs `for`), the sink, and nothing else. The `SignalEngine`, every `Indicator`, the `DecisionPolicy`, and the `on_bar` skeleton are **byte-for-byte the same code**. *That* is a reusable core across layers, and it's why the backtest is trustworthy. 🏆 (Bonus: a `ResearchRunner` with a `JsonSink` is a third caller you can add without touching a thing.)

### The same skeleton in C#

**What you're looking at:** the identical role structure in C# — `IIndicator` Strategy, the injected set, the fixed `OnBar` template method — proving the *combination* is language-agnostic; only the vtable mechanism (`dyn Trait` vs `interface`) differs.

```csharp
public interface IIndicator                       // Strategy (c-03 #strategy)
{
    string Name { get; }
    int Warmup { get; }
    SubSignal Evaluate(SymbolContext ctx);
}

public interface IDecisionPolicy                  // Aggregator/Reducer (d-04)
{
    Decision Combine(string symbol, DateTimeOffset ts, IReadOnlyList<(string, SubSignal)> subs);
}

public interface ISignalSink                      // Emitter/Observer (d-06 / c-03)
{
    void OnSignal(in Decision decision);
}

public sealed class SignalEngine                  // Engine (d-01 #engine) = Strategy + Template Method
{
    private readonly IReadOnlyList<IIndicator> _indicators; // injected definitions
    private readonly IDecisionPolicy _policy;               // injected combine rule
    private readonly ISignalSink _sink;                     // injected emit seam
    private readonly Dictionary<string, SymbolContext> _contexts = new();
    private readonly int _capacity;

    public SignalEngine(IReadOnlyList<IIndicator> indicators, IDecisionPolicy policy, ISignalSink sink, int capacity)
        => (_indicators, _policy, _sink, _capacity) = (indicators, policy, sink, capacity);

    // The fixed skeleton — same four steps, same forbidden reordering.
    public void OnBar(string symbol, in Bar bar)
    {
        if (!_contexts.TryGetValue(symbol, out var ctx))
            _contexts[symbol] = ctx = new SymbolContext(symbol, _capacity);
        ctx.Push(bar);                                              // 1. update

        var subs = new List<(string, SubSignal)>(_indicators.Count);
        foreach (var ind in _indicators)                           // 2. evaluate
            if (ctx.Length >= ind.Warmup)
                subs.Add((ind.Name, ind.Evaluate(ctx)));
        if (subs.Count == 0) return;

        var decision = _policy.Combine(symbol, bar.Ts, subs);      // 3. aggregate
        _sink.OnSignal(in decision);                               // 4. emit
    }
}
```

Same trail, same five job-titles, same domain-blind core. **The role structure is portable; the language is a detail.**

---

## The trail

Read this table as *the reasoning replayed backwards* — every component points at the lens/force that summoned it.

| Component / Pattern | The lens / force that produced it | Why it's there |
| --- | --- | --- |
| `SignalEngine` **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** | L1 machine-vs-definitions split → L5 (why Engine not Service); both -ilities | A reusable, domain-blind core reused across every top layer |
| `Indicator` **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** | L2 "set of rules varies" → L6-A; #1 -ility | New indicator = add a class, edit nothing |
| `on_bar` **[Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)** | L2 "skeleton is stable" (red row) → L6-B; #2 -ility | Fixed step order ⇒ live and backtest can't diverge |
| `SymbolContext` **[Context](../part-d-lingo-concepts/d-03-data-and-state.md#context)** / **[State](../part-c-design-patterns/c-03-behavioral.md#state)** | L2 per-symbol state → L6-C; #2 -ility | One symbol can't contaminate another, by construction |
| `IndicatorRegistry` **[Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry)** | L5 lookup + L7 Registry-vs-DI | Config strings → strategies *at the edge*; engine gets DI |
| `DecisionPolicy` **[Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator)/[Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer)** | L2 combine axis → L6-D | Fold sub-signals → one decision; the fold is swappable |
| `SignalSink` **[Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter)/[Observer](../part-c-design-patterns/c-03-behavioral.md#observer)** | L2 sink axis → L6-E | Engine blind to consumers ⇒ same engine serves all layers |
| `LiveTradingRunner` / `BacktestRunner` **[Runner](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner)** | L2 driver axis → L5 | Drive the engine from live vs history — the reuse payoff |
| upstream `Bar` stream **[Pipeline](e-03-case-market-data-ingestion-pipeline.md)** | L3 input floor | The e-03 combo *composes* as this engine's input source |

**🧹 Deliberately NOT built (from Lens 7):** incremental indicator accumulators, an `IndicatorLifecycle` hook zoo, a strategy DSL/[Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter), a distributed multi-node engine, and cross-restart state persistence. Each is a real pattern for a *bigger* problem than the brief describes — and an Engine stays valuable precisely by staying **small and generic**. **Restraint is what keeps it an Engine instead of a God-object.**

---

## Takeaways

- 🏎️ **An Engine is a *role*, not a suffix.** You earn the name by having a **stable mechanism** (the fixed [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) skeleton) that runs **injected definitions** (the [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) indicators) and is **reused unchanged across many top layers**. Fail any of the three and you have a plain [Service](../part-c-design-patterns/c-05-enterprise-patterns.md#service-layer) (or worse, a [`Manager`](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager)) wearing a fast-car costume.
- 🧬 **The pattern-DNA equation is the whole trick: [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) = [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method).** Lens 2 hands you a *volatile* axis (the rules → Strategy) and a *stable* axis (the loop → Template Method); Lens 5 gives the combination a job title. Reproduce *that* derivation and you don't need to memorize "Engine."
- 🛡️ **"Domain-blind" is relative to the axis of variation.** A signal engine may know "bars in, decisions out" and still be a true Engine — as long as *which* indicators and *which* combine rule stay **outside** the core. The instant `if rsi > 70` appears inside `on_bar`, the title is void.
- ♻️ **The reuse-across-layers payoff is *also* your correctness guarantee.** Because live and backtest drive the *same* engine, they *cannot* compute differently — the #1 -ility (extensibility via one reusable core) and the #2 -ility (correctness via no drift) are delivered by the **same** structural decision. When two forces collapse into one mechanism, you've found the right shape.
- 🧹 **Lens 7 keeps the Engine an Engine.** Defer incremental state, lifecycle hooks, DSLs, and distribution until a force demands them; prefer [DI of the built strategy set over a global Registry](../part-c-design-patterns/c-01-creational.md#dependency-injection). A small generic core is the *point*, not a limitation.
- 🧭 And the mantra, one more time: **the takeaway isn't the code — it's the trail.** Every box in the design map points back at the lens that produced it. The [pipeline (e-03)](e-03-case-market-data-ingestion-pipeline.md) feeds this Engine, which emits to the [notification service (e-05)](e-05-case-notification-service.md) — combinations composing into a system, each traceable to first principles.

---

[← Prev: Case: Market-Data Ingestion Pipeline](e-03-case-market-data-ingestion-pipeline.md) · **E · Combinations → Case: Trading Signal Engine** · [Next: Case: Notification Service →](e-05-case-notification-service.md)
