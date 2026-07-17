---
title: "Case: URL Shortener"
course: "Code Organization Mastery"
part: "E · Combinations"
lesson: "e-01"
summary: "The gentle first case — a deliberately tiny URL shortener — run through all seven lenses so you can feel the reasoning rhythm and watch every component trace back to the force that produced it."
---

[← Prev: The Method, End-to-End](e-00-the-method-end-to-end.md) · **E · Combinations → Case: URL Shortener** · [Next: Case: Order Checkout →](e-02-case-order-checkout.md)

# 🔗 Case: URL Shortener

Welcome to your first **guided walk** through the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md). 🚶

We picked a URL shortener on purpose: it's small enough to hold in your head, familiar enough that you're not fighting the *domain*, and yet it has just enough tension (hot reads, a code-generation choice, a tempting cache) to make the lenses *earn their keep*. The point of this lesson is **not** to memorize "a shortener has a Repository and maybe a Cache." The point is the **trail** — to watch each box on the final diagram get *born* from a specific lens, so that when you face a problem nobody has pre-solved for you, you can run the same loop and produce your *own* boxes.

> 🧭 The golden mantra for all of Part E, tattoo it on your brain:
> **"The takeaway isn't the code — it's the TRAIL. Every component and every pattern is traceable to the lens that produced it."**

So as you read, keep asking the meta-question: *"which lens just produced that?"* If you can answer it every time, you've got the method. 🎯

---

## 🗺️ The brief

We're building a URL shortener — a [software-city](../00-start-here/00-02-the-big-picture-map.md) district so small it's basically a village. 🏘️ The capabilities:

- **Shorten**: given a long URL, mint a short code and hand back `https://sho.rt/<code>`.
- **Redirect**: given a short code, look up the long URL and bounce the browser to it. *(This is the hot path — it runs on every click.)*
- **Custom alias**: let a caller request a specific code (`sho.rt/launch`) instead of an auto-generated one.
- **Hit counts**: track how many times each code was resolved.
- **Optional expiry**: a code may have an expiry date, after which it 404s.

And the two forces that will steer *every* decision — the **ranked -ilities**:

| Rank | -ility | Why it wins |
| --- | --- | --- |
| **1️⃣** | **Low-latency, high-availability reads** | A redirect sits in the critical path of somebody's click. It must be *fast* and it must *not be down*. Reads outnumber writes ~100:1 — you shorten a link once and it gets clicked thousands of times. |
| **2️⃣** | **Simplicity** | This is a small system that should *stay* small. Every part we add is a part someone has to operate at 2 a.m. The best feature is the one we didn't need to build. |

Hold those two like a compass 🧭. When two designs tie on everything else, the one that makes **reads faster/safer** or the one that's **simpler** wins. Everything below is downstream of this ranking — and notice we already made our first *rejected alternative*: we could have ranked **write throughput** or **global multi-region scale** at the top, but at village scale writes are rare and one region is plenty. Misranking the -ilities here would have us building a distributed write pipeline to serve a system that gets ten new links a day. 🤷

---

## 🔬 Walking the lenses

We run the [seven lenses](../00-start-here/00-03-the-decomposition-method.md) **in order**. Each one produces an *intermediate artifact* — a list, a table, a seam — that feeds the next. Watch the design assemble itself.

### Lens 1 — Capabilities & Language 🗣️

First we harvest the **ubiquitous language**: the verbs (behaviors) and nouns (concepts) the domain actually uses. Naming things right here pays off forever, because these names become our class names.

| Kind | Term | Meaning |
| --- | --- | --- |
| Verb | **Shorten** | mint a code for a long URL |
| Verb | **Resolve** / **Redirect** | turn a code back into its long URL |
| Verb | **Track hit** | record that a code was resolved |
| Verb | **Expire** | a code stops resolving after a date |
| Noun | **ShortLink** | the thing we store: code + long URL + counts + expiry (has identity → an *entity*) |
| Noun | **ShortCode** | the code itself — `"aX9k2"` or `"launch"` (no identity, all value → a *value object*) |
| Noun | **LongUrl** | the destination URL |

