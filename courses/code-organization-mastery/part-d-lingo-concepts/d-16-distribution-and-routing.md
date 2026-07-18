---
title: "Distribution & Routing"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-16"
summary: "Role names that split, spread, and recombine work or data across many targets — the system's traffic interchange."
---

[← Prev: Movement, Sync & Traversal](d-15-movement-sync-and-traversal.md) · **D · Lingo Concepts → Distribution & Routing** · [Next: Part E — The Method End-to-End →](../part-e-combinations/e-00-the-method-end-to-end.md)

# 🔀 Distribution & Routing

These are the role names for components that take one flow of work or data and **split it, spread it across many targets, and recombine it** — the city's traffic interchange, complete with on-ramps, cloverleafs, and toll gates for your requests (minus the 5 p.m. gridlock — that's the Load Balancer's whole job to prevent). Where earlier clusters *transform* or *move* a payload, these roles change its **fan**: one becomes many, many become one, or a crowd gets spread evenly over a fleet.

> **Routing by message content is not owned here.** Choosing *which handler* a message goes to lives with the [Dispatcher](d-01-execution-and-orchestration.md#dispatcher), the [Router](d-04-transformation-and-flow.md#router), and the [Broker](d-02-boundaries-and-access.md#broker). This cluster is about *spreading load and reshaping fan*, not selecting a handler — cross-reference those homes instead of redefining them.

**Telling the near-synonyms apart:**

| Easily confused | The distinction |
| --- | --- |
| **Load Balancer** vs **Distributor** vs **Allocator** | LB spreads *requests* over interchangeable backends; Distributor hands *work items* out to consumers; Allocator carves up a *finite resource* (memory, IDs, ports). |
| **Sharder** vs **Partitioner** | Sharder splits *storage across nodes* (scale-out); Partitioner splits *one system into parallel lanes* (throughput + per-key ordering). |
| **Multiplexer** vs **Demultiplexer** vs **Switch** | Mux merges *many → one* channel; Demux splits *one → many* by tag; Switch picks *one destination* from a discrete selector. |

## Load Balancer
🎯 **Spread incoming requests across interchangeable backends.** Reach for it when many servers can each answer, and you want even load plus failover. **DNA:** Strategy — the policy (round-robin, least-connections, weighted) is swappable at runtime. *Looks like:* HAProxy, Envoy, a Kubernetes `Service`. **Keep it honest:** a Load Balancer *chooses* a backend and gets out of the way; the moment it starts transforming or caching responses it has become a Gateway/Proxy (`d-02`), not a balancer.

```rust
enum Policy { RoundRobin, LeastConnections }

struct LoadBalancer { backends: Vec<Backend>, policy: Policy, next: usize }

impl LoadBalancer {
    /// Pick a backend per the configured policy — it *chooses*, it never serves.
    fn pick(&mut self) -> &Backend {
        match self.policy {
            Policy::RoundRobin => {
                let i = self.next % self.backends.len();
                self.next += 1;
                &self.backends[i]
            }
            Policy::LeastConnections => self
                .backends
                .iter()
                .min_by_key(|b| b.active_conns)
                .expect("at least one backend"),
        }
    }
}
```

## Distributor
🎯 **Hand work items out across many consumers.** Reach for it when N workers pull from one source and someone must decide who gets what. **DNA:** Strategy — the hand-out policy is pluggable. *Looks like:* the LMAX Disruptor `WorkerPool`. **Keep it honest:** a Distributor decides *who works*; the instant it starts doing the work itself it is a Worker (`d-11`), not a Distributor.

## Allocator
🎯 **Hand out slices of a finite resource.** Reach for it when a fixed pool — memory, IDs, ports, budget — must be carved up on request and reclaimed on release. **DNA:** Strategy — the fit policy (first-fit, best-fit, slab) is swappable. *Looks like:* `jemalloc`, a slab allocator. **Keep it honest:** an Allocator owns the accounting of a *scarce* resource; if it never reclaims, it is a leak factory wearing an allocator's name.

## Sharder
🎯 **Assign each datum to a shard by key.** Reach for it when one store is too big or too hot and you split it horizontally across nodes. **DNA:** Strategy, usually consistent hashing. *Looks like:* Vitess, a consistent-hash ring. **Keep it honest:** a Sharder maps *key → shard* deterministically; if the same key can land in two shards you have corruption, not scale. **Related:** the distributed pattern lives at [Sharding](../part-c-design-patterns/c-11-cloud-and-distributed.md#sharding) and the deployment shape at [Sharded & Geode Topology](../part-a-layering/a-07-deployment-topologies.md#sharded-and-geode-topology).

## Partitioner
🎯 **Map each record to a partition.** Reach for it when a stream or table is divided into parallel lanes for throughput and per-key ordering. **DNA:** Strategy (hash or range). *Looks like:* Kafka's `Partitioner`, a Spark partitioner. **Keep it honest:** a Partitioner is about *parallelism within one system*, whereas a Sharder splits *storage across nodes* — conflate them and you muddle both. **Related:** [Sharding](../part-c-design-patterns/c-11-cloud-and-distributed.md#sharding).

## Splitter
🎯 **Break one message into many.** Reach for it when a composite — an order with line-items, a batch file — must fan into individually-processable pieces. **DNA:** Iterator over the parts. *Looks like:* an Apache Camel Splitter. **Keep it honest:** a Splitter only *divides*; correlating the pieces back together is a Joiner/Aggregator's job, never the Splitter's. **Not to be confused with:** the messaging pattern at [Splitter (EIP)](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#splitter).

## Merger
🎯 **Combine many sorted inputs into one ordered output.** Reach for it in merge-sort's merge step or when compacting already-sorted runs. **DNA:** Iterator driven by a k-way min-heap. *Looks like:* the merge-sort merge, LSM-tree compaction. **Keep it honest:** a Merger preserves order *and assumes its inputs are sorted*; feed it unsorted data and it silently produces garbage.

## Joiner
🎯 **Combine two streams or tables on a shared key.** Reach for it when records from different sources must be stitched together by id. **DNA:** Aggregator-style keyed buffering. *Looks like:* a Kafka Streams join, a SQL `JOIN`. **Keep it honest:** a Joiner must bound its buffer or window — an unbounded join quietly turns into a memory leak.

## Multiplexer
🎯 **Interleave many inputs onto one shared channel.** Reach for it when independent logical streams must share a single physical connection. **DNA:** tagging plus framing so the streams stay separable downstream. *Looks like:* Go's `http.ServeMux`, HTTP/2 stream multiplexing. **Keep it honest:** a Multiplexer must tag every frame so the far side can pull them apart — lose the tag and the streams tangle irrecoverably.

## Demultiplexer
🎯 **Route one shared input out to many targets.** Reach for it when a single stream of tagged or typed events must be dispatched to the right consumer. **DNA:** a selector keyed on a discriminator. *Looks like:* an event demultiplexer (the heart of a Reactor), an A/V container demux. **Keep it honest:** a Demux *selects a destination*; the moment it starts rewriting payloads it is a Processor (`d-04`), not a demux.

## Switch
🎯 **Route by a discrete selector or flag.** Reach for it when the destination is chosen from a small fixed set of cases — a port, a feature flag. **DNA:** Strategy keyed on an enum or label. *Looks like:* a network switch, a feature switch/flag. **Keep it honest:** a Switch maps *selector → one destination* from a known set; when routing needs content inspection it is a Router (`d-04`), not a switch.

## Fan-Out and Fan-In
🎯 **Scatter work across N workers, then gather every result back into one place.** Reach for it to parallelize an embarrassingly-parallel batch and recombine the outputs. **DNA:** Producer-Consumer — the fan-out half is a Distributor, the fan-in half is a Collector (`d-10`). *Looks like:* Go's classic fan-out/fan-in, scatter-gather RPC. **Keep it honest:** fan-in must know when to stop — close the channels or count the workers — or the gather hangs forever. **Not to be confused with:** the concurrency pattern at [Fan-Out/Fan-In](../part-c-design-patterns/c-12-concurrency-patterns.md#fan-out-fan-in).

```rust
use std::sync::mpsc;
use std::thread;

/// Fan-out to N workers, then fan-in every result on one channel.
fn scatter_gather(jobs: Vec<Job>, workers: usize) -> Vec<Output> {
    let (tx, rx) = mpsc::channel();
    for chunk in split_evenly(jobs, workers) {   // fan-out: one chunk per worker
        let tx = tx.clone();
        thread::spawn(move || {
            for job in chunk {
                tx.send(process(job)).expect("collector still alive");
            }
        });
    }
    drop(tx);              // drop the last sender so the gather can terminate
    rx.iter().collect()    // fan-in: gather until every sender has closed
}
```

## 🎁 Takeaways
- This cluster is the system's traffic interchange: roles that **split** (Splitter, Sharder, Partitioner), **spread** (Load Balancer, Distributor, Allocator, Demultiplexer, Switch), and **recombine** (Merger, Joiner, Multiplexer) — with **Fan-Out and Fan-In** doing the full round trip.
- Every role here only *moves or reshapes* work. The moment a Distributor starts *doing* the work, or a Splitter starts *transforming* the pieces, the name is lying — hold each one to its promise.
- **Sharder vs Partitioner** and **Mux vs Demux vs Switch** are the disambiguations worth memorizing; the rest fall out from "am I fanning out, fanning in, or picking a lane?"
- Content-based routing is *not* here — it belongs to the **Dispatcher**, **Router**, and **Broker**. This cluster spreads load and reshapes fan.
- 🏁 **That closes Part D — the vocabulary layer is complete.** Next up: [Part E — The Method End-to-End](../part-e-combinations/e-00-the-method-end-to-end.md), where these role names stop being a glossary and combine into real designs.

[← Prev: Movement, Sync & Traversal](d-15-movement-sync-and-traversal.md) · **D · Lingo Concepts → Distribution & Routing** · [Next: Part E — The Method End-to-End →](../part-e-combinations/e-00-the-method-end-to-end.md)
