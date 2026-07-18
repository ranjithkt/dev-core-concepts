---
title: "Package & Module Principles"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-06"
summary: "SOLID, one level up. Uncle Bob's six component principles — REP/CCP/CRP (the cohesion triangle that decides what goes inside a package) and ADP/SDP/SAP (the coupling rules for how packages depend on each other) — plus the Main Sequence, the balance line between abstractness and stability, with its Zone of Pain and Zone of Uselessness."
---

[← Prev: Cohesion, Coupling & Connascence — Complete Reference](b-05-cohesion-coupling-and-connascence-complete.md) · **B · OO Foundations → Package & Module Principles** · [Next: OO Design Metrics →](b-07-oo-design-metrics.md)

# 📦 Package & Module Principles

Everything so far has been about *classes*. [SOLID](b-01-solid.md) shaped the class. [GRASP](b-02-grasp.md) assigned its responsibilities. [Cohesion, coupling & connascence](b-05-cohesion-coupling-and-connascence-complete.md) measured the bindings between classes. But real systems aren't shipped as loose classes — they're shipped as **packages**: a .NET assembly, a Java JAR, a Rust crate, an npm module, a Python package. A releasable, versioned, deployable *unit*. 🚚

And here's the thing nobody tells you when you learn SOLID: **all the same questions come back, one level up.** Which classes belong in the same package? Which package should depend on which? Which packages should be abstract? These aren't answered by "high cohesion, low coupling" said louder — they have their own named principles, laid down by Robert C. Martin in [*The Principles of OOD*](http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod) and *Agile Software Development: Principles, Patterns, and Practices* (2002), later refined in *Clean Architecture* (2017).

There are six, and they split cleanly into two trios:

- **The cohesion triangle — what goes *inside* a package** (REP, CCP, CRP). These three pull *against* each other; you're always trading between them. 🔺
- **The coupling rules — how packages *relate*** (ADP, SDP, SAP). These govern the shape of the dependency graph.

And then one diagram — **the Main Sequence** — ties the coupling rules into a single picture with two zones you never want to live in. Let's climb the ladder from class to component. 🪜

---

## Release-Reuse Equivalency Principle (REP)

> **"The granule of reuse is the granule of release."** — Robert C. Martin

You cannot reuse code you cannot *release*. 📦 If I want to reuse your date-handling library, I need a version number, a changelog, and the promise that `2.1.0` won't silently become something else under my feet. That machinery — a tracked release, semantic versioning, release notes — only exists at the *package* level, never for a lone class you copy-pasted from a gist.

So REP says: **the things you group into a package must form a coherent whole that makes sense to release *together*.** A user adopts the *whole* package or none of it. That means the classes inside should share a theme, a purpose, an audience — you shouldn't have to explain why the JSON parser and the SMTP client ship in the same box. If they'd be *versioned* independently by their users, they *are* separate packages.

REP is the reusability pull: it argues for grouping by "what gets adopted and versioned as one." Hold that thought — it's about to fight with the next two.

---

## Common Closure Principle (CCP)

> **"Classes that change together are packaged together."** — Robert C. Martin

