---
title: "OO Relationships"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-10"
summary: "The UML class-relationship grammar for reading and drawing class diagrams — Association, Aggregation, Composition, Dependency, Generalization, Realization, and the Multiplicity/Navigability that decorate them — each with its arrow, its ownership/lifetime semantics, and a tiny code shape."
---

[← Prev: Object Calisthenics](b-09-object-calisthenics.md) · **B · OO Foundations → OO Relationships** · [Next: Supporting OO Concepts →](b-11-supporting-oo-concepts.md)

# 🔗 OO Relationships

If [the pillars](b-00-oo-pillars-in-practice.md) are the physics of objects, this lesson is the **grammar of the lines between them**. 🧱 In our [software-city](../00-start-here/00-02-the-big-picture-map.md) world, classes are buildings — and buildings are useless in isolation. What makes a city is the *connective tissue*: the roads people walk (uses-a), the utility lines that plumb one building into another (has-a), and the deeds that say "this wing legally belongs to that estate and gets demolished with it" (owned has-a). UML class diagrams draw exactly that tissue, and each kind of connection has its own **arrow**.

This is a **dictionary** entry, not a tutorial: come here to look up *which arrow means what*, then jump to a worked case (Part E) or the principle that governs it. Every relationship below gets four things — **what it means**, **the notation** (the arrowhead/line — described in text so you can draw it on a whiteboard), the **ownership/lifetime** it implies, and a **tiny code shape**. Two of them — **Aggregation vs Composition** and **Generalization vs Realization** — are the classic confusions, so those get full, traceable C# contrasts. 🚩

Reading a class diagram is a **Lens 3** (layers & dependencies) and **Lens 5** (responsibilities & role names) skill from the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md): the arrows *are* the dependencies, and their direction is the one thing a diagram can lie to you about if you draw them wrong.

## The cheat sheet 📋

| Relationship | Line + arrowhead | Family | Ownership / lifetime | Code shape |
| --- | --- | --- | --- | --- |
| **Association** | solid line (open arrow if navigable) | uses-a (standing) | none implied — just "knows" | a stored field/reference |
| **Aggregation** | solid line, **hollow diamond** at the whole | has-a (shared) | parts live independently; shared | a collection handed in |
| **Composition** | solid line, **filled diamond** at the whole | has-a (owned) | parts die with the whole; exclusive | parts created & owned inside |
| **Dependency** | **dashed** line, open arrow → supplier | uses-a (transient) | none — momentary use | a parameter / return / local |
| **Generalization** | solid line, **hollow triangle** → parent | is-a (subtype) | n/a (type relationship) | `class Sub : Base` |
| **Realization** | **dashed** line, **hollow triangle** → interface | behaves-as-a | n/a (contract relationship) | `class C : IFoo` |
| **Multiplicity / Navigability** | numbers + arrows *on* an association end | modifier | decorates the above | `1` ↔ `0..*`, arrow = traversable |

**The diamond sits on the WHOLE; the triangle points at the more GENERAL type.** Get those two anchors right and you can read 90% of any class diagram.

## The three "a-word" families 🧭

Almost every relationship collapses into one of four everyday phrasings — memorize these and the arrows follow:

- **is-a** → **Generalization** (`SavingsAccount` *is an* `Account`). Subtyping.
- **has-a** → **Aggregation** (shared: a `Playlist` *has* `Song`s that also live elsewhere) vs **Composition** (owned: an `Order` *has* `OrderLine`s that exist only inside it). The lifetime is the whole ballgame.
- **uses-a** → **Association** (a *standing* link it keeps — a stored reference) vs **Dependency** (a *transient* touch — a method argument it forgets afterwards).
- **behaves-as-a / can-do** → **Realization** (`SqlStore` *can behave as* an `IStore`). It's is-a's contract-only cousin: same triangle, dashed line, zero inherited guts.

Everything else on the diagram is decoration (multiplicity, navigability, role names) hung on those links.

