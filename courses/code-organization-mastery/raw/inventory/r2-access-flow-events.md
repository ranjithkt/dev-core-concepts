---
title: R2 Inventory — Boundaries/Access + Transformation/Flow + Events/Reactive
captured_by: research-r2
captured_at: 2026-07-17T16:41:00-04:00
status: partial concept-inventory (breadth-of-evidence handoff for catalog authors)
---

# R2 Concept Inventory

Partial concept-inventory for three clusters, backed by the verified source archive in `raw/hubs/` + `raw/docs/` and tallied in `raw/coverage/r2-coverage.md`. Every exemplar links a real, WebSearch-verified source; no URLs/quotes are fabricated. Exemplars were assembled mechanically from the source archive (delegate-to-code); the conceptual fields are authored. Anchor slugs follow the master glossary convention (lowercase, hyphenated; `/` → `-`).


## d-02 — Boundaries & Access

Maps to course file: `part-d-lingo-concepts/d-02-boundaries-and-access.md`

### Gateway

- **Maps to course file:** `d-02` → predicted anchor `d-02#gateway`
- **Definition:** A single entry point that fronts a set of backend services, centralizing cross-cutting concerns (routing, auth, rate-limiting, TLS termination) at the system boundary.
- **Promise / when to use:** Use when many clients must reach many services and you want one place to enforce policy, compose/aggregate calls, and decouple clients from internal topology.
- **Pattern-DNA:** Sits at the edge; owns a routing table + a filter/plugin pipeline; N clients → 1 gateway → M services; stateless per request; policy-in, business-logic-out.
- **Naming variants / cousins:** API gateway, edge service, ingress, BFF (backend-for-frontend); reverse proxy is a cousin. Distinct from Proxy (a gateway adds routing + policy across many services) and Facade (in-process).
- **Real-world exemplars (4 verified):**
  - [Kong Gateway (Kong/kong)](https://github.com/Kong/kong) — _github_
  - [Ocelot (ThreeMammals/Ocelot)](https://github.com/ThreeMammals/Ocelot) — _github_
  - [Spring Cloud Gateway (spring-cloud/spring-cloud-gateway)](https://github.com/spring-cloud/spring-cloud-gateway) — _github_
  - [Apache APISIX (apache/apisix)](https://github.com/apache/apisix) — _github_
- **Pitfalls / smells:** Turns into a distributed monolith / god-object when it accumulates business logic; single point of failure without HA; 'smart gateway, dumb services' anti-pattern.

### Facade-service

- **Maps to course file:** `d-02` → predicted anchor `d-02#facade-service`
- **Definition:** An object or service that exposes a simplified, unified interface over a complex subsystem, hiding its internal structure and moving parts.
- **Promise / when to use:** Use to give clients one coherent, stable API over messy or many-part internals and to reduce coupling to subsystem details.
- **Pattern-DNA:** Wraps ≥1 subsystem; exposes coarse-grained operations; delegates to fine-grained internals; adds no new behavior — only simplification.
- **Naming variants / cousins:** Facade (GoF), service facade, application-core (hexagonal), aggregator service. Cousin of Gateway (network-level facade) and Adapter (facade simplifies; adapter converts).
- **Real-world exemplars (3 verified):**
  - [Ocelot (ThreeMammals/Ocelot)](https://github.com/ThreeMammals/Ocelot) — _github_
  - [Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef)](https://bitbucket.org/chromiumembedded/cef) — _bitbucket_
  - [Hexagonal Spring reference (emedina/hexagonal-spring-ref-app)](https://github.com/emedina/hexagonal-spring-ref-app) — _github_
- **Pitfalls / smells:** Leaky facade that exposes subsystem types; facade growing into a god-class; putting logic that belongs in the subsystem into the facade.

### Client

- **Maps to course file:** `d-02` → predicted anchor `d-02#client`
- **Definition:** A component that initiates requests to a remote service/API, encapsulating protocol, auth, serialization, and connection handling for its callers.
- **Promise / when to use:** Use to give application code a typed, ergonomic handle to an external system without dealing with HTTP/wire details directly.
- **Pattern-DNA:** Holds config/credentials + a transport; exposes service methods; converts calls ↔ wire format; owns retries/timeouts/pooling.
- **Naming variants / cousins:** SDK, API client, service client, stub, connection. Cousin of Driver (a client for a DB/protocol) and Proxy (client is the calling side).
- **Real-world exemplars (6 verified):**
  - [Terraform AWS Provider (hashicorp/terraform-provider-aws)](https://github.com/hashicorp/terraform-provider-aws) — _github_
  - [AWS SDK for Java 2.x (aws/aws-sdk-java-v2)](https://github.com/aws/aws-sdk-java-v2) — _github_
  - [Stripe Java client (stripe/stripe-java)](https://github.com/stripe/stripe-java) — _github_
  - [Gitea Go SDK (gitea.com/gitea/go-sdk)](https://gitea.com/gitea/go-sdk) — _gitea_
  - [Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef)](https://bitbucket.org/chromiumembedded/cef) — _bitbucket_
  - [CefGlue (.NET adapter for CEF) (gitlab.com/xiliumhq/chromiumembedded/cefglue)](https://gitlab.com/xiliumhq/chromiumembedded/cefglue) — _gitlab_
- **Pitfalls / smells:** Leaking raw transport exceptions to callers; constructing a new client per call (should be reused/pooled); embedding business logic in the client.

### Proxy

- **Maps to course file:** `d-02` → predicted anchor `d-02#proxy`
- **Definition:** A stand-in that shares the target's interface and forwards calls to it, optionally adding behavior (caching, access control, remoting, instrumentation) transparently.
- **Promise / when to use:** Use to intercept access to an object/service without changing its interface — for remoting, lazy loading, protection, or observability.
- **Pattern-DNA:** Same interface as the subject; holds a reference to the real subject; runs pre/post logic around forwarding; transparent to the caller.
- **Naming variants / cousins:** Reverse proxy, forward proxy, virtual/lazy proxy, protection proxy, remote proxy (stub), sidecar. Cousin of Gateway and Interceptor.
- **Real-world exemplars (5 verified):**
  - [Kong Gateway (Kong/kong)](https://github.com/Kong/kong) — _github_
  - [Apache APISIX (apache/apisix)](https://github.com/apache/apisix) — _github_
  - [Envoy (envoyproxy/envoy)](https://github.com/envoyproxy/envoy) — _github_
  - [HAProxy (haproxy/haproxy)](https://github.com/haproxy/haproxy) — _github_
  - [mitmproxy (mitmproxy/mitmproxy)](https://github.com/mitmproxy/mitmproxy) — _github_
- **Pitfalls / smells:** Hidden latency/failure modes; interface drift between proxy and subject; a proxy that accretes logic it shouldn't own.

### Broker

- **Maps to course file:** `d-02` → predicted anchor `d-02#broker`
- **Definition:** An intermediary that decouples message producers from consumers — receiving, routing, and delivering messages/events between them.
- **Promise / when to use:** Use when producers and consumers must be decoupled in time, location, and cardinality (asynchronous many-to-many messaging).
- **Pattern-DNA:** Owns queues/topics/exchanges; accepts publishes; routes by binding/topic; delivers to subscribers; may persist/replay.
- **Naming variants / cousins:** Message broker, event broker, exchange, hub; message bus is a cousin. Overlaps with Pub/Sub infrastructure.
- **Real-world exemplars (4 verified):**
  - [RabbitMQ (rabbitmq/rabbitmq-server)](https://github.com/rabbitmq/rabbitmq-server) — _github_
  - [Apache Kafka (apache/kafka)](https://github.com/apache/kafka) — _github_
  - [Eclipse Mosquitto (eclipse-mosquitto/mosquitto)](https://github.com/eclipse/mosquitto) — _github_
  - [D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus)](https://gitlab.freedesktop.org/dbus/dbus) — _gitlab_
- **Pitfalls / smells:** Becoming a business-logic hub ('smart broker'); single point of failure without clustering; poison messages / unbounded queues.

### Provider

- **Maps to course file:** `d-02` → predicted anchor `d-02#provider`
- **Definition:** A pluggable implementation that supplies a capability (data, resources, auth, config) behind a common contract, selectable at config/runtime.
- **Promise / when to use:** Use to swap backends/implementations without changing callers (the provider model / service-provider interface).
- **Pattern-DNA:** Implements a provider interface; registered/discovered; configured; one of many interchangeable impls behind a factory/registry.
- **Naming variants / cousins:** Provider model (.NET), SPI, plugin, Terraform provider, service provider; factory is a cousin. Cousin of Driver and Connector.
- **Real-world exemplars (3 verified):**
  - [Terraform Plugin Framework — Providers (HashiCorp)](https://developer.hashicorp.com/terraform/plugin/framework/providers) — _docs_
  - [Terraform AWS Provider (hashicorp/terraform-provider-aws)](https://github.com/hashicorp/terraform-provider-aws) — _github_
  - [MongoDB Atlas Provider (mongodb/terraform-provider-mongodbatlas)](https://github.com/mongodb/terraform-provider-mongodbatlas) — _github_
- **Pitfalls / smells:** Leaky abstraction where provider-specific quirks bleed through; configuration sprawl; a provider that does more than its contract.

### Connector

- **Maps to course file:** `d-02` → predicted anchor `d-02#connector`
- **Definition:** A component that establishes and manages a link between a system and an external data source/system, moving data across the boundary.
- **Promise / when to use:** Use to integrate with external systems (databases, SaaS, message systems) via a reusable, configurable bridge.
- **Pattern-DNA:** Config + credentials; explicit source/sink direction; schema/format mapping; managed lifecycle inside a runtime (e.g., Kafka Connect).
- **Naming variants / cousins:** Source/sink connector, integration, binding; adapter and driver are cousins.
- **Real-world exemplars (4 verified):**
  - [SQLx (launchbadge/sqlx)](https://github.com/launchbadge/sqlx) — _github_
  - [Kafka Connect JDBC (confluentinc/kafka-connect-jdbc)](https://github.com/confluentinc/kafka-connect-jdbc) — _github_
  - [Debezium (debezium/debezium)](https://github.com/debezium/debezium) — _github_
  - [MongoDB Kafka Connector (mongodb/mongo-kafka)](https://github.com/mongodb/mongo-kafka) — _github_
- **Pitfalls / smells:** Tight coupling to a specific external schema; silent data loss during transform; no backpressure/retry handling.

### Adapter-role

- **Maps to course file:** `d-02` → predicted anchor `d-02#adapter-role`
- **Definition:** A component that converts one interface/contract into another so otherwise-incompatible parties can collaborate (structural adapter, or hexagonal port-adapter).
- **Promise / when to use:** Use to bridge an external actor/technology to your application's port, or to reuse a class whose interface doesn't match.
- **Pattern-DNA:** Implements the target interface; wraps the adaptee; translates calls/data; driving (primary) vs driven (secondary) in hexagonal.
- **Naming variants / cousins:** Adapter (GoF), wrapper, binding, primary/secondary adapter; translator is a cousin. Cousin of Port and Facade.
- **Real-world exemplars (6 verified):**
  - [Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef)](https://bitbucket.org/chromiumembedded/cef) — _bitbucket_
  - [CefGlue (.NET adapter for CEF) (gitlab.com/xiliumhq/chromiumembedded/cefglue)](https://gitlab.com/xiliumhq/chromiumembedded/cefglue) — _gitlab_
  - [Hexagonal Spring reference (emedina/hexagonal-spring-ref-app)](https://github.com/emedina/hexagonal-spring-ref-app) — _github_
  - [Hexagonal demo (rajkundalia/hexagonal-architecture-demo)](https://github.com/rajkundalia/hexagonal-architecture-demo) — _github_
  - [NestJS Hexagonal example (tim-hub/nestjs-hexagonal-example)](https://github.com/tim-hub/nestjs-hexagonal-example) — _github_
  - [Ports & Adapters explained (DEV Community)](https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c) — _docs_
- **Pitfalls / smells:** Adapter that leaks adaptee semantics; business logic creeping into the adapter; a proliferation of thin adapters (over-abstraction).

### Driver

- **Maps to course file:** `d-02` → predicted anchor `d-02#driver`
- **Definition:** A low-level implementation that lets software talk to a specific external system/protocol/device through a standardized interface (e.g., JDBC/ODBC).
- **Promise / when to use:** Use to communicate with a concrete backend (a DB engine, a device) via a standard API so higher layers stay backend-agnostic.
- **Pattern-DNA:** Implements a standard interface (e.g., java.sql.Driver); speaks the native/wire protocol; registered/discovered; acts as a connection factory.
- **Naming variants / cousins:** JDBC/ODBC driver, native driver, device driver; client, connector, and provider are cousins.
- **Real-world exemplars (4 verified):**
  - [PostgreSQL JDBC Driver (pgjdbc/pgjdbc)](https://github.com/pgjdbc/pgjdbc) — _github_
  - [SQLx (launchbadge/sqlx)](https://github.com/launchbadge/sqlx) — _github_
  - [MySQL Connector/J (mysql/mysql-connector-j)](https://github.com/mysql/mysql-connector-j) — _github_
  - [MongoDB Java Driver (mongodb/mongo-java-driver)](https://github.com/mongodb/mongo-java-driver) — _github_
- **Pitfalls / smells:** Protocol-specific leaks upward; resource leaks (unclosed connections/statements); mixing driver duties with pooling or business logic.

### Port

- **Maps to course file:** `d-02` → predicted anchor `d-02#port`
- **Definition:** An interface owned by the application core that defines an interaction point with the outside world, implemented by adapters (hexagonal architecture).
- **Promise / when to use:** Use to invert dependencies so the domain depends on abstractions, not frameworks/IO — making the core testable and technology-agnostic.
- **Pattern-DNA:** Interface defined by the hexagon; driver (inbound) vs driven (outbound); implemented by adapters; carries no infrastructure types.
- **Naming variants / cousins:** Input/output port, primary/secondary port, boundary interface; gateway-interface and SPI are cousins. Cousin of Adapter.
- **Real-world exemplars (4 verified):**
  - [Hexagonal Spring reference (emedina/hexagonal-spring-ref-app)](https://github.com/emedina/hexagonal-spring-ref-app) — _github_
  - [Hexagonal demo (rajkundalia/hexagonal-architecture-demo)](https://github.com/rajkundalia/hexagonal-architecture-demo) — _github_
  - [NestJS Hexagonal example (tim-hub/nestjs-hexagonal-example)](https://github.com/tim-hub/nestjs-hexagonal-example) — _github_
  - [Ports & Adapters explained (DEV Community)](https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c) — _docs_
- **Pitfalls / smells:** Ports that leak framework/persistence types; too many fine-grained ports; anemic ports that mirror adapters 1:1.


## d-04 — Transformation & Flow

Maps to course file: `part-d-lingo-concepts/d-04-transformation-and-flow.md`

### Processor

- **Maps to course file:** `d-04` → predicted anchor `d-04#processor`
- **Definition:** A unit that consumes input, performs work/transformation, and produces output — often as one stage in a pipeline.
- **Promise / when to use:** Use to encapsulate a discrete transformation/computation step that composes into a larger processing pipeline.
- **Pattern-DNA:** input → transform → output/forward; explicit init/process/close lifecycle; stateless or with declared state; composable.
- **Naming variants / cousins:** Stream processor, message processor, annotation processor; transformer, handler, and filter are cousins.
- **Real-world exemplars (4 verified):**
  - [Kafka Streams Processor API (Apache Kafka docs)](https://kafka.apache.org/documentation/streams/developer-guide/processor-api/) — _docs_
  - [MapStruct (mapstruct/mapstruct)](https://github.com/mapstruct/mapstruct) — _github_
  - [Apache Camel Message Translator EIP (camel.apache.org)](https://camel.apache.org/components/next/eips/message-translator.html) — _docs_
  - [Reactive Streams (reactive-streams/reactive-streams-jvm)](https://github.com/reactive-streams/reactive-streams-jvm) — _github_
- **Pitfalls / smells:** Hidden side effects; unbounded internal state; a 'god processor' doing many unrelated transforms.

### Mapper

- **Maps to course file:** `d-04` → predicted anchor `d-04#mapper`
- **Definition:** A component that converts objects of one type/shape to another (field-by-field), typically between layers (entity ↔ DTO ↔ domain).
- **Promise / when to use:** Use to centralize and standardize structural conversions instead of scattering hand-written mapping boilerplate.
- **Pattern-DNA:** source type → target type; declarative/convention-based mappings; pure (no IO); frequently code-generated or reflective.
- **Naming variants / cousins:** Object mapper, DTO mapper, ORM mapper, converter, assembler; translator is a cousin.
- **Real-world exemplars (4 verified):**
  - [AutoMapper (AutoMapper/AutoMapper)](https://github.com/AutoMapper/AutoMapper) — _github_
  - [MapStruct (mapstruct/mapstruct)](https://github.com/mapstruct/mapstruct) — _github_
  - [XORM (gitea.com/xorm/xorm)](https://gitea.com/xorm/xorm) — _gitea_
  - [Jackson Databind (FasterXML/jackson-databind)](https://github.com/FasterXML/jackson-databind) — _github_
- **Pitfalls / smells:** Mappers that hide business logic; silent field drops when a schema changes; performance of deep/nested mappings.

### Translator

- **Maps to course file:** `d-04` → predicted anchor `d-04#translator`
- **Definition:** A component that converts a message/data from one representation or protocol to another — the messaging equivalent of the GoF Adapter.
- **Promise / when to use:** Use to bridge systems that speak different data formats/vocabularies at an integration boundary.
- **Pattern-DNA:** in-format → out-format; usually stateless; a stage in an integration pipeline; performs semantic + structural conversion.
- **Naming variants / cousins:** Message translator (EIP), converter; mapper, adapter, and codec are cousins.
- **Real-world exemplars (4 verified):**
  - [AutoMapper (AutoMapper/AutoMapper)](https://github.com/AutoMapper/AutoMapper) — _github_
  - [MapStruct (mapstruct/mapstruct)](https://github.com/mapstruct/mapstruct) — _github_
  - [Message Translator EIP (enterpriseintegrationpatterns.com)](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) — _docs_
  - [Apache Camel Message Translator EIP (camel.apache.org)](https://camel.apache.org/components/next/eips/message-translator.html) — _docs_
- **Pitfalls / smells:** Lossy translation; smuggling routing logic into the translator; combinatorial explosion of pairwise translators (prefer a canonical model).

### Serializer/Codec

- **Maps to course file:** `d-04` → predicted anchor `d-04#serializer-codec`
- **Definition:** A component that encodes in-memory data to a wire/storage format and decodes it back (coder-decoder).
- **Promise / when to use:** Use to persist or transmit structured data and reconstruct it faithfully across process/language boundaries.
- **Pattern-DNA:** encode: value → bytes/text; decode: bytes/text → value; schema/format-driven; symmetric; often code-generated.
- **Naming variants / cousins:** Encoder/decoder, marshaller/unmarshaller, serde, data format; parser is a cousin.
- **Real-world exemplars (7 verified):**
  - [Jackson Databind (FasterXML/jackson-databind)](https://github.com/FasterXML/jackson-databind) — _github_
  - [Serde (serde-rs/serde)](https://github.com/serde-rs/serde) — _github_
  - [Serde overview (serde.rs)](https://serde.rs/) — _docs_
  - [prost — Protocol Buffers for Rust (docs.rs/prost)](https://docs.rs/prost/latest/prost/index.html) — _docs_
  - [Netty MessageToMessageDecoder (netty.io API)](https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html) — _docs_
  - [x265 HEVC encoder (bitbucket.org/multicoreware/x265_git)](https://bitbucket.org/multicoreware/x265_git) — _bitbucket_
  - [Netty user guide (netty/netty wiki)](https://github.com/netty/netty/wiki/User-guide-for-4.x) — _github_
- **Pitfalls / smells:** Version/schema incompatibility; unsafe deserialization (RCE risk); asymmetry between the encode and decode paths.

### Filter

- **Maps to course file:** `d-04` → predicted anchor `d-04#filter`
- **Definition:** A component that inspects/transforms items passing through a chain and decides to pass, block, or modify them.
- **Promise / when to use:** Use for cross-cutting pre/post processing along a request/message/data path (auth, logging, compression, selection).
- **Pattern-DNA:** receives item + chain; doFilter → pass to next or short-circuit; ordered chain; wraps before/after the target.
- **Naming variants / cousins:** Servlet filter, filter chain, predicate filter; interceptor, middleware, and handler are cousins.
- **Real-world exemplars (7 verified):**
  - [Spring Cloud Gateway (spring-cloud/spring-cloud-gateway)](https://github.com/spring-cloud/spring-cloud-gateway) — _github_
  - [Envoy (envoyproxy/envoy)](https://github.com/envoyproxy/envoy) — _github_
  - [Jakarta Servlet Filter (jakarta.ee API)](https://jakarta.ee/specifications/platform/10/apidocs/jakarta/servlet/filter) — _docs_
  - [Jakarta Servlet FilterChain (jakarta.ee API)](https://jakarta.ee/specifications/platform/11/apidocs/jakarta/servlet/filterchain) — _docs_
  - [Apache Camel Aggregate EIP (camel.apache.org)](https://camel.apache.org/components/next/eips/aggregate-eip.html) — _docs_
  - [GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer)](https://gitlab.freedesktop.org/gstreamer/gstreamer) — _gitlab_
  - [Netty ChannelHandler (netty/netty)](https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java) — _github_
- **Pitfalls / smells:** Order-dependence bugs; a filter that forgets to invoke next; business logic hidden inside filters.

### Interceptor

- **Maps to course file:** `d-04` → predicted anchor `d-04#interceptor`
- **Definition:** A component that hooks into a call/execution to run cross-cutting behavior before/after (and around) it, without modifying the target.
- **Promise / when to use:** Use to inject auth, logging, tracing, or transactions around handler/method invocations transparently.
- **Pattern-DNA:** intercept(call, next); pre/around/post phases; ordered; delegates to next/target; AOP-flavored.
- **Naming variants / cousins:** HandlerInterceptor, gRPC/HTTP interceptor, aspect/advice; filter and middleware are cousins.
- **Real-world exemplars (4 verified):**
  - [mitmproxy (mitmproxy/mitmproxy)](https://github.com/mitmproxy/mitmproxy) — _github_
  - [gRPC ServerInterceptor (grpc/grpc-java)](https://github.com/grpc/grpc-java/blob/master/api/src/main/java/io/grpc/ServerInterceptor.java) — _github_
  - [Spring HandlerInterceptor (spring.io docs)](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet/handlermapping-interceptor.html) — _docs_
  - [Angular HTTP Interceptors (HttpInterceptorFn)](https://angular.dev/guide/http/interceptors) — _docs_
- **Pitfalls / smells:** Silently swallowing errors; subtle ordering pitfalls; doing work that belongs in the handler.

### Middleware

- **Maps to course file:** `d-04` → predicted anchor `d-04#middleware`
- **Definition:** Composable functions/components assembled into a request-processing pipeline, each able to act on the request/response and pass control onward.
- **Promise / when to use:** Use to build a request lifecycle from small, ordered, reusable units (auth, logging, body parsing, error handling).
- **Pattern-DNA:** (ctx, next) → act then call next or short-circuit; ordered pipeline; onion model (before/after around next).
- **Naming variants / cousins:** ASP.NET/Express middleware, Redux middleware, pipeline stage; filter and interceptor are cousins.
- **Real-world exemplars (5 verified):**
  - [Ocelot (ThreeMammals/Ocelot)](https://github.com/ThreeMammals/Ocelot) — _github_
  - [Angular HTTP Interceptors (HttpInterceptorFn)](https://angular.dev/guide/http/interceptors) — _docs_
  - [ASP.NET Core Middleware (Microsoft Learn)](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/) — _docs_
  - [Express middleware (expressjs.com / MDN)](https://expressjs.com/en/guide/using-middleware.html) — _docs_
  - [Express Router (expressjs.com API)](https://expressjs.com/en/5x/api/router/) — _docs_
- **Pitfalls / smells:** Order sensitivity; forgetting to call next (request hangs); fat middleware carrying business logic.

### Validator

- **Maps to course file:** `d-04` → predicted anchor `d-04#validator`
- **Definition:** A component that checks data/objects against rules/constraints and reports violations before further processing.
- **Promise / when to use:** Use to enforce invariants at boundaries (input validation) declaratively and consistently.
- **Pattern-DNA:** input → rules → result (valid | violations); pure; declarative (annotations/fluent DSL); composable.
- **Naming variants / cousins:** Bean/Jakarta (JSR-380) validator, schema validator, fluent validator, guard, checker; sanitizer is a cousin.
- **Real-world exemplars (3 verified):**
  - [Hibernate Validator (hibernate/hibernate-validator)](https://github.com/hibernate/hibernate-validator) — _github_
  - [class-validator (typestack/class-validator)](https://github.com/typestack/class-validator) — _github_
  - [FluentValidation (FluentValidation/FluentValidation)](https://github.com/FluentValidation/FluentValidation) — _github_
- **Pitfalls / smells:** Validation logic duplicated across layers; mixing validation with mutation; anemic/uninformative messages.

### Reducer

- **Maps to course file:** `d-04` → predicted anchor `d-04#reducer`
- **Definition:** A pure function that folds a stream of actions/inputs plus current state into a new state: (state, action) => newState.
- **Promise / when to use:** Use for predictable, testable state transitions driven by a stream of events/actions.
- **Pattern-DNA:** (accumulator, item) → accumulator; pure/deterministic; no side effects; composable (combineReducers).
- **Naming variants / cousins:** Redux reducer, slice reducer, fold/reduce; accumulator and aggregator are cousins.
- **Real-world exemplars (4 verified):**
  - [Redux reducers (redux.js.org)](https://redux.js.org/tutorials/fundamentals/part-3-state-actions-reducers) — _docs_
  - [Redux combineReducers (redux.js.org API)](https://redux.js.org/api/combinereducers) — _docs_
  - [Redux 'Using combineReducers' (redux.js.org usage)](https://redux.js.org/usage/structuring-reducers/using-combinereducers) — _docs_
  - [Redux Toolkit configureStore (redux-toolkit.js.org)](https://redux-toolkit.js.org/api/configureStore) — _docs_
- **Pitfalls / smells:** Impurity (mutation, IO, randomness); giant switch statements; deriving data that belongs in selectors.

### Aggregator

- **Maps to course file:** `d-04` → predicted anchor `d-04#aggregator`
- **Definition:** A component that collects multiple related inputs/messages and combines them into a single consolidated result.
- **Promise / when to use:** Use to correlate and merge a set of related items so they can be processed as a whole (scatter-gather completion).
- **Pattern-DNA:** correlation key + completion condition + aggregation strategy; stateful; buffers until complete; emits one message.
- **Naming variants / cousins:** Aggregator (EIP), collector, combiner, gatherer, join; reducer is a cousin.
- **Real-world exemplars (3 verified):**
  - [Redux combineReducers (redux.js.org API)](https://redux.js.org/api/combinereducers) — _docs_
  - [Apache Camel Aggregate EIP (camel.apache.org)](https://camel.apache.org/components/next/eips/aggregate-eip.html) — _docs_
  - [Aggregator EIP (enterpriseintegrationpatterns.com)](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html) — _docs_
- **Pitfalls / smells:** Unbounded buffering (memory leak) without a timeout/completion rule; lost correlation; keeping state in a stateless context.

### Router

- **Maps to course file:** `d-04` → predicted anchor `d-04#router`
- **Definition:** A component that decides where a request/message goes based on its content/metadata and dispatches it there.
- **Promise / when to use:** Use to direct traffic to the right handler/service/subgraph by rules, decoupling senders from destinations.
- **Pattern-DNA:** input → predicate/rule match → destination; a routing table; content/context-based; stateless per message.
- **Naming variants / cousins:** Message router (EIP), URL/HTTP router, query router, mux; dispatcher and gateway are cousins.
- **Real-world exemplars (4 verified):**
  - [Spring Cloud Gateway (spring-cloud/spring-cloud-gateway)](https://github.com/spring-cloud/spring-cloud-gateway) — _github_
  - [Apache APISIX (apache/apisix)](https://github.com/apache/apisix) — _github_
  - [Express Router (expressjs.com API)](https://expressjs.com/en/5x/api/router/) — _docs_
  - [Apollo Router request lifecycle (apollographql.com)](https://www.apollographql.com/docs/graphos/routing/request-lifecycle) — _docs_
- **Pitfalls / smells:** Routing rules scattered/duplicated; ambiguous ordering of rules; a router that also transforms (should stay pure routing).

### Resolver

- **Maps to course file:** `d-04` → predicted anchor `d-04#resolver`
- **Definition:** A function that produces or fetches the value for a specific field/dependency on demand, given context and arguments.
- **Promise / when to use:** Use to lazily compute or fetch data per field/dependency, decoupling the schema/shape from the data sources.
- **Pattern-DNA:** (parent, args, ctx) → value; per-field; may be async; composed into a resolver map; lazy evaluation.
- **Naming variants / cousins:** GraphQL/field resolver, DataFetcher, dependency resolver, route resolver; provider is a cousin.
- **Real-world exemplars (4 verified):**
  - [Apollo Router request lifecycle (apollographql.com)](https://www.apollographql.com/docs/graphos/routing/request-lifecycle) — _docs_
  - [Apollo Server resolvers (apollographql.com)](https://www.apollographql.com/docs/apollo-server/data/resolvers) — _docs_
  - [GraphQL execution & resolvers (graphql.org)](https://www.graphql.org/learn/execution/) — _docs_
  - [graphql-java DataFetcher / resolver (graphql-java.com)](https://graphql-java.com/documentation/execution/) — _docs_
- **Pitfalls / smells:** The N+1 query problem (needs batching/dataloader); business logic inside resolvers; hidden coupling to context.

### Normalizer

- **Maps to course file:** `d-04` → predicted anchor `d-04#normalizer`
- **Definition:** A component that reshapes nested/redundant data into a flat, canonical form keyed by identity (or otherwise applies a canonical form).
- **Promise / when to use:** Use to eliminate duplication and enable consistent updates/lookups (a normalized store), or to canonicalize inputs.
- **Pattern-DNA:** nested input + schema → flat id-keyed entities + result refs; deterministic; inverse operation is denormalize.
- **Naming variants / cousins:** normalizr, schema normalization, canonicalizer, DB normalization; mapper and transformer are cousins.
- **Real-world exemplars (3 verified):**
  - [normalizr (paularmstrong/normalizr)](https://github.com/paularmstrong/normalizr) — _github_
  - [normalizr API docs (paularmstrong/normalizr)](https://github.com/paularmstrong/normalizr/blob/master/docs/api.md) — _github_
  - [normalizr quickstart (paularmstrong/normalizr)](https://github.com/paularmstrong/normalizr/blob/master/docs/quickstart.md) — _github_
- **Pitfalls / smells:** Over-normalization complexity; denormalization drift; mistaking normalization for validation.


## d-06 — Events & Reactive

Maps to course file: `part-d-lingo-concepts/d-06-events-and-reactive.md`

### Emitter

- **Maps to course file:** `d-06` → predicted anchor `d-06#emitter`
- **Definition:** An object that produces named events and invokes registered listeners when those events occur.
- **Promise / when to use:** Use for in-process, one-to-many, decoupled notification of state changes/occurrences.
- **Pattern-DNA:** on/off + emit; named events; (usually) synchronous listener invocation; keeps a registry of listeners.
- **Naming variants / cousins:** EventEmitter, signal emitter, dispatcher; publisher and subject are cousins.
- **Real-world exemplars (4 verified):**
  - [Node.js EventEmitter (nodejs.org)](https://nodejs.org/dist/latest/docs/api/events.html) — _docs_
  - [Node.js events docs source (nodejs/node)](https://github.com/nodejs/node/blob/main/doc/api/events.md) — _github_
  - [GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib)](https://gitlab.gnome.org/GNOME/glib) — _gitlab_
  - [Qt Signals & Slots (doc.qt.io)](https://doc.qt.io/qt-6/signalsandslots.html) — _docs_
- **Pitfalls / smells:** Listener leaks (never removed); max-listeners warnings; an error in one listener disrupting others; synchronous-dispatch surprises.

### Publisher/Subscriber

- **Maps to course file:** `d-06` → predicted anchor `d-06#publisher-subscriber`
- **Definition:** A messaging pattern where publishers emit messages to topics/channels and subscribers receive them, decoupled via a broker/bus.
- **Promise / when to use:** Use for many-to-many, location- and time-decoupled event distribution, often at scale.
- **Pattern-DNA:** topic/channel; publish → broker → fan-out to subscribers; no direct reference between parties; asynchronous.
- **Naming variants / cousins:** Pub/Sub, topic, event bus; message queue, observer, and signal are cousins.
- **Real-world exemplars (11 verified):**
  - [RabbitMQ (rabbitmq/rabbitmq-server)](https://github.com/rabbitmq/rabbitmq-server) — _github_
  - [Apache Kafka (apache/kafka)](https://github.com/apache/kafka) — _github_
  - [Eclipse Mosquitto (eclipse-mosquitto/mosquitto)](https://github.com/eclipse/mosquitto) — _github_
  - [Google Cloud Pub/Sub Java client (googleapis/java-pubsub)](https://github.com/googleapis/java-pubsub) — _github_
  - [Reactive Streams (reactive-streams/reactive-streams-jvm)](https://github.com/reactive-streams/reactive-streams-jvm) — _github_
  - [Reactive Streams initiative (reactive-streams.org)](http://www.reactive-streams.org/) — _docs_
  - [RxJava (ReactiveX/RxJava)](https://github.com/ReactiveX/RxJava) — _github_
  - [Django signals (docs.djangoproject.com)](https://docs.djangoproject.com/en/stable/topics/signals/) — _docs_
  - [Guava EventBus (google/guava wiki)](https://github.com/google/guava/wiki/EventBusExplained) — _github_
  - [Tokio channels (rs4ts.dev / tokio::sync)](https://rs4ts.dev/11-async/08-channels/) — _docs_
  - [Forgejo (codeberg.org/forgejo/forgejo)](https://codeberg.org/forgejo/forgejo) — _codeberg_
- **Pitfalls / smells:** At-least-once duplicates; no global ordering guarantee; silent subscriber loss; schema coupling smuggled through payloads.

### Listener

- **Maps to course file:** `d-06` → predicted anchor `d-06#listener`
- **Definition:** A callback registered to be invoked when a specific event/signal fires.
- **Promise / when to use:** Use to react to events without polling — the consumer side of the emitter/observer relationship.
- **Pattern-DNA:** register(event, fn); invoked on event; may be sync or async; removable.
- **Naming variants / cousins:** Event listener, callback; handler, observer, and subscriber are cousins.
- **Real-world exemplars (3 verified):**
  - [Node.js EventEmitter (nodejs.org)](https://nodejs.org/dist/latest/docs/api/events.html) — _docs_
  - [Node.js events docs source (nodejs/node)](https://github.com/nodejs/node/blob/main/doc/api/events.md) — _github_
  - [Google Cloud Pub/Sub Java client (googleapis/java-pubsub)](https://github.com/googleapis/java-pubsub) — _github_
- **Pitfalls / smells:** Memory leaks from un-deregistered listeners; heavy work in a listener blocking the emitter; unfounded ordering assumptions.

### Observer-role

- **Maps to course file:** `d-06` → predicted anchor `d-06#observer-role`
- **Definition:** An object that registers with a subject to be notified of state changes (GoF Observer); the receiving role in reactive streams.
- **Promise / when to use:** Use for a one-to-many dependency where dependents update automatically when the subject changes.
- **Pattern-DNA:** subject holds observers; notify() → observer.update(); push (or pull) of state; explicit subscription lifecycle.
- **Naming variants / cousins:** Observer (GoF), Subscriber (Reactive Streams), watcher, reactor; listener is a cousin.
- **Real-world exemplars (4 verified):**
  - [Reactive Streams (reactive-streams/reactive-streams-jvm)](https://github.com/reactive-streams/reactive-streams-jvm) — _github_
  - [Reactive Streams initiative (reactive-streams.org)](http://www.reactive-streams.org/) — _docs_
  - [RxJava (ReactiveX/RxJava)](https://github.com/ReactiveX/RxJava) — _github_
  - [Qt Signals & Slots (doc.qt.io)](https://doc.qt.io/qt-6/signalsandslots.html) — _docs_
- **Pitfalls / smells:** Update storms/cascades; the lapsed-listener leak; re-entrancy/ordering hazards; ignored backpressure.

### Sink/Source

- **Maps to course file:** `d-06` → predicted anchor `d-06#sink-source`
- **Definition:** The endpoints of a data flow: a source produces/emits items into a pipeline, a sink consumes/absorbs them.
- **Promise / when to use:** Use to model the producing and terminating ends of a stream/pipeline explicitly.
- **Pattern-DNA:** source: () → items; sink: items → (); backpressure negotiated at the boundaries; composable between transforms.
- **Naming variants / cousins:** appsrc/appsink, source/sink connector, spout/bolt; producer/consumer and publisher/subscriber are cousins.
- **Real-world exemplars (4 verified):**
  - [Reactive Streams (reactive-streams/reactive-streams-jvm)](https://github.com/reactive-streams/reactive-streams-jvm) — _github_
  - [GStreamer appsrc/appsink (gstreamer.freedesktop.org)](https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html) — _docs_
  - [GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer)](https://gitlab.freedesktop.org/gstreamer/gstreamer) — _gitlab_
  - [Tokio channels (rs4ts.dev / tokio::sync)](https://rs4ts.dev/11-async/08-channels/) — _docs_
- **Pitfalls / smells:** Backpressure mismatch (fast source, slow sink); resource leaks at endpoints; silent drops on overflow.

### Channel

- **Maps to course file:** `d-06` → predicted anchor `d-06#channel`
- **Definition:** A typed conduit that carries values/messages between concurrent producers and consumers.
- **Promise / when to use:** Use to communicate between threads/tasks/goroutines by passing messages instead of sharing memory.
- **Pattern-DNA:** send/receive; typed; buffered or unbuffered; one/many producers ↔ one/many consumers; may block.
- **Naming variants / cousins:** Go channel, tokio mpsc/broadcast/watch, pipe; queue and topic are cousins (Netty Channel = a connection).
- **Real-world exemplars (6 verified):**
  - [Apache Kafka (apache/kafka)](https://github.com/apache/kafka) — _github_
  - [D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus)](https://gitlab.freedesktop.org/dbus/dbus) — _gitlab_
  - [Netty ChannelHandler (netty/netty)](https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java) — _github_
  - [Netty user guide (netty/netty wiki)](https://github.com/netty/netty/wiki/User-guide-for-4.x) — _github_
  - [Tokio channels (rs4ts.dev / tokio::sync)](https://rs4ts.dev/11-async/08-channels/) — _docs_
  - [Go channels (concurrency primitive)](https://go.dev/tour/concurrency/2) — _docs_
- **Pitfalls / smells:** Deadlocks (unbuffered/blocking); task/goroutine leaks on unclosed channels; unbounded buffering.

### Bus

- **Maps to course file:** `d-06` → predicted anchor `d-06#bus`
- **Definition:** A shared conduit that transports messages/events among many participants over common infrastructure.
- **Promise / when to use:** Use to decouple many components that must broadcast/receive events without direct wiring.
- **Pattern-DNA:** publish to bus → delivered to interested parties; a central conduit; in-process or distributed; addressing/topics.
- **Naming variants / cousins:** Event bus, message bus, service bus, D-Bus, GstBus; broker and mediator are cousins.
- **Real-world exemplars (7 verified):**
  - [RabbitMQ (rabbitmq/rabbitmq-server)](https://github.com/rabbitmq/rabbitmq-server) — _github_
  - [Apache Kafka (apache/kafka)](https://github.com/apache/kafka) — _github_
  - [GStreamer GstBus (gstreamer.freedesktop.org)](https://gstreamer.freedesktop.org/documentation/gstreamer/gstbus.html) — _docs_
  - [GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer)](https://gitlab.freedesktop.org/gstreamer/gstreamer) — _gitlab_
  - [D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus)](https://gitlab.freedesktop.org/dbus/dbus) — _gitlab_
  - [GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib)](https://gitlab.gnome.org/GNOME/glib) — _gitlab_
  - [Guava EventBus (google/guava wiki)](https://github.com/google/guava/wiki/EventBusExplained) — _github_
- **Pitfalls / smells:** Global coupling / hard-to-trace flow; ordering and threading surprises; becoming an undisciplined dumping ground.

### Signal

- **Maps to course file:** `d-06` → predicted anchor `d-06#signal`
- **Definition:** A named notification emitted by an object that connected slots/receivers handle (observer-style, usually framework-level).
- **Promise / when to use:** Use for decoupled intra-application notification where emitters don't know their receivers (GUI events, framework hooks).
- **Pattern-DNA:** declare signal; connect slot/receiver; emit → connected handlers invoked; type-safe binding.
- **Naming variants / cousins:** Qt signal/slot, GObject signal, Django signal; event, emitter, and observer are cousins.
- **Real-world exemplars (3 verified):**
  - [GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib)](https://gitlab.gnome.org/GNOME/glib) — _gitlab_
  - [Qt Signals & Slots (doc.qt.io)](https://doc.qt.io/qt-6/signalsandslots.html) — _docs_
  - [Django signals (docs.djangoproject.com)](https://docs.djangoproject.com/en/stable/topics/signals/) — _docs_
- **Pitfalls / smells:** Connection leaks; hidden control flow; cross-thread emission hazards; overuse producing spaghetti.

### Notifier

- **Maps to course file:** `d-06` → predicted anchor `d-06#notifier`
- **Definition:** A component whose responsibility is to inform interested parties (internal or external) that an event occurred.
- **Promise / when to use:** Use to centralize outbound notification/dispatch (webhooks, callbacks, pub-sub) as a single, explicit role.
- **Pattern-DNA:** register notifiers/receivers; on event → deliver notification; may fan-out; frequently built over pub-sub.
- **Naming variants / cousins:** Notifier interface (Gitea/Forgejo), webhook dispatcher, Subscriber.Listener; publisher and signal-dispatcher are cousins.
- **Real-world exemplars (4 verified):**
  - [Google Cloud Pub/Sub Java client (googleapis/java-pubsub)](https://github.com/googleapis/java-pubsub) — _github_
  - [Django signals (docs.djangoproject.com)](https://docs.djangoproject.com/en/stable/topics/signals/) — _docs_
  - [Forgejo (codeberg.org/forgejo/forgejo)](https://codeberg.org/forgejo/forgejo) — _codeberg_
  - [Forgejo webhooks (forgejo.org docs)](https://forgejo.org/docs/latest/user/webhooks/) — _docs_
- **Pitfalls / smells:** Blocking the caller on delivery; no retry/idempotency for webhooks; swallowing delivery failures.

### Handler

- **Maps to course file:** `d-06` → predicted anchor `d-06#handler`
- **Definition:** A component that receives an event/request/message and performs the response logic for it.
- **Promise / when to use:** Use to encapsulate 'what to do when X happens,' dispatched by an emitter/router/pipeline.
- **Pattern-DNA:** handle(event/request) → effect/result; registered by type/route; one or many per event; may form a chain.
- **Naming variants / cousins:** Event handler, request handler, ChannelHandler, IRequestHandler (MediatR); callback, listener, and processor are cousins.
- **Real-world exemplars (6 verified):**
  - [Netty MessageToMessageDecoder (netty.io API)](https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html) — _docs_
  - [Guava EventBus (google/guava wiki)](https://github.com/google/guava/wiki/EventBusExplained) — _github_
  - [Netty ChannelHandler (netty/netty)](https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java) — _github_
  - [Netty user guide (netty/netty wiki)](https://github.com/netty/netty/wiki/User-guide-for-4.x) — _github_
  - [MediatR handlers (mediator pattern, .NET)](https://github.com/jbogard/MediatR) — _docs_
  - [Forgejo (codeberg.org/forgejo/forgejo)](https://codeberg.org/forgejo/forgejo) — _codeberg_
- **Pitfalls / smells:** Fat handlers (god-methods); swallowed exceptions; handler ordering/duplication; blocking work inside async handlers.

### Stream

- **Maps to course file:** `d-06` → predicted anchor `d-06#stream`
- **Definition:** A sequence of data/events made available over time and processed incrementally rather than as a whole.
- **Promise / when to use:** Use for unbounded or large data, real-time processing, and backpressure-aware pipelines.
- **Pattern-DNA:** ordered, time-extended sequence; lazy/incremental; operators (map/filter); backpressure; producer → ops → consumer.
- **Naming variants / cousins:** Reactive Streams, RxJava Observable/Flowable, Kafka stream, GStreamer pipeline, Node stream; channel is a cousin.
- **Real-world exemplars (6 verified):**
  - [Apache Kafka (apache/kafka)](https://github.com/apache/kafka) — _github_
  - [Reactive Streams (reactive-streams/reactive-streams-jvm)](https://github.com/reactive-streams/reactive-streams-jvm) — _github_
  - [Reactive Streams initiative (reactive-streams.org)](http://www.reactive-streams.org/) — _docs_
  - [RxJava (ReactiveX/RxJava)](https://github.com/ReactiveX/RxJava) — _github_
  - [GStreamer appsrc/appsink (gstreamer.freedesktop.org)](https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html) — _docs_
  - [GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer)](https://gitlab.freedesktop.org/gstreamer/gstreamer) — _gitlab_
- **Pitfalls / smells:** Neglecting backpressure (OOM); resource leaks (unclosed subscriptions); hot-vs-cold confusion; gaps in error handling.
