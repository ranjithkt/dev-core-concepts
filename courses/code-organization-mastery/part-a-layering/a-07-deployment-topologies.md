---
title: "Deployment Topologies"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-07"
summary: "The physical dimension of architecture — how your code is packaged into deployment units and spread across machines. Twelve topologies from the humble monolith to cell-based and HPC, each read for what it makes into a real boundary."
---

[← Prev: Layering & Dependency Principles](a-06-layering-and-dependency-principles.md) · **A · Layering → Deployment Topologies** · [Next: Architecture Decision Framing →](a-08-architecture-decision-framing.md)

# 🗺️ Deployment Topologies

Everything up to here has been about the *logical* shape of code — how you arrange floors ([a-00](a-00-what-layers-are-and-why.md)), derive them ([a-01](a-01-from-requirements-to-layers.md)), name the styles ([a-02](a-02-architectural-styles-catalog.md), [a-05](a-05-more-architectural-styles.md)), and keep the arrows honest ([a-06](a-06-layering-and-dependency-principles.md)). This lesson is about the *physical* shape: once the code exists, **how many pieces do you deploy, and where do they run?**

That is the question [a-00](a-00-what-layers-are-and-why.md) flagged when it insisted **layers are not tiers** — layers are logical dependency groupings; tiers are physical distribution. Deployment topology is that physical axis, taken seriously.

> 🧭 **Topology is orthogonal to style.** A hexagonal core can ship as one monolith or as forty serverless functions. Style arranges *code*; topology arranges *running processes*. Choosing a topology is choosing your operational forces — and, crucially for this course, **choosing which of your boundaries becomes a real, physical seam** (a network hop you cannot wish away) versus a logical one (an in-process contract you enforce by discipline).

The organizing spine of the whole lesson is a **spectrum of deployment-unit count**:

```text
   ONE unit ───────────────────────────────────────────▶ MANY units
   Monolith → Modular Monolith → (Microservices) → Serverless/FaaS
   in-process calls · shared memory        network calls · partial failure · eventual consistency
```

Move rightward and you trade in-process speed and transactional simplicity for independent deployability and fault isolation — and you take on the distributed-systems tax. Most of the topologies below are answers to *"how do I distribute the many-units end without it collapsing?"* Read each one for its **structural implication**: how many deployables, and what boundary it forces into existence.

---

## Monolith

**🏙️ Intuition:** One building, everything under one roof. A single deployment artifact you build, ship, and run as one process.

**🧱 Structural shape:** Exactly **one deployment unit**. All modules run in one process, share memory, and call each other **in-process** (a function call, not a network hop). Every internal boundary here is *logical* — enforced by discipline or the compiler, never by the wire. A monolith says **nothing** about internal quality: it can be cleanly modular or a [Big Ball of Mud](../part-e-combinations/e-06-anti-patterns-and-smells.md).

**✅ Use when:** starting out, small team, one codebase; when in-process calls and single-transaction simplicity are exactly what you want and there's no measured pressure to split.

**🚫 Avoid when:** parts genuinely need independent scaling or deploy cadence, or many teams keep colliding on one shared pipeline and one shared release.

**🖥️ Real systems:** Stack Overflow ran a famously performant monolith for years; Basecamp's "majestic monolith" (DHH) is a deliberate stance; most healthy products *start* here.

**⚖️ Tradeoff:** the simplest thing to build, deploy, and debug — one artifact, one failure domain — but coarse scaling (you scale the whole thing to scale one hot part) and a standing risk of decaying into mud without internal discipline. That discipline is exactly what the next topology names.

---

## Modular Monolith

**🏙️ Intuition:** Still one building and one deploy — but with real fire-walls between departments. You get the monolith's operational simplicity *and* enforced internal seams, without paying the network tax.

**🧱 Structural shape:** **One deployment unit** (like a monolith), but split internally into **strict modules** that talk only through **published in-process interfaces** — never by reaching into each other's tables, types, or internals. Each module owns its data/namespace; the module dependency graph is acyclic ([a-06](a-06-layering-and-dependency-principles.md)). The boundaries are real contracts, just *in-process* ones.

