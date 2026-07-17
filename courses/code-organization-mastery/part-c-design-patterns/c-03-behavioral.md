---
title: "Behavioral Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-03"
summary: "The twelve GoF behavioral patterns — the tactics of interaction. How objects delegate, react, traverse, and swap behavior, with the Strategy/State and Template-Method/Strategy distinctions made explicit."
---

[← Prev: Structural Patterns](c-02-structural.md) · **C · Design Patterns → Behavioral Patterns** · [Next: DDD Tactical Patterns →](c-04-ddd-tactical-patterns.md)

# 🎭 Behavioral Patterns

If [creational patterns](c-01-creational.md) are about *making* objects and [structural patterns](c-02-structural.md) are about *arranging* them, **behavioral patterns are about the choreography** 💃 — how the residents of the [software city](../00-start-here/00-02-the-big-picture-map.md) *talk, delegate, hand off work, and react to each other*. They're the [tactics](../00-start-here/00-02-the-big-picture-map.md) you reach for when the thing that varies is **behavior** — *who does what, in what order, and when* — rather than shape.

That makes this file the natural home for the single most-used pattern in all of software: **[Strategy](#strategy)**, the go-to answer to [Lens 2](../00-start-here/00-03-the-decomposition-method.md)'s "this algorithm varies." Most of the twelve are answers [Lens 6](../00-start-here/00-03-the-decomposition-method.md) reaches for once Lens 2 has found a *behavioral* seam. (The canonical GoF catalog with extra diagrams lives at [refactoring.guru](https://refactoring.guru/design-patterns); here we focus on *when* and *why*, with traceable code.)

It's the biggest catalog in Part C, so every entry is kept tight — a coherent, traceable snippet, not a treatise. Skim the chooser first, then dive into the one you need.

## 🧭 How to choose among these

Start from the **force** (what varies), not the pattern name — that's the whole [7-Lens](../00-start-here/00-03-the-decomposition-method.md) discipline.

| Pattern | Absorbs (the force) | Reach for it when… |
| --- | --- | --- |
| [Strategy](#strategy) | *which* algorithm/policy | behavior varies and **the client** picks it 🏆 |
| [State](#state) | *which* lifecycle mode | behavior depends on a mode that **transitions itself** |
| [Template Method](#template-method) | *which* steps of a fixed skeleton | the outline is fixed; a few steps vary (via inheritance) |
| [Chain of Responsibility](#chain-of-responsibility) | *who* handles this request | a request flows through **ordered handlers** (Pipeline guts) |
| [Command](#command) | turning a request **into a value** | you must queue, log, undo, or replay operations |
| [Iterator](#iterator) | *how* to traverse | walk a collection without exposing its guts |
| [Visitor](#visitor) | adding **operations** to a structure | you add ops often over a *stable* set of types |
| [Interpreter](#interpreter) | evaluating a **little language** | a small, stable grammar recurs |
| [Mediator](#mediator) | *who* coordinates whom | many objects' N×N chatter needs a hub |
| [Observer](#observer) | one change, **many reactions** | dependents must react when a subject changes |
| [Memento](#memento) | capture / restore state | you need undo/snapshots without breaking encapsulation |
| [Null Object](#null-object) | the **absence** of a collaborator | you'd otherwise sprinkle `null` checks everywhere |

Grouped by intent: **vary behavior** (Strategy · State · Template Method) · **route a request** (Chain of Responsibility · Command) · **traverse or operate on a structure** (Iterator · Visitor · Interpreter) · **coordinate & notify** (Mediator · Observer) · **snapshot** (Memento) · **absent collaborator** (Null Object).

---

## Chain of Responsibility

**🎯 TL;DR:** A request is passed down a line of handlers until one of them claims it — like an expense report climbing the org chart until someone has the authority to sign it. 🧾⬆️

**✅ Use when** more than one object *might* handle a request and you don't want the sender coupled to the receiver; **🚫 not when** exactly one handler is always right (just call it) or the chain order becomes a fragile guessing game.

**🧩 Structure:** each handler holds a reference to the *next*; it either handles the request or delegates onward. The sender knows only the head of the chain.

Here's an approval chain — each approver signs up to its limit, otherwise passes the request up:

```csharp
// Each handler decides: handle it, or pass to the next link. The sender knows only the head.
public abstract class Approver(Approver? next)
{
    protected readonly Approver? Next = next;
    public abstract void Approve(Expense expense);
}

public sealed class TeamLead(Approver? next) : Approver(next)
{
    public override void Approve(Expense e)
    {
        if (e.Amount <= 1_000m) Console.WriteLine($"TeamLead approved {e.Amount:C}");
        else Next?.Approve(e);                 // not my call — pass it up the chain
    }
}

public sealed class Director(Approver? next) : Approver(next)
{
    public override void Approve(Expense e)
    {
        if (e.Amount <= 25_000m) Console.WriteLine($"Director approved {e.Amount:C}");
        else Next?.Approve(e);
    }
}

// Build the chain head → … → tail, then just ask the head.
var chain = new TeamLead(new Director(next: null));
chain.Approve(new Expense(500m));      // handled by TeamLead
chain.Approve(new Expense(9_000m));    // bubbled up to Director
```

**Takeaway:** the sender is fully decoupled from *which* handler acts. Note the key difference from a plain [Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline): a Pipeline runs *every* stage; a Chain *stops* the moment a handler claims the request (or falls off the end).

**🧬 Related:** this is the literal guts of a **[Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline)** and the mechanism behind **[Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware)** / **[Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor)** stacks and the [Pipes & Filters](../part-a-layering/a-02-architectural-styles-catalog.md#pipes-and-filters) style. The request itself is often a [Command](#command).

**⚠️ Pitfalls:** a request that falls off the end **unhandled** (silent drop — always cap the chain with a default handler); brittle, order-dependent chains.

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). In the wild: ASP.NET Core middleware and Servlet `FilterChain` are Chain of Responsibility.

**🔗 Cross-refs:** serves [Lens 2 & 6](../00-start-here/00-03-the-decomposition-method.md); see the full worked [pipeline case (e-03)](../part-e-combinations/e-03-case-market-data-ingestion-pipeline.md).

---

## Command

**🎯 TL;DR:** Wrap "do this" in an object, so a request becomes a **value** you can store, queue, log, undo, or replay — the difference between shouting an order and writing it on a ticket. 🎫

**✅ Use when** operations must be treated as first-class things — undo/redo, queued jobs, macro recording, transactional replay; **🚫 not when** a direct method call would do (a Command that just forwards one call is ceremony).

**🧩 Structure:** a `Command` binds a *receiver* plus the arguments needed to `Execute` (and, for undo, to reverse) the action. An *invoker* triggers commands and can keep a history.

```csharp
public interface ICommand
{
    void Execute();
    void Undo();
}

// The command binds a receiver + the data needed to (re)run and reverse the action.
public sealed class AppendTextCommand(Document doc, string text) : ICommand
{
    public void Execute() => doc.Append(text);
    public void Undo()    => doc.RemoveLast(text.Length);
}

// The invoker treats commands as first-class values: run them, remember them, undo them.
public sealed class Editor
{
    private readonly Stack<ICommand> _history = new();
    public void Run(ICommand cmd) { cmd.Execute(); _history.Push(cmd); }
    public void Undo() { if (_history.TryPop(out var cmd)) cmd.Undo(); }
}
```

In Rust a command is often just an **enum of variants** (or a boxed closure `Box<dyn FnMut()>`) — the "object" ceremony melts away while the idea survives:

```rust
enum Command { Append(String), Delete(usize) }

impl Command {
    fn apply(&self, doc: &mut String) {
        match self {
            Command::Append(s) => doc.push_str(s),
            Command::Delete(n) => { let keep = doc.len().saturating_sub(*n); doc.truncate(keep); }
        }
    }
}
```

**Takeaway:** once a request is a value, *everything* becomes possible — history, queues, retries, audit logs.

**🧬 Related:** pairs with **[Memento](#memento)** (Command undoes the *action*; Memento restores the *state*); a command queue is dispatched by a **[Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher)**; a command reduced against state is a **[Reducer](../part-d-lingo-concepts/d-04-transformation-and-flow.md#reducer)**; [MediatR](https://github.com/jbogard/MediatR) routes command objects through a [Mediator](#mediator).

**⚠️ Pitfalls:** Command objects that *own* business logic they should delegate to a receiver (turns the command into a god-object).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher).

---

## Interpreter

**🎯 TL;DR:** Give a tiny language its own grammar-as-objects, where each rule knows how to evaluate itself — a mini-language that runs *itself*. 🗣️

**✅ Use when** a small, *stable* grammar recurs (rule expressions, feature flags, simple query filters); **🚫 not when** the grammar is real or growing — reach for a parser generator (ANTLR) or an expression library, because hand-rolled interpreters explode with every new rule.

**🧩 Structure:** each grammar rule is a class implementing `Interpret(context)`; composites (`And`, `Or`) hold sub-expressions. The whole sentence is an **AST** (an abstract syntax tree) that evaluates itself.

```csharp
public interface IExpression { bool Interpret(IReadOnlyDictionary<string, bool> ctx); }

public sealed class Var(string name) : IExpression
{
    public bool Interpret(IReadOnlyDictionary<string, bool> ctx) => ctx[name];
}
public sealed class And(IExpression left, IExpression right) : IExpression
{
    public bool Interpret(IReadOnlyDictionary<string, bool> ctx) => left.Interpret(ctx) && right.Interpret(ctx);
}
public sealed class Or(IExpression left, IExpression right) : IExpression
{
    public bool Interpret(IReadOnlyDictionary<string, bool> ctx) => left.Interpret(ctx) || right.Interpret(ctx);
}

// Sentence: "premium AND (us OR eu)" — built as a tree, then evaluated against a context.
IExpression rule = new And(new Var("premium"), new Or(new Var("us"), new Var("eu")));
bool eligible = rule.Interpret(new Dictionary<string, bool> { ["premium"] = true, ["us"] = false, ["eu"] = true });
// eligible == true
```

**Takeaway:** one class per grammar rule, and the tree interprets itself — elegant for *tiny* stable languages, a tar pit for anything bigger.

**🧬 Related:** the AST *is* a [Composite](c-02-structural.md#composite) tree; **[Visitor](#visitor)** is the usual alternative for adding operations (like pretty-printing or optimizing) over that same tree without bloating each node.

**⚠️ Pitfalls:** hand-rolling an interpreter for a grammar better served by a real parser — the classic "we accidentally built a programming language" project.

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Interpreter module).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Visitor](#visitor) and [Composite](c-02-structural.md#composite).

---

## Iterator

**🎯 TL;DR:** Walk a collection's elements one at a time **without knowing how it's stored** — a list, a tree, or an infinite sequence all traverse the same way. 🚶

**✅ Use when** you need uniform traversal across different collection shapes, or lazy/infinite sequences; **🚫 not when** a plain indexed loop over an array is clearer (don't manufacture an iterator for a two-element list).

**🧩 Structure:** an iterator exposes "give me the next element, or tell me you're done." Both C# and Rust baked this pattern *into the language* — proof of how fundamental it is. In Rust, implement one method (`next`) and you inherit `map`/`filter`/`take`/`collect`/`for`:

```rust
// Implement `next` and you get the entire iterator toolbox — map, filter, take, collect — for free.
struct Fib { a: u64, b: u64 }

impl Iterator for Fib {
    type Item = u64;
    fn next(&mut self) -> Option<u64> {
        let current = self.a;
        self.a = self.b;
        self.b = current + self.b;
        Some(current)                    // infinite iterator; callers bound it with .take(n)
    }
}

let first_ten: Vec<u64> = Fib { a: 0, b: 1 }.take(10).collect();
```

The C# equivalent uses `yield return` — the compiler generates the `IEnumerator` state machine for you:

```csharp
public static IEnumerable<long> Fibonacci()
{
    long a = 0, b = 1;
    while (true) { yield return a; (a, b) = (b, a + b); }   // compiler builds the iterator
}
var firstTen = Fibonacci().Take(10).ToList();
```

**Takeaway:** the caller traverses without ever touching the backing store. You already use this pattern every time you write `foreach` / `for … in` — it's Iterator all the way down.

**🧬 Related:** traverses [Composite](c-02-structural.md#composite) trees; [Visitor](#visitor) is what you use when you also need to *do different things* to each element as you traverse.

**⚠️ Pitfalls:** exposing internal structure through the iterator; **mutating a collection mid-iteration** (invalidates the iterator — a classic bug).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). Language-level: .NET LINQ / `IEnumerable`, Rust's `std::iter`.

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Composite](c-02-structural.md#composite) and [Visitor](#visitor).

---

## Mediator

**🎯 TL;DR:** Instead of every object wiring itself to every other, they all talk through a central hub — like an **air-traffic controller** so planes never negotiate directly with each other. 🛫🗼

**✅ Use when** a knot of objects communicate in complex N×N ways you want to centralize and tame; **🚫 not when** the coordination is trivial (two objects talking directly is fine — a mediator is overkill).

**🧩 Structure:** colleagues hold a reference to the *mediator*, not to each other; the mediator encapsulates all the interaction rules.

```csharp
public interface IChatRoom { void Join(Participant p); void Send(string from, string message); }

public sealed class Participant(string name)
{
    public string Name => name;
    private IChatRoom _room = default!;
    public void EnterRoom(IChatRoom room) => _room = room;
    public void Say(string msg) => _room.Send(Name, msg);              // talk to the hub, not to peers
    public void Receive(string from, string msg) => Console.WriteLine($"[{Name}] {from}: {msg}");
}

// The mediator centralizes the N-to-N wiring; participants stay ignorant of each other.
public sealed class ChatRoom : IChatRoom
{
    private readonly List<Participant> _people = new();
    public void Join(Participant p) { _people.Add(p); p.EnterRoom(this); }
    public void Send(string from, string message)
    {
        foreach (var p in _people.Where(p => p.Name != from))
            p.Receive(from, message);
    }
}
```

**Takeaway:** an N×N tangle of direct references collapses into N→1. The popular [MediatR](https://github.com/jbogard/MediatR) library applies exactly this to *in-process request/handler routing*.

**🧬 Related:** contrast with **[Observer](#observer)** — Mediator *coordinates* many objects with two-way rules; Observer *broadcasts* one-way from a subject to dependents. A mediator that routes messages is a cousin of the [Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher).

**⚠️ Pitfalls:** the mediator becomes a **god object** hoarding all the logic — watch cohesion ([b-03](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#cohesion)).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [jbogard/MediatR](https://github.com/jbogard/MediatR).

**🔗 Cross-refs:** serves [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md); see [Observer](#observer) and [Dispatcher](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#dispatcher).

---

## Memento

**🎯 TL;DR:** Snapshot an object's state into an opaque token you can stash away and restore later — the **save game** of design patterns. 💾

**✅ Use when** you need undo/rollback or checkpoints *without* exposing the object's internals; **🚫 not when** the state is trivial to reconstruct, or history would grow unbounded.

**🧩 Structure:** the *Originator* creates and restores a *Memento* (an opaque snapshot only it can read); a *Caretaker* holds the history but never peeks inside.

```csharp
// The memento is an opaque snapshot — the caretaker holds it but can't read its guts.
public sealed record EditorMemento(string Content);

public sealed class TextEditor
{
    public string Content { get; private set; } = "";
    public void Type(string s) => Content += s;
    public EditorMemento Save() => new(Content);                    // externalize state...
    public void Restore(EditorMemento m) => Content = m.Content;    // ...and put it back later
}

// The caretaker keeps snapshots but never inspects them.
var editor = new TextEditor();
var history = new Stack<EditorMemento>();
editor.Type("hello");
history.Push(editor.Save());        // checkpoint
editor.Type(" world");
editor.Restore(history.Pop());      // back to "hello"
```

**Takeaway:** capture and restore *without breaking encapsulation* — the caretaker never sees the internals.

**🧬 Related:** the yin to **[Command](#command)**'s yang — Command undoes by *reversing the action*, Memento undoes by *restoring the state*. The role name for the token is a **[Snapshot](../part-d-lingo-concepts/d-03-data-and-state.md#snapshot)**; **[Event Sourcing](c-06-messaging-and-concurrency.md#event-sourcing)** is the "store the deltas instead of full snapshots" alternative.

**⚠️ Pitfalls:** unbounded history (memory blowup — cap it); accidentally leaking mutable internal state *through* the memento (keep it immutable, hence the `record`).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Command](#command) and [Snapshot](../part-d-lingo-concepts/d-03-data-and-state.md#snapshot).

---

## Observer

**🎯 TL;DR:** One subject changes, and everyone who signed up hears about it automatically — a **newspaper subscription**: publish once, every subscriber gets a copy. 📰

**✅ Use when** a state change in one object must propagate to an open-ended set of dependents; **🚫 not when** you need a single, immediate, strongly-consistent reply (that's a method call, not a broadcast).

**🧩 Structure:** the *subject* keeps a list of *observers* and notifies them on change. C# hands you this natively via `event` (and `IObservable<T>`/Rx for richer streams):

```csharp
// The subject exposes an event; it notifies whoever subscribed, knowing nothing about them.
public sealed class Stock(string symbol)
{
    public event Action<string, decimal>? PriceChanged;
    private decimal _price;
    public decimal Price
    {
        get => _price;
        set { _price = value; PriceChanged?.Invoke(symbol, value); }   // fan out to all observers
    }
}

var msft = new Stock("MSFT");
void TradeDesk(string sym, decimal p) => Console.WriteLine($"desk sees {sym} @ {p:C}");
msft.PriceChanged += TradeDesk;     // subscribe
msft.Price = 430.50m;               // every subscriber is notified
msft.PriceChanged -= TradeDesk;     // UNSUBSCRIBE — or you leak (the lapsed-listener bug)
```

**Takeaway:** one-to-many *push* notification, with subscribers fully decoupled from the subject.

> **📡 Observer vs Pub/Sub.** Observer is **in-process** and the subject holds **direct references**
> to its observers. **[Pub/Sub](c-06-messaging-and-concurrency.md#pub-sub)** routes through a
> **broker** so publisher and subscriber never know each other and can live in different processes.
> Same "one event, many reactions" spirit; different coupling and reach.

**🧬 Related:** this pattern powers the **[Observer-role](../part-d-lingo-concepts/d-06-events-and-reactive.md#observer-role)**, **[Publisher / Subscriber](../part-d-lingo-concepts/d-06-events-and-reactive.md#publisher-subscriber)**, and **[Emitter](../part-d-lingo-concepts/d-06-events-and-reactive.md#emitter)** role names, and the whole [Event-Driven](../part-a-layering/a-02-architectural-styles-catalog.md#event-driven) style.

**⚠️ Pitfalls:** the **lapsed-listener leak** (an observer never unsubscribes and can't be GC'd); update storms and re-entrancy (a notification triggers another change mid-notify).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns). Language-level: C# `event`/`IObservable<T>`, Java `PropertyChangeListener`.

**🔗 Cross-refs:** serves [Lens 2 & 6](../00-start-here/00-03-the-decomposition-method.md); see [Events & Reactive (d-06)](../part-d-lingo-concepts/d-06-events-and-reactive.md#observer-role) and [Pub/Sub](c-06-messaging-and-concurrency.md#pub-sub).

---

## State

**🎯 TL;DR:** An object changes its behavior when its internal mode changes — it *"appears to change its class."* A traffic light doesn't `if (color == red)`; it just **is** red, and knows how to become green. 🚦

**✅ Use when** behavior depends on a lifecycle mode and transitions should be explicit; **🚫 not when** there are only two trivial modes a boolean can capture.

**🧩 Structure:** each state is an object implementing the same interface; the *context* delegates to its current state, and each state returns the *next* state. This kills the sprawling `switch (status)` that otherwise metastasizes across the codebase.

```csharp
public interface IOrderState { IOrderState Pay(); IOrderState Ship(); }

public sealed class New : IOrderState
{
    public IOrderState Pay()  => new Paid();                                   // the state names its successor
    public IOrderState Ship() => throw new InvalidOperationException("pay first");
}
public sealed class Paid : IOrderState
{
    public IOrderState Pay()  => throw new InvalidOperationException("already paid");
    public IOrderState Ship() => new Shipped();
}
public sealed class Shipped : IOrderState
{
    public IOrderState Pay()  => this;      // terminal: no-op
    public IOrderState Ship() => this;
}

public sealed class Order
{
    private IOrderState _state = new New();
    public void Pay()  => _state = _state.Pay();     // context delegates; the state transitions itself
    public void Ship() => _state = _state.Ship();
}
```

In Rust the idiomatic form is an `enum` + `match` for a runtime machine — or **typestate** (each state is its own type) so illegal transitions won't even *compile*:

```rust
enum Order { New, Paid, Shipped }

impl Order {
    fn pay(self) -> Order {
        match self {
            Order::New => Order::Paid,
            other      => other,          // illegal transition = no-op (or return a Result to fail loud)
        }
    }
}
// Typestate variant: model each state as its OWN type (`struct New; struct Paid;`) so
// `Order<New>::ship()` simply doesn't exist — the compiler forbids the invalid move.
```

**Takeaway:** transitions become explicit and localized; adding a new mode is a new class, not a new branch in twenty `switch` statements.

> **🔀 State vs Strategy — same shape, opposite intent.** Both hide interchangeable behavior behind
> one interface, which is why they're constantly confused. The difference is **who decides the swap**:
> **[Strategy](#strategy)** is chosen by the *client* and typically stays fixed for the object's life;
> the strategies are mutually ignorant. **State** is driven by the *object's own condition*, and each
> state **knows its successors and triggers the transition itself** — so the object seems to change
> class as it moves through a lifecycle. Ask *"who picks the next behavior?"* — the client → Strategy;
> the object's lifecycle → State.

**🧬 Related:** structurally identical to **[Strategy](#strategy)** (see the callout); states should enforce their [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants).

**⚠️ Pitfalls:** giant `switch`/`if` ladders on a status field instead of state objects; transition logic scattered across the code rather than owned by the states.

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns).

**🔗 Cross-refs:** serves [Lens 2 & 6](../00-start-here/00-03-the-decomposition-method.md); see [Strategy](#strategy) and [Invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants).

---

## Strategy

**🎯 TL;DR:** Encapsulate each algorithm behind one interface and swap them at runtime — the **power drill with interchangeable bits**. 🔩 This is the *workhorse* of the whole catalog and [Lens 6](../00-start-here/00-03-the-decomposition-method.md)'s default answer to "the algorithm varies."

**✅ Use when** [Lens 2](../00-start-here/00-03-the-decomposition-method.md) finds an *algorithm/policy* axis of change — export formats, discount rules, sort orders, pricing models; **🚫 not when** there's only one implementation and no plausible second (a one-strategy interface is just an `if` in a costume — [Lens 7](../00-start-here/00-03-the-decomposition-method.md) collapses it).

**🧩 Structure:** a `Strategy` interface with one core method; concrete strategies implement it; the client picks which to use. Here's the `IExportFormat` seam from the [start-here](../00-start-here/00-03-the-decomposition-method.md) walkthrough:

```csharp
// PATTERN: Strategy — each algorithm behind one interface, chosen at runtime by the client.
public interface IExportFormat
{
    string Extension { get; }
    string Render(Report report);
}

public sealed class CsvFormat : IExportFormat
{
    public string Extension => "csv";
    public string Render(Report r) => string.Join("\n", r.Rows.Select(row => string.Join(",", row)));
}
public sealed class JsonFormat : IExportFormat
{
    public string Extension => "json";
    public string Render(Report r) => JsonSerializer.Serialize(r.Rows);
}

// The client injects the strategy; the exporter never changes when a new format arrives.
public sealed class Exporter(IExportFormat format)
{
    public ExportedFile Export(Report r) => new($"report.{format.Extension}", format.Render(r));
}
```

In Rust, a strategy is a **trait object** — or, for a single-method strategy, just a **closure** with no trait ceremony at all:

```rust
// Strategy as a trait object...
trait DiscountPolicy { fn apply(&self, subtotal: f64) -> f64; }
struct PercentOff(f64);
impl DiscountPolicy for PercentOff { fn apply(&self, s: f64) -> f64 { s * (1.0 - self.0) } }

// ...or, for a one-method strategy, a plain closure does the job:
let flat_five: Box<dyn Fn(f64) -> f64> = Box::new(|s| (s - 5.0).max(0.0));
```

**Takeaway:** the client's code is closed to modification but open to new algorithms ([OCP](../part-b-oo-foundations/b-01-solid.md)) — add a format/policy without touching the caller.

> **⚙️ Strategy → Engine.** A component whose job is to **run a set of strategies to a result** is
> exactly an **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** — the
> [start-here](../00-start-here/00-02-the-big-picture-map.md) `PricingEngine` *folds a list of
> `IDiscountPolicy` strategies* over a cart. Strategy is the tactic; Engine is the job title built
> from it (plus a fold). See the [trading signal engine case (e-04)](../part-e-combinations/e-04-case-trading-signal-engine.md).

**🧬 Related:** structurally identical to **[State](#state)** — the difference is *who chooses* (see the [State vs Strategy callout](#state)); a **[Null Object](#null-object)** is a degenerate strategy whose algorithm is "do nothing"; it composes into an [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).

**⚠️ Pitfalls:** a Strategy interface with a **single implementation** (needless abstraction — [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**🔗 Cross-refs:** serves [Lens 2 & 6](../00-start-here/00-03-the-decomposition-method.md); see [State](#state), [Template Method](#template-method), and [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).

---

## Template Method

**🎯 TL;DR:** Fix the *skeleton* of an algorithm in a base method and let subclasses fill in a few steps — a **recipe** where the steps and order are set, but you choose the ingredients. 🍳

**✅ Use when** several algorithms share a fixed outline but differ in a few steps; **🚫 not when** you need to swap behavior at runtime or want to avoid deep inheritance — use [Strategy](#strategy) instead.

**🧩 Structure:** a non-overridable *template method* calls a sequence of steps; some are `abstract` (must fill), some are `virtual` hooks (optional). Control is *inverted* — the base class calls *down* into your overrides.

```csharp
// The base method fixes the SKELETON; subclasses fill only the varying steps.
public abstract class DataImporter
{
    public ImportResult Import(string path)          // <- the template method: do NOT override this
    {
        var raw  = Read(path);         // step varies
        var rows = Parse(raw);         // step varies
        Validate(rows);                // optional hook (has a default)
        return Save(rows);             // step varies
    }

    protected abstract string Read(string path);
    protected abstract IReadOnlyList<Row> Parse(string raw);
    protected virtual void Validate(IReadOnlyList<Row> rows) { }   // overridable hook
    protected abstract ImportResult Save(IReadOnlyList<Row> rows);
}

public sealed class CsvImporter : DataImporter
{
    protected override string Read(string path) => File.ReadAllText(path);
    protected override IReadOnlyList<Row> Parse(string raw) => raw.Split('\n').Select(Row.FromCsv).ToList();
    protected override ImportResult Save(IReadOnlyList<Row> rows) => Db.BulkInsert(rows);
}
```

**Takeaway:** the base owns *what happens, in what order*; subclasses own *how* each step works. This is the **Hollywood Principle** — "don't call us, we'll call you." 🎬

> **🧬 Template Method vs Strategy — inheritance vs composition.** Both let steps vary. **Template
> Method** bakes the skeleton into a base *class* and varies steps by *subclassing* (compile-time,
> one skeleton, inverted control). **[Strategy](#strategy)** injects the varying behavior as an
> *object* (runtime-swappable, composition — [prefer this](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance)
> when you can). A fixed-skeleton-with-varying-steps component is the seed of an
> **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)**.

**🧬 Related:** the composition-based cousin is **[Strategy](#strategy)**; the whole skeleton often graduates into an **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)**.

**⚠️ Pitfalls:** reaching for deep inheritance hierarchies where [composition (Strategy) would be simpler and more flexible](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance).

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns).

**🔗 Cross-refs:** serves [Lens 5 & 6](../00-start-here/00-03-the-decomposition-method.md); see [Strategy](#strategy) and [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).

---

## Visitor

**🎯 TL;DR:** Add a new operation to a whole family of objects **without touching their classes** — an inspector who visits each room and does their own thing, while the building stays unchanged. 🕵️

**✅ Use when** you frequently add *operations* over a **stable** set of element types (AST nodes, shapes, document elements); **🚫 not when** the element hierarchy changes often — then every new element breaks every visitor.

**🧩 Structure:** the classic OO trick is **double dispatch** — `element.Accept(visitor)` dispatches on the *element's* type, then calls `visitor.Visit(this)` which dispatches on the *visitor's* type. Two dynamic dispatches let the right `(element, operation)` pair meet:

```csharp
public interface IShapeVisitor { double Visit(Circle c); double Visit(Square s); }

public interface IShape { double Accept(IShapeVisitor v); }
public sealed class Circle(double radius) : IShape
{
    public double Radius => radius;
    public double Accept(IShapeVisitor v) => v.Visit(this);   // dispatch #1: on the shape's runtime type
}
public sealed class Square(double side) : IShape
{
    public double Side => side;
    public double Accept(IShapeVisitor v) => v.Visit(this);
}

// A new OPERATION = a new visitor, with ZERO changes to the shape classes.
public sealed class AreaVisitor : IShapeVisitor
{
    public double Visit(Circle c) => Math.PI * c.Radius * c.Radius;   // dispatch #2: on the visitor type
    public double Visit(Square s) => s.Side * s.Side;
}
```

In Rust the idiomatic "visitor" is just an `enum` + `match` — and the compiler *forces* every match to handle every variant, giving exhaustiveness for free:

```rust
// Adding a new operation = a new function that matches all variants.
enum Shape { Circle(f64), Square(f64) }

fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle(r) => std::f64::consts::PI * r * r,
        Shape::Square(a) => a * a,
    }
}
```

**Takeaway & the tradeoff (the *expression problem* 🧠):** Visitor makes adding **operations** cheap (one new visitor) but adding **element types** expensive (touch every visitor). Plain OO polymorphism is the *exact reverse* — cheap new types, expensive new operations. You trade one axis of extensibility for the other, so **pick the axis that changes more often**.

**🧬 Related:** commonly walks a [Composite](c-02-structural.md#composite) tree or an [Interpreter](#interpreter) AST; watch the [coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling) it introduces between visitors and elements.

**⚠️ Pitfalls:** using it over a **frequently-changing** element hierarchy — every new element type breaks (and requires editing) every visitor.

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Interpreter](#interpreter), [Composite](c-02-structural.md#composite), and [Coupling](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md#coupling).

---

## Null Object

**🎯 TL;DR:** Instead of returning `null` and forcing every caller to check, return a real object that **does nothing, harmlessly** — a **stunt double** that stands in so the show goes on. 🎬

**✅ Use when** callers would otherwise sprinkle `if (x != null)` for an absent, optional collaborator (a logger, a notifier, an empty policy); **🚫 not when** absence is a genuine *error* that should surface — don't paper over a real bug with silence.

**🧩 Structure:** a class implementing the same interface as the real collaborator, with empty/neutral behavior. Callers depend on the interface and never null-check.

```csharp
public interface ILogger { void Log(string message); }

public sealed class ConsoleLogger : ILogger
{
    public void Log(string message) => Console.WriteLine(message);
}

// The neutral stand-in: same interface, does nothing. Callers never null-check.
public sealed class NullLogger : ILogger
{
    public static readonly NullLogger Instance = new();
    public void Log(string message) { /* intentionally a no-op */ }
}

// Callers get a real object either way — no `if (logger is not null)` scattered around.
public sealed class OrderService(ILogger? logger = null)
{
    private readonly ILogger _log = logger ?? NullLogger.Instance;
    public void Place() => _log.Log("order placed");   // safe whether or not a logger was supplied
}
```

Rust encodes absence in the type system with `Option<T>`, so an explicit Null Object is rarer — but a do-nothing trait impl (say, a `NoopLogger`) plays the same role when you want to skip `match`/`if let` at every call site.

**Takeaway:** null checks collapse into polymorphism. A Null Object is really a **[Strategy](#strategy)** whose algorithm is "do nothing" — clean, but only when absence is *benign*.

**🧬 Related:** the generalization is **[Special Case](c-05-enterprise-patterns.md#special-case)** (Fowler); it's a specialized **[Strategy](#strategy)** and a direct application of the [null-avoidance heuristics](../part-b-oo-foundations/b-04-principles-and-heuristics.md) in Part B.

**⚠️ Pitfalls:** **silently masking genuine errors** — a Null Object that swallows a failure someone needed to see is worse than the `NullReferenceException` it replaced.

**🌍 Exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Null Object module).

**🔗 Cross-refs:** serves [Lens 6](../00-start-here/00-03-the-decomposition-method.md); see [Special Case](c-05-enterprise-patterns.md#special-case), [Strategy](#strategy), and the [heuristics in b-04](../part-b-oo-foundations/b-04-principles-and-heuristics.md).

---

## 🎁 Takeaways

- **Behavioral patterns absorb variation in *behavior and interaction*** — the "who does what, and when" that [Lens 2](../00-start-here/00-03-the-decomposition-method.md) surfaces and [Lens 6](../00-start-here/00-03-the-decomposition-method.md) answers.
- **[Strategy](#strategy) is the workhorse** — reach for it first when an algorithm varies, and remember it grows into an **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** when a component *runs* a set of strategies.
- **Know the twins:** **[State](#state) vs [Strategy](#strategy)** — *who decides the swap* (the object's lifecycle vs the client); **[Template Method](#template-method) vs Strategy** — *inheritance skeleton vs injected object*.
- **[Chain of Responsibility](#chain-of-responsibility) is the guts of a [Pipeline](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#pipeline)** and of middleware stacks; **[Observer](#observer)** underlies [events & reactive](../part-d-lingo-concepts/d-06-events-and-reactive.md#observer-role) and is the in-process sibling of [Pub/Sub](c-06-messaging-and-concurrency.md#pub-sub).
- **[Visitor](#visitor) trades extensibility axes** (easy new operations, hard new types) — the expression problem in one pattern; **[Null Object](#null-object)** turns scattered null checks into polymorphism, but only when absence is benign.
- Always start from the **force**, not the pattern — a pattern with one implementation and no varying force is [over-engineering Lens 7 will collapse](../00-start-here/00-03-the-decomposition-method.md). See the [anti-patterns catalog (e-06)](../part-e-combinations/e-06-anti-patterns-and-smells.md).

---

[← Prev: Structural Patterns](c-02-structural.md) · **C · Design Patterns → Behavioral Patterns** · [Next: DDD Tactical Patterns →](c-04-ddd-tactical-patterns.md)