## Association

🎯 **One-liner:** a *standing* structural link — object A **knows** object B and keeps a reference to reach it.

**What it means:** the most general object-to-object connection. If a `Customer` object can get to its `Address` object whenever it likes (because it holds one), that's an association. Aggregation and composition are just associations with an ownership diamond added; plain association makes no lifetime claim at all.

**Notation:** a **solid line** between the two classes. Add an **open arrowhead** on one end to show [navigability](#multiplicity-and-navigability); add [multiplicity](#multiplicity-and-navigability) and a *role name* on each end to say how many and in what capacity.

**Ownership/lifetime:** none implied — "knows-a," not "owns-a." Neither object controls the other's birth or death.

**Looks like** — a member that stores a collaborator you didn't create:

```csharp
public sealed class Order
{
    public Customer Customer { get; }              // a standing link: the order KNOWS its customer
    public Order(Customer customer) => Customer = customer;
}
```

**Pitfall:** an association is a coupling you can *see* — the more standing links a class holds, the higher its [efferent coupling](b-07-oo-design-metrics.md#afferent-and-efferent-coupling-ca-ce). If the link is only touched inside one method, it's probably a [Dependency](#dependency), not an association — don't store what you only borrow.

**See:** [Coupling](b-03-cohesion-coupling-connascence.md#coupling) · [Connascence](b-05-cohesion-coupling-and-connascence-complete.md#connascence-full-reference) (a standing link is name/type connascence made structural).

## Aggregation

🎯 **One-liner:** whole-part where the **parts have a life of their own** — a "has-a," but the parts are borrowed, not owned.

**What it means:** a `Department` *has* `Professor`s; delete the department and the professors keep drawing breath (and may belong to other departments too). It's a *shared* part-whole. Famously, UML gives aggregation almost no formal semantics beyond "this is a part-of, sort of" — Fowler quips it's "strictly meaningless," so treat it as documentation of intent rather than an enforced rule.

**Notation:** a **solid line with a hollow (unfilled) diamond** at the **whole** (aggregate) end.

**Ownership/lifetime:** **shared and independent.** The part can be passed in from outside, outlive the whole, and be shared by several wholes at once.

**Looks like** — the parts are handed in, so someone else owns their lifetime:

```csharp
public sealed class Playlist
{
    private readonly List<Song> _songs;
    public Playlist(IEnumerable<Song> songs) => _songs = songs.ToList();  // songs exist elsewhere too
}
```

**Pitfall:** reaching for the hollow diamond when you actually mean exclusive ownership. If nobody else may hold the part and it should die with the whole, you want [Composition](#composition), not aggregation. When in doubt, many pragmatists (Fowler included) just draw a plain [Association](#association) and move on.

**See:** the flagship contrast lives in [Composition](#composition) ↓.

## Composition

🎯 **One-liner:** whole-part where the **parts die with the whole** — exclusive, owned "has-a." The strongest structural link short of being the same object.

**What it means:** an `Order` *is composed of* `OrderLine`s; the lines are created inside the order, belong to exactly one order, and cease to exist when it does. A `House` and its `Room`s, an `Invoice` and its `LineItem`s. The whole is responsible for the part's entire lifecycle.

**Notation:** a **solid line with a filled (solid) diamond** at the **whole** (composite) end. A part may belong to **at most one** composite at a time.

**Ownership/lifetime:** **exclusive and coincident** — born inside the whole, destroyed with it.

> 🧷 **Name-clash alert.** Three different "composition" things share the word — keep them straight:
>
> - **Composition (this relationship)** — the filled-diamond, owned has-a link on a class diagram.
> - **[Composite](../part-c-design-patterns/c-02-structural.md#composite)** — the GoF *structural pattern* for tree structures (leaves + branches treated uniformly). Different beast; link it *only* when you mean the pattern.
> - **[Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance)** — the *reuse heuristic* (assemble behavior via has-a instead of is-a). This relationship is that heuristic's structural footprint.

### 🚩 Flagship: Aggregation vs Composition (shared vs owned lifetime)

The single most-confused pair in UML. The whole question is one test: **"if I destroy the whole, must the part be destroyed too?"** Yes → composition (filled diamond). No → aggregation (hollow diamond). Here's the contrast in code — watch *who creates the parts*:

```csharp
// AGGREGATION — hollow diamond. The parts are handed IN and OUTLIVE the whole.
public sealed class Playlist
{
    private readonly List<Song> _songs;
    public Playlist(IEnumerable<Song> songs) => _songs = songs.ToList();
    // The same Song can sit in a dozen Playlists. Deleting this Playlist deletes NO songs.
}

// COMPOSITION — filled diamond. The whole CREATES its parts, and they die with it.
public sealed class Order
{
    private readonly List<OrderLine> _lines = new();          // born here, owned here
    public void AddLine(Product product, int quantity)
        => _lines.Add(new OrderLine(product, quantity));      // no OrderLine escapes to another Order
    // When this Order is garbage-collected, its OrderLines go with it — nothing else references them.
}
```

**Takeaway:** the diamond encodes *lifetime custody*, not mere containment. Hollow = "I borrow these, someone else buries them." Filled = "I made these, I bury these." When you can't decide, you probably have a plain [Association](#association) — reserve the diamonds for when lifetime actually matters.

**See:** [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) · [Composite pattern](../part-c-design-patterns/c-02-structural.md#composite) (name-clash) · [Aggregation](#aggregation).

## Dependency

🎯 **One-liner:** a *transient* "uses-a" — A touches B momentarily (a parameter, a return type, a local, a static call) but doesn't keep it around.

**What it means:** the weakest, most fleeting relationship. `OrderPricer.Total(TaxPolicy policy)` *uses* a `TaxPolicy` for the length of one call and forgets it. If a change to B could force a change to A — even without A storing B — there's a dependency. It's the diagram's way of drawing "this compiles against that."

**Notation:** a **dashed line with an open arrowhead** pointing from the client (A) to the supplier (B).

**Ownership/lifetime:** **none.** No storage, no custody — a handshake, not a marriage.

> 🧷 **Name-clash alert.** The UML **Dependency** arrow is just "uses." Don't confuse it with:
>
> - **[Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection)** — a *technique* for supplying a collaborator from outside.
> - **[Dependency Inversion Principle (DIP)](b-01-solid.md#dependency-inversion-principle-dip)** — a *principle* that says both sides should depend on an abstraction.
> DI and DIP are about *managing* dependencies well; the UML arrow just *records that one exists*.

**Looks like** — used, not stored:

```csharp
public decimal Total(IReadOnlyList<OrderLine> lines, TaxPolicy policy)  // policy is borrowed for one call
    => lines.Sum(l => l.Subtotal) * (1 + policy.Rate);
```

**Pitfall:** promoting a dependency into a stored [Association](#association) "just in case." A transient use is *looser* coupling — keep it transient unless you genuinely need standing access.

**See:** [DIP](b-01-solid.md#dependency-inversion-principle-dip) (point the dashed arrow at an abstraction) · [Connascence](b-05-cohesion-coupling-and-connascence-complete.md#connascence-full-reference) (a dependency is the mildest connascence — usually name/type).

## Generalization (Inheritance)

🎯 **One-liner:** the **is-a** relationship — a subclass *is a kind of* its superclass and inherits its state and behavior.

**What it means:** `SavingsAccount` **is an** `Account`; a `Circle` **is a** `Shape`. The subtype gains the supertype's members and can be substituted wherever the supertype is expected. This is the *relationship form* of inheritance — the mechanics and its traps (fragile base class, "inheritance ≠ reuse") are taught in [b-00](b-00-oo-pillars-in-practice.md#inheritance); here we just name the arrow and the contract it implies.

**Notation:** a **solid line with a hollow (unfilled) triangle** arrowhead pointing at the **parent** (more general type).

**Ownership/lifetime:** n/a — this is a relationship between **types**, not between object instances.

**Looks like** — `SavingsAccount : Account` inherits guts and identity. Its promise is governed by the [Liskov Substitution Principle](b-01-solid.md#liskov-substitution-principle-lsp): a subtype must be usable *anywhere* its base is, without surprises.

```csharp
public abstract class Account { public decimal Balance { get; protected set; } }
public sealed class SavingsAccount : Account { public decimal Rate { get; init; } }  // is-a: inherits state + behavior
```

**Pitfall:** using inheritance for *reuse* instead of true, stable substitutability — the mistake [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) exists to prevent. If the subtype can't honor LSP, you want [Realization](#realization-implementation) or composition, not a triangle.

**See:** the full contrast lives in [Realization](#realization-implementation) ↓.

## Realization (Implementation)

🎯 **One-liner:** a class **realizes** an interface — it *promises* the interface's behavior while inheriting **none** of its implementation. "Can-behave-as-a."

**What it means:** `SqlAccountStore` **realizes** `IAccountStore`; it signs the contract (the method signatures) and supplies its own guts. This is the relationship behind [Program to an Interface, Not an Implementation](b-08-laws-and-principles-catalog.md#program-to-an-interface-not-an-implementation) — depend on the dashed triangle, and you can swap realizations freely.

**Notation:** a **dashed line with a hollow (unfilled) triangle** arrowhead pointing at the **interface**. (Same triangle as generalization — but *dashed*, because no implementation is inherited. A "lollipop"/ball notation is the compact alternative for a provided interface.)

**Ownership/lifetime:** n/a — a contract between a type and an interface.

### 🚩 Flagship: Generalization vs Realization (inheritance vs interface impl)

Same triangle, one telling difference — **solid vs dashed** — and it maps to a deep design choice: *borrow a parent's guts* vs *sign a contract and bring your own*.

```csharp
// GENERALIZATION — solid line, hollow triangle to Account. "IS-A": inherit state + behavior.
public abstract class Account
{
    public decimal Balance { get; protected set; }
    public virtual void Deposit(decimal amount) => Balance += amount;   // subclass reuses this as-is
}
public sealed class SavingsAccount : Account                            // extends: reuse + substitutability (LSP)
{
    public decimal Rate { get; init; }
    public void ApplyInterest() => Balance += Balance * Rate;           // adds to what it inherited
}

// REALIZATION — dashed line, hollow triangle to IAccountStore. "CAN-BEHAVE-AS-A": promise only, no inherited guts.
public interface IAccountStore
{
    Account? Find(Guid id);
    void Save(Account account);
}
public sealed class SqlAccountStore : IAccountStore                     // implements the contract, supplies its own body
{
    public Account? Find(Guid id) => /* SELECT ... */ null;
    public void Save(Account account) { /* UPSERT ... */ }
}
```

**Takeaway:** generalization is a **solid** line because the child literally inherits the parent's implementation (and its bugs). Realization is **dashed** because the class inherits *nothing* but a promise. Prefer realization at your seams: it gives you polymorphism with the loosest coupling, which is exactly what [DIP](b-01-solid.md#dependency-inversion-principle-dip) and [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) are asking for.

**See:** [Program to an Interface](b-08-laws-and-principles-catalog.md#program-to-an-interface-not-an-implementation) · [ISP](b-01-solid.md#interface-segregation-principle-isp) (keep the realized contract small) · [Generalization](#generalization-inheritance).

## Multiplicity and Navigability

🎯 **One-liner:** the **numbers and arrows** hung on an association — *how many* objects take part, and *which way* you can traverse the link.

**Multiplicity** — the cardinality written at each association end:

| Token | Meaning |
| --- | --- |
| `1` | exactly one (mandatory) |
| `0..1` | zero or one (optional) |
| `*` or `0..*` | zero or more |
| `1..*` | one or more (at least one) |
| `n..m` | a specific range (e.g. `2..4`) |

Read it *across* the line: `Order 1 —— 0..* OrderLine` means "one order has zero-or-more lines; each line belongs to exactly one order."

**Navigability** — an **open arrowhead** shows the direction(s) you can traverse:

```text
Order  1 ────────▶  0..*  OrderLine      // navigable Order → OrderLine (Order holds the lines)
                                          // no arrow back = you can't cheaply get from a line to its order
Order  1 ◀────────▶ 0..*  OrderLine      // bidirectional: both sides can reach the other
Order  1 ──────X──  0..*  OrderLine      // an X marks explicitly NOT navigable that way
```

A bare line with no arrows means navigability is *unspecified* (often read as bidirectional). Navigability is a design decision, not decoration: it says which object *holds the reference*, and therefore where the [coupling](b-03-cohesion-coupling-connascence.md#coupling) and the query power live.

**Pitfall:** defaulting every association to bidirectional. Each extra navigable direction is another standing reference to keep consistent — more [connascence](b-05-cohesion-coupling-and-connascence-complete.md#connascence-full-reference), more ways to drift. Make links one-way unless both directions earn their keep.

**See:** [Association](#association) (multiplicity/navigability only decorate associations, including aggregation & composition) · [Coupling](b-03-cohesion-coupling-connascence.md#coupling).

## 🎁 Takeaways

- **Two anchors read any class diagram:** the **diamond lives on the whole** (hollow = shared/aggregation, filled = owned/composition), and the **triangle points at the more general type** (solid = generalization/inheritance, dashed = realization/interface).
- **Lifetime is the aggregation-vs-composition test:** "does the part die with the whole?" Yes → filled diamond. No → hollow diamond. When unsure, draw a plain association.
- **Solid vs dashed is the generalization-vs-realization test:** solid triangle = inherit the guts (is-a, LSP applies); dashed triangle = inherit only the promise (behaves-as-a) — usually the better seam.
- **Standing vs transient is the association-vs-dependency test:** stored reference = association (solid line); borrowed-for-one-call = dependency (dashed arrow).
- **Mind the name-clashes:** the UML **Composition** relationship ≠ the GoF **[Composite](../part-c-design-patterns/c-02-structural.md#composite)** pattern; the UML **Dependency** arrow ≠ **[Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection)** / **[DIP](b-01-solid.md#dependency-inversion-principle-dip)**.
- These arrows *are* your dependencies — reading them well is [Lens 3](../00-start-here/00-03-the-decomposition-method.md) in action.

## 📚 Sources

- **OMG — Unified Modeling Language (UML) 2.5.1**, the normative specification for all notation above: <https://www.omg.org/spec/UML/2.5.1/>
- **Martin Fowler, *UML Distilled* (3rd ed., Addison-Wesley, 2003)** — the pragmatic subset, including the famous "aggregation is strictly meaningless" guidance: <https://martinfowler.com/books/uml.html>
- **Wikipedia — Class diagram**, a concise cross-reference for the relationship types and notation: <https://en.wikipedia.org/wiki/Class_diagram>
- **Visual Paradigm — UML Class Diagram Tutorial** (arrowheads, diamonds, triangles with figures): <https://www.visual-paradigm.com/guide/uml-unified-modeling-language/uml-class-diagram-tutorial/>
- **Visual Paradigm — Association vs Aggregation vs Composition** (the lifetime distinction, worked): <https://www.visual-paradigm.com/guide/uml-unified-modeling-language/uml-aggregation-vs-composition/>

---

[← Prev: Object Calisthenics](b-09-object-calisthenics.md) · **B · OO Foundations → OO Relationships** · [Next: Supporting OO Concepts →](b-11-supporting-oo-concepts.md)
