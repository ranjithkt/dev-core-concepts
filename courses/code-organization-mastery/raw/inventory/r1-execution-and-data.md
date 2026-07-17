# R1 Partial Concept Inventory — Execution/Orchestration (d-01) + Data/State (d-03)

Research agent: `research-r1` · Captured 2026-07-17 (ET). Evidence-backed inventory for the
course's catalog authors. Every exemplar URL was surfaced by real WebSearch/WebFetch (see
`raw/coverage/r1-coverage.md` for the full 87-source provenance table and per-hub tally, and
`raw/docs/` + `raw/hubs/` for saved extracts). Nothing here is fabricated.

Per-concept fields: **Definition** · **Promises / when to use** · **Pattern-DNA** ·
**Naming variants / cousins** · **Real-world exemplars (3+, with URLs)** · **Maps to** ·
**Pitfalls / smells**.

---

# Cluster A — Execution & Orchestration → `d-01`

## Engine
- **Definition:** A reusable execution core that consumes a declarative definition (rules,
  process graph, query, pattern) and *runs* it, owning the execution loop and runtime state.
  "The engine" is the generic thing your code drives by feeding it definitions.
- **Promises / when to use:** Reuse a complex execution algorithm across many varying inputs;
  separate *what to run* (definition/config) from *how it runs* (the engine). Reach for it when
  a stable mechanism is applied to changing declarative inputs.
- **Pattern-DNA:** Interpreter (executes a definition/AST), State Machine, Template Method
  (fixed execution skeleton with hooks), Strategy (pluggable behaviors), Command (queued jobs).
- **Naming variants / cousins:** process engine, workflow engine, rules engine, game engine,
  regex/query engine, execution engine, PVM (Process Virtual Machine), "Decider".
- **Real-world exemplars:**
  - Camunda BPMN Core Engine — https://github.com/camunda/camunda-docs-manual/blob/7.23/content/introduction/architecture.md
  - Temporal durable execution — https://github.com/temporalio/temporal/
  - easy-rules (rules engine) — https://github.com/j-easy/easy-rules
  - awesome-workflow-engines (curated) — https://github.com/meirwah/awesome-workflow-engines
- **Maps to:** `d-01` #engine
- **Pitfalls / smells:** "Engine" as a vanity name for a plain service with no reusable
  execution core; a God-engine that also owns domain logic (an engine should stay generic).
  Boundary: an *engine executes*; an *orchestrator directs*; a *workflow* is the definition+state.

## Pipeline
- **Definition:** An ordered composition of processing stages (often a DAG) where each stage's
  output feeds the next, packaged as a single unit.
- **Promises / when to use:** Clear stage boundaries; reorder/reuse/cache stages; make a
  multi-step transformation first-class. Use when processing is a fixed sequence/DAG of steps.
- **Pattern-DNA:** Pipes and Filters, Chain of Responsibility, Composite (pipeline of
  pipelines), Decorator (wrapping stages), Builder (assembling steps).
- **Naming variants / cousins:** CI/CD pipeline, data/ETL pipeline, filter graph, processing
  pipeline; stages / steps / tasks / jobs as the sub-units.
- **Real-world exemplars:**
  - scikit-learn Pipeline — https://scikit-learn.org/stable/modules/compose.html
  - GStreamer Pipeline — https://gstreamer.freedesktop.org/documentation/rust/stable/latest/docs/gstreamer/struct.Pipeline.html
  - Tekton Pipelines — https://github.com/tektoncd/pipeline/blob/main/docs/pipelines.md
  - Bitbucket Pipelines — https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/
- **Maps to:** `d-01` #pipeline
- **Pitfalls / smells:** stages that reach around the pipeline (coupling); hidden side effects
  that break reorderability/caching; conflating a *pipeline* (sequence/DAG) with an
  *orchestrator* (branching command/control).

## Orchestrator
- **Definition:** A central controller that *directs* multiple services/workers/steps — it
  holds the flow blueprint + current state and decides what runs next (command/control), as
  opposed to choreography.
- **Promises / when to use:** Centralized visibility and control of a multi-service process,
  explicit failure handling/compensation. Use for complex flows that must be debuggable.
- **Pattern-DNA:** Mediator, State Machine (a "Decider"), Command; Saga *orchestration* flavor.
- **Naming variants / cousins:** microservices orchestrator, container orchestrator
  (Kubernetes), workflow orchestrator, "conductor", control plane.