**Artifact produced:** a vocabulary + the ranked -ilities (already in the brief). Notice **ShortCode** and **ShortLink** are *different nouns*: one is an identifier-with-rules, the other is the record it identifies. That distinction is the seed of a [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) vs an [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) — see [value vs entity](../part-b-oo-foundations/b-04-principles-and-heuristics.md#value-vs-entity).

> 🚫 **Alternative considered & rejected:** collapse `ShortCode` into a plain `string`. Tempting (it *is* a string), but a bare string lets `""`, `"has spaces"`, or a 5,000-character monster flow through the whole system. Making it a value object gives the validation *one home*. We'll revisit this exact call under Lens 6 — for now, flag it.

### Lens 2 — Axes of Change 🎯 (the high-leverage lens)

This is the lens that does the most work: **what varies independently?** Each axis of variation is a candidate **seam** — a place to put a boundary so that one kind of change doesn't ripple into the others. This lens's output feeds Lens 6 directly (a seam is where a pattern will go).

Scanning the brief for things that *could change on their own*:

| Axis of change | Real or speculative? | Becomes a seam? |
| --- | --- | --- |
| **How a code is generated** (base62 of a counter? random? hash of the URL? a caller's custom alias?) | **Real** — we already have *two* modes (auto + custom), and "how to auto-generate" is a classic thing teams swap. | ✅ **Seam: code generation** |
| **Where links are stored** (in-memory map? SQL? a key-value store?) | **Real** — we'll start in memory and absolutely will want durable storage later. | ✅ **Seam: storage** |
| **How reads are accelerated** (nothing? in-process cache? distributed cache?) | **Real-ish** — reads are our #1 -ility, so read acceleration is a genuine axis… *but* whether we need it *yet* is a Lens 7 question. | ⚠️ **Seam noted, decision deferred** |
| **Expiry policy** (fixed date? sliding window? per-tier rules?) | **Speculative** — the brief says "optional expiry date," full stop. No second policy exists or is requested. | ❌ **Not a seam (yet)** |
| **Analytics dimensions** (by country? device? referrer?) | **Speculative** — nobody asked. | ❌ **Not a seam** |

**Artifact produced:** three candidate seams — **code generation**, **storage**, **read acceleration** — plus an explicit *deferral list*. Separating *real* variation from *speculative* variation is the whole game here; the speculative ones get parked for [Lens 7](#lens-7--forces-check-) to confirm we were right to skip them.

> 🚫 **Alternative considered & rejected:** treat **expiry** as its own strategy seam (an `IExpiryPolicy`). We rejected it because there is exactly **one** expiry rule ("is `now` past `ExpiresAt`?"). A seam with only one implementation isn't flexibility — it's a costume. 🤡 That's [YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni) talking, and we'll let Lens 7 confirm it. If a *second* expiry rule ever shows up, the seam is a five-minute refactor away.

### Lens 3 — Layers 🏢

Now we sort code by **level of abstraction** and enforce the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md): the domain (top floor, most stable) **depends on nothing**; infrastructure (ground floor, most volatile) depends *inward* by implementing **ports** the domain owns.

```text
   Domain floor   │  ShortLink (entity), ShortCode (value object)
  (depends on ∅)  │  IShortCodeGenerator (port), IShortLinkRepository (port)
──────────────────┼───────────────────────────────────────────────
 Application floor │  ShorteningService (write use case)
                  │  RedirectService   (read  use case)
──────────────────┼───────────────────────────────────────────────
   Infra floor     │  Base62CounterGenerator : IShortCodeGenerator
 (depends inward)  │  InMemory/SqlShortLinkRepository : IShortLinkRepository
                  │  CachingShortLinkRepository : IShortLinkRepository (decorator)
```

**Artifact produced:** a three-floor layout where the two seams from Lens 2 become **ports declared in the domain** (`IShortCodeGenerator`, `IShortLinkRepository`) and satisfied by **adapters in infrastructure**. The dependency arrows all point *up*, toward stability. This is what lets us swap the in-memory store for SQL — or slide a cache in front of it — without the domain noticing. 🔌

> 🚫 **Alternative considered & rejected:** the [Active Record](../part-c-design-patterns/c-05-enterprise-patterns.md#active-record) style — give `ShortLink` a `.Save()` method so the entity persists itself. It's genuinely *simpler* for a throwaway script (and simplicity is our #2 -ility!), so this isn't a slam dunk. But Active Record welds the domain to the database, and our **#1 -ility is fast reads**, which we plan to serve by *swapping the storage adapter* (cache in front, SQL behind). An entity that knows how to save itself can't be wrapped in a cache decorator cleanly. #1 beats #2, so the Repository port wins.

### Lens 4 — Slices / Modules 🍰

Layers are horizontal floors; **slices** are vertical cuts by *capability*. Even in a village, ask: which features cluster together and change together?

Two slices fall out, and they're asymmetric in a way that matters:

- **Shortening** (the write side): `POST /shorten`, custom aliases, code generation. **Rare, not latency-critical.** Nobody rage-quits because minting a link took 40 ms.
- **Redirection** (the read side): `GET /<code>`, lookup, hit-count, expiry check. **Hot, latency-critical, must stay up.** This *is* -ility #1.

**Artifact produced:** a read/write split. This might feel like overkill for five endpoints — and honestly at this size you could ship it as one `Links` module. But naming the two slices makes the **read/write asymmetry explicit**, and that asymmetry is *exactly* what will justify (or reject) the cache in Lens 6–7. The slice boundary is where we'll later be able to say "make the read slice faster" without touching the write slice.

> 🚫 **Alternative considered & rejected:** a single `Links` module. Perfectly fine at today's scale and arguably simpler. We keep the two-slice framing anyway, purely because it *names the force* (hot reads vs cold writes) that drives our headline decision. If the split ever feels like ceremony, collapsing two tiny modules into one is trivial — collapsing is always cheaper than splitting later. This is a light-touch split, not a full [CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) divorce (see Lens 7 for why we stop *well* short of that).

### Lens 5 — Responsibilities & Role Names 🧑‍💼

Give every component a **job title** (see the [role-name catalog](../part-d-lingo-concepts/d-01-execution-and-orchestration.md)). The test: if you can't name a component in one word, it's doing too many jobs.

| Component | Job title (role) | The one job |
| --- | --- | --- |
| `ShortCode` | **[Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)** | *be* a valid code — guard its own [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) |
| `ShortCodeGenerator` | **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** (a swappable [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)) | turn "next" into a fresh code |
| `ShortLinkRepository` | **[Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository)** | store & fetch `ShortLink`s by code |
| `CachingShortLinkRepository` | **[Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache)** (a decorator over the repo) | serve hot reads without hitting the [Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) |
| `ShorteningService` / `RedirectService` | **application services** | orchestrate one use case each |

**Artifact produced:** a named cast. Notice each name is a *promise about scope*: an "Engine" promises a reusable core you drive with inputs; a "Repository" promises a collection-like façade over storage; a "Cache" promises *fast, possibly-stale* reads. Names that lie are how a class quietly grows into a 2,000-line swamp 🐊, so we keep them honest.

> 🚫 **Alternative considered & rejected:** name the code-maker a `ShortCodeManager`. "Manager" is the [junk-drawer job title](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md#manager) — it promises nothing and therefore attracts everything. `Engine`/`Generator` says precisely "feed me, I emit codes," which is all this thing should ever do.

### Lens 6 — Patterns 🧩

Now we visit each **seam** from Lens 2 and ask: *which pattern absorbs this variation cleanly?* This is where the catalog earns its place — but only *after* the lenses told us where the seams are.

| Seam (from Lens 2) | Pattern that fits | Why this one |
| --- | --- | --- |
| **Code generation** | **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)** behind a port, staffed as an **[Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)** | We have interchangeable algorithms (base62-counter vs hash vs custom alias) selected at the boundary. Strategy is *the* pattern for "swap the algorithm." |
| **Storage** | **[Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository)** ([role](../part-d-lingo-concepts/d-03-data-and-state.md#repository)) | A collection-like interface over persistence, declared as a domain **port** so infra depends inward. |
| **Read acceleration** | **[Decorator](../part-c-design-patterns/c-02-structural.md#decorator)** implementing the *same* repository port → a **[Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache)** | Because the cache *is-a* `IShortLinkRepository`, we wrap the real repo transparently. The `RedirectService` never learns a cache exists. ✨ |
| **ShortCode validity** | **[Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)** with [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) | Validation gets one home; an invalid `ShortCode` is *unrepresentable*. |

**Artifact produced:** a pattern stamped on each seam. The prettiest move here is the **cache-as-decorator**: since the cache implements the *same port* as the store, composition (not inheritance!) lets us stack `Caching → Sql` and the read use case is blissfully unaware — textbook [composition over inheritance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance).

> 🚫 **Alternative considered & rejected:** a dedicated `AliasStrategy` as a *second* generation pattern alongside the auto-generator. We rejected it: a custom alias isn't a different *algorithm*, it's the caller *supplying the value*. One `IShortCodeGenerator` whose `Generate(hint)` honors an optional hint covers both modes. Adding a parallel strategy would be a seam with nothing behind it — over-engineering the very lens meant to find *real* variation.

### Lens 7 — Forces Check 💪

The pressure test. We ask two things: **(a)** did the structure actually deliver the top-2 -ilities, and **(b)** did we over-build? Then we loop back through 3–6 if needed.

**(a) Did we deliver the -ilities?**

- **#1 fast, available reads** ✅ — the redirect path is a single keyed lookup, and because storage is a port, we can put an in-process [Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) in front of a durable [Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) *without changing the read use case*. The seam we reserved in Lens 2 is exactly the lever -ility #1 needs.
- **#2 simplicity** ✅ — five components, each with a one-word job. No component knows more than it must.

**(b) The over-engineering audit (this is the star of this whole case 🌟).** For each thing we were tempted to build, we ask: *does a top-2 -ility demand it yet?* If not — **collapse it** ([YAGNI](../part-b-oo-foundations/b-04-principles-and-heuristics.md#dry-kiss-yagni)).

- **Distributed cache — NOT yet.** Here's the subtle one: at village scale, our **in-memory store *is* the cache.** A single process with a `Dictionary` serves reads at memory speed. A separate Redis-style distributed cache only earns its complexity once we have *multiple app servers* that must share state or a store too slow/big for RAM. Adding it now would be paying a distributed-systems tax (a second thing to operate, invalidate, and monitor) to solve a problem we don't have. We *keep the decorator seam* so the day we outgrow one box, the cache slots in behind the existing port — but we ship without it. This is the difference between *designing for change* (cheap, do it) and *building for change* (expensive, defer it).
- **Analytics pipeline — NO.** "Hit counts" is one integer per link. That's an atomic `+1` on a field, not a [pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) event stream feeding a warehouse. When someone asks for "clicks by country over time," *that's* when you build the pipeline — and you'll build the *right* one because you'll know the real requirements.
- **[CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) / [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing) — NO.** We *named* a read/write slice split (Lens 4), which is the lightweight spirit of CQRS, but full CQRS (separate read/write models and stores) and event sourcing (rebuild state from an event log) are enormous machinery for a system whose write model and read model are *the same three fields*. That's cannons for mosquitoes. 🦟💥
- **God-component check** — none. No class is secretly doing three jobs.

**Artifact produced:** a *confirmed* design plus an explicit **"did NOT build" ledger** (see [The trail](#-the-trail)). Restraint isn't laziness — every one of those "NO"s is a decision we can *justify from the -ilities*, which means we can *revisit* it the moment the -ilities change. That traceability is the difference between a small system and an *unfinished* one.

---

## 🧱 The design that fell out

Put the artifacts together and the whole village fits on a postcard 📮. Each box carries the lens that produced it and its catalog link.

```text
        ┌─────────────────────────────  Application  ─────────────────────────────┐
  write │  ShorteningService  ──uses──►  IShortCodeGenerator (port)                │
  ─────►│        │                              ▲                                  │
        │        └──uses──► IShortLinkRepository │ Base62CounterGenerator (Engine) │
        └─────────────────────────│─────────────┴──────────────────────────────---┘
                                   │ (same port)
   read │  RedirectService ──uses──┤
  ─────►│                          ▼
        │        CachingShortLinkRepository ──wraps──► SqlShortLinkRepository
        │              (Cache / Decorator)                  (Repository / Store)
        └───────────────────────────────────────────────────────────────────────---┘

  Domain nouns threaded through it all:  ShortLink (Entity) · ShortCode (Value Object)
```

| Box | Role name | Pattern inside | Born from |
| --- | --- | --- | --- |
| `ShortCode` | — | [Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object) | Lens 1 (language) + Lens 6 |
| `ShortLink` | — | [Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity) | Lens 1 (language) |
| `IShortCodeGenerator` → `Base62CounterGenerator` | [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine) | [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) | Lens 2 seam → Lens 6 |
| `IShortLinkRepository` → `SqlShortLinkRepository` | [Repository](../part-d-lingo-concepts/d-03-data-and-state.md#repository) / [Store](../part-d-lingo-concepts/d-03-data-and-state.md#store) | [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) | Lens 2 seam → Lens 3 port |
| `CachingShortLinkRepository` | [Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) | [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) | Lens 2 seam → Lens 6 (gated by Lens 7) |
| `ShorteningService` / `RedirectService` | application services | — | Lens 4 slices |

---

## 💻 The code

We won't write the whole app — we'll show the **three seams that carry the combination**: the value object, the code-generation Engine, and the repository/cache read path. C# leads (it shows the port/decorator composition cleanly); Rust guest-stars where it teaches something sharper.

**1️⃣ The `ShortCode` value object — validation gets exactly one home.** An invalid code becomes *unrepresentable*: if you're holding a `ShortCode`, it's already been vetted.

```csharp
// Domain floor. Immutable, self-validating. No 'new' from outside — you go through Create/Parse,
// so a ShortCode that exists is a ShortCode that's valid. (Invariants live here, nowhere else.)
public readonly record struct ShortCode
{
    private const int MaxLength = 32;
    public string Value { get; }

    private ShortCode(string value) => Value = value;

    public static ShortCode Create(string raw)
    {
        if (string.IsNullOrWhiteSpace(raw))
            throw new ArgumentException("short code cannot be empty");
        if (raw.Length > MaxLength)
            throw new ArgumentException($"short code exceeds {MaxLength} chars");
        // base62 alphabet only: keeps codes URL-safe and unambiguous.
        foreach (var c in raw)
            if (!(char.IsAsciiLetterOrDigit(c)))
                throw new ArgumentException($"illegal char '{c}' in short code");
        return new ShortCode(raw);
    }

    public override string ToString() => Value;
}
```

**2️⃣ The code-generation seam — a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) staffed as an [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine).** The port lives in the domain; the algorithm lives in infra. The optional `hint` folds *custom aliases* into the same seam — no second strategy needed.

```csharp
// Domain port: "give me the next code; honor a caller's hint if they passed one."
public interface IShortCodeGenerator
{
    ShortCode Generate(string? hint = null);
}

// Infra adapter: base62 of a monotonically increasing counter.
// Chosen over hashing because a counter guarantees uniqueness with zero collision handling —
// simplicity (-ility #2) wins where the two tie on read performance.
public sealed class Base62CounterGenerator : IShortCodeGenerator
{
    private const string Alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    private long _counter;

    public Base62CounterGenerator(long seed = 100_000) => _counter = seed; // start short but not '0'

    public ShortCode Generate(string? hint = null)
    {
        // Custom alias = caller supplied the value. Same seam, no AliasStrategy needed.
        if (!string.IsNullOrWhiteSpace(hint))
            return ShortCode.Create(hint);

        var n = Interlocked.Increment(ref _counter);
        return ShortCode.Create(ToBase62(n));
    }

    private static string ToBase62(long n)
    {
        // REJECTED ALTERNATIVE: hash the long URL (e.g. first 7 chars of SHA-256).
        // It's stateless and shards nicely — but two different URLs can collide, so you'd
        // need collision detection + retry, which is *more* moving parts. We don't need
        // that complexity at this scale, so the counter wins. (See Lens 6.)
        var chars = new Stack<char>();
        do { chars.Push(Alphabet[(int)(n % 62)]); n /= 62; } while (n > 0);
        return new string(chars.ToArray());
    }
}
```

The same base62 core in **Rust**, where an iterator and a slice make the encoding crisp — and the `trait` shows the identical port/adapter shape in a second language:

```rust
const ALPHABET: &[u8; 62] = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

/// Domain port — same promise as the C# interface: emit the next code, honoring a hint.
pub trait ShortCodeGenerator {
    fn generate(&self, hint: Option<&str>) -> Result<ShortCode, CodeError>;
}

/// Encode a positive integer as base62. Pushes least-significant digit first, then reverses.
fn to_base62(mut n: u64) -> String {
    if n == 0 {
        return "0".to_string();
    }
    let mut buf = Vec::new();
    while n > 0 {
        buf.push(ALPHABET[(n % 62) as usize]);
        n /= 62;
    }
    buf.reverse();
    // Safe: every byte came from ALPHABET, which is valid ASCII/UTF-8.
    String::from_utf8(buf).expect("base62 alphabet is valid UTF-8")
}
```

**3️⃣ The read path — a [Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository) port with a [Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) [Decorator](../part-c-design-patterns/c-02-structural.md#decorator) stacked in front.** This is where -ility #1 lives. The magic: the cache implements the *same port*, so the use case can't tell the difference.

```csharp
public sealed record ShortLink(ShortCode Code, string LongUrl, DateTimeOffset? ExpiresAt)
{
    public long Hits { get; private set; }
    public void RecordHit() => Hits++;             // "analytics" = one atomic-ish increment. That's it.
    public bool IsExpired(DateTimeOffset now) => ExpiresAt is { } e && now >= e;
}

// Domain port. The read use case depends on THIS, never on a concrete store or cache.
public interface IShortLinkRepository
{
    Task<ShortLink?> FindAsync(ShortCode code);
    Task SaveAsync(ShortLink link);
}

// The Cache, as a Decorator: it IS-A repository that wraps another repository.
// Composition over inheritance — we stack behaviors, we don't subclass the store.
public sealed class CachingShortLinkRepository : IShortLinkRepository
{
    private readonly IShortLinkRepository _inner;               // the real store
    private readonly ConcurrentDictionary<string, ShortLink> _hot = new();

    public CachingShortLinkRepository(IShortLinkRepository inner) => _inner = inner;

    public async Task<ShortLink?> FindAsync(ShortCode code)
    {
        if (_hot.TryGetValue(code.Value, out var cached))
            return cached;                                      // hot path: never touches the store
        var link = await _inner.FindAsync(code);
        if (link is not null)
            _hot[code.Value] = link;
        return link;
    }

    public async Task SaveAsync(ShortLink link)
    {
        await _inner.SaveAsync(link);
        _hot[link.Code.Value] = link;                          // write-through keeps hot reads correct
    }
}
```

And the read use case — notice it mentions **no cache at all**. It just holds a port. The cache is a [composition-root](../part-c-design-patterns/c-01-creational.md#dependency-injection) detail:

```csharp
public sealed class RedirectService
{
    private readonly IShortLinkRepository _links;   // might be Sql, might be Caching→Sql — it can't tell
    public RedirectService(IShortLinkRepository links) => _links = links;

    public async Task<string?> ResolveAsync(ShortCode code, DateTimeOffset now)
    {
        var link = await _links.FindAsync(code);
        if (link is null || link.IsExpired(now))
            return null;                            // 404 — unknown or expired
        link.RecordHit();
        return link.LongUrl;                        // hand the caller the destination
    }
}

// Composition root — the ONLY place that knows the concrete wiring. Add/remove the cache HERE,
// and nothing downstream changes. This one line is the entire "do we cache?" decision.
IShortLinkRepository repo =
    new CachingShortLinkRepository(new SqlShortLinkRepository(connectionString));
var redirect = new RedirectService(repo);
```

> 🪄 Read that last block again: swapping `new CachingShortLinkRepository(new SqlShortLinkRepository(...))` for plain `new SqlShortLinkRepository(...)` **adds or removes the entire cache** — one line, at the edge of the system, because Lens 2 gave us the seam and Lens 6 filled it with a Decorator. *That's* the trail paying off.

---

## 🧵 The trail

Here's the whole point of the lesson in one table: **every component traces back to the lens that produced it.** If you can build this table for your own system, you've run the method correctly. 🎯

| Component / Pattern | The lens / force that produced it | Why it exists |
| --- | --- | --- |
| **ShortCode** ([Value Object](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#value-object)) | Lens 1 language + Lens 6 | A code has *rules*; a value object gives those [invariants](../part-b-oo-foundations/b-04-principles-and-heuristics.md#invariants) one home. |
| **ShortLink** ([Entity](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#entity)) | Lens 1 language | The stored record with identity (its code) + mutable hits. |
| **IShortCodeGenerator** ([Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) / [Engine](../part-d-lingo-concepts/d-01-execution-and-orchestration.md#engine)) | **Lens 2** (code-gen seam) → Lens 6 | Generation algorithm varies (counter/hash/alias); a port absorbs the variation. |
| **IShortLinkRepository** ([Repository](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#repository)) | **Lens 2** (storage seam) → Lens 3 port | Storage backend varies; the domain owns the port, infra depends inward ([Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md)). |
| **CachingShortLinkRepository** ([Cache](../part-d-lingo-concepts/d-03-data-and-state.md#cache) / [Decorator](../part-c-design-patterns/c-02-structural.md#decorator)) | **Lens 2** seam, gated by **Lens 7** | -ility #1 (fast reads); wraps the store transparently via the same port. |
| **Shortening / Redirect services** | Lens 4 (read/write slices) | Isolate the hot read path from the cold write path. |

### 🚫 What we deliberately did NOT build (yet)

This ledger is as important as the design — restraint is a decision, and every line is justified by the [-ilities](#-the-brief) via [Lens 7](#lens-7--forces-check-):

| Not built | Why not (yet) | What would trigger it |
| --- | --- | --- |
| **Distributed cache** (Redis-style) | At one-box scale the in-memory store *is* the cache. | Multiple app servers, or a store too big/slow for RAM. |
| **Analytics pipeline** ([pub-sub](../part-c-design-patterns/c-06-messaging-and-concurrency.md#pub-sub) → warehouse) | "Hit count" is a single integer field. | A request for click *dimensions* (country/device/time). |
| **[CQRS](../part-c-design-patterns/c-06-messaging-and-concurrency.md#cqrs) / [Event Sourcing](../part-c-design-patterns/c-06-messaging-and-concurrency.md#event-sourcing)** | Read model = write model = 3 fields. | Divergent read/write models, or an audit-log requirement. |
| **`IExpiryPolicy` strategy** | Exactly one expiry rule exists. | A *second* expiry rule (sliding window, per-tier). |

The seams we *did* build make every one of these a cheap future addition. Designing for change ≠ building for change. 🎛️

---

## 🎁 Takeaways

- 🧵 **The trail is the deliverable.** You didn't memorize "shortener = Repository + Cache." You watched each box get *born* from a lens — and that reproducible reasoning is the thing you carry to your *next* problem.
- 🎯 **Lens 2 (Axes of Change) is the workhorse.** Finding the *real* seams — code generation, storage, read acceleration — and separating them from *speculative* ones (expiry, analytics) is where most of the design value lives.
- 🧭 **Ranked -ilities are the tiebreaker.** "Fast reads > simplicity" resolved the Active-Record vs Repository call *and* justified reserving the cache seam. When two designs tie, the -ilities decide.
- ✂️ **Lens 7 restraint is a feature, not a shortcut.** The "did NOT build" ledger — no distributed cache, no analytics pipeline, no CQRS — is *design work*, because each "no" is traceable to a force and therefore revisitable. Over-engineering a village into a metropolis is the most expensive way to be wrong.
- 🔌 **Seams make change cheap.** Because storage is a port, adding the entire cache is one line at the composition root. That's what "design for change, don't build for change" buys you.

Next case turns up the heat: an [order checkout](e-02-case-order-checkout.md) has *money*, *multiple steps that can fail halfway*, and *coordination across services* — so the same seven lenses will produce a very different (and more populated) city. Same method, bigger stakes. 💳

---

[← Prev: The Method, End-to-End](e-00-the-method-end-to-end.md) · **E · Combinations → Case: URL Shortener** · [Next: Case: Order Checkout →](e-02-case-order-checkout.md)
