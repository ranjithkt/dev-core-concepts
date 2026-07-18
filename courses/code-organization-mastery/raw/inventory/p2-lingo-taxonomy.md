---
title: "P2 Lingo Taxonomy — Role-Name Backbone (NEW clusters d-07..d-16)"
captured_by: deep-thinker-executor (p2-taxonomy-lingo)
captured_at: 2026-07-17T19:10:00-04:00
status: inventory (breadth-of-vocabulary backbone for the Part D flagship expansion)
---

# P2 Lingo Taxonomy — the near-exhaustive role-name backbone

This is an **inventory**, not a set of lessons. It enumerates the near-complete universe of **structural role names** (component "job titles") used in real software, **beyond** the ~69 already owned by Part D's v1 clusters (`d-01`..`d-06`), and groups the NEW ones into a clean set of **ten proposed new cluster files** (`d-07`..`d-16`). Each row is deliberately terse: the name, its one-line *promise*, its typical *pattern-DNA*, a *status* flag (dedup / cross-ref / new), a *proposed home* anchor, and **one real-world exemplar** (framework/lib + where the title is used that way).

The later authoring wave turns each cluster into a full lesson (TL;DR → when/when-not → structure → example → Pattern-DNA → pitfalls → exemplars → cross-refs), exactly like `d-01`..`d-06`. Here we only **catalog and plan**.

## How to read the Status column

- **NEW** — a genuinely-used role name not yet in Part D; gets a fresh home anchor in its proposed `d-0X` file.
- **dedup: d-0X#anchor** — Part D v1 already owns this exact role; do **not** re-own it — reference the existing home.
- **CROSS-REF c-0X#anchor** — the name is also a GoF/EIP/messaging **pattern** owned in Part C; it still earns a *role* entry in the new `d-0X` file (exactly as `d-02` does for [Adapter-role](../../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role) / [Proxy](../../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy)), but the machinery lives in Part C.

Dedup targets (v1, 69 names): `d-01` engine/pipeline/orchestrator/coordinator/scheduler/dispatcher/runner/executor/workflow/saga · `d-02` gateway/facade-service/client/proxy/broker/provider/connector/adapter-role/driver/port · `d-03` repository/store/cache/pool/ledger/journal/unit-of-work/context/session/registry/catalog/snapshot · `d-04` processor/mapper/translator/serializer-codec/filter/interceptor/middleware/validator/reducer/aggregator/router/resolver/normalizer · `d-05` manager/supervisor/controller/monitor/watchdog/governor/sentinel/bootstrapper-composer/host/kernel/runtime/container/assembler · `d-06` emitter/publisher-subscriber/listener/observer-role/sink-source/channel/bus/signal/notifier/handler/stream.

Exemplar policy: real libraries/APIs only, cited by name + usage (no fabricated URLs — the lesson wave adds links). Anchor slugs follow GitHub rules: lowercase, spaces→hyphens, punctuation dropped, `/`→ merged (e.g. "Serializer / Codec" → `serializer-codec`).

---

## d-07 — Construction & Assembly

