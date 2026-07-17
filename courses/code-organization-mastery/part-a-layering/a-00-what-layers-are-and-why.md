---
title: "What Layers Are — and Why You'd Bother"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-00"
summary: "A layer is a horizontal band of code grouped by level of abstraction and volatility — and it only means something because of the direction its dependencies point."
---

[← Prev: Master Index & Glossary](../00-start-here/00-04-master-index-and-glossary.md) · **A · Layering → What Layers Are & Why** · [Next: From Requirements to Layers →](a-01-from-requirements-to-layers.md)

# 🏢 What Layers Are — and Why You'd Bother

Welcome to the ground floor of Part A. 🛗 In [the big-picture map](../00-start-here/00-02-the-big-picture-map.md) we said a codebase is a **city**, and that **layers are the floors of a building**: the higher you go, the more abstract and stable the code; the lower you go, the more volatile the plumbing. This lesson zooms all the way in on that one idea — because "just put it in a layer" is advice that quietly assumes you know *what a layer even is* and *why the arrangement helps*. Let's fix that. 🎯

By the end you'll be able to say, precisely: what a layer *is*, why anyone would split code this way, how layers differ from *tiers* (a distinction that trips up half the industry), and the single misconception that makes people think they've layered their app when they've really just made prettier folders. 🗂️➡️🍝

## 🧱 So what *is* a layer?

> **A layer is a horizontal partition of a system, grouping code by its *level of abstraction* and *rate/reason of change* (its volatility) — and governed by a rule about which way dependencies may point.**

Chew on the three parts of that sentence, because each earns its place:

- **Horizontal partition.** Layers are *rows*. They cut across the whole system at one "height." Contrast with **slices/modules** (from [00-02](../00-start-here/00-02-the-big-picture-map.md)), which are the *columns* — vertical bands per capability (Billing, Auth, Catalog). Layers and slices form a **grid**; every file lives at one (floor, district) intersection. We derive both in [a-01](a-01-from-requirements-to-layers.md).
- **By level of abstraction / volatility.** The sorting key isn't "what feature" — it's *"how abstract and how often does this change, and for what reason?"* Pure business rules change for business reasons and rarely; a vendor SDK changes when the vendor sneezes. Those belong on different floors.
- **Governed by a dependency rule.** This is the part everyone forgets and the reason we spend all of [a-03](a-03-the-dependency-rule-and-boundaries.md) on it: a pile of folders named `Domain/` and `Infrastructure/` is *not* layered unless the **dependencies point the right way**. More on this in the misconception section. 👇

> 🧠 One-liner to tattoo somewhere safe: *A layer separates code by **how abstract** it is; a slice separates code by **what it's about**.*

## 🏬 The classic four floors

Almost every layered design is a variation on these four floors, drawn top (abstract, stable) to bottom (concrete, volatile):

```text
        ┌───────────────────────────────────────────────┐
        │  PRESENTATION   talks to humans/other systems   │  ← controllers, UI, CLI, API
        ├───────────────────────────────────────────────┤
        │  APPLICATION    orchestrates use cases          │  ← "the steps", defines ports
        ├───────────────────────────────────────────────┤
        │  DOMAIN 👑      pure business rules & language  │  ← no DB, no HTTP, no framework
        ├───────────────────────────────────────────────┤
        │  INFRASTRUCTURE the volatile plumbing           │  ← DB, HTTP clients, vendors, files
        └───────────────────────────────────────────────┘
```

- 🎤 **Presentation** — the building's lobby and reception. It talks to the outside world (web controllers, a CLI, a gRPC endpoint, a desktop view). Its job is *translation*: turn requests into use-case calls and results into responses. It should be thin.
- 🎬 **Application** — the floor that knows the **steps** of each use case ("load the cart → price it → charge → save → notify") but not the **details** of any step. It coordinates and it *declares the ports* (interfaces) the lower detail must satisfy.
- 👑 **Domain** — the crown jewels: the pure rules and the ubiquitous language of the business. `Money`, `Invoice`, "you can't ship an unpaid order." No database, no HTTP, no framework imports. If the company pivoted from web to carrier pigeon 🕊️, this floor wouldn't flinch.
- 🔌 **Infrastructure** — the basement full of pipes and wires: the actual SQL, the Stripe SDK, the SMTP client, the file writer. The most volatile code you own, because it's mostly *other people's* code you're adapting.

