---
title: "Architectural Styles Catalog"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-02"
summary: "A reasoned catalog of twelve architectural styles — the intuition, shape, forces, and tradeoffs of each — so you recognize the arrangement a design is reaching for and know when to reach for it yourself."
---

[← Prev: From Requirements to Layers](a-01-from-requirements-to-layers.md) · **A · Layering → Architectural Styles Catalog** · [Next: The Dependency Rule & Boundaries →](a-03-the-dependency-rule-and-boundaries.md)

# 🏛️ Architectural Styles Catalog

If [a-01](a-01-from-requirements-to-layers.md) taught you to *derive* a structure, this lesson gives you the **named shapes** that structure tends to settle into. Think of styles as **city plans** 🏙️ — different ways to arrange the same floors and districts. A grid city, a radial city, a company town, a network of satellite towns: each optimizes different **forces** (commuting, growth, resilience), and each has a cost. Same with software.

> ⚠️ **A style is a starting posture, not a religion.** You don't "adopt Clean Architecture" the way you join a cult. You pick the arrangement whose optimized forces match your top -ilities ([Lens 7](../00-start-here/00-03-the-decomposition-method.md)) and you *choose* — that's what [a-04](a-04-choosing-a-style-decision-guide.md) is for. This lesson is the field guide; a-04 is the decision.

Every entry below follows the same template so you can scan it: **Intuition (via the city) · Shape (ASCII) · Use when · Avoid when · Forces it optimizes · Sketch · Tradeoff.** Let's tour the twelve. 🚌

## 🧭 A map before the territory

The twelve aren't twelve rivals on one axis — they answer different questions. Rough grouping:

- **Arranging the floors:** Layered N-Tier is the baseline. **Hexagonal, Onion, Clean** are the "dependencies point inward" family that fixes layered's classic leak.
- **Arranging the districts:** Vertical Slice organizes by feature instead of by floor.
- **Arranging the flow of data/events:** CQRS, Event Driven, Pipes and Filters.
- **Arranging for extensibility & scale (deployment shapes):** Microkernel Plugin, Microservices SOA, Space Based.
- **Arranging the presentation floor specifically:** MVC MVVM MVP.

Keep that grouping in your head; it's why some styles *combine* happily (Vertical Slice + CQRS + a hexagonal core is a common, sane stack) rather than compete.

---

## Layered N-Tier

**🏙️ Intuition:** A layer-cake high-rise. Each floor talks only to the floor directly below it — reception (UI) calls the offices (business), which call the archive (data). The original, the default, the one on every whiteboard.

**Shape:**

```text
   Presentation  ─▶  Business/Application  ─▶  Data Access  ─▶  Database
   (each layer depends downward on the next)
```

**✅ Use when:** the domain is modest, the team is small, and a clear top-to-bottom flow matches how the app actually works (classic CRUD web apps, internal tools, admin panels).

**🚫 Avoid when:** the business logic is rich and must be tested in isolation — because the naive version lets Business depend *downward* on Data Access, dragging the DB into your rules (the leak the inward-pointing family fixes). Also avoid when features cut across layers so much that "add one field" means editing all four.

**⚙️ Forces it optimizes:** familiarity, simplicity, an obvious place for everything. Onboarding is trivial.

**Sketch** (folder layout — the shape *is* the point):

```text
src/
  Web/           # Presentation: controllers, views
  Services/      # Business/Application
  DataAccess/    # Repositories, EF/sqlx
  Domain/        # entities (often anemic in this style)
```

**⚖️ Tradeoff:** cheap to start, but the downward dependency invites "domain depends on database," and organizing by *technical* layer scatters each feature across folders. It's the style you should be able to *improve into* hexagonal, not the one you defend to the death.

---

## Hexagonal Ports and Adapters

**🏙️ Intuition:** A building with **standardized doors on every wall**. Inside is your business; every door is a **port** (a shaped hole), and anything outside — a database, a web request, a test harness — plugs in via an **adapter** shaped to fit that door. The world drives your app through doors on one side (**driving/primary**) and your app drives the world through doors on the other (**driven/secondary**). 🚪

**Shape:**

```text
        driving adapters              driven adapters
        (REST, CLI, tests)            (SQL, Stripe, SMTP)
              │                              ▲
              ▼        ┌───────────┐         │
          [ port ] ──▶ │  DOMAIN   │ ──▶ [ port ]
                       │ (the hex) │
                       └───────────┘
        outside depends on inside; inside knows only ports
```

