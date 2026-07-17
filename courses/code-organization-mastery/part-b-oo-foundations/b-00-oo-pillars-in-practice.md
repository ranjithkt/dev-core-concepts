---
title: "The Four Pillars, in Practice"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-00"
summary: "Encapsulation, Abstraction, Inheritance, and Polymorphism — not as textbook definitions, but as design decisions: what each buys you, how each is misused, and how each translates to Rust, which has no inheritance at all."
---

[← Prev: Choosing a Style](../part-a-layering/a-04-choosing-a-style-decision-guide.md) · **B · OO Foundations → The Four Pillars** · [Next: SOLID →](b-01-solid.md)

# 🏛️ The Four Pillars, in Practice

Every OO tutorial opens with the same four words — **Encapsulation, Abstraction, Inheritance, Polymorphism** — recites a one-line definition each, and moves on. You memorized them for an exam and promptly filed them under "trivia I can recite but never *use*." 🗄️

This lesson is different. We're not here to *define* the pillars; you can get definitions from any glossary. We're here to teach you to **reason with them**: to recognize the moment in a design when a pillar is the right tool, to spot when someone's holding it upside-down, and — because this course speaks Rust too — to see how each idea survives the jump to a language with **no classes-inheriting-classes at all**. That last part is sneaky-valuable: watching an idea translate (or refuse to) tells you what the idea *actually was* underneath the syntax. 🧬

Where does this sit in the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md)? Two places. Lens 1 (Capabilities & Language) turns the words in a requirement into candidate **types and behaviors** — and *how* you draw those types is an encapsulation-and-abstraction decision. Lens 5 (Responsibilities & Role Names) hands each component **one job** — and polymorphism is how you let that one job have many implementations without the caller caring. So the pillars aren't a preamble; they're the raw physics the whole method runs on. 🌌

> 🧠 **The through-line for the whole lesson:** each pillar is a way of *controlling what one part of the program is allowed to know about another*. Encapsulation hides state. Abstraction hides implementation behind intent. Polymorphism hides *which* implementation. Inheritance… tries to hide differences between related things, and that's exactly where it gets into trouble.

---

## Encapsulation

> 🔒 *"Who is allowed to touch this?"*

**The textbook line:** bundle data with the code that operates on it, and hide the data behind a public interface.

