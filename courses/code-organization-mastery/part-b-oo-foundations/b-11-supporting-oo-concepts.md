---
title: "Supporting OO Concepts"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-11"
summary: "The glue vocabulary the four pillars assume but never define — Class vs Object, Abstract Class vs Interface, Covariance/Contravariance, Mixins & Traits, Delegation, and Value vs Reference Semantics — as tight dictionary entries with the two genuinely confusing ones (variance and value/reference semantics) shown in full."
---

[← Prev: OO Relationships](b-10-oo-relationships.md) · **B · OO Foundations → Supporting OO Concepts** · [Next: How to Choose a Pattern →](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)

# 🔩 Supporting OO Concepts

Every Part-B chapter so far quietly leaned on words it never stopped to define. [The pillars](b-00-oo-pillars-in-practice.md) said "an *object* is an *instance* of a *class*" and rushed on. [Abstraction](b-00-oo-pillars-in-practice.md#abstraction) waved at "interfaces and abstract classes" as if the difference were obvious. [Polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) assumed you knew which way subtyping flows through a `List<T>`. This is the **glossary** that pays those debts — the building-code footnotes of the software city 🏙️, the small print everyone cites and nobody reads.

Treat this like a **dictionary, not a textbook**: come to look one term up, get a crisp definition, a "when it bites you," and a jump to where the full worked example lives. Most entries are deliberately short. Two are not — **Covariance and Contravariance** and **Value vs Reference Semantics** are the concepts that *look* simple, silently produce runtime bugs, and reward a complete example. Those two get the full treatment; the rest stay tight. 📖

This file closes **Part B**. After it, we leave *vocabulary* behind and enter *tactics* — the [design patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) of Part C, where [Lens 6 ("absorb the variation")](../00-start-here/00-03-the-decomposition-method.md) does its work.

---

## Class vs Object

🎯 **One-liner:** a **class** is the cookie-cutter; an **object** is the cookie. 🍪 One is a compile-time *blueprint*; the other is a runtime *instance* with its own state and identity.

**The distinction that trips people up:** a class exists once, describes *shape* (fields, methods, invariants), and never "runs." An object is *allocated* from that shape — you can stamp out a million from one class, and each carries its own field values and its own identity (see [Value vs Reference Semantics](#value-vs-reference-semantics) for what "identity" costs). Members marked `static` (C#) / associated-without-`self` (Rust) belong to the *blueprint*, not the instance — they're the cutter's engraving, shared by every cookie.

**Looks like:**

```csharp
public sealed class Cookie(string flavor)   // the CLASS: one blueprint
{
    public string Flavor { get; } = flavor;
}
var chocolate = new Cookie("chocolate");     // an OBJECT: a distinct instance…
var vanilla   = new Cookie("vanilla");       // …and another, same class, different state
```

🦀 **Rust angle:** Rust has no `class` keyword — a `struct`/`enum` is the blueprint and a *value* is the instance, with behavior attached via `impl` blocks. Same split, different spelling: the type is compile-time, the value is runtime.

**Pitfall:** confusing *class-level* (static) state with *instance* state — a `static` counter is shared across every object, a classic accidental-global (see [b-08 Principle of Least Privilege](b-08-laws-and-principles-catalog.md#principle-of-least-privilege) territory). **See:** [b-00 Encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) · the [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) vs [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) distinction is a *modeling* layer on top of this · canonical [Class (computer programming)](https://en.wikipedia.org/wiki/Class_(computer_programming)).

---

## Abstract Class vs Interface

🎯 **One-liner:** an **interface** is a *building code* — a pure contract of what a thing must do, no bricks supplied. An **abstract class** is a *half-built house* — a partial implementation (plus state) you're meant to finish by subclassing. 🏗️

**Use which / when:**
- **Interface** → you're declaring a *capability* several unrelated types can promise (`ISerializable`, `IComparable`). It's a can-do contract; a type can implement *many*. This is the seam [ISP](b-01-solid.md#interface-segregation-principle-isp) and [DIP](b-01-solid.md#dependency-inversion-principle-dip) depend on. Pick it by default.
- **Abstract class** → you have *shared implementation and/or state* to hand down an is-a hierarchy — a [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) skeleton with a few holes. It's a single-inheritance commitment, so it costs the one base slot; spend it only for a genuine, stable [is-a](b-00-oo-pillars-in-practice.md#inheritance).

**Structure (the differences that matter):**

| | Interface | Abstract class |
| --- | --- | --- |
| Instance state (fields) | ✗ (no) | ✓ (yes) |
| Constructor | ✗ | ✓ |
| Multiple per type | ✓ many | ✗ one base |
| Default method bodies | ✓ *(modern C#/Java; blurs the line)* | ✓ |

🦀 **Rust angle:** there are no abstract classes — a **trait** is the interface, and trait *default methods* give you the "partial implementation" an abstract class used to. State is never inherited; you compose it (see [Mixins and Traits](#mixins-and-traits) and [b-04 Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance)).

**Pitfall:** reaching for an abstract base *just to share two helper methods* — that welds an inheritance axis shut for a favor a plain composed helper would have done for free. **See:** [b-00 Abstraction](b-00-oo-pillars-in-practice.md#abstraction) · [b-10 Realization / Implementation](b-10-oo-relationships.md#realization-implementation) (the UML "class implements interface" arrow) · canonical: [Abstract type](https://en.wikipedia.org/wiki/Abstract_type).

---

## Covariance and Contravariance

🎯 **One-liner:** which *direction* subtyping survives when it passes through a type parameter. If `Cat : Animal`, is a `Producer<Cat>` also a `Producer<Animal>`? **Covariance** says yes (subtyping preserved), **contravariance** says the arrow flips, and **invariance** says "no relationship at all." This is the single most quietly-confusing corner of the type system, and getting it wrong compiles fine and *then* throws at runtime — so it earns a full walkthrough. 🎢

**The rule that unlocks it — producers vs consumers:**
- A type that only ever **hands `T` out** (a producer / output position) is safe to treat **covariantly**: a source of `Cat` is a fine source of `Animal`. C# marks this `out` (`IEnumerable<out T>`, `IReadOnlyList<out T>`).
- A type that only ever **takes `T` in** (a consumer / input position) is safe **contravariantly**: something that can handle *any* `Animal` can certainly handle a `Cat`, so `IComparer<Animal>` is usable where an `IComparer<Cat>` is asked for. C# marks this `in` (`Action<in T>`, `IComparer<in T>`).
- A type that does **both** (like `List<T>`, which you both read and write) must be **invariant** — neither substitution is safe. That's why `List<Cat>` is *not* a `List<Animal>` in C#.

Java says the same thing as *PECS* — **P**roducer **E**xtends, **C**onsumer **S**uper. Same physics, different keywords.

**Here's what you're looking at** — declaration-site variance in C# doing the safe thing, followed by the *unsafe* legacy behavior C# and Java arrays kept for backward compatibility:

```csharp
// Covariance (out): a producer of a subtype IS a producer of the supertype.
IEnumerable<string> strings = new List<string> { "a", "b" };
IEnumerable<object> objects = strings;          // ✅ legal: IEnumerable<out T> only PRODUCES T

// Contravariance (in): a consumer of a supertype can stand in for a consumer of a subtype.
Action<object> printAny = o => Console.WriteLine(o);
Action<string> printStr = printAny;             // ✅ legal: Action<in T> only CONSUMES T

// Invariance: List<T> both reads AND writes T, so neither direction is allowed.
// List<object> bad = new List<string>();       // ❌ compile error — and rightly so.

// 🚨 THE ARRAY-COVARIANCE GOTCHA: C# (and Java) arrays are covariant… but arrays are WRITABLE,
// which makes the covariance UNSAFE. The compiler allows it; the runtime pays for it.
string[] names   = { "Ada", "Linus" };
object[] aliased = names;                        // ✅ compiles: arrays are (unsoundly) covariant
aliased[0] = 42;                                 // 💥 ArrayTypeMismatchException at RUNTIME
//          ^ the slot is really a string; storing an int is caught only when the program runs.
```

**Takeaway:** generic *variance* in C# is **sound** because `out`/`in` restrict `T` to one direction — the compiler proves the substitution is safe. Array *covariance* is **unsound** — it predates generics, allows a write into a narrowed type, and defers the error to a runtime `ArrayTypeMismatchException`. When you need a covariant sequence, reach for `IEnumerable<T>` / `IReadOnlyList<T>`, not an array you might write to.

🦀 **Rust angle:** variance exists but is *inferred*, never annotated. `&'a T` is covariant in the lifetime `'a` and in `T`; `fn(T) -> U` is contravariant in `T` and covariant in `U`; and interior-mutable containers like `Cell<T>`/`RefCell<T>` are **invariant** (because they permit writes — the same soundness reason C# makes `List<T>` invariant). You never write `out`/`in`; the compiler derives the safe direction from how each type uses its parameter. See the [Rust Reference — Subtyping and Variance](https://doc.rust-lang.org/reference/subtyping.html).

**Pattern-DNA / related:** variance is the type-system formalization of [Liskov Substitution (LSP)](b-01-solid.md#liskov-substitution-principle-lsp) — "where a supertype is expected, a subtype must fit" — projected *through generics*. It's the machinery [polymorphism](b-00-oo-pillars-in-practice.md#polymorphism) rides on. **Pitfall:** assuming `IList<Derived>` is an `IList<Base>` (it isn't — invariant), or trusting array covariance and eating a runtime crash. **See:** canonical [Covariance and contravariance (CS)](https://en.wikipedia.org/wiki/Covariance_and_contravariance_(computer_science)) · [Microsoft Learn — Variance in generic interfaces](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/concepts/covariance-contravariance/).

---

## Mixins and Traits

🎯 **One-liner:** **horizontal** reuse — sprinkle a unit of behavior onto a type *sideways*, without dragging in a classical is-a parent. A mixin is a topping 🍨 you add; a trait is a composable behavior brick you snap in.

**Use when / not:** you want the *same capability* (logging, comparison, serialization) across types that share no natural base class — composition's answer to "I need this behavior in ten unrelated places." Avoid when the behavior needs deep access to a specific hierarchy's internals (that's real inheritance) or when two mixed-in units silently collide.

**The nuance (they're cousins, not twins):**
- **Mixin** — traditionally *can carry state* and is folded in via multiple inheritance or module inclusion (Ruby `include`, Python MRO, TypeScript mixin functions, C# via [extension methods](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md) / default interface methods).
- **Trait** — in the Schärli sense, a *stateless* composable unit of methods with explicit conflict resolution. **Rust traits** are the everyday practical form: an interface *plus* default method bodies, composed freely.

```rust
// A trait = contract + optional default behavior, mixed into any type horizontally.
trait Greet {
    fn name(&self) -> String;
    fn hello(&self) -> String { format!("Hello, {}!", self.name()) } // default (mixin-style) method
}
struct Dog;
impl Greet for Dog { fn name(&self) -> String { "Rex".into() } }      // reuse hello() for free
```

> 🔀 **Name-clash note.** "Mixin" is *also* catalogued as a concrete pattern in [c-08 Mixin](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#mixin), and "Trait" gets a role-vocabulary entry over in Part D. **Here** we mean the plain **language/OO mechanism** — reuse-by-composition-sideways. For the pattern write-up, follow the c-08 link.

**Pitfall:** the *diamond* / method-resolution ambiguity when two mixins define the same method — Rust forces you to disambiguate; dynamic languages pick one by MRO and surprise you. **See:** [b-04 Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) · [Abstract Class vs Interface](#abstract-class-vs-interface) · canonical [Mixin](https://en.wikipedia.org/wiki/Mixin) · [The Rust Book — Traits](https://doc.rust-lang.org/book/ch10-02-traits.html).

---

## Delegation

🎯 **One-liner:** "I don't handle that here — let me forward you to someone who does." ☎️ An object satisfies a request by passing it to a *held helper* (the delegate) instead of inheriting the behavior. It's how [composition](b-04-principles-and-heuristics.md#composition-over-inheritance) actually *does* work: hold a part, forward the call.

**Use when / not:** you want reuse *without* an is-a bond — swap the helper at runtime, keep coupling at the loose end. It's the beating heart of [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy), [State](../part-c-design-patterns/c-03-behavioral.md#state), and [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) — all "delegation wearing a cape." Avoid when it degenerates into a swarm of pass-through methods that add nothing (a low-[cohesion](b-03-cohesion-coupling-connascence.md#cohesion) smell).

**Looks like:**

```csharp
public sealed class Report(IFormatter formatter)   // holds a helper…
{
    public string Render(Data d) => formatter.Format(d);   // …and forwards the work to it
}
```

⚠️ **Don't confuse it with the C# `delegate` keyword.** That `delegate` is a *typed function pointer* (the substrate of events and `Action`/`Func`) — a completely different thing that happens to share the word. Delegation-the-mechanism is about *forwarding to an object*, not about function types.

> 🔀 **Name-clash note.** Delegation is *also* listed as a named GoF-variant pattern in [c-08 Delegation](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#delegation). **Here** it's the language/OO **mechanism** (forwarding calls to a helper). As a *pattern*, see the c-08 entry.

**Pitfall:** boilerplate forwarding — some languages automate it (Kotlin `by`), C# makes you type each pass-through by hand; too many and you've reinvented inheritance's verbosity without its power. **See:** [b-04 Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) · [b-10 Association](b-10-oo-relationships.md#association) · canonical [Delegation (OOP)](https://en.wikipedia.org/wiki/Delegation_(object-oriented_programming)).

---

## Value vs Reference Semantics

🎯 **One-liner:** when you assign or pass a thing, do you get a **copy** (value semantics) or a **shared alias** (reference semantics)? That single choice decides whether mutating "one" is visible through "the other," and whether `==` means *"same contents"* or *"the very same object."* It looks trivial and is responsible for a startling share of real bugs. 🐛

**First, a disambiguation** (because the words overlap with [b-04](b-04-principles-and-heuristics.md#value-vs-entity)): **Value vs Entity** is a *domain-modeling* question — *should* this concept have identity over time? **Value vs Reference *semantics*** is a *language-mechanics* question — *how does the compiler copy and compare it?* They're related (value objects usually want value semantics) but they are not the same axis, and conflating them is itself a source of confusion.

**C# — `struct` (value) vs `class` (reference):**

```csharp
struct PointV { public int X, Y; }          // value type: assignment COPIES the whole thing
class  PointR { public int X, Y; }           // reference type: assignment copies the REFERENCE

var a = new PointV { X = 1 };
var b = a;  b.X = 99;                         // b is a separate copy…
// a.X == 1, b.X == 99  → independent. ✅ value semantics

var p = new PointR { X = 1 };
var q = p;  q.X = 99;                         // q is the SAME object as p (aliased)…
// p.X == 99, q.X == 99  → they move together. ⚠️ reference semantics
// And equality follows suit: struct/record `==` compares fields; class `==` defaults to identity.
```

**Rust — move by default, `Copy` for cheap values, `Clone` for explicit deep copies:**

```rust
#[derive(Clone)]
struct Buffer { bytes: Vec<u8> }             // owns heap data → NOT Copy

let a = Buffer { bytes: vec![1, 2, 3] };
let b = a;                                    // MOVE: ownership transfers, `a` is now invalid
// println!("{:?}", a.bytes);                 // ❌ compile error: value used after move
let c = b.clone();                            // explicit deep copy when you actually want two

let x = 5;                                    // i32 is Copy…
let y = x;                                    // …so this COPIES; x is still usable. ✅
```

**Takeaway:** value semantics gives you *independence and equality-by-contents*; reference semantics gives you *sharing and equality-by-identity*. C# picks per *type kind* (`struct` vs `class`) and hands mutable-`struct` foot-guns to the careless. Rust makes the choice *explicit and enforced*: assignment **moves** ownership (no accidental aliasing), `Copy` opts a type into cheap bitwise duplication, and `Clone` is the deliberate "yes, actually copy the heap" button — the compiler refuses to let you use a moved-from value at all. This is the mechanical bedrock under [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation): if callers share an alias to your internals, your invariant isn't yours anymore.

**Pattern-DNA / related:** value semantics + immutability is exactly how a [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) (e.g. Fowler's [Money](../part-c-design-patterns/c-05-enterprise-patterns.md#money)) earns its safety. **Pitfall:** mutable structs in C# (mutating a *copy* and wondering why the original didn't change), and expecting reference-type `==` to compare contents (it compares identity unless you override it or use a `record`). **See:** [b-04 Value vs Entity](b-04-principles-and-heuristics.md#value-vs-entity) (the domain twin) · [Fowler — ValueObject](https://martinfowler.com/bliki/ValueObject.html) · [The Rust Book — Ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html) · canonical [Value type and reference type](https://en.wikipedia.org/wiki/Value_type_and_reference_type).

---

## 🧵 How these support the pillars

Each entry is a footnote the earlier chapters relied on. Here's the map:

| Concept | The pillar / lens it quietly serves | The confusion it clears |
| --- | --- | --- |
| **Class vs Object** | [Encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) — blueprint vs instance | static (class) state vs instance state |
| **Abstract Class vs Interface** | [Abstraction](b-00-oo-pillars-in-practice.md#abstraction), [ISP](b-01-solid.md#interface-segregation-principle-isp) | contract-only vs shared-implementation-and-state |
| **Covariance & Contravariance** | [Polymorphism](b-00-oo-pillars-in-practice.md#polymorphism), [LSP](b-01-solid.md#liskov-substitution-principle-lsp) | producers `out` / consumers `in` / arrays are unsound |
| **Mixins & Traits** | [Composition over inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) | horizontal reuse without an is-a parent |
| **Delegation** | [Composition](b-04-principles-and-heuristics.md#composition-over-inheritance); Strategy/State/Decorator | forwarding (not the C# `delegate` keyword!) |
| **Value vs Reference Semantics** | [Encapsulation](b-00-oo-pillars-in-practice.md#encapsulation); [value objects](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) | copy vs alias — a *mechanics* question, not the domain [value/entity](b-04-principles-and-heuristics.md#value-vs-entity) one |

## 🎁 Takeaways

- A **class** is the blueprint, an **object** is the runtime instance; `static` members belong to the blueprint, not the instance.
- **Interface** = pure contract (many per type, no state); **abstract class** = partial implementation + state (one base slot — spend it only for a real, stable is-a). Rust collapses both into **traits**.
- **Variance:** producers are covariant (`out`), consumers are contravariant (`in`), read-write containers are invariant. C# *generic* variance is sound; **array covariance is unsound** and throws `ArrayTypeMismatchException` at runtime — prefer `IEnumerable<T>`/`IReadOnlyList<T>`.
- **Mixins & Traits** = horizontal, composition-flavored reuse; watch for method-resolution clashes. (The *pattern* senses live in [c-08](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#mixin).)
- **Delegation** = forward a request to a held helper — the engine under Strategy/State/Decorator. Not the C# `delegate` keyword. (The *pattern* sense lives in [c-08](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md#delegation).)
- **Value vs Reference semantics** is *copy vs alias* (a language-mechanics axis), distinct from [b-04's value-vs-entity](b-04-principles-and-heuristics.md#value-vs-entity) (a domain-identity axis). C# splits it by `struct`/`class`; Rust makes it explicit with **move / `Copy` / `Clone`**.

That closes **Part B** — you now hold both the load-bearing ideas (pillars, SOLID, GRASP, connascence, heuristics, relationships, metrics) *and* the fine print they stand on. Time to spend that vocabulary on **tactics**. Next: [how to choose a pattern](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md). 🧭

---

[← Prev: OO Relationships](b-10-oo-relationships.md) · **B · OO Foundations → Supporting OO Concepts** · [Next: How to Choose a Pattern →](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md)