This is **the pragmatic default**, and it sits at the heart of the spectrum:

```text
   Monolith              Modular Monolith                Microservices
   one unit,             one unit,                       many units,
   loose seams   ──▶     enforced module contracts  ──▶  seams promoted to the network
   (may rot)             (extract-ready)                 (distributed-systems tax)
```

**Why it's the default (and the contrast with microservices).** [Microservices](a-02-architectural-styles-catalog.md#microservices-soa) buy independent deployability, fault isolation, and heterogeneous scaling — paid for with network latency, partial failure, eventual consistency, and observability overhead ([a-04](a-04-choosing-a-style-decision-guide.md) is the decision). Skip the discipline and you get the worst of both worlds: the **distributed monolith** — services that are chatty and co-deployed, so you pay the full distribution tax while keeping all the coupling (the anti-pattern warned about in [a-04](a-04-choosing-a-style-decision-guide.md) and catalogued alongside its cousins in the [anti-patterns lesson](../part-e-combinations/e-06-anti-patterns-and-smells.md)). A modular monolith gives you the *module boundaries* that make a later extraction cheap — you [strangle](../part-c-design-patterns/c-07-resilience-and-integration.md#strangler-fig) a module out to its own service **only when a real, measured pressure demands it** — while today you keep in-process speed and one transaction.

**🗂️ Sketch** (modules as top-level packages, each with a public surface; internals sealed):

```text
src/
  Orders/
    Orders.Api.cs        # the ONLY things other modules may call
    internal/            # handlers, entities, persistence — sealed to Orders
  Billing/
    Billing.Api.cs       # Orders talks to Billing THROUGH this, never its internals
    internal/
  Shipping/
    Shipping.Api.cs
  Shared/                # a small, deliberate shared kernel (invariants only)
# Enforcement: build-time rules (e.g. ArchUnit / Spring Modulith / assembly boundaries /
# Rust crate-per-module with `pub` surfaces) fail the build if a module reaches past an Api.
```

**✅ Use when:** almost always, as the starting posture for a non-trivial system — you want clean seams and the *option* to distribute later without committing to the operational cost now.

**🚫 Avoid when:** you have a proven, measured need for independent deployment/scaling of a part (then extract *that* part) — or the app is so tiny even module ceremony is overkill.

**🖥️ Real systems:** Shopify (a Rails modular monolith operated at enormous scale), Spring Modulith and .NET modular-monolith reference architectures, and Kamil Grzybek's widely-cited modular-monolith sample.

**⚖️ Tradeoff:** monolith-simple to run and in-process-fast, while preserving extract-ready boundaries — but those boundaries are enforced by tooling/discipline, **not** by the network, so a lazy change can still punch through them. You must actively guard the module contracts; the wire won't do it for you.

---

## Client-Server

**🏙️ Intuition:** A restaurant. Customers (clients) place orders; the kitchen (server) fulfills them. A network boundary sits between the two roles.

**🧱 Structural shape:** **Two roles across a network boundary** — many requesting clients plus a shared responding server that centralizes state and logic. This is the *first* topology where a boundary becomes genuinely physical: the client↔server hop is a real seam with latency, failure, and a serialization contract.

**✅ Use when:** shared state or logic must be centralized and reached by many clients — the default of nearly all networked software.

