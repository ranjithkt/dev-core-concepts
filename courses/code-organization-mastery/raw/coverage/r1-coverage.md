# R1 Coverage & Provenance — Execution/Orchestration (d-01) + Data/State (d-03)

Research agent: `research-r1` · Captured: 2026-07-17 (ET) · Method: WebSearch/WebFetch
(delegate-to-code), extracts saved under `raw/docs/` and `raw/hubs/`.

Hub classification rule = by URL host: `github.com`→github, `gitlab.com`/`docs.gitlab.com`→gitlab,
`support.atlassian.com/bitbucket-cloud`/`bitbucket.org`→bitbucket, `docs.gitea.com`/`gitea.com`→gitea,
`codeberg.org`/`docs.codeberg.org`→codeberg, everything else (framework/library/vendor doc sites,
tech blogs, Q&A) → docs. NOTE: many framework docs happen to be *hosted* on github.com (e.g. Tekton,
Argo, Caffeine wiki); these are counted as `github` by host but are genuinely framework documentation.

## Provenance table

| # | Concept | Source | URL | Hub | Evidence (one line) |
|---|---------|--------|-----|-----|---------------------|
| 1 | Engine | Camunda Process Engine architecture | https://github.com/camunda/camunda-docs-manual/blob/7.23/content/introduction/architecture.md | github | "BPMN 2.0 Core Engine ... a lightweight execution engine for graph structures (PVM)" |
| 2 | Engine | Temporal durable execution | https://github.com/temporalio/temporal/ | github | "The Temporal server executes units of application logic called Workflows"; topics incl. workflow-engine, orchestrator |
| 3 | Engine | easy-rules (rules engine) | https://github.com/j-easy/easy-rules | github | Java rules engine "based on the concept of rules, facts, and inference" |
| 4 | Engine | awesome-workflow-engines (curated list) | https://github.com/meirwah/awesome-workflow-engines | github | Curated list of "workflow engine" projects (Camunda, Temporal, Zeebe…) |
| 5 | Pipeline | scikit-learn Pipeline | https://scikit-learn.org/stable/modules/compose.html | docs | "Pipeline can be used to chain multiple estimators into one ... a fixed sequence of steps" |
| 6 | Pipeline | GStreamer Pipeline (Rust) | https://gstreamer.freedesktop.org/documentation/rust/stable/latest/docs/gstreamer/struct.Pipeline.html | docs | "A Pipeline is a special Bin used as the toplevel container for the filter graph" |
| 7 | Pipeline | Tekton Pipelines | https://github.com/tektoncd/pipeline/blob/main/docs/pipelines.md | github | "A Pipeline is a collection of Tasks ... arrange in a specific order of execution ... DAG" |
| 8 | Pipeline | Bitbucket Pipelines (get started) | https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/ | bitbucket | "A pipeline is defined using a YAML file called bitbucket-pipelines.yml" |
| 9 | Pipeline | Bitbucket Pipelines step options | https://support.atlassian.com/bitbucket-cloud/docs/step-options/ | bitbucket | "The step option is used to define a build execution unit. Steps are executed in the order that they appear" |
| 10 | Pipeline | Bitbucket Pipelines stage options | https://support.atlassian.com/bitbucket-cloud/docs/stage-options/ | bitbucket | "Stages allow you to group pipeline steps with shared properties" |
| 11 | Orchestrator | Netflix Conductor (OSS) | https://github.com/conductor-oss/conductor | github | "durable workflow engine built at Netflix for orchestrating microservices ... Orchestration is separated from logic" |
| 12 | Orchestrator | Netflix TechBlog: Conductor | https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40 | docs | "microservices orchestrator ... At the heart of the engine is a state machine service aka Decider" |
| 13 | Orchestrator | Konductor (Conductor on K8s) | https://github.com/project-konductor/konductor | github | "orchestrate workflows that span across microservices" |
| 14 | Coordinator | Kafka TransactionCoordinator | https://github.com/apache/kafka/blob/trunk/core/src/main/scala/kafka/coordinator/transaction/TransactionCoordinator.scala | github | "Transaction coordinator handles message transactions sent by producers ... responsible for a set of producers" |
| 15 | Coordinator | Kafka GroupCoordinator | https://github.com/apache/kafka/blob/7ca299b8c0f2f3256c40b694078e422350c20d19/core/src/main/scala/kafka/coordinator/group/GroupCoordinator.scala | github | "GroupCoordinator handles general group membership and offset management" |
| 16 | Coordinator | Kafka internals (japila book) | https://books.japila.pl/kafka-internals/transactions/TransactionCoordinator/ | docs | "TransactionCoordinator runs on every Kafka broker" |
| 17 | Scheduler | Quartz JDBC clustering | https://www.quartz-scheduler.org/documentation/quartz-2.4.x/configuration/ConfigJDBCJobStoreClustering.html | docs | "Quartz's clustering features bring both high availability and scalability to your scheduler" |
| 18 | Scheduler | Spring Boot Quartz Scheduler | https://docs.spring.io/spring-boot/reference/io/quartz.html | docs | "If Quartz is available, a Scheduler is auto-configured (through the SchedulerFactoryBean abstraction)" |
| 19 | Scheduler | Clustered scheduling (Devops Monk) | https://blog.devops-monk.com/tutorials/spring-batch/scheduling-batch-jobs/ | docs | "only one node fires each trigger — Quartz uses row-level locking" (Quartz vs @Scheduled vs K8s CronJob) |
| 20 | Dispatcher | Symfony EventDispatcher component | https://symfony.com/doc/current/components/event_dispatcher.html | docs | "The dispatcher is the central object ... maintains a registry of listeners ... implements Mediator and Observer" |
| 21 | Dispatcher | Symfony events & listeners | https://symfony.com/doc/current/event_dispatcher.html | docs | dispatch() "notifies all listeners of the given event"; priority-ordered listeners/subscribers |
| 22 | Dispatcher | Redux dispatch (glossary) | https://redux.js.org/understanding/thinking-in-redux/glossary | docs | "A dispatching function ... dispatch one or more actions to the store"; base dispatch sends action to reducer |
| 23 | Runner | GitLab Runner | https://docs.gitlab.com/runner/ | gitlab | "GitLab Runner is an application that works with GitLab CI/CD to run jobs in a pipeline" |
| 24 | Runner | GitLab Runner executors | https://docs.gitlab.com/runner/executors/ | gitlab | "GitLab Runner implements different executors ... run your builds in different environments" |
| 25 | Runner | GitLab CI/CD architecture (Medium) | https://medium.com/@sydasif78/understanding-gitlab-ci-cd-architecture-be5d4d9155da | docs | "GitLab Runners — The agents responsible for executing the pipeline jobs as instructed by the server" |
| 26 | Runner | Forgejo Actions (Codeberg docs) | https://docs.codeberg.org/ci/actions/ | codeberg | "connect your own Runner to Codeberg. CI jobs will run on your machine ... wait for jobs to run" |
| 27 | Runner | forgejo-hetzner-runner (Codeberg repo) | https://codeberg.org/pierreprinetti/forgejo-hetzner-runner | codeberg | "Deploy Forgejo Actions runners on Hetzner infrastructure ... register a runner" |
| 28 | Runner | deploy2nekoweb (Codeberg repo) | https://codeberg.org/nico-the-tall/deploy2nekoweb | codeberg | Forgejo workflow `.forgejo/workflows/deploy.yml` with `runs-on: forgejo-runner-local` |
| 29 | Runner | delightful-forgejo (Codeberg repo) | https://codeberg.org/forgejo-contrib/delightful-forgejo | codeberg | Lists "Forgejo Runner - supports LXC & Docker & shell" and runner deployment tools |
| 30 | Executor | Java ExecutorService (JDK 26) | https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ExecutorService.html | docs | "An Executor that provides methods to manage termination and ... produce a Future for tracking ... tasks" |
| 31 | Executor | Java ExecutorService (SE 8) | https://docs.oracle.com/javase/8/docs/api/java/util/concurrent/ExecutorService.html | docs | "Upon termination, an executor has no tasks actively executing ... no new tasks can be submitted" |
| 32 | Executor | Tokio async executor (Medium) | https://medium.com/@OlegKubrakov/practical-guide-to-async-rust-and-tokio-99e818c11965 | docs | "Tokio ... provides an executor for asynchronous tasks ... work stealing thread pool" |
| 33 | Executor | GitLab Runner advanced config (executors) | https://docs.gitlab.com/runner/configuration/advanced-configuration/ | gitlab | executor = "The environment or command processor on the host operating system that the runner uses to run a CI/CD job" |
| 34 | Workflow | Argo Workflows (repo) | https://github.com/argoproj/argo-workflows | github | "container-native workflow engine for orchestrating parallel jobs on Kubernetes ... DAG" |
| 35 | Workflow | Argo Workflows Core Concepts | https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/ | docs | "The Workflow ... (1) defines the workflow to be executed. (2) stores the state of the workflow" |
| 36 | Workflow | Argo Workflows site | https://argoproj.github.io/workflows/ | docs | "Kubernetes-native workflow engine supporting DAG and step-based workflows" |
| 37 | Workflow | Submit Argo Workflows from GitHub (Marketplace) | https://github.com/marketplace/actions/submit-argo-workflows-from-github | github | GitHub Actions step submits a `workflow_yaml_path` to Argo — "workflow" as YAML definition |
| 38 | Saga | microservices.io: Saga | https://microservices.io/patterns/data/saga.html | docs | "A saga is a sequence of local transactions ... compensating transactions that undo ... preceding local transactions" |
| 39 | Saga | Azure Architecture Center: Saga | https://learn.microsoft.com/en-us/azure/architecture/patterns/saga | docs | "coordinating a sequence of local transactions ... If a step fails, ... compensating transactions" |
| 40 | Saga | Saga w/ MassTransit & Temporal (anhtu.dev) | https://anhtu.dev/saga-pattern-distributed-transactions-microservices-1125 | docs | "a Saga Orchestrator (a.k.a. Saga Manager) drives the entire flow ... MassTransit ships a Saga State Machine" |
| 41 | Repository | Spring Data Commons — Core concepts | https://docs.spring.io/spring-data/commons/reference/repositories/core-concepts.html | docs | "The central interface in the Spring Data repository abstraction is Repository ... CRUD methods" |
| 42 | Repository | Spring Data Commons — Definition | https://docs.spring.io/spring-data/commons/reference/repositories/definition.html | docs | "define a domain class-specific repository interface. The interface must extend Repository" |
| 43 | Repository | EF Core persistence (Microsoft Learn) | https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-implementation-entity-framework-core | docs | "a repository is simply a class with data persistence code coordinated by a unit of work (DBContext)" |
| 44 | Repository | How Spring Data repos are implemented (SO) | https://stackoverflow.com/questions/38509882/how-are-spring-data-repositories-actually-implemented | docs | JDK proxy + MethodInterceptor routes into SimpleJpaRepository base class |
| 45 | Store | Redux getting started | https://redux.js.org/introduction/getting-started | docs | "The whole global state of your app is stored in an object tree inside a single store" |
| 46 | Store | Redux three principles | https://redux.js.org/understanding/thinking-in-redux/three-principles | docs | "Single source of truth — The global state ... is stored in an object tree within a single store" |
| 47 | Store | Vuex / Pinia | https://vuex.vuejs.org/ | docs | "Vuex ... serves as a centralized store for all the components ... state can only be mutated in a predictable fashion" |
| 48 | Cache | Caffeine — Eviction (wiki) | https://github.com/ben-manes/caffeine/wiki/Eviction | github | "Caffeine provides three types of eviction: size-based, time-based, and reference-based" |
| 49 | Cache | Caffeine — Efficiency (wiki) | https://github.com/ben-manes/caffeine/wiki/Efficiency | github | "Caffeine uses the Window TinyLfu policy due to its high hit rate and low memory footprint" |
| 50 | Cache | Redis vs Caffeine vs Ehcache (Stackademic) | https://blog.stackademic.com/redis-vs-caffeine-vs-ehcache-which-spring-boot-cache-should-you-actually-use-0d2dadfbb58b | docs | Local vs distributed caching patterns; two-level Caffeine-in-front-of-Redis |
| 51 | Cache | Cache — Redis/EhCache/Caffeine (Medium) | https://gosunaina.medium.com/cache-redis-ehcache-or-caffeine-45b383ae85ee | docs | "A cache ... collects temporary data ... A cache hit ... a cache miss"; Ehcache is Hibernate's default |
| 52 | Pool | HikariCP (repo) | https://github.com/brettwooldridge/HikariCP | github | "a 'zero-overhead' production ready JDBC connection pool"; maximumPoolSize / minimumIdle knobs |
| 53 | Pool | HikariCP core architecture (DeepWiki) | https://deepwiki.com/brettwooldridge/HikariCP/2-core-architecture | docs | "ConcurrentBag ... three-tier storage strategy (thread-local cache, shared list, handoff queue)" |
| 54 | Pool | HikariCP config deep dive | https://www.database-connection-pooling.com/pool-architecture-algorithm-fundamentals/hikaricp-configuration-deep-dive/ | docs | "replaces traditional BlockingQueue ... with a lock-free ConcurrentBag ... ThreadLocal fast-path" |
| 55 | Pool | Baeldung: Intro to HikariCP | https://www.baeldung.com/hikaricp | docs | Introduction to HikariCP JDBC connection pool |
| 56 | Ledger | TigerBeetle (single-page docs) | https://docs.tigerbeetle.com/single-page/ | docs | "a database for financial accounting ... double-entry bookkeeping ... enforces append-only immutability" |
| 57 | Ledger | TigerBeetle debit/credit schema | https://docs.tigerbeetle.com/concepts/debit-credit/ | docs | "each asset or type of value ... is tracked on a separate ledger ... transfer history is immutable" |
| 58 | Ledger | Amazon QLDB overview | https://docs.aws.amazon.com/qldb/latest/developerguide/what-is.overview.html | docs | "the journal is the core of the database ... immutable, append-only ... materializing ... ledger data" |
| 59 | Ledger | What is a ledger database (glossary) | https://www.opendue.com/glossary/ledger-database | docs | "purpose-built to store financial transaction records with immutability, double-entry ... audit trail" |
| 60 | Journal | Akka event sourcing | https://doc.akka.io/libraries/akka-core/2.10/typed/persistence.html | docs | "events are persisted by appending to storage (nothing is ever mutated) ... recovered by replaying the stored events" |
| 61 | Journal | Akka: building a journal backend | https://doc.akka.io/libraries/akka-core/current/persistence-journals.html | docs | "A journal plugin extends AsyncWriteJournal ... persist events in-order for a given persistenceId" |
| 62 | Journal | Akka AsyncWriteJournal.scala (source) | https://github.com/akka/akka-core/blob/v2.10.19/akka-persistence/src/main/scala/akka/persistence/journal/AsyncWriteJournal.scala | github | "asynchronously writes a batch of persistent messages to the journal ... all or none must be stored" |
| 63 | Journal | Akka Persistence Cassandra journal | https://doc.akka.io/libraries/akka-persistence-cassandra/current/journal.html | docs | "uses Cassandra in a pure log-oriented way ... an idealized journal is append-only: events are never deleted" |
| 64 | Unit-of-Work | Martin Fowler — Unit of Work (PoEAA) | https://martinfowler.com/eaaCatalog/unitOfWork.html | docs | "Maintains a list of objects affected by a business transaction and coordinates the writing out of changes" |
| 65 | Unit-of-Work | SQLAlchemy ORM data manipulation | https://docs.sqlalchemy.org/en/21/tutorial/orm_data_manipulation.html | docs | "The overall process used by the Session to persist objects is known as the unit of work pattern" |
| 66 | Unit-of-Work | MSDN: UoW & persistence ignorance | https://learn.microsoft.com/en-us/archive/msdn-magazine/2009/june/the-unit-of-work-pattern-and-persistence-ignorance | docs | "ITransaction in NHibernate, DataContext in LINQ to SQL, ObjectContext in EF are all examples of a Unit of Work" |
| 67 | Unit-of-Work | SQLAlchemy Session API | https://docs.sqlalchemy.org/en/21/orm/session_api.html | docs | Session "Writes out all pending object creations, deletions and modifications ... ordered by the ... unit of work dependency solver" |
| 68 | Context | React Context (legacy docs) | https://legacy.reactjs.org/docs/context.html | docs | "read the current context value from the closest matching Provider above it in the tree" |
| 69 | Context | React Context API (freeCodeCamp) | https://www.freecodecamp.org/news/react-context-api-explained-with-examples/ | docs | "createContext() ... a Provider and a Consumer ... share ... across components" |
| 70 | Context | Go context vs React (dev.to) | https://dev.to/supriya-kotturu/gos-context-isnt-reacts-context-think-abortsignal-1h2e | docs | "Go's context ... carries request-scoped values ... and propagates cancellation signals across goroutines" |
| 71 | Context | Spring Context vs ApplicationContext (Medium) | https://medium.com/@ujjawalr/spring-context-vs-applicationcontext-what-most-developers-miss-3783cc179eba | docs | "ApplicationContext ... the Spring IoC container ... Loads bean definitions ... dependency injection ... lifecycle" |
| 72 | Session | Hibernate Session (Javadocs) | https://docs.hibernate.org/stable/orm/javadocs/org/hibernate/Session.html | docs | "Represents the notion of a persistence context, a set of managed entity instances associated with a logical transaction" |
| 73 | Session | Hibernate Interacting.adoc (source) | https://github.com/hibernate/hibernate-orm/blob/fdef0a39/documentation/src/main/asciidoc/introduction/Interacting.adoc | github | "A persistence context ... must not be shared between multiple threads or between concurrent transactions" |
| 74 | Session | SQLAlchemy session_basics (source) | https://github.com/sqlalchemy/sqlalchemy/blob/d3a85fbd/doc/build/orm/session_basics.rst | github | "the Session ... represents a 'holding zone' for all the objects ... inside ... the identity map" |
| 75 | Session | JPA/Hibernate Persistence Context (Baeldung) | https://www.baeldung.com/jpa-hibernate-persistence-context | docs | "persistence context is the first-level cache ... sits between our application and persistent storage" |
| 76 | Registry | Gitea Container Registry | https://docs.gitea.com/usage/packages/container | gitea | "The container registry follows the OCI specs ... Images must follow ... {registry}/{owner}/{image}" |
| 77 | Registry | Gitea Package Registry overview | https://docs.gitea.com/usage/packages/overview | gitea | "the Package Registry can be used as a public or private registry for common package managers" (Cargo, npm, Maven, PyPI…) |
| 78 | Catalog | Databricks: catalog federation | https://docs.databricks.com/aws/en/query-federation/catalog-federation | docs | "Unity Catalog crawls the external catalog to populate a foreign catalog ... centralized access controls, lineage, search" |
| 79 | Catalog | Databricks: Hive metastore federation | https://docs.databricks.com/aws/en/query-federation/hms-federation-concepts | docs | "enables Unity Catalog to govern tables that are stored in a Hive metastore ... AWS Glue ... foreign catalog" |
| 80 | Catalog | Databricks Unity Catalog connections | https://docs.databricks.com/aws/en/connect/uc-connections | docs | "A connection is a securable object in Unity Catalog that stores the endpoint and credentials ... external system" |
| 81 | Catalog | AWS Glue Data Catalog federation (AWS blog) | https://aws.amazon.com/blogs/big-data/access-databricks-unity-catalog-data-using-catalog-federation-in-the-aws-glue-data-catalog/ | docs | "The federated catalog created in AWS Glue mirrors the catalog objects in Databricks Unity Catalog" |
| 82 | Snapshot | eventsourcing: snapshotting | https://eventsourcing.readthedocs.io/en/v5.0.0/topics/snapshotting.html | docs | "Snapshots provide a fast path for obtaining the state ... that skips replaying some or all of the ... events" |
| 83 | Snapshot | Event sourcing snapshots (KloudVin) | https://kloudvin.com/article/event-sourcing-aggregate-design-snapshots-projections/ | docs | "Snapshots are a cache, never the source of truth ... must be able to delete every snapshot and rebuild from events" |
| 84 | Snapshot | actor-ts snapshots | https://actor-ts.dev/persistence/snapshots/ | docs | "Snapshots are a periodic dump of the current state — on recovery, load the latest snapshot and only replay events after it" |
| 85 | Snapshot | Jest snapshot testing | https://jestjs.io/docs/30.0/snapshot-testing | docs | "renders a UI component, takes a snapshot, then compares it to a reference snapshot ... fail if ... do not match" |
| 86 | Registry | OCI Distribution Spec | https://github.com/opencontainers/distribution-spec/blob/main/spec.md | github | "Registry: a service that handles the required APIs ... Push/Pull of Blobs and Manifests" (based on Docker Registry HTTP API V2) |
| 87 | Registry | distribution/distribution (OSS registry) | https://github.com/distribution/distribution | github | "Open Source Registry implementation for storing and distributing container images ... core library for Docker Hub, GitHub/GitLab Container Registry, Harbor" |

