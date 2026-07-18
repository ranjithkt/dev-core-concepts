---
title: "Principles & Heuristics That Keep Designs Honest"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-04"
summary: "The day-to-day heuristics — Composition over Inheritance, DRY/KISS/YAGNI, Law of Demeter, Tell-Don't-Ask, Value vs Entity, and Invariants — each with when it helps, when it's over-applied, and how to make illegal states unrepresentable in both C# and Rust."
---

[← Prev: Cohesion, Coupling & Connascence](b-03-cohesion-coupling-connascence.md) · **B · OO Foundations → Principles & Heuristics** · [Next: Cohesion, Coupling & Connascence — Complete Reference →](b-05-cohesion-coupling-and-connascence-complete.md)

# 🧰 Principles & Heuristics That Keep Designs Honest

The pillars gave you the physics, SOLID gave you class-level laws, GRASP gave you responsibility assignment, and [b-03](b-03-cohesion-coupling-connascence.md) gave you the measuring instruments. This lesson is the **workbench** — the everyday heuristics you actually reach for, mid-keystroke, to nudge a design toward good cohesion and loose coupling.

Here's the thing about heuristics that tutorials never say out loud: **every one of them is over-applied by someone who learned it last week.** 🔨 DRY becomes a cult that couples unrelated code. "Composition over inheritance" becomes "never inherit, ever." KISS becomes an excuse to avoid necessary structure. So for each heuristic below you get three things: **when it helps**, **when it's over-applied** (the failure mode of the zealot), and a **concrete example**. A heuristic without its counter-force is a foot-gun. 🦶🔫

These are the moves you make during **Lens 7 (Forces Check)** of the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md), where you pressure-test the design and iterate. Let's stock the bench.

---

## Composition over Inheritance