**✅ Use when:** the domain is valuable and you want it testable and infrastructure-agnostic; when you'll swap adapters (DB, message bus, vendors) or drive the same core from multiple entry points (HTTP + CLI + queue consumer).

**🚫 Avoid when:** the app is a thin CRUD shell with no real domain — the ceremony of ports buys you little over plain layered.

**⚙️ Forces it optimizes:** testability, replaceable infrastructure, symmetry (input and output are both "just adapters"). This is [a-01](a-01-from-requirements-to-layers.md)'s billing design, generalized.

**Sketch:**

```csharp
// The core defines the DRIVING port (how the world asks it to work)...
public interface IRunBillingCycle { Task<Invoice> HandleAsync(string customerId, CancellationToken ct); }

// ...and the DRIVEN ports (what it needs from the world). Both owned by the inside.
public interface IPaymentProcessor { Task<PaymentResult> ChargeAsync(Money m, string customer, CancellationToken ct); }

// A driving adapter (REST) calls in through the driving port:
[ApiController]
public sealed class BillingApi(IRunBillingCycle core) : ControllerBase
{
    [HttpPost("bill/{id}")]
    public Task<Invoice> Bill(string id, CancellationToken ct) => core.HandleAsync(id, ct);
}
// A driven adapter (Stripe) implements the driven port — infra depends on core, never the reverse.
public sealed class StripeProcessor : IPaymentProcessor { /* … */ }
```

**⚖️ Tradeoff:** more interfaces and a composition root to wire them; the indirection is pure overhead if there's no domain worth protecting. When there is, it's the highest-leverage boundary you can draw.

---

## Onion

