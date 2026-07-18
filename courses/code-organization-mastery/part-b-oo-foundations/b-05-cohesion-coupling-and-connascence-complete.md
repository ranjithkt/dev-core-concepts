---
title: "Cohesion, Coupling & Connascence — Complete Reference"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-05"
summary: "The exhaustive reference behind b-03: every cohesion rung (coincidental → functional, plus informational/atomic), every coupling type (content → message, plus the subclass/temporal/dynamic/semantic/change axes), all nine connascence forms in one weaken-it table, and contranascence — the forces that must DIFFER."
---

[← Prev: Principles & Heuristics](b-04-principles-and-heuristics.md) · **B · OO Foundations → Cohesion, Coupling & Connascence — Complete Reference** · [Next: Package & Module Principles →](b-06-package-and-module-principles.md)

# 📚 Cohesion, Coupling & Connascence — Complete Reference

[b-03](b-03-cohesion-coupling-connascence.md) taught you to *read* the three gauges during [Lens 7 (Forces Check)](../00-start-here/00-03-the-decomposition-method.md): cohesion (do a module's parts belong together?), coupling (how tightly are two modules bound?), and connascence (what *kind* of change binds them, and how far apart?). That lesson is the teaching layer — worked examples, the Rust deep-dive, the `strength × distance = pain` mantra.

**This file is the dictionary.** 📖 It's where you come to *look something up*: the full ladder with every named rung, the coupling types beyond the classic seven (the OO and "measured-from-history" ones your static analyzer reports), and a single table that lists all nine connascence forms next to *how to weaken each one*. Where b-03 explains, b-05 enumerates. Skim the tables; drop into a flagship refactor when you want to see a rung climbed in code.

We're still touring the **software city** 🏙️ from [the big-picture map](../00-start-here/00-02-the-big-picture-map.md): cohesion asks whether a single building is dedicated to one job; coupling counts the pipes and cables strung between buildings; connascence tells you *which buildings must be renovated together* when the code changes. Let's catalogue every gauge on the wall.

> 🧠 **Reference-reading tip:** you don't memorize this file. You keep it open. When a class "feels off," name its **cohesion rung**; when a seam "feels tight," name its **coupling type**; when a change "ripples," name its **connascence form** — then read the *fix* column. Naming the force is step one; the tables give you step two.

---

## The Cohesion Ladder

**Cohesion** measures how strongly the responsibilities *inside* one module belong together — the measurement view of [SRP](b-01-solid.md#single-responsibility-principle-srp) and [GRASP's High Cohesion](b-02-grasp.md#high-cohesion). Larry Constantine invented the scale in the late-1960s Structured Design work (published with Stevens & Myers, 1974); it's an **ordinal** ladder — the rungs rank worst → best but the spacing isn't uniform. The only rungs you must *recognize on sight* are the low ones, because that recognition is your license to split.

Here is the complete classic ladder, each rung with the smell that betrays it and the move that climbs you off it:

| # | Cohesion rung | What binds the parts | 🚨 Smell you'll see | 🪜 Climb by… |
| --- | --- | --- | --- | --- |
| 1 | **Coincidental** (worst) | Nothing real — grouped by "misc." | `Utils`, `Helpers`, `Common` grab-bag | Re-home each method to the type that owns its data |
| 2 | **Logical** | Same *category*, picked by a flag | `doIO(int mode)` switching read/write/delete | Split per operation; let type/polymorphism pick |
| 3 | **Temporal** | They run at the same *time* | `startup()` that opens DB + warms cache + loads config | Extract each concern; let an orchestrator sequence them |
| 4 | **Procedural** | A fixed *execution order* on unrelated data | "do A then B then C" where A/B/C don't share data | Group by the data each step touches, not the order |
| 5 | **Communicational** | They act on the *same data* | Methods clustered around one record | Often fine — verify each really serves one task |
| 6 | **Sequential** | Output of one *feeds* the next | A pipeline stage: parse → validate → transform | Fine — a natural [pipeline](../part-a-layering/a-02-architectural-styles-catalog.md); keep the chain explicit |
| 7 | **Functional** (best) | Every part serves *one task* | `Order.Total()` and nothing but total-computing 🎯 | You're here — stop |

**Beyond the classic seven.** Two refinements and one OO restatement round out the reference (Wikipedia folds the first into "communicational"; treat these as notes, not new competition for the ordinal ranks):

| Rung | What it means | Where it sits |
| --- | --- | --- |
| **Informational cohesion** | One module, one shared data structure, *multiple independent entry points* — each a self-contained action on that data (Card & Glass, 1990). | Very high — essentially the definition of a well-formed [class / ADT](b-11-supporting-oo-concepts.md#abstract-class-vs-interface). |
| **Atomic / perfect cohesion** | A single, *irreducible* task that cannot be decomposed further. | The theoretical ceiling above functional. |
| **Object cohesion** (note) | Informal OO restatement: a class is cohesive when its methods all operate on its *own* state. | The practical target for [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask) objects; measured by [LCOM](b-07-oo-design-metrics.md#lack-of-cohesion-of-methods-lcom). |

### 🚩 Flagship: climbing from Logical to Functional cohesion

Here's a reporting service stuck at **logical cohesion** (rung 2): every "report thing" lives in one class, and a mode flag selects which — the tell-tale `switch` on a category. Notice the class knows about PDFs, CSVs, *and* emails; three reasons to change wear one coat.

```csharp
// 🚨 LOGICAL cohesion: one class, many unrelated jobs, selected by a flag.
public sealed class ReportService
{
    public byte[] Handle(ReportRequest r, int mode) => mode switch
    {
        1 => RenderPdf(r),        // formatting concern
        2 => RenderCsv(r),        // a DIFFERENT formatting concern
        3 => EmailReport(r),      // a delivery concern — not even the same category!
        _ => throw new ArgumentOutOfRangeException(nameof(mode))
    };

    private byte[] RenderPdf(ReportRequest r) { /* ... */ return []; }
    private byte[] RenderCsv(ReportRequest r) { /* ... */ return []; }
    private byte[] EmailReport(ReportRequest r) { /* ... */ return []; }
}
```

The `mode` flag is also **control coupling** (see the next ladder) — the two smells travel together. Now split by *task* so each type is **functionally cohesive**: rendering is one job with a stable seam, delivery is another. The flag vanishes because the *type* carries the intent.

```csharp
// ✅ FUNCTIONAL cohesion: each type does exactly one well-defined task.
public interface IReportRenderer { byte[] Render(ReportRequest r); }   // one job: produce bytes

public sealed class PdfRenderer : IReportRenderer { public byte[] Render(ReportRequest r) { /* ... */ return []; } }
public sealed class CsvRenderer : IReportRenderer { public byte[] Render(ReportRequest r) { /* ... */ return []; } }

// Delivery is a separate task with its own home — not smuggled into the renderer.
public sealed class ReportMailer(IEmailGateway email)
{
    public void Send(ReportRequest r, IReportRenderer renderer) => email.Send(renderer.Render(r));
}
```

**Takeaway:** the climb from logical → functional is almost always the same move — *stop selecting behavior with a flag, start selecting it with a type* — which is exactly why [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) and [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) are the workhorses of raising cohesion. You didn't add code; you gave each reason-to-change its own address.

> 🦀 **Rust note:** the same split is idiomatic with a trait (`trait ReportRenderer { fn render(&self, r: &ReportRequest) -> Vec<u8>; }`) and separate structs, or an `enum ReportFormat { Pdf, Csv }` matched exhaustively. The `int mode` / stringly-typed dispatch that breeds logical cohesion is exactly what Rust's type system nudges you away from.

---

## The Coupling Ladder

**Coupling** measures how strongly one module depends on another — how much a change *over there* forces a change *over here*. It's the force [DIP](b-01-solid.md#dependency-inversion-principle-dip), [GRASP's Low Coupling](b-02-grasp.md#low-coupling), and the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) all fight. Same origin as cohesion (Constantine), same worst → best shape:

| # | Coupling type | What's shared across the seam | 🚨 Smell you'll see | 🔧 Loosen toward… |
| --- | --- | --- | --- | --- |
| 1 | **Content** (worst) | One module reaches *inside* another's internals | Reflection into privates; child touching a base's private state | Respect the public interface; hide internals 💀 |
| 2 | **Common** | Shared *global mutable* state | A global config/singleton everyone writes | Inject the dependency; scope the state |
| 3 | **External** | An externally-imposed *format/protocol/device* | Both modules hard-code a wire layout | Isolate behind an [adapter](../part-c-design-patterns/c-02-structural.md#adapter) at the boundary |
| 4 | **Control** | A *flag* that steers the callee's flow | `render(data, isPdf: true)` | Split methods, or use [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) |
| 5 | **Stamp** | A *whole record* when one field would do | Passing `Order` to a fn that reads `order.Id` | Narrow the parameter to what's used |
| 6 | **Data** | Only *elementary* parameters | `total(price, qty)` — healthy default 👍 | You're basically there |
| 7 | **Message** (loosest) | Only a *stable interface / messages* | Talk via an interface, know nothing of internals 📨 | The goal |

**Beyond the ladder: other axes of coupling.** The seven rungs above are the classic *structured-design* scale. Real systems also exhibit couplings that don't sit on that single line — they're separate axes, several only visible at runtime or across the commit history. These are NEW to the reference (b-03 stops at the seven):

| Axis | What it is | Why it bites | Tame it with… |
| --- | --- | --- | --- |
| **Subclass (inheritance) coupling** | A child bound to its parent's *implementation* details, not just its contract. | The [fragile base class](b-00-oo-pillars-in-practice.md#inheritance): a base tweak silently breaks children. | [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance); depend on interfaces |
| **Temporal coupling** (Fowler, runtime) | Two calls bound because they *must happen in a certain order* (`open()` then `read()`) — distinct from temporal *cohesion*. | Reorder and it compiles but breaks; invisible in the signature. | [Connascence of Execution](#connascence-full-reference) fixes: [typestate / invariants](b-04-principles-and-heuristics.md#invariants) |
| **Dynamic coupling** | Coupling that only manifests at *run time* under dynamic binding / deep inheritance (Arisholm et al., 2004). | Static metrics under-count it, so it hides from tools. | Prefer shallow hierarchies; measure at runtime |
| **Semantic coupling** | Conceptual similarity via *shared identifiers / comments* — no direct call, but the concepts are entangled. | Two files "about the same thing" drift apart silently. | Name and colocate the shared concept explicitly |
| **Logical / evolutionary (change) coupling** | Files that *historically change together* across releases, even with no code link. | Reveals a hidden dependency your architecture doesn't show. | [Common Closure Principle](b-06-package-and-module-principles.md#common-closure-principle-ccp): package co-changing code together |

Two more couplings are measured at the *package* level and get their full treatment in the metrics file: **afferent coupling (Ca)** — how many modules depend *on* you — and **efferent coupling (Ce)** — how many you depend on. They're listed here for completeness but their home (with the `Instability = Ce / (Ca + Ce)` formula) is [b-07 → Afferent and Efferent Coupling](b-07-oo-design-metrics.md#afferent-and-efferent-coupling-ca-ce). Runtime binding intensity is quantified by [CBO](b-07-oo-design-metrics.md#coupling-between-objects-cbo).

### 🚩 Flagship: Control coupling → Message / Data coupling

**Control coupling** is the boolean (or magic-int) that reaches across a seam to *steer* the callee. Here a dispatcher tells a sender *how to send* by passing a channel code — the caller now knows the callee's internal branches, and every new channel edits this method.

```csharp
// 🚨 CONTROL coupling: an int steers the callee's internal flow; caller knows all its branches.
public sealed class Notifier
{
    public void Notify(string userId, string message, int channel)
    {
        if (channel == 0)       SendEmail(userId, message);
        else if (channel == 1)  SendSms(userId, message);
        else if (channel == 2)  SendPush(userId, message);   // add a channel ⇒ edit this method
        else throw new ArgumentOutOfRangeException(nameof(channel));
    }
    // ...three private senders, all welded into one class...
}

// A caller three modules away, silently fragile:
notifier.Notify("u-42", "Shipped!", 1);   // 1 == SMS? who knows — magic control flag 😱
```

Weaken it two ways at once: replace the steering flag with a **polymorphic seam** (message coupling — the caller depends only on a stable interface) and pass only the **elementary data** each channel needs (data coupling). Adding a channel is now a *new class*, not an edit to a shared `if`-ladder.

```csharp
// ✅ MESSAGE coupling: caller depends on a stable interface, not the callee's branches.
public interface INotificationChannel { void Send(UserId user, string message); }   // the message

public sealed class EmailChannel : INotificationChannel { public void Send(UserId u, string m) { /* ... */ } }
public sealed class SmsChannel   : INotificationChannel { public void Send(UserId u, string m) { /* ... */ } }

// DATA coupling: the dispatcher forwards only what's needed; it no longer knows *how* delivery works.
public sealed class Notifier(IEnumerable<INotificationChannel> channels)
{
    public void Notify(UserId user, string message)
    {
        foreach (var channel in channels) channel.Send(user, message);   // no flag, no branches
    }
}
```

**Takeaway:** control coupling is a flag *pretending* to be data. The cure is to let the *type system* carry the decision (message coupling) and hand each collaborator only the fields it uses (data coupling). This is the coupling-side twin of the cohesion flagship above — the same `switch`/flag was hurting *both* gauges, and the same polymorphic refactor fixed both. That's [Lens 7](../00-start-here/00-03-the-decomposition-method.md) in miniature: cohesion and coupling move together.

---

## Connascence: Full Reference

[b-03](b-03-cohesion-coupling-connascence.md#connascence) introduced connascence — Meilir Page-Jones' precise vocabulary for *what kind* of change binds two elements — and its governing law:

> ⚖️ **Strength × Distance = Pain.** A *strong* form is tolerable when the two elements are *local* (same method); the same form is agony when they're *far apart* (different services). You assess three dimensions together: **strength** (how hard to refactor — the form's rank), **degree** (how many elements are bound), and **locality** (how far apart they live). The goal is never "eliminate" — code must agree on things — it's **(a) weaken the form** and **(b) shrink the distance.**

This section is the *complete lookup table*. All nine forms, split **static** (visible in source, a compiler or careful reader can find it) vs **dynamic** (emerges only at runtime), ordered weakest → strongest, each paired with the concrete move that weakens it:

| Form | Class | Strength | Canonical example | 🔧 Weaken it by… |
| --- | --- | --- | --- | --- |
| **Name (CoN)** | static | weakest ✅ | Callers must agree on `Order.Total`'s name | Nothing to fix — IDE rename handles it |
| **Type (CoT)** | static | weak | Callers must agree a param is `long` not `int` | Compiler enforces it; keep types explicit |
| **Meaning / Convention (CoM)** | static | medium | `status == 2` means "shipped" (magic value) | CoM → CoN: replace magic values with an `enum` |
| **Position (CoP)** | static | medium-high | `new DateRange(start, end)` — swap same-typed args | CoP → CoN/CoT: named args, or distinct newtypes |
| **Algorithm (CoA)** | static | strongest static | Client & server must hash *identically* | Extract the one algorithm into a shared, single-owner unit |
| **Execution (CoE)** | dynamic | strong | Must call `.init()` before `.start()` | CoE → CoT: [typestate / guarded constructors](b-04-principles-and-heuristics.md#invariants) |
| **Timing (CoTiming)** | dynamic | strong | Two threads must (not) overlap — a race 🏎️💥 | Locks, channels; in Rust, `Send`/`Sync` at compile time |
| **Value (CoV)** | dynamic | very strong | A range's min ≤ max; a total = sum of parts | Encapsulate the invariant in one type that guards it |
| **Identity (CoI)** | dynamic | strongest 🔒 | Two parts must hold the *same instance*, not equal copies | Centralize ownership; pass one reference / an id + lookup |

**Reading the table in practice.** Every weakening move is the *same idea* seen from a different angle: **push a strong/invisible form down toward Name or Type, where the compiler polices it, and keep whatever remains local.** Magic value → enum (CoM→CoN). Positional args → distinct types (CoP→CoT). "Call in the right order" → a type that doesn't *have* the method until you've earned it ([typestate](b-04-principles-and-heuristics.md#invariants), CoE→CoT). The nastiest dynamic forms — Timing and Identity — are the ones you most want *local*, because distance multiplies their pain fastest. (Rust's borrow checker and `Send`/`Sync` traits, covered in [b-03](b-03-cohesion-coupling-connascence.md#connascence), turn Timing connascence into a *compile error* — the ultimate weakening.)

### 🚩 Flagship: weakening Connascence of Algorithm

CoA is the strongest *static* form and the one b-03 left abstract, so here's the concrete crime: two modules — a token *signer* and a token *verifier* — each carry their own copy of the hashing recipe. They're connascent of **algorithm**: change the recipe in one place and the other silently rejects every token, and the bug lives *at a distance* (two files, maybe two services).

```csharp
// 🚨 Connascence of Algorithm: the hashing recipe is duplicated. Both sides MUST agree, byte-for-byte.
public sealed class TokenIssuer
{
    public string Sign(string payload) =>
        Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(payload + "|v1")));  // recipe copy #1
}

public sealed class TokenChecker
{
    public bool Verify(string payload, string sig) =>
        sig == Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(payload + "|v1")));  // recipe copy #2 😱
}
```

Weaken it by giving the algorithm **one owner**. Now the recipe exists in exactly one place; both sides are merely connascent of that unit's *name* (CoN) — the weakest form — and a change can't desync them because there's nothing to keep in sync.

```csharp
// ✅ CoA → CoN: one authoritative home for the algorithm. Both sides depend on its NAME, not a copy.
public sealed class TokenSignature
{
    private const string Version = "|v1";
    public string Compute(string payload) =>
        Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(payload + Version)));
}

public sealed class TokenIssuer(TokenSignature sig)  { public string Sign(string p) => sig.Compute(p); }
public sealed class TokenChecker(TokenSignature sig) { public bool Verify(string p, string s) => s == sig.Compute(p); }
```

**Takeaway:** this is [DRY](b-04-principles-and-heuristics.md#dry-kiss-yagni) stated in connascence terms — *one authoritative representation of a piece of knowledge* is precisely "collapse CoA to CoN." The knowledge (the recipe) got a single home ([Information Expert](b-02-grasp.md#information-expert)), so the strong, distant binding became a weak, local one. Note the honest caveat: DRY the *knowledge*, not coincidental look-alikes — two recipes that merely *rhyme* today aren't connascent and shouldn't be merged.

---

## Contranascence

The final gauge is connascence's mirror image. **Contranascence** (also Page-Jones) is the requirement that elements must **differ** rather than agree — the constraint that two things must *not* collide. 🪞 Where connascence says "these must stay the same," contranascence says "these must stay distinct."

You meet it constantly, usually without naming it:

- **Name collisions in a scope** — two `using`/`import`ed types with the same name, two methods whose overloads must have distinguishable signatures, two enum members that must not share a value. The compiler's "ambiguous reference" error *is* violated contranascence.
- **Namespaces & modules** exist largely to *manage* contranascence: they let identical short names coexist by keeping them in distinct scopes, so `Report.Csv.Writer` and `Report.Pdf.Writer` don't clash.
- **Unique keys / IDs** — two [entities](b-04-principles-and-heuristics.md#value-vs-entity) that must have different identifiers; a violated uniqueness constraint is a contranascence failure at the data layer.

The same `strength × distance` intuition applies, inverted: contranascence hurts most when the required difference is spread wide and enforced by convention rather than a mechanism. The fix is the same *kind* of move as weakening connascence — **make the machine enforce the difference**: distinct types instead of two `int` codes, a namespace instead of a naming convention, a unique constraint instead of "please don't reuse this id." When you catch yourself writing a comment like *"don't name anything else this"*, you've found contranascence begging for a scope that enforces it — a job the [package principles](b-06-package-and-module-principles.md#common-reuse-principle-crp) in the next lesson take up in earnest.

## 🎁 Takeaways

- **The Cohesion Ladder** runs coincidental → functional (7 ordinal rungs), plus **informational**, **atomic/perfect**, and the OO "object cohesion" note. Recognize the low rungs by their smell (`Utils`, flag-driven `switch`, `startup()`), then re-home each method to the type that owns its data.
- **The Coupling Ladder** runs content → message (7 rungs), and real systems add orthogonal axes: **subclass, temporal (runtime), dynamic, semantic, and logical/evolutionary** coupling. Afferent/efferent (Ca/Ce) are measured at the package level — their home is [b-07](b-07-oo-design-metrics.md#afferent-and-efferent-coupling-ca-ce).
- **Connascence: Full Reference** — five static forms (Name, Type, Meaning, Position, Algorithm) and four dynamic (Execution, Timing, Value, Identity), weakest → strongest. Every fix is the same idea: **push the form down toward Name/Type (compiler-checked) and keep it local.**
- **Contranascence** is the complement: elements that must *differ*. Manage it with mechanisms (distinct types, namespaces, unique constraints), not comments.
- The recurring lesson across all three: the *same* flag-driven `switch` hurt cohesion **and** coupling, and the *same* polymorphic refactor fixed both — because these gauges move together. That's why [Lens 7 (Forces Check)](../00-start-here/00-03-the-decomposition-method.md) reads all three at once.

Next: zoom out from classes to **packages** — the six Uncle Bob principles (REP, CCP, CRP, ADP, SDP, SAP) and the Main Sequence that govern how modules depend on one another. 📦

---

[← Prev: Principles & Heuristics](b-04-principles-and-heuristics.md) · **B · OO Foundations → Cohesion, Coupling & Connascence — Complete Reference** · [Next: Package & Module Principles →](b-06-package-and-module-principles.md)
