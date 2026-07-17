---
title: "Execution & Orchestration: The Cast That Runs Your System"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-01"
summary: "Ten job titles for components that make things happen — Engine, Pipeline, Orchestrator, and friends — each defined by the patterns it's usually built from and the exact question it answers."
---

[← Prev: What Is a Role Name?](d-00-what-is-a-role-name.md) · **D · Lingo & Role Concepts → Execution & Orchestration** · [Next: Boundaries & Access →](d-02-boundaries-and-access.md)

# ⚙️ Execution & Orchestration

Every codebase has a cast of characters whose whole job is to **make things happen**: something that *runs the rules*, something that *pushes data through stages*, something that *bosses the other services around*, something that decides *when* the 3 a.m. batch fires. In the [software city](../00-start-here/00-02-the-big-picture-map.md), these are **job titles on business cards** 💼 — the [Lingo layer](../00-start-here/00-02-the-big-picture-map.md). And here's the thing new engineers keep tripping over: **the titles overlap in the wild but answer different questions.** "Is this an Engine or an Orchestrator?" isn't a naming quibble — it's a design decision about *what the thing is responsible for*.

This file is the reference for the **Execution & Orchestration** cluster: ten role names, each with the one question it answers and — the star of every Part D entry — its **Pattern-DNA**: the design patterns from [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) that usually live behind the title. Remember the two-grain rule from [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md): **Lens 5 picks the job title; Lens 6 staffs it with patterns.** 🎬 A role name is a *promise about scope*; its Pattern-DNA is *how the promise is kept*.

> 🧠 The mantra for this whole cluster: **a role name is a job description, and most jobs are a small team of patterns working under one banner.** If your "Engine" is really just an `if` statement with a grand name, the title is lying — and lying titles are how a class quietly grows into a 2,000-line swamp. 🐊

## 🧭 How to choose among these

Read the **"question it answers"** column until one makes you nod. The whole cluster is just ten different questions about *making work happen*:

| Role | In one line | The question it answers | Pattern-DNA (Part C) | Don't confuse with |
| --- | --- | --- | --- | --- |
| **[Engine](#engine)** | reusable core that runs a definition | ***How* does it run?** | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) | Workflow (the *definition* it runs) |
| **[Pipeline](#pipeline)** | data through ordered stages | **In *what order*?** | [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) | Orchestrator (branching control) |
| **[Orchestrator](#orchestrator)** | central commander of services | ***Who* is told what, centrally?** | [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) + [State](../part-c-design-patterns/c-03-behavioral.md#state) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) | Coordinator (peers) / choreography |
| **[Coordinator](#coordinator)** | facilitates peer agreement/assignment | **How do peers *agree*?** | [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) + [State](../part-c-design-patterns/c-03-behavioral.md#state) | Orchestrator (business flow) |
| **[Scheduler](#scheduler)** | decides when/where work fires | ***When* (and where)?** | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) | Executor (the actual run) |
| **[Dispatcher](#dispatcher)** | routes a message to its handler | ***Who handles* this?** | [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) + [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) | Scheduler (timing) |
| **[Runner](#runner)** | polling agent that fetches work | ***Who fetches* the work?** | [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) | Executor (who *runs* it) |
| **[Executor](#executor)** | performs a unit of work | ***Who runs* it, on what threads?** | [Command](../part-c-design-patterns/c-03-behavioral.md#command) + [Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool) | Runner (the fetch agent) |
| **[Workflow](#workflow)** | declarative steps + live state | ***What steps*, and *where are we*?** | [State](../part-c-design-patterns/c-03-behavioral.md#state) + [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) + [Memento](../part-c-design-patterns/c-03-behavioral.md#memento) | Engine (which *runs* it) |
| **[Saga](#saga)** | compensatable multi-service txn | **Consistency *without a lock*?** | [Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga) + [State](../part-c-design-patterns/c-03-behavioral.md#state) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) | Orchestrator (generic control) |

> 🍕 These *co-occur* constantly — that's not a contradiction, it's how real systems are built. Airflow is a **scheduler + executor + orchestrator** running over **workflows** (DAGs); Temporal calls itself both a **workflow-engine** *and* an **orchestrator**. The titles compose; naming each part correctly is what keeps the design legible.

---

## Engine

**🎯 TL;DR:** A reusable core that you *drive by feeding it definitions* — rules, a process graph, a query, a game world — and it owns the run loop that turns those definitions into results. The generic machine; *you* supply the specifics. 🏎️

**✅ Use when** a **stable execution mechanism** applies to **changing declarative inputs** — a rules engine fed new rules, a pricing engine fed new policies, a query engine fed new queries — so you separate *what to run* (config/definition) from *how it runs* (the engine). **🚫 not when** it's a plain service with no reusable core (naming a one-off `FooEngine` is vanity), or when the "engine" also owns domain logic — an engine should stay **generic**; the moment it knows about *your* specific business rules, it's just a service in a fast car costume. 🤡

**🧩 Structure:** a fixed execution skeleton (**Template Method**) that iterates over injected, pluggable behaviors (**Strategy**). The caller owns *what* (the definitions); the engine owns *how* (the loop, the control flow, the runtime state).

Here's the flagship — a generic `RulesEngine`. Notice the engine has **zero** domain knowledge: it's handed a set of rules and just *runs* them. That's what makes it reusable across pricing, fraud, routing, anything:

```csharp
// A rule is a swappable policy (Strategy): given facts, decide relevance and produce an outcome.
public interface IRule
{
    string Name { get; }
    bool Matches(FactSet facts);
    Outcome Apply(FactSet facts);
}

// The ENGINE: a reusable core that RUNS a set of rules against facts.
// "What to run" (the rules) is injected; "how it runs" (this fixed skeleton) is the engine's job.
public sealed class RulesEngine(IReadOnlyList<IRule> rules)
{
    // Template Method: a fixed evaluate-loop whose steps the caller cannot reorder.
    public EngineResult Run(FactSet facts)
    {
        var fired = new List<Outcome>();
        foreach (var rule in rules)                 // the fixed skeleton
        {
            if (!rule.Matches(facts)) continue;     // Strategy decides relevance
            var outcome = rule.Apply(facts);        // Strategy decides behavior
            fired.Add(outcome);
            if (outcome.StopsEvaluation) break;     // the engine owns control flow
        }
        return new EngineResult(fired);
    }
}

// The caller supplies definitions; the engine is reused unchanged across domains.
var engine = new RulesEngine(new IRule[] { new HighRiskCountryRule(), new VelocityRule() });
var result = engine.Run(FactSet.From(transaction));
```

**Takeaway:** the engine is the *stable machine*; the rules are the *volatile definitions*. Swap the rules, keep the engine — that's the entire promise of the title.

The same idea in Rust, where **trait objects** replace the interface and a `Vec<Box<dyn Rule>>` is the injected definition. The reasoning is identical; only the vtable mechanism differs:

```rust
// A rule is a trait object (Strategy): pluggable behavior behind one interface.
pub trait Rule {
    fn matches(&self, facts: &FactSet) -> bool;
    fn apply(&self, facts: &FactSet) -> Outcome;
}

// The Engine owns the run loop; the Vec<Box<dyn Rule>> is the injected definition it executes.
pub struct RulesEngine {
    rules: Vec<Box<dyn Rule>>,
}

impl RulesEngine {
    pub fn run(&self, facts: &FactSet) -> Vec<Outcome> {
        let mut fired = Vec::new();
        for rule in &self.rules {                 // fixed skeleton (Template Method)
            if !rule.matches(facts) { continue; } // Strategy: relevance
            let outcome = rule.apply(facts);      // Strategy: behavior
            let stop = outcome.stops;
            fired.push(outcome);
            if stop { break; }                    // engine owns control flow
        }
        fired
    }
}
```

**Takeaway:** in both languages the engine stays domain-blind. If you ever find yourself writing `if (transaction.Country == "…")` *inside* the engine, you've broken the title — that belongs in a rule.

**🧬 Related (Pattern-DNA):** built from **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (pluggable rules) + **[Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)** (the fixed run skeleton); often also **[Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter)** (when it executes a definition/AST), **[State](../part-c-design-patterns/c-03-behavioral.md#state)** (a state-machine engine), and **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (queued jobs). An engine that runs a **[Workflow](#workflow)** is a *workflow engine*. Picked by [Lens 5](../00-start-here/00-03-the-decomposition-method.md), staffed by [Lens 6](../00-start-here/00-03-the-decomposition-method.md).

**⚠️ Pitfalls:** "Engine" as a vanity name for a plain service (no reusable core, no injected definitions); a **God-engine** that absorbs domain logic and stops being generic; conflating the engine (the *mechanism*) with the workflow (the *definition + state* it runs). Boundary line to memorize: an **engine executes**, an **orchestrator directs**, a **workflow is the definition+state**.

**🌍 Exemplars:** [Camunda BPMN core engine](https://github.com/camunda/camunda-docs-manual/blob/7.23/content/introduction/architecture.md) · [Temporal durable execution](https://github.com/temporalio/temporal/) · [easy-rules (rules engine)](https://github.com/j-easy/easy-rules) · [awesome-workflow-engines (curated list)](https://github.com/meirwah/awesome-workflow-engines).

**🔗 Cross-refs:** serves [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md); the [c-00 chooser](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) lists Engine as the canonical Strategy+Template-Method role; see the full [trading signal engine case (e-04)](../part-e-combinations/e-04-case-trading-signal-engine.md).

---

## Pipeline

**🎯 TL;DR:** Data flowing through **ordered stages**, where each stage's output feeds the next — a factory conveyor belt 🏭 for your data. Reorder a station, cache a step, reuse the belt; the *sequence* is the first-class thing.

**✅ Use when** processing is a **fixed sequence or DAG of steps** (ETL, request middleware, a CI build, media transcoding) and you want clear stage boundaries you can reorder, reuse, or cache. **🚫 not when** the flow needs **branching command-and-control** ("if payment fails, call refund, else ship") — that's an [Orchestrator](#orchestrator), not a pipeline; or when stages secretly reach around each other, which kills the reorderability that made a pipeline worth it.

**🧩 Structure:** an ordered composition of stages packaged as one unit. Each stage is `input → output`; the pipeline is the `fold` over all of them.

An ingestion pipeline — assemble the stages once, run it on many items. Inserting a new stage never touches the others:

```csharp
// A stage transforms the item and hands it on. Order is the whole point of the role.
public interface IStage<T> { T Process(T input); }

public sealed record Order(string Symbol, decimal Qty, decimal Price);

public sealed class NormalizeSymbol : IStage<Order>
{
    public Order Process(Order o) => o with { Symbol = o.Symbol.Trim().ToUpperInvariant() };
}
public sealed class RejectNonPositive : IStage<Order>
{
    public Order Process(Order o) =>
        o.Qty > 0 ? o : throw new InvalidOperationException($"non-positive qty for {o.Symbol}");
}
public sealed class ApplyFees : IStage<Order>
{
    public Order Process(Order o) => o with { Price = o.Price * 1.001m };
}

// The PIPELINE: an ordered set of stages, run as one unit (a fold over the stages).
public sealed class Pipeline<T>(IReadOnlyList<IStage<T>> stages)
{
    public T Run(T input) => stages.Aggregate(input, (acc, stage) => stage.Process(acc));
}

var pipeline = new Pipeline<Order>(new IStage<Order>[]
{
    new NormalizeSymbol(), new RejectNonPositive(), new ApplyFees(),
});
var clean = pipeline.Run(new Order("  aapl ", 10, 190.00m)); // AAPL, 10, 190.19
```

**Takeaway:** every stage runs, in order — that's the key contrast with a [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility), where a handler can *stop* the request the moment it claims it. A Pipeline processes; a Chain triages.

In Rust, a pipeline is very often just **composed iterator adaptors** — each `map`/`filter` *is* a stage, fused by the compiler into one tight loop with no intermediate allocations:

```rust
// Stages as iterator adaptors: map = transform, filter = a stage that can drop items.
let cleaned: Vec<Order> = raw_orders
    .into_iter()
    .map(|o| o.normalize_symbol())  // stage 1
    .filter(|o| o.qty > 0.0)        // stage 2 (drops bad rows)
    .map(|o| o.apply_fees())        // stage 3
    .collect();
```

**Takeaway:** same role, zero ceremony — Rust's iterator chain is a pipeline whose "framework" is the standard library.

**🧬 Related (Pattern-DNA):** the guts are **[Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)** (ordered handlers); relatives are **[Composite](../part-c-design-patterns/c-02-structural.md#composite)** (a pipeline of pipelines), **[Decorator](../part-c-design-patterns/c-02-structural.md#decorator)** (wrapping a stage), and **[Builder](../part-c-design-patterns/c-01-creational.md#builder)** (assembling the stages). Architecturally it's the [Pipes & Filters style](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters); the per-stage cousins are the [Filter](d-04-transformation-and-flow.md#filter), [Middleware](d-04-transformation-and-flow.md#middleware), and [Processor](d-04-transformation-and-flow.md#processor) roles.

**⚠️ Pitfalls:** stages that reach around the pipeline (hidden coupling); side effects that break reorderability/caching; conflating a *pipeline* (linear/DAG, everything runs) with an *orchestrator* (branching command/control).

**🌍 Exemplars:** [scikit-learn Pipeline](https://scikit-learn.org/stable/modules/compose.html) · [GStreamer Pipeline](https://gstreamer.freedesktop.org/documentation/rust/stable/latest/docs/gstreamer/struct.Pipeline.html) · [Tekton Pipelines](https://github.com/tektoncd/pipeline/blob/main/docs/pipelines.md) · [Bitbucket Pipelines](https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/).

**🔗 Cross-refs:** serves [Lens 2 & 6](../00-start-here/00-03-the-decomposition-method.md); walked end-to-end in the [market-data ingestion pipeline case (e-03)](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Orchestrator

**🎯 TL;DR:** The **conductor** 🎼 — a central controller that holds the flow blueprint and current state, and *tells* each service what to do next. Command-and-control, as opposed to leaderless choreography.

**✅ Use when** a multi-service process needs **centralized visibility, explicit ordering, and one place to handle failure/compensation** — you want to open one file and see the whole flow. **🚫 not when** the steps are a plain linear transform (that's a [Pipeline](#pipeline)), or when you only need distributed *agreement* rather than *business* control (that's a [Coordinator](#coordinator)).

**🧩 Structure:** a mediator that knows the sequence and drives collaborators that don't know each other. It holds the "which step is next" state and makes the branching decisions.

```csharp
// The ORCHESTRATOR holds the flow and decides what runs next — the services never call each other.
public sealed class CheckoutOrchestrator(
    IInventory inventory, IPayments payments, IShipping shipping)
{
    public async Task<OrderResult> PlaceAsync(Cart cart, CancellationToken ct)
    {
        await inventory.ReserveAsync(cart, ct);              // step 1
        var charge = await payments.ChargeAsync(cart, ct);   // step 2
        if (!charge.Succeeded)                               // central branching decision
            return OrderResult.Declined(charge.Reason);
        var label = await shipping.ScheduleAsync(cart, ct);  // step 3
        return OrderResult.Confirmed(charge.Id, label.Tracking);
    }
}
```

**Takeaway:** the flow lives in *one* place. That's the orchestrator's gift (debuggable, visible) and its curse (it can bloat into a God object if you let it also *do* the work instead of *directing* it).

**🧬 Related (Pattern-DNA):** **[Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)** (central hub the services report through) + **[State](../part-c-design-patterns/c-03-behavioral.md#state)** (a "Decider" tracking where the flow is) + **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (each step as an instruction). An orchestrated **[Saga](#saga)** is an orchestrator that also runs compensations. Contrast with **choreography** — event-driven collaboration with *no* central brain ([Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub)).

**⚠️ Pitfalls:** the orchestrator becomes a bottleneck / God object; business rules leak *into* the orchestrator (it should direct, not compute); confusing orchestration (central control) with choreography (no controller).

**🌍 Exemplars:** [Netflix Conductor (OSS)](https://github.com/conductor-oss/conductor) · [Netflix TechBlog: Conductor](https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40) · [Konductor (Conductor on Kubernetes)](https://github.com/project-konductor/konductor).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); compare with the leaderless [Coordinator](#coordinator) and the compensating [Saga](#saga); lifecycle cousin is the [Controller](d-05-lifecycle-and-supervision.md#controller).

---

## Coordinator

**🎯 TL;DR:** The **referee** 🧑‍⚖️ among peers — it manages *agreement, membership, and assignment* across many distributed participants (offsets, partitions, transactions, leader election) rather than doing any domain work itself.

**✅ Use when** you need **consensus, leader election, partition/assignment, or two-phase commit** across nodes — the classic distributed-systems seam. **🚫 not when** you're directing a *business* flow (that's an [Orchestrator](#orchestrator)) — a coordinator's currency is *agreement between equals*, not *commands from above*.

**🧩 Structure:** a component that tracks the shared decision (who owns what, who's the leader, which offsets are committed) and drives participants to a consistent view. Lighter than an orchestrator: it facilitates rather than commands.

```csharp
// A COORDINATOR does no domain work — it decides who-owns-what across peers and keeps them in sync.
public sealed class PartitionCoordinator
{
    private readonly Dictionary<int, string> _assignment = new(); // partition -> memberId

    // Rebalance: assign partitions across the current members (here, round-robin).
    public IReadOnlyDictionary<int, string> Rebalance(
        IReadOnlyList<string> members, IReadOnlyList<int> partitions)
    {
        _assignment.Clear();
        for (int i = 0; i < partitions.Count; i++)
            _assignment[partitions[i]] = members[i % members.Count];
        return _assignment;
    }
}
```

**Takeaway:** notice there's no business logic here at all — just *who gets what*. That emptiness of domain concern is exactly what distinguishes a coordinator from an orchestrator.

**🧬 Related (Pattern-DNA):** **[Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)** + **[State](../part-c-design-patterns/c-03-behavioral.md#state)** (a replicated/coordinating state machine); the deep versions are Two-Phase Commit and Replicated State Machine. Sits near the [Registry](d-03-data-and-state.md#registry) (which *catalogs* participants) and the [Supervisor](d-05-lifecycle-and-supervision.md#supervisor) (which *manages lifecycles*).

**⚠️ Pitfalls:** a single coordinator as a **single point of failure** (needs sharding/replication); confusing a *coordinator* (consensus/assignment) with an *orchestrator* (business flow).

**🌍 Exemplars:** [Kafka `TransactionCoordinator`](https://github.com/apache/kafka/blob/trunk/core/src/main/scala/kafka/coordinator/transaction/TransactionCoordinator.scala) · [Kafka `GroupCoordinator`](https://github.com/apache/kafka/blob/7ca299b8c0f2f3256c40b694078e422350c20d19/core/src/main/scala/kafka/coordinator/group/GroupCoordinator.scala) · [Kafka internals (japila book)](https://books.japila.pl/kafka-internals/transactions/TransactionCoordinator/).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); contrast with [Orchestrator](#orchestrator); relies on messaging patterns from [c-06](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor).

---

## Scheduler

**🎯 TL;DR:** The **alarm clock** ⏰ (and sometimes the *seating host*): it decides **WHEN** — and sometimes **WHERE** — work runs, firing jobs on triggers/cron or placing tasks onto resources. It doesn't run the work; it decides the *moment*.

**✅ Use when** *timing* or *placement* is the concern, separate from execution: recurring jobs, cron, batch windows, or placing pods on nodes. **🚫 not when** you actually mean "run this now" — the running is an [Executor](#executor)'s job. A scheduler *hands off* at the right time.

**🧩 Structure:** a set of triggers (time-based or resource-based) that, when they fire, hand a job to something else to run. The policy for *when/where* is swappable.

```csharp
// A SCHEDULER decides WHEN work fires — then hands it off. It does not run the work itself.
public sealed class Scheduler(TimeProvider clock)
{
    private readonly List<(DateTimeOffset When, Func<CancellationToken, Task> Job)> _due = new();

    public void At(DateTimeOffset when, Func<CancellationToken, Task> job) => _due.Add((when, job));

    // On each tick, fire everything now due and hand it to the runtime — timing is all we own.
    public async Task TickAsync(CancellationToken ct)
    {
        var now = clock.GetUtcNow();
        foreach (var (_, job) in _due.Where(d => d.When <= now).ToList())
            await job(ct); // hand-off point: an executor/runner takes it from here
    }
}
```

**Takeaway:** the scheduler's responsibility ends at the hand-off. Keeping "when" separate from "run" is what lets you cluster schedulers, change cron policy, and test timing without touching execution.

**🧬 Related (Pattern-DNA):** **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (the trigger/placement policy) + **[Observer](../part-c-design-patterns/c-03-behavioral.md#observer)** (a trigger fires an event) + **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (the scheduled job as a value), typically over a priority queue. Hands work to an [Executor](#executor) or [Runner](#runner); the timekeeping cousin is the [Governor](d-05-lifecycle-and-supervision.md#governor).

**⚠️ Pitfalls:** double-firing in clustered mode (needs a DB lock / unique instance id); conflating a *scheduler* (when/where) with an *executor* (the actual run).

**🌍 Exemplars:** [Quartz JDBC clustering](https://www.quartz-scheduler.org/documentation/quartz-2.4.x/configuration/ConfigJDBCJobStoreClustering.html) · [Spring Boot Quartz scheduler](https://docs.spring.io/spring-boot/reference/io/quartz.html) · [Clustered scheduling: Quartz vs @Scheduled vs K8s CronJob](https://blog.devops-monk.com/tutorials/spring-batch/scheduling-batch-jobs/).

**🔗 Cross-refs:** serves [Lens 2 & 5](../00-start-here/00-03-the-decomposition-method.md); pairs with [Executor](#executor) and [Runner](#runner) (Airflow = scheduler + executor + orchestrator).

---

## Dispatcher

**🎯 TL;DR:** The **switchboard operator** 📞 — it receives a message/event/command and forwards it to the correct handler(s), decoupling senders from receivers. It answers *who handles this?*, not *when* or *how*.

**✅ Use when** you must **decouple producers from consumers**: routing commands to handlers, fanning events out to listeners, front-controller HTTP routing. **🚫 not when** there's exactly one obvious receiver (just call it — a dispatcher for one handler is ceremony), or when you mean *timing* (Scheduler) rather than *routing*.

**🧩 Structure:** a lookup from message → handler(s). The sender knows only the dispatcher; the dispatcher knows the routing table.

```csharp
// A DISPATCHER routes a message to the handler that cares — senders never see receivers.
public interface ICommandHandler<in TCommand>
{
    Task HandleAsync(TCommand command, CancellationToken ct);
}

public sealed class CommandDispatcher(IServiceProvider handlers)
{
    // Route by the command's type: resolve its handler and forward. That's the whole job.
    public Task DispatchAsync<TCommand>(TCommand command, CancellationToken ct)
    {
        var handler = handlers.GetRequiredService<ICommandHandler<TCommand>>();
        return handler.HandleAsync(command, ct);
    }
}
```

**Takeaway:** the sender is fully decoupled from *which* handler runs — add a new command + handler and no existing caller changes. That's the same decoupling MediatR and Redux `dispatch` sell.

**🧬 Related (Pattern-DNA):** **[Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)** (central hub) + **[Observer](../part-c-design-patterns/c-03-behavioral.md#observer)** (fan-out to listeners) + **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (dispatch a command to its handler); HTTP dispatch is Front Controller. The message-routing cousin is the [Router](d-04-transformation-and-flow.md#router) role; downstream it feeds a [Handler](d-06-events-and-reactive.md#handler).

**⚠️ Pitfalls:** the dispatcher becomes an untraceable web of implicit control flow; listeners with hidden ordering dependencies; overuse → coupling-by-indirection where nobody can find "what handles X."

**🌍 Exemplars:** [Symfony EventDispatcher component](https://symfony.com/doc/current/components/event_dispatcher.html) · [Symfony events & listeners](https://symfony.com/doc/current/event_dispatcher.html) · [Redux `dispatch` (glossary)](https://redux.js.org/understanding/thinking-in-redux/glossary).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the request it routes is often a [Command](../part-c-design-patterns/c-03-behavioral.md#command); contrast with the timing-focused [Scheduler](#scheduler).

---

## Runner

**🎯 TL;DR:** The **delivery courier** 🛵 — an agent that *pulls* units of work from a queue/server, hands each to something that runs it, and reports status back. It owns the **fetch loop**, not the execution.

**✅ Use when** you must decouple the job *source* (a server/queue) from job *execution* (an agent), scale execution horizontally, or isolate runs — CI jobs, test execution, distributed task agents. **🚫 not when** you mean the thing that *performs* the run — that's an [Executor](#executor). GitLab is the textbook split: a **runner** polls for jobs and hands them to an **executor**.

**🧩 Structure:** a loop — poll the source, take a job, hand it to an executor, report the outcome, repeat.

```csharp
// A RUNNER is the agent that PULLS work and hands it to an executor — it owns the fetch loop, not the run.
public sealed class JobRunner(IJobQueue queue, IJobExecutor executor)
{
    public async Task RunLoopAsync(CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            var job = await queue.DequeueAsync(ct);        // poll the source (Producer-Consumer)
            if (job is null)
            {
                await Task.Delay(TimeSpan.FromSeconds(1), ct); // nothing to do — back off
                continue;
            }
            var result = await executor.ExecuteAsync(job, ct); // hand the unit off to run
            await queue.ReportAsync(job.Id, result, ct);       // report status back
        }
    }
}
```

**Takeaway:** the runner never actually *does* the work — it *fetches* and *delegates*. That clean split (fetch here, run there) is what lets you scale runners independently and give each job a clean environment.

**🧬 Related (Pattern-DNA):** **[Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer)** (the poll/consume loop) + **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (the job payload) + **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (swappable executor backends). It's a Worker/Agent that hands off to an [Executor](#executor).

**⚠️ Pitfalls:** coupling *runner* (agent) with *executor* (environment) instead of separating them; run state leaking between jobs (each run needs a clean environment).

**🌍 Exemplars:** [GitLab Runner](https://docs.gitlab.com/runner/) · [Forgejo Actions runner (Codeberg docs)](https://docs.codeberg.org/ci/actions/) · [forgejo-hetzner-runner (Codeberg repo)](https://codeberg.org/pierreprinetti/forgejo-hetzner-runner).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); its counterpart is the [Executor](#executor); fed by a [Scheduler](#scheduler); a supervisory cousin is the [Supervisor](d-05-lifecycle-and-supervision.md#supervisor).

---

## Executor

**🎯 TL;DR:** The **kitchen line cook** 👨‍🍳 — it *actually runs* submitted units of work (tasks/Runnables/Futures), abstracting the threads, pool, or event loop behind them. You submit *what*; it owns *how and where* it runs.

**✅ Use when** you need to decouple *what to run* (a task) from *how/where it runs* (threads/pool/async runtime) and control concurrency + lifecycle. **🚫 not when** you mean *timing* (Scheduler) or *fetching* (Runner) — the executor is strictly the *run*.

**🧩 Structure:** a `submit(task)` surface backed by a pool/runtime that manages concurrency, ordering, and shutdown. This is where Rust teaches best, so it's the primary example — `tokio` *is* an executor:

```rust
use tokio::task::JoinSet;

// The EXECUTOR performs the run: it owns HOW/WHERE tasks execute (the async runtime),
// abstracting scheduling behind `spawn`. A JoinSet lets us await a whole batch.
pub async fn run_all(jobs: Vec<Job>) -> Vec<Outcome> {
    let mut set = JoinSet::new();
    for job in jobs {
        set.spawn(async move { job.execute().await }); // handed to the tokio executor to run
    }

    let mut outcomes = Vec::new();
    while let Some(joined) = set.join_next().await {
        if let Ok(outcome) = joined {
            outcomes.push(outcome); // a task finished; collect its result
        }
    }
    outcomes
}
```

**Takeaway:** the code says *what* to run (`job.execute()`) and *when to collect* — but *which thread, in what order, with what parallelism* is the executor's business. That separation is the entire value of the role. In .NET the equivalents are the `ThreadPool`, a `TaskScheduler`, or a `Channel<T>` drained by a pool of worker tasks.

**🧬 Related (Pattern-DNA):** **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** (the submitted task as a value) + **[Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool)** (the thread/worker pool) + **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (swappable execution backend), returning Futures/Promises. Distinct from its fetcher, the [Runner](#runner); the whole async machine is a [Runtime](d-05-lifecycle-and-supervision.md#runtime).

**⚠️ Pitfalls:** unbounded task queues → OOM; forgetting shutdown → resource leaks; **blocking the async event loop** (a cardinal Tokio sin); confusing a *scheduler* (timing) with an *executor* (the run).

**🌍 Exemplars:** [Java `ExecutorService` (JDK 26)](https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ExecutorService.html) · [Tokio async executor (guide)](https://medium.com/@OlegKubrakov/practical-guide-to-async-rust-and-tokio-99e818c11965) · [GitLab Runner executors](https://docs.gitlab.com/runner/executors/).

**🔗 Cross-refs:** serves [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md); built on concurrency patterns in [c-06](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer); its fetch-agent partner is the [Runner](#runner).

---

## Workflow

**🎯 TL;DR:** A **declarative multi-step process** — a recipe card 📋 with branches, retries, and durability — *and* the **live, running instance** of that recipe, remembering where it is. It's both the *plan* and the *thing executing the plan*.

**✅ Use when** you must **both define and track** a long-running, stateful, multi-step process with branching, retries, and durability — order fulfilment, data pipelines that span days, human-in-the-loop approvals. **🚫 not when** it's a simple in-memory sequence (a [Pipeline](#pipeline) is lighter), or when you're describing the *machine that runs it* (that's an [Engine](#engine)).

**🧩 Structure:** a definition (a DAG/list of steps with conditions) plus a running instance holding current state, so it can pause, resume, and be inspected.

```csharp
// A WORKFLOW is BOTH a declaration of steps AND a live instance that holds current state.
public sealed record Step(string Name, Func<WorkflowState, WorkflowState> Run);

public sealed class Workflow(IReadOnlyList<Step> steps)
{
    // Resume from where the instance left off — the state remembers the position (durable).
    public WorkflowState Resume(WorkflowState state)
    {
        for (int i = state.NextStep; i < steps.Count; i++)
        {
            state = steps[i].Run(state) with { NextStep = i + 1 }; // advance + record position
            if (state.Paused) break;  // stop; a later Resume() picks up exactly here
        }
        return state;
    }
}
```

**Takeaway:** the `NextStep` in the state is the whole point — a workflow is a definition *plus* a bookmark. That "it's also a live instance" is what tools like Argo stress, and it's the thing beginners forget (they think a workflow is just the YAML).

**🧬 Related (Pattern-DNA):** **[State](../part-c-design-patterns/c-03-behavioral.md#state)** (the running instance is a state machine) + **[Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter)** (execute the workflow spec) + **[Memento](../part-c-design-patterns/c-03-behavioral.md#memento)** (persist/restore state), often with **[Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)** step templates and **[Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing)** for durable replay. The machine that runs workflows is an [Engine](#engine); when it directs services it's also an [Orchestrator](#orchestrator).

**⚠️ Pitfalls:** entangling the workflow definition with business code (loses determinism/replayability); treating a workflow instance as *only* a static definition (it's also live state).

**🌍 Exemplars:** [Argo Workflows (repo)](https://github.com/argoproj/argo-workflows) · [Argo Workflows core concepts](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/) · [Submit Argo Workflows from GitHub (Marketplace action)](https://github.com/marketplace/actions/submit-argo-workflows-from-github).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); run by an [Engine](#engine), often directed by an [Orchestrator](#orchestrator); a compensatable workflow across services is a [Saga](#saga).

---

## Saga

**🎯 TL;DR:** A long-running, multi-service transaction made reliable by **compensating actions** (undo steps) instead of a global lock — the "if the wedding's off, un-book the venue, un-order the cake, un-send the invites" pattern. 💍↩️

**✅ Use when** you need **cross-service data consistency without distributed locks**: each step is a local transaction, and a failure triggers compensations that walk the completed steps back. **🚫 not when** a single ACID transaction covers it (just use the database), or when you mean *general* flow control (that's an [Orchestrator](#orchestrator) — a saga is specifically the *compensatable* transaction).

**🧩 Structure:** an ordered list of `(do, compensate)` pairs. Run forward, recording each success; on failure, run the recorded compensations in reverse.

```csharp
// A SAGA = local steps, each paired with a COMPENSATION that undoes it. No global lock.
public sealed record SagaStep(Func<Task> Do, Func<Task> Compensate);

public sealed class Saga(IReadOnlyList<SagaStep> steps)
{
    public async Task ExecuteAsync()
    {
        var completed = new Stack<SagaStep>();
        try
        {
            foreach (var step in steps)
            {
                await step.Do();
                completed.Push(step);          // remember what we'd have to undo
            }
        }
        catch
        {
            while (completed.TryPop(out var step))
                await step.Compensate();        // unwind in reverse — the saga's whole point
            throw;
        }
    }
}
```

**Takeaway:** the `Stack` guarantees compensations run in *reverse* order of completion — undo the last thing first. Get that ordering (or idempotency) wrong and you get half-refunded, double-shipped chaos.

**🧬 Related (Pattern-DNA):** its home is the **[Saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga)** pattern; built from **[State](../part-c-design-patterns/c-03-behavioral.md#state)** (an orchestrated saga is a state machine) + **[Command](../part-c-design-patterns/c-03-behavioral.md#command)** paired with a *compensating* command. Two flavors: **orchestrated** (a saga [Orchestrator](#orchestrator)/manager drives it) vs **choreographed** (event-driven via [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub)).

**⚠️ Pitfalls:** missing idempotency; wrong compensation ordering; choreography sprawl (no single view of the whole flow); putting an **irreversible** step *before* the pivot transaction.

**🌍 Exemplars:** [microservices.io: Saga](https://microservices.io/patterns/data/saga.html) · [Azure Architecture Center: Saga](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga) · [Saga with MassTransit & Temporal](https://anhtu.dev/saga-pattern-distributed-transactions-microservices-1125).

**🔗 Cross-refs:** serves [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md); the pattern mechanics live in [c-06 #saga](../part-c-design-patterns/c-06-messaging-and-concurrency.md#saga); driven by an [Orchestrator](#orchestrator) or via choreography.

---

## 🎁 Takeaways

- **Same family, different questions.** Engine = *how* it runs · Workflow = *what steps + where are we* · Orchestrator = *who's told what, centrally* · Coordinator = *how peers agree* · Scheduler = *when* · Dispatcher = *who handles it* · Runner = *who fetches work* · Executor = *who runs it* · Pipeline = *in what order* · Saga = *consistency without a lock*. Pick the title that matches the *question*.
- **The title is a promise; the Pattern-DNA keeps it.** [Lens 5](../00-start-here/00-03-the-decomposition-method.md) picks the job title, [Lens 6](../00-start-here/00-03-the-decomposition-method.md) staffs it with patterns. An `Engine` with no reusable core, or a `Manager` that means nothing, is a title writing a check its code can't cash.
- **These compose — legibly.** Airflow = scheduler + executor + orchestrator over workflow DAGs; Temporal = workflow-engine + orchestrator; GitLab = runner + executor. Naming each *part* correctly is what keeps a combined system understandable.
- **Watch the classic confusions:** Engine vs Workflow (machine vs definition), Orchestrator vs Coordinator (command vs consensus), Scheduler vs Executor (when vs run), Runner vs Executor (fetch vs run), Pipeline vs Orchestrator (every-stage-runs vs branching control).
- **Next up:** roles that guard the edges of your system — [Boundaries & Access](d-02-boundaries-and-access.md) (Gateway, Client, Proxy, Adapter, Port…).

---

[← Prev: What Is a Role Name?](d-00-what-is-a-role-name.md) · **D · Lingo & Role Concepts → Execution & Orchestration** · [Next: Boundaries & Access →](d-02-boundaries-and-access.md)