> ☝️ **Why "Domain on top of Infrastructure" and not the reverse?** Because we draw floors by **stability**, not by call-order at runtime. The domain is the most stable thing in the building, so it gets the penthouse; the volatile vendor code lives in the basement. At runtime a request flows *down* through the floors, but *source-code dependencies* only ever point *toward* the stable floors. That inversion is the whole trick, and it's what [a-03](a-03-the-dependency-rule-and-boundaries.md) is about.

## 🎁 Why bother? Four payoffs that pay rent

Layering is not decoration; each floor boundary buys you something concrete. Here's what your rent money gets you:

1. **🧯 Isolation of change.** This is the big one, and it's a direct corollary of the course mantra — *things that change for different reasons get separated* ([00-03, Lens 2](../00-start-here/00-03-the-decomposition-method.md)). When Stripe rewrites its API, the blast radius is one class in Infrastructure — not your pricing rules, not your controllers. A boundary is a **firewall against ripple**. 🔥🧱
2. **🧪 Testability.** With the domain free of I/O, you can unit-test "an invoice over $10,000 needs manager approval" in microseconds, with no database, no network, no Docker. If testing your business rules requires spinning up Postgres, a port is missing and a layer boundary has been breached.
3. **🔁 Replaceable infrastructure.** Swap SQL Server for Postgres, or Stripe for Braintree, by writing a new adapter behind the same port — the floors above never notice. Infrastructure becomes a *plug-in*, not a *foundation you poured concrete around*.
4. **👥 Parallel teamwork.** Once the ports are agreed, the domain team, the API team, and the payments-integration team can work at the same time against interfaces, colliding far less. Boundaries are also **social** contracts, not just technical ones.

There's a fifth, quieter payoff: **reasoning.** A newcomer can ask "which floor is this?" and immediately know what a file is *allowed* to know about. That constraint is a gift. 🎁

## 🏢 vs 🌐 Layers are not Tiers (this one matters)

Here's a distinction that causes genuine, recurring confusion: **layers ≠ tiers.**

- A **layer** is a **logical** partition — a *compile-time* grouping of code by abstraction. It's about *how your source is organized*.
- A **tier** is a **physical** partition — a *runtime* deployment unit: a process, a container, a machine. It's about *where your code runs*.

The same four layers can be deployed across wildly different numbers of tiers:

```text
  Same 4 LAYERS, deployed as 1 TIER          Same 4 LAYERS, deployed as 3 TIERS
  (a modular monolith)                       (classic "3-tier" web app)

  ┌───────────────────────────┐              ┌───────────────┐  browser / device
  │ Presentation              │              │  Presentation │  ← Tier 1 (web server)
  │ Application               │              └───────┬───────┘
  │ Domain                    │  one process         │ HTTP
  │ Infrastructure            │              ┌───────┴───────┐
  └───────────────────────────┘              │ Application   │  ← Tier 2 (app server)
        one deployable                        │ Domain        │
                                              └───────┬───────┘
                                                      │ TCP
                                              ┌───────┴───────┐
                                              │ Infrastructure│  ← Tier 3 (database)
                                              └───────────────┘
```

Two takeaways:

- **"3-tier" ≠ "3-layer."** The famous "three-tier architecture" is a *deployment* topology (browser → app server → database). You can absolutely run a 4-**layer** design inside a **single** tier — that's a modular monolith, and it's a perfectly respectable, often *superior* starting point (see the cargo-cult warning in [a-04](a-04-choosing-a-style-decision-guide.md)).
- **Layers first, tiers later.** Get the logical boundaries right and you keep the *option* to split into tiers when a real scaling or isolation need appears. Skip the logical layering and your "microservices" become a distributed big-ball-of-mud — all the network latency, none of the isolation. 😵‍💫

