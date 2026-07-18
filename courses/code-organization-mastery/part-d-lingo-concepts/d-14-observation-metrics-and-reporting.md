---
title: "Observation, Metrics & Reporting"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-14"
summary: "Role names for watching the system and emitting numbers, events, and reports — recorders, tracers, loggers, the metric trio, probes, watchers, and health checks — all held to one rule: observe without disturbing."
---

[← Prev: Wrapping, Indirection & Test Doubles](d-13-wrapping-indirection-and-test-doubles.md) · **D · Lingo Concepts → Observation, Metrics & Reporting** · [Next: Movement, Sync & Traversal →](d-15-movement-sync-and-traversal.md)

# 📈 Observation, Metrics & Reporting

Every city runs on instruments it barely notices: the traffic loops buried in the asphalt, the water meters on each house, the smoke detectors, the inspectors with clipboards. These roles **watch the system and emit numbers, events, and reports** — they turn "is it healthy?" into data you can chart, alert on, and argue over. The one law that binds every role in this cluster: **an observer observes; it must not change what it measures.** The moment your metrics code moves a position, or your logger mutates the request it's logging, you've caught the *Heisenberg smell* — the gauge that nudges the very needle it's reading.

**Disambiguation — telling the near-synonyms apart:**

- **Meter vs Gauge vs Counter vs Histogram** — a **Meter** measures a *rate* ("N per second"); a **Gauge** is a value that *moves both ways* (queue depth, free memory); a **Counter** *only climbs* (totals since start); a **Histogram** *buckets many samples* into a distribution (p50/p99).
- **Logger vs Tracer vs Recorder** — a **Logger** emits *discrete* text/structured events; a **Tracer** stitches events into *causal spans across one request*; a **Recorder** captures a *replayable stream* of state/events for later playback.
- **Probe vs Sensor vs Beacon** — a **Probe** *actively pokes* and asks "are you alive?"; a **Sensor** *passively waits* for a condition to appear; a **Beacon** *pushes* pings outward, expecting no reply.

## Recorder

🎯 **Capture events/state so they can be replayed or analyzed later.** Reach for it when "what happened right before the crash?" must be reconstructable after the fact. **DNA:** Memento + Observer. *Looks like:* `recorder.start()` writing to a ring buffer. **Keep it honest:** it records the timeline — it must not *alter* the events it captures. *Real-world:* Java Flight Recorder (JFR).

## Tracer

🎯 **Record causal spans that follow one request across services.** Answers "where did the 900 ms go, and in which hop?" — the distributed-tracing sense. **DNA:** Observer. *Looks like:* `tracer.start_span("db.query")`. **Keep it honest:** a span *times* work; it must not *become* the work. *Real-world:* OpenTelemetry `Tracer`.

## Profiler

🎯 **Measure where time and memory are actually spent.** Reach for it before optimizing — never guess the hot path. **DNA:** Observer (sampling/instrumenting). *Looks like:* a sampling profiler attached to a live process. **Keep it honest:** keep overhead minimal so it measures the program, not itself. *Real-world:* async-profiler, `perf`, `py-spy`.

## Logger

🎯 **Emit structured log records for humans and machines.** The workhorse: a durable, timestamped narrative of what the system did. **DNA:** Strategy (pluggable appenders/sinks). *Looks like:* `log.info!(order_id, "filled")`. **Keep it honest:** log the event — don't compute business results inside the log call. *Real-world:* SLF4J `Logger`, Rust `tracing`.

## Reporter

🎯 **Format and deliver results or telemetry to a destination.** Answers "who needs to *see* this, and in what shape?" — the last mile of observation. **DNA:** Strategy (per-format/per-sink). *Looks like:* `reporter.publish(summary)`. **Keep it honest:** it *presents* findings; it must not *produce* them. *Real-world:* test reporters, crash reporters.

## Probe