**The heuristic:** prefer assembling behavior from parts you *hold* (has-a) over inheriting it from a base class (is-a). We met this in [b-00](b-00-oo-pillars-in-practice.md#inheritance) busting the "inheritance = reuse" myth; here's how you actually wield it.

**When it helps:** whenever you want to *reuse behavior* or *combine capabilities* — which is most of the time. Composition lets you mix and match at runtime, avoids the [fragile base class problem](b-00-oo-pillars-in-practice.md#inheritance), and keeps coupling at the loose [message/data](b-03-cohesion-coupling-connascence.md#coupling) end instead of the tight "subclass depends on base internals" end. The [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) and [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) patterns are composition wearing capes.

Consider a game entity that can fly, swim, and attack. Model those as *capabilities you compose*, not a doomed inheritance tree (`FlyingSwimmingAttackingEntity : SwimmingAttackingEntity : …` 😵):

```csharp
// Behaviors are parts you HOLD. A creature is a bag of capabilities, assembled to taste.
public interface IMoveBehavior   { void Move(); }
public interface IAttackBehavior { void Attack(); }

public sealed class Flies   : IMoveBehavior { public void Move() => Console.WriteLine("🦅 soars"); }
public sealed class Swims   : IMoveBehavior { public void Move() => Console.WriteLine("🐟 swims"); }
public sealed class Melee   : IAttackBehavior { public void Attack() => Console.WriteLine("🗡️ slashes"); }

public sealed class Creature(IMoveBehavior move, IAttackBehavior attack)
{
    public void Move() => move.Move();       // delegate to the composed part
    public void Attack() => attack.Attack();
}

// A flying duck that pecks; a swimming shark that bites — same class, different parts.
var flyingPecker = new Creature(new Flies(), new Melee());
```

Try that with inheritance and you get a combinatorial explosion of subclasses, or duplicated code, or both. Composition sidesteps it entirely — and you can even swap a creature's `IMoveBehavior` at runtime (the enchanted fish learns to fly 🐟➡️🦅), which inheritance can *never* do.

**When it's over-applied:** the zealot hears "never use inheritance" and rejects it even when a genuine, stable, substitutable is-a exists (see [b-00's legitimate `Account` hierarchy](b-00-oo-pillars-in-practice.md#inheritance)). The rule is *prefer* composition, not *ban* inheritance. If the [LSP](b-01-solid.md#liskov-substitution-principle-lsp) substitution question honestly passes *and* the hierarchy is shallow and stable, a bit of inheritance (especially [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method)) is fine. Over-composition also has a cost: too many tiny delegating parts raises [coupling](b-03-cohesion-coupling-connascence.md#coupling) and forces the caller to wire them all. Balance is a Lens-7 call.

**🦀 Rust angle:** this isn't even a choice — Rust has [no struct inheritance](b-00-oo-pillars-in-practice.md#inheritance), so composition is *the* mechanism, with trait default methods for shared behavior and generics/`dyn` for the polymorphic seam. The heuristic every other language debates, Rust simply enforces.

---

## DRY KISS YAGNI

Three restraint heuristics that pull in tension, which is exactly why they're taught together. 🎭

**DRY — Don't Repeat Yourself.** The real rule (from *The Pragmatic Programmer*) is subtler than "no duplicate code": *every piece of **knowledge** should have a single, authoritative representation.* It's about *knowledge*, not *characters*.

- **When it helps:** genuinely shared knowledge — one tax formula, one validation rule, one definition of "premium customer." Duplicating *that* means a change has to be made in N places and someone will miss one. 🎯
- **When it's over-applied — the important one:** **coincidental duplication.** Two pieces of code that *look* identical today but represent *different knowledge* that will change for *different reasons*. The zealot DRYs them into one shared function — and now an [axis of change (Lens 2)](../00-start-here/00-03-the-decomposition-method.md) is welded shut. When the two concepts diverge (and they will, because they were never the same thing), you get a shared function bristling with `if (caller == A)` flags — which is exactly the **control coupling** and low **cohesion** we hunted in [b-03](b-03-cohesion-coupling-connascence.md#coupling). **Premature DRY creates the wrong coupling.** The corrective proverb: *"duplication is far cheaper than the wrong abstraction"* (Sandi Metz).

```csharp
// Looks like duplication — but are these the SAME knowledge, or two rules that merely rhyme today?
decimal orderDiscount(Order o)   => o.Subtotal > 100 ? o.Subtotal * 0.1m : 0;   // marketing owns this
decimal shippingWaiver(Order o)  => o.Subtotal > 100 ? o.ShippingFee   : 0;     // logistics owns this
// 🚨 DRYing these behind one "if subtotal > 100" helper couples marketing policy to logistics policy.
// The 100 is a COINCIDENCE. They'll diverge. Leave them apart. (Connascence of Meaning, kept LOCAL.)
```

**KISS — Keep It Simple.** Prefer the simplest thing that fully solves the problem.
- **When it helps:** always as a tie-breaker — of two designs that both work, take the one the next reader understands faster.
- **When it's over-applied:** as an excuse to skip *necessary* structure ("layers are overkill, I'll just put SQL in the controller") — that's not simple, it's *simplistic*, and it explodes later. Simple ≠ easy; the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) is "complex" today and "the only reason this is testable" tomorrow.

**YAGNI — You Aren't Gonna Need It.** Don't build for a future that hasn't arrived.
- **When it helps:** it's the muscle behind [Lens 7's "collapse the speculative seam"](../00-start-here/00-03-the-decomposition-method.md). A `Strategy` with one implementation "in case we add more" is an `if` in a costume — delete the abstraction until the second case actually shows up.
- **When it's over-applied:** wielded against *known, imminent* variation. If the requirement literally says "we'll add PDF next quarter," the format seam isn't speculative — it's [Protected Variations](b-02-grasp.md#protected-variations) you were told about. YAGNI vetoes *imaginary* futures, not *scheduled* ones.

> 🧠 The three in one breath: **DRY** unifies knowledge (but not coincidences), **KISS** picks the simplest *sufficient* design (not the simplistic one), **YAGNI** defers the speculative (but not the scheduled). All three are Lens-7 restraint against over-engineering — balanced against the under-engineering that ships a god class.

---

## Law of Demeter

**The heuristic:** "don't talk to strangers." 🙅 A method should only call methods on: itself, its own fields, its parameters, and objects it creates. It should *not* reach *through* one object to get at another. The smell it kills is the **train wreck**: `order.GetCustomer().GetAddress().GetCountry().GetTaxRate()` — a conga line of dots, each one a dependency on the *shape* of an object graph you don't own.

**When it helps:** every train wreck is a pile of [stamp/content coupling](b-03-cohesion-coupling-connascence.md#coupling) and [connascence of position/structure](b-03-cohesion-coupling-connascence.md#connascence) waiting to break. If `Address` stops having a `Country`, your code three objects away shatters. Obeying Demeter means you depend only on your *immediate* collaborators, so the object graph can be reshaped without rippling.

```csharp
// 🚨 Train wreck: this method knows the entire shape of Customer → Address → Country.
decimal Tax(Order order) => order.Customer.Address.Country.TaxRate * order.Total().Amount;

// ✅ Ask your immediate collaborator to answer; let IT talk to its neighbors.
decimal Tax(Order order) => order.TaxRate() * order.Total().Amount;   // Order delegates inward
// Order.TaxRate() knows how to reach its own customer's jurisdiction — that's ITS business.
```

**When it's over-applied:** blindly, on **data structures and fluent APIs**. Demeter is about *behavioral* coupling, not a ban on dots. A LINQ chain (`items.Where(...).Select(...).OrderBy(...)`) or a builder (`new HttpRequestBuilder().WithHeader(...).WithBody(...)`) is *designed* to be chained — those dots aren't strangers, they're the same object (or a pipeline) returning itself. Applying Demeter there produces ugly, pointless local variables. And "wrapping" every chain in a delegating method can breed a swarm of pass-through methods (`Order.CustomerCountryTaxRate()`), which is its own low-cohesion smell. Use judgment: Demeter targets *reaching through unrelated objects to grab their internals*, not *using an object's own fluent interface*.

---

## Tell Don't Ask

**The heuristic:** don't *ask* an object for its data and then make decisions on its behalf — **tell** it what you want done and let it decide, using the data it already owns. It's the behavioral partner of [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) and a direct application of [GRASP's Information Expert](b-02-grasp.md#information-expert): put the behavior where the data lives.

**The smell it fixes:** the **anemic domain model** 🥀 — objects that are bags of public getters/setters with *no behavior*, and all the logic living in `Service` classes that interrogate them. That's procedural code wearing an OO Halloween costume, and it drags every invariant *out* of the object that should protect it.

```csharp
// 🚨 ASK: the caller pulls the account's guts out and makes the decision. Anemic.
if (account.Balance >= amount)          // asking...
{
    account.Balance -= amount;          // ...and reaching in to mutate. Invariant unguarded.
    ledger.Record(account.Id, amount);
}

// ✅ TELL: hand the object the intent; it guards its own invariant and reports the outcome.
var result = account.Withdraw(amount);  // the account owns the rule (see b-00 Encapsulation)
if (result.Succeeded) ledger.Record(account.Id, amount);
```

**When it helps:** wherever an invariant or decision *depends on an object's internal state* — the object is the right place to make that call, and Tell-Don't-Ask keeps the state encapsulated and the [connascence local](b-03-cohesion-coupling-connascence.md#connascence).

**When it's over-applied:** as dogma against *all* queries. Plenty of code legitimately *asks* — reporting, projections, mapping to [DTOs](../part-c-design-patterns/c-05-enterprise-patterns.md#dto), rendering a view. You can't "tell" an object to display itself in seventeen unrelated UIs; querying its data for a read model is fine (that's the whole idea behind CQRS's read side). Tell-Don't-Ask governs *decisions that belong to the object's own invariants* — not every read of every value. Forcing it everywhere breeds objects with a hundred single-use command methods.

---

## Value vs Entity

**The heuristic:** decide, for every type you model, whether its identity is **by value** (two instances with the same contents *are* the same thing) or **by identity over time** (it's the same thing even as its contents change). This is one of the most clarifying questions in domain modeling, and it drives equality, mutability, and lifecycle. It's the [DDD](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) distinction, previewed here because it shapes so many other decisions.

- **Value object:** identity *is* its data. `Money(100, "USD")` equals any other `Money(100, "USD")` — there's no "which hundred dollars." Values should be **immutable** and compared by their contents. Dates, money, coordinates, an email address, a color. Two `$5` bills are interchangeable. 💵
- **Entity:** identity is a stable *thread* independent of attributes. A `Customer` with id `42` is the same customer after they change their name, email, and address. Entities have a **lifecycle** and are compared by **identity**, not attributes. You, your bank account, an order. 🧵

**Why it matters (the reasoning payoff):** getting this wrong causes real bugs. Compare two `Customer`s by value and a name change makes them "different people." Compare two `Money`s by identity and `$5 != $5` breaks your totals. The question *"is this a value or an entity?"* immediately tells you how to implement equality, whether to make it immutable, and whether it needs an id.

```csharp
// VALUE: equality by contents, immutable. C# records give value equality for free.
public sealed record Money(decimal Amount, string Currency);
var a = new Money(5, "USD");
var b = new Money(5, "USD");
// a == b  →  true. There is no "which five dollars." ✅

// ENTITY: equality by identity, mutable attributes, has a lifecycle.
public sealed class Customer(CustomerId id)
{
    public CustomerId Id { get; } = id;
    public string Name { get; private set; } = "";
    public void Rename(string name) => Name = name;   // attributes change; identity does NOT
    public override bool Equals(object? o) => o is Customer c && c.Id == Id;   // by identity
    public override int GetHashCode() => Id.GetHashCode();
}
```

**🦀 Rust angle:** the distinction maps cleanly onto derives. A **value** derives `#[derive(Clone, PartialEq, Eq)]` and compares by fields (Rust structs get structural equality — value semantics — by default). An **entity** implements `PartialEq` to compare *only its id*, and you deliberately *don't* make it trivially `Copy`/`Clone`-and-forget:

```rust
// VALUE: structural equality by default — exactly value semantics.
#[derive(Clone, PartialEq, Eq)]
pub struct Money { amount: i64, currency: Currency }

// ENTITY: compare by identity only, not by mutable attributes.
pub struct Customer { id: CustomerId, name: String }
impl PartialEq for Customer {
    fn eq(&self, other: &Self) -> bool { self.id == other.id }   // identity thread, not fields
}
```

**When it's misused:** treating everything as an entity (giving `Money` an id and a database row — now `$5` has to be "loaded" 🙃) or everything as a value (making `Customer` compare by all fields, so editing a customer creates a "new" one). The tell: *"if I change an attribute, is it still the same thing?"* Yes → entity. No → value.

---

## Invariants

We close the whole of Part B where good design ultimately lives: **invariants** — the truths a type must *always* uphold, from the moment it's born until it dies. `$5.00` is never `$5.001`. A `DateRange`'s end is never before its start. An order that's `Shipped` always has a tracking number. Every one of the pillars, principles, and heuristics has been, secretly, in service of *protecting invariants*.

**The heuristic — the one to tattoo on your wrist:** ✍️ **make illegal states unrepresentable.** Don't *validate* that a thing is legal after constructing it and hope everyone remembers to check; design the types so an illegal thing *cannot be constructed in the first place*. The best invariant is one the compiler enforces, because then it's not connascence-of-meaning spread across every caller (b-03) — it's a single guarantee, sealed at the boundary.

There are two levels of this, escalating in power:

**Level 1 — enforce invariants in constructors (the guarded gate).** No public raw constructor; a factory or private ctor validates, so you can never hold an invalid instance. This is [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) with a purpose:

```csharp
// An EmailAddress that CANNOT exist in an invalid state. Parse, don't validate-and-pray.
public readonly record struct EmailAddress
{
    public string Value { get; }
    private EmailAddress(string value) => Value = value;   // sealed: only the factory builds one

    public static Result<EmailAddress> Create(string raw) =>
        raw.Contains('@') && raw.Length <= 254
            ? Result.Ok(new EmailAddress(raw))
            : Result.Fail<EmailAddress>("Not a valid email address.");
}
// Everywhere downstream that accepts an EmailAddress KNOWS it's valid. The check happened once.
```

**Level 2 — make the illegal state unrepresentable in the type itself (the compiler as bouncer).** Instead of a `bool IsShipped` plus a *nullable* `TrackingNumber` — which lets you express the nonsense state "shipped but no tracking number, or not shipped but has one" — model the states so the impossible combinations *can't be typed*. C# can approximate this with a closed type hierarchy; Rust nails it with enums:

```csharp
// 🚨 Representable illegal states: IsShipped=true with TrackingNumber=null is nonsense, yet compiles.
public sealed class Shipment { public bool IsShipped; public string? TrackingNumber; }

// ✅ Illegal states unrepresentable: a shipment is EITHER pending OR shipped-with-a-number. No third option.
public abstract record ShipmentState;
public sealed record Pending : ShipmentState;
public sealed record Shipped(TrackingNumber Tracking) : ShipmentState;   // shipped ⇒ ALWAYS has tracking
```

**🦀 Rust angle — this is Rust's home turf, and the finale of the whole Part.** Rust's newtypes and enums make "make illegal states unrepresentable" the *natural* way to write code, not a discipline you impose:

```rust
// Newtype: a validated value that can't be confused with a bare String and can't be built invalid.
pub struct EmailAddress(String);
impl EmailAddress {
    pub fn parse(raw: &str) -> Result<Self, String> {
        if raw.contains('@') && raw.len() <= 254 { Ok(Self(raw.to_string())) }
        else { Err("Not a valid email address.".into()) }
    }
}

// Enum: the shipment states, with data attached ONLY where it's valid. The nonsense state is untypeable.
pub enum Shipment {
    Pending,
    Shipped { tracking: TrackingNumber },   // you literally cannot have Shipped without a tracking number
}
```

And the crown jewel — the **typestate pattern**, which converts the [connascence of execution](b-03-cohesion-coupling-connascence.md#connascence) from b-03 ("you must call `build` before `start`") into a *compile-time* guarantee. The method you're not allowed to call yet **doesn't exist** on the type you currently hold:

```rust
// Typestate: `start()` exists ONLY on a Configured server. You cannot call it too early —
// the type that has it doesn't exist until build() ran. Connascence-of-execution → compile error.
pub struct ServerBuilder { port: u16 }
pub struct ConfiguredServer { port: u16 }

impl ServerBuilder {
    pub fn new() -> Self { Self { port: 8080 } }
    pub fn port(mut self, p: u16) -> Self { self.port = p; self }
    pub fn build(self) -> ConfiguredServer { ConfiguredServer { port: self.port } }
    // NOTE: no `start()` here. It's unreachable until you build.
}

impl ConfiguredServer {
    pub fn start(&self) { /* safe: construction is guaranteed complete */ }
}
```

**When it's over-applied:** newtype-ing *everything* (every `u32` wrapped in a ceremonial struct) adds friction without protecting a real invariant — reserve the machinery for values that actually *have* rules. And deeply nested typestate can out-clever the next reader; a runtime check with a clear error is sometimes the kinder [KISS](#dry-kiss-yagni) choice. The goal is protecting *genuine* invariants cheaply, not achieving a high score in type-golf. 🏌️

> 🧠 This is the summit of Part B: **the strongest design makes the compiler your co-author.** Encapsulation guards the invariant; value/entity tells you what equality means; and "make illegal states unrepresentable" promotes the invariant from a runtime hope to a compile-time fact. C# gets you a long way with records and closed hierarchies; Rust's enums, newtypes, and typestate take you all the way. When an entire *class* of bugs becomes *unexpressible*, you didn't just follow a heuristic — you deleted the bug's habitat. 🏞️🚫🐛

---

## 🧵 The workbench, and where Part B leaves you

Lay the tools out:

| Heuristic | Move it makes | Over-applied when… |
| --- | --- | --- |
| **Composition over Inheritance** | reuse via has-a, not brittle is-a | banned inheritance even for true, stable is-a |
| **DRY** | one home per piece of *knowledge* | you unify *coincidental* duplication → wrong coupling |
| **KISS** | simplest *sufficient* design | used to skip necessary structure (simplistic) |
| **YAGNI** | defer speculative seams | used against *scheduled/known* variation |
| **Law of Demeter** | talk only to immediate collaborators | applied to fluent APIs & data structures |
| **Tell-Don't-Ask** | behavior where the data lives | forced onto legitimate reads/projections |
| **Value vs Entity** | right equality & lifecycle | everything-an-entity or everything-a-value |
| **Invariants** | make illegal states unrepresentable | newtype/typestate golf with no real rule to guard |

Notice the shape of the whole table: **every heuristic is a paired force.** That's the meta-lesson of [Lens 7](../00-start-here/00-03-the-decomposition-method.md) and of this entire Part — good design is never "maximize X." It's *balancing* cohesion against coupling, DRY against decoupling, structure against simplicity, protection against YAGNI. The reasoning skill isn't knowing the heuristics; it's knowing *which force is winning right now and which way to lean.* ⚖️

That's Part B. You walked in with the four pillars as trivia and walk out with a working model of *why* code is shaped the way it is: pillars control what's known, [SOLID](b-01-solid.md) shapes classes, [GRASP](b-02-grasp.md) assigns responsibilities, [connascence](b-03-cohesion-coupling-connascence.md) measures the binding, and these heuristics make the daily moves — all of it feeding [Lens 5](../00-start-here/00-03-the-decomposition-method.md) (who owns what) and [Lens 7](../00-start-here/00-03-the-decomposition-method.md) (does it hold up). Next stop: the **tactics** themselves — the [design patterns](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md), and, crucially, how to *choose* one. 🧭

## 🎁 Takeaways

- Every heuristic is a **paired force**; a heuristic without its counter-force is a foot-gun. The skill is balancing, not maximizing.
- **Composition over Inheritance**: reuse by has-a; but don't *ban* genuine, stable, substitutable is-a.
- **DRY/KISS/YAGNI**: unify *knowledge* (not coincidences — premature DRY makes the wrong coupling); prefer the simplest *sufficient* design (not simplistic); defer *speculative* futures (not scheduled ones).
- **Law of Demeter**: talk only to immediate collaborators (but don't wage war on fluent APIs).
- **Tell-Don't-Ask**: put behavior where the data lives, killing the anemic model (but reads/projections may legitimately ask).
- **Value vs Entity**: ask *"change an attribute — still the same thing?"* No → value (immutable, equal by contents); Yes → entity (identity over time).
- **Invariants**: **make illegal states unrepresentable.** Guard in constructors (Level 1), then model states so nonsense can't be typed (Level 2). C# records + closed hierarchies get you far; Rust enums, newtypes, and typestate make the compiler your co-author.

---

[← Prev: Cohesion, Coupling & Connascence](b-03-cohesion-coupling-connascence.md) · **B · OO Foundations → Principles & Heuristics** · [Next: Cohesion, Coupling & Connascence — Complete Reference →](b-05-cohesion-coupling-and-connascence-complete.md)
