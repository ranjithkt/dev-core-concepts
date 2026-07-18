---
title: "Collection, Buffering & Structure"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-10"
summary: "Role names for components that hold, group, and shape items in transit or at rest — accumulators, buffers, and the primitive-container vocabulary."
---

[← Prev: Analysis, Decision & Computation](d-09-analysis-decision-and-computation.md) · **D · Lingo Concepts → Collection, Buffering & Structure** · [Next: Workers, Jobs & Agents →](d-11-workers-jobs-and-agents.md)

# 🗃️ Collection, Buffering & Structure

These are the city's **warehouses and shelving**: components that *hold* things — nothing here decides, transforms, or persists to disk (that authority lives in [d-03 Data & State](d-03-data-and-state.md)); they just keep your stuff in a known shape and don't lose the receipt. Three tiers run through the cluster: **accumulation roles** that fold many inputs into a result (Collector · Gatherer · Accumulator · Batcher), **buffering roles** that hold items in transit between stages (Buffer · Queue · Ring Buffer), and **primitive containers** — the ADT vocabulary you name a field after, not a whole lesson (Bag · Box · Slot · Map · Set · Table · Bin).

**Telling the near-synonyms apart:**

- **Buffer vs Queue vs Ring Buffer** — a *Buffer* smooths a rate mismatch between two stages (may reorder/coalesce); a *Queue* promises FIFO order; a *Ring Buffer* is a Queue with a *fixed* capacity that never reallocates (it reuses one array, wrapping around).
- **Collector vs Gatherer vs Accumulator** — a *Collector* folds a whole stream into one aggregate; a *Gatherer* is a custom transform-and-collect stage *within* a stream; an *Accumulator* holds the single running value the fold is building.
- **Index vs Directory vs Map** — a *Map* is the raw key→value association; an *Index* is a lookup structure *derived* from items to make search fast; a *Directory* is a named catalog of entries/handles you browse.

## Collector

🎯 **Gather items into an aggregate result.** Reach for it when many inputs must fold into one value/structure (a list, a sum, a report). **DNA:** Iterator fold + Strategy. *Looks like:* Java `Collector`, OpenTelemetry Collector. **Keep it honest:** a Collector *reduces*; if it starts routing or mutating shared state, it's outgrown its name.

## Gatherer

🎯 **Transform-and-collect a stream with custom logic.** Use it for a bespoke intermediate stream stage (windowing, dedup, fan-out) that the built-in operators don't cover. **DNA:** Iterator. *Looks like:* Java 24 Stream `Gatherer`. **Keep it honest:** it's a pipeline stage — don't bury blocking I/O or business rules inside it.

## Accumulator

