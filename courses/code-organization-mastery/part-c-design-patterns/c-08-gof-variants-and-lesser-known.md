---
title: "GoF Variants & Lesser-Known Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-08"
summary: "Nineteen patterns the Gang of Four left off the map — Singleton variants (Multiton, Monostate), resource and physical-design idioms (RAII, Pimpl, Private Class Data), API and typing tricks (Fluent Interface, Type Object, Marker Interface, Property List), and lesser-known classics like Service Locator, Delegation, Servant, Twin, Mixin, Object Mother, and CRTP — as a skimmable dictionary."
---

[← Prev: Resilience & Integration Patterns](c-07-resilience-and-integration.md) · **C · Design Patterns → GoF Variants & Lesser-Known Patterns** · [Next: Enterprise Patterns — The Rest of the Catalog →](c-09-enterprise-poeaa-remainder.md)

# 🧰 GoF Variants & Lesser-Known Patterns

The [GoF 23](c-01-creational.md) are the tourist landmarks of the pattern city — everyone photographs them. This chapter is the **back alleys, utility closets, and specialist contractors**: patterns and idioms that never made the headline catalog but quietly keep real codebases running. 🏙️ Some are Singleton's oddball cousins; some are language-native *idioms* (RAII, Pimpl, CRTP, Mixin) that express a pattern's *idea* through a specific language's grain; a couple (Twin, Private Class Data) are near-museum-pieces you should recognize but rarely build.

In [7-Lens](../00-start-here/00-03-the-decomposition-method.md) terms these are still **Lens 6** ("absorb the variation") — plus a few that lean on **Lens 5** ("responsibilities & role names", e.g. Role Object, Servant). This is a **dictionary**, not a textbook: look a concept up, grab the intuition + the "when/when-not", then jump to a [Part E case](../part-e-combinations/) for a full worked build. Only three entries get the full-code treatment — the ones that teach the most by seeing them run.

## 🧭 Which one am I reaching for?