- **Real-world exemplars:**
  - Netflix Conductor (OSS) — https://github.com/conductor-oss/conductor
  - Netflix TechBlog: Conductor — https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40
  - Konductor (Conductor on K8s) — https://github.com/project-konductor/konductor
- **Maps to:** `d-01` #orchestrator
- **Pitfalls / smells:** orchestrator becomes a bottleneck/God object; business logic leaking
  into the orchestrator; conflated with choreography (which has no central controller).

## Coordinator
- **Definition:** A component that manages agreement / consistency / assignment across many
  distributed participants (membership, offsets, transactions) rather than doing domain work.
- **Promises / when to use:** You need consensus, leader election, partition/assignment, or
  two-phase commit across nodes. Lives at distributed-systems seams.
- **Pattern-DNA:** Mediator, State Machine, Two-Phase Commit, Replicated State Machine.
- **Naming variants / cousins:** group coordinator, transaction coordinator, cluster
  coordinator (ZooKeeper/KRaft), coordination service.
- **Real-world exemplars:**
  - Kafka TransactionCoordinator — https://github.com/apache/kafka/blob/trunk/core/src/main/scala/kafka/coordinator/transaction/TransactionCoordinator.scala
  - Kafka GroupCoordinator — https://github.com/apache/kafka/blob/7ca299b8c0f2f3256c40b694078e422350c20d19/core/src/main/scala/kafka/coordinator/group/GroupCoordinator.scala
  - Kafka internals (japila book) — https://books.japila.pl/kafka-internals/transactions/TransactionCoordinator/
- **Maps to:** `d-01` #coordinator
- **Pitfalls / smells:** single coordinator as SPOF (needs sharding/replication); confusing a
  *coordinator* (consensus/assignment) with an *orchestrator* (business flow control).

## Scheduler
- **Definition:** A component that decides WHEN (and sometimes WHERE) work runs — firing jobs
  on triggers/cron, or placing tasks onto resources.
- **Promises / when to use:** Time-based or resource-based dispatch; recurring tasks; placement
  decisions. Use when *timing/placement* is the concern, separate from execution.
- **Pattern-DNA:** Strategy (trigger/placement policy), Observer (trigger fires), Command
  (scheduled job), Priority Queue.
- **Naming variants / cousins:** job scheduler (Quartz), cluster scheduler (kube-scheduler),
  cron, "beat" (Celery), task scheduler.
- **Real-world exemplars:**
  - Quartz JDBC clustering — https://www.quartz-scheduler.org/documentation/quartz-2.4.x/configuration/ConfigJDBCJobStoreClustering.html
  - Spring Boot Quartz Scheduler — https://docs.spring.io/spring-boot/reference/io/quartz.html
  - Clustered scheduling (Quartz vs @Scheduled vs K8s CronJob) — https://blog.devops-monk.com/tutorials/spring-batch/scheduling-batch-jobs/
- **Maps to:** `d-01` #scheduler
- **Pitfalls / smells:** double-firing in clustered mode (needs DB lock / unique instanceId);
  conflating a *scheduler* (when/where) with an *executor* (the actual run).

## Dispatcher
- **Definition:** A central routing component that receives a message/event/action and forwards
  it to the correct handler(s)/listener(s), decoupling senders from receivers.
- **Promises / when to use:** Decouple producers from consumers; fan-out events; route commands
  to handlers. Sits at the seam where "something happened" must reach "who cares."
- **Pattern-DNA:** Mediator, Observer, Command (dispatch a command to its handler),
  Front Controller (HTTP dispatch/routing).
- **Naming variants / cousins:** event dispatcher, action dispatcher (Redux), message
  dispatcher, Grand Central Dispatch, front controller / router, MediatR.
- **Real-world exemplars:**
  - Symfony EventDispatcher component — https://symfony.com/doc/current/components/event_dispatcher.html
  - Symfony events & listeners — https://symfony.com/doc/current/event_dispatcher.html
  - Redux dispatch (glossary) — https://redux.js.org/understanding/thinking-in-redux/glossary
- **Maps to:** `d-01` #dispatcher
- **Pitfalls / smells:** dispatcher becomes an untraceable web of implicit control flow;
  listeners with hidden ordering dependencies (priorities); overuse → implicit coupling.

