---
title: "Events & Reactive"
course: "Code Organization Mastery"
part: "D · Lingo & Role Concepts"
lesson: "d-06"
summary: "Eleven role names for code that moves events and signals between things that happen and things that react — Emitter, Publisher/Subscriber, Listener, Observer-role, Sink/Source, Channel, Bus, Signal, Notifier, Handler, and Stream — each mapped to the design pattern that implements it."
---

[← Prev: Lifecycle & Supervision](d-05-lifecycle-and-supervision.md) · **D · Lingo & Role Concepts → Events & Reactive** · [Next: Construction & Assembly →](d-07-construction-and-assembly.md)

# 📡 Events & Reactive

If Part C's [Messaging & Concurrency patterns](../part-c-design-patterns/c-06-messaging-and-concurrency.md) were the city's **postal service and traffic system** — the *tactics* that move things — this chapter names the **people and wires that carry the signals**: the town criers 📣, the switchboards ☎️, the mailboxes 📥, and the nerve fibers 🧠⚡ running under the streets. These are **role names** — [Lens 5](../00-start-here/00-03-the-decomposition-method.md) job titles, not [Lens 6](../00-start-here/00-03-the-decomposition-method.md) patterns. Each one is a *promise*: "I move events between something that **happens** and something that **reacts**."

Every role in this cluster lives on one of three sides of the same story:

- 📣 **Announce** — "something happened!" → **Emitter, Publisher, Notifier, Signal**
- 👂 **React** — "when it does, I do *this*" → **Listener, Observer-role, Handler, Subscriber**
- 🚚 **Transport** — "…and here's the wire it travels on" → **Channel, Bus, Stream, Sink/Source**

The confusion tax here is *brutal*, because in casual speech "emit," "publish," "signal," and "notify" all sound like the same verb. 🗣️ So does "listen," "observe," and "handle." This file's superpower is **telling the near-synonyms apart** — which is why we lead with three disambiguation tables, then define each role alongside the design pattern(s) that actually implement it. And because a role name is a *contract*, we hold it to account: an `Emitter` that secretly blocks on a database call has broken its promise, and we'll say so. 🚫

These roles don't work alone. A [Dispatcher](d-01-execution-and-orchestration.md#dispatcher) (from [`d-01`](d-01-execution-and-orchestration.md)) *routes* an event to the right **Handler**; an [Interceptor / Middleware](d-04-transformation-and-flow.md#interceptor) (from [`d-04`](d-04-transformation-and-flow.md)) wraps that handler to add cross-cutting behavior on the way in and out. Keep those neighbors in your peripheral vision. 👀

## 🧭 How to choose among these

Three clusters, three questions. When two names feel interchangeable, this is where you settle the argument.

### Announce roles

📣 *"Something happened!"* — four ways to say it, and they are **not** interchangeable:

| Role | Announces… | Coupling to receivers | Sync/async | Canonical form |
| --- | --- | --- | --- | --- |
| [Emitter](#emitter) | **named events**, in-process | knows its own listener registry | usually **sync** | Node `EventEmitter` |
| [Publisher](#publisher-subscriber) | **messages to a topic** | **none** — decoupled via a broker | **async** | Kafka / RabbitMQ producer |
| [Notifier](#notifier) | **outbound notifications** to parties | knows *channels*, not the audience | usually async | webhook / email dispatcher |
| [Signal](#signal) | **a value changed** (or a slot fired) | connected *slots* (framework-bound) | either | Qt signal, SolidJS signal |

> 🔑 **Tie-breaker:** in-process + named events → **Emitter**; across a broker to unknown subscribers → **Publisher**; "deliver this to users over email/push/webhook" → **Notifier**; "this reactive value changed, refresh what depends on it" → **Signal**.

### React roles

👂 *"When it does, I do this."* — the receiving side, from thinnest to richest:

| Role | Reacts to… | Shape | Home turf |
| --- | --- | --- | --- |
| [Listener](#listener) | **one named event** | a callback registered on an emitter | UI / servlet events |
| [Observer-role](#observer-role) | a **subject's state change** | an object with `update()` / `OnNext` | GoF Observer, `IObserver<T>` |
| [Handler](#handler) | a **specific event / request / message** | `handle(x)` → effect; may **chain** | Netty `ChannelHandler`, MediatR |
| Subscriber | **messages on a topic** | receives/pulls from a broker or stream | Kafka consumer, Rx `Subscriber` |

> 🔑 **Tie-breaker:** a bare callback → **Listener**; a first-class object in the Observer contract → **Observer-role**; a unit of *response logic* dispatched by type/route (and often chained) → **Handler**; the receiving end of [Pub/Sub](#publisher-subscriber) → **Subscriber**.

### Transport roles

🚚 *"…and here's the wire it travels on."* — the conduits and their endpoints:

| Role | Moves… | Cardinality | Backpressure? | Canonical form |
| --- | --- | --- | --- | --- |
| [Channel](#channel) | **values between tasks/threads** | 1↔1 or m↔n, **typed** | ✅ (bounded) | Go `chan`, tokio `mpsc` |
| [Bus](#bus) | **events among many components** | many↔many | usually ❌ | event bus / message bus |
| [Stream](#stream) | an **ordered sequence over time** | producer → ops → consumer | ✅ | Reactive Streams, RxJS |
| [Sink/Source](#sink-source) | items **in/out at the pipeline ends** | the two *endpoints* | negotiated at the ends | GStreamer `appsrc`/`appsink` |

> 🔑 **Tie-breaker:** point-to-point concurrency with a bound → **Channel**; shared many-to-many broadcast fabric → **Bus**; a *sequence* you apply operators to → **Stream**; the *producing* and *terminating* ends of any of the above → **Source** and **Sink**.

---

## Emitter

**🎯 TL;DR:** The **town crier who keeps a guest list** 📣📋. You tell the emitter "call me when `data` happens" (`on`), it remembers you, and when the moment comes it fires (`emit`) every registered callback — in-process, right now, one-to-many.

**✅ Use when:** you want decoupled, in-process notification of occurrences where the producer shouldn't hard-code its reactors — lifecycle hooks, progress updates, UI/domain events. **🚫 Avoid when:** you need cross-process/network delivery (that's a [Publisher](#publisher-subscriber)), durability/replay, or the "listeners" are really one fixed collaborator (just call it).

**Structure:** `emitter.on(name, fn) → registry` … then `emitter.emit(name, payload) → invoke every fn`.

Here's a minimal emitter — the exact shape behind Node's `EventEmitter`. Notice the trio `On` / `Off` / `Emit`, and why `Off` matters:

```csharp
// In-process, one-to-many, synchronous fan-out keyed by event NAME. This is the Node EventEmitter shape.
public sealed class EventEmitter
{
    private readonly Dictionary<string, List<Action<object?>>> _handlers = new();

    public void On(string evt, Action<object?> handler)
    {
        if (!_handlers.TryGetValue(evt, out var list))
            _handlers[evt] = list = new();
        list.Add(handler);
    }

    // Pairing Off with On is the ONLY thing standing between you and a listener leak.
    public void Off(string evt, Action<object?> handler)
    {
        if (_handlers.TryGetValue(evt, out var list))
            list.Remove(handler);
    }

    public void Emit(string evt, object? payload = null)
    {
        if (!_handlers.TryGetValue(evt, out var list)) return;
        foreach (var handler in list.ToArray())   // snapshot: a handler may On/Off during dispatch
            handler(payload);
    }
}
```

**Takeaway:** the emitter owns the *registry* and does the *fan-out*; the fired code doesn't know who else is listening. That in-process, synchronous fan-out is exactly the [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) pattern wearing a friendlier name.

**🧬 Pattern-DNA / related:** an Emitter is [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) with a named-event registry; promote it across a broker and it becomes [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) (the [Publisher/Subscriber](#publisher-subscriber) role); its framework-flavored cousin is the [Signal](#signal).

**⚠️ Pitfalls & smells:** **listener leaks** (never call `Off`); a synchronous handler doing slow I/O and stalling the emit loop; one handler throwing and killing the rest (isolate them); unbounded listener counts (Node literally warns at 10).

**🌍 Real-world exemplars:** [Node.js `EventEmitter`](https://nodejs.org/dist/latest/docs/api/events.html) ([docs source](https://github.com/nodejs/node/blob/main/doc/api/events.md)) · [GNOME GLib / GObject signals](https://gitlab.gnome.org/GNOME/glib) · [Qt Signals & Slots](https://doc.qt.io/qt-6/signalsandslots.html).

**🧭 Cross-refs:** serves [Lens 5](../00-start-here/00-03-the-decomposition-method.md) (name the role) over a [Lens 6](../00-start-here/00-03-the-decomposition-method.md) Observer; contrast with [Signal](#signal) and [Publisher/Subscriber](#publisher-subscriber) in the [announce table](#announce-roles); powers the [trading signal engine](../part-e-combinations/e-04-case-trading-signal-engine.md).

---

## Publisher Subscriber

**🎯 TL;DR:** A **town crier who shouts into a magic square** 🪄📣 where he can't see the crowd. Publishers post to a **topic**; subscribers on that topic receive it; *neither side holds a reference to the other*. The broker/bus in the middle is the only thing they share — decoupling in **identity, time, and location**.

**✅ Use when:** an event needs an open-ended, changing set of reactors — often across processes/services, at scale, with fan-out (notifications, cache invalidation, cross-context integration). **🚫 Avoid when:** you need a single immediate answer (direct call), strict global ordering/exactly-once you're not ready to engineer, or it's all one in-process object graph (a plain [Emitter](#emitter) is lighter).

**Structure:** `publisher → [ topic on a broker/bus ] → subscriber A, B, C…` — the topic knows the *subject*, never the identities.

An in-process broker makes the decoupling concrete — the publisher names a topic and walks away:

```csharp
// Publishers post to a NAMED topic; every subscriber on that topic receives it. Neither side
// references the other — the broker is all they share, which is what makes them swappable.
public sealed class PubSubBroker
{
    private readonly Dictionary<string, List<Action<Message>>> _topics = new();

    public IDisposable Subscribe(string topic, Action<Message> onMessage)
    {
        if (!_topics.TryGetValue(topic, out var subs))
            _topics[topic] = subs = new();
        subs.Add(onMessage);
        return new Subscription(() => subs.Remove(onMessage));   // dispose to unsubscribe (leak guard)
    }

    public void Publish(string topic, Message msg)
    {
        if (!_topics.TryGetValue(topic, out var subs)) return;
        foreach (var sub in subs.ToArray())   // snapshot: a subscriber may (un)subscribe mid-publish
            sub(msg);                          // fan-out; the publisher never learns who reacted
    }

    private sealed class Subscription(Action dispose) : IDisposable
    {
        public void Dispose() => dispose();
    }
}
```

**Takeaway:** the publisher names the **event/topic**, never the reactors — so adding a fifth subscriber is a zero-touch change to the producer. Real brokers (Kafka, RabbitMQ) add durability, partitioning, and delivery guarantees, but the role contract is this.

**🧬 Pattern-DNA / related:** this role *is* the [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) pattern; the shared infrastructure with routing is a [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) (see the [Bus](#bus) role); the intermediary process is a [Broker](d-02-boundaries-and-access.md#broker). The subscriber side is the [Observer-role](#observer-role) promoted across a boundary.

**⚠️ Pitfalls & smells:** assuming global ordering or exactly-once (it's usually **at-least-once** → duplicates); silent subscriber loss; smuggling tight schema coupling through the payload so it's "decoupled" in name only; unbounded backlog when subscribers fall behind.

**🌍 Real-world exemplars:** [Apache Kafka](https://github.com/apache/kafka) · [RabbitMQ](https://github.com/rabbitmq/rabbitmq-server) · [Eclipse Mosquitto](https://github.com/eclipse/mosquitto) (MQTT) · [Google Cloud Pub/Sub Java client](https://github.com/googleapis/java-pubsub) · [Guava `EventBus`](https://github.com/google/guava/wiki/EventBusExplained).

**🧭 Cross-refs:** the [Lens 6](../00-start-here/00-03-the-decomposition-method.md) force is "one event, many reactions across a boundary"; the mechanism under the [Event-Driven style](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven); starring role in the [notification service case](../part-e-combinations/e-05-case-notification-service.md).

---

## Listener

**🎯 TL;DR:** The **RSVP on the crier's guest list** ✋. A listener is simply *the callback you register* to be run when a named event fires. It's the consumer half of the [Emitter](#emitter)/[Signal](#signal) relationship — no polling, just "call me when it happens."

**✅ Use when:** you want to react to a specific event without the producer knowing your type — UI events, servlet/container lifecycle hooks, framework callbacks. **🚫 Avoid when:** the reaction is heavy or must be reliable/retried (do the work off-thread, or use a [Handler](#handler) behind a queue); or when you'd register so many that flow becomes untraceable.

**Structure:** `source.on(event, listener)` … later `source.off(event, listener)` — register, get called, deregister.

In .NET the language bakes this in with `event` and `+=` / `-=`:

```csharp
// The producer exposes an EVENT; a LISTENER is any callback that subscribes to it.
public sealed class Downloader
{
    public event EventHandler<int>? ProgressChanged;         // the hook listeners attach to
    public void Report(int percent) => ProgressChanged?.Invoke(this, percent);
}

var downloader = new Downloader();
void OnProgress(object? sender, int pct) => Console.WriteLine($"{pct}% done");

downloader.ProgressChanged += OnProgress;   // start listening
downloader.Report(42);                      // → listener fires: "42% done"
downloader.ProgressChanged -= OnProgress;   // stop listening — skip this and you leak the listener
```

**Takeaway:** a listener is the *registration*, not the machinery. The single most common bug is forgetting the `-=`: the emitter keeps a reference, the listener (and everything it captures) never gets collected — the classic **lapsed-listener leak**. 🕳️

**🧬 Pattern-DNA / related:** the listener is the observer half of [Observer](../part-c-design-patterns/c-03-behavioral.md#observer); when it's a richer object with a defined update contract it graduates to the [Observer-role](#observer-role); when it carries real response logic dispatched by type it's a [Handler](#handler).

**⚠️ Pitfalls & smells:** **un-deregistered listeners** (memory leak); heavy/blocking work inside the listener stalling the source; assuming listeners fire in registration order (don't); swallowing exceptions so failures vanish.

**🌍 Real-world exemplars:** [Node.js `EventEmitter`](https://nodejs.org/dist/latest/docs/api/events.html) listeners ([docs source](https://github.com/nodejs/node/blob/main/doc/api/events.md)) · [Google Cloud Pub/Sub Java client](https://github.com/googleapis/java-pubsub) message listeners.

**🧭 Cross-refs:** the receiving side of [Lens 5](../00-start-here/00-03-the-decomposition-method.md)'s event roles; compare against [Observer-role](#observer-role) and [Handler](#handler) in the [react table](#react-roles); attaches to an [Emitter](#emitter) or [Signal](#signal).

---

## Observer Role

**🎯 TL;DR:** A **subscriber to a subject's newsletter** 📰, but as a *proper object* with a defined contract, not a bare lambda. In GoF terms it's the **Observer**; in Reactive Streams it's the **Subscriber** — the thing a subject calls with a value, an error, or "that's all."

**✅ Use when:** you want a one-to-many dependency where dependents update automatically on a subject's change, and you want the receiver to be a first-class, testable object with a clear lifecycle. **🚫 Avoid when:** a simple [Listener](#listener) callback suffices, or the update fan-out cascades into storms (see pitfalls).

**Structure:** `subject.Subscribe(observer)` → on change, `observer.OnNext(value)` (plus `OnError` / `OnCompleted`).

.NET ships the contract as `IObservable<T>` / `IObserver<T>`. The three-signal shape (value / error / done) is the whole pattern:

```csharp
// The .NET Observer contract: a subject is IObservable<T>; the OBSERVER implements IObserver<T> and
// receives a PUSH stream via three signals — a value, a terminal error, or a graceful completion.
public sealed class PriceTicker : IObserver<decimal>
{
    public void OnNext(decimal price) => Console.WriteLine($"tick: {price:C}");
    public void OnError(Exception ex) => Console.WriteLine($"stream failed: {ex.Message}");
    public void OnCompleted() => Console.WriteLine("no more prices");
}

IObservable<decimal> feed = GetPriceFeed();
// Subscribe returns an IDisposable — disposing it is how the observer cleanly detaches.
using IDisposable subscription = feed.Subscribe(new PriceTicker());
```

**Takeaway:** the difference from a plain listener is the **contract**: `OnNext`/`OnError`/`OnCompleted` model a whole *stream* with explicit termination and failure — which is exactly why Reactive Streams and Rx are built on this role.

**🧬 Pattern-DNA / related:** this is the receiving role of [Observer](../part-c-design-patterns/c-03-behavioral.md#observer); across a broker it's the subscriber side of [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub); with backpressure and operators it becomes the consumer of a [Stream](#stream).

**⚠️ Pitfalls & smells:** **update storms/cascades** (A notifies B notifies A…); the lapsed-observer leak (forgot to dispose the subscription); re-entrancy during `OnNext`; ignoring backpressure so a fast subject drowns a slow observer.

**🌍 Real-world exemplars:** [Reactive Streams (JVM)](https://github.com/reactive-streams/reactive-streams-jvm) ([initiative](http://www.reactive-streams.org/)) · [RxJava](https://github.com/ReactiveX/RxJava) · [Qt Signals & Slots](https://doc.qt.io/qt-6/signalsandslots.html).

**🧭 Cross-refs:** the canonical [Lens 6](../00-start-here/00-03-the-decomposition-method.md) Observer, named as a role; richer sibling of [Listener](#listener); feeds into [Stream](#stream) and [Publisher/Subscriber](#publisher-subscriber).

---

## Sink Source

**🎯 TL;DR:** The **faucet and the drain** 🚰🕳️. A **source** *produces* items into a flow; a **sink** *absorbs* them at the far end. Everything between is transforms — but the two ends have names because that's where the flow starts, stops, and negotiates how fast it may go.

**✅ Use when:** you want to model the producing and terminating ends of a pipeline explicitly — media pipelines, ETL, stream ingestion, connectors. **🚫 Avoid when:** the flow is trivial (a function returning a list), or you conflate "endpoint" with "the transforms in the middle" (keep them separate roles).

**Structure:** `Source () → items → [ transforms ] → items → Sink ()` — backpressure is negotiated *at the ends*.

Modeled with `IAsyncEnumerable<T>`: the source *yields*, the sink *pulls* — and pulling at its own pace **is** the backpressure:

```csharp
// SOURCE: emits items into the flow (a socket, file, sensor, or Kafka partition in real life).
static async IAsyncEnumerable<int> Source([EnumeratorCancellation] CancellationToken ct)
{
    for (var i = 0; i < 100 && !ct.IsCancellationRequested; i++)
    {
        await Task.Delay(10, ct);
        yield return i;
    }
}

// SINK: the terminal consumer that absorbs items. It pulls with await foreach at ITS pace, so a
// slow sink naturally throttles a fast source — backpressure, for free, at the endpoint.
static async Task Sink(IAsyncEnumerable<int> source, CancellationToken ct)
{
    await foreach (var item in source.WithCancellation(ct))
        await PersistAsync(item);
}
```

**Takeaway:** naming the ends makes the *shape* of a pipeline legible — you can point at "the source" and "the sink" and reason about failure and backpressure at exactly those two boundaries.

**🧬 Pattern-DNA / related:** source/sink are the endpoints of a [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) flow and the terminals of the [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) style; the conduit between them is a [Channel](#channel) or a [Stream](#stream); a source/sink that bridges an external system is a [Connector](d-02-boundaries-and-access.md#connector).

**⚠️ Pitfalls & smells:** **backpressure mismatch** (fast source, slow sink → OOM or drops); resource leaks at the endpoints (unclosed handles/subscriptions); silent drops on overflow instead of an explicit policy (block / drop / shed).

**🌍 Real-world exemplars:** [GStreamer `appsrc`/`appsink`](https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html) ([source](https://gitlab.freedesktop.org/gstreamer/gstreamer)) · [Reactive Streams (JVM)](https://github.com/reactive-streams/reactive-streams-jvm) · [Tokio channels](https://rs4ts.dev/11-async/08-channels/).

**🧭 Cross-refs:** the [Lens 6](../00-start-here/00-03-the-decomposition-method.md) endpoints of a flow; compared with [Channel](#channel)/[Bus](#bus)/[Stream](#stream) in the [transport table](#transport-roles); central to the [market-data ingestion pipeline](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Channel

**🎯 TL;DR:** A **pneumatic tube between two desks** 🧫➡️. A typed conduit you *send* values into and *receive* them out of, letting concurrent tasks communicate **by passing messages instead of sharing memory**. Give it a bound and it also becomes your backpressure valve.

**✅ Use when:** tasks/threads/goroutines must hand off work safely — worker pools, pipelines, actor mailboxes, fan-in/fan-out. **🚫 Avoid when:** you need durable, replayable, or cross-service messaging (that's a broker/[Bus](#bus)), or a synchronous return value (just call the function).

**Structure:** `sender(s) → [ typed buffer, bounded or unbounded ] → receiver(s)` — capacity is the coupling knob.

This is where **Rust** teaches best: tokio's `mpsc` (many senders, one receiver) makes the bound *and* the backpressure explicit, and `broadcast` flips it to fan-out:

```rust
use tokio::sync::{mpsc, broadcast};

// `mpsc` = many producers, ONE consumer. The capacity makes it bounded, so `send().await`
// SUSPENDS a producer when the buffer is full — that suspension is backpressure.
async fn mpsc_example() {
    let (tx, mut rx) = mpsc::channel::<u64>(32);       // typed, bounded conduit (capacity 32)

    for id in 0..4 {                                    // many producers share cloned senders
        let tx = tx.clone();
        tokio::spawn(async move { let _ = tx.send(id).await; });
    }
    drop(tx);                                           // drop the last sender so the loop can end

    while let Some(msg) = rx.recv().await {             // single consumer drains until all senders gone
        handle(msg).await;
    }
}

// `broadcast` flips the cardinality: EVERY subscriber receives a clone of every message (fan-out).
fn broadcast_example() {
    let (tx, _rx) = broadcast::channel::<Event>(16);
    let mut _a = tx.subscribe();
    let mut _b = tx.subscribe();                        // each receiver gets its own copy of each event
    // tx.send(evt) now reaches BOTH _a and _b
}
```

**Takeaway:** the *bound* is the design decision. Unbounded is not "decoupled," it's "a memory leak with extra steps" — pick a capacity and decide what happens when it's hit (block, drop, or shed). C#'s `System.Threading.Channels.Channel<T>` gives the same contract.

**🧬 Pattern-DNA / related:** a channel is the runtime plumbing of [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer); a single-consumer channel is an [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor)'s mailbox; it's the conduit between a [Sink/Source](#sink-source) and the low-level cousin of a [Stream](#stream). (Beware the false friend: a *Netty* "Channel" means a network connection, not this.)

**⚠️ Pitfalls & smells:** **deadlocks** on unbuffered/blocking channels; task/goroutine leaks when a channel is never closed; unbounded buffering hiding a slow consumer until OOM.

**🌍 Real-world exemplars:** [Go channels](https://go.dev/tour/concurrency/2) · [Tokio channels](https://rs4ts.dev/11-async/08-channels/) · [Apache Kafka](https://github.com/apache/kafka) (durable topic ≈ a distributed channel) · [D-Bus](https://gitlab.freedesktop.org/dbus/dbus).

**🧭 Cross-refs:** absorbs the [Lens 6](../00-start-here/00-03-the-decomposition-method.md) "rate mismatch + backpressure" force; the concurrency primitive under [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer); compared with [Bus](#bus)/[Stream](#stream)/[Sink/Source](#sink-source) in the [transport table](#transport-roles).

---

## Bus

**🎯 TL;DR:** The **city's shared intercom** 📻. Any component can broadcast onto the bus, and any interested component receives — many-to-many, over one common conduit, with **zero direct wiring** between the parts. It's the "everybody's plugged into the same wire" role.

**✅ Use when:** many components must exchange events without knowing each other — decoupled modules in one app, or (as a *message* bus) many services integrating over shared infrastructure. **🚫 Avoid when:** the flow is point-to-point (use a [Channel](#channel)), or you only need one topic's fan-out (a plain [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) topic is lighter and clearer).

**Structure:** `publisher → [ bus: shared transport + routing ] → every registered handler` — the bus owns *transport + routing*, never business logic.

An in-process bus keyed by event **type** — subscribe by type, publish, and the bus fans out:

```csharp
// An in-process event BUS: components subscribe to an event TYPE; the bus routes each published
// event to every handler for that type. Shared transport, zero direct wiring between components.
public sealed class EventBus
{
    private readonly Dictionary<Type, List<Delegate>> _handlers = new();

    public void Subscribe<T>(Action<T> handler)
    {
        if (!_handlers.TryGetValue(typeof(T), out var list))
            _handlers[typeof(T)] = list = new();
        list.Add(handler);
    }

    public void Publish<T>(T evt)
    {
        if (!_handlers.TryGetValue(typeof(T), out var list)) return;
        foreach (var h in list.ToArray())
            ((Action<T>)h)(evt);        // routing by type ONLY — the day business logic moves in here, it's a god-object
    }
}
```

**Takeaway:** the bus is *infrastructure*, not a place for rules. "Smart endpoints, dumb pipes" — the moment a bus starts *deciding* things instead of *delivering* them, it becomes the untraceable hub everyone fears. 😱

**🧬 Pattern-DNA / related:** the role name for the [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) pattern; internally rides [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub); the in-process cousin is [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) (e.g. MediatR); a distributed bus is fronted by a [Broker](d-02-boundaries-and-access.md#broker).

**⚠️ Pitfalls & smells:** **global coupling / hard-to-trace flow** ("who reacts to this event?" → good luck); ordering and threading surprises; one giant shared schema everyone upgrades in lockstep; the bus becoming an undisciplined dumping ground.

**🌍 Real-world exemplars:** [Guava `EventBus`](https://github.com/google/guava/wiki/EventBusExplained) · [GStreamer `GstBus`](https://gstreamer.freedesktop.org/documentation/gstreamer/gstbus.html) · [D-Bus](https://gitlab.freedesktop.org/dbus/dbus) · [RabbitMQ](https://github.com/rabbitmq/rabbitmq-server) / [Apache Kafka](https://github.com/apache/kafka) as distributed transports.

**🧭 Cross-refs:** absorbs the [Lens 6](../00-start-here/00-03-the-decomposition-method.md) "integrate many parts over one conduit" force; scaled-up sibling of [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub); routing to specific destinations is the [Dispatcher](d-01-execution-and-orchestration.md#dispatcher)'s job.

---

## Signal

**🎯 TL;DR:** A **doorbell wired to specific chimes** 🔔. An object *emits* a signal; pre-connected *slots* fire. In classic UI toolkits (Qt, GObject) it's an event; in modern reactive frameworks (SolidJS, Angular) a **signal** is a *value that announces its own changes* so everything derived from it re-runs.

**✅ Use when:** you want decoupled intra-application notification where the emitter doesn't know its receivers — GUI events, framework hooks, or reactive state that should auto-propagate on change. **🚫 Avoid when:** you need cross-process delivery ([Publisher](#publisher-subscriber)) or durable/queued semantics; or when overuse turns control flow into invisible spaghetti. 🍝

**Structure:** `declare signal → connect slot(s) → on emit/change → connected slots run`.

Here's the *reactive-value* flavor — a `Signal<T>` that fires connected slots only when the value actually changes:

```csharp
// A reactive SIGNAL wraps a value and notifies connected "slots" whenever it CHANGES — the shape
// behind Qt signal/slot and modern SolidJS/Angular signals.
public sealed class Signal<T>(T initial)
{
    private T _value = initial;
    private readonly List<Action<T>> _slots = new();     // "slots" = the connected receivers

    public T Value
    {
        get => _value;
        set
        {
            if (EqualityComparer<T>.Default.Equals(_value, value)) return;   // only fire on a REAL change
            _value = value;
            foreach (var slot in _slots.ToArray()) slot(value);              // emit to connected slots
        }
    }

    public void Connect(Action<T> slot) => _slots.Add(slot);
}
```

**Takeaway:** the distinguishing trait vs a raw [Emitter](#emitter) is the **change semantics** — a signal is about *"this changed, react"*, with the framework often wiring up the connections and dependency tracking for you.

**🧬 Pattern-DNA / related:** a Signal is [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) at framework grain (subject = the signal, observers = slots); its imperative in-process cousin is the [Emitter](#emitter), and its cross-boundary cousin is [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub).

**⚠️ Pitfalls & smells:** **connection leaks** (slots never disconnected); hidden control flow (who reacts to this signal?); cross-thread emission hazards in UI toolkits; overuse producing a reactive graph nobody can trace.

**🌍 Real-world exemplars:** [Qt Signals & Slots](https://doc.qt.io/qt-6/signalsandslots.html) · [GNOME GLib / GObject signals](https://gitlab.gnome.org/GNOME/glib) · [Django signals](https://docs.djangoproject.com/en/stable/topics/signals/).

**🧭 Cross-refs:** framework-grade [Lens 6](../00-start-here/00-03-the-decomposition-method.md) Observer; disambiguated from [Emitter](#emitter)/[Publisher](#publisher-subscriber)/[Notifier](#notifier) in the [announce table](#announce-roles).

---

## Notifier

**🎯 TL;DR:** The **office that sends the letters** ✉️📨. A notifier's *one job* is to push a notification **outward** to interested parties — users over email/push/SMS, or other systems over webhooks — usually fanning out across several channels at once.

**✅ Use when:** you want a single, explicit role that owns outbound delivery (so "how we notify" lives in one place, not scattered across features). **🚫 Avoid when:** the "notification" is really an in-process event (use an [Emitter](#emitter)/[Signal](#signal)), or delivery must be transactional with your DB write (reach for the [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox)).

**Structure:** `event → notifier → fan out to channel A (email), channel B (push), channel C (webhook)…`.

A notifier composes its transports and isolates their failures so one dead channel can't sink the rest:

```csharp
// A NOTIFIER's one job is to push a notification OUTWARD over one or more channels. It knows the
// delivery mechanisms, not the audience list — that keeps "how we notify" in a single role.
public interface INotificationChannel
{
    Task DeliverAsync(Notification n, CancellationToken ct);
}

public sealed class Notifier(IReadOnlyList<INotificationChannel> channels)
{
    public async Task NotifyAsync(Notification n, CancellationToken ct)
    {
        // Fan out to every channel, isolating failures so one dead transport can't sink the rest.
        var deliveries = channels.Select(async channel =>
        {
            try { await channel.DeliverAsync(n, ct); }
            catch (Exception ex) { Log.Warn($"{channel.GetType().Name} failed: {ex.Message}"); }
        });
        await Task.WhenAll(deliveries);
    }
}
```

**Takeaway:** a Notifier is a *specialization* of publishing — it names the **outbound-delivery** responsibility specifically, which is why frameworks like Gitea/Forgejo have an explicit `Notifier` interface fanning events to mailers, webhooks, and the UI.

**🧬 Pattern-DNA / related:** typically built over [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) and/or [Observer](../part-c-design-patterns/c-03-behavioral.md#observer); each delivery is often a [Command](../part-c-design-patterns/c-03-behavioral.md#command); for reliability it pairs with the [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) and [Retry/Backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff).

**⚠️ Pitfalls & smells:** **blocking the caller** on slow delivery (fire it async / queue it); no retry or idempotency for webhooks (duplicate or dropped notifications); swallowing delivery failures with no visibility.

**🌍 Real-world exemplars:** [Forgejo](https://codeberg.org/forgejo/forgejo) `Notifier` + [webhooks](https://forgejo.org/docs/latest/user/webhooks/) · [Google Cloud Pub/Sub Java client](https://github.com/googleapis/java-pubsub) · [Django signals](https://docs.djangoproject.com/en/stable/topics/signals/).

**🧭 Cross-refs:** the outbound-delivery [Lens 5](../00-start-here/00-03-the-decomposition-method.md) role; distinguished from [Publisher](#publisher-subscriber)/[Signal](#signal) in the [announce table](#announce-roles); the heart of the [notification service case](../part-e-combinations/e-05-case-notification-service.md).

---

## Handler

**🎯 TL;DR:** The **desk that actually does the work when a request lands** 🖥️. A handler encapsulates *"what to do when X happens"* — one class, one reaction — dispatched to by an [Emitter](#emitter), a [Dispatcher](d-01-execution-and-orchestration.md#dispatcher), a [Bus](#bus), or a pipeline.

**✅ Use when:** you want response logic as a first-class, testable unit keyed by event/request type — command/query handlers, HTTP/message handlers, event consumers. **🚫 Avoid when:** the reaction is a trivial inline callback (a [Listener](#listener) is enough), or one handler is quietly growing into a god-method doing five jobs.

**Structure:** `handle(event/request) → effect/result` — registered by type/route; one or many per event; frequently arranged in a **chain**.

A typed request handler (the MediatR shape), plus the chain form where handlers pass control down the line:

```csharp
// A HANDLER = "what to do when this message arrives." One class, one reaction, dispatched by type.
public interface IHandler<in TEvent>
{
    Task HandleAsync(TEvent evt, CancellationToken ct);
}

public sealed class OrderPlacedHandler(IInventory inventory) : IHandler<OrderPlaced>
{
    public Task HandleAsync(OrderPlaced evt, CancellationToken ct)
        => inventory.ReserveAsync(evt.OrderId, ct);      // the response logic for THIS event
}

// Handlers frequently form a CHAIN: each either handles-and-stops or passes to the next.
public abstract class SupportHandler
{
    private SupportHandler? _next;
    public SupportHandler Then(SupportHandler next) { _next = next; return next; }
    public virtual Task HandleAsync(Ticket t) => _next?.HandleAsync(t) ?? Task.CompletedTask;
}
```

**Takeaway:** "Handler" names *the reaction*, whereas [Listener](#listener) names *the registration* — a listener is often just a thin wrapper that calls a handler. When handlers line up so each may pass the request onward, you've built a pipeline out of [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility).

**🧬 Pattern-DNA / related:** a chain of handlers is [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility); a message handled as a first-class object is [Command](../part-c-design-patterns/c-03-behavioral.md#command); type-routed handlers via a hub are [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator). Handlers are exactly what an [Interceptor / Middleware](d-04-transformation-and-flow.md#interceptor) wraps to add cross-cutting behavior.

**⚠️ Pitfalls & smells:** **fat handlers** (god-methods); swallowed exceptions; handler duplication/ordering ambiguity; blocking work inside an async handler starving the loop.

**🌍 Real-world exemplars:** [Netty `ChannelHandler`](https://github.com/netty/netty/blob/master/transport/src/main/java/io/netty/channel/ChannelHandler.java) ([user guide](https://github.com/netty/netty/wiki/User-guide-for-4.x)) · [MediatR](https://github.com/jbogard/MediatR) (`IRequestHandler`) · [Guava `EventBus`](https://github.com/google/guava/wiki/EventBusExplained) subscribers.

**🧭 Cross-refs:** the response-logic [Lens 5](../00-start-here/00-03-the-decomposition-method.md) role; routed to by the [Dispatcher](d-01-execution-and-orchestration.md#dispatcher) and wrapped by [Interceptor/Middleware](d-04-transformation-and-flow.md#interceptor); compare with [Listener](#listener)/[Observer-role](#observer-role) in the [react table](#react-roles).

---

## Stream

**🎯 TL;DR:** A **river of data you dip operators into** 🌊. Not a bucket you get all at once — an *ordered sequence delivered over time*, processed lazily with `map`/`filter`/`take`, and (crucially) with **backpressure** so a slow consumer isn't drowned.

**✅ Use when:** data is unbounded or large, arrives incrementally, or needs real-time/backpressure-aware processing — event feeds, sockets, sensor data, log/market pipelines. **🚫 Avoid when:** the whole dataset is small and in-memory (a list + LINQ is simpler), or you don't need incremental/lazy semantics.

**Structure:** `producer → [ operator, operator, operator ] → consumer` — lazy, ordered, backpressured.

Rust's `Stream` shows the essence: operators compose *lazily*, and the consumer's pace *is* the backpressure:

```rust
use tokio_stream::{StreamExt, wrappers::ReceiverStream};
use tokio::sync::mpsc;

// A STREAM is an ordered async sequence over time, shaped by lazy operators — the async cousin of an
// Iterator, with Reactive-Streams-style backpressure.
async fn stream_example() {
    let (tx, rx) = mpsc::channel::<i64>(16);
    tokio::spawn(async move {
        for tick in 0..1_000 { let _ = tx.send(tick).await; }     // producer feeds the stream
    });

    let mut prices = ReceiverStream::new(rx)
        .filter(|&t| t % 2 == 0)      // operators compose LAZILY — nothing runs until we poll
        .map(|t| t as f64 * 0.25)
        .take(10);                    // bounded demand: pull only 10 items

    while let Some(price) = prices.next().await {    // the consumer drives the pace = backpressure
        record(price).await;
    }
}
```

**Takeaway:** a stream is a [Channel](#channel) grown up — it adds *ordered operators* and *lazy evaluation* on top of the raw conduit. C#'s `IAsyncEnumerable<T>` (with `System.Linq.Async`) is the same idea; both are "an [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator), but asynchronous and over time."

**🧬 Pattern-DNA / related:** a Stream marries [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) (push of items) with [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator) (a traversable sequence) over a [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) conduit; its ends are a [Sink/Source](#sink-source) and its raw form is a [Channel](#channel).

**⚠️ Pitfalls & smells:** **neglecting backpressure** (fast producer → OOM); resource leaks from unclosed subscriptions; **hot vs cold** confusion (does subscribing start it, or is it already flowing?); gaps in error handling mid-stream.

**🌍 Real-world exemplars:** [Reactive Streams (JVM)](https://github.com/reactive-streams/reactive-streams-jvm) ([initiative](http://www.reactive-streams.org/)) · [RxJava](https://github.com/ReactiveX/RxJava) · [Apache Kafka](https://github.com/apache/kafka) streams · [GStreamer](https://gitlab.freedesktop.org/gstreamer/gstreamer) pipelines ([appsrc/appsink](https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html)).

**🧭 Cross-refs:** absorbs the [Lens 6](../00-start-here/00-03-the-decomposition-method.md) "unbounded data + backpressure" force; the ordered-operator sibling of [Channel](#channel); compared with [Bus](#bus)/[Sink/Source](#sink-source) in the [transport table](#transport-roles); drives the [market-data ingestion pipeline](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## 🎁 Takeaways

- This cluster is a **nervous system**: roles that **announce** (📣 [Emitter](#emitter), [Publisher](#publisher-subscriber), [Notifier](#notifier), [Signal](#signal)), roles that **react** (👂 [Listener](#listener), [Observer-role](#observer-role), [Handler](#handler), Subscriber), and roles that **transport** (🚚 [Channel](#channel), [Bus](#bus), [Stream](#stream), [Sink/Source](#sink-source)). Name the *side of the story* first, then pick the role.
- The **near-synonyms** are the whole game. Emitter = named events in-process; Publisher = across a broker; Notifier = outbound to users/systems; Signal = a value changed. Listener = a callback; Observer-role = an object in the Observer contract; Handler = response logic (often chained); Subscriber = the receiving end of Pub/Sub. Channel = point-to-point + backpressure; Bus = many-to-many fabric; Stream = ordered operators + backpressure; Sink/Source = the two ends.
- **Pattern-DNA is the anchor:** almost everything here is [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) ([Emitter](#emitter), [Listener](#listener), [Observer-role](#observer-role), [Signal](#signal)), [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) / [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus) ([Publisher](#publisher-subscriber), [Bus](#bus), [Notifier](#notifier)), [Producer-Consumer](../part-c-design-patterns/c-06-messaging-and-concurrency.md#producer-consumer) ([Channel](#channel), [Sink/Source](#sink-source), [Stream](#stream)), or [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) + [Command](../part-c-design-patterns/c-03-behavioral.md#command) ([Handler](#handler)). When the name confuses you, ask *which pattern implements it.*
- **The promise is a constraint:** these roles fail loud when abused — an [Emitter](#emitter) that blocks, a [Bus](#bus) that grows business logic, a [Stream](#stream) that ignores backpressure. The role name tells you what *not* to put inside.
- These are still [Lens 5](../00-start-here/00-03-the-decomposition-method.md) role names on top of [Lens 6](../00-start-here/00-03-the-decomposition-method.md) tactics — they route through a [Dispatcher](d-01-execution-and-orchestration.md#dispatcher) and get wrapped by an [Interceptor/Middleware](d-04-transformation-and-flow.md#interceptor), tying this cluster back to the rest of Part D.

But the role-name dictionary keeps going: the next ten lessons catalog **over 160 more role names** — [construction](d-07-construction-and-assembly.md), [parsing](d-08-parsing-encoding-and-formatting.md), [analysis](d-09-analysis-decision-and-computation.md), [collection](d-10-collection-buffering-and-structure.md), [workers](d-11-workers-jobs-and-agents.md), [guarding](d-12-guarding-access-control-and-policy.md), [wrapping](d-13-wrapping-indirection-and-test-doubles.md), [observation](d-14-observation-metrics-and-reporting.md), [movement](d-15-movement-sync-and-traversal.md), and [distribution](d-16-distribution-and-routing.md) — before Part E runs the whole 7-Lens Method end-to-end on real systems. 🎬

---

[← Prev: Lifecycle & Supervision](d-05-lifecycle-and-supervision.md) · **D · Lingo & Role Concepts → Events & Reactive** · [Next: Construction & Assembly →](d-07-construction-and-assembly.md)
