---
title: "Case: Multi-Region API Platform"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-09"
summary: "Reason from 'front a fleet of services with one secure, fast, always-up API' to a cloud-pattern gateway topology — auth, rate-limit, aggregate, cache, materialized reads — every box traceable to the lens that produced it."
---

[← Prev: Case: Real-Time Event-Streaming Analytics](e-08-case-realtime-streaming-analytics.md) · **E · Combinations → Case: Multi-Region API Platform** · [Next: Case: Distributed Job Scheduler →](e-10-case-distributed-job-scheduler.md)

# 🚪 Case: Multi-Region API Platform

Real-Time Event-Streaming Analytics ([e-08](e-08-case-realtime-streaming-analytics.md)) tamed a never-ending *stream* — the pressure was volume flowing one way. This case rotates the problem ninety degrees. Now the pressure is a *crowd at the front door*: thousands of callers, dozens of tenants, and a whole **fleet** of backend services behind you — orders, billing, prefs, catalog — each with its own uptime, its own owners, its own bad days. Your job is to be the *one* address the world talks to, and to keep that address **secure, fast, and up** even when a backend (or an entire region) is on fire. 🔥

This is the **edge** shape of our software city 🏙️: a single guarded gate where every request is authenticated, authorized, throttled, and routed — where cross-cutting concerns are *hoisted out* of the services and paid for once, at the door. The star role — the [**API Gateway**](../part-c-design-patterns/c-11-cloud-and-distributed.md#api-gateway) — is going to fall out of the lenses almost on its own. Our job is to *watch it happen* so we can redo the reasoning on our own fleet.

> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md), and to keep the retry honest we pick **one** primary language: **C#** with an ASP.NET-flavored middleware pipeline, because a chain of `IMiddleware`-style links is *exactly* the vocabulary an edge speaks. (We keep it framework-light and illustrative, not tied to one runtime.)

## The brief

> Put one **API platform** in front of a fleet of backend microservices. It must **authenticate** callers (federated identity / tokens), **authorize** per tenant, **rate-limit** per client, **aggregate** several backend calls into one response, serve hot reads from a **materialized view**, isolate failures per-upstream, stay up when a dependency (or a whole region) degrades, and be **observable**.

Ranked **-ilities** (the two that decide every tie-break):

1. **Availability / resilience** 🛡️ — a failing upstream (or region) must not take the platform down. Degrade a slice, never the whole response.
2. **Security** 🔒 — authentication + per-tenant authorization + tenant isolation, all **deny-by-default**. A missing rule means *no*, not *maybe*.

