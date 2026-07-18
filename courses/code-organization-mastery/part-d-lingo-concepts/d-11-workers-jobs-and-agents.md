---
title: "Workers, Jobs & Agents"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-11"
summary: "Nineteen role names for code that DOES units of work — on demand or on a schedule: Worker, Job, Task, Daemon, Agent, Servant, Delegate, Poller, Ticker, Cron, Timer, Alarm, Heartbeat, Thread Pool, Consumer, Producer, Actor, Reactor, and Proactor — each held to its promise and mapped to the pattern that implements it."
---

[← Prev: Collection, Buffering & Structure](d-10-collection-buffering-and-structure.md) · **D · Lingo Concepts → Workers, Jobs & Agents** · [Next: Guarding, Access-Control & Policy →](d-12-guarding-access-control-and-policy.md)

# 👷 Workers, Jobs & Agents

If Part C handed the city its machinery, this cluster names the **labor force that runs it and the clocks that tell it when** 👷🕰️. Every role here makes the same promise — *"I DO a unit of work"* — and they split along two axes: **who triggers the work** (on demand vs. on a schedule) and **how autonomous the doer is**. These are [Lens 5](../00-start-here/00-03-the-decomposition-method.md) job titles, not [Lens 6](../00-start-here/00-03-the-decomposition-method.md) patterns — a *promise*, not a mechanism.

