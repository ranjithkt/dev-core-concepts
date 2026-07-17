---
title: "Case: Notification Service"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-05"
summary: "The flagship event-driven case — a notification service that reacts to domain events on a bus, fans out across email/SMS/push/in-app via a two-level provider Strategy, applies cross-cutting policy through a middleware chain, and never loses a message thanks to an outbox + retry + failover + dedupe reliability backbone."
---

[← Prev: Case: Trading Signal Engine](e-04-case-trading-signal-engine.md) · **E · Combinations → Case: Notification Service** · [Next: Anti-Patterns & Smells →](e-06-anti-patterns-and-smells.md)

# 📣 Case: Notification Service

Every prior case had a *shape* you could point at: the [URL shortener](e-01-case-url-shortener.md) was thin-domain/thick-plumbing, [checkout](e-02-case-order-checkout.md) was a rich domain with a money-critical saga, the [ingestion pipeline](e-03-case-market-data-ingestion-pipeline.md) was a river of data, the [signal engine](e-04-case-trading-signal-engine.md) was a compute graph. The notification service is the district that **talks to everyone and is talked to by everyone**. 🗣️ The whole city fires events at it — "order shipped!", "password reset requested!", "price alert triggered!" — and it fans those out to the outside world through a fistful of **flaky third-party vendors** (SendGrid, Twilio, Firebase) that go down at the worst possible moment.

That combination is why this is the **flagship event-driven + provider-strategy case**. It braids together four things you've met separately and now have to *combine*:

- 📨 **Event-driven decoupling** — the service is a *reaction*, not a subroutine. Producers publish; it subscribes.
- 🔌 **A two-level Strategy** — the *channel* varies (email vs SMS vs push), and *within a channel the vendor varies too* (SendGrid vs Amazon SES). Two axes, stacked.
- 🧱 **A middleware chain** — dedupe, preference-filtering, quiet-hours, rendering: cross-cutting policy that must not be copy-pasted into every sender.
- 🛡️ **A reliability backbone** — outbox, retry, circuit breaker, provider failover, and idempotent dedupe, because *"we lost your 2FA code"* is how you lose a customer.

Here's the trap we will *not* fall into: sprinkling `emailService.Send(...)` calls throughout `OrderService`, `AuthService`, and `BillingService`. It demos beautifully. It also means every producer now depends on SMTP, adding an SMS channel means editing a dozen call-sites, and one slow email vendor can wedge the checkout that *called* it. 😱 The city doesn't need a `NotificationManager` bolted onto everything; it needs the right **districts, floors, and job-titles**, each traceable to a force. Let's derive them.

> **The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it.**

We'll walk the [7-lens method](../00-start-here/00-03-the-decomposition-method.md) in order, argue with ourselves at each step, and let the design *fall out*. 🧭

---

## The brief

> Across the system, **things happen** — an order ships, a password reset is requested, a watched price crosses a threshold, an invoice fails. When they do, the right **users** must be **notified** on the **channels they've chosen** — **email**, **SMS**, **push**, or **in-app** — with content **rendered from templates**. The service must honor **per-user preferences** (which channels, which categories, and *quiet hours*), must **not send the same notification twice** (dedupe), must **retry** transient failures and **fail over** to a backup provider when a vendor is down, and must be **trivially extensible**: adding a new channel (WhatsApp next quarter) or a new vendor for an existing channel should be an *addition*, not a rewrite. Above all, once the system has **accepted** a notification, it must **not lose it** — even if the process crashes mid-send.

Ranked **-ilities** (the two forces steering every decision below):

1. **🥇 Reliability / deliverability.** A notification that silently evaporates is the worst possible outcome — worse than a late one, worse than a duplicate. Once accepted, a message must survive process crashes, transient vendor errors, and full-provider outages. This outranks everything.
2. **🥈 Extensibility.** New channels and new providers arrive on a schedule dictated by the business, not by us. Adding either must slot in *behind an existing seam* — a new class and a registration line — never open-heart surgery on the dispatch core.

Everything that follows is these two forces, wearing patterns. 🎭

---

## Walking the lenses

### Lens 1 — Capabilities & Language

Mine the brief for the **ubiquitous language** — nouns become *types*, verbs become *behavior*.

| Nouns (→ types) | Verbs (→ behavior) |
| --- | --- |
| `DomainEvent` (the *trigger*), `NotificationRequest`, `Recipient` | **something happens** → **notify** |
| `Channel` (Email / SMS / Push / InApp), `Provider`, `Template`, `RenderedMessage` | **resolve** preferences, **render** a template |
| `Preference` (channels · categories · quiet-hours), `DedupeKey` | **route** to channels, **send** via a provider |
| `DeliveryAttempt`, `DeliveryReport`, `Receipt` | **retry**, **fail over**, **dedupe**, **suppress** |

Two features of the language do a lot of work later. First, the trigger is phrased as *"when X happens, notify"* — a **past-tense fact** the service *reacts to*, not a command someone issues *to* it. That grammatical shape is the seed of [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) and the [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) role (Lens 6). Second, "channel" and "provider" are *different nouns*: a **channel** is *how the user wants to be reached* (email); a **provider** is *which vendor actually carries it* (SendGrid). Keep them separate on the page — they turn into two independent seams.

**🔀 Alternative considered & rejected:** model the capability as a plain verb the producers call — `Notify(user, "Your order shipped")` — a method on a shared `EmailService`. Rejected: it collapses the *fact* ("order shipped") and the *reaction* ("send an email") into one call, which welds every event producer to notification concerns and to a specific channel. The language clearly has **two** actors — a thing that *happened* and a thing that *reacts* — so the design must have two as well.

### Lens 2 — Axes of Change

[The highest-leverage lens](../00-start-here/00-03-the-decomposition-method.md): *what varies independently?* Each independent axis is a candidate **seam**. We separate **real** variation (known, scheduled) from **speculative** (deferred to Lens 7).

