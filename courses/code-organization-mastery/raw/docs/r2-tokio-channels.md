---
concept: Channel, Publisher/Subscriber, Sink/Source
source: Tokio channels (rs4ts.dev / tokio::sync)
url: https://rs4ts.dev/11-async/08-channels/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Tokio channels (rs4ts.dev / tokio::sync)

**Concepts:** Channel, Publisher/Subscriber, Sink/Source

**Evidence:** Typed pipes between async tasks: mpsc, oneshot, broadcast (pub/sub fan-out), watch.

**Extract:**

> A channel is a typed pipe: one or more producers push values in, one or more consumers pull them out. Tokio ships four flavors: mpsc (multi-producer, single-consumer queue), oneshot (a single value, once), broadcast (every subscriber sees every message), and watch (subscribers see only the latest value). They are the idiomatic way to coordinate tasks. broadcast maps to EventEmitter / RxJS Subject pub/sub fan-out.
