---
title: "Data & State"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-03"
summary: "The job titles for components that hold, track, and remember data — Repository, Store, Cache, Pool, Ledger, Journal, Unit of Work, Context, Session, Registry, Catalog, Snapshot — and how to tell the confusable ones apart."
---

[← Prev: Boundaries & Access](d-02-boundaries-and-access.md) · **D · Lingo & Role Concepts → Data & State** · [Next: Transformation & Flow →](d-04-transformation-and-flow.md)

# 🗃️ Data & State

Every codebase is full of components whose whole job is to *hold onto stuff* — the customer records, the live prices, the open database connections, the money movements, the "what did the user do so far." In the [software city](../00-start-here/00-02-the-big-picture-map.md), these are the **warehouses, vaults, filing cabinets, and left-luggage counters** of the town. 🏦🗄️

And here's the thing: they *all* sound alike. Repository, Store, Cache, Registry, Catalog — five job titles that each mean "a thing that holds things." Ledger, Journal, Snapshot — three that each mean "a record of state over time." Pick the wrong one and you've mislabeled a filing cabinet as a bank vault; the next engineer trusts the label, and the bug is born. 🐛

This lesson is a **[Lens 5](../00-start-here/00-03-the-decomposition-method.md) reference** (responsibilities & role names) for the whole data/state family. Remember the Part D rule: a role name is a **promise**, and it's usually a *small team of [patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) working under one title* (see [what a role name is](d-00-what-is-a-role-name.md)). So every entry below tells you (a) the promise the name makes, (b) the **Pattern-DNA** — which Part C patterns actually implement it — and (c) when it's the *wrong* label. The disambiguation tables come first, because untangling the look-alikes is the whole reason this cluster is hard.

## 🧭 How to choose among these

Two families cause 90% of the confusion. Keep these two tables close. 📌

**Family 1 — "it holds things."** All five below store *something*, but the *purpose* differs completely:

| Role | Holds what | Keyed / accessed by | Authority & lifetime | Reach for it when… |
| --- | --- | --- | --- | --- |
| **[Repository](#repository)** | domain **aggregates** | domain-meaningful queries | source of truth *lives elsewhere* (DB); it's a facade | you want collection-like domain access, storage tech hidden |
| **[Store](#store)** | **application/UI state** | one getter + one write path | *is* the source of truth for that state | you need a single, predictable state holder |
| **[Cache](#cache)** | **transient copies** of expensive data | a lookup key | **never** authoritative — disposable | reads dominate and staleness is tolerable/invalidatable |
| **[Registry](#registry)** | **named instances/services/artifacts** | a name/coordinate | authoritative index of *what exists* | many producers/consumers must find named things |
| **[Catalog](#catalog)** | **metadata about assets** (not the assets) | search over metadata | authoritative for *description*, not data | you need discovery/governance across many stores |

> 🧠 One-liner: *Repository fronts a DB · Store owns state · Cache copies · Registry indexes instances · Catalog indexes descriptions.*

**Family 2 — "it records state over time."** All three are about history and time, but they're not interchangeable:

| Role | Shape | Mutable? | Source of truth? | Reach for it when… |
| --- | --- | --- | --- | --- |
| **[Ledger](#ledger)** | append-only, **double-entry** value movements | ❌ append-only | ✅ yes — balances are *derived* from it | money/asset movement needing audit + invariants |
| **[Journal](#journal)** | append-only, **ordered event log** | ❌ append-only | ✅ yes — state is *replayed* from it | durability + replayable recovery (event sourcing/WAL) |
| **[Snapshot](#snapshot)** | point-in-time **capture** of state | ⚠️ disposable copy | ❌ no — a shortcut, rebuildable from the log | you need fast rehydration or a drift baseline |

> 🧠 One-liner: *Ledger = the money truth · Journal = the change log · Snapshot = a throwaway checkpoint.* A Ledger is usually built *on* a Journal, and a Snapshot exists to make replaying a Journal fast. They're a trio, not rivals. 🎺🎺🎺

Now the entries. C# leads; Rust appears where it teaches something the C# can't.

## Repository

**🎯 TL;DR:** A *pretend in-memory collection* of domain aggregates — `positions.Add(p)`, `positions.FindBySymbol(s)` — with all the SQL hidden behind the curtain. 🎭

**✅ When to use / 🚫 when NOT:** Use to give the domain **collection-like access to whole aggregates** without knowing (or caring) about the storage tech — the key to a testable, swappable persistence edge. Do *not* use it for arbitrary reporting queries (that's a read model — see [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs)), and **never make one-per-table** — it's one-per-**aggregate**.

**🧬 Structure:** the **interface belongs to the domain/application floor** (it *declares the collection it needs*); the **implementation lives in Infrastructure**. Dependencies point inward — the crown-jewel domain never imports a DB driver.

Here's the whole promise in one pair — a domain-owned port and its volatile fulfilment:

```csharp
// DOMAIN floor · Trading district — the domain declares the collection it wants.
// The "Repository" promise: collection-like access to whole aggregates; no IQueryable,
// no SQL, no ORM types ever cross this line.
public interface IPositionRepository
{
    Task<Position?> FindBySymbolAsync(Symbol symbol, CancellationToken ct);
    Task AddAsync(Position position, CancellationToken ct);
    // A domain-meaningful query — NOT a leaky IQueryable handed to the caller.
    Task<IReadOnlyList<Position>> FindOpenOlderThanAsync(DateOnly cutoff, CancellationToken ct);
}

// INFRASTRUCTURE floor — the volatile detail fulfils the domain's promise.
public sealed class SqlPositionRepository(TradingDbContext db) : IPositionRepository
{
    public Task<Position?> FindBySymbolAsync(Symbol symbol, CancellationToken ct) =>
        db.Positions.FirstOrDefaultAsync(p => p.Symbol == symbol && p.IsOpen, ct);

    public async Task AddAsync(Position position, CancellationToken ct)
    {
        db.Positions.Add(position);
        await db.SaveChangesAsync(ct);
    }

    public async Task<IReadOnlyList<Position>> FindOpenOlderThanAsync(DateOnly cutoff, CancellationToken ct) =>
        await db.Positions.Where(p => p.IsOpen && p.OpenedOn < cutoff).ToListAsync(ct);
}
```

**Takeaway:** same interface, two floors — the arrow points inward, so swapping SQL for Mongo (or a fake in tests) never touches the domain. In Rust the port is a `trait` in the domain crate and the impl lives in an infra crate, so the crate graph enforces the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) at compile time.

**🧬 Pattern-DNA / related:** the [Repository pattern](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) itself, sitting as a collection-shaped [Facade](../part-c-design-patterns/c-02-structural.md#facade) over persistence; it's a [GRASP Pure Fabrication](../part-b-oo-foundations/b-02-grasp.md#pure-fabrication) and commonly pairs with a [Unit of Work](#unit-of-work).

**🐛 Pitfalls & smells:** one repository per *table* instead of per *aggregate*; leaking `IQueryable`/ORM entities through the interface; a "repository" that's secretly a generic DAO with an `ExecuteSql` escape hatch.

**🌍 Real-world exemplars:** [Spring Data — core concepts](https://docs.spring.io/spring-data/commons/reference/repositories/core-concepts.html) · [EF Core persistence layer (Microsoft Learn)](https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-implementation-entity-framework-core).

**🔗 Cross-refs:** contrast with [Store](#store) (owns state) and [Registry](#registry) (indexes instances) in the chooser above; serves [Lens 3](../00-start-here/00-03-the-decomposition-method.md) + [Lens 5](../00-start-here/00-03-the-decomposition-method.md); used end-to-end in [e-02 order checkout](../part-e-combinations/e-02-case-order-checkout.md).

## Store

**🎯 TL;DR:** The town's **single source of truth** for a slice of application state — one place to read from, one door to write through, and a bell that rings for everyone watching. 🔔

**✅ When to use / 🚫 when NOT:** Use for **app/UI state that many components touch** and must stay predictable (undo, time-travel, shared UI). Do *not* shove *everything* global into it — plenty of state is happily local, and a global Store for a trivial app is a ceremony tax you'll resent.

**🧬 Structure:** state is private; reads go through a getter; the **only** write path is a dispatch that runs a pure transition; subscribers are notified on change.

This tiny generic Store captures the Redux/Flux shape — notice writes never mutate state in place:

```csharp
// A Store owns state as the single source of truth: one read getter, one write path (Dispatch),
// and a subscription so views react. The reducer is PURE — it returns new state, never mutates.
public sealed record AppState(int UnreadCount, string ActiveSymbol);

public sealed class Store<TState>(TState initial, Func<TState, object, TState> reduce)
{
    private TState _state = initial;
    private readonly List<Action<TState>> _subscribers = new();

    public TState State => _state;                     // controlled read path

    public void Dispatch(object action)                // the ONLY write path
    {
        _state = reduce(_state, action);               // pure transition — old state in, new state out
        foreach (var notify in _subscribers) notify(_state);
    }

    public IDisposable Subscribe(Action<TState> onChange)
    {
        _subscribers.Add(onChange);
        return new Unsub(() => _subscribers.Remove(onChange));
    }

    private sealed class Unsub(Action dispose) : IDisposable { public void Dispose() => dispose(); }
}
```

**Takeaway:** one getter, one setter, one notification — that discipline is *why* a Store gives you predictable state and free time-travel (each dispatch is a step you can log or replay).

**🧬 Pattern-DNA / related:** [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) (subscribe/notify) + [Memento](../part-c-design-patterns/c-03-behavioral.md#memento) (serializable state for undo/time-travel), and a whiff of [Singleton](../part-c-design-patterns/c-01-creational.md#singleton) — one store — which you should keep *scoped*, not truly global.

**🐛 Pitfalls & smells:** putting local UI state in the global store; mutating state directly (kills time-travel + change detection); adopting a heavyweight store for an app that a couple of fields would serve.

**🌍 Real-world exemplars:** [Redux — Getting Started](https://redux.js.org/introduction/getting-started) · [Redux — Three Principles](https://redux.js.org/understanding/thinking-in-redux/three-principles) · [Vuex / Pinia](https://vuex.vuejs.org/).

**🔗 Cross-refs:** vs [Repository](#repository) (which fronts a DB it doesn't own) and [Cache](#cache) (disposable copies) in the chooser; the notify half is the [Observer-role](d-06-events-and-reactive.md#observer-role); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Cache

**🎯 TL;DR:** A fast, **disposable** copy of expensive-to-get data — the sticky note on your monitor so you don't walk to the filing cabinet every time. 🗒️⚡

**✅ When to use / 🚫 when NOT:** Use when **reads dominate** and either staleness is tolerable or you can invalidate on write. Do *not* treat a cache as authoritative, and do *not* let it grow unbounded — a cache without an eviction policy is just a memory leak with good PR. 💸

**🧬 Structure:** a keyed lookup with **hit/miss** semantics, a **bound** (capacity), and an **eviction Strategy** (LRU/LFU/W-TinyLfu). The classic wiring is *cache-aside*: check cache → miss → load from source → store.

Watch the cache-aside flow and the eviction seam in one pass:

```csharp
// A Cache is a bounded, disposable copy layer with hit/miss semantics. This wraps an expensive
// source (cache-aside): serve hits for free, pay the source once on a miss, evict when full.
public sealed class QuoteCache(IQuoteSource source, int capacity)
{
    private readonly Dictionary<string, (decimal Price, long Tick)> _hot = new();
    private long _clock;

    public async Task<decimal> GetAsync(string symbol, CancellationToken ct)
    {
        if (_hot.TryGetValue(symbol, out var hit))            // HIT — no expensive call
        {
            _hot[symbol] = (hit.Price, ++_clock);             // touch to record recency
            return hit.Price;
        }

        var price = await source.FetchAsync(symbol, ct);      // MISS — pay the cost exactly once
        if (_hot.Count >= capacity) EvictLeastRecentlyUsed(); // stay bounded, or it's a leak
        _hot[symbol] = (price, ++_clock);
        return price;
    }

    // The eviction policy is a Strategy seam — swap LRU here for LFU / W-TinyLfu without touching callers.
    private void EvictLeastRecentlyUsed() => _hot.Remove(_hot.MinBy(kv => kv.Value.Tick).Key);
}
```

**Takeaway:** the value of a cache is the *miss path plus the bound* — a cache that never evicts, or that you trust as truth, has quietly become a bug.

**🧬 Pattern-DNA / related:** [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) (cache-aside stands in for the real source), [Flyweight](../part-c-design-patterns/c-02-structural.md#flyweight) (share identical data across many callers), and [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) for the eviction policy.

**🐛 Pitfalls & smells:** caching mutable data with no invalidation → stale reads; reaching for a *distributed* cache (network hop) for JVM-lifetime data; unbounded growth → OOM.

**🌍 Real-world exemplars:** [Caffeine — Eviction](https://github.com/ben-manes/caffeine/wiki/Eviction) · [Caffeine — Efficiency / W-TinyLfu](https://github.com/ben-manes/caffeine/wiki/Efficiency) · [Redis vs Caffeine vs Ehcache](https://blog.stackademic.com/redis-vs-caffeine-vs-ehcache-which-spring-boot-cache-should-you-actually-use-0d2dadfbb58b).

**🔗 Cross-refs:** it's the disposable cousin of [Store](#store)/[Repository](#repository); a [Snapshot](#snapshot) is itself "a cache of derived state"; serves [Lens 2](../00-start-here/00-03-the-decomposition-method.md) (the "performance" -ility seam).

## Pool

**🎯 TL;DR:** A **left-luggage counter for expensive objects** — borrow a database connection, use it, hand it back; the counter keeps a fixed set circulating instead of minting a new one each time. 🎫

**✅ When to use / 🚫 when NOT:** Use when a resource is **expensive to create** (DB connections, threads, big buffers) and you want to **cap concurrency** and get predictable latency. Do *not* pool cheap objects (the bookkeeping costs more than it saves), and never hold a borrowed resource across a long idle wait — you'll starve everyone else.

**🧬 Structure:** a bounded set of idle resources; `acquire()` borrows one (or blocks/fails when empty); `release()` returns it. The hard part is *guaranteeing the return*.

Rust teaches this best, because a **guard that returns the resource on `Drop`** makes "forgot to give it back" impossible by construction:

```rust
// A Pool hands out a bounded set of expensive resources and RECLAIMS them automatically.
// The Rust teaching trick: a guard returns the resource to the pool on Drop — you literally
// cannot forget to give it back, so leaks are a compile-time non-problem.
use std::collections::VecDeque;
use std::sync::{Arc, Mutex};

pub struct Pool<T> {
    idle: Arc<Mutex<VecDeque<T>>>,
}

pub struct Pooled<T> {
    inner: Option<T>,
    idle: Arc<Mutex<VecDeque<T>>>,
}

impl<T> Pool<T> {
    pub fn new(resources: impl IntoIterator<Item = T>) -> Self {
        Self { idle: Arc::new(Mutex::new(resources.into_iter().collect())) }
    }

    pub fn acquire(&self) -> Option<Pooled<T>> {
        // None => pool exhausted; a real pool would wait with a timeout / apply backpressure here.
        let resource = self.idle.lock().unwrap().pop_front()?;
        Some(Pooled { inner: Some(resource), idle: Arc::clone(&self.idle) })
    }
}

impl<T> Drop for Pooled<T> {
    fn drop(&mut self) {
        if let Some(resource) = self.inner.take() {
            self.idle.lock().unwrap().push_back(resource); // return-on-drop: no leak path exists
        }
    }
}
```

**Takeaway:** the pool's whole safety story is *return-on-drop* — RAII turns "please remember to release the connection" (a runtime hope) into a guarantee. In .NET the same idea shows up as `IDisposable` connection wrappers around ADO.NET pooling.

**🧬 Pattern-DNA / related:** the [Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool) pattern, with a [Factory](../part-c-design-patterns/c-01-creational.md#dependency-injection) to create resources and a [Proxy](../part-c-design-patterns/c-02-structural.md#proxy)-style guard wrapping the physical handle.

**🐛 Pitfalls & smells:** leaked/unreturned resources exhausting the pool; sizing it too small (callers block) or too large (you overload the backend); holding a pooled connection across a slow external call.

**🌍 Real-world exemplars:** [HikariCP](https://github.com/brettwooldridge/HikariCP) · [HikariCP core architecture (DeepWiki)](https://deepwiki.com/brettwooldridge/HikariCP/2-core-architecture). In Rust, the async connection pools `deadpool` and `bb8` play the same role (named here as ecosystem cousins).

**🔗 Cross-refs:** a Pool caps concurrency the way a [Bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) isolates it; serves [Lens 2](../00-start-here/00-03-the-decomposition-method.md) (the throughput/latency -ilities).

## Ledger

**🎯 TL;DR:** The **bank vault's tamper-evident record book** — an append-only list of double-entry transfers where you *never erase a line*; balances are computed from history, not stored. 💰📖

**✅ When to use / 🚫 when NOT:** Use for **money/asset movement** and anywhere you need auditability, tamper-evidence, and balance invariants enforced *at the write path*. Do *not* use a mutable "current balance" column as your source of truth (that's how money silently goes missing), and don't reach for a full ledger when a simple counter would do.

**🧬 Structure:** immutable `Transfer` records (each with a matching debit and credit); the current balance is a **fold** over that history — a materialized view, not a field.

Notice there is no `UPDATE` and no stored balance anywhere:

```csharp
// A Ledger is an APPEND-ONLY record of value movement. Balances are NOT stored — they are a fold
// over immutable double-entry transfers (every credit to one account is a debit from another).
public sealed record Transfer(Guid Id, string DebitAccount, string CreditAccount, decimal Amount);

public sealed class Ledger
{
    private readonly List<Transfer> _transfers = new();       // the truth is the history, never overwritten

    public void Post(Transfer t)
    {
        if (t.Amount <= 0) throw new ArgumentException("transfer must be positive");
        _transfers.Add(t);                                    // append only — no update, no delete
    }

    // Balance = money in minus money out, recomputed from the immutable log on demand.
    public decimal BalanceOf(string account) =>
        _transfers.Where(t => t.CreditAccount == account).Sum(t => t.Amount)
      - _transfers.Where(t => t.DebitAccount  == account).Sum(t => t.Amount);
}
```

**Takeaway:** because the history is immutable and balances are *derived*, a ledger is auditable by construction — you can always answer "how did we get to this number?" (Production ledgers enforce the debit=credit invariant and derivation in the database, not just app code.)

**🧬 Pattern-DNA / related:** [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) (transfers are the events) + [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) (balances are a read model). A Ledger is typically built *on top of* a [Journal](#journal).

**🐛 Pitfalls & smells:** enforcing invariants only in bypassable app code; storing mutable balances instead of deriving them; unbalanced entries from race conditions.

**🌍 Real-world exemplars:** [TigerBeetle docs](https://docs.tigerbeetle.com/single-page/) · [TigerBeetle debit/credit schema](https://docs.tigerbeetle.com/concepts/debit-credit/) · [Amazon QLDB overview](https://docs.aws.amazon.com/qldb/latest/developerguide/what-is.overview.html).

**🔗 Cross-refs:** the money-truth member of the [record-over-time trio](#-how-to-choose-among-these) with [Journal](#journal) + [Snapshot](#snapshot); serves [Lens 1](../00-start-here/00-03-the-decomposition-method.md) (correctness/auditability -ilities).

## Journal

**🎯 TL;DR:** The **flight recorder** — an append-only, ordered log of every change, so you can rebuild the whole state by replaying it from the black box. ✈️📼

**✅ When to use / 🚫 when NOT:** Use when you need **durability + high write throughput + replayable recovery** — you persist the *events*, then reconstruct state by folding them (event sourcing, write-ahead logging). Do *not* let a journal grow forever without [Snapshots](#snapshot) (recovery gets glacial), and don't write out of order per stream (you'll corrupt the rebuild).

**🧬 Structure:** an append port keyed by a **monotonic sequence per stream**, plus a read-from-sequence port; state objects are *rebuilt* by applying events deterministically.

Here the object never persists itself — it is purely a function of its journal:

```csharp
// A Journal is an append-only, ordered log used to REBUILD state by replay (event sourcing / WAL).
// You persist events, not the object; recovery = fold the log from the last snapshot forward.
public interface IJournal
{
    Task AppendAsync(long streamSeq, object @event, CancellationToken ct);  // sequence is monotonic per stream
    IAsyncEnumerable<object> ReadFromAsync(long fromSeq, CancellationToken ct);
}

public sealed class Account                                    // rebuilt purely from its journal
{
    public decimal Balance { get; private set; }

    public void Apply(object @event) => Balance += @event switch
    {
        Deposited d =>  d.Amount,
        Withdrawn w => -w.Amount,                              // deterministic replay — zero side effects
        _ => throw new InvalidOperationException($"unknown event {@event.GetType().Name}"),
    };
}

public sealed record Deposited(decimal Amount);
public sealed record Withdrawn(decimal Amount);
```

**Takeaway:** the journal *is* the source of truth; the object is a cache of the replay. That inversion — log first, state second — is what buys you durability and audit for free.

**🧬 Pattern-DNA / related:** [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) and the write-ahead-log idea; often paired with the [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) for reliable publication, and with [Snapshots](#snapshot) for fast recovery.

**🐛 Pitfalls & smells:** out-of-order writes per stream → inconsistent state; concurrent same-id writers → duplicate sequence numbers; unbounded journal with no snapshots → slow startup.

**🌍 Real-world exemplars:** [Akka event sourcing](https://doc.akka.io/libraries/akka-core/2.10/typed/persistence.html) · [Akka — building a journal backend](https://doc.akka.io/libraries/akka-core/current/persistence-journals.html) · [Akka `AsyncWriteJournal` source](https://github.com/akka/akka-core/blob/v2.10.19/akka-persistence/src/main/scala/akka/persistence/journal/AsyncWriteJournal.scala). (Postgres WAL and Kafka's commit log are the same role under other names.)

**🔗 Cross-refs:** the change-log member of the trio with [Ledger](#ledger) + [Snapshot](#snapshot); powers [e-03 market-data ingestion](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md); serves [Lens 2](../00-start-here/00-03-the-decomposition-method.md).

## Unit of Work

**🎯 TL;DR:** A **moving crew that writes down every box it touched and moves them all in one trip** — it tracks what a business transaction changed and commits it *atomically*. 📦🚚

**✅ When to use / 🚫 when NOT:** Use when **many inserts/updates/deletes across one business transaction must commit as a single atomic batch**, and you'd rather mutate objects than hand-write write-ordering. Do *not* let one Unit of Work span too much work (lock contention + memory bloat), and **never share one across threads** — it's a per-transaction scratchpad.

**🧬 Structure:** it registers touched objects as *new / dirty / removed* and flushes them in one DB transaction on commit. You rarely hand-write it, because **an ORM context *is* a Unit of Work**.

Watch several cross-aggregate mutations collapse into a single commit:

```csharp
// A Unit of Work tracks everything a business transaction touched and commits it ONCE, atomically.
// You mutate objects; it computes the minimal write set. EF Core's DbContext IS a Unit of Work.
public async Task PlaceOrderAsync(OrderId id, TradingDbContext uow, CancellationToken ct)
{
    var account = await uow.Accounts.FindAsync([id.AccountId], ct);
    var order   = Order.Placed(id);

    account!.Reserve(order.Total);   // auto-tracked as Modified
    uow.Orders.Add(order);           // auto-tracked as Added
    // ...more changes across several aggregates — all just in-memory mutations for now...

    await uow.SaveChangesAsync(ct);  // ONE transaction: every tracked change flushed together, or none
}
```

**Takeaway:** you *mutate objects*; the Unit of Work figures out the minimal, correctly-ordered set of writes and commits them together. `SaveChanges`/`flush` is the "move all the boxes now" button.

**🧬 Pattern-DNA / related:** the [Unit of Work pattern](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work), whose inseparable companion is the [Identity Map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) (one instance per record, so tracking stays coherent). Its collection-shaped sibling is the [Repository](#repository).

**🐛 Pitfalls & smells:** a UoW spanning too much work (lock contention); sharing across threads; surprise auto-flushes. Note: an ORM [Session](#session) *is* effectively a Unit of Work + Identity Map.

**🌍 Real-world exemplars:** [Fowler — Unit of Work (PoEAA)](https://martinfowler.com/eaaCatalog/unitOfWork.html) · [SQLAlchemy — ORM data manipulation](https://docs.sqlalchemy.org/en/21/tutorial/orm_data_manipulation.html) · [MSDN — Unit of Work & persistence ignorance](https://learn.microsoft.com/en-us/archive/msdn-magazine/2009/june/the-unit-of-work-pattern-and-persistence-ignorance).

**🔗 Cross-refs:** wraps a batch of [Repository](#repository) writes; is the beating heart of a [Session](#session); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Context

**🎯 TL;DR:** An **ambient carrier of scoped information** you don't want to thread through every function call — *but be warned, this is the single most overloaded name in the industry.* ⚠️🏷️

**✅ When to use / 🚫 when NOT:** Use to carry **request/operation-scoped state** (ids, deadlines, cancellation, the current user) without parameter-drilling, or to scope a lifetime to one request/tree. Do *not* use "Context" without **qualifying which kind** — the word means at least four different things:

- **React `Context`** — a UI **state tree** shared down the component subtree.
- **Go `context.Context`** — a **cancellation + deadline** carrier (think `AbortSignal`).
- **Spring `ApplicationContext`** — the **IoC container** itself (that's [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection), not scoped state).
- **EF `DbContext`** — despite the name, really a [Unit of Work](#unit-of-work) + Identity Map.

**🧬 Structure:** an immutable-ish value object, passed by reference through a call chain, carrying scope + a cancellation signal.

Rust makes the "cancellation/deadline carrier" flavor explicit and honest — no magic ambient globals:

```rust
// "Context" is the MOST overloaded role name — always qualify WHICH kind. This is the request-scoped
// carrier flavor: it propagates a cancellation signal + deadline without parameter-drilling.
use std::time::Instant;
use tokio_util::sync::CancellationToken;

#[derive(Clone)]
pub struct RequestContext {
    pub request_id: String,
    pub deadline: Instant,
    cancel: CancellationToken,        // cooperative cancellation, in the spirit of Go's context.Context
}

impl RequestContext {
    pub fn is_cancelled(&self) -> bool {
        self.cancel.is_cancelled() || Instant::now() >= self.deadline
    }
}

async fn handle(ctx: &RequestContext) -> anyhow::Result<()> {
    if ctx.is_cancelled() {
        anyhow::bail!("request {} abandoned before work started", ctx.request_id);
    }
    // ...do the work, periodically re-checking ctx.is_cancelled() at await points...
    Ok(())
}
```

**Takeaway:** "Context" is fine — as long as you say *which* context. A carrier that mixes cancellation, DI, and UI state under one name is a design smell wearing a friendly label.

**🧬 Pattern-DNA / related:** the Context Object pattern (PoEAA) and Ambient Context; its concrete faces map to [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) (Spring) and to a [Unit of Work](#unit-of-work) (EF `DbContext`).

**🐛 Pitfalls & smells:** the top offender — never qualifying which kind; stuffing non-request-scoped values into Go context; an over-wide React Context causing re-render storms.

**🌍 Real-world exemplars:** [React Context (legacy docs)](https://legacy.reactjs.org/docs/context.html) · [Go context vs React (AbortSignal analogy)](https://dev.to/supriya-kotturu/gos-context-isnt-reacts-context-think-abortsignal-1h2e) · [Spring Context vs ApplicationContext](https://medium.com/@ujjawalr/spring-context-vs-applicationcontext-what-most-developers-miss-3783cc179eba).

**🔗 Cross-refs:** overlaps [Session](#session) (both scope a conversation) and the DI [Container](d-05-lifecycle-and-supervision.md#container); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Session

**🎯 TL;DR:** A **stateful conversation** with a resource, held open for a while — it remembers who you are, what you've touched, and what's still pending, then closes. 💬

**✅ When to use / 🚫 when NOT:** Use to track managed objects + pending changes across a **bounded conversation** (an ORM interaction, a connected DB session, a user's web session). Do *not* share a session across threads or transactions (corruption), and don't keep one alive forever holding a graph of entities (memory leak).

**🧬 Structure:** opens over a resource, holds an identity map + first-level cache + dirty-tracking, is bound to one transaction/thread, and *must* be closed. An ORM session = **[Unit of Work](#unit-of-work) + Identity Map**.

The lifetime *is* the contract — using entities after the session closes is the classic bug:

```csharp
// A Session is a stateful CONVERSATION with a resource: it holds an identity map (one instance per
// record), dirty-tracks changes, is bound to ONE transaction/thread, and must be closed.
using var session = sessionFactory.OpenSession();     // conversation begins
using var tx = session.BeginTransaction();

var position = session.Get<Position>(positionId);     // now managed by THIS session
position.AddFill(fill);                               // dirty-tracked inside the conversation — no explicit UPDATE

tx.Commit();                                          // flush the conversation's pending changes, then end it
// Touching `position` after the session closes = detached-entity land. The session's scope is its promise.
```

**Takeaway:** a Session is a Unit of Work with a *conversation lifetime* — its power (change tracking, caching) and its danger (thread-affinity, staleness) both flow from that one open-then-close scope.

**🧬 Pattern-DNA / related:** [Unit of Work](../part-c-design-patterns/c-05-enterprise-patterns.md#unit-of-work) + [Identity Map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) (the ORM-session core); a Context Object for the web-session flavor.

**🐛 Pitfalls & smells:** sharing a session across threads/transactions; a long-lived session pinning entities in memory; conflating a *web* session (user state) with an *ORM* session (persistence conversation).

**🌍 Real-world exemplars:** [Hibernate `Session` (Javadocs)](https://docs.hibernate.org/stable/orm/javadocs/org/hibernate/Session.html) · [Hibernate — Interacting (source)](https://github.com/hibernate/hibernate-orm/blob/fdef0a39/documentation/src/main/asciidoc/introduction/Interacting.adoc) · [SQLAlchemy — session basics (source)](https://github.com/sqlalchemy/sqlalchemy/blob/d3a85fbd/doc/build/orm/session_basics.rst).

**🔗 Cross-refs:** it's a [Unit of Work](#unit-of-work) with a lifetime, and a cousin of [Context](#context); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Registry

**🎯 TL;DR:** A **town directory** of named instances/services/artifacts — producers publish, consumers look up by name. Docker images, npm packages, service endpoints all live in one. 📇

**✅ When to use / 🚫 when NOT:** Use when **many producers and consumers must find named things** — container images, packages, service endpoints, schemas. Do *not* reach for a process-global mutable registry as a shortcut around real dependencies (read the caveat below), and don't confuse it with a [Catalog](#catalog) (metadata/governance) or a [Repository](#repository) (domain aggregates).

> ⚠️ **The Registry ↔ Service Locator ↔ DI caveat (read this).** A process-global "registry you resolve from" *is* the **Service Locator** pattern — and Service Locator is widely considered an **anti-pattern** versus [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection). Why? A Service Locator **hides** a component's dependencies (they're pulled from a global at runtime, invisible in the constructor), which hurts testability and makes coupling implicit. DI does the opposite: dependencies are **declared** and **injected**, so they're explicit and mockable. A *distribution* registry (Docker/npm — publish/pull artifacts across processes) is a legitimate, healthy use of the name; an *in-process* "grab your collaborators from a global registry" is the smell. Know which one you're building. 🚩

**🧬 Structure:** a keyed map of name → thing, with publish and resolve operations. Rust's `OnceLock` gives a clean global registry — and a perfect illustration of the hidden-coupling risk:

```rust
// A Registry is a well-known, named lookup that producers publish to and consumers resolve from.
// A process-GLOBAL registry is convenient — and a Service Locator in disguise: callers that resolve
// from it now depend on hidden global state (contrast: Dependency Injection makes deps explicit).
use std::collections::HashMap;
use std::sync::{OnceLock, RwLock};

static HANDLERS: OnceLock<RwLock<HashMap<&'static str, fn(&str) -> String>>> = OnceLock::new();

fn registry() -> &'static RwLock<HashMap<&'static str, fn(&str) -> String>> {
    HANDLERS.get_or_init(|| RwLock::new(HashMap::new()))
}

pub fn register(kind: &'static str, handler: fn(&str) -> String) {
    registry().write().unwrap().insert(kind, handler);      // publish
}

pub fn resolve(kind: &str) -> Option<fn(&str) -> String> {
    registry().read().unwrap().get(kind).copied()           // pull — the coupling to GLOBAL state is now invisible
}
```

**Takeaway:** as a cross-process **artifact/service directory**, a Registry is indispensable; as an **in-process global you resolve collaborators from**, it's a Service Locator — prefer injecting those dependencies instead.

**🧬 Pattern-DNA / related:** the Registry pattern (PoEAA, home in [enterprise patterns](../part-c-design-patterns/c-05-enterprise-patterns.md)) / Service Locator, as a [Facade](../part-c-design-patterns/c-02-structural.md#facade) over storage — deliberately contrasted with [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection).

**🐛 Pitfalls & smells:** the hidden-singleton in-process registry that couples everything to it; conflating a Registry (artifacts/instances) with a [Catalog](#catalog) (metadata) or a [Repository](#repository) (aggregates).

**🌍 Real-world exemplars:** [Gitea Container Registry](https://docs.gitea.com/usage/packages/container) · [OCI Distribution Spec](https://github.com/opencontainers/distribution-spec/blob/main/spec.md) · [distribution/distribution](https://github.com/distribution/distribution).

**🔗 Cross-refs:** vs [Catalog](#catalog) + [Repository](#repository) in the chooser; the DI alternative is [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection); serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Catalog

**🎯 TL;DR:** A **library card catalog** — it tells you *what data exists, where it lives, who owns it, and what shape it is*, but it does **not** hold the books themselves. 🗂️🔍

**✅ When to use / 🚫 when NOT:** Use for **discovery + governance across many stores** — schema, lineage, ownership, access policy, federation over external metastores. Do *not* mistake it for a [Store](#store) (the catalog holds *descriptions*, not the data) or a [Registry](#registry) (which holds the artifacts/instances themselves).

**🧬 Structure:** an index of asset entries with metadata; search runs over the metadata, and each entry *points* to the real store/location.

The give-away is that the catalog stores a `Location`, not the payload:

```csharp
// A Catalog is a queryable INDEX of available assets + their metadata (schema, owner, lineage).
// It powers discovery and governance; it does NOT hold the data — entries POINT to the real store.
public sealed record DatasetEntry(string Name, string Owner, string Schema, string Location);

public sealed class DataCatalog
{
    private readonly Dictionary<string, DatasetEntry> _entries = new();

    public void Register(DatasetEntry entry) => _entries[entry.Name] = entry;

    // Discovery: query the metadata; then follow `Location` to the actual Store. The catalog only describes.
    public IEnumerable<DatasetEntry> OwnedBy(string team) =>
        _entries.Values.Where(e => e.Owner == team);
}
```

**Takeaway:** a Catalog is a map, not the territory — it answers "what do we have and where?" so that governance, search, and lineage work across stores you don't want to centralize.

**🧬 Pattern-DNA / related:** a metadata [Facade](../part-c-design-patterns/c-02-structural.md#facade)/federation over many sources, with a [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) when a "foreign catalog" mirrors an external metastore; closely related to the [Registry](#registry).

**🐛 Pitfalls & smells:** catalog drift (metadata out of sync with the real source); confusing a Catalog (governance/metadata) with a Registry (artifacts) or a Store (the data itself).

**🌍 Real-world exemplars:** [Databricks — catalog federation](https://docs.databricks.com/aws/en/query-federation/catalog-federation) · [Databricks — Hive metastore federation](https://docs.databricks.com/aws/en/query-federation/hms-federation-concepts) · [AWS Glue Data Catalog federation](https://aws.amazon.com/blogs/big-data/access-databricks-unity-catalog-data-using-catalog-federation-in-the-aws-glue-data-catalog/).

**🔗 Cross-refs:** the description-indexing sibling of [Registry](#registry) and [Repository](#repository) in the chooser; serves [Lens 4](../00-start-here/00-03-the-decomposition-method.md) (organizing capabilities/assets).

## Snapshot

**🎯 TL;DR:** A **point-in-time photograph of state** — a disposable checkpoint you can rebuild anytime, used to skip expensive replay or to detect drift from a known-good baseline. 📸

**✅ When to use / 🚫 when NOT:** Use to **speed up rehydration** (fold a [Journal](#journal) up to sequence N, snapshot, resume from there), enable point-in-time recovery, or regression-detect serialized output (golden files). Do *not* treat a snapshot as the source of truth, and always keep it **safely deletable + rebuildable** from the log — a snapshot you can't discard is no longer a snapshot.

**🧬 Structure:** capture derived state + the sequence it covers; restore = seed from the snapshot, then replay only the events *after* it.

The safety property is the last comment — losing the snapshot must never lose the truth:

```csharp
// A Snapshot is a point-in-time capture of state — a disposable shortcut, always rebuildable from
// the log. Fold events up to N, snapshot, then on restore replay ONLY the tail after N.
public sealed record AccountSnapshot(long ThroughSeq, decimal Balance);

public static AccountSnapshot Capture(long throughSeq, Account account) =>
    new(throughSeq, account.Balance);                // cheap, derived, throwaway

public static Account Restore(AccountSnapshot snap, IEnumerable<object> tailEvents)
{
    var account = new Account();
    account.Seed(snap.Balance);                      // start from the checkpoint...
    foreach (var e in tailEvents) account.Apply(e);  // ...then replay ONLY events after ThroughSeq
    return account;                                  // if the snapshot is lost, replay-from-zero still works
}
```

**Takeaway:** a Snapshot is an *optimization*, never an authority — it must be regenerable from the [Journal](#journal), or you've turned a performance trick into a corruption risk.

**🧬 Pattern-DNA / related:** the [Memento](../part-c-design-patterns/c-03-behavioral.md#memento) pattern (capture/restore state) with a dash of [Prototype](../part-c-design-patterns/c-01-creational.md#prototype) (a copy of state); functionally it's a [Cache](#cache) of derived state.

**🐛 Pitfalls & smells:** trusting a stale snapshot as truth → silent corruption; not versioning the snapshot schema; a snapshot that can't be safely deleted and rebuilt from the log.

**🌍 Real-world exemplars:** [eventsourcing — snapshotting](https://eventsourcing.readthedocs.io/en/v5.0.0/topics/snapshotting.html) · [Event sourcing snapshots (KloudVin)](https://kloudvin.com/article/event-sourcing-aggregate-design-snapshots-projections/) · [Jest snapshot testing](https://jestjs.io/docs/30.0/snapshot-testing).

**🔗 Cross-refs:** the checkpoint member of the trio with [Ledger](#ledger) + [Journal](#journal); powers [e-04 trading signal engine](../part-e-combinations/e-04-case-trading-signal-engine.md) recovery; serves [Lens 2](../00-start-here/00-03-the-decomposition-method.md).

## 🎁 Takeaways

- **Names in this cluster look alike; their promises don't.** When two candidates both "hold things," return to the [chooser](#-how-to-choose-among-these): *Repository fronts a DB · Store owns state · Cache copies · Registry indexes instances · Catalog indexes descriptions.*
- **Ledger, Journal, Snapshot are a trio, not rivals** — an immutable log (Journal), a money-specialized log with derived balances (Ledger), and a disposable checkpoint over the log (Snapshot).
- **Role names are teams of [patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md).** Every entry named its Pattern-DNA — Repository=Repository+Facade, Cache=Proxy+Flyweight+Strategy, Pool=Object Pool, Ledger/Journal=Event Sourcing, UoW=Unit of Work+Identity Map, Snapshot=Memento.
- **"Context" is the industry's most overloaded name** — always say *which* kind (UI tree / cancellation carrier / IoC container / Unit of Work).
- **A global Registry is a Service Locator** — great for cross-process artifacts, a smell for in-process collaborators. Prefer [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection).

Next we leave the warehouses and head to the assembly line — the components whose job is to **transform and move data through**. 🏭

---

[← Prev: Boundaries & Access](d-02-boundaries-and-access.md) · **D · Lingo & Role Concepts → Data & State** · [Next: Transformation & Flow →](d-04-transformation-and-flow.md)