**🚫 Avoid when:** the nodes are actually symmetric (reach for [Peer-to-Peer](a-05-more-architectural-styles.md#peer-to-peer) instead) or the client must work fully offline.

**🖥️ Real systems:** the Web (browser ↔ HTTP server), database access (driver ↔ DB server), SSH, and classic desktop-plus-database apps.

**⚖️ Tradeoff:** centralizes control and consistency, but the server is a scaling bottleneck and a shared failure domain — which is precisely what the tiered, sharded, and cell-based topologies below exist to relieve.

---

## Two-Tier, Three-Tier, and N-Tier Deployment

**🏙️ Intuition:** Put different floors on different machines. This is the *physical* realization of the logical layers from [a-00](a-00-what-layers-are-and-why.md) — and the reason that lesson hammered **tiers ≠ layers**.

**🧱 Structural shape:** split the running system across **N physical tiers**, each independently deployable and scalable, each hop a network boundary:

```text
   2-tier:  fat client ───────────────▶ database
   3-tier:  browser ──▶ web/app tier ──▶ database
   N-tier:  browser ──▶ web ──▶ app ──▶ cache ──▶ data ──▶ integration…
```

A 3-*layer* app can run in 1 tier (all on one box) or 3 tiers — **layers are logical dependency, tiers are physical distribution.** Adding a tier buys independent scaling and a security zone (e.g. a public web tier in a DMZ, a private app tier, an isolated data tier); it costs a network hop.

**✅ Use when:** tiers must scale or be secured independently — the classic enterprise web deployment.

**🚫 Avoid when:** the extra hops aren't justified; every tier boundary is added latency *and* another thing that can fail.

**🖥️ Real systems:** load-balanced web servers → app servers → RDBMS, as codified in the Azure and AWS N-tier reference architectures.

**⚖️ Tradeoff:** independent scaling and security zones, paid for in latency and operational surface per tier.

---

## Serverless and FaaS

**🏙️ Intuition:** You own no building and rent no server — you rent the *stage per performance*. The platform spins a function up when an event arrives and tears it down after. You deploy **functions**, not machines.

**🧱 Structural shape:** the deployment unit shrinks to a **single function** (FaaS) composed with **managed backend services** (BaaS — queues, object stores, databases, auth). There is no always-on server: the platform provisions **ephemeral** compute per event, scaling to zero when idle and to thousands under load, automatically. Your architecture becomes a **graph of event-triggered functions wired to managed services**:

```text
   HTTP  ─▶ [fn: Api]        ┐
   queue ─▶ [fn: Worker]     ├─▶ managed state (object store · NoSQL · auth · queue)
   file  ─▶ [fn: OnUpload]   │   (functions are stateless & ephemeral —
   timer ─▶ [fn: Nightly]    ┘    ALL durable state lives outside them)
```

**Boundaries this forces.** Each function is an independently deployed, **stateless** unit. Because instances are ephemeral, state *must* be externalized into managed services — which pushes the whole design toward statelessness and shared-nothing thinking ([Shared-Nothing](#shared-nothing) below). The event contract (what triggers the function, in what shape) becomes the boundary.

**✅ Use when:** spiky or event-driven workloads, glue/integration between managed services, unpredictable scale, and a desire for zero idle cost and no server operations.

**🚫 Avoid when:** steady high throughput (an always-on server is cheaper per request), long-running or stateful compute, or latency-critical paths sensitive to cold starts — and mind the platform's per-invocation time ceiling, which forces you to decompose long work.

**🖥️ Real systems:** AWS Lambda, Azure Functions, Google Cloud Functions, and Cloudflare Workers for compute; DynamoDB / S3 / Cognito and equivalents for the managed-state backends.

**⚖️ Tradeoff:** no server ops, pay-per-use, and automatic scale — at the cost of cold-start latency, vendor lock-in, harder local testing and observability, and an execution-time ceiling. Structurally it is the far right of the spectrum: **many tiny deployables with all state pushed outside them.**

---

## Service Mesh

**🏙️ Intuition:** Give every service its own personal translator-and-bodyguard posted at its door. The mesh is the network of those attendants plus a central brain that instructs them all.

**🧱 Structural shape:** an **infrastructure topology laid *under* microservices**. Each service instance gets a co-deployed [sidecar](../part-c-design-patterns/c-07-resilience-and-integration.md#sidecar) proxy (the *data plane*) that transparently intercepts its traffic; a central *control plane* configures every proxy. Cross-cutting concerns — mTLS, load balancing, [retries](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff), timeouts, [circuit breaking](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker), traffic shifting, telemetry — move **out of application code and into the platform**.

It does **not** change your service boundaries; it standardizes and observes the traffic *between* them, so service code can stop re-implementing resilience and security per language.

**✅ Use when:** many microservices where you want uniform, language-agnostic security, observability, and traffic policy without a per-service resilience library.

**🚫 Avoid when:** few services (overkill) or a monolith (nothing to mesh) — the operational weight of running a mesh is real.

**🖥️ Real systems:** Istio and Linkerd (both CNCF projects) and Consul Connect, typically with Envoy as the data-plane proxy.

**⚖️ Tradeoff:** consistent security, observability, and traffic control with no application changes — bought with sidecar resource overhead and the genuine complexity of operating the mesh itself.

---

## Cell-Based

**🏙️ Intuition:** A submarine's watertight compartments. Partition the whole system into isolated **cells** so that a flood in one compartment cannot sink the ship. The organizing goal is **blast-radius containment**.

**🧱 Structural shape:** replicate the **entire stack** into multiple self-contained instances — *cells* — each serving one partition (shard) of customers/workload. A thin **router** maps each request to its cell; a **control plane** manages the fleet. Cells [share nothing](#shared-nothing) at runtime, so a failure, a bad deploy, or a poison request is **contained to a single cell** rather than taking down everyone:

```text
              ┌──────────── thin router (request → cell) ────────────┐
              ▼                    ▼                    ▼
        ┌───────────┐        ┌───────────┐        ┌───────────┐
        │  Cell 1   │        │  Cell 2   │        │  Cell 3   │   ← each is a FULL stack
        │ full app  │        │ full app  │        │ full app  │     (app + data + everything)
        │ + data    │        │ + data    │        │ + data    │   ← blast radius = ONE cell
        └───────────┘        └───────────┘        └───────────┘
```

**Sharding vs cell-based — the key distinction.** Sharding partitions **data**; cell-based partitions the **whole system** (compute *and* data *and* the entire dependency chain) for fault isolation. The cell becomes the unit of **isolation, deployment, and failure** all at once — deploys roll cell-by-cell, so a bad release is a canary at cell granularity.

**✅ Use when:** high-availability and multi-tenant systems at scale where bounding the blast radius matters more than squeezing out every last unit of efficiency.

**🚫 Avoid when:** small systems — the router plus replicated-cell overhead dwarfs any benefit.

**🖥️ Real systems:** AWS uses cell-based architecture internally and documents it in its Well-Architected guidance; Slack, DoorDash, and Roblox have all published cell-based designs.

**⚖️ Tradeoff:** dramatic blast-radius reduction plus independent per-cell scaling and deploys — at the cost of a routing layer, cross-cell coordination complexity, and lower resource efficiency (each cell carries its own headroom).

---

## Edge and CDN Topology

**🏙️ Intuition:** Neighborhood convenience stores instead of one central warehouse — push content and compute physically close to users.

**🧱 Structural shape:** distribute static content (CDN) and, increasingly, compute (edge functions) across many **points of presence** near users, while an **origin** holds the source of truth. The system splits into an **edge tier** (cache and lightweight compute at the network's edge) and an **origin tier** (authoritative, central). Edge code must be stateless and small, and **cache invalidation** becomes a first-class design concern.

**✅ Use when:** a global user base with latency-sensitive static or semi-static content, or a need to offload the origin; edge personalization.

**🚫 Avoid when:** strongly-consistent, per-request-unique dynamic data — there's little to cache and the edge buys little.

**🖥️ Real systems:** Cloudflare (CDN plus Workers at the edge), Akamai, Fastly, and AWS CloudFront with Lambda@Edge.

**⚖️ Tradeoff:** large latency and origin-offload wins globally, paid for with cache-invalidation complexity and constrained edge compute and state.

---

## Sharded and Geode Topology

**🏙️ Intuition:** Divide and conquer, by key or by geography — run many instances, each owning a slice of the load.

**🧱 Structural shape:** partition load so each instance is authoritative for a subset. **Sharding** splits *data* by a shard key across nodes (horizontal data scaling). **Geode** (geographical node) deploys full **active-active** instances in multiple regions, each serving nearby users, with data partitioned or replicated across them. Either way, the **shard key or region becomes an architectural boundary**: routing must map each request to the right shard/geode, and operations that span shards (cross-shard joins) are expensive and to be avoided.

> 🔗 These also exist as design *patterns* — see [Sharding](../part-c-design-patterns/c-11-cloud-and-distributed.md#sharding) and [Geode](../part-c-design-patterns/c-11-cloud-and-distributed.md#geode) in c-11 for the pattern-level mechanics. Here the concern is the **deployment shape**.

**✅ Use when:** data or write volume outgrows a single node (shard); or you need global low-latency writes with regional autonomy (geode).

**🚫 Avoid when:** the data fits one node comfortably — sharding adds routing, rebalancing, and cross-shard-query pain prematurely.

**🖥️ Real systems:** database sharding via Vitess (MySQL), Citus (PostgreSQL), MongoDB, and DynamoDB partitions; the Azure Geode pattern and Cosmos DB's multi-region writes.

**⚖️ Tradeoff:** near-linear horizontal scale and geo-locality, at the cost of routing and rebalancing complexity and painful cross-partition operations.

---

## Shared-Nothing

**🏙️ Intuition:** Every worker brings their own desk, tools, and files — nobody shares memory or disk, and they coordinate only by passing messages.

**🧱 Structural shape:** independent nodes each own their CPU, memory, and storage, with **no shared mutable resource to contend on**. Scale horizontally by adding nodes; there is no central bottleneck and no single point of contention. This is the **principle underneath** [sharding](#sharded-and-geode-topology), [cell-based](#cell-based), and most cloud-native scaling: it forces state to be partitioned and owned per node, so there are no cross-node locks on the hot path and coordination is *explicit* (messages) rather than *implicit* (shared memory).

**✅ Use when:** you need linear horizontal scalability and fault isolation — one node failing must not take a shared resource down with it.

**🚫 Avoid when:** the workload genuinely benefits from a cheap shared consistent view (some analytics and tightly-coupled HPC prefer shared-memory or shared-disk).

**🖥️ Real systems:** most horizontally-scaled web tiers, Cassandra and DynamoDB, and massively-parallel (MPP) data warehouses; the term traces to Michael Stonebraker's 1986 paper.

**⚖️ Tradeoff:** effectively unbounded horizontal scale with no contention bottleneck, paid for with harder cross-node consistency and mandatory data partitioning.

---

## Container and Orchestration Topology

**🏙️ Intuition:** Standardized shipping containers plus an automated port crane that places, scales, and heals them without a human deciding which crate goes on which ship.

**🧱 Structural shape:** package each deployment unit as an **immutable container image** (its own filesystem and dependencies), then let an **orchestrator** schedule containers across a cluster — handling placement, scaling, restart, rollout, service discovery, and networking. "Which process runs on which box" becomes a **declarative, self-healing** system rather than a manual chore. This topology is **orthogonal to style**: you can containerize a single monolith or a hundred microservices.

The container is the deployment unit; the orchestrator's constructs (pod, service, deployment) become the operational boundaries. The role-name vocabulary for these lives in Part D — [Container](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#container) and [Runtime](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#runtime).

**✅ Use when:** many services or instances need consistent packaging, automated scaling and healing, and portable deploys across environments.

**🚫 Avoid when:** a single small app — a container on a PaaS is plenty, and a full orchestrator is operational overhead you'll pay to run.

**🖥️ Real systems:** Docker for containers with Kubernetes for orchestration; also HashiCorp Nomad and AWS ECS.

**⚖️ Tradeoff:** reproducible packaging, automated operations, and portability — at the cost of the substantial complexity of operating the orchestration platform itself.

---

## Big Compute (HPC)

**🏙️ Intuition:** A supercomputing cluster — fan one enormous job across hundreds or thousands of cores at once.

**🧱 Structural shape:** distribute a **compute-bound** workload across a large pool of cores/machines, organized around a **job scheduler**, **worker nodes**, and **shared storage**. Two flavors shape the topology:

- **Embarrassingly parallel** — independent tasks (Monte-Carlo runs, frame rendering) dispatched by a scheduler to a worker pool; nodes need not talk to each other.
- **Tightly coupled** — nodes exchange intermediate results over a fast interconnect using MPI (fluid dynamics, weather modeling); here the **interconnect topology itself is an architectural constraint**.

The job or task is the unit; the scheduler owns placement.

**✅ Use when:** large-scale numerical, simulation, or batch workloads — engineering simulation, genomics, risk and Monte-Carlo analysis, rendering, and large ML training runs.

**🚫 Avoid when:** ordinary request/response applications — HPC's scheduler-and-interconnect machinery solves a problem you don't have.

**🖥️ Real systems:** on-prem HPC clusters running Slurm with MPI; managed services like Azure Batch and AWS Batch / ParallelCluster; GPU clusters for ML training.

**⚖️ Tradeoff:** massive parallel throughput for compute-bound problems, at the cost of specialized scheduling and interconnect hardware and a programming model (MPI, batch) unlike everyday application code.

---

## 🧵 How they relate (so you don't see twelve rivals)

- **The count spectrum is the backbone.** [Monolith](#monolith) → [Modular Monolith](#modular-monolith) → ([Microservices](a-02-architectural-styles-catalog.md#microservices-soa)) → [Serverless/FaaS](#serverless-and-faas): as deployment units multiply, in-process contracts become network seams and you take on the distribution tax. Default left; move right only under measured pressure.
- **Client-Server and N-Tier** are the *classic* distribution: split roles, then split tiers physically. They answer "where do the pieces run," and remind you that [tiers ≠ layers](a-00-what-layers-are-and-why.md).
- **Shared-Nothing is the deep principle**, and [Sharding/Geode](#sharded-and-geode-topology) and [Cell-Based](#cell-based) are its expressions — partition *data*, *geography*, or the *whole system* so nodes don't contend. Cell-based adds fault isolation on top of partitioning.
- **Service Mesh and Container/Orchestration are infrastructure topologies laid *under* the others** — a mesh standardizes traffic *between* services; an orchestrator schedules whatever units you have. Both are orthogonal to style: they wrap a monolith or microservices alike.
- **Edge/CDN** distributes by *geography for latency*; **Big Compute** distributes by *raw parallelism for throughput*. Different forces, same "spread it across many nodes" instinct.

Topology, in one line: **decide how many things you deploy and where they run, and you've decided which boundaries are physical, what can fail independently, and what tax you pay for the privilege.**

## 🎁 Takeaways

- **Topology is the physical axis, orthogonal to style** — the same code can ship as one unit or many. Choosing a topology chooses which boundaries become real network seams.
- **The deployment-count spectrum** (monolith → modular monolith → microservices → serverless) trades in-process simplicity for independent deployability plus the distributed-systems tax.
- **The modular monolith is the pragmatic default:** one deploy, enforced module contracts, extract-ready seams — the antidote to the cargo-culted [microservices](a-02-architectural-styles-catalog.md#microservices-soa) that decay into a [distributed monolith](../part-e-combinations/e-06-anti-patterns-and-smells.md).
- **Shared-nothing underlies horizontal scale;** sharding partitions data, cell-based partitions the whole system for blast-radius control.
- **Service mesh and container orchestration are under-layers** you add to *operate* a topology, not styles in themselves.

With the logical shapes ([a-02](a-02-architectural-styles-catalog.md)/[a-05](a-05-more-architectural-styles.md)), the principles ([a-06](a-06-layering-and-dependency-principles.md)), and now the physical topologies in hand, the only thing left is to *decide* — and to justify the decision. That's the close of Part A. 🧭

---

[← Prev: Layering & Dependency Principles](a-06-layering-and-dependency-principles.md) · **A · Layering → Deployment Topologies** · [Next: Architecture Decision Framing →](a-08-architecture-decision-framing.md)
