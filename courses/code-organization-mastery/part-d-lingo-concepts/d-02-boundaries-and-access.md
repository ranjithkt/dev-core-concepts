---
title: "Boundaries & Access: The Cast That Guards the Edges"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-02"
summary: "Ten job titles for the components that live at your system's edges — Gateway, Port, Adapter, Driver, and friends — each defined by what it faces, what it promises, and the patterns it's built from."
---

[← Prev: Execution & Orchestration](d-01-execution-and-orchestration.md) · **D · Lingo & Role Concepts → Boundaries & Access** · [Next: Data & State →](d-03-data-and-state.md)

# 🚪 Boundaries & Access

Every system has a **skin**. On one side is *your* code — the domain, the rules, the stuff that makes the business the business. On the other side is *everyone else's* code — databases, payment APIs, message queues, browsers, devices. The characters in this file are the **border guards, translators, and diplomats** 🛂 who live exactly on that skin and manage every crossing. In the [software city](../00-start-here/00-02-the-big-picture-map.md), if Execution & Orchestration were the crews *doing the work* downtown, Boundaries & Access are the **customs officers at the city gates** — deciding who gets in, translating their language, and making sure nobody smuggles a raw `SqlException` into the town square.

This is the cluster [Hexagonal architecture](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) is *built* to name. Its whole thesis is that the domain should touch the outside world only through **ports** it owns, staffed by **adapters** it doesn't care about — and that dependencies always point *inward*, the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) 🎯. So the two most load-bearing roles here — **[Port](#port)** and **[Adapter-role](#adapter-role)** — aren't just lingo; they're the vocabulary of an entire architectural style. The other eight are the specialized guards you post at particular gates.

> 🧠 The mantra for this cluster: **name the role by what it faces and what it promises, not by where it sits in the folder tree.** A `Proxy` and a `Gateway` can live one directory apart and look identical in a stack trace — but one fronts *one* target with the *same* interface, and the other fronts *many* services with a *new* one. Same street, different job. 🕵️

Every entry ends with its **Pattern-DNA** — the [Part C](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) patterns that actually implement the title. Remember the two-grain rule: **[Lens 5](../00-start-here/00-03-the-decomposition-method.md) picks the role name; [Lens 6](../00-start-here/00-03-the-decomposition-method.md) staffs it with patterns.** 🎬

## 🧭 How to choose among these

Read the **"question it answers"** column until one clicks. Every role here answers a different question about *crossing a boundary*:

| Role | In one line | The question it answers | Pattern-DNA (Part C) | Don't confuse with |
| --- | --- | --- | --- | --- |
| **[Gateway](#gateway)** | one front door for many services | ***Where* do requests enter?** | [Facade](../part-c-design-patterns/c-02-structural.md#facade) + [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) | Proxy (fronts *one* target) |
| **[Facade-service](#facade-service)** | simple API over a messy subsystem | ***How* do I use this mess simply?** | [Facade](../part-c-design-patterns/c-02-structural.md#facade) + [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) | Adapter (converts vs simplifies) |
| **[Client](#client)** | our handle to *their* remote API | ***How* do we call them?** | [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) + [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [Facade](../part-c-design-patterns/c-02-structural.md#facade) | Driver (protocol-level) |
| **[Proxy](#proxy)** | transparent stand-in, same interface | **Intercept access *invisibly*?** | [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) | Decorator (adds features, not access control) |
| **[Broker](#broker)** | intermediary among many peers | ***Who* routes messages between us?** | [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) + [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) | Gateway (routes *requests*, not events) |
| **[Provider](#provider)** | pluggable capability behind a contract | ***Which* implementation supplies this?** | [Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) + [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [DI](../part-c-design-patterns/c-01-creational.md#dependency-injection) | Driver (a provider *of* a backend) |
| **[Connector](#connector)** | configured bridge to a data system | ***How* does data cross the boundary?** | [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) + [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) | Driver (speaks the raw protocol) |
| **[Adapter-role](#adapter-role)** | makes an outsider fit our port | ***How* do I plug this in?** | [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) | Port (the socket it plugs into) |
| **[Driver](#driver)** | standard API over one native protocol | ***How* do we speak the wire?** | [Bridge](../part-c-design-patterns/c-02-structural.md#bridge) + [Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory) | Connector (a driver + config + lifecycle) |
| **[Port](#port)** | interface the domain owns | ***What* does the core need from outside? | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [DI](../part-c-design-patterns/c-01-creational.md#dependency-injection) | Adapter-role (the plug, not the socket) |

> 🍕 These co-occur constantly. A single request might hit a **Gateway**, get forwarded by a **Proxy** sidecar, land on a **Facade-service** that calls a **Port**, whose **Adapter** uses a **Client**, which sits on a **Driver**. That's not redundancy — it's a chain of boundaries, each named for the crossing it owns. Naming each one correctly is what lets you open a stack trace and *know where you are*.

---

## Gateway

**🎯 TL;DR:** The **city's main gate** 🏰 — one front door that fronts *many* backend services and enforces the cross-cutting toll (routing, auth, rate-limiting, TLS termination) so each service doesn't have to. N clients → 1 gateway → M services.

**✅ Use when** many clients must reach many services and you want **one place** to enforce policy, compose/aggregate calls, and decouple clients from your internal topology (an API gateway, ingress, edge service, or BFF). **🚫 not when** you're fronting a *single* object/service with the *same* interface — that's a [Proxy](#proxy) — or when it's an in-process simplification — that's a [Facade-service](#facade-service). The cardinal sin is letting business logic creep in: the moment the gateway *decides* things instead of *routing* them, you've built a distributed monolith with a god-object at the door. 😱

**🧩 Structure:** a routing table (path/host → upstream) wrapped in a filter/plugin pipeline that runs policy before and after forwarding — **policy in, business logic out**.

```csharp
// A gateway filter is one link in the pre/post policy chain (Chain of Responsibility).
public interface IGatewayFilter
{
    Task<Response> InvokeAsync(Request req, Func<Request, Task<Response>> next, CancellationToken ct);
}

// The GATEWAY: match the request to an upstream, then run it through the policy pipeline.
// It routes and enforces — it never computes a domain answer itself.
public sealed class ApiGateway(IReadOnlyList<Route> routes, IReadOnlyList<IGatewayFilter> filters)
{
    public Task<Response> HandleAsync(Request req, CancellationToken ct)
    {
        var route = routes.First(r => r.Matches(req.Path));    // routing table: N clients -> M services
        Func<Request, Task<Response>> forward = r => route.Upstream.SendAsync(r, ct);

        // Fold the filters around the forward call: auth -> rate-limit -> ... -> upstream.
        foreach (var filter in filters.Reverse())
        {
            var next = forward;
            forward = r => filter.InvokeAsync(r, next, ct);
        }
        return forward(req);
    }
}
```

**Takeaway:** the gateway owns *where requests go* and *what policy they pass through* — nothing about *what the answer means*. That discipline is the entire difference between an edge service and a swamp.

**🧬 Related (Pattern-DNA):** a **[Facade](../part-c-design-patterns/c-02-structural.md#facade)** at the network edge (one door over many services) + **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** (client protocol ↔ upstream protocols) + a **[Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)** filter pipeline; its close cousin is the reverse-**[Proxy](#proxy)**. Picked by [Lens 5](../00-start-here/00-03-the-decomposition-method.md), staffed by [Lens 6](../00-start-here/00-03-the-decomposition-method.md).

**⚠️ Pitfalls:** business logic accretes → distributed monolith / god-object; no HA → single point of failure; the "smart gateway, dumb services" anti-pattern that hollows out the services behind it.

**🌍 Exemplars:** [Kong Gateway](https://github.com/Kong/kong) · [Spring Cloud Gateway](https://github.com/spring-cloud/spring-cloud-gateway) · [Ocelot (.NET)](https://github.com/ThreeMammals/Ocelot) · [Apache APISIX](https://github.com/apache/apisix).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); routes to services fronted by a [Facade-service](#facade-service); contrast with the single-target [Proxy](#proxy) and the event-routing [Broker](#broker).

---

## Facade Service

**🎯 TL;DR:** The **hotel concierge** 🛎️ — one calm, coherent desk in front of a chaotic back-of-house. It exposes a simplified, unified API over a complex subsystem and hides all the moving parts. It *simplifies*; it does not *convert* or *add* behavior.

**✅ Use when** clients need **one stable, coarse-grained API** over messy or many-part internals (an application service over aggregates, an aggregator over several downstreams). **🚫 not when** you need to *change* an interface to match a contract — that's an [Adapter-role](#adapter-role) (facade simplifies, adapter converts) — or when the simplification spans the *network* across many services — that's a [Gateway](#gateway).

**🧩 Structure:** a single object that delegates coarse operations down to fine-grained subsystem parts, adding **no new behavior** — only a friendlier surface.

```csharp
// The subsystem: three fiddly collaborators the caller shouldn't have to orchestrate.
// (IInventory, IPricing, IWarehouse elided — each has its own narrow, awkward API.)

// The FACADE-SERVICE: one coarse operation ("place order") over the messy internals.
// It coordinates and simplifies; it invents no domain rules of its own.
public sealed class OrderingFacade(IInventory inventory, IPricing pricing, IWarehouse warehouse)
{
    public async Task<OrderConfirmation> PlaceOrderAsync(Cart cart, CancellationToken ct)
    {
        await inventory.ReserveAsync(cart.Lines, ct);        // subsystem part 1
        var total = pricing.Quote(cart);                     // subsystem part 2
        var pick  = await warehouse.ScheduleAsync(cart, ct); // subsystem part 3
        return new OrderConfirmation(pick.Id, total);        // one tidy result
    }
}

// Callers see one method, not three subsystems.
var confirmation = await ordering.PlaceOrderAsync(cart, ct);
```

**Takeaway:** the facade's value is *subtraction* — it removes the caller's need to know the subsystem's shape. If it starts *adding* rules, it's quietly becoming a god-class, not a door.

**🧬 Related (Pattern-DNA):** it *is* the **[Facade](../part-c-design-patterns/c-02-structural.md#facade)** pattern, promoted to a named service; when it aggregates several collaborators it borrows **[Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)**. In [Hexagonal](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) terms it's the application core's inbound face.

**⚠️ Pitfalls:** a leaky facade that exposes subsystem types (defeats the point); a facade that swells into a god-class; putting logic that belongs *in* the subsystem into the door.

**🌍 Exemplars:** [Ocelot](https://github.com/ThreeMammals/Ocelot) · [Chromium Embedded Framework](https://bitbucket.org/chromiumembedded/cef) · [Hexagonal Spring reference](https://github.com/emedina/hexagonal-spring-ref-app).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); the network-scale cousin is the [Gateway](#gateway); contrast with the converting [Adapter-role](#adapter-role).

---

## Client

**🎯 TL;DR:** The **embassy on foreign soil** 🧳 — *our* side's ergonomic handle to *someone else's* remote API. It encapsulates the protocol, auth, serialization, retries, and connection pooling so application code just calls typed methods.

**✅ Use when** you want app code to talk to an external system through a **typed, ergonomic surface** without touching HTTP/wire details (an SDK, API client, or service client). **🚫 not when** you mean the low-level thing that speaks the raw protocol — that's a [Driver](#driver) (a client often *sits on* one) — or when *they* call *us* through a plug-in contract we own — that's a [Provider](#provider). The tell: a **Client** is *us calling them*.

**🧩 Structure:** holds config/credentials + a reusable transport; exposes service methods; converts calls ↔ wire format; owns retries/timeouts/pooling.

```csharp
// A CLIENT wraps the transport and exposes typed methods for a remote API.
// It converts calls <-> wire and owns retries/timeouts — callers never see HTTP.
public sealed class PaymentsClient(HttpClient http)  // HttpClient is pooled & reused, never per-call
{
    public async Task<Charge> ChargeAsync(ChargeRequest req, CancellationToken ct)
    {
        using var resp = await http.PostAsJsonAsync("/v1/charges", req, ct);
        if (!resp.IsSuccessStatusCode)
            // translate transport failure into a domain-friendly error (don't leak raw HTTP)
            throw new PaymentsException((int)resp.StatusCode, await resp.Content.ReadAsStringAsync(ct));

        return (await resp.Content.ReadFromJsonAsync<Charge>(ct))!;
    }
}
```

**Takeaway:** a good client *hides the network*: no raw status codes, no wire types, no per-call socket churn leaking upward. That encapsulation is exactly why you register one and reuse it.

**🧬 Related (Pattern-DNA):** a remote **[Proxy](../part-c-design-patterns/c-02-structural.md#proxy)** (a local stand-in for a remote service) + **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** (calls ↔ wire format) + **[Facade](../part-c-design-patterns/c-02-structural.md#facade)** (one tidy surface over messy HTTP), typically with an **[Object Pool](../part-c-design-patterns/c-01-creational.md#object-pool)** for connection reuse.

**⚠️ Pitfalls:** leaking raw transport exceptions to callers; constructing a new client per call (socket exhaustion — reuse/pool it); embedding business logic in the client.

**🌍 Exemplars:** [AWS SDK for Java 2.x](https://github.com/aws/aws-sdk-java-v2) · [Stripe Java client](https://github.com/stripe/stripe-java) · [Gitea Go SDK](https://gitea.com/gitea/go-sdk).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); frequently the [Adapter-role](#adapter-role) behind an outbound [Port](#port); sits on top of a [Driver](#driver) for protocol-level work.

---

## Proxy

**🎯 TL;DR:** The **body double** 🎭 — a stand-in that shares the target's *exact* interface and forwards calls to it, transparently slipping in behavior (caching, access control, remoting, instrumentation) that the caller never sees.

**✅ Use when** you must intercept access to *one* object/service **without changing its interface** — lazy loading, protection, remoting (a remote stub), or observability. **🚫 not when** you're adding *features* rather than *controlling access* (that's a [Decorator](../part-c-design-patterns/c-02-structural.md#decorator)), or fronting *many* services with a *new* interface (that's a [Gateway](#gateway)). The signature of a proxy: **same interface as the subject.**

**🧩 Structure:** implements the subject's interface, holds a reference to the real subject, and runs pre/post logic around the forward — invisible to the caller.

```csharp
public interface IReport { byte[] Render(int id); }

// A caching PROXY: SAME interface as the real report, so callers can't tell the difference.
// It adds access behavior (a cache) around the forward — the subject stays untouched.
public sealed class CachingReportProxy(IReport inner) : IReport
{
    private readonly Dictionary<int, byte[]> _cache = new();

    public byte[] Render(int id)
    {
        if (_cache.TryGetValue(id, out var hit)) return hit;   // pre: short-circuit
        var result = inner.Render(id);                          // forward to the real subject
        _cache[id] = result;                                   // post: remember it
        return result;
    }
}
```

**Takeaway:** because the proxy *is* an `IReport`, you can slide it in anywhere the real one goes — that interchangeability is the whole trick. Change the interface and it stops being a proxy.

**🧬 Related (Pattern-DNA):** it *is* the **[Proxy](../part-c-design-patterns/c-02-structural.md#proxy)** pattern; it's one of the "[four wrappers everyone confuses](../part-c-design-patterns/c-02-structural.md#adapter)" alongside **[Decorator](../part-c-design-patterns/c-02-structural.md#decorator)** (adds features), **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** (changes interface), and Facade (simplifies). Same shape, different intent: a proxy controls *access*.

**⚠️ Pitfalls:** hidden latency/failure modes behind a transparent call; interface drift between proxy and subject; a proxy that accretes logic it shouldn't own (then it's really a service).

**🌍 Exemplars:** [Envoy](https://github.com/envoyproxy/envoy) · [HAProxy](https://github.com/haproxy/haproxy) · [mitmproxy](https://github.com/mitmproxy/mitmproxy).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the multi-service relative is the [Gateway](#gateway); a remote proxy is the heart of a [Client](#client).

---

## Broker

**🎯 TL;DR:** The **postal sorting office** 📮 — an intermediary that decouples message *producers* from *consumers*, receiving, routing, and delivering events between many parties who never know each other's addresses.

**✅ Use when** producers and consumers must be decoupled in **time, location, and cardinality** — asynchronous, many-to-many messaging (queues, topics, exchanges), possibly with persistence/replay. **🚫 not when** you're routing synchronous *requests* to services (that's a [Gateway](#gateway)) or you have exactly one obvious receiver (just call it). A broker's currency is *messages among peers*, not *commands from above*.

**🧩 Structure:** owns queues/topics/exchanges; accepts publishes; routes by binding/topic; delivers to subscribers; may persist and replay.

```csharp
// A minimal in-memory BROKER: producers publish to a topic; the broker fans out to subscribers.
// Neither side knows the other — the broker owns the routing table (topic -> subscribers).
public sealed class MessageBroker
{
    private readonly Dictionary<string, List<Func<object, Task>>> _subs = new();

    public void Subscribe(string topic, Func<object, Task> handler)
    {
        if (!_subs.TryGetValue(topic, out var list)) _subs[topic] = list = new();
        list.Add(handler);
    }

    public async Task PublishAsync(string topic, object message)
    {
        if (!_subs.TryGetValue(topic, out var handlers)) return;   // no subscribers: drop
        foreach (var handler in handlers.ToList())                 // fan out to all subscribers
            await handler(message);
    }
}
```

**Takeaway:** the producer says "here's an `OrderPlaced` on topic `orders`" and walks away — *who* listens, *how many*, and *when* is entirely the broker's business. That decoupling is the value; the moment the broker starts *interpreting* messages, it's a "smart broker" anti-pattern.

**🧬 Related (Pattern-DNA):** it's the infrastructure behind the **[Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus)** and **[Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub)** patterns, playing **[Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)** among many participants.

**⚠️ Pitfalls:** becoming a business-logic hub ("smart broker, dumb endpoints"); single point of failure without clustering; poison messages and unbounded queues.

**🌍 Exemplars:** [RabbitMQ](https://github.com/rabbitmq/rabbitmq-server) · [Apache Kafka](https://github.com/apache/kafka) · [Eclipse Mosquitto](https://github.com/eclipse/mosquitto).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); contrast with the request-routing [Gateway](#gateway); the message it carries is delivered to a [Handler](d-06-events-and-reactive.md#handler).

---

## Provider

**🎯 TL;DR:** The **power outlet standard** 🔌 — a pluggable implementation that supplies a capability (data, auth, config, resources) behind a **common contract**, selectable at config/runtime. Swap the box behind the socket; callers never notice.

**✅ Use when** you want to swap backends/implementations **without changing callers** — the classic *provider model* / service-provider interface (SPI): a logging provider, an auth provider, a cloud provider plugin. **🚫 not when** you mean *our* handle to *their* API (that's a [Client](#client)) or the raw protocol talker (that's a [Driver](#driver)). A provider is chosen *by us* to supply a capability *to us* — it's a plug-in on our side of the socket.

**🧩 Structure:** implements a provider interface; is registered/discovered and configured; is one of many interchangeable impls resolved through a factory/registry.

```csharp
// The contract every provider must satisfy (the SPI).
public interface IStorageProvider
{
    string Scheme { get; }                                   // e.g. "s3", "azure", "file"
    Task<Stream> OpenReadAsync(string key, CancellationToken ct);
}

// A REGISTRY selects the configured provider by scheme — callers depend on the contract, not the impl.
public sealed class StorageProviderRegistry(IEnumerable<IStorageProvider> providers)
{
    private readonly Dictionary<string, IStorageProvider> _byScheme =
        providers.ToDictionary(p => p.Scheme, StringComparer.OrdinalIgnoreCase);

    public IStorageProvider Resolve(string scheme) =>
        _byScheme.TryGetValue(scheme, out var p) ? p
            : throw new NotSupportedException($"no storage provider for '{scheme}'");
}

// Switching backends is a config change (scheme string) — zero caller edits.
var stream = await registry.Resolve(config.StorageScheme).OpenReadAsync(key, ct);
```

**Takeaway:** the caller asks the registry for "whatever supplies scheme X" and gets a contract, never a concrete type. That indirection is what makes providers hot-swappable — and what makes leaky provider quirks so insidious when they bleed through.

**🧬 Related (Pattern-DNA):** an **[Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory)** family of interchangeable impls + **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (the selected behavior) wired via **[Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection)** and a [Registry](d-03-data-and-state.md#registry).

**⚠️ Pitfalls:** leaky abstraction where provider-specific quirks bleed through; configuration sprawl; a provider that does more than its contract promises.

**🌍 Exemplars:** [Terraform Plugin Framework — Providers](https://developer.hashicorp.com/terraform/plugin/framework/providers) · [Terraform AWS Provider](https://github.com/hashicorp/terraform-provider-aws) · [MongoDB Atlas Provider](https://github.com/mongodb/terraform-provider-mongodbatlas).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); a provider *of* a database is a [Driver](#driver); resolved through a [Registry](d-03-data-and-state.md#registry).

---

## Connector

**🎯 TL;DR:** The **jet bridge** ✈️ between two buildings — a configured, reusable bridge that establishes and manages a link to an external data source/system and *moves data across the boundary* in an explicit direction (source or sink).

**✅ Use when** you integrate with external systems (databases, SaaS, message systems) via a **reusable, configurable data bridge** with managed lifecycle — Kafka Connect source/sink connectors, CDC pipelines. **🚫 not when** you mean the low-level protocol talker underneath (that's a [Driver](#driver) — a connector often *wraps* one) or a typed API handle (that's a [Client](#client)). A connector's job is *data movement with direction and config*, not raw protocol.

**🧩 Structure:** config + credentials + an explicit source/sink direction + schema/format mapping, all managed inside a runtime.

```csharp
// A CONNECTOR moves data across a boundary with an explicit direction and config.
// This is a SOURCE connector: external system -> our stream of records.
public interface ISourceConnector<T>
{
    Task StartAsync(ConnectorConfig config, CancellationToken ct);   // managed lifecycle
    IAsyncEnumerable<T> PollAsync(CancellationToken ct);             // pull records across the boundary
    Task StopAsync();
}

// A sink connector is the mirror image (our stream -> external system); pairing the two
// is how CDC tools stream a database's changes into a topic.
public interface ISinkConnector<T>
{
    Task WriteAsync(IAsyncEnumerable<T> records, CancellationToken ct);
}
```

**Takeaway:** the *direction* (source vs sink) and the *managed lifecycle* (start/poll/stop) are what make it a connector rather than a one-off script — it's a bridge you configure and reuse, not code you rewrite per integration.

**🧬 Related (Pattern-DNA):** an **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** at the data boundary + **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** (swappable format/schema mapping); its source/sink halves are the [Sink Source](d-06-events-and-reactive.md#sink-source) roles.

**⚠️ Pitfalls:** tight coupling to a specific external schema; silent data loss during transform; no backpressure/retry handling.

**🌍 Exemplars:** [Kafka Connect JDBC](https://github.com/confluentinc/kafka-connect-jdbc) · [Debezium (CDC)](https://github.com/debezium/debezium) · [MongoDB Kafka Connector](https://github.com/mongodb/mongo-kafka).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); usually wraps a [Driver](#driver); cousin of the [Adapter-role](#adapter-role).

---

## Adapter Role

**🎯 TL;DR:** The **travel plug adapter** 🔌🌍 — it converts one interface/contract into another so two otherwise-incompatible parties can collaborate. In [Hexagonal](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) terms, it's the **infrastructure implementation of a [Port](#port)**: the outside world on one side, your domain's port on the other.

**✅ Use when** you must bridge an external actor/technology to your application's **[Port](#port)**, or reuse a class whose interface doesn't match what you need. This is the driven (secondary) or driving (primary) adapter of ports-and-adapters. **🚫 not when** you only need to *simplify* a subsystem without changing its contract (that's a [Facade-service](#facade-service)) or *control access* through the same interface (that's a [Proxy](#proxy)). Adapter = **convert to our contract**.

**🧩 Structure:** implements the target interface (the port), wraps the adaptee, and translates calls/data between them. This is where Rust teaches best — a port is a `trait`, an adapter is an `impl`:

```rust
// The PORT (owned by the domain) — see the Port entry below. The domain depends on THIS, not on sqlx.
pub trait OrderRepository {
    fn save(&self, order: &Order) -> Result<(), RepoError>;
}

// The ADAPTER-ROLE: an infrastructure impl of the port. It wraps the adaptee (a DB pool)
// and TRANSLATES the domain call into the technology's call. Dependencies point INWARD:
// this infra type depends on the domain's trait, never the reverse (the Dependency Rule).
pub struct PostgresOrderRepository {
    pool: sqlx::PgPool,   // the adaptee (external technology)
}

impl OrderRepository for PostgresOrderRepository {
    fn save(&self, order: &Order) -> Result<(), RepoError> {
        // translate the domain Order into SQL params; map the driver error to a domain error
        futures::executor::block_on(
            sqlx::query("INSERT INTO orders (id, total) VALUES ($1, $2)")
                .bind(order.id)
                .bind(order.total)
                .execute(&self.pool),
        )
        .map(|_| ())
        .map_err(|e| RepoError::Backend(e.to_string()))   // don't leak sqlx types upward
    }
}
```

**Takeaway:** the adapter is the *only* place that knows about `sqlx`. Swap Postgres for an in-memory store by writing a second `impl OrderRepository` — the domain never changes. That's the payoff of naming the role: it marks exactly where technology is allowed to live.

**🧬 Related (Pattern-DNA):** it *is* the **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** pattern; paired with a **[Port](#port)** it forms a **[Bridge](../part-c-design-patterns/c-02-structural.md#bridge)** at architecture scale (abstraction ↔ implementor), realizing [Dependency Inversion](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md).

**⚠️ Pitfalls:** an adapter that *leaks* adaptee semantics (raw `sqlx::Error`) upward; business logic creeping into the adapter (it should translate, not decide); a proliferation of thin adapters (over-abstraction).

**🌍 Exemplars:** [Hexagonal Spring reference](https://github.com/emedina/hexagonal-spring-ref-app) · [Hexagonal architecture demo](https://github.com/rajkundalia/hexagonal-architecture-demo) · [Ports & Adapters explained](https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the socket it plugs into is the [Port](#port); a network adapter is often a [Client](#client); grounded in the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md).

---

## Driver

**🎯 TL;DR:** The **spoken-language interpreter for a machine** 🗣️⚙️ — a low-level implementation that lets your software talk to *one* concrete external system/protocol/device through a **standard interface** (JDBC/ODBC, a device driver, a DB driver crate). The deepest layer of the boundary.

**✅ Use when** you must communicate with a concrete backend (a DB engine, a device) via a **standard API** so higher layers stay backend-agnostic. **🚫 not when** you mean the configured, lifecycle-managed data bridge on top (that's a [Connector](#connector)) or the typed remote handle (that's a [Client](#client)). The driver is the lowest floor: it *speaks the wire*.

**🧩 Structure:** implements a standard interface, speaks the native/wire protocol, is registered/discovered, and often acts as a **connection factory**. In Rust, a driver crate like `sqlx` is exactly this — one standard API (`Executor`/`Pool`) over a specific backend protocol:

```rust
// A DRIVER speaks one backend's wire protocol behind a STANDARD interface.
// sqlx is the driver crate: `PgPool` is a connection factory over the Postgres wire protocol,
// and the same `query` API works across backends (the Bridge: standard API <-> native protocol).
use sqlx::postgres::PgPoolOptions;

pub async fn connect(dsn: &str) -> Result<sqlx::PgPool, sqlx::Error> {
    PgPoolOptions::new()
        .max_connections(8)          // the driver owns pooling / connection lifecycle
        .connect(dsn)                // establishes the native protocol session
        .await
}

// Higher layers use the standard sqlx API; only the driver knows the Postgres wire format.
// Switch to `MySqlPool` and the query API barely changes — that's the standard-interface payoff.
```

**Takeaway:** a driver's whole promise is *"one standard door, one native protocol behind it."* That's the [Bridge](../part-c-design-patterns/c-02-structural.md#bridge) pattern at its most literal — JDBC's `Driver` interface is the canonical example — which is why a `Connector` or `Client` can sit on top of *any* driver without caring which backend it speaks to.

**🧬 Related (Pattern-DNA):** a **[Bridge](../part-c-design-patterns/c-02-structural.md#bridge)** (standard abstraction ↔ native implementor) + **[Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory)** (a driver as connection factory) + **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)** (native protocol → standard API).

**⚠️ Pitfalls:** protocol-specific leaks bubbling upward; resource leaks (unclosed connections/statements); mixing driver duties with pooling *policy* or business logic.

**🌍 Exemplars:** [PostgreSQL JDBC Driver](https://github.com/pgjdbc/pgjdbc) · [SQLx (Rust)](https://github.com/launchbadge/sqlx) · [MySQL Connector/J](https://github.com/mysql/mysql-connector-j) · [MongoDB Java Driver](https://github.com/mongodb/mongo-java-driver).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); wrapped by a [Connector](#connector) or a [Client](#client); a pluggable driver is chosen like a [Provider](#provider).

---

## Port

**🎯 TL;DR:** The **shape of the socket in the wall** 🧩 — an interface **owned by the application core** that defines an interaction point with the outside world, to be implemented by [adapters](#adapter-role). It's the load-bearing idea of [Hexagonal architecture](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters): the domain says *what it needs*, never *how it's supplied*.

**✅ Use when** you want to **invert dependencies** so the domain depends on abstractions, not frameworks or I/O — making the core testable and technology-agnostic. Ports come in two flavors: *driver/inbound* (how the outside drives the app) and *driven/outbound* (what the app needs from the outside). **🚫 not when** you mean the concrete impl that plugs in — that's an [Adapter-role](#adapter-role). Port = **the socket**; adapter = **the plug**.

**🧩 Structure:** an interface defined *by the hexagon*, carrying **no infrastructure types**, implemented by adapters and injected into the domain. This is the enforcement point of the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) — dependencies point *inward*, so the port lives in the core and everything else depends on *it*:

```rust
// A PORT is an interface the DOMAIN owns. It names what the core needs — "notify a customer" —
// with ZERO infrastructure types (no email crate, no HTTP, no sqlx). This is the socket.
pub trait Notifier {
    fn notify(&self, customer: &Customer, message: &str) -> Result<(), NotifyError>;
}

// The domain depends only on the PORT (via DI/generics) — it cannot see any adapter.
// Dependencies point inward: this core code has no idea whether email, SMS, or a test double
// is behind the trait. That's the Dependency Rule made mechanical.
pub struct OrderService<N: Notifier> {
    notifier: N,   // injected adapter, seen only as the port
}

impl<N: Notifier> OrderService<N> {
    pub fn confirm(&self, order: &Order, customer: &Customer) -> Result<(), NotifyError> {
        // pure domain logic ... then reach the outside world ONLY through the port:
        self.notifier.notify(customer, &format!("Order {} confirmed", order.id))
    }
}
```

**Takeaway:** the port is the *contract the domain dictates to the world*, not the other way around. Who "owns the interface" is the thing everyone gets backwards — and getting it right (core owns the port, infra implements it) is precisely what keeps the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) intact. Test the domain by passing a fake `Notifier`; run production by passing an email [Adapter-role](#adapter-role). Same core, zero changes.

**🧬 Related (Pattern-DNA):** realized as a **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** the domain depends on, wired via **[Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection)**; paired with an **[Adapter-role](#adapter-role)** it forms a **[Bridge](../part-c-design-patterns/c-02-structural.md#bridge)** and *is* [Dependency Inversion](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) in the flesh.

**⚠️ Pitfalls:** ports that leak framework/persistence types (an `EmailMessage` from a mail crate in the signature — instant Dependency-Rule violation); too many fine-grained ports; anemic ports that mirror adapters 1:1 (then the abstraction buys nothing).

**🌍 Exemplars:** [Hexagonal Spring reference](https://github.com/emedina/hexagonal-spring-ref-app) · [Hexagonal architecture demo](https://github.com/rajkundalia/hexagonal-architecture-demo) · [NestJS Hexagonal example](https://github.com/tim-hub/nestjs-hexagonal-example).

**🔗 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); implemented by an [Adapter-role](#adapter-role); the architectural home is [Hexagonal](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) governed by the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md).

---

## 🧭 Choose among the confusers: what each one *faces* and *promises*

These eight overlap so heavily that a stack trace won't tell them apart — but they answer different questions. Disambiguate by **what each faces** (which direction, one target or many, data or requests) and **what it promises**:

| Role | What it faces | Its promise | Interface it exposes | Tell it apart by |
| --- | --- | --- | --- | --- |
| **[Gateway](#gateway)** | inbound edge; N clients → M services | one policy-enforcing front door | a *new* routing/policy API | routes across **many** services (Proxy fronts one) |
| **[Facade-service](#facade-service)** | inward, one subsystem (in-process) | a simpler unified API over internals | a *new* coarse API | **simplifies** & is local (Gateway is network; Adapter converts) |
| **[Proxy](#proxy)** | one target, transparently | intercept access, add cross-cutting behavior | the target's **identical** interface | **same** interface (Gateway/Facade expose new ones) |
| **[Client](#client)** | outbound to a remote API | our ergonomic handle to *their* service | typed methods for a remote API | **we call them** (Provider/Driver are called by us as plug-ins) |
| **[Broker](#broker)** | between many producers & consumers | async many-to-many decoupling | publish / subscribe | routes **messages** among peers (Gateway routes requests) |
| **[Connector](#connector)** | across a boundary to a data system | reusable, configured data bridge (source/sink) | connector config + record streams | moves **data with direction** (Driver speaks the raw protocol) |
| **[Driver](#driver)** | one concrete protocol/device | a standard API over one native protocol | a **standard** API (JDBC/ODBC/`sqlx`) | **lowest level**; a Connector/Client *uses* a Driver |
| **[Adapter-role](#adapter-role)** | between a [Port](#port) and an adaptee | make an incompatible thing satisfy our port | **our port's** interface | **converts to our contract** (Facade only simplifies) |

> 🧭 One sentence to carry away: **Gateway and Broker route (requests vs messages); Facade and Proxy wrap one thing (simplify vs same-interface access); Client, Connector, and Driver reach outward (typed API vs configured data bridge vs raw protocol); and Adapter converts an outsider into the Port the domain owns.**

---

## 🎁 Takeaways

- **Name the role by what it faces and promises.** Gateway = *where requests enter* · Facade-service = *use this mess simply* · Client = *how we call them* · Proxy = *intercept access invisibly* · Broker = *who routes our messages* · Provider = *which impl supplies this* · Connector = *how data crosses* · Adapter = *how I plug this in* · Driver = *how we speak the wire* · Port = *what the core needs from outside*.
- **Port + Adapter is the whole ballgame.** [Hexagonal architecture](../part-a-layering/a-02-architectural-styles-catalog.md#hexagonal-ports-and-adapters) says the domain owns the **[Port](#port)** (the socket) and infrastructure supplies the **[Adapter-role](#adapter-role)** (the plug), with dependencies pointing *inward* — the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md). Get "who owns the interface" right and the rest of the architecture falls into place.
- **The title is a promise; the Pattern-DNA keeps it.** [Lens 5](../00-start-here/00-03-the-decomposition-method.md) picks the border-guard title; [Lens 6](../00-start-here/00-03-the-decomposition-method.md) staffs it — a Gateway is Facade+Adapter+Chain-of-Responsibility; a Driver is Bridge+Abstract-Factory; a Port is Strategy+DI. A boundary role with no encapsulation is a leak with a fancy name.
- **These stack — legibly.** One request can cross a Gateway → Proxy → Facade-service → Port → Adapter → Client → Driver. Each name marks *which crossing* it owns; that's what lets you read a boundary chain instead of guessing at it.
- **Watch the classic confusions:** Gateway vs Proxy (many services + new API vs one target + same interface), Facade vs Adapter (simplify vs convert), Proxy vs Decorator (control access vs add features), Client vs Driver (typed remote handle vs raw protocol), Connector vs Driver (configured data bridge vs the wire itself), Provider vs Client (plug-in we choose vs handle to their API).
- **Next up:** the roles that *hold what the system knows* — [Data & State](d-03-data-and-state.md) (Repository, Registry, Store, Cache…).

---

[← Prev: Execution & Orchestration](d-01-execution-and-orchestration.md) · **D · Lingo & Role Concepts → Boundaries & Access** · [Next: Data & State →](d-03-data-and-state.md)