> 🧠 One-liner: *Layers are about **how abstract** your code is; tiers are about **where it runs**. Layering is a design decision; tiering is a deployment decision.*

## 🍕 One feature, four floors — a worked example

Talk is cheap; let's watch a single feature spread across the floors. Requirement: **"A visitor signs up: create their account, hash their password, save it, and send a welcome email."** One small feature — but notice how each floor contributes a *different kind* of code, and how the arrows only ever point *inward/upward* toward the stable Domain.

**👑 Domain floor** — the pure rules and language. No hashing library, no database, no email client in sight. Just *what a valid user is*:

```csharp
// DOMAIN floor · Accounts slice — pure rules. Zero framework/IO imports.
public sealed record EmailAddress
{
    public string Value { get; }
    public EmailAddress(string value)
    {
        // Invariant lives with the type, not scattered across controllers.
        if (!value.Contains('@'))
            throw new ArgumentException("email must contain '@'", nameof(value));
        Value = value.ToLowerInvariant();
    }
}

public sealed class User
{
    public Guid Id { get; }
    public EmailAddress Email { get; }
    public PasswordHash Password { get; }   // a value object — never the raw password

    private User(Guid id, EmailAddress email, PasswordHash password) =>
        (Id, Email, Password) = (id, email, password);

    // A domain factory: enforces "a User is only ever created already-hashed".
    // The hashing itself is a detail we DON'T do here — we demand it via a port.
    public static User Register(EmailAddress email, PasswordHash password) =>
        new(Guid.NewGuid(), email, password);
}
```

**🎬 Application floor** — the *steps* of the "sign up" use case. It depends only on **ports** (interfaces it declares), never on concrete infrastructure. Notice it names *what it needs* — hash a password, store a user, send a welcome — without knowing *who* provides those:

```csharp
// APPLICATION floor · Accounts slice — orchestrates the use case via ports it OWNS.
public interface IPasswordHasher { PasswordHash Hash(string raw); }         // port
public interface IUserRepository { Task SaveAsync(User u, CancellationToken ct); } // port
public interface IWelcomeMailer { Task SendAsync(EmailAddress to, CancellationToken ct); } // port

public sealed class RegisterUserHandler(
    IPasswordHasher hasher, IUserRepository users, IWelcomeMailer mailer)
{
    public async Task<Guid> HandleAsync(string email, string rawPassword, CancellationToken ct)
    {
        var user = User.Register(new EmailAddress(email), hasher.Hash(rawPassword));
        await users.SaveAsync(user, ct);        // out through a port — impl unknown here
        await mailer.SendAsync(user.Email, ct); // out through a port
        return user.Id;
    }
}
```

**🔌 Infrastructure floor** — the volatile detail that *implements* those ports. This is where the vendor SDKs and SQL live. If any of these libraries change, the change stops *here*:

```csharp
// INFRASTRUCTURE floor · Accounts slice — implements the ports the app declared.
// It depends on the Application/Domain abstractions — never the reverse.
public sealed class BCryptPasswordHasher : IPasswordHasher
{
    public PasswordHash Hash(string raw) => new(BCrypt.Net.BCrypt.HashPassword(raw));
}

public sealed class SqlUserRepository(DbConnection db) : IUserRepository
{
    public async Task SaveAsync(User u, CancellationToken ct) =>
        await db.ExecuteAsync(
            "insert into users(id,email,password) values(@Id,@Email,@Hash)",
            new { u.Id, Email = u.Email.Value, Hash = u.Password.Value });
}

public sealed class SmtpWelcomeMailer(SmtpClient smtp) : IWelcomeMailer
{
    public Task SendAsync(EmailAddress to, CancellationToken ct) =>
        smtp.SendMailAsync(new MailMessage("hello@app.com", to.Value, "Welcome! 🎉", "…"));
}
```

**🎤 Presentation floor** — the thin lobby that turns an HTTP request into a use-case call. It knows the web; it does *not* know how passwords are hashed or where users are stored:

```csharp
// PRESENTATION floor · Accounts slice — thin translation, no business logic.
[ApiController, Route("signup")]
public sealed class SignupController(RegisterUserHandler handler) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Post(SignupRequest req, CancellationToken ct)
    {
        var id = await handler.HandleAsync(req.Email, req.Password, ct);
        return CreatedAtAction(nameof(Post), new { id });
    }
}
```

