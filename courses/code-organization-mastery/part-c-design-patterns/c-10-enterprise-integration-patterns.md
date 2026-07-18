---
title: "Enterprise Integration Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-10"
summary: "The Hohpe & Woolf messaging catalog as a dictionary — all 59 EIPs across six canonical groups (Systems, Channels, Construction, Routing, Transformation, Endpoints, System Management), each matched to the integration force it absorbs, with real ESB exemplars."
---

[← Prev: Enterprise Patterns — The Rest of the PoEAA Catalog](c-09-enterprise-poeaa-remainder.md) · **C · Design Patterns → Enterprise Integration Patterns** · [Next: Cloud & Distributed Patterns →](c-11-cloud-and-distributed.md)

# 🔌 Enterprise Integration Patterns

If [c-06](c-06-messaging-and-concurrency.md) taught your city how to run its own **postal service**, this chapter is the postal service's *operations manual* — the 59 named moves that Gregor Hohpe and Bobby Woolf catalogued in *Enterprise Integration Patterns* (Addison-Wesley, 2003). These are the vocabulary that ESBs like **Apache Camel**, **Spring Integration**, **MuleSoft**, **MassTransit**, and **NServiceBus** are literally built out of — when a Camel route says `.choice()`, `.filter()`, or `.aggregate()`, it's speaking this dictionary out loud. 📖

This is a **reference file, not a tutorial.** It's the densest chapter in the course, so it's written as a dictionary: come to *look one up*, grab the intuition + when-to-reach-for-it + the classic pitfall, then jump to a [Part E](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md) case for a full worked pipeline. Every entry is still a [Lens 6](../00-start-here/00-03-the-decomposition-method.md) tactic — *a named move that absorbs one force* — but the forces are the ones that appear the moment two systems must talk over a wire they don't share: **format mismatch, unreliable delivery, ordering, correlation, and decoupling in time and identity.**

Three entries you'd expect here live in c-06 instead (they were the flagships of the messaging chapter): **[Publish-Subscribe Channel](c-06-messaging-and-concurrency.md#pub-sub)**, **[Message Bus](c-06-messaging-and-concurrency.md#message-bus)**, and the **[Producer-Consumer / Competing Consumers](c-06-messaging-and-concurrency.md#producer-consumer)** idea. We cross-link them rather than repeat them. Only **three** patterns below get full code — **Content-Based Router**, **Message Filter**, and **Aggregator** — because if you can trace those three, the other 56 are variations on *route*, *transform*, or *endpoint*.

## 🧭 The catalog at a glance

The book organizes 59 patterns into six waves that mirror a message's life — where it flows, how it's built, where it turns, how it's reshaped, who consumes it, and how you operate the whole thing:

| Group | The question it answers | Patterns |
| --- | --- | --- |
| **1 · Messaging Systems** | What are the *root* moving parts? | Channel, Message, Pipes and Filters, Router, Translator, Endpoint |
| **2 · Messaging Channels** | What *kinds of pipe* connect them? | Point-to-Point, Datatype, Invalid/Dead-Letter, Guaranteed Delivery, Adapter, Bridge |
| **3 · Message Construction** | What *shape* does a message take? | Command / Document / Event, Request-Reply, Return Address, Correlation ID, Sequence, Expiration, Format Indicator |
| **4 · Message Routing** | How does a message *find its way*? | Content-Based / Dynamic Router, Filter, Recipient List, Splitter, Aggregator, Resequencer, Scatter-Gather, Routing Slip, Process Manager, Broker |
| **5 · Message Transformation** | How is a message *reshaped*? | Envelope Wrapper, Content Enricher/Filter, Claim Check, Normalizer, Canonical Data Model |
| **6 · Messaging Endpoints** | How do apps *plug in*? | Gateway, Mapper, Transactional Client, Polling / Event-Driven / Competing / Selective Consumers, Dispatcher, Durable Subscriber, Idempotent Receiver, Service Activator |
| **7 · System Management** | How do you *operate* it? | Control Bus, Detour, Wire Tap, Message History/Store, Smart Proxy, Test Message, Channel Purger |

> 🧠 **Reading tip:** many names here re-appear elsewhere in the course with *different meanings*. When that happens the entry calls it out with a **⚠️ Not to be confused with** line. Integration is a naming minefield — the whole point of a dictionary is to disarm it.

---

**🌐 Group 1 · Messaging Systems — the six root parts.** Before any specific pattern, the book names the foundational vocabulary: the pipe, the thing in the pipe, the way to chain processing, and the three jobs (route, translate, connect). Everything after is a refinement of one of these.