This is the **[Single Responsibility Principle](b-01-solid.md#single-responsibility-principle-srp) for packages.** SRP said a *class* should have one reason to change; CCP says a *package* should have one reason to change. Gather into a single package the classes that change for the **same reasons at the same times**, and keep out the ones that change for *different* reasons.

Why? Because change is the enemy of release. 🎯 If a single new requirement forces edits across five packages, you now have five packages to re-validate, re-version, and re-deploy — for *one* change. CCP minimizes that blast radius: ideally a given change touches *one* package. This is [high cohesion](b-05-cohesion-coupling-and-connascence-complete.md#the-cohesion-ladder) measured by the axis that actually costs you money — **the axis of change**.

CCP is an *inclusive* force: it pulls related-by-change classes *into* the package, making packages **larger**. 📈

---

## Common Reuse Principle (CRP)

> **"Classes that are used together are packaged together."** — Robert C. Martin

This is the **[Interface Segregation Principle](b-01-solid.md#interface-segregation-principle-isp) for packages.** ISP said don't force a client to depend on methods it doesn't use; CRP says don't force a client to depend on *classes* — or worse, whole *packages* — it doesn't use.

The sharp edge: **a dependency on a package is a dependency on *everything* in it.** 🪤 When you `import` a package to use one class, you've transitively taken on all its other classes *and their dependencies*. When any of that unused baggage changes and ships a new version, *you* get forced into a re-release even though the part you use never moved. So CRP says: split packages so that consumers pull in *only* things they actually use together. Classes that aren't reused together don't belong together.

CRP is an *exclusive* force: it pushes not-used-together classes *out*, making packages **smaller**. 📉

### 🔺 The tension triangle

Now watch the collision. **CCP makes packages bigger** (pull in everything that changes together). **CRP makes packages smaller** (kick out everything not used together). **REP** wants coherent, releasable-as-one units. You *cannot* maximize all three at once — Martin drew this as a literal tension triangle, and every package sits somewhere inside it:

| Vertex | Pull | Optimizes for | Neglecting it costs you… |
| --- | --- | --- | --- |
| **REP** | group by "released & adopted as one" | **reusability** | incoherent packages nobody wants to depend on |
| **CCP** | group by "changes together" | **maintainability** | a change ripples across many packages |
| **CRP** | split by "used together" | **avoiding useless deps** | needless re-releases from unused baggage |

The practical read: **young projects lean toward CCP** — you optimize for *developability*, keeping things together so changes are easy, tolerating a bit of unused baggage. **Mature, widely-reused libraries drift toward REP/CRP** — once people *depend* on you, minimizing their pain (spurious versions, fat dependencies) matters more than your convenience. There's no "correct" point; the skill is knowing *which force should win right now* — the same balancing act as [Lens 7](../00-start-here/00-03-the-decomposition-method.md) at class scale, replayed at component scale. ⚖️

---

## Acyclic Dependencies Principle (ADP)

> **"Allow no cycles in the package dependency graph."** — Robert C. Martin

This is the flagship, because it's the one whose violation *stops your build cold*. The package dependency graph must be a **DAG** — a directed *acyclic* graph. No cycles. Ever. 🚫🔄

Why so absolute? A cycle means the packages in it are, functionally, **one giant package wearing several nametags.** If `Orders` depends on `Billing` and `Billing` depends back on `Orders`, you cannot build, test, version, or reason about either one in isolation — a change to either forces both to be rebuilt and re-released. Martin calls the daily experience of this "the morning-after syndrome": you come in, someone changed a package upstream in the cycle, and *nothing compiles.* ☠️ Cycles also make dependencies *transitively total* — through the loop, everything eventually depends on everything.

Here's a cycle in the wild. `Orders.Order` charges itself through `Billing`, and `Billing.Invoicer` reaches back into the order to mark it paid:

```csharp
// 📦 Orders ──────────►  📦 Billing     Order.Checkout() calls Invoicer.Charge()
// 📦 Orders ◄──────────  📦 Billing  💥  Invoicer.Charge() calls order.MarkPaid()  → CYCLE

// 📦 Billing
public sealed class Invoicer
{
    public void Charge(Orders.Order order)   // 💥 Billing now depends on Orders
    {
        /* ...take payment... */
        order.MarkPaid();                     // ...then reaches back into it
    }
}
```

`Orders → Billing → Orders`. The two packages are welded together. There are **two ways to cut the loop**, and both are things you already know from Part B, applied at package scale.

**Fix 1 — invert the back-edge with [DIP](b-01-solid.md#dependency-inversion-principle-dip).** `Billing` shouldn't know the concrete `Order`; it only needs *"something payable I can mark paid."* Define that abstraction **inside Billing**, and let `Order` implement it. The arrow from `Billing → Orders` disappears:

```csharp
// 📦 Billing — depends only on an abstraction it OWNS.
public interface IPayable
{
    decimal Total { get; }
    void MarkPaid();
}

public sealed class Invoicer
{
    public void Charge(IPayable payable)   // ✅ no mention of Orders anymore
    {
        /* ...take payment... */
        payable.MarkPaid();
    }
}

// 📦 Orders — implements Billing's abstraction. The dependency edge flipped.
public sealed class Order : IPayable
{
    public decimal Total { get; private set; }
    public void MarkPaid() { /* ... */ }
    public void Checkout(Invoicer invoicer) => invoicer.Charge(this);
}
```

Now the graph is `Orders → Billing`, full stop. Acyclic. ✅ This is [DIP](b-01-solid.md#dependency-inversion-principle-dip) and the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) doing the exact same job they do inside a codebase — pointing the source-code dependency *against* the flow of control by inserting an abstraction at the seam.

**Fix 2 — extract a new package.** If *both* directions carry real weight, lift the shared abstractions (`IPayable`, and perhaps an `ICharger`) into a new, more abstract package — say `Payments.Abstractions` — that *both* `Orders` and `Billing` depend on. The cycle `A ⇄ B` becomes a tidy `A → C ← B`. You've traded one bad edge for a new, stable, abstract node — which, as SDP and SAP are about to show, is exactly where abstractions *should* live.

**🦀 Rust angle — the compiler enforces ADP for you.** Cargo flat-out *refuses* to compile a dependency cycle between crates: `error: cyclic package dependency`. You literally cannot ship the violation. The break is identical — put a `trait Payable` in a lower/shared crate and `impl Payable for Order` in the higher one, or carve out a dedicated `payments-contracts` crate. Where C# and Java rely on discipline (and tools like NDepend/JDepend to *detect* cycles after the fact), Rust makes the acyclic graph a **compile-time invariant** at the crate boundary. Cross-reference this with [layering & dependency principles](../part-a-layering/a-06-layering-and-dependency-principles.md), where the same acyclic-direction idea governs whole architectural layers.

---

## Stable Dependencies Principle (SDP)

> **"Depend in the direction of stability."** — Robert C. Martin

Some packages are *hard to change* — not because the code is bad, but because **a lot of things depend on them.** Move a widely-depended-upon package and you shatter all its dependents; that responsibility makes it *stable* (in the sense of "immovable," not "high-quality"). Packages nothing depends on are *unstable* — free to change without hurting anyone.

SDP says: **only depend on packages that are more stable than you are.** Your volatile, easy-to-change packages should point *toward* the solid, hard-to-change ones — never the reverse. A stable core package that reached out and depended on a flighty, frequently-edited one would inherit all that instability, defeating the point of being stable.

Martin quantifies "stability" with **Instability**, `I = Ce / (Ce + Ca)`, where `Ca` (afferent couplings) counts who depends on you and `Ce` (efferent couplings) counts who you depend on. `I = 0` is maximally stable (everyone depends on you, you depend on no one); `I = 1` is maximally unstable. SDP then reads simply: **`I` should *decrease* in the direction you depend** — each package depends only on packages with a lower `I`. The full computation of `Ca`, `Ce`, and `I` lives in [OO Design Metrics](b-07-oo-design-metrics.md#instability-i); here it's enough to know the gradient must always slope *down* toward stability.

---

## Stable Abstractions Principle (SAP)

> **"A package should be as abstract as it is stable."** — Robert C. Martin

SDP has a trap built into it. If stable packages are where everyone's dependencies pile up, and stable packages are *hard to change*, then a stable package full of **concrete** classes is a disaster — rigid *and* impossible to extend without editing it (and editing it breaks everyone). 😱

SAP is the escape hatch: **abstractness should rise with stability.** A stable package should be **abstract** — mostly interfaces and abstract types — so it can be *extended* without being *modified*. That's just the [Open-Closed Principle](b-01-solid.md#open-closed-principle-ocp) and [DIP](b-01-solid.md#dependency-inversion-principle-dip) at package scale: depend on a stable *abstraction*, and add new concrete behavior in the volatile packages that implement it. Conversely, an *unstable* package is free to be *concrete* — nobody depends on it, so changing its details is cheap.

Martin measures abstractness as **`A = abstract types / total types`**, from `0` (fully concrete) to `1` (fully abstract) — again, computed in [b-07](b-07-oo-design-metrics.md#abstractness-a). SDP arranges packages by stability; SAP says abstractness should track that stability. Put those two ideas on the same graph and you get the payoff diagram of the whole lesson.

---

## The Main Sequence

Plot every package as a point: **Instability `I` on the x-axis** (0 = rock-solid, 1 = free-floating), **Abstractness `A` on the y-axis** (0 = all concrete, 1 = all abstract). SDP + SAP together say the *good* packages fall along one diagonal line — the one where **`A + I = 1`**. Martin named it the **Main Sequence**, borrowing the term from the Hertzsprung–Russell diagram where healthy stars live on their own diagonal. ⭐

```text
Abstractness (A)
 1 │(0,1) ●                                    ● (1,1)
   │ stable & abstract ╲                       ZONE OF
   │  (a good core)      ╲                     USELESSNESS
   │                       ╲   the             abstract, but
   │                         ╲  Main Sequence  nobody depends
   │                           ╲  A + I = 1     on it 🗑️
   │            D = distance ●    ╲
   │            from the line       ╲
   │  ZONE OF                         ╲
   │  PAIN                              ╲  concrete & unstable
 0 │(0,0) ● stable & concrete 😖          ╲ ● (1,0)  (a good detail)
   └────────────────────────────────────────────► Instability (I)
   0                                              1
```

The two corners *off* the line are the places you never want a package to live:

- **🔴 Zone of Pain — bottom-left `(0,0)`: stable *and* concrete.** Loads of things depend on it (stable), yet it's full of concrete detail (can't extend without editing). Every change is agony because it ripples everywhere and there's no abstract seam to extend through. Classic residents: a concrete "utils" grab-bag everyone imports, or a **database schema** — maximally depended-upon, maximally concrete, and infamously painful to change. (Some things live here unavoidably — a schema is a schema — which is why the zone is a *warning*, not a *law*.)
- **🟡 Zone of Uselessness — top-right `(1,1)`: abstract *and* unstable.** Abstractions that nothing depends on. Dead interfaces, speculative base classes with zero implementers, [YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni) abstractions that never found a caller. Harmless-looking, but pure dead weight. 🗑️

The distance from the line is a real metric: **`D = |A + I − 1|`**. `D ≈ 0` means a package is well-balanced (stable-and-abstract, *or* unstable-and-concrete); a large `D` means it's drifting into a danger zone. Computing `D` (and Ca/Ce/I/A) across a codebase is the job of [OO Design Metrics](b-07-oo-design-metrics.md#distance-from-the-main-sequence-d), where you'll see it plotted for real.

**When it's over-applied:** `D = 0` is a *guide star*, not a religion. 🌟 Perfectly legitimate packages sit off the line: your application's **composition root / `main`** is deliberately concrete *and* unstable (`I ≈ 1, A ≈ 0`) — it wires everything and changes constantly, and that's correct. A pure configuration or constants package may be stable and concrete by nature. Use `D` to *find surprises* — "why is this widely-depended-upon package a pile of concrete classes?" — not to chase a leaderboard of zeros. The metric points; your judgment decides.

---

## 🧵 Two trios and one diagram

Zoom out and the whole lesson is **SOLID, promoted from classes to components** — the same forces you already trust, measured on the units you actually ship:

| Principle | One-liner | Class-level echo | Force |
| --- | --- | --- | --- |
| **REP** | reuse granule = release granule | (packaging itself) | coherent, versionable units |
| **CCP** | classes that change together, package together | [SRP](b-01-solid.md#single-responsibility-principle-srp) | ⬆️ bigger (by change) |
| **CRP** | classes used together, package together | [ISP](b-01-solid.md#interface-segregation-principle-isp) | ⬇️ smaller (by usage) |
| **ADP** | no cycles in the dependency graph | [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) | keep the graph a DAG |
| **SDP** | depend toward stability | (stability gradient) | arrows point down `I` |
| **SAP** | as abstract as it is stable | [OCP](b-01-solid.md#open-closed-principle-ocp) + [DIP](b-01-solid.md#dependency-inversion-principle-dip) | abstractness tracks stability |
| **The Main Sequence** | `A + I = 1`; avoid the two zones | — | balance abstractness vs stability |

The top three (REP/CCP/CRP) fight over *what goes inside a package* — a tension triangle with no universal answer, only the right trade for *this* project's stage. The bottom three (ADP/SDP/SAP) govern *how packages point at each other* — acyclic, down the stability gradient, and abstract-where-stable — and collapse into the Main Sequence's single, checkable picture. Cohesion decides the boxes; coupling decides the arrows; the Main Sequence tells you whether the whole graph is healthy. 🩺

> 🧠 The meta-lesson of Part B, one final time: **good design is never "maximize X."** Inside a class it was cohesion vs coupling; across packages it's CCP vs CRP, and stability vs abstractness. You don't win by cranking a dial to 11 — you win by knowing which force should win *right now*.

## 🎁 Takeaways

- **Packages are the unit of release** — so the same SOLID questions return one level up, with their own six principles.
- **The cohesion triangle (what goes inside):** **REP** (reuse = release granule), **CCP** = [SRP](b-01-solid.md#single-responsibility-principle-srp) for packages (group by *change*, ⬆️ bigger), **CRP** = [ISP](b-01-solid.md#interface-segregation-principle-isp) for packages (split by *usage*, ⬇️ smaller). They pull against each other — young projects favor CCP, mature libraries favor REP/CRP.
- **ADP — no cycles, ever.** A cycle fuses packages into one un-releasable blob ("the morning after"). Break it with [DIP](b-01-solid.md#dependency-inversion-principle-dip) (invert the edge via an abstraction) or by extracting a shared abstract package. Rust's Cargo enforces this at compile time. 🦀
- **SDP — depend toward stability:** point dependencies *down* the instability gradient (`I = Ce/(Ce+Ca)`), never up.
- **SAP — as abstract as it is stable:** stable packages must be abstract (OCP/DIP at scale) so they extend without breaking their many dependents.
- **The Main Sequence (`A + I = 1`):** avoid the **Zone of Pain** (stable + concrete, e.g. a DB schema) and the **Zone of Uselessness** (abstract + unused). `D = |A + I − 1|` measures the drift — computed in [b-07](b-07-oo-design-metrics.md#distance-from-the-main-sequence-d) — but it's a compass, not a scoreboard (your `main` is *meant* to be concrete and unstable).

*Sources: Robert C. Martin, [*The Principles of OOD*](http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod); *Agile Software Development: Principles, Patterns, and Practices* (Prentice Hall, 2002); *Clean Architecture* (Prentice Hall, 2017); [Software package metrics](https://en.wikipedia.org/wiki/Software_package_metrics) (Wikipedia).*

---

[← Prev: Cohesion, Coupling & Connascence — Complete Reference](b-05-cohesion-coupling-and-connascence-complete.md) · **B · OO Foundations → Package & Module Principles** · [Next: OO Design Metrics →](b-07-oo-design-metrics.md)
