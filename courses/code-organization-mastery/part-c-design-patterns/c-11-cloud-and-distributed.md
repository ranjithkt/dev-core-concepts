---
title: "Cloud & Distributed Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-11"
summary: "The Azure Architecture Center + microservices.io catalogs as a dictionary — 32 cloud & distributed patterns (gateways, data management, tenancy/scale, and microservice topology) that the resilience and messaging chapters didn't already cover, each mapped to the distributed force it absorbs."
---

[← Prev: Enterprise Integration Patterns](c-10-enterprise-integration-patterns.md) · **C · Design Patterns → Cloud & Distributed Patterns** · [Next: Concurrency Patterns →](c-12-concurrency-patterns.md)

# ☁️ Cloud & Distributed Patterns

The cloud didn't invent new *forces* — it made the old ones (latency, partial failure, scale, multi-tenancy, shared identity) unavoidable. This chapter is the [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/patterns/) catalog + [microservices.io](https://microservices.io/patterns/) as a **dictionary**: 32 patterns for shipping software across many machines, each still a [Lens 6](../00-start-here/00-03-the-decomposition-method.md) tactic — *a named move that absorbs one distributed force*.

The *resilience* cloud patterns (Circuit Breaker, Retry, Bulkhead, Sidecar, Ambassador, Strangler Fig, Rate Limiting, Throttling, Anti-Corruption Layer) already live in [c-07](c-07-resilience-and-integration.md); the *messaging* ones (CQRS, Event Sourcing, Saga, Pub-Sub, Outbox, Claim Check, Competing Consumers, Messaging Bridge, Pipes and Filters) in [c-06](c-06-messaging-and-concurrency.md) and [c-10](c-10-enterprise-integration-patterns.md). We cross-link those, never repeat them. Only **three** entries get code — Cache-Aside, Leader Election, Health Endpoint Monitoring — because everything else is a variation on *route, store, coordinate, or secure*. (Yes, "just add a cache" is in here. It has a pitfall section for a reason. 🫠)

---

**🏛️ Azure Architecture Center patterns (alphabetical).** The first 26 are Microsoft's cloud-design catalog, minus the resilience/messaging entries already covered elsewhere. They cluster loosely into *data management*, *design & implementation*, *tenancy & scale*, *management & monitoring*, and *security* — but the catalog itself is alphabetical, so we keep that order and let the **See** lines draw the thematic threads.

