---
title: "SOLID: Five Principles for Honest Classes"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-01"
summary: "SRP, OCP, LSP, ISP, DIP — each as the specific smell it fixes, with a WRONG→RIGHT refactor, the Rust angle, and the exact lens of the 7-Lens Method it powers."
---

[← Prev: The Four Pillars](b-00-oo-pillars-in-practice.md) · **B · OO Foundations → SOLID** · [Next: GRASP →](b-02-grasp.md)

# 🪨 SOLID: Five Principles for Honest Classes

SOLID is five principles wearing a mnemonic. 🎗️ The mnemonic is the least interesting thing about them — plenty of people can recite "Single responsibility, Open-closed, Liskov, Interface segregation, Dependency inversion" and still write a `UserManager` that reads the database, formats HTML, sends email, and logs metrics. Reciting isn't reasoning.

So we're going to teach each principle the way you'll actually use it: **as a named cure for a specific, recognizable pain.** For each one you get (1) the essence in a sentence, (2) *the smell it fixes* — the thing that makes you go "ugh" in a code review, (3) a **WRONG→RIGHT** refactor in C#, (4) the Rust angle, and (5) the **lens** it powers in the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md). That last bit matters: SOLID isn't decoration you sprinkle on afterward — several lenses are *literally SOLID principles applied at design time.*

> 🧠 **The unifying idea:** every SOLID principle is a corollary of the course mantra — *things that change together stay together; things that change for different reasons get separated.* SRP separates reasons-to-change. OCP lets new reasons arrive without editing old code. DIP points the separations in the stable direction. Keep the mantra in view and SOLID stops being five arbitrary rules and becomes one idea seen from five angles. 🔭

---

## Single Responsibility Principle (SRP)

**Essence:** a class should have **one reason to change** — one axis of the business (or the tech) that, when it shifts, forces this class to shift.

**The smell it fixes:** the **god class** 🦸 — a `ReportManager` where a change to the CSV format, a change to the database schema, and a change to the email template *all* land in the same file, and every edit risks breaking the other two concerns. If you find yourself writing "and" to describe a class ("it loads *and* formats *and* sends"), each "and" is a reason to change you've glued together.

> ⚠️ The classic misreading: "one responsibility" means "one method" or "do one tiny thing." No. A responsibility is **a reason to change**, which usually maps to *a stakeholder or a concern* — "the finance team's number rules," "the ops team's delivery mechanism." Robert Martin's sharper phrasing: *gather together the things that change for the same reason; separate the things that change for different reasons.* Sound familiar? It's the mantra again.

**WRONG** — three reasons to change fused into one class:

```csharp
// 🚨 Three stakeholders, one class. A format tweak, a schema migration, and an
// SMTP change all edit THIS file and can break each other.
public sealed class ReportManager
{
    public void ProduceAndSend(ReportRequest request)
    {
        // reason-to-change #1: how we read data (DB team)
        using var conn = new SqlConnection("...");
        var rows = conn.Query("SELECT * FROM sales WHERE month = @m", new { m = request.Month });

        // reason-to-change #2: how we format (finance team)
        var csv = string.Join("\n", rows.Select(r => $"{r.Sku},{r.Total:F2}"));

        // reason-to-change #3: how we deliver (ops team)
        new SmtpClient("mail.corp").Send("cfo@corp", $"Report {request.Month}", csv);
    }
}
```

**RIGHT** — one reason to change per class, wired together by a thin coordinator:

```csharp
public interface ISalesSource   { IReadOnlyList<SalesRow> Load(Month month); }   // DB team owns
public interface IReportFormat  { string Render(IReadOnlyList<SalesRow> rows); } // finance owns
public interface IReportSink    { void Deliver(string subject, string body); }   // ops owns

// Each concern changes for ONE reason, in ONE place.
public sealed class MonthlyReport(ISalesSource source, IReportFormat format, IReportSink sink)
{
    public void Produce(ReportRequest request)   // the coordinator knows the STEPS, not the details
    {
        var rows = source.Load(request.Month);
        var body = format.Render(rows);
        sink.Deliver($"Report {request.Month}", body);
    }
}
```

Notice the refactor didn't just "split things up" — it split them **along the axes of change from Lens 2**. Each interface is a seam where an independent reason-to-change was hiding. That's the tell that SRP was applied by reasoning, not by reflex.

