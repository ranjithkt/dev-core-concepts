---
title: "Cohesion, Coupling & Connascence"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-03"
summary: "The measurement toolkit for Lens 7 — cohesion from coincidental to functional, coupling from content to message, and connascence: the precise vocabulary (static and dynamic forms, degree, locality, and 'strength × distance = pain') for naming exactly how two things are bound."
---

[← Prev: GRASP](b-02-grasp.md) · **B · OO Foundations → Cohesion, Coupling & Connascence** · [Next: Principles & Heuristics →](b-04-principles-and-heuristics.md)

# 📏 Cohesion, Coupling & Connascence

Everyone nods along to "high cohesion, low coupling." It's the motherhood-and-apple-pie of software design — impossible to disagree with, and, stated that vaguely, almost impossible to *act* on. When you're staring at two candidate designs, "make it more cohesive" is not an instruction; it's a mood. 🌫️

This lesson turns the mood into **instruments**. By the end you'll have a graduated scale for cohesion (seven named levels), a graduated scale for coupling (seven named levels), and — the sharpest tool of the three — **connascence**, a precise vocabulary for naming *exactly what kind* of change binds two pieces of code and *how much it'll hurt*. These are the gauges you read during **Lens 7 (Forces Check)** of the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md): the lens that pressure-tests a design and tells you whether to split a god-component or collapse an over-engineered one.

> 🧠 **The frame:** cohesion and coupling are the *what* (does this belong together? how tightly is it bound?). Connascence is the *how much and what kind* — it takes the fuzzy word "coupling" and gives it a taxonomy so you can say "this is connascence of position across a module boundary" instead of "eh, feels coupled." Naming the force is the first step to weakening it. And weakening it is the whole game, because — as you'll see — **strength × distance = pain.**

---

## Cohesion