*Roles that bring objects, resources, and configuration into existence and wire them together.* 🏗️

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Builder** | assemble a complex object step by step | [Builder](../../part-c-design-patterns/c-01-creational.md#builder) | CROSS-REF c-01#builder | `d-07#builder` | Rust `std::process::Command` builder; Java `StringBuilder` |
| **Factory** | create objects without exposing construction | [Factory Method](../../part-c-design-patterns/c-01-creational.md#factory-method) + [Abstract Factory](../../part-c-design-patterns/c-01-creational.md#abstract-factory) | CROSS-REF c-01#factory-method | `d-07#factory` | Spring `BeanFactory` |
| **Configurator** | apply configuration/options to a component | Strategy + Builder | NEW | `d-07#configurator` | ASP.NET `IConfigureOptions<T>`; Symfony configurators |
| **Initializer** | run one-time setup that makes a thing ready | Template Method | NEW | `d-07#initializer` | Java static initializer; Kubernetes `initContainers` |
| **Loader** | read a resource and construct it in memory | Factory + Strategy | NEW | `d-07#loader` | Java `ClassLoader`; webpack loaders |
| **Injector** | supply a graph's dependencies into it | [Dependency Injection](../../part-c-design-patterns/c-01-creational.md#dependency-injection) | CROSS-REF c-01#dependency-injection | `d-07#injector` | Google Guice `Injector`; Dagger |
| **Binder** | connect a name/route/value to a target | Strategy | NEW | `d-07#binder` | Guice `bind()`; ASP.NET model binder |
| **Linker** | resolve cross-unit references into one image | build-time resolver | NEW | `d-07#linker` | `ld` / LLVM `lld`; dynamic linker |
| **Provisioner** | create & configure infrastructure/resources | Builder + Command | NEW | `d-07#provisioner` | Terraform provisioners; Vagrant |
| **Generator** | emit artifacts/values on demand | Factory + Iterator | NEW | `d-07#generator` | OpenAPI Generator; UUID/ID generators |
| **Seeder** | populate a store with initial data | Command | NEW | `d-07#seeder` | Laravel / Rails DB seeders |
| **Spawner** | create and launch processes/actors/entities | Factory + [Actor](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) | NEW | `d-07#spawner` | Erlang `spawn`; game engine object spawners |
| **Installer** | place & register software/components | Command + Template Method | NEW | `d-07#installer` | npm / apt; WiX / MSI installers |
| **Fabricator** | build objects/test fixtures from a blueprint | Builder + [Prototype](../../part-c-design-patterns/c-01-creational.md#prototype) | NEW | `d-07#fabricator` | Ruby `fabrication` gem |
| **Populator** | fill an existing object's fields from a source | Mapper-style copy | NEW | `d-07#populator` | Spring `BeanUtils`; test-data populators |
| **Composer** | assemble the object graph at the composition root | [DI](../../part-c-design-patterns/c-01-creational.md#dependency-injection) composition root | dedup: d-05#bootstrapper-composer | (reuse) d-05#bootstrapper-composer | — |
| **Assembler** | wire collaborators into a working whole | [Builder](../../part-c-design-patterns/c-01-creational.md#builder) at the root | dedup: d-05#assembler | (reuse) d-05#assembler | — |
| **Provider** | supply a pluggable capability behind a contract | Abstract Factory + Strategy | dedup: d-02#provider | (reuse) d-02#provider | — |

---

## d-08 — Parsing, Encoding & Formatting

*Roles that convert between text/bytes and structured forms — and read, translate, or render source.* 🔤

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Parser** | turn tokens/text into a structured tree | [Interpreter](../../part-c-design-patterns/c-03-behavioral.md#interpreter) + Composite | NEW | `d-08#parser` | Roslyn `Parser`; ANTLR-generated parsers |
| **Lexer** | group characters into tokens | State machine | NEW | `d-08#lexer` | Roslyn `Lexer`; ANTLR Lexer |
| **Tokenizer** | split input into tokens/pieces | Iterator | NEW | `d-08#tokenizer` | HuggingFace `Tokenizer`; `StringTokenizer` |
| **Scanner** | read input sequentially, yielding tokens/lines | Iterator | NEW | `d-08#scanner` | Go `bufio.Scanner`; Java `Scanner` |
| **Reader** | pull data from a source stream | Iterator + Adapter | NEW | `d-08#reader` | Rust `std::io::Read`; Java `Reader` |
| **Writer** | push data to a sink stream | Adapter | NEW | `d-08#writer` | Rust `std::io::Write`; Java `Writer` |
| **Compiler** | translate source into a lower target language | Interpreter + Visitor | NEW | `d-08#compiler` | `rustc`; LLVM; `tsc` |
| **Transpiler** | translate source into a peer-level language | Visitor | NEW | `d-08#transpiler` | Babel; SWC |
| **Interpreter** | execute an AST/definition directly | [Interpreter](../../part-c-design-patterns/c-03-behavioral.md#interpreter) | CROSS-REF c-03#interpreter | `d-08#interpreter` | CPython eval loop |
| **Encoder** | convert values → a wire/media representation | Strategy | NEW | `d-08#encoder` | Netty `MessageToByteEncoder`; x264 |
| **Decoder** | convert a wire/media representation → values | Strategy | NEW | `d-08#decoder` | Netty `ByteToMessageDecoder` |
| **Marshaller** | serialize objects for RPC/transport | Strategy | NEW | `d-08#marshaller` | JAXB `Marshaller`; gRPC marshaller |
| **Unmarshaller** | reconstruct objects from transport form | Strategy | NEW | `d-08#unmarshaller` | JAXB `Unmarshaller` |
| **Formatter** | render a value as human-readable text | Strategy | NEW | `d-08#formatter` | `rustfmt`; .NET `ICustomFormatter` |
| **Printer** | serialize a structure back to source text | Visitor | NEW | `d-08#printer` | Prettier; AST pretty-printers |
| **Renderer** | turn a model/template into output (HTML/pixels) | Strategy + Composite | NEW | `d-08#renderer` | React renderer; Three.js `WebGLRenderer` |
| **Templater** | fill a template with data to produce text | Interpreter | NEW | `d-08#templater` | Handlebars; Jinja2; Go `text/template` |
| **Escaper** | make text safe for a target syntax | Strategy | NEW | `d-08#escaper` | OWASP Java Encoder; Go `html.EscapeString` |
| **Sanitizer** | strip unsafe content from input | Filter + Strategy | NEW | `d-08#sanitizer` | DOMPurify; OWASP Java HTML Sanitizer |
| **Serializer / Codec** | object ↔ bytes/text, symmetric | Strategy per format | dedup: d-04#serializer-codec | (reuse) d-04#serializer-codec | — |
| **Deserializer** | the decode half of a codec | Strategy | dedup: d-04#serializer-codec | (reuse) d-04#serializer-codec | — |

---

## d-09 — Analysis, Decision & Computation

*Roles that examine input and produce a judgment, score, choice, or computed result.* 🧮

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Analyzer** | examine input and report findings | Visitor + Strategy | NEW | `d-09#analyzer` | Roslyn `DiagnosticAnalyzer`; Lucene `Analyzer` |
| **Evaluator** | compute the value/result of an expression | Interpreter | NEW | `d-09#evaluator` | Spring SpEL evaluator |
| **Estimator** | fit data and produce estimates | Strategy + Template Method | NEW | `d-09#estimator` | scikit-learn `Estimator` |
| **Predictor** | output a forecast from a model | Strategy | NEW | `d-09#predictor` | ML `predict()`; CPU branch predictor |
| **Classifier** | assign an item to a category | Strategy | NEW | `d-09#classifier` | scikit-learn classifiers |
| **Scorer** | assign a numeric score to an item | Strategy | NEW | `d-09#scorer` | Lucene `Scorer` (relevance) |
| **Ranker** | order items by score/relevance | Strategy + Comparator | NEW | `d-09#ranker` | learning-to-rank; search rankers |
| **Selector** | choose item(s) from a set by criteria | Strategy | NEW | `d-09#selector` | CSS selectors; K8s label selectors |
| **Picker** | choose one option (often interactive) | Strategy | NEW | `d-09#picker` | UI date/file pickers |
| **Matcher** | test whether input matches a pattern | Specification + Strategy | NEW | `d-09#matcher` | Java regex `Matcher`; Hamcrest `Matcher` |
| **Comparator** | define an ordering between two items | Strategy | NEW | `d-09#comparator` | Java `Comparator` |
| **Differ** | compute the delta between two states | Visitor | NEW | `d-09#differ` | React reconciler (diffing); `git diff` |
| **Calculator** | compute a domain quantity | Strategy | NEW | `d-09#calculator` | tax / pricing calculators |
| **Solver** | search for values satisfying constraints | Strategy + State | NEW | `d-09#solver` | Z3 SMT solver; Google OR-Tools |
| **Optimizer** | improve a plan/model toward an objective | Strategy | NEW | `d-09#optimizer` | SQL query optimizer; PyTorch optimizers |
| **Planner** | build an ordered plan of actions | State + Command | NEW | `d-09#planner` | SQL query planner; PDDL planners |
| **Arbiter** | decide among competing requests/claims | Mediator + State | NEW | `d-09#arbiter` | hardware bus arbiter; robotics arbiters |
| **Judge** | score/decide outcomes against criteria | Strategy | NEW | `d-09#judge` | online judges; LLM-as-judge eval |
| **Inspector** | expose/examine an object's internals | Visitor | NEW | `d-09#inspector` | Rails object inspector; DevTools Inspector |
| **Detector** | flag occurrences of a condition | Strategy + Observer | NEW | `d-09#detector` | anomaly detectors; OpenCV edge detectors |
| **Recognizer** | identify a pattern/entity in input | Strategy | NEW | `d-09#recognizer` | ANTLR `Recognizer`; speech recognizers |
| **Verifier** | confirm a claim/signature/proof is valid | Specification | NEW | `d-09#verifier` | JWT signature verifier |
| **Checker** | enforce a set of correctness rules | Specification + Visitor | NEW | `d-09#checker` | Rust borrow checker; type/spell checkers |

---

## d-10 — Collection, Buffering & Structure

*Roles that hold and organize many items in an in-memory shape (container job-titles) — distinct from `d-03`'s state-authority/persistence roles.* 🗃️ (The primitive ADTs — Map/Set/Queue/… — are role names only when a component leads with "I am the collection"; flagged where they're really data structures.)

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Collector** | gather items into an aggregate result | Iterator fold + Strategy | NEW | `d-10#collector` | Java `Collector`; OpenTelemetry Collector |
| **Gatherer** | transform-and-collect a stream with custom logic | Iterator | NEW | `d-10#gatherer` | Java 24 Stream `Gatherer` |
| **Accumulator** | keep a running combined value | Iterator fold | NEW | `d-10#accumulator` | Java `LongAdder`; Spark accumulators |
| **Buffer** | hold items transiently between two stages | Producer-Consumer | NEW | `d-10#buffer` | Java `ByteBuffer`; IO buffers |
| **Queue** | FIFO holding area | ADT | NEW | `d-10#queue` | Java `Queue`; `ArrayDeque` |
| **Stack** | LIFO holding area | ADT | NEW | `d-10#stack` | call stack; `Deque`-as-stack |
| **Deque** | double-ended queue | ADT | NEW | `d-10#deque` | Rust `VecDeque` |
| **Ring Buffer** | fixed-size circular buffer | ADT | NEW | `d-10#ring-buffer` | LMAX Disruptor `RingBuffer` |
| **Heap** | priority-ordered holding area | ADT | NEW | `d-10#heap` | `BinaryHeap`; `PriorityQueue` |
| **Bucket** | a keyed sub-collection or quota unit | ADT | NEW | `d-10#bucket` | hash buckets; token bucket; S3 bucket |
| **Bin** | a discrete slot items are placed into | ADT | NEW | `d-10#bin` | histogram bins; bin-packing |
| **Batcher** | group items into batches for one operation | Aggregator-style | NEW | `d-10#batcher` | GraphQL DataLoader batching |
| **Holder** | hold a single mutable value/reference | Box-style | NEW | `d-10#holder` | JAXB `Holder`; `AtomicReference` |
| **Box** | own one heap value behind a handle | ADT | NEW | `d-10#box` | Rust `Box<T>`; boxing |
| **Slot** | a named/positional place a value occupies | ADT | NEW | `d-10#slot` | Web-Component / Vue `slot`; time slots |
| **Bag** | unordered multiset that counts duplicates | ADT | NEW | `d-10#bag` | Guava `Multiset`; Eclipse Collections `Bag` |
| **Index** | fast lookup structure over items | ADT | NEW | `d-10#index` | DB index; Lucene inverted index |
| **Directory** | a named catalog of entries/handles | ADT | NEW | `d-10#directory` | LDAP directory; filesystem directory |
| **Table** | a keyed/tabular in-memory structure | ADT | NEW | `d-10#table` | Guava `Table`; symbol/routing table |
| **Map** | key→value association | ADT | NEW | `d-10#map` | `HashMap`; `dict` |
| **Set** | membership-only collection | ADT | NEW | `d-10#set` | `HashSet` |
| **Pool** | reusable set of expensive objects | [Object Pool](../../part-c-design-patterns/c-01-creational.md#object-pool) | dedup: d-03#pool | (reuse) d-03#pool | — |
| **Cache** | disposable copies of expensive data | Proxy + Strategy | dedup: d-03#cache | (reuse) d-03#cache | — |

---

## d-11 — Workers, Jobs & Agents

*Autonomous or background units that perform work over time.* 🤖

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Worker** | run tasks pulled from a queue | Producer-Consumer + Command | NEW | `d-11#worker` | Sidekiq / Celery worker; Web Worker |
| **Job** | a unit of batch work with a lifecycle | Command | NEW | `d-11#job` | Kubernetes `Job`; Spring Batch |
| **Task** | a schedulable unit of async work | Command | NEW | `d-11#task` | .NET `Task`; Celery task |
| **Daemon** | a long-running background process | — | NEW | `d-11#daemon` | Unix daemon; `systemd` services |
| **Agent** | an autonomous local proxy doing work for you | — | NEW | `d-11#agent` | Datadog Agent; Jenkins agent |
| **Servant** | an object that carries out requests for others | GRASP Controller/Servant | NEW | `d-11#servant` | CORBA POA servant |
| **Delegate** | an object others hand a sub-task to | Delegation | NEW | `d-11#delegate` | Cocoa delegate; .NET `delegate` |
| **Poller** | repeatedly check a source for new work | — | NEW | `d-11#poller` | SQS poller; long-pollers |
| **Ticker** | fire at a fixed interval | Observer + Command | NEW | `d-11#ticker` | Go `time.Ticker`; game tick loop |
| **Cron** | schedule work by calendar expression | Command | NEW | `d-11#cron` | Unix cron; `node-cron` |
| **Timer** | fire once after a delay | Command | NEW | `d-11#timer` | `setTimeout`; Java `Timer` |
| **Alarm** | schedule a wake/alert at a time | Command | NEW | `d-11#alarm` | Android `AlarmManager` |
| **Heartbeat** | emit periodic liveness signals | — | NEW | `d-11#heartbeat` | gRPC keepalive heartbeats |
| **Thread / Thread Pool** | run work on managed OS threads | [Object Pool](../../part-c-design-patterns/c-01-creational.md#object-pool) | NEW | `d-11#thread-pool` | Java `ThreadPoolExecutor` |
| **Consumer** | receive & process from a queue/topic | [Producer-Consumer](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) | CROSS-REF c-06#producer-consumer | `d-11#consumer` | Kafka consumer |
| **Producer** | publish items into a queue/topic | [Producer-Consumer](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) | CROSS-REF c-06#producer-consumer | `d-11#producer` | Kafka producer |
| **Actor** | isolated unit processing messages serially | [Actor](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor) | CROSS-REF c-06#actor | `d-11#actor` | Akka; Erlang processes |
| **Reactor** | event loop demultiplexing IO to handlers | [Reactor](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#reactor) | CROSS-REF c-06#reactor | `d-11#reactor` | Node.js/libuv loop; Netty `EventLoop` |
| **Proactor** | dispatch on async IO completion | [Proactor](../../part-c-design-patterns/c-06-messaging-and-concurrency.md#proactor) | CROSS-REF c-06#proactor | `d-11#proactor` | Windows IOCP; Boost.Asio |

---

## d-12 — Guarding, Access-Control & Policy

*Roles that decide whether an action is allowed, and bound / limit / protect the system.* 🛡️

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Guard** | allow or block an action at a checkpoint | Strategy + Specification | NEW | `d-12#guard` | NestJS `Guard`; Angular route guard |
| **Gatekeeper** | admit/deny entry to a resource | Strategy | NEW | `d-12#gatekeeper` | OPA Gatekeeper (admission) |
| **Sentry** | stand watch and trip on a condition/boundary | Observer | NEW | `d-12#sentry` | sentinel-value marker; watch posts |
| **Warden** | own authentication/session for requests | Strategy | NEW | `d-12#warden` | Rack `Warden`; Cloud Foundry Warden |
| **Bouncer** | authorize actions against abilities | Specification | NEW | `d-12#bouncer` | Laravel `Bouncer` |
| **Authenticator** | verify *who* the caller is | Strategy | NEW | `d-12#authenticator` | Passport; PAM authenticators |
| **Authorizer** | decide *what* the caller may do | Strategy + Specification | NEW | `d-12#authorizer` | AWS API Gateway Lambda Authorizer |
| **Enforcer** | evaluate & enforce access policy | Strategy | NEW | `d-12#enforcer` | Casbin `Enforcer` |
| **Policy** | encapsulate an allow/deny/behavior rule set | Strategy | NEW | `d-12#policy` | AWS IAM policy; Pundit policy |
| **Rule** | a single composable condition/action | [Specification](../../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) | NEW | `d-12#rule` | Drools rule; rule objects |
| **Throttle** | slow or cap the pace of calls | Rate Limiter | NEW | `d-12#throttle` | client-side throttling |
| **Debouncer** | collapse rapid repeats into one | — | NEW | `d-12#debouncer` | lodash `debounce` |
| **Regulator** | keep a variable inside a safe envelope | feedback control | NEW | `d-12#regulator` | congestion control; PID regulator |
| **Firewall** | filter traffic by security rules | Filter chain | NEW | `d-12#firewall` | iptables; WAF (ModSecurity) |
| **Shield** | wrap risky calls in protective policy | Bulkhead + Circuit Breaker | NEW | `d-12#shield` | Hystrix-style protection |
| **Semaphore** | issue a bounded number of permits | concurrency primitive | NEW | `d-12#semaphore` | Java `Semaphore`; tokio `Semaphore` |
| **Limiter** | bound request/throughput rate | [Rate Limiter](../../part-c-design-patterns/c-07-resilience-and-integration.md#rate-limiter) | CROSS-REF c-07#rate-limiter | `d-12#limiter` | resilience4j `RateLimiter` |
| **Breaker** | stop calls when a dependency is failing | [Circuit Breaker](../../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) | CROSS-REF c-07#circuit-breaker | `d-12#breaker` | resilience4j `CircuitBreaker` |

---

## d-13 — Wrapping, Indirection & Test Doubles

*Roles that stand in for or wrap another object — thin layers, substitutes, and the test-double family.* 🎭

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Wrapper** | enclose a thing to adjust its surface | Decorator / Adapter family | NEW | `d-13#wrapper` | Java boxed types; thin API wrappers |
| **Shim** | thin compatibility layer bridging APIs/versions | Adapter | NEW | `d-13#shim` | browser polyfill shims; `es5-shim` |
| **Stub** | canned responder standing in for a collaborator | Test Double | NEW | `d-13#stub` | RPC client stub; test stubs |
| **Mock** | recordable double that asserts interactions | Test Double | NEW | `d-13#mock` | Mockito; `unittest.mock` |
| **Fake** | working lightweight substitute implementation | Test Double | NEW | `d-13#fake` | in-memory fake repository/DB |
| **Spy** | double that records how it was called | Test Double | NEW | `d-13#spy` | Jasmine / Sinon spies |
| **Dummy** | placeholder passed but never actually used | Test Double | NEW | `d-13#dummy` | dummy arguments in tests |
| **Surrogate** | a stand-in identity/object for another | Proxy-style | NEW | `d-13#surrogate` | surrogate keys; surrogate objects |
| **Skin** | swappable presentation layer over a core | Strategy | NEW | `d-13#skin` | editor / media-player skins; theming |
| **Sidecar** | a helper process attached to a main one | Proxy / Ambassador | NEW | `d-13#sidecar` | Istio Envoy sidecar |
| **Ambassador** | out-of-process proxy for remote access | [Proxy](../../part-c-design-patterns/c-02-structural.md#proxy) | NEW | `d-13#ambassador` | Azure Ambassador pattern; Envoy |
| **Null Object** | a do-nothing stand-in that removes null checks | [Null Object](../../part-c-design-patterns/c-03-behavioral.md#null-object) | CROSS-REF c-03#null-object | `d-13#null-object` | `Collections.emptyList()`; NullLogger |
| **Decorator** | wrap to add behavior, same interface | [Decorator](../../part-c-design-patterns/c-02-structural.md#decorator) | CROSS-REF c-02#decorator | `d-13#decorator` | Java IO `BufferedInputStream` |
| **Facade-service** | a simpler unified API over a subsystem | Facade + Mediator | dedup: d-02#facade-service | (reuse) d-02#facade-service | — |
| **Proxy** | transparent same-interface stand-in | Proxy | dedup: d-02#proxy | (reuse) d-02#proxy | — |
| **Adapter-role** | convert an outsider to our port's contract | Adapter | dedup: d-02#adapter-role | (reuse) d-02#adapter-role | — |

---

## d-14 — Observation, Metrics & Reporting

*Roles that observe, measure, record, and report what the system is doing — distinct from `d-05`'s lifecycle supervisors (which act on failure).* 📊

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Recorder** | capture events/state for later replay/analysis | Memento + Observer | NEW | `d-14#recorder` | Java Flight Recorder (JFR) |
| **Tracer** | record causal spans across a request | Observer | NEW | `d-14#tracer` | OpenTelemetry `Tracer` |
| **Profiler** | measure where time/memory is spent | Observer | NEW | `d-14#profiler` | async-profiler; `perf`; `py-spy` |
| **Logger** | emit structured log records | Strategy (appenders) | NEW | `d-14#logger` | SLF4J `Logger`; Rust `tracing` |
| **Reporter** | format & deliver results/telemetry | Strategy | NEW | `d-14#reporter` | test reporters; crash reporters |
| **Probe** | actively test a component's health | Strategy | NEW | `d-14#probe` | Kubernetes liveness/readiness probes |
| **Sensor** | wait for and detect an external condition | Observer | NEW | `d-14#sensor` | Airflow `Sensor` |
| **Meter** | measure rates/throughput of events | — | NEW | `d-14#meter` | Dropwizard / Micrometer `Meter` |
| **Gauge** | report a current point-in-time value | — | NEW | `d-14#gauge` | Prometheus `Gauge` |
| **Counter** | monotonically count occurrences | — | NEW | `d-14#counter` | Prometheus `Counter` |
| **Histogram** | bucket observations into a distribution | — | NEW | `d-14#histogram` | Prometheus `Histogram` |
| **Beacon** | emit lightweight telemetry pings outward | — | NEW | `d-14#beacon` | web beacon; telemetry beacons |
| **Auditor** | record an immutable trail of who did what | Observer | NEW | `d-14#auditor` | Spring Data auditing; audit logs |
| **Instrument** | inject measurement points into code | Decorator / Interceptor | NEW | `d-14#instrument` | Micrometer / APM instrumentation |
| **Tracker** | follow occurrences of an entity/event over time | Observer | NEW | `d-14#tracker` | issue tracker; analytics event tracker |
| **Watcher** | observe a resource and react to changes | Observer | NEW | `d-14#watcher` | `fs.watch`; K8s `watch`; ES Watcher |
| **Health Check** | report a component's up/down status | Strategy | NEW | `d-14#health-check` | Spring Actuator `HealthIndicator` |
| **Snapshotter** | periodically capture state checkpoints | Memento | NEW | `d-14#snapshotter` | Akka snapshotting (cf. d-03#snapshot) |
| **Collector** | gather metrics/telemetry into one place | Iterator fold | dedup: d-10#collector | (reuse) d-10#collector | — |
| **Timer** | measure event durations | — | dedup: d-11#timer | (reuse) d-11#timer | — |

---

## d-15 — Movement, Sync & Traversal

*Roles that move, copy, or replicate data across locations — or traverse a structure.* 🚚

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Fetcher** | retrieve data from a remote/source on demand | Proxy + Command | NEW | `d-15#fetcher` | GraphQL `DataFetcher`; git fetch; prefetcher |
| **Downloader** | pull a resource down to local storage | Command | NEW | `d-15#downloader` | `yt-dlp`; download managers |
| **Uploader** | push a local resource to a remote | Command | NEW | `d-15#uploader` | S3 multipart uploader |
| **Syncer** | keep two locations in agreement | Observer + Command | NEW | `d-15#syncer` | `rsync`; Dropbox sync |
| **Replicator** | copy state to replicas continuously | Observer | NEW | `d-15#replicator` | Postgres replication; MirrorMaker |
| **Mirror** | maintain a full read copy of a source | Observer | NEW | `d-15#mirror` | repo / registry mirrors |
| **Shadow** | duplicate live traffic to a parallel target | Proxy | NEW | `d-15#shadow` | traffic shadowing (dark launch) |
| **Crawler** | walk links to discover & fetch resources | Iterator + Visitor | NEW | `d-15#crawler` | Googlebot; web crawlers |
| **Spider** | crawl a site extracting structured data | Iterator + Visitor | NEW | `d-15#spider` | Scrapy `Spider` |
| **Walker** | visit every node of a structure in order | Iterator + Visitor | NEW | `d-15#walker` | `os.walk`; Go `filepath.Walk` |
| **Traverser** | navigate a graph along a path | Iterator + Visitor | NEW | `d-15#traverser` | Gremlin graph traversal |
| **Visitor** | apply an operation across a structure | [Visitor](../../part-c-design-patterns/c-03-behavioral.md#visitor) | CROSS-REF c-03#visitor | `d-15#visitor` | Roslyn `CSharpSyntaxWalker` |
| **Copier** | duplicate an object/graph | [Prototype](../../part-c-design-patterns/c-01-creational.md#prototype) | NEW | `d-15#copier` | deep-copy utilities; `clone` |
| **Migrator** | move/upgrade data or schema versions | Command + Template Method | NEW | `d-15#migrator` | Flyway; Alembic; Rails migrations |
| **Shipper** | forward logs/data to a collector | Producer-Consumer | NEW | `d-15#shipper` | Filebeat; Logstash shippers |
| **Forwarder** | relay data onward to another endpoint | Proxy | NEW | `d-15#forwarder` | port forwarder; log/mail forwarder |
| **Relay** | pass messages between parties who can't connect | Proxy | NEW | `d-15#relay` | TURN relay; mail relay; Nostr relay |
| **Pump** | actively move items from one side to another | Producer-Consumer | NEW | `d-15#pump` | Windows message pump; IO pump |
| **Drainer** | flush/evacuate items before shutdown | Command | NEW | `d-15#drainer` | `kubectl drain`; connection draining |

---

## d-16 — Distribution & Routing

*Roles that split, spread, and combine work or data across many targets.* 🔀 (Request/message routing itself is owned by `d-01#dispatcher` / `d-04#router` / `d-02#broker` — see dedup rows.)

| Role name | Promise (one line) | Typical pattern-DNA | Status | Proposed home | Real-world exemplar |
| --- | --- | --- | --- | --- | --- |
| **Load Balancer** | spread requests across backends | Strategy | NEW | `d-16#load-balancer` | HAProxy; Envoy; K8s Service |
| **Distributor** | hand work items out across consumers | Strategy | NEW | `d-16#distributor` | LMAX Disruptor `WorkerPool` |
| **Allocator** | hand out slices of a finite resource | Strategy | NEW | `d-16#allocator` | jemalloc; slab allocator |
| **Sharder** | assign data to shards by key | Strategy (hash) | NEW | `d-16#sharder` | Vitess; consistent-hash ring |
| **Partitioner** | map records to partitions | Strategy (hash) | NEW | `d-16#partitioner` | Kafka `Partitioner`; Spark partitioner |
| **Splitter** | break one message into many | Iterator | NEW | `d-16#splitter` | Camel Splitter (EIP) |
| **Merger** | combine many sorted inputs into one | Iterator | NEW | `d-16#merger` | merge-sort merge; LSM compaction |
| **Joiner** | combine streams/tables on a key | Aggregator-style | NEW | `d-16#joiner` | Kafka Streams join; SQL join |
| **Multiplexer** | interleave many inputs onto one channel | — | NEW | `d-16#multiplexer` | Go `http.ServeMux`; HTTP/2 mux |
| **Demultiplexer** | fan one input out to many targets | — | NEW | `d-16#demultiplexer` | event demultiplexer; A/V demux |
| **Switch** | route by a discrete selector/flag | Strategy | NEW | `d-16#switch` | network switch; feature switch |
| **Fan-Out and Fan-In** | spread work out, then gather results | Producer-Consumer | NEW | `d-16#fan-out-and-fan-in` | Go fan-out/fan-in; scatter-gather |
| **Dispatcher** | route a message to its handler | Mediator + Observer + Command | dedup: d-01#dispatcher | (reuse) d-01#dispatcher | — |
| **Router** | choose a destination by content | Strategy + routing table | dedup: d-04#router | (reuse) d-04#router | — |
| **Broker** | intermediary routing among peers | Message Bus + Pub/Sub | dedup: d-02#broker | (reuse) d-02#broker | — |

---

## Proposed new files & anchor contract

Ten new lesson files (`d-07`..`d-16`), each authored later like `d-01`..`d-06`. Below is the **exact ordered `## Heading → #anchor`** contract for every entry that earns a home in a new file (NEW + CROSS-REF rows; dedup rows reuse their existing v1 home and get **no** new anchor). Slugs are GitHub-style (lowercase, spaces→hyphens, punctuation dropped, `/` merged) with **no collisions within a file**.

### `part-d-lingo-concepts/d-07-construction-and-assembly.md`

`## Builder → #builder` · `## Factory → #factory` · `## Configurator → #configurator` · `## Initializer → #initializer` · `## Loader → #loader` · `## Injector → #injector` · `## Binder → #binder` · `## Linker → #linker` · `## Provisioner → #provisioner` · `## Generator → #generator` · `## Seeder → #seeder` · `## Spawner → #spawner` · `## Installer → #installer` · `## Fabricator → #fabricator` · `## Populator → #populator` **(15 anchors; 13 NEW + 2 CROSS-REF)**

### `part-d-lingo-concepts/d-08-parsing-encoding-and-formatting.md`

`## Parser → #parser` · `## Lexer → #lexer` · `## Tokenizer → #tokenizer` · `## Scanner → #scanner` · `## Reader → #reader` · `## Writer → #writer` · `## Compiler → #compiler` · `## Transpiler → #transpiler` · `## Interpreter → #interpreter` · `## Encoder → #encoder` · `## Decoder → #decoder` · `## Marshaller → #marshaller` · `## Unmarshaller → #unmarshaller` · `## Formatter → #formatter` · `## Printer → #printer` · `## Renderer → #renderer` · `## Templater → #templater` · `## Escaper → #escaper` · `## Sanitizer → #sanitizer` **(19 anchors; 18 NEW + 1 CROSS-REF)**

### `part-d-lingo-concepts/d-09-analysis-decision-and-computation.md`

`## Analyzer → #analyzer` · `## Evaluator → #evaluator` · `## Estimator → #estimator` · `## Predictor → #predictor` · `## Classifier → #classifier` · `## Scorer → #scorer` · `## Ranker → #ranker` · `## Selector → #selector` · `## Picker → #picker` · `## Matcher → #matcher` · `## Comparator → #comparator` · `## Differ → #differ` · `## Calculator → #calculator` · `## Solver → #solver` · `## Optimizer → #optimizer` · `## Planner → #planner` · `## Arbiter → #arbiter` · `## Judge → #judge` · `## Inspector → #inspector` · `## Detector → #detector` · `## Recognizer → #recognizer` · `## Verifier → #verifier` · `## Checker → #checker` **(23 anchors; all NEW)**

### `part-d-lingo-concepts/d-10-collection-buffering-and-structure.md`

`## Collector → #collector` · `## Gatherer → #gatherer` · `## Accumulator → #accumulator` · `## Buffer → #buffer` · `## Queue → #queue` · `## Stack → #stack` · `## Deque → #deque` · `## Ring Buffer → #ring-buffer` · `## Heap → #heap` · `## Bucket → #bucket` · `## Bin → #bin` · `## Batcher → #batcher` · `## Holder → #holder` · `## Box → #box` · `## Slot → #slot` · `## Bag → #bag` · `## Index → #index` · `## Directory → #directory` · `## Table → #table` · `## Map → #map` · `## Set → #set` **(21 anchors; all NEW)**

### `part-d-lingo-concepts/d-11-workers-jobs-and-agents.md`

`## Worker → #worker` · `## Job → #job` · `## Task → #task` · `## Daemon → #daemon` · `## Agent → #agent` · `## Servant → #servant` · `## Delegate → #delegate` · `## Poller → #poller` · `## Ticker → #ticker` · `## Cron → #cron` · `## Timer → #timer` · `## Alarm → #alarm` · `## Heartbeat → #heartbeat` · `## Thread Pool → #thread-pool` · `## Consumer → #consumer` · `## Producer → #producer` · `## Actor → #actor` · `## Reactor → #reactor` · `## Proactor → #proactor` **(19 anchors; 14 NEW + 5 CROSS-REF)**

### `part-d-lingo-concepts/d-12-guarding-access-control-and-policy.md`

`## Guard → #guard` · `## Gatekeeper → #gatekeeper` · `## Sentry → #sentry` · `## Warden → #warden` · `## Bouncer → #bouncer` · `## Authenticator → #authenticator` · `## Authorizer → #authorizer` · `## Enforcer → #enforcer` · `## Policy → #policy` · `## Rule → #rule` · `## Throttle → #throttle` · `## Debouncer → #debouncer` · `## Regulator → #regulator` · `## Firewall → #firewall` · `## Shield → #shield` · `## Semaphore → #semaphore` · `## Limiter → #limiter` · `## Breaker → #breaker` **(18 anchors; 16 NEW + 2 CROSS-REF)**

### `part-d-lingo-concepts/d-13-wrapping-indirection-and-test-doubles.md`

`## Wrapper → #wrapper` · `## Shim → #shim` · `## Stub → #stub` · `## Mock → #mock` · `## Fake → #fake` · `## Spy → #spy` · `## Dummy → #dummy` · `## Surrogate → #surrogate` · `## Skin → #skin` · `## Sidecar → #sidecar` · `## Ambassador → #ambassador` · `## Null Object → #null-object` · `## Decorator → #decorator` **(13 anchors; 11 NEW + 2 CROSS-REF)**

### `part-d-lingo-concepts/d-14-observation-metrics-and-reporting.md`

`## Recorder → #recorder` · `## Tracer → #tracer` · `## Profiler → #profiler` · `## Logger → #logger` · `## Reporter → #reporter` · `## Probe → #probe` · `## Sensor → #sensor` · `## Meter → #meter` · `## Gauge → #gauge` · `## Counter → #counter` · `## Histogram → #histogram` · `## Beacon → #beacon` · `## Auditor → #auditor` · `## Instrument → #instrument` · `## Tracker → #tracker` · `## Watcher → #watcher` · `## Health Check → #health-check` · `## Snapshotter → #snapshotter` **(18 anchors; all NEW)**

### `part-d-lingo-concepts/d-15-movement-sync-and-traversal.md`

`## Fetcher → #fetcher` · `## Downloader → #downloader` · `## Uploader → #uploader` · `## Syncer → #syncer` · `## Replicator → #replicator` · `## Mirror → #mirror` · `## Shadow → #shadow` · `## Crawler → #crawler` · `## Spider → #spider` · `## Walker → #walker` · `## Traverser → #traverser` · `## Visitor → #visitor` · `## Copier → #copier` · `## Migrator → #migrator` · `## Shipper → #shipper` · `## Forwarder → #forwarder` · `## Relay → #relay` · `## Pump → #pump` · `## Drainer → #drainer` **(19 anchors; 18 NEW + 1 CROSS-REF)**

### `part-d-lingo-concepts/d-16-distribution-and-routing.md`

`## Load Balancer → #load-balancer` · `## Distributor → #distributor` · `## Allocator → #allocator` · `## Sharder → #sharder` · `## Partitioner → #partitioner` · `## Splitter → #splitter` · `## Merger → #merger` · `## Joiner → #joiner` · `## Multiplexer → #multiplexer` · `## Demultiplexer → #demultiplexer` · `## Switch → #switch` · `## Fan-Out and Fan-In → #fan-out-and-fan-in` **(12 anchors; all NEW)**

---

## Count summary

| Proposed file | Cluster | NEW | CROSS-REF | dedup pointers | New anchors (NEW+CR) |
| --- | --- | --- | --- | --- | --- |
| `d-07` | Construction & Assembly | 13 | 2 | 3 | 15 |
| `d-08` | Parsing, Encoding & Formatting | 18 | 1 | 2 | 19 |
| `d-09` | Analysis, Decision & Computation | 23 | 0 | 0 | 23 |
| `d-10` | Collection, Buffering & Structure | 21 | 0 | 2 | 21 |
| `d-11` | Workers, Jobs & Agents | 14 | 5 | 0 | 19 |
| `d-12` | Guarding, Access-Control & Policy | 16 | 2 | 0 | 18 |
| `d-13` | Wrapping, Indirection & Test Doubles | 11 | 2 | 3 | 13 |
| `d-14` | Observation, Metrics & Reporting | 18 | 0 | 2 | 18 |
| `d-15` | Movement, Sync & Traversal | 18 | 1 | 0 | 19 |
| `d-16` | Distribution & Routing | 12 | 0 | 3 | 12 |
| **Total** | **10 new clusters** | **164** | **13** | **15** | **177** |

- **NEW role names (brand-new to Part D):** **164** — exceeds the ~140 target.
- **CROSS-REF entries** (a GoF/EIP/messaging pattern owned in Part C, given a *role* home in a new `d-0X` file, exactly as `d-02` treats Adapter-role/Proxy): **13** (Builder, Factory, Interpreter, Consumer, Producer, Actor, Reactor, Proactor, Limiter, Breaker, Null Object, Decorator, Visitor).
- **dedup pointer rows** (reference an existing v1 home; no new anchor): **15** (Composer, Assembler, Provider, Serializer/Codec, Deserializer, Pool, Cache, Facade-service, Proxy, Adapter-role, Collector, Timer, Dispatcher, Router, Broker).
- **Part D role-name entries after expansion:** existing **69** (`d-01`..`d-06`) **+ 177** new sections (`d-07`..`d-16`) = **≈ 246 total** — well past the ~200 aim, giving the lesson-authoring wave room to prune the few primitive/informal names (Map/Set/Table/Bin/Skin/Picker/Judge, flagged in-row) while still landing comfortably above 200.

> Authoring note for the lesson wave: keep each new cluster's opener + disambiguation tables in the v1 voice (city analogy, "the question it answers", Pattern-DNA as the star field), and hold every role to its promise (an `Analyzer` that mutates, a `Guard` that also computes, a `Bus` that grows business logic — call it out). The primitive-container tier in `d-10` and the informal names flagged above are the first candidates to trim if a file gets too long.