## Per-hub tally (computed by venv python parsing this table)

Computed by `/root/.local/venvs/cursor-mcp/bin/python` reading this file's provenance table
(dedup by URL; every URL maps to exactly one hub):

```
### Source rows (concept x source pairings): 87
### Distinct sources (dedup by URL): 87

Per-hub tally (distinct URLs | table rows):
- github   :  19 distinct |  19 rows
- gitlab   :   3 distinct |   3 rows
- bitbucket:   3 distinct |   3 rows
- gitea    :   2 distinct |   2 rows
- codeberg :   4 distinct |   4 rows
- docs     :  56 distinct |  56 rows
- TOTAL    :  87 distinct |  87 rows

Hubs represented: bitbucket, codeberg, docs, gitea, github, gitlab (6 buckets)

Per-concept source rows (all 22 concepts > 0):
Engine 4 | Pipeline 6 | Orchestrator 3 | Coordinator 3 | Scheduler 3 | Dispatcher 3 |
Runner 7 | Executor 4 | Workflow 4 | Saga 3 | Repository 4 | Store 3 | Cache 4 | Pool 4 |
Ledger 4 | Journal 4 | Unit-of-Work 4 | Context 4 | Session 4 | Registry 4 | Catalog 4 | Snapshot 4

Concepts covered: 22 / 22
```