**🦀 Rust angle:** SRP is about module and type responsibilities, and Rust's crate/module system makes the seams physical. Each concern becomes a trait (`SalesSource`, `ReportFormat`, `ReportSink`); the coordinator is a struct that owns them. Rust adds a bonus enforcement mechanism: the **orphan rule** and crate boundaries make it *awkward* to pile unrelated responsibilities into one crate, nudging you toward the split. A 2,000-line `mod` that does everything fights the grain of the language.

**🔬 Lens it powers:** **Lens 5 (Responsibilities & Role Names)** *is* SRP applied at design time — "finish the sentence *its job is to ___* in one clause; two clauses ⇒ two components." When Lens 5 tells you to name something and its name needs an "and," you've found an SRP violation before you wrote a line.

---

## Open-Closed Principle (OCP)

**Essence:** software entities should be **open for extension, closed for modification** — you can add new behavior without editing the code that's already working.

**The smell it fixes:** the **ever-growing conditional** 🌱🌿🌳 — the `switch (type)` or `if/else if/else if` chain that gets one more branch every time the business invents a new case, so a *new* requirement forces you to *re-open and re-test* code that was already correct. Every edit to working code is a chance to break it (and every trading desk knows a single bad edit to working code is a [Knight-Capital-shaped hole in the P&L](../00-start-here/00-03-the-decomposition-method.md) 💸).

**WRONG** — every new shipping method re-opens `CalculateShipping`:

```csharp
// 🚨 Add "drone delivery" and you must EDIT this method — and re-test air, ground, sea.
public decimal CalculateShipping(Order order, string method) => method switch
{
    "ground" => order.Weight * 0.5m,
    "air"    => order.Weight * 2.0m + 10m,
    "sea"    => order.Weight * 0.1m + 25m,
    _        => throw new ArgumentException($"Unknown method {method}")
};
```

**RIGHT** — each method is a plug-in; new ones are *added*, never *edited-in*:

```csharp
public interface IShippingRate { decimal For(Order order); }

public sealed class GroundRate : IShippingRate { public decimal For(Order o) => o.Weight * 0.5m; }
public sealed class AirRate    : IShippingRate { public decimal For(Order o) => o.Weight * 2.0m + 10m; }
public sealed class SeaRate    : IShippingRate { public decimal For(Order o) => o.Weight * 0.1m + 25m; }
// ✅ DroneRate : IShippingRate — a NEW file. CalculateShipping never changes.

public sealed class ShippingCalculator(IReadOnlyDictionary<string, IShippingRate> rates)
{
    public decimal Calculate(Order order, string method) =>
        rates.TryGetValue(method, out var rate)
            ? rate.For(order)
            : throw new ArgumentException($"Unknown method {method}");
}
```

This is [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) cashing the check it wrote in b-00. OCP is *how* polymorphism pays off structurally.

**🦀 Rust angle — and a genuinely important Rust-specific trade-off:** in Rust, OCP-via-extension is "add a new `impl IShippingRate for DroneRate`" — an **open set** of implementors, exactly like C#. *But* Rust also gives you the **closed-set** alternative: model the methods as an `enum` and `match` on it.

```rust
// OPEN set (trait): new rates plug in without editing existing code — classic OCP.
pub trait ShippingRate { fn for_order(&self, order: &Order) -> f64; }

// CLOSED set (enum): adding a variant FORCES you to update every match — the
// opposite of OCP, and sometimes exactly what you want.
pub enum Shipping { Ground, Air, Sea }
impl Shipping {
    pub fn rate(&self, order: &Order) -> f64 {
        match self {                        // add `Drone` and the compiler makes you handle it
            Shipping::Ground => order.weight * 0.5,
            Shipping::Air    => order.weight * 2.0 + 10.0,
            Shipping::Sea    => order.weight * 0.1 + 25.0,
        }
    }
}
```

Here's the reasoning skill Rust teaches you that C# hides: **OCP is not always the goal.** An open set (traits) is right when new cases arrive *often* and independently (plug-ins, formats, providers). A closed set (enum + exhaustive `match`) is right when the set is *small and stable* and you *want* the compiler to force you to consider every case on each change (a state machine, a fixed set of order statuses). Rust's exhaustive `match` turns "I forgot to handle the new case" from a runtime bug into a compile error — that's *anti*-OCP by design, and it's a feature. **Choosing between open and closed is a Lens-7 forces call**, not a reflex toward "always OCP." 🧠