| The itch you're feeling | Reach for | Family |
| --- | --- | --- |
| "One instance… but per key / per key hidden behind normal syntax." | [Multiton](#multiton) · [Monostate](#monostate) | Singleton variants |
| "Don't build it until someone actually asks." | [Lazy Initialization](#lazy-initialization) | Deferral |
| "I want to *tag* a type as capable of X." | [Marker Interface](#marker-interface) · [Type Object](#type-object) · [Property List](#property-list) | Typing & tagging |
| "I want an API that reads like a sentence." | [Fluent Interface](#fluent-interface) | API shape |
| "Add capabilities/roles to an object at runtime." | [Extension Object](#extension-object) · [Role Object](#role-object) | Runtime capability |
| "Share behavior without a base class." | [Servant](#servant) · [Mixin](#mixin) · [Delegation](#delegation) · [Twin](#twin) | Behavior reuse |
| "Get a dependency from a central registry." | [Service Locator](#service-locator) | Wiring |
| "Tie cleanup to scope; hide implementation guts." | [RAII](#raii) · [Pimpl](#pimpl) · [Private Class Data](#private-class-data) | Resource / physical idioms |
| "Make clean, canonical test objects." | [Object Mother](#object-mother) | Testing |
| "Static (compile-time) polymorphism, zero vtable cost." | [Curiously Recurring Template Pattern](#curiously-recurring-template-pattern) | Static dispatch |

> The three **flagship** entries with full runnable code — [Fluent Interface](#fluent-interface), [Service Locator](#service-locator), and [RAII](#raii) — are the ones worth reading end-to-end. The rest are dictionary-tight on purpose.

---

## Multiton

🎯 **One-liner:** Singleton's apartment building 🏢 — *one* managed instance **per key** instead of one for the whole city.

**Use when / not:** you need exactly one instance per named category (a formatter per currency, a pool per region) · **avoid when** keys are unbounded — that's a slow memory leak wearing a pattern costume.

**Pattern-DNA:** a static keyed cache layered over [Singleton](c-01-creational.md#singleton) + [Lazy Initialization](#lazy-initialization). It's Singleton with a `Dictionary` in front.

**Looks like:** `static readonly ConcurrentDictionary<string, Config> Instances; Config Get(string key) => Instances.GetOrAdd(key, Load);`

**Pitfall:** inherits every Singleton sin (global mutable state, test coupling) and multiplies it by the number of keys.

**See:** [Singleton](c-01-creational.md#singleton) · PoEAA [Registry](c-09-enterprise-poeaa-remainder.md#registry) · Lens 6.

## Monostate

🎯 **One-liner:** The "Borg" pattern 🛸 — *we are all one*. Many instances, but every field is `static`, so they secretly share one state; clients never know it's really a Singleton.

**Use when / not:** you want Singleton semantics with ordinary constructor/instance syntax (no `.Instance` ceremony) · **avoid when** you might ever need independent states — surprise, you can't have them.

**Pattern-DNA:** a syntactic variation on [Singleton](c-01-creational.md#singleton) — identical behavior, hidden single-ness.

**Looks like:** `class Config { static string _env; public string Env { get => _env; set => _env = value; } }`

**Pitfall:** spookier than Singleton — the sharing is invisible at the call site, so aliasing bugs hide beautifully.

**See:** [Singleton](c-01-creational.md#singleton) · [Multiton](#multiton).

## Lazy Initialization

🎯 **One-liner:** Don't furnish the guest room until a guest actually shows up 🛏️ — defer creating/computing a value until first use.

**Use when / not:** the value is expensive and possibly unused (a heavy cache, a lazily-opened connection) · **avoid when** creation is cheap or eager init makes reasoning simpler — premature laziness just buys you thread-safety headaches.

**Pattern-DNA:** the engine inside virtual [Proxy](c-02-structural.md#proxy), classic [Singleton](c-01-creational.md#singleton), and [Flyweight](c-02-structural.md#flyweight) caches.

**Looks like:** first-class in most languages — C# `Lazy<T>`, Rust `OnceCell`/`LazyLock`, Kotlin `by lazy`:

```csharp
// Built on first access to .Value, then cached; the factory runs at most once.
private readonly Lazy<HeavyClient> _client = new(() => new HeavyClient(cfg));
```

**Pitfall:** hand-rolled lazy init is a data race under threads. Use the language primitive; don't reinvent double-checked locking.

**See:** [Proxy](c-02-structural.md#proxy) · [Object Pool](c-01-creational.md#object-pool).

## Marker Interface

🎯 **One-liner:** A badge with no methods 🎫 — an empty interface whose *mere presence* tags a type as "allowed to do X."

**Use when / not:** a language without annotations needs a compile-time capability tag (Java's `Serializable`, `Cloneable`) · **avoid when** you have attributes/derive macros — they carry data and don't graffiti the type hierarchy.

**Pattern-DNA:** a degenerate interface; a type-level classifier, cousin of [Type Object](#type-object) (which classifies at the instance level).

**Looks like:** `public interface IAuditable { }  // no members — presence is the whole signal`

**Pitfall:** can't be parameterized and brands the whole type forever. In C#/Rust prefer attributes or **marker traits with real meaning** (`Send`/`Sync`).

**See:** Rust marker traits (`Send`/`Sync`) · [Type Object](#type-object) · [00-03 Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Fluent Interface

🎯 **TL;DR:** An API designed so chained calls read like an English sentence — `.To(...).Subject(...).Build()`. The syntax *is* the documentation. 📖

**✅ When to use / 🚫 when NOT:** Use it for configuration-heavy construction, query DSLs, and assertion libraries where readability at the call site pays off. **Avoid** when the object has two or three fields (a plain constructor is clearer), or when you need immutability/thread-safety and don't want the machinery to guarantee it.

**🧩 Structure:** Each configuring method mutates internal state and **returns the receiver** (`this`); a distinct **terminal** method (`Build`) ends the chain, validates, and produces the result.

Here's a builder for an outbound email — notice how the usage reads top-to-bottom like prose:

```csharp
// Each method returns `this`, so calls chain. Build() is the terminal:
// the one place we validate and hand back a finished, immutable Email.
public sealed class EmailBuilder
{
    private readonly List<string> _to = new();
    private string? _subject;
    private string _body = "";
    private bool _highPriority;

    public EmailBuilder To(string address)  { _to.Add(address);     return this; }
    public EmailBuilder Subject(string s)    { _subject = s;         return this; }
    public EmailBuilder Body(string b)       { _body = b;            return this; }
    public EmailBuilder MarkHighPriority()   { _highPriority = true; return this; }

    public Email Build()
    {
        // Terminal is the natural home for cross-field validation.
        if (_to.Count == 0)   throw new InvalidOperationException("email needs a recipient");
        if (_subject is null) throw new InvalidOperationException("email needs a subject");
        return new Email(_to, _subject, _body, _highPriority);
    }
}

// The payoff — it reads like a sentence:
var mail = new EmailBuilder()
    .To("ops@acme.io")
    .Subject("Nightly build failed")
    .Body("See attached logs.")
    .MarkHighPriority()
    .Build();
```

**Takeaway:** the chain works purely because every configuring method returns the receiver, and the separate terminal marks the jump from "still configuring" to "done — validate now." That's the same trick behind `StringBuilder`, LINQ, and EF Core's model configuration.

**🧬 Pattern-DNA / related:** overlaps with but isn't identical to [Builder](c-01-creational.md#builder) — Builder is about *staged construction*, Fluent Interface is about the *readable API shape*. A query DSL is fluent while building nothing; the two just happen to team up as "fluent builders."

**⚠️ Pitfalls & smells:** mutable `this`-returning chains are hard to make immutable/thread-safe; a 12-call chain is painful to debug and its error messages point at the whole expression. Immutable variants return a *new* instance per step (safer, costlier).

**🌍 Exemplars:** EF Core Fluent API, `System.Text.StringBuilder`, LINQ, [FluentValidation](https://martinfowler.com/bliki/FluentInterface.html) and FluentAssertions in .NET.

**🔗 Cross-refs:** [Builder](c-01-creational.md#builder) · [00-03 Lens 6](../00-start-here/00-03-the-decomposition-method.md).

## Type Object

🎯 **One-liner:** Instead of subclassing `Goblin`, `Orc`, `Troll`, make one `Monster` class holding a pointer to a `MonsterType` **data object** 🐉 — new "kinds" become new data rows, not new code.

**Use when / not:** kinds are numerous, data-driven, or editable at runtime (game entities, product categories, ticket types) · **avoid when** kinds have genuinely *different behavior* — then subclasses or [Strategy](c-03-behavioral.md#strategy) fit better.

**Pattern-DNA:** composition over inheritance; relative of [Flyweight](c-02-structural.md#flyweight) (the type object is the shared, immutable part) and [Prototype](c-01-creational.md#prototype).

**Looks like:** `class Monster { MonsterType Type; int Health; }  // Type carries name, maxHealth, attack`

**Pitfall:** pushes "what kind is this?" to runtime — you forfeit compile-time guarantees for kind-specific rules.

**See:** [Flyweight](c-02-structural.md#flyweight) · [Property List](#property-list).

## Property List

🎯 **One-liner:** The junk drawer 🗄️ — store attributes in a dynamic `name → value` bag instead of fixed fields.

**Use when / not:** attributes are open-ended, user-defined, or sparse (CMS content, tags, feature flags) · **avoid when** the schema is known — fixed fields buy you type safety and autocomplete.

**Pattern-DNA:** the dynamic cousin of [Type Object](#type-object); the two often pair up (a Type Object listing which properties a kind supports).

**Looks like:** `Dictionary<string, object> _props;  obj["color"] = "red";`

**Pitfall:** you throw away the type system — typos become runtime bugs and everything decays to `object`. Fowler's own advice: use sparingly.

**See:** [Type Object](#type-object) · [00-03 Lens 6](../00-start-here/00-03-the-decomposition-method.md).

## Extension Object

🎯 **One-liner:** Bolt new interfaces onto an object at runtime without touching its class 🔩 — ask an object "do you also speak `IExportable`?" and it may hand back an extension that does.

**Use when / not:** you can't modify a core class but clients need optional extra interfaces (IDE/plugin component models, COM `QueryInterface`) · **avoid when** you own the class (just add the interface) or a [Visitor](c-03-behavioral.md#visitor) fits the operation set better.

**Pattern-DNA:** aka **Extension Interface** (POSA — same pattern, different name); an alternative to [Visitor](c-03-behavioral.md#visitor) for open-ended operations; kin of [Adapter](c-02-structural.md#adapter) and [Role Object](#role-object).

**Looks like:** `TExt? GetExtension<TExt>();  // returns the requested extension interface, or null`

**Pitfall:** a proliferation of extensions plus runtime "does it support X?" checks recreates exactly the fragility [Visitor](c-03-behavioral.md#visitor) was trying to avoid.

**See:** [Visitor](c-03-behavioral.md#visitor) · [Role Object](#role-object).

## Role Object

🎯 **One-liner:** One person, many hats 🎩 — a `Customer` core you dress in `Borrower`, `Investor`, or `Employee` role objects depending on which desk they walk up to.

**Use when / not:** an entity plays different roles to different subsystems and those roles attach/detach at runtime · **avoid when** roles are few and stable (model them as plain fields/interfaces).

**Pattern-DNA:** decorator-flavored composition ([Decorator](c-02-structural.md#decorator)) that preserves identity; cousin of [Extension Object](#extension-object); a concrete realization of the "role name" idea (Lens 5).

**Looks like:** `core.AddRole<IBorrower>();  var b = core.GetRole<IBorrower>();`

**Pitfall:** role explosion and identity confusion — *which* object is "the real" customer?

**See:** [Extension Object](#extension-object) · [Decorator](c-02-structural.md#decorator) · [00-03 Lens 5](../00-start-here/00-03-the-decomposition-method.md).

## Servant

🎯 **One-liner:** A shared contractor 👷 — instead of every `Shape` implementing `MoveTo`, one `Mover` servant provides that behavior for any object exposing the needed hooks.

**Use when / not:** several classes need the same behavior but you don't want it in (or can't add it to) a base class · **avoid when** the behavior truly belongs to the class, or it needs deep access to the object's private state.

**Pattern-DNA:** behavior externalized into a stateless helper; close relative of [Delegation](#delegation) and [Mixin](#mixin).

**Looks like:** `static class GeometryServant { void MoveTo(IMovable m, Point p) { /* ... */ } }`

**Pitfall:** over-serve and your objects go anemic — bags of getters with all the behavior living elsewhere.

**See:** [Delegation](#delegation) · [Mixin](#mixin).

## Twin

🎯 **One-liner:** Fake multiple inheritance with a *pair* of objects 👯 — each subclasses one hierarchy and holds a reference to its "twin," and together they act as one logical object.

**Use when / not:** you're in a single-inheritance language and genuinely must derive from two frameworks at once (the classic: a game object that is both `GameItem` and `Thread`) · **avoid when** interfaces + composition suffice — which is almost always, today.

**Pattern-DNA:** a composition workaround, largely superseded by interfaces + [Delegation](#delegation).

**Looks like:** `class ItemPart : GameItem { ThreadPart twin; }  class ThreadPart : Thread { ItemPart twin; }`

**Pitfall:** nearly obsolete and genuinely confusing; reach for interfaces first. Catalogued here for recognition, not for daily use.

**See:** [Delegation](#delegation) · [Mixin](#mixin).

## Delegation

🎯 **One-liner:** "Not my department — see that person." 📇 An object handles a request by forwarding it to a helper, while keeping ownership of the result. The quiet engine under half of the GoF catalog.

**Use when / not:** you prefer composition over inheritance to reuse behavior (nearly always) · **avoid when** the indirection earns nothing — don't wrap for wrapping's sake.

**Pattern-DNA:** the mechanism *inside* [Strategy](c-03-behavioral.md#strategy), [State](c-03-behavioral.md#state), [Decorator](c-02-structural.md#decorator), and [Proxy](c-02-structural.md#proxy). Learn it and those four demystify.

**Looks like:** `class Window { readonly IRenderer _r; public void Draw() => _r.Draw(); }`

**Pitfall:** "delegation hell" — long forwarding chains that merely relay calls (a [Facade](c-02-structural.md#facade) or a direct reference is often cleaner).

**See:** [Strategy](c-03-behavioral.md#strategy) · [Decorator](c-02-structural.md#decorator).

## Service Locator

🎯 **TL;DR:** A central registry you *ask* for dependencies at runtime — the phone directory of services. ☎️ Also one of the most **debated** entries in this book: it is frequently an anti-pattern. Read the caveat.

**✅ When to use / 🚫 when NOT:** Defensible at framework seams where constructor injection isn't reachable (attribute-driven activation, static contexts, some legacy code), or when the runtime can't do DI. **Avoid** it in ordinary domain code — it hides dependencies and hurts testability (see below).

**🧩 Structure:** a registry maps a requested type to a registered implementation; callers `Resolve<T>()` on demand instead of receiving `T` in their constructor.

```csharp
// A Service Locator: a global-ish registry you query for implementations at runtime.
public interface IServiceLocator { T Resolve<T>() where T : class; }

public sealed class ServiceLocator : IServiceLocator
{
    private readonly Dictionary<Type, object> _services = new();
    public void Register<T>(T impl) where T : class => _services[typeof(T)] = impl;
    public T Resolve<T>() where T : class => (T)_services[typeof(T)];
}

// A class that USES the locator — note where its real dependency lives:
public sealed class OrderService
{
    private readonly IClock _clock;
    public OrderService(IServiceLocator locator) => _clock = locator.Resolve<IClock>();
    //                                              ^ dependency on IClock is HIDDEN
    //                                                from the constructor signature.
}
```

**Takeaway (⚠️ the anti-pattern caveat):** contrast this with constructor [Dependency Injection](c-01-creational.md#dependency-injection). With the locator, `OrderService`'s *real* dependency (`IClock`) is invisible in its signature — you only learn of it by reading the body, or when it throws at run time. That hurts testability (every test must configure a global locator), hides coupling, and defers failures to run time. Fowler's article frames Service Locator and DI as **two solutions to the same problem**; the community has largely settled on DI for exactly these reasons. Use the locator only where DI genuinely can't reach.

**🧬 Pattern-DNA / related:** the runtime-lookup counterpart of [Dependency Injection](c-01-creational.md#dependency-injection); structurally a PoEAA [Registry](c-09-enterprise-poeaa-remainder.md#registry) specialized for services.

**⚠️ Pitfalls & smells:** hidden dependencies, global mutable state, tests that need a configured locator, run-time (not compile-time) failures. A locator *inside* a DI container (`IServiceProvider.GetService<T>()`) is fine **at the composition root**, a smell deep in domain code.

**🌍 Exemplars:** the classic .NET [CommonServiceLocator](https://martinfowler.com/articles/injection.html), ASP.NET Core's `IServiceProvider.GetService<T>()`, and historically Android/Unity service registries.

**🔗 Cross-refs:** [Dependency Injection](c-01-creational.md#dependency-injection) · PoEAA [Registry](c-09-enterprise-poeaa-remainder.md#registry) · [00-03 Lens 6](../00-start-here/00-03-the-decomposition-method.md).

## RAII

🎯 **TL;DR:** *Resource Acquisition Is Initialization* — bind a resource's lifetime to a stack object so cleanup happens **automatically and deterministically** when the scope ends. 🧹 Rust's entire ownership model is RAII with teeth.

**✅ When to use / 🚫 when NOT:** Use it for anything with a paired acquire/release — locks, files, sockets, transactions, spans. **Avoid** trying to force it where the language has no destructors/scope hooks (you'll fake it poorly); and never put slow or fallible work in the destructor.

**🧩 Structure:** a "guard" type acquires the resource in its constructor and releases it in its destructor (`Drop`/dispose). Scope exit — normal, early-return, or panic — triggers release.

Here's a Rust file-lock guard alongside the standard-library mutex guard, both cleaning up automatically:

```rust
use std::sync::Mutex;

// A guard owns a resource and releases it in `Drop` — no manual cleanup, no leaks,
// correct even if the scope exits early via `?` or unwinds on panic.
struct FileLock {
    path: String,
}

impl FileLock {
    fn acquire(path: &str) -> std::io::Result<Self> {
        // ... create a `<path>.lock` file here (resource acquired) ...
        Ok(FileLock { path: path.to_string() })
    }
}

impl Drop for FileLock {
    fn drop(&mut self) {
        // Runs automatically at end of scope — the heart of RAII.
        let _ = std::fs::remove_file(format!("{}.lock", self.path));
    }
}

fn process(shared: &Mutex<Vec<u8>>) -> std::io::Result<()> {
    let _lock = FileLock::acquire("/tmp/job")?; // file lock acquired
    let mut data = shared.lock().unwrap();      // MutexGuard: std-library RAII
    data.push(1);
    Ok(())
    // <- both `_lock` (file) and `data` (mutex) release HERE, in reverse order,
    //    guaranteed — even on the early `?` above.
}
```

**Takeaway:** the resource is released by the type's destructor, tied to scope, so you *cannot* forget to unlock and an early return still cleans up. That's why Rust rarely needs `finally`, and why C++ `std::lock_guard`/`std::unique_ptr` and C#'s `using`/`IDisposable` exist. RAII is the deterministic-cleanup counterpart to garbage collection.

**🧬 Pattern-DNA / related:** an *idiom*, native to C++ and Rust. C#/Java approximate it with `IDisposable`+`using` / try-with-resources — but those need the caller to opt in, whereas RAII is automatic once the object drops. GC reclaims *memory* but not *other* resources (files, locks, sockets) — that's RAII's turf.

**⚠️ Pitfalls & smells:** don't do fallible/slow work in `Drop` (you can't return an error from it); beware `std::mem::forget` and reference cycles; in C#, a forgotten `using` silently defers cleanup to the finalizer — or never.

**🌍 Exemplars:** Rust `MutexGuard`, `Box`, `File`; C++ `std::unique_ptr`, `std::lock_guard`; C# `using` + `IDisposable`.

**🔗 Cross-refs:** [Object Pool](c-01-creational.md#object-pool) (a pool hands out RAII-guarded borrows) · [Proxy](c-02-structural.md#proxy) · [00-03 Lens 6](../00-start-here/00-03-the-decomposition-method.md).

## Pimpl

🎯 **One-liner:** "Pointer to implementation" 🧱🔥 — hide a class's guts behind an opaque pointer so callers compile against a stable façade and never see (or recompile on) the messy internals. A compilation firewall.

**Use when / not:** (C++) you need ABI stability, faster rebuilds, or to keep heavy dependencies out of public headers · **avoid when** you're not in C++ — this is a C++-specific physical-design idiom.

**Pattern-DNA:** [Bridge](c-02-structural.md#bridge)'s humble, compile-time cousin. The Rust/C# analog is a public type wrapping a private `impl`/`Box<dyn Trait>` (an opaque handle), which achieves the *encapsulation* goal, not the header/ABI goal.

**Looks like:** `class Widget { struct Impl; std::unique_ptr<Impl> pImpl; };`

**Pitfall:** an extra heap allocation + indirection per object; don't Pimpl hot, tiny value types.

**See:** [Bridge](c-02-structural.md#bridge) · [Private Class Data](#private-class-data).

## Mixin

🎯 **One-liner:** Toppings, not ancestry 🥗 — sprinkle reusable behavior onto a class without a base-class "is-a" relationship.

**Use when / not:** many *unrelated* classes need the same slice of behavior (timestamps, comparison, serialization) · **avoid when** the behavior needs deep internal access, or when stacking mixins creates diamond/order ambiguity.

**Pattern-DNA:** a language-native idiom — C# default-interface-methods / extension methods, Rust default trait methods, Ruby `include`, Python multiple inheritance.

**Looks like:** `interface ITimestamped { DateTime CreatedUtc => DateTime.UtcNow; }  // default impl mixed in`

**Pitfall:** linearization/order surprises and the "where did this method even come from?" mystery.

**See:** [Servant](#servant) · [Delegation](#delegation) · [Curiously Recurring Template Pattern](#curiously-recurring-template-pattern).

## Private Class Data

🎯 **One-liner:** Encapsulation with a deadbolt 🔒 — move attributes into a separate write-once data object so that, after construction, *nothing* (not even the class's own methods) can mutate them.

**Use when / not:** you must guarantee immutability of certain fields beyond `private`/`readonly` and shrink the mutation surface · **avoid when** the language already gives you immutable `record`/`readonly struct`/value objects — which today it usually does.

**Pattern-DNA:** an encapsulation idiom; kin of [Pimpl](#pimpl) (data hidden behind a holder) and of value objects.

**Looks like:** `class Circle { readonly CircleData _d; Circle(double r) => _d = new CircleData(r); }`

**Pitfall:** mostly obsolete where the language has immutable records — prefer those first; this pattern predates them.

**See:** [Pimpl](#pimpl) · [Object Mother](#object-mother).

## Object Mother

🎯 **One-liner:** The test kitchen 👩‍🍳 — a factory of ready-made, canonical sample objects (`ObjectMother.StandardCustomer()`) so tests read cleanly and share consistent, valid fixtures.

**Use when / not:** many tests need similar, valid, non-trivial objects · **avoid when** a [Builder](c-01-creational.md#builder)-style test-data builder gives more flexibility (Mother = fixed presets; builder = tweakable per test).

**Pattern-DNA:** a test-scoped [Builder](c-01-creational.md#builder)/factory; relative of PoEAA [Service Stub](c-09-enterprise-poeaa-remainder.md#service-stub) in the test-doubles family.

**Looks like:** `static Customer JaneStandard() => new() { Name = "Jane", Tier = Gold /* ... */ };`

**Pitfall:** mothers grow into god-fixtures that every test depends on; pair them with test-data-builders for variation.

**See:** [Builder](c-01-creational.md#builder) · [Service Stub](c-09-enterprise-poeaa-remainder.md#service-stub).

## Curiously Recurring Template Pattern

🎯 **One-liner:** A class inherits from a template of *itself* — `class Derived : Base<Derived>` 🌀 — so the base can call into the derived type with **zero virtual-dispatch cost**. Polymorphism resolved at compile time. (Yes, the name really is that; say it out loud.)

**Use when / not:** (C++/Rust generics) you want static polymorphism, static mixins, or a fluent base that returns the *self* type · **avoid when** runtime polymorphism is fine — CRTP trades flexibility and readability for raw speed.

**Pattern-DNA:** a static-dispatch idiom; the compile-time cousin of Template Method and of [Mixin](#mixin) (static mixins are built with it). Rust reaches the same goal with generics + trait bounds.

**Looks like:** `template<class D> struct Base { void go() { static_cast<D*>(this)->impl(); } };`

**Pitfall:** gnarly error messages and a real readability cost — a niche performance tool, not a default.

**See:** [Mixin](#mixin) · [Fluent Interface](#fluent-interface) (self-returning builders use CRTP in C++).

---

## 🎁 Takeaways

- **Most of these are Lens 6 in disguise** — each absorbs one narrow variation: per-key singletons ([Multiton](#multiton)), deferred cost ([Lazy Initialization](#lazy-initialization)), readable APIs ([Fluent Interface](#fluent-interface)), scoped cleanup ([RAII](#raii)). A few lean on **Lens 5** role-naming ([Role Object](#role-object), [Servant](#servant)).
- **Know an idiom when you see one.** [RAII](#raii), [Pimpl](#pimpl), [CRTP](#curiously-recurring-template-pattern), [Mixin](#mixin), and [Monostate](#monostate) express a *language's* grain, not a universal blueprint — port the *idea*, not the syntax.
- **Some are cautionary tales.** [Service Locator](#service-locator) is often an anti-pattern (prefer [DI](c-01-creational.md#dependency-injection)); [Property List](#property-list) discards the type system; [Twin](#twin) and [Private Class Data](#private-class-data) are largely superseded — recognize them, reach for the modern alternative.
- **[Delegation](#delegation) is the secret engine.** Half the GoF catalog is "one object forwarding to another" — internalize it and [Strategy](c-03-behavioral.md#strategy), [State](c-03-behavioral.md#state), [Decorator](c-02-structural.md#decorator), and [Proxy](c-02-structural.md#proxy) all click.
- **This is a dictionary.** When you're ready to *build*, jump to a [Part E case](../part-e-combinations/) where these combine with the headline patterns.

---

[← Prev: Resilience & Integration Patterns](c-07-resilience-and-integration.md) · **C · Design Patterns → GoF Variants & Lesser-Known Patterns** · [Next: Enterprise Patterns — The Rest of the Catalog →](c-09-enterprise-poeaa-remainder.md)
