---
title: "Object Calisthenics"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-09"
summary: "Jeff Bay's nine deliberately-extreme drills — one indent per method, no ELSE, wrap every primitive, first-class collections, one dot per line, no abbreviations, tiny entities, ≤2 instance variables, no getters/setters — each with the OO virtue it trains and how hard to actually apply it in real code."
---

[← Prev: Laws & Principles Catalog](b-08-laws-and-principles-catalog.md) · **B · OO Foundations → Object Calisthenics** · [Next: OO Relationships →](b-10-oo-relationships.md)

# 🤸 Object Calisthenics

In our [software city](../00-start-here/00-02-the-big-picture-map.md), the rest of Part B handed you the *building codes* — [SOLID](b-01-solid.md), [GRASP](b-02-grasp.md), [cohesion & coupling](b-03-cohesion-coupling-connascence.md), the [heuristics that keep designs honest](b-04-principles-and-heuristics.md). **Object Calisthenics is the gym next door.** 🏋️ It's where you train the reflexes those codes assume you already have.

The nine rules come from **Jeff Bay**, in an essay called *"Object Calisthenics"* in **[The ThoughtWorks Anthology](https://pragprog.com/titles/twa/the-thoughtworks-anthology/)** (Pragmatic Bookshelf, 2008). His pitch: take a 1,000-line exercise and write it obeying **all nine rules at once**, cranked to an uncomfortable extreme. You will hate it. That's the point — like a musician drilling scales or a boxer skipping rope, the discomfort burns the underlying instinct (encapsulation, cohesion, low coupling, Tell-Don't-Ask) into muscle memory. Then you walk back onto the production floor and dial each rule to taste.

> ⚠️ **These are drills, not dogma.** As William Durand puts it in his widely-cited [write-up of the rules](https://williamdurand.fr/2013/06/03/object-calisthenics/): *"guides, not laws — find your balance."* Read the [reality-check](#how-hard-should-i-actually-apply-these) at the end **before** you enforce any of these in a code review. Every rule here is somebody's over-applied foot-gun waiting to happen (see [b-04](b-04-principles-and-heuristics.md) on why every heuristic has a zealot).

Each rule below gets: **the drill**, **the OO virtue it trains**, and a **tiny smell → fix**. The two highest-leverage drills — **[Don't Use the ELSE Keyword](#dont-use-the-else-keyword)** and **[Wrap All Primitives and Strings](#wrap-all-primitives-and-strings)** — get the full refactor treatment.

| # | Rule | Virtue it trains | How hard to apply |
| --- | --- | --- | --- |
| 1 | One Level of Indentation | readability · [SLAP](b-08-laws-and-principles-catalog.md#single-level-of-abstraction-principle-slap) | 🟢 good default |
| 2 | Don't Use the ELSE Keyword | polymorphism over flags · [OCP](b-01-solid.md#open-closed-principle-ocp) | 🟢 keep for life |
| 3 | Wrap All Primitives and Strings | invariants · [Value Objects](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) | 🟢 keep for life |
| 4 | First-Class Collections | cohesion · a home for behavior | 🟡 dojo dial |
| 5 | One Dot per Line | [Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter) | 🟢 good default |
| 6 | Don't Abbreviate | honest names · [SRP](b-01-solid.md#single-responsibility-principle-srp) | 🟢 good default |
| 7 | Keep All Entities Small | [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) · SRP | 🟡 dojo dial |
| 8 | No More Than Two Instance Variables | high cohesion · decoupling | 🔴 hardest drill |
| 9 | No Getters/Setters/Properties | [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask) | 🟢 keep for life |

---

## One Level of Indentation per Method

🎯 **The drill:** if a method needs a *second* level of indentation, it's doing two jobs — extract the inner block into its own well-named method.

**Virtue it trains:** methods that read top-to-bottom at a single [level of abstraction](b-08-laws-and-principles-catalog.md#single-level-of-abstraction-principle-slap), which is SRP applied at method scale. Deep nesting is where bugs hide and where "wait, what does this loop do again?" lives.

```csharp
// 🚨 two indents = a loop AND a filter tangled in one method
void Report(IEnumerable<Team> teams) {
    foreach (var team in teams)
        foreach (var p in team.Players)
            if (p.IsActive) Console.WriteLine(p.Name);   // buried three levels down
}

// ✅ one level each — the inner job earns a name (Fowler's Extract Method)
void Report(IEnumerable<Team> teams) {
    foreach (var team in teams) ReportActive(team);
}
void ReportActive(Team team) {
    foreach (var p in team.Players) PrintIfActive(p);
}
```

**See:** [SLAP](b-08-laws-and-principles-catalog.md#single-level-of-abstraction-principle-slap) · [SRP](b-01-solid.md#single-responsibility-principle-srp) · this pairs naturally with the next rule (nesting usually hides an `else`).

---

## Don't Use the ELSE Keyword

🎯 **The drill (flagship):** write branching code with **zero** `else` keywords. The `else` itself is innocent; what it *enables* is the arrow-shaped validation pyramid and the endless `if/else` ladder that switches on a status code. Banning it forces two much better moves.

**Move 1 — guard clauses.** Handle the edge case and `return` early ([Fail Fast](b-08-laws-and-principles-catalog.md#fail-fast)), so the happy path un-indents to the left margin. **Move 2 — polymorphism.** When your `if/else` is branching on a *type or status*, that's a class hierarchy struggling to be born ([State](../part-c-design-patterns/c-03-behavioral.md#state) / [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) / [Null Object](../part-c-design-patterns/c-03-behavioral.md#null-object)).

Here's what you're looking at: a method that first drowns in a null-check pyramid, then ladders through an account status. Both smells, one refactor.

```csharp
// 🚨 BEFORE — a validation pyramid wrapped around an if/else ladder on a status code
public string Describe(Account account)
{
    if (account != null)
    {
        if (account.Status == Status.Active)
            return $"{account.Owner} is active";
        else if (account.Status == Status.Frozen)
            return $"{account.Owner} is frozen";
        else
            return $"{account.Owner} is closed";
    }
    else
    {
        return "no account on file";
    }
}
```

```csharp
// ✅ AFTER — a guard clause deletes the outer else; the status ladder becomes polymorphism.
public string Describe(Account account)
{
    if (account is null) return "no account on file";   // guard: edge case leaves early
    return account.State.Describe(account.Owner);        // tell the state to speak for itself
}

// The enum + if/else ladder becomes a tiny type family — each state owns its own answer.
public interface IAccountState { string Describe(string owner); }
public sealed class Active : IAccountState { public string Describe(string o) => $"{o} is active"; }
public sealed class Frozen : IAccountState { public string Describe(string o) => $"{o} is frozen"; }
public sealed class Closed : IAccountState { public string Describe(string o) => $"{o} is closed"; }
```

**Takeaway:** the deleted `else` is just the receipt — the real prize is that *a branch on state became a set of objects*, each holding its own answer. When a fourth status (`Pending`) arrives, you add a class; you don't hunt down every `if/else` ladder and pray you found them all. That's [Open-Closed](b-01-solid.md#open-closed-principle-ocp) falling out of a drill. Use judgment, though: a single two-armed `if/else` guarding one local decision is often *clearer* than a hierarchy — reach for polymorphism when the **same** condition is tested in more than one place.

**See:** [State](../part-c-design-patterns/c-03-behavioral.md#state) · [Null Object](../part-c-design-patterns/c-03-behavioral.md#null-object) · [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) · [Fail Fast](b-08-laws-and-principles-catalog.md#fail-fast) · worked end-to-end in [e-06 anti-patterns](../part-e-combinations/e-06-anti-patterns-and-smells.md).

---

## Wrap All Primitives and Strings

🎯 **The drill (flagship):** never let a naked `decimal`, `int`, or `string` that *carries meaning and rules* travel through your system. Wrap it in a type. This is the antidote to **Primitive Obsession** — the most common smell in enterprise code.

Why it matters: a bare `decimal amount` and `string currency` force every caller to *agree, by unwritten convention*, that the amount is in that currency, is never negative, and is never added to a different currency. That shared unspoken agreement is **[Connascence of Meaning](b-05-cohesion-coupling-and-connascence-complete.md#connascence-full-reference)** smeared across every call site — change the convention and every caller silently breaks.

```csharp
// 🚨 BEFORE — Primitive Obsession: meaning-free, rule-free, and easy to misuse.
decimal Charge(decimal amount, string currency) { /* ... */ }
Charge(-50m, "");                 // negative? blank currency? the compiler shrugs. 🤷
var wrong = usdAmount + eurAmount; // adding dollars to euros compiles fine. 💸
```

```csharp
// ✅ AFTER — a Value Object makes the meaning explicit and the invalid state impossible.
public readonly record struct Money
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency)
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount));
        if (string.IsNullOrWhiteSpace(currency)) throw new ArgumentException("currency required");
        (Amount, Currency) = (amount, currency);          // invariant guarded at construction
    }

    // Behavior lives WITH the data — and the type flatly refuses to mix currencies.
    public Money Add(Money other) =>
        other.Currency == Currency
            ? new Money(Amount + other.Amount, Currency)
            : throw new InvalidOperationException("cannot add different currencies");
}
```

**Takeaway:** the primitive knew nothing; `Money` knows it can't be negative, can't be blank, and can't be added to euros. Every rule that used to live scattered across callers now has **one home**. Because it's a `record struct`, two `Money(5, "USD")` values are *equal by contents* — the defining trait of a [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) (identity by value, not reference; see [Value vs Entity](b-04-principles-and-heuristics.md#value-vs-entity)). This is exactly [making illegal states unrepresentable](b-04-principles-and-heuristics.md#invariants).

> 🦀 **Rust angle:** this is the *newtype* pattern, and Rust makes it nearly free: `struct Money { amount: Decimal, currency: Currency }` or a single-field `struct Email(String)` with a validating constructor. The type system then refuses to let an `Email` stand in for a `UserId` — a whole class of bugs deleted at compile time.

**See:** [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) · the [Money enterprise pattern](../part-c-design-patterns/c-05-enterprise-patterns.md#money) · [Invariants](b-04-principles-and-heuristics.md#invariants) · [Connascence of Meaning](b-05-cohesion-coupling-and-connascence-complete.md#connascence-full-reference) · used throughout [e-02 order checkout](../part-e-combinations/e-02-case-order-checkout.md).

---

## First-Class Collections

🎯 **The drill:** any class that contains a collection should contain **no other member variables**. The collection gets promoted to its own class, so its behaviors — filtering, totalling, enforcing "no duplicates" — get a proper home instead of leaking into free-floating helper methods.

**Virtue it trains:** cohesion. A raw `List<LineItem>` sitting inside `Order` invites `Total()`, `AddItem()`, and dedup logic to sprawl across the codebase. Wrap it, and the collection's rules live *with* the collection.

```csharp
// A dedicated type gives the collection's behavior (and invariants) one home.
public sealed class Basket                       // holds the list and NOTHING else
{
    private readonly List<LineItem> _items = new();
    public void Add(LineItem item) => _items.Add(item);
    public Money Total() => _items.Aggregate(Money.Zero, (sum, i) => sum.Add(i.Subtotal));
}
```

**See:** this is a collection given a real [role name](../part-d-lingo-concepts/d-03-data-and-state.md#registry) — a `Basket`, `Registry`, or [Catalog](../part-d-lingo-concepts/d-03-data-and-state.md#catalog), never a bare list · [SRP](b-01-solid.md#single-responsibility-principle-srp) · [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation).

---

## One Dot per Line

🎯 **The drill:** at most one `.` per line — don't chain *through* strangers like `order.Customer.Address.Country.TaxRate`. Ask your immediate collaborator; let *it* talk to its neighbors.

This is the **[Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter)** wearing a stopwatch (its full treatment, including *when it's over-applied*, lives in b-04). The train-wreck chain hard-codes the *shape* of an object graph you don't own, piling on [stamp/content coupling](b-03-cohesion-coupling-connascence.md#coupling).

**Important exemption:** fluent interfaces and method chaining are *not* strangers. `items.Where(...).Select(...).OrderBy(...)` or `new RequestBuilder().WithHeader(...).WithBody(...)` return `this` (or a pipeline), so those dots are fine — the drill targets *reaching through unrelated objects*, not *using one object's own fluent API*.

**See:** [Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter) (owns this) · [coupling](b-03-cohesion-coupling-connascence.md#coupling).

---

## Don't Abbreviate

🎯 **The drill:** never shorten a name. `genymdhms` → `generationTimestamp`. But the *real* lesson is subtler: **if a name feels too long to type, the name isn't the problem — the design is.**

**Virtue it trains:** naming honesty as a *design smell detector*. If you're tempted to abbreviate because a name is *repeated* everywhere, that's duplication asking to become a method. If a name needs a pile of qualifiers (`processOrderForShippingWithTax`), that method is doing too much — an [SRP](b-01-solid.md#single-responsibility-principle-srp) violation wearing a long coat. Fix the design; the name shrinks on its own.

**See:** [SRP](b-01-solid.md#single-responsibility-principle-srp) · [DRY](b-04-principles-and-heuristics.md#dry-kiss-yagni) · role names in [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).

---

## Keep All Entities Small

🎯 **The drill:** no class over **~50 lines**, no package/namespace over **~10 files**. (Durand notes 50→150 lines is defensible for real code — the small number is the *training weight*.)

**Virtue it trains:** cohesion and SRP at file scale. A class you can read on one screen is a class you can hold in your head, and a 50-line ceiling makes a god class physically impossible — the moment it bloats, the rule forces you to find the second responsibility hiding inside and extract it.

**See:** [SRP](b-01-solid.md#single-responsibility-principle-srp) · [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) · this is the human-scale twin of the [size metrics](b-07-oo-design-metrics.md#weighted-methods-per-class-wmc) in b-07.

---

## No Classes With More Than Two Instance Variables

🎯 **The drill:** the hardest rule in the set — a class may hold **at most two** instance variables. It sounds arbitrary; its purpose is to *force* two habits: group related fields into [value objects](#wrap-all-primitives-and-strings), and split "objects that maintain a single state" from "objects that coordinate two others."

```
// 🚨 five loose fields — low cohesion, screaming for grouping
class User { string first; string last; string street; string city; string zip; }

// ✅ two cohesive members — Name and Address are value objects; User coordinates the two
class User { Name name; Address address; }
```

**Virtue it trains:** high cohesion and decoupling. Nine times out of ten the cap isn't really about "two" — it's the pressure that *reveals* the `Name` and `Address` value objects that were hiding in a bag of loose primitives all along.

**See:** [Wrap All Primitives](#wrap-all-primitives-and-strings) (its natural partner) · [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) · [cohesion](b-03-cohesion-coupling-connascence.md#cohesion).

---

## No Getters, Setters, or Properties

🎯 **The drill:** [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask) turned up to eleven. Don't expose state through accessors and then make decisions *about* that state from the outside — **tell the object what you want done** and let it decide, using the data it already owns.

```csharp
// 🚨 ASK: pull the balance out, decide externally, reach back in to mutate. Anemic. 🥀
if (account.Balance >= amount) account.Balance -= amount;

// ✅ TELL: hand over the intent; the account guards its own invariant.
account.Withdraw(amount);
```

**The nuance (read before you delete every getter):** accessors used purely for **display, serialization, or mapping to a [DTO](../part-c-design-patterns/c-05-enterprise-patterns.md#dto)** are fine — you can't "tell" an object to render itself in seventeen unrelated UIs. The rule targets *decisions that belong to the object's own invariants*, not every read of every value. This is the [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) pillar with teeth.

**See:** [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask) (owns this) · [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) · the anemic-domain smell in [e-06](../part-e-combinations/e-06-anti-patterns-and-smells.md).

---

## How hard should I actually apply these?

Here's the part the rules themselves don't shout: **Object Calisthenics is a gym, not a style guide.** Bay designed the nine to be applied *all at once, on a small kata*, precisely because that's uncomfortable enough to rewire your instincts. Shipping production code under all nine simultaneously is neither expected nor wise — and turning any of them into a linter-enforced mandate is how you recreate the [over-applied-heuristic foot-gun](b-04-principles-and-heuristics.md) from b-04.

A practical calibration once the drill has done its job:

- **🟢 Keep for life.** Rule 2 (guard clauses + polymorphism over status flags), Rule 3 (wrap meaningful primitives), Rule 9 (Tell-Don't-Ask). These graduate straight into good production instinct — apply them by default.
- **🟢 Good defaults, relax with judgment.** Rule 1 (shallow methods), Rule 5 (Demeter, *minus* fluent APIs), Rule 6 (honest names). Follow them unless a local exception is genuinely clearer.
- **🟡 Dojo dials.** Rule 4 (first-class collections *everywhere*), Rule 7 (~50 lines), Rule 8 (≤2 instance variables). Crank these to the extreme *in practice*; in real code they land softer — classes around 150 lines, small-but-not-monastic field counts, collections wrapped when they carry real behavior.

The way to *fail* Object Calisthenics isn't to break a rule — it's to obey one as dogma (the Rule 9 zealot who deletes every accessor until the view layer can't render a thing). Drills build reflexes; **judgment ships software.**

---

## 🎁 Takeaways

- **Object Calisthenics = nine exaggerated drills** (Jeff Bay, *The ThoughtWorks Anthology*, 2008) that build OO reflexes. They don't introduce new principles — they're muscle-memory exercises for ones you already met: [SRP](b-01-solid.md#single-responsibility-principle-srp), [Demeter](b-04-principles-and-heuristics.md#law-of-demeter), [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask), [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation).
- **The two highest-leverage drills:** kill the [`else`](#dont-use-the-else-keyword) (a branch on state → polymorphism) and [wrap primitives](#wrap-all-primitives-and-strings) (raw values → value objects with invariants). Master these two and most of the others follow.
- **Drills, not dogma.** Keep rules 2/3/9 for life; treat rules 7/8 as training weights you loosen in production. Enforcing any of them blindly recreates the zealotry warned about in [b-04](b-04-principles-and-heuristics.md).
- **This is the gym; the finished buildings are in [Part E](../part-e-combinations/e-00-the-method-end-to-end.md)** — where these reflexes show up inside full worked cases like [order checkout](../part-e-combinations/e-02-case-order-checkout.md).

---

[← Prev: Laws & Principles Catalog](b-08-laws-and-principles-catalog.md) · **B · OO Foundations → Object Calisthenics** · [Next: OO Relationships →](b-10-oo-relationships.md)