**🔬 Lens it powers:** **Lens 2 (Axes of Change)** → **Lens 6 (Patterns)**. Every independent axis of change Lens 2 finds is a candidate for an OCP seam; Lens 6 picks the pattern (Strategy, Factory…) that makes that seam open-for-extension. And Lens 7 decides whether the seam should be open at all, or collapsed into a closed `match`.

---

## Liskov Substitution Principle (LSP)

**Essence:** if `S` is a subtype of `T`, you must be able to use an `S` **anywhere** a `T` is expected **without any caller noticing** — same guarantees, no nasty surprises.

**The smell it fixes:** the **subtype that lies** 🤥 — the override that throws `NotSupportedException`, silently does nothing, tightens a precondition, or weakens a postcondition. It compiles (the *signature* fits), but it breaks callers who trusted the base type's *contract*. LSP is what makes [inheritance](b-00-oo-pillars-in-practice.md#inheritance) and [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) *safe*; break it and every polymorphic call becomes a landmine. 💣

**WRONG** — the textbook `Square : Rectangle`, and why it detonates:

```csharp
public class Rectangle
{
    public virtual int Width  { get; set; }
    public virtual int Height { get; set; }
    public int Area => Width * Height;
}

public class Square : Rectangle
{
    // A square must keep sides equal — so setting width mutates height too.
    public override int Width  { set { base.Width = base.Height = value; } }
    public override int Height { set { base.Width = base.Height = value; } }
}

// A caller that is perfectly reasonable for ANY Rectangle:
void ResizeAndCheck(Rectangle r)
{
    r.Width = 5;
    r.Height = 4;
    Debug.Assert(r.Area == 20);   // ✅ for Rectangle … 💥 for Square (Area == 16)
}
```

Nothing here throws. The signature is honored. And yet `ResizeAndCheck` — which never heard of `Square` — is now wrong, because `Square` violated an *invariant* every `Rectangle` caller relies on: width and height move independently. The is-a of geometry is not the is-a of substitutable behavior.

**RIGHT** — stop pretending it's a subtype; model the shared capability, not a fake hierarchy:

```csharp
// They are both shapes with an area — but NEITHER is a substitutable kind of the other.
public interface IShape { int Area { get; } }

public sealed record Rectangle(int Width, int Height) : IShape { public int Area => Width * Height; }
public sealed record Square(int Side) : IShape             { public int Area => Side * Side; }
```

The LSP lesson generalizes far beyond shapes: **a subtype must honor the base's contract — preconditions no stronger, postconditions no weaker, invariants preserved.** An `IStack<T>` implementation whose `Pop` sometimes returns items out of order satisfies the *interface* and violates the *principle*.

**🦀 Rust angle:** Rust has no struct subtyping, so the *signature* half of LSP is enforced for free — an `impl Trait for T` must match the trait's method signatures exactly. But the **semantic** half is on you, exactly as in C#. The canonical example is `Ord`: the type system checks that your `cmp` returns an `Ordering`, but it *cannot* check that your ordering is a **total order**. Ship an inconsistent `Ord` impl and `sort()` / `BTreeMap` will misbehave in ways that look like memory corruption but aren't:

```rust
// Compiles fine. Violates Ord's CONTRACT (must be a total order) → LSP break.
impl Ord for Weekday {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        // 🚨 If this isn't transitive/antisymmetric, BTreeMap and sort() break subtly.
        todo!("must be a genuine total order, not a vibes-based comparison")
    }
}
```

So the principle is identical across languages, just split differently: C# needs LSP for *both* signature and semantics; Rust hands you signatures and asks you to guard semantics. Same discipline, different fault lines. Trait documentation (like `Ord`'s "this must be a total order") *is* the LSP contract written down — read it.

**🔬 Lens it powers:** **Lens 5/6** — LSP is the safety rail on every polymorphic seam. When Lens 6 tells you "Strategy here," LSP is the check that every strategy *actually* honors the strategy interface's promise, so the caller stays honest.

---

## Interface Segregation Principle (ISP)

**Essence:** no client should be forced to depend on methods it doesn't use — prefer **many small, role-specific interfaces** over one fat one.

