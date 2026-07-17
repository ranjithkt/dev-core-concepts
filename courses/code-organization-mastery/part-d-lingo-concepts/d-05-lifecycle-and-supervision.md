---
title: "Lifecycle & Supervision"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-05"
summary: "The job titles that create, supervise, and tear down other components — and how to tell Manager (often a smell) from Supervisor, Controller, Monitor, and Watchdog."
---

[← Prev: Transformation & Flow](d-04-transformation-and-flow.md) · **D · Lingo & Role Concepts → Lifecycle & Supervision** · [Next: Events & Reactive →](d-06-events-and-reactive.md)

# 🛠️ Lifecycle & Supervision

Every software city needs a facilities crew: the components whose whole job is to *start*, *watch over*, and *shut down* the components that do the real work. 🏙️ These are the role names in this lesson — and they are the ones people abuse the most. Call something a `Supervisor` and readers know it restarts children on failure; call it a `Manager` and readers know… almost nothing (that's the joke, and also the smell). This lesson pins down 13 lifecycle job titles so that the name on the door actually tells you what the person inside does. The two tables below are your quick-reference org chart.

**(a) When something goes wrong, who does what?**

| Role | Owns a lifecycle? | Reaction when things break |
| --- | --- | --- |
| [Manager](#manager) | Yes — a *fleet* | Coordinates start/stop/reconcile of many subordinates (may restart via child controllers) |
| [Supervisor](#supervisor) | Yes — its *children* | **Restarts children on failure/crash** per a declared policy (one_for_one…) |
| [Controller](#controller) | No — drives *state* | Re-reconciles: sees drift, acts to converge back to the desired state |
| [Monitor](#monitor) | No | **Observes** health/termination and *reports/reacts* — it doesn't restart anything itself |
| [Watchdog](#watchdog) | No | Fires on a missed heartbeat (a **hang**) → kill / restart / reboot |

**(b) Who runs or holds the components?**

| Role | What it runs / holds |
| --- | --- |
| [Host](#host) | The app's *lifetime + resources* (DI, config, logging, workers); graceful start/stop |
| [Kernel](#kernel) | The privileged *minimal core* mediating fundamental resources |
| [Runtime](#runtime) | The *execution substrate* (CLR/JVM) or a *container* runtime (runc) |
| [Container](#container) | An *OS-level isolation unit* (namespaces + cgroups) packaging one process |

---

## Manager

- **TL;DR** — 🎯 The department head who owns the lifecycle of a whole *fleet* of subordinates — or, when misused, the junk-drawer name that means "does stuff."
- **When to use / when NOT.** Use it for a *real* aggregator that starts/stops/reconciles a set of controllers, services, or resources at a system's top level (`ConnectionManager` owns the pool's connections). **Do NOT** reach for it as a default suffix when you can't think of a name — that's how God objects are born.
- **Pattern-DNA** — [Facade](../part-c-design-patterns/c-02-structural.md#facade) + [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) over subordinates, plus a long-running control loop that owns start/stop ordering.
- **Pitfalls & smells.** ⚠️ `Manager` is *the* canonical code-smell name: vague, catch-all, and a magnet for unrelated responsibilities. If the name doesn't say what it manages, split it into precise roles (Supervisor, Registry, Coordinator).
- **Exemplars.** [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) (`kube-controller-manager` embeds dozens of reconciliation controllers) · [systemd/systemd](https://github.com/systemd/systemd) (PID 1 service manager).
- **Cross-refs.** [d-00 · What is a role name](d-00-what-is-a-role-name.md) · [b-04 · Principles & heuristics](../part-b-oo-foundations/b-04-principles-and-heuristics.md) · forward to [e-06 · Anti-patterns & smells](../part-e-combinations/e-06-anti-patterns-and-smells.md).
- **Code.** A bloated `OrderManager` doing five jobs, versus the honest names it should have been:

```csharp
// ❌ SMELL: "Manager" hides five unrelated responsibilities behind one vague noun.
public class OrderManager
{
    public void PlaceOrder(Order o) { /* validation */ }
    public void ChargeCard(Order o) { /* payment gateway calls */ }
    public void ReserveInventory(Order o) { /* warehouse writes */ }
    public void SendConfirmationEmail(Order o) { /* SMTP */ }
    public decimal CalculateTax(Order o) { /* tax rules */ return 0m; }
}

// ✅ NAMED SPLIT: each collaborator's title tells you exactly what it does.
public class OrderValidator      { public void Validate(Order o) { } }
public class PaymentGateway      { public void Charge(Order o) { } }
public class InventoryReserver   { public void Reserve(Order o) { } }
public class OrderConfirmationNotifier { public void Notify(Order o) { } }
public class TaxCalculator       { public decimal For(Order o) => 0m; }

// ✅ LEGIT Manager: it genuinely owns the *lifecycle of a set* — start/stop of a pool.
public class ConnectionManager : IAsyncDisposable
{
    private readonly List<Connection> _pool = new();
    public Connection Acquire() => _pool.First(c => c.IsIdle);
    public async ValueTask DisposeAsync()
    {
        foreach (var c in _pool) await c.CloseAsync(); // owns teardown ordering
    }
}
```

---

## Supervisor

- **TL;DR** — 🎯 The parent that starts, stops, and **restarts its children on failure** per a declared policy — the heart of a supervision tree ("let it crash").
- **When to use / when NOT.** Use it when uptime depends on *automatic, policy-driven restart*: push risky work down the tree and keep the "error kernel" safe. **Do NOT** catch exceptions defensively in the child when a supervisor could just restart it cleanly.
- **Pattern-DNA** — [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) supervision + [Bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) isolation; restart strategies (one_for_one / one_for_all / rest_for_one) bounded by a restart intensity.
- **Pitfalls & smells.** Infinite crash-restart loops with no intensity limit; supervisors holding business state (keep them thin); over-broad `one_for_all` bouncing healthy siblings.
- **Exemplars.** [erlang/otp](https://github.com/erlang/otp) (the `supervisor` behaviour — origin of the role) · [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) · [Akka supervision docs](https://doc.akka.io/docs/akka/current/general/supervision.html).
- **Cross-refs.** Reacts to *failure* where [Monitor](#monitor) reacts to *termination* and [Watchdog](#watchdog) reacts to *hangs*.
- **Code.** A minimal supervise-and-restart loop with an intensity cap:

```csharp
public sealed class Supervisor
{
    private readonly Func<CancellationToken, Task> _startChild;
    private readonly int _maxRestarts;
    private readonly TimeSpan _within;

    public Supervisor(Func<CancellationToken, Task> startChild, int maxRestarts, TimeSpan within)
        => (_startChild, _maxRestarts, _within) = (startChild, maxRestarts, within);

    public async Task RunAsync(CancellationToken ct)
    {
        var restarts = new Queue<DateTimeOffset>();
        while (!ct.IsCancellationRequested)
        {
            try
            {
                await _startChild(ct);   // child runs until it crashes or completes
                return;                  // normal completion → nothing to restart
            }
            catch (Exception ex) when (!ct.IsCancellationRequested)
            {
                var now = DateTimeOffset.UtcNow;
                restarts.Enqueue(now);
                while (restarts.Count > 0 && now - restarts.Peek() > _within)
                    restarts.Dequeue();                     // slide the window

                if (restarts.Count > _maxRestarts)
                    throw new InvalidOperationException(     // escalate to *our* parent
                        "Restart intensity exceeded — escalating.", ex);

                // "let it crash": log and loop back to restart the child.
            }
        }
    }
}
```

---

## Controller

- **TL;DR** — 🎯 A non-terminating **reconciliation loop**: observe current state, diff against desired state, act to converge — the role Kubernetes made famous.
- **When to use / when NOT.** Use it for declarative, self-healing management of resources (operators). **Do NOT** confuse it with an MVC *Controller* (a request handler) — same word, different job.
- **Pattern-DNA** — [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) over resource events driving a [State](../part-c-design-patterns/c-03-behavioral.md#state) convergence loop; **level-triggered**, idempotent reconcile.
- **Pitfalls & smells.** Edge-triggered logic that misses events (be level-triggered); doing work directly instead of *requesting* it; hot loops with no backoff.
- **Exemplars.** [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) (Job/Deployment/Node controllers) · [K8s Controllers docs](https://kubernetes.io/docs/concepts/architecture/controller/).
- **Cross-refs.** Aggregated by a [Manager](#manager); a cousin of [Governor](#governor). See also [d-01 · Execution & orchestration](d-01-execution-and-orchestration.md).

---

## Monitor

- **TL;DR** — 🎯 The watcher: it **observes** another component's health/liveness and reacts to state changes or termination — without owning that component's lifecycle.
- **When to use / when NOT.** Use it to *detect* failure/termination and trigger a response (alert, notify, hand off to a restarter). **Do NOT** let it also restart things — that blurs it into a Supervisor/Watchdog.
- **Pattern-DNA** — [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) over lifecycle events (poll or `watch()` → `Terminated`).
- **Pitfalls & smells.** ⚠️ Three unrelated "Monitors" get conflated: the **lifecycle watcher** (this one), the **Hoare concurrency monitor** (a mutex + condition variables), and observability "monitoring." Name which you mean. Also: false positives from too-aggressive liveness checks.
- **Exemplars.** [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) (`kubelet` + PLEG reconcile reported vs actual container state) · [Akka `context.watch` docs](https://doc.akka.io/docs/akka/current/general/supervision.html).
- **Cross-refs.** Detects for a [Supervisor](#supervisor)/[Watchdog](#watchdog) to act on; cousin of [Sentinel](#sentinel).

---

## Watchdog

- **TL;DR** — 🎯 The timer with a grudge: the subject must "pet" it on a heartbeat; miss the deadline and the watchdog assumes a **hang** and kills/restarts/reboots it. 🐕
- **When to use / when NOT.** Use it to recover from *hangs/deadlocks* a crash-based supervisor can't catch (the process is alive but stuck). **Do NOT** pet it from a thread that stays alive while the real work is wedged — that's a false "healthy."
- **Pattern-DNA** — Heartbeat + deadline enforced with a [Timeout](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout); miss → corrective action (kill/restart/reboot).
- **Pitfalls & smells.** Too-tight deadlines cause spurious restarts; the watchdog can *mask* a real deadlock instead of prompting a fix.
- **Exemplars.** [systemd/systemd](https://github.com/systemd/systemd) (`sd_notify(WATCHDOG=1)` software watchdog) · [Podman sd_notify docs](https://docs.podman.io/en/v4.3/markdown/options/sdnotify.html).
- **Cross-refs.** Catches *hangs* where [Supervisor](#supervisor) catches *crashes* and [Monitor](#monitor) catches *termination*.

---

## Governor

- **TL;DR** — 🎯 The regulator that keeps the system inside a safe envelope — a rate/throughput limiter, or an HA agent governing which node is primary and when to fail over.
- **When to use / when NOT.** Use it to *bound* a variable (request rate, throughput, cluster leadership). **Do NOT** deploy a single governor as an HA single point of failure — give it its own quorum/consensus.
- **Pattern-DNA** — Feedback regulation (measure → compare to limit → throttle) via a [Rate Limiter](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter); for HA, a [State](../part-c-design-patterns/c-03-behavioral.md#state) machine over leader election.
- **Pitfalls & smells.** Throttle limits set without measurement (starving or overloading); split-brain when leadership governance loses consensus.
- **Exemplars.** [zalando/patroni](https://github.com/zalando/patroni) (PostgreSQL HA "template" governor: leader election + failover) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (RateLimiter as throughput governance).
- **Cross-refs.** Cousin of [Sentinel](#sentinel) and [Supervisor](#supervisor).

---

## Sentinel

- **TL;DR** — 🎯 A dedicated **monitor + failover** agent for one service topology: watch primaries/replicas, agree that the master is down, promote a replica, reconfigure clients.
- **When to use / when NOT.** Use it for automated failover of a stateful primary/replica cluster when you want HA *without* a full orchestrator. **Do NOT** run too few sentinels — you need a quorum, or you'll get wrong failover decisions.
- **Pattern-DNA** — Distributed [Observer](../part-c-design-patterns/c-03-behavioral.md#observer)s reaching quorum on "objectively down," then a [State](../part-c-design-patterns/c-03-behavioral.md#state) transition (leader election → promotion → client reconfig).
- **Pitfalls & smells.** ⚠️ Split-brain on a network partition; and don't confuse the HA-agent "Sentinel" with the *sentinel-value* programming idiom (a boundary marker).
- **Exemplars.** [redis/redis](https://github.com/redis/redis) (`sentinel.c` monitors masters/replicas + auto failover) · [Redis Sentinel docs](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/).
- **Cross-refs.** A specialized [Monitor](#monitor) with [Governor](#governor)-style failover.

---

## Bootstrapper Composer

- **TL;DR** — 🎯 The startup crew that **wires the object graph** — the Composition Root: the single place near `Main`/`Program`/`Startup` where all collaborators are composed.
- **When to use / when NOT.** Use it to centralize *all* assembly at one startup location so dependencies are explicit and swappable — one per entry point. **Do NOT** let the DI container leak into business code as a Service Locator, and **do NOT** scatter composition across the app.
- **Pattern-DNA** — Composition Root using [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection); registrations wire Factories/Providers and run once at startup.
- **Pitfalls & smells.** Multiple/scattered composition roots; heavy business logic living in bootstrap that belongs in components.
- **Exemplars.** [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) (`Program.cs`/Generic Host composition root) · [autofac/Autofac](https://github.com/autofac/Autofac) · [google/guice](https://github.com/google/guice) ("@Inject as the new `new`").
- **Cross-refs.** Uses a DI [Container](#container); a cousin of [Assembler](#assembler) and [Host](#host).
- **Code.** A composition root — the *one* place that knows how the graph is wired:

```csharp
public static class Program
{
    public static async Task Main(string[] args)
    {
        var services = new ServiceCollection();

        // Composition Root: register every collaborator, once, here.
        services.AddSingleton<IClock, SystemClock>();
        services.AddSingleton<IOrderRepository, SqlOrderRepository>();
        services.AddScoped<PaymentGateway>();
        services.AddScoped<OrderValidator>();
        services.AddScoped<CheckoutService>();     // depends on the three above

        await using var provider = services.BuildServiceProvider();

        // Resolve the *root* object only; the rest is injected, never located.
        var checkout = provider.GetRequiredService<CheckoutService>();
        await checkout.RunAsync();
    }
}
```

---

## Host

- **TL;DR** — 🎯 The building superintendent: it owns the application's *lifetime and resources* — DI, config, logging, background workers — and provides graceful start/run/stop.
- **When to use / when NOT.** Use it to run long-lived services/background workers with a managed lifecycle (startup ordering, graceful shutdown). **Do NOT** let a hosted service block startup or ignore the shutdown token — that breaks graceful stop.
- **Pattern-DNA** — Lifecycle owner as a [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) (start → run → stop) that owns the [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) container/config/logging; hosts `IHostedService`/`BackgroundService`.
- **Pitfalls & smells.** The Host turning into a God object holding business logic; conflating an application *Host* with a language [Runtime](#runtime) or a [Container](#container) runtime.
- **Exemplars.** [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) (Generic Host + `IHostedService`) · [.NET Generic Host docs](https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host) · [systemd/systemd](https://github.com/systemd/systemd) (OS-level service host).
- **Cross-refs.** Wired by a [Bootstrapper Composer](#bootstrapper-composer); cousin of [Manager](#manager).

---

## Kernel

- **TL;DR** — 🎯 The privileged **minimal core** that mediates access to fundamental resources and provides the base execution/isolation primitives (OS kernel; microkernel core; the supervision "error kernel").
- **When to use / when NOT.** Reserve the name for a *genuinely minimal, trusted* core everything else builds on. **Do NOT** call a bloated god-module a "kernel" — a kernel doing app work isn't a kernel.
- **Pattern-DNA** — A [Facade](../part-c-design-patterns/c-02-structural.md#facade)/contract boundary over privileged resources (primarily an *architectural* role — see the [a-02 microkernel/plugin](../part-a-layering/a-02-architectural-styles-catalog.md#microkernel-plugin) style); in supervision, the *error kernel* keeps life-sustaining state at the safe center.
- **Pitfalls & smells.** ⚠️ Three senses to disambiguate: OS kernel vs microkernel *architecture* vs Erlang *error kernel*. And: risky logic placed *inside* the error kernel instead of at the leaves.
- **Exemplars.** [torvalds/linux](https://github.com/torvalds/linux) (the OS kernel) · [dotnet/runtime](https://github.com/dotnet/runtime) (CLR execution core) · [error-kernel pattern](https://buildplease.com/pages/supervisors-csharp/).
- **Cross-refs.** Cousin of [Runtime](#runtime), [Host](#host), and [Container](#container).

---

## Runtime

- **TL;DR** — 🎯 The **execution substrate**: a managed-language runtime (CLR/JVM providing JIT/GC/threading) *or* a container runtime (runc/crun) that instantiates OS isolation. Two meanings, one word.
- **When to use / when NOT.** Use it for the layer that *executes/hosts* code or containers, distinct from the application. **Do NOT** treat the runtime as a home for app logic, and always say *which* runtime you mean.
- **Pattern-DNA** — A language runtime executes code much like an [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) (JIT/GC/type-loading); a container runtime realizes the OCI runtime-spec via namespaces/cgroups.
- **Pitfalls & smells.** ⚠️ Confusing *language* runtime with *container* runtime (extremely common); assuming one GC/threading model everywhere.
- **Exemplars.** [dotnet/runtime](https://github.com/dotnet/runtime) (CLR: JIT/GC/threading) · [opencontainers/runc](https://github.com/opencontainers/runc) (reference OCI runtime) · [OCI Runtime Spec](https://specs.opencontainers.org/runtime-spec/).
- **Cross-refs.** Neighbors [Kernel](#kernel) and [Container](#container).

---

## Container

- **TL;DR** — 🎯 An **OS-level isolation unit** — namespaces + cgroups instantiated from an OCI config bundle — that packages and isolates a single process.
- **When to use / when NOT.** Use it for process/resource isolation, reproducible packaging, and density without a full VM. **Do NOT** treat a container as a full VM (the security boundary is weaker) or bake mutable state into the image.
- **Pattern-DNA** — A protection-[Proxy](../part-c-design-patterns/c-02-structural.md#proxy)-style isolation boundary built from a config bundle; a low-level [Runtime](#runtime) (runc) instantiates it, a high-level one (containerd/CRI-O) manages its lifecycle.
- **Pitfalls & smells.** ⚠️ Conflating an OS **container** with a **DI/IoC container** (see [Bootstrapper Composer](#bootstrapper-composer)) or a collection "container"; PID 1 signal-handling mistakes.
- **Exemplars.** [moby/moby](https://github.com/moby/moby) (Docker Engine container lifecycle) · [opencontainers/runc](https://github.com/opencontainers/runc) · [K8s container runtimes docs](https://kubernetes.io/docs/setup/production-environment/container-runtimes/).
- **Cross-refs.** Realized by a [Runtime](#runtime); isolated over a [Kernel](#kernel).

---

## Assembler

- **TL;DR** — 🎯 The component that **assembles collaborators into a working whole** at startup — the composition-root wiring role that builds the object graph. (In PoEAA, "DTO Assembler" is a *different*, related role — a mapper.)
- **When to use / when NOT.** Use it when object-graph construction is complex enough to name and you want construction concerns *out* of the components. **Do NOT** overload the word — say whether you mean composition-root wiring or a PoEAA DTO Assembler.
- **Pattern-DNA** — A [Builder](../part-c-design-patterns/c-01-creational.md#builder) assembling the graph at the Composition Root (DI registration → resolution).
- **Pitfalls & smells.** An Assembler that also runs business logic; assembly smeared across the codebase instead of one root.
- **Exemplars.** [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) (composition root assembles the graph) · [autofac/Autofac](https://github.com/autofac/Autofac) · [google/guice](https://github.com/google/guice) (the injector assembles the object graph).
- **Cross-refs.** Same family as [Bootstrapper Composer](#bootstrapper-composer); for the PoEAA mapper sense see [d-04 · Mapper](d-04-transformation-and-flow.md#mapper).

---

[← Prev: Transformation & Flow](d-04-transformation-and-flow.md) · **D · Lingo & Role Concepts → Lifecycle & Supervision** · [Next: Events & Reactive →](d-06-events-and-reactive.md)
