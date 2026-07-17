---
title: "Transformation & Flow: The Roles That Move and Reshape Data"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-04"
summary: "The job titles for components that transform, filter, route, validate, and combine data as it flows through a pipeline — and which patterns staff each role."
---

[← Prev: Data & State](d-03-data-and-state.md) · **D · Lingo & Role Concepts → Transformation & Flow** · [Next: Lifecycle & Supervision →](d-05-lifecycle-and-supervision.md)

# 🏭 Transformation & Flow

Picture the [software city](../00-start-here/00-02-the-big-picture-map.md) again — but zoom into one building's basement, where the **conveyor belt** runs. 🛝 Raw material rolls in one end, and by the time it reaches the other end it's been cleaned, reshaped, checked, and packed. That belt is a **[Pipeline](d-01-execution-and-orchestration.md#pipeline)** (a job title from [`d-01`](d-01-execution-and-orchestration.md#pipeline)), the architectural style is **[Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters)**, and the tactic wiring the stations together is **[Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)**.

This lesson names the **workers standing at the stations**. 👷 Every role here answers one question — *"what does this stage DO to the item as it passes?"* — and each is a small, sharp responsibility you pulled out with [Lens 5 (Responsibilities & Role Names)](../00-start-here/00-03-the-decomposition-method.md) and staffed with a pattern from [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Get the *right* worker at each station and your data flow reads like a recipe. Put a junk-drawer `Processor` that does eleven unrelated things at one station, and you've rebuilt the [big ball of mud](../part-a-layering/a-00-what-layers-are-and-why.md) — on a conveyor belt. 🪵

Three big families live here, and they're easy to confuse (three whole [disambiguation tables](#three-families-of-look-alikes) at the end fix that):

- **The converters** — Mapper, Translator, Serializer/Codec, Normalizer — *"change the shape/representation."* 🔁
- **The flow-wrappers** — Filter, Interceptor, Middleware — *"wrap the passage to add behavior."* 🎁
- **The combiners** — Reducer, Aggregator — *"many in, one out."* ➗

Plus the traffic controllers: **Processor** (the generic worker), **Validator** (the quality-control inspector 🔍), **Router** (the switchman 🚦), and **Resolver** (the lookup clerk 🗂️).

## 🧭 The cluster at a glance

Read down "reach for it when" until a row makes you nod, then jump to the entry.

| Role | Its one job (the promise) | Usually built from | Reach for it when… |
| --- | --- | --- | --- |
| [Processor](#processor) | do a unit of work on an item | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) in a [CoR](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) stage | you have a discrete transform step (but resist the junk-drawer!) |
| [Mapper](#mapper) | convert A-shape → B-shape | a pure function / [Data Mapper](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper) | crossing layers (entity ↔ [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto)) |
| [Translator](#translator) | convert *their* model → *your* model | [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) / [ACL](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer) | integrating a foreign vocabulary |
| [Serializer Codec](#serializer-codec) | object ↔ bytes/text | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) per format | persisting or transmitting data |
| [Filter](#filter) | pass / drop / transform in a chain | [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) + [CoR](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) | cross-cutting pre/post along a path |
| [Interceptor](#interceptor) | wrap a single call | [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) / [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) | AOP around a method/RPC |
| [Middleware](#middleware) | wrap the whole request lifecycle | [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) + [CoR](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) | building a request pipeline |
| [Validator](#validator) | check invariants, report violations | [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) | enforcing rules at a boundary |
| [Reducer](#reducer) | fold many → one | [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) fold + [Command](../part-c-design-patterns/c-03-behavioral.md#command) actions | deriving state from a stream |
| [Aggregator](#aggregator) | combine correlated messages | stateful collector + [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) | scatter-gather completion |
| [Router](#router) | choose a destination by content | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + routing table | directing traffic to handlers |
| [Resolver](#resolver) | resolve a name → a value | [DI](../part-c-design-patterns/c-01-creational.md#dependency-injection) / factory lookup | late-binding a reference |
| [Normalizer](#normalizer) | canonicalize into one standard form | Mapper + [Identity Map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) | taming messy inputs |

---

## Processor

🎯 **TL;DR:** the *generic* worker at a station — takes an item, does a unit of work, hands it on. The most useful *and* the most dangerous name in this file.

**When to use / when NOT.** Use it for a genuinely discrete transformation/computation step that composes into a larger flow (a stream processor, a message processor). **Do NOT** reach for `Processor` when a sharper name exists — if the stage *maps*, call it a Mapper; if it *validates*, a Validator. `Processor` is a promise of *almost nothing*, which is why it drifts into a junk-drawer god-object. It's the flow-world cousin of `Manager` — interrogate it hard ([the `Manager` smell lives in `d-05`](d-05-lifecycle-and-supervision.md#manager); the "is this even a real role name?" test is [`d-00`](d-00-what-is-a-role-name.md)).

**Structure.** `input → transform → output/forward`, with an optional `init/process/close` lifecycle. One station on the [Pipeline](d-01-execution-and-orchestration.md#pipeline) belt.

Here's a processor that does exactly *one* thing — enrich a raw tick with a mid-price — and is named for that when it grows a second job (it should split instead):

```csharp
// A Processor is one station on the belt: take an item, do a unit of work, pass it on.
public interface IProcessor<T>
{
    T Process(T item);
}

// Enriches a raw trade tick with a computed mid-price — one job, nothing more.
public sealed class MidPriceProcessor : IProcessor<Tick>
{
    public Tick Process(Tick tick) =>
        tick with { Mid = (tick.Bid + tick.Ask) / 2m };
}
```

Takeaway: the moment `MidPriceProcessor` also wants to log, persist, and route, it's three stations wearing one badge — split it.

**Pattern-DNA / related.** The work itself is usually a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy); the *chaining* of processors is [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). Close cousins: [Filter](#filter), [Mapper](#mapper), [Handler](d-06-events-and-reactive.md#handler).

**Pitfalls & smells.** Hidden side effects; unbounded internal state; the "god processor" doing many unrelated transforms (the classic reason `Processor` earns its bad reputation).

**Real-world exemplars.** [Kafka Streams Processor API](https://kafka.apache.org/documentation/streams/developer-guide/processor-api/); [Reactive Streams](https://github.com/reactive-streams/reactive-streams-jvm).

**Cross-refs.** Serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); it's the raw material every other role in this file refines. Seen end-to-end in the [market-data ingestion case](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

## Mapper

🎯 **TL;DR:** the shape-shifter. Converts an object of one type into another, field by field — and does *nothing else*. 🔁

**When to use / when NOT.** Use it to centralize structural conversions between layers (entity ↔ [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) ↔ view model) instead of scattering hand-written copy-paste. **Do NOT** let a Mapper make decisions — the instant it branches on business rules, it's stopped mapping and started *thinking*, and that logic belongs in the domain.

**Structure.** `source type → target type`, pure (no IO), often convention-based or code-generated.

A Mapper is frequently *just a function*. Resist the urge to summon a framework before you need one:

```csharp
// A Mapper converts A-shape into B-shape, field by field, and does NOTHING else.
public static class CustomerMapper
{
    public static CustomerDto ToDto(Customer c) => new(
        Id:       c.Id.Value,
        FullName: $"{c.First} {c.Last}",   // structural reshaping only — no rules, no IO
        Tier:     c.Tier.ToString());
}
```

Takeaway: if you can read the mapping top-to-bottom and predict the output, it's a good Mapper. A tool like AutoMapper earns its place only when the boilerplate genuinely hurts.

**Pattern-DNA / related.** A pure function or the [Data Mapper](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper) enterprise pattern; the thing it produces is usually a [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto). Cousin of [Translator](#translator) (which crosses a *vocabulary* boundary, not just a layer).

**Pitfalls & smells.** Mappers that hide business logic; silent field drops when a schema changes; slow deep/nested mappings.

**Real-world exemplars.** [AutoMapper](https://github.com/AutoMapper/AutoMapper) (C#); [MapStruct](https://github.com/mapstruct/mapstruct) (compile-time, Java).

**Cross-refs.** Serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); the everyday tool between a [Repository](d-03-data-and-state.md#repository) and a [Facade-service](d-02-boundaries-and-access.md#facade-service).

## Translator

🎯 **TL;DR:** the diplomat. 🗣️ Converts data between two *vocabularies* or protocols — the messaging equivalent of a GoF [Adapter](../part-c-design-patterns/c-02-structural.md#adapter).

**When to use / when NOT.** Use it at an integration boundary where a partner speaks a different data language than you do. **Do NOT** confuse it with a Mapper: a Mapper reshapes *your own* objects between layers; a Translator drags a *foreign* model across the border and re-expresses it in *your* words — it's the working seam of an [Anti-Corruption Layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer).

**Structure.** `in-format → out-format`, usually stateless, one stage in an integration pipeline; performs *semantic* + structural conversion.

Notice how the partner's cryptic wire fields (`ord_ref`, `buy_sell`, `px_cents`) never escape this class — that's the anti-corruption promise:

```csharp
// A Translator bridges two *vocabularies* — a partner's wire model into ours.
// It is the seam of an Anti-Corruption Layer: their concepts never leak inward.
public sealed class PartnerOrderTranslator
{
    public Order Translate(PartnerOrderMsg msg) => new(
        Id:    OrderId.Parse(msg.ord_ref),
        Side:  msg.buy_sell == "B" ? Side.Buy : Side.Sell,
        Qty:   Quantity.Of(msg.qty),
        Price: Money.Usd(msg.px_cents / 100m));   // their cents → our Money
}
```

Takeaway: after translation, the rest of your system has never heard of the partner. That isolation is the whole point.

**Pattern-DNA / related.** A messaging [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) operating inside an [Anti-Corruption Layer](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer). Cousins: [Mapper](#mapper), [Serializer Codec](#serializer-codec), [Adapter-role](d-02-boundaries-and-access.md#adapter-role).

**Pitfalls & smells.** Lossy translation; smuggling *routing* logic into the translator; a combinatorial explosion of pairwise translators (prefer one canonical model in the middle).

**Real-world exemplars.** [Message Translator EIP](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html); [Apache Camel Message Translator](https://camel.apache.org/components/next/eips/message-translator.html).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md) (absorbs the "foreign shape" force); pairs with a [Gateway](d-02-boundaries-and-access.md#gateway) at the system edge.

## Serializer Codec

🎯 **TL;DR:** the packer and unpacker. 📦 Encodes in-memory values to a wire/storage format and decodes them back — a **co**der-**dec**oder, symmetric by construction.

**When to use / when NOT.** Use it whenever data must cross a process, network, or storage boundary and come back faithfully. **Do NOT** hand-roll one when a schema-driven library exists, and *never* deserialize untrusted input with a type-permissive codec — that's a remote-code-execution footgun. 🦶🔫

**Structure.** `encode: value → bytes/text` and `decode: bytes/text → value`; format-driven and symmetric. The format itself is a swappable [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy).

Rust's `serde` is the canonical teaching example: derive both halves once, then the *format* (JSON, protobuf via `prost`, `bincode`…) is a one-line swap:

```rust
use serde::{Serialize, Deserialize};

// A Codec is symmetric: encode value -> bytes/text, decode bytes/text -> value.
// serde derives both halves; the format (JSON here) is a swappable strategy.
#[derive(Serialize, Deserialize)]
struct Order {
    id: String,
    side: char,
    qty: u32,
    price_cents: u64,
}

fn encode(order: &Order) -> serde_json::Result<String> {
    serde_json::to_string(order)              // value -> wire
}

fn decode(wire: &str) -> serde_json::Result<Order> {
    serde_json::from_str(wire)                // wire -> value
}
```

Takeaway: one type, two mirror-image directions. Because `serde` decouples the *data model* from the *format*, switching JSON → protobuf touches only the transport line, never the struct.

**Pattern-DNA / related.** A format [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) with a symmetric encode/decode pair; closely tied to the [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto) it (de)serializes and to the [Adapter](../part-c-design-patterns/c-02-structural.md#adapter) family. Cousin of [Translator](#translator).

**Pitfalls & smells.** Version/schema incompatibility; **unsafe deserialization (RCE risk)**; asymmetry — an encode path that the decode path can't round-trip.

**Real-world exemplars.** [Serde](https://github.com/serde-rs/serde) & [serde.rs](https://serde.rs/) (Rust); [prost](https://docs.rs/prost/latest/prost/index.html) (protobuf); [Jackson Databind](https://github.com/FasterXML/jackson-databind) (Java); [Netty codecs](https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html).

**Cross-refs.** Serves [Lens 3](../00-start-here/00-03-the-decomposition-method.md) (it's infrastructure detail behind a port); the endpoints it feeds are [Sink / Source](d-06-events-and-reactive.md#sink-source).

## Filter

🎯 **TL;DR:** the bouncer at the door. 🕶️ Inspects each item passing through a chain and decides: pass, drop, or tweak — then hands off to the next.

**When to use / when NOT.** Use it for cross-cutting pre/post processing along a request/message/data path (auth, logging, compression, selection). **Do NOT** bury business logic inside a filter, and never forget to call `next` — a filter that silently keeps the item hangs the whole belt. 🛑

**Structure.** `receives item + chain → doFilter → pass to next OR short-circuit`; an ordered chain that wraps before/after the target — textbook [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters).

The `next` callback *is* the rest of the pipe. Call it to continue; don't call it to drop:

```csharp
// A Filter inspects an item and decides: pass, drop, or transform — then hands to next.
public interface IFilter<T>
{
    void Handle(T item, Action<T> next);   // call next to continue; skip it to drop
}

public sealed class DropStaleTicks(TimeSpan maxAge) : IFilter<Tick>
{
    public void Handle(Tick tick, Action<Tick> next)
    {
        if (DateTime.UtcNow - tick.At <= maxAge)
            next(tick);                    // fresh → continue down the pipe
        // stale → we simply never call next: the chain stops here
    }
}
```

Takeaway: the decision to *not* call `next` is the filter's superpower — and its most common bug when done by accident.

**Pattern-DNA / related.** [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) wired with [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility); a single filter is a [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) around the next stage. Cousins: [Interceptor](#interceptor), [Middleware](#middleware), [Processor](#processor).

**Pitfalls & smells.** Order-dependence bugs; a filter that forgets `next`; business logic hidden inside "just a filter."

**Real-world exemplars.** [Jakarta Servlet Filter](https://jakarta.ee/specifications/platform/10/apidocs/jakarta/servlet/filter) & [FilterChain](https://jakarta.ee/specifications/platform/11/apidocs/jakarta/servlet/filterchain); [Spring Cloud Gateway](https://github.com/spring-cloud/spring-cloud-gateway); [Envoy](https://github.com/envoyproxy/envoy).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); a chain of Filters *is* a [Pipeline](d-01-execution-and-orchestration.md#pipeline).

## Interceptor

🎯 **TL;DR:** the tap on the shoulder. 🫱 Hooks into a single call to run cross-cutting behavior *around* it — before, after, or both — without touching the target.

**When to use / when NOT.** Use it to inject auth, logging, tracing, or transactions around handler/method invocations transparently (AOP-flavored). **Do NOT** let it silently swallow errors, and don't put work that belongs *in* the handler into the wrapper.

**Structure.** `intercept(call, next)` with pre / around / post phases; ordered; delegates to `next`. Distinguishing note vs Middleware: an Interceptor targets **one call/method**, not the whole request lifecycle.

The `try/finally` shape is the giveaway — the target runs inside `next()`, the cross-cutting concern surrounds it:

```csharp
// An Interceptor wraps a call to add cross-cutting behavior — the target is untouched.
public sealed class TimingInterceptor(ILogger log) : IInterceptor
{
    public async Task<TResult> Around<TResult>(Invocation ctx, Func<Task<TResult>> next)
    {
        var sw = Stopwatch.StartNew();
        try     { return await next(); }         // proceed to the real method
        finally { log.LogInformation("{Method} took {Ms}ms", ctx.Method, sw.ElapsedMilliseconds); }
    }
}
```

Takeaway: the target method has no idea it's being timed. That transparency is what makes interceptors so powerful — and so easy to abuse.

**Pattern-DNA / related.** A [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) or [Proxy](../part-c-design-patterns/c-02-structural.md#proxy) around a call, often assembled as a [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). Cousins: [Filter](#filter), [Middleware](#middleware).

**Pitfalls & smells.** Silently swallowing exceptions; subtle ordering pitfalls; doing handler work in the wrapper.

**Real-world exemplars.** [gRPC ServerInterceptor](https://github.com/grpc/grpc-java/blob/master/api/src/main/java/io/grpc/ServerInterceptor.java); [Spring HandlerInterceptor](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet/handlermapping-interceptor.html); [Angular HTTP Interceptors](https://angular.dev/guide/http/interceptors).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the finer-grained sibling of [Middleware](#middleware).

## Middleware

🎯 **TL;DR:** the onion. 🧅 Composable units assembled into a request-processing pipeline, each acting before/after the next and able to end the request early.

**When to use / when NOT.** Use it to build a request lifecycle from small, ordered, reusable layers (auth, logging, body-parsing, error-handling). **Do NOT** forget to call `next` (the request just… hangs 😶), and keep business logic out — fat middleware is the flow-world god-object.

**Structure.** `(ctx, next) → act, then call next OR short-circuit`; the **onion model** — every layer wraps the ones inside it. Middleware wraps the **whole** request; an [Interceptor](#interceptor) wraps one call; a [Filter](#filter) wraps one item.

Rust's `tower` makes the "wrap a Service in a Layer" shape explicit — `call` acts, then delegates to the inner service:

```rust
use tower::{Service, Layer};
use std::task::{Context, Poll};

// Middleware = a Layer that wraps a Service, acting around `next` (the onion model).
struct LogLayer;

impl<S> Layer<S> for LogLayer {
    type Service = LogService<S>;
    fn layer(&self, inner: S) -> Self::Service {
        LogService { inner }                       // wrap the next service
    }
}

struct LogService<S> { inner: S }

impl<S, Req> Service<Req> for LogService<S>
where
    S: Service<Req>,
    Req: std::fmt::Debug,
{
    type Response = S::Response;
    type Error = S::Error;
    type Future = S::Future;

    fn poll_ready(&mut self, cx: &mut Context<'_>) -> Poll<Result<(), Self::Error>> {
        self.inner.poll_ready(cx)                  // readiness flows straight through
    }

    fn call(&mut self, req: Req) -> Self::Future {
        tracing::info!(?req, "handling");          // act before...
        self.inner.call(req)                       // ...then delegate to the next layer
    }
}
```

Takeaway: `LogLayer` knows nothing about *what* it wraps — that's why you can stack `Timeout`, `RateLimit`, and `Log` in any order. Composability is the whole game.

**Pattern-DNA / related.** [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) stacking assembled as a [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). Cousins: [Filter](#filter), [Interceptor](#interceptor); a full stack of it *is* a [Pipeline](d-01-execution-and-orchestration.md#pipeline).

**Pitfalls & smells.** Order sensitivity; forgetting `next` (hung request); fat middleware carrying business logic.

**Real-world exemplars.** [ASP.NET Core Middleware](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/); [Express middleware](https://expressjs.com/en/guide/using-middleware.html); [Ocelot](https://github.com/ThreeMammals/Ocelot).

**Cross-refs.** Serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md) & [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the request-lifecycle expression of [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters).

## Validator

🎯 **TL;DR:** quality control. 🔍 Checks data against rules and reports violations *before* the item moves downstream — and never mutates it.

**When to use / when NOT.** Use it to enforce invariants at a boundary (input validation) declaratively and consistently. **Do NOT** mix validation with mutation, and don't duplicate the same rules across five layers — centralize them.

**Structure.** `input → rules → result (valid | violations)`; pure and composable. When rules become reusable and combinable (and/or/not), you've grown a [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification).

A Validator returns a *verdict*, it doesn't throw its way through control flow or change the input:

```csharp
// A Validator checks invariants and reports violations — it never mutates the input.
public sealed class OrderValidator
{
    public ValidationResult Validate(OrderDto o)
    {
        var errors = new List<string>();
        if (o.Qty <= 0)              errors.Add("Qty must be positive.");
        if (o.Price <= 0)            errors.Add("Price must be positive.");
        if (string.IsNullOrEmpty(o.Symbol)) errors.Add("Symbol is required.");
        return errors.Count == 0 ? ValidationResult.Ok : ValidationResult.Failed(errors);
    }
}
```

Takeaway: collecting *all* violations (not bailing on the first) gives callers one clear, complete verdict — far kinder than a game of whack-a-mole.

**Pattern-DNA / related.** Reusable rules are [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) objects; a rule set can be run as a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) list or a [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). It guards [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants).

**Pitfalls & smells.** Rules duplicated across layers; validation that also mutates; anemic, uninformative messages.

**Real-world exemplars.** [FluentValidation](https://github.com/FluentValidation/FluentValidation) (C#); [Hibernate Validator](https://github.com/hibernate/hibernate-validator) (JSR-380); [class-validator](https://github.com/typestack/class-validator) (TS).

**Cross-refs.** Serves [Lens 1](../00-start-here/00-03-the-decomposition-method.md) (the *-ilities* it protects) and [Lens 5](../00-start-here/00-03-the-decomposition-method.md); often the first station after a [Serializer Codec](#serializer-codec) decodes input.

## Reducer

🎯 **TL;DR:** the fold. ➗ A pure function that squashes a stream of items plus current state into new state: `(state, item) → state`.

**When to use / when NOT.** Use it for predictable, testable state transitions driven by a stream of events/actions (Redux, an aggregate rebuild, running totals). **Do NOT** let impurity creep in — a Reducer that does IO, mutates, or calls `random()` is no longer replayable, and replayability is its entire value.

**Structure.** `(accumulator, item) → accumulator`; pure, deterministic, composable. This is `fold`/`reduce` given a job title.

Rust's `Iterator::fold` is the purest teaching form — many fills collapse into one net position, no mutation of the inputs:

```rust
// A Reducer folds many inputs + running state into one new state: (state, item) -> state.
#[derive(Clone)]
struct Position { qty: i64, cost_cents: i64 }

fn apply(state: Position, fill: &Fill) -> Position {
    Position {
        qty:        state.qty + fill.qty,
        cost_cents: state.cost_cents + fill.qty * fill.price_cents,
    }
}

fn net_position(fills: &[Fill]) -> Position {
    fills.iter()
        .fold(Position { qty: 0, cost_cents: 0 }, apply)   // many fills -> one position
}
```

Takeaway: because `apply` is pure, `net_position` is trivially testable and gives the *same* answer every replay — the property that makes event-sourced systems trustworthy.

**Pattern-DNA / related.** An [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) fold; the items it folds are frequently [Command](../part-c-design-patterns/c-03-behavioral.md#command)-style actions. Cousin of [Aggregator](#aggregator) (see the [combine table](#three-families-of-look-alikes)).

**Pitfalls & smells.** Impurity (mutation/IO/randomness); giant `switch` statements; deriving data in the reducer that belongs in a selector.

**Real-world exemplars.** [Redux reducers](https://redux.js.org/tutorials/fundamentals/part-3-state-actions-reducers) & [combineReducers](https://redux.js.org/api/combinereducers).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); a natural terminal [Sink](d-06-events-and-reactive.md#sink-source) for a stream of events.

## Aggregator

🎯 **TL;DR:** the mail sorter waiting for a complete set. 📬 Collects related messages, and when the set is *complete*, emits one consolidated result.

**When to use / when NOT.** Use it to correlate and merge a set of related items so they're processed as a whole — scatter-gather completion. **Do NOT** run it without a completion rule *and* a timeout, or its buffer becomes an unbounded memory leak waiting for a message that never arrives. 💧

**Structure.** `correlation key + completion condition + aggregation strategy`; **stateful** — it buffers until complete, then emits once. This is the key contrast with a [Reducer](#reducer): a Reducer folds an *ongoing* stream; an Aggregator waits for a *bounded, correlated* set.

Here it buffers venue quotes by symbol until every expected venue has reported, then emits one composite:

```csharp
// An Aggregator buffers related messages by a correlation key until a completion rule fires,
// then emits ONE combined result (scatter-gather completion).
public sealed class QuoteAggregator
{
    private readonly Dictionary<string, List<Quote>> _pending = new();

    public CompositeQuote? Offer(Quote q, int expectedVenues)
    {
        var bucket = _pending.TryGetValue(q.Symbol, out var b) ? b : _pending[q.Symbol] = new();
        bucket.Add(q);
        if (bucket.Count < expectedVenues) return null;    // not complete yet — keep buffering
        _pending.Remove(q.Symbol);                         // complete → release the buffer
        return new CompositeQuote(q.Symbol, bucket.Min(x => x.Ask), bucket.Max(x => x.Bid));
    }
}
```

Takeaway: the `null` return is "not yet"; the non-null return is "here's your complete set." Add a timeout so a missing venue can't wedge the symbol forever.

**Pattern-DNA / related.** A stateful collector correlated through a [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator)-like hub; conceptually a [Reducer](#reducer) with a completion gate. This is the EIP **Aggregator**.

**Pitfalls & smells.** Unbounded buffering without a timeout; lost correlation keys; holding state in a context that's supposed to be stateless.

**Real-world exemplars.** [Aggregator EIP](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html); [Apache Camel Aggregate](https://camel.apache.org/components/next/eips/aggregate-eip.html).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); frequently paired with a [Router](#router) that scattered the requests in the first place.

## Router

🎯 **TL;DR:** the switchman. 🚦 Looks at a message's content and sends it to the right destination — and *only* that; it doesn't transform.

**When to use / when NOT.** Use it to direct traffic to the correct handler/service/subgraph by rules, decoupling senders from destinations (content-based routing). **Do NOT** let a Router also reshape the payload — a router that transforms is two roles fused; keep routing pure so the rules stay readable.

**Structure.** `input → predicate/rule match → destination`, backed by a routing table; stateless per message.

The whole job is the lookup-and-dispatch; the payload leaves exactly as it arrived:

```csharp
// A Router picks a destination from the message's content — and does NOT transform it.
public sealed class OrderRouter(IReadOnlyDictionary<AssetClass, IOrderHandler> routes)
{
    public Task Route(Order order, CancellationToken ct) =>
        routes.TryGetValue(order.AssetClass, out var handler)
            ? handler.Handle(order, ct)                       // content -> destination
            : throw new NoRouteException(order.AssetClass);   // fail loud on an unroutable message
}
```

Takeaway: a routing *table* (not a sprawl of `if/else`) keeps destinations in one auditable place — and makes "where does an equity order go?" a one-line answer.

**Pattern-DNA / related.** A routing [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) over a table; the intra-process cousin is the [Dispatcher](d-01-execution-and-orchestration.md#dispatcher), the network cousin is the [Gateway](d-02-boundaries-and-access.md#gateway). This is the EIP **Content-Based Router**.

**Pitfalls & smells.** Routing rules scattered/duplicated; ambiguous rule ordering; a router that quietly transforms.

**Real-world exemplars.** [Express Router](https://expressjs.com/en/5x/api/router/); [Spring Cloud Gateway](https://github.com/spring-cloud/spring-cloud-gateway); [Apollo Router](https://www.apollographql.com/docs/graphos/routing/request-lifecycle).

**Cross-refs.** Serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); routes to [Handlers](d-06-events-and-reactive.md#handler) and often precedes an [Aggregator](#aggregator).

## Resolver

🎯 **TL;DR:** the lookup clerk. 🗂️ Given a name/reference (and some context), it produces or fetches the value it points to — on demand.

**When to use / when NOT.** Use it to late-bind a reference to a concrete value: a DI container resolving a service, a GraphQL field resolver fetching data, DNS resolving a host. **Do NOT** bury business logic in resolvers, and beware the **N+1** trap — per-field resolvers that each hit the database need batching.

**Structure.** `(reference, args, ctx) → value`; per-reference, possibly async, composed into a resolver map; lazy evaluation is the theme.

Here a name (`"NYSE"`) resolves to a live feed pulled from the DI container — the caller never news-up a concrete type:

```csharp
// A Resolver turns a name/reference into a concrete value, on demand, given context.
public sealed class FeedResolver(IServiceProvider services)
{
    public IMarketFeed Resolve(string venue) => venue switch
    {
        "NYSE"   => services.GetRequiredService<NyseFeed>(),
        "NASDAQ" => services.GetRequiredService<NasdaqFeed>(),
        _        => throw new UnknownVenueException(venue),   // unknown reference → fail clearly
    };
}
```

Takeaway: resolution is *late binding* — the mapping from name to value is decided at call time, which is exactly why it decouples the schema/shape from its data sources.

**Pattern-DNA / related.** A [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) resolver or a factory lookup. Cousin of [Provider](d-02-boundaries-and-access.md#provider) (a Provider *supplies* a capability; a Resolver *finds* the one you named).

**Pitfalls & smells.** The N+1 query problem (needs a batching/dataloader); business logic inside resolvers; hidden coupling to ambient context.

**Real-world exemplars.** [Apollo Server resolvers](https://www.apollographql.com/docs/apollo-server/data/resolvers); [GraphQL execution & resolvers](https://www.graphql.org/learn/execution/); [graphql-java DataFetcher](https://graphql-java.com/documentation/execution/).

**Cross-refs.** Serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); leans on the [DI](../part-c-design-patterns/c-01-creational.md#dependency-injection) composition set up by a [Bootstrapper / Composer](d-05-lifecycle-and-supervision.md#bootstrapper-composer).

## Normalizer

🎯 **TL;DR:** the standardizer. 🧼 Takes messy, redundant, or nested input and reshapes it into *one* canonical form so everything downstream is simple.

**When to use / when NOT.** Use it to eliminate duplication and enable consistent lookups/updates (a normalized store), or to canonicalize inbound values ("brk.b" and "BRK-B" are the same symbol). **Do NOT** mistake normalization for validation — a Normalizer *reshapes*, it doesn't *judge*; and don't over-normalize until the duplication actually hurts.

**Structure.** `messy/nested input + schema → flat, canonical, id-keyed form`; deterministic, and its inverse is *denormalize*.

The simplest normalizer is a canonicalizer — collapse every spelling of a thing to one representation:

```csharp
// A Normalizer canonicalizes messy input into ONE standard form so downstream code is simple.
public static class SymbolNormalizer
{
    // "brk.b", " BRK-B ", and "BRK/B" all denote the same instrument → one canonical string.
    public static string Canonical(string raw) =>
        raw.Trim()
           .ToUpperInvariant()
           .Replace('/', '.')
           .Replace('-', '.');
}
```

Takeaway: once inputs are canonical, dedup, lookup, and equality checks stop being special-cases — the mess was paid for exactly once, here.

**Pattern-DNA / related.** A specialized [Mapper](#mapper) that flattens by identity; a normalized store leans on an [Identity Map](../part-c-design-patterns/c-05-enterprise-patterns.md#identity-map) (one instance per id). Cousin of [Validator](#validator) — adjacent stations, different jobs.

**Pitfalls & smells.** Over-normalization complexity; denormalization drift (two copies disagree); mistaking normalization for validation.

**Real-world exemplars.** [normalizr](https://github.com/paularmstrong/normalizr) & its [API docs](https://github.com/paularmstrong/normalizr/blob/master/docs/api.md).

**Cross-refs.** Serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md); typically the first station on the belt, right after decode, feeding a clean [Store](d-03-data-and-state.md#store).

---

## Three families of look-alikes

Most confusion in this cluster is between roles that *sound* alike. Three tables, three families — this is the part to bookmark. 🔖

### 🔁 They all "convert" — Mapper vs Translator vs Serializer vs Normalizer

| Role | Converts… | Crosses a process/storage boundary? | The tell |
| --- | --- | --- | --- |
| [Mapper](#mapper) | A-shape → B-shape, both *your* objects | no | field-by-field between layers (entity ↔ [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto)) |
| [Translator](#translator) | *their* model → *your* model | no | crosses a **vocabulary/ownership** boundary ([ACL](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer)) |
| [Serializer Codec](#serializer-codec) | object ↔ bytes/text | **yes** | symmetric encode/decode, format-driven |
| [Normalizer](#normalizer) | messy form → canonical form, **same** type | no | input and output are the *same concept*, standardized |

> 🧠 One-liner: Mapper changes *layer*, Translator changes *vocabulary*, Serializer changes *medium*, Normalizer changes *tidiness*.

### 🎁 They all "wrap the flow" — Filter vs Interceptor vs Middleware

| Role | Wraps… | Can short-circuit? | Native habitat |
| --- | --- | --- | --- |
| [Filter](#filter) | one **item** in a data/request chain | yes — drop/stop the item | servlet filters, gateway filters, media pipelines |
| [Interceptor](#interceptor) | one **call/method/RPC** | yes — throw/replace the result | AOP, gRPC/HTTP interceptors, transactions |
| [Middleware](#middleware) | the whole **request/response lifecycle** | yes — end the request early | ASP.NET / Express / `tower` pipelines |

> 🧠 One-liner: same onion-shaped tactic ([Decorator](../part-c-design-patterns/c-02-structural.md#decorator) + [CoR](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)), three *grains* — an item, a call, a whole request.

### ➗ They both "combine many into one" — Reducer vs Aggregator

| Role | Combines… | State it holds | Purity |
| --- | --- | --- | --- |
| [Reducer](#reducer) | an *ongoing stream* into one accumulator | just the accumulator | **pure** `(state, item) → state` |
| [Aggregator](#aggregator) | a *bounded, correlated set* until complete | buffers keyed by correlation id | **stateful**, needs a completion/timeout rule |

> 🧠 One-liner: a Reducer never stops folding; an Aggregator waits for "the set is complete," fires once, and clears its buffer.

## 🎁 Takeaways

- These 13 are the **stations on the conveyor belt** — the roles that live *inside* a [Pipeline](d-01-execution-and-orchestration.md#pipeline), wired with [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) / [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). Name each station for the *one thing* it does to the item.
- **Every role is staffed by patterns** ([Lens 6](../00-start-here/00-03-the-decomposition-method.md)): Mapper→function/[Data Mapper](../part-c-design-patterns/c-05-enterprise-patterns.md#data-mapper), Translator→[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)/[ACL](../part-c-design-patterns/c-07-resilience-and-integration.md#anti-corruption-layer), Filter/Interceptor/Middleware→[Decorator](../part-c-design-patterns/c-02-structural.md#decorator)+[CoR](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility), Validator→[Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification), Reducer→[Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) fold, Router→[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy), Resolver→[DI](../part-c-design-patterns/c-01-creational.md#dependency-injection).
- **`Processor` is the `Manager` of this file** — a promise of almost nothing. Prefer the sharpest available name; if none fits, interrogate whether it's really *one* role ([`d-00`](d-00-what-is-a-role-name.md)).
- When names collide, use the **[three look-alike tables](#three-families-of-look-alikes)**: change *layer/vocabulary/medium/tidiness* (converters), *item/call/request* grain (wrappers), *stream vs correlated set* (combiners).
- See the whole belt assembled in the [market-data ingestion case](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md). Next, the roles that **run and outlive** the flow: [Lifecycle & Supervision](d-05-lifecycle-and-supervision.md). 🛠️

---

[← Prev: Data & State](d-03-data-and-state.md) · **D · Lingo & Role Concepts → Transformation & Flow** · [Next: Lifecycle & Supervision →](d-05-lifecycle-and-supervision.md)
