---
title: R3b Inventory — Architectural Styles (a-02) + Lifecycle/Supervision Roles (d-05)
captured_by: research-r3b (synthesis of research-r3 evidence)
captured_at: 2026-07-17 (ET)
status: consolidated concept-inventory (synthesis handoff for catalog authors)
---

# R3b Concept Inventory

Consolidated inventory for two course files, synthesized from the R3 evidence base:
`raw/coverage/r3-coverage.md` (110-source provenance table + per-hub tally), the raw extracts in
`raw/docs/r3-*.md` and `raw/hubs/r3-*.md`, plus a small number of R2-gathered hexagonal/adapter
exemplars already on disk (`raw/inventory/r2-access-flow-events.md`). Every exemplar URL traces to
gathered evidence; canonical-reference URLs not present in the R3 extracts were confirmed by
minimal targeted WebSearch (2026-07-17) and are noted as such. Nothing here is fabricated; honest
gaps are marked. Anchor slugs are the brief's **predicted** anchors (lowercase, hyphenated).

- **Styles fields:** Intent · When to use / when NOT · Optimizes (forces) · Canonical reference ·
  Real-world exemplars · Maps to · Common misuse.
- **Lifecycle/supervision fields:** Definition · Promises / when to use · Pattern-DNA · Naming
  variants / cousins · Real-world exemplars · Maps to · Pitfalls / smells.

---

# Part 1 — Architectural Styles → `a-02`

Maps to course file: `part-a-the-big-picture/a-02-architectural-styles.md`

## Layered / N-Tier

- **Intent:** Divide the system into horizontal layers (presentation → business/application →
  data access), each depending only on the layer(s) beneath it, to separate concerns by technical
  responsibility. "Tiers" are the physical deployment of those logical layers.
- **When to use / when NOT:** Use for traditional business apps with a low rate of change and a
  team comfortable with a well-understood default; it is the safest starting point. Avoid when you
  need independent per-feature deployment/scaling or when the "sinkhole" (layers that just pass
  calls through) dominates — a modular or vertical-slice/microservices style fits better.
- **Optimizes (forces):** Separation of technical concerns, familiarity, testability of a layer in
  isolation; trades away deployment independence, per-feature scalability, and change locality.
- **Canonical reference:** MS Learn — N-tier architecture style
  (https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier);
  Mark Richards, *Software Architecture Patterns* — Layered chapter
  (https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/) *(canonical
  URLs confirmed via targeted search; not in R3 extracts).*