**Cohesion** measures how strongly the responsibilities *inside* a single module belong together. High cohesion means everything in the box is about one job (that's [SRP](b-01-solid.md#single-responsibility-principle-srp) and [GRASP's High Cohesion](b-02-grasp.md#high-cohesion) seen as a *measurement*). Low cohesion means the box is a junk drawer. 🗄️

The classic scale runs from worst to best. You don't need to memorize the names for a quiz — you need to recognize the *smell* of the low ones so you split them:

1. **Coincidental** (worst) — parts grouped for *no* real reason. The `Utils` or `Helpers` class: `FormatDate`, `ParseXml`, and `CalculateTax` sharing a file because they had nowhere else to go. 🚮
2. **Logical** — parts grouped because they're the same *category* of thing, chosen by a flag. "All the I/O operations" behind a `DoIO(int mode)` switch. Related in the abstract, not in purpose.
3. **Temporal** — parts grouped because they happen at the same *time*. A `Startup()` method that opens a DB connection, warms a cache, and loads config: related only by "runs at boot."
4. **Procedural** — parts grouped because they run in a *sequence*, but on unrelated data.
5. **Communicational** — parts grouped because they operate on the *same data*. Getting warmer — this is often genuinely fine.
6. **Sequential** — the output of one part is the input of the next (a pipeline stage). Good.
7. **Functional** (best) — every part contributes to *one single, well-defined task*. `Order.Total()` and nothing but total-computing. 🎯

**How you actually use this:** it's a *ranking ladder for a smell*. When a class feels off, name its cohesion level. If you land on "coincidental" or "logical," you have a concrete, defensible reason to split — not a vibe. The `Utils` class below is a coincidental-cohesion confession:

```csharp
// 🚨 COINCIDENTAL cohesion: three unrelated jobs sharing a class because "misc."
public static class Helpers
{
    public static string FormatCurrency(decimal d) => d.ToString("C");
    public static bool IsValidEmail(string s) => s.Contains('@');
    public static int DaysUntil(DateOnly date) => date.DayNumber - DateOnly.FromDateTime(DateTime.Today).DayNumber;
}
```

Each method wants a *functionally cohesive* home: currency formatting belongs with `Money`, email validation with an `EmailAddress` [value object](b-04-principles-and-heuristics.md#value-vs-entity), date math with a calendar type. Splitting `Helpers` isn't tidying — it's raising cohesion from level 1 to level 7.

**Over-correcting:** you *can* chase cohesion too hard, shattering a genuinely-cohesive class into a dust of single-method classes that now have to be re-assembled by the caller (raising *coupling* to compensate). Cohesion and coupling trade off; Lens 7 balances them, it doesn't maximize one blindly.

---

## Coupling

**Coupling** measures how strongly one module depends on another — how much a change *over there* forces a change *over here*. It's the force [DIP](b-01-solid.md#dependency-inversion-principle-dip), [GRASP's Low Coupling](b-02-grasp.md#low-coupling), and the whole [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) are fighting. Like cohesion, it has a worst-to-best ladder:

1. **Content coupling** (worst) — one module reaches *inside* another and manipulates its internals directly (fiddling a private field via reflection, or a subclass depending on its base's private state). Total intimacy; any change breaks it. 💀
2. **Common coupling** — modules share global mutable state. Change the global's meaning and everyone touching it breaks, invisibly.
3. **External coupling** — modules share an externally-imposed format or protocol (a file layout, a device). Real but often unavoidable.
4. **Control coupling** — one module passes a *flag* that tells another *what to do* (`render(data, isPdf: true)`). The caller now knows about the callee's internal branches.
5. **Stamp coupling** — a module is passed a whole record when it only needs one field. It now depends on the shape of a struct it barely uses.
6. **Data coupling** — modules share only simple, necessary parameters (`total(price, qty)`). This is the healthy default. 👍
7. **Message coupling** (loosest) — modules interact only through a stable public interface / messages, knowing nothing of each other's internals. The goal. 📨

**How you actually use this:** as with cohesion, name the level to justify a change. Spot **control coupling** (a boolean parameter that switches behavior)? That's usually begging to become [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) or two methods. Spot **stamp coupling** (passing a fat object for one field)? Narrow the parameter and the dependency shrinks with it.

```csharp
// 🚨 CONTROL + STAMP coupling: a flag steers behavior, and we pass a whole Order for one field.
public string Render(Order order, bool asPdf)
    => asPdf ? RenderPdf(order.Id) : RenderHtml(order.Id);   // only needs order.Id!

// ✅ Weaken both: pass only what's needed (data coupling), and let type — not a flag — pick behavior.
public interface IReportRenderer { string Render(OrderId id); }   // message coupling
// PdfRenderer / HtmlRenderer implement it; the caller picks one, no boolean spelunking.
```

---

## Connascence

Here's the power tool. 🔧 "Coupling" is a single fuzzy word for a dozen different bindings; **connascence** is a *taxonomy* that names each one precisely and — crucially — tells you *how bad it is* and *what to do about it*. Two pieces of code are **connascent** if changing one *requires* changing the other to keep the system correct. Coined by Meilir Page-Jones, it's the vocabulary that turns "this feels coupled" into a diagnosis you can act on.

Connascence has three dimensions you assess together: **form** (what kind of binding), **degree** (how many elements are bound), and **locality** (how far apart they are). And one governing rule ties them together:

> ⚖️ **Strength × Distance = Pain.** A *strong* form of connascence is tolerable if the two elements are *right next to each other* (same method, same small class). The *same* strong form becomes agony when the elements are *far apart* (different modules, different services). So the goal isn't "eliminate connascence" — that's impossible, code has to agree on things — it's **(a) weaken the form where you can, and (b) keep whatever remains local.**

### The static forms (visible in the source, weakest to strongest)

Static connascence is discoverable by reading the code — a compiler or a careful eye can find it.

- **Connascence of Name (CoN)** — multiple places must agree on a *name*. If you rename `Order.Total` you must update every caller. Weakest, most benign; every codebase is saturated with it and that's fine. Your IDE's rename refactor handles it. ✅
- **Connascence of Type (CoT)** — multiple places must agree on a *type*. Change a parameter from `int` to `long` and callers must follow. Still mild; the compiler enforces it.
- **Connascence of Meaning / Convention (CoM)** — multiple places must agree on the *meaning of a value*. The infamous **magic number/string**: `status == 2` means "shipped," and *everyone has to know that*. Nothing in the code says so; the agreement lives in tribal memory. 🧙 This is where it starts to hurt, because it's invisible.
- **Connascence of Position (CoP)** — multiple places must agree on the *order* of things. Positional arguments: `new DateRange(start, end)` — swap two same-typed arguments and it compiles, runs, and is silently wrong. 🙈
- **Connascence of Algorithm (CoA)** — multiple places must agree on a *particular algorithm*. A client and server that must hash with the *exact same* routine, or a serializer and deserializer that must agree byte-for-byte. Strongest static form.

### The dynamic forms (only visible at runtime, and nastier)

Dynamic connascence can't be seen by reading one file — it emerges from execution, which makes it far more dangerous.

- **Connascence of Execution (CoE)** — the *order of execution* matters. You must call `.Init()` before `.Start()`. Nothing stops you calling them out of order except a crash at runtime.
- **Connascence of Timing (CoT-iming)** — the *timing* matters. A race condition; two threads that must (or must not) overlap. 🏎️💥
- **Connascence of Value (CoV)** — several values must change *together* to stay consistent. The min and max of a range; a total that must equal the sum of its parts stored separately. Change one, you must change the others atomically.
- **Connascence of Identity (CoI)** — multiple components must reference the *same instance*. Two parts of the system must hold *the exact same* object, not merely equal copies. Strongest form of all.

### A worked example: finding it, then weakening it

Watch a single innocent-looking function accumulate three forms of connascence, then get progressively defused. Here's the crime scene:

```csharp
// 🚨 High-connascence design. Count the ways a caller can be silently wrong.
public void ScheduleReport(int type, DateTime a, DateTime b, int retryMode)
{
    // CoM (Meaning): what is type==1? type==2? The meaning lives in someone's head.
    // CoP (Position): a and b are both DateTime — swap them and it compiles & runs wrong.
    // CoM again: retryMode==0 vs 1 vs 2 — another magic-number convention.
    if (type == 1) { /* daily  */ }
    else if (type == 2) { /* weekly */ }
    var window = new DateRange(a, b);   // is `a` the start or the end? Position must agree.
    Retry(retryMode);                   // magic int steering behavior (control coupling, too)
}

// A caller, three modules away, that is wrong and doesn't know it:
ScheduleReport(2, endDate, startDate, 1);   // 😱 weekly? start/end swapped? retryMode 1 = ??
```

Now weaken each form. The trick is to **convert strong/invisible connascence into weak/compiler-checked connascence**, and to keep what remains *local*:

```csharp
// ✅ Connascence weakened form-by-form.
    public enum ReportCadence { Daily, Weekly }      // CoM → CoN: meaning becomes a NAME the compiler knows
public enum RetryMode { None, Once, Exponential } // CoM → CoN: no more magic ints

public readonly record struct DateRange
{
    public DateOnly Start { get; }
    public DateOnly End { get; }
    public DateRange(DateOnly start, DateOnly end)   // CoP defused: the type guards the invariant
    {
        if (end < start) throw new ArgumentException("End must not precede start.");
        Start = start; End = end;
    }
}

// CoP (positional args) → CoN (named, distinct types). You CAN'T swap a ReportCadence for a DateRange.
public void ScheduleReport(ReportCadence cadence, DateRange window, RetryMode retry) { /* ... */ }

// The same caller, now impossible to get silently wrong:
ScheduleReport(ReportCadence.Weekly, new DateRange(startDate, endDate), RetryMode.Once);
```

Every fix moved *up* the "weak" direction of the ladder: **Meaning → Name** (enums replace magic numbers), **Position → Name + Type** (distinct types replace same-typed positional args), and the `DateRange` invariant collapses a **Connascence of Value** (start ≤ end) into a single type that *cannot* be constructed wrong. This is the connascence mindset: you rarely delete a dependency, but you can almost always **downgrade its form and shrink its distance.**

### 🦀 Rust translation: the type system is a connascence-weakening machine

Rust's whole design ethos is, in connascence terms, "**push every binding down to Connascence of Name/Type, checked by the compiler, and make the strong runtime forms unrepresentable.**" The same defusing, but the compiler does the enforcing:

```rust
// Magic-number Connascence of Meaning is nearly impossible to write idiomatically:
enum ReportCadence { Daily, Weekly }
enum RetryMode { None, Once, Exponential }

// Connascence of Position defused by distinct newtypes — you CANNOT swap start and end,
// because they're different types, not two bare `NaiveDate`s.
struct StartDate(chrono::NaiveDate);
struct EndDate(chrono::NaiveDate);

fn schedule_report(cadence: ReportCadence, window: DateRange, retry: RetryMode) { /* ... */ }
```

Two Rust-specific superpowers worth calling out:

- **Connascence of Execution** ("call `init` before `start`") — Rust's ownership lets you make it *unrepresentable* via the **typestate pattern**: `Config::build()` returns a `ConfiguredServer`, and only a `ConfiguredServer` has a `.start()` method. You *cannot* call `start` before `build` because the type that has `start` doesn't exist until `build` ran. The connascence of execution is converted into connascence of *type*, checked at compile time. 🤯 (We build exactly this under [Invariants](b-04-principles-and-heuristics.md#invariants).)
- **Connascence of Timing** (races) — the `Send`/`Sync` traits and the borrow checker make data races a *compile error*. The nastiest dynamic form of connascence, gone at build time.

That's the deep reason Rust code often "just works once it compiles": the compiler has been quietly forcing your connascence down to its weakest, most local, most checkable forms the entire time. 🦀✨

---

## 🧵 The three gauges, and how Lens 7 reads them

Put the instruments side by side:

| Gauge | Question | Best value | Powers |
| --- | --- | --- | --- |
| **Cohesion** | do a module's parts belong together? | functional | Lens 7 "split the junk drawer" |
| **Coupling** | how tightly are two modules bound? | message/data | Lens 7 "loosen the seam" |
| **Connascence** | *what kind* of change binds them, and how far apart? | weak form, local | Lens 7 "downgrade & localize" |

The workflow during Lens 7: skim each component, name its **cohesion level** (split anything coincidental/logical), name the **coupling level** between components (loosen control/stamp toward data/message), and where a binding is painful, name its **connascence form** and ask the two connascence questions — *"can I weaken the form?"* (magic value → enum, positional → named/typed) and *"can I shrink the distance?"* (move the two connascent things into the same module). When those gauges stop moving, the design has settled — and you loop back to Lenses 2–6 if they moved a lot.

This is why Part B is the toolkit *behind* the method rather than a side-quest: [Lens 7](../00-start-here/00-03-the-decomposition-method.md) literally says "re-examine against cohesion, coupling & connascence" — and now you have the calibrated gauges to do it. 🎛️

## 🎁 Takeaways

- **Cohesion** (coincidental → functional) measures whether a module's parts belong together. Name the level to justify a split.
- **Coupling** (content → message) measures how tightly modules bind. Control and stamp coupling are the common, fixable smells.
- **Connascence** is the precise vocabulary: **static** forms (Name, Type, Meaning, Position, Algorithm) and **dynamic** forms (Execution, Timing, Value, Identity), plus **degree** and **locality**.
- The governing rule is **strength × distance = pain**: you rarely delete connascence, but you can **weaken its form** (magic value → enum, positional → typed) and **shrink its distance** (keep the bound things local).
- **Rust's type system is a connascence-weakening machine**: typestate kills connascence of execution; `Send`/`Sync` kill connascence of timing — both at compile time.
- These three gauges are the calibrated instruments of **Lens 7 (Forces Check)**.

Next: the heuristics that turn these measurements into day-to-day moves — Composition over Inheritance, DRY/KISS/YAGNI, Law of Demeter, Tell-Don't-Ask, and making illegal states unrepresentable. 🧰

---

[← Prev: GRASP](b-02-grasp.md) · **B · OO Foundations → Cohesion, Coupling & Connascence** · [Next: Principles & Heuristics →](b-04-principles-and-heuristics.md)