🎯 **Actively poke a component to test whether it's working.** Reach for it when you need a definitive answer back, not a passive guess. **DNA:** Strategy. *Looks like:* a liveness/readiness check hitting an endpoint. **Keep it honest:** a probe should be cheap and read-only — never write just to prove liveness. *Real-world:* Kubernetes liveness/readiness probes (see also `Health Check`).

## Sensor

🎯 **Wait for an external condition and fire when it appears.** The passive counterpart to a Probe: it blocks/polls until "the file landed" or "the hour struck." **DNA:** Observer. *Looks like:* a `FileSensor(path)` in a workflow DAG. **Keep it honest:** *sense* the condition — don't do the downstream work; hand off. *Real-world:* Airflow `Sensor`.

## Meter

🎯 **Measure the rate/throughput of events over time.** Answers "how many per second?" rather than "how many total?" **DNA:** rolling-rate accumulation. *Looks like:* `meter.mark()` → 1m/5m/15m rates. **Keep it honest:** a meter reports the rate — it isn't the thing generating the traffic. *Real-world:* Dropwizard / Micrometer `Meter`.

## Gauge

🎯 **Report a single value that can move up or down right now.** Reach for it for "current temperature": queue depth, in-flight requests, free memory. **DNA:** a sampled reading. *Looks like:* `gauge.set(pool.active())`. **Keep it honest:** a gauge *reads* a value — its callback must have no side effects. *Real-world:* Prometheus `Gauge` (see the metric trio under `Histogram`).

## Counter

🎯 **Monotonically count occurrences — only ever up.** Answers "how many total since start?" (requests, errors, bytes). **DNA:** atomic increment. *Looks like:* `errors_total.inc()`. **Keep it honest:** never decrement or reset on read — rates are derived by the backend, not by you. *Real-world:* Prometheus `Counter` (see the metric trio under `Histogram`).

## Histogram

🎯 **Bucket many observations into a distribution.** Answers "what's the p99 latency?" — the shape, not just the average. **DNA:** bucketed accumulation. This is the cluster's flagship: the three shapes of a measurement side by side — Counter (climbs), Gauge (moves both ways), Histogram (spreads).

```rust
// The three shapes of a measurement (a Prometheus-style metrics facade).
requests_total.inc();                // Counter   — only ever climbs
in_flight.set(pool.active() as f64); // Gauge     — moves up and down
latency.observe(elapsed_secs);       // Histogram — drops a sample into a bucket

// At scrape time the backend reads; the app only ever writes measurements:
let served = requests_total.get();   // cumulative count
let now    = in_flight.get();        // point-in-time value
let p99    = latency.quantile(0.99); // shape of the distribution
```

**Keep it honest:** choose buckets up front and bound your labels — a metric must not allocate unboundedly. *Real-world:* Prometheus `Histogram`.

## Beacon

🎯 **Emit lightweight telemetry pings outward, fire-and-forget.** Reach for it for "I'm here / this happened" signals where no reply is expected. **DNA:** one-way emit. *Looks like:* a 1×1 web beacon or a periodic telemetry ping. **Keep it honest:** keep it tiny and non-blocking — a beacon must not stall the caller. *Real-world:* web beacons, telemetry beacons.

## Auditor

🎯 **Record an immutable trail of who did what, when.** Answers the compliance question "prove what changed" — append-only by design. **DNA:** Observer → append-only log. *Looks like:* `@CreatedBy` / `@LastModifiedBy` audit rows. **Keep it honest:** the trail must be tamper-evident; observing an action must never edit it. *Real-world:* Spring Data auditing, audit logs.

## Instrument

🎯 **Inject measurement points into existing code.** The verb-y role: to *instrument* a method so it emits timings/counts without rewriting its logic. **DNA:** Decorator / Interceptor. *Looks like:* a `@Timed` annotation or a wrapping span. **Keep it honest:** instrumentation *observes* the call — it must not change its result or its timing semantics. *Real-world:* Micrometer / APM auto-instrumentation.

