---
title: "Case: Real-Time Event-Streaming Analytics"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-08"
summary: "Reason from 'turn a firehose of telemetry events into live rollups' to an EIP routing-and-aggregation topology on a single streaming (Kappa) path — every box traceable to the lens that produced it."
---

[← Prev: The Playbook](e-07-the-playbook.md) · **E · Combinations → Case: Real-Time Event-Streaming Analytics** · [Next: Case: Multi-Region API Platform →](e-09-case-multi-region-api-platform.md)

# 📡 Case: Real-Time Event-Streaming Analytics

You've finished [the playbook](e-07-the-playbook.md): the [7-lens method](../00-start-here/00-03-the-decomposition-method.md), five worked builds ([e-01](e-01-case-url-shortener.md) → [e-05](e-05-case-notification-service.md)), and the smell catalog ([e-06](e-06-anti-patterns-and-smells.md)). So why three more? Because the method is a muscle, and these last three cases are a **coda** — extra reps on harder shapes that stress the reference-grade catalog. No new method here. Just the same seven lenses walked over gnarlier terrain. 💪

This one teaches the **Enterprise Integration Patterns** shape 🛰️: a firehose of telemetry events pours in from many producers, each event a *different type* — page-views, purchases, errors, heartbeats. Your job is to **route** each by type, **split** batched envelopes into items, **enrich** them, **filter** the junk, **aggregate** them into time windows, and **publish** live rollups to dashboards and a data lake — all while poison messages and slow sinks try to take you down. The star roles — [**Router**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router), [**Aggregator**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator), a [**Dead Letter Channel**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) — are going to fall out of the lenses on their own. Our job is to *watch it happen*.

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

To keep the retry honest we pick **one** primary language: **C#**, because enterprise messaging is its native tongue and [`System.Threading.Channels`](../part-c-design-patterns/c-13-functional-and-reactive.md#backpressure) gives us a bounded, backpressured stream out of the box — the exact vocabulary this domain speaks. (One tiny Rust cameo proves the shape isn't C#-only.)

## The brief

> Ingest a firehose of telemetry/clickstream **events** from many producers — each event a different **type** (page-view, purchase, error, heartbeat), sometimes arriving in batched envelopes. For each: **route by type**, **split** the batch, **enrich** (geo/user lookup), **filter** invalid or duplicate events, **aggregate** into time **windows**, and **publish** rollups to live dashboards *and* a data lake. Survive **poison messages** and **slow or absent consumers** without stalling ingest.

Ranked **-ilities** (the two that decide every tie-break):

1. **Throughput / scalability** 🚀 — millions of events/minute; a slow sink must *never* stall ingestion.
2. **Resilience** 🛡️ — poison messages get quarantined; one bad event *type* can't sink the rest.

(Distant third: **aggregation correctness** — bounded, late-tolerant windows. We honor it, but ties break toward the top two.)

## Walking the lenses

### Lens 1 — Capabilities & Language

The verbs fall out first: **ingest**, **route**, **split**, **enrich**, **filter**, **dedup**, **aggregate**, **window**, **publish**. The nouns become our ubiquitous language:

- **Event** — one un-trusted fact from a producer, tagged with an **EventType** (page-view, purchase, error, heartbeat).
- **EventEnvelope** — a *batch* of events that arrives as one message (many producers ship in bursts).
- **Window** — a bounded slice of time (e.g. one tumbling minute) that events fold into.
- **Rollup** — the **one** house model we publish: an aggregated result for a `(window, key)`.
- **Producer** / **Consumer (Sink)** — the outside sources and the destinations (dashboards, data lake, dead-letter).

**Alternative considered & rejected:** let each producer's raw shape *be* the model — pass the producer's JSON straight down to the aggregator and sinks. Tempting (zero translation!), but it detonates -ility #2 and the correctness goal: every sink now couples to every producer's quirks, and one producer renaming a field becomes a system-wide outage. We insist on a [**Canonical Data Model**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#canonical-data-model) — a normalized `Event` — with a [**Normalizer**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer) at the edge. That single decision plants a seam we cash in at Lens 6.

