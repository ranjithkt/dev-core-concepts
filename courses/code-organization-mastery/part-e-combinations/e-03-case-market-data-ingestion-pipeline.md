---
title: "Case: Market-Data Ingestion Pipeline"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-03"
summary: "Reason your way from 'ingest live ticks from many feeds' to a backpressured stage pipeline — every box traceable to the lens that produced it."
---

[← Prev: Case: Order Checkout](e-02-case-order-checkout.md) · **E · Combinations → Case: Market-Data Ingestion Pipeline** · [Next: Case: Trading Signal Engine →](e-04-case-trading-signal-engine.md)

# 🌊 Case: Market-Data Ingestion Pipeline

Order Checkout ([e-02](e-02-case-order-checkout.md)) was a **transaction** — a few requests, correctness above all. This case flips the pressure axis. Now the data never stops: ticks and bars pour in from several feeds, each in its own dialect, and your job is to normalize, validate, persist, and fan them out to consumers **faster than they arrive** — while a feed randomly drops mid-burst at 3:59 PM. 📈

This is the flagship **conveyor-belt** shape of our software city 🏙️: a data item rides down a belt, each worker station does one thing to it, and the belt itself pushes back when a station falls behind. The star role — [**Pipeline**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) — is going to fall out of the lenses almost on its own. Our job is to *watch it happen* and be able to redo the reasoning on our own firehose problem.

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md), and to keep the retry honest we pick **one** primary language: **Rust** with `tokio`, because async tasks + channels are exactly the vocabulary this domain speaks. (One tiny C# cameo proves the shape isn't Rust-only.)

## The brief

> Ingest live market data — **ticks and bars** — from **multiple feeds**, each with its own wire format. For every item: **normalize** it into one house model, **validate** it, **persist** it, and **fan it out** to any number of consumers (a strategy engine, a recorder, a live dashboard). Survive feed **drops** and **bursts** without falling over or blocking the fast path.

Ranked **-ilities** (the two that decide every tie-break):

1. **Throughput / latency** 🚀 — thousands of items/second on the hot path; a slow consumer must never stall ingestion.
2. **Resilience** 🛡️ — a feed can drop, flap, or firehose; one bad feed must not take down the others.

(Distant third: **correctness of normalization** — one house model, no feed quirks leaking downstream. We'll honor it, but ties break toward the top two.)

## Walking the lenses

### Lens 1 — Capabilities & Language

The verbs almost list themselves: **connect**, **decode**, **normalize**, **validate**, **persist**, **publish**, **subscribe**. The nouns become our ubiquitous language:

- **Feed** — a source of raw wire messages (Alpaca WebSocket JSON, an IEX binary stream, a CSV replay for backtests).
- **RawFrame** — one un-trusted message in a feed's *own* dialect.
- **MarketDataItem** — the **one** house model everything downstream speaks (`Tick` or `Bar`, a symbol, a price, a timestamp).
- **Consumer** — anything that wants the normalized stream.

**Alternative considered & rejected:** let each feed's format *be* the domain model — pass Alpaca's raw JSON straight through, and let consumers parse what they need. Tempting (zero translation code!) but it fails -ility #3 and poisons #2: every consumer now couples to every feed's quirks, and a feed changing a field name becomes a system-wide breakage. We insist on a single house model. That decision alone plants a seam we'll cash in at Lens 6.

### Lens 2 — Axes of Change (the money lens 💰)

What varies **independently**? Each axis is a candidate **seam**:

- **Axis A — the set of feeds and their wire formats.** New feed next quarter, format tweak next week. *Real, high-churn.* → seam for a per-feed translator.
- **Axis B — the set of processing steps.** Today: normalize → validate. Tomorrow: add dedup, add enrichment, add a rate sampler. *Real.* → seam for an add/remove-stages spine.
- **Axis C — the set of consumers.** Strategy engine today, dashboard + recorder next sprint. *Real.* → seam for fan-out.
- **Axis D — deployment topology / replay** (multi-machine, event-sourced history). *Speculative today.* → **defer** (this becomes the Lens 7 headliner).

**Alternative considered & rejected:** hard-code the processing steps as one fixed function `normalize_then_validate(item)`. It's the fastest thing to type — but Axis B is *real* churn, and a fixed chain means editing (and re-testing) the core every time the desk asks for a new step. The stage seam costs one trait; it pays for itself the first time a step is inserted. We separate the three *real* axes (A/B/C) from the *speculative* one (D) and defer D deliberately.

### Lens 3 — Layers & the Dependency Rule

Three levels of abstraction, dependencies pointing **inward** (see [the Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)):

- **Domain (innermost):** `MarketDataItem`, `Tick`, `Bar`, the price/symbol value types and their **invariants**, plus the `Stage` port. Depends on *nothing* — no `tokio`, no `serde`, no sockets.
- **Application:** the **Pipeline** assembly and the fan-out policy — orchestration, no I/O.
- **Infrastructure (outermost):** feed clients (WebSocket/HTTP), the store/journal, the concrete channel wiring. Depends **inward** through ports (`Stage`, `FeedAdapter`, `Sink`).

**Alternative considered & rejected:** a "smart" domain type that opens its own socket and pulls its own bytes (`MarketDataItem::from_alpaca_ws()`). Convenient, and utterly wrong: the domain would depend outward on a networking crate, and you could never unit-test normalization without a live feed. Sockets belong in infra, behind a port.

### Lens 4 — Slices / Modules

Cluster capabilities into **vertical** slices, not just horizontal layers:

- `ingest/` — feed adapters (one submodule per feed: `alpaca`, `iex`, `replay`).
- `normalize/` — the stages.
- `distribute/` — the fan-out.
- `persist/` — the store/journal.
- `pipeline/` — the thin composition module that snaps the spine together.

Slicing per-feed inside `ingest/` matters for -ility #2: each feed is its own district 🏘️, so a change (or a crash) in `alpaca` is contained.

**Alternative considered & rejected:** one flat `marketdata.rs` god-module holding decode + normalize + persist + fan-out. Zero isolation — and it quietly kills the **[Bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead)** we'll want at Lens 6, because everything shares one blast radius.

### Lens 5 — Responsibilities & Role Names

Give every component a job title. If you can't, it's doing too much:

- [**Pipeline**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) — orchestrates the ordered stages. The spine.
- [**Normalizer**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer) · [**Validator**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) · [**Filter**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter) — each a single-job stage (all are flavors of [**Processor**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor)).
- [**Gateway**](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) / **Adapter** — one per feed, the outside-world doorway.
- [**Channel**](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) — the conveyor belt; its ends are a [**Sink/Source**](../part-d-lingo-concepts/d-06-events-and-reactive.md#sink-source).
- [**Store / Journal**](../part-d-lingo-concepts/d-03-data-and-state.md#store) — the append-only write path.
- [**Supervisor**](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) — restarts a feed task that dies (mention).

**Alternative considered & rejected:** a single `MarketDataManager` that connects, decodes, normalizes, persists, *and* fans out. You literally cannot name its one job — the surest smell that it's five components in a trench coat. Split it; each name above earns its keep.

### Lens 6 — Patterns at each seam

Now we shop the [pattern catalog](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) for each seam Lens 2 exposed:

- **Seam A (feeds vary)** → [**Adapter**](../part-c-design-patterns/c-02-structural.md#adapter) + [**Anti-Corruption Layer**](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer), role-named [**Gateway**](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway). Each feed's alien shape stops at its own doorstep.
- **Seam B (steps vary)** → [**Pipeline**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) / pipes-and-filters, where each stage is a link in a [**Chain of Responsibility**](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). Add/remove stages without touching the others.
- **Seam C (consumers vary)** → [**Producer-Consumer**](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) over [**Channels**](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel), with a broadcast for [**Pub-Sub**](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) fan-out.
- **Resilience forces** → [**Retry & Backoff**](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) + [**Circuit Breaker**](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + [**Bulkhead**](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) (one task per feed), with a [**Timeout**](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) on connects (mention).

**Alternative considered & rejected:** wire fan-out as a synchronous in-process [**Observer**](../part-c-design-patterns/c-03-behavioral.md#observer) — the pipeline calls `consumer.on_item(x)` directly. This *destroys* -ility #1: the moment the dashboard consumer blocks on a slow render, the ingest loop blocks with it. A bounded channel per consumer gives **backpressure** and isolation — a slow consumer only slows (or sheds) its *own* buffer.

### Lens 7 — Forces Check (YAGNI 🔪 + did we deliver the top two?)

Pressure-test the structure and **collapse speculative over-engineering** ([DRY/KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

**The headliner call: a bounded `tokio` channel vs standing up full Kafka + [event-sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) on day one.** Kafka is *the* reflex for "streaming data." But list what it actually buys us today: durable replayable logs and cross-machine distribution — i.e. it solves **Axis D**, the axis we explicitly deferred. Against a single-node ingester with a handful of feeds, Kafka adds a broker to operate, a serialization hop each way, and network latency on the hot path — a tax on -ility #1 to solve a problem we don't have. An in-process **bounded mpsc + broadcast** delivers throughput, latency, *and* backpressure with ~zero ops. So we choose the simpler thing — and we hide it behind the `Sink`/`Source` port so a future Kafka swap is a [Strangler-Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) migration, not a rewrite. That's YAGNI with an escape hatch.

**God-component check:** none — `Pipeline` only orchestrates; every stage has one verb. ✅

**Did the structure deliver the top-2 -ilities?**

- **Throughput/latency:** async tasks, no locks on the item path, `Arc`-cheap clones for fan-out, and a bounded buffer that applies backpressure instead of unbounded memory growth. ✅
- **Resilience:** one bulkheaded task per feed + retry/backoff + circuit breaker + a supervisor restart, and under a burst the bounded channel sheds/blocks locally rather than OOM-ing the process. ✅

We loop lenses 3–6 once more mentally, find nothing to split or add, and stop. Structure settled.

## The design that fell out

| Component (role) | Pattern(s) inside | Born at lens | Catalog link |
|---|---|---|---|
| **FeedAdapter / Gateway** | Adapter + Anti-Corruption Layer | L2·A, L6 | [adapter](../part-c-design-patterns/c-02-structural.md#adapter) · [acl](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) · [gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) |
| **Pipeline** | Pipes-and-filters / Chain of Responsibility | L2·B, L5, L6 | [pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) · [cor](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) |
| **Normalizer / Validator / Filter** (Processors) | one-job stages | L1, L5 | [normalizer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer) · [validator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#validator) · [filter](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter) |
| **Channel + broadcast** (Sink/Source) | Producer-Consumer + Pub-Sub | L2·C, L6 | [producer-consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) · [channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) · [sink-source](../part-d-lingo-concepts/d-06-events-and-reactive.md#sink-source) |
| **Resilient\<Feed\>** (Supervisor) | Decorator wrapping Retry/Backoff + Circuit Breaker + Bulkhead | L6, L7 | [retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) · [breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) · [bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) |
| **Store / Journal** | append-only write path (a consumer) | L1, L5 | [store](../part-d-lingo-concepts/d-03-data-and-state.md#store) · [journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal) |

ASCII of the belt 🏭:

```
 feeds (each = own wire format)          the belt (backpressure)          consumers
 ┌───────────────┐   Adapter+ACL    ┌──────────────────────────┐   broadcast   ┌────────────┐
 │ Alpaca (JSON) ├─►Resilient┐      │  bounded mpsc<Item>       │  ┌──────────► │ Strategy   │
 ├───────────────┤          ├─────► │   → Normalizer            │  │            ├────────────┤
 │ IEX (binary)  ├─►Resilient┤      │   → Validator   Pipeline  ├──┼──────────► │ Recorder   │
 ├───────────────┤          │       │   → Dedup                 │  │  (Sink/    ├────────────┤
 │ CSV replay    ├─►Resilient┘      │  → broadcast<Item>        │  └──────────► │ Dashboard  │
 └───────────────┘  (bulkheaded)    └──────────────────────────┘   Source)     └────────────┘
```

## The code

Three seams — the parts where the *combination* lives. Everything else is glue.

**Seam 1 — the `Stage` port + the `Pipeline` running over a bounded channel.** This is the spine (Lens 2·B + Lens 6). Each stage is one link in the chain; the bounded `mpsc` is where backpressure physically lives; the `broadcast` sender is the pub/sub fan-out.

```rust
use std::sync::Arc;
use async_trait::async_trait;
use tokio::sync::{broadcast, mpsc};
use tracing::warn;

/// PORT (domain-owned). A stage does exactly one transformation.
/// `Ok(None)` = intentionally filtered out; `Err` = this item is junk, drop it.
#[async_trait]
pub trait Stage: Send + Sync {
    async fn process(&self, item: MarketDataItem)
        -> Result<Option<MarketDataItem>, StageError>;
    fn name(&self) -> &'static str;
}

pub struct Pipeline {
    stages: Vec<Arc<dyn Stage>>, // order = the chain; add/remove freely (Axis B)
}

impl Pipeline {
    /// Drain the backpressured input, run every stage in order,
    /// and fan the survivors out on the broadcast (each consumer has its own buffer).
    pub async fn run(
        self,
        mut input: mpsc::Receiver<MarketDataItem>,
        output: broadcast::Sender<MarketDataItem>,
    ) {
        while let Some(mut item) = input.recv().await {
            let mut survived = true;
            for stage in &self.stages {
                match stage.process(item).await {
                    Ok(Some(next)) => item = next,           // hand off down the belt
                    Ok(None) => { survived = false; break; } // a Filter said "drop"
                    Err(e) => {                               // junk in -> junk quarantined here
                        warn!(stage = stage.name(), error = %e, "stage error; dropping item");
                        survived = false;
                        break;
                    }
                }
            }
            if survived {
                // Errs only when zero subscribers are live — harmless for a firehose.
                let _ = output.send(item);
            }
        }
    }
}
```

A concrete stage is tiny and testable in isolation — no feed, no socket, pure domain:

```rust
/// A Validator stage: reject prices outside a sane band (fat-finger / bad ticks).
pub struct Validator { band: PriceBand }

#[async_trait]
impl Stage for Validator {
    fn name(&self) -> &'static str { "validator" }
    async fn process(&self, item: MarketDataItem)
        -> Result<Option<MarketDataItem>, StageError> {
        match item.payload {
            Payload::Tick { price, .. } if !self.band.contains(price) =>
                Err(StageError::OutOfBand(price)),   // quarantined, never reaches consumers
            _ => Ok(Some(item)),
        }
    }
}
```

> 🌍 **The shape isn't Rust-only.** In C#, the same Producer-Consumer belt is `System.Threading.Channels`:
> ```csharp
> var belt = Channel.CreateBounded<MarketDataItem>(10_000); // backpressure, same idea
> await foreach (var item in belt.Reader.ReadAllAsync()) { /* run stages */ }
> ```
> Different syntax, identical trail: a bounded channel is the conveyor; the stages are the workers.

**Seam 2 — a feed Adapter with its Anti-Corruption Layer.** This absorbs Axis A. Alpaca's JSON shape lives *only* in this file; the `translate` fn is the ACL gate — anything untrustworthy becomes an `Err` here, never downstream.

```rust
use serde::Deserialize;
use tokio_stream::StreamExt;

/// PORT: a feed yields a stream of *domain* items into the pipeline's input.
#[async_trait]
pub trait FeedAdapter: Send + Sync {
    fn feed_id(&self) -> FeedId;
    async fn stream(&self, out: mpsc::Sender<MarketDataItem>) -> Result<(), FeedError>;
}

/// Alpaca's alien wire shape — deliberately private to this module.
#[derive(Deserialize)]
struct AlpacaTrade {
    #[serde(rename = "S")] symbol: String,
    #[serde(rename = "p")] price: f64,
    #[serde(rename = "s")] size: u64,
    #[serde(rename = "t")] ts: String, // RFC3339
}

pub struct AlpacaAdapter { client: WsClient }

impl AlpacaAdapter {
    /// THE ANTI-CORRUPTION LAYER: alien JSON -> our ubiquitous language.
    /// Every quirk of Alpaca's format is neutralized right here.
    fn translate(raw: AlpacaTrade) -> Result<MarketDataItem, TranslateError> {
        Ok(MarketDataItem {
            symbol: Symbol::parse(&raw.symbol)?,
            feed: FeedId::Alpaca,
            payload: Payload::Tick {
                price: Price::new(raw.price).ok_or(TranslateError::BadPrice)?,
                size: raw.size,
            },
            ts: parse_ts(&raw.ts)?,
        })
    }
}

#[async_trait]
impl FeedAdapter for AlpacaAdapter {
    fn feed_id(&self) -> FeedId { FeedId::Alpaca }
    async fn stream(&self, out: mpsc::Sender<MarketDataItem>) -> Result<(), FeedError> {
        let mut frames = self.client.connect().await?; // raw bytes off the wire
        while let Some(frame) = frames.next().await {
            let raw: AlpacaTrade = serde_json::from_slice(&frame?)?; // still alien
            match Self::translate(raw) {                             // ACL boundary
                Ok(item) => out.send(item).await               // .await here = backpressure!
                    .map_err(|_| FeedError::PipelineClosed)?,
                Err(e) => warn!(error = %e, "un-translatable frame quarantined"),
            }
        }
        Ok(())
    }
}
```

**Seam 3 — the resilience wrap.** A [Decorator](../part-c-design-patterns/c-02-structural.md#decorator): same `FeedAdapter` shape on the outside, retry/backoff + circuit-breaker on the inside (Lens 6 + Lens 7). Because each wrapped feed runs on its own task, the **Bulkhead** comes for free — a tripped breaker on one feed can't stall the others.

```rust
use tokio::time::sleep;

/// Wraps ANY feed with retry+backoff+circuit-breaker. Same port -> transparent to callers.
pub struct Resilient<A: FeedAdapter> {
    inner: A,
    breaker: CircuitBreaker,
    backoff: Backoff, // exponential + jitter
}

#[async_trait]
impl<A: FeedAdapter> FeedAdapter for Resilient<A> {
    fn feed_id(&self) -> FeedId { self.inner.feed_id() }

    async fn stream(&self, out: mpsc::Sender<MarketDataItem>) -> Result<(), FeedError> {
        let mut backoff = self.backoff.reset();
        loop {
            if self.breaker.is_open() {
                sleep(self.breaker.cooldown()).await; // stop hammering a dead feed
                self.breaker.half_open();             // let one attempt probe
            }
            match self.inner.stream(out.clone()).await {
                Ok(()) => return Ok(()),                     // feed closed cleanly
                Err(e) if e.is_fatal() => return Err(e),     // auth error: don't retry
                Err(e) => {
                    self.breaker.record_failure();
                    let wait = backoff.next_delay();
                    warn!(feed = ?self.feed_id(), error = %e, ?wait, "feed dropped; backing off");
                    sleep(wait).await;                        // then loop = reconnect
                }
            }
        }
    }
}
```

**How the three seams snap together** — the composition root, where the belt is assembled:

```rust
let (raw_tx, raw_rx) = mpsc::channel::<MarketDataItem>(10_000);      // THE backpressure point
let (out_tx, _keepalive) = broadcast::channel::<MarketDataItem>(10_000); // fan-out

let pipeline = Pipeline { stages: vec![
    Arc::new(Normalizer::new()),
    Arc::new(Validator::new(price_band)),
    Arc::new(Dedup::new()),               // Axis B in action: added without touching the rest
] };

for feed in resilient_feeds {              // one bulkheaded task per feed
    let tx = raw_tx.clone();
    tokio::spawn(async move { let _ = feed.stream(tx).await; });
}
drop(raw_tx);                              // pipeline finishes once every feed is gone

tokio::spawn(pipeline.run(raw_rx, out_tx.clone()));

let mut strategy_rx = out_tx.subscribe();  // consumers just subscribe — add/remove freely
let mut recorder_rx = out_tx.subscribe();  // (recorder = the Store/Journal write path)
```

## The trail

Every box, traced back to the lens that produced it:

| Component / Pattern | Produced by | Why it exists |
|---|---|---|
| One house model `MarketDataItem` | Lens 1 (language) | reject "feed format = domain"; consumers must not couple to feeds |
| **FeedAdapter + ACL** | Lens 2·A → Lens 6 | feeds & formats vary independently; alien shapes stop at the door |
| **Pipeline** of stages | Lens 2·B → Lens 5/6 | processing steps vary; add/remove without touching the core |
| **Normalizer/Validator/Filter** | Lens 1 + Lens 5 | one verb each; junk quarantined mid-belt |
| **Channel + broadcast** (Sink/Source) | Lens 2·C → Lens 6 | consumers vary; backpressure + fan-out without blocking the fast path |
| **Resilient\<Feed\>** (retry/breaker/bulkhead) | Lens 6 + Lens 7 | -ility #2: a feed drop/burst can't cascade |
| **Store / Journal** | Lens 1 + Lens 5 | persistence is just another subscriber |
| Bounded `mpsc` (not Kafka) | **Lens 7 (YAGNI)** | single-node scale wins on latency + ops; Kafka deferred behind the port |

**What we deliberately did NOT build (yet)** 🔪 — Lens 7's discipline:

- **No Kafka / message broker.** Deferred until Axis D (multi-node, durable replay) is *real*. The `Sink`/`Source` port keeps that swap a Strangler-Fig migration.
- **No [event-sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) / replay log.** Same reason — solves a problem we don't have at this scale.
- **No dynamic per-feed plugin loader, no schema registry.** Three feeds don't need a plugin framework; a `Vec<Box<dyn FeedAdapter>>` is plenty.

## Takeaways

- 🌊 **The Pipeline falls out of the lenses — you don't reach for it first.** Lens 2 exposes "steps vary" (Axis B), Lens 5 names the spine, Lens 6 picks pipes-and-filters. The pattern is the *conclusion*, not the premise.
- 🚪 **An [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [ACL](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) per feed is the single highest-leverage seam** — it's the difference between "add a feed = one new module" and "add a feed = touch everything."
- 🔌 **Backpressure is a design decision, not an afterthought.** Choosing a bounded [Channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) over synchronous callbacks is what protects -ility #1; it belongs in Lens 6, on purpose.
- 🔪 **The bravest line in the design is the one you *didn't* write.** Picking a bounded channel over Kafka on day one is Lens 7 earning its keep — [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) with an escape hatch (the port) beats speculative infrastructure every time.

Run the same [7-lens method](../00-start-here/00-03-the-decomposition-method.md) on *your* firehose and the trail will look different — but it will still be a trail, and that's the whole point.

[← Prev: Case: Order Checkout](e-02-case-order-checkout.md) · **E · Combinations → Case: Market-Data Ingestion Pipeline** · [Next: Case: Trading Signal Engine →](e-04-case-trading-signal-engine.md)
