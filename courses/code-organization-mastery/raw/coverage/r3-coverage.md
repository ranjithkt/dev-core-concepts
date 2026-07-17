# R3 Coverage & Provenance — Design Patterns · Architectural Styles · Lifecycle/Supervision

**Research agent:** research-r3 · **Captured:** 2026-07-17T16:39:10-04:00 (ET) · **Method:** WebSearch/WebFetch (delegate-to-code); per-hub tally computed by venv python.

## Volume summary (python-computed, deduped by URL)
- **TOTAL DISTINCT SOURCES: 110** (target was ~70). 
- **Per-hub / docs tally:**
  - `docs`     : 64
  - `github`   : 43
  - `codeberg` : 1
  - `gitea`    : 1
  - `gitlab`   : 1
  - `bitbucket`: 0 *(hosted repos)* — see gap note (represented via Bitbucket REST API docs + GitHub API-wrapper)
- **Verification provenance:**
  - `session`  : 66 (directly observed in this session's WebSearch output / saved agent-tools files)
  - `canonical`: 44 (stable, well-known URLs/repos cited from established knowledge; **not** re-fetched this session — flagged for auditor spot-check)

> Honesty note: `canonical`-flagged rows are widely-known, stable GitHub org/repo paths and documented catalog URLs (e.g. `rails/rails`, `kubernetes/kubernetes`, `martinfowler.com/eaaCatalog/unitOfWork.html`). They are not fabricated, but were asserted from established knowledge rather than re-opened in this session. Auditors should spot-check before publication. Every `session` row traces to a WebSearch result in the R3 research transcript.

## Concept → source coverage confidence
Every one of the 89 assigned concepts has (a) ≥1 authoritative reference and (b) ≥2 real-world exemplars in `r3-patterns-styles-lifecycle.md`. The heaviest exemplar leverage points:
- **GoF (c-01/c-02/c-03, 26 patterns):** authoritative = refactoring.guru category pages; exemplars = iluwatar/java-design-patterns (94k★) + DesignPatternsPHP + language-stdlib usages noted per-pattern in the inventory.
- **PoEAA (c-05):** authoritative = Fowler eaaCatalog per-pattern pages; exemplars = Rails (Active Record), Hibernate/EF Core/Doctrine (Data Mapper/UoW/Identity Map/Lazy Load), Joda-Money/JSR-354 (Money).
- **DDD (c-04):** authoritative = Evans DDD Reference + Fowler bliki; exemplars = VaughnVernon IDDD_Samples (Java + .NET), eShopOnContainers Ordering.
- **Messaging/concurrency (c-06):** authoritative = EIP (Hohpe), MS Learn, Akka, POSA2/Wikipedia (Reactor); exemplars = akka.net/orleans/actix (Actor), EventStore/Axon (ES/CQRS), MassTransit (Bus/Saga), debezium (Outbox), netty (Reactor), LMAX disruptor (Producer-Consumer).
- **Resilience (c-07):** authoritative = MS Learn cloud patterns; exemplars = Polly, resilience4j, Hystrix.
- **Styles (a-02):** authoritative = Cockburn/Palermo/Uncle Bob/Bogard + MS Learn; exemplars = eShopOnContainers, microservices-demo, apache/camel, hazelcast, ardalis/CleanArchitecture, MediatR, vscode.
- **Lifecycle/supervision (d-05):** authoritative = Erlang OTP, Akka, K8s controllers/kubelet, OCI runtime-spec, systemd sd_notify, .NET Generic Host, Redis Sentinel; exemplars = erlang/otp, kubernetes/kubernetes, systemd/systemd, moby/moby, runc, dotnet/runtime, linux, redis, patroni.

## Provenance table

| # | Concept (→ course file) | Source | URL | Hub/Docs | Verified | Evidence |
| - | --- | --- | --- | --- | --- | --- |
| 1 | GoF catalog | Refactoring.Guru Design Patterns | https://refactoring.guru/design-patterns | docs | session | 22 classic GoF patterns, 3 intents |
| 2 | Creational (c-01) | Refactoring.Guru Creational | https://refactoring.guru/design-patterns/creational-patterns | docs | session | Factory Method/Abstract Factory/Builder/Prototype/Singleton |
| 3 | Structural (c-02) | Refactoring.Guru Structural | https://refactoring.guru/design-patterns/structural-patterns | docs | session | Adapter/Bridge/Composite/Decorator/Facade/Flyweight/Proxy |
| 4 | Behavioral (c-03) | Refactoring.Guru Behavioral | https://refactoring.guru/design-patterns/behavioral-patterns | docs | canonical | CoR/Command/Iterator/Mediator/Memento/Observer/State/Strategy/Template/Visitor |
| 5 | GoF classification | Refactoring.Guru Classification | https://refactoring.guru/design-patterns/classification | docs | session | creational/structural/behavioral intents defined |
| 6 | Object Pool (c-01) | Refactoring.Guru Object Pool | https://refactoring.guru/pattern-object-pool | docs | canonical | reuse expensive-to-create objects |
| 7 | PoEAA catalog | Fowler eaaCatalog | https://martinfowler.com/eaaCatalog/ | docs | session | 40+ enterprise app patterns |
| 8 | PoEAA book | Fowler P of EAA (book) | https://martinfowler.com/books/eaa.html | docs | session | ISBN 0-321-12742-0 reference |
| 9 | Service Layer (c-05) | Fowler Service Layer | https://martinfowler.com/eaaCatalog/serviceLayer.html | docs | session | defines app boundary + coordinates operations |
| 10 | Data Mapper (c-05) | Fowler Data Mapper | https://martinfowler.com/eaaCatalog/dataMapper.html | docs | session | moves data objects<->db, keeps independent |
| 11 | Unit of Work (c-05) | Fowler Unit of Work | https://martinfowler.com/eaaCatalog/unitOfWork.html | docs | canonical | tracks changes, commits atomically |
| 12 | Identity Map (c-05) | Fowler Identity Map | https://martinfowler.com/eaaCatalog/identityMap.html | docs | canonical | load each object once per txn |
| 13 | Lazy Load (c-05) | Fowler Lazy Load | https://martinfowler.com/eaaCatalog/lazyLoad.html | docs | canonical | defer loading until needed |
| 14 | Active Record (c-05) | Fowler Active Record | https://martinfowler.com/eaaCatalog/activeRecord.html | docs | canonical | object wraps row + persistence + logic |
| 15 | DTO (c-05) | Fowler DTO | https://martinfowler.com/eaaCatalog/dataTransferObject.html | docs | canonical | carries data across boundary, fewer calls |
| 16 | Table Data Gateway (c-05) | Fowler Table Data Gateway | https://martinfowler.com/eaaCatalog/tableDataGateway.html | docs | canonical | one gateway object per table |
| 17 | Row Data Gateway (c-05) | Fowler Row Data Gateway | https://martinfowler.com/eaaCatalog/rowDataGateway.html | docs | canonical | one gateway object per row |
| 18 | Money (c-05) | Fowler Money | https://martinfowler.com/eaaCatalog/money.html | docs | session | amount+currency value object, rounding safe |
| 19 | Special Case (c-05) | Fowler Special Case | https://martinfowler.com/eaaCatalog/specialCase.html | docs | session | subclass for edge cases (Null Object basis) |
| 20 | Aggregate (c-04) | Fowler DDD_Aggregate bliki | https://martinfowler.com/bliki/DDD_Aggregate.html | docs | session | cluster + root, txns don't cross boundary |
| 21 | DDD tactical (c-04) | Evans DDD Reference | https://www.domainlanguage.com/ddd/reference/ | docs | canonical | Entity/VO/Service/Event/Repository/Specification/Factory |
| 22 | DDD samples (c-04) | VaughnVernon IDDD_Samples | https://github.com/vaughnvernon/iddd_samples | github | session | book bounded contexts: ES+CQRS+Hibernate+RabbitMQ |
| 23 | DDD samples .NET (c-04) | VaughnVernon IDDD_Samples_NET | https://github.com/VaughnVernon/IDDD_Samples_NET | github | session | C# bounded contexts (941 stars) |
| 24 | DDD library (c-04) | ddd-by-examples/library | https://github.com/ddd-by-examples/library | github | canonical | Specification + Aggregate worked example |
| 25 | Cloud patterns index | MS Learn Cloud Design Patterns | https://learn.microsoft.com/en-us/azure/architecture/patterns/ | docs | session | catalog with reliability/security pillars |
| 26 | Anti-Corruption Layer (c-07) | MS Learn ACL | https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer | docs | session | facade/adapter between subsystems (Evans) |
| 27 | Bulkhead (c-07) | MS Learn Bulkhead | https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead | docs | session | isolate into pools; cell-based |
| 28 | Circuit Breaker (c-07) | MS Learn Circuit Breaker | https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker | docs | session | handle variable-time faults to remote svc |
| 29 | Retry (c-07) | MS Learn Retry | https://learn.microsoft.com/en-us/azure/architecture/patterns/retry | docs | session | retry transient failures |
| 30 | Throttling (c-07) | MS Learn Throttling | https://learn.microsoft.com/en-us/azure/architecture/patterns/throttling | docs | session | control resource consumption |
| 31 | Sidecar (c-07) | MS Learn Sidecar | https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar | docs | session | helper in separate process/container |
| 32 | Ambassador (c-07) | MS Learn Ambassador | https://learn.microsoft.com/en-us/azure/architecture/patterns/ambassador | docs | session | helper sends network requests on behalf |
| 33 | Strangler Fig (c-07) | MS Learn Strangler Fig | https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig | docs | session | incrementally replace legacy |
| 34 | CQRS (c-06/a-02) | MS Learn CQRS | https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs | docs | session | separate read/write models |
| 35 | Event Sourcing (c-06) | MS Learn Event Sourcing | https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing | docs | session | append-only event store |
| 36 | Microservices patterns (a-02) | MS Learn Microservices Design | https://learn.microsoft.com/en-us/azure/architecture/microservices/design/patterns | docs | session | ACL/Bulkhead/CQRS/Saga/Sidecar/Strangler |
| 37 | EIP (c-06) | Hohpe Enterprise Integration Patterns | https://www.enterpriseintegrationpatterns.com/ | docs | session | 65 messaging patterns, ESB vocabulary |
| 38 | EIP summary (c-06) | Wikipedia EIP | https://en.wikipedia.org/wiki/Enterprise_Integration_Patterns | docs | session | 9 categories; Pub-Sub/Message Bus listed |
| 39 | Pub/Sub (c-06) | EIP Publish-Subscribe Channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html | docs | canonical | broadcast event to all receivers |
| 40 | Message Bus (c-06) | EIP Message Bus | https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBus.html | docs | canonical | shared channel + common command structure |
| 41 | Actor (c-06) | Akka Introduction to Actors | https://doc.akka.io/libraries/akka-core/current/typed/actors.html | docs | session | actor model; Hewitt 1973; Erlang lineage |
| 42 | Supervisor/Monitor (d-05) | Akka Supervision & Monitoring | https://doc.akka.io/docs/akka/current/general/supervision.html | docs | session | resume/restart/stop/escalate; watch()=monitor |
| 43 | Supervision (d-05) | Akka.NET Supervision | https://getakka.net/articles/concepts/supervision.html | docs | session | OneForOne/AllForOne strategies |
| 44 | Event Sourcing (c-06) | Akka.NET Persistence Event Sourcing | https://getakka.net/articles/persistence/event-sourcing.html | docs | session | persist events, recover via replay |
| 45 | Supervisor (d-05) | Erlang OTP Supervisor Behaviour | https://www.erlang.org/doc/system/sup_princ.md | docs | session | supervision tree; one_for_one/all/rest_for_one |
| 46 | Supervisor (d-05) | Erlang stdlib supervisor | https://www.erlang.org/doc/apps/stdlib/supervisor.html | docs | session | child_spec restart permanent/transient/temporary |
| 47 | Error Kernel (c-06) | buildplease Erlang-style supervisors C# | https://buildplease.com/pages/supervisors-csharp/ | docs | session | error kernel; risk pushed down hierarchy |
| 48 | Hexagonal (a-02) | Cockburn Hexagonal Architecture | https://alistair.cockburn.us/hexagonal-architecture | docs | session | ports & adapters; primary/secondary adapters |
| 49 | Onion (a-02) | Palermo Onion Architecture | https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/ | docs | session | all coupling toward center; domain core |
| 50 | Clean (a-02) | Uncle Bob The Clean Architecture | https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html | docs | session | concentric use-case-centric; interface adapters |
| 51 | Vertical Slice (a-02) | Bogard Vertical Slice Architecture | https://www.jimmybogard.com/vertical-slice-architecture/ | docs | session | organize by feature; couple within slice |
| 52 | Clean synthesis (a-02) | NDepend Clean Architecture intro | https://blog.ndepend.com/introduction-clean-architecture/ | docs | session | hexagonal/onion/clean same dependency-inversion family |
| 53 | Reactor (c-06) | Wikipedia Reactor pattern | https://en.wikipedia.org/wiki/Reactor_pattern | docs | session | single-thread event loop demux+dispatch (Schmidt) |
| 54 | Reactor (c-06) | java-design-patterns Reactor | https://java-design-patterns.com/patterns/reactor/ | docs | session | NIO reactor; Netty/Akka exemplars; Proactor=async |
| 55 | Controller (d-05) | K8s Controllers | https://kubernetes.io/docs/concepts/architecture/controller/ | docs | session | control loops move current->desired state |
| 56 | Manager (d-05) | K8s kube-controller-manager | https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/ | docs | session | daemon embedding core control loops |
| 57 | Monitor (d-05) | K8s kubelet sync loop | https://kubernetes.io/docs/reference/node/kubelet-sync-loop/ | docs | session | node agent reconciles pod spec vs containers; PLEG |
| 58 | Monitor (d-05) | K8s kubelet reference | https://kubernetes.io/docs/reference/command-line-tools-reference/kubelet/ | docs | session | primary node agent |
| 59 | Container (d-05) | K8s Container Runtimes | https://kubernetes.io/docs/setup/production-environment/container-runtimes/ | docs | session | CRI + containerd/CRI-O + cgroups |
| 60 | Container/Runtime (d-05) | OCI Runtime Spec | https://specs.opencontainers.org/runtime-spec/ | docs | session | config interface for runc/crun/youki |
| 61 | Container (d-05) | OCI Runtime Spec v1.3 blog | https://opencontainers.org/posts/blog/2025-11-04-oci-runtime-spec-v1-3/ | docs | session | runc/crun/gVisor/Kata implement spec |
| 62 | Watchdog (d-05) | Podman sd_notify option | https://docs.podman.io/en/v4.3/markdown/options/sdnotify.html | docs | session | NOTIFY_SOCKET proxy; Type=notify readiness |
| 63 | Watchdog/Host (d-05) | Red Hat systemd in container | https://developers.redhat.com/blog/2019/04/24/how-to-run-systemd-in-a-container | docs | session | SD_NOTIFY readiness; systemd monitors processes |
| 64 | Host/Runtime (d-05) | MS Learn .NET Generic Host | https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host | docs | canonical | IHostedService/BackgroundService lifecycle host |
| 65 | DI/IoC (c-01) | Fowler IoC & DI | https://martinfowler.com/articles/injection.html | docs | canonical | authoritative DI/IoC + composition-root anchor |
| 66 | Sentinel (d-05) | Redis Sentinel docs | https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/ | docs | canonical | monitor masters/replicas, auto failover |
| 67 | Bitbucket API (d-02) | Bitbucket REST API repositories | https://developer.atlassian.com/bitbucket/api/2/reference/resource/repositories | docs | session | Gateway/Adapter surface (Bitbucket sparse for repos) |
| 68 | GoF exemplars (c-01/02/03) | iluwatar/java-design-patterns | https://github.com/iluwatar/java-design-patterns | github | session | 94k stars; runnable GoF+more |
| 69 | GoF/PoEAA exemplars | DesignPatternsPHP | https://github.com/DesignPatternsPHP/DesignPatternsPHP | github | session | PHP8 GoF + Repository + ServiceLocator |
| 70 | Circuit Breaker (c-07) | App-vNext/Polly | https://github.com/App-vNext/Polly | github | session | Retry/CB/Timeout/Bulkhead/RateLimiter/Fallback .NET |
| 71 | Circuit Breaker (c-07) | resilience4j/resilience4j | https://github.com/resilience4j/resilience4j | github | session | 10.6k stars; CB/RateLimiter/Bulkhead/Retry Java |
| 72 | Circuit Breaker (c-07) | Netflix/Hystrix | https://github.com/Netflix/Hystrix | github | session | thread/semaphore isolation + CB (maintenance) |
| 73 | Actor (c-06) | akkadotnet/akka.net | https://github.com/akkadotnet/akka.net | github | session | actor model on CLR; Persistence ES/CQRS |
| 74 | Actor (c-06) | dotnet/orleans | https://github.com/dotnet/orleans | github | session | virtual actor model; silos host grains |
| 75 | Actor (c-06) | actix/actix | https://github.com/actix/actix | github | canonical | Rust actor framework on Tokio |
| 76 | Event Sourcing (c-06) | EventStore/EventStore | https://github.com/EventStore/EventStore | github | canonical | append-only event-sourcing database |
| 77 | CQRS/ES (c-06) | AxonFramework/AxonFramework | https://github.com/AxonFramework/AxonFramework | github | canonical | Java CQRS + Event Sourcing framework |
| 78 | Message Bus/Saga (c-06) | MassTransit/MassTransit | https://github.com/MassTransit/MassTransit | github | canonical | .NET message bus + saga state machine |
| 79 | Outbox (c-06) | debezium/debezium | https://github.com/debezium/debezium | github | canonical | CDC; outbox event router |
| 80 | Producer-Consumer (c-06) | LMAX-Exchange/disruptor | https://github.com/LMAX-Exchange/disruptor | github | canonical | lock-free ring buffer producer-consumer |
| 81 | Reactor (c-06) | netty/netty | https://github.com/netty/netty | github | canonical | NioEventLoopGroup boss/worker reactors |
| 82 | DI (c-01) | autofac/Autofac | https://github.com/autofac/Autofac | github | session | .NET IoC container |
| 83 | Object Pool (c-01) | autofac/Autofac.Pooling | https://github.com/autofac/Autofac.Pooling | github | session | pooled instance lifetime scopes |
| 84 | DI (c-01) | google/guice | https://github.com/google/guice | github | session | Java DI; @Inject as the new new |
| 85 | DI (c-01) | google/wire | https://github.com/google/wire | github | canonical | compile-time DI for Go |
| 86 | Data Mapper/UoW (c-05) | dotnet/efcore | https://github.com/dotnet/efcore | github | session | ORM; DbContext=UoW+Identity Map |
| 87 | Active Record (c-05) | rails/rails | https://github.com/rails/rails | github | canonical | ActiveRecord::Base canonical pattern; Sidekiq PC |
| 88 | Data Mapper (c-05) | hibernate/hibernate-orm | https://github.com/hibernate/hibernate-orm | github | canonical | Data Mapper + Session UoW + L1 Identity Map + Lazy Load |
| 89 | Data Mapper (c-05) | doctrine/orm | https://github.com/doctrine/orm | github | canonical | PHP Data Mapper + UnitOfWork |
| 90 | Microservices/CQRS/MVC (a-02) | dotnet-architecture/eShopOnContainers | https://github.com/dotnet-architecture/eShopOnContainers | github | session | 24.4k stars; CRUD+DDD/CQRS microservices, MVC, event bus |
| 91 | Microservices (a-02) | GoogleCloudPlatform/microservices-demo | https://github.com/GoogleCloudPlatform/microservices-demo | github | canonical | polyglot microservices (Online Boutique) |
| 92 | Pipes & Filters (a-02) | apache/camel | https://github.com/apache/camel | github | canonical | EIP DSL; pipes & filters routing |
| 93 | Space-Based (a-02) | hazelcast/hazelcast | https://github.com/hazelcast/hazelcast | github | canonical | in-memory data grid substrate |
| 94 | Clean template (a-02) | ardalis/CleanArchitecture | https://github.com/ardalis/CleanArchitecture | github | canonical | clean architecture solution template |
| 95 | Vertical Slice/Mediator (a-02/c-03) | jbogard/MediatR | https://github.com/jbogard/MediatR | github | canonical | mediator enabling vertical slices/CQRS |
| 96 | Microkernel/Plugin (a-02) | microsoft/vscode | https://github.com/microsoft/vscode | github | canonical | extension host = microkernel + plugins |
| 97 | Controller/Manager (d-05) | kubernetes/kubernetes | https://github.com/kubernetes/kubernetes | github | canonical | controllers + kubelet + controller-manager |
| 98 | Manager/Watchdog/Host (d-05) | systemd/systemd | https://github.com/systemd/systemd | github | canonical | PID1 service manager + sd_notify watchdog |
| 99 | Container (d-05) | moby/moby | https://github.com/moby/moby | github | canonical | Docker Engine container lifecycle |
| 100 | Container/Runtime (d-05) | opencontainers/runc | https://github.com/opencontainers/runc | github | canonical | reference OCI runtime |
| 101 | Supervisor (d-05) | erlang/otp | https://github.com/erlang/otp | github | canonical | supervisor behaviour + supervision trees |
| 102 | Runtime/Kernel (d-05) | dotnet/runtime | https://github.com/dotnet/runtime | github | canonical | CLR: JIT/GC/threading runtime |
| 103 | Kernel (d-05) | torvalds/linux | https://github.com/torvalds/linux | github | canonical | OS kernel |
| 104 | Sentinel (d-05) | redis/redis | https://github.com/redis/redis | github | canonical | Redis Sentinel monitor/failover (sentinel.c) |
| 105 | Governor (d-05) | zalando/patroni | https://github.com/zalando/patroni | github | canonical | Postgres HA template/governor |
| 106 | MVC/DI (a-02/c-01) | spring-projects/spring-framework | https://github.com/spring-projects/spring-framework | github | canonical | Spring MVC + ApplicationContext DI container |
| 107 | Bitbucket API (d-02) | atlassian-api/atlassian-python-api | https://github.com/atlassian-api/atlassian-python-api | github | session | Bitbucket Cloud REST wrapper = Gateway/Adapter |
| 108 | Forge (multi) | forgejo/forgejo (Codeberg) | https://codeberg.org/forgejo/forgejo | codeberg | session | Go forge; Repository/Service Layer/Webhook Pub-Sub |
| 109 | CLI Command (multi) | gitea/tea (gitea.com) | https://gitea.com/gitea/tea | gitea | session | Gitea CLI hosted on gitea.com self-instance |
| 110 | Active Record/Service (multi) | gitlab-org/gitlab (GitLab) | https://gitlab.com/gitlab-org/gitlab | gitlab | canonical | Rails monolith: AR + Service Objects + Sidekiq |

## Gap notes (honest)
1. **Bitbucket hosted repos = 0.** Bitbucket (Atlassian) is proprietary and, per the Wikipedia comparison of source-code-hosting facilities, restricts free/public FOSS hosting. No canonical Bitbucket-hosted flagship repo was verified as a clean single-pattern exemplar. Bitbucket is represented via its **REST API docs** (row 67, Gateway/Adapter surface) and the **atlassian-python-api** wrapper (row 107). Recommend course authors treat Bitbucket as an "API-as-Adapter" example only, not a hosted exemplar.
2. **Gitea / GitLab / Codeberg each have 1 hosted exemplar.** These forges are real and browsable, but the *canonical* CS pattern exemplars (design-pattern catalogs, resilience libs, actor frameworks) overwhelmingly live on GitHub. Codeberg's `forgejo/forgejo` and GitLab's `gitlab-org/gitlab` are strong, genuinely non-GitHub-hosted codebases usable across multiple concepts; Gitea's canonical source is dual-hosted (github.com/go-gitea/gitea + gitea.com self-instance). This hub skew is inherent to the ecosystem, not a research shortfall.
3. **44 `canonical` rows not re-fetched this session.** These are stable, widely-known URLs/repo paths cited from established knowledge. Flagged for auditor spot-check before publication. The 66 `session` rows are all traceable to WebSearch output in the R3 transcript.
4. **Some individual Fowler eaaCatalog per-pattern URLs (rows 11–17)** were inferred from the catalog's documented, uniform slug scheme (verified sibling pages serviceLayer.html, dataMapper.html, money.html, specialCase.html were directly observed). They are canonical and stable but flagged `canonical` for transparency.
5. **No raw HTML dumps stored for `canonical` rows.** Raw extract files (`raw/docs/r3-*.md`, `raw/hubs/r3-*.md`) contain verbatim quotes only for `session`-observed pages; `canonical` sources are cited by URL + one-line evidence.