### Lens 2 — Axes of Change (the money lens 💰)

What varies **independently**? Each axis is a candidate **seam**:

- **Axis A — the set of event types** and their handling. New type next quarter (`checkout-abandoned`), tweaked schema next week. *Real, high-churn.* → seam for a **type router**.
- **Axis B — the set of processing steps.** Today: enrich → filter → dedup. Tomorrow: add sampling, add PII-scrub. *Real.* → seam for an add/remove-steps **pipeline**.
- **Axis C — the set of consumers/sinks.** Dashboards today; data lake + an anomaly detector next sprint. *Real.* → seam for **fan-out**.
- **Axis D — delivery topology & historical reprocessing** (durable replay, a batch "truth" layer over months of data). *Speculative today.* → **defer** (this becomes the Lens 7 headliner).

**Alternative considered & rejected:** collapse it all into one fixed `switch (evt.Type) { … }` that enriches, filters, and aggregates inline per branch. It's the fastest thing to type — but Axis B is *real* churn, so a fixed per-branch body means editing (and re-testing) the hot core every time the analytics team asks for a new step, and duplicating that step across every `case`. We separate the three *real* axes (A/B/C) from the *speculative* one (D) and defer D on purpose.

### Lens 3 — Layers & the Dependency Rule

Three levels of abstraction, dependencies pointing **inward**:

- **Domain (innermost):** `Event`, `EventType`, `Window`, `Rollup`, and their **invariants** (a window has a start/duration; a rollup is non-negative counts), plus the ports `IMessageProcessor` and `ISink`. Depends on *nothing* — no `Channels`, no broker SDK, no HTTP client.
- **Application:** the routing table and the windowing *policy* — orchestration, no I/O.
- **Infrastructure (outermost):** broker/producer clients, the geo/user lookup services, and the concrete sinks (dashboard socket, data-lake writer, dead-letter store). Depends **inward** through the ports.

**Alternative considered & rejected:** a "smart" `Event` that enriches itself — `evt.EnrichWithGeo()` reaching out to a geo-IP service from inside the domain type. Convenient, and utterly wrong: the domain would depend outward on an HTTP client, and you could never unit-test windowing without a live lookup service. Lookups are I/O; they belong in infra, behind the `IMessageProcessor`/lookup port.

### Lens 4 — Slices / Modules

Cluster capabilities into **vertical** slices, not just horizontal layers:

- `ingest/` — producer/broker adapters + the **Splitter** that cracks envelopes into events.
- `route/` — the content-based router and its type→pipeline table.
- `enrich/` — the processors (enricher, filter, dedup).
- `aggregate/` — the windower + its accumulator.
- `publish/` — fan-out to sinks + the dead-letter path.

Slicing per-concern matters for -ility #2: `enrich/` is its own district 🏘️, so a bug (or a crash) while enriching purchases can't reach the aggregator's window state.

**Alternative considered & rejected:** one flat `StreamProcessor` god-module holding route + split + enrich + aggregate + publish. Zero isolation — and it quietly kills the [**Dead Letter Channel**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) quarantine we'll want at Lens 6, because a throw anywhere shares one blast radius with everything else.

### Lens 5 — Responsibilities & Role Names

Give every component a job title. If you can't name its one job, it's doing too much:

- [**Router**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) — picks a pipeline by `EventType`. One decision, nothing else.
- [**Splitter**](../part-d-lingo-concepts/d-16-distribution-and-routing.md#splitter) — one envelope in, many events out.
- [**Enricher / Filter / Dedup**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor) — each a single-verb [**Processor**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#processor).
- [**Aggregator**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator) — a *Windower* built over an [**Accumulator**](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md#accumulator); folds events into a `Rollup`.
- **Publisher** — fans rollups to sinks.
- **Dead-Letter quarantine** — parks poison so the belt keeps moving.
- [**Wire Tap**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#wire-tap) — a non-intrusive audit copy for observability (feeds a [**Tracer**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#tracer) / [**Recorder**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#recorder)).

**Alternative considered & rejected:** a single `EventManager` that routes, splits, enriches, aggregates, *and* publishes. You literally cannot state its one job — the surest smell that it's six components in a trench coat. Split it; each name above earns its keep.

### Lens 6 — Patterns at each seam

Now we shop the [EIP catalog](../part-c-design-patterns/c-10-enterprise-integration-patterns.md) for each seam the earlier lenses exposed:

- **Seam A (types vary)** → a [**Content-Based Router**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#content-based-router), made a [**Dynamic Router**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dynamic-router) because the type→pipeline table is editable at runtime. Role: [**Router**](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router).
- **Batched envelopes** → a [**Splitter**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#splitter) at ingest.
- **Seam B (steps vary)** → a pipeline of [**Content Enricher**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#content-enricher) + [**Message Filter**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#message-filter) + [**Idempotent Receiver**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) (the de-dup that makes at-least-once safe).
- **Windowed rollups** → an [**Aggregator**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#aggregator) over a bounded [**Accumulator**](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md#accumulator) / [**Ring Buffer**](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md#ring-buffer).
- **Seam C (sinks vary)** → [**Fan-Out and Fan-In**](../part-d-lingo-concepts/d-16-distribution-and-routing.md#fan-out-and-fan-in) with [**Pub-Sub**](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) semantics; the stream itself is an [**Observable / Reactive Stream**](../part-c-design-patterns/c-13-functional-and-reactive.md#observable-and-reactive-streams) with [**Backpressure**](../part-c-design-patterns/c-13-functional-and-reactive.md#backpressure).
- **Poison handling** → a [**Dead Letter Channel**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel); an audit copy via [**Wire Tap**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#wire-tap).
- **The whole shape** = [**Kappa Architecture**](../part-a-layering/a-05-more-architectural-styles.md#kappa-architecture) — one streaming path, no parallel batch layer.

**Alternative considered & rejected:** wire fan-out as a synchronous in-process loop — the publisher calls `sink.Write(rollup)` on each sink in turn. This *destroys* -ility #1: the instant the data-lake sink blocks on a slow flush, the aggregate loop blocks with it, and backpressure floods all the way to ingest. A bounded channel *per sink* (Fan-Out) gives isolation — a slow sink sheds or drops its *own* buffer while the fast dashboard keeps flying.

### Lens 7 — Forces Check (YAGNI 🔪 + did we deliver the top two?)

Pressure-test the structure and **collapse speculative over-engineering** ([DRY/KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

**The headliner call: one [Kappa](../part-a-layering/a-05-more-architectural-styles.md#kappa-architecture) streaming path vs a full [Lambda architecture](../part-a-layering/a-05-more-architectural-styles.md#lambda-architecture) (parallel batch + speed layers) on day one.** Lambda is *the* reflex for "analytics on a stream." But list what its batch layer actually buys us today: durable replay and a re-computable historical "truth" table — i.e. it solves **Axis D**, the axis we explicitly deferred. In exchange it doubles the codebase (two aggregation paths that must stay bit-for-bit in sync) and doubles the ops. Against a live-rollup dashboard, a single Kappa path delivers throughput *and* resilience from *one* codebase. So we choose the simpler thing — and we keep the reprocessing seam behind the `ISink`/source port so a future batch layer is a [Strangler-Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) addition, not a rewrite. That's YAGNI with an escape hatch. We also skip a schema registry, an exactly-once transactional broker, and a custom windowing DSL — an [Idempotent Receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) over at-least-once delivery and one tumbling-window policy cover today's need.

**God-component check:** none — the `Router` only routes; each processor has one verb; the `WindowAggregator` only folds. ✅

**Did the structure deliver the top-2 -ilities?**

- **Throughput/scalability:** a bounded [Channel](../part-c-design-patterns/c-13-functional-and-reactive.md#backpressure) applies backpressure instead of unbounded memory growth; no locks on the event path; per-sink buffers so a slow sink sheds *locally* rather than stalling ingest. ✅
- **Resilience:** poison is caught and routed to the Dead Letter Channel, so one bad event never crashes the belt; the Idempotent Receiver makes retries safe; and because each type has its own pipeline, a broken `purchase` enricher can't sink `page-view`. ✅

We loop lenses 3–6 once more mentally, find nothing to split or add, and stop. Structure settled.

## The design that fell out

| Component (role) | Pattern(s) inside | Born at lens | Catalog link |
|---|---|---|---|
| **`Event` / `Rollup`** (house model) | Canonical Data Model + Normalizer | L1 | [canonical-data-model](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#canonical-data-model) · [normalizer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer) |
| **Router** | Content-Based + Dynamic Router | L2·A, L6 | [content-based-router](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#content-based-router) · [dynamic-router](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dynamic-router) · [router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) |
| **Splitter** | Splitter | L1, L6 | [splitter (EIP)](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#splitter) · [splitter (role)](../part-d-lingo-concepts/d-16-distribution-and-routing.md#splitter) |
| **Processor pipeline** (Enricher/Filter/Dedup) | Content Enricher + Message Filter + Idempotent Receiver | L2·B, L5, L6 | [content-enricher](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#content-enricher) · [message-filter](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#message-filter) · [idempotent-receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) |
| **WindowAggregator** (Windower) | Aggregator over Accumulator/Ring Buffer | L2, L5, L6 | [aggregator](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#aggregator) · [accumulator](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md#accumulator) · [ring-buffer](../part-d-lingo-concepts/d-10-collection-buffering-and-structure.md#ring-buffer) |
| **Publisher + sinks** (fan-out) | Fan-Out and Fan-In + Pub-Sub | L2·C, L6 | [fan-out-and-fan-in](../part-d-lingo-concepts/d-16-distribution-and-routing.md#fan-out-and-fan-in) · [pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) |
| **Bounded Channel** (the stream) | Reactive Stream + Backpressure | L6 | [observable-and-reactive-streams](../part-c-design-patterns/c-13-functional-and-reactive.md#observable-and-reactive-streams) · [backpressure](../part-c-design-patterns/c-13-functional-and-reactive.md#backpressure) |
| **Dead-Letter + Wire Tap** | Dead Letter Channel + Wire Tap → Tracer/Recorder | L6, L7 | [dead-letter-channel](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) · [wire-tap](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#wire-tap) · [recorder](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#recorder) |

ASCII of the topology 🏭 — one streaming path, branch at the router, fan out at the end:

```
 producers (many types)        the single streaming path (Kappa)          sinks (fan-out)
 ┌───────────────┐  Splitter    ┌──────────────────────────────────────┐   ┌──────────────┐
 │ page-view     ├─► batch →     │  Content-Based Router (by EventType) │─► │ Dashboards   │
 │ purchase      ├─►  items ───► │    → Enrich → Filter → Dedup         │─► │ Data Lake    │
 │ error         ├─►             │    → Window Aggregator → Rollup      │─► │ Wire Tap →   │
 │ heartbeat     ├─►             │                                      │   │   Recorder   │
 └───────────────┘               └─────────────────┬────────────────────┘   └──────────────┘
   bounded channel ◄─ backpressure                 ▼  poison → Dead Letter Channel
```

## The code

Three seams — the parts where the *combination* lives. Everything else is glue.

**Seam 1 — the Content-Based Router + processor pipeline over a bounded `Channel<Event>`.** This is the branch point (Lens 2·A) and the belt (Lens 2·B). The dictionary *is* the router; the ordered `IMessageProcessor` list *is* the pipeline; the bounded channel is where backpressure physically lives.

```csharp
using System.Threading.Channels;

// PORT (domain-owned): one processor does exactly one transformation.
// null == intentionally filtered out; a throw == poison (Seam 3 handles it).
public interface IMessageProcessor
{
    string Name { get; }
    ValueTask<Event?> ProcessAsync(Event evt, CancellationToken ct);
}

// Content-Based Router: pick a pipeline by EventType. The dict is swappable => Dynamic Router.
public sealed class Router
{
    private readonly IReadOnlyDictionary<EventType, IReadOnlyList<IMessageProcessor>> _routes;
    private readonly ISink _deadLetter;

    public Router(IReadOnlyDictionary<EventType, IReadOnlyList<IMessageProcessor>> routes, ISink deadLetter)
        => (_routes, _deadLetter) = (routes, deadLetter);

    // Drain the backpressured stream; route each event by type; run its ordered pipeline.
    public async Task RunAsync(ChannelReader<Event> input, ChannelWriter<Event> enriched, CancellationToken ct)
    {
        await foreach (var evt in input.ReadAllAsync(ct))
        {
            if (!_routes.TryGetValue(evt.Type, out var pipeline))
            {
                await _deadLetter.PublishAsync(evt, ct);   // unknown type: quarantine, never crash
                continue;
            }
            Event? current = evt;
            foreach (var step in pipeline)                 // Axis B: add/remove steps freely
            {
                current = await step.ProcessAsync(current!, ct);
                if (current is null) break;                // a Message Filter said "drop"
            }
            if (current is not null)
                await enriched.WriteAsync(current, ct);    // .WriteAsync awaits => backpressure
        }
    }
}
```

A concrete step is tiny and testable in isolation — no broker, no socket, pure domain:

```csharp
// A Content Enricher: augment the event via a geo lookup. One job; the lookup is a PORT.
public sealed class GeoEnricher : IMessageProcessor
{
    private readonly IGeoLookup _geo;
    public string Name => "geo-enricher";
    public GeoEnricher(IGeoLookup geo) => _geo = geo;

    public async ValueTask<Event?> ProcessAsync(Event evt, CancellationToken ct)
    {
        var region = await _geo.RegionForAsync(evt.SourceIp, ct);
        return evt with { Region = region };   // Event is an immutable record
    }
}
```

> 🦀 **The shape isn't C#-only.** In Rust the same routed belt is a `HashMap` of pipelines over a bounded `tokio::sync::mpsc`:
> ```rust
> match routes.get(&evt.kind) {
>     Some(pipeline) => run(pipeline, evt).await,   // same Content-Based Router
>     None => dead_letter.send(evt).await,          // same quarantine
> }
> ```
> Different syntax, identical trail: a type-keyed map picks the pipeline; the bounded channel is the backpressure point.

**Seam 2 — the Windowed Aggregator.** A tumbling-time-window [Aggregator](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#aggregator) backed by a **bounded** accumulator (Lens 5 + Lens 6). It emits a `Rollup` when a window closes, drops late events, and refuses to grow its state without limit — bounded memory is how -ility #1 survives a firehose.

```csharp
// Tumbling-window Aggregator over a BOUNDED accumulator: one Rollup per (window, key) on close.
public sealed class WindowAggregator
{
    private readonly TimeSpan _window;
    private readonly int _maxKeys;                        // bounded state: never grow past this
    private readonly Dictionary<WindowKey, Accumulator> _open = new();

    public WindowAggregator(TimeSpan window, int maxKeys) => (_window, _maxKeys) = (window, maxKeys);

    public async Task RunAsync(ChannelReader<Event> input, ChannelWriter<Rollup> rollups, CancellationToken ct)
    {
        await foreach (var evt in input.ReadAllAsync(ct))
        {
            var start = Floor(evt.Timestamp, _window);
            var now   = Floor(DateTimeOffset.UtcNow, _window);
            if (start < now) continue;                    // LATE event: its window closed — drop it

            var key = new WindowKey(start, evt.Type);
            if (!_open.TryGetValue(key, out var acc))
            {
                if (_open.Count >= _maxKeys) continue;     // shed rather than OOM under a burst
                _open[key] = acc = new Accumulator(start, _window);
            }
            acc.Add(evt);

            foreach (var closed in ClosedKeys(now))        // any elapsed window: emit + evict
                if (_open.Remove(closed, out var done))
                    await rollups.WriteAsync(done.ToRollup(), ct);
        }
    }
}
```

**Seam 3 — the resilience wrap.** A [Decorator](../part-c-design-patterns/c-02-structural.md#decorator): the *same* `IMessageProcessor` shape on the outside, a [Dead Letter Channel](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) + an [Idempotent Receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) on the inside (Lens 6 + Lens 7). Poison is quarantined instead of crashing the belt; a bounded seen-set makes at-least-once retries safe without unbounded memory.

```csharp
// DECORATOR: same port outside; poison-catch + de-dup inside. Wraps ANY processor transparently.
public sealed class ResilientProcessor : IMessageProcessor
{
    private readonly IMessageProcessor _inner;
    private readonly ISink _deadLetter;
    private readonly BoundedSeenSet _seen;                // idempotency, with a hard size cap

    public string Name => _inner.Name;
    public ResilientProcessor(IMessageProcessor inner, ISink deadLetter, int capacity)
        => (_inner, _deadLetter, _seen) = (inner, deadLetter, new BoundedSeenSet(capacity));

    public async ValueTask<Event?> ProcessAsync(Event evt, CancellationToken ct)
    {
        if (!_seen.Add(evt.MessageId))                    // Idempotent Receiver: seen before => swallow
            return null;
        try
        {
            return await _inner.ProcessAsync(evt, ct);
        }
        catch (Exception ex) when (ex is not OperationCanceledException)
        {
            await _deadLetter.PublishAsync(evt.WithError(ex), ct);  // Dead Letter Channel: quarantine
            return null;                                  // poison never propagates downstream
        }
    }
}
```

**How the three seams snap together** — the composition root, where the stream is assembled:

```csharp
// THE backpressure points: bounded streams. FullMode.Wait = producers block, never OOM.
var opts     = new BoundedChannelOptions(100_000) { FullMode = BoundedChannelFullMode.Wait };
var ingest   = Channel.CreateBounded<Event>(opts);
var enriched = Channel.CreateBounded<Event>(opts);
var rollups  = Channel.CreateBounded<Rollup>(10_000);

// Per-type pipelines — Axis B lives here; each step wrapped in the resilience decorator.
IReadOnlyList<IMessageProcessor> Wrap(params IMessageProcessor[] steps) =>
    steps.Select(s => new ResilientProcessor(s, deadLetter, capacity: 1_000_000)).ToArray();

var routes = new Dictionary<EventType, IReadOnlyList<IMessageProcessor>>
{
    [EventType.PageView] = Wrap(new GeoEnricher(geo), new InvalidFilter()),
    [EventType.Purchase] = Wrap(new GeoEnricher(geo), new UserEnricher(users), new InvalidFilter()),
    [EventType.Error]    = Wrap(new InvalidFilter()),
};

_ = new Router(routes, deadLetter).RunAsync(ingest.Reader, enriched.Writer, ct);
_ = new WindowAggregator(TimeSpan.FromMinutes(1), maxKeys: 500_000).RunAsync(enriched.Reader, rollups.Writer, ct);

// Fan-Out: each sink owns a bounded buffer, so one slow sink sheds ITS queue — not the pipeline's.
var fans = sinks.Select(s => s.StartBuffered(capacity: 10_000)).ToArray();   // dashboards, data lake, wire-tap
await foreach (var rollup in rollups.Reader.ReadAllAsync(ct))
    foreach (var fan in fans)
        fan.TryWrite(rollup);   // non-blocking: a full (slow) sink drops locally, never stalls ingest
```

## The trail

Every box, traced back to the lens that produced it:

| Component / Pattern | Produced by | Why it exists |
|---|---|---|
| Canonical `Event` / `Rollup` | Lens 1 (language) | reject "producer shape = domain"; sinks must not couple to producers |
| **Splitter** | Lens 1 + Lens 6 | batched envelopes must become individual events before routing |
| **Router** (content-based/dynamic) | Lens 2·A → Lens 6 | event types vary independently; add a type = add a table entry |
| **Processor pipeline** (enrich/filter/dedup) | Lens 2·B → Lens 5/6 | steps vary; add/remove without touching the router or aggregator |
| **WindowAggregator** | Lens 2 + Lens 5/6 | correctness -ility: bounded, late-tolerant windows fold into rollups |
| **Bounded Channel** (the stream) | Lens 6 | -ility #1: backpressure + isolation instead of a synchronous stall |
| **Fan-Out + Pub-Sub** sinks | Lens 2·C → Lens 6 | consumers vary; a slow sink sheds its own buffer, never ingest |
| **Dead Letter + Idempotent Receiver** | Lens 6 + Lens 7 | -ility #2: poison quarantined, retries de-duped, one bad type isolated |
| Single **Kappa** path (not Lambda) | **Lens 7 (YAGNI)** | one streaming codebase wins on ops + latency; batch layer deferred behind the port |

**What we deliberately did NOT build (yet)** 🔪 — Lens 7's discipline:

- **No [Lambda](../part-a-layering/a-05-more-architectural-styles.md#lambda-architecture) batch layer / reprocessing pipeline.** Deferred until Axis D (durable replay, historical re-compute) is *real*. The `ISink`/source port keeps that a [Strangler-Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) addition.
- **No schema registry.** A [Canonical Data Model](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#canonical-data-model) plus a normalize-at-the-edge gate covers a handful of event types.
- **No exactly-once transactional broker.** An [Idempotent Receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) over at-least-once delivery is far cheaper and enough.
- **No custom windowing DSL / [event-sourced](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) log.** One tumbling-window policy with bounded state; a general engine solves a problem we don't have.

## Takeaways

- 📡 **The Router and Aggregator fall out of the lenses — you don't reach for them first.** Lens 2 exposes "types vary" and "steps vary"; Lens 5 names the roles; Lens 6 picks the EIP patterns. The topology is the *conclusion*, not the premise.
- 🧬 **A [Canonical Data Model](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#canonical-data-model) is the highest-leverage seam** — it's the difference between "add a producer = one Normalizer" and "add a producer = every sink breaks."
- 🔌 **Backpressure is a design decision, not an afterthought.** A bounded [Channel](../part-c-design-patterns/c-13-functional-and-reactive.md#backpressure) with per-sink buffers is what protects -ility #1; it belongs in Lens 6, on purpose.
- 🛡️ **Resilience is structural, not a `try/catch` sprinkled later.** The [Dead Letter Channel](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) + [Idempotent Receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) is a *role* the lenses named — poison and retries are handled by design.
- 🔪 **The bravest line is the one you *didn't* write.** Picking a single [Kappa](../part-a-layering/a-05-more-architectural-styles.md#kappa-architecture) path over [Lambda](../part-a-layering/a-05-more-architectural-styles.md#lambda-architecture) on day one is [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) with an escape hatch (the port) — and it beats speculative dual-path infrastructure every time.

Run the same [7-lens method](../00-start-here/00-03-the-decomposition-method.md) on *your* firehose and the trail will look different — but it will still be a trail, and that's the whole point.

[← Prev: The Playbook](e-07-the-playbook.md) · **E · Combinations → Case: Real-Time Event-Streaming Analytics** · [Next: Case: Multi-Region API Platform →](e-09-case-multi-region-api-platform.md)
