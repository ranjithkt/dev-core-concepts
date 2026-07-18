---
title: "Resilience & Integration Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-07"
summary: "The tactics that keep a system standing when its dependencies wobble — circuit breakers, bulkheads, retries, timeouts, rate limiters — plus the boundary patterns that let you integrate foreign and legacy systems without corrupting your domain."
---

[← Prev: Messaging & Concurrency Patterns](c-06-messaging-and-concurrency.md) · **C · Design Patterns → Resilience & Integration Patterns** · [Next: GoF Variants & Lesser-Known Patterns →](c-08-gof-variants-and-lesser-known.md)

# 🛡️ Resilience & Integration Patterns

Every pattern so far assumed the call you make *works*. This chapter is for the real world, where it doesn't. 🌩️ The database is having a moment, the payment vendor is timing out, a partner API just started returning `503`s, and the twenty-year-old mainframe you must integrate speaks a dialect that would give your clean domain model nightmares. These patterns are how a grown-up system **stays standing when the things it depends on fall over** — and how it **talks to foreign systems without catching their diseases**.

## 🏙️ The city, under stress

Back to the software city. The other pattern chapters furnished the *buildings*; this one installs the **emergency services and hardened infrastructure**. 🚒 A **circuit breaker** is the literal breaker in the building's electrical panel — when a downstream short keeps tripping it, it *stays* tripped so the fault can't burn the place down. A **bulkhead** is the watertight compartment in a ship's hull 🚢 (yes, the Titanic ran out of those) — flood one, the rest stay dry. A **rate limiter** is the turnstile at the stadium gate. And the **integration** patterns govern the *border crossings*: the customs-and-translation checkpoint (Anti-Corruption Layer 🛃), the embassy that makes calls abroad on your behalf (Ambassador 🕴️), and the strangler fig tree that slowly grows over a dying legacy building until it *becomes* the building (Strangler Fig 🌳).

## 🔬 Which lens are we serving?

In the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md), most patterns absorb a *variation* (Lens 6 — a new format, a new algorithm). Resilience patterns are a little different: they absorb **partial failure and load**. The force they answer isn't "this might *change*," it's "this might *fail, hang, or flood*." That force comes straight from your **-ilities** ([Lens 1 & 7](../00-start-here/00-03-the-decomposition-method.md)) — **reliability, availability, resilience**. And they live in a predictable place on the map: down on the **Infrastructure floor** and at the **seams between districts** (and between your city and the outside world), because that's exactly where the network — and its failures — live.

The **stability** half of this chapter (Circuit Breaker, Bulkhead, Retry, Timeout, Rate Limiter) traces to Michael Nygard's *Release It!* (Pragmatic Bookshelf) and is implemented, almost verbatim, by [Polly](https://github.com/App-vNext/Polly) (.NET), [resilience4j](https://github.com/resilience4j/resilience4j) (JVM), and catalogued by the [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/patterns/). The **integration** half comes from Evans' DDD and the same cloud-patterns catalog. Let's tour them.

## 🧭 How to choose among these

Start from the *symptom* — the force that's hurting — and the pattern falls out:

| 🩹 Your worry (the force) | ♟️ Reach for | 🗂️ Family |
| --- | --- | --- |
| A flaky dependency keeps failing and dragging you down with it | [**Circuit Breaker**](#circuit-breaker) | Stability |
| One slow/overloaded dependency is starving *unrelated* work | [**Bulkhead**](#bulkhead) | Stability |
| Failures are *transient* — a second try would probably succeed | [**Retry and Backoff**](#retry-and-backoff) | Stability |
| A call might hang forever and exhaust your threads | [**Timeout**](#timeout) | Stability |
| Too much traffic will overwhelm a resource or blow a quota | [**Rate Limiter**](#rate-limiter) | Stability |
| A foreign/legacy model would pollute your clean domain | [**Anti-Corruption Layer**](#anti-corruption-layer) | Integration |
| You want cross-cutting infra (TLS, telemetry) *without touching app code* | [**Sidecar**](#sidecar) | Integration |
| You want outbound resilience/routing handled *outside* your process | [**Ambassador**](#ambassador) | Integration |
| You must replace a legacy system with **no big-bang rewrite** | [**Strangler Fig**](#strangler-fig) | Integration |

> 🧠 **The two families, in one breath:** the **Stability** five wrap a *single outbound call* so failure and overload can't cascade — and they **compose** (that's the big interlude in the middle). The **Integration** four shape the *boundary* between your system and foreign/legacy ones — *where* helpers live and *how* models get translated.

---

**🧱 Family 1 · Stability patterns.** The next five are Nygard's "keep the system up" toolkit. Each one wraps an *outbound call* to a dependency you don't fully trust. Individually they're simple; the magic is that they **stack** — and the interlude after them shows exactly how (and why the order matters). Every one of them is a first-class strategy in both Polly and resilience4j.

## Circuit Breaker

**🎯 TL;DR:** The breaker in your electrical panel, for software. When a downstream dependency keeps failing, *stop calling it* — trip **open** and fail fast — so you don't waste threads, time, and user patience on a call that's going to fail anyway. Every so often, let one probe through to see if it's healthy again.

**✅ Use when:** you call a remote dependency that can fail or slow down, and repeated failing calls would pile up (exhausting threads/connections) or cascade into *your* callers. It gives the sick dependency room to recover instead of getting hammered while it's down.
**🚫 Not when:** the operation is a fast local, in-process call that can't "recover by waiting"; or a one-off where a plain [Timeout](#timeout) is enough. A breaker with no fallback and mistuned thresholds is worse than none.

**🔧 Structure — three states, and the transitions between them:**

```text
          trial call succeeds                 cooldown timer elapses
        ┌─────────────────────┐          ┌────────────────────────────┐
        ▼                     │          ▼                            │
    ┌────────┐  failures ≥ N  ┌────────┐ (fail fast) ┌───────────┐    │
    │ CLOSED │ ─────────────▶ │  OPEN  │ ──────────▶ │ HALF-OPEN │ ───┘
    └────────┘                └────────┘             └───────────┘
        ▲                          ▲                       │
        │                          └──── trial call fails ─┘
        └─ normal operation: calls flow, failures are counted
```

- **Closed** — calls flow normally; failures are counted.
- **Open** — the threshold was crossed; calls **fail fast** immediately (or hit a fallback) for a cooldown period. The dependency gets a break.
- **Half-Open** — after the cooldown, allow a *single* trial call. Success → back to **Closed**. Failure → straight back to **Open**.

Here's a minimal breaker you can trace end-to-end — notice it *is* a small state machine (the [State pattern](c-03-behavioral.md#state) applied at a dependency boundary):

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

public enum BreakerState { Closed, Open, HalfOpen }

public sealed class CircuitBreaker(int failureThreshold, TimeSpan cooldown)
{
    private BreakerState _state = BreakerState.Closed;
    private int _consecutiveFailures;
    private DateTime _openedAtUtc;
    private readonly object _gate = new();

    public async Task<T> ExecuteAsync<T>(Func<Task<T>> action)
    {
        lock (_gate)
        {
            if (_state == BreakerState.Open)
            {
                // Still cooling down? Refuse instantly — never touch the sick dependency.
                if (DateTime.UtcNow - _openedAtUtc < cooldown)
                    throw new BrokenCircuitException();
                _state = BreakerState.HalfOpen; // cooldown elapsed: let exactly one probe through
            }
        }

        try
        {
            var result = await action();
            OnSuccess();
            return result;
        }
        catch
        {
            OnFailure();
            throw;
        }
    }

    private void OnSuccess()
    {
        // A success (including the Half-Open probe) fully closes the circuit.
        lock (_gate) { _consecutiveFailures = 0; _state = BreakerState.Closed; }
    }

    private void OnFailure()
    {
        lock (_gate)
        {
            _consecutiveFailures++;
            // A failed probe re-opens immediately; otherwise trip once we cross the threshold.
            if (_state == BreakerState.HalfOpen || _consecutiveFailures >= failureThreshold)
            {
                _state = BreakerState.Open;
                _openedAtUtc = DateTime.UtcNow;
            }
        }
    }
}
```

**Takeaway:** the whole value is in the *Open* state — the seconds you spend **not** calling a dead dependency are what stop a local outage from becoming a system-wide brownout. In production you'd use Polly's `AddCircuitBreaker` (with a failure *ratio* over a sampling window, not a raw count), but the state machine is exactly this.

**🧬 Pattern-DNA / related:** it's the [State pattern](c-03-behavioral.md#state) at the boundary; pairs naturally with [Retry and Backoff](#retry-and-backoff) (retry the transient blip, but let the breaker stop a retry storm), [Timeout](#timeout), and a *fallback* (a cached/default response for the Open state). Heavily used in [Microservices](../part-a-layering/a-02-architectural-styles-catalog.md#microservices-soa).

**⚠️ Pitfalls & smells:** thresholds/timeouts mistuned so it *never opens* (useless) or *never closes* (permanent outage); **no fallback path**, so Open just throws in the user's face; letting more than one call through in Half-Open, causing a recovery stampede.

**🌍 Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) · [Netflix/Hystrix](https://github.com/Netflix/Hystrix) (historical — now in maintenance mode; it recommends resilience4j). Reference: [Azure — Circuit Breaker](https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker).

**🔗 Cross-refs:** serves the reliability/availability -ilities of [Lens 7](../00-start-here/00-03-the-decomposition-method.md); see it *composed* with Retry and Timeout in the [interlude](#composing-the-stability-patterns-order-matters) below.

## Bulkhead

**🎯 TL;DR:** Ship's watertight compartments. 🚢 Partition your resources — thread pools, connection pools, concurrency permits — so a flood in *one* compartment (a single overloaded dependency) can't sink the whole vessel. One dependency melting down should degrade *its* feature, not take the entire process with it.

**✅ Use when:** one process calls several dependencies of differing reliability, and you must guarantee that a slow/failing one can't consume *all* your threads or connections and starve the healthy ones. Classic save: the flaky "recommendations" service must never be able to exhaust the pool the "checkout" path needs.
**🚫 Not when:** there's a single dependency and a uniform workload — partitioning then just fragments capacity for no isolation benefit. And never size the compartments by guesswork.

**🔧 Structure — separate, bounded compartments per dependency:**

```text
   incoming work
        │
        ├─▶ [ Checkout pool  · 20 permits ] ─▶ payments API
        ├─▶ [ Reports  pool  ·  5 permits ] ─▶ analytics API   ← if this floods, it fills
        └─▶ [ Search   pool  · 10 permits ] ─▶ search API         only its OWN 5 permits
   one compartment saturating leaves the others untouched
```

The cheapest bulkhead in .NET is a per-dependency `SemaphoreSlim` that caps concurrency and rejects once a bounded queue fills:

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

public sealed class Bulkhead(int maxConcurrent, int maxQueue)
{
    private readonly SemaphoreSlim _slots = new(maxConcurrent, maxConcurrent);
    private int _waiting;

    public async Task<T> ExecuteAsync<T>(Func<Task<T>> action, CancellationToken ct)
    {
        // Reject fast once the waiting line is full — an unbounded queue is just a slower crash.
        if (Interlocked.Increment(ref _waiting) > maxQueue)
        {
            Interlocked.Decrement(ref _waiting);
            throw new BulkheadRejectedException();
        }
        try
        {
            await _slots.WaitAsync(ct); // contention here stays inside THIS compartment's budget
            try { return await action(); }
            finally { _slots.Release(); }
        }
        finally { Interlocked.Decrement(ref _waiting); }
    }
}

// One bulkhead PER dependency — the isolation is the whole point of the pattern.
// var checkout = new Bulkhead(maxConcurrent: 20, maxQueue: 50);
// var reports  = new Bulkhead(maxConcurrent: 5,  maxQueue: 10);
```

**Takeaway:** the numbers are the design. A bulkhead sized "generously for everything" is one shared pool wearing a disguise — the isolation only exists because `reports` physically *cannot* borrow `checkout`'s permits.

**🧬 Pattern-DNA / related:** the compartments are usually bounded [Object Pools](c-01-creational.md#object-pool) (connection/thread pools); it's the same isolation instinct the [Actor](c-06-messaging-and-concurrency.md#actor) model gets from private state and a [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) gets from a supervision tree — contain the blast radius. Pairs with [Circuit Breaker](#circuit-breaker) (isolate *and* stop calling).

**⚠️ Pitfalls & smells:** one shared pool for everything (defeats the entire purpose); pools sized by vibes instead of measured load; forgetting the *queue* bound, so a saturated compartment balloons memory instead of shedding load.

**🌍 Real-world exemplars:** [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (Bulkhead / ThreadPoolBulkhead) · [App-vNext/Polly](https://github.com/App-vNext/Polly) · [Netflix/Hystrix](https://github.com/Netflix/Hystrix). Reference: [Azure — Bulkhead](https://learn.microsoft.com/azure/architecture/patterns/bulkhead).

**🔗 Cross-refs:** an isolation tactic for the resilience -ility ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)); contrast with [Rate Limiter](#rate-limiter) (which caps *rate*, not *concurrency*).

## Retry and Backoff

**🎯 TL;DR:** Knock again — but *politely*. Many failures are **transient**: a dropped packet, a brief `503`, a leader election that lasted 200ms. A second attempt often just works. The discipline is in *how* you retry: wait longer each time (**exponential backoff**) and add randomness (**jitter**) so a thousand clients don't all retry in lockstep and turn a hiccup into a stampede. 🐎🐎🐎

**✅ Use when:** the failure is plausibly transient **and the operation is idempotent** — safe to run more than once. Reads are naturally safe; writes need an **idempotency key** so the server can dedupe.
**🚫 Not when:** the operation isn't idempotent and you have no dedupe key (retrying "place order" can double-submit — attach a client-generated idempotency/order key and stay generic about the domain); the error is *permanent* (a `400`/`404` won't improve on attempt five); or you'd be retrying inside a call that's *already* being retried a layer up (the delays multiply).

**🔧 Structure:** a loop that, on a *retryable* error, sleeps for `min(cap, base · 2^(attempt−1))` **randomized by jitter**, then tries again — up to a max attempt count. Here it is, traceable:

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

public static async Task<T> RetryAsync<T>(
    Func<Task<T>> action,
    int maxAttempts = 4,
    TimeSpan? baseDelay = null,
    TimeSpan? cap = null,
    CancellationToken ct = default)
{
    var @base = baseDelay ?? TimeSpan.FromMilliseconds(200);
    var ceiling = cap ?? TimeSpan.FromSeconds(10);

    for (var attempt = 1; ; attempt++)
    {
        try
        {
            return await action();
        }
        catch (Exception ex) when (attempt < maxAttempts && IsTransient(ex))
        {
            // Exponential window, clamped to a ceiling...
            var window = Math.Min(ceiling.TotalMilliseconds,
                                  @base.TotalMilliseconds * Math.Pow(2, attempt - 1));
            // ...then FULL jitter: sleep a uniformly-random slice of it, so callers desynchronize.
            var delay = TimeSpan.FromMilliseconds(Random.Shared.NextDouble() * window);
            await Task.Delay(delay, ct);
        }
        // Non-transient or out of attempts → the exception propagates. Fail honestly.
    }
}
```

In Polly v8 that's one declarative strategy — note it does jitter for you:

```csharp
using Polly;
using Polly.Retry;

var retry = new ResiliencePipelineBuilder()
    .AddRetry(new RetryStrategyOptions
    {
        MaxRetryAttempts = 3,
        BackoffType = DelayBackoffType.Exponential,
        UseJitter = true, // spreads the thundering herd
    })
    .Build();
```

**Takeaway:** backoff protects the *server*; jitter protects it from *your other clients*; the idempotency check protects your *data*. Skip any of the three and retries stop being a safety net and start being a self-inflicted DDoS.

**🧬 Pattern-DNA / related:** the essential partner of the [Circuit Breaker](#circuit-breaker) — retry the *transient blip*, but let the breaker cut you off before retries become a storm against a dependency that's genuinely down. Pairs with [Timeout](#timeout) (bound each attempt).

**⚠️ Pitfalls & smells:** retrying non-idempotent writes (double charges, duplicate orders); retrying *permanent* errors; **no backoff** (immediate retries = a retry storm); nested retries at multiple layers (3 × 3 × 3 = 27 attempts you didn't plan for).

**🌍 Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) (`AddRetry`, `DelayBackoffType.Exponential`, `UseJitter`) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (Retry). Reference: [Azure — Retry](https://learn.microsoft.com/azure/architecture/patterns/retry).

**🔗 Cross-refs:** the transient-fault half of the resilience -ility ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)); combined with breaker + timeout in the [interlude](#composing-the-stability-patterns-order-matters).

## Timeout

**🎯 TL;DR:** Don't wait for a table that's never coming. ⏱️ Bound how long you'll wait for an operation, then reclaim the thread/connection and fail *deterministically*. An unbounded wait isn't patience — it's a slow-motion resource leak that ends in thread-pool exhaustion.

**✅ Use when:** basically every outbound/blocking call. If it crosses the network or touches a lock/queue, it needs a bound.
**🚫 Not when:** the "operation" is genuinely meant to run unbounded (a long-lived stream, a background worker) — though even then you bound the *individual reads*.

**🔧 Structure — and the one nuance that trips everyone up:** there are **two** timeouts, and they mean different things:

```text
   ┌──────────── overall timeout (whole operation, retries included) ────────────┐
   │   attempt 1 [·· per-attempt timeout ··]  →  retry  →  attempt 2 [·· ··]      │
   └─────────────────────────────────────────────────────────────────────────────┘
```

A **per-attempt** timeout bounds a single try; an **overall** timeout bounds the entire operation *including all retries*. You usually want both. And crucially — a timeout must **cancel the underlying work**, not just stop waiting for it:

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

public static async Task<T> WithTimeoutAsync<T>(
    Func<CancellationToken, Task<T>> action,
    TimeSpan timeout,
    CancellationToken caller = default)
{
    using var cts = CancellationTokenSource.CreateLinkedTokenSource(caller);
    cts.CancelAfter(timeout); // pushes cancellation INTO the operation — not just an abandoned await
    try
    {
        return await action(cts.Token);
    }
    catch (OperationCanceledException) when (!caller.IsCancellationRequested)
    {
        // Our deadline fired (as opposed to the caller cancelling) → surface it as a timeout.
        throw new TimeoutException($"operation exceeded {timeout.TotalMilliseconds:n0} ms");
    }
}
```

**Takeaway:** a timeout that stops *awaiting* but leaves the request running underneath has fixed nothing — the connection is still held, the server still working. The `CancellationToken` flowing all the way down is what actually frees the resource.

**🧬 Pattern-DNA / related:** the innermost guard in a resilience stack; feeds the [Circuit Breaker](#circuit-breaker) (a timeout counts as a failure) and triggers a [Retry](#retry-and-backoff) (retry the timed-out attempt). Naturally expressed as [Decorator](c-02-structural.md#decorator)-style wrapping.

**⚠️ Pitfalls & smells:** missing timeouts (the #1 cause of cascading hangs); timeouts *longer than your own SLA* (they fire after you've already broken your promise); one timeout value for both fast and slow operations; not cancelling the underlying work on expiry.

**🌍 Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) (Timeout strategy, optimistic + `CancellationToken`) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (TimeLimiter). Reference: [Azure — reliable design / timeouts](https://learn.microsoft.com/azure/architecture/patterns/) (paired with Retry + Circuit Breaker).

**🔗 Cross-refs:** the deterministic-failure guarantee behind the availability -ility ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)); the two-timeout distinction is demonstrated in the [interlude](#composing-the-stability-patterns-order-matters).

## Rate Limiter

**🎯 TL;DR:** The turnstile at the stadium gate. 🎟️ Meter how fast requests get through so you never overwhelm a resource or blow a quota. Server-side it protects *you* (and enforces per-tenant fairness); client-side it keeps you *under* a partner's published limit. (You'll also hear the server-side flavor called a **throttle** — same idea, shed or delay excess load.)

**✅ Use when:** a resource has a real capacity ceiling or a contractual quota, or one noisy tenant could hog everything. Protect the database, respect the vendor's `1000 req/min`, guarantee each customer their fair slice.
**🚫 Not when:** there's genuinely no scarcity to protect — a limiter then just adds latency and a failure mode for nothing.

**🔧 Structure — two classic algorithms, pick your burst behavior:**

```text
  TOKEN BUCKET (allows bursts)              LEAKY BUCKET (smooths to a steady drip)
   tokens drip in at a fixed rate            requests pour into a queue...
   ┌───────────────┐                         ┌───────────────┐
   │ ● ● ● ●        │ ← refill                │ ▓▓▓▓▓▓        │
   │ ● ● ●          │  up to capacity         │ ▓▓▓▓          │
   └──────┬────────┘                         └──────┬────────┘
   a request spends 1 token;                 ...that "leaks" out at a CONSTANT rate;
   burst = bucket size                       overflow is dropped; output is smooth
```

- **Token bucket** — tokens accrue at a steady rate up to a cap; each request spends one. Idle time "saves up" tokens, so it **permits bursts** up to the bucket size.
- **Leaky bucket** — requests queue and drain at a *constant* rate, smoothing bursts into a steady outflow; overflow is rejected.

.NET ships both in `System.Threading.RateLimiting`. Here's a token bucket protecting an endpoint, signalling rejection *properly*:

```csharp
using System;
using System.Threading.RateLimiting;
using System.Threading.Tasks;

var limiter = new TokenBucketRateLimiter(new TokenBucketRateLimiterOptions
{
    TokenLimit = 100,                              // bucket capacity == the biggest allowed burst
    TokensPerPeriod = 20,                          // refill 20 tokens...
    ReplenishmentPeriod = TimeSpan.FromSeconds(1), // ...every second == 20 req/s sustained
    QueueLimit = 50,                               // callers MAY briefly wait for a token, bounded
    QueueProcessingOrder = QueueProcessingOrder.OldestFirst,
    AutoReplenishment = true,
});

public async Task<IResult> HandleAsync(HttpRequest req)
{
    using RateLimitLease lease = await limiter.AcquireAsync(permitCount: 1);
    if (!lease.IsAcquired)
    {
        // Never drop silently. Tell the caller to slow down and WHEN to come back.
        return Results.StatusCode(429); // 429 Too Many Requests + a Retry-After header
    }
    return await ForwardAsync(req);
}
```

**Takeaway:** the algorithm choice is a product decision — token bucket forgives bursty-but-polite clients; leaky bucket enforces a rigid cadence. Either way, a limiter that *silently* drops requests is a debugging nightmare: emit `429` + `Retry-After` so honest clients can back off.

**🧬 Pattern-DNA / related:** a load-shedding cousin of the [Bulkhead](#bulkhead) (rate vs. concurrency); often the *outermost* policy in a stack (reject early — see the [interlude](#composing-the-stability-patterns-order-matters)); pairs with client-side [Retry and Backoff](#retry-and-backoff) that honors `Retry-After`.

**⚠️ Pitfalls & smells:** one global limit with **no per-tenant fairness** (one whale starves the minnows); silent throttling with no `429`/`Retry-After`; limiting on the wrong dimension (requests when the scarce thing is *rows scanned* or *bytes*).

**🌍 Real-world exemplars:** [App-vNext/Polly](https://github.com/App-vNext/Polly) (RateLimiter, wrapping `System.Threading.RateLimiting`) · [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) (RateLimiter). Reference: [Azure — Throttling](https://learn.microsoft.com/azure/architecture/patterns/throttling).

**🔗 Cross-refs:** protects the scalability/availability -ilities ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)); commonly enforced out-of-process by an [Ambassador](#ambassador) or gateway.

## Composing the Stability Patterns (Order Matters)

Here's the payoff: those five aren't used alone — you **stack** them around one call, and the **order of the stack changes the behavior**. Both Polly (.NET) and tower (Rust) model this the same way: a resilience stack is an *onion*, and **the first layer you add is the outermost** — it sees the request first and the response last.

**The canonical order, outer → inner:** `Rate Limiter → Overall Timeout → Retry → Circuit Breaker → per-attempt Timeout → the call`. The reasoning:

- **Rate limiter outermost** — shed excess load *before* spending a single retry or timeout on a request you're going to reject anyway.
- **Overall timeout** next — caps the *whole* operation, retries included, so you never blow past your caller's SLA no matter how the inner retries play out.
- **Retry** inside that — each attempt re-enters the inner layers fresh.
- **Circuit breaker** inside retry — so it evaluates *every attempt* and can trip mid-sequence (fail the remaining retries fast). *(This is a real choice: breaker **inside** retry sees individual attempts; breaker **outside** retry sees only the final post-retry result. Pick per intent.)*
- **Per-attempt timeout** innermost — bounds a *single* try, so one hung attempt can't devour the whole overall-timeout budget.

Here's exactly that as a Polly v8 pipeline. Read the `Add…` calls top-to-bottom as outer-to-inner:

```csharp
using System.Net;
using System.Net.Http;
using Polly;
using Polly.CircuitBreaker;
using Polly.Retry;
using Polly.Timeout;

ResiliencePipeline<HttpResponseMessage> pipeline =
    new ResiliencePipelineBuilder<HttpResponseMessage>()
        // 1. OUTERMOST — overall timeout: the entire operation, all retries included.
        .AddTimeout(TimeSpan.FromSeconds(10))
        // 2. Retry — must ALSO handle the inner timeout, or a per-attempt timeout would never
        //    surface as a retryable failure.
        .AddRetry(new RetryStrategyOptions<HttpResponseMessage>
        {
            MaxRetryAttempts = 3,
            BackoffType = DelayBackoffType.Exponential,
            UseJitter = true,
            ShouldHandle = new PredicateBuilder<HttpResponseMessage>()
                .Handle<HttpRequestException>()
                .Handle<TimeoutRejectedException>()
                .HandleResult(r => r.StatusCode == HttpStatusCode.ServiceUnavailable),
        })
        // 3. Circuit breaker — INSIDE retry, so it judges each attempt and can short-circuit the rest.
        .AddCircuitBreaker(new CircuitBreakerStrategyOptions<HttpResponseMessage>
        {
            FailureRatio = 0.5,
            SamplingDuration = TimeSpan.FromSeconds(10),
            MinimumThroughput = 10,
            BreakDuration = TimeSpan.FromSeconds(30),
        })
        // 4. INNERMOST — per-attempt timeout: one slow try can't eat the whole 10s budget.
        .AddTimeout(TimeSpan.FromSeconds(2))
        .Build();

HttpResponseMessage response = await pipeline.ExecuteAsync(
    async ct => await httpClient.GetAsync("https://api.example.com/quote", ct));
```

The **two timeouts are deliberate**: the outer caps the whole retried operation; the inner caps a single attempt. Swap Retry and Circuit Breaker and you change *when the breaker counts a failure*. This is why "just add Polly" isn't a plan — the arrangement is the design.

Rust's [tower](https://github.com/tower-rs/tower) builds the exact same onion with `ServiceBuilder`, and follows the identical rule — **first layer added is outermost**:

```rust
use std::time::Duration;
use tower::{ServiceBuilder, ServiceExt};

// `TransientRetry` implements `tower::retry::Policy`: it decides which errors are retryable
// and supplies the backoff schedule (exponential + jitter).
let service = ServiceBuilder::new()
    // OUTERMOST — shed load before doing any work on a doomed request.
    .rate_limit(100, Duration::from_secs(1))     // RateLimit layer: 100 req / second
    // Overall deadline for the whole (post-limit) operation.
    .timeout(Duration::from_secs(10))            // Timeout layer
    // Retry transient failures per the policy.
    .retry(TransientRetry::with_max(3))          // Retry layer
    // A concurrency cap IS a bulkhead — bound in-flight work into the inner service.
    .concurrency_limit(20)                       // ConcurrencyLimit layer  == bulkhead
    .service(downstream);                         // INNERMOST — the real call

// Want a PER-ATTEMPT timeout instead of an overall one? Move `.timeout(..)` BELOW `.retry(..)`
// so it wraps a single call rather than the whole retry loop — precisely Polly's two-timeout point.
```

**Takeaway:** resilience is *compositional*. You don't pick one stability pattern — you assemble the stack, and **the order encodes the policy**. Get it wrong and you get surprising behavior (a breaker that never trips, a timeout that guillotines your retries, a rate limiter that meters requests you were about to reject anyway). Polly and tower differ only in syntax; the onion is the same. Polly additionally offers `Fallback` and `Hedging` layers for graceful degradation — more onion rings for the same call.

---

**🔗 Family 2 · Integration & topology patterns.** The stability five hardened a *single call*. The next four zoom out to the **boundary** between your system and the systems you don't control: *where* a helper runs (in your process? beside it? in front of the legacy monolith?) and *how* a foreign model gets translated so it never rots your domain.

## Anti-Corruption Layer

**🎯 TL;DR:** A customs-and-translation checkpoint at your border. 🛃 A legacy or third-party system speaks its own language and models the world its own (often ugly) way. The Anti-Corruption Layer (ACL) **translates** their concepts into *yours* — and back — so their model can *never leak inward* and corrupt your clean domain. It's the concept from Evans' DDD, and it's fundamentally a **translation boundary**.

**✅ Use when:** you must integrate with a model you don't control (a legacy CRM, a partner's baroque API, another bounded context) and you refuse to let its vocabulary infect your domain. Essential during a [Strangler Fig](#strangler-fig) migration, sitting between the new and old worlds.
**🚫 Not when:** the external model is already clean and aligned with yours — then a thin [Adapter](c-02-structural.md#adapter) suffices and a whole ACL is overkill. (The difference: an **Adapter** reshapes *one* interface; an **ACL** is a whole *layer* — adapters + facades + translators — guarding a bounded-context seam.)

**🔧 Structure — your domain, the foreign model, and the translator between them:**

```text
  ┌───────────────┐   your terms   ┌────────────────────────┐   their terms   ┌────────────┐
  │  YOUR DOMAIN   │ ◀────────────▶ │  ANTI-CORRUPTION LAYER  │ ◀────────────▶ │  LEGACY /   │
  │ (clean model)  │                │ translate · adapt · map │                │  FOREIGN     │
  └───────────────┘                └────────────────────────┘                └────────────┘
                                  all the "corruption" stops HERE
```

Watch it translate a legacy CRM's shape into a clean domain `Customer` — one place, and only one place, knows the CRM's quirks:

```csharp
// --- OUR domain: clean, and all the rest of the app ever sees ---
public sealed record Customer(CustomerId Id, EmailAddress Email, CustomerTier Tier);
public enum CustomerTier { Standard, Gold, Platinum }

// --- The FOREIGN model: the CRM's shape, quarantined behind the ACL ---
public sealed record LegacyCrmContact(string CustomerNo, string Mail, string RankCode);

// --- The Anti-Corruption Layer: a translator wearing the "Gateway" job title ---
public interface ICustomerGateway { Task<Customer> FindAsync(CustomerId id, CancellationToken ct); }

public sealed class CrmAntiCorruptionLayer(ILegacyCrmClient crm) : ICustomerGateway
{
    public async Task<Customer> FindAsync(CustomerId id, CancellationToken ct)
    {
        LegacyCrmContact contact = await crm.GetContactAsync(id.Value, ct); // speak THEIR protocol here
        return Translate(contact);                                          // foreign → ours, right here
    }

    private static Customer Translate(LegacyCrmContact c) => new(
        Id: new CustomerId(c.CustomerNo),
        Email: EmailAddress.Parse(c.Mail),
        Tier: c.RankCode switch // their opaque codes → our ubiquitous language
        {
            "P" => CustomerTier.Platinum,
            "G" => CustomerTier.Gold,
            _   => CustomerTier.Standard,
        });
}
```

**Takeaway:** the win is *containment*. When the CRM adds a bizarre new `RankCode`, exactly one file changes — the ACL — and your domain never learns the word "RankCode" exists. The moment a `LegacyCrmContact` shows up in your domain services, the ACL has failed.

**🧬 Pattern-DNA / related:** built from [Adapter](c-02-structural.md#adapter) + [Facade](c-02-structural.md#facade) + a [Translator/Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#translator) role, and it typically wears the [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) job title. It's how you keep bounded contexts honest in [Hexagonal / Ports & Adapters](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters).

**⚠️ Pitfalls & smells:** an ACL that *leaks the foreign model anyway* (foreign types in your domain signatures = no ACL at all); letting it ossify into permanent infrastructure instead of shrinking as the legacy is retired.

**🌍 Real-world exemplars:** [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) (ACL illustrated at bounded-context seams). References: [Azure — Anti-Corruption Layer](https://learn.microsoft.com/azure/architecture/patterns/anti-corruption-layer) · Evans, *Domain-Driven Design*.

**🔗 Cross-refs:** a boundary/translation tactic — [Lens 4](../00-start-here/00-03-the-decomposition-method.md) (slices/bounded contexts) meets [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the seam pattern for a [Strangler Fig](#strangler-fig) migration.

## Sidecar

**🎯 TL;DR:** A motorcycle sidecar. 🏍️ Deploy a helper as a **separate process/container right next to your app**, sharing its lifecycle and host, to add capabilities — TLS termination, metrics, config, service discovery, proxying — **without changing a line of app code**. The defining trait: it's **out-of-process**, not a library.

**✅ Use when:** you want cross-cutting *infrastructure* concerns co-located with the app but decoupled from it, and ideally **language-agnostic** — one sidecar image serves your Go, Java, and Rust services identically, and you can upgrade it independently.
**🚫 Not when:** an in-process library would do the job with less latency and operational weight — a sidecar adds a network hop and a second thing to deploy, monitor, and version.

**🔧 Structure — two containers, one pod, `localhost` between them:**

```text
   ┌────────────────────── Pod / Host (shared lifecycle) ──────────────────────┐
   │   ┌────────────────┐        localhost        ┌───────────────────────────┐ │
   │   │   YOUR APP       │ ◀─────────────────────▶ │   SIDECAR                  │ │
   │   │ (any language)   │                         │ (Envoy / Dapr):           │ │
   │   └────────────────┘                          │  TLS · metrics · config · │ │
   │                                                │  retries · service disc.  │ │
   │                                                └────────────┬──────────────┘ │
   └─────────────────────────────────────────────────────────────┼───────────────┘
                                                                   ▼  network
```

There's usually **no app code** to show — that's the point. Your service just makes an ordinary local call (with Dapr, e.g. `POST http://localhost:3500/v1.0/invoke/orders/method/place`) and the sidecar handles mTLS, retries, tracing, and discovery on the way out. The "code" is the *deployment topology*: co-locate the two containers and let them talk over `localhost`.

**Takeaway:** a sidecar moves cross-cutting plumbing *out of every app, in every language,* into one independently-shipped process. You trade a `localhost` hop for never reimplementing (or re-deploying) mTLS and telemetry in five languages again.

**🧬 Pattern-DNA / related:** it's a [Proxy](c-02-structural.md#proxy)/[Decorator](c-02-structural.md#decorator) promoted to the *process* level; conceptually an [Interceptor/Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) that runs beside you rather than inside you. The outbound-specialized flavor is the [Ambassador](#ambassador).

**⚠️ Pitfalls & smells:** a chatty sidecar that adds real latency; **putting business logic in the sidecar** (it's for infra concerns only); ignoring the extra failure mode (now the *sidecar* can be down).

**🌍 Real-world exemplars:** [envoyproxy/envoy](https://github.com/envoyproxy/envoy) (the canonical service-mesh sidecar proxy) · [dapr/dapr](https://github.com/dapr/dapr) (a sidecar *runtime* for building-block APIs). Reference: [Azure — Sidecar](https://learn.microsoft.com/azure/architecture/patterns/sidecar).

**🔗 Cross-refs:** an operational/deployment shape — the infra edge of the [Microservices](../part-a-layering/a-02-architectural-styles-catalog.md#microservices-soa) style; the whole idea of pushing [Lens 7](../00-start-here/00-03-the-decomposition-method.md) -ilities out of app code.

## Ambassador

**🎯 TL;DR:** An embassy that makes calls abroad on your behalf. 🕴️ A specialized [Sidecar](#sidecar) that owns your **outbound** network connectivity — it applies retries, timeouts, circuit-breaking, routing, and monitoring to calls *leaving* your process, so your app just makes a simple local request and the ambassador deals with the hostile network. It's a **client-side, out-of-process proxy**.

**✅ Use when:** you want connection resilience *without* baking it into every app and language — especially valuable for **legacy apps you can't modify** to add a resilience library. It's the sidecar variant aimed squarely at egress.
**🚫 Not when:** an in-process client with [Polly](#composing-the-stability-patterns-order-matters)/tower is simpler and you control the code; or the call is so latency-critical that an extra local hop hurts.

**🔧 Structure — your app makes a trivial local call; the ambassador survives the network:**

```text
   ┌──────────────┐   simple local call    ┌──────────────────────┐   hostile network   ┌──────────┐
   │  YOUR APP     │ ─────────────────────▶ │  AMBASSADOR (egress)   │ ─────────────────▶ │  REMOTE  │
   │ "GET /quote"  │       localhost         │ retry · timeout · CB   │  (retries happen   │ SERVICE  │
   └──────────────┘                         │ routing · TLS · metrics│   out here)        └──────────┘
                                            └──────────────────────┘
```

**Here's the beautiful part:** the ambassador is *where the whole Stability family from earlier actually lives* in a service mesh. The [Circuit Breaker](#circuit-breaker), [Retry and Backoff](#retry-and-backoff), and [Timeout](#timeout) you'd otherwise wire into app code with Polly get offloaded into Envoy running as an ambassador — configured once, applied uniformly to every outbound call from every service, in any language.

**Takeaway:** Sidecar is the general shape ("a helper beside me"); Ambassador is the *outbound-connectivity specialization* ("a helper that makes my remote calls for me"). It's how a mesh gives a 20-year-old app circuit breakers it was never written to have.

**🧬 Pattern-DNA / related:** a [Proxy](c-02-structural.md#proxy) at the process level and a specialization of [Sidecar](#sidecar); wears the [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)/[Proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy) role; the out-of-process home for the whole [stability stack](#composing-the-stability-patterns-order-matters).

**⚠️ Pitfalls & smells:** duplicating logic that really belongs in a shared gateway; **hiding failures from the consumer** (the app can't react to a problem it never sees); the extra hop's latency on hot paths.

**🌍 Real-world exemplars:** [envoyproxy/envoy](https://github.com/envoyproxy/envoy) (routinely deployed as an ambassador/egress proxy). Reference: [Azure — Ambassador](https://learn.microsoft.com/azure/architecture/patterns/ambassador).

**🔗 Cross-refs:** the out-of-process realization of this chapter's Stability family; a boundary role from [Part D · Boundaries & Access](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy).

## Strangler Fig

**🎯 TL;DR:** The strangler fig tree. 🌳 In the rainforest, a fig seedling sprouts on a host tree, grows *around* it, and slowly takes over until the host rots away and the fig stands in its place. Migrate a legacy system the same way: put a routing **facade** in front, peel off **one capability at a time** to new code, and route each request to *either* the new implementation (for migrated features) or the old (for the rest) — until the legacy is fully "strangled" and can be deleted. **No big-bang rewrite.** (Coined by Martin Fowler, who watched literal strangler figs in Queensland.)

**✅ Use when:** you have a risky-to-replace legacy system and must keep **delivering value continuously** during the migration — you can't afford a multi-year freeze-and-rewrite (which so often ships late, or never).
**🚫 Not when:** the system is small enough that a clean rewrite is genuinely cheaper than the facade machinery; or you can't find a clean **interception seam** (no place to sit the router), in which case new and old will diverge messily.

**🔧 Structure — a facade routes to new-or-old, and the balance shifts over time:**

```text
                  ┌──────────────────────┐   migrated routes   ┌───────────────┐
   requests ─────▶│  ROUTING FACADE        │ ──────────────────▶ │  NEW SERVICE   │  ← grows
                  │ (per-route / per-flag) │   everything else   ├───────────────┤
                  │                        │ ──────────────────▶ │  LEGACY SYSTEM │  ← shrinks → gone
                  └──────────────────────┘                     └───────────────┘
   Day 1: 100% legacy   →   each sprint flips a route to NEW   →   Day N: legacy deleted, facade retired
```

The router itself is tiny — the discipline is flipping one flag at a time and verifying:

```csharp
// The facade the WHOLE app calls. It knows nothing but "new or old?" per request.
public interface ICheckout { Task<Receipt> PlaceAsync(Order order, CancellationToken ct); }

public sealed class CheckoutRouter(
    ICheckout legacy,
    ICheckout modern,
    IMigrationFlags flags) : ICheckout
{
    public Task<Receipt> PlaceAsync(Order order, CancellationToken ct) =>
        flags.IsMigrated("checkout.place", order.Region) // incremental, per-feature, per-region cutover
            ? modern.PlaceAsync(order, ct)               // this slice is migrated → new code
            : legacy.PlaceAsync(order, ct);              // not yet → old code still serves it
}

// Day 1: every flag false → 100% legacy, zero risk. Each sprint flips one flag true, ship, verify.
// When all flags are true: delete `legacy`, delete the router — the fig has replaced the tree. 🌳
```

**Takeaway:** the essence is **incrementalism** — each step is small, reversible (flip the flag back), and independently shippable, so risk stays low the entire way. During coexistence, an [Anti-Corruption Layer](#anti-corruption-layer) usually sits between new and old so the legacy model doesn't leak into the new code you're so carefully building.

**🧬 Pattern-DNA / related:** built on a [Facade](c-02-structural.md#facade) + a router/[Proxy](c-02-structural.md#proxy); leans on an [Anti-Corruption Layer](#anti-corruption-layer) at the seam; it's the safe on-ramp *toward* [Microservices / a modular monolith](../part-a-layering/a-02-architectural-styles-catalog.md#microservices-soa).

**⚠️ Pitfalls & smells:** the facade/router becomes **permanent** because the migration never actually finishes (the fig never fully strangles the host); no clean seam, so old and new drift apart and you now maintain *two* diverging systems.

**🌍 Real-world exemplars:** *(honest gap)* — there's no single canonical open-source repo, because Strangler Fig is a **migration approach**, not a library or a one-class pattern. It's documented as a named pattern by [Martin Fowler](https://martinfowler.com/bliki/StranglerFigApplication.html) (who coined it) and the [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/patterns/strangler-fig).

**🔗 Cross-refs:** a structural-migration tactic — [Lens 3/4](../00-start-here/00-03-the-decomposition-method.md) applied *over time*; combines [Facade](c-02-structural.md#facade) + [ACL](#anti-corruption-layer) into a whole approach worth its own worked case later in [Part E](../part-e-combinations/e-06-anti-patterns-and-smells.md).

## 🎁 Takeaways

- **Two families, one chapter.** The **Stability** five ([Circuit Breaker](#circuit-breaker), [Bulkhead](#bulkhead), [Retry and Backoff](#retry-and-backoff), [Timeout](#timeout), [Rate Limiter](#rate-limiter)) wrap a single outbound call so failure and load can't cascade. The **Integration** four ([Anti-Corruption Layer](#anti-corruption-layer), [Sidecar](#sidecar), [Ambassador](#ambassador), [Strangler Fig](#strangler-fig)) shape the *boundary* between your system and foreign/legacy ones.
- **The force is different.** Unlike most Lens-6 patterns that absorb *variation*, these absorb **partial failure and load** — they serve the reliability/availability/resilience **-ilities** ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)) and live on the Infrastructure floor and at boundaries.
- **Circuit Breaker is a 3-state machine** — Closed → Open → Half-Open — and its value is the *Open* state: the calls it *refuses* to make.
- **Retry needs all three legs:** idempotency (protect your data), backoff (protect the server), jitter (protect it from your other clients).
- **Resilience composes, and order encodes policy.** `Rate Limiter → Overall Timeout → Retry → Circuit Breaker → per-attempt Timeout → call`. Polly (C#) and tower (Rust) both build this onion, first-added = outermost. The [ordering](#composing-the-stability-patterns-order-matters) *is* the design.
- **Integration is about place and translation.** ACL = translate so the foreign model never leaks; Sidecar/Ambassador = push infra out-of-process (Ambassador is the outbound-connectivity specialization, and the mesh's home for the whole stability stack); Strangler Fig = replace legacy **incrementally**, one flag at a time, until the old tree is gone.

You now have the *core* pattern toolbox — creational, structural, behavioral, DDD, enterprise, messaging, and resilience. Patterns are the **tactics** (Lens 6). But the catalog runs deeper: the next six lessons are the **reference wing** — [GoF variants & lesser-known patterns](c-08-gof-variants-and-lesser-known.md), the [rest of the PoEAA catalog](c-09-enterprise-poeaa-remainder.md), [enterprise integration](c-10-enterprise-integration-patterns.md), [cloud & distributed](c-11-cloud-and-distributed.md), [concurrency](c-12-concurrency-patterns.md), and [functional & reactive](c-13-functional-and-reactive.md) — before we change altitude in Part D from "what tactic solves this?" to "what *job title* does this whole component wear?" 💼

---

[← Prev: Messaging & Concurrency Patterns](c-06-messaging-and-concurrency.md) · **C · Design Patterns → Resilience & Integration Patterns** · [Next: GoF Variants & Lesser-Known Patterns →](c-08-gof-variants-and-lesser-known.md)