## Tracker

🎯 **Follow occurrences of an entity or event over time.** Answers "how is this thing progressing / how often does X happen?" — accumulating a history. **DNA:** Observer. *Looks like:* `tracker.track("signup", props)`. **Keep it honest:** a tracker watches and tallies; it isn't the source of truth for the entity it follows. *Real-world:* issue trackers, analytics event trackers.

## Watcher

🎯 **Observe a resource and react to changes in it.** Reach for it for "tell me when this file/key/object changes" — a live subscription, not a poll-and-diff loop. **DNA:** Observer. *Looks like:* `fs.watch(dir, cb)` or a Kubernetes `watch` stream. **Keep it honest:** a watcher *notices and notifies* — reconciliation and failure-*acting* belong downstream (a Controller/Supervisor). **See:** [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) · [lifecycle & supervision](d-05-lifecycle-and-supervision.md). *Real-world:* `fs.watch`, K8s `watch`, Elasticsearch Watcher.

## Health Check

🎯 **Report a component's overall up/degraded/down status.** The endpoint an orchestrator or load balancer hits to decide "route to me or not." **DNA:** Strategy (per-dependency checks) → aggregate; worst status wins.

```rust
enum Health { Healthy, Degraded(String), Down(String) }

// A health check OBSERVES a dependency — read-only, cheap, no repair.
fn check_db(db: &Db) -> Health {
    match db.ping() {                       // lightweight round-trip, no writes
        Ok(ms) if ms < 50 => Health::Healthy,
        Ok(_)             => Health::Degraded("slow".into()),
        Err(e)            => Health::Down(e.to_string()),
    }
}
// Aggregate every check, then serve the roll-up at /healthz for monitors.
```

**Keep it honest:** a health check must be read-only and fast — it *reports* status, it does not repair. **See:** [health-endpoint monitoring](../part-c-design-patterns/c-11-cloud-and-distributed.md#health-endpoint-monitoring). *Real-world:* Spring Boot Actuator `HealthIndicator`.

## Snapshotter

🎯 **Periodically capture state checkpoints for fast recovery/analysis.** Reach for it to avoid replaying an entire event log from zero. **DNA:** Memento. *Looks like:* `snapshotter.save(state, seq)`. **Keep it honest:** a snapshot is a *copy* — taking it must not disturb live state (cf. the persistence [Snapshot](d-03-data-and-state.md#snapshot), which is the stored artifact). *Real-world:* Akka persistence snapshotting.

## 🎁 Takeaways

- **Observers observe; they don't mutate.** Every role here is read-only by contract — the fastest way to spot a bug is a metric, log, span, or health check with a side effect (the *Heisenberg smell*).
- **Know the four metric shapes.** Counter climbs, Gauge moves both ways, Histogram spreads, Meter reports a rate — pick the shape that matches the question, and let the backend derive rates.
- **Active vs passive vs push.** A Probe pokes, a Sensor waits, a Beacon pushes — same goal (know the state), opposite direction of initiative.
- **Capture ≠ delivery.** Recorder/Tracer/Logger/Auditor *capture*; Reporter *formats and delivers*. Don't let the capture layer also decide who sees what.
- **Neighbors:** `Collector` (folding telemetry together) lives in [d-10](d-10-collection-buffering-and-structure.md#collector); `Timer` (duration measurement) in [d-11](d-11-workers-jobs-and-agents.md#timer); and the supervisors that *act on* failure (Monitor/Watchdog) live in [d-05](d-05-lifecycle-and-supervision.md) — this cluster only watches and reports.

[← Prev: Wrapping, Indirection & Test Doubles](d-13-wrapping-indirection-and-test-doubles.md) · **D · Lingo Concepts → Observation, Metrics & Reporting** · [Next: Movement, Sync & Traversal →](d-15-movement-sync-and-traversal.md)
