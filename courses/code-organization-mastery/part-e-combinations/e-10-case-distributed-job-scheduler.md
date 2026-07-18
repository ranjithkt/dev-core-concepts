---
title: "Case: Distributed Job Scheduler"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-10"
summary: "Reason from 'run every submitted job exactly once across a worker fleet, survive worker death' to a concurrency-pattern topology — worker pool, leases, heartbeats, leader election — every box traceable to the lens that produced it."
---

[← Prev: Case: Multi-Region API Platform](e-09-case-multi-region-api-platform.md) · **E · Combinations → Case: Distributed Job Scheduler** · [Next: Course Home 🏠 →](../README.md)

# ⚙️ Case: Distributed Job Scheduler

The Multi-Region API Platform ([e-09](e-09-case-multi-region-api-platform.md)) was about the **edge** — one door in front of many services, staying up when a region wobbles. This final case turns inward, to the **engine room**. Work piles up faster than one machine can chew it, so we spread it across a *fleet* of workers. The new pressure isn't latency or availability — it's this: a worker can die **mid-job**, and the job still has to run. Not "probably." Not "usually." Every submitted job runs, at least once, or the desk loses a trade. 🧾

This is the **worker-fleet** shape of our software city 🏙️: a foreman hands tickets to a crew, each worker grabs one ticket at a time, and if a worker keels over the foreman notices and hands that ticket to someone else. The star roles — [**Worker Pool**](../part-c-design-patterns/c-12-concurrency-patterns.md#worker-pool), [**Leader Election**](../part-c-design-patterns/c-11-cloud-and-distributed.md#leader-election), and the **Lease/Heartbeat** pair — are going to fall out of the lenses almost on their own. Our job is to *watch it happen*.

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md) one last time, and to keep the reasoning honest we pick **one** primary language: **Rust** with `tokio`, because channels, `Arc`/locks, and async tasks are the literal vocabulary this domain speaks. (One tiny C# cameo proves the shape isn't Rust-only.)

## The brief

> Accept **jobs**, distribute them across a **fleet of workers**, and guarantee **each job runs at-least-once** — even if a worker dies mid-job. Retry failures with backoff. Detect dead workers via **heartbeat / lease expiry** and re-queue their jobs. Elect a **single scheduler leader** so each job is assigned exactly once. Report progress. Be concurrency-correct: no lost jobs, no double-assigns, no unbounded growth.

Ranked **-ilities** (the two that decide every tie-break):

1. **Correctness / safety** ✅ — at-least-once execution, no lost jobs, no double-assign; concurrency-correct under worker death and failover.
2. **Scalability** 📈 — add workers → throughput rises ~linearly; no central bottleneck on the hot path.

(Distant third: **resilience** 🛡️ — worker death and leader failover are *normal operating conditions*, not incidents. We honor it, but ties break toward the top two.)

## Walking the lenses

### Lens 1 — Capabilities & Language

The verbs list themselves: **submit**, **enqueue**, **lease**, **execute**, **heartbeat**, **renew**, **retry**, **reap**, **elect**, **report**. The nouns become our ubiquitous language:

- **Job** — a unit of work submitted to the system (`SendEmail`, `RebalancePortfolio`, `NightlyReport`), with an idempotency key.
- **Task / Attempt** — one *try* at running a job; a job may spawn several Attempts before it succeeds or dead-letters.
- **Worker** — a member of the fleet that pulls one job at a time and runs it.
- **Lease** — a *time-boxed claim* on a job. Whoever holds the live lease owns the job — and only that worker.
- **Result** — the outcome of an Attempt: success, retryable failure, or fatal.

**Alternative considered & rejected:** run each job **inline in the submitting request** — the caller just executes the work synchronously and returns. Zero infrastructure! But it fails every -ility: no durability (a crash loses the job), no fan-out (one caller, one core), and the job dies with the request. The moment "must run even if the machine dies" is on the table, the job must outlive its submitter — so it becomes a durable noun, not a function call.

### Lens 2 — Axes of Change (the money lens 💰)

What varies **independently**? Each axis is a candidate **seam**:

- **Axis A — the set of job types and their handlers.** New job type every sprint (`SendSlack`, `ReindexSearch`). *Real, high-churn.* → seam for a **handler registry**.
- **Axis B — the number of workers.** Two workers today, forty on Black Friday. *Real, and the whole point of a fleet.* → seam for a **worker pool**.
- **Axis C — the scheduling policy.** FIFO today; priority queue, then cron/scheduled jobs tomorrow. *Real.* → seam for a **policy** object.
- **Axis D — the coordination substrate.** Today a shared store with a compare-and-swap key; tomorrow maybe real consensus (Raft) across many schedulers. *Speculative today.* → **defer** (this becomes the Lens 7 headliner).

**Alternative considered & rejected:** bake the handler dispatch *and* the FIFO ordering straight into the run loop — one giant `match job.kind { … }` that also pops the queue. Fastest thing to type, but it fuses Axis A and Axis C into the core: every new job type *and* every policy tweak edits (and re-tests) the hottest, most concurrency-sensitive code in the system. We separate the three *real* axes (A/B/C) from the *speculative* one (D) and defer D deliberately.

### Lens 3 — Layers & the Dependency Rule

Three levels of abstraction, dependencies pointing **inward**:

- **Domain (innermost):** `Job`, `Attempt`, `Lease`, `Result`, and the **invariants** — chiefly *a job that is in-flight has exactly one live lease*, and *attempts are bounded* (dead-letter after N). Depends on *nothing* — no `tokio`, no store client, no sockets.
- **Application:** the **Scheduler** (assignment loop), the **retry policy**, and the **dispatch** decision. Orchestration, no I/O.
- **Infrastructure (outermost):** the queue, the worker transport, the **lease store** (the thing that persists leases and the leadership key). Depends **inward** through ports (`JobQueue`, `LeaseStore`, `Handler`).

**Alternative considered & rejected:** a "smart" `Job` that renews its own lease against the database (`job.heartbeat_to_postgres()`). Convenient, and utterly wrong: the domain type would depend outward on a storage crate, and you could never unit-test the lease invariant without a live DB. Persistence is a port; the *invariant* lives in the domain, the *I/O* lives in infra.

### Lens 4 — Slices / Modules

Cluster capabilities into **vertical** slices, not just horizontal layers:

- `intake/` — accept and enqueue submitted jobs (validate, assign idempotency key).
- `schedule/` — leader election + the policy that picks the next job.
- `dispatch/` — hand a job to a worker and record its lease.
- `execute/` — the worker runtime: pull, run the handler, heartbeat, report the `Result`.
- `report/` — progress, metrics, dead-letter inspection.

Slicing this way matters for -ility #1: the lease/heartbeat logic that *guarantees* at-least-once lives in `execute/` + `schedule/`, isolated from job-type churn in `intake/`.

**Alternative considered & rejected:** one flat `scheduler.rs` god-module holding intake + election + dispatch + execution + reaping. Zero isolation — and it quietly kills the [**Bulkhead**](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) we want at Lens 6, because one panicking handler shares a blast radius with the assignment loop.

### Lens 5 — Responsibilities & Role Names

Give every component a job title. If you can't, it's doing too much:

- [**Scheduler**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#scheduler) — the elected leader that decides *what runs next*.
- [**Dispatcher**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher) — hands the chosen job onto the queue for the fleet to claim.
- [**Worker**](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#worker) — pulls one [**Job**](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#job) / [**Task**](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#task) at a time; an [**Executor**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#executor) / [**Runner**](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#runner) actually invokes the handler.
- [**Poller**](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#poller) + [**Heartbeat**](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#heartbeat) — the worker's "I'm still alive, still on this job" signal.
- [**Supervisor**](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) / [**Watchdog**](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#watchdog) — the reaper: scans for **expired leases** and re-queues those jobs.

**Alternative considered & rejected:** a single `JobManager` that enqueues, elects, assigns, runs, heartbeats, reaps, *and* reports. You cannot name its one job — the surest smell that it's seven components in a trench coat. Split it; each name above earns its keep, and the [**Supervisor**](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) in particular is what turns "worker died" from an incident into a routine loop iteration.

### Lens 6 — Patterns at each seam

Now we shop the [pattern catalog](../part-c-design-patterns/c-12-concurrency-patterns.md#worker-pool) for each seam the earlier lenses exposed:

- **Seam B (workers vary)** → a [**Worker Pool**](../part-c-design-patterns/c-12-concurrency-patterns.md#worker-pool) of tasks all pulling from **one** queue = [**Competing Consumers**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#competing-consumers). Each worker blocks until work exists — that's [**Guarded Suspension**](../part-c-design-patterns/c-12-concurrency-patterns.md#guarded-suspension). Shared counters/state behind a lock are a [**Monitor Object**](../part-c-design-patterns/c-12-concurrency-patterns.md#monitor-object) or a [**Read-Write Lock**](../part-c-design-patterns/c-12-concurrency-patterns.md#read-write-lock).
- **Outcomes** → a job's eventual result is a [**Future and Promise**](../part-c-design-patterns/c-12-concurrency-patterns.md#future-and-promise); its *value* is an [**Either and Result**](../part-c-design-patterns/c-13-functional-and-reactive.md#either-and-result) — success vs. typed failure, so "retry or dead-letter?" is a total function, not a guess.
- **At-least-once safety** → because a job can run more than once (worker died *after* finishing but *before* acking), every handler must be an [**Idempotent Receiver**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) keyed on the job's idempotency key.
- **Seam (one assigner)** → exactly one [**Leader Election**](../part-c-design-patterns/c-11-cloud-and-distributed.md#leader-election) winner assigns work; the supervise-and-reassign loop is textbook [**Scheduler Agent Supervisor**](../part-c-design-patterns/c-11-cloud-and-distributed.md#scheduler-agent-supervisor).
- **Resilience forces** → [**Retry & Backoff**](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) on failed attempts, a [**Timeout**](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) *is* the lease expiry, a [**Bulkhead**](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) per worker (one panicking handler can't stall the fleet), [**Queue-Based Load Leveling**](../part-c-design-patterns/c-11-cloud-and-distributed.md#queue-based-load-leveling) to absorb bursts, and a [**Dead-Letter Channel**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) for jobs that exhaust their attempts.

**Alternative considered & rejected:** have the leader **push** each job to a *specific* worker it picks (a [**Message Dispatcher**](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#message-dispatcher) routing by worker id). This destroys both top -ilities: the leader must now track every worker's liveness and load and rebalance them, becoming the central bottleneck (kills scalability), and a job pushed to a worker that then dies is silently stranded (kills correctness). **Pull-based** competing consumers means workers self-balance — a fast worker simply pulls more — and a dead worker just stops pulling. The queue, not the leader, is the load balancer.

### Lens 7 — Forces Check (YAGNI 🔪 + did we deliver the top two?)

Pressure-test the structure and **collapse speculative over-engineering** ([DRY/KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

**The headliner call: a *lease-based* [Leader Election](../part-c-design-patterns/c-11-cloud-and-distributed.md#leader-election) vs. standing up Raft/etcd/ZooKeeper (or a full workflow engine like Temporal) on day one.** Consensus is *the* reflex for "distributed coordination." But list what it actually buys us today: fault-tolerant agreement among *many* competing leaders — i.e. it solves **Axis D**, the axis we explicitly deferred. Against a single shared store, we need only "one scheduler at a time." A **single compare-and-swap key with a TTL** delivers exactly that: whoever wins the CAS holds leadership until its lease lapses; if the leader dies, the key expires and a follower takes over. No consensus cluster to operate, no extra network hop on the assign path. So we choose the simpler thing — and we hide it behind the `LeaseStore` port so a future Raft swap is a [Strangler-Fig](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) migration, not a rewrite. That's YAGNI with an escape hatch. We also **do not** build [**Work Stealing**](../part-c-design-patterns/c-12-concurrency-patterns.md#work-stealing) — competing consumers already balance load pull-first; stealing is a fix for a *measured* hotspot we don't have yet.

**God-component check:** none — the `Scheduler` only assigns, the `Worker` only executes, the `Supervisor` only reaps. ✅

**Did the structure deliver the top-2 -ilities?**

- **Correctness / safety:** the lease invariant (*one live lease per in-flight job*) + a single CAS-elected leader means no double-assign; the reaper re-queuing expired leases means no *lost* jobs; idempotent handlers make the resulting at-least-once *safe*; a bounded attempt count + dead-letter means retries can't loop forever. ✅
- **Scalability:** pull-based competing consumers with no central push means adding a worker is `spawn` and nothing else — throughput rises ~linearly, and the queue (not a leader) absorbs bursts. ✅

We loop lenses 3–6 once more mentally, find nothing to split or add, and stop. Structure settled.

## The design that fell out

| Component (role) | Pattern(s) inside | Born at lens | Catalog link |
|---|---|---|---|
| **Scheduler (leader)** | Leader Election + Scheduler Agent Supervisor | L5, L6, L7 | [leader-election](../part-c-design-patterns/c-11-cloud-and-distributed.md#leader-election) · [sas](../part-c-design-patterns/c-11-cloud-and-distributed.md#scheduler-agent-supervisor) |
| **Worker Pool** | Worker Pool + Competing Consumers + Guarded Suspension | L2·B, L6 | [worker-pool](../part-c-design-patterns/c-12-concurrency-patterns.md#worker-pool) · [competing-consumers](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#competing-consumers) · [guarded](../part-c-design-patterns/c-12-concurrency-patterns.md#guarded-suspension) |
| **Worker / Executor / Poller** | pull-one-run-one + Heartbeat | L1, L5 | [worker](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#worker) · [executor](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#executor) · [heartbeat](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#heartbeat) |
| **Lease + Supervisor (reaper)** | Timeout + Watchdog + Scheduler Agent Supervisor | L1, L5, L6 | [supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) · [watchdog](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#watchdog) · [timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) |
| **Job / Attempt** (Idempotent Receiver) | domain invariants + idempotency key | L1, L3, L6 | [job](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#job) · [task](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#task) · [idempotent](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver) |
| **Result outcome** | Future & Promise + Either/Result | L6 | [future](../part-c-design-patterns/c-12-concurrency-patterns.md#future-and-promise) · [either-result](../part-c-design-patterns/c-13-functional-and-reactive.md#either-and-result) |
| **Bounded queue** | Queue-Based Load Leveling + Dead-Letter | L6, L7 | [load-leveling](../part-c-design-patterns/c-11-cloud-and-distributed.md#queue-based-load-leveling) · [dead-letter](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel) |

ASCII of the fleet 🏭:

```
        intake                the queue (load leveling)              the fleet (competing consumers)
   ┌───────────────┐        ┌──────────────────────────┐        ┌───────────────────────────────┐
   │ submit(job) ──┼──────► │  bounded mpsc<Job>        │ ─pull► │ Worker 1  [lease+heartbeat] ──┐│
   └───────────────┘        │   (Guarded Suspension)    │ ─pull► │ Worker 2  [lease+heartbeat] ──┼┼─► Result
                            └─────────────▲────────────┘ ─pull► │ Worker N  [lease+heartbeat] ──┘│
   ┌───────────────┐ assigns              │  re-queue            └───────────────┬───────────────┘
   │  Scheduler    │──────────────────────┘ expired lease                        │ heartbeats
   │  (CAS leader) │◄───── Supervisor / Watchdog: scan leases, reap the dead ◄────┘
   └───────────────┘        (followers stand by)                       dead-letter after N attempts ⇢ 🪦
```

## The code

Three seams — the parts where the *combination* lives. Everything else is glue.

**Seam 1 — the Worker Pool as Competing Consumers.** N worker tasks all `recv` from one shared bounded queue (Lens 2·B + Lens 6). The `await` *is* [Guarded Suspension](../part-c-design-patterns/c-12-concurrency-patterns.md#guarded-suspension) — a worker sleeps until work exists — and because `mpsc::Receiver` hands each message to exactly one receiver, **each job is taken by exactly one worker**. Adding workers is one more `spawn`; the core loop never changes.

```rust
use std::sync::Arc;
use tokio::sync::{mpsc, Mutex};
use tracing::{info, warn};

/// PORT (domain-owned): the thing that actually does a job's work.
/// Handlers MUST be idempotent — a job can legitimately run more than once.
#[async_trait::async_trait]
pub trait Handler: Send + Sync {
    async fn run(&self, job: &Job) -> Result<Output, JobError>;
}

/// One worker: pull one job, run it under a lease, report the outcome. Forever.
async fn worker(
    id: WorkerId,
    queue: Arc<Mutex<mpsc::Receiver<Job>>>, // shared: competing consumers
    handlers: Arc<HandlerRegistry>,         // Axis A lives here, not in this loop
    leases: Arc<dyn LeaseStore>,            // infra port (Lens 3)
) {
    loop {
        // Guarded Suspension: block until a job is available (or the queue closes).
        let job = match queue.lock().await.recv().await {
            Some(job) => job,
            None => break, // queue drained + closed → this worker retires
        };
        // Claim it: take a time-boxed lease so the reaper knows who owns it.
        let lease = leases.acquire(&job.id, id, LEASE_TTL).await;
        let handler = handlers.for_kind(job.kind);
        execute_under_lease(id, job, handler, lease, &leases).await; // Seam 2 + 3
    }
    info!(worker = ?id, "worker retired");
}

/// Scaling is one line — no core change (Axis B).
pub fn spawn_fleet(n: usize, queue: Arc<Mutex<mpsc::Receiver<Job>>>, /* … */) {
    for i in 0..n {
        let q = queue.clone();
        tokio::spawn(async move { worker(WorkerId(i), q, /* … */).await });
    }
}
```

> 🌍 **The shape isn't Rust-only.** In C#, the same competing-consumers pool is `System.Threading.Channels`:
> ```csharp
> // N readers on ONE channel → each job goes to exactly one worker.
> await foreach (var job in queue.Reader.ReadAllAsync())
>     await ExecuteUnderLease(job); // same trail: pull one, run one
> ```
> Different syntax, identical trail: one queue, many pullers, no leader picking who gets what.

**Seam 2 — Lease + Heartbeat + reaping.** This is what *delivers* at-least-once under worker death (Lens 1 invariant + Lens 6). A worker renews its lease while it runs; a [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) scans for **expired** leases and re-queues those jobs. A dead worker simply stops renewing — no crash handler, no callback, just a lease that lapses.

```rust
use tokio::time::{interval, Duration};

/// While the handler runs, keep the lease alive. If this task (or the whole
/// worker) dies, renewals stop, the lease expires, and the reaper takes over.
async fn execute_under_lease(
    id: WorkerId, job: Job, handler: Arc<dyn Handler>,
    lease: Lease, leases: &Arc<dyn LeaseStore>,
) {
    let hb = {
        let (leases, id, job_id) = (leases.clone(), id, job.id.clone());
        tokio::spawn(async move {
            let mut tick = interval(LEASE_TTL / 3); // renew well before expiry
            loop {
                tick.tick().await;
                if leases.renew(&job_id, id, LEASE_TTL).await.is_err() {
                    break; // we lost the lease (reaped) — stop; don't double-run
                }
            }
        })
    };
    let outcome = handler.run(&job).await; // Seam 3 decides what the outcome means
    hb.abort();                            // done → stop heart-beating
    leases.release(&job.id, id).await;     // ack: this attempt is finished
    record(job, outcome);
}

/// THE REAPER (Watchdog). Runs on the leader; turns "worker died" into a loop step.
async fn reaper(leases: Arc<dyn LeaseStore>, requeue: mpsc::Sender<Job>) {
    let mut tick = interval(Duration::from_secs(1));
    loop {
        tick.tick().await;
        for job in leases.take_expired().await {        // lease lapsed = owner gone
            warn!(job = ?job.id, "lease expired; re-queuing (at-least-once)");
            let _ = requeue.send(job).await;            // back onto the belt
        }
    }
}
```

**Seam 3 — Leader Election (lease-based CAS) + Result outcomes.** Exactly one scheduler wins leadership by compare-and-swapping a single key (Lens 6 + Lens 7 headliner); followers stand by and probe. And every attempt returns a [Result](../part-c-design-patterns/c-13-functional-and-reactive.md#either-and-result), so "retry with backoff vs. dead-letter" is a *total* decision, never an unhandled panic.

```rust
/// Lease-based Leader Election: no Raft, just one CAS'd key with a TTL.
async fn run_scheduler(store: Arc<dyn LeaseStore>, me: NodeId, mut ready: mpsc::Sender<Job>) {
    loop {
        // Compare-and-swap: win only if the key is empty or already ours.
        if store.try_acquire_leadership(LEADER_KEY, me, LEADER_TTL).await.is_ok() {
            info!(node = ?me, "elected leader — assigning work");
            while store.renew_leadership(LEADER_KEY, me, LEADER_TTL).await.is_ok() {
                if let Some(job) = store.next_ready_job().await {   // policy = Axis C
                    let _ = ready.send(job).await;                   // onto the queue
                }
            }
        }
        sleep(LEADER_TTL / 2).await; // follower: wait, then probe for the throne 👑
    }
}

/// Outcome → next action. Either/Result makes this exhaustive by construction.
fn decide(job: &Job, outcome: Result<Output, JobError>) -> NextAction {
    match outcome {
        Ok(_) => NextAction::Done,
        Err(e) if e.is_fatal() => NextAction::DeadLetter(e),           // don't retry poison
        Err(_) if job.attempts + 1 >= MAX_ATTEMPTS =>
            NextAction::DeadLetter(JobError::Exhausted),               // bounded retries
        Err(_) => NextAction::Retry { after: backoff(job.attempts) }, // exp backoff + jitter
    }
}
```

**How the three seams snap together** — the composition root, where the fleet is assembled:

```rust
let (ready_tx, ready_rx) = mpsc::channel::<Job>(10_000);   // THE bounded queue (load leveling)
let queue = Arc::new(Mutex::new(ready_rx));                // shared among competing consumers
let leases: Arc<dyn LeaseStore> = Arc::new(RedisLeaseStore::new(pool)); // swap for Raft later

spawn_fleet(worker_count, queue.clone(), handlers.clone(), leases.clone()); // Axis B: just N
tokio::spawn(run_scheduler(leases.clone(), this_node, ready_tx.clone()));   // one leader assigns
tokio::spawn(reaper(leases.clone(), ready_tx.clone()));                     // dead → re-queued

// Submitters just enqueue; the queue, not any human, balances the fleet.
intake.on_submit(move |job| ready_tx.clone().try_send(job));
```

## The trail

Every box, traced back to the lens that produced it:

| Component / Pattern | Produced by | Why it exists |
|---|---|---|
| `Job` / `Attempt` + lease invariant | Lens 1, Lens 3 | at-least-once needs "one live lease per in-flight job" as a domain law |
| **Worker Pool** (Competing Consumers) | Lens 2·B → Lens 6 | scalability: pull-based self-balancing; add a worker = one `spawn` |
| **Guarded Suspension** loop | Lens 6 | a worker sleeps until work exists — no busy-wait, no lost wakeups |
| **Lease + Heartbeat + Reaper** (Supervisor) | Lens 1 + Lens 5 + Lens 6 | correctness under death: a lapsed lease re-queues the job automatically |
| **Leader Election** (lease CAS) | Lens 6 + Lens 7 | correctness: exactly one assigner ⇒ no double-assign |
| **Idempotent Receiver** (handler) | Lens 6 | makes at-least-once *safe* — a re-run can't corrupt state |
| **Result** → retry/backoff/dead-letter | Lens 6 | bounded retries; poison jobs quarantined, never looped forever |
| Bounded queue (not Kafka/Temporal) | **Lens 7 (YAGNI)** | load leveling + backpressure at single-cluster scale; consensus deferred |

**What we deliberately did NOT build (yet)** 🔪 — Lens 7's discipline:

- **No custom Raft / etcd / ZooKeeper consensus.** Deferred until Axis D (many competing schedulers) is *real*. A single CAS'd lease key gives "one leader at a time," and the `LeaseStore` port keeps the swap a Strangler-Fig migration.
- **No [Work Stealing](../part-c-design-patterns/c-12-concurrency-patterns.md#work-stealing).** Competing consumers already balance load pull-first; stealing is a fix for a *measured* hotspot we don't have.
- **No workflow/DAG engine (Temporal, Airflow).** A handful of independent job types don't need a dependency graph; a queue + registry is plenty.
- **No unbounded retries or unbounded queue.** Attempts cap at N → [dead-letter](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#dead-letter-channel); the queue is bounded → backpressure, not OOM.

## Takeaways

- ⚙️ **The Worker Pool falls out of Lens 2·B — and it's *pull*, not push.** Competing consumers over one queue means the queue is the load balancer; adding a [Worker](../part-d-lingo-concepts/d-11-workers-jobs-and-agents.md#worker) is a `spawn`, and a dead worker just stops pulling. Push-assignment would have made the leader the bottleneck.
- 🫀 **The lease + heartbeat *is* the whole at-least-once story.** A dead worker needs no crash handler — its [lease](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) simply lapses and the [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) re-queues. "Worker died" becomes a loop iteration, not an incident.
- 👑 **[Leader Election](../part-c-design-patterns/c-11-cloud-and-distributed.md#leader-election) via a lease CAS beats consensus-on-day-one.** One key with a TTL delivers "exactly one assigner" — [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) with an escape hatch (the port) beats operating a Raft cluster you don't need.
- 🧾 **Model outcomes as a [Result](../part-c-design-patterns/c-13-functional-and-reactive.md#either-and-result), not an exception.** Retry-vs-dead-letter becomes a total function; combined with an [Idempotent Receiver](../part-c-design-patterns/c-10-enterprise-integration-patterns.md#idempotent-receiver), at-least-once is *safe*, not just *eventual*.

These three advanced cases were three different shapes on the same skeleton: **[e-08](e-08-case-realtime-streaming-analytics.md)** stressed the *messaging/EIP* catalog (route, split, enrich, aggregate a stream), **[e-09](e-09-case-multi-region-api-platform.md)** stressed the *cloud & distributed* catalog (an edge that offloads cross-cutting concerns), and this one stressed the *concurrency* catalog (a fleet that survives its own members dying). Different catalogs, different star patterns — but the *method* never changed. That's the whole point of the course: when a new firehose, a new edge, or a new fleet lands on your desk, don't reach for the pattern first. Walk the [7-lens loop](../00-start-here/00-03-the-decomposition-method.md), let Lens 2 expose the axes, let Lens 6 name the patterns, let Lens 7 delete what you don't need — and keep the [reference wing](../reference/README.md) open as your catalog. The trail will look different every time, but it will still be a trail. 🏁

[← Prev: Case: Multi-Region API Platform](e-09-case-multi-region-api-platform.md) · **E · Combinations → Case: Distributed Job Scheduler** · [Next: Course Home 🏠 →](../README.md)