## Asynchronous Request-Reply
🎯 **Give a caller a reply to a long-running operation without holding the connection open.** Reach for it when a backend can't answer inside an HTTP timeout and the client can't consume true async messaging; skip it when the work is fast or a webhook/callback exists. **DNA:** `202 Accepted` + a status-polling endpoint + the resource URL on completion. *Looks like:* `202 → GET /status/{id} → 303 See Other`. **Pitfall:** aggressive polling hammers the status store — return `Retry-After`. **See:** the fire-and-forget alternative [Publisher-Subscriber](c-06-messaging-and-concurrency.md#pub-sub).

## Backends for Frontends
🎯 **One tailored backend per UI, so a shared general-purpose API stops being everyone's compromise.** Reach for it when web and mobile clients have divergent payload and round-trip needs; avoid when a single API serves all clients fine (needless duplication). **DNA:** N thin API façades over shared domain services. *Looks like:* `WebBff`, `MobileBff`. **Pitfall:** logic creep — a BFF should shape and aggregate, not own domain rules. **See:** often composes [Gateway Aggregation](#gateway-aggregation); contrast the single-door [API Gateway](#api-gateway).

## Cache-Aside
🎯 **Populate the cache lazily on a miss, so the *application* owns read-through logic instead of the store.** Reach for it for read-heavy data that tolerates slight staleness; avoid for write-heavy or strong-consistency data. **DNA:** try-cache → miss → load-from-store → populate-cache. *Looks like:* `IDistributedCache`, Redis, Memcached. **Pitfall:** stale entries after writes — invalidate on update *and* set a TTL.

```csharp
public async Task<Product?> GetProductAsync(int id)
{
    var key = $"product:{id}";
    var cached = await _cache.GetStringAsync(key);
    if (cached is not null)
        return JsonSerializer.Deserialize<Product>(cached);   // cache hit

    var product = await _repo.FindAsync(id);                  // miss → load from store
    if (product is not null)
    {
        await _cache.SetStringAsync(key, JsonSerializer.Serialize(product),
            new DistributedCacheEntryOptions
            {
                AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(5)
            });                                               // populate for next time
    }
    return product;
}
// On write: await _cache.RemoveAsync(key);  // invalidate — don't let it rot
```

**See:** the eager sibling [Materialized View](#materialized-view) (precomputed, not lazy); read models in [CQRS](c-06-messaging-and-concurrency.md#cqrs).

## Choreography
🎯 **Coordinate a workflow by having services react to each other's events, with no central conductor.** Reach for it when you want loose coupling and independent deployability; avoid when the flow is complex enough to need visible, debuggable central state. **DNA:** event stream + autonomous reactive handlers. *Looks like:* `OrderPlaced → PaymentService`. **Pitfall:** emergent flow is hard to trace — no single place shows the whole story. **See:** the orchestrated opposites [Scheduler Agent Supervisor](#scheduler-agent-supervisor) and [Saga](c-06-messaging-and-concurrency.md#saga).

## Compensating Transaction
🎯 **Undo a multi-step distributed operation by running explicit compensating actions, since there's no global rollback.** Reach for it inside long-running sagas that span services or resources; avoid when a single ACID transaction already covers the work. **DNA:** forward step + a paired compensating step per stage. *Looks like:* `RefundPayment()` undoes `ChargePayment()`. **Pitfall:** compensations can fail too — make them idempotent and retryable. **See:** the workflow it lives inside, [Saga](c-06-messaging-and-concurrency.md#saga); its enemy [Two-Phase Commit](#two-phase-commit).

## Compute Resource Consolidation
🎯 **Co-locate several small workloads on shared compute to cut cost and idle capacity.** Reach for it when many services are individually under-utilized; avoid when workloads have conflicting scaling, security, or noisy-neighbor profiles. **DNA:** multiple tasks → one host / container group. *Looks like:* several workers in one pod. **Pitfall:** noisy-neighbor contention and a shared blast radius. **See:** the opposite decomposition, [Database per Service](#database-per-service).

## Deployment Stamps
🎯 **Serve groups of customers from identical, self-contained deployment units to scale and isolate tenants.** Reach for it for multi-tenant SaaS needing tenant isolation and predictable scale; avoid for a single small tenant. **DNA:** replicated full stack per stamp + a traffic router. *Looks like:* `stamp-eu-01`, `stamp-us-02`. **Pitfall:** cross-stamp data moves and global routing get hairy. **See:** the geo-distributed sibling [Geode](#geode); [Sharding](#sharding).

## External Configuration Store
🎯 **Centralize configuration outside app binaries so many instances share and hot-reload settings.** Reach for it when config must change without a redeploy or be shared across services; avoid for truly static per-build values. **DNA:** central config service + client cache + change notification. *Looks like:* Azure App Configuration, Consul KV, etcd. **Pitfall:** the store becomes a single point of failure — cache locally and fail safe. **See:** its secret-holding cousins [Valet Key](#valet-key) and [Access Token](#access-token).

## Federated Identity
🎯 **Outsource authentication to a trusted identity provider, so your app trusts tokens instead of storing passwords.** Reach for it for SSO and third-party sign-in; avoid only when regulation forbids external IdPs. **DNA:** relying party + IdP + signed token (OIDC / SAML). *Looks like:* Entra ID, Auth0, Okta. **Pitfall:** token-validation mistakes (audience / issuer / expiry) open the door wide. **See:** [Access Token](#access-token), [Gatekeeper](#gatekeeper).

## Gatekeeper
🎯 **Front sensitive services with a hardened broker that never shares its trust context with the backend.** Reach for it when a public endpoint must be shielded from direct exposure; avoid when a WAF or API gateway already covers the threat. **DNA:** untrusted-facing gatekeeper + isolated trusted host + a limited channel between them. *Looks like:* a validation proxy in a DMZ. **Pitfall:** if gatekeeper and backend share credentials, the isolation is theater. **See:** [Valet Key](#valet-key); the resilience cousin [Ambassador](c-07-resilience-and-integration.md#ambassador).

**🚪 The cloud gateway-concern trio.** Three ways an edge gateway earns its keep — *combining* calls, *taking on* shared work, and *steering* traffic. All three are the **cloud** sense of "gateway" (see the name-clash note under [API Gateway](#api-gateway)); together they're what an [API Gateway](#api-gateway) is built out of.

## Gateway Aggregation
🎯 **Collapse many chatty backend calls into a single client round-trip at the edge.** Reach for it when clients on high-latency links need N resources at once; avoid when the responses have wildly different latencies or cadence. **DNA:** gateway fans out → joins → returns one response. *Looks like:* a GraphQL or BFF resolver. **Pitfall:** one slow backend stalls the whole aggregate — bound each call with a timeout. **See:** [Backends for Frontends](#backends-for-frontends), [Gateway Routing](#gateway-routing).

## Gateway Offloading
🎯 **Hoist cross-cutting plumbing off every service and onto the shared gateway.** Reach for it for SSL termination, auth, and rate limiting handled once at the edge; avoid for concern logic that's genuinely service-specific. **DNA:** gateway hosts shared middleware; services stay lean. *Looks like:* Envoy filters, Azure APIM policies. **Pitfall:** the gateway becomes a fat bottleneck and deploy chokepoint. **See:** resilience [Rate Limiting](c-07-resilience-and-integration.md#rate-limiter) / [Throttling](c-07-resilience-and-integration.md#rate-limiter).

## Gateway Routing
🎯 **Expose one stable endpoint and route by path or host to the right backend.** Reach for it to hide backend topology and enable blue-green or versioned rollouts; avoid when a simple DNS/load-balancer rule suffices. **DNA:** a route table (path → service) at the edge. *Looks like:* Envoy / Nginx routes, Azure APIM. **Pitfall:** routing rules rot into an unauditable pile. **See:** the superset [API Gateway](#api-gateway); [Strangler Fig](c-07-resilience-and-integration.md#strangler-fig).

## Geode
🎯 **Run active-active regional nodes so any region can serve any user with local latency.** Reach for it for global, low-latency, high-availability services; avoid when data residency or a single region is enough. **DNA:** N regional deployments + geo-routing + replicated data. *Looks like:* Cosmos DB multi-region, geo load balancing. **Pitfall:** multi-master data conflicts and replication lag. **See:** [Deployment Stamps](#deployment-stamps); the topology view [a-07 · Sharded & Geode](../part-a-layering/a-07-deployment-topologies.md#sharded-and-geode-topology).

## Health Endpoint Monitoring
🎯 **Publish a probe-able health endpoint so orchestrators and monitors know if an instance is alive and ready.** Reach for it on every deployable service behind a load balancer or orchestrator; there's no real reason to skip it. **DNA:** `/health` → checks dependencies → returns structured status + HTTP code. *Looks like:* ASP.NET `MapHealthChecks`, an axum route. **Pitfall:** a check that only pings itself hides broken dependencies — probe the *real* deps, but bound them with timeouts.

```rust
use axum::{routing::get, Json, Router, http::StatusCode};
use serde::Serialize;

#[derive(Serialize)]
struct Health { status: &'static str, db: bool, cache: bool }

async fn health() -> (StatusCode, Json<Health>) {
    let db = check_db().await;        // probe REAL dependencies...
    let cache = check_cache().await;  // ...but each behind a timeout
    let ok = db && cache;
    let code = if ok { StatusCode::OK } else { StatusCode::SERVICE_UNAVAILABLE };
    let status = if ok { "healthy" } else { "degraded" };
    (code, Json(Health { status, db, cache }))
}

pub fn routes() -> Router {
    Router::new().route("/health", get(health))
}
```

**See:** pairs with [Leader Election](#leader-election) (elect only healthy instances) and resilience [Circuit Breaker](c-07-resilience-and-integration.md#circuit-breaker).

## Index Table
🎯 **Maintain your own lookup tables keyed on the fields queries hit but the store doesn't index.** Reach for it on key-value / NoSQL stores queried by non-key attributes; avoid on an RDBMS that indexes natively. **DNA:** a shadow table mapping query-field → primary-key. *Looks like:* a lookup table in Cosmos DB or DynamoDB. **Pitfall:** index and base data drift — update both atomically or accept eventual consistency. **See:** [Materialized View](#materialized-view), [Sharding](#sharding).

## Leader Election
🎯 **Pick exactly one instance to own a singleton responsibility, and re-elect when it dies.** Reach for it when a task must not run concurrently across a cluster; avoid when work is naturally partitionable (just shard it). **DNA:** a shared lease/lock + renewal + failover. *Looks like:* a ZooKeeper ephemeral node, an Azure Blob lease. **Pitfall:** split-brain from an expired-but-unnoticed lease — fence writes with a token.

```csharp
// Lease-based election: whoever holds the lease is the leader.
// The lease maps to a ZooKeeper ephemeral node or an Azure Blob lease.
async Task RunAsLeaderAsync(CancellationToken ct)
{
    while (!ct.IsCancellationRequested)
    {
        var lease = await _store.TryAcquireLeaseAsync("leader", TimeSpan.FromSeconds(15));
        if (lease is null)                                     // someone else leads
        {
            await Task.Delay(TimeSpan.FromSeconds(5), ct);
            continue;
        }
        try
        {
            while (await _store.TryRenewLeaseAsync("leader", lease))  // keep leadership
            {
                await DoSingletonWorkAsync(ct);                       // ONLY the leader runs this
                await Task.Delay(TimeSpan.FromSeconds(5), ct);
            }
        }
        finally
        {
            await _store.ReleaseLeaseAsync("leader", lease);   // fail over cleanly
        }
    }
}
```

**See:** [Health Endpoint Monitoring](#health-endpoint-monitoring), [Scheduler Agent Supervisor](#scheduler-agent-supervisor).

## Materialized View
🎯 **Precompute a denormalized read model so expensive queries become cheap lookups.** Reach for it when reads dominate and joins/aggregations are costly; avoid when data changes faster than you can rebuild the view. **DNA:** source events → projector → read-optimized store. *Looks like:* a read table rebuilt from a stream. **Pitfall:** the view is always eventually stale — own an explicit refresh/rebuild path. **See:** [CQRS](c-06-messaging-and-concurrency.md#cqrs), [Cache-Aside](#cache-aside), [Index Table](#index-table).

## Priority Queue
🎯 **Serve urgent work ahead of routine work by splitting traffic into priority lanes.** Reach for it when SLAs differ by request class; avoid when strict FIFO fairness matters. **DNA:** multiple queues (or a priority field) + weighted consumers. *Looks like:* Service Bus with high/low queues. **Pitfall:** low-priority starvation — reserve capacity for it. **See:** [Queue-Based Load Leveling](#queue-based-load-leveling), [Competing Consumers](c-10-enterprise-integration-patterns.md#competing-consumers).

## Quarantine
🎯 **Hold newly published artifacts in an isolated staging area until they pass validation, then promote.** Reach for it for third-party packages, models, or data feeds you can't trust on arrival; avoid for internally produced, already-verified artifacts. **DNA:** quarantine store → validation gate → trusted store. *Looks like:* a staging bucket + a promotion pipeline. **Pitfall:** a weak validation gate makes quarantine cosmetic. **See:** [Gatekeeper](#gatekeeper), [Valet Key](#valet-key).

## Queue-Based Load Leveling
🎯 **Absorb bursty load in a queue so a downstream service drains at its own steady pace.** Reach for it when spikes would otherwise overwhelm a service or force over-provisioning; avoid when the caller needs a synchronous answer. **DNA:** producer → buffer queue → paced consumer. *Looks like:* Service Bus / SQS + a worker. **Pitfall:** an unbounded backlog just relocates the failure — cap depth and shed load. **See:** [Competing Consumers](c-10-enterprise-integration-patterns.md#competing-consumers), resilience [Throttling](c-07-resilience-and-integration.md#rate-limiter).

## Scheduler Agent Supervisor
🎯 **Orchestrate a multi-step distributed job with a scheduler, per-step agents, and a supervisor that detects and remediates failures.** Reach for it for complex workflows needing central visibility and recovery; avoid when [Choreography](#choreography) is simple enough. **DNA:** scheduler + agents + supervisor + durable state. *Looks like:* a Durable Functions orchestrator. **Pitfall:** the supervisor's remediation logic is itself a bug source — keep every step idempotent. **See:** [Saga](c-06-messaging-and-concurrency.md#saga), [Compensating Transaction](#compensating-transaction), [Leader Election](#leader-election).

## Sequential Convoy
🎯 **Preserve ordering within a related group of messages without serializing all traffic.** Reach for it when per-entity order matters (all events for one account) but cross-entity parallelism is fine; avoid when global order — or no order — is required. **DNA:** a partition/session key + one consumer per key. *Looks like:* Service Bus sessions, a Kafka partition key. **Pitfall:** a hot key becomes a serial bottleneck. **See:** [Sharding](#sharding), [Competing Consumers](c-10-enterprise-integration-patterns.md#competing-consumers).

## Sharding
🎯 **Split data across many stores by a shard key, so no single store is the scale or throughput ceiling.** Reach for it when one database can't hold the data or handle the load; avoid when a single node fits comfortably (sharding adds real complexity). **DNA:** shard key + shard map + per-shard store. *Looks like:* a Cosmos DB partition key, Citus. **Pitfall:** hot shards and cross-shard queries/joins. **See:** [Index Table](#index-table), [Deployment Stamps](#deployment-stamps); topology [a-07](../part-a-layering/a-07-deployment-topologies.md#sharded-and-geode-topology).

## Static Content Hosting
🎯 **Offload static files to storage/CDN so app compute serves only dynamic work.** Reach for it for images, JS/CSS, and downloads; avoid when nearly everything is truly dynamic (rare). **DNA:** blob/object store + CDN edge. *Looks like:* Azure Blob + Front Door, S3 + CloudFront. **Pitfall:** cache-busting and versioning of updated assets. **See:** [Gateway Offloading](#gateway-offloading), [Valet Key](#valet-key).

## Valet Key
🎯 **Give clients a narrow, expiring key to hit storage directly, instead of proxying bytes through your app.** Reach for it for large up/downloads to blob or object storage; avoid when you must inspect or transform every byte. **DNA:** app mints a scoped token → client → resource. *Looks like:* an Azure SAS token, an S3 pre-signed URL. **Pitfall:** over-broad scope or a long TTL leaks access. **See:** [Access Token](#access-token), [Gatekeeper](#gatekeeper).

**🧭 microservices.io patterns — service topology.** The last six come from Chris Richardson's [microservices.io](https://microservices.io/patterns/) catalog: how clients reach services, how services find each other, and how data and transactions get split when the monolith breaks apart.

## API Gateway
🎯 **Give clients one façade that authenticates, routes, and aggregates across many microservices.** Reach for it when clients would otherwise couple to many service endpoints; avoid for a single-service backend. **DNA:** an edge service composing routing + offloading + aggregation. *Looks like:* Kong, Azure APIM, Envoy, Ocelot. **Pitfall:** it grows into a monolith of routing *plus* business logic.
⚠️ **Name-clash:** the *cloud* API Gateway (this `#api-gateway`) ≠ the [PoEAA Gateway](c-09-enterprise-poeaa-remainder.md#gateway) (a wrapper object) ≠ the [EIP Messaging Gateway](c-10-enterprise-integration-patterns.md#messaging-gateway) ≠ the [role-name Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway). Its cloud sub-concerns are the [Gateway Aggregation](#gateway-aggregation) / [Offloading](#gateway-offloading) / [Routing](#gateway-routing) trio above. **See:** [Backends for Frontends](#backends-for-frontends).

## Service Registry
🎯 **Keep a live registry of service instances so clients and routers know where each one is.** Reach for it in dynamic environments where instances come and go; avoid when endpoints are static (DNS suffices). **DNA:** registry DB + register / heartbeat / deregister. *Looks like:* Consul, Eureka, etcd, ZooKeeper. **Pitfall:** stale entries route to dead instances — TTL + health-based eviction. **See:** [Service Discovery](#service-discovery), [Health Endpoint Monitoring](#health-endpoint-monitoring).

## Service Discovery
🎯 **Resolve a logical service name to a concrete instance address at call time.** Reach for it whenever instances are ephemeral or auto-scaled; avoid for fixed endpoints. **DNA:** client-side (query the registry) or server-side (LB/DNS) discovery. *Looks like:* Consul DNS, Kubernetes Services, a Eureka client. **Pitfall:** client-side discovery couples clients to the registry's API. **See:** [Service Registry](#service-registry), [Gateway Routing](#gateway-routing).

## Database per Service
🎯 **Give each service its own datastore so services stay loosely coupled and independently deployable.** Reach for it to enforce service autonomy and per-service store choice; avoid when strong cross-entity consistency dominates the design. **DNA:** private schema/DB per service + API-only access. *Looks like:* one DB per bounded context. **Pitfall:** cross-service queries and transactions now need a [Saga](c-06-messaging-and-concurrency.md#saga) / [CQRS](c-06-messaging-and-concurrency.md#cqrs). **See:** [Two-Phase Commit](#two-phase-commit) (the thing it makes hard), [Materialized View](#materialized-view).

## Two-Phase Commit
🎯 **Commit a transaction atomically across multiple resources via a prepare/commit coordinator.** Reach for it *only* when you truly need distributed ACID and the resources support XA; avoid in microservices — it couples and blocks, so prefer sagas. **DNA:** coordinator + prepare vote + commit/abort. *Looks like:* XA / DTC transactions. **Pitfall:** coordinator failure blocks participants holding locks. **See:** the async alternative [Saga](c-06-messaging-and-concurrency.md#saga) + [Compensating Transaction](#compensating-transaction).

## Access Token
🎯 **Propagate a signed token so downstream services can authorize a request without re-authenticating the user.** Reach for it for secure service-to-service calls in a mesh; avoid when a network-level trust boundary already covers it. **DNA:** a signed JWT/OAuth token minted at the edge, verified per hop. *Looks like:* an OAuth2 access token, a JWT. **Pitfall:** tokens that aren't scoped and short-lived become blast radius. **See:** [Federated Identity](#federated-identity), [Valet Key](#valet-key), [Gatekeeper](#gatekeeper).

---

## 🎁 Takeaways

- **Two catalogs, one dictionary.** The [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/patterns/) (26 here) and [microservices.io](https://microservices.io/patterns/) (6 here) name the moves that absorb *distributed* forces — latency, partial failure, scale, tenancy, shared identity. Come to look one up, grab intent + when-to-reach + the pitfall, and move on.
- **The three you can trace, you can build:** [Cache-Aside](#cache-aside) (read-through on miss), [Leader Election](#leader-election) (one owner via a lease), [Health Endpoint Monitoring](#health-endpoint-monitoring) (probe real deps, bounded). Everything else is a variation on *route, store, coordinate, or secure*.
- **The gateway family is one idea at four scopes:** the cloud [API Gateway](#api-gateway) is built from [Aggregation](#gateway-aggregation) + [Offloading](#gateway-offloading) + [Routing](#gateway-routing) — and is a different animal from the [PoEAA Gateway](c-09-enterprise-poeaa-remainder.md#gateway), the [EIP Messaging Gateway](c-10-enterprise-integration-patterns.md#messaging-gateway), and the [role-name Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway). ⚠️ Same word, four meanings.
- **Distributed consistency is a trade, not a default:** [Database per Service](#database-per-service) buys autonomy but makes [Two-Phase Commit](#two-phase-commit) a trap; reach instead for [Saga](c-06-messaging-and-concurrency.md#saga) + [Compensating Transaction](#compensating-transaction), and rebuild reads with [Materialized View](#materialized-view) / [CQRS](c-06-messaging-and-concurrency.md#cqrs).
- **This chapter is the *other half* of the cloud toolkit.** The resiliency moves ([Circuit Breaker](c-07-resilience-and-integration.md#circuit-breaker), [Bulkhead](c-07-resilience-and-integration.md#bulkhead), [Sidecar](c-07-resilience-and-integration.md#sidecar), [Strangler Fig](c-07-resilience-and-integration.md#strangler-fig)) live in [c-07](c-07-resilience-and-integration.md); the messaging moves ([Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing), [Pub-Sub](c-06-messaging-and-concurrency.md#pub-sub), [Outbox](c-06-messaging-and-concurrency.md#outbox), [Claim Check](c-10-enterprise-integration-patterns.md#claim-check)) in [c-06](c-06-messaging-and-concurrency.md) / [c-10](c-10-enterprise-integration-patterns.md). Follow the links — don't re-derive them.

[← Prev: Enterprise Integration Patterns](c-10-enterprise-integration-patterns.md) · **C · Design Patterns → Cloud & Distributed Patterns** · [Next: Concurrency Patterns →](c-12-concurrency-patterns.md)