🎯 **Keep a running combined value.** The single mutable cell a fold writes into as it consumes items. **DNA:** Iterator fold (a [monoid](../part-c-design-patterns/c-13-functional-and-reactive.md#monoid) — associative combine + identity). *Looks like:* Java `LongAdder`, Spark accumulators. **Keep it honest:** the combine must be associative for parallel/split folds, or your totals go non-deterministic.

## Buffer

🎯 **Hold items transiently between two stages.** Reach for it to decouple a fast producer from a slow consumer and absorb bursts. **DNA:** Producer-Consumer. *Looks like:* Java `ByteBuffer`, IO buffers. **Keep it honest:** a Buffer smooths *rate*, it is not durable storage — bound its size and define the overflow policy.

## Queue

🎯 **A FIFO holding area.** Use when order of arrival must equal order of service. **DNA:** ADT. *Looks like:* Java `Queue`, `ArrayDeque`. **Note:** this is the *data-structure* sense; the concurrency primitive (blocking/lock-free queues) lives in [c-12](../part-c-design-patterns/c-12-concurrency-patterns.md).

## Stack

🎯 **A LIFO holding area.** Reach for it for last-in-first-out work: undo, recursion frames, backtracking. **DNA:** ADT. *Looks like:* the call stack, `Deque`-as-stack. **Keep it honest:** name it `Stack` only when LIFO is the actual contract, not just "a list I push to."

## Deque

🎯 **A double-ended queue.** Push/pop at *both* ends — the substrate for stacks, queues, and sliding windows alike. **DNA:** ADT. *Looks like:* Rust `VecDeque`, Java `ArrayDeque`.

## Ring Buffer

🎯 **A fixed-size circular buffer.** Reach for it in latency-sensitive, allocation-free hot paths (audio, telemetry, event pipelines) where a bounded FIFO must never reallocate — the LMAX Disruptor `RingBuffer` made it famous. **DNA:** ADT (a bounded Buffer). It reuses one array and wraps `head`/`tail` around the end with modular arithmetic:

```rust
// Fixed-size circular buffer: one [T; N], indices wrap via `% N` (no reallocation, no shifting).
struct RingBuffer<T, const N: usize> { slots: [Option<T>; N], head: usize, tail: usize, len: usize }
impl<T, const N: usize> RingBuffer<T, N> {
    fn push(&mut self, item: T) -> Result<(), T> {   // write side; refuse when full
        if self.len == N { return Err(item); }
        self.slots[self.tail] = Some(item);
        self.tail = (self.tail + 1) % N;             // wrap back to slot 0 after the end
        self.len += 1;
        Ok(())
    }
    fn pop(&mut self) -> Option<T> {                 // read side (FIFO), mirrors push
        let item = self.slots[self.head].take()?;
        self.head = (self.head + 1) % N;
        self.len -= 1;
        Some(item)
    }
}
```

**Keep it honest:** decide overflow up front — refuse (as above), or overwrite-oldest — and document it; a silent overwrite is a data-loss bug wearing a performance costume.

## Heap

🎯 **A priority-ordered holding area.** Reach for it when you always need the current min/max next, not arrival order. **DNA:** ADT. *Looks like:* Rust `BinaryHeap`, Java `PriorityQueue`. **Keep it honest:** the heap orders by priority only — don't expect FIFO among equal priorities.

## Bucket

🎯 **A keyed sub-collection or quota unit.** Use it to partition items by key (hashing) or to meter a budget (token bucket). **DNA:** ADT. *Looks like:* hash buckets, a token bucket, an S3 bucket. **Keep it honest:** one bucket = one key/quota; cross-bucket logic belongs in a [Sharder](d-11-workers-jobs-and-agents.md) or router, not the bucket.

## Bin

🎯 **A discrete slot items are placed into.** *Looks like:* histogram bins, bin-packing. **DNA:** ADT.

## Batcher

🎯 **Group items into batches for one operation.** Reach for it to amortize per-call overhead — one DB write or RPC for N items. **DNA:** Aggregator-style. *Looks like:* GraphQL DataLoader batching. **Keep it honest:** batching trades latency for [throughput](d-01-execution-and-orchestration.md) — bound the max wait and max batch size so a quiet period doesn't stall the last item forever.

## Holder

🎯 **Hold a single mutable value/reference.** A one-cell box you pass so a callee can set the value (out-parameters, lazy slots). **DNA:** Box-style. *Looks like:* JAXB `Holder`, `AtomicReference`. **Keep it honest:** a Holder holds *one* thing — the moment it grows methods and rules, it's a manager in disguise.

## Box

🎯 **Own one heap value behind a handle.** *Looks like:* Rust `Box<T>`, boxing/unboxing. **DNA:** ADT.

## Slot

🎯 **A named/positional place a value occupies.** *Looks like:* Web-Component / Vue `slot`, scheduling time slots. **DNA:** ADT.

## Bag

🎯 **An unordered multiset that counts duplicates.** *Looks like:* Guava `Multiset`, Eclipse Collections `Bag`. **DNA:** ADT.

## Index

🎯 **A fast-lookup structure over items.** Build one to turn an O(n) scan into an O(log n)/O(1) probe. **DNA:** ADT. *Looks like:* a DB index, Lucene's inverted index. **Keep it honest:** an Index is *derived* — it must be rebuilt/invalidated when the source changes, or it lies.

## Directory

🎯 **A named catalog of entries/handles.** Reach for it when clients look things up *by name* and browse what's available. **DNA:** ADT. *Looks like:* an LDAP directory, a filesystem directory. **Keep it honest:** a Directory maps names→handles; if it starts owning the entries' lifecycle it's really a [Registry](d-03-data-and-state.md).

## Table

🎯 **A keyed/tabular in-memory structure (often two-key).** *Looks like:* Guava `Table`, a symbol/routing table. **DNA:** ADT.

## Map

🎯 **A key→value association.** *Looks like:* `HashMap`, Python `dict`. **DNA:** ADT.

## Set

🎯 **A membership-only collection (no duplicates).** *Looks like:* `HashSet`. **DNA:** ADT.

## 🎁 Takeaways

- **Containers hold; they don't decide or transform.** If a `Collector`, `Buffer`, or `Index` grows routing, business rules, or side effects, it has broken its promise — split the logic out.
- **Three tiers, one theme:** accumulation folds many→one, buffering holds in-transit, primitive containers are the ADT *vocabulary* you name fields after. The primitives (`Map`/`Set`/`Table`/`Bin`/`Box`/`Slot`/`Bag`) are words, not lessons.
- **Bound everything transient.** Buffers, Queues, and Ring Buffers need an explicit capacity and overflow policy; unbounded holding is a memory leak waiting for load.
- **Don't confuse holding with owning.** Durable state, caching, and pooling are authority roles — see [Pool](d-03-data-and-state.md#pool) and [Cache](d-03-data-and-state.md#cache) in d-03, not here.

[← Prev: Analysis, Decision & Computation](d-09-analysis-decision-and-computation.md) · **D · Lingo Concepts → Collection, Buffering & Structure** · [Next: Workers, Jobs & Agents →](d-11-workers-jobs-and-agents.md)