**The smell it fixes:** the **fat interface** 🐘 that makes implementers stub out methods they can't support (`throw new NotImplementedException()` — which is *also* an LSP violation, note how the principles interlock), and makes clients recompile when a method they never call changes.

**WRONG** — one giant `IMachine` that no single device can honestly implement:

```csharp
// 🚨 A humble receipt printer is forced to "implement" scanning, faxing, stapling…
public interface IMachine
{
    void Print(Document d);
    void Scan(Document d);
    void Fax(Document d);
    void Staple(Document d);
}

public sealed class BudgetPrinter : IMachine
{
    public void Print(Document d) { /* ✅ */ }
    public void Scan(Document d)  => throw new NotSupportedException();  // 🤥 lies
    public void Fax(Document d)   => throw new NotSupportedException();  // 🤥 lies
    public void Staple(Document d)=> throw new NotSupportedException();  // 🤥 lies
}
```

**RIGHT** — split by *role*, so each device implements exactly what it can do:

```csharp
public interface IPrinter { void Print(Document d); }
public interface IScanner { void Scan(Document d); }
public interface IFax     { void Fax(Document d); }

public sealed class BudgetPrinter : IPrinter { public void Print(Document d) { /* ✅ only this */ } }

// A multifunction device composes the roles it genuinely supports:
public sealed class OfficeAllInOne : IPrinter, IScanner, IFax { /* implements all three, honestly */ }
```

**🦀 Rust angle:** ISP is arguably *more* natural in Rust than in C#, and the standard library is the canonical demonstration. Rust didn't ship one fat `IStream`; it shipped **small, composable traits** — `Read`, `Write`, `Seek` — and you demand exactly the capabilities you need via trait bounds:

```rust
use std::io::{Read, Write};

// This function needs the ability to WRITE. It asks for exactly that — nothing more.
fn dump<W: Write>(sink: &mut W, bytes: &[u8]) -> std::io::Result<()> {
    sink.write_all(bytes)
}

// Need two capabilities? Compose the bounds — the ISP "many small interfaces" ideal:
fn copy_through<R: Read, W: Write>(src: &mut R, dst: &mut W) -> std::io::Result<u64> {
    std::io::copy(src, dst)
}
```

A type that can only be written to (say, a network socket in one direction) implements `Write` and simply *doesn't* implement `Read` — no stubbing, no lying, no `NotSupportedException`. Rust's trait system makes the fat-interface smell hard to even write, because you compose capabilities with `+` bounds instead of inheriting a bloated base. That's ISP as a default posture, not a discipline you have to remember.

**🔬 Lens it powers:** **Lens 5** again — small interfaces are just SRP applied to *contracts*. A role-specific interface is a component's "one job" described from the *caller's* side.

---

## Dependency Inversion Principle (DIP)

**Essence:** high-level policy should not depend on low-level detail; **both should depend on an abstraction**. And: abstractions shouldn't depend on details — details depend on abstractions.

**The smell it fixes:** the **domain that imports the database** 🚯 — business rules that `new SqlConnection(...)` or `import stripe`, so you can't test the rules without a live database, can't swap the vendor without touching the core, and every infrastructure upgrade is a heart attack. DIP is the principle that makes the whole [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) enforceable in code.

**WRONG** — high-level `OrderService` welded to a concrete low-level detail:

```csharp
// 🚨 The use case depends DOWNWARD on a concrete vendor. Untestable, unswappable.
public sealed class OrderService
{
    private readonly SqlOrderDatabase _db = new SqlOrderDatabase("Server=prod;...");

    public void Place(Order order)
    {
        // business policy tangled with a hard dependency on SQL Server
        _db.Insert(order);
    }
}
```

**RIGHT** — invert it: the high-level layer *owns the abstraction*, the low-level detail *implements* it:

```csharp
// Defined WITH the domain/application — the policy owns its port.
public interface IOrderRepository { void Save(Order order); }

// High-level policy depends only on the abstraction it owns.
public sealed class OrderService(IOrderRepository orders)
{
    public void Place(Order order)
    {
        // ...business rules here, fully testable with a fake IOrderRepository...
        orders.Save(order);
    }
}

// Low-level detail lives at the edge and depends UPWARD on the abstraction.
public sealed class SqlOrderRepository(SqlConnection conn) : IOrderRepository
{
    public void Save(Order order) { /* the volatile SQL detail, quarantined here */ }
}
```

