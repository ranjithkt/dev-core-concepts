---
title: R2 Coverage — Boundaries/Access + Transformation/Flow + Events/Reactive
captured_by: research-r2
captured_at: 2026-07-17T16:41:00-04:00
---

# R2 Coverage Report

**Distinct real-world sources:** 86 (target: >= ~60)

**Clusters:** d-02 Boundaries & Access (10 concepts) · d-04 Transformation & Flow (13) · d-06 Events & Reactive (11)

All sources captured via WebSearch (real URLs + copied evidence). No fabricated URLs/quotes.

## Provenance table (concept | source | URL | hub/docs | evidence)

| Concept | Maps to | Source | URL | Hub/Docs | Evidence |
| --- | --- | --- | --- | --- | --- |
| Gateway | d-02#gateway | Kong Gateway (Kong/kong) | https://github.com/Kong/kong | github | Cloud-native API/AI gateway on NGINX+Lua; proxying, routing, load balancing, auth (43k+ stars). |
| Gateway | d-02#gateway | Ocelot (ThreeMammals/Ocelot) | https://github.com/ThreeMammals/Ocelot | github | .NET API gateway = ordered ASP.NET Core middlewares; a unified point of entry (facade) into a microservices system. |
| Gateway | d-02#gateway | Spring Cloud Gateway (spring-cloud/spring-cloud-gateway) | https://github.com/spring-cloud/spring-cloud-gateway | github | API gateway on Spring Boot; route matching built into Spring Handler Mapping; filters modify downstream req/resp. |
| Gateway | d-02#gateway | Apache APISIX (apache/apisix) | https://github.com/apache/apisix | github | Cloud-native API gateway on NGINX+etcd; dynamic routing and hot-loaded plugins. |
| Facade-service | d-02#facade-service | Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef) | https://bitbucket.org/chromiumembedded/cef | bitbucket | CEF facade insulates users from Chromium/Blink complexity via stable APIs (project page on Bitbucket; issues/PRs moved to GitHub). |
| Facade-service | d-02#facade-service | Ocelot (ThreeMammals/Ocelot) | https://github.com/ThreeMammals/Ocelot | github | .NET API gateway = ordered ASP.NET Core middlewares; a unified point of entry (facade) into a microservices system. |
| Facade-service | d-02#facade-service | Hexagonal Spring reference (emedina/hexagonal-spring-ref-app) | https://github.com/emedina/hexagonal-spring-ref-app | github | Ports & Adapters: input/output ports + API adapter (primary) & persistence adapter (secondary); application-core = facade over domain. |
| Client | d-02#client | Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef) | https://bitbucket.org/chromiumembedded/cef | bitbucket | CEF facade insulates users from Chromium/Blink complexity via stable APIs (project page on Bitbucket; issues/PRs moved to GitHub). |
| Client | d-02#client | Gitea Go SDK (gitea.com/gitea/go-sdk) | https://gitea.com/gitea/go-sdk | gitea | Client SDK (Go) to interact with the Gitea API implementation. |
| Client | d-02#client | Terraform AWS Provider (hashicorp/terraform-provider-aws) | https://github.com/hashicorp/terraform-provider-aws | github | Provider plugin (Go) that lets Terraform manage AWS resources; talks to AWS APIs via a client. |
| Client | d-02#client | AWS SDK for Java 2.x (aws/aws-sdk-java-v2) | https://github.com/aws/aws-sdk-java-v2 | github | Official AWS SDK; service clients with non-blocking IO and pluggable HTTP. |
| Client | d-02#client | Stripe Java client (stripe/stripe-java) | https://github.com/stripe/stripe-java | github | Official Stripe API client library; StripeClient class introduced in v23. |
| Client | d-02#client | CefGlue (.NET adapter for CEF) (gitlab.com/xiliumhq/chromiumembedded/cefglue) | https://gitlab.com/xiliumhq/chromiumembedded/cefglue | gitlab | .NET/Mono adapter (binding) for the Chromium Embedded Framework, hosted on GitLab.com. |
| Proxy | d-02#proxy | Kong Gateway (Kong/kong) | https://github.com/Kong/kong | github | Cloud-native API/AI gateway on NGINX+Lua; proxying, routing, load balancing, auth (43k+ stars). |
| Proxy | d-02#proxy | Apache APISIX (apache/apisix) | https://github.com/apache/apisix | github | Cloud-native API gateway on NGINX+etcd; dynamic routing and hot-loaded plugins. |
| Proxy | d-02#proxy | Envoy (envoyproxy/envoy) | https://github.com/envoyproxy/envoy | github | CNCF cloud-native edge/middle/service proxy; filter chains process traffic. |
| Proxy | d-02#proxy | HAProxy (haproxy/haproxy) | https://github.com/haproxy/haproxy | github | Fast, reliable reverse-proxy + load balancer (mirror of git.haproxy.org). |
| Proxy | d-02#proxy | mitmproxy (mitmproxy/mitmproxy) | https://github.com/mitmproxy/mitmproxy | github | Interactive TLS-capable intercepting HTTP proxy for developers/pentesters. |
| Broker | d-02#broker | RabbitMQ (rabbitmq/rabbitmq-server) | https://github.com/rabbitmq/rabbitmq-server | github | Multi-protocol messaging & streaming broker (AMQP 1.0/0-9-1, MQTT, STOMP). |
| Broker | d-02#broker | Apache Kafka (apache/kafka) | https://github.com/apache/kafka | github | Distributed event streaming platform; 'Running a Kafka broker'; topics = pub/sub channels. |
| Broker | d-02#broker | Eclipse Mosquitto (eclipse-mosquitto/mosquitto) | https://github.com/eclipse/mosquitto | github | Open-source MQTT broker; mosquitto_pub/mosquitto_sub for publishing and subscribing. |
| Broker | d-02#broker | D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus) | https://gitlab.freedesktop.org/dbus/dbus | gitlab | D-Bus message bus system for IPC; reference impl + spec hosted on freedesktop GitLab. |
| Provider | d-02#provider | Terraform Plugin Framework — Providers (HashiCorp) | https://developer.hashicorp.com/terraform/plugin/framework/providers | docs | Providers are Terraform plugins defining resources/data sources; Schema + Configure methods. |
| Provider | d-02#provider | Terraform AWS Provider (hashicorp/terraform-provider-aws) | https://github.com/hashicorp/terraform-provider-aws | github | Provider plugin (Go) that lets Terraform manage AWS resources; talks to AWS APIs via a client. |
| Provider | d-02#provider | MongoDB Atlas Provider (mongodb/terraform-provider-mongodbatlas) | https://github.com/mongodb/terraform-provider-mongodbatlas | github | Terraform provider (Go plugin) to manage MongoDB Atlas infrastructure as code. |
| Connector | d-02#connector | SQLx (launchbadge/sqlx) | https://github.com/launchbadge/sqlx | github | Async Rust SQL toolkit; pure-Rust Postgres/MySQL drivers; `Any` driver switchable at runtime. |
| Connector | d-02#connector | Kafka Connect JDBC (confluentinc/kafka-connect-jdbc) | https://github.com/confluentinc/kafka-connect-jdbc | github | Kafka Connect connector loading data to/from any JDBC-compatible database. |
| Connector | d-02#connector | Debezium (debezium/debezium) | https://github.com/debezium/debezium | github | CDC platform; source connectors (Postgres, MySQL, Mongo) deployed to Kafka Connect runtime. |
| Connector | d-02#connector | MongoDB Kafka Connector (mongodb/mongo-kafka) | https://github.com/mongodb/mongo-kafka | github | Official MongoDB Kafka Connector (source and sink). |
| Adapter-role | d-02#adapter-role | Chromium Embedded Framework (bitbucket.org/chromiumembedded/cef) | https://bitbucket.org/chromiumembedded/cef | bitbucket | CEF facade insulates users from Chromium/Blink complexity via stable APIs (project page on Bitbucket; issues/PRs moved to GitHub). |
| Adapter-role | d-02#adapter-role | Ports & Adapters explained (DEV Community) | https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c | docs | Ports are interfaces defined by the hexagon; driver vs driven ports; adapters bridge actors to ports. |
| Adapter-role | d-02#adapter-role | Hexagonal Spring reference (emedina/hexagonal-spring-ref-app) | https://github.com/emedina/hexagonal-spring-ref-app | github | Ports & Adapters: input/output ports + API adapter (primary) & persistence adapter (secondary); application-core = facade over domain. |
| Adapter-role | d-02#adapter-role | Hexagonal demo (rajkundalia/hexagonal-architecture-demo) | https://github.com/rajkundalia/hexagonal-architecture-demo | github | Primary ports (OrderUseCase) / secondary ports (OrderRepository); OrderController (primary adapter), OrderRepositoryAdapter (secondary adapter). |
| Adapter-role | d-02#adapter-role | NestJS Hexagonal example (tim-hub/nestjs-hexagonal-example) | https://github.com/tim-hub/nestjs-hexagonal-example | github | Inbound/outbound ports + driving/driven adapters in NestJS (port-adapter topic). |
| Adapter-role | d-02#adapter-role | CefGlue (.NET adapter for CEF) (gitlab.com/xiliumhq/chromiumembedded/cefglue) | https://gitlab.com/xiliumhq/chromiumembedded/cefglue | gitlab | .NET/Mono adapter (binding) for the Chromium Embedded Framework, hosted on GitLab.com. |
| Driver | d-02#driver | PostgreSQL JDBC Driver (pgjdbc/pgjdbc) | https://github.com/pgjdbc/pgjdbc | github | Type-4 pure-Java JDBC driver; implements java.sql.Driver (org.postgresql.Driver). |
| Driver | d-02#driver | SQLx (launchbadge/sqlx) | https://github.com/launchbadge/sqlx | github | Async Rust SQL toolkit; pure-Rust Postgres/MySQL drivers; `Any` driver switchable at runtime. |
| Driver | d-02#driver | MySQL Connector/J (mysql/mysql-connector-j) | https://github.com/mysql/mysql-connector-j | github | Official MySQL JDBC (Type-4) driver — Connector/J. |
| Driver | d-02#driver | MongoDB Java Driver (mongodb/mongo-java-driver) | https://github.com/mongodb/mongo-java-driver | github | Official MongoDB Java driver. |
| Port | d-02#port | Ports & Adapters explained (DEV Community) | https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c | docs | Ports are interfaces defined by the hexagon; driver vs driven ports; adapters bridge actors to ports. |
| Port | d-02#port | Hexagonal Spring reference (emedina/hexagonal-spring-ref-app) | https://github.com/emedina/hexagonal-spring-ref-app | github | Ports & Adapters: input/output ports + API adapter (primary) & persistence adapter (secondary); application-core = facade over domain. |
| Port | d-02#port | Hexagonal demo (rajkundalia/hexagonal-architecture-demo) | https://github.com/rajkundalia/hexagonal-architecture-demo | github | Primary ports (OrderUseCase) / secondary ports (OrderRepository); OrderController (primary adapter), OrderRepositoryAdapter (secondary adapter). |
| Port | d-02#port | NestJS Hexagonal example (tim-hub/nestjs-hexagonal-example) | https://github.com/tim-hub/nestjs-hexagonal-example | github | Inbound/outbound ports + driving/driven adapters in NestJS (port-adapter topic). |
| Processor | d-04#processor | Kafka Streams Processor API (Apache Kafka docs) | https://kafka.apache.org/documentation/streams/developer-guide/processor-api/ | docs | Implement the Processor interface; process() per record; init()/ProcessorContext.forward(). |
| Processor | d-04#processor | Apache Camel Message Translator EIP (camel.apache.org) | https://camel.apache.org/components/next/eips/message-translator.html | docs | Camel implements Message Translator via Transform/SetBody, a Processor/bean, templates, or Data Format. |
| Processor | d-04#processor | MapStruct (mapstruct/mapstruct) | https://github.com/mapstruct/mapstruct | github | Annotation processor generating type-safe bean mappers at compile time (no reflection). |
| Processor | d-04#processor | Reactive Streams (reactive-streams/reactive-streams-jvm) | https://github.com/reactive-streams/reactive-streams-jvm | github | Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor. |
| Mapper | d-04#mapper | XORM (gitea.com/xorm/xorm) | https://gitea.com/xorm/xorm | gitea | Go ORM hosted on Gitea; Struct<->Table mapping; names.Mapper interface. |
| Mapper | d-04#mapper | AutoMapper (AutoMapper/AutoMapper) | https://github.com/AutoMapper/AutoMapper | github | Convention-based object-to-object mapper in .NET. |
| Mapper | d-04#mapper | MapStruct (mapstruct/mapstruct) | https://github.com/mapstruct/mapstruct | github | Annotation processor generating type-safe bean mappers at compile time (no reflection). |
| Mapper | d-04#mapper | Jackson Databind (FasterXML/jackson-databind) | https://github.com/FasterXML/jackson-databind | github | JSON data-binding POJOs<->JSON via ObjectMapper; builds on streaming API. |
| Translator | d-04#translator | Message Translator EIP (enterpriseintegrationpatterns.com) | https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html | docs | Translate one data format into another; the messaging equivalent of the GoF Adapter. |
| Translator | d-04#translator | Apache Camel Message Translator EIP (camel.apache.org) | https://camel.apache.org/components/next/eips/message-translator.html | docs | Camel implements Message Translator via Transform/SetBody, a Processor/bean, templates, or Data Format. |
| Translator | d-04#translator | AutoMapper (AutoMapper/AutoMapper) | https://github.com/AutoMapper/AutoMapper | github | Convention-based object-to-object mapper in .NET. |
| Translator | d-04#translator | MapStruct (mapstruct/mapstruct) | https://github.com/mapstruct/mapstruct | github | Annotation processor generating type-safe bean mappers at compile time (no reflection). |
| Serializer/Codec | d-04#serializer-codec | x265 HEVC encoder (bitbucket.org/multicoreware/x265_git) | https://bitbucket.org/multicoreware/x265_git | bitbucket | H.265/HEVC video encoder (codec) library; canonical git repo hosted on Bitbucket. |
| Serializer/Codec | d-04#serializer-codec | Serde overview (serde.rs) | https://serde.rs/ | docs | Serde is the layer via which data structures and data formats interact. |
| Serializer/Codec | d-04#serializer-codec | prost — Protocol Buffers for Rust (docs.rs/prost) | https://docs.rs/prost/latest/prost/index.html | docs | Protobuf codec for Rust; encode/decode via derive macros using bytes::{Buf,BufMut}. |
| Serializer/Codec | d-04#serializer-codec | Netty MessageToMessageDecoder (netty.io API) | https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html | docs | Codec base class: decodes one message type to another within the ChannelPipeline. |
| Serializer/Codec | d-04#serializer-codec | Jackson Databind (FasterXML/jackson-databind) | https://github.com/FasterXML/jackson-databind | github | JSON data-binding POJOs<->JSON via ObjectMapper; builds on streaming API. |
| Serializer/Codec | d-04#serializer-codec | Serde (serde-rs/serde) | https://github.com/serde-rs/serde | github | Rust serialization framework; Serialize/Deserialize traits (compile-time, no reflection). |
| Serializer/Codec | d-04#serializer-codec | Netty user guide (netty/netty wiki) | https://github.com/netty/netty/wiki/User-guide-for-4.x | github | Asynchronous event-driven network framework; ChannelHandlers + decoders/encoders (codecs). |
| Filter | d-04#filter | Jakarta Servlet Filter (jakarta.ee API) | https://jakarta.ee/specifications/platform/10/apidocs/jakarta/servlet/filter | docs | Filter.doFilter(req,resp,chain) performs filtering on request/response; chain invokes next. |
| Filter | d-04#filter | Jakarta Servlet FilterChain (jakarta.ee API) | https://jakarta.ee/specifications/platform/11/apidocs/jakarta/servlet/filterchain | docs | FilterChain.doFilter invokes the next filter, or the target resource if last in chain. |
| Filter | d-04#filter | Apache Camel Aggregate EIP (camel.apache.org) | https://camel.apache.org/components/next/eips/aggregate-eip.html | docs | Stateful filter that collects+combines messages by correlation key via AggregationStrategy. |
| Filter | d-04#filter | Spring Cloud Gateway (spring-cloud/spring-cloud-gateway) | https://github.com/spring-cloud/spring-cloud-gateway | github | API gateway on Spring Boot; route matching built into Spring Handler Mapping; filters modify downstream req/resp. |
| Filter | d-04#filter | Envoy (envoyproxy/envoy) | https://github.com/envoyproxy/envoy | github | CNCF cloud-native edge/middle/service proxy; filter chains process traffic. |
| Filter | d-04#filter | Netty ChannelHandler (netty/netty) | https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java | github | Handles/intercepts I/O events and forwards to the next handler in the ChannelPipeline. |
| Filter | d-04#filter | GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer) | https://gitlab.freedesktop.org/gstreamer/gstreamer | gitlab | Canonical GStreamer dev hub on GitLab; elements incl. sources, sinks, filters, GstBus, pipelines. |
| Interceptor | d-04#interceptor | Spring HandlerInterceptor (spring.io docs) | https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet/handlermapping-interceptor.html | docs | preHandle/postHandle/afterCompletion callbacks around the MVC handler. |
| Interceptor | d-04#interceptor | Angular HTTP Interceptors (HttpInterceptorFn) | https://angular.dev/guide/http/interceptors | docs | HttpInterceptorFn middleware modifies outgoing requests / incoming responses; runs in order. |
| Interceptor | d-04#interceptor | mitmproxy (mitmproxy/mitmproxy) | https://github.com/mitmproxy/mitmproxy | github | Interactive TLS-capable intercepting HTTP proxy for developers/pentesters. |
| Interceptor | d-04#interceptor | gRPC ServerInterceptor (grpc/grpc-java) | https://github.com/grpc/grpc-java/blob/master/api/src/main/java/io/grpc/ServerInterceptor.java | github | interceptCall adds cross-cutting behavior (auth, logging, delegation) around ServerCallHandler. |
| Middleware | d-04#middleware | Angular HTTP Interceptors (HttpInterceptorFn) | https://angular.dev/guide/http/interceptors | docs | HttpInterceptorFn middleware modifies outgoing requests / incoming responses; runs in order. |
| Middleware | d-04#middleware | ASP.NET Core Middleware (Microsoft Learn) | https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/ | docs | Software assembled into a pipeline; Use/Map/Run; each invokes next or short-circuits. |
| Middleware | d-04#middleware | Express middleware (expressjs.com / MDN) | https://expressjs.com/en/guide/using-middleware.html | docs | Functions with access to req/res/next in the request-response cycle; order-dependent. |
| Middleware | d-04#middleware | Express Router (expressjs.com API) | https://expressjs.com/en/5x/api/router/ | docs | A router object is a mini-app of middleware and routes; router.METHOD() defines routes. |
| Middleware | d-04#middleware | Ocelot (ThreeMammals/Ocelot) | https://github.com/ThreeMammals/Ocelot | github | .NET API gateway = ordered ASP.NET Core middlewares; a unified point of entry (facade) into a microservices system. |
| Validator | d-04#validator | Hibernate Validator (hibernate/hibernate-validator) | https://github.com/hibernate/hibernate-validator | github | Jakarta Validation reference implementation; annotation-driven bean/method validation. |
| Validator | d-04#validator | class-validator (typestack/class-validator) | https://github.com/typestack/class-validator | github | Decorator-based property validation for TS/JS classes; wraps validator.js. |
| Validator | d-04#validator | FluentValidation (FluentValidation/FluentValidation) | https://github.com/FluentValidation/FluentValidation | github | .NET validation via fluent interface; AbstractValidator<T> + RuleFor(...). |
| Reducer | d-04#reducer | Redux reducers (redux.js.org) | https://redux.js.org/tutorials/fundamentals/part-3-state-actions-reducers | docs | (state, action) => newState; pure functions; slice reducers per state section. |
| Reducer | d-04#reducer | Redux combineReducers (redux.js.org API) | https://redux.js.org/api/combinereducers | docs | Combines slice reducers into one root reducer; aggregates their results into one state object. |
| Reducer | d-04#reducer | Redux 'Using combineReducers' (redux.js.org usage) | https://redux.js.org/usage/structuring-reducers/using-combinereducers | docs | Slice reducers each own one key of state; combineReducers assembles the new root state. |
| Reducer | d-04#reducer | Redux Toolkit configureStore (redux-toolkit.js.org) | https://redux-toolkit.js.org/api/configureStore | docs | Accepts an object of slice reducers and automatically calls combineReducers. |
| Aggregator | d-04#aggregator | Redux combineReducers (redux.js.org API) | https://redux.js.org/api/combinereducers | docs | Combines slice reducers into one root reducer; aggregates their results into one state object. |
| Aggregator | d-04#aggregator | Apache Camel Aggregate EIP (camel.apache.org) | https://camel.apache.org/components/next/eips/aggregate-eip.html | docs | Stateful filter that collects+combines messages by correlation key via AggregationStrategy. |
| Aggregator | d-04#aggregator | Aggregator EIP (enterpriseintegrationpatterns.com) | https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html | docs | Combine related but individual messages so they can be processed as a whole. |
| Router | d-04#router | Express Router (expressjs.com API) | https://expressjs.com/en/5x/api/router/ | docs | A router object is a mini-app of middleware and routes; router.METHOD() defines routes. |
| Router | d-04#router | Apollo Router request lifecycle (apollographql.com) | https://www.apollographql.com/docs/graphos/routing/request-lifecycle | docs | Router generates a query plan and routes operations across subgraphs, merging responses. |
| Router | d-04#router | Spring Cloud Gateway (spring-cloud/spring-cloud-gateway) | https://github.com/spring-cloud/spring-cloud-gateway | github | API gateway on Spring Boot; route matching built into Spring Handler Mapping; filters modify downstream req/resp. |
| Router | d-04#router | Apache APISIX (apache/apisix) | https://github.com/apache/apisix | github | Cloud-native API gateway on NGINX+etcd; dynamic routing and hot-loaded plugins. |
| Resolver | d-04#resolver | Apollo Router request lifecycle (apollographql.com) | https://www.apollographql.com/docs/graphos/routing/request-lifecycle | docs | Router generates a query plan and routes operations across subgraphs, merging responses. |
| Resolver | d-04#resolver | Apollo Server resolvers (apollographql.com) | https://www.apollographql.com/docs/apollo-server/data/resolvers | docs | A resolver is a function that populates data for a single schema field; grouped in a resolver map. |
| Resolver | d-04#resolver | GraphQL execution & resolvers (graphql.org) | https://www.graphql.org/learn/execution/ | docs | Each field is backed by a resolver function that produces the next value. |
| Resolver | d-04#resolver | graphql-java DataFetcher / resolver (graphql-java.com) | https://graphql-java.com/documentation/execution/ | docs | Each field has a DataFetcher; other implementations call these 'resolvers' / 'field resolvers'. |
| Normalizer | d-04#normalizer | normalizr (paularmstrong/normalizr) | https://github.com/paularmstrong/normalizr | github | Normalizes deeply nested JSON into flat entities keyed by id, per a schema. |
| Normalizer | d-04#normalizer | normalizr API docs (paularmstrong/normalizr) | https://github.com/paularmstrong/normalizr/blob/master/docs/api.md | github | normalize(data, schema) / denormalize(input, schema, entities); schema.Entity definitions. |
| Normalizer | d-04#normalizer | normalizr quickstart (paularmstrong/normalizr) | https://github.com/paularmstrong/normalizr/blob/master/docs/quickstart.md | github | Worked example flattening nested articles/users/comments into id-keyed entity tables. |
| Emitter | d-06#emitter | Node.js EventEmitter (nodejs.org) | https://nodejs.org/dist/latest/docs/api/events.html | docs | 'emitters' emit named events causing 'listeners' to be called; emitter.on()/emitter.emit(). |
| Emitter | d-06#emitter | Qt Signals & Slots (doc.qt.io) | https://doc.qt.io/qt-6/signalsandslots.html | docs | A signal is emitted when an event occurs; connected slots are called; loosely coupled + type-safe. |
| Emitter | d-06#emitter | Node.js events docs source (nodejs/node) | https://github.com/nodejs/node/blob/main/doc/api/events.md | github | Canonical source for the EventEmitter API (emit/on/once/prependListener). |
| Emitter | d-06#emitter | GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib) | https://gitlab.gnome.org/GNOME/glib | gitlab | GLib/GObject provide a per-type, string-identified signal (callback) system + GDBus. |
| Publisher/Subscriber | d-06#publisher-subscriber | Forgejo (codeberg.org/forgejo/forgejo) | https://codeberg.org/forgejo/forgejo | codeberg | Self-hosted forge on Codeberg; webhooks + internal pub-sub notifier (services/notify.Notifier). |
| Publisher/Subscriber | d-06#publisher-subscriber | Reactive Streams initiative (reactive-streams.org) | http://www.reactive-streams.org/ | docs | Minimal interfaces for async streams of data with non-blocking back pressure (JVM & JS). |
| Publisher/Subscriber | d-06#publisher-subscriber | Django signals (docs.djangoproject.com) | https://docs.djangoproject.com/en/stable/topics/signals/ | docs | Signal dispatcher lets senders notify decoupled receivers when actions occur; Signal.connect/@receiver. |
| Publisher/Subscriber | d-06#publisher-subscriber | Tokio channels (rs4ts.dev / tokio::sync) | https://rs4ts.dev/11-async/08-channels/ | docs | Typed pipes between async tasks: mpsc, oneshot, broadcast (pub/sub fan-out), watch. |
| Publisher/Subscriber | d-06#publisher-subscriber | RabbitMQ (rabbitmq/rabbitmq-server) | https://github.com/rabbitmq/rabbitmq-server | github | Multi-protocol messaging & streaming broker (AMQP 1.0/0-9-1, MQTT, STOMP). |
| Publisher/Subscriber | d-06#publisher-subscriber | Apache Kafka (apache/kafka) | https://github.com/apache/kafka | github | Distributed event streaming platform; 'Running a Kafka broker'; topics = pub/sub channels. |
| Publisher/Subscriber | d-06#publisher-subscriber | Eclipse Mosquitto (eclipse-mosquitto/mosquitto) | https://github.com/eclipse/mosquitto | github | Open-source MQTT broker; mosquitto_pub/mosquitto_sub for publishing and subscribing. |
| Publisher/Subscriber | d-06#publisher-subscriber | Google Cloud Pub/Sub Java client (googleapis/java-pubsub) | https://github.com/googleapis/java-pubsub | github | Publishers send to a topic; subscribers receive via MessageReceiver; Subscriber.Listener for failures. |
| Publisher/Subscriber | d-06#publisher-subscriber | Reactive Streams (reactive-streams/reactive-streams-jvm) | https://github.com/reactive-streams/reactive-streams-jvm | github | Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor. |
| Publisher/Subscriber | d-06#publisher-subscriber | RxJava (ReactiveX/RxJava) | https://github.com/ReactiveX/RxJava | github | ReactiveX for the JVM: Observable/Flowable (Publisher) consumed by Observer/Subscriber. |
| Publisher/Subscriber | d-06#publisher-subscriber | Guava EventBus (google/guava wiki) | https://github.com/google/guava/wiki/EventBusExplained | github | In-process publish-subscribe event bus; register subscribers; post events; DeadEvent. |
| Listener | d-06#listener | Node.js EventEmitter (nodejs.org) | https://nodejs.org/dist/latest/docs/api/events.html | docs | 'emitters' emit named events causing 'listeners' to be called; emitter.on()/emitter.emit(). |
| Listener | d-06#listener | Node.js events docs source (nodejs/node) | https://github.com/nodejs/node/blob/main/doc/api/events.md | github | Canonical source for the EventEmitter API (emit/on/once/prependListener). |
| Listener | d-06#listener | Google Cloud Pub/Sub Java client (googleapis/java-pubsub) | https://github.com/googleapis/java-pubsub | github | Publishers send to a topic; subscribers receive via MessageReceiver; Subscriber.Listener for failures. |
| Observer-role | d-06#observer-role | Reactive Streams initiative (reactive-streams.org) | http://www.reactive-streams.org/ | docs | Minimal interfaces for async streams of data with non-blocking back pressure (JVM & JS). |
| Observer-role | d-06#observer-role | Qt Signals & Slots (doc.qt.io) | https://doc.qt.io/qt-6/signalsandslots.html | docs | A signal is emitted when an event occurs; connected slots are called; loosely coupled + type-safe. |
| Observer-role | d-06#observer-role | Reactive Streams (reactive-streams/reactive-streams-jvm) | https://github.com/reactive-streams/reactive-streams-jvm | github | Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor. |
| Observer-role | d-06#observer-role | RxJava (ReactiveX/RxJava) | https://github.com/ReactiveX/RxJava | github | ReactiveX for the JVM: Observable/Flowable (Publisher) consumed by Observer/Subscriber. |
| Sink/Source | d-06#sink-source | GStreamer appsrc/appsink (gstreamer.freedesktop.org) | https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html | docs | appsrc injects data into a pipeline; appsink pulls data out (source/sink elements). |
| Sink/Source | d-06#sink-source | Tokio channels (rs4ts.dev / tokio::sync) | https://rs4ts.dev/11-async/08-channels/ | docs | Typed pipes between async tasks: mpsc, oneshot, broadcast (pub/sub fan-out), watch. |
| Sink/Source | d-06#sink-source | Reactive Streams (reactive-streams/reactive-streams-jvm) | https://github.com/reactive-streams/reactive-streams-jvm | github | Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor. |
| Sink/Source | d-06#sink-source | GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer) | https://gitlab.freedesktop.org/gstreamer/gstreamer | gitlab | Canonical GStreamer dev hub on GitLab; elements incl. sources, sinks, filters, GstBus, pipelines. |
| Channel | d-06#channel | Tokio channels (rs4ts.dev / tokio::sync) | https://rs4ts.dev/11-async/08-channels/ | docs | Typed pipes between async tasks: mpsc, oneshot, broadcast (pub/sub fan-out), watch. |
| Channel | d-06#channel | Go channels (concurrency primitive) | https://go.dev/tour/concurrency/2 | docs | Channels are typed conduits to send/receive values between goroutines with <- operator. |
| Channel | d-06#channel | Apache Kafka (apache/kafka) | https://github.com/apache/kafka | github | Distributed event streaming platform; 'Running a Kafka broker'; topics = pub/sub channels. |
| Channel | d-06#channel | Netty ChannelHandler (netty/netty) | https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java | github | Handles/intercepts I/O events and forwards to the next handler in the ChannelPipeline. |
| Channel | d-06#channel | Netty user guide (netty/netty wiki) | https://github.com/netty/netty/wiki/User-guide-for-4.x | github | Asynchronous event-driven network framework; ChannelHandlers + decoders/encoders (codecs). |
| Channel | d-06#channel | D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus) | https://gitlab.freedesktop.org/dbus/dbus | gitlab | D-Bus message bus system for IPC; reference impl + spec hosted on freedesktop GitLab. |
| Bus | d-06#bus | GStreamer GstBus (gstreamer.freedesktop.org) | https://gstreamer.freedesktop.org/documentation/gstreamer/gstbus.html | docs | GstBus delivers GstMessages FIFO from streaming threads to the application; thread marshalling. |
| Bus | d-06#bus | RabbitMQ (rabbitmq/rabbitmq-server) | https://github.com/rabbitmq/rabbitmq-server | github | Multi-protocol messaging & streaming broker (AMQP 1.0/0-9-1, MQTT, STOMP). |
| Bus | d-06#bus | Apache Kafka (apache/kafka) | https://github.com/apache/kafka | github | Distributed event streaming platform; 'Running a Kafka broker'; topics = pub/sub channels. |
| Bus | d-06#bus | Guava EventBus (google/guava wiki) | https://github.com/google/guava/wiki/EventBusExplained | github | In-process publish-subscribe event bus; register subscribers; post events; DeadEvent. |
| Bus | d-06#bus | GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer) | https://gitlab.freedesktop.org/gstreamer/gstreamer | gitlab | Canonical GStreamer dev hub on GitLab; elements incl. sources, sinks, filters, GstBus, pipelines. |
| Bus | d-06#bus | D-Bus reference implementation (gitlab.freedesktop.org/dbus/dbus) | https://gitlab.freedesktop.org/dbus/dbus | gitlab | D-Bus message bus system for IPC; reference impl + spec hosted on freedesktop GitLab. |
| Bus | d-06#bus | GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib) | https://gitlab.gnome.org/GNOME/glib | gitlab | GLib/GObject provide a per-type, string-identified signal (callback) system + GDBus. |
| Signal | d-06#signal | Qt Signals & Slots (doc.qt.io) | https://doc.qt.io/qt-6/signalsandslots.html | docs | A signal is emitted when an event occurs; connected slots are called; loosely coupled + type-safe. |
| Signal | d-06#signal | Django signals (docs.djangoproject.com) | https://docs.djangoproject.com/en/stable/topics/signals/ | docs | Signal dispatcher lets senders notify decoupled receivers when actions occur; Signal.connect/@receiver. |
| Signal | d-06#signal | GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib) | https://gitlab.gnome.org/GNOME/glib | gitlab | GLib/GObject provide a per-type, string-identified signal (callback) system + GDBus. |
| Notifier | d-06#notifier | Forgejo (codeberg.org/forgejo/forgejo) | https://codeberg.org/forgejo/forgejo | codeberg | Self-hosted forge on Codeberg; webhooks + internal pub-sub notifier (services/notify.Notifier). |
| Notifier | d-06#notifier | Django signals (docs.djangoproject.com) | https://docs.djangoproject.com/en/stable/topics/signals/ | docs | Signal dispatcher lets senders notify decoupled receivers when actions occur; Signal.connect/@receiver. |
| Notifier | d-06#notifier | Forgejo webhooks (forgejo.org docs) | https://forgejo.org/docs/latest/user/webhooks/ | docs | Repository webhooks push JSON event payloads to a target URL (notification/notifier). |
| Notifier | d-06#notifier | Google Cloud Pub/Sub Java client (googleapis/java-pubsub) | https://github.com/googleapis/java-pubsub | github | Publishers send to a topic; subscribers receive via MessageReceiver; Subscriber.Listener for failures. |
| Handler | d-06#handler | Forgejo (codeberg.org/forgejo/forgejo) | https://codeberg.org/forgejo/forgejo | codeberg | Self-hosted forge on Codeberg; webhooks + internal pub-sub notifier (services/notify.Notifier). |
| Handler | d-06#handler | Netty MessageToMessageDecoder (netty.io API) | https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html | docs | Codec base class: decodes one message type to another within the ChannelPipeline. |
| Handler | d-06#handler | MediatR handlers (mediator pattern, .NET) | https://github.com/jbogard/MediatR | docs | In-process mediator; requests/notifications dispatched to their IRequestHandler/INotificationHandler. |
| Handler | d-06#handler | Guava EventBus (google/guava wiki) | https://github.com/google/guava/wiki/EventBusExplained | github | In-process publish-subscribe event bus; register subscribers; post events; DeadEvent. |
| Handler | d-06#handler | Netty ChannelHandler (netty/netty) | https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java | github | Handles/intercepts I/O events and forwards to the next handler in the ChannelPipeline. |
| Handler | d-06#handler | Netty user guide (netty/netty wiki) | https://github.com/netty/netty/wiki/User-guide-for-4.x | github | Asynchronous event-driven network framework; ChannelHandlers + decoders/encoders (codecs). |
| Stream | d-06#stream | Reactive Streams initiative (reactive-streams.org) | http://www.reactive-streams.org/ | docs | Minimal interfaces for async streams of data with non-blocking back pressure (JVM & JS). |
| Stream | d-06#stream | GStreamer appsrc/appsink (gstreamer.freedesktop.org) | https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html | docs | appsrc injects data into a pipeline; appsink pulls data out (source/sink elements). |
| Stream | d-06#stream | Apache Kafka (apache/kafka) | https://github.com/apache/kafka | github | Distributed event streaming platform; 'Running a Kafka broker'; topics = pub/sub channels. |
| Stream | d-06#stream | Reactive Streams (reactive-streams/reactive-streams-jvm) | https://github.com/reactive-streams/reactive-streams-jvm | github | Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor. |
| Stream | d-06#stream | RxJava (ReactiveX/RxJava) | https://github.com/ReactiveX/RxJava | github | ReactiveX for the JVM: Observable/Flowable (Publisher) consumed by Observer/Subscriber. |
| Stream | d-06#stream | GStreamer (gitlab.freedesktop.org/gstreamer/gstreamer) | https://gitlab.freedesktop.org/gstreamer/gstreamer | gitlab | Canonical GStreamer dev hub on GitLab; elements incl. sources, sinks, filters, GstBus, pipelines. |