## Runner
- **Definition:** An agent that pulls units of work from a queue/server and runs them to
  completion in some environment, reporting status back.
- **Promises / when to use:** Decouple the job *source* (server) from job *execution* (agent);
  scale execution horizontally; isolate runs. Use for CI jobs, test execution, task agents.
- **Pattern-DNA:** Worker/Agent, Polling Consumer, Command (job payload), Strategy (executor
  backends).
- **Naming variants / cousins:** CI runner (GitLab/GitHub/Forgejo), test runner
  (Jest/pytest/JUnit), task runner, job runner, worker.
- **Real-world exemplars:**
  - GitLab Runner — https://docs.gitlab.com/runner/
  - Forgejo Actions runner (Codeberg docs) — https://docs.codeberg.org/ci/actions/
  - forgejo-hetzner-runner (Codeberg repo) — https://codeberg.org/pierreprinetti/forgejo-hetzner-runner
- **Maps to:** `d-01` #runner
- **Pitfalls / smells:** coupling *runner* (agent) with *executor* (environment) — GitLab cleanly
  separates them; run state leaking between jobs (needs a clean environment per run).

## Executor
- **Definition:** The component that actually RUNS submitted units of work
  (Runnables/Callables/Futures/tasks), abstracting the threads/scheduling behind them.
- **Promises / when to use:** Decouple *what to run* (task) from *how/where it runs*
  (threads/pool/event loop); control concurrency + lifecycle. Use to manage concurrent execution.
- **Pattern-DNA:** Command (Runnable/Callable), Thread Pool, Strategy (execution backend),
  Future/Promise.
- **Naming variants / cousins:** ExecutorService / ThreadPoolExecutor (Java), async
  executor/runtime (Tokio), Spark/Airflow executor, GitLab "executor".
- **Real-world exemplars:**
  - Java ExecutorService (JDK 26) — https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ExecutorService.html
  - Tokio async executor — https://medium.com/@OlegKubrakov/practical-guide-to-async-rust-and-tokio-99e818c11965
  - GitLab Runner executors — https://docs.gitlab.com/runner/executors/
- **Maps to:** `d-01` #executor
- **Pitfalls / smells:** unbounded task queues → OOM; forgetting shutdown → resource leak;
  blocking the async event loop (Tokio); confusing a *scheduler* (timing) with an *executor* (run).

## Workflow
- **Definition:** A declarative definition of a multi-step process (often a DAG with
  conditionals/retries) PLUS a running instance/state of that process ("a live object").
- **Promises / when to use:** Model long-running, multi-step, *stateful* processes with
  branching, retries, and durability. Use when you must both *define* and *track* a process.
- **Pattern-DNA:** State Machine, Interpreter (workflow spec), Memento (state persistence),
  Template Method (templates as "functions").
- **Naming variants / cousins:** workflow (Argo / GitHub Actions / Temporal), state machine
  (AWS Step Functions), process definition (BPMN), DAG (Airflow).
- **Real-world exemplars:**
  - Argo Workflows (repo) — https://github.com/argoproj/argo-workflows
  - Argo Workflows Core Concepts — https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/
  - Submit Argo Workflows from GitHub (Marketplace) — https://github.com/marketplace/actions/submit-argo-workflows-from-github
- **Maps to:** `d-01` #workflow
- **Pitfalls / smells:** workflow definition entangled with business code (loses
  determinism/replayability); treating a workflow instance as only a static definition (Argo
  stresses it is also a live state-holding instance).

## Saga
- **Definition:** A long-running, multi-step transaction across services made reliable via
  *compensating actions* (undo) instead of a distributed 2PC lock.
- **Promises / when to use:** Cross-service data consistency without global locks; each step is
  a local transaction; failures trigger compensation. Use for cross-service business transactions.
- **Pattern-DNA:** Saga pattern; State Machine (orchestrated saga); Command + Compensating
  Command; Choreography (event-driven) vs Orchestration (a Saga Orchestrator/Manager).
- **Naming variants / cousins:** saga orchestrator / saga manager, routing slip (MassTransit
  Courier), process manager, long-running transaction.
- **Real-world exemplars:**
  - microservices.io: Saga — https://microservices.io/patterns/data/saga.html
  - Azure Architecture Center: Saga — https://learn.microsoft.com/en-us/azure/architecture/patterns/saga
  - Saga with MassTransit & Temporal — https://anhtu.dev/saga-pattern-distributed-transactions-microservices-1125