The arrow flipped: instead of `OrderService → SqlOrderDatabase` (policy depends on detail), we now have `OrderService → IOrderRepository ← SqlOrderRepository` (both depend on the abstraction, and the abstraction *belongs to the high-level side*). That ownership detail is the whole trick — the port lives with the policy, so dependencies point *toward* the stable core.

**🦀 Rust angle:** DIP is trait-shaped, and Rust makes the crate boundaries enforce it beautifully. The **domain crate defines the trait** (the port); the **infrastructure crate implements it** and depends *on the domain crate*, never the reverse. You inject the implementation as a generic (`T: OrderRepository`, static dispatch, zero cost) or a trait object (`Box<dyn OrderRepository>`, dynamic, for heterogeneity):

```rust
// --- domain crate: owns the abstraction ---
pub trait OrderRepository {
    fn save(&mut self, order: &Order) -> anyhow::Result<()>;
}

pub struct OrderService<R: OrderRepository> { orders: R }

impl<R: OrderRepository> OrderService<R> {
    pub fn place(&mut self, order: &Order) -> anyhow::Result<()> {
        // ...pure business policy, testable with a fake R...
        self.orders.save(order)
    }
}

// --- infrastructure crate: depends on the domain crate, implements its port ---
pub struct SqlOrderRepository { conn: SqlConnection }
impl OrderRepository for SqlOrderRepository {
    fn save(&mut self, order: &Order) -> anyhow::Result<()> { /* quarantined SQL */ Ok(()) }
}
```

Rust's compiler will *refuse to build* a domain crate that tries to depend on the infrastructure crate if you set the dependency arrow up correctly in `Cargo.toml` — the Dependency Rule becomes a build constraint, not a code-review hope. That's DIP with teeth. 🦷

**🔬 Lens it powers:** **Lens 3 (Layers & the Dependency Rule)**. DIP is *the mechanism* that lets dependencies point toward stability. Lens 3 says "the volatile depends on the stable"; DIP is *how* — define the port in the stable layer, implement it in the volatile one. Every port you draw in Part A is DIP in action.

---

## 🧵 SOLID as one idea, five angles

Step back and the five stop looking like a checklist:

| Principle | One-line | Smell it kills | Lens it powers |
| --- | --- | --- | --- |
| **SRP** | one reason to change | god class | Lens 5 (one job) |
| **OCP** | extend without editing | ever-growing `switch` | Lens 2→6 (seams & patterns) |
| **LSP** | subtypes keep promises | the lying override | Lens 5/6 (safe polymorphism) |
| **ISP** | small, role-specific contracts | the fat interface | Lens 5 (one job, caller-side) |
| **DIP** | depend on abstractions you own | domain imports the DB | Lens 3 (dependency rule) |

And the Rust tour surfaced a reasoning skill the C# examples alone would hide: **OCP is a choice, not a commandment.** Open sets (traits) and closed sets (enums + exhaustive `match`) are both valid; picking between them is a Lens-7 forces call. Everywhere else, Rust simply makes SOLID the path of least resistance — traits *are* DIP and ISP, crate boundaries *are* SRP, and the compiler guards the signature-half of LSP for free.

## 🎁 Takeaways

- SOLID is five views of one mantra: *change together → stay together; change apart → separate.*
- **SRP** = one reason to change (Lens 5); if a class needs "and" to describe it, split it.
- **OCP** = add, don't edit (Lens 2→6) — but in Rust, *choose* open (traits) vs closed (enum `match`) deliberately; closed-and-exhaustive is a feature.
- **LSP** = subtypes must honor the base's *contract*, not just its signature; Rust guards signatures, you guard semantics (`Ord` must be a total order).
- **ISP** = many small role-interfaces (`Read`/`Write`/`Seek`), never one fat one; Rust's `+` bounds make this the default.
- **DIP** = high-level policy owns the abstraction; detail implements it (Lens 3). In Rust, crate boundaries turn the Dependency Rule into a build constraint.

Next: SOLID tells you *what good class design looks like*; **GRASP** tells you *who should own each responsibility in the first place* — the thinking tool behind Lens 5. 🤝

---

[← Prev: The Four Pillars](b-00-oo-pillars-in-practice.md) · **B · OO Foundations → SOLID** · [Next: GRASP →](b-02-grasp.md)
