# Extract — Azure Architecture Center: Architecture styles

Source URL: https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/
Captured: 2026-07-17 (ET) via WebFetch. Real source, not fabricated.

## What it is
Microsoft's canonical index of cloud application **architecture styles** ("a family of
architectures that share specific characteristics"). Each linked article gives description +
diagram, when-to-choose, benefits/challenges/best-practices, and a recommended Azure deployment.

## Styles enumerated (the quick tour)
- **N-tier** — divides app into logical layers + physical tiers; each layer calls only into layers
  under it (presentation, business logic, data access). Good for migrating existing layered apps;
  horizontal layering hurts agility for frequent change.
- **Web-Queue-Worker** — web front end + async message queue + back-end worker. Simple domains with
  resource-intensive processing; scale front end and worker independently.
- **Microservices** — collection of small autonomous services, one business capability per bounded
  context, own data store, communicate via APIs, deploy/scale independently. Needs mature DevOps.
- **Event-driven architecture** — publish-subscribe; producers emit event streams, consumers react
  near real time; producers/consumers decoupled via channels/brokers. IoT, real-time, streaming.
- **Big data** — ingest/process/analyze datasets too large for traditional DBs; data lakes, batch +
  stream processing, analytical stores. (Lambda/Kappa live here.)
- **Big compute (HPC)** — hundreds/thousands of cores for compute-intensive work; tasks independent
  (embarrassingly parallel) or tightly coupled. Simulation, risk modeling, rendering.

## Key framing (useful for the decision-framing group)
- "An architecture style places **constraints** on the design ... certain desirable properties
  emerge." Example microservices constraints: single responsibility, independence, private data.
- Choose the style from **architecture characteristics (non-functional requirements)** prioritized
  by workload stakeholders; "sometimes it's better to relax a constraint than chase purity."
- Dependency-management + domain-type table per style (N-tier=horizontal tiers/low-change domain;
  microservices=vertically decomposed/complicated+frequent-change domain; EDA=producer-consumer;
  big data=chunked parallel; big compute=allocate to cores).
- Challenges to weigh: complexity vs domain (else "big ball of mud"), async/eventual consistency,
  interservice communication overhead, manageability.