- **Maps to:** `d-01` #saga
- **Pitfalls / smells:** missing idempotency; wrong compensation ordering; choreography sprawl
  (no single view of the whole flow); putting irreversible steps before the pivot transaction.

---

# Cluster B — Data & State → `d-03`

## Repository
- **Definition:** A collection-like abstraction over persistence for a domain aggregate, hiding
  the data store behind CRUD/query methods.
- **Promises / when to use:** Decouple domain/application from persistence tech; testability
  (mockable); DDD aggregate access. Use to isolate data access behind an interface.
- **Pattern-DNA:** Repository (PoEAA / DDD), usually + Unit of Work, Proxy (Spring Data
  generates proxy implementations), Specification (query objects).
- **Naming variants / cousins:** Spring Data Repository/CrudRepository, EF Core repository,
  DAO, JpaRepository.
- **Real-world exemplars:**
  - Spring Data Commons — Core concepts — https://docs.spring.io/spring-data/commons/reference/repositories/core-concepts.html
  - EF Core persistence (Microsoft Learn) — https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-implementation-entity-framework-core
  - How Spring Data repositories are implemented (SO) — https://stackoverflow.com/questions/38509882/how-are-spring-data-repositories-actually-implemented
- **Maps to:** `d-03` #repository
- **Pitfalls / smells:** generic `IRepository<T>` exposing `IQueryable` (leaks persistence);
  one repository per table instead of per aggregate; leaking ORM/SQL types through the interface.

## Store
- **Definition:** A centralized holder of application state (a single source of truth) with
  controlled read (`getState`) and write (`dispatch`/mutation) paths.
- **Promises / when to use:** Predictable state management; single source of truth; time-travel/
  undo; shared UI state. Use for app/UI state that many components touch.
- **Pattern-DNA:** Flux/Redux architecture, Observer (subscribe), Command (actions), Memento
  (serializable state), Singleton (a single store).
- **Naming variants / cousins:** Redux store, Vuex/Pinia store, Flux store, NgRx Store,
  key-value datastore.
- **Real-world exemplars:**
  - Redux — Getting Started — https://redux.js.org/introduction/getting-started
  - Redux — Three Principles — https://redux.js.org/understanding/thinking-in-redux/three-principles
  - Vuex / Pinia — https://vuex.vuejs.org/