- **Real-world exemplars:**
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (simple-CRUD services are classic layered)
  - [spring-projects/spring-framework](https://github.com/spring-projects/spring-framework) — _github_ (canonical layered/DI enterprise stack)
- **Maps to:** `a-02` #layered-n-tier
- **Common misuse:** The "architecture sinkhole" anti-pattern — most requests fall straight
  through layers doing nothing; layers that skip/leak to non-adjacent layers; treating logical
  layers as if they were physical tiers (or vice versa).

## Hexagonal — Ports & Adapters

- **Intent:** Put the application core in the center, communicating with the outside world only
  through **ports** (interfaces it owns); **adapters** implement those ports for specific
  technologies. Driving (primary) adapters call in; driven (secondary) adapters are called out to.
- **When to use / when NOT:** Use when you must keep domain logic independent of frameworks, IO,
  and delivery mechanisms, and want symmetric testability (swap a real DB for a fake at a port).
  Overkill for a thin CRUD app where the ceremony of ports/adapters buys little.
- **Optimizes (forces):** Dependency inversion at the boundary, technology-agnostic core,
  testability; trades away directness (more indirection/interfaces).
- **Canonical reference:** Alistair Cockburn — Hexagonal Architecture
  (https://alistair.cockburn.us/hexagonal-architecture).
- **Real-world exemplars:**
  - [emedina/hexagonal-spring-ref-app](https://github.com/emedina/hexagonal-spring-ref-app) — _github_
  - [rajkundalia/hexagonal-architecture-demo](https://github.com/rajkundalia/hexagonal-architecture-demo) — _github_
  - [tim-hub/nestjs-hexagonal-example](https://github.com/tim-hub/nestjs-hexagonal-example) — _github_
- **Maps to:** `a-02` #hexagonal-ports-and-adapters
- **Common misuse:** Ports that leak framework/persistence types (defeating the point); one thin
  adapter per port mirrored 1:1; drawing a literal hexagon and thinking the shape matters (Cockburn
  chose six sides only for drawing room).

## Onion

- **Intent:** Concentric rings around a Domain Model core; **all coupling points inward** — outer
  rings (infrastructure, UI) depend on inner rings (domain), never the reverse. Repository/service
  interfaces live just outside the core; implementations live at the edge.
- **When to use / when NOT:** Use when you want the domain at the center with infrastructure as a
  detail, enforced by the dependency rule. Same family as Hexagonal/Clean — pick one vocabulary and
  don't stack all three. Avoid for trivial apps.
- **Optimizes (forces):** Domain independence, dependency inversion toward the center; trades away
  simplicity (many interfaces/rings).
- **Canonical reference:** Jeffrey Palermo — The Onion Architecture
  (https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/).
- **Real-world exemplars:**
  - [ardalis/CleanArchitecture](https://github.com/ardalis/CleanArchitecture) — _github_ (same dependency-inversion family; used across Onion/Clean)
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (Ordering microservice is domain-centric)
- **Maps to:** `a-02` #onion
- **Common misuse:** Confusing it with Layered/N-Tier (Onion's rings are dependency-direction, not
  request pass-through); leaking EF/ORM types into the core ring; adopting Onion, Hexagonal *and*
  Clean names simultaneously for the same idea.

## Clean

- **Intent:** Robert C. Martin's synthesis of Hexagonal + Onion + BCE + Screaming Architecture:
  concentric circles (Entities → Use Cases → Interface Adapters → Frameworks & Drivers) with a
  strict Dependency Rule — source dependencies point only inward; inner circles know nothing of
  outer ones.
- **When to use / when NOT:** Use for use-case-centric applications where business rules must
  outlive frameworks and UIs. Avoid when the "screaming" use-case structure adds ceremony without
  payoff (small/short-lived services).
- **Optimizes (forces):** Framework independence, testable use cases, replaceable IO/UI; trades
  away directness and adds boundary-crossing DTO/mapping code.
- **Canonical reference:** Robert C. Martin — The Clean Architecture
  (https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html); synthesis:
  NDepend (https://blog.ndepend.com/introduction-clean-architecture/).
- **Real-world exemplars:**
  - [ardalis/CleanArchitecture](https://github.com/ardalis/CleanArchitecture) — _github_ (the reference solution template)
  - [jbogard/MediatR](https://github.com/jbogard/MediatR) — _github_ (commonly used for the use-case/interactor boundary)
- **Maps to:** `a-02` #clean
- **Common misuse:** Treating "Clean" as a folder layout rather than the Dependency Rule; entities
  that import framework types; an explosion of DTO/mapper boilerplate at every boundary.

## Vertical Slice

- **Intent:** Organize code around **features/requests** (front-to-back), not technical layers.
  Maximize coupling *within* a slice and minimize coupling *between* slices — "couple along the
  axis of change."
- **When to use / when NOT:** Use when features change independently and cross-layer indirection
  hurts more than it helps; pairs well with a mediator (one handler per request). Avoid when heavy
  cross-slice sharing means you're really fighting the model, or when a strong shared domain wants a
  layered/clean core.
- **Optimizes (forces):** Change locality, feature cohesion, low ceremony per request; trades away
  cross-slice reuse and can duplicate logic across slices.
- **Canonical reference:** Jimmy Bogard — Vertical Slice Architecture
  (https://www.jimmybogard.com/vertical-slice-architecture/).
- **Real-world exemplars:**
  - [jbogard/MediatR](https://github.com/jbogard/MediatR) — _github_ (the canonical slice-per-handler enabler)
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (CQRS request handlers per feature)
- **Maps to:** `a-02` #vertical-slice
- **Common misuse:** Slices reaching into each other's internals (hidden coupling); no shared
  domain discipline → copy-paste drift; conflating "vertical slice" with "just put files in a
  feature folder" while keeping layered coupling.

## CQRS

- **Intent:** Separate the **write** model (commands that change state) from the **read** model
  (queries), each optimized independently; the two can use different schemas or stores and are kept
  consistent (often eventually) via events.
- **When to use / when NOT:** Use when read and write workloads diverge sharply (complex domain
  writes, high-volume denormalized reads), or alongside event sourcing. Do NOT apply by default —
  for simple CRUD it doubles the model for no benefit and adds consistency complexity.
- **Optimizes (forces):** Independent read/write scaling & modeling, task-based UIs; trades away
  simplicity and (usually) strong consistency between the two sides.
- **Canonical reference:** MS Learn — CQRS pattern
  (https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs).
- **Real-world exemplars:**
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (Ordering CQRS)
  - [AxonFramework/AxonFramework](https://github.com/AxonFramework/AxonFramework) — _github_
  - [EventStore/EventStore](https://github.com/EventStore/EventStore) — _github_
  - [MassTransit/MassTransit](https://github.com/MassTransit/MassTransit) — _github_
- **Maps to:** `a-02` #cqrs
- **Common misuse:** Applying CQRS to every entity ("CQRS everywhere"); assuming CQRS *requires*
  event sourcing or separate databases (it doesn't); ignoring the eventual-consistency window in
  the UI.

## Event-Driven

- **Intent:** Components communicate by producing and reacting to **events** through channels/
  brokers; producers and consumers are decoupled and process events in near real time (broker
  topology = broadcast; mediator topology = a coordinator dispatches).
- **When to use / when NOT:** Use for high-decoupling, high-volume, real-time/IoT, or reactive
  workflows and for integrating autonomous services. Avoid when you need a single synchronous
  answer, strict global ordering, or simple request/response — the indirection makes flow hard to
  trace.
- **Optimizes (forces):** Decoupling, scalability, responsiveness, extensibility; trades away
  traceability, ordering guarantees, and easy debugging (eventual consistency, duplicates).
- **Canonical reference:** MS Learn — Event-driven architecture style
  (https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven);
  Mark Richards, *Software Architecture Patterns* — Event-Driven chapter
  (https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/).
- **Real-world exemplars:**
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (integration event bus over RabbitMQ/Azure Service Bus)
  - [apache/kafka](https://github.com/apache/kafka) — _github_ (event streaming backbone)
  - [rabbitmq/rabbitmq-server](https://github.com/rabbitmq/rabbitmq-server) — _github_ (broker)
- **Maps to:** `a-02` #event-driven
- **Common misuse:** Event "spaghetti" with no view of the end-to-end flow (choreography sprawl);
  hidden ordering/duplication assumptions; smuggling request/response over events; a "smart broker"
  accreting business logic.

## Pipes & Filters

- **Intent:** Decompose processing into independent, stateless **filters** (each does one task)
  connected by **pipes** (dumb channels). Filters only know their input/output schema, so they can
  be reordered, reused, and scaled independently.
- **When to use / when NOT:** Use for staged transformations/ETL/integration where steps are
  independent and composable. Avoid when steps share lots of state, when a single transactional
  operation is needed, or when per-message latency of hopping pipes is unacceptable.
- **Optimizes (forces):** Modularity, reuse, independent scaling/deployment of stages; trades away
  end-to-end latency and simple shared-state processing.
- **Canonical reference:** MS Learn — Pipes and Filters pattern
  (https://learn.microsoft.com/en-us/azure/architecture/patterns/pipes-and-filters); Hohpe,
  *Enterprise Integration Patterns* (https://www.enterpriseintegrationpatterns.com/) *(EIP in R3
  evidence; MS Learn page confirmed via targeted search).*
- **Real-world exemplars:**
  - [apache/camel](https://github.com/apache/camel) — _github_ (EIP DSL; canonical pipes & filters routing)
- **Maps to:** `a-02` #pipes-and-filters
- **Common misuse:** Filters that reach around the pipe or carry hidden state (breaking
  reorderability); pipes that do routing/logic (they must stay dumb); conflating a linear
  pipeline with a branching orchestrator.

## Microkernel / Plugin

- **Intent:** A minimal **core** (microkernel) provides the general, stable behavior plus an
  extension contract; **plug-in modules** add specialized/volatile features without changing the
  core. Also called the plug-in architecture.
- **When to use / when NOT:** Use for product-based / evolving apps (IDEs, browsers, tools) where
  third parties or the vendor add features over time. Avoid when the domain is stable and small, or
  when plugins need so much shared state that the "core" isn't really minimal.
- **Optimizes (forces):** Extensibility, feature isolation, evolutionary/product growth; trades
  away simplicity of a single deployable and adds a plugin contract/versioning burden.
- **Canonical reference:** Mark Richards, *Software Architecture Patterns* — Microkernel chapter
  (https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/) *(confirmed
  via targeted search; not in R3 extracts).*
- **Real-world exemplars:**
  - [microsoft/vscode](https://github.com/microsoft/vscode) — _github_ (extension host = microkernel + plugins)
  - eclipse-platform (OSGi plug-in architecture) — noted in R3 hub extract (no repo URL captured — see gap)
- **Maps to:** `a-02` #microkernel-plugin
- **Common misuse:** A "core" that keeps absorbing feature logic (no longer minimal); plugins that
  depend on each other rather than only on the core contract; unversioned plugin API causing
  breakage. *(Gap: eclipse-platform cited by name in evidence without a captured repo URL.)*

## Microservices / SOA

- **Intent:** Decompose the system **vertically by business capability** into independently
  deployable services that own their data and communicate over APIs / async messaging.
- **When to use / when NOT:** Use for complicated domains with frequent, independent change and
  teams that need autonomous deploy/scale. Avoid for small teams/simple domains — the distributed
  overhead (network, data consistency, ops) usually outweighs the benefit; prefer a modular
  monolith first.
- **Optimizes (forces):** Independent deploy/scale, team autonomy, fault isolation, tech
  heterogeneity; trades away simplicity — distributed transactions, eventual consistency, and
  operational complexity.
- **Canonical reference:** MS Learn — Microservices architecture design/patterns
  (https://learn.microsoft.com/en-us/azure/architecture/microservices/design/patterns).
- **Real-world exemplars:**
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (autonomous microservices, API gateway/BFF, event bus)
  - [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo) — _github_ (polyglot Online Boutique)
- **Maps to:** `a-02` #microservices-soa
- **Common misuse:** The "distributed monolith" (services deploy together / share a DB);
  chatty synchronous call chains; premature decomposition; a "smart gateway, dumb services" edge.

## MVC / MVVM / MVP

- **Intent:** A family of presentation-layer separations that split UI into a **Model** (domain/
  state), a **View** (rendering), and a mediating role — **Controller** (MVC), **Presenter** (MVP,
  drives the view), or **ViewModel/Presentation Model** (MVVM, view binds to it). Core principle:
  separate presentation from domain and synchronize presentation state via events.
- **When to use / when NOT:** Use to keep UI logic testable and decoupled from rendering; pick the
  variant by data-binding support (MVVM where binding is rich, MVP/Passive View where you want all
  view logic testable). Avoid over-engineering trivial screens.
- **Optimizes (forces):** Testable presentation logic, separation of concerns, multiple views;
  trades away directness and adds synchronization machinery (binding/observers).
- **Canonical reference:** Martin Fowler — GUI Architectures
  (https://martinfowler.com/eaaDev/uiArchs.html); Presentation Model (=MVVM)
  (https://martinfowler.com/eaaDev/PresentationModel.html); MVC (PoEAA)
  (https://martinfowler.com/eaaCatalog/modelViewController.html).
- **Real-world exemplars:**
  - [rails/rails](https://github.com/rails/rails) — _github_ (server-side MVC)
  - [spring-projects/spring-framework](https://github.com/spring-projects/spring-framework) — _github_ (Spring MVC)
  - [dotnet-architecture/eShopOnContainers](https://github.com/dotnet-architecture/eShopOnContainers) — _github_ (ASP.NET Core MVC + SPA front ends)
- **Maps to:** `a-02` #mvc-mvvm-mvp
- **Common misuse:** MVC is "one of the most misunderstood patterns" (Fowler) — fat controllers/
  view-models holding business logic; the "Massive View Controller"; treating the three variants as
  interchangeable when their binding/synchronization responsibilities differ.

## Space-Based

- **Intent:** Remove the central-database bottleneck by keeping data in a replicated **in-memory
  data grid** ("tuple space") across processing units, persisting asynchronously; scale by adding
  units rather than scaling the DB.
- **When to use / when NOT:** Use for extreme, variable, unpredictable concurrent load where the
  database is the final scaling limit (high-volume web, auctions, trading). Avoid for low/steady
  load or strongly-consistent transactional workloads — the complexity and eventual-persistence
  model aren't worth it.
- **Optimizes (forces):** Elastic scalability and high concurrency without a DB bottleneck; trades
  away consistency simplicity, adds data-grid/replication complexity and cache-coherence concerns.
- **Canonical reference:** Mark Richards, *Software Architecture Patterns* — Space-Based chapter
  (https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/) *(confirmed
  via targeted search; not in R3 extracts).*
- **Real-world exemplars:**
  - [hazelcast/hazelcast](https://github.com/hazelcast/hazelcast) — _github_ (in-memory data grid substrate)
- **Maps to:** `a-02` #space-based
- **Common misuse:** Reaching for it when a cache would do; ignoring the async-persistence window
  (data loss/consistency); treating the in-memory grid as a durable source of truth.

---

# Part 2 — Lifecycle & Supervision Role Concepts → `d-05`

Maps to course file: `part-d-lingo-concepts/d-05-lifecycle-and-supervision.md`

## Manager

- **Definition:** A component that owns and coordinates the lifecycle of many subordinate units —
  aggregating control loops, services, or resources and driving them toward a desired state. In
  infra vocabulary a "manager" is a daemon that embeds/hosts other controllers.
- **Promises / when to use:** Use as an explicit aggregation/lifecycle owner (start/stop/reconcile
  a fleet of controllers or services) at a system's top level. Reserve the name for a *real*
  aggregator, not any class that "does stuff."
- **Pattern-DNA:** Mediator/Facade over subordinates + control loop(s); owns start/stop ordering;
  supervises health; often a long-running daemon (PID 1 or a controller-manager).
- **Naming variants / cousins:** service manager, controller-manager, process manager, lifecycle
  manager; cousins: Supervisor, Controller, Host.
- **Real-world exemplars:**
  - [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) — _github_ (`kube-controller-manager`: a daemon embedding dozens of reconciliation controllers)
  - [systemd/systemd](https://github.com/systemd/systemd) — _github_ (PID 1 service manager: starts/stops/restarts units)
- **Maps to:** `d-05` #manager
- **Pitfalls / smells:** **"Manager" is one of the classic code-smell names** — vague, catch-all,
  attracts unrelated responsibilities into a God object. Prefer a precise role name (Supervisor,
  Coordinator, Registry) unless the thing genuinely manages a fleet's lifecycle.

## Supervisor

- **Definition:** A parent process/actor responsible for **starting, stopping, and restarting** its
  children on failure, per a declared restart policy — organizing them into a supervision tree so
  failures are isolated and recovered ("let it crash").
- **Promises / when to use:** Use for fault tolerance: push risky work down the tree, keep the
  "error kernel" safe, and recover children automatically. Use when uptime depends on automatic,
  policy-driven restart rather than defensive in-process error handling.
- **Pattern-DNA:** Supervision tree; restart strategy (one_for_one / one_for_all / rest_for_one)
  with restart intensity; child spec (permanent/transient/temporary); Akka options Resume/Restart/
  Stop/Escalate (OneForOne vs AllForOne).
- **Naming variants / cousins:** OTP supervisor, Akka supervisor, supervision tree, "let it crash";
  cousins: Manager, Monitor (monitor reacts to *termination*, supervisor to *failure*), Watchdog.
- **Real-world exemplars:**
  - [erlang/otp](https://github.com/erlang/otp) — _github_ (the `supervisor` behaviour — origin of the role)
  - [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) — _github_ (supervision strategies on the CLR)
  - Akka/JVM supervision docs (https://doc.akka.io/docs/akka/current/general/supervision.html) — _docs_
- **Maps to:** `d-05` #supervisor
- **Pitfalls / smells:** Infinite crash-restart loops without restart-intensity limits; supervisors
  holding business state (they should be thin); over-broad `one_for_all` restarting healthy
  siblings; catching exceptions defensively instead of letting the supervisor restart.

## Controller

- **Definition:** A **reconciliation control loop** that continuously watches current state and
  makes (or requests) changes to move it toward a declared desired state. Kubernetes popularized
  this role name.
- **Promises / when to use:** Use for declarative, self-healing management of resources: express
  desired state, let the controller drive convergence and re-converge after drift/failure. Ideal
  for operators managing external/system resources.
- **Pattern-DNA:** Non-terminating control loop (observe → diff → act); level-triggered
  reconciliation (not edge-triggered); often delegates actuation via an API rather than doing work
  itself.
- **Naming variants / cousins:** reconciliation loop, operator, control loop; cousins: Manager
  (aggregates controllers), Monitor, Coordinator. (Distinct from an MVC *controller*.)
- **Real-world exemplars:**
  - [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) — _github_ (built-in controllers; Job/Deployment/Node controllers)
  - K8s Controllers docs (https://kubernetes.io/docs/concepts/architecture/controller/) — _docs_ (with controller-runtime for operators)
- **Maps to:** `d-05` #controller
- **Pitfalls / smells:** Edge-triggered logic that misses events (should be level-triggered/
  idempotent reconcile); controllers that do work directly instead of requesting it; hot loops
  without backoff; confusing infra Controller with the MVC Controller role.

## Monitor

- **Definition:** A component that **observes** the health/liveness of other components and reacts
  to their state changes or termination — e.g., a node agent reconciling reported vs actual
  container state, or an actor watching another for a `Terminated` signal.
- **Promises / when to use:** Use to detect failure/termination and trigger a response (alert,
  restart, failover) *without* owning the subject's lifecycle. Use when you need reaction to
  another component ending, distinct from supervising it.
- **Pattern-DNA:** Observer over lifecycle events; poll or watch (`watch()` → `Terminated`); often
  paired with a Watchdog/Supervisor that acts on what the Monitor detects.
- **Naming variants / cousins:** watcher, health monitor, liveness probe, node agent; cousins:
  Watchdog, Supervisor, Sentinel. **Disambiguate:** the concurrency **Monitor** (Hoare — a mutex +
  condition variables guarding shared state) and observability "monitoring" are *different* uses of
  the word.
- **Real-world exemplars:**
  - [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) — _github_ (`kubelet` node agent + PLEG reconcile pod spec vs running containers)
  - Akka monitoring (`context.watch`) (https://doc.akka.io/docs/akka/current/general/supervision.html) — _docs_
- **Maps to:** `d-05` #monitor
- **Pitfalls / smells:** Conflating the three "monitor" meanings (lifecycle watcher vs Hoare
  concurrency monitor vs observability); false positives from too-aggressive liveness checks;
  a monitor that also *acts* (blurring into Supervisor/Watchdog) without clear ownership.

## Watchdog

- **Definition:** A timer-based liveness enforcer: the supervised component must periodically
  "pet"/ping the watchdog (heartbeat); if it misses the deadline, the watchdog assumes it hung and
  kills/restarts/reboots it. Exists in hardware and software forms.
- **Promises / when to use:** Use to recover from **hangs/deadlocks** that a crash-based supervisor
  can't catch (the process is alive but stuck). Use for keep-alive/readiness on long-running
  services and embedded/critical systems.
- **Pattern-DNA:** Heartbeat + deadline timer; miss → corrective action (kill/restart/reboot); e.g.
  systemd `Type=notify` + `WATCHDOG_USEC` and `sd_notify(WATCHDOG=1)`.
- **Naming variants / cousins:** hardware/software watchdog, keep-alive, heartbeat timer, liveness
  probe; cousins: Monitor (detects), Supervisor (restarts on crash), Sentinel.
- **Real-world exemplars:**
  - [systemd/systemd](https://github.com/systemd/systemd) — _github_ (`sd_notify(WATCHDOG=1)` software watchdog)
  - Podman/OCI sd_notify proxying (https://docs.podman.io/en/v4.3/markdown/options/sdnotify.html) — _docs_
  - Red Hat: systemd in a container (https://developers.redhat.com/blog/2019/04/24/how-to-run-systemd-in-a-container) — _docs_
- **Maps to:** `d-05` #watchdog
- **Pitfalls / smells:** Petting the watchdog from a thread that stays alive while the real work
  hangs (false "healthy"); too-tight deadlines causing spurious restarts; watchdog masking a real
  deadlock instead of fixing it.

## Governor

- **Definition:** A regulator that **bounds** a system's behavior to a safe operating envelope —
  either a control-theory rate/throughput limiter or a high-availability agent that governs cluster
  roles (which node is primary, when to fail over).
- **Promises / when to use:** Use to cap/regulate a variable (request rate, throughput, cluster
  leadership) and keep the system within limits. Use for HA orchestration or rate governance.
- **Pattern-DNA:** Feedback regulation (measure → compare to limit → throttle/adjust); for HA:
  a template-driven state machine over consensus (leader election, failover).
- **Naming variants / cousins:** rate governor, throughput limiter, HA governor/template; cousins:
  Sentinel, Supervisor, Coordinator, Throttling/RateLimiter (c-07).
- **Real-world exemplars:**
  - [zalando/patroni](https://github.com/zalando/patroni) — _github_ (PostgreSQL HA "template"/governor: leader election + failover)
  - [resilience4j/resilience4j](https://github.com/resilience4j/resilience4j) — _github_ (RateLimiter = throughput governance)
- **Maps to:** `d-05` #governor
- **Pitfalls / smells:** A single governor as an HA single-point-of-failure (needs its own
  quorum/consensus); throttle limits set without measurement (starving or overloading); split-brain
  when leadership governance loses consensus.

## Sentinel

- **Definition:** A dedicated **monitor + failover** agent for a specific service topology: it
  watches primaries/replicas, detects failure by agreement, and promotes a replica to restore
  availability. (Also the general "sentinel value/object" sense — a boundary marker.)
- **Promises / when to use:** Use for automated failover of a stateful primary/replica cluster
  (e.g., Redis) — detect master down, elect and promote, reconfigure clients. Use when you need
  HA without a full orchestrator.
- **Pattern-DNA:** Distributed monitors reaching quorum on "objectively down"; leader election;
  promotion + client reconfiguration; gossip among sentinels.
- **Naming variants / cousins:** Redis Sentinel, failover monitor, guardian; cousins: Monitor,
  Watchdog, Governor.
- **Real-world exemplars:**
  - [redis/redis](https://github.com/redis/redis) — _github_ (`sentinel.c` — monitor masters/replicas, auto failover)
  - Redis Sentinel docs (https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/) — _docs_
- **Maps to:** `d-05` #sentinel
- **Pitfalls / smells:** Too few sentinels → no quorum / wrong failover decisions; split-brain on
  network partition; confusing the HA-agent "Sentinel" with the sentinel-value programming idiom.

## Bootstrapper / Composer

- **Definition:** The startup component that **wires the object graph together** — the Composition
  Root: the single place, as close to the entry point (`Main`/`Program`/`Startup`) as possible,
  where the DI container composes all collaborators. The rest of the app stays ignorant of the
  container.
- **Promises / when to use:** Use to centralize all "assembly"/wiring at one startup location so
  dependencies are explicit and swappable and the container doesn't leak into business code. One
  per application entry point.
- **Pattern-DNA:** Composition Root (Seemann); DI/IoC container registration; Builder assembling
  the graph; Factory/Provider registrations; runs once at startup.
- **Naming variants / cousins:** Composition Root, bootstrap/`Startup`, `Program.cs`, module/
  wiring configuration; cousins: Assembler, Host, Container (DI). Authoritative anchor: Fowler,
  IoC & DI (https://martinfowler.com/articles/injection.html).
- **Real-world exemplars:**
  - [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) — _github_ (`Program.cs`/Generic Host composition root)
  - [autofac/Autofac](https://github.com/autofac/Autofac) — _github_ (container that performs the composition)
  - [google/guice](https://github.com/google/guice) — _github_ ("@Inject as the new `new`")
- **Maps to:** `d-05` #bootstrapper-composer
- **Pitfalls / smells:** Multiple/scattered composition roots (wiring leaks across the app); using
  the container as a Service Locator deep in the code (anti-pattern); heavy logic in bootstrap that
  belongs in components.

## Host

- **Definition:** A component that **encapsulates an application's lifetime and resources** — DI
  container, configuration, logging, and long-lived background workers — and provides graceful
  start/run/stop. It *hosts* the services that do the work.
- **Promises / when to use:** Use to run long-lived services/background workers with a managed
  lifecycle (startup ordering, graceful shutdown, resource ownership). Use for daemons, web apps,
  and worker processes.
- **Pattern-DNA:** Lifecycle owner (start → run → stop); hosts `IHostedService`/`BackgroundService`;
  owns DI/config/logging; a service host (systemd) or in-process Generic Host.
- **Naming variants / cousins:** .NET Generic Host, servlet/app container (as host), service host,
  `SpringApplication`; cousins: Manager, Container, Runtime, Bootstrapper.
- **Real-world exemplars:**
  - [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) — _github_ (Generic Host + `IHostedService`/`BackgroundService`)
  - .NET Generic Host docs (https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host) — _docs_
  - [systemd/systemd](https://github.com/systemd/systemd) — _github_ (OS-level service host)
- **Maps to:** `d-05` #host
- **Pitfalls / smells:** A hosted service that blocks startup or ignores the shutdown token (no
  graceful stop); the Host turning into a God object holding business logic; conflating an
  application *Host* with a language *Runtime* or a *Container* runtime.

## Kernel

- **Definition:** The privileged **core** that mediates access to fundamental resources and
  provides the base execution/isolation primitives — an OS kernel (processes, memory, scheduling,
  drivers) or a microkernel core plus its "error kernel" analog in supervision.
- **Promises / when to use:** Use the name for a genuinely minimal, trusted core that everything
  else builds on. In supervision, keep the **error kernel** (life-sustaining state) protected by
  pushing risk to the periphery.
- **Pattern-DNA:** Privileged core + user/periphery separation; syscall/contract boundary;
  microkernel = minimal core + plugins (cross-ref a-02 #microkernel-plugin); error kernel = risk
  pushed down the supervision tree.
- **Naming variants / cousins:** OS kernel, microkernel, error kernel, core; cousins: Runtime,
  Host, Container. **Disambiguate:** OS kernel vs microkernel *architecture* vs Erlang "error
  kernel."
- **Real-world exemplars:**
  - [torvalds/linux](https://github.com/torvalds/linux) — _github_ (the OS kernel)
  - [dotnet/runtime](https://github.com/dotnet/runtime) — _github_ (CLR execution core)
  - Error-kernel pattern (https://buildplease.com/pages/supervisors-csharp/) — _docs_
- **Maps to:** `d-05` #kernel
- **Pitfalls / smells:** A "kernel" that isn't minimal (bloated core doing app work); putting risky
  logic inside the error kernel instead of at the leaves; conflating OS kernel with language/
  container runtime.

## Runtime

- **Definition:** The **execution substrate** that runs code: a managed-language runtime (CLR, JVM)
  providing JIT/GC/threading/type-loading, or a **container runtime** (runc/crun) that instantiates
  OS-level isolation from a config bundle. Two distinct meanings share the word.
- **Promises / when to use:** Use the name for the layer that *executes/hosts* code or containers,
  distinct from the application. Use "language runtime" for managed execution; "container runtime"
  for the process that realizes a container.
- **Pattern-DNA:** Managed runtime = JIT + GC + scheduler + type system; container runtime =
  implements the OCI runtime-spec config interface (namespaces/cgroups), usually invoked by a
  higher-level runtime (containerd/CRI-O).
- **Naming variants / cousins:** CLR/CoreCLR, HotSpot JVM, Tokio async runtime; low-level container
  runtime (runc/crun/youki); cousins: Kernel, Host, Container. **Disambiguate:** language runtime ≠
  container runtime.
- **Real-world exemplars:**
  - [dotnet/runtime](https://github.com/dotnet/runtime) — _github_ (CLR: JIT/GC/threading)
  - [opencontainers/runc](https://github.com/opencontainers/runc) — _github_ (reference OCI container runtime)
  - OCI Runtime Spec (https://specs.opencontainers.org/runtime-spec/) — _docs_
- **Maps to:** `d-05` #runtime
- **Pitfalls / smells:** Confusing language runtime with container runtime (very common); assuming
  one GC/threading model everywhere; treating the runtime as a place for app logic.

## Container

- **Definition:** An **OS-level isolation unit** — namespaces + cgroups instantiated from a config
  bundle (OCI) — that packages and isolates a process. (Separately, "DI container" and generic
  "container" data structures reuse the word; disambiguate.)
- **Promises / when to use:** Use for process/resource isolation, reproducible packaging, and
  density without a full VM. Use when you need portable, isolated units managed by a runtime/
  orchestrator.
- **Pattern-DNA:** Config bundle (OCI runtime-spec) → namespaces + cgroups; low-level runtime
  (runc) instantiates it; high-level runtime (containerd/CRI-O) manages images/lifecycle.
- **Naming variants / cousins:** OCI container, Linux container, sandbox; cousins: Runtime, Host,
  Kernel. **Disambiguate:** OS **container** vs **DI/IoC container** (`d-05` #bootstrapper-composer)
  vs collection "container."
- **Real-world exemplars:**
  - [moby/moby](https://github.com/moby/moby) — _github_ (Docker Engine container lifecycle)
  - [opencontainers/runc](https://github.com/opencontainers/runc) — _github_ (instantiates the container)
  - K8s container runtimes (https://kubernetes.io/docs/setup/production-environment/container-runtimes/) — _docs_
- **Maps to:** `d-05` #container
- **Pitfalls / smells:** Conflating an OS container with a DI container; treating a container as a
  full VM (security boundary is weaker); baking mutable state into the container image; running an
  init/watchdog incorrectly (PID 1 signal handling).

## Assembler

- **Definition:** The component that **assembles collaborators into a working whole** at startup —
  in lifecycle terms, the composition-root wiring role that builds the object graph. (In PoEAA the
  "DTO Assembler" is a related but distinct role that maps between domain objects and DTOs.)
- **Promises / when to use:** Use for the explicit assembly step that constructs and connects
  components (the wiring), keeping construction concerns out of the components themselves. Use when
  object-graph construction is complex enough to name.
- **Pattern-DNA:** Builder/Factory assembling the graph; Composition Root; DI container performing
  registration→resolution; (PoEAA DTO Assembler = a Mapper between domain and DTO).
- **Naming variants / cousins:** composition-root assembler, wiring/module config, object-graph
  builder; PoEAA **DTO Assembler** / Mapper (cross-ref d-04 #mapper); cousins: Bootstrapper/
  Composer, Host, Container (DI).
- **Real-world exemplars:**
  - [dotnet/aspnetcore](https://github.com/dotnet/aspnetcore) — _github_ (composition root assembles the graph)
  - [autofac/Autofac](https://github.com/autofac/Autofac) — _github_ (assembles registered components on resolve)
  - [google/guice](https://github.com/google/guice) — _github_ (injector assembles the object graph)
- **Maps to:** `d-05` #assembler
- **Pitfalls / smells:** Assembler that also runs business logic; two overloaded meanings
  (composition-root wiring vs PoEAA DTO Assembler) used without qualification; assembly logic
  smeared across the codebase instead of one root. *(Gap: no dedicated single-purpose "Assembler"
  repo in evidence — represented via the composition-root/DI exemplars, same family as
  #bootstrapper-composer.)*

---

## Cross-cutting notes for catalog authors

- **Architectural-style families (a-02):** *Layered/N-Tier* separates by technical layer ·
  *Hexagonal, Onion, Clean* are one dependency-inversion family (ports/rings/circles — pick ONE
  vocabulary) · *Vertical Slice* couples by feature, not layer · *CQRS* splits read/write ·
  *Event-Driven* couples via events · *Pipes & Filters* chains stateless stages · *Microkernel/
  Plugin* = minimal core + extensions · *Microservices/SOA* decomposes by business capability ·
  *MVC/MVVM/MVP* separates presentation · *Space-Based* removes the DB bottleneck via an in-memory
  grid. Styles routinely combine (eShopOnContainers = microservices + CQRS + event-driven + MVC +
  layered).
- **Lifecycle/supervision boundaries (d-05):** *Manager* aggregates a fleet's lifecycle (smelly
  name) · *Supervisor* restarts children on **failure** (supervision tree) · *Controller*
  reconciles current→desired state (loop) · *Monitor* observes/reacts to **termination**/health ·
  *Watchdog* enforces liveness via heartbeat/timeout (catches **hangs**) · *Governor* regulates
  rate/leadership within limits · *Sentinel* monitors + fails over a primary/replica topology ·
  *Bootstrapper/Composer* wires the object graph at the composition root · *Host* owns app
  lifetime/resources · *Kernel* is the privileged minimal core · *Runtime* is the execution
  substrate · *Container* is an OS-level isolation unit · *Assembler* assembles the object graph.
- **Overloaded role names to disambiguate in lessons:** **Monitor** (lifecycle watcher vs Hoare
  concurrency monitor vs observability) · **Container** (OS/OCI container vs DI/IoC container vs
  collection) · **Runtime** (language/managed runtime vs container runtime) · **Kernel** (OS kernel
  vs microkernel architecture vs Erlang error kernel) · **Controller** (K8s reconciliation vs MVC)
  · **Assembler** (composition-root wiring vs PoEAA DTO Assembler). **Manager** is the canonical
  code-smell name — prefer a precise role.
- **Honest gaps:** (1) canonical URLs for Layered/N-Tier, Event-Driven, Pipes & Filters,
  Microkernel, Space-Based, and MVC/MVVM/MVP were **not** in the R3 raw extracts; they were
  confirmed via minimal targeted WebSearch (2026-07-17) and flagged inline. (2) `eclipse-platform`
  (microkernel/OSGi) is cited by name in the R3 hub extract without a captured repo URL. (3) No
  dedicated single-purpose "Assembler" repo exists in evidence — the role is represented via the
  composition-root/DI exemplars (same family as #bootstrapper-composer). All exemplar URLs above
  trace to the R3 coverage table / extracts (or R2-gathered hexagonal exemplars already on disk).
- See `raw/coverage/r3-coverage.md` for the full 110-source provenance table + per-hub tally, and
  `raw/docs/r3-*.md` / `raw/hubs/r3-*.md` for the saved extracts.