- 🧰 **Do the work** → [Worker](#worker), [Job](#job), [Task](#task), [Daemon](#daemon), [Agent](#agent), [Servant](#servant), [Delegate](#delegate), [Thread Pool](#thread-pool)
- ⏰ **Trigger it on time** → [Poller](#poller), [Ticker](#ticker), [Cron](#cron), [Timer](#timer), [Alarm](#alarm), [Heartbeat](#heartbeat)
- 📨 **Move it through a queue** → [Consumer](#consumer), [Producer](#producer), [Actor](#actor), [Reactor](#reactor), [Proactor](#proactor)

**Telling the near-synonyms apart** is the whole game, because in casual speech "job," "task," and "worker" are the same word, and every scheduler sounds like every other scheduler. Three quick tables settle the arguments:

**Job vs. Task vs. Worker** — *the doer, the batch unit, the async step:*

| Term | It is… | Lifespan |
| --- | --- | --- |
| [Worker](#worker) | the **doer** that pulls units of work and runs them | long-lived |
| [Job](#job) | a **unit of batch work** with a lifecycle (queued → running → done/failed) | one-shot |
| [Task](#task) | a **finer-grained schedulable async step** | short |

**Poller vs. Ticker vs. Cron vs. Timer vs. Alarm** — *five ways to fire:*

| Term | Fires… |
| --- | --- |
| [Poller](#poller) | continuously, **checking a source** for new work (pull) |
| [Ticker](#ticker) | **repeatedly**, at a fixed interval |
| [Cron](#cron) | on a **calendar expression** (wall-clock) |
| [Timer](#timer) | **once**, after a delay |
| [Alarm](#alarm) | **once**, at a specific wall-clock time |

**Daemon vs. Agent** — a **Daemon** is a faceless background process serving the *local machine*; an **Agent** is an autonomous proxy doing work *on your behalf*, usually reporting home to a remote control plane.

## Worker

**🎯 The doer that pulls units of work off a queue and runs them, over and over.** Reach for it whenever work arrives faster than one thread can handle, or must be processed off the request path. It decides *how* to run work, never *what* work exists — the [Producer](#producer) fills the queue, the worker drains it. **DNA:** [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) + [Command](../part-c-design-patterns/c-03-behavioral.md#command). The classic form is a loop over a channel:

```rust
use tokio::sync::mpsc;

// A WORKER owns a loop: pull the next job, run it, repeat — until the queue closes.
// It decides HOW work runs, never WHAT work exists (the producer decides that).
async fn worker(mut jobs: mpsc::Receiver<Job>) {
    while let Some(job) = jobs.recv().await {      // waits until a job arrives or all senders drop
        if let Err(e) = job.run().await {          // isolate failures — one bad job must not kill the loop
            tracing::warn!("job {} failed: {e}", job.id);
        }
    }
    // channel closed → no producers left → the worker retires cleanly
}
```

**Keep it honest:** a worker that lets one slow job block the whole pool (no timeout/isolation), or that starts *inventing* work instead of pulling it, has stopped being a worker. *Seen as:* Sidekiq / Celery workers, browser Web Workers.

## Job

**🎯 A unit of batch work with a lifecycle — queued, running, then done or failed.** Reach for it when work is discrete, one-shot, and worth tracking to completion (with retries and a result). It is the *noun* a [Worker](#worker) runs. **DNA:** [Command](../part-c-design-patterns/c-03-behavioral.md#command) (a request reified as an object). **Keep it honest:** a "job" that never terminates is really a [Daemon](#daemon); one with no failure/retry state is a fire-and-forget you'll regret. *Seen as:* Kubernetes `Job`, Spring Batch jobs.

## Task

**🎯 A finer-grained, schedulable unit of async work.** Reach for it for a single deferred step — a future/promise you spawn and later await — rather than a whole batch. Lighter and more composable than a [Job](#job). **DNA:** [Command](../part-c-design-patterns/c-03-behavioral.md#command) run on a scheduler/executor. **Keep it honest:** a "task" that loops forever is a [Worker](#worker) or [Daemon](#daemon) in disguise; fire-and-forget tasks whose failures vanish silently are a debugging black hole. *Seen as:* .NET `Task`, Celery tasks.

## Daemon

**🎯 A long-running background process with no UI, serving the machine it lives on.** Reach for it for always-on local duties: log rotation, indexing, device mediation. It starts at boot, runs unattended, and is expected to just *be there*. **DNA:** none specific — a deployment/lifecycle role (often hosting [Workers](#worker) and [Pollers](#poller) inside). **Keep it honest:** a daemon that dies silently with nobody watching needs a [Heartbeat](#heartbeat) or health check; one that grows a request/response API has quietly become a service. *Seen as:* Unix daemons, `systemd` services.

## Agent

**🎯 An autonomous local proxy that does work on your behalf and reports to a control plane.** Reach for it when a central system needs eyes and hands on a remote host — collecting metrics, running builds, applying config. Distinct from a [Daemon](#daemon) by its *agency*: it acts for a principal elsewhere. **DNA:** none specific — often a [Daemon](#daemon) that speaks to a remote coordinator. **Keep it honest:** an agent that becomes the authority (instead of a proxy for one) or accretes unbounded local state has outgrown the name. *Seen as:* Datadog Agent, Jenkins agents.

## Servant

**🎯 An object that carries out requests on behalf of others, holding no agenda of its own.** Reach for it when responsibility for *doing* a request should live in a dedicated collaborator rather than the caller. **DNA:** GRASP Controller/Servant — a plain do-the-work object. **Keep it honest:** a servant that accretes business *decisions* has stopped serving and started ruling. **Name-clash:** this is the worker *role*; the GoF-adjacent [Servant pattern](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#servant) (behavior for a group of classes) lives in Part C. *Seen as:* CORBA POA servants.

## Delegate

**🎯 An object others hand a sub-task to, doing work on their behalf.** Reach for it to hand off part of a responsibility to a pluggable collaborator instead of inheriting or hard-coding it. **DNA:** delegation (composition over inheritance). **Keep it honest:** a delegate that swells into a god-object doing everything, or one that leaves callers unable to trace who actually did the work, breaks the promise. **Name-clash:** this is the does-work-on-behalf *role*; the OO [delegation mechanism](../part-b-oo-foundations/b-11-supporting-oo-concepts.md#delegation) (and the language-level `delegate` type) is defined in Part B. *Seen as:* Cocoa delegates, .NET `delegate`.

## Poller

**🎯 Repeatedly checks a source for new work and acts when it appears.** Reach for it when a source can't push to you — no webhook, no subscription — so you must ask "anything yet?" on a cadence. **DNA:** a check-loop, usually paired with backoff. **Keep it honest:** polling too aggressively hammers the source (add backoff); polling too slowly misses time-sensitive work — and if push is available, a [Consumer](#consumer) beats a poller every time. *Seen as:* SQS pollers, HTTP long-pollers.

## Ticker

**🎯 Fires repeatedly at a fixed interval.** Reach for it to drive periodic work off a steady beat — a render/simulation tick, a periodic flush, a sampling loop. Unlike a [Poller](#poller) it cares about the *cadence*, not about checking a source. **DNA:** [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) + [Command](../part-c-design-patterns/c-03-behavioral.md#command). **Keep it honest:** a slow tick handler that overruns the interval causes overlapping ticks or drift — bound the work or drop late ticks. *Seen as:* Go `time.Ticker`, game-loop ticks.

## Cron

**🎯 Schedules work by a calendar expression — "every day at 03:00", "0 */6 * * *".** Reach for it for recurring wall-clock chores: nightly reports, cleanup, backups. **DNA:** [Command](../part-c-design-patterns/c-03-behavioral.md#command) fired by a calendar matcher. **Keep it honest:** overlapping runs when a job outlasts its interval (guard with a lock); timezone/DST bugs that skip or double-fire around the clock change; no catch-up policy for missed runs while the box was down. *Seen as:* Unix `cron`, `node-cron`.

## Timer

**🎯 Fires once, after a delay.** Reach for it for a single deferred action — a timeout, a delayed retry, a "close this after 30s." Contrast [Ticker](#ticker) (repeats) and [Alarm](#alarm) (absolute time). **DNA:** [Command](../part-c-design-patterns/c-03-behavioral.md#command) on a delay. **Keep it honest:** timer leaks (created, never cancelled) pile up; assuming it fires *exactly* on time is wrong — it fires *at least* after the delay, subject to scheduling. *Seen as:* `setTimeout`, Java `Timer`.

## Alarm

**🎯 Schedules a wake or alert at a specific wall-clock time.** Reach for it when the trigger is an absolute moment ("07:00 tomorrow"), especially one that must wake a sleeping/idle system. Distinct from [Timer](#timer)'s relative delay. **DNA:** [Command](../part-c-design-patterns/c-03-behavioral.md#command) bound to a clock time. **Keep it honest:** relying on it firing while the device is asleep without using the OS's wake facility means it silently won't. *Seen as:* Android `AlarmManager`.

## Heartbeat

**🎯 Emits a periodic "still alive" signal so a watcher can detect death.** Reach for it whenever liveness must be observed across a boundary — cluster membership, keepalives, worker health. The signal is emitted on the component's *own* task, and death is declared only after several *missed* beats — one skipped tick is a hiccup, not a funeral:

```rust
use tokio::time::{interval, Duration};
use tokio::sync::mpsc::Sender;

// A HEARTBEAT beats on its OWN task at a fixed cadence; a watcher declares death only after
// MISSING several beats in a row — so one skipped tick is a hiccup, not a funeral.
async fn heartbeat(tx: Sender<Beat>, every: Duration) {
    let mut tick = interval(every);
    loop {
        tick.tick().await;                         // steady cadence, corrects for drift
        if tx.send(Beat::now()).await.is_err() {
            break;                                 // watcher gone → stop beating
        }
    }
}
```

**Keep it honest:** beating from the *same* thread that's actually blocked reports false liveness; treating a single missed beat as death causes flapping — always use a miss threshold. *Seen as:* gRPC keepalive heartbeats, Raft/cluster heartbeats.

## Thread Pool

**🎯 Runs submitted work on a bounded set of reusable, managed OS threads.** Reach for it to cap concurrency and amortize thread-creation cost instead of spawning a thread per task. Framed as a role, it's the *labor pool* a [Worker](#worker) fleet draws from. **DNA:** [Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool). **Keep it honest:** pool starvation/deadlock when pooled tasks block waiting on *other* pooled tasks; an unbounded submission queue hiding overload until OOM. **See** the full concurrency treatment: [Thread Pool](../part-c-design-patterns/c-12-concurrency-patterns.md#thread-pool). *Seen as:* Java `ThreadPoolExecutor`.

## Consumer

**🎯 Receives and processes items from a queue or topic.** As a role it's the *reading end* of a pipeline — pull a message, do the work, acknowledge. **DNA:** the receiving half of [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer). **Keep it honest:** unbounded consumer lag, and forgetting that at-least-once delivery means you *will* see duplicates (make handling idempotent). **See** the pattern in Part C — don't re-implement the queue here: [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer). *Seen as:* Kafka consumers.

## Producer

**🎯 Publishes items into a queue or topic for others to consume.** As a role it's the *writing end* that decouples "make work" from "do work." **DNA:** the producing half of [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer). **Keep it honest:** producing faster than consumers drain (unbounded backlog), and fire-and-forget publishing with no delivery guarantee when the message matters. **See** the pattern home: [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer). *Seen as:* Kafka producers.

## Actor

**🎯 An isolated unit that owns private state and processes messages one at a time.** As a role it's the *serial worker with a mailbox* — no shared memory, no locks, just messages in order. **DNA:** the [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) pattern. **Keep it honest:** leaking mutable state out of the actor (defeats the isolation) and an unbounded mailbox growing without backpressure. **See** the full model in Part C: [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor). *Seen as:* Akka, Erlang/Elixir processes.

## Reactor

**🎯 An event loop that demultiplexes ready I/O events and dispatches them to handlers.** As a role it's the *single-threaded switchboard* driving non-blocking I/O — "tell me what's ready, I'll route it." **DNA:** the [Reactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor) pattern. **Keep it honest:** doing blocking or CPU-heavy work *inside* the loop stalls everything — offload it. **See** the pattern home: [Reactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor). *Seen as:* Node.js/libuv event loop, Netty `EventLoop`.

## Proactor

**🎯 Dispatches handlers on the *completion* of asynchronous I/O, not on readiness.** As a role it's the Reactor's completion-based cousin: you start an async op and get called back when it's *done*. **DNA:** the [Proactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#proactor) pattern. **Keep it honest:** forgetting completion handlers or dropping pending operations leaks in-flight I/O. **See** the pattern home: [Proactor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#proactor). *Seen as:* Windows IOCP, Boost.Asio.

## 🎁 Takeaways

- This cluster is the city's **labor force and its clocks**: roles that **do work** (🧰 [Worker](#worker), [Job](#job), [Task](#task), [Daemon](#daemon), [Agent](#agent), [Servant](#servant), [Delegate](#delegate), [Thread Pool](#thread-pool)), roles that **trigger on time** (⏰ [Poller](#poller), [Ticker](#ticker), [Cron](#cron), [Timer](#timer), [Alarm](#alarm), [Heartbeat](#heartbeat)), and the **queue-movers** (📨 [Consumer](#consumer), [Producer](#producer), [Actor](#actor), [Reactor](#reactor), [Proactor](#proactor)). Name the axis first, then pick the role.
- **The near-synonyms are the value.** Worker = the doer; Job = a one-shot batch unit; Task = a fine async step. Poller checks a source; Ticker repeats on interval; Cron fires by calendar; Timer fires once after a delay; Alarm fires once at an absolute time. Daemon serves the local box; Agent acts on your behalf and reports home.
- **Pattern-DNA is the anchor:** most of these are [Command](../part-c-design-patterns/c-03-behavioral.md#command) (Job, Task, Cron, Timer, Alarm), [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) (Worker, Consumer, Producer), or an [Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool) (Thread Pool). The queue-movers keep their machinery in Part C's [Messaging & Concurrency](../part-c-design-patterns/c-06-messaging-and-concurrency.md) — this file just gives them a *role* home.
- **The promise is a constraint:** a [Worker](#worker) that blocks its pool, a [Cron](#cron) that ignores DST, a [Heartbeat](#heartbeat) that beats from a blocked thread, an [Agent](#agent) that becomes the authority — each fails loud the moment it exceeds its name.
- **Mind the name-clashes:** [Servant](#servant) here is a worker role (the Part C [Servant pattern](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#servant) is different), and [Delegate](#delegate) here is a does-work-on-behalf role (the OO [delegation mechanism](../part-b-oo-foundations/b-11-supporting-oo-concepts.md#delegation) lives in Part B).

---

[← Prev: Collection, Buffering & Structure](d-10-collection-buffering-and-structure.md) · **D · Lingo Concepts → Workers, Jobs & Agents** · [Next: Guarding, Access-Control & Policy →](d-12-guarding-access-control-and-policy.md)