- **Maps to:** `d-03` #store
- **Pitfalls / smells:** putting *everything* in the global store (some state should be local);
  mutating state directly; over-adopting for trivial apps ("if your app is simple, you'll be fine
  without").

## Cache
- **Definition:** A component storing a transient copy of expensive-to-recompute or remote data,
  keyed for fast lookup, with an eviction policy and hit/miss semantics.
- **Promises / when to use:** Reduce latency/cost of repeated reads; absorb load. Use when reads
  dominate and staleness is tolerable or invalidatable.
- **Pattern-DNA:** Proxy (cache-aside), Decorator, Strategy (eviction policy: LRU/LFU/TinyLfu).
- **Naming variants / cousins:** local cache (Caffeine/Ehcache/Guava), distributed cache
  (Redis/Memcached), HTTP cache, L1/L2 cache, two-level cache.
- **Real-world exemplars:**
  - Caffeine — Eviction (wiki) — https://github.com/ben-manes/caffeine/wiki/Eviction
  - Caffeine — Efficiency / Window TinyLfu (wiki) — https://github.com/ben-manes/caffeine/wiki/Efficiency
  - Redis vs Caffeine vs Ehcache — https://blog.stackademic.com/redis-vs-caffeine-vs-ehcache-which-spring-boot-cache-should-you-actually-use-0d2dadfbb58b
- **Maps to:** `d-03` #cache
- **Pitfalls / smells:** caching mutable data without invalidation → stale reads; using a
  distributed cache for JVM-lifetime data (needless network hop); unbounded cache → OOM.

## Pool
- **Definition:** A bounded set of reusable, expensive-to-create resources that clients borrow
  and return, avoiding create/destroy churn and capping concurrency.
- **Promises / when to use:** Reuse costly resources (DB connections, threads, buffers); cap
  concurrency; predictable latency. Use when resource creation is expensive.
- **Pattern-DNA:** Object Pool, Factory (resource creation), Proxy (wrap physical resource),
  Strategy.
- **Naming variants / cousins:** connection pool (HikariCP/c3p0/DBCP2), thread pool, object
  pool, memory/buffer pool.
- **Real-world exemplars:**
  - HikariCP (repo) — https://github.com/brettwooldridge/HikariCP
  - HikariCP Core Architecture (DeepWiki) — https://deepwiki.com/brettwooldridge/HikariCP/2-core-architecture
  - HikariCP configuration deep dive — https://www.database-connection-pooling.com/pool-architecture-algorithm-fundamentals/hikaricp-configuration-deep-dive/
- **Maps to:** `d-03` #pool
- **Pitfalls / smells:** leaked/unreturned resources exhaust the pool; too small (blocking) or
  too large (backend overload); holding a pooled resource across long/idle operations.

## Ledger
- **Definition:** An append-only, immutable, auditable record of value-changing events (often
  double-entry); current balances are a *materialization* of the transfer history.
- **Promises / when to use:** Financial correctness, auditability, tamper-evidence; balance
  invariants enforced at the write path. Use for money/asset movement and audit trails.
- **Pattern-DNA:** Event Sourcing, Append-only log, Double-entry bookkeeping, CQRS (balances as
  a read model derived from transfers).
- **Naming variants / cousins:** ledger database (TigerBeetle), quantum ledger (QLDB),
  Hyperledger, accounting ledger; accounts/transfers as the record types.
- **Real-world exemplars:**
  - TigerBeetle (docs) — https://docs.tigerbeetle.com/single-page/
  - TigerBeetle debit/credit schema — https://docs.tigerbeetle.com/concepts/debit-credit/
  - Amazon QLDB overview — https://docs.aws.amazon.com/qldb/latest/developerguide/what-is.overview.html
- **Maps to:** `d-03` #ledger
- **Pitfalls / smells:** enforcing invariants only in app code (bypassable) vs at the DB layer;
  storing mutable balances instead of deriving them; unbalanced entries from race conditions.
  Tie: a ledger is often built *on* a Journal.

## Journal
- **Definition:** An append-only, ordered log of events/changes used as the source of truth for
  durable state and replay/recovery.
- **Promises / when to use:** Durability + high write throughput + replayable recovery (event
  sourcing). Use when you need an ordered, immutable change log.
- **Pattern-DNA:** Write-Ahead Log, Event Sourcing, Append-only log, Memento.
- **Naming variants / cousins:** event journal (Akka Persistence), WAL (Postgres), commit log
  (Kafka), journaling filesystem, redo log.
- **Real-world exemplars:**
  - Akka event sourcing — https://doc.akka.io/libraries/akka-core/2.10/typed/persistence.html
  - Akka — building a journal backend — https://doc.akka.io/libraries/akka-core/current/persistence-journals.html
  - Akka AsyncWriteJournal.scala (source) — https://github.com/akka/akka-core/blob/v2.10.19/akka-persistence/src/main/scala/akka/persistence/journal/AsyncWriteJournal.scala
- **Maps to:** `d-03` #journal
- **Pitfalls / smells:** out-of-order writes per `persistenceId` → inconsistent state; concurrent
  same-id writers → duplicate sequence numbers/corruption; unbounded journal without Snapshots →
  slow recovery.

## Unit-of-Work
- **Definition:** An object that tracks all changes within a business transaction and commits
  them as one atomic batch (resolving ordering/concurrency), instead of many small writes.
- **Promises / when to use:** Batch writes, atomic commit, dependency ordering, concurrency
  handling. Use to coordinate persistence of an object graph within one transaction.
- **Pattern-DNA:** Unit of Work (PoEAA), Identity Map (companion), Repository (companion).
- **Naming variants / cousins:** SQLAlchemy Session, EF Core DbContext, NHibernate
  ISession/ITransaction, LINQ to SQL DataContext.
- **Real-world exemplars:**
  - Martin Fowler — Unit of Work (PoEAA) — https://martinfowler.com/eaaCatalog/unitOfWork.html
  - SQLAlchemy — ORM data manipulation (unit of work) — https://docs.sqlalchemy.org/en/21/tutorial/orm_data_manipulation.html
  - MSDN — Unit of Work & persistence ignorance — https://learn.microsoft.com/en-us/archive/msdn-magazine/2009/june/the-unit-of-work-pattern-and-persistence-ignorance
- **Maps to:** `d-03` #unit-of-work
- **Pitfalls / smells:** a UoW spanning too much work (lock contention/memory); sharing across
  threads; hidden auto-flushes surprising developers. Note: an ORM *Session* IS effectively a
  Unit-of-Work + Identity Map.

## Context
- **Definition:** A carrier of ambient/scoped information for a unit of work — but the SAME name
  denotes very different roles: UI state tree (React), request-scoped values + cancellation (Go),
  and the IoC container itself (Spring).
- **Promises / when to use:** Pass ambient data without threading it through every call; scope
  lifetime to a request/tree; propagate cancellation/deadlines. Use to avoid parameter-drilling
  or to carry cross-cutting scope.
- **Pattern-DNA:** Context Object (PoEAA), Ambient Context, Dependency Injection (Spring),
  Observer (React re-render on value change), Cancellation Token (Go).
- **Naming variants / cousins:** React Context, Go `context.Context`, Spring ApplicationContext,
  HttpContext, SecurityContext, ExecutionContext, `DbContext` (which is really a Unit-of-Work).
- **Real-world exemplars:**
  - React Context (legacy docs) — https://legacy.reactjs.org/docs/context.html
  - Go context vs React (AbortSignal analogy) — https://dev.to/supriya-kotturu/gos-context-isnt-reacts-context-think-abortsignal-1h2e
  - Spring Context vs ApplicationContext — https://medium.com/@ujjawalr/spring-context-vs-applicationcontext-what-most-developers-miss-3783cc179eba
- **Maps to:** `d-03` #context
- **Pitfalls / smells:** the MOST overloaded role name — always qualify *which* kind; stuffing
  non-request-scoped values into Go context; over-wide React Context causing re-render storms.

## Session
- **Definition:** A stateful, short-lived *conversation/scope* between an application and a
  resource, holding per-conversation state (identity map, first-level cache, pending changes)
  and bound to a transaction/thread.
- **Promises / when to use:** Track managed objects + changes within a conversation; caching +
  dirty-checking; transaction boundary. Use for ORM conversations, connected sessions, user
  (web) sessions.
- **Pattern-DNA:** Unit of Work + Identity Map (ORM session), Context Object, Session State (web).
- **Naming variants / cousins:** Hibernate Session / JPA EntityManager, SQLAlchemy Session, HTTP
  session, Spark session, DB session.
- **Real-world exemplars:**
  - Hibernate Session (Javadocs) — https://docs.hibernate.org/stable/orm/javadocs/org/hibernate/Session.html
  - Hibernate Interacting.adoc (source) — https://github.com/hibernate/hibernate-orm/blob/fdef0a39/documentation/src/main/asciidoc/introduction/Interacting.adoc
  - SQLAlchemy session_basics (source) — https://github.com/sqlalchemy/sqlalchemy/blob/d3a85fbd/doc/build/orm/session_basics.rst
- **Maps to:** `d-03` #session
- **Pitfalls / smells:** sharing a session across threads/transactions → corruption; long-lived
  session holding entities (memory); conflating a *web session* with an *ORM session*.

## Registry
- **Definition:** A central, named catalog/index of artifacts or services that clients publish
  to and resolve/pull from, keyed by a naming convention.
- **Promises / when to use:** Central discovery + distribution of artifacts (images, packages)
  or service endpoints. Use when many producers/consumers must find named things.
- **Pattern-DNA:** Registry (PoEAA), Service Locator, Facade over storage, Repository-adjacent.
- **Naming variants / cousins:** container/OCI registry (Docker/`distribution`), package
  registry (npm, Cargo, Maven, Gitea), service registry (Eureka/Consul), schema registry.
- **Real-world exemplars:**
  - Gitea Container Registry — https://docs.gitea.com/usage/packages/container
  - Gitea Package Registry (overview) — https://docs.gitea.com/usage/packages/overview
  - OCI Distribution Spec — https://github.com/opencontainers/distribution-spec/blob/main/spec.md
  - distribution/distribution (OSS registry) — https://github.com/distribution/distribution
- **Maps to:** `d-03` #registry
- **Pitfalls / smells:** conflating Registry (publish/pull artifacts) with Catalog
  (discovery/governance metadata) or Repository; a global mutable in-process "registry" acting
  as a hidden singleton that couples everything to it.

## Catalog
- **Definition:** A centralized index of data assets + their metadata (schema, lineage,
  ownership, access policy) that powers discovery, governance, and search — *not* the data itself.
- **Promises / when to use:** Discover/govern data across many stores; centralized access control
  + lineage; federation over external metastores. Use for data governance/metadata.
- **Pattern-DNA:** Registry/Catalog, Metadata repository, Facade/Federation, Proxy (a "foreign
  catalog" mirrors an external system).
- **Naming variants / cousins:** Unity Catalog, AWS Glue Data Catalog, Apache Atlas, Hive
  metastore, product/service catalog.
- **Real-world exemplars:**
  - Databricks: catalog federation — https://docs.databricks.com/aws/en/query-federation/catalog-federation
  - Databricks: Hive metastore federation — https://docs.databricks.com/aws/en/query-federation/hms-federation-concepts
  - AWS Glue Data Catalog federation (AWS blog) — https://aws.amazon.com/blogs/big-data/access-databricks-unity-catalog-data-using-catalog-federation-in-the-aws-glue-data-catalog/
- **Maps to:** `d-03` #catalog
- **Pitfalls / smells:** catalog drift (metadata out of sync with source); confusing a Catalog
  (metadata/governance) with a Registry (artifact store) or a Store (holds the data).

## Snapshot
- **Definition:** A captured point-in-time copy of state used to (a) shortcut expensive
  reconstruction, or (b) detect drift from a known-good baseline.
- **Promises / when to use:** Speed up rehydration (event sourcing/actors), enable point-in-time
  recovery (VM/DB), or regression-detect serialized/UI output. Use as a disposable checkpoint or
  baseline.
- **Pattern-DNA:** Memento, Checkpoint, Cache (a snapshot is a cache of derived state),
  Prototype (a copy of state).
- **Naming variants / cousins:** event-sourcing/actor snapshot, VM/DB snapshot, filesystem
  snapshot, Jest snapshot test, golden file.
- **Real-world exemplars:**
  - eventsourcing: snapshotting — https://eventsourcing.readthedocs.io/en/v5.0.0/topics/snapshotting.html
  - Event sourcing snapshots (KloudVin) — https://kloudvin.com/article/event-sourcing-aggregate-design-snapshots-projections/
  - Jest snapshot testing — https://jestjs.io/docs/30.0/snapshot-testing
- **Maps to:** `d-03` #snapshot
- **Pitfalls / smells:** treating a stale snapshot as the source of truth → silent corruption;
  not versioning the snapshot schema; snapshots that can't be safely deleted + rebuilt from the
  log (a snapshot must be disposable).

---

## Cross-cutting notes for catalog authors
- **Execution family boundaries (d-01):** *Engine* executes a definition · *Workflow* is the
  definition+state · *Orchestrator* directs services (command/control) · *Coordinator* reaches
  consensus/assignment · *Scheduler* decides when/where · *Executor* performs the run · *Runner*
  is the polling agent that hands work to an executor · *Dispatcher* routes messages · *Pipeline*
  is an ordered stage sequence · *Saga* is a compensating multi-service transaction. These
  frequently co-occur (e.g. Airflow = scheduler + executor + orchestrator over workflows/DAGs;
  Temporal self-tags as both workflow-engine and orchestrator).
- **Data/State family boundaries (d-03):** *Repository* abstracts persistence of an aggregate ·
  *Store* holds app/UI state (single source of truth) · *Cache* holds transient copies ·
  *Pool* holds reusable resources · *Ledger* = immutable double-entry record · *Journal* =
  append-only event log · *Unit-of-Work* batches a transaction's changes · *Session* = a
  stateful conversation (often = UoW+Identity Map) · *Context* = ambient/scoped carrier (highly
  overloaded) · *Registry* = artifact/service index (publish/pull) · *Catalog* = metadata/
  governance index over assets · *Snapshot* = point-in-time checkpoint/baseline.
- **Notable naming-variant discoveries:** "Context" is the most overloaded role name (UI state
  vs cancellation vs IoC container). "Executor" appears in both clusters' vocabularies (Java
  ExecutorService AND GitLab's job "executor"). Ledger↔Journal↔Snapshot form an event-sourcing
  triad (append-only log + checkpoint). Registry↔Catalog↔Repository are routinely conflated.
- See `raw/coverage/r1-coverage.md` for the full 87-source provenance table + per-hub tally, and
  `raw/docs/` / `raw/hubs/` for the saved raw extracts (all prefixed `r1-`).
