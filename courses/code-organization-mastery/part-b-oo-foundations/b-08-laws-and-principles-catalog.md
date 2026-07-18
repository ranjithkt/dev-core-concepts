---
title: "Laws & Principles Catalog"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-08"
summary: "A reference catalog of the design laws and principles beyond the b-04 workbench — Separation of Concerns, CQS, the Hollywood Principle/IoC, POLA, Postel's Law, Curly's Law, the Boy Scout Rule, SLAP, Fail Fast, Encapsulate What Varies, Program to an Interface, Favor Immutability, Least Privilege, Least Commitment, and the crisp Dependency Injection vs Dependency Inversion distinction — closing with a table mapping each principle to the force it serves."
---

[← Prev: OO Design Metrics](b-07-oo-design-metrics.md) · **B · OO Foundations → Laws & Principles Catalog** · [Next: Object Calisthenics →](b-09-object-calisthenics.md)

# 📖 Laws & Principles Catalog

[b-04](b-04-principles-and-heuristics.md) stocked the **workbench** — the heuristics you reach for mid-keystroke: [DRY/KISS/YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni), [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance), the [Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter), [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask), [Value vs Entity](b-04-principles-and-heuristics.md#value-vs-entity), and [Invariants](b-04-principles-and-heuristics.md#invariants). Those already have a home; this lesson does **not** re-teach them.

This is the **reference shelf** — the named laws and principles that round out the vocabulary. Each entry is a dictionary card: a one-line definition, *why it matters*, a tiny example or smell, and where else in the course it lives. Two get the full treatment because they are the ones people most often get wrong: **Command-Query Separation** (a query that quietly mutates) and **Dependency Injection vs Dependency Inversion** (the perennial name mix-up). The last section is a synthesis — a map of which force each principle actually serves. 🗺️

---

## Separation of Concerns (SoC)

**Definition:** split a program into distinct sections, each addressing a separate *concern*, with as little overlap as possible.

SoC is the grandparent of nearly everything else in Part B — [layering](../part-a-layering/a-00-what-layers-are-and-why.md), [SRP](b-01-solid.md#single-responsibility-principle-srp), [high cohesion](b-02-grasp.md#high-cohesion) and [low coupling](b-02-grasp.md#low-coupling) are all SoC applied at different scales. **Why it matters:** when concerns are tangled, a change to one (say, the SQL dialect) forces you to read and risk another (the business rule sitting in the same method). The classic smell is a single method that parses input, applies a pricing rule, *and* renders HTML — three reasons to change welded together. Cross-ref: [SRP](b-01-solid.md#single-responsibility-principle-srp), [b-03 cohesion](b-03-cohesion-coupling-connascence.md#cohesion). ([source](https://en.wikipedia.org/wiki/Separation_of_concerns))

---

## Command-Query Separation (CQS)

**Definition (Bertrand Meyer):** every method should be either a **command** that changes state and returns nothing, or a **query** that returns a value and causes *no observable change* — **never both**. Asking a question must not change the answer.

**Why it matters:** queries that are free of side effects can be called in any order, repeated, cached, and reasoned about like math. The moment a "getter" mutates, callers get burned by spooky action at a distance — the second call returns something different, and nobody knows why. It is the read-side partner of [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask).

Here is the subtle violation — a method that *looks* like a query but mutates on the sly:

```csharp
// 🚨 Violates CQS: NextId() reads like a question but advances internal state as a side effect.
public sealed class IdGenerator
{
    private int _last;
    public int NextId() => ++_last;   // returns a value AND mutates. Call it twice, get two answers.
}

// A caller logging "the current id" accidentally BURNS an id — a query with a hidden command inside.
log.Info($"about to assign id {gen.NextId()}");   // oops: consumed an id just to log it
```

Split the command from the query and the surprise disappears:

```csharp
// ✅ Query is pure (repeatable, cacheable); the command's mutation is explicit at the call site.
public sealed class IdGenerator
{
    private int _next;
    public int Peek() => _next;                 // QUERY: no side effect, safe to call anywhere
    public int Allocate() => _next++;           // COMMAND: the mutation is named and intentional
}

log.Info($"about to assign id {gen.Peek()}");   // logging no longer consumes anything
var id = gen.Allocate();                        // consuming an id is now a deliberate act
```

Scaled up to the architecture, CQS becomes **CQRS** (separate read and write models). Note the one principled exception everyone cites: `stack.Pop()` returns *and* mutates — sometimes an atomic "remove-and-return" is worth the CQS bend, but make it a conscious exception, not a habit. Cross-ref: [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask), [POLA](#principle-of-least-astonishment-pola). ([source](https://martinfowler.com/bliki/CommandQuerySeparation.html))

---

## Hollywood Principle and Inversion of Control (IoC)

**Definition:** "Don't call us, we'll call you." Under **Inversion of Control**, your code does not drive the flow — the framework or runtime owns the main loop and calls *into* your code at the right moments.

**Why it matters:** it is what makes a framework a framework rather than a library. You write the `onClick` handler, the `@Override` template step, the plugin — the container decides *when* to invoke it. This inverts the dependency arrow so the reusable core never has to know your concrete types. The smell of *not* doing this: your `main()` micromanaging every step and polling for work instead of registering a callback. [Dependency Injection](#dependency-injection-vs-dependency-inversion) is the most common *specific* form of IoC, and [Template Method](../part-c-design-patterns/c-03-behavioral.md#template-method) is IoC at the class level. Cross-ref: [DIP](b-01-solid.md#dependency-inversion-principle-dip), [DI pattern](../part-c-design-patterns/c-01-creational.md#dependency-injection). ([source](https://martinfowler.com/bliki/HollywoodPrinciple.html))

---

## Principle of Least Astonishment (POLA)

**Definition:** a component should behave the way most users would expect; if a feature is surprising, it should probably be redesigned — even when the surprising behavior is technically "correct."

**Why it matters:** names, signatures, and defaults are a contract with the reader's intuition. Break it and you buy a permanent tax in bugs and double-takes. Smells: an `equals()` that mutates, a `size()` that is secretly O(n), a `getUser()` that hits the network and can throw, a boolean parameter that inverts the obvious behavior. POLA is why [CQS](#command-query-separation-cqs) matters and why good naming ([Curly's Law](#curlys-law)) matters. Cross-ref: [CQS](#command-query-separation-cqs). ([source](https://en.wikipedia.org/wiki/Principle_of_least_astonishment))

---

## Robustness Principle (Postel's Law)

**Definition (Jon Postel, from the early TCP specs — RFC 761 / RFC 1122):** "Be conservative in what you send, be liberal in what you accept."

**Why it matters:** it kept the early internet interoperable — a receiver that tolerates minor deviations lets independently built systems talk. **The counter-force (important):** decades later, "liberal acceptance" is recognized as a double-edged sword — lenient parsers accumulate divergent behaviors, mask upstream bugs, and open security holes. Modern guidance leans toward strictness at trust boundaries: accept a *well-defined* input and reject the rest loudly, which is exactly [Fail Fast](#fail-fast) pulling the other way. Use Postel for *forward-compatible tolerance* (ignore unknown optional fields), not as license to accept garbage. Cross-ref: [Fail Fast](#fail-fast). ([source](https://en.wikipedia.org/wiki/Robustness_principle))

---

## Curly's Law

**Definition (popularized by Jeff Atwood):** a name — a variable, a function, a class — should mean *one thing and one thing only*, and do that one thing.

**Why it matters:** it unifies several ideas under a memorable banner — a variable that holds "the user, or their id, or -1 if missing" is three concepts fighting over one box, and every reader has to reconstruct which meaning is live. That ambiguity is where bugs breed. Curly's Law is [DRY](b-04-principles-and-heuristics.md#dry-kiss-yagni) and [SRP](b-01-solid.md#single-responsibility-principle-srp) compressed to the level of a single identifier. Smell: reusing one variable for two purposes, or a flag parameter that makes a function do two jobs. Cross-ref: [SLAP](#single-level-of-abstraction-principle-slap), [SRP](b-01-solid.md#single-responsibility-principle-srp). ([source](https://blog.codinghorror.com/curlys-law-do-one-thing/))

---

## The Boy Scout Rule

**Definition (Robert C. Martin, *Clean Code*):** "Always leave the code cleaner than you found it."

**Why it matters:** rot is incremental, so the cure must be too. Every time you touch a file, make one small improvement — rename a cryptic variable, extract a confusing block, delete dead code. No cleanup PR ever gets scheduled; continuous tiny refactors keep [connascence](b-03-cohesion-coupling-connascence.md#connascence) low without a risky big-bang rewrite. The anti-pattern is "I'm only here to fix one bug, I won't touch the mess" — which guarantees the mess compounds. Cross-ref: [b-04 heuristics](b-04-principles-and-heuristics.md). ([source](https://lawsofsoftwareengineering.com/laws/boy-scout-rule/))

---

## Single Level of Abstraction Principle (SLAP)

**Definition (*Clean Code*):** every statement inside a function should sit at the *same* level of abstraction. Don't mix high-level policy with low-level mechanics in one body.

**Why it matters:** a reader can understand a function only if it reads like a coherent paragraph, not a paragraph with a machine-code footnote glued in. The fix is the "step-down rule": each function tells a story one level down, delegating the details to well-named helpers. Smell: a `checkout()` that computes a discount policy *and* fiddles with a `StringBuilder` and a byte offset in the same ten lines. Extract the low-level steps behind intention-revealing names. Cross-ref: [Curly's Law](#curlys-law), [cohesion](b-03-cohesion-coupling-connascence.md#cohesion). ([source](https://www.oreilly.com/library/view/clean-code-a/9780135398586/))

---

## Fail Fast

**Definition:** detect errors as early as possible and stop immediately at the point of failure, rather than limping onward with corrupt state.

**Why it matters:** a loud failure *at the cause* is cheap to diagnose; silent corruption discovered three subsystems later is expensive and sometimes unrecoverable. Validate arguments at the boundary, assert invariants, and refuse to construct invalid objects (see [Invariants](b-04-principles-and-heuristics.md#invariants)). It is the deliberate tension against [Postel's Law](#robustness-principle-postels-law): be strict where a mistake is dangerous.

```rust
// 🦀 Fail fast at the boundary: return the error the instant the invariant is violated,
// so no caller ever holds a half-valid Config. `?` propagates it up immediately.
fn load(raw: &str) -> Result<Config, ConfigError> {
    let port: u16 = raw.parse().map_err(|_| ConfigError::BadPort)?;   // stop here, not 40 lines later
    Config::new(port)
}
```

Cross-ref: [Invariants](b-04-principles-and-heuristics.md#invariants), [POLA](#principle-of-least-astonishment-pola). ([source](https://en.wikipedia.org/wiki/Fail-fast))

---

## Encapsulate What Varies

**Definition (the first design principle in the GoF *Design Patterns*):** identify the aspects of your application that vary, and separate them from what stays the same, hiding the variation behind a stable interface.

**Why it matters:** this single sentence is the seed of almost every design pattern. Isolate the volatile part and you can change it without disturbing its neighbors — new variants slot in without editing existing code (that's [OCP](b-01-solid.md#open-closed-principle-ocp) as a result). GRASP names the same move [Protected Variations](b-02-grasp.md#protected-variations); [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) is its canonical realization (pull the varying algorithm behind an interface). Smell: a growing `switch` on a "type" field scattered across the codebase — that variation wants its own encapsulated seam. Cross-ref: [Protected Variations](b-02-grasp.md#protected-variations), [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy), [OCP](b-01-solid.md#open-closed-principle-ocp). ([source](https://en.wikipedia.org/wiki/Design_Patterns))

---

## Program to an Interface, Not an Implementation

**Definition (the second GoF design principle):** depend on the abstract *type* (the contract), not a concrete class.

**Why it matters:** coding against the contract lets you substitute any conforming implementation — a real one in production, a fake in tests, a decorated one later — without touching the caller. It is [LSP](b-01-solid.md#liskov-substitution-principle-lsp) and [DIP](b-01-solid.md#dependency-inversion-principle-dip) at the level of a single variable declaration. Smell: a field typed as `ArrayList` (or `SqlUserRepository`) when the code only needs "a list" (or "a place to load users").

```rust
// ✅ Accept the capability, not the concrete: any type that can read works, and tests pass a fake.
fn summarize(src: &mut impl std::io::Read) -> std::io::Result<usize> { /* ... */ }
// (C#: accept IReader/IEnumerable<T>, not FileReader/List<T>.)
```

Cross-ref: [DIP](b-01-solid.md#dependency-inversion-principle-dip), [DI pattern](../part-c-design-patterns/c-01-creational.md#dependency-injection), [LSP](b-01-solid.md#liskov-substitution-principle-lsp). ([source](https://en.wikipedia.org/wiki/Design_Patterns))

---

## Favor Immutability

**Definition:** prefer objects whose observable state cannot change after construction.

**Why it matters:** an immutable object is automatically thread-safe, freely shareable, safe to use as a dictionary key, and can never drift into an invalid state after it passes its constructor's guard — so it pairs perfectly with [Invariants](b-04-principles-and-heuristics.md#invariants) and [value objects](b-04-principles-and-heuristics.md#value-vs-entity). In C# reach for `record` and `readonly`; in Rust bindings are immutable by default and mutation is opt-in with `mut`. Smell: a shared mutable object passed across threads and defended with a tangle of locks — often the mutation wasn't needed at all. Cross-ref: [Value vs Entity](b-04-principles-and-heuristics.md#value-vs-entity), [Invariants](b-04-principles-and-heuristics.md#invariants). ([source](https://en.wikipedia.org/wiki/Immutable_object))

---

## Principle of Least Privilege

**Definition:** grant every component, module, or user only the access it actually needs to do its job — and no more.

**Why it matters:** it shrinks the blast radius. A buggy or compromised part can only reach what it was given, so a mistake stays contained. In code this is [encapsulation](b-00-oo-pillars-in-practice.md#encapsulation) with intent: private-by-default fields, the narrowest interface that works ([ISP](b-01-solid.md#interface-segregation-principle-isp)), read-only handles instead of read-write ones, scoped tokens instead of admin keys. Smell: everything `public`, one god-object holding every capability, a service handed the whole database when it needs one table. Cross-ref: [Encapsulation](b-00-oo-pillars-in-practice.md#encapsulation), [ISP](b-01-solid.md#interface-segregation-principle-isp). ([source](https://en.wikipedia.org/wiki/Principle_of_least_privilege))

---

## Principle of Least Commitment

**Definition:** defer decisions and bindings for as long as is reasonable, keeping future options open.

**Why it matters:** the later you bind a choice, the cheaper it is to change your mind — depend on an abstraction and the concrete implementation can be picked at wiring time rather than baked into every caller. It is the design-time sibling of [YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni) (don't lock in what you don't yet need) and a driver of [loose coupling](b-02-grasp.md#low-coupling). **The counter-force:** deferring *forever* is analysis paralysis — least commitment keeps options open, it does not excuse never deciding. Cross-ref: [YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni), [Program to an Interface](#program-to-an-interface-not-an-implementation). ([source](https://wiki.c2.com/?PrincipleOfLeastCommitment))

---

## Dependency Injection vs Dependency Inversion

These two are constantly confused because they share a word and usually appear together — but they are **different kinds of thing**: one is a *principle* (a design goal), the other is a *technique* (a way to achieve it).

- **Dependency Inversion (DIP)** — the *principle* ([SOLID's D](b-01-solid.md#dependency-inversion-principle-dip)): high-level policy should not depend on low-level detail; **both depend on an abstraction**, and the abstraction is owned by the high-level module. It's about *which way the dependency arrow points*.
- **Dependency Injection (DI)** — the *technique* ([a creational pattern](../part-c-design-patterns/c-01-creational.md#dependency-injection)): instead of an object constructing its own collaborators, they are **supplied from outside** (constructor, setter, or method injection), often automated by an IoC container. It's about *how an object gets its collaborators*.

Watch the same class fail both, then satisfy both:

```csharp
// 🚨 Neither: OrderService reaches DOWN to a concrete detail AND builds it itself.
public sealed class OrderService
{
    private readonly SqlOrderRepository _repo = new();   // hard-wired concrete → violates DIP,
    public void Place(Order o) => _repo.Save(o);         // and self-constructed → no DI
}

// ✅ DIP: depend on an abstraction the high-level module owns.  ✅ DI: it's handed in from outside.
public interface IOrderRepository { void Save(Order o); }   // abstraction (owned by the policy layer)

public sealed class OrderService(IOrderRepository repo)      // constructor INJECTION supplies it
{
    public void Place(Order o) => repo.Save(o);             // now testable + swappable
}
```

The clarifying part: **the two are independent.** You can do DI *without* DIP — injecting a *concrete* class still supplies it from outside but keeps you coupled to a detail (no abstraction, no inversion). And you can honor DIP *without* a container — hand-wiring the interface in `Main()` is still inversion, just manual. DI is the delivery truck; DIP is the direction the road runs. Both are forms of the [Hollywood Principle / IoC](#hollywood-principle-and-inversion-of-control-ioc). Cross-ref: [DIP](b-01-solid.md#dependency-inversion-principle-dip), [DI pattern](../part-c-design-patterns/c-01-creational.md#dependency-injection). ([source](https://en.wikipedia.org/wiki/Dependency_injection))

---

## How SOLID, GRASP, and These Laws Relate

None of these principles is truly independent. They are different-sized handles on the **same two master forces** you met in [b-03](b-03-cohesion-coupling-connascence.md) — *maximize cohesion, minimize coupling* — in service of *protecting invariants* and *absorbing change safely*. Read the catalog as one idea seen from many angles:

| Force being served | SOLID | GRASP | Laws & heuristics (b-04 + this catalog) |
| --- | --- | --- | --- |
| **One clear responsibility (high cohesion)** | [SRP](b-01-solid.md#single-responsibility-principle-srp) | [Information Expert](b-02-grasp.md#information-expert), [High Cohesion](b-02-grasp.md#high-cohesion) | [Curly's Law](#curlys-law), [SLAP](#single-level-of-abstraction-principle-slap), [SoC](#separation-of-concerns-soc) |
| **Depend on abstractions (loose coupling)** | [DIP](b-01-solid.md#dependency-inversion-principle-dip), [ISP](b-01-solid.md#interface-segregation-principle-isp) | [Low Coupling](b-02-grasp.md#low-coupling), [Indirection](b-02-grasp.md#indirection) | [Program to an Interface](#program-to-an-interface-not-an-implementation), [DI vs DIP](#dependency-injection-vs-dependency-inversion), [Hollywood/IoC](#hollywood-principle-and-inversion-of-control-ioc), [Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter) |
| **Absorb change without edits** | [OCP](b-01-solid.md#open-closed-principle-ocp) | [Protected Variations](b-02-grasp.md#protected-variations), [Polymorphism](b-02-grasp.md#polymorphism) | [Encapsulate What Varies](#encapsulate-what-varies), [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance), [Least Commitment](#principle-of-least-commitment) |
| **Honest, substitutable contracts** | [LSP](b-01-solid.md#liskov-substitution-principle-lsp) | [Polymorphism](b-02-grasp.md#polymorphism) | [POLA](#principle-of-least-astonishment-pola), [Postel's Law](#robustness-principle-postels-law), [Program to an Interface](#program-to-an-interface-not-an-implementation) |
| **Protect invariants / correctness** | (SRP + DIP support it) | [Information Expert](b-02-grasp.md#information-expert) | [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask), [Invariants](b-04-principles-and-heuristics.md#invariants), [Favor Immutability](#favor-immutability), [Fail Fast](#fail-fast), [CQS](#command-query-separation-cqs), [Least Privilege](#principle-of-least-privilege) |
| **Restraint / simplicity** | — | [Pure Fabrication](b-02-grasp.md#pure-fabrication) (used sparingly) | [DRY/KISS/YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni), [Boy Scout Rule](#the-boy-scout-rule) |

Two lessons fall out of the map. **First, the overlaps are not redundancy** — "Encapsulate What Varies" (GoF), "Protected Variations" (GRASP), and "Open-Closed" (SOLID) are the *same insight* named by three communities; recognizing that is what turns a pile of rules into a single mental model. **Second, the tensions are real and deliberate:** [Postel's Law](#robustness-principle-postels-law) pulls against [Fail Fast](#fail-fast), [DRY](b-04-principles-and-heuristics.md#dry-kiss-yagni) pulls against decoupling, and [Least Commitment](#principle-of-least-commitment) pulls against YAGNI's "decide now." As [b-04 taught](b-04-principles-and-heuristics.md), good design is never "maximize X" — it is knowing *which force is winning right now, and which way to lean.* ⚖️ ([source](https://en.wikipedia.org/wiki/GRASP_(object-oriented_design)))

---

[← Prev: OO Design Metrics](b-07-oo-design-metrics.md) · **B · OO Foundations → Laws & Principles Catalog** · [Next: Object Calisthenics →](b-09-object-calisthenics.md)