## Message Channel
🎯 A logical pipe — a named "postal route" — that a sender drops messages into and receivers read from. It's the *decoupler*: sender and receiver never touch, they only share the channel's name.
**Use when / avoid:** you want sender and receiver independent in time and identity · avoid when a direct in-process call is simpler (don't mail a letter to the desk beside you).
**Shape:** `producer → [channel] → consumer`.
**See:** the role-name view [d-06 · Channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel); channel *kinds* in Group 2. *Exemplars:* JMS Destination, RabbitMQ queue, Kafka topic.

## Message
🎯 The letter itself — a self-contained unit of data (a header envelope + a body) that travels a channel. Headers carry routing/metadata; the body carries the payload.
**Use when / avoid:** always — it's the atom of messaging · the design choice is really *which kind* (Command/Document/Event, Group 3).
**Shape:** `{ headers: {...}, body: <payload> }`.
**See:** [d-04 · Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) for object↔message. *Exemplars:* JMS `Message`, Kafka `ProducerRecord`, AMQP frames.

## Pipes and Filters
🎯 Chain independent processing steps (**filters**) connected by channels (**pipes**); each filter does one transform and is blissfully ignorant of its neighbors, so you can reorder or reuse them freely.
**Use when / avoid:** sequential, composable, testable-in-isolation processing · avoid when steps must share one transaction or mutable state.
**Shape:** `source → [filter] → pipe → [filter] → sink`.
**⚠️ Not to be confused with:** the *architectural style* [a-02 · Pipes and Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) (whole-system topology) or the concurrency role [c-12 · Pipeline](c-12-concurrency-patterns.md#pipeline) (staged threads). Here it's the *messaging* framing.
**See:** Splitter + Aggregator build pipelines. *Exemplars:* Apache Camel routes, Unix pipes, GStreamer.

## Message Router
🎯 The switchboard: consume from one channel and forward each message *unchanged* to one of several output channels based on a decision rule. It decides **where next** — nothing else.
**Use when / avoid:** the destination depends on conditions · avoid when you want every recipient to get a copy (that's Recipient List / Pub-Sub).
**Pitfall:** letting the router *transform* the body — keep that in a Translator, or you've built an untestable blob.
**See:** its specializations — Content-Based Router, Dynamic Router, Recipient List (Group 4); role view [d-04 · Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router). *Exemplars:* Camel `.choice()`, Spring Integration `<router>`.

## Message Translator
🎯 The interpreter: convert a message from one data format to another so systems that disagree on shape can still talk.
**Use when / avoid:** bridging schemas/encodings between systems · avoid when you're only adding or removing fields (Content Enricher / Content Filter are narrower and clearer).
**Shape:** `msg(format A) → [translate] → msg(format B)`.
**See:** refinements Envelope Wrapper / Content Enricher / Normalizer / Canonical Data Model (Group 5); role view [d-04 · Translator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#translator). *Exemplars:* Camel `MessageTranslator`, MapStruct, XSLT.

## Message Endpoint
🎯 The mailbox slot bolted onto an application — the glue code where an app connects to the messaging system, so business logic never sees raw `send()`/`receive()`.
**Use when / avoid:** always, to keep app code messaging-agnostic and testable.
**See:** the endpoint *styles* in Group 6 (Gateway, Mapper, Consumers, Service Activator); role view [d-02 · Port](../part-d-lingo-concepts/d-02-boundaries-and-access.md#port). *Exemplars:* JMS `MessageProducer`/`MessageConsumer`, Spring Integration endpoints.

---

**📮 Group 2 · Messaging Channels — the kinds of pipe.** A channel isn't just "a queue"; the book distinguishes channels by *delivery semantics* (one receiver vs many), *type safety*, *failure handling*, and *what they connect*. (Publish-Subscribe Channel and Message Bus belong to this group too, but they were promoted to [c-06](c-06-messaging-and-concurrency.md#pub-sub).)

## Point-to-Point Channel
🎯 A channel where **exactly one** receiver consumes each message — a queue. Even with many listeners attached, a given message is delivered once.
**Use when / avoid:** each message represents one job that must be done once (process this payment) · avoid when every subscriber must see it (use [Pub-Sub](c-06-messaging-and-concurrency.md#pub-sub)).
**See:** Competing Consumers (many workers, still once-each). *Exemplars:* RabbitMQ queue, Amazon SQS, JMS Queue.

## Datatype Channel
🎯 A channel that carries only **one message type**, so a receiver knows the shape without inspecting each message ("this pipe only ever carries invoices").
**Use when / avoid:** you want type-safety at the transport boundary · avoid when a stream is genuinely heterogeneous (add a Format Indicator or a Selective Consumer instead).
**See:** Format Indicator, Selective Consumer. *Exemplars:* Kafka topic-per-event-type, strongly-typed MassTransit consumers.

## Invalid Message Channel
🎯 A side channel where a receiver deposits messages it *understood the transport of* but **can't process** (malformed, unexpected, failing business rules) — so bad input isn't silently lost.
**Use when / avoid:** you must retain and inspect rejects · avoid when a message is simply undeliverable (that's the next entry).
**⚠️ Not to be confused with:** Dead Letter Channel — *this* is "receiver says no", that is "system can't deliver".
**See:** Dead Letter Channel, Wire Tap. *Exemplars:* Spring Integration error channel, ActiveMQ.

## Dead Letter Channel
🎯 Where the **messaging system itself** parks messages it cannot deliver — TTL expired, retries exhausted, queue gone. The morgue for undeliverable mail. ⚰️
**Use when / avoid:** undeliverable ≠ discardable and you need to inspect/replay · avoid when drop-on-fail is genuinely fine.
**See:** Message Expiration, Guaranteed Delivery, and resilience [c-07 · Retry and Backoff](c-07-resilience-and-integration.md#retry-and-backoff). *Exemplars:* RabbitMQ dead-letter exchange (DLX), SQS DLQ, Azure Service Bus dead-letter subqueue.

## Guaranteed Delivery
🎯 Persist each message to durable storage so delivery survives a crash of the broker, sender, or receiver — the postal service promises the letter arrives even if the truck burns.
**Use when / avoid:** message loss is unacceptable (orders, payments) · avoid when latency beats durability and loss is tolerable (live market ticks).
**Cost:** disk I/O and throughput — durability is never free.
**See:** Durable Subscriber, Transactional Client. *Exemplars:* Kafka's replicated log, persistent RabbitMQ queues, JMS `PERSISTENT` delivery mode.

## Channel Adapter
🎯 Connect a **non-messaging** app or data source to a channel: read its API/DB/files and publish messages (or consume messages and drive its API). The on-ramp for systems that don't speak messaging.
**Use when / avoid:** integrating legacy/external systems that have no message interface · avoid when the system already emits messages.
**⚠️ Not to be confused with:** Messaging Bridge (messaging↔messaging). This is **app↔messaging**.
**See:** role view [d-02 · Adapter Role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role). *Exemplars:* Camel components, Kafka Connect, Debezium (CDC).

## Messaging Bridge
🎯 Connect **two messaging systems** so messages flow across them (ActiveMQ ↔ RabbitMQ, on-prem ↔ cloud, region ↔ region) — a diplomatic pouch between two postal services.
**Use when / avoid:** federating brokers, migrating between them, or spanning regions · avoid when one broker suffices.
**See:** Channel Adapter (the app-side cousin); Azure lists this among cloud patterns but it originates here. *Exemplars:* Camel bridge routes, Kafka MirrorMaker, Azure Service Bus bridges.

---

**✉️ Group 3 · Message Construction — the shape of a message.** Once you have channels, you must decide *what a message means and how it's structured*: is it a command, a fact, or just data? Does it expect a reply? How do replies find their way home, and how do you correlate, sequence, and expire them?

## Command Message
🎯 A message that tells another app to **do something** — asynchronous RPC / task dispatch. "Charge this card."
**Use when / avoid:** you want an action performed but not synchronously · avoid when broadcasting a fact (Event) or just shipping data (Document).
**See:** GoF [c-03 · Command](c-03-behavioral.md#command); the trio contrast under Document/Event Message. *Exemplars:* MassTransit `Send`, NServiceBus commands.

## Document Message
🎯 A message that transfers **data** — a record, a result set, a payload — without implying an action or announcing an event. "Here is the invoice."
**Use when / avoid:** moving data between apps where the receiver decides what to do · avoid when intent (do-this) or notification (this-happened) matters.
**🧠 The trio:** *Command* = do this · *Event* = this happened · *Document* = here's data. *Exemplars:* JSON/XML/Avro payloads over queues.

## Event Message
🎯 A message announcing that **something happened**; receivers decide whether and how to react. The sender doesn't know or care who listens.
**Use when / avoid:** decoupled notification, event-driven integration · avoid when you need a *specific* action guaranteed (use Command).
**See:** [c-06 · Pub-Sub](c-06-messaging-and-concurrency.md#pub-sub), [c-06 · Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing), role [d-06 · Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter). *Exemplars:* Kafka domain events, MassTransit `Publish`.

## Request-Reply
🎯 Two messages on (usually) two channels: a request, then a matching reply — RPC built out of messaging.
**Use when / avoid:** the caller genuinely needs an answer · avoid when fire-and-forget works (blocking on a reply reintroduces coupling).
**Pairs with:** Return Address (where to reply) + Correlation Identifier (which request this answers).
**See:** [c-11 · Asynchronous Request-Reply](c-11-cloud-and-distributed.md#asynchronous-request-reply). *Exemplars:* RabbitMQ RPC, MassTransit request client.

## Return Address
🎯 The request carries the channel the reply should go to (a header), so the replier isn't hardwired to one requester — a self-addressed stamped envelope. 📩
**Use when / avoid:** multiple requesters share one service · avoid when there's exactly one fixed reply channel.
**Shape:** header `reply-to: <channel>`.
**See:** Request-Reply, Smart Proxy. *Exemplars:* JMS `JMSReplyTo`, AMQP `reply_to`.

## Correlation Identifier
🎯 A token stamped on the reply that matches it back to its originating request among thousands in flight. The claim-ticket stub. 🎟️
**Use when / avoid:** any async request/reply, saga, or trace · avoid only in strictly synchronous 1:1 calls.
**Shape:** header `correlation-id`.
**See:** Process Manager, Message History, and distributed tracing. *Exemplars:* AMQP `correlation_id`, W3C `traceparent`.

## Message Sequence
🎯 Split a payload too large for one message into an **ordered set of chunks**, each marked with position and end-flag, to be reassembled downstream.
**Use when / avoid:** genuinely large or streamed payloads · avoid when Claim Check (store-and-reference) is cleaner.
**Shape:** headers `sequence-number`, `sequence-size`, `end`.
**See:** Claim Check, Resequencer, Aggregator (reassembly). *Exemplars:* chunked transfer over messaging, multipart uploads.

## Message Expiration
🎯 Stamp a message with a deadline; past it, the message is stale and should be discarded or dead-lettered rather than acted on. Milk with a "best before" date. 🥛
**Use when / avoid:** time-sensitive data (quotes, OTPs, cache invalidations) · avoid when every message must eventually be processed no matter how late.
**Shape:** header `ttl` / `expiration`.
**See:** Dead Letter Channel. *Exemplars:* RabbitMQ per-message TTL, JMS `timeToLive`.

## Format Indicator
🎯 Tag a message with its format or schema **version**, so new formats can coexist with old consumers instead of breaking them on the day you change the wire.
**Use when / avoid:** schemas will evolve (they always do) · avoid only for a truly frozen format.
**Shape:** header `content-type` / `schema-version`.
**See:** Canonical Data Model, Message Translator. *Exemplars:* Confluent Schema Registry (Avro versions), HTTP `Content-Type`.

---

**🚦 Group 4 · Message Routing & Composition — how a message finds its way.** This is the traffic system: switchboards that choose a path, gates that drop traffic, and the split-then-recombine choreography that turns one message into many and back into one. It's the richest group — and home to all three flagship snippets.

## Content-Based Router
🎯 A [Message Router](#message-router) that looks **inside** each message and forwards it (unchanged) to the channel matching its content.

Here's the whole idea in one class — an order router that dispatches by payment method. Notice it only *decides*; it never touches the body:

```csharp
// Content-Based Router: inspect the message, pick ONE destination channel, forward intact.
// The router adds and removes nothing — its single job is "where does this go next?".
public sealed class PaymentRouter
{
    private readonly IChannel _card, _bank, _crypto, _invalid;

    public PaymentRouter(IChannel card, IChannel bank, IChannel crypto, IChannel invalid)
        => (_card, _bank, _crypto, _invalid) = (card, bank, crypto, invalid);

    public Task RouteAsync(OrderMessage msg)
    {
        IChannel target = msg.PaymentMethod switch
        {
            "card"   => _card,
            "ach"    => _bank,
            "crypto" => _crypto,
            _        => _invalid,   // unknown content → Invalid Message Channel, never dropped
        };
        return target.SendAsync(msg);   // forwarded whole; routing logic stays out of the payload
    }
}
```

**Takeaway:** a router owns *routing logic only* — push any reshaping into a [Message Translator](#message-translator). In Apache Camel this collapses to one line: `.choice().when(header("paymentMethod").isEqualTo("card")).to("direct:card")…`.
**Use when / avoid:** the destination is a function of content · avoid when the rule set changes at runtime (Dynamic Router) or you need every recipient (Recipient List).
**See:** Dynamic Router, Recipient List, [d-04 · Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router).

## Message Filter
🎯 A one-in / one-or-zero-out **gate**: if the message fails a predicate, it's silently dropped from the flow (not an error, not a dead letter).

The pattern is tiny but the *semantics* are the lesson — dropping is intentional, not a failure:

```csharp
// Message Filter: forward messages that pass the predicate; silently discard those that don't.
// Discarding is a normal outcome here — filtering is NOT error handling.
public sealed class MessageFilter<T>
{
    private readonly Func<T, bool> _accept;
    private readonly IChannel<T> _out;

    public MessageFilter(Func<T, bool> accept, IChannel<T> outbound)
        => (_accept, _out) = (accept, outbound);

    public Task HandleAsync(T message)
        => _accept(message)                       // e.g. m => m.Amount >= 1000m  (large trades only)
            ? _out.SendAsync(message)
            : Task.CompletedTask;                 // dropped on purpose
}
```

**Takeaway:** three "filter" siblings, three scopes — a **Message Filter** drops *whole messages*, a [Content Filter](#content-filter) drops *fields*, a [Selective Consumer](#selective-consumer) filters *at the endpoint*. Same verb, don't mix them up. Camel: `.filter(simple("${body.amount} >= 1000"))`.
**Use when / avoid:** you want to quietly ignore irrelevant traffic · avoid when a reject must be recorded (use Invalid Message Channel).
**See:** [d-04 · Filter](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter).

## Dynamic Router
🎯 A router whose **rule table is reconfigurable at runtime** — destinations register and update themselves without a redeploy.
**Use when / avoid:** routes change while the system runs (feature flags, tenant onboarding) · avoid when static routing is enough (simpler, safer).
**See:** Content-Based Router (static sibling), Routing Slip, Control Bus (how you'd reconfigure it). *Exemplars:* Camel Dynamic Router, control-plane-driven routing.

## Recipient List
🎯 Inspect a message, **compute a list** of recipients, and send a copy to each — targeted multicast, unlike Pub-Sub's blind broadcast.
**Use when / avoid:** the set of recipients depends on the message · avoid when *all* subscribers should get it ([Pub-Sub](c-06-messaging-and-concurrency.md#pub-sub)).
**See:** Scatter-Gather (list *then* aggregate replies). *Exemplars:* Camel `recipientList`, notification fan-out engines.

## Splitter
🎯 Break one **composite** message (an order with many line items) into individual messages that flow and process separately.
**Use when / avoid:** each element needs independent handling · avoid when the whole must stay atomic.
**Pairs with:** Aggregator (to recombine), Composed Message Processor.
**See:** Message Sequence. *Exemplars:* Camel `split()`, Spring Integration splitter.

## Aggregator
🎯 The **stateful** fan-in: buffer messages that share a correlation key until a completion rule fires (a count is reached, or a timeout elapses), then emit **one** combined message.

This is the pattern most people get subtly wrong, so trace it — note the two knobs (correlation key + completion condition) and the timeout caveat:

```csharp
// Aggregator: STATEFUL. Buffer messages by correlation key; when the completion condition
// is met, release ONE aggregate downstream. (Real systems also release on a timeout.)
public sealed class OrderAggregator
{
    private readonly Dictionary<string, List<LineItem>> _buffer = new();
    private readonly int _expectedPerOrder;
    private readonly IChannel<Order> _out;

    public OrderAggregator(int expectedPerOrder, IChannel<Order> outbound)
        => (_expectedPerOrder, _out) = (expectedPerOrder, outbound);

    public Task OnItemAsync(LineItemMessage msg)
    {
        var items = _buffer.TryGetValue(msg.OrderId, out var list)
            ? list
            : _buffer[msg.OrderId] = new List<LineItem>();
        items.Add(msg.Item);

        if (items.Count < _expectedPerOrder)
            return Task.CompletedTask;              // not complete yet — keep buffering

        _buffer.Remove(msg.OrderId);               // completion condition met: release
        return _out.SendAsync(new Order(msg.OrderId, items));
        // WARNING: without a timeout, one lost item stalls this group forever.
    }
}
```

**Takeaway:** an Aggregator needs exactly two things every framework exposes — a **correlation key** and a **completion strategy** (size, timeout, or predicate). It's the mirror of a [Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer), but folding *messages across time* instead of items in a collection. Camel: `.aggregate(header("orderId"), new MyStrategy()).completionSize(n)`.
**Use when / avoid:** you must recombine split/scattered results · avoid when a stateless one-pass reduce suffices.
**See:** Splitter, Scatter-Gather, Resequencer, [d-04 · Aggregator](../part-d-lingo-concepts/d-04-transformation-and-flow.md#aggregator).

## Resequencer
🎯 Buffer **out-of-order** messages and re-emit them in order by a sequence field — a bouncer putting a jostled queue back in line.
**Use when / avoid:** order matters but the transport reordered them (parallel paths, retries) · avoid when processing is order-insensitive.
**Note:** stateful — needs a buffer and a timeout so a missing number can't block forever.
**See:** Message Sequence, Aggregator. *Exemplars:* Camel `resequence()`.

## Composed Message Processor
🎯 The full choreography: **Splitter → route/process each part → Aggregator** — decompose a composite message, handle each item (possibly differently), then recombine one result.
**Use when / avoid:** a message holds heterogeneous items needing different handling then a single response · avoid when items are uniform (a plain Splitter+Aggregator reads clearer).
**See:** Splitter, Aggregator, Scatter-Gather. *Exemplars:* Camel composed message processor.

## Scatter-Gather
🎯 Broadcast a request to multiple recipients (via [Recipient List](#recipient-list) or Pub-Sub), then use an [Aggregator](#aggregator) to combine their replies — "get three quotes, pick the best." 💰
**Use when / avoid:** fan-out/fan-in for best-of or completeness · avoid when a single responder answers.
**See:** cloud [c-11 · Gateway Aggregation](c-11-cloud-and-distributed.md#gateway-aggregation) (the API-edge cousin). *Exemplars:* Camel scatter-gather, quote/pricing engines.

## Routing Slip
🎯 Attach an **ordered list of steps** to the message itself; each step processes then forwards to the next on the slip — a travel itinerary the message carries.
**Use when / avoid:** the pipeline varies per message and each is decided up front · avoid when the route is fixed (Pipes and Filters) or needs mid-flight decisions (Process Manager).
**See:** Process Manager (central brain) vs Routing Slip (self-routing). *Exemplars:* Camel `routingSlip`, MassTransit Courier.

## Process Manager
🎯 A **central, stateful** component that maintains the state of a multi-step flow and decides the *next* step from each incoming reply — the orchestrator behind long-running business transactions.
**Use when / avoid:** complex workflows with branching and compensation · avoid when a linear Routing Slip does the job.
**🔗 Cross-ref:** this is the orchestration engine that implements a [c-06 · Saga](c-06-messaging-and-concurrency.md#saga); as a role it's an [d-01 · Orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator).
**⚠️ Not to be confused with:** the *choreographed* saga variant ([c-11 · Choreography](c-11-cloud-and-distributed.md#choreography)) which has no central manager. *Exemplars:* Camunda/Zeebe, MassTransit state machines, NServiceBus Sagas.

## Message Broker
🎯 A **central hub** that receives messages and routes them to their destinations, so senders and receivers only ever know the broker — not each other.
**Use when / avoid:** many-to-many endpoint decoupling through one routing point · avoid when you actually want a shared, app-integrating backbone.
**⚠️ Not to be confused with:** [c-06 · Message Bus](c-06-messaging-and-concurrency.md#message-bus) — a Broker is a *routing hub* (hub-and-spoke), a Bus is a *shared backbone* (common data model + distributed plumbing). Also distinct from the generic role [d-02 · Broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker).
**See:** Message Router (a broker routes internally). *Exemplars:* RabbitMQ, ActiveMQ, Azure Service Bus.

---

**🔧 Group 5 · Message Transformation — reshaping the message.** Routing decides *where*; transformation decides *what shape*. These six add, remove, wrap, externalize, unify, or standardize a message's data — the tailors of the postal service.

## Envelope Wrapper
🎯 Wrap a message in an **envelope** (headers, security tokens, metadata) that some infrastructure demands, then unwrap it on the way out — put the letter in the courier's official pouch.
**Use when / avoid:** transport/middleware requires a format your payload lacks · avoid when the raw message already conforms.
**See:** Message Translator, [d-02 · Adapter Role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role). *Exemplars:* SOAP envelopes, CloudEvents, WS-Security wrappers.

## Content Enricher
🎯 **Add** missing data to a message by looking it up elsewhere (a DB, a service) — the downstream needs a customer's address the source message didn't carry.
**Use when / avoid:** consumers need fields the producer can't supply · avoid when the data is already present (don't re-fetch).
**⚠️ Contrast:** Content Filter *removes*; Enricher *adds*.
**See:** [c-05 · Data Mapper](c-05-enterprise-patterns.md#data-mapper) for the lookup side. *Exemplars:* Camel `enrich`/`pollEnrich`, reference-data lookups.

## Content Filter
🎯 **Remove or simplify** fields in a message — strip sensitive data, drop noise, shrink an oversized payload to what the consumer actually needs.
**Use when / avoid:** privacy, size, or downstream simplicity · avoid when the consumer needs the full payload.
**⚠️ Contrast:** a [Message Filter](#message-filter) drops *whole messages*; a Content Filter drops *fields*.
**See:** Claim Check (for size), Canonical Data Model. *Exemplars:* Camel content filter, field projections.

## Claim Check
🎯 Store a large payload in an **external store** and pass only a small **claim token**; a later step redeems the token to rehydrate the data — coat check for heavy messages. 🧥
**Use when / avoid:** payloads too big for the bus, or you want to keep them off the message path · avoid for small messages (needless indirection).
**See:** Message Sequence (the split-it alternative); Azure catalogs it as a cloud pattern but it originates here. *Exemplars:* S3/Blob + pointer message, Azure Blob + Service Bus.

## Normalizer
🎯 Route semantically-equivalent messages that arrive in **different formats** each through the right Translator, producing one common format — many dialects in, one language out.
**Use when / avoid:** you ingest the same concept from many sources/formats · avoid when there's a single input format.
**Shape:** `Content-Based Router → per-format Translator → common format`.
**See:** Canonical Data Model (the target format), [d-04 · Normalizer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#normalizer). *Exemplars:* Camel normalizer.

## Canonical Data Model
🎯 Define **one shared internal format**; every app translates to and from it, so you avoid the N² explosion of point-to-point translators — everyone speaks the lingua franca, not each other's dialects.
**Use when / avoid:** many apps integrating (the classic ESB problem) · avoid for 2–3 systems where direct translation is cheaper than the abstraction.
**See:** Normalizer, Message Translator, Format Indicator. *Exemplars:* enterprise CDMs, industry standards like HL7/FHIR, ISO 20022.

---

**🔌 Group 6 · Messaging Endpoints — how applications plug in.** The endpoint is where your code meets the pipe. These eleven patterns cover *how* an app sends and receives: hiding the messaging behind a domain API, mapping objects to messages, controlling transactions, and the many flavors of consumer.

## Messaging Gateway
🎯 Wrap the messaging API behind a **domain-specific interface**, so business code calls `orders.Place(order)` — never `channel.Send(...)`. Keeps app code messaging-agnostic and unit-testable.
**Use when / avoid:** you want the domain layer free of transport concerns · avoid when a thin app genuinely is the messaging.
**⚠️ Not to be confused with** (the big one 🎯): PoEAA [c-09 · Gateway](c-09-enterprise-poeaa-remainder.md#gateway) (wraps *any* external system), cloud [c-11 · API Gateway](c-11-cloud-and-distributed.md#api-gateway) (edge HTTP entry point), and the generic role [d-02 · Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway). *This* one specifically hides **messaging**.
**See:** Service Activator (the inbound mirror). *Exemplars:* Spring Integration `@MessagingGateway`, MassTransit request-client wrappers.

## Messaging Mapper
🎯 Move data between **domain objects and messages**, keeping the two independent — neither the domain model nor the wire format knows about the other.
**Use when / avoid:** your domain model and message schema differ (they should) · avoid when they're trivially identical.
**⚠️ Not to be confused with:** PoEAA [c-09 · Mapper](c-09-enterprise-poeaa-remainder.md#mapper) and [c-05 · Data Mapper](c-05-enterprise-patterns.md#data-mapper) — those map object↔**database**. This maps object↔**message**.
**See:** role view [d-04 · Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper). *Exemplars:* MapStruct / AutoMapper applied at the messaging edge.

## Transactional Client
🎯 Let the client wrap its **send/receive in a transaction**, so message operations commit atomically — often together with a database write.
**Use when / avoid:** you need exactly-once-ish semantics across DB + messaging · avoid when at-least-once + idempotency is simpler (usually is).
**See:** Idempotent Receiver, [c-06 · Outbox](c-06-messaging-and-concurrency.md#outbox). *Exemplars:* JMS transacted sessions, Kafka transactions.

## Polling Consumer
🎯 The consumer **asks** for the next message when *it* is ready (pull). The consumer sets the pace. 🎣
**Use when / avoid:** the consumer must control throughput or batch windows · avoid when low latency matters (Event-Driven).
**Also known as:** synchronous receiver.
**See:** Event-Driven Consumer (the push twin), Competing Consumers. *Exemplars:* Kafka `poll()`, JMS `receive()`, SQS long-polling.

## Event-Driven Consumer
🎯 The messaging system **pushes** messages to a handler as they arrive (callback). Reactive, low-latency, no idle polling.
**Use when / avoid:** you want minimal latency and event-driven code · avoid when you need to throttle intake yourself (Polling gives backpressure).
**Also known as:** asynchronous receiver.
**See:** [d-06 · Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler). *Exemplars:* JMS `MessageListener`, RabbitMQ consumer callbacks, MassTransit consumers.

## Competing Consumers
🎯 Attach **multiple consumers to one** [Point-to-Point Channel](#point-to-point-channel); each message goes to exactly one of them, so throughput scales with worker count.
**Use when / avoid:** parallelize independent work off one queue · avoid when strict cross-message ordering is required (parallelism reorders).
**🔗 Cross-ref:** the concurrency form is [c-06 · Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer).
**See:** Message Dispatcher (in-process cousin), Idempotent Receiver (needed under at-least-once). *Exemplars:* SQS worker fleets, Kafka consumer groups, RabbitMQ prefetch workers.

## Message Dispatcher
🎯 A **single** consumer receives all messages on a channel, then hands each to an appropriate **performer** in-process — coordinating concurrency itself.
**Use when / avoid:** you want one connection but parallel handling, or need central control over dispatch · avoid when independent connections are fine (Competing Consumers).
**⚠️ Contrast:** Competing Consumers = many connections; Message Dispatcher = one connection, many workers.
**See:** role view [d-01 · Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher). *Exemplars:* Spring Integration dispatcher, thread-pool dispatch.

## Selective Consumer
🎯 A consumer that filters **which messages it will receive** using a selector/criteria at subscription time — it only pulls what it cares about.
**Use when / avoid:** one shared channel but a consumer wants a subset · avoid when a Datatype Channel per type is cleaner.
**⚠️ Contrast:** a [Message Filter](#message-filter) drops mid-flow; a Selective Consumer filters **at the endpoint**, so unwanted messages are never delivered to it.
**See:** Datatype Channel. *Exemplars:* JMS message selectors, RabbitMQ topic/header bindings.

## Durable Subscriber
🎯 A subscriber that **misses nothing while offline** — the broker retains messages for it and replays them when it reconnects. The neighbor who holds your mail while you're on vacation. 🏖️
**Use when / avoid:** subscribers go offline but must catch up on every message · avoid when only the latest value matters.
**See:** Guaranteed Delivery, [c-06 · Pub-Sub](c-06-messaging-and-concurrency.md#pub-sub). *Exemplars:* JMS durable subscriptions, Kafka consumer offsets, Azure Service Bus durable subscriptions.

## Idempotent Receiver
🎯 Handle **duplicate deliveries safely** so processing a message twice has the same effect as once — dedup by message id, or make the operation naturally idempotent.
**Use when / avoid:** at-least-once delivery (the default of most brokers) · essential alongside Competing Consumers and retries.
**Pitfall:** assuming exactly-once from the broker — you almost never get it; build idempotency instead.
**See:** Transactional Client, [c-06 · Outbox](c-06-messaging-and-concurrency.md#outbox). *Exemplars:* dedup tables, Kafka idempotent producer + consumer-side dedup.

## Service Activator
🎯 Connect a service so it can be invoked by **both messaging and direct callers** — one implementation, two front doors.
**Use when / avoid:** you want to reuse a service across transports without duplicating logic · avoid when a service is messaging-only.
**See:** [d-02 · Facade Service](../part-d-lingo-concepts/d-02-boundaries-and-access.md#facade-service); Messaging Gateway (the reverse direction — app→messaging). *Exemplars:* Spring Integration `@ServiceActivator`, Camel bean binding.

---

**🛠️ Group 7 · System Management — operating the whole thing.** A running integration is a living system: you must configure it, watch it, audit it, test it, and clean up after it — without disturbing the message flow. These eight are the ops toolkit.

## Control Bus
🎯 A **separate channel** to administer and monitor the messaging system — push config, start/stop routes, gather metrics — running alongside (never mixed with) the data flow.
**Use when / avoid:** you need to operate flows at runtime · avoid when static config + external monitoring suffice.
**See:** Dynamic Router (a common control-bus target), cloud [c-11 · Health Endpoint Monitoring](c-11-cloud-and-distributed.md#health-endpoint-monitoring). *Exemplars:* Spring Integration Control Bus, Camel JMX management.

## Detour
🎯 Conditionally route messages **through extra steps** (validation, debugging, transformation) via a control switch you can flip on demand.
**Use when / avoid:** you want to turn inspection/validation on without a redeploy · avoid when the extra steps should always run (just put them in the route).
**See:** Content-Based Router, Wire Tap, Control Bus (the switch). *Exemplars:* Camel `intercept` + conditional `when`.

## Wire Tap
🎯 Copy each message off a channel to a **secondary channel** for inspection/audit — a listening device on the line that never disturbs the conversation. 🔎
**Use when / avoid:** audit, monitoring, analytics, or debugging · avoid anything that would *alter* the main flow (a tap must be transparent).
**See:** Message Store, Message History, Smart Proxy. *Exemplars:* Camel `wireTap`, broker mirroring.

## Message History
🎯 Attach to each message the **list of components it has visited** — a stamped passport that makes tangled routes debuggable.
**Use when / avoid:** tracing paths through complex topologies · avoid when it bloats messages or leaks internal topology to untrusted consumers.
**See:** Correlation Identifier, distributed tracing (baggage). *Exemplars:* Camel message history, OpenTelemetry trace context.

## Message Store
🎯 **Persist** message data (typically fed by a [Wire Tap](#wire-tap)) for later reporting, analysis, or replay — without holding up the live flow.
**Use when / avoid:** analytics, audit, or replay requirements · avoid when messages are transient and retention adds only cost/risk.
**See:** role view [d-03 · Store](../part-d-lingo-concepts/d-03-data-and-state.md#store); [c-06 · Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing) is the log-as-truth cousin. *Exemplars:* Wire Tap → warehouse, retained Kafka topics.

## Smart Proxy
🎯 A proxy that intercepts **both the request and the reply** for a service, so it can track metrics/SLAs, add behavior, and still route replies correctly.
**Use when / avoid:** you must measure or augment a service (often one you don't own) end to end · avoid when a plain Wire Tap (one-way) is enough.
**Mechanics:** combines Wire Tap + Return Address rewriting so replies come back through the proxy.
**See:** role view [d-02 · Proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy), Test Message. *Exemplars:* service-mesh sidecars (Envoy), API proxies.

## Test Message
🎯 Inject **synthetic probe messages** into a live flow that a [Smart Proxy](#smart-proxy) separates back out — actively verifying components are alive and producing correct results.
**Use when / avoid:** active health checks / canaries on a running pipeline · avoid when passive monitoring already tells you enough.
**See:** cloud [c-11 · Health Endpoint Monitoring](c-11-cloud-and-distributed.md#health-endpoint-monitoring), Smart Proxy. *Exemplars:* synthetic canaries, heartbeat/probe messages.

## Channel Purger
🎯 **Remove leftover or stale messages** from a channel — between test runs, after a bad deploy, or to clear a poisoned backlog. The reset button. 🧹
**Use when / avoid:** you need a clean channel state · avoid in production unless you're certain those messages are disposable — this is **destructive**.
**Pitfall:** purging a queue that still holds real work = silent data loss. Handle with care.
**See:** Dead Letter Channel (where you'd move poison instead of purging). *Exemplars:* RabbitMQ queue purge, broker admin/management tools.

---

## 🎁 Takeaways

- **EIP is the messaging dictionary the tools speak.** 📖 Apache Camel, Spring Integration, MassTransit, and NServiceBus expose these 59 as first-class operators — learn the names once, read every ESB fluently.
- **Six waves mirror a message's life:** *Systems* (root parts) → *Channels* (kinds of pipe) → *Construction* (message shape) → *Routing* (finding the way) → *Transformation* (reshaping) → *Endpoints* (plugging in) → *System Management* (operating it). When lost, ask "which stage of the message's life am I designing?"
- **The three you can trace, you can build:** [Content-Based Router](#content-based-router) (decide where), [Message Filter](#message-filter) (decide whether), [Aggregator](#aggregator) (fan-in with a completion strategy). Everything else is a variation on *route*, *transform*, or *endpoint*.
- **Mind the name minefield** ⚠️: [Messaging Gateway](#messaging-gateway) ≠ [PoEAA Gateway](c-09-enterprise-poeaa-remainder.md#gateway) ≠ [API Gateway](c-11-cloud-and-distributed.md#api-gateway) ≠ [role Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway); [Messaging Mapper](#messaging-mapper) ≠ [Data Mapper](c-05-enterprise-patterns.md#data-mapper); [Message Broker](#message-broker) (routing hub) ≠ [Message Bus](c-06-messaging-and-concurrency.md#message-bus) (shared backbone); this [Pipes and Filters](#pipes-and-filters) (messaging) ≠ the [style](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) ≠ the [Pipeline](c-12-concurrency-patterns.md#pipeline) role.
- **The overlaps that matter:** [Process Manager](#process-manager) implements a [Saga](c-06-messaging-and-concurrency.md#saga); [Competing Consumers](#competing-consumers) is [Producer-Consumer](c-06-messaging-and-concurrency.md#producer-consumer) over a broker; [Idempotent Receiver](#idempotent-receiver) is what makes at-least-once delivery survivable. Reach for these when [Lens 6](../00-start-here/00-03-the-decomposition-method.md) says "absorb the integration variation."

[← Prev: Enterprise Patterns — The Rest of the PoEAA Catalog](c-09-enterprise-poeaa-remainder.md) · **C · Design Patterns → Enterprise Integration Patterns** · [Next: Cloud & Distributed Patterns →](c-11-cloud-and-distributed.md)
