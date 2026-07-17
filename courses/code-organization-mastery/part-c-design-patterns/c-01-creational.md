---
title: "Creational Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-01"
summary: "The tactics that absorb construction forces — Factory Method, Abstract Factory, Builder, Prototype, Singleton, Object Pool, and Dependency Injection — each with when it earns its keep, when it's ceremony, and complete C#/Rust examples."
---

[← Prev: How to Choose a Pattern](c-00-how-to-choose-a-pattern.md) · **C · Design Patterns → Creational Patterns** · [Next: Structural Patterns →](c-02-structural.md)

# 🏗️ Creational Patterns

Welcome to the first shelf of the toolbox. Creational patterns all absorb the same family of force: **making an object is awkward** — the *what* varies, the *how* is complex, the *cost* is high, or the *who-supplies-it* matters. In the [software city](../00-start-here/00-02-the-big-picture-map.md), these are the tactics of the **construction crew** 👷: how buildings get put up, who decides the blueprint, and who runs the utilities in.

A blunt but useful warning before we start: the plain constructor (`new Thing(...)`) is a *fantastic* pattern, and most of the time it's the right one. Every tactic here is what you reach for when a constructor *stops* being enough — never before. That's [Lens 7 / YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) talking, and it will save you from a lot of `AbstractSingletonProxyFactoryBean`-shaped regret. 🏭🤡

## 🧭 How to choose among these

Same idea as the [chooser](c-00-how-to-choose-a-pattern.md) — find the force, then the tactic:

| The construction force you feel | Reach for |
| --- | --- |
| The **concrete type** should be chosen by a *subclass* | [Factory Method](#factory-method) |
| A whole **family of products** must match and swap as a unit | [Abstract Factory](#abstract-factory) |
| Many **optional parts** / telescoping constructors / step-by-step assembly | [Builder](#builder) |
| **Cloning** a configured exemplar beats building fresh | [Prototype](#prototype) |
| Truly **one**, truly immutable, process-wide instance | [Singleton](#singleton) ⚠️ (usually → DI) |
| **Reuse** a bounded set of expensive, interchangeable instances | [Object Pool](#object-pool) |
| A component shouldn't **build or find its own collaborators** | [Dependency Injection](#dependency-injection) |

Every entry follows the course template: TL;DR → when to use / when NOT → structure → a complete example → related → pitfalls → real-world exemplars → cross-refs. Let's build. 🧱

---

## Factory Method

🎯 **TL;DR:** A **virtual "make one of these" method** that a subclass overrides — the base class runs the *workflow*, but delegates the *"which concrete type do I instantiate?"* decision downward. It's a **franchise HQ** 🍔: headquarters defines "open a store," but each regional franchisee decides whether the storefront is a drive-thru or a food-court kiosk.

**When to use / when NOT:**

- ✅ Use when a class **can't anticipate the concrete type** it must create and wants that choice to live in a subclass that already specializes the behavior. It's a clean fit when creation and use are naturally paired per subclass.
- 🚫 **Avoid** when a plain constructor or a one-line **simple factory** already does the job — a factory-method layer over a single obvious type is pure indirection. Avoid, too, when you actually need a *whole family* of matching products (that's [Abstract Factory](#abstract-factory)).

**Structure:** A `Creator` declares an abstract `FactoryMethod()` returning a `Product`; each `ConcreteCreator` overrides it to return a specific product. The creator's other methods call the factory method rather than a constructor.

**Example (C#).** Here's what you're looking at: a `Logistics` creator that knows the *plan* but defers the *transport* choice to its subclasses. First, don't miss the crucial contrast with the two things people confuse it with:

| Approach | Who picks the type | Mechanism | Yields |
| --- | --- | --- | --- |
| **Simple factory** (idiom, not GoF) | one method's `switch` on an argument | a single method/class | one product, chosen at the call site |
| **Factory Method** | a *subclass* (override) | **inheritance** | one product per subclass |
| **[Abstract Factory](#abstract-factory)** | the *injected factory object* | **composition** | a *family* of related products |

```csharp
public abstract record Transport { public abstract string Deliver(string cargo); }
public sealed record Truck : Transport { public override string Deliver(string cargo) => $"{cargo} by road 🚚"; }
public sealed record Ship  : Transport { public override string Deliver(string cargo) => $"{cargo} by sea 🚢"; }

// Creator: owns the workflow, but defers the "which Transport" decision to subclasses.
public abstract class Logistics
{
    protected abstract Transport CreateTransport();          // ← the factory method

    public string Plan(string cargo)
    {
        var transport = CreateTransport();                   // subclass supplies the concrete type
        return $"Planned: {transport.Deliver(cargo)}";
    }
}

public sealed class RoadLogistics : Logistics
{
    protected override Transport CreateTransport() => new Truck();
}

public sealed class SeaLogistics : Logistics
{
    protected override Transport CreateTransport() => new Ship();
}
```

**Takeaway:** `Logistics.Plan` never mentions `Truck` or `Ship`; adding air freight is a *new subclass*, not an edit to existing planning code — [Open/Closed](../part-b-oo-foundations/b-01-solid.md) in action.

**Pattern-DNA / related:** An [Abstract Factory](#abstract-factory) is essentially an object whose methods are each a Factory Method, producing a coherent family. A factory method is often the varying step inside a [Template Method](c-03-behavioral.md#template-method). When you'd rather *clone* than subclass, see [Prototype](#prototype). ⚠️ Not to be confused with the **[DDD Factory](c-04-ddd-tactical-patterns.md#factory)** in c-04, whose job is producing a *valid aggregate*, not deferring a type choice.

**Pitfalls & smells:** A factory-method hierarchy created just to vary construction (subclass explosion) when the real variation is *behavioral* — use [Strategy](c-03-behavioral.md#strategy) instead. Needless indirection where `new` was fine.

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (runnable Factory Method module) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**Cross-refs:** Absorbs a *variation* force → [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Chooser home: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Abstract Factory](#abstract-factory), [Builder](#builder).

---

## Abstract Factory

🎯 **TL;DR:** A **factory of factories** — one object whose several creation methods produce a whole **family of products guaranteed to match**. Think of a **design-system supplier** 🎨 that hands you a button, a checkbox, and a scrollbar that are *all* the Dark theme — you physically cannot end up with a Light button on a Dark form.

**When to use / when NOT:**

- ✅ Use when products come in **families that must stay mutually consistent** and be **swappable as a unit** — cross-platform widget kits (Win/macOS/Web), database provider families (connection + command + reader), themeable UI.
- 🚫 **Avoid** for a single product or a family that never varies (over-engineering). And know its Achilles' heel: adding a *new product type* to the family means editing *every* factory.

**Structure:** An `IWidgetFactory` interface declares `CreateButton()`, `CreateCheckbox()`, …; each concrete factory (`LightWidgetFactory`, `DarkWidgetFactory`) returns products from one consistent family. Clients depend only on the interface.

**Example (C#).** Here's what you're looking at: a theme factory where the *client* (`LoginForm`) can't mix themes because it only ever asks *one* factory for parts.

```csharp
public interface IButton { string Render(); }
public interface ICheckbox { string Render(); }

// The abstract factory: several creation methods that together yield ONE coherent family.
public interface IWidgetFactory
{
    IButton CreateButton();
    ICheckbox CreateCheckbox();
}

public sealed class LightButton   : IButton   { public string Render() => "[ Light Button ]"; }
public sealed class LightCheckbox : ICheckbox { public string Render() => "[x] Light"; }
public sealed class DarkButton    : IButton   { public string Render() => "■ Dark Button ■"; }
public sealed class DarkCheckbox  : ICheckbox { public string Render() => "▣ Dark"; }

public sealed class LightWidgetFactory : IWidgetFactory
{
    public IButton CreateButton()     => new LightButton();
    public ICheckbox CreateCheckbox() => new LightCheckbox();
}

public sealed class DarkWidgetFactory : IWidgetFactory
{
    public IButton CreateButton()     => new DarkButton();
    public ICheckbox CreateCheckbox() => new DarkCheckbox();
}

// Client depends ONLY on the abstract factory — swapping Light↔Dark is a one-line wiring change,
// and a mixed-theme form is unrepresentable by construction.
public sealed class LoginForm(IWidgetFactory widgets)
{
    public string Draw() => $"{widgets.CreateButton().Render()}  {widgets.CreateCheckbox().Render()}";
}
```

**Takeaway:** Consistency is enforced by *structure*, not by discipline. To reskin the whole app, you inject a different factory at the [composition root](#dependency-injection) — nothing else changes.

**Pattern-DNA / related:** Each `Create*` method is a [Factory Method](#factory-method); Abstract Factory is their composition into a family. Where a family is produced *step-by-step* rather than in one call, that's a [Builder](#builder). The factory is typically supplied via [Dependency Injection](#dependency-injection). Varying an abstraction and implementation on separate axes instead? That's [Bridge](c-02-structural.md#bridge).

**Pitfalls & smells:** One-family "abstract" factories that will never have a second family (delete the abstraction). The rigidity when the product set grows — every new product type ripples across all factories.

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Abstract Factory module) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**Cross-refs:** A *variation* force at family grain → [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Factory Method](#factory-method), [Builder](#builder).

---

## Builder

🎯 **TL;DR:** Assemble a complex object **step-by-step**, so the same steps can yield different representations — and, crucially, you **never hand out a half-built object**. It's a **custom-sandwich counter** 🥪: pick bread, fillings, sauces in any order, then say "make it" — the kitchen only passes you a sandwich once it's *complete and valid*.

**When to use / when NOT:**

- ✅ Use when an object has **many optional parts**, when constructors would **telescope** (`new Thing(a, b, null, null, true, null)` 😱), or when construction needs **ordering and validation** before the object is usable.
- 🚫 **Avoid** for a two-field object — a constructor or a record is clearer. A builder for `new Point(x, y)` is theater.

**Structure:** A `Builder` exposes fluent `WithX()` methods that each return the builder (so calls chain), and a terminal `Build()` that **validates** and returns the finished product. (An optional `Director` can encode canned recipes.)

**Example (C# then Rust).** Here's what you're looking at: a fluent `EmailBuilder` whose `Build()` is the single validation gate — plus the Rust version, because **Builder is arguably *more* idiomatic in Rust than anywhere else** (no named/optional constructor arguments in the language, so the builder *is* the ergonomic way to construct).

```csharp
public sealed record EmailMessage(string To, string Subject, string Body, IReadOnlyList<string> Cc, bool IsHtml);

public sealed class EmailBuilder
{
    private string? _to;
    private string _subject = "";
    private string _body = "";
    private readonly List<string> _cc = new();
    private bool _isHtml;

    public EmailBuilder To(string address)          { _to = address; return this; }
    public EmailBuilder Subject(string s)           { _subject = s; return this; }
    public EmailBuilder Body(string b, bool html)   { _body = b; _isHtml = html; return this; }
    public EmailBuilder Cc(string address)          { _cc.Add(address); return this; }

    // Validation lives HERE: the half-built builder is never a valid EmailMessage, and Build()
    // is the one gate that either yields a complete message or refuses loudly.
    public EmailMessage Build()
    {
        if (string.IsNullOrWhiteSpace(_to))
            throw new InvalidOperationException("An email needs a recipient.");
        return new EmailMessage(_to, _subject, _body, _cc.AsReadOnly(), _isHtml);
    }
}

// Usage: reads like a sentence, and you can't forget the recipient.
var mail = new EmailBuilder().To("ops@shop.io").Subject("Deploy done").Body("All green ✅", html: false).Build();
```

The same idea in Rust — an **owned builder** where each method takes `self` and returns `Self`, and `build()` is *fallible* so an invalid combination can never escape as a `HttpRequest`:

```rust
use std::time::Duration;

pub struct HttpRequest {
    pub method: String,
    pub url: String,
    pub headers: Vec<(String, String)>,
    pub timeout: Duration,
}

#[derive(Default)]
pub struct HttpRequestBuilder {
    method: Option<String>,
    url: Option<String>,
    headers: Vec<(String, String)>,
    timeout: Option<Duration>,
}

impl HttpRequestBuilder {
    pub fn new(url: impl Into<String>) -> Self {
        Self { url: Some(url.into()), ..Default::default() }
    }
    pub fn method(mut self, m: impl Into<String>) -> Self { self.method = Some(m.into()); self }
    pub fn header(mut self, k: impl Into<String>, v: impl Into<String>) -> Self {
        self.headers.push((k.into(), v.into()));
        self
    }
    pub fn timeout(mut self, d: Duration) -> Self { self.timeout = Some(d); self }

    // Fallible build: the only place a HttpRequest is born, and only if it's valid.
    pub fn build(self) -> Result<HttpRequest, &'static str> {
        let url = self.url.ok_or("url is required")?;
        Ok(HttpRequest {
            method: self.method.unwrap_or_else(|| "GET".to_string()),
            url,
            headers: self.headers,
            timeout: self.timeout.unwrap_or(Duration::from_secs(30)),
        })
    }
}

// Usage: fluent, defaulted, and validated.
let req = HttpRequestBuilder::new("https://api.example.com/ping")
    .method("POST")
    .header("content-type", "application/json")
    .build()
    .expect("valid request");
```

**Takeaway:** In both languages the win is identical — **no half-built object is ever observable**, and defaults/validation live in exactly one place. Rust just leans on it harder because the language has no other ergonomic story for optional named parameters.

**Pattern-DNA / related:** [Abstract Factory](#abstract-factory) builds a *family in one call*; Builder builds *one complex object over several calls*. When a fully-formed exemplar is cheaper to copy than to assemble, see [Prototype](#prototype). Builders are a form of **fluent interface**.

**Pitfalls & smells:** Builders for trivial objects (ceremony). Builders that expose the product while still invalid/half-built — validation must gate `Build()`, not leak earlier.

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Builder module) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**Cross-refs:** Absorbs a *construction-complexity* force → [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Abstract Factory](#abstract-factory), [Prototype](#prototype).

---

## Prototype

🎯 **TL;DR:** Create new objects by **cloning a fully-formed exemplar** instead of constructing from scratch. It's a **photocopier** 📄: keep one perfect, pre-configured master and run copies off it — far cheaper than re-typing the document every time.

**When to use / when NOT:**

- ✅ Use when construction is **costly** (heavy initialization, expensive computation baked into a configured instance) or when the **concrete type is decided at runtime** and you already hold an instance to copy. Great for "spawn many from a template."
- 🚫 **Avoid** when a constructor is cheap and clear. And watch the classic trap: a **shallow** clone when you needed a **deep** one shares mutable inner state between "copies" — spooky action at a distance. 👻

**Structure:** A `Clone()` operation (an interface, or a language built-in) returns a copy of the instance; concrete types decide shallow vs deep per field.

**Example (C# then Rust).** Here's what you're looking at: a `Document` template whose `Clone()` deliberately copies the inner list (deep) so edits to a copy don't bleed back — and the Rust version, where **`Clone` is the language's built-in Prototype** and shallow-vs-deep is made explicit by *ownership*.

```csharp
public sealed class Document
{
    public string Title { get; set; } = "";
    public List<string> Sections { get; set; } = new();

    // DEEP clone: the copy gets its OWN Sections list, so editing a copy can't mutate the master.
    public Document Clone() => new()
    {
        Title = Title,
        Sections = new List<string>(Sections),   // copy the list contents, not the reference
    };
}

// Usage: configure a master once, then stamp out independent copies.
var master = new Document { Title = "Invoice Template", Sections = { "Header", "Line Items", "Total" } };
var january = master.Clone();
january.Sections.Add("January Notes");           // does NOT affect `master`
```

In Rust, deriving `Clone` gives you `.clone()` for free, and the *type* tells you the depth: cloning a `Vec<String>` copies the contents (deep), while cloning an `Rc<T>` bumps a refcount (shared) — so the shallow-vs-deep decision is visible in the signature, not hidden:

```rust
#[derive(Clone, Debug)]
pub struct EnemyTemplate {
    pub name: String,
    pub hp: u32,
    pub loot: Vec<String>, // Vec clone is DEEP — every spawn gets its own independent loot table
}

// Usage: one master, many independent spawns.
let goblin = EnemyTemplate { name: "Goblin".into(), hp: 30, loot: vec!["coin".into()] };
let mut elite = goblin.clone();          // Prototype: new enemy by cloning the master
elite.name = "Goblin Chief".into();
elite.loot.push("crown".into());          // mutating the copy leaves `goblin` untouched
```

**Takeaway:** Prototype shines when *configuring* an object is the expensive part and you need many just like it. In Rust it's not even a "pattern" you reach for — it's `#[derive(Clone)]` — but the *reasoning* (copy a template vs rebuild) is the same.

**Pattern-DNA / related:** An alternative to [Factory Method](#factory-method) — clone a registered exemplar instead of subclassing to pick a type. Contrast [Flyweight](c-02-structural.md#flyweight), which *shares* one instance across many uses rather than copying. State-capture cousins: [Memento](c-03-behavioral.md#memento).

**Pitfalls & smells:** Shallow-cloning when a deep copy is required → shared-mutable-state bugs. Clone methods that silently skip fields as the type grows.

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Prototype module) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**Cross-refs:** Absorbs a *construction-cost / runtime-type* force → [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Builder](#builder), [Factory Method](#factory-method).

---

## Singleton

🎯 **TL;DR:** Guarantee **exactly one instance** and a **global access point** to it. Also — brace yourself — the pattern **most likely to be a mistake**. ⚠️ It's the city's **one official clock tower** 🕰️: perfectly fine as a *fact*, quietly corrosive as a *habit*, because when every component secretly consults it, you've woven invisible couplings through the whole town.

**When to use / when NOT:**

- ✅ Use *sparingly*, for something that is **genuinely one**, effectively **immutable**, and process-wide — e.g. a config loaded once at startup, or a stateless registry of constants.
- 🚫 **Avoid** as a convenient global. The Singleton *pattern* is **hidden global mutable state**: it wrecks [testability](../part-b-oo-foundations/b-04-principles-and-heuristics.md) (you can't substitute a fake), hides a class's real dependencies (they don't appear in its constructor), and creates initialization-order and concurrency traps. Nine times out of ten, what you actually want is **one instance supplied by the container** — see the fix below.

**Structure:** A private constructor plus a static accessor that lazily creates and caches the sole instance.

**Example (C# then Rust).** Here's what you're looking at: first the classic thread-safe form (correct, but global state), then the **strongly-recommended alternative** — a normal class registered with a *singleton lifetime* in the DI container, which gives you "one instance" *without* the global.

```csharp
// The classic Singleton — thread-safe via Lazy<T>. It works, but it's global state:
// callers reach AppClock.Instance directly, so the dependency is invisible and un-fakeable in tests.
public sealed class AppClock
{
    private static readonly Lazy<AppClock> _instance = new(() => new AppClock());
    public static AppClock Instance => _instance.Value;
    private AppClock() { }
    public DateTimeOffset Now => DateTimeOffset.UtcNow;
}

// ✅ Preferred: an ordinary abstraction with a single *lifetime* in the container.
// One instance app-wide, but injected — so tests pass a FakeClock and nothing is global.
public interface IClock { DateTimeOffset Now { get; } }
public sealed class SystemClock : IClock { public DateTimeOffset Now => DateTimeOffset.UtcNow; }
// At the composition root:  services.AddSingleton<IClock, SystemClock>();
// Consumers take IClock via their constructor (see Dependency Injection) — no static access anywhere.
```

Rust makes the *legitimate* case ergonomic and safe with `OnceLock` — lazy, thread-safe, one-time initialization of genuinely-global, immutable state (no `unsafe`, no `static mut`):

```rust
use std::sync::OnceLock;

#[derive(Debug)]
pub struct Config {
    pub max_retries: u32,
    pub base_url: String,
}

// A process-wide, immutable value initialized exactly once on first use.
pub fn config() -> &'static Config {
    static CONFIG: OnceLock<Config> = OnceLock::new();
    CONFIG.get_or_init(|| Config {
        max_retries: 3,
        base_url: "https://api.example.com".to_string(),
    })
}
```

**Takeaway:** Distinguish the **Singleton pattern** (a class enforcing its own global uniqueness — usually a smell) from **singleton *lifetime*** (the container creates one instance and injects it — usually fine). Prefer the latter. When you truly need process-global immutable data in Rust, `OnceLock`/`OnceCell` is the clean tool.

**Pattern-DNA / related:** The recommended replacement is [Dependency Injection](#dependency-injection) with a singleton lifetime. Contrast [Object Pool](#object-pool) (a *bounded set* of reusable instances, not exactly one). The "shared state without a single instance" cousin is Monostate.

**Pitfalls & smells:** Global mutable state; untestable code; hidden dependencies; init-order bugs; lock contention on the accessor. If you're reaching for a Singleton to "avoid passing the object around," that's the smell — pass it via DI instead.

**Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Singleton module, with the caveats) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP).

**Cross-refs:** A *construction/uniqueness* force checked hard by [Lens 7 / YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). See [Dependency Injection](#dependency-injection).

---

## Object Pool

🎯 **TL;DR:** Keep a **bounded set** of expensive, interchangeable objects and **lend them out**, reclaiming each on return, instead of re-creating them. It's a **tool-lending library** 🛠️: a fixed number of drills; borrow one, use it, return it, and the next person borrows the same drill — nobody manufactures a new drill per job.

**When to use / when NOT:**

- ✅ Use when instances are **expensive to create** *and* **interchangeable** *and* **safe to reuse** — database connections, threads, large buffers, sockets, parsers with costly warm-up.
- 🚫 **Avoid** for cheap objects: the pool's synchronization adds contention that outweighs any savings. It also demands **discipline** — every borrow must be returned, or the pool bleeds dry.

**Structure:** A pool holds idle instances plus a **maximum size**. `Rent()` borrows one (waiting or failing when none are free — that bound *is* backpressure), and `Return()` reclaims it (ideally resetting its state). A disposable handle makes return automatic.

**Example (C#).** Here's what you're looking at: a generic **bounded** pool. A `SemaphoreSlim` caps how many resources can be checked out at once (the bound), a `ConcurrentBag` holds idle ones, and a `Lease : IDisposable` returns the resource automatically at the end of a `using` scope — so leaks are hard to write by accident.

```csharp
public sealed class ObjectPool<T> : IDisposable where T : class
{
    private readonly ConcurrentBag<T> _idle = new();
    private readonly SemaphoreSlim _slots;   // caps concurrent leases at maxSize → bounded, not unbounded
    private readonly Func<T> _factory;

    public ObjectPool(int maxSize, Func<T> factory)
    {
        if (maxSize < 1) throw new ArgumentOutOfRangeException(nameof(maxSize));
        _slots = new SemaphoreSlim(maxSize, maxSize);
        _factory = factory;
    }

    // Borrow a resource; if all are checked out, WaitAsync applies backpressure until one returns.
    public async Task<Lease> RentAsync(CancellationToken ct = default)
    {
        await _slots.WaitAsync(ct);                                  // blocks once maxSize are live
        var item = _idle.TryTake(out var existing) ? existing : _factory();
        return new Lease(this, item);
    }

    private void ReturnItem(T item)
    {
        _idle.Add(item);   // reclaim for reuse; a production pool resets item state here
        _slots.Release();
    }

    public void Dispose() => _slots.Dispose();

    // RAII-style handle: `using var lease = await pool.RentAsync(ct);` returns on scope exit.
    public sealed class Lease(ObjectPool<T> pool, T value) : IDisposable
    {
        public T Value { get; } = value;
        public void Dispose() => pool.ReturnItem(Value);
    }
}

// Usage: at most 4 expensive connections ever exist; the 5th caller waits for a return.
var pool = new ObjectPool<DbConnection>(maxSize: 4, factory: () => OpenExpensiveConnection());
using var lease = await pool.RentAsync(ct);
await lease.Value.QueryAsync("SELECT 1", ct);
// lease.Dispose() (end of `using`) hands the connection back for reuse.
```

**Takeaway:** The *bound* is the whole point — it turns "unbounded object churn" into "reuse N, and apply backpressure past N." The `IDisposable` lease is what keeps borrowers honest; forget it and you reinvent the leak the pool was meant to prevent.

**Pattern-DNA / related:** Contrast [Flyweight](c-02-structural.md#flyweight), which *shares* immutable intrinsic state across many objects rather than lending whole mutable instances. Contrast [Singleton](#singleton) (exactly one) — a pool is a *bounded many*. The role name for this component is a [Pool](../part-d-lingo-concepts/d-03-data-and-state.md#pool) in Part D.

**Pitfalls & smells:** Leaked/unreturned objects that exhaust the pool (favor an auto-returning handle). Pooling cheap objects (pure contention). Handing out a reused object without **resetting its state**, leaking one caller's data into the next.

**Real-world exemplars:** [autofac/Autofac.Pooling](https://github.com/autofac/Autofac.Pooling) (pooled registrations for Autofac) · [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) (Object Pool module).

**Cross-refs:** Absorbs an *expensive-reuse / resource* force → [Lens 6](../00-start-here/00-03-the-decomposition-method.md). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Singleton](#singleton), [Flyweight](c-02-structural.md#flyweight).

---

## Dependency Injection

🎯 **TL;DR:** Don't let a component **build or hunt down its own collaborators** — **hand them in from outside** (this is *Inversion of Control*). In the city, offices don't each dig a private well and string their own power lines: **utilities are supplied through standard sockets** 🔌 from outside, so any office can be tested in isolation and any supplier swapped.

**When to use / when NOT:**

- ✅ Use for **almost every collaborator you'd otherwise `new` up inside a class**. It decouples *usage* from *construction*, so you can substitute fakes in tests and swap implementations (real ↔ in-memory, Stripe ↔ PayPal) without touching the consumer.
- 🚫 **Avoid** letting it metastasize: a constructor taking a **dozen** dependencies is a [God-object smell](../part-b-oo-foundations/b-04-principles-and-heuristics.md) — split the class, don't inject harder. And beware **Service Locator masquerading as DI** (below), which brings back the exact hidden-dependency problem DI exists to kill.

**Structure:** **Constructor injection** — dependencies arrive as constructor parameters typed as *interfaces/ports*. A **composition root** — one place at startup (e.g. `Program.cs`, a [Bootstrapper/Composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer)) — knows the concrete types and wires the whole object graph.

**Example (C#).** Here's what you're looking at: `OrderService` declares *what it needs* as interfaces and receives them via its constructor; the composition root is the *only* place that knows about `StripePaymentGateway` and `SqlOrderRepository`. Below it, the anti-pattern it replaces.

```csharp
// Ports the app owns — abstractions, no vendor detail.
public interface IPaymentGateway { Task<PaymentResult> ChargeAsync(Money amount, string customerId, CancellationToken ct); }
public interface IOrderRepository { Task SaveAsync(Order order, CancellationToken ct); }

// Collaborators are HANDED IN via the constructor. The class never `new`s them or looks them up,
// so its dependencies are explicit and a test can pass in fakes.
public sealed class OrderService(IPaymentGateway payments, IOrderRepository orders)
{
    public async Task<Receipt> PlaceAsync(Cart cart, CancellationToken ct)
    {
        var payment = await payments.ChargeAsync(cart.Total, cart.CustomerId, ct);
        var order = Order.Placed(cart, payment.ConfirmationId);
        await orders.SaveAsync(order, ct);
        return Receipt.For(order);
    }
}

// COMPOSITION ROOT — the single startup place that knows the concretes and assembles the graph.
var services = new ServiceCollection();
services.AddSingleton<IPaymentGateway, StripePaymentGateway>();  // one instance app-wide = singleton *lifetime*
services.AddScoped<IOrderRepository, SqlOrderRepository>();
services.AddScoped<OrderService>();
using var provider = services.BuildServiceProvider();
```

Contrast the **Service Locator** anti-pattern — it *looks* like decoupling but re-hides the dependencies:

```csharp
// ❌ Service Locator masquerading as DI: the constructor lies (it claims no dependencies),
// the real ones are pulled from a static container at call time, and tests can't cleanly substitute them.
public sealed class OrderService
{
    public async Task<Receipt> PlaceAsync(Cart cart, CancellationToken ct)
    {
        var payments = ServiceLocator.Get<IPaymentGateway>();   // hidden dependency 🙈
        var orders   = ServiceLocator.Get<IOrderRepository>();  // hidden dependency 🙈
        // ...same body, but now the class's needs are invisible from its signature.
        throw new NotImplementedException();
    }
}
```

**Why this underpins clean layering.** DI is the *mechanism* that makes the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) and [DIP](../part-b-oo-foundations/b-01-solid.md) real in code: the inner layers *own the port interfaces*, the outer (volatile) layers *implement* them, and the composition root injects those implementations inward. So the domain compiles knowing only abstractions — "dependencies point toward stability" isn't a slogan, it's what the constructor signatures literally enforce. In Rust the shape is identical without any framework: dependencies are `Box<dyn Trait>` (or generics) passed into `Thing::new(...)`, and `main()` is the composition root that picks the concretes:

```rust
pub struct OrderService {
    payments: Box<dyn PaymentGateway>,
    orders: Box<dyn OrderRepository>,
}

impl OrderService {
    // Constructor injection: collaborators arrive from outside as trait objects.
    pub fn new(payments: Box<dyn PaymentGateway>, orders: Box<dyn OrderRepository>) -> Self {
        Self { payments, orders }
    }
}

fn main() {
    // composition root — the ONE place that names the concrete implementations.
    let service = OrderService::new(
        Box::new(StripeGateway::new()),
        Box::new(SqlOrderRepository::new()),
    );
    // ... hand `service` to the rest of the app.
}
```

**Takeaway:** DI isn't a framework — it's a *habit*: take what you need through the constructor, and wire the concretes in exactly one place. The container is optional sugar; the discipline is the point.

**Pattern-DNA / related:** Replaces [Singleton](#singleton) for "one shared instance" (via singleton lifetime). A [Factory Method](#factory-method) / [Abstract Factory](#abstract-factory) is one thing you might inject when *construction itself* must be deferred. Inject a [Strategy](c-03-behavioral.md#strategy) to make behavior swappable. The wiring component is a [Bootstrapper/Composer](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#bootstrapper-composer) in Part D.

**Pitfalls & smells:** Service Locator disguised as DI (hidden deps). Over-injection (too many constructor params → the class does too much). Injecting *concretes* instead of abstractions (you lose the swap/test benefit). Doing real work in constructors instead of just capturing dependencies.

**Real-world exemplars:** [autofac/Autofac](https://github.com/autofac/Autofac) (.NET IoC container) · [google/guice](https://github.com/google/guice) (Java) · [google/wire](https://github.com/google/wire) (compile-time DI for Go).

**Cross-refs:** The *who-supplies-collaborators* force, and the enforcement mechanism for [Lens 3 layering](../00-start-here/00-03-the-decomposition-method.md). See the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) and [DIP in SOLID](../part-b-oo-foundations/b-01-solid.md). Chooser: [c-00](c-00-how-to-choose-a-pattern.md). Compare [Singleton](#singleton).

---

## 🎁 Takeaways

- **Creational patterns absorb *construction* forces** — the *what* varies ([Factory Method](#factory-method), [Abstract Factory](#abstract-factory)), the *how* is complex ([Builder](#builder), [Prototype](#prototype)), the *cost* is high ([Object Pool](#object-pool)), or the *who-supplies-it* matters ([Dependency Injection](#dependency-injection)).
- **Factory Method vs Abstract Factory vs simple factory:** subclass-decides-via-inheritance (one product) vs injected-object-composes-a-family vs a lone `switch` at the call site. Don't confuse either with the [DDD Factory](c-04-ddd-tactical-patterns.md#factory) (valid-aggregate construction).
- **Singleton is the trap of the group.** Prefer a **singleton *lifetime* via [DI](#dependency-injection)** over the global-state Singleton *pattern*; in Rust, use `OnceLock`/`OnceCell` for genuinely-immutable process-wide values.
- **[Dependency Injection](#dependency-injection) is the keystone**: constructor injection + a composition root is what makes the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) and [DIP](../part-b-oo-foundations/b-01-solid.md) real. No framework required — it's a habit, not a library.
- **Everything here is opt-in past the plain constructor.** No construction force yet? Ship the constructor. Promote to a pattern the instant the force actually arrives — that's [Lens 7 / YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni).

Next shelf: **[Structural patterns](c-02-structural.md)** — the tactics that absorb *foreign-shape* and *structure* forces (Adapter, Decorator, Composite, and friends). 🔌

---

[← Prev: How to Choose a Pattern](c-00-how-to-choose-a-pattern.md) · **C · Design Patterns → Creational Patterns** · [Next: Structural Patterns →](c-02-structural.md)