| Axis of change | Real or speculative? | Becomes a seam? |
| --- | --- | --- |
| **Channel type** (email · SMS · push · in-app) | 🟢 Real — brief demands extensibility | **Yes** → channel Strategy seam |
| **Provider within a channel** (SendGrid ↔ SES; Twilio ↔ Vonage) | 🟢 Real — *failover requires ≥2* | **Yes** → provider Strategy + failover seam |
| **Cross-cutting policy** (dedupe · preference-filter · quiet-hours · throttle · logging) | 🟢 Real — each added on its own schedule | **Yes** → middleware/pipeline seam |
| **Template / content** (per notification type) | 🟢 Real — new notification types constantly | **Yes** → render/[Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) step |
| **Trigger source** (which events cause notifications) | 🟢 Real — new events arrive | **Yes** → event-subscription seam |
| **Delivery durability** (in-proc vs durable store/queue) | 🟡 Semi-real — reliability -ility forces it | **Yes** → outbox/queue port |
| **Exactly-once / global ordering** | 🔴 Speculative — nobody asked, and it's mostly a myth | **No (yet)** → Lens 7 |
| **User-facing preference-management UI/workflow** | ⚪ Speculative — different bounded context | **No** — we *read* prefs, we don't manage them |

The row that makes this case special is the second one. Most tutorials stop at "channel varies → Strategy" and go home. But the reliability -ility forces a *second* axis **nested inside the first**: within the email channel, the *vendor* varies, and it varies for a completely different reason — not user preference, but **failover**. That's a **two-dimensional variation** (channel × provider), and conflating the two dimensions is the classic mistake.

**🔀 Alternative considered & rejected:** treat `email-via-SendGrid` and `email-via-SES` as two *sibling channels* in one flat list. Rejected — it fuses two orthogonal axes. The *channel* axis is a **routing/preference** concern the user sees and chooses ("email me"); the *provider* axis is a **reliability** concern the user must **never** see ("delivered by SES because SendGrid was down"). Flatten them and preferences start leaking vendor names, and your failover logic gets copy-pasted once per channel. Keep them orthogonal: **channel selects the Strategy family; provider is the failover unit inside it.**

**🔀 Alternative considered & rejected (again):** implement dedupe, quiet-hours, and preference checks as `if` blocks *inside each channel sender*. Rejected — those are **cross-cutting policies**, identical for every channel. Bake them into senders and every new channel re-implements four policies (or forgets one — and the one it forgets is quiet-hours, so now you're texting people at 3 a.m. 😴). This variation wants a *pipeline*, not a sender.

### Lens 3 — Layers (and the Dependency Rule)

Stack the pieces into **floors**, arrows pointing **inward** per the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) — the domain must not know that SendGrid, Twilio, or the message broker exist.

```text
        ┌────────────────────────────────────────────────────────────┐
  🏢    │  DOMAIN floor  (knows NOTHING below it)                      │
 crown  │  NotificationRequest · Recipient · Preference · DedupeKey    │
        │  Channel (Email/SMS/Push/InApp) · RenderedMessage            │
        │  PORTS (interfaces the domain OWNS):                         │
        │    IChannelProvider · INotificationChannel · IPreferenceStore│
        │    ITemplateRenderer · IOutbox · IDeliveryLog                │
        ├────────────────────────────────────────────────────────────┤
        │  APPLICATION floor  (orchestration, no vendor knowledge)     │
        │  NotificationDispatcher (pipeline host) · middleware chain   │
        │  event subscribers (translate DomainEvent → request)         │
        ├────────────────────────────────────────────────────────────┤
        │  INFRASTRUCTURE floor  (volatile details, implements ports)  │
  🔌    │  SendGridProvider · SesProvider · TwilioProvider · FcmProvider│
        │  FailoverChannel (retry+breaker) · OutboxRelay · BusAdapter  │
        └────────────────────────────────────────────────────────────┘
                        arrows point UP (inward) ▲
```

The three least-trustworthy things in the whole system — the vendor SDKs — sit at the **very bottom**, behind ports the domain declared. The message bus is *also* infrastructure: the domain speaks in `NotificationRequest`, and an adapter down in the basement knows it arrived via Kafka/RabbitMQ/an in-proc mediator. Volatility lives low; the arrow of dependency points *away* from it.