(Distant third: **latency** ⚡ — a cache + a materialized view for the hot reads. We'll honor it, but ties break toward availability and security.)

## Walking the lenses

### Lens 1 — Capabilities & Language

The verbs list themselves: **authenticate**, **authorize**, **rate-limit**, **route**, **aggregate**, **cache**, **project**, **report health**. The nouns become our ubiquitous language:

- **Request** — one inbound call, still un-trusted until proven otherwise.
- **Principal** — the *who* behind a request, established from a verified token.
- **Tenant** — the isolation boundary; every Principal belongs to exactly one.
- **Route** — the mapping from an inbound path to an **Upstream** (a backend service).
- **Policy** — the rule that says whether *this* Principal may perform *this* action on *this* tenant.
- **Rollup / Composite** — one response assembled from several upstream calls.

**Alternative considered & rejected:** let clients call each backend directly — no edge at all, just publish the service URLs and hand out tokens. Tempting (zero gateway code!), but it *smears* every cross-cutting concern across every service: authn, authz, rate-limiting, and logging get re-implemented (differently, and wrongly) in each backend, and one team's mistake becomes a tenant-isolation breach. We insist on a single guarded edge. That decision alone plants the seam we cash in at Lens 6.

### Lens 2 — Axes of Change (the money lens 💰)

What varies **independently**? Each axis is a candidate **seam**:

- **Axis A — the set of cross-cutting concerns.** Today: authn, authz, rate-limit, log. Tomorrow: add a WAF check, a request-signing verifier, a quota meter. *Real, high-churn.* → seam for an **offloading** chain where each concern is one removable link.
- **Axis B — the set of routes and backends.** New service next quarter, a path re-mapped next week, one call becoming a fan-out of three. *Real.* → seam for **routing**, and — as backends multiply — for **aggregating** many upstream calls into one response.
- **Axis C — the set of hot read models.** The dashboard read is hammered; its shape drifts as the product grows. *Real.* → seam for a **materialized view** decoupled from the write model.
- **Axis D — regions / deployment topology** (active-active multi-region, per-region stamps). *Speculative today.* → **defer** (this becomes the Lens 7 headliner).

**Alternative considered & rejected:** bake the concerns straight into the router as one big `HandleRequest()` that checks the token, looks up the policy, counts the rate, and dispatches — all inline. It's the fastest thing to type, but Axis A is *real* churn: every new concern edits (and re-tests) the one method every request flows through, and the order of checks silently rots. A chain of one-job links costs one interface; it pays for itself the first time Security asks to insert a step *before* rate-limiting. We separate the three *real* axes (A/B/C) from the *speculative* one (D) and defer D deliberately.

### Lens 3 — Layers & the Dependency Rule

Three levels of abstraction, dependencies pointing **inward** (see [the Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)):

- **Domain (innermost):** `Principal`, `Tenant`, `Policy`, `Route` and their **invariants** — e.g. "a Principal without a Tenant is invalid," "deny-by-default is the identity of an empty policy set." Depends on *nothing* — no HTTP, no token library, no cache client.
- **Application:** the **edge pipeline** assembly, the **aggregation** policy, and the **read** policy — orchestration, no I/O.
- **Infrastructure (outermost):** the token issuer/validator, the upstream HTTP clients, the cache, the view store. Depends **inward** through ports (`IEdgeMiddleware`, `IUpstreamCall`, `IViewStore`).

**Alternative considered & rejected:** a "smart" `Principal` that validates its own JWT by calling the identity provider (`Principal.FromToken(jwt)` reaching out over the network). Convenient, and utterly wrong: the domain would depend outward on an HTTP client and a token library, and you could never unit-test an authorization rule without a live IdP. Token *verification* is infra behind a port; the domain only ever sees an already-trusted `Principal`.

### Lens 4 — Slices / Modules

Cluster capabilities into **vertical** slices, not just horizontal layers:

- `edge/` — the pipeline spine and the `IEdgeMiddleware` port.
- `auth/` — Authenticator, Authorizer, Policy, the token-validation adapter.
- `routing/` — the route table and the Router link.
- `aggregation/` — the Aggregator and the per-upstream resilient callers.
- `readmodel/` — the projector (write side) and the reader (read side).

Slicing `auth/` apart from `routing/` matters for -ility #2: a change to a policy rule can't accidentally reshape how requests are dispatched, and each district 🏘️ has one set of owners.

**Alternative considered & rejected:** one flat `Gateway.cs` god-module holding token checks + policy + rate counting + routing + fan-out + caching. Zero isolation — and it quietly kills the [**Bulkhead**](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) we'll want at Lens 6, because every concern shares one blast radius and one deploy.

### Lens 5 — Responsibilities & Role Names

Give every component a job title. If you can't, it's doing too much:

- [**Gateway**](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) — the single front door; owns the edge pipeline.
- [**Authenticator**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#authenticator) — turns a token into a trusted `Principal` (or rejects).
- [**Authorizer**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#authorizer) + [**Policy**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#policy) — a [**Gatekeeper**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#gatekeeper) that says yes/no, deny-by-default; a [**Guard**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#guard) protecting each route.
- [**Limiter**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#limiter) — the rate-limit link; sheds load before it reaches an upstream. An [**Enforcer**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#enforcer) of the per-client budget.
- **Router / Aggregator** — dispatch to one upstream, or fan out and compose many.
- [**Breaker**](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#breaker) + [**Cache**](../part-d-lingo-concepts/d-03-data-and-state.md#cache) — per-upstream isolation and the hot-read shortcut.
- [**Health Check**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#health-check) + [**Meter**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#meter) / [**Counter**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#counter) — liveness and observability, riding alongside (mention).

**Alternative considered & rejected:** a single `RequestProcessor` that authenticates, authorizes, limits, routes, aggregates, *and* caches. You literally cannot name its one job — the surest smell that it's seven components in a trench coat. Split it; each name above earns its keep and can be tested, deployed, and reasoned about alone.

### Lens 6 — Patterns at each seam

Now we shop the [pattern catalog](../part-c-design-patterns/c-11-cloud-and-distributed.md#api-gateway) for each seam Lens 2 exposed:

- **Seam A (concerns vary)** → the edge itself is an [**API Gateway**](../part-c-design-patterns/c-11-cloud-and-distributed.md#api-gateway); hoisting concerns out of the services is [**Gateway Offloading**](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-offloading), wired as a [**Chain of Responsibility**](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) so each concern is one removable link. Identity is [**Federated Identity**](../part-c-design-patterns/c-11-cloud-and-distributed.md#federated-identity) + [**Access Token**](../part-c-design-patterns/c-11-cloud-and-distributed.md#access-token) verification; deny-at-the-door is the [**Gatekeeper**](../part-c-design-patterns/c-11-cloud-and-distributed.md#gatekeeper); per-client shaping is a [**Rate Limiter**](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter).
- **Seam B (routes/backends vary)** → path dispatch is [**Gateway Routing**](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-routing); composing N calls into one response is [**Gateway Aggregation**](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-aggregation), where each upstream call is isolated by a per-upstream [**Circuit Breaker**](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + [**Bulkhead**](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) + [**Timeout**](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout).
- **Seam C (hot reads vary)** → serve them from a [**Materialized View**](../part-c-design-patterns/c-11-cloud-and-distributed.md#materialized-view) fed by domain events (a nod to [**CQRS**](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs)), with [**Cache-Aside**](../part-c-design-patterns/c-11-cloud-and-distributed.md#cache-aside) in front of the still-live upstream reads.
- **Cross-cutting forces** → liveness is [**Health Endpoint Monitoring**](../part-c-design-patterns/c-11-cloud-and-distributed.md#health-endpoint-monitoring) → the [**Health Check**](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#health-check) role; out-of-process helpers (auth, metrics) can ride as an [**Ambassador**](../part-c-design-patterns/c-07-resilience-and-integration.md#ambassador) / [**Sidecar**](../part-c-design-patterns/c-07-resilience-and-integration.md#sidecar); blast-radius isolation is [**Cell-Based**](../part-a-layering/a-07-deployment-topologies.md#cell-based) deployment (mention). Only reach for [**Backends for Frontends**](../part-c-design-patterns/c-11-cloud-and-distributed.md#backends-for-frontends) when clients truly diverge.

**Alternative considered & rejected:** wire aggregation as a *sequential* set of upstream calls sharing one thread pool and no breaker — call orders, then billing, then prefs, return when all three return. This *destroys* -ility #1: one slow upstream stalls the whole response, and a shared pool means its backlog starves the others (the exact opposite of a Bulkhead). Fan out concurrently, isolate each upstream, and compose *partial* results — a dead backend becomes a degraded slice, never a 500.

### Lens 7 — Forces Check (YAGNI 🔪 + did we deliver the top two?)

Pressure-test the structure and **collapse speculative over-engineering** ([DRY/KISS/YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

**The headliner call: single region + failover behind a cell boundary vs standing up full active-active multi-region on day one.** "Multi-region" is *the* reflex for "always-up platform," and the catalog is happy to sell you [**Geode**](../part-c-design-patterns/c-11-cloud-and-distributed.md#geode) and [**Deployment Stamps**](../part-c-design-patterns/c-11-cloud-and-distributed.md#deployment-stamps). But list what active-active actually buys us *today*: cross-region write consistency, global data replication, and conflict resolution — i.e. it solves **Axis D**, the axis we explicitly deferred. Against our current SLA, it adds replication lag, split-brain risk, and a doubling of operational surface — a heavy tax to solve a problem we don't yet have. So we ship **one region with a warm failover**, and we draw a [**Cell-Based**](../part-a-layering/a-07-deployment-topologies.md#cell-based) boundary now so that "go multi-region" later is *adding cells*, not a rewrite. That's YAGNI with an escape hatch. We also decline [**Backends for Frontends**](../part-c-design-patterns/c-11-cloud-and-distributed.md#backends-for-frontends) until a second client type proves it needs a different shape, and we materialize *only* the one read that's provably hot.

**Alternative considered & rejected:** build the materialized view for *every* read "so they're all fast." That's speculative denormalization — each view is a projector to write, a consistency window to reason about, and a schema to migrate. Cold reads are fine fanning out on demand; we pay the materialized-view tax only where the read volume has already earned it.

**God-component check:** none — the `Gateway` only composes links; every link has one verb. ✅

**Did the structure deliver the top-2 -ilities?**

- **Availability/resilience:** concurrent fan-out, a per-upstream Breaker+Bulkhead+Timeout, partial-result composition, and a materialized-view read path that survives when the write-side backends are down. A region loss is a failover, not an outage. ✅
- **Security:** every request passes the Authenticator then the Authorizer *before* any Router runs; policies are deny-by-default and scoped per tenant; the edge is the *only* door. ✅

We loop lenses 3–6 once more mentally, find nothing to split or add, and stop. Structure settled.

## The design that fell out

| Component (role) | Pattern(s) inside | Born at lens | Catalog link |
|---|---|---|---|
| **Gateway / EdgePipeline** | API Gateway + Gateway Offloading / Chain of Responsibility | L1, L2·A, L6 | [api-gateway](../part-c-design-patterns/c-11-cloud-and-distributed.md#api-gateway) · [offloading](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-offloading) · [cor](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) |
| **Authenticator** | Federated Identity + Access Token | L2·A, L5, L6 | [federated-identity](../part-c-design-patterns/c-11-cloud-and-distributed.md#federated-identity) · [access-token](../part-c-design-patterns/c-11-cloud-and-distributed.md#access-token) · [authenticator](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#authenticator) |
| **Authorizer + Policy** (Gatekeeper/Guard) | Gatekeeper, deny-by-default | L2·A, L5, L6 | [gatekeeper](../part-c-design-patterns/c-11-cloud-and-distributed.md#gatekeeper) · [authorizer](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#authorizer) · [policy](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#policy) |
| **RateLimiter** (Limiter/Enforcer) | Rate Limiter | L2·A, L6 | [rate-limiter](../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter) · [limiter](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#limiter) |
| **Router / Aggregator** | Gateway Routing + Gateway Aggregation | L2·B, L6 | [routing](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-routing) · [aggregation](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-aggregation) |
| **ResilientUpstream** (Breaker) | Circuit Breaker + Bulkhead + Timeout + Cache-Aside | L6, L7 | [breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) · [bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) · [cache-aside](../part-c-design-patterns/c-11-cloud-and-distributed.md#cache-aside) |
| **Materialized View** (Projector + Reader) | Materialized View + CQRS | L2·C, L6 | [materialized-view](../part-c-design-patterns/c-11-cloud-and-distributed.md#materialized-view) · [cqrs](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) |
| **Health Check / Meter** | Health Endpoint Monitoring | L5, L6 | [health-endpoint](../part-c-design-patterns/c-11-cloud-and-distributed.md#health-endpoint-monitoring) · [health-check](../part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md#health-check) |

ASCII of the edge 🚪:

```
   clients (Access Token, Federated Identity)
        │
        ▼
 ┌──────────────── the edge = API Gateway ────────────────┐
 │  Authenticator → Authorizer → RateLimiter → Router      │   offloading chain (CoR)
 └──────────────────────────┬──────────────────────────────┘   deny-by-default
                            │ dispatch
            ┌───────────────┴────────────────┐
            ▼                                 ▼
     Gateway Aggregation              Materialized-View read path
   (fan out, compose N→1)               (O(1) keyed lookup)
   ┌─────┬───────┬─────┐                        ▲
   ▼     ▼       ▼      each upstream:           │ domain events
[Orders][Billing][Prefs]  Breaker+Bulkhead   ┌───┴──────┐
  up      up      up      +Timeout+Cache      │ Projector │
                                              └───────────┘
  ── health/metrics ride alongside (Health Check · Meter · Counter) ──
```

## The code

Three seams — the parts where the *combination* lives. Everything else is glue.

**Seam 1 — the `IEdgeMiddleware` port + the `EdgePipeline` running as a Chain of Responsibility.** This is the offloading spine (Lens 2·A + Lens 6). Each cross-cutting concern is one link; the `Router` is the terminal link; deny-by-default means a link can *stop* the chain before it ever reaches a backend.

```csharp
// PORT (app-owned): one link in the edge chain. Each does ONE cross-cutting job.
public interface IEdgeMiddleware
{
    Task InvokeAsync(RequestContext ctx, EdgeDelegate next);
}
public delegate Task EdgeDelegate(RequestContext ctx);

// The Gateway composes the links into a Chain of Responsibility.
public sealed class EdgePipeline
{
    private readonly IReadOnlyList<IEdgeMiddleware> _links; // order = the chain (Axis A)

    public EdgePipeline(IReadOnlyList<IEdgeMiddleware> links) => _links = links;

    public Task DispatchAsync(RequestContext ctx)
    {
        // fold the links right-to-left into one delegate; the Router is the tail.
        EdgeDelegate next = _ => Task.CompletedTask;
        for (var i = _links.Count - 1; i >= 0; i--)
        {
            var link = _links[i];
            var forward = next;                     // capture the rest of the chain
            next = c => link.InvokeAsync(c, forward);
        }
        return next(ctx);                           // run the whole chain
    }
}
```

A concrete link is tiny and testable in isolation — no HTTP, no live IdP, pure policy:

```csharp
// An Authorizer link: DENY-BY-DEFAULT. No matching policy => 403, chain stops here.
public sealed class Authorizer : IEdgeMiddleware
{
    private readonly IPolicyStore _policies;
    public Authorizer(IPolicyStore policies) => _policies = policies;

    public async Task InvokeAsync(RequestContext ctx, EdgeDelegate next)
    {
        if (ctx.Principal is null) { ctx.Reject(401); return; }  // Authenticator ran first
        var policy = _policies.For(ctx.Principal.TenantId, ctx.Route);
        if (policy is null || !policy.Permits(ctx))              // absent rule == NO
        {
            ctx.Reject(403);                                     // stop: never reaches Router
            return;
        }
        await next(ctx);                                         // permitted -> next link
    }
}
```

> 🌍 **The shape isn't C#-only.** The same offloading chain is a Node/Express stack —
> ```js
> app.use(authenticate); app.use(authorize); app.use(rateLimit); app.use(router);
> ```
> Different syntax, identical trail: each `use()` is one link in a Chain of Responsibility, and the router is the tail.

**Seam 2 — Gateway Aggregation with per-upstream resilience.** This absorbs Axis B where it blooms: routing to *many* backends at once. The `Aggregator` fans out concurrently; each upstream is wrapped once in a [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) that adds Cache-Aside + Bulkhead + Circuit Breaker + Timeout, and returns a *fallback slice* instead of throwing — so one dead backend degrades its slice, not the whole response (Lens 6 + -ility #1).

```csharp
// Composes several upstream calls into ONE response. Each upstream is isolated,
// so a slow/dead backend degrades its slice — it never fails the response (-ility #1).
public sealed class ProfileAggregator
{
    private readonly IUpstreamCall<Orders>  _orders;
    private readonly IUpstreamCall<Billing> _billing;
    private readonly IUpstreamCall<Prefs>   _prefs;

    public async Task<ProfileView> AggregateAsync(UserRef user, CancellationToken ct)
    {
        // fan out concurrently — three independent bulkheads, not one shared pool.
        var orders  = _orders.InvokeAsync(user, ct);
        var billing = _billing.InvokeAsync(user, ct);
        var prefs   = _prefs.InvokeAsync(user, ct);
        await Task.WhenAll(orders, billing, prefs);

        // compose PARTIAL results: a tripped breaker returns its fallback slice,
        // so the caller gets a 200 (Degraded=true), never a 500.
        var view = new ProfileView(orders.Result, billing.Result, prefs.Result);
        view.Degraded = orders.Result.IsFallback
                     || billing.Result.IsFallback
                     || prefs.Result.IsFallback;
        return view;
    }
}

// One upstream, wrapped once: Cache-Aside, then Bulkhead-bounded concurrency,
// then Circuit Breaker + Timeout. Returns a fallback instead of throwing.
public sealed class ResilientUpstream<T> : IUpstreamCall<T>
{
    private readonly IBackend<T> _backend;
    private readonly ICache _cache;
    private readonly Bulkhead _bulkhead;        // bounds in-flight calls to THIS upstream
    private readonly CircuitBreaker _breaker;   // opens after N consecutive failures
    private readonly TimeSpan _timeout;
    private readonly T _fallback;

    public async Task<T> InvokeAsync(UserRef user, CancellationToken ct)
    {
        if (_cache.TryGet<T>(user.Key, out var hit)) return hit; // Cache-Aside hot path
        if (_breaker.IsOpen) return _fallback;                   // fail fast; don't pile on
        try
        {
            var value = await _bulkhead.RunAsync(
                () => _backend.FetchAsync(user, ct).WaitAsync(_timeout, ct));
            _breaker.RecordSuccess();
            _cache.Set(user.Key, value);
            return value;
        }
        catch (Exception ex) when (ex is TimeoutException or BackendException)
        {
            _breaker.RecordFailure();   // may trip the breaker OPEN
            return _fallback;           // degrade THIS slice only
        }
    }
}
```

**Seam 3 — the Materialized View read path.** The hot dashboard read must not fan out to three backends on every hit. Instead, domain events keep a denormalized view current (the [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) split), and the read becomes an O(1) keyed lookup that stays fast — and *available* — even while the write-side backends are busy (Lens 2·C + Lens 6).

```csharp
// WRITE side: domain events keep a denormalized read model current.
public sealed class TenantDashboardProjector
{
    private readonly IViewStore _view;
    public TenantDashboardProjector(IViewStore view) => _view = view;

    public Task On(OrderPlaced e) =>
        _view.MutateAsync(e.TenantId, v => v with { OpenOrders = v.OpenOrders + 1 });

    public Task On(InvoicePaid e) =>
        _view.MutateAsync(e.TenantId, v => v with { Outstanding = v.Outstanding - e.Amount });
}

// READ side: the hot query is O(1) — one keyed lookup, no aggregation, no fan-out.
public sealed class DashboardReader
{
    private readonly IViewStore _view;
    public DashboardReader(IViewStore view) => _view = view;

    public ValueTask<DashboardView> GetAsync(TenantId tenant) => _view.GetAsync(tenant);
}
```

**How the three seams snap together** — the composition root, where the edge is assembled:

```csharp
// The Gateway: assemble the edge chain (order = security-first), then wire routes.
var edge = new EdgePipeline(new IEdgeMiddleware[]
{
    new Authenticator(tokenValidator),  // Federated Identity: verify the Access Token
    new Authorizer(policyStore),        // deny-by-default, per tenant
    new RateLimiter(perClientBudget),   // shed load BEFORE it reaches any upstream
    new Router(routeTable),             // terminal link: dispatch (aggregate when needed)
});

app.MapHealth("/healthz", healthChecks); // Health Endpoint Monitoring, alongside the hot path
app.Use(edge.DispatchAsync);             // every request flows the same guarded chain
```

## The trail

Every box, traced back to the lens that produced it:

| Component / Pattern | Produced by | Why it exists |
|---|---|---|
| `Principal` / `Tenant` / `Policy` | Lens 1 (language) | reject "clients call backends directly"; the edge owns identity + isolation |
| **EdgePipeline** (offloading chain) | Lens 2·A → Lens 5/6 | cross-cutting concerns vary; each is one removable link, deny-by-default |
| **Authenticator** | Lens 2·A → Lens 6 | Federated Identity + token verification stops at the door |
| **Authorizer + Policy** (Gatekeeper) | Lens 2·A → Lens 5/6 | -ility #2: per-tenant, deny-by-default authorization before any Router |
| **RateLimiter** (Limiter) | Lens 2·A → Lens 6 | shed abusive load before it reaches an upstream |
| **Router / Aggregator** | Lens 2·B → Lens 6 | routes/backends vary; compose N→1 without clients knowing the fleet |
| **ResilientUpstream** (Breaker/Bulkhead) | Lens 6 + Lens 7 | -ility #1: a dead upstream becomes a degraded slice, not a 500 |
| **Materialized View** (Projector+Reader) | Lens 2·C → Lens 6 | hot reads don't fan out; survive write-side outages |
| Single region + failover (not active-active) | **Lens 7 (YAGNI)** | ship the SLA we need; Geode/Stamps deferred behind a cell boundary |

**What we deliberately did NOT build (yet)** 🔪 — Lens 7's discipline:

- **No active-active multi-region.** Deferred until Axis D (global writes, cross-region consistency) is *real*. The [Cell-Based](../part-a-layering/a-07-deployment-topologies.md#cell-based) boundary keeps that a matter of *adding cells* — [Deployment Stamps](../part-c-design-patterns/c-11-cloud-and-distributed.md#deployment-stamps) / [Geode](../part-c-design-patterns/c-11-cloud-and-distributed.md#geode) later, not now.
- **No [Backends for Frontends](../part-c-design-patterns/c-11-cloud-and-distributed.md#backends-for-frontends).** One client shape doesn't need a per-client gateway; add a BFF only when a second client truly diverges.
- **No materialized view for cold reads.** Only the proven-hot dashboard read earns denormalization; everything else fans out on demand.
- **No home-grown identity provider.** We [federate](../part-c-design-patterns/c-11-cloud-and-distributed.md#federated-identity) to an existing IdP and only *verify* tokens at the edge.

## Takeaways

- 🚪 **The API Gateway falls out of the lenses — you don't reach for it first.** Lens 2 exposes "cross-cutting concerns vary" (Axis A), Lens 5 names the links, Lens 6 picks [Gateway Offloading](../part-c-design-patterns/c-11-cloud-and-distributed.md#gateway-offloading) as a [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). The edge is the *conclusion*, not the premise.
- 🔒 **Deny-by-default is a structural decision, not a config flag.** Putting the [Authorizer](../part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md#authorizer) *before* the Router — where an absent policy means 403 — is what makes -ility #2 real; it belongs in the chain order, on purpose.
- 🛡️ **Aggregation without per-upstream isolation is a liability.** A [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + [Bulkhead](../part-c-design-patterns/c-07-resilience-and-integration.md#bulkhead) turns a dead backend into a degraded slice instead of a cascading 500 — the single highest-leverage move for availability.
- ⚡ **Reads shouldn't fan out.** A [Materialized View](../part-c-design-patterns/c-11-cloud-and-distributed.md#materialized-view) fed by events ([CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs)) makes the hot path O(1) *and* keeps it up when the write side isn't.
- 🔪 **The bravest line in the design is the one you *didn't* write.** Shipping one region behind a [Cell-Based](../part-a-layering/a-07-deployment-topologies.md#cell-based) boundary instead of active-active is Lens 7 earning its keep — [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) with an escape hatch beats speculative infrastructure every time.

Run the same [7-lens method](../00-start-here/00-03-the-decomposition-method.md) on *your* fleet and the trail will look different — but it will still be a trail, and that's the whole point.

[← Prev: Case: Real-Time Event-Streaming Analytics](e-08-case-realtime-streaming-analytics.md) · **E · Combinations → Case: Multi-Region API Platform** · [Next: Case: Distributed Job Scheduler →](e-10-case-distributed-job-scheduler.md)
