---
title: "Concurrency Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-12"
summary: "The 29 workhorse concurrency patterns — from POSA2 service-framework classics (Active Object, Leader-Followers) through locking idioms (Scoped, Strategized, Double-Checked) and synchronizers (Barrier, Latch, Semaphore) to task-parallel topologies (Thread Pool, Fork-Join, Fan-Out Fan-In, Pipeline, Worker Pool), each mapped to the force it tames and a real Rust/Java/Go primitive."
---

[← Prev: Cloud & Distributed Patterns](c-11-cloud-and-distributed.md) · **C · Design Patterns → Concurrency Patterns** · [Next: Functional & Reactive Patterns →](c-13-functional-and-reactive.md)

# 🧵 Concurrency Patterns

Every other chapter in Part C is about arranging code in *space* — which box holds which responsibility. This chapter is about arranging code in **time**: who runs when, who waits for whom, and how two threads touch the same byte without corrupting it. 🏙️ In the software-city analogy this is the **traffic system** — the elevators, turnstiles, one-way signs, and work crews that let thousands of citizens move at once without a pileup. Get it right and the city hums; get it wrong and you get a deadlock at rush hour (and a 3 a.m. page 📟).

In [7-Lens](../00-start-here/00-03-the-decomposition-method.md) terms, these are still **Lens 6** ("absorb the variation") — but the variation they absorb is the *execution axis* surfaced by **Lens 2**: "this work happens concurrently, and the timing is the thing that changes." Each pattern is a pre-baked answer to one timing question — *how do I serialize access? how do I wait for N things? how do I keep workers busy?* — so you reach for a named primitive instead of hand-rolling a race condition. 🎲

> 🗺️ **Already homed elsewhere — don't look for them here.** The message-passing concurrency patterns live in v1: **[Actor](c-06-messaging-and-concurrency.md#actor)**, **[Reactor](c-06-messaging-and-concurrency.md#reactor)**, **[Proactor](c-06-messaging-and-concurrency.md#proactor)**, and **[Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer)** are all in [c-06](c-06-messaging-and-concurrency.md). *Extension Interface* is the same thing as [Extension Object](c-08-gof-variants-and-lesser-known.md#extension-object) in [c-08](c-08-gof-variants-and-lesser-known.md). This file covers the other 29.

> ⚠️ **Name-clash alert — "Pipeline" is overloaded.** This file's **[Pipeline](#pipeline)** means *concurrent staged workers connected by channels* (throughput via parallelism). That is **not** the EIP data-integration [Pipes and Filters](c-10-enterprise-integration-patterns.md#pipes-and-filters), **not** the FP [Function Composition](c-13-functional-and-reactive.md#function-composition), and **not** the [Pipeline role name](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) in Part D. Same word, four different jobs — link the right one.

## 🧭 How to choose among these

The 29 cluster into eight jobs. Find your force, jump to the tool:

| The force you're feeling | Reach for | Family |
| --- | --- | --- |
| "Method calls should return instantly and run later on their own thread." | [Active Object](#active-object) · [Half-Sync Half-Async](#half-sync-half-async) | Service framework (POSA2) |
| "A pool of I/O threads should share one event source without a bottleneck." | [Leader-Followers](#leader-followers) · [Acceptor-Connector](#acceptor-connector) | Service framework (POSA2) |
| "I need to plug handlers / swap components into a framework's flow." | [Interceptor](#interceptor) · [Component Configurator](#component-configurator) · [Wrapper Facade](#wrapper-facade) | Service framework (POSA2) |
| "How do I correlate an async result back to its request?" | [Asynchronous Completion Token](#asynchronous-completion-token) · [Thread-Specific Storage](#thread-specific-storage) | Async plumbing |
| "How do I *hold* and *release* a lock safely / flexibly?" | [Scoped Locking](#scoped-locking) · [Strategized Locking](#strategized-locking) · [Thread-Safe Interface](#thread-safe-interface) · [Monitor Object](#monitor-object) | Locking idioms |
| "Lazy-init or read-heavy shared state without a data race." | [Double-Checked Locking](#double-checked-locking) · [Read-Write Lock](#read-write-lock) | Locking idioms |
| "A call must wait for — or bail on — a state condition." | [Guarded Suspension](#guarded-suspension) · [Balking](#balking) | State coordination |
| "Make N threads rendezvous / count down / cap concurrency." | [Barrier](#barrier) · [Latch](#latch) · [Semaphore](#semaphore) | Synchronizers |
| "Run many tasks in parallel and reuse the machinery." | [Thread Pool](#thread-pool) · [Worker Pool](#worker-pool) · [Fork-Join](#fork-join) · [Work Stealing](#work-stealing) · [Future and Promise](#future-and-promise) | Task parallelism |
| "Shape a dataflow across concurrent stages." | [Fan-Out Fan-In](#fan-out-fan-in) · [Pipeline](#pipeline) | Dataflow topology |
| "Make sharing safe by never mutating." | [Immutable Object](#immutable-object) · [Copy-on-Write](#copy-on-write) | Immutability |

The three **flagship** entries with full, traceable code are [Double-Checked Locking](#double-checked-locking) (the correct-vs-broken lesson), [Future and Promise](#future-and-promise), and [Worker Pool](#worker-pool). The rest are dictionary entries: intuition → when → DNA → pitfall → cross-refs.

---

## Active Object

🎯 **One-liner:** A butler who takes your order at the door and cooks it in the back — the call returns immediately, the work runs later on the object's *own* thread. 🤵

**Use when / not:** Use to decouple method *invocation* from method *execution* so callers never block on a slow object (GUI event threads, device controllers, actor-like services). Avoid when the call is cheap or must return a real value synchronously — the queue + result-handle machinery is pure overhead then.

**Structure:** A public *proxy* enqueues a *method request* onto a *scheduler*; a dedicated *servant thread* dequeues and runs it, delivering the result via a [Future](#future-and-promise).

**Pattern-DNA:** Command (each call is a reified request) + [Future and Promise](#future-and-promise) + a [Thread-Safe](#thread-safe-interface) queue. It's the OO ancestor of the [Actor](c-06-messaging-and-concurrency.md#actor) model.

**Pitfall:** The request queue is an unbounded memory leak waiting to happen — bound it and decide a back-pressure policy (block vs drop). One servant thread also serializes everything, so a slow request stalls the queue.

**See:** [Actor](c-06-messaging-and-concurrency.md#actor) · [Monitor Object](#monitor-object) (its sibling — Active Object runs in its *own* thread, Monitor Object runs in the *caller's*). Exemplars: [actix](https://actix.rs/) actors, ACE `ACE_Task`, Java `ExecutorService`-backed services.

## Monitor Object

🎯 **One-liner:** A meeting room with one key and a "please wait" bench — only one thread runs a method at a time, and threads that can't proceed sleep on a condition until signaled. 🔑

**Use when / not:** Use when several threads call the same object and you want mutual exclusion **plus** condition-based waiting all owned by the object itself (bounded buffers, connection pools). Avoid for pure data-parallel work (no shared mutable state → no monitor needed) or when a lock-free structure fits.

**Structure:** One lock guards all synchronized methods; one or more *condition variables* let a thread release the lock and sleep until another thread signals the condition.

**Pattern-DNA:** Mutex + Condvar; the caller's thread does the work (contrast [Active Object](#active-object)). Underpins [Guarded Suspension](#guarded-suspension) and [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer).

**Looks like:** Java `synchronized` methods with `wait()`/`notifyAll()`; Rust `std::sync::{Mutex, Condvar}` bundled in one struct.

**Pitfall:** `notify()` (one) vs `notifyAll()` (all) — using `notify` with multiple distinct conditions loses wakeups. Always re-check the predicate in a `while` loop (spurious wakeups are real).

**See:** [Guarded Suspension](#guarded-suspension) · [Thread-Safe Interface](#thread-safe-interface).

## Half-Sync Half-Async

🎯 **One-liner:** A restaurant with a frantic host stand (async I/O) and a calm kitchen (sync workers), connected by an order rail (a queue) so neither side blocks the other. 🍽️

**Use when / not:** Use to keep a small async layer (event loop, interrupt handler) responsive by handing real work to synchronous worker threads over a queue — the canonical shape of most network servers and OS kernels. Avoid when the whole app is either uniformly async or uniformly blocking; the extra layer earns nothing.

**Structure:** *Async layer* (demultiplexes events, never blocks) → *queueing layer* (a thread-safe buffer) → *sync layer* (worker threads that may block freely).

**Pattern-DNA:** [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) queue joining a [Reactor](c-06-messaging-and-concurrency.md#reactor)/[Proactor](c-06-messaging-and-concurrency.md#proactor) front to a [Thread Pool](#thread-pool) back. tokio itself is this: an async reactor + a blocking worker pool via `spawn_blocking`.

**Pitfall:** The hand-off queue is the coupling point — an unbounded queue turns a latency spike into an OOM; size it and apply [back-pressure](c-13-functional-and-reactive.md#backpressure).

**See:** [Leader-Followers](#leader-followers) (an alternative that skips the hand-off) · POSA2 exemplar: [Schmidt's POSA](https://www.dre.vanderbilt.edu/~schmidt/POSA/).

## Leader-Followers

🎯 **One-liner:** A taxi rank where one cab is "up next" at the curb (the leader) while the rest idle; when the leader grabs a fare it promotes a follower and drives off. 🚕

**Use when / not:** Use in high-performance I/O servers to let a *pool* of threads take turns owning the single event source — no dedicated demux thread, no hand-off queue, so the thread that detects an event also processes it (great cache locality). Avoid when work items are long-running (the leader can't promote fast enough) — prefer [Half-Sync Half-Async](#half-sync-half-async) then.

**Structure:** Threads share one event source; exactly one is *leader* (waiting on the source), the rest are *followers*. The leader, on getting an event, promotes a follower to leader, then processes its event itself.

**Pattern-DNA:** A [Thread Pool](#thread-pool) + a leader-election lock; avoids the [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) hop that Half-Sync/Half-Async pays.

**Pitfall:** Complex promotion logic; a stall while processing means no leader is watching the source — mitigated by handing off long jobs to a separate pool.

**See:** ACE `TP_Reactor`; POSA2. Contrast [Half-Sync Half-Async](#half-sync-half-async).

## Thread-Specific Storage

🎯 **One-liner:** A private locker for every worker — looks like a global variable, but each thread transparently sees its *own* copy, so there's nothing to lock. 🔐

**Use when / not:** Use to give per-thread context (request ID, DB transaction, `errno`, a scratch buffer) global-style access without sharing or synchronization. Avoid it as a lazy back door for passing arguments — hidden thread-local state is invisible coupling, and it breaks the moment work migrates across threads (async tasks, thread pools!).

**Structure:** A key maps to a per-thread slot; reads/writes go to the calling thread's slot.

**Pattern-DNA:** The concurrency form of a scoped [Singleton](c-01-creational.md#singleton) — one instance *per thread* instead of per process.

**Looks like:** Rust `thread_local!`; Java `ThreadLocal<T>`; POSIX `pthread_key_create`; Go — deliberately absent (Go pushes you to pass `context.Context`).

**Pitfall:** ☠️ In async runtimes a task can resume on a *different* worker thread, so thread-locals silently read the wrong value — use task-local storage (`tokio::task_local!`) instead.

**See:** [Asynchronous Completion Token](#asynchronous-completion-token) (the explicit alternative for carrying context).

## Wrapper Facade

🎯 **One-liner:** A clean OO doorknob bolted onto a raw C API — turns `pthread_mutex_init/lock/unlock` (and its error codes) into a tidy `Mutex` object that can't be misused. 🚪

**Use when / not:** Use to encapsulate tedious, error-prone low-level OS/concurrency calls behind a cohesive, type-safe, RAII-friendly class. Avoid adding a wrapper that just renames functions without adding safety or cohesion — that's ceremony, not abstraction.

**Structure:** A class holds the OS handle and exposes intention-revealing methods; construction/destruction manage the resource lifecycle.

**Pattern-DNA:** A concurrency-flavored [Facade](c-02-structural.md#facade) — same "simpler door over a messy subsystem" intent, applied to system APIs. Enables [Scoped Locking](#scoped-locking).

**Pitfall:** Leaky wrappers that expose the raw handle re-admit every bug you were hiding; keep the primitive private.

**See:** [Facade](c-02-structural.md#facade). Exemplars: Rust `std::sync::Mutex`/`std::thread` (wrappers over OS primitives), ACE wrapper facades, C++ `std::thread`.

## Component Configurator

🎯 **One-liner:** A stage crew that can swap the set mid-performance — load, initialize, reconfigure, and unload service components at runtime without stopping the app. 🎭

**Use when / not:** Use when services must be deployed, reconfigured, or hot-swapped dynamically (plugin hosts, app servers, feature modules). Avoid for statically wired apps where a restart is cheap — dynamic loading adds versioning and lifecycle hazards you don't need.

**Structure:** A common component interface (`init`/`fini`/`suspend`/`resume`) + a *configurator* that loads implementations (often from config) and manages their lifecycle.

**Pattern-DNA:** Runtime [Dependency Injection](c-01-creational.md#dependency-injection) + [Strategy](c-03-behavioral.md#strategy) chosen at load time; a lifecycle-aware [Component Configurator role](../part-d-lingo-concepts/d-07-construction-and-assembly.md#configurator).

**Pitfall:** Hot-unloading a component while requests are in flight → use-after-free / dangling handlers; you need reference counting or a drain phase.

**See:** [Dependency Injection](c-01-creational.md#dependency-injection). Exemplars: ACE Service Configurator, OSGi, Java `ServiceLoader`.

## Interceptor

🎯 **One-liner:** Airport security lanes bolted onto the concourse — the framework runs your out-of-band handlers before/after its normal event flow without you touching the core. 🛂

**Use when / not:** Use to let applications register hooks into a framework's processing (logging, auth, tracing, metrics) at well-defined points. Avoid when a plain [Decorator](c-02-structural.md#decorator) or one explicit call suffices — an interceptor chain adds indirection and ordering subtleties.

**Structure:** The framework exposes *interception points*; apps register *interceptors* invoked by a *dispatcher* at those points, often carrying a shared context object.

**Pattern-DNA:** [Chain of Responsibility](c-03-behavioral.md#chain-of-responsibility) + [Observer](c-03-behavioral.md#observer); it is also the [Interceptor role name](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) and the engine behind [Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware).

**Pitfall:** Order-dependence and silent failures — one throwing interceptor can abort the whole chain; define ordering and error semantics explicitly.

**See:** [Interceptor role](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor). Exemplars: gRPC interceptors, servlet filters, [tower](https://docs.rs/tower/) `Layer`, CORBA portable interceptors.

## Acceptor-Connector

🎯 **One-liner:** The concierge (acceptor) who greets arrivals and the valet (connector) who goes out to fetch — either way, once the link is up, the *same* service handler takes over. 🛎️

**Use when / not:** Use in networked systems to separate the mechanics of *establishing* a connection (passive accept vs active connect) from the *service* that uses it, so the service code is identical for inbound and outbound links. Avoid for one-off connections where the ceremony outweighs the reuse.

**Structure:** An *Acceptor* passively accepts and creates+activates a service handler; a *Connector* actively connects and does the same; both hand off to a shared *service handler* type.

**Pattern-DNA:** [Factory Method](c-01-creational.md#factory-method) for handlers + [Reactor](c-06-messaging-and-concurrency.md#reactor)-driven activation; frequently paired with [Half-Sync Half-Async](#half-sync-half-async).

**Pitfall:** Connection setup can fail or hang asynchronously — the connector needs timeouts and retry (see [Retry and Backoff](c-07-resilience-and-integration.md#retry-and-backoff)), not just a happy path.

**See:** Exemplars: ACE `ACE_Acceptor`/`ACE_Connector`; conceptually tokio `TcpListener::accept` vs `TcpStream::connect` feeding one handler.

## Asynchronous Completion Token

🎯 **One-liner:** The coat-check ticket 🎟️ — you hand off an operation and keep a token; when the result arrives later, the token tells you *which* request it belongs to and what to do next.

**Use when / not:** Use when a single async endpoint completes many overlapping operations and you must dispatch each completion to the right handler/state (I/O completion ports, correlation IDs on message replies). Avoid when a [Future](#future-and-promise) already carries the continuation — the future *is* your ACT then.

**Structure:** The initiator attaches a token (opaque to the service) to the request; the service returns it verbatim on completion; the initiator uses it to demux.

**Pattern-DNA:** An explicit alternative to [Thread-Specific Storage](#thread-specific-storage) for carrying context across an async boundary; the correlation-ID cousin of [Correlation Identifier](c-10-enterprise-integration-patterns.md#correlation-identifier).

**Pitfall:** Tokens that embed raw pointers become dangling if the initiator dies first; prefer handles/IDs validated on completion.

**See:** [Future and Promise](#future-and-promise). Exemplars: Windows `OVERLAPPED`, ACE ACT, message `correlationId`.

## Scoped Locking

🎯 **One-liner:** A lock that auto-unlocks when it falls out of scope — like a spring-loaded door that shuts itself, so you can never forget to close it, even on the panic path. 🚪

**Use when / not:** Use *always* in RAII languages: bind lock acquisition to a block scope so the lock releases on every exit — normal return, early return, or unwind. Avoid manual `lock()`/`unlock()` pairs entirely; they leak locks on the exception/early-return path.

**Structure:** Constructor acquires, destructor releases; the guard object's lifetime *is* the critical section.

**Pattern-DNA:** RAII applied to a mutex; the enabling idiom under [Monitor Object](#monitor-object) and [Thread-Safe Interface](#thread-safe-interface).

**Looks like:** Rust returns a `MutexGuard` from `lock()` that unlocks on `Drop`; C++ `std::lock_guard`/`std::scoped_lock`.

**Pitfall:** In Rust, holding a `MutexGuard` across an `.await` can deadlock a single-threaded runtime and makes the future `!Send` — drop the guard before awaiting, or use `tokio::sync::Mutex`.

**See:** [Strategized Locking](#strategized-locking) · [Read-Write Lock](#read-write-lock).

## Strategized Locking

🎯 **One-liner:** Locking as a swappable part — the same component compiles with a real mutex in production and a no-op lock in single-threaded tests. 🔧

**Use when / not:** Use when the *same* component must run under different synchronization policies (thread-safe vs single-threaded vs reader-writer) chosen without rewriting the component. Avoid over-parameterizing — most code just needs one lock; add the strategy only when you truly have multiple deployment modes.

**Structure:** The component is generic over a lock type (or holds a lock strategy object) and does all synchronization through that abstraction.

**Pattern-DNA:** [Strategy](c-03-behavioral.md#strategy) specialized to the locking concern; often a compile-time generic (zero-cost) rather than a runtime object.

**Looks like:** C++ `template <class LOCK>` policy classes / `ACE_Guard<LOCK>`; Rust: generic over a `Lock` trait, or picking `std::sync::Mutex` vs a null lock via a type parameter.

**Pitfall:** A "null lock" strategy silently disables safety — make it impossible to select in a multithreaded build.

**See:** [Scoped Locking](#scoped-locking) · [Thread-Safe Interface](#thread-safe-interface).

## Thread-Safe Interface

🎯 **One-liner:** Lock at the front door, never in the back rooms — *public* methods acquire the lock, *private* methods assume it's already held, so the object never deadlocks by re-locking itself. 🚧

**Use when / not:** Use to prevent self-deadlock and double-locking in a [Monitor Object](#monitor-object): every entry point locks once, and internal helpers (which public methods call) never re-acquire. Avoid the discipline only in trivial objects with a single method — but the rule scales down harmlessly.

**Structure:** `public fn f() { lock(); f_i(); }` where `f_i()` is the unlocked implementation that other locked methods may also call.

**Pattern-DNA:** Convention layered on [Scoped Locking](#scoped-locking); avoids the need for (slower, subtler) recursive mutexes.

**Pitfall:** A public method calling another *public* method re-enters the lock → deadlock (non-recursive mutex) or hidden double work. Route internal calls to the `_i` versions.

**See:** [Monitor Object](#monitor-object) · [Guarded Suspension](#guarded-suspension).

## Double-Checked Locking

🎯 **One-liner:** "Is the coffee made? No → grab the one kitchen key, check *again* (someone may have just made it), and only then brew." ☕ A fast unlocked check guards a slow locked initialization.

**Use when / not:** Use to lazily initialize an expensive shared singleton so the common case (already initialized) pays *no* lock cost, and only the first-time race takes the lock. Avoid hand-rolling it — this is the pattern most famous for being written *wrong* for a decade. Modern languages ship a correct primitive; **use that**.

This is the classic **correct-vs-broken** lesson. First, the naïve version that looks right and is a data race:

```rust
use std::sync::Mutex;

struct Broken {
    // ❌ A plain Option guarded by an unsynchronized read is a DATA RACE.
    // Thread A may publish a half-constructed value; thread B's fast-path
    // read can observe the pointer set BEFORE the pointee's fields are
    // visible (no happens-before edge). This is UB in Rust and was the
    // notorious flaw in pre-JMM Java DCL.
    cache: *mut String,
    init_lock: Mutex<()>,
}

impl Broken {
    fn get(&self) -> &str {
        if self.cache.is_null() {          // 1st check — UNSYNCHRONIZED read 💥
            let _g = self.init_lock.lock().unwrap();
            if self.cache.is_null() {      // 2nd check — under the lock
                // publish pointer... but readers on the fast path have no
                // memory barrier, so they may see a torn / stale view.
            }
        }
        unsafe { &*self.cache }            // 👈 undefined behavior
    }
}
```

Now the **correct** version. Rust gives you the double-checked pattern as a safe, race-free primitive — you don't write the barriers yourself:

```rust
use std::sync::OnceLock;

struct Config {
    endpoint: String,
    max_conns: u32,
}

// `OnceLock` IS double-checked locking done right: a lock-free fast path
// once initialized, a lock only for the first-ever initialization, and the
// correct release/acquire fences so every reader sees a fully-built value.
static CONFIG: OnceLock<Config> = OnceLock::new();

fn config() -> &'static Config {
    CONFIG.get_or_init(|| {
        // Runs at most once, even under a thundering herd of threads.
        Config { endpoint: load_endpoint(), max_conns: 64 }
    })
}

fn load_endpoint() -> String {
    std::env::var("ENDPOINT").unwrap_or_else(|_| "https://api.local".into())
}
```

**Takeaway:** The pattern is sound; hand-writing it is a footgun. `get_or_init` performs the two checks and the memory ordering for you — the fast path is a single atomic load, and initialization happens exactly once. Prefer the language primitive every time; reserve manual atomics for when you've profiled and proven you need them.

**Pattern-DNA:** Lazy [Singleton](c-01-creational.md#singleton) + [Guarded Suspension](#guarded-suspension) on the "not yet initialized" condition, made correct by acquire/release ordering.

**Pitfall:** Rolling your own with a non-atomic flag or `Relaxed` ordering. Also: `get_or_init` runs the closure on one thread while others block — keep it non-reentrant (don't call `config()` inside the initializer).

**See:** [Immutable Object](#immutable-object) · Exemplars: Rust [`std::sync::OnceLock`/`LazyLock`](https://doc.rust-lang.org/std/sync/struct.OnceLock.html), [`once_cell`](https://docs.rs/once_cell/), C++11 "magic statics," Java `volatile` DCL / holder idiom.

## Guarded Suspension

🎯 **One-liner:** "Wait here until your table is ready." A method that needs a precondition parks the caller (releasing the lock) and wakes it only when the condition becomes true. ⏳

**Use when / not:** Use when an operation is valid only in a certain state and the caller *should block* until that state arrives (take-from-empty-queue, borrow-from-empty-pool). Avoid when the caller shouldn't wait — use [Balking](#balking) (return now) or a timeout instead.

**Structure:** `while !predicate { condvar.wait(guard) }` — re-check under the lock after every wakeup, then proceed.

**Pattern-DNA:** The waiting half of a [Monitor Object](#monitor-object); the consumer side of [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer).

**Looks like:** Java `while(!ready) wait();`; Rust `let guard = cv.wait_while(guard, |s| !s.ready).unwrap();`.

**Pitfall:** `if` instead of `while` → spurious wakeups let a thread proceed with the predicate still false. Always loop.

**See:** [Balking](#balking) (the "don't wait" twin) · [Latch](#latch).

## Balking

🎯 **One-liner:** The elevator that ignores the button if the doors are already closing — if the object isn't in a state to act, the call returns immediately instead of waiting. 🛗

**Use when / not:** Use when a repeated or ill-timed call should be a cheap no-op rather than a block or error (idempotent `start()`, "already saving," "already connected"). Avoid when the caller genuinely needs the operation to *eventually* happen — then [Guarded Suspension](#guarded-suspension) (wait) is correct.

**Structure:** Check state under the lock; if not ready, return (a sentinel / `false` / do nothing) at once; otherwise transition and act.

**Pattern-DNA:** The non-blocking complement to [Guarded Suspension](#guarded-suspension); a [Balking](#balking) `start()` is really a tiny state machine ([State](c-03-behavioral.md#state)).

**Looks like:** Rust `try_lock()` returning `Err(WouldBlock)`; a `AtomicBool::compare_exchange` guarding one-time start.

**Pitfall:** Silent balking hides bugs — if callers *think* the action ran, return a clear signal (`bool`/`enum`) so they can react.

**See:** [Guarded Suspension](#guarded-suspension) · [Balking pattern](https://en.wikipedia.org/wiki/Balking_pattern).

## Read-Write Lock

🎯 **One-liner:** A museum exhibit where any number can *look* at once, but the moment a curator needs to *rearrange* it, everyone else is cleared out. 🖼️ Many readers OR one writer — never both.

**Use when / not:** Use for read-heavy shared state where reads vastly outnumber writes and reads are non-trivial (caches, config, routing tables). Avoid when writes are frequent (a plain [Mutex](#monitor-object) is faster and simpler) or the critical section is tiny — RW locks have higher overhead per acquire.

**Structure:** `read()` grants a shared guard (many concurrent); `write()` grants an exclusive guard (blocks all readers and writers).

**Looks like:**

```rust
use std::sync::RwLock;
use std::collections::HashMap;

let routes: RwLock<HashMap<String, String>> = RwLock::new(HashMap::new());

// Many concurrent readers — cheap shared access.
if let Some(target) = routes.read().unwrap().get("/health") {
    serve(target);
}

// One exclusive writer — blocks readers only for the update.
routes.write().unwrap().insert("/v2".into(), "svc-b".into());
```

**Pattern-DNA:** A refinement of the [Monitor Object](#monitor-object) lock that splits access by intent; the primitive behind many [Immutable Object](#immutable-object)+swap and [Copy-on-Write](#copy-on-write) alternatives.

**Pitfall:** ⚠️ Writer starvation under a steady stream of readers (choose a writer-preferring impl like `parking_lot::RwLock`); and in async code, holding a `read()`/`write()` guard across `.await` risks deadlock — use `tokio::sync::RwLock` and keep guards short. If reads dominate *and* the value is cheap to clone, prefer swapping an `Arc<T>` ([Immutable Object](#immutable-object)) for lock-free reads.

**See:** [Immutable Object](#immutable-object) · [Copy-on-Write](#copy-on-write) · Exemplars: `std::sync::RwLock`, [`parking_lot`](https://docs.rs/parking_lot/), Java `ReentrantReadWriteLock`.

## Thread Pool

🎯 **One-liner:** A standing crew of workers on the clock — hand them tasks all day; you never pay the (steep) cost of hiring and firing a thread per job. 👷

**Use when / not:** Use to bound and reuse threads across many short tasks, capping concurrency and amortizing thread-creation cost. Avoid one-thread-per-request designs under load (context-switch thrash, memory blowup) and avoid running *blocking* work on an *async* runtime's core pool (starves the reactor — use a dedicated blocking pool).

**Structure:** A fixed/elastic set of worker threads pull tasks from a shared queue until shutdown.

**Pattern-DNA:** [Object Pool](c-01-creational.md#object-pool) applied to threads + a [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) task queue; the substrate under [Worker Pool](#worker-pool), [Fork-Join](#fork-join), and [Work Stealing](#work-stealing). It is the [Thread Pool role](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#thread-pool).

**Pitfall:** Sizing — too few threads underutilize; too many thrash. CPU-bound ≈ #cores; I/O-bound can go higher. An unbounded task queue reintroduces the memory blowup you were avoiding.

**See:** [Worker Pool](#worker-pool) (the channel-fed variant) · Exemplars: Java `ThreadPoolExecutor`, [rayon](https://docs.rs/rayon/), the [`threadpool`](https://docs.rs/threadpool/) crate, tokio's worker threads.

## Future and Promise

🎯 **One-liner:** A restaurant pager that buzzes when your order's ready. 📟 The **future** is the pager (a read-only handle to a value that isn't here *yet*); the **promise** is the kitchen's write-once slot that fulfills it.

**Use when / not:** Use to represent an async result as a first-class value you can pass around, compose, and await — the backbone of every modern async runtime. Avoid manual promise plumbing when a plain `async fn` already returns a future for you; reach for an explicit promise only to bridge callback APIs or to hand a result across tasks.

Here's the two-sided shape in Rust — a `oneshot` channel *is* a promise/future pair, and `async fn` produces composable futures:

```rust
use tokio::sync::oneshot;

// The classic split: a write-once PROMISE (tx) and a read-once FUTURE (rx).
// Useful for bridging a callback / another task back into async/await.
async fn spawn_and_await_result() -> u64 {
    let (tx, rx) = oneshot::channel::<u64>();

    // Producer task fulfills the promise exactly once.
    tokio::spawn(async move {
        let answer = expensive_compute().await;
        let _ = tx.send(answer); // Err only if the receiver was dropped.
    });

    // Consumer awaits the future — yields the runtime until fulfilled.
    rx.await.expect("producer dropped the promise without sending")
}

// `async fn` returns an opaque Future you can compose without any channel.
async fn expensive_compute() -> u64 {
    // ...await sub-futures, do work...
    42
}

// Futures compose: run two concurrently and join their results.
async fn both() -> (u64, u64) {
    let a = expensive_compute();
    let b = expensive_compute();
    tokio::join!(a, b) // polls both on one task; not the same as spawning.
}
```

**What you're looking at:** `oneshot` gives you the textbook promise (`tx`, fulfilled once) and future (`rx`, awaited once). But note the idiomatic Rust twist: most of the time you *don't* create a promise at all — an `async fn` already hands back a `Future`, and combinators like `join!`/`select!` compose them. Rust futures are **lazy** (they do nothing until polled/awaited), unlike JS Promises which are **eager** (they start immediately). **Takeaway:** model async results as values; only reach for an explicit promise (`oneshot`) to bridge a boundary.

**Pattern-DNA:** The return-value half of [Active Object](#active-object) and the composition unit of every task-parallel pattern here; the async cousin of [Guarded Suspension](#guarded-suspension) (awaiting = suspending on "value ready").

**Pitfall:** In Rust, a future that's never `.await`ed never runs (silent no-op). Dropping the `oneshot` receiver makes the sender's `send` fail — handle it. Don't confuse `join!` (concurrent on one task) with `spawn` (parallel across the pool).

**See:** [Fork-Join](#fork-join) · [Fan-Out Fan-In](#fan-out-fan-in) · Exemplars: Rust [`std::future::Future`](https://doc.rust-lang.org/std/future/trait.Future.html) / `tokio::sync::oneshot`, JS `Promise`, Java `CompletableFuture`.

## Fork-Join

🎯 **One-liner:** Divide-and-conquer with a work crew — split the job in half, hand each half to a worker (fork), then combine their answers when both finish (join). 🌳

**Use when / not:** Use for recursively decomposable, CPU-bound work where subproblems are independent (parallel sort/reduce, tree/array processing). Avoid when subtasks are tiny (fork overhead dominates — set a sequential cutoff) or when they share mutable state / do blocking I/O.

**Structure:** `if small enough: solve directly; else: fork(left); fork(right); join both; combine`.

**Looks like:** Rust `rayon::join(|| solve(l), || solve(r))`; `std::thread::scope` for borrowing stack data; Java `ForkJoinPool` / `RecursiveTask`.

**Pattern-DNA:** [Divide and Conquer] realized on a [Thread Pool](#thread-pool); efficient scheduling comes from [Work Stealing](#work-stealing). Each fork is a [Future](#future-and-promise).

**Pitfall:** No sequential cutoff → millions of micro-tasks and negative speedup. Also beware false sharing when siblings write adjacent memory.

**See:** [Work Stealing](#work-stealing) · [Fan-Out Fan-In](#fan-out-fan-in). Exemplar: [rayon](https://docs.rs/rayon/).

## Barrier

🎯 **One-liner:** A group hike rule: everyone waits at the checkpoint until the *whole* party arrives, then you all set off together. 🥾 A reusable rendezvous for N threads.

**Use when / not:** Use in phased/iterative parallel algorithms where every worker must finish phase *k* before anyone starts phase *k+1* (simulations, matrix steps, BSP). Avoid for one-shot "wait for completion" — that's a [Latch](#latch); and avoid if workers finish at wildly different times (the fast ones idle).

**Structure:** N threads each call `wait()`; all block until the N-th arrives, then all release. Reusable across phases (unlike a latch).

**Looks like:** Rust `std::sync::Barrier::new(n)` then `barrier.wait()` in each thread; pthreads `pthread_barrier_t`.

**Pattern-DNA:** A cyclic counting rendezvous; the phase-synchronization sibling of the one-shot [Latch](#latch).

**Pitfall:** If one worker dies before calling `wait()`, everyone hangs forever — pair with timeouts or supervision. Miscounting N deadlocks the whole cohort.

**See:** [Latch](#latch) · [Fork-Join](#fork-join).

## Latch

🎯 **One-liner:** A starting gate that opens exactly once — threads wait behind it until a counter hits zero, then it stays open forever. 🏁 (One-shot; a [Barrier](#barrier) resets, a latch doesn't.)

**Use when / not:** Use for one-time "wait until N things are done / until go signal": startup that blocks until all services are ready, or a test that releases many threads at once. Avoid for repeated phase sync (use a [Barrier](#barrier)).

**Structure:** Initialize a count; `count_down()` decrements; `await()` blocks until the count reaches zero, after which all waiters proceed and future `await()`s return instantly.

**Looks like:** Java `CountDownLatch(n)` + `countDown()`/`await()`. Rust has no stdlib latch — emulate with an `Arc` whose last-clone-drop signals a [`Notify`](https://docs.rs/tokio/latest/tokio/sync/struct.Notify.html), a counting `Condvar`, or a `oneshot` for the 1→0 case.

**Pattern-DNA:** A monotone counter + [Guarded Suspension](#guarded-suspension) on "count == 0."

**Pitfall:** A missed `count_down()` on an error path → permanent hang; decrement in a `finally`/`Drop`.

**See:** [Barrier](#barrier) · [Semaphore](#semaphore) · Exemplar: [`CountDownLatch`](https://docs.oracle.com/javase/8/docs/api/java/util/concurrent/CountDownLatch.html).

## Semaphore

🎯 **One-liner:** A nightclub with a bouncer and exactly N wristbands — you get in only if a permit is free, and you hand it back on the way out. 🎫 Caps concurrency at N.

**Use when / not:** Use to bound concurrent access to a limited resource (DB connections, in-flight HTTP calls, file handles) — a counting semaphore of N permits. Avoid it as a plain mutex (a binary semaphore *can* be, but a [Mutex](#monitor-object) expresses "one owner" more clearly and tracks ownership).

**Structure:** `acquire()` takes a permit (blocking if none free); `release()`/dropping the permit returns it.

**Looks like:** Rust `tokio::sync::Semaphore::new(n)` → `let _permit = sem.acquire().await?;` (permit released on drop — [Scoped Locking](#scoped-locking) style); Java `Semaphore`.

**Pattern-DNA:** Counting [Guarded Suspension](#guarded-suspension) on "permits > 0"; the throttling core behind [Rate Limiter](c-07-resilience-and-integration.md#rate-limiter) and the [Semaphore role](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#semaphore) (see also [Breaker](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#breaker)).

**Pitfall:** Acquire-without-release (forgotten on an error path) permanently shrinks capacity — use RAII permits. Over-large N defeats the purpose.

**See:** [Rate Limiter](c-07-resilience-and-integration.md#rate-limiter) · [Bulkhead](c-07-resilience-and-integration.md#bulkhead) · Exemplar: [`tokio::sync::Semaphore`](https://docs.rs/tokio/latest/tokio/sync/struct.Semaphore.html).

## Immutable Object

🎯 **One-liner:** A printed photograph — once developed, nobody can alter it, so a thousand people can hold copies with zero coordination. 🖼️ Thread-safe *by construction*.

**Use when / not:** Use as the *default* for shared data: if state never changes after construction, there are no data races, no locks, and free sharing (`Arc<T>`). Avoid only when in-place mutation of huge state is a proven hotspot — then measure before reaching for locks.

**Structure:** All fields set at construction, none exposed for mutation; "changes" produce a *new* value. Share via reference-counting.

**Looks like:** Rust `Arc<Config>` handed to many threads (no lock needed to read); Java `record` / `final` fields / `String`; functional [persistent data structures](c-13-functional-and-reactive.md#persistent-data-structure).

**Pattern-DNA:** The concurrency payoff of [Value Object](c-04-ddd-tactical-patterns.md#value-object); enables lock-free reads and cheap [Copy-on-Write](#copy-on-write).

**Pitfall:** "Shallow" immutability — an immutable wrapper around a mutable collection still races. Make it immutable all the way down.

**See:** [Copy-on-Write](#copy-on-write) · [Immutable Data](c-13-functional-and-reactive.md#immutable-data).

## Copy-on-Write

🎯 **One-liner:** Everyone shares one document read-only; the instant someone wants to edit, *they* get a private photocopy and leave the original untouched. 📄 Share until a writer forces a split.

**Use when / not:** Use for read-mostly data where writes are rare and you want lock-free reads without duplicating on every access (config snapshots, `fork()` memory, editor buffers). Avoid for write-heavy workloads — the per-write copy cost dominates.

**Structure:** Readers share a reference; a writer clones the shared data, mutates the clone, then atomically swaps it in as the new shared value.

**Looks like:** Rust `std::borrow::Cow<'a, T>` (borrow until mutation), `Arc::make_mut` (clone only if other owners exist), `arc-swap` for the atomic pointer swap; Linux `fork()` COW pages; the [`im`](https://docs.rs/im/) crate.

**Pattern-DNA:** [Immutable Object](#immutable-object) + atomic swap; a lock-free alternative to a [Read-Write Lock](#read-write-lock) when writes are rare.

**Pitfall:** Frequent writers → constant deep copies (quadratic surprise). Also, readers holding an old snapshot see stale data by design — make sure that's acceptable.

**See:** [Immutable Object](#immutable-object) · [Read-Write Lock](#read-write-lock).

## Work Stealing

🎯 **One-liner:** Idle cashiers grab customers from the back of a busy colleague's line — every worker has its own deque, and when yours is empty you *steal* from someone else's tail. 🛒 Automatic load balancing.

**Use when / not:** Use for irregular, recursively-spawned task graphs where per-worker load is unpredictable (parallel divide-and-conquer, async runtimes). Avoid hand-implementing it — use a runtime/library that already does; a naïve version's deque and memory-ordering are hard to get right.

**Structure:** Each worker owns a double-ended queue; it pushes/pops its *own* tasks LIFO from one end (cache-hot) and steals from *others'* FIFO from the other end (reduces contention).

**Pattern-DNA:** The scheduler that makes [Fork-Join](#fork-join) and [Thread Pool](#thread-pool) efficient; steals turn a static pool into a self-balancing one.

**Pitfall:** LIFO-own / FIFO-steal ordering matters for locality *and* correctness; false sharing on the deques kills throughput. Trust the library.

**See:** [Fork-Join](#fork-join) · Exemplars: [rayon](https://docs.rs/rayon/), tokio's multi-threaded scheduler, Java `ForkJoinPool`, the Go runtime scheduler.

## Fan-Out Fan-In

🎯 **One-liner:** A mailroom that splits one big sack across many sorters (fan-out), then funnels all their sorted piles back into one outgoing stream (fan-in). 📬➡️👥➡️📦

**Use when / not:** Use to parallelize a batch of independent items across N workers and then aggregate their results (map-then-reduce over a collection, scatter-gather RPC). Avoid when items have ordering dependencies (fan-in reorders) or when a single stage is the bottleneck (parallelizing the rest won't help — Amdahl's law).

**Structure:** One source distributes work to many concurrent workers (fan-out); a collector merges their outputs into one channel/result (fan-in).

**Looks like:** Rust `tokio::task::JoinSet` (spawn N, collect as they finish) or `futures::stream::iter(...).buffer_unordered(n)`; Go's [pipelines](https://go.dev/blog/pipelines) with a merge goroutine.

**Pattern-DNA:** [Fork-Join](#fork-join) expressed over a stream/channel instead of the call stack; the concurrent form of [Scatter-Gather](c-10-enterprise-integration-patterns.md#scatter-gather) and MapReduce.

**Pitfall:** Fan-in loses input order unless you tag+resequence; unbounded fan-out exhausts resources — cap it with a [Semaphore](#semaphore) or `buffer_unordered(n)`.

**See:** [Pipeline](#pipeline) · [Scatter-Gather](c-10-enterprise-integration-patterns.md#scatter-gather).

## Pipeline

🎯 **One-liner:** A car assembly line — each station does one job on the part and passes it down the belt, so many cars are in progress at once, one per station. 🏭 Concurrent *stages* linked by channels.

> ⚠️ **Disambiguation (this is the name-clash entry):** "Pipeline" here = *concurrent staged workers connected by channels*, where the parallelism is across **stages** (throughput). It is **distinct** from the EIP data-transformation [Pipes and Filters](c-10-enterprise-integration-patterns.md#pipes-and-filters) (integration routing), the functional [Function Composition](c-13-functional-and-reactive.md#function-composition) (`f ∘ g`, no concurrency), and the [Pipeline role name](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) (a component's job title). Cross-link the one you actually mean.

**Use when / not:** Use for streaming work that decomposes into sequential *stages* where each can run concurrently on different items (parse → validate → enrich → write; market-data ingest). Avoid when stages can't be balanced (the slowest stage caps throughput) or when the data doesn't stream (batch fork-join fits better).

**Structure:** Stage₁ → channel → Stage₂ → channel → Stage₃; each stage is a worker (or [Worker Pool](#worker-pool)) reading its input channel and writing the next.

**Looks like:** Rust `tokio::sync::mpsc` channels between spawned stage tasks; Go's channel pipelines; the sync analog is chained iterators/`Stream` adapters.

**Pattern-DNA:** A chain of [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) queues; widen a slow stage into a [Worker Pool](#worker-pool) or [Fan-Out Fan-In](#fan-out-fan-in).

**Pitfall:** The slowest stage is the throughput ceiling; unbounded inter-stage channels hide back-pressure until OOM — bound them. Ordering across a fanned-out stage needs resequencing.

**See:** [Worker Pool](#worker-pool) · [Fan-Out Fan-In](#fan-out-fan-in) · a full build in [Part E: Market-Data Ingestion Pipeline](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

## Worker Pool

🎯 **One-liner:** A dispatch desk feeding one job conveyor to a fixed crew — every worker pulls the next ticket off the shared belt, so throughput scales with crew size, not with spawning. 🎟️👷👷👷

**Use when / not:** Use to process a stream of independent jobs with a *bounded* number of concurrent workers draining a shared channel — the everyday form of controlled concurrency (request handlers, background jobs, ETL). Avoid when tasks are recursively subdivided ([Fork-Join](#fork-join) fits better) or when a single [Future](#future-and-promise) already models the work.

This is the flagship worker pool: bounded channel, N tokio tasks, clean shutdown via channel close.

```rust
use async_channel::{bounded, Receiver}; // MPMC channel: Sender & Receiver both Clone.
use std::sync::Arc;
use std::time::Duration;

struct Job {
    id: u64,
}

async fn run_pool(num_workers: usize, jobs: Vec<Job>) {
    // Bounded queue = built-in back-pressure: senders await when it's full.
    let (tx, rx) = bounded::<Job>(1024);

    // Spawn a fixed crew. Each worker clones the SAME receiver (MPMC),
    // so they all drain one shared queue — that's the "pool" part.
    let mut handles = Vec::with_capacity(num_workers);
    for worker_id in 0..num_workers {
        let rx: Receiver<Job> = rx.clone();
        handles.push(tokio::spawn(async move {
            // recv() returns Err once the channel is empty AND all
            // senders are dropped — our clean shutdown signal.
            while let Ok(job) = rx.recv().await {
                handle(worker_id, job).await;
            }
        }));
    }
    drop(rx); // Drop the pool's spare receiver; workers hold their clones.

    // Producer feeds the belt; `send` awaits if the queue is full.
    for job in jobs {
        if tx.send(job).await.is_err() {
            break; // All workers gone — stop producing.
        }
    }
    drop(tx); // Close the channel → workers' recv() returns Err → loops end.

    // Join: wait for every worker to finish draining.
    for h in handles {
        let _ = h.await;
    }
}

async fn handle(worker_id: usize, job: Job) {
    tokio::time::sleep(Duration::from_millis(10)).await; // stand-in for real work
    let _ = (worker_id, job.id);
}

// Arc is only needed if workers share read-only state; shown for completeness.
fn _shared_state_note(_state: Arc<Vec<u8>>) {}
```

**What you're looking at:** a *fixed* set of workers (not one-per-job) all draining a *shared, bounded* channel. Three things make it correct: the **bounded** channel gives back-pressure (a fast producer can't OOM you), the **MPMC** receiver clones let every worker pull from one queue, and **dropping the sender** is the shutdown signal — `recv()` returns `Err` only when the queue is drained *and* all senders are gone, so no job is lost and every worker exits cleanly. **Takeaway:** channel + fixed crew + close-to-shutdown is the workhorse concurrency shape; reach for it before hand-rolling thread management.

**Pattern-DNA:** [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) over a shared channel + a [Thread Pool](#thread-pool)'s "reuse the crew" idea; it is the [Worker role](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#worker) (and its crew is a [Thread Pool role](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#thread-pool)). Distinct from [Thread Pool](#thread-pool): a Thread Pool reuses *threads* for arbitrary submitted tasks; a Worker Pool is the channel-fed *topology* where workers pull from one queue.

**Pitfall:** Unbounded channel → memory blowup under load (always bound + choose block-vs-drop). Forgetting to drop the sender → workers wait forever. `std::sync::mpsc` has a single consumer, so for the std/thread version share the receiver via `Arc<Mutex<Receiver>>` (the [Rust Book](https://doc.rust-lang.org/book/ch20-02-multithreaded.html) thread-pool) or use `crossbeam-channel`/`flume`.

**See:** [Thread Pool](#thread-pool) · [Pipeline](#pipeline) · [Fan-Out Fan-In](#fan-out-fan-in) · used end-to-end in [Part E: Trading Signal Engine](../part-e-combinations/e-04-case-trading-signal-engine.md). Exemplars: Go [worker pools](https://gobyexample.com/worker-pools), [`async_channel`](https://docs.rs/async-channel/), [`flume`](https://docs.rs/flume/).

---

## 🎁 Takeaways

- **Concurrency is Lens 6 on the execution axis.** 🧵 When [Lens 2](../00-start-here/00-03-the-decomposition-method.md) finds that *timing* is what varies, these patterns are the named tools that absorb it — you reach for [Semaphore](#semaphore) or [Worker Pool](#worker-pool) instead of inventing a race.
- **Prefer the language primitive to the hand-rolled version.** [Double-Checked Locking](#double-checked-locking) is the poster child: the *pattern* is sound, but hand-writing the barriers is undefined behavior — `OnceLock`/`LazyLock` does it correctly for free. Same for [Semaphore](#semaphore), [Barrier](#barrier), and [Future and Promise](#future-and-promise).
- **Make sharing safe by not sharing mutable state.** [Immutable Object](#immutable-object) and [Copy-on-Write](#copy-on-write) delete whole classes of bugs; when you *must* share mutation, [Scoped Locking](#scoped-locking) + [Thread-Safe Interface](#thread-safe-interface) keep it disciplined, and [Read-Write Lock](#read-write-lock) optimizes the read-heavy case.
- **Bound everything.** Every queue, pool, and fan-out here has an unbounded-growth failure mode. Bounded channels + [back-pressure](c-13-functional-and-reactive.md#backpressure) turn a latency spike into graceful slowdown instead of an OOM.
- **Mind the name-clashes.** [Pipeline](#pipeline) here is concurrent stages — *not* EIP [Pipes and Filters](c-10-enterprise-integration-patterns.md#pipes-and-filters), *not* FP [Function Composition](c-13-functional-and-reactive.md#function-composition), *not* the [Pipeline role](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline). And the message-passing crew — [Actor](c-06-messaging-and-concurrency.md#actor), [Reactor](c-06-messaging-and-concurrency.md#reactor), [Proactor](c-06-messaging-and-concurrency.md#proactor), [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) — lives in [c-06](c-06-messaging-and-concurrency.md).
- **See it built:** [Market-Data Ingestion Pipeline](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md) and the [Trading Signal Engine](../part-e-combinations/e-04-case-trading-signal-engine.md) in Part E wire these together end-to-end.

[← Prev: Cloud & Distributed Patterns](c-11-cloud-and-distributed.md) · **C · Design Patterns → Concurrency Patterns** · [Next: Functional & Reactive Patterns →](c-13-functional-and-reactive.md)