Read the coordinates: **one feature (Accounts slice), four floors**, and every arrow of dependency points *toward* the stable Domain. `SqlUserRepository` knows about `User`; `User` has never heard of SQL. That asymmetry is layering *working*.

And because this course speaks Rust too, here's the **same domain floor** in Rust — a value object with its invariant, and the port expressed as a trait the application will own:

```rust
// DOMAIN floor · Accounts slice — pure rules, no IO. (Rust flavor.)
pub struct EmailAddress(String);

impl EmailAddress {
    pub fn parse(raw: &str) -> anyhow::Result<Self> {
        // Invariant enforced at construction: an EmailAddress cannot exist invalid.
        anyhow::ensure!(raw.contains('@'), "email must contain '@'");
        Ok(Self(raw.to_lowercase()))
    }
    pub fn as_str(&self) -> &str { &self.0 }
}

// A PORT, declared where it's USED (application/domain), implemented later by infra.
pub trait UserRepository {
    fn save(&self, user: &User) -> anyhow::Result<()>;
}
```

The syntax changed; the reasoning didn't. Rules and ports on the stable inside, volatile implementations on the outside, dependencies pointing in. We turn this snapshot into a *repeatable derivation* in [a-01](a-01-from-requirements-to-layers.md).

## 🚫 The one misconception that fakes you out: layering ≠ folders

Here's the trap. You create four folders — `Presentation/`, `Application/`, `Domain/`, `Infrastructure/` — drag files into them, and declare victory. 🏆 But layering is **not** about where files *sit*; it's about **which way dependencies point**. You can have textbook-perfect folders and a textbook big-ball-of-mud at the same time. 🪵

```text
   ✅ LAYERED (dependencies point toward stability)
   Presentation ──▶ Application ──▶ Domain ◀── Infrastructure
                                     ▲  (Infra depends on Domain's ports)

   ❌ FAKE-LAYERED (same folders, arrows leak downward)
   Presentation ──▶ Application ──▶ Domain ──▶ Infrastructure
                                          (Domain imports the DB — mud 🪵)
```

The moment a `Domain/` file has `using Microsoft.EntityFrameworkCore;` at the top — or a Rust `domain` module does `use crate::infra::postgres;` — the folders are lying to you. The domain now *depends on* the database, so you can't test it in isolation, can't swap the DB, and every schema change ripples up into your business rules. Same folders, opposite architecture.

> 🧠 The test isn't "do I have layer folders?" It's **"does my most stable code depend on nothing volatile?"** If the answer is no, you have four folders and zero layers. The rule that makes folders into floors is the **[Dependency Rule](a-03-the-dependency-rule-and-boundaries.md)**, and how to *choose the whole shape* — layered, hexagonal, onion, and friends — is the [styles catalog](a-02-architectural-styles-catalog.md).

## 🎁 Takeaways

- A **layer** is a **horizontal** partition by **level of abstraction / volatility**, governed by a **dependency rule** — not a folder, a *direction*.
- The classic floors, stable→volatile: **Presentation · Application · Domain 👑 · Infrastructure**. Runtime flows down; source dependencies point up/in toward stability.
- Layering buys **isolation of change, testability, replaceable infrastructure, and parallel teamwork** — four firewalls for the price of some interfaces.
- **Layers (logical, compile-time) ≠ Tiers (physical, runtime).** "3-tier" is a deployment topology; you can run 4 layers in 1 tier. Layer first, tier later.
- The killer misconception: *folders named after layers aren't layers.* Only the **direction of dependencies** makes it real.

Next we do the thing this whole course exists for: take a fresh requirement and **derive** its layers step by step, so you can produce this structure yourself instead of copying it. 🔬

---

[← Prev: Master Index & Glossary](../00-start-here/00-04-master-index-and-glossary.md) · **A · Layering → What Layers Are & Why** · [Next: From Requirements to Layers →](a-01-from-requirements-to-layers.md)