**How you actually reason about it:** encapsulation is about **protecting invariants** (the truths a type must always uphold — we give them a whole section in [b-04](b-04-principles-and-heuristics.md#invariants)). The question isn't "should I make this field private?" — it's *"what rule about this data must never be violated, and who could violate it if I let them?"* If a `BankAccount` must never have a balance below its overdraft limit, then a public, freely-settable `Balance` field is a loaded gun pointed at that rule. Encapsulation is you taking the gun away. 🔫🚫

**What it buys you:** a **small, guarded surface**. Callers can only move the object through legal transitions, so bugs that would corrupt state become *impossible to express* rather than *merely discouraged*. This is the difference between "please don't set the balance directly 🙏" (a comment nobody reads) and "you *can't* set the balance directly" (a compiler error).

Here's the pillar doing real work — notice every mutation funnels through a method that enforces the rule:

```csharp
// The invariant: balance may never drop below the negotiated overdraft limit.
public sealed class BankAccount
{
    private decimal _balance;
    private readonly decimal _overdraftLimit;

    public BankAccount(decimal openingBalance, decimal overdraftLimit)
    {
        if (overdraftLimit > 0)
            throw new ArgumentException("Overdraft limit is expressed as a negative floor.");
        _balance = openingBalance;
        _overdraftLimit = overdraftLimit;
    }

    public decimal Balance => _balance;   // read is fine; write is not

    public void Withdraw(decimal amount)
    {
        if (amount <= 0) throw new ArgumentException("Amount must be positive.");
        if (_balance - amount < _overdraftLimit)
            throw new InvalidOperationException("Withdrawal breaches overdraft limit.");
        _balance -= amount;   // the ONLY path that changes balance downward
    }

    public void Deposit(decimal amount)
    {
        if (amount <= 0) throw new ArgumentException("Amount must be positive.");
        _balance += amount;
    }
}
```

The point isn't the `private` keyword — it's that **there is exactly one door into a state change, and a guard stands at it.** Take the guard away (expose a `public decimal Balance { get; set; }`) and you haven't just loosened style; you've deleted the invariant.

**How it's misused:**
- 🎭 **Fake encapsulation** — private fields with a `get`/`set` for every one. Congratulations, you've written a struct with extra ceremony; the invariant is still unguarded. Getters and setters that do nothing but read and write are the field, wearing a disguise.
- 🕳️ **Leaking internals** — returning a mutable reference to an inner collection (`public List<Order> Orders => _orders;`). Now any caller can `.Clear()` your internal state from the outside. Return a read-only view (`IReadOnlyList<Order>`) instead.
- 🥊 **Anemic domain models** — objects that are *all* public data and *no* behavior, with the rules living in some far-away `Service`. That's not encapsulation; that's a database row cosplaying as an object. (We come back to this under [Tell-Don't-Ask](b-04-principles-and-heuristics.md#tell-dont-ask).)

### 🦀 Rust translation: privacy is a *module* property, not a *class* property

Rust has no classes, so encapsulation isn't drawn around an object — it's drawn around a **module**. Fields are private by default; `pub` opens them; `pub(crate)` opens them only within your crate. The guard-at-the-door pattern is identical; only the boundary moves from "the class" to "the module":

```rust
mod banking {
    pub struct BankAccount {
        balance: f64,          // private to the module by default — no `pub`
        overdraft_limit: f64,  // (in real code, use a Money type, not f64)
    }

    impl BankAccount {
        pub fn open(opening_balance: f64, overdraft_limit: f64) -> Result<Self, String> {
            if overdraft_limit > 0.0 {
                return Err("Overdraft limit is expressed as a negative floor.".into());
            }
            Ok(Self { balance: opening_balance, overdraft_limit })
        }

        pub fn balance(&self) -> f64 { self.balance }   // read-only accessor

        pub fn withdraw(&mut self, amount: f64) -> Result<(), String> {
            if amount <= 0.0 { return Err("Amount must be positive.".into()); }
            if self.balance - amount < self.overdraft_limit {
                return Err("Withdrawal breaches overdraft limit.".into());
            }
            self.balance -= amount;   // the only downward path, same as C#
            Ok(())
        }
    }
}
// Outside `banking`, `account.balance` won't even compile. The invariant is sealed.
```

Two things worth noticing. First, Rust folds "you can't touch this" and "here's the error if you try something illegal" into the type system and `Result` respectively — no exceptions needed. Second, because privacy is *per-module*, a tightly-related cluster of types can share their internals with each other while staying sealed from the outside world. That's often *more* natural than C#'s per-class privacy when several types genuinely collaborate on one invariant.

---

## Abstraction

> 🎨 *"What does this do — and can I ignore how?"*

**The textbook line:** expose the essential, hide the incidental.

**How you actually reason about it:** abstraction is you drawing a **contract** — a promise about *what* a thing does — and then refusing to let callers depend on *how* it does it. The reasoning move is: *"what is the smallest, most intention-revealing interface that lets my caller do its job without knowing the mechanism?"* When you get this right, the mechanism becomes swappable (that's what powers [DIP](b-01-solid.md#dependency-inversion-principle-dip) and the whole [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)), and your caller becomes testable (feed it a fake that honors the same contract).

Abstraction is also where Lens 1's **ubiquitous language** becomes code. If the business says "we *notify* a customer," the abstraction is `INotifier.Notify(...)` — *not* `SmtpClient.Send(...)`. The name of the contract should be a word the business would recognize; the SMTP detail is an implementation nobody upstairs cares about.

```csharp
// The abstraction speaks the domain's language: we "notify". HOW is hidden.
public interface INotifier
{
    Task NotifyAsync(CustomerId customer, Message message, CancellationToken ct);
}

// One mechanism behind the contract. Callers never see SmtpClient.
public sealed class EmailNotifier(SmtpClient smtp, ICustomerDirectory directory) : INotifier
{
    public async Task NotifyAsync(CustomerId customer, Message message, CancellationToken ct)
    {
        var address = await directory.EmailFor(customer, ct);
        await smtp.SendAsync(address, message.Subject, message.Body, ct);
    }
}

// A use case depends only on the WHAT. Swap Email for SMS and it doesn't notice.
public sealed class LateShipmentAlert(INotifier notifier)
{
    public Task RaiseAsync(Order order, CancellationToken ct) =>
        notifier.NotifyAsync(order.Customer, Message.LateShipment(order.Id), ct);
}
```

**What it buys you:** **swappability and testability**, which are just two faces of the same coin. `LateShipmentAlert` can be unit-tested with a two-line fake `INotifier`; production can swap Email → SMS → push without `LateShipmentAlert` changing a character. Every seam you find in Lens 2 becomes an abstraction like this one.

**How it's misused:**
- 🌫️ **Abstracting nothing** — one interface, one implementation, forever, with no seam in sight. That's not abstraction; it's a tax. A `IUserServiceImpl`-behind-`IUserService` with a single impl is an `if` statement wearing a tuxedo. [Lens 7's YAGNI check](../00-start-here/00-03-the-decomposition-method.md) exists to catch exactly this.
- 🗣️ **Leaky abstraction** — the contract that promises "notify" but has a `SetSmtpTimeout(int ms)` method bolted on. Now the mechanism has leaked through the interface and callers depend on it after all.
- 🧩 **Wrong-level abstraction** — modeling *your database's* shape instead of *the domain's*. If your `interface` mirrors table columns, you abstracted the wrong thing.

### 🦀 Rust translation: abstraction *is* the trait

This one maps almost perfectly, because a **trait** is precisely "a named contract of behavior, implementation withheld." The C# `interface` above becomes a Rust `trait`, and callers depend on it via generics or trait objects (more on that under Polymorphism):

```rust
pub trait Notifier {
    fn notify(&self, customer: CustomerId, message: &Message) -> anyhow::Result<()>;
}

pub struct EmailNotifier {
    smtp: SmtpClient,
    directory: Box<dyn CustomerDirectory>,
}

impl Notifier for EmailNotifier {
    fn notify(&self, customer: CustomerId, message: &Message) -> anyhow::Result<()> {
        let address = self.directory.email_for(customer)?;
        self.smtp.send(&address, &message.subject, &message.body)
    }
}

// The use case depends on the trait, never on EmailNotifier.
pub struct LateShipmentAlert<N: Notifier> {
    notifier: N,
}

impl<N: Notifier> LateShipmentAlert<N> {
    pub fn raise(&self, order: &Order) -> anyhow::Result<()> {
        self.notifier.notify(order.customer, &Message::late_shipment(order.id))
    }
}
```

Rust actually *pushes* you toward good abstraction: a trait can't have private data, so it's physically incapable of leaking a field the way a bloated C# interface's cousin (an abstract base class) can. Traits are pure "what," never "how." 👌

---

## Inheritance

> 🧬 *"Is this genuinely a kind-of that thing?"*

Here's the pillar everyone reaches for first and regrets most. Let's handle it carefully, because the single most expensive myth in OO lives right here.

> 🚨 **Myth to bust, loudly: "Inheritance is for code reuse."** ❌
> No. Inheritance is for **subtyping** — declaring that a `Manager` *is substitutable everywhere an* `Employee` *is expected* (that's [LSP](b-01-solid.md#liskov-substitution-principle-lsp)). Reuse is a *side effect* you might get along the way, and reaching for inheritance *because* you want reuse is how codebases end up with a `Stack extends ArrayList` (now your stack has a `.get(5)` and an `.add(index, item)` — congratulations, it's not a stack anymore 🤦).

**How you actually reason about it:** before you type `: BaseClass`, ask the **substitution question**: *"can I hand an instance of the subclass to every single place that expects the base, and will nothing break or surprise?"* If the honest answer is "well, except for these three methods that don't really apply / throw / do something weird," you do **not** have an is-a relationship. You have a has-a or an acts-like relationship, and you want **composition** (a field) or an **interface** (a contract), not inheritance.

**What (real) inheritance buys you:** when there genuinely is a stable is-a hierarchy — `SavingsAccount` and `CheckingAccount` truly *are* `Account`s and are substitutable — an abstract base can host the shared skeleton and force subclasses to fill in the varying step. That's the **Template Method** pattern ([c-03](../part-c-design-patterns/c-03-behavioral.md#template-method)), and it's inheritance's one genuinely good day at the office:

```csharp
// Legitimate: every Account IS-A account and is substitutable. The base owns the
// invariant skeleton; subclasses supply only the one varying rule.
public abstract class Account
{
    private decimal _balance;
    public decimal Balance => _balance;

    // Template Method: the skeleton is fixed; the policy hook is abstract.
    public void Withdraw(decimal amount)
    {
        if (amount <= 0) throw new ArgumentException("Amount must be positive.");
        if (!IsWithdrawalAllowed(_balance, amount))          // ← the varying step
            throw new InvalidOperationException("Withdrawal not allowed.");
        _balance -= amount;
    }

    protected abstract bool IsWithdrawalAllowed(decimal balance, decimal amount);
}

public sealed class SavingsAccount : Account
{
    protected override bool IsWithdrawalAllowed(decimal balance, decimal amount) =>
        balance - amount >= 0m;              // savings can't go negative
}

public sealed class CheckingAccount(decimal overdraft) : Account
{
    protected override bool IsWithdrawalAllowed(decimal balance, decimal amount) =>
        balance - amount >= overdraft;       // checking may dip to an overdraft floor
}
```

**How it's misused (the greatest hits):**
- 🏗️ **Inheritance for reuse** — the myth above. Extending a class just to borrow three of its methods drags in the other forty you didn't want, plus a permanent coupling to its internals.
- 💎 **Deep hierarchies** — `SalariedManagerOnProbationInEurope : ManagerInEurope : Manager : Employee`. Every level is a place a change can leak downward. Three levels is a smell; five is a crime scene. 🚔
- 🪤 **The fragile base class problem** — you change a base method, and six subclasses three modules away silently break because they depended on the *old* behavior. Inheritance is the tightest coupling in OO: subclasses depend on the base's *implementation details*, not just its interface.
- 🟦🟥 **The classic gotcha** — `Square : Rectangle`. Mathematically a square is-a rectangle; in code, `Rectangle.SetWidth(5)` on a `Square` must also change the height, violating what every caller of `Rectangle` expects. The is-a of geometry is *not* the is-a of substitutable behavior. (This is the canonical [LSP](b-01-solid.md#liskov-substitution-principle-lsp) violation; we dissect it there.)

### 🦀 Rust translation: there **is no inheritance** — and things are fine

Rust deliberately has **no struct inheritance**. At first this feels like a missing feature; it's actually a design opinion: *the thing most people used inheritance for (reuse) should be composition, and the thing inheritance is actually for (subtyping) should be traits.* Rust just made you split them apart. So the reuse you wanted comes from **two** honest mechanisms instead of one overloaded one:

**1. Shared behavior → trait default methods.** A trait can ship a default implementation that all implementors inherit — reuse *without* a base class, and crucially without exposing any shared *state* to couple through:

```rust
pub trait Account {
    fn balance(&self) -> f64;
    fn set_balance(&mut self, value: f64);

    // The varying rule each account type must answer:
    fn is_withdrawal_allowed(&self, amount: f64) -> bool;

    // DEFAULT METHOD: the shared skeleton, inherited by every implementor.
    // This is "Template Method" without inheritance.
    fn withdraw(&mut self, amount: f64) -> Result<(), String> {
        if amount <= 0.0 { return Err("Amount must be positive.".into()); }
        if !self.is_withdrawal_allowed(amount) {
            return Err("Withdrawal not allowed.".into());
        }
        self.set_balance(self.balance() - amount);
        Ok(())
    }
}

pub struct SavingsAccount { balance: f64 }
impl Account for SavingsAccount {
    fn balance(&self) -> f64 { self.balance }
    fn set_balance(&mut self, v: f64) { self.balance = v; }
    fn is_withdrawal_allowed(&self, amount: f64) -> bool { self.balance - amount >= 0.0 }
    // `withdraw` is inherited from the default — no code duplicated.
}
```

**2. Reuse of *state/machinery* → composition + delegation.** When you'd have reached for `class Logger : ConnectionBase` to "reuse the connection," in Rust you *hold* a connection as a field and forward to it. This is [Composition over Inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) as the *only* option, not merely the preferred one:

```rust
pub struct AuditingRepository<R> {
    inner: R,              // has-a, not is-a — we COMPOSE the real repository
    audit: AuditLog,
}

impl<R: OrderRepository> OrderRepository for AuditingRepository<R> {
    fn save(&mut self, order: &Order) -> anyhow::Result<()> {
        self.audit.record("save", order.id);
        self.inner.save(order)     // delegate the real work to the composed part
    }
}
```

That `AuditingRepository` is the **Decorator** pattern ([c-02](../part-c-design-patterns/c-02-structural.md#decorator)) — add behavior around an existing thing without subclassing it. Rust makes you write it this way; C# *lets* you write it this way and you *should*. The lesson travels in both directions.

> 🧠 The Rust takeaway that clarifies everything: because Rust forces "reuse" (composition/defaults) and "subtyping" (traits) to be different tools, you can *never accidentally* couple two classes just because you wanted to borrow a method. The language design is a permanent, free code review. 🧑‍⚖️

---

## Polymorphism

> 🎭 *"One message, many behaviors."*

**The textbook line:** the same call resolves to different behavior depending on the runtime type.

**How you actually reason about it:** polymorphism is your primary tool for **killing `switch`-on-type statements**. Whenever you catch yourself writing `if (shape.Type == "circle") … else if (shape.Type == "square") …` scattered across the codebase, that's a flock of ducks that *want* to be one polymorphic call. The reasoning move: *"this behavior varies by kind — can each kind own its own version, so the caller says `shape.Area()` and doesn't care?"* This is the engine behind the **Strategy** ([c-03](../part-c-design-patterns/c-03-behavioral.md#strategy)) and **State** ([c-03](../part-c-design-patterns/c-03-behavioral.md#state)) patterns and it's how Lens 5's "one job" survives many implementations.

```csharp
// One message — Area() — many behaviors. No switch on a "type" tag anywhere.
public interface IShape { double Area(); }

public sealed record Circle(double Radius) : IShape
{
    public double Area() => Math.PI * Radius * Radius;
}

public sealed record Rectangle(double Width, double Height) : IShape
{
    public double Area() => Width * Height;
}

// The caller is closed to change: adding Triangle later never touches this method.
public static double TotalArea(IEnumerable<IShape> shapes) =>
    shapes.Sum(s => s.Area());   // OCP in action — see b-01
```

**What it buys you:** the **Open/Closed** superpower ([OCP](b-01-solid.md#open-closed-principle-ocp)) — you extend the system by *adding a new type*, not by *editing a growing conditional*. `TotalArea` was written once and is never touched again, no matter how many shapes you add. That's the whole point of Lens 6: match a pattern to a seam so new variation *plugs in* instead of *cutting through*.

**How it's misused:**
- 🤡 **Polymorphism for one case** — an interface with a single implementation "in case we need more later." See Lens 7's YAGNI.
- 🧨 **Type-checking behind the polymorphism** — `if (shape is Circle c) …` inside code that already has an `IShape`. You built the polymorphic seam and then reached around it. If you need per-type behavior, put a method on the type.
- 🥴 **Behavioral surprises** — an implementation that technically satisfies the interface but violates its *spirit* (returns `null`, throws on a method the contract implies is total). That's an [LSP](b-01-solid.md#liskov-substitution-principle-lsp) break wearing a valid signature.

### 🦀 Rust translation: two flavors, and Rust makes you *choose*

C# gives you runtime polymorphism through interfaces and virtual dispatch, and quietly decides the mechanism for you. Rust splits polymorphism into **two explicit choices**, and the choice has real consequences:

**Static dispatch (generics + monomorphization)** — the compiler generates a specialized copy per concrete type. Zero runtime cost, no pointer indirection; the trade is larger binaries and the type is fixed at compile time:

```rust
pub trait Shape { fn area(&self) -> f64; }

pub struct Circle { radius: f64 }
impl Shape for Circle { fn area(&self) -> f64 { std::f64::consts::PI * self.radius * self.radius } }

pub struct Rectangle { width: f64, height: f64 }
impl Shape for Rectangle { fn area(&self) -> f64 { self.width * self.height } }

// STATIC: `T` is resolved at compile time; the call is inlined, no vtable.
pub fn area_of<T: Shape>(shape: &T) -> f64 { shape.area() }
```

**Dynamic dispatch (trait objects, `dyn`)** — one function, a runtime vtable lookup, and — critically — a *heterogeneous* collection becomes possible. This is the closest analogue to C#'s interface dispatch:

```rust
// DYNAMIC: a mixed bag of shapes behind one trait object type.
pub fn total_area(shapes: &[Box<dyn Shape>]) -> f64 {
    shapes.iter().map(|s| s.area()).sum()   // vtable dispatch per element
}

let shapes: Vec<Box<dyn Shape>> = vec![
    Box::new(Circle { radius: 1.0 }),
    Box::new(Rectangle { width: 2.0, height: 3.0 }),
];
let total = total_area(&shapes);
```

The teaching moment: C# made this decision *for* you (interfaces are always dynamic dispatch unless the JIT devirtualizes). Rust surfaces the trade-off — **need a heterogeneous collection or a stable ABI? `dyn`. Want zero-cost and monomorphized? generics.** Seeing the two split apart teaches you that "polymorphism" was quietly two ideas all along: *late binding* and *code specialization*. Most languages fuse them; Rust hands you the seam. 🔬

---

## 🧵 Tying the pillars back to the method

Read the pillars as *knowledge-control knobs* and the whole [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md) lights up:

| Pillar | The knowledge it controls | Where it fires in the method |
| --- | --- | --- |
| **Encapsulation** | who may *mutate* state | Lens 5 — a component guards its own invariants |
| **Abstraction** | who knows the *mechanism* | Lens 3 (ports) + Lens 6 (each seam becomes a contract) |
| **Polymorphism** | who knows *which* implementation | Lens 6 — the pattern that absorbs a "behavior varies" axis |
| **Inheritance** | *(use sparingly)* genuine substitutable is-a | Lens 5 — only when substitution truly holds |

And the Rust detour paid off exactly as promised: forced to translate each pillar into a language with no inheritance, we found that **three of the four translate cleanly** (encapsulation → modules, abstraction → traits, polymorphism → generics/`dyn`) and the fourth — inheritance — *splits into the two things it was always secretly doing*: reuse (→ composition + trait defaults) and subtyping (→ traits). That split is the single most useful thing to carry into every design, C# or Rust: **when you feel the urge to inherit, ask which of the two you actually want, and reach for the honest tool.** 🎯

## 🎁 Takeaways

- The pillars aren't definitions to recite — they're **knowledge-control decisions**. Each hides a different thing from callers.
- **Encapsulation** guards invariants; fake getters/setters and leaked internals defeat it. In Rust it's a *module* boundary, not a class boundary.
- **Abstraction** is a domain-worded contract that makes mechanisms swappable and code testable. In Rust it *is* the trait — physically incapable of leaking state.
- **"Inheritance = reuse" is the costliest myth in OO.** Inheritance is for *substitution*; use it only when the substitution question honestly passes. Rust removes it entirely and you lose nothing.
- **Polymorphism** kills `switch`-on-type and powers OCP. Rust splits it into static (generics) and dynamic (`dyn`), exposing a trade-off other languages hide.
- When you want to "inherit," ask: *reuse* (→ composition / trait defaults) or *subtyping* (→ interface / trait)? Pick the honest tool.

Next, we take these pillars and forge them into five sharp rules for class-level design: **SOLID**. 🪓

---

[← Prev: Choosing a Style](../part-a-layering/a-04-choosing-a-style-decision-guide.md) · **B · OO Foundations → The Four Pillars** · [Next: SOLID →](b-01-solid.md)