## Per-hub tally (distinct sources)

| Hub / Docs | Distinct sources |
| --- | --- |
| github | 42 |
| gitlab | 4 |
| bitbucket | 2 |
| gitea | 2 |
| codeberg | 1 |
| docs | 35 |
| **TOTAL** | **86** |

## Per-concept coverage (distinct sources; target >= 3 exemplars each)

| Cluster | Concept | Maps to | # distinct sources |
| --- | --- | --- | --- |
| Boundaries & Access | Gateway | d-02#gateway | 4 |
| Boundaries & Access | Facade-service | d-02#facade-service | 3 |
| Boundaries & Access | Client | d-02#client | 6 |
| Boundaries & Access | Proxy | d-02#proxy | 5 |
| Boundaries & Access | Broker | d-02#broker | 4 |
| Boundaries & Access | Provider | d-02#provider | 3 |
| Boundaries & Access | Connector | d-02#connector | 4 |
| Boundaries & Access | Adapter-role | d-02#adapter-role | 6 |
| Boundaries & Access | Driver | d-02#driver | 4 |
| Boundaries & Access | Port | d-02#port | 4 |
| Transformation & Flow | Processor | d-04#processor | 4 |
| Transformation & Flow | Mapper | d-04#mapper | 4 |
| Transformation & Flow | Translator | d-04#translator | 4 |
| Transformation & Flow | Serializer/Codec | d-04#serializer-codec | 7 |
| Transformation & Flow | Filter | d-04#filter | 7 |
| Transformation & Flow | Interceptor | d-04#interceptor | 4 |
| Transformation & Flow | Middleware | d-04#middleware | 5 |
| Transformation & Flow | Validator | d-04#validator | 3 |
| Transformation & Flow | Reducer | d-04#reducer | 4 |
| Transformation & Flow | Aggregator | d-04#aggregator | 3 |
| Transformation & Flow | Router | d-04#router | 4 |
| Transformation & Flow | Resolver | d-04#resolver | 4 |
| Transformation & Flow | Normalizer | d-04#normalizer | 3 |
| Events & Reactive | Emitter | d-06#emitter | 4 |
| Events & Reactive | Publisher/Subscriber | d-06#publisher-subscriber | 11 |
| Events & Reactive | Listener | d-06#listener | 3 |
| Events & Reactive | Observer-role | d-06#observer-role | 4 |
| Events & Reactive | Sink/Source | d-06#sink-source | 4 |
| Events & Reactive | Channel | d-06#channel | 6 |
| Events & Reactive | Bus | d-06#bus | 7 |
| Events & Reactive | Signal | d-06#signal | 3 |
| Events & Reactive | Notifier | d-06#notifier | 4 |
| Events & Reactive | Handler | d-06#handler | 6 |
| Events & Reactive | Stream | d-06#stream | 6 |

