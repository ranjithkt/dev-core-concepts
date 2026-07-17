---
title: "Messaging & Concurrency Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-06"
summary: "Ten patterns for code that runs concurrently, talks over messages, and stays consistent across time and services — Actor, Reactor/Proactor, Producer-Consumer, Pub-Sub, Message Bus, Saga, Outbox, CQRS, and Event Sourcing — each matched to the force it absorbs."
---

[← Prev: Enterprise Patterns (PoEAA)](c-05-enterprise-patterns.md) · **C · Design Patterns → Messaging & Concurrency Patterns** · [Next: Resilience & Integration Patterns →](c-07-resilience-and-integration.md)

# 📬 Messaging & Concurrency Patterns

Every pattern so far assumed a comfortable fiction: **one thread, one machine, one clock.** This chapter throws that out. Here the city 🏙️ isn't a set of buildings — it's the **postal service and the traffic system** that connect them: how work moves between workers who run *at the same time*, how announcements reach the right desks, and how a deal that spans three districts stays honest when there's no single manager watching every step.

These are still [Lens 6](../00-start-here/00-03-the-decomposition-method.md) tactics — *named moves that absorb one force* — but the forces are new: **concurrency** (many things at once without corrupting shared state), **decoupling in time and identity** (the sender shouldn't wait for, or even know, the receiver), and **consistency without a single transaction** (keeping data honest across services when you can't hold one big lock). Pick the wrong tactic here and you don't get a messy class — you get a 2 a.m. page about a duplicated payment. 😱

Two connections run through the whole chapter, so watch for them: **Reactor ↔ Proactor** are the same shape split by *when* you're notified (readiness vs completion), and **CQRS ↔ Event Sourcing** are the classic married couple of the event-driven world (separate read/write models, fed by an event log). We call both out explicitly where they live.

## 🧭 How to choose among these

Three clusters, three different questions:

| If your problem is… | Reach for | Because it absorbs |
| --- | --- | --- |
| **Concurrency on one machine** — shared state, many tasks | [Actor](#actor), [Reactor](#reactor), [Proactor](#proactor), [Producer-Consumer](#producer-consumer) | races, blocking I/O, rate mismatch |
| **Broadcasting facts / integrating apps** | [Pub-Sub](#pub-sub), [Message Bus](#message-bus) | coupling in identity + transport |
| **Consistency across services / over time** | [Saga](#saga), [Outbox](#outbox), [CQRS](#cqrs), [Event Sourcing](#event-sourcing) | no distributed transaction, audit, read/write skew |

- Need isolated state with no locks? → **Actor.** Need one thread to serve thousands of sockets? → **Reactor** (readiness) or **Proactor** (completion).
- Need to smooth a fast producer against a slow consumer? → **Producer-Consumer** (bounded queue = backpressure).
- Need many reactions to one event? → **Pub-Sub.** Need many *apps* to integrate over shared plumbing? → **Message Bus.**
- Need a multi-step business transaction across services to be reversible? → **Saga.** Need a DB write and a message publish to be atomic? → **Outbox.**
- Reads and writes pulling the model in two directions? → **CQRS.** Need the full history, not just the latest snapshot? → **Event Sourcing.**

---

## Actor

**🎯 TL;DR:** A worker in a private office with a **mailbox** 📥. Nobody reaches in and touches their desk; you *send them a letter* and they process one at a time. State is isolated, so there are **no locks** — concurrency is serialized by construction.

**✅ Use when:** you need scalable concurrency over mutable state without shared-memory locking — connection/session state, game entities, per-entity aggregates, stateful stream processors. **🚫 Avoid when:** the work is a stateless pure transform (a function or [Producer-Consumer](#producer-consumer) is simpler), or you actually need synchronous shared reads at memory speed.

**Structure:** `sender → mailbox (queue) → actor loop (owns state) → one message handled at a time`.

Here's the same actor in both languages — a bank account whose balance only the loop can touch. In C#, a `Channel<T>` is the mailbox and messages are records:

```csharp
// One actor = one owned state + one mailbox. No locks: the loop is the ONLY code that touches
// `_balance`, so concurrent senders can never race it.
public sealed class AccountActor
{
    private readonly Channel<AccountMsg> _mailbox = Channel.CreateUnbounded<AccountMsg>();
    private decimal _balance;

    public AccountActor() => _ = RunAsync();                     // start the message loop
    public ValueTask TellAsync(AccountMsg msg) => _mailbox.Writer.WriteAsync(msg);

    private async Task RunAsync()
    {
        await foreach (var msg in _mailbox.Reader.ReadAllAsync())
            switch (msg)                                         // exactly one message at a time
            {
                case Deposit d:                       _balance += d.Amount;  break;
                case Withdraw w when w.Amount <= _balance: _balance -= w.Amount; break;
                case Withdraw w:                      w.OnRejected();         break;
                case GetBalance g:                    g.Reply(_balance);      break;
            }
    }
}

public abstract record AccountMsg;
public sealed record Deposit(decimal Amount) : AccountMsg;
public sealed record Withdraw(decimal Amount, Action OnRejected) : AccountMsg;
public sealed record GetBalance(Action<decimal> Reply) : AccountMsg;
```

The Rust version is the *same idea* — state owned by a task, an `mpsc` mailbox, messages as an `enum`. Idiomatic Rust doesn't even need a `Mutex`, because the borrow checker + single owning task make sharing impossible by design:

```rust
// State lives in the task; the mailbox is an mpsc receiver; the message set is an enum.
enum AccountMsg {
    Deposit(u64),
    Withdraw { amount: u64, reply: oneshot::Sender<bool> },
    Balance(oneshot::Sender<u64>),
}

async fn account_actor(mut mailbox: mpsc::Receiver<AccountMsg>) {
    let mut balance: u64 = 0;                       // owned by THIS task alone — no Mutex needed
    while let Some(msg) = mailbox.recv().await {
        match msg {
            AccountMsg::Deposit(n) => balance += n,
            AccountMsg::Withdraw { amount, reply } => {
                let ok = amount <= balance;
                if ok { balance -= amount; }
                let _ = reply.send(ok);             // ignore if the caller already gave up
            }
            AccountMsg::Balance(reply) => { let _ = reply.send(balance); }
        }
    }
}
```

**Takeaway:** the lock disappears not because you were careful, but because the *design* makes shared mutation impossible — the mailbox serializes everything.

**🧬 Pattern-DNA / related:** a mailbox is a private [Producer-Consumer](#producer-consumer) queue; request/reply is [Command](c-03-behavioral.md#command) messages; supervising actor trees is the [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor) role.

**⚠️ Pitfalls & smells:** **blocking inside the loop** (one slow handler stalls every message for that actor); sharing a mutable object *by reference* through a message (defeats isolation — send values/copies); unbounded mailboxes hiding a slow actor until OOM.

**🌍 Real-world exemplars:** [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) · [dotnet/orleans](https://github.com/dotnet/orleans) (virtual actors/"grains") · [actix/actix](https://github.com/actix/actix) · Akka docs: [typed actors](https://doc.akka.io/libraries/akka-core/current/typed/actors.html).

**🧭 Cross-refs:** absorbs the "safe concurrent state" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); supervised via [Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#supervisor); worked into the [trading signal engine](../part-e-combinations/e-04-case-trading-signal-engine.md).

---

## Reactor

**🎯 TL;DR:** A single **switchboard operator** ☎️ watching a wall of lights. When a line *lights up* ("this socket is readable **now**"), the operator dispatches it to the right handler — then instantly goes back to watching. One thread, thousands of connections, never blocking.

**✅ Use when:** one (or few) threads must service many concurrent connections via **non-blocking** I/O — network servers, proxies, event loops. **🚫 Avoid when:** the work per event is CPU-heavy or blocking (it freezes the whole loop — offload to a [Producer-Consumer](#producer-consumer) worker pool instead).

**Structure:**

```text
   many sockets ─▶ [ event demultiplexer ] ─▶ dispatch ─▶ handler(fd is READY)
                    (select / epoll / kqueue)    one thread, does the read itself
```

The core is a loop that asks the OS *which handles are ready*, then calls the registered handler for each. Note what the handler receives: a *readiness signal* — it must do the actual read:

```csharp
// The Reactor owns the loop: ask the OS which handles are READY, then dispatch. The loop
// thread must NEVER block — every handler is expected to do quick, non-blocking work.
public sealed class Reactor
{
    private readonly Dictionary<Socket, IEventHandler> _handlers = new();
    public void Register(Socket s, IEventHandler h) => _handlers[s] = h;

    public void Run(CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            var readable = new List<Socket>(_handlers.Keys);
            Socket.Select(readable, null, null, microSeconds: 1_000);  // demultiplex on readiness
            foreach (var s in readable)
                _handlers[s].OnReadable(s);      // YOUR handler does the non-blocking read now
        }
    }
}
```

**Takeaway:** "readiness" means the OS tells you *you can read* — you still perform the read yourself, synchronously, inside the handler. Contrast that with [Proactor](#proactor) next.

**🧬 Pattern-DNA / related:** the handler table is [Observer](c-03-behavioral.md#observer)/[Pub-Sub](#pub-sub) over file descriptors; hand heavy work to a [Producer-Consumer](#producer-consumer) queue; async runtimes like tokio build a Reactor under `async/await` ([tokio channels](https://rs4ts.dev/11-async/08-channels/) ride on top of it).

**⚠️ Pitfalls & smells:** **any blocking call in a handler stalls all connections**; unbounded per-handler work starving others; forgetting to re-arm interest after handling.

**🌍 Real-world exemplars:** [netty/netty](https://github.com/netty/netty) (`NioEventLoopGroup`) · [iluwatar/java-design-patterns — Reactor](https://github.com/iluwatar/java-design-patterns) · Node.js event loop · [Reactor pattern (Wikipedia)](https://en.wikipedia.org/wiki/Reactor_pattern).

**🧭 Cross-refs:** absorbs the "many connections, one thread" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); pairs with [Proactor](#proactor); underpins the [Event-Driven style](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven).

---

## Proactor

**🎯 TL;DR:** Same switchboard, one upgrade: instead of "line 3 is ringing, go answer it," the OS **answers the call for you and hands you the finished transcript** 📄. You're notified on **completion**, not readiness — the read is already done when your handler runs.

**✅ Use when:** you want maximum async throughput on completion-based I/O subsystems (Windows IOCP, `io_uring`, Boost.Asio). **🚫 Avoid when:** your platform/library is readiness-based, or the extra buffer-lifetime bookkeeping isn't worth it — a [Reactor](#reactor) is simpler.

**Structure:** `initiate op → OS performs I/O → OS signals COMPLETION → dispatch completion handler(bytes already in buffer)`.

The application *starts* the operation and registers a completion handler; the OS fills the buffer and calls back when done:

```csharp
// A Proactor INITIATES the operation and hands the OS a completion handler. When OnReadComplete
// runs, the bytes are ALREADY in _buffer — you never called "read" yourself.
public sealed class EchoConnection(Socket socket)
{
    private readonly byte[] _buffer = new byte[4096];

    public void BeginRead()                                  // initiate; OS completes it later
    {
        var args = new SocketAsyncEventArgs();
        args.SetBuffer(_buffer);
        args.Completed += (_, e) => OnReadComplete(e.BytesTransferred);
        if (!socket.ReceiveAsync(args))                      // false ⇒ completed synchronously
            OnReadComplete(args.BytesTransferred);
    }

    private void OnReadComplete(int count)                   // data is already here
    {
        if (count == 0) { socket.Close(); return; }
        // ...process _buffer[0..count], then initiate the next op to keep the pipeline moving...
        BeginRead();
    }
}
```

**Reactor vs Proactor** — the connection the brief wants made loud:

| | [Reactor](#reactor) | Proactor |
| --- | --- | --- |
| Dispatches on | **readiness** ("you *can* read now") | **completion** ("the read *is done*") |
| Who performs the I/O | **your handler** | the **OS / async subsystem** |
| I/O model | synchronous **non-blocking** | **asynchronous** |
| You manage | interest registration | buffer/handler **lifetime** until completion |
| Exemplars | libuv, netty, Node loop | Boost.Asio, Windows IOCP |

**Takeaway:** same "demultiplex-and-dispatch" skeleton; the only difference is *when* the callback fires. That one axis (readiness vs completion) is the whole distinction.

**🧬 Pattern-DNA / related:** completion callbacks are [Command](c-03-behavioral.md#command) objects the OS invokes; managed async runtimes present a Proactor face (`await`) over a Reactor engine.

**⚠️ Pitfalls & smells:** assuming completion **ordering** (completions can interleave); freeing/reusing a buffer while an op is still in flight (use-after-free); leaking completion handlers.

**🌍 Real-world exemplars:** [boostorg/asio](https://github.com/boostorg/asio) (Proactor via `io_context`) · Windows I/O Completion Ports (IOCP) · Boost docs: [async model](https://www.boost.org/doc/libs/latest/doc/html/boost_asio/overview/core/async.html).

**🧭 Cross-refs:** the completion-based sibling of [Reactor](#reactor); absorbs the "max async throughput" -ility from [Lens 1](../00-start-here/00-03-the-decomposition-method.md).

---

## Producer-Consumer

**🎯 TL;DR:** A **conveyor belt with a fixed number of slots** 🏭 between two workstations. Producers drop items on; consumers take them off. When the belt fills, producers *wait* — that waiting **is backpressure**, the whole point.

**✅ Use when:** production and consumption rates differ and must be decoupled *with a limit* — ingestion pipelines, work queues, log/stream processing. **🚫 Avoid when:** you need a synchronous result back (use request/reply), or the queue would be unbounded (that's not decoupling, that's a memory leak with extra steps).

**Structure:** `producer(s) → [ bounded buffer ] → consumer(s)` — the buffer's **capacity is the coupling knob**.

Go makes this the language's native idiom: a buffered channel *is* the bounded queue, and `send` blocks when it's full:

```go
// A bounded channel IS the backpressure valve: `jobs <- j` blocks once 100 are queued, so a slow
// consumer throttles fast producers instead of letting memory balloon.
func pipeline() {
    jobs := make(chan Job, 100) // capacity 100 — the bound

    go func() {                 // producer
        for _, j := range incoming() {
            jobs <- j           // yields here when the buffer is full
        }
        close(jobs)             // signal "no more work"
    }()

    for j := range jobs {       // consumer drains until the channel is closed
        process(j)
    }
}
```

Rust's `tokio::sync::mpsc` with a capacity is the exact same contract — `send().await` yields when the buffer is full, propagating backpressure to the producing task:

```rust
// tokio mpsc with a capacity == a bounded queue. `send().await` suspends the producer when full.
async fn pipeline() {
    let (tx, mut rx) = mpsc::channel::<Job>(100);      // bounded — capacity 100

    tokio::spawn(async move {                           // producer task
        for job in incoming() {
            if tx.send(job).await.is_err() { break; }  // awaits when full; Err ⇒ consumer gone
        }
    });

    while let Some(job) = rx.recv().await {             // consumer
        process(job).await;
    }
}
```

**Takeaway:** the *bound* is the design decision. An unbounded queue trades a crash-under-load for a silent OOM-under-load — pick a capacity and decide what happens when it's hit (block, drop, or shed).

**🧬 Pattern-DNA / related:** an [Actor](#actor)'s mailbox is a single-consumer instance of this; multiple consumers on one queue is "competing consumers"; it's the runtime plumbing behind [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters).

**⚠️ Pitfalls & smells:** **unbounded queues** (no backpressure → OOM); no strategy for a full buffer; forgetting to signal completion so consumers hang forever.

**🌍 Real-world exemplars:** [LMAX-Exchange/disruptor](https://github.com/LMAX-Exchange/disruptor) (lock-free ring buffer) · [Go channels](https://go.dev/tour/concurrency/2) · [tokio channels](https://rs4ts.dev/11-async/08-channels/) · EIP: [Competing Consumers](https://www.enterpriseintegrationpatterns.com/patterns/messaging/CompetingConsumers.html).

**🧭 Cross-refs:** absorbs the "rate mismatch + backpressure" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); starring role in the [market-data ingestion pipeline](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Pub Sub

**🎯 TL;DR:** A **town crier in the square** 📣. A publisher shouts "Order Placed!" and *doesn't care who's listening*; every interested subscriber hears it and reacts on its own. Publishers and subscribers are decoupled in **identity** — neither holds a reference to the other.

**✅ Use when:** one event needs an open-ended set of reactions and you want to add/remove reactors without touching the publisher — notifications, cache invalidation, fan-out. **🚫 Avoid when:** you need a single, immediate, strongly-consistent answer (that's a direct call), or delivery/order guarantees you're not prepared to engineer.

**Structure:** `publisher → [ channel/topic ] → subscriber A, B, C…` — the channel knows *topics*, not identities.

A typed in-process topic: every current subscriber sees every event, and the channel is ignorant of who's on either end:

```csharp
// A typed pub/sub topic: publishers broadcast a T; every CURRENT subscriber receives every T.
// The topic is decoupled from both sides — it knows the event type, not who publishes or listens.
public sealed class Topic<T>
{
    private readonly List<Action<T>> _subscribers = new();

    public IDisposable Subscribe(Action<T> onNext)
    {
        _subscribers.Add(onNext);
        // Returning an unsubscribe handle is how you avoid the lapsed-listener LEAK.
        return new Unsubscriber(() => _subscribers.Remove(onNext));
    }

    public void Publish(T evt)
    {
        foreach (var s in _subscribers.ToArray())  // snapshot: safe if a handler (un)subscribes mid-publish
            s(evt);
    }

    private sealed class Unsubscriber(Action dispose) : IDisposable
    {
        public void Dispose() => dispose();
    }
}
```

**Takeaway:** the publisher names the *event*, never the reactors — that's what makes adding a fifth subscriber a zero-touch change to the producer.

**🧬 Pattern-DNA / related:** Pub-Sub is [Observer](c-03-behavioral.md#observer) promoted across process/network boundaries with an intermediary; the role vocabulary is [Publisher / Subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber) and the [Channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel); the intermediary infra is a [Broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker).

**⚠️ Pitfalls & smells:** **lapsed-listener leaks** (subscribers never unsubscribed); assuming global ordering or exactly-once delivery; smuggling tight schema coupling through the payload so it's not really decoupled.

**🌍 Real-world exemplars:** [rabbitmq/rabbitmq-server](https://github.com/rabbitmq/rabbitmq-server) · [apache/kafka](https://github.com/apache/kafka) · [Guava EventBus](https://github.com/google/guava/wiki/EventBusExplained) · EIP: [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html).

**🧭 Cross-refs:** absorbs the "one event, many reactions" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the mechanism under the [Event-Driven style](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven); scaled up next in [Message Bus](#message-bus); worked into the [notification service](../part-e-combinations/e-05-case-notification-service.md).

---

## Message Bus

**🎯 TL;DR:** Not just a crier — a whole **postal system** 📮 with a standard envelope format and sorting facility. A common message contract plus shared infrastructure plus **routing**, so many *heterogeneous applications* integrate without knowing each other.

**✅ Use when:** multiple independent apps/services must integrate over shared messaging with common conventions (envelopes, routing, retries, request/reply). **🚫 Avoid when:** it's all in-process with one team — a plain [Pub-Sub](#pub-sub) topic or a mediator is lighter and clearer.

**Structure:** `sender → [ bus: common message model + routing table ] → registered handler(s)` — the bus owns *transport + routing*, never business logic.

The bus adds a shared contract and a routing step on top of raw broadcast — it looks up who handles a message type and dispatches:

```csharp
// A Message Bus adds a COMMON message contract + routing on top of pub/sub: a sender drops a
// message on the shared bus, and the bus routes it to whatever handler(s) registered for its type.
public interface IMessage { }
public interface IHandle<in T> where T : IMessage { Task HandleAsync(T msg, CancellationToken ct); }

public sealed class MessageBus(IServiceProvider services)
{
    public async Task SendAsync<T>(T msg, CancellationToken ct) where T : IMessage
    {
        // Routing lives here; BUSINESS LOGIC does not. "Smart endpoints, dumb pipes" — a bus that
        // grows rules becomes a god-object nobody can change.
        foreach (var handler in services.GetServices<IHandle<T>>())
            await handler.HandleAsync(msg, ct);
    }
}
```

**Pub-Sub vs Message Bus** — the second connection the brief wants explicit:

| | [Pub-Sub](#pub-sub) | Message Bus |
| --- | --- | --- |
| What it is | a broadcast **channel** | shared **infrastructure** + common message model |
| Adds | fan-out to subscribers | **routing**, envelopes, often retries / request-reply / [sagas](#saga) |
| Scope | often one app / one topic | **many heterogeneous apps** integrating |
| Relationship | the primitive | usually **built on** pub-sub, plus a contract layer |

**Takeaway:** Pub-Sub is the *verb* (broadcast); a Message Bus is the *institution* (contract + routing + delivery policy) built around that verb.

**🧬 Pattern-DNA / related:** internally uses [Pub-Sub](#pub-sub); the in-process cousin is [Mediator](c-03-behavioral.md#mediator) (e.g. MediatR routes to handlers); the role name is the [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) and the intermediary a [Broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker); carries [Domain Events](c-04-ddd-tactical-patterns.md#domain-event).

**⚠️ Pitfalls & smells:** a **"smart bus"** that accretes business logic; one giant shared message schema everyone must upgrade in lockstep; using a heavyweight broker where an in-process mediator would do.

**🌍 Real-world exemplars:** [MassTransit/MassTransit](https://github.com/MassTransit/MassTransit) · [apache/camel](https://github.com/apache/camel) · in-process: [jbogard/MediatR](https://github.com/jbogard/MediatR) · EIP: [Message Bus](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBus.html).

**🧭 Cross-refs:** absorbs the "integrate many apps over one channel" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the transport behind [Sagas](#saga) and cross-context [events](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven).

---

## Saga

**🎯 TL;DR:** A **multi-leg trip you can cancel leg-by-leg** ✈️🏨💳. You can't book flight + hotel + payment in one atomic bank-vault transaction across three services, so you do a *sequence of local transactions*, each with a **compensating action** to undo it if a later step fails.

**✅ Use when:** a business transaction spans services/aggregates and a distributed 2PC lock isn't viable — order fulfillment, travel booking, multi-account transfers. **🚫 Avoid when:** everything fits in one local ACID transaction (just use it), or the steps are truly irreversible with no sane compensation.

**Structure — orchestration vs choreography (the connection the brief wants loud):**

```text
 Orchestration (central brain)          Choreography (no brain — events)
   ┌──────────────┐                      Flight ──emits FlightReserved──▶
   │  Saga        │──▶ reserve flight      Hotel  (on FlightReserved) ──emits HotelReserved──▶
   │  coordinator │──▶ reserve hotel       Pay    (on HotelReserved)  ──emits Paid / Failed──▶
   │              │──▶ charge card          each service reacts to the PREVIOUS event; on failure
   └──────────────┘   (+ compensate ↩)      compensations flow back the same event chain
```

- **Orchestration:** one coordinator ([Saga role](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga) / [Orchestrator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#orchestrator)) explicitly drives each step and triggers compensations. Easy to see the flow; the coordinator is a single point of coupling.
- **Choreography:** no central brain — each service listens for the prior event and emits the next. Maximally decoupled; the flow is *emergent* and harder to trace ("why didn't step 3 fire?").

Here's the **orchestration** form — one coordinator sequencing local transactions and unwinding on failure:

```csharp
// Orchestration: one coordinator drives the steps; on failure it runs compensations in REVERSE.
// Each step is a local transaction — there is no distributed 2PC lock held across services.
public sealed class BookTripSaga(IFlights flights, IHotels hotels, IPayments payments)
{
    public async Task<bool> RunAsync(TripRequest req, CancellationToken ct)
    {
        var flight = await flights.ReserveAsync(req, ct);
        try
        {
            var room = await hotels.ReserveAsync(req, ct);
            try
            {
                await payments.ChargeAsync(req, ct);            // the PIVOT: after this, forward-only
                return true;
            }
            catch { await hotels.CancelAsync(room, ct); throw; } // compensate the hotel leg
        }
        catch { await flights.CancelAsync(flight, ct); throw; }  // compensate the flight leg
    }
}
```

**Takeaway:** a saga trades *atomicity* for *eventual consistency plus explicit compensation*. Put irreversible steps at or after the **pivot**, and make every step idempotent — retries and duplicate messages are guaranteed.

**🧬 Pattern-DNA / related:** each step/compensation is a [Command](c-03-behavioral.md#command); choreography rides [Pub-Sub](#pub-sub)/[Message Bus](#message-bus) [events](c-04-ddd-tactical-patterns.md#domain-event); reliable emission needs the [Outbox](#outbox); the coordinator is the [Saga](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga)/[Workflow](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#workflow) role; retries pair with [Retry/Backoff](c-07-resilience-and-integration.md#retry-and-backoff).

**⚠️ Pitfalls & smells:** **non-idempotent steps**; wrong compensation ordering; putting an irreversible step *before* the pivot; choreography with so many event hops nobody can follow the flow.

**🌍 Real-world exemplars:** [MassTransit/MassTransit](https://github.com/MassTransit/MassTransit) (saga state machine) · MS Learn: [Saga pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga).

**🧭 Cross-refs:** absorbs the "no distributed transaction" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); the role framing is [d-01 Saga](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#saga).

---

## Outbox

**🎯 TL;DR:** Write the letter into an **out-tray that's inside the same safe as your ledger** 🗄️. The DB change and the "please publish this message" note commit in **one transaction**, so you can never end up with one but not the other. A relay drains the out-tray later.

**✅ Use when:** a state change and a message publish must be atomic without a two-phase commit across DB + broker (the classic "dual-write" problem). **🚫 Avoid when:** there's no message to publish, or you truly have one transactional resource spanning both (rare).

**Structure:** `business tx { write state + write OUTBOX row } → commit → relay polls outbox → publishes → marks sent`.

The trick is that the event row is written in the *same* transaction as the state change — atomicity by co-location, not by distributed transaction:

```csharp
// The message is written to an OUTBOX table in the SAME transaction as the state change, so they
// commit together or not at all — no dual-write gap where one succeeds and the other is lost.
public async Task PlaceOrderAsync(Order order, CancellationToken ct)
{
    await using var tx = await _db.BeginTransactionAsync(ct);
    await _db.Orders.InsertAsync(order, ct);
    await _db.Outbox.InsertAsync(new OutboxRow(
        Id: Guid.NewGuid(),
        Type: nameof(OrderPlaced),
        Payload: JsonSerializer.Serialize(new OrderPlaced(order.Id))), ct);
    await tx.CommitAsync(ct);        // order + event are now atomic
}

// A SEPARATE relay process: read unsent rows, publish, mark sent. Delivery is AT-LEAST-ONCE, so
// consumers MUST be idempotent (they will occasionally see the same event twice).
```

**Takeaway:** the outbox converts an impossible "atomic DB-write + broker-publish" into an ordinary single-DB transaction, at the cost of at-least-once delivery — which is why idempotent consumers are non-negotiable.

**🧬 Pattern-DNA / related:** the relay is a [Producer-Consumer](#producer-consumer)/polling loop feeding a [Message Bus](#message-bus)/[Pub-Sub](#pub-sub); it publishes [Domain Events](c-04-ddd-tactical-patterns.md#domain-event); it's the reliable-emission backbone of a [Saga](#saga); pairs with [Retry/Backoff](c-07-resilience-and-integration.md#retry-and-backoff) on publish.

**⚠️ Pitfalls & smells:** **non-idempotent consumers** (at-least-once means duplicates); never purging/archiving the outbox (table bloat); a relay with no retry so a broker blip drops events.

**🌍 Real-world exemplars:** [debezium/debezium](https://github.com/debezium/debezium) (CDC outbox event router) · microservices.io: [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html).

**🧭 Cross-refs:** absorbs the "atomic write + publish" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); enables reliable [Event-Driven](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven) integration and [Sagas](#saga).

---

## CQRS

**🎯 TL;DR:** **Separate roads for trucks and commuters** 🚚🚗. **C**ommand **Q**uery **R**esponsibility **S**egregation splits the model that *changes* state from the model that *answers questions* — different shapes, sometimes different stores, so they stop fighting over one design.

**✅ Use when:** reads and writes want genuinely different models or scale (rich write invariants vs fast denormalized reads; read load ≫ write load). **🚫 Avoid when:** it's plain CRUD — splitting the model doubles the code and buys eventual-consistency headaches you don't need. (The *whole-system* style framing lives in [a-02 CQRS](../part-a-layering/a-02-architectural-styles-catalog.md#cqrs); here we treat the pattern mechanics.)

**Structure:** `Command → write model (invariants) → change/event → read projection → Query` — the two sides meet only through the change stream.

The write side enforces rules and emits a change; the read side serves a purpose-built DTO with *no* domain logic and is **eventually consistent** with the writes:

```csharp
// WRITE side: a command mutates the authoritative model and emits a change for the read side.
public sealed record TransferFunds(Guid From, Guid To, decimal Amount);

public sealed class TransferFundsHandler(IWriteStore write, IEventPublisher events)
{
    public async Task HandleAsync(TransferFunds c, CancellationToken ct)
    {
        var accounts = await write.LoadAsync(c.From, c.To, ct);
        accounts.Transfer(c.Amount);                       // ALL invariants enforced here, on the write model
        await write.SaveAsync(accounts, ct);
        await events.PublishAsync(new FundsTransferred(c.From, c.To, c.Amount), ct);
    }
}

// READ side: a denormalized projection answers queries fast with NO domain rules. It's updated
// from the same events, so it is EVENTUALLY consistent with the write model — communicate that!
public sealed class GetStatementHandler(IReadStore reads)
{
    public Task<StatementDto> HandleAsync(GetStatement q, CancellationToken ct)
        => reads.StatementAsync(q.AccountId, ct);
}
```

**Takeaway:** CQRS is *asymmetry made explicit* — one side optimizes for correctness, the other for query speed. The price is a consistency lag between them, which you must design for, not discover in production.

**🧬 Pattern-DNA / related:** commands are [Command](c-03-behavioral.md#command) objects dispatched via a [Message Bus](#message-bus)/[Mediator](c-03-behavioral.md#mediator); the write model is often a DDD [Aggregate](c-04-ddd-tactical-patterns.md#aggregate); the read side is fed by [Pub-Sub](#pub-sub) events; it marries [Event Sourcing](#event-sourcing) below.

**⚠️ Pitfalls & smells:** CQRS on simple CRUD (needless complexity); **not communicating eventual consistency** to callers/UI; leaking write-model rules into the read side.

**🌍 Real-world exemplars:** [AxonFramework/AxonFramework](https://github.com/AxonFramework/AxonFramework) · [akkadotnet/akka.net](https://github.com/akkadotnet/akka.net) (Persistence.Query projections) · MS Learn: [CQRS pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs).

**🧭 Cross-refs:** absorbs the "read/write model divergence" force of [Lens 2](../00-start-here/00-03-the-decomposition-method.md); the architectural style is [a-02 CQRS](../part-a-layering/a-02-architectural-styles-catalog.md#cqrs); pairs with [Event Sourcing](#event-sourcing).

---

## Event Sourcing

**🎯 TL;DR:** Don't store the **bank balance** — store the **statement** 🧾. State isn't saved directly; you persist the **append-only log of events** and rebuild current state by *replaying* them. The log is the source of truth; the "current value" is a derived left-fold.

**✅ Use when:** you need a full audit trail, temporal queries ("what was it *then*?"), or rebuildable/rewindable state — ledgers, trading, anything regulated. **🚫 Avoid when:** you only ever need the latest snapshot and history is worthless — a plain updatable row is simpler and faster.

**Structure:** `command → append event(s) to log → state = fold(apply, events)` (add periodic **snapshots** so rebuilds stay fast).

Current state is computed, never stored — it's `Aggregate` of the event log through an `Apply` function:

```csharp
// State is NOT persisted — the event LOG is. Current state is a left-fold ("apply") over events.
public abstract record AccountEvent;
public sealed record Opened(Guid Id)        : AccountEvent;
public sealed record Deposited(decimal Amt) : AccountEvent;
public sealed record Withdrawn(decimal Amt) : AccountEvent;

public sealed record Account(Guid Id, decimal Balance)
{
    private static readonly Account Empty = new(Guid.Empty, 0m);

    // Rebuild by replaying the log from the start (or from a snapshot, to keep rebuilds fast).
    public static Account Rehydrate(IEnumerable<AccountEvent> log) => log.Aggregate(Empty, Apply);

    private static Account Apply(Account s, AccountEvent e) => e switch
    {
        Opened o    => s with { Id = o.Id },
        Deposited d => s with { Balance = s.Balance + d.Amt },
        Withdrawn w => s with { Balance = s.Balance - w.Amt },
        _           => s
    };
}
```

**CQRS + Event Sourcing** — the marriage the brief wants explicit: in an event-sourced system the **write side appends events** (the log *is* the write model), and the **read side is a projection** built by replaying those same events into query-optimized views. Event Sourcing supplies the event stream; [CQRS](#cqrs) supplies the separate read models fed by it — which is why the two are almost always taught (and deployed) together.

**Takeaway:** you trade "read the current row" simplicity for a superpower — the ability to *rebuild any past state, add new projections retroactively, and audit everything* — but you take on schema-versioning and snapshotting as the cost of admission.

**🧬 Pattern-DNA / related:** events are [Domain Events](c-04-ddd-tactical-patterns.md#domain-event); rebuild-from-log is a [Memento](c-03-behavioral.md#memento)/replay; it's the natural partner of [CQRS](#cqrs); the append-only store wears the [Ledger](../part-d-lingo-concepts/d-03-data-and-state.md#ledger)/[Journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal) role, with periodic [Snapshots](../part-d-lingo-concepts/d-03-data-and-state.md#snapshot).

**⚠️ Pitfalls & smells:** **no snapshots** → glacial rebuilds; **mutating or deleting past events** (the cardinal sin — the log is immutable); **unversioned event schemas** that break replay when the code evolves.

**🌍 Real-world exemplars:** [EventStore/EventStore](https://github.com/EventStore/EventStore) · [AxonFramework/AxonFramework](https://github.com/AxonFramework/AxonFramework) · MS Learn: [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing).

**🧭 Cross-refs:** absorbs the "state-as-history / audit" force of [Lens 6](../00-start-here/00-03-the-decomposition-method.md); pairs with [CQRS](#cqrs); role home is the [Ledger/Journal](../part-d-lingo-concepts/d-03-data-and-state.md#journal).

---

## 🎁 Takeaways

- **Concurrency cluster:** [Actor](#actor) isolates state behind a mailbox (no locks); [Reactor](#reactor) and [Proactor](#proactor) are one skeleton split by *readiness vs completion*; [Producer-Consumer](#producer-consumer) uses a **bounded** queue as its backpressure valve.
- **Eventing cluster:** [Pub-Sub](#pub-sub) is the broadcast *verb*; [Message Bus](#message-bus) is the *institution* — a common contract + routing built around it.
- **Consistency cluster:** [Saga](#saga) trades atomicity for compensations (**orchestration** = central brain, **choreography** = event chain); [Outbox](#outbox) makes "write + publish" atomic (at-least-once → idempotent consumers); [CQRS](#cqrs) splits read/write models; [Event Sourcing](#event-sourcing) stores the log and folds it into state — and the two are the classic married couple.
- The recurring theme: once you leave one-thread/one-clock, **you can't have a single lock or a single transaction** — so every pattern here buys safety with either isolation, backpressure, compensation, or an event log. Choose the tax you can afford.
- These are still [Lens 6](../00-start-here/00-03-the-decomposition-method.md) tactics: start from the *force* (a race, a rate mismatch, a cross-service transaction) and pick the tactic that absorbs it — never the reverse.

Next up: when the network *does* fail (and it will), the [Resilience & Integration patterns](c-07-resilience-and-integration.md) — Circuit Breaker, Retry, Bulkhead, and friends — keep the whole messaging fabric from taking the system down with it. 🛡️

---

[← Prev: Enterprise Patterns (PoEAA)](c-05-enterprise-patterns.md) · **C · Design Patterns → Messaging & Concurrency Patterns** · [Next: Resilience & Integration Patterns →](c-07-resilience-and-integration.md)