**🏙️ Intuition:** Concentric rings, like an onion 🧅 (or a tree's growth rings). The **domain model** is the innermost ring; **domain services** wrap it; **application services** wrap those; **infrastructure and UI** are the outermost skin. The rule: **you may depend inward, never outward.** Peel from the outside; the core stays intact.

**Shape:**

```text
        ┌─────────────────────────────────────┐
        │  Infrastructure / UI  (outer skin)   │
        │   ┌───────────────────────────────┐  │
        │   │  Application Services          │  │
        │   │   ┌───────────────────────┐    │  │
        │   │   │  Domain Services       │    │  │
        │   │   │   ┌───────────────┐    │    │  │
        │   │   │   │ Domain Model  │◀── everything points inward
        │   │   │   └───────────────┘    │    │  │
        │   │   └───────────────────────┘    │  │
        │   └───────────────────────────────┘  │
        └─────────────────────────────────────┘
```

**✅ Use when:** you want hexagonal's inward-dependency guarantee but prefer to think in **concentric domain-centric rings** rather than doors; strong fit for rich DDD domains.

**🚫 Avoid when:** tiny apps (over-structured), or when the team hasn't internalized that *interfaces live in the inner rings* — otherwise you get onion-shaped folders with outward-pointing arrows (fake onion, real tears 😢).

**⚙️ Forces it optimizes:** domain purity, long-term evolvability, keeping frameworks at arm's length.

**Sketch** (project references encode the rings — inner projects reference *nothing outward*):

```text
Domain/           # innermost: entities, value objects, domain interfaces (ports)
DomainServices/   # references Domain
Application/       # references Domain, DomainServices
Infrastructure/    # references inward only; implements the interfaces
Web/               # composition root: references all, wires DI
```

**⚖️ Tradeoff:** essentially hexagonal with a different mental picture; the ring metaphor is intuitive but less explicit than hexagonal about the *symmetry* of input vs output adapters.

---

## Clean

**🏙️ Intuition:** Onion, but with the **use cases promoted to first-class citizens** and the dependency direction given a capital-letter *name*: **The Dependency Rule** — *source code dependencies point only inward, toward higher-level policy.* Robert Martin's synthesis of Hexagonal + Onion + a few PoEAA ideas. The concentric rings become **Entities → Use Cases → Interface Adapters → Frameworks & Drivers.**

**Shape:**

```text
   Frameworks & Drivers  (web, db, devices)         outermost, most volatile
     └▶ Interface Adapters  (controllers, presenters, gateways)
          └▶ Use Cases  (application-specific business rules)
               └▶ Entities  (enterprise-wide business rules)   innermost, most stable
   Rule: nothing in an inner circle knows ANYTHING about an outer circle.
```

**✅ Use when:** larger systems where making **use cases** explicit and screaming aids comprehension; when you want a well-known, teachable vocabulary the whole team can point at.

**🚫 Avoid when:** small services where the four rings + DTO-mapping at every boundary become bureaucratic; the boundary-crossing data-copying can feel like a tax if the app is thin.

**⚙️ Forces it optimizes:** independence from frameworks, UI, and DB; testability of use cases; explicitness of application behavior.

**Sketch** (a use case = an input port + an interactor + an output port):

```csharp
// Use Cases ring — application-specific policy, framework-free.
public interface IPlaceOrderInput  { Task ExecuteAsync(PlaceOrderRequest req); }   // input port
public interface IPlaceOrderOutput { void Present(PlaceOrderResponse res); }        // output port

public sealed class PlaceOrderInteractor(IOrderRepository orders, IPlaceOrderOutput output) : IPlaceOrderInput
{
    public async Task ExecuteAsync(PlaceOrderRequest req)
    {
        var order = Order.Place(req.CustomerId, req.Lines);  // Entities ring does the rules
        await orders.SaveAsync(order);
        output.Present(new PlaceOrderResponse(order.Id));     // hand result to the outer ring via a port
    }
}
```

**⚖️ Tradeoff:** the most prescriptive of the inward family — great shared vocabulary and testability, but the input/output-port + presenter ceremony is real; use it where the explicit use-case boundary earns its keep.

> 🧅➡️🚪➡️✨ **The inward-pointing family, unified.** Hexagonal, Onion, and Clean are **three dialects of one sentence**: *source-code dependencies point inward toward stable policy; the domain owns the interfaces; infrastructure implements them.* Hexagonal emphasizes **symmetric ports & adapters** (driving vs driven). Onion emphasizes **concentric domain-centric rings**. Clean **names the Dependency Rule** and **promotes use cases** to their own ring. Learn the one sentence and you know all three — the differences are emphasis and vocabulary, not mechanism. The mechanism itself is [a-03](a-03-the-dependency-rule-and-boundaries.md).

---

## Vertical Slice

**🏙️ Intuition:** Organize the city by **district, not by floor.** Instead of "all the reception desks on one floor, all the archives on another," you put *everything about Checkout* — its controller, its handler, its validation, its data access — **together**, in one `Checkout/` neighborhood. A change to a feature stays in its neighborhood.

**Shape:**

```text
   Feature: PlaceOrder        Feature: CancelOrder      Feature: ViewInvoice
   ┌───────────────────┐      ┌───────────────────┐     ┌───────────────────┐
   │ endpoint          │      │ endpoint          │     │ endpoint          │
   │ handler + logic   │      │ handler + logic   │     │ query             │
   │ validation        │      │ validation        │     │ mapping           │
   │ data access       │      │ data access       │     │ data access       │
   └───────────────────┘      └───────────────────┘     └───────────────────┘
   (each slice is thin end-to-end; slices are independent)
```

**✅ Use when:** feature teams own features end-to-end; when [horizontal layering](#layered-n-tier) has smeared each feature across `Controllers/`, `Services/`, `Repositories/` and nobody can find "the checkout code." Pairs beautifully with [CQRS](#cqrs).

**🚫 Avoid when:** heavy shared domain logic would get duplicated across slices — you still need a shared kernel; slices aren't an excuse to copy-paste business rules.

**⚙️ Forces it optimizes:** high cohesion per feature, low coupling between features, "screaming architecture" (the folders shout the domain), parallel team velocity.

**Sketch** (the tree is the architecture):

```text
Features/
  PlaceOrder/
    PlaceOrderEndpoint.cs
    PlaceOrderHandler.cs      # request → validation → domain → persistence, all here
    PlaceOrderValidator.cs
  CancelOrder/
    CancelOrderEndpoint.cs
    CancelOrderHandler.cs
Shared/
  Domain/                     # the shared kernel — invariants that must NOT be duplicated
```

**⚖️ Tradeoff:** minimizes cross-feature coupling and maximizes findability, but pushes you to consciously manage the *shared kernel* so cross-cutting rules don't fragment. It's an orthogonal axis to the inward family — you can (and often should) run vertical slices *over* a hexagonal core. (This is [Lens 4](../00-start-here/00-03-the-decomposition-method.md), made into a whole style.)

---

## CQRS

**🏙️ Intuition:** Separate roads for trucks and for commuters. **Command** traffic (writes that change state) and **Query** traffic (reads that answer questions) have different needs — so give them **different models and even different stores**. Command Query Responsibility Segregation: one side mutates, the other reports, and they stop fighting over one shared model.

**Shape:**

```text
   Commands ─▶ Command Handlers ─▶ Write Model ─▶ Write DB
                                        │ (events / projections)
                                        ▼
   Queries  ─▶ Query Handlers  ─▶ Read Model  ◀─ Read DB (denormalized)
```

**✅ Use when:** reads and writes have very different shapes or scale (e.g. a write model with rich invariants, but reads that need fast denormalized views); when read load dwarfs write load; often alongside [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) or [Event Driven](#event-driven).

**🚫 Avoid when:** a simple CRUD app — splitting the model doubles the code and adds eventual-consistency headaches you don't need. CQRS on a to-do list is a party trick, not architecture. 🎩

**⚙️ Forces it optimizes:** independent scaling and optimization of reads vs writes, simpler models on each side, clear separation of "change" from "report."

**Sketch:**

```csharp
// Write side: a Command carries intent; its handler enforces invariants on the write model.
public sealed record PlaceOrder(string CustomerId, IReadOnlyList<Line> Lines);
public sealed class PlaceOrderHandler(IOrderWriteStore store)
{
    public Task Handle(PlaceOrder cmd) => store.AppendAsync(Order.Place(cmd.CustomerId, cmd.Lines));
}

// Read side: a Query returns a purpose-built DTO from a denormalized read model. No domain rules.
public sealed record GetOrderSummary(string OrderId);
public sealed class GetOrderSummaryHandler(IOrderReadStore reads)
{
    public Task<OrderSummaryDto> Handle(GetOrderSummary q) => reads.SummaryAsync(q.OrderId);
}
```

**⚖️ Tradeoff:** big win for asymmetric read/write demands; big cost in duplicated models and (if stores differ) eventual consistency. See the pattern-level treatment in [c-06 #cqrs](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs).

---

## Event Driven

**🏙️ Intuition:** A city that runs on **announcements**, not phone calls. A component shouts "Order Placed! 📣" into the square and *doesn't care who listens*; interested parties (shipping, email, analytics) react on their own. Producers and consumers are decoupled in *time* and *identity*.

**Shape:**

```text
   Producer ──▶ [ Event Bus / Broker ] ──▶ Consumer A (ship)
                        │               └─▶ Consumer B (email)
                        └────────────────▶ Consumer C (analytics)
   producer knows the event, not the consumers
```

**✅ Use when:** many independent reactions to the same occurrence; loose coupling between subsystems; spiky workloads you want to buffer; integrating services that shouldn't call each other synchronously.

**🚫 Avoid when:** you need a simple, immediate, strongly-consistent answer — event flows make control flow *implicit* and debugging a "why didn't X happen?" becomes archaeology. 🏺 Don't reach for a broker to add two numbers.

**⚙️ Forces it optimizes:** decoupling, extensibility (add a consumer without touching producers), resilience via buffering, independent scaling of consumers.

**Sketch:**

```csharp
// Producer emits a fact; it names the event, never the reactors.
public sealed record OrderPlaced(string OrderId, string CustomerId, DateTimeOffset At);

await bus.PublishAsync(new OrderPlaced(order.Id, order.CustomerId, DateTimeOffset.UtcNow));

// Each consumer subscribes independently — add/remove reactors without touching the producer.
public sealed class SendConfirmationOnOrderPlaced : IHandle<OrderPlaced>
{
    public Task HandleAsync(OrderPlaced e, CancellationToken ct) => mailer.ConfirmAsync(e.CustomerId, ct);
}
```

**⚖️ Tradeoff:** superb decoupling and extensibility, but implicit flow, eventual consistency, and the need for idempotent consumers + a strategy for lost/duplicated messages. Underlying patterns: [Pub/Sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub), [Message Bus](../part-c-design-patterns/c-06-messaging-and-concurrency.md#message-bus), [Outbox](../part-c-design-patterns/c-06-messaging-and-concurrency.md#outbox).

---

## Pipes and Filters

**🏙️ Intuition:** An **assembly line.** 🏭 Raw material enters, passes through a sequence of independent stations (**filters**), each doing one transformation and handing the result down the **pipe** to the next. Each station is ignorant of the others — it just consumes input and produces output.

**Shape:**

```text
   source ─▶ [ parse ] ─▶ [ validate ] ─▶ [ enrich ] ─▶ [ format ] ─▶ sink
              filter        filter          filter        filter
   data flows one way; each filter is independent and reorderable-ish
```

**✅ Use when:** the work is a **transformation of data through stages** — ETL, log/stream processing, compilers, request/response middleware, market-data ingestion; when you want to add, remove, or reorder steps cheaply.

**🚫 Avoid when:** stages need rich shared state or lots of back-and-forth — forcing bidirectional/branching logic into a linear pipe is painful. Also poor fit when latency of a long chain matters more than modularity.

**⚙️ Forces it optimizes:** composability, single-responsibility per stage, testability of each filter in isolation, easy reconfiguration of the sequence.

**Sketch** (Rust — a filter is a function-shaped stage; the pipe is composition):

```rust
// Each filter: one transformation, input → output. Filters don't know their neighbors.
trait Filter<I, O> { fn apply(&self, input: I) -> anyhow::Result<O>; }

struct Parse; struct Validate; struct Enrich;
impl Filter<RawBar, ParsedBar> for Parse    { fn apply(&self, r: RawBar)    -> anyhow::Result<ParsedBar>    { /* … */ } }
impl Filter<ParsedBar, ParsedBar> for Validate { fn apply(&self, b: ParsedBar) -> anyhow::Result<ParsedBar> { /* … */ } }
impl Filter<ParsedBar, EnrichedBar> for Enrich { fn apply(&self, b: ParsedBar) -> anyhow::Result<EnrichedBar> { /* … */ } }

// The pipe just threads the stages — reorder/insert stages without touching the filters.
fn ingest(raw: RawBar) -> anyhow::Result<EnrichedBar> {
    let parsed    = Parse.apply(raw)?;
    let validated = Validate.apply(parsed)?;
    Enrich.apply(validated)
}
```

**⚖️ Tradeoff:** wonderfully modular and testable per stage, but linear flow struggles with branching/shared state, and each pipe hop has a cost. The role name for the whole thing is a [Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline); its guts are often [Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility). A full worked pipeline is [e-03](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Microkernel Plugin

**🏙️ Intuition:** A **game console** 🎮 (or an IDE, or a browser). A small, stable **core** provides the essentials and a set of extension points; everything interesting arrives as **plug-ins** that snap into those points. The core knows *nothing* about specific plug-ins — only the contract.

**Shape:**

```text
                 ┌──────── plug-in A (CSV importer) ───────┐
   ┌──────────┐  │                                          │
   │  CORE    │◀─┤ plug-in B (PDF exporter)                 │
   │ (kernel) │◀─┤ plug-in C (tax rules for region X)       │
   └──────────┘  └──────── all implement the plug-in port ─┘
   core defines extension points; plug-ins provide behavior
```

**✅ Use when:** the product's value is **extensibility** — third parties or separate teams add capabilities without modifying (or redeploying) the core; when you must support many variants of one behavior (importers, payment methods, tax jurisdictions, rules).

**🚫 Avoid when:** you don't actually need runtime/independent extensibility — a plug-in system to hold two hard-coded options is elaborate cosplay for an `if`. 🎭

**⚙️ Forces it optimizes:** extensibility without core changes, isolation of volatile features, independent evolution of plug-ins.

**Sketch:**

```csharp
// The kernel defines the extension point; it discovers plug-ins, it does not know them by name.
public interface IReportExporter { string Format { get; } byte[] Export(Report r); }

public sealed class ReportKernel(IEnumerable<IReportExporter> plugins)
{
    private readonly Dictionary<string, IReportExporter> _byFormat =
        plugins.ToDictionary(p => p.Format, StringComparer.OrdinalIgnoreCase);

    public byte[] Export(Report r, string format) =>
        _byFormat.TryGetValue(format, out var p) ? p.Export(r)
                                                 : throw new NotSupportedException(format);
}
// A plug-in — ship a new exporter by dropping in a new class; the kernel never changes.
public sealed class CsvExporter : IReportExporter { public string Format => "csv"; public byte[] Export(Report r) => /* … */; }
```

**⚖️ Tradeoff:** superb for extensibility and isolating variation, but the plug-in contract becomes a hard-to-change API, and versioning/loading/sandboxing plug-ins adds real complexity. The core is often called a [Kernel](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#kernel).

---

## Microservices SOA

**🏙️ Intuition:** Not one big building — a cluster of **satellite towns**, each self-governing, each with its **own database**, connected by roads (the network). Each service owns one capability end-to-end and is **independently deployable**. Service-Oriented Architecture is the older, coarser cousin (often with a shared enterprise bus); microservices are its finer-grained, decentralized descendant.

**Shape:**

```text
   [ Orders svc ]───┐        each service:
        │ db        │          • owns its data (no shared DB!)
   [ Billing svc ]──┼─ API ─▶  • deploys independently
        │ db        │          • communicates over the network (REST/gRPC/events)
   [ Shipping svc ]─┘
```

**✅ Use when:** large orgs needing **independent deployability** and **team autonomy** at scale; parts with genuinely different scaling/availability needs; polyglot requirements. The service boundary should match a **bounded context** — a slice ([Lens 4](../00-start-here/00-03-the-decomposition-method.md)), promoted to a deployment unit.

**🚫 Avoid when:** you're not forced to. **This is the most cargo-culted style in the industry** 🐄✝️ — teams adopt it for résumés and end up with a *distributed monolith*: all the network latency and partial-failure pain, none of the independence, because the services are chatty and co-deployed anyway. Start with a **modular monolith** and extract services only when a real, measured pressure (scaling, team boundaries, deploy cadence) demands it. See the full warning in [a-04](a-04-choosing-a-style-decision-guide.md).

**⚙️ Forces it optimizes:** independent deployment, fault isolation, team autonomy, heterogeneous scaling and tech choices.

**Sketch** (the "architecture" is the boundaries + ownership, not code):

```text
orders-service/     (repo, pipeline, DB)  ── REST/gRPC ──┐
billing-service/    (repo, pipeline, DB)  ── events ─────┼─▶  each independently deployable
shipping-service/   (repo, pipeline, DB)  ── events ─────┘
# GOLDEN RULE: no service reaches into another's database. Ever. Cross via API/events only.
```

**⚖️ Tradeoff:** real autonomy and scale, paid for with distributed-systems tax: network failures, [circuit breakers](../part-c-design-patterns/c-07-resilience-and-integration.md#circuit-breaker) and [retries](../part-c-design-patterns/c-07-resilience-and-integration.md#retry-and-backoff), eventual consistency, observability overhead, and [Conway's Law](a-04-choosing-a-style-decision-guide.md) biting hard. Powerful when you need it; a millstone when you don't.

---

## MVC MVVM MVP

**🏙️ Intuition:** These aren't whole-system plans — they're **furniture arrangements for the reception floor** (Presentation). All three separate *what's shown* from *the data* from *the glue*, differing in **who holds the glue** and **how the view learns about changes**.

**Shape:**

```text
   MVC : Controller ─▶ Model ─▶ View            (controller handles input, view reads model)
   MVP : View ⇄ Presenter ─▶ Model              (presenter holds ALL view logic; view is dumb)
   MVVM: View ⇄(binding)⇄ ViewModel ─▶ Model    (two-way data binding; VM exposes bindable state)
```

**✅ Use when:** any non-trivial UI. **MVC** for server-rendered web (ASP.NET MVC, Rails). **MVP** for classic desktop where the view is a passive interface (great testability). **MVVM** where a binding framework exists (WPF, Android, SwiftUI-ish) so the view *observes* a view-model.

**🚫 Avoid when:** trivial UIs where the separation is pure ceremony — a single static page doesn't need a ViewModel.

**⚙️ Forces it optimizes:** separation of presentation concerns, testable UI logic (especially MVP/MVVM), and keeping business rules *out* of views.

**Sketch** (MVVM — the ViewModel exposes bindable state; the View binds, holds no logic):

```csharp
// ViewModel: presentation state + commands, unit-testable with no UI present.
public sealed class InvoiceViewModel(IRunBillingCycle billing) : INotifyPropertyChanged
{
    private string _total = "";
    public string Total { get => _total; private set { _total = value; OnChanged(); } }

    public async Task BillAsync(string customerId)
    {
        var invoice = await billing.HandleAsync(customerId, default);
        Total = invoice.Total.Amount.ToString("C");   // the View is bound to Total and just re-renders
    }
    public event PropertyChangedEventHandler? PropertyChanged;
    private void OnChanged([CallerMemberName] string? n = null) => PropertyChanged?.Invoke(this, new(n));
}
```

**⚖️ Tradeoff:** each keeps views thin and logic testable; they live *inside* your Presentation layer, so they compose with any of the whole-system styles above — pick the flavor that matches your UI framework, not your architecture religion. Role details in [Part D · Controller](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#controller).

---

## Space Based

**🏙️ Intuition:** Skip the central archive entirely. Give every worker a **shared, in-memory whiteboard** (a distributed data grid, the "tuple space") and replicate it across nodes. When you need to scale, add more identical **processing units** that all read/write the same in-memory space; a background service trickles changes to the real database *out of the hot path*. Named after the "tuple space" idea. 🛰️

**Shape:**

```text
   ┌ Processing Unit ┐  ┌ Processing Unit ┐  ┌ Processing Unit ┐
   │  app + in-mem   │  │  app + in-mem   │  │  app + in-mem   │   ← add units to scale
   │  data grid      │◀▶│  data grid      │◀▶│  data grid      │   (grid replicates)
   └────────┬────────┘  └────────┬────────┘  └────────┬────────┘
            └───────────── async writer ──────────────┘ ─▶ Database (off the hot path)
```

**✅ Use when:** **extreme, spiky throughput with low latency** where a central database is the bottleneck — high-volume trading, ticketing, ad bidding, flash sales. You scale by adding stateless-ish units over a shared grid, dodging DB contention.

**🚫 Avoid when:** normal load — this is a heavy, specialized hammer. Most apps will never outgrow a well-indexed database + cache, and the grid's consistency/eviction model is a serious commitment.

**⚙️ Forces it optimizes:** elastic horizontal scalability, very low read/write latency, resilience to database throughput limits.

**Sketch** (conceptual — the app reads/writes the grid, not the DB, on the hot path):

```text
Processing Unit:
  ├─ business logic  ── reads/writes ──▶  In-Memory Data Grid  (the "space")
  └─ (never touches the DB directly on the request path)
Async Data Writer:   drains grid changes ──▶  Database   (durability, off the critical path)
Deployment: N identical units behind a router; scale = add units.
```

**⚖️ Tradeoff:** phenomenal scale and latency, paid for with in-memory-consistency complexity, data-loss-window risk, and heavy infra (data-grid product, careful partitioning). A precision tool for a specific throughput problem — reach for it only when the DB truly *is* the wall.

---

## 🧵 How they relate (so you don't see twelve rivals)

- **Layered → Hexagonal/Onion/Clean**: the inward family is *layered done right* — same floors, but the Dependency Rule ([a-03](a-03-the-dependency-rule-and-boundaries.md)) forbids the downward leak. Learn [that one sentence](#clean) and you have three styles.
- **Vertical Slice is orthogonal**: it re-cuts the same code by *feature* instead of *floor* — you can run slices over a hexagonal core.
- **CQRS / Event Driven / Pipes and Filters** shape the *flow* of data & events; they layer *on top of* a structural style, they don't replace it.
- **Microkernel / Microservices / Space Based** are mostly about *deployment & extensibility/scale* — pick them for operational forces, not for code tidiness.
- **MVC/MVVM/MVP** only arrange the *Presentation* floor — they compose with everything else.

That's the whole zoo. 🦓 The real skill isn't memorizing them — it's mapping your **forces** to the right one, refusing the fashionable-but-wrong one, and combining them sanely. That decision is the next lesson.

## 🎁 Takeaways

- A **style is a posture** that optimizes some forces at some cost — match it to your top -ilities, don't adopt it as dogma.
- **Hexagonal, Onion, Clean** are one idea in three dialects: *dependencies point inward; the domain owns the interfaces.*
- **Vertical Slice** re-cuts by feature (orthogonal to floors); **CQRS/Event/Pipes** shape flow; **Microkernel/Microservices/Space-Based** are extensibility/scale/deployment shapes; **MVC/MVVM/MVP** arrange only Presentation.
- Styles **combine** far more than they compete — the common sane stack is *vertical slices over a hexagonal core, some CQRS where reads/writes diverge, events between contexts.*
- **Microservices is the most cargo-culted style** — default to a modular monolith and extract only under real pressure.

Now that you can name the shapes, let's make the rule that separates *real* layering from folder-cosplay concrete: the Dependency Rule. 🧭

---

[← Prev: From Requirements to Layers](a-01-from-requirements-to-layers.md) · **A · Layering → Architectural Styles Catalog** · [Next: The Dependency Rule & Boundaries →](a-03-the-dependency-rule-and-boundaries.md)