**🔀 Alternative considered & rejected:** let the dispatcher `new SendGridClient()` directly (skip the provider port). Rejected — it drags a vendor SDK up into logic we want to unit-test without a network, and it makes failover impossible (you can't swap what you hard-coded). The port stays; the SDKs stay in the basement.

### Lens 4 — Slices / Modules

Floors are horizontal; now cut **vertical districts** so a feature lives together (high [cohesion](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion), low cross-district [coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling)):

- **`Triggers`** district — event subscribers that translate a `DomainEvent` (e.g. `OrderShipped`) into a `NotificationRequest`. One small handler per event type.
- **`Dispatch`** district — the dispatcher, the middleware chain, preference resolution, dedupe, and rendering. The brain.
- **`Channels`** district — the per-channel providers, the failover composition, and the resilience decorators. The mouth.
- **`Delivery`** district — the outbox, the relay, and the delivery log. The memory that guarantees nothing is lost.

Districts talk by **`NotificationRequest` values and domain events**, never by reaching into each other's internals. `Triggers` doesn't import SendGrid types; it produces a request and hands it off. `Dispatch` doesn't know Twilio exists; it holds an `INotificationChannel` port.

**🔀 Alternative considered & rejected:** organize **horizontally only** — one `Models/`, one `Services/`, one `Senders/`. Rejected: "add WhatsApp" then smears across every horizontal folder (a model, a service tweak, a sender, a registration), which is textbook *low slice cohesion*. Districts keep the change local — new channel lands almost entirely inside `Channels`.

### Lens 5 — Responsibilities & Role Names

Give every box a **job title**. If you can't name it in one word, it's doing too much.

| Component | Role name (job title) | Its one job |
| --- | --- | --- |
| Event subscribers | **[Observer](../part-c-design-patterns/c-03-behavioral.md#observer) / [Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) / [Listener](../part-d-lingo-concepts/d-06-events-and-reactive.md#listener)** | React to one event type; emit a request |
| The event transport | **[Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus)** ([Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub)) | Carry facts from producers to subscribers |
| `NotificationDispatcher` | **[Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) host / [Coordinator](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#coordinator)** | Run the middleware chain, then route |
| Dedupe / preference / quiet-hours stages | **[Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) / [Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) / [Filter](../part-d-lingo-concepts/d-04-transformation-and-flow.md#filter)** | Enforce one cross-cutting policy |
| `PreferenceStore` | **[Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) / [Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)** | Fetch a recipient's preferences |
| `TemplateRenderer` | **[Mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper)** | Turn (template + data) into a `RenderedMessage` |
| `ChannelRouter` | **[Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router)** | Pick which channel(s) to use, from preferences |
| `SendGridProvider`, `TwilioProvider`… | **[Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) / [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** | Speak one vendor's dialect |
| `FailoverChannel` | **[Decorator](../part-c-design-patterns/c-02-structural.md#decorator)** (still an `INotificationChannel`) | Try providers in order; add retry/breaker |
| `ChannelRegistry` | **[Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry)** | Map `Channel → INotificationChannel` |
| `OutboxRelay` | **[Notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier)** (outbound role) | Drain accepted requests into the pipeline |

The god-object that *almost* existed here is `NotificationManager` — the class that subscribes, dedupes, renders, routes, sends, retries, *and* logs. The tell is the name: `Manager` is [a Part D smell](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager), the word we reach for when we haven't decided what the thing *does*. Splitting it by responsibility produced the honest citizens above.

> **🧨 A naming collision worth calling out.** The word **"channel"** is dangerously overloaded in this district. The event [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) has *channels* (a.k.a. topics — a [d-06 channel](../part-d-lingo-concepts/d-06-events-and-reactive.md#channel) is a named event stream). A *notification channel* is email/SMS/push. Same word, two universes. We keep them apart on purpose: the transport-side thing is always **"the bus / a topic,"** and the delivery-side thing is always **"a `Channel`."** When a word means two things, *pick different names* — connascence of naming is real, and the reader who conflates "publish to the SMS channel" with "publish to the events channel" will write a very confusing bug. 🐛

### Lens 6 — Patterns (absorb the variation)

Now we visit each seam from Lens 2 and ask: *which pattern absorbs this variation cleanly?*

**Seam A — the trigger is a fact, not a call → [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) on a [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus), with the service in the [Observer](../part-c-design-patterns/c-03-behavioral.md#observer)/[Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) role.** Producers publish `OrderShipped` and move on; they don't know a notification service exists. The service *subscribes* and reacts. This is the load-bearing decoupling — it's *why* adding notifications to a new event never touches the producer.

> **🥊 Observer vs Pub/Sub — the rejected-alternative that clarifies the whole seam.**
>
> These two get muddled constantly, so let's be precise. The [Observer](../part-c-design-patterns/c-03-behavioral.md#observer) pattern is *in-process and direct*: a subject holds a list of observers and calls them synchronously — the subject still *knows the observers exist* (it holds references to them). [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) inserts a **broker** ([the Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus)) between them: the publisher knows *only the bus*, subscribers register *with the bus*, and neither knows the other. Publisher and subscriber can even live in different processes and run at different times.
>
> For **this** case we want the *role* of Observer (our service "watches for things that happened and reacts") but the *mechanism* of Pub/Sub (full decoupling through a bus). Why the bus and not plain in-process Observer? The **reliability** -ility. If `OrderService` synchronously invoked our handler and our handler was mid-way through a slow SendGrid call, we'd be coupling the *business transaction's latency* to a vendor's mood — and a notification crash could roll back an order. The bus breaks that: the producer's transaction commits, the fact is published, and our service consumes it *on its own clock*, at-least-once, with its own retries. **In-process Observer is right when the reaction is fast, local, and best-effort; a bus is right when the reaction is slow, remote, and must-not-be-lost.** Ours is the latter, decisively.

**Seam B — the channel varies → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) behind a [Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) port, selected by a [Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router).** Each channel is an interchangeable algorithm behind one `INotificationChannel` port; a [Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) maps `Channel → strategy` (wired by [DI](../part-c-design-patterns/c-01-creational.md#dependency-injection)); the Router reads the recipient's preferences and picks the channel(s). Adding WhatsApp = **add a strategy, register it, done** — zero edits to the dispatcher, the middleware, or the domain. That's the #2 -ility (extensibility) satisfied *structurally*.

**Seam C — the provider *within* a channel varies, and must fail over → a second [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) layer composed by a failover [Decorator](../part-c-design-patterns/c-02-structural.md#decorator), each provider guarded by a [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + [Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff).** This is the two-level structure that makes the case: `INotificationChannel` for email is *not* one class — it's a `FailoverChannel` holding an **ordered list** of `IChannelProvider` (SendGrid, then SES). It tries the first; on a *provider-fatal* failure (breaker open, or all retries exhausted) it advances to the next. The user asked for "email"; *which vendor* delivered it is invisible to them — exactly the orthogonality we protected in Lens 2.

**Seam D — cross-cutting policy → a [Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) / [Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor) chain ([Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) / nested [Decorators](../part-c-design-patterns/c-02-structural.md#decorator)).** Each policy is one stage that can *short-circuit* (a suppressed notification never reaches the sender) or *enrich* (rendering adds the message body) the context, then call `next`. The order is deliberate:

```text
  Dedupe → PreferenceFilter → QuietHours/Throttle → Render → [ Route → Send ]
   (drop    (drop opted-out    (defer or drop      (Mapper   (terminal: the
    dupes)    categories)        off-hours)          step)     Channels district)
```

Dedupe goes **first** (cheapest rejection, protects everything downstream from doing work twice); rendering goes **last before send** (no point rendering a message we're about to suppress). Adding "fraud/spam-rate limiting" later = insert one stage; nothing else moves. Compare this to the rejected `if`-soup inside senders: here each policy is [single-responsibility](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance) and independently testable.

**Seam E — reliability/deliverability (the #1 -ility) → [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) + [Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff)/[Backoff](../part-c-design-patterns/c-07-resilience-and-integration.md#timeout) + [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) + provider failover + a `DedupeKey` for idempotency.** This is the backbone, and it splits "reliable" into two guarantees people constantly conflate:
>
> **⚠️ Two different dedupes, both load-bearing.** (1) **Idempotent *accept*** — the same logical notification can be triggered twice (a retried event, a double-click). A deterministic `DedupeKey` (e.g. `hash(recipient, category, event-id)`) makes the *accept* idempotent: seen before ⇒ accept once. (2) **Idempotent *send*** — [retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) and failover can re-attempt a send whose *response* was lost, so each send carries a provider idempotency token so the *vendor* dedupes. Ship one without the other and you either double-notify or lose messages. They're a package deal — just like [retry + idempotency in checkout](e-02-case-order-checkout.md).

And the **outbox** is what upgrades "at-least-once" from a slogan to a guarantee: the subscriber, in **one transaction**, marks the event handled *and* writes the `NotificationRequest` to an outbox table. A [relay](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) drains the outbox into the pipeline. If the process crashes after accepting but before sending, the request is *still in the outbox* — the relay picks it up on restart. No transaction, no accept; accepted, never lost.

### Lens 7 — Forces Check (did it hold? what did we over-build?)

Pressure-test against the two -ilities, then aggressively **cut** speculative machinery ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

- **Reliability ✅** — outbox (no loss on crash) + retry/backoff (survive blips) + circuit breaker (fail fast on a dead vendor) + provider failover (survive a full vendor outage) + dedupe key (no double-send). *Five independent guards on one -ility.* Good.
- **Extensibility ✅** — new channel = one Strategy + one registration; new provider = one class appended to a failover list; new policy = one middleware stage; new trigger = one subscriber. *Four independent extension points, each an addition.* Good.

**🧹 What we deliberately did NOT build (yet):**

- **A full workflow / BPM engine** (Temporal, Camunda) to "orchestrate" notifications. Tempting, because "notification with retries and steps" *sounds* like a workflow. Rejected hard: our per-notification flow is a short, linear pipeline with per-step policy — a [middleware chain](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) + an [outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) covers it with a fraction of the operational weight. A workflow engine earns its keep only for *long-running, human-in-the-loop, day-spanning* processes with timers and compensation — which a "send the email, retry if it bounces" flow is emphatically **not**. Reaching for one here is [over-engineering](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) — the exact restraint Lens 7 exists to enforce.
- **[Event sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) of notifications.** A `DeliveryLog` (append-only rows: attempted/sent/failed/deferred) answers "what happened to my message?" without an event store, projections, and rebuild-from-log. Defer ES until someone needs full temporal reconstruction.
- **[CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) read models** for delivery dashboards. A single log table serves reads fine at current volume. Split when query load demands it.
- **A user-facing preference-management workflow.** We *read* preferences through a port; *managing* them (opt-in flows, GDPR consent, double-opt-in) is a **different bounded context** with its own aggregate. Don't smuggle it in here.
- **"Exactly-once" delivery.** 🎯 The honest engineering truth: exactly-once delivery across a network is essentially unachievable; what you *can* build is **at-least-once + idempotent dedupe**, which *looks* exactly-once to the recipient. We chose the achievable guarantee and named it honestly rather than chasing a myth — see the [anti-patterns catalog](e-06-anti-patterns-and-smells.md) for how "we need exactly-once" quietly becomes a project's tar pit.
- **A priority/SLA scheduler** (jump 2FA codes ahead of marketing blasts). A real future need — but *speculative today*. One queue now; add a priority lane when a metric, not a hunch, demands it.

That penultimate bullet is the most important intellectual honesty in the whole design: **name the guarantee you can actually keep.** "Reliable" doesn't mean "magic"; it means *at-least-once delivery with idempotent dedupe and durable accept* — and saying so out loud is what separates a spec you can meet from a promise you'll break.

---

## The design that fell out

Every box below traces back to a lens. That traceability *is* the deliverable. 🗺️

```text
  Triggers district                        Dispatch district
  ┌────────────────────┐  DomainEvent      ┌─────────────────────────────────────┐
  │ OrderShipped        │  via Bus (L6-A)   │ NotificationDispatcher (L5)          │
  │  Subscriber (L5)    │──Pub/Sub─────────▶│  runs the middleware chain (L6-D):   │
  │ PriceAlert          │                   │   Dedupe→PrefFilter→QuietHours→Render│
  │  Subscriber         │                   │        │ then hands to →            │
  └────────────────────┘                   │        ▼                            │
                                            │  ChannelRouter (L6-B) picks Channel │
  Delivery district                         │        │ from Preferences           │
  ┌────────────────────┐                    └────────┼────────────────────────────┘
  │ Outbox (L6-E)       │◀── accept (txn) ───────────┘ looks up in
  │  durable accept     │                     ChannelRegistry (L5)
  │ OutboxRelay ────────┼── drains into pipeline        │  Channel → INotificationChannel
  │ DeliveryLog         │                               ▼
  └────────────────────┘                     Channels district
                                             ┌─────────────────────────────────────┐
                                             │ FailoverChannel (Decorator · L6-C)   │
                                             │   ordered providers, breaker+retry:  │
                                             │   ├─ SendGridProvider (Strategy)     │
                                             │   ├─ SesProvider      (failover)     │
                                             │   TwilioProvider · FcmProvider · … │
                                             └─────────────────────────────────────┘
```

| Component | Pattern / role | Produced by | Catalog link |
| --- | --- | --- | --- |
| Event subscribers on a bus | Pub/Sub + Observer/Handler | Lens 1 (fact vs call) → 6-A | [c-06 #pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) · [d-06 #handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) |
| `NotificationDispatcher` | Pipeline host / Coordinator | Lens 5 | [d-01 #pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline) |
| Middleware chain | Chain of Responsibility / Decorators | Lens 2 (policy axis) → 6-D | [d-04 #middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) · [c-03 #chain-of-responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility) |
| `TemplateRenderer` | Mapper | Lens 2 (template axis) | [d-04 #mapper](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) |
| `ChannelRouter` + `ChannelRegistry` | Router + Registry | Lens 2 (channel axis) → 6-B | [d-04 #router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) · [d-03 #registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) |
| `IChannelProvider` + strategies | Provider + Strategy | Lens 2 (channel axis) → 6-B | [c-03 #strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) · [d-02 #provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider) |
| `FailoverChannel` | Decorator: failover + Retry + Circuit Breaker | Lens 2 (provider axis) → 6-C | [c-02 #decorator](../part-c-design-patterns/c-02-structural.md#decorator) · [c-07 #circuit-breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) |
| `Outbox` + `OutboxRelay` | Outbox + Notifier | Lens 3 (durability) → 6-E; #1 -ility | [c-06 #outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) · [d-06 #notifier](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) |
| `PreferenceStore` | Repository / Store | Lens 5 | [d-03 #store](../part-d-lingo-concepts/d-03-data-and-state.md#store) |

---

## The code

We'll show the **three seams that carry the combination** — the provider Strategy + registry + router, the middleware chain, and the send-with-retry/failover backbone. (Not the whole app; the boring bits — DI wiring, the bus adapter, the SQL for the outbox — are left as an exercise. 😉)

### Seam 1 — channels as Strategies behind a registry, picked by a Router

**What you're looking at:** Lens 6-B and the *outer* half of 6-C. The domain owns two ports — `IChannelProvider` (one vendor) and `INotificationChannel` (one channel, possibly many providers). A [Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry) maps `Channel → INotificationChannel`; the [Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router) reads preferences and picks the channels. Adding a channel touches *only the `Channels` district*.

```csharp
// DOMAIN floor · the two ports. IChannelProvider = ONE vendor; INotificationChannel = ONE channel (email/sms/…).
public enum Channel { Email, Sms, Push, InApp }

// A single vendor's dialect — the Strategy contract. SendGrid, SES, Twilio, FCM each implement this.
public interface IChannelProvider
{
    Channel Channel { get; }
    string Name { get; }                                   // "SendGrid", "SES" — for logs & failover order
    Task<DeliveryOutcome> SendAsync(RenderedMessage msg, CancellationToken ct);
}

// One channel as the rest of the app sees it. Behind it may hide ONE provider or a failover stack of many.
public interface INotificationChannel
{
    Channel Channel { get; }
    Task<DeliveryOutcome> DeliverAsync(RenderedMessage msg, CancellationToken ct);
}

// The result vocabulary — note the THREE outcomes, because retry vs failover depends on WHICH failure it is.
public abstract record DeliveryOutcome
{
    public sealed record Sent(string Receipt, string Provider) : DeliveryOutcome;
    public sealed record Suppressed(string Reason)             : DeliveryOutcome;  // policy said "don't" — final
    public sealed record Failed(string Reason, bool Transient) : DeliveryOutcome;  // Transient ⇒ retry-worthy
}

// INFRASTRUCTURE floor · one Adapter, speaking SendGrid's dialect. New provider = a new class shaped like this.
public sealed class SendGridProvider(ISendGridClient sg, ILogger<SendGridProvider> log) : IChannelProvider
{
    public Channel Channel => Channel.Email;
    public string Name => "SendGrid";

    public async Task<DeliveryOutcome> SendAsync(RenderedMessage msg, CancellationToken ct)
    {
        // The idempotency key rides WITH the send so a retried call is deduped BY SENDGRID, not by us (Seam E).
        var resp = await sg.SendAsync(new SgMail(
            To: msg.Address, Subject: msg.Subject, Html: msg.Body,
            IdempotencyKey: msg.DedupeKey.Value), ct);

        return resp.StatusCode switch
        {
            >= 200 and < 300 => new DeliveryOutcome.Sent(resp.MessageId, Name),
            429 or (>= 500 and < 600) => new DeliveryOutcome.Failed($"SendGrid {resp.StatusCode}", Transient: true),
            // 4xx (bad address, blocked) is PERMANENT for this provider — failing over won't fix a bad address,
            // but the FailoverChannel still tries the next vendor in case it's a provider-specific block.
            _ => new DeliveryOutcome.Failed($"SendGrid {resp.StatusCode}", Transient: false),
        };
    }
}

// DISPATCH district · the Registry. Built from DI: every INotificationChannel registers under its Channel.
public sealed class ChannelRegistry
{
    private readonly IReadOnlyDictionary<Channel, INotificationChannel> _channels;
    public ChannelRegistry(IEnumerable<INotificationChannel> channels) =>
        _channels = channels.ToDictionary(c => c.Channel);   // one INotificationChannel per Channel — see DI wiring

    public INotificationChannel For(Channel c) =>
        _channels.TryGetValue(c, out var ch) ? ch
        : throw new NotSupportedException($"No channel registered for {c}.");
}

// DISPATCH district · the Router. It owns NO delivery logic — it only decides WHICH channels to use, from prefs.
public sealed class ChannelRouter(ChannelRegistry registry)
{
    // Intersect what the user WANTS (prefs) with what the request TARGETS — order = the user's stated priority.
    public IReadOnlyList<INotificationChannel> Route(NotificationRequest req, Preference prefs) =>
        prefs.EnabledChannelsFor(req.Category)          // e.g. [Push, Email] — SMS opted out for this category
             .Select(registry.For)
             .ToList();
}
```

The extensibility -ility is now *visible*: `WhatsAppProvider` is a new file implementing `IChannelProvider`, registered under a `Channel.WhatsApp` value, composed into an `INotificationChannel`, and added to the DI container. The dispatcher, the router, the middleware, and every existing provider **never change**. That's a seam earning its keep. 🔧

**Rust makes the two-level dispatch a choice between two honest tools.** A registry of channels is naturally a `HashMap<Channel, Box<dyn NotificationChannel>>` (trait objects — open to new channels at runtime), while a *fixed, known* provider set can be an `enum` (closed, zero-cost, exhaustively matched). Here's the trait-object registry, which mirrors the C# and preserves runtime extensibility:

```rust
use std::collections::HashMap;
use std::sync::Arc;

#[derive(Copy, Clone, PartialEq, Eq, Hash)]
pub enum Channel { Email, Sms, Push, InApp }

// Delivery outcome — the THREE-way split is a type here, so the failover loop can match on it exhaustively.
pub enum DeliveryOutcome {
    Sent { receipt: String, provider: &'static str },
    Suppressed { reason: String },
    Failed { reason: String, transient: bool },
}

#[async_trait::async_trait]
pub trait ChannelProvider: Send + Sync {
    fn channel(&self) -> Channel;
    fn name(&self) -> &'static str;
    async fn send(&self, msg: &RenderedMessage) -> DeliveryOutcome;
}

#[async_trait::async_trait]
pub trait NotificationChannel: Send + Sync {
    fn channel(&self) -> Channel;
    async fn deliver(&self, msg: &RenderedMessage) -> DeliveryOutcome;
}

// The Registry: trait objects keep it OPEN — a new channel is just another entry, no match arm to update.
pub struct ChannelRegistry {
    channels: HashMap<Channel, Arc<dyn NotificationChannel>>,
}

impl ChannelRegistry {
    pub fn new(channels: impl IntoIterator<Item = Arc<dyn NotificationChannel>>) -> Self {
        let channels = channels.into_iter().map(|c| (c.channel(), c)).collect();
        Self { channels }
    }

    pub fn for_channel(&self, c: Channel) -> Option<&Arc<dyn NotificationChannel>> {
        self.channels.get(&c)
    }
}
```

**Takeaway:** C# leans on interface + DI enumeration; Rust offers a *design fork* — `dyn` trait objects for open-ended extensibility (new channels at runtime) vs an `enum` for a closed, exhaustively-checked set. The provider set behind a *single* channel is a great place for the enum (you know your two email vendors); the channel *registry* wants trait objects (you don't know what channel marketing invents next). Same seam, two grains, chosen per how open the set really is.

### Seam 2 — the middleware chain: cross-cutting policy as composable stages

**What you're looking at:** Lens 6-D. Each policy is one [Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) that receives the context and a `next` continuation; it may **short-circuit** (return without calling `next` — e.g. a suppressed notification) or **enrich-then-continue** (render, then call `next`). The dispatcher folds the ordered list into a single delegate — the same pattern ASP.NET Core uses for HTTP, applied to notifications.

```csharp
// DISPATCH district · the middleware contract. `next` is the rest of the chain; NOT calling it = short-circuit.
public delegate Task<DeliveryReport> NotificationDelegate(NotificationContext ctx, CancellationToken ct);

public interface INotificationMiddleware
{
    Task<DeliveryReport> InvokeAsync(NotificationContext ctx, NotificationDelegate next, CancellationToken ct);
}

// Stage 1 · Dedupe — the cheapest rejection goes FIRST so nothing downstream does duplicated work (Seam E).
public sealed class DedupeMiddleware(IDedupeStore seen) : INotificationMiddleware
{
    public async Task<DeliveryReport> InvokeAsync(NotificationContext ctx, NotificationDelegate next, CancellationToken ct)
    {
        // TryClaim is atomic (SETNX-style): first caller with this key wins, everyone else short-circuits.
        if (!await seen.TryClaimAsync(ctx.Request.DedupeKey, ct))
            return DeliveryReport.Skipped(ctx.Request, "duplicate");   // STOP: do not call next
        return await next(ctx, ct);
    }
}

// Stage 2 · PreferenceFilter — drop channels/categories the user opted out of. Enriches ctx with resolved prefs.
public sealed class PreferenceFilterMiddleware(IPreferenceStore prefs) : INotificationMiddleware
{
    public async Task<DeliveryReport> InvokeAsync(NotificationContext ctx, NotificationDelegate next, CancellationToken ct)
    {
        ctx.Preferences = await prefs.GetAsync(ctx.Request.Recipient, ct);
        if (!ctx.Preferences.WantsCategory(ctx.Request.Category))
            return DeliveryReport.Skipped(ctx.Request, "category opted out");   // STOP
        return await next(ctx, ct);
    }
}

// Stage 3 · QuietHours — defer (don't drop!) messages that land in the recipient's do-not-disturb window.
public sealed class QuietHoursMiddleware(IClock clock, IOutbox outbox) : INotificationMiddleware
{
    public async Task<DeliveryReport> InvokeAsync(NotificationContext ctx, NotificationDelegate next, CancellationToken ct)
    {
        // Urgent categories (2FA, security) bypass quiet hours — a code you can't read is worse than a buzz at 2am.
        if (!ctx.Request.Category.IsUrgent && ctx.Preferences.InQuietHours(clock.Now))
        {
            await outbox.RescheduleAsync(ctx.Request, ctx.Preferences.NextWakeTime(clock.Now), ct);
            return DeliveryReport.Deferred(ctx.Request);   // STOP now; the relay re-runs it later
        }
        return await next(ctx, ct);
    }
}

// Stage 4 · Render — the Mapper step. Enriches ctx with the RenderedMessage, THEN continues to routing/send.
public sealed class RenderMiddleware(ITemplateRenderer renderer) : INotificationMiddleware
{
    public async Task<DeliveryReport> InvokeAsync(NotificationContext ctx, NotificationDelegate next, CancellationToken ct)
    {
        ctx.Rendered = await renderer.RenderAsync(ctx.Request.TemplateId, ctx.Request.Data, ct);
        return await next(ctx, ct);   // rendering LAST-before-send: never render something we'd have suppressed
    }
}

// DISPATCH district · the Pipeline host. Folds the ordered stages into ONE delegate; the terminal routes+sends.
public sealed class NotificationDispatcher
{
    private readonly NotificationDelegate _pipeline;

    public NotificationDispatcher(IReadOnlyList<INotificationMiddleware> stages, ChannelRouter router)
    {
        // The terminal delegate: everything upstream has run; now route to channel(s) and deliver.
        NotificationDelegate terminal = async (ctx, ct) =>
        {
            var channels = router.Route(ctx.Request, ctx.Preferences);
            foreach (var channel in channels)
                ctx.Report.Add(await channel.DeliverAsync(ctx.Rendered!, ct));
            return ctx.Report;
        };

        // Fold RIGHT-to-LEFT so stage[0] ends up OUTERMOST — it runs first and wraps all the rest.
        _pipeline = stages.Reverse().Aggregate(terminal, (next, stage) =>
            (ctx, ct) => stage.InvokeAsync(ctx, next, ct));
    }

    public Task<DeliveryReport> DispatchAsync(NotificationRequest req, CancellationToken ct) =>
        _pipeline(new NotificationContext(req), ct);
}
```

The fold is the whole trick, and it's worth staring at: `stages.Reverse().Aggregate(terminal, …)` wraps the terminal in stage *n*, wraps *that* in stage *n-1*, … so `stage[0]` (Dedupe) is the **outermost** layer and runs first. Add spam-rate-limiting? Insert one `INotificationMiddleware` in the list — the fold rebuilds the onion, and no existing stage knows a new neighbor appeared. 🧅

**Rust turns the middleware `next` continuation into a genuinely instructive ownership puzzle.** C#'s garbage collector lets closures capture `next` for free; in Rust, each stage must be able to call *the rest of the chain*, which means the continuation has to be owned/shared carefully across `async` boundaries. The idiomatic move is `Arc<[Arc<dyn Middleware>]>` plus a **recursive index** rather than a captured closure — `run(i)` invokes stage `i` and hands it a way to call `run(i+1)`:

```rust
use std::sync::Arc;

#[async_trait::async_trait]
pub trait Middleware: Send + Sync {
    // `next` is not a closure — it's an index into the shared chain, sidestepping the "capture the tail" borrow knot.
    async fn invoke(&self, ctx: &mut Context, chain: &Chain, next: usize) -> DeliveryReport;
}

pub struct Chain {
    stages: Arc<Vec<Arc<dyn Middleware>>>,
}

impl Chain {
    // Walk the chain by index. Reaching the end = the terminal (route + deliver).
    pub async fn run(&self, ctx: &mut Context, next: usize) -> DeliveryReport {
        match self.stages.get(next) {
            Some(stage) => stage.invoke(ctx, self, next + 1).await, // stage decides whether to call run(next+1)
            None => terminal_route_and_send(ctx).await,             // fell off the end → send
        }
    }
}
// A stage short-circuits simply by NOT calling `chain.run(ctx, next).await` — same semantics as the C# fold,
// but the "rest of the chain" is passed as (chain, index) instead of a captured `next` closure.
```

**Takeaway:** same Chain-of-Responsibility semantics, two grains. C# captures `next` in a closure because the GC makes lifetimes a non-issue; Rust threads the continuation as `(chain, index)` to keep ownership obvious and avoid boxing a self-referential future. When you see a framework's middleware feel effortless in one language and fiddly in another, *this* is usually why — it's the same pattern meeting a different memory model.

### Seam 3 — send with retry + provider failover, and the outbox that guarantees nothing is lost

**What you're looking at:** the *inner* half of Lens 6-C plus 6-E — the reliability backbone. The `FailoverChannel` **is** an `INotificationChannel`, so it drops into the registry transparently; inside, it tries an ordered list of providers, each guarded by a per-provider [circuit breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) and bounded [retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff). Then the accept path shows the [outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) making acceptance durable.

```csharp
// CHANNELS district · a Decorator that IS an INotificationChannel. Composition order (c-07): breaker⊃retry⊃send.
public sealed class FailoverChannel(
    Channel channel,
    IReadOnlyList<IChannelProvider> providers,          // ORDERED: [SendGrid, SES] — primary first
    IReadOnlyDictionary<string, ICircuitBreaker> breakers,
    ILogger<FailoverChannel> log) : INotificationChannel
{
    public Channel Channel => channel;

    public async Task<DeliveryOutcome> DeliverAsync(RenderedMessage msg, CancellationToken ct)
    {
        DeliveryOutcome last = new DeliveryOutcome.Failed("no providers configured", Transient: false);

        foreach (var provider in providers)             // try each vendor in priority order
        {
            var breaker = breakers[provider.Name];
            if (breaker.IsOpen)                          // this vendor is known-down: skip fast, don't wait on it
            {
                log.LogWarning("Breaker OPEN for {Provider}; failing over.", provider.Name);
                continue;
            }

            last = await SendWithRetryAsync(provider, breaker, msg, ct);
            switch (last)
            {
                case DeliveryOutcome.Sent:
                    return last;                         // 🎉 delivered — stop; the user got exactly one message
                case DeliveryOutcome.Suppressed:
                    return last;                         // policy said no — failing over won't change that
                case DeliveryOutcome.Failed:
                    continue;                            // this vendor failed — advance to the next (FAILOVER)
            }
        }

        log.LogError("All {Count} providers for {Channel} exhausted; message goes to dead-letter.",
            providers.Count, channel);
        return last;                                     // caller/outbox routes an all-failed message to retry/DLQ
    }

    private async Task<DeliveryOutcome> SendWithRetryAsync(
        IChannelProvider provider, ICircuitBreaker breaker, RenderedMessage msg, CancellationToken ct)
    {
        const int maxAttempts = 3;
        for (var attempt = 1; ; attempt++)
        {
            // SAFE to retry: msg.DedupeKey is handed to the vendor, so a duplicate send is deduped upstream.
            var outcome = await breaker.ExecuteAsync(() => provider.SendAsync(msg, ct), ct);

            // Only TRANSIENT failures are retried on the SAME provider; permanent ones fall through to failover.
            if (outcome is DeliveryOutcome.Failed { Transient: true } && attempt < maxAttempts)
            {
                var delay = TimeSpan.FromMilliseconds(200 * Math.Pow(2, attempt - 1));  // exponential backoff
                log.LogWarning("{Provider} attempt {Attempt} transient-failed; retry in {Delay}.",
                    provider.Name, attempt, delay);
                await Task.Delay(delay, ct);
                continue;
            }
            return outcome;                              // Sent / Suppressed / permanent-Failed / retries-exhausted
        }
    }
}
```

Notice the **two-level failure handling**, which is the beating heart of this case: a *transient* failure retries the **same** vendor (a blip usually clears); a *permanent* failure — or an open breaker, or exhausted retries — **fails over** to the next vendor. Retry handles "SendGrid hiccuped"; failover handles "SendGrid is having an outage." Two different problems, two different responses, cleanly separated by the `Transient` flag on the outcome.

Now the accept path — where the #1 -ility is *won or lost*:

```csharp
// TRIGGERS district · a subscriber turns a DomainEvent into a durably-accepted NotificationRequest.
public sealed class OrderShippedSubscriber(IOutbox outbox, IUnitOfWork uow) : IEventHandler<OrderShipped>
{
    public async Task HandleAsync(OrderShipped e, CancellationToken ct)
    {
        var request = new NotificationRequest(
            Recipient: e.CustomerId,
            Category: NotificationCategory.Transactional,
            TemplateId: "order-shipped",
            Data: new { e.OrderId, e.TrackingUrl },
            // Deterministic key: same event ⇒ same key ⇒ redelivery of the event can't create a second notice.
            DedupeKey: DedupeKey.From(e.CustomerId, "order-shipped", e.OrderId));

        // ATOMIC: mark the event handled AND enqueue the notification in ONE transaction. Crash-safe by construction.
        await outbox.EnqueueAsync(request, ct);
        await uow.CommitAsync(ct);        // no commit ⇒ no accept; committed ⇒ the relay WILL deliver it, eventually
    }
}

// DELIVERY district · the Relay (a Notifier). Drains accepted requests into the dispatcher, at-least-once.
public sealed class OutboxRelay(IOutbox outbox, NotificationDispatcher dispatcher, ILogger<OutboxRelay> log)
{
    public async Task PumpAsync(CancellationToken ct)
    {
        // Runs continuously (or on a timer). Each row is retried until Sent/Deferred/dead-lettered — never dropped.
        await foreach (var entry in outbox.LeasePendingAsync(batchSize: 100, ct))
        {
            var report = await dispatcher.DispatchAsync(entry.Request, ct);
            if (report.AllTerminal)                       // Sent, Skipped(dupe), or Deferred → this row is done
                await outbox.MarkDoneAsync(entry.Id, report, ct);
            else
                await outbox.ReleaseForRetryAsync(entry.Id, report, ct);  // all providers failed → back off & retry
        }
    }
}
```

Trace the reliability story end-to-end: acceptance is **durable** (outbox in the same transaction — a crash after accept loses nothing, Seam E); delivery is **idempotent** (the `DedupeKey` stops both a double-accept and a double-send); a **blip** is absorbed by retry; a **vendor outage** is absorbed by failover; and a **total wipeout** of all providers doesn't drop the message — it goes back to the outbox for later. Five independent guards, one -ility. 🛡️

The same failover loop in **Rust** is where the language's `Result` + typed errors *shine* — the transient-vs-permanent distinction that C# encodes in a bool on an outcome record becomes a matched enum, so the compiler forces you to handle every failure kind:

```rust
pub enum SendError {
    Transient(String),   // retry the same provider
    Permanent(String),   // give up on THIS provider, fail over to the next
}

// Try providers in order. Retry transient errors on the same vendor; on permanent error, move to the next.
pub async fn deliver(
    providers: &[Arc<dyn ChannelProvider>],
    breakers: &BreakerMap,
    msg: &RenderedMessage,
) -> DeliveryOutcome {
    let mut last = DeliveryOutcome::Failed { reason: "no providers".into(), transient: false };

    for provider in providers {
        let breaker = breakers.get(provider.name());
        if breaker.is_open() { continue; }               // known-down vendor: skip fast, fail over

        match send_with_retry(provider.as_ref(), breaker, msg).await {
            Ok(receipt) => return DeliveryOutcome::Sent { receipt, provider: provider.name() },
            Err(SendError::Permanent(why)) => {           // this vendor is out → advance to the next
                last = DeliveryOutcome::Failed { reason: why, transient: false };
                continue;
            }
            Err(SendError::Transient(why)) => {           // retries already exhausted inside send_with_retry
                last = DeliveryOutcome::Failed { reason: why, transient: true };
                continue;
            }
        }
    }
    last                                                 // all providers exhausted → caller re-queues via outbox
}
```

**Takeaway:** C# distinguishes retry-worthy from fail-over-worthy with a `bool Transient` on a record and an `if`; Rust lifts that distinction into the *type* (`SendError::Transient` vs `::Permanent`), so a new failure mode can't slip through unhandled — the `match` won't compile until you place it on the retry-or-failover map. Same backbone, but Rust makes "did I handle every failure kind?" a compile-time question. 🦀

---

## The trail

Read this table as *the reasoning replayed backwards* — every component points at the lens/force that summoned it.

| Component / Pattern | The lens / force that produced it | Why it's there |
| --- | --- | --- |
| **[Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) on a [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus)** + [Observer](../part-c-design-patterns/c-03-behavioral.md#observer)/[Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) | L1 "fact, not call" → L6-A; #1 -ility | Producers stay ignorant of notifications; latency/failure decoupled |
| **Event subscribers** (per event type) | L4 `Triggers` district | New trigger = new subscriber; producers untouched |
| **[Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) chain** ([Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)) | L2 policy axis → L6-D | Dedupe/prefs/quiet-hours as add/remove stages, not sender `if`s |
| **[Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router)** + **[Registry](../part-d-lingo-concepts/d-03-data-and-state.md#registry)** | L2 channel axis → L6-B | Pick channels from prefs; look up the strategy |
| **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** behind a **[Provider](../part-d-lingo-concepts/d-02-boundaries-and-access.md#provider)** port | L2 channel axis → L6-B; #2 -ility | New channel = add a class, edit nothing |
| **[FailoverChannel](../part-c-design-patterns/c-02-structural.md#decorator)** (Decorator) + [Retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) + [Circuit Breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) | L2 *provider* axis → L6-C; #1 -ility | Blip → retry same vendor; outage → fail over to next |
| **[Template](../part-d-lingo-concepts/d-04-transformation-and-flow.md#mapper) render** step (Mapper) | L2 content axis → L6-D | New notification type = new template, not new code |
| **[Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox)** + [Relay](../part-d-lingo-concepts/d-06-events-and-reactive.md#notifier) + `DedupeKey` | L3 durability → L6-E; #1 -ility | Accepted = durable; at-least-once + idempotent = "never lost, never doubled" |
| `Triggers` / `Dispatch` / `Channels` / `Delivery` **districts** | L4 slices | Change stays local; cross-talk by request + events |

**🧹 Deliberately NOT built (from Lens 7):** a full [workflow/BPM engine](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni), [event sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) of notifications, [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) read models, a preference-management bounded context, a priority/SLA scheduler, and the mirage of "exactly-once." Each is a *real* tool for a *bigger* problem than the brief describes — deferred until a force actually demands it. **A middleware chain + an outbox is not a workflow engine, and it shouldn't try to be one.**

---

## Takeaways

- 📨 **A notification service is a *reaction*, not a subroutine.** The trigger is a past-tense fact on a [Bus](../part-d-lingo-concepts/d-06-events-and-reactive.md#bus) ([Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub)); the service plays the [Observer](../part-c-design-patterns/c-03-behavioral.md#observer)/[Handler](../part-d-lingo-concepts/d-06-events-and-reactive.md#handler) role. That single decoupling is why adding notifications to a new event never touches the producer — and why a slow vendor can't wedge someone else's transaction.
- 🔌 **The signature move here is the *two-level* Strategy.** *Channel* varies for one reason (user preference) → [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Router](../part-d-lingo-concepts/d-04-transformation-and-flow.md#router); *provider within a channel* varies for a different reason (failover) → a second Strategy layer inside a [Decorator](../part-c-design-patterns/c-02-structural.md#decorator). Conflate the two axes and preferences leak vendor names; keep them orthogonal and each grows on its own.
- 🧱 **Cross-cutting policy belongs in a [middleware chain](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware), never in the senders.** Dedupe, preference-filter, quiet-hours, render — each is one stage that can short-circuit or enrich. New policy = insert a stage; the fold rebuilds the onion and nobody else notices. (In Rust the `next` continuation becomes an ownership lesson — same pattern, different grain.)
- 🛡️ **"Reliable" decomposes into five guards, and you name the guarantee you can keep.** [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox) (durable accept) + [retry](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff) (blips) + [circuit breaker](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) (fail fast) + failover (outages) + `DedupeKey` (idempotency). The honest promise is **at-least-once + idempotent dedupe** — not the myth of exactly-once.
- 🧹 **Lens 7 is where you say "no."** A linear "send-with-retry" flow is *not* a workflow engine; a delivery log is *not* event sourcing. Reach for the heavy machinery only when a real force — not a hypothetical — demands it.
- 🧭 And the mantra, one more time: **the takeaway isn't the code — it's the trail.** Every box in the design map points back at the lens that produced it. Reproduce *that* on your own problem and you won't need to memorize a single pattern.

---

[← Prev: Case: Trading Signal Engine](e-04-case-trading-signal-engine.md) · **E · Combinations → Case: Notification Service** · [Next: Anti-Patterns & Smells →](e-06-anti-patterns-and-smells.md)