**Totals:** 87 distinct real-world sources (> the ~50 target), spanning all FIVE repo hubs
(GitHub, GitLab, Bitbucket, Gitea, Codeberg) PLUS framework/library docs. Note: several
`github`-hosted sources are genuinely framework documentation (Tekton, Argo, Caffeine wiki,
Akka/Hibernate/SQLAlchemy source docs), so real "framework-docs" evidence is broader than the
56 `docs` rows alone.

## Honest gap notes
- **GitHub & framework docs dominate**, as expected. The `docs` bucket is largest because most
  authoritative descriptions of these role names live in framework/vendor documentation, not repo hubs.
- **GitLab**: solid coverage via GitLab's own product docs (Runner, executors, pipeline). Did not find
  distinct third-party `gitlab.com`-hosted repos for these concepts within the time budget; GitLab's
  own products are the strongest GitLab-hub evidence.
- **Bitbucket**: coverage is limited to Atlassian's own Bitbucket Pipelines docs (the Pipeline concept).
  Bitbucket Cloud does not expose public repo browsing the way GitHub does, so hub-native repo
  exemplars for other concepts were not collected. Honest gap: Bitbucket only evidences Pipeline here.
- **Gitea**: covered via Gitea's official docs (Package/Container Registry = the Registry concept).
  Gitea's own product embodies Registry + Actions/Runner; other concepts not separately sourced on Gitea.
- **Codeberg**: good coverage for Runner/Workflow/Actions via docs.codeberg.org + real codeberg.org
  repos (Forgejo runners). Codeberg runs Forgejo (a Gitea fork), so Gitea/Forgejo/Codeberg share lingo.
  Other concepts (e.g. Ledger, Saga) were not found as Codeberg-native exemplars.
- Concepts that are primarily **patterns/whitepapers** (Saga, Unit-of-Work, Ledger, Journal, Snapshot)
  are best evidenced by framework docs / canonical pattern catalogs (Fowler, microservices.io, Akka,
  TigerBeetle, event-sourcing libs) rather than repo-hub pages — this is expected and honest.
- All URLs were surfaced by real WebSearch results and/or fetched pages; none fabricated. Where a hub
  was sparse for a concept, the concept was still evidenced on other hubs/docs rather than inventing a
  source.