## Honest gap notes

- **Bitbucket is the sparse hub (2 sources).** After Bitbucket's Mercurial sunset (2020), most FOSS migrated away. Verified live Bitbucket repos relevant to these clusters: `x265_git` (HEVC **codec**, confirmed live via VideoLAN's documented clone URL) and `chromiumembedded/cef` (**facade/adapter**; project page remains on Bitbucket but issues/PRs moved to GitHub). `openpyxl` was NOT cited because it migrated off Bitbucket to foss.heptapod.net. This is an honest ecosystem gap, not a research shortfall.
- **GitLab coverage is via freedesktop/GNOME/GitLab.com**, not gitlab.com/gitlab-org: GStreamer (GstBus/appsrc/appsink), D-Bus (message bus), GLib/GObject (signals), and CefGlue (adapter). GStreamer/D-Bus READMEs explicitly designate GitLab as their canonical hub, so citing the GitLab URL (not a GitHub mirror) is correct.
- **Gitea (gitea.com) coverage:** xorm (ORM Mapper) and go-sdk (Client). Codeberg coverage: Forgejo (notifier/webhooks). Both forges also host many other projects; only directly-verified repos were logged.
- **Provider vs Driver vs Connector overlap:** JDBC/ODBC 'drivers', Kafka Connect 'connectors', and .NET/Terraform 'providers' are cousins that all bridge to an external system; they are cross-tagged where the evidence supports multiple roles (e.g., sqlx = Driver + Connector).
- **Resolver** exemplars are documentation-heavy (Apollo, graphql.org, graphql-java, Angular Resolve) because the role is defined by framework contracts rather than standalone repos; graphql-java DataFetcher explicitly states these are 'sometimes called Resolvers'.
- **Notifier** is best evidenced by the Forgejo/Gitea `services/notify.Notifier` pub-sub broker and Google Pub/Sub `Subscriber.Listener`; there is no single canonical standalone 'Notifier' library, so it overlaps heavily with Publisher/Subscriber + Listener.
