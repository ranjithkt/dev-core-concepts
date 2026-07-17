---
title: "Structural Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-02"
summary: "The seven GoF structural patterns — Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy — each absorbing a specific friction in how objects are shaped and wired, with a crisp untangling of the four 'wrappers' everyone confuses."
---

[← Prev: Creational Patterns](c-01-creational.md) · **C · Design Patterns → Structural Patterns** · [Next: Behavioral Patterns →](c-03-behavioral.md)

# 🧱 Structural Patterns

Creational patterns are about *making* objects; behavioral patterns (next lesson) are about *how objects talk*. **Structural patterns are about how you wire objects together** — the doorways, plug adapters, shared walls, and reception desks of the building. 🏢 They take the components you already have and arrange them so they compose cleanly, plug into interfaces they weren't born with, and don't collapse under their own weight.

In [7-Lens](../00-start-here/00-03-the-decomposition-method.md) terms, these are all **Lens 6** ("absorb the variation") — but they absorb a *specific* kind of variation: friction in **interface shape and composition**. Each one answers a different "how do I connect this?" question:

- 🔌 A foreign interface doesn't fit → **[Adapter](#adapter)**
- 🎛️ Two things must vary along independent axes → **[Bridge](#bridge)**
- 📁 A part-whole tree should be treated uniformly → **[Composite](#composite)**
- 🎁 Behavior must stack on/off at runtime → **[Decorator](#decorator)**
- 🛎️ A messy subsystem needs one simple door → **[Facade](#facade)**
- 🌲 Too many objects are eating memory → **[Flyweight](#flyweight)**
- 💳 Access to an object must be controlled → **[Proxy](#proxy)**

## 🍝 The four wrappers everyone confuses

Here's the source of 90% of structural-pattern confusion: **Adapter, Facade, Proxy, and Decorator all "wrap" another object and forward calls.** On a UML diagram they look nearly identical. The difference is *not* the structure — it's **what the wrapper does to the interface, and why.** Burn this table into your brain and the fog lifts: 🌫️➡️☀️

| Wrapper | Interface vs. the thing it wraps | Wraps how many? | Primary intent | Do you stack them? | One-liner |
| --- | --- | --- | --- | --- | --- |
| **Adapter** | **Different** — the shape the *client* expects | one | make an incompatible interface **fit** | no | "translate the plug" 🔌 |
| **Facade** | **New & simpler** | **many** (a subsystem) | **hide** subsystem complexity behind one door | no | "one front desk" 🛎️ |
| **Proxy** | **Identical** | one | **control access** (lazy / guard / remote / cache) | rarely | "same service, gate-kept" 💳 |
| **Decorator** | **Identical** | one | **add** responsibilities transparently | **yes — that's the whole point** | "same service, plus extras" 🎁 |

> 🧠 The mantra: *Adapter **changes** the interface. Facade **replaces** it with a simpler one (over many things). Proxy **keeps** it and gate-keeps. Decorator **keeps** it and augments (and re-wraps).* Same skeleton, four different jobs.

## 🧭 Which structural pattern? (the full chooser)

| The force you're feeling | Reach for | Because |
| --- | --- | --- |
| "This vendor/legacy class has the wrong shape." | [Adapter](#adapter) | translates one interface into another |
| "I keep making `RedButton`, `GreenButton`, `RedIcon`, `GreenIcon`…" (an N×M subclass explosion) | [Bridge](#bridge) | splits the two axes so they add, not multiply |
| "I have trees of things and I'm sick of `if (isLeaf)`." | [Composite](#composite) | leaf and branch share one interface; branches recurse |
| "I want optional behaviors I can mix & match at runtime." | [Decorator](#decorator) | stack behaviors by wrapping, not subclassing |
| "Calling this subsystem takes ten steps in the right order." | [Facade](#facade) | one method hides the whole dance |
| "I have *millions* of nearly-identical objects and I'm out of RAM." | [Flyweight](#flyweight) | share the immutable part, pass in the unique part |
| "I need to lazy-load / secure / remote / cache access to this object." | [Proxy](#proxy) | a same-shaped stand-in that controls access |

Now the catalog — each entry follows the course template (TL;DR → when → structure → example → related → pitfalls → exemplars → cross-refs). C# is the primary language; Rust appears for **Decorator** and **Proxy**, where it teaches the idea especially well.

---

## Adapter

**🎯 TL;DR:** The universal travel plug. 🔌 Your laptop charger (the client) speaks "two flat pins"; the European socket (the adaptee) speaks "two round pins." The **adapter** sits between them and translates — neither side changes, they just collaborate through it.

**✅ When to use / 🚫 when NOT:** Use it when you must reuse an existing or third-party class whose interface doesn't match what your code expects — especially to wrap a vendor SDK behind a port your domain owns (this is how the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) keeps infrastructure at the edge). **Avoid** it when you *own* the source and can just change its interface, or when you're tempted to smuggle business logic into the translation — an adapter should be a thin, boring translator.

**🧩 Structure:** `Client → ITarget ⇦ Adapter ─holds→ Adaptee`. The client depends only on `ITarget`; the adapter implements `ITarget` by delegating to (and translating for) the `Adaptee`.

Here's an object adapter: our app wants shipping quotes in *our* shape, but the courier SDK speaks its own dialect.

```csharp
// Our app depends only on THIS shape — a port owned by the inner layers.
public interface IShippingRates
{
    Task<Money> QuoteAsync(Parcel parcel, CancellationToken ct);
}

// The foreign SDK we must reuse. Its shape is nothing like ours, and we can't change it.
public sealed class AcmeFreightClient
{
    public Task<decimal> GetPriceCentsAsync(int grams, string fromZip, string toZip) => /* vendor call */;
}

// ADAPTER: makes Acme's interface look like OUR IShippingRates. Pure translation — no business rules.
public sealed class AcmeShippingAdapter(AcmeFreightClient acme) : IShippingRates
{
    public async Task<Money> QuoteAsync(Parcel parcel, CancellationToken ct)
    {
        var cents = await acme.GetPriceCentsAsync(parcel.Grams, parcel.Origin.Zip, parcel.Destination.Zip);
        return new Money(cents / 100m, "USD"); // translate vendor units -> our domain type
    }
}
```

**Takeaway:** the client only ever sees `IShippingRates`. Swapping Acme for a different courier is a *new adapter class* and zero changes anywhere upstream — the seam holds.

**🧬 Related:** Contrast with [Bridge](#bridge) (Bridge is designed *up front* so two hierarchies vary independently; Adapter is retrofitted *after the fact* to make existing things fit). Contrast with [Facade](#facade) (Facade invents a *new, simpler* interface over *many* objects; Adapter conforms to an *existing, expected* interface over *one*). At subsystem scale, an Adapter that exists to keep a foreign model out of your domain becomes an [Anti-Corruption Layer](c-07-resilience-and-integration.md#anti-corruption-layer). The role-name cousins are [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway) and [Adapter-role](../part-d-lingo-concepts/d-02-boundaries-and-access.md#adapter-role).

**🚨 Pitfalls & smells:** An adapter that leaks the adaptee's semantics (throws the vendor's exceptions, exposes its types) — the whole point was insulation. An adapter that accretes business logic and quietly becomes a god-translator. Two-way adapters that try to be everything to everyone.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP) · [CefGlue](https://gitlab.com/xiliumhq/chromiumembedded/cefglue) — a .NET adapter over the Chromium Embedded Framework. Authoritative reference: [Refactoring.Guru — Adapter](https://refactoring.guru/design-patterns/adapter).

**🔗 Cross-refs:** [Lens 6](../00-start-here/00-03-the-decomposition-method.md) (the canonical "external system has a foreign shape → Adapter" mapping); the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md); it stars in the checkout case [e-02](../part-e-combinations/e-02-case-order-checkout.md).

---

## Bridge

**🎯 TL;DR:** A remote control and the device it drives. 🎛️ You have a hierarchy of *remotes* (Basic, Advanced) and a hierarchy of *devices* (TV, Radio). Rather than build `BasicTvRemote`, `AdvancedTvRemote`, `BasicRadioRemote`… (an N×M explosion), the remote **holds a reference** to a device. Now the two hierarchies grow independently — you *add*, you don't *multiply*.

**✅ When to use / 🚫 when NOT:** Use it when a design has **two independent dimensions of variation** that would otherwise combine into a combinatorial subclass mess ([Lens 2](../00-start-here/00-03-the-decomposition-method.md): two axes of change). **Avoid** it when the implementation side never actually varies — then it's just indirection for its own sake, and [Lens 7](../00-start-here/00-03-the-decomposition-method.md) says collapse it.

**🧩 Structure:** an **Abstraction** hierarchy that *has-a* reference to an **Implementor** hierarchy. Both sides subclass freely; they meet only at the reference.

Watch two axes — *what kind of notification* and *how it's delivered* — refuse to multiply:

```csharp
// IMPLEMENTOR hierarchy — the "how it's delivered" axis. Varies on its own.
public interface IMessageChannel
{
    Task SendAsync(string to, string body, CancellationToken ct);
}
public sealed class EmailChannel : IMessageChannel { /* … */ }
public sealed class SmsChannel   : IMessageChannel { /* … */ }

// ABSTRACTION hierarchy — the "what kind of notification" axis. Also varies on its own.
// The bridge: it HOLDS a channel instead of inheriting from one.
public abstract class Notification(IMessageChannel channel)
{
    protected IMessageChannel Channel { get; } = channel;
    public abstract Task NotifyAsync(string to, string message, CancellationToken ct);
}

public sealed class BasicNotification(IMessageChannel channel) : Notification(channel)
{
    public override Task NotifyAsync(string to, string message, CancellationToken ct) =>
        Channel.SendAsync(to, message, ct);
}

public sealed class UrgentNotification(IMessageChannel channel) : Notification(channel)
{
    public override Task NotifyAsync(string to, string message, CancellationToken ct) =>
        Channel.SendAsync(to, $"[URGENT] {message}", ct); // decorates the payload, delegates delivery
}

// Any abstraction × any implementor. 2 + 2 classes cover the 2×2 grid of combinations.
Notification alert = new UrgentNotification(new SmsChannel());
```

**Takeaway:** adding a `PushChannel`, or a `ScheduledNotification`, is **one** new class on **one** axis — never a fresh row *and* column. That's Bridge earning its keep.

**🧬 Related:** The critical contrasts. Vs [Adapter](#adapter): Adapter makes *pre-existing, mismatched* things work together after the fact; Bridge is a *deliberate up-front* split so two hierarchies can evolve apart. Vs [Strategy](c-03-behavioral.md#strategy): they share the *exact same skeleton* (an object delegating to an interface) but differ in **intent** — Bridge is **structural** (it spans two hierarchies, is usually set once, and is about *interface vs. implementation*); Strategy is **behavioral** (one pluggable *algorithm*, often swapped at runtime). An [Abstract Factory](c-01-creational.md#abstract-factory) often assembles the right abstraction–implementor pair.

**🚨 Pitfalls & smells:** Confusing it with Adapter (the #1 mix-up). Introducing a bridge when only one side ever varies — indirection with no payoff. Letting the abstraction reach *through* the implementor and depend on its concrete details, re-coupling the axes you just split.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). Authoritative reference: [Refactoring.Guru — Bridge](https://refactoring.guru/design-patterns/bridge).

**🔗 Cross-refs:** [Lens 2 — Axes of Change](../00-start-here/00-03-the-decomposition-method.md) (Bridge is *the* answer when two axes are independent); [Strategy](c-03-behavioral.md#strategy) for the behavioral twin.

---

## Composite

**🎯 TL;DR:** A file system. 📁 A *file* and a *folder* both answer "what's your total size?" — a file returns its bytes; a folder sums its children (which may be files *or* folders, recursively). The client treats one item and a whole tree **identically**.

**✅ When to use / 🚫 when NOT:** Use it for **part-whole hierarchies** you want to manipulate uniformly — UI element trees, org charts, file systems, arithmetic/AST nodes, nested menus. **Avoid** it (or use it carefully) when leaves and composites have genuinely different operations — forcing `Add(child)` onto a leaf creates a fake, exception-throwing method.

**🧩 Structure:** a `Component` interface; `Leaf` implements it directly; `Composite` implements it *and* holds a collection of `Component` children, implementing operations by recursing over them.

```csharp
// The uniform interface — clients treat a single file and a whole tree the same way.
public interface IFileSystemNode
{
    string Name { get; }
    long SizeBytes();   // a leaf returns its own size; a composite sums its children
}

// LEAF — no children, answers for itself.
public sealed class FileNode(string name, long sizeBytes) : IFileSystemNode
{
    public string Name => name;
    public long SizeBytes() => sizeBytes;
}

// COMPOSITE — holds children (files OR folders) and recurses uniformly.
public sealed class FolderNode(string name) : IFileSystemNode
{
    private readonly List<IFileSystemNode> _children = [];
    public string Name => name;
    public FolderNode Add(IFileSystemNode child) { _children.Add(child); return this; }
    public long SizeBytes() => _children.Sum(c => c.SizeBytes()); // same call on leaf or subtree
}

var root = new FolderNode("root")
    .Add(new FileNode("readme.md", 2_048))
    .Add(new FolderNode("src").Add(new FileNode("main.rs", 8_192)));

Console.WriteLine(root.SizeBytes()); // 10_240 — the client never asks "file or folder?"
```

**Takeaway:** the recursion lives *inside* the composite, so client code calls `SizeBytes()` with no idea whether it's holding a single leaf or a ten-level tree. Add a new node type and every traversal keeps working.

**🧬 Related:** [Iterator](c-03-behavioral.md#iterator) traverses a composite without exposing its shape; [Visitor](c-03-behavioral.md#visitor) adds new operations over the tree without touching the node classes; an [Interpreter](c-03-behavioral.md#interpreter)'s abstract syntax tree *is* a Composite. It shares recursive-composition DNA with [Decorator](#decorator) — a Decorator is essentially a Composite with exactly one child that adds behavior.

**🚨 Pitfalls & smells:** The **transparency-vs-safety** tension: put `Add`/`Remove` on the `Component` interface and leaves inherit meaningless methods (transparent but unsafe); put them only on `Composite` and clients must type-check (safe but less uniform). Choose deliberately. Also: unbounded-depth recursion blowing the stack on pathological trees.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). Authoritative reference: [Refactoring.Guru — Composite](https://refactoring.guru/design-patterns/composite).

**🔗 Cross-refs:** [Lens 6](../00-start-here/00-03-the-decomposition-method.md); pairs constantly with [Iterator](c-03-behavioral.md#iterator) and [Visitor](c-03-behavioral.md#visitor).

---

## Decorator

**🎯 TL;DR:** Getting dressed. 🎁 Start with *you* (the base object); add a shirt (one behavior), then a jacket (another), then a scarf. Each layer adds one thing and keeps the same silhouette — so you can add another layer on top. It's **composition-based behavior stacking**: the flexible alternative to a subclass for every combination.

**✅ When to use / 🚫 when NOT:** Use it to **add or remove responsibilities at runtime, in combinations**, without a subclass explosion (N optional behaviors → N decorators, not 2ᴺ subclasses). **Avoid** deep opaque stacks where nobody can tell what's active or in what order — wrapping is invisible at the call site.

**🧩 Structure:** a `Component` interface; a concrete component; **decorators that implement the same `Component`** and hold a reference to another `Component`, forwarding calls while adding their bit. Because a decorator *is* a `Component`, it can wrap another decorator — that's what makes them stack.

Rust makes the "same shape, wrap again" mechanic vivid, via a trait plus wrapping structs holding trait objects:

```rust
// The shared shape. A decorator implements the SAME trait it wraps — that's what lets it re-wrap.
pub trait DataSink {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<()>;
}

// The concrete component at the bottom of the stack.
pub struct FileSink { file: std::fs::File }
impl DataSink for FileSink {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<()> {
        use std::io::Write;
        self.file.write_all(bytes)
    }
}

// DECORATOR: holds another sink, adds ONE responsibility (compression), forwards the rest.
pub struct Compressing { inner: Box<dyn DataSink> }
impl DataSink for Compressing {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<()> {
        let packed = compress(bytes);   // the added behavior
        self.inner.write(&packed)       // delegate to whatever it wraps
    }
}

// An independent decorator — encryption. Same shape, so it stacks on top of Compressing.
pub struct Encrypting { inner: Box<dyn DataSink>, key: Key }
impl DataSink for Encrypting {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<()> {
        let sealed = encrypt(bytes, &self.key);
        self.inner.write(&sealed)
    }
}

// Compose behaviors at runtime by nesting — encrypt, THEN compress, THEN hit the file.
let mut sink: Box<dyn DataSink> =
    Box::new(Encrypting { inner: Box::new(Compressing { inner: Box::new(file_sink) }), key });
sink.write(b"quarterly-report")?;
```

**Takeaway:** three orthogonal behaviors composed at runtime, and you never wrote an `EncryptedCompressedFileSink` class. Dropping a layer or swapping the order is a one-line change. This is [composition over inheritance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance) in its purest, most literal form.

**🧬 Related:** The subtle one — vs [Proxy](#proxy): *both* are same-interface wrappers, but a Decorator **adds behavior** and is built to stack, while a Proxy **controls access** and typically stands alone. A [Chain of Responsibility](c-03-behavioral.md#chain-of-responsibility) is a close relative when the "wrapping" forms a request pipeline; the role-name incarnations are [Middleware](../part-d-lingo-concepts/d-04-transformation-and-flow.md#middleware) and [Interceptor](../part-d-lingo-concepts/d-04-transformation-and-flow.md#interceptor).

**🚨 Pitfalls & smells:** Wrapper stacks so deep the behavior and its *ordering* become impossible to reason about (compress-then-encrypt ≠ encrypt-then-compress!). Decorators that peek at or depend on *which* concrete component they wrap, breaking the transparency.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). In the wild, .NET's `System.IO.Stream` family is textbook Decorator — `GZipStream`, `CryptoStream`, and `BufferedStream` each wrap a `Stream` and add one concern; ASP.NET Core middleware stacks the same way. Authoritative reference: [Refactoring.Guru — Decorator](https://refactoring.guru/design-patterns/decorator).

**🔗 Cross-refs:** [Lens 6](../00-start-here/00-03-the-decomposition-method.md); [Composition over Inheritance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance) (the principle Decorator embodies).

---

## Facade

**🎯 TL;DR:** A hotel concierge. 🛎️ Behind the desk: the kitchen, housekeeping, valet, and billing subsystems, each with its own fiddly rules. You just say "check me in" — one call to one friendly interface — and the concierge orchestrates the mess for you.

**✅ When to use / 🚫 when NOT:** Use it to give clients a **simple, stable entry point** over a complex subsystem, and to *reduce coupling* to that subsystem's internals ([Lens 7](../00-start-here/00-03-the-decomposition-method.md): lower coupling). **Avoid** letting the facade swell into a god-class that does everything, or leak subsystem types through its signatures (then it's not simplifying anything).

**🧩 Structure:** one Facade class that holds/coordinates several subsystem objects and exposes a few high-level methods; the subsystem stays usable directly for the rare power-user, but most clients only touch the facade.

```csharp
// A tangle of subsystem parts, each with its own fiddly API — kept internal.
internal sealed class Demuxer { public Streams Split(byte[] file) => /* … */; }
internal sealed class Decoder { public Frames Decode(VideoStream s) => /* … */; }
internal sealed class Scaler  { public Frames To1080p(Frames f) => /* … */; }
internal sealed class Encoder { public VideoStream Encode(Frames f, Codec c) => /* … */; }
internal sealed class Muxer   { public byte[] Combine(VideoStream v, AudioStream a) => /* … */; }

// FACADE: one small, stable method hides the whole pipeline AND its correct ordering.
public sealed class VideoTranscoder
{
    private readonly Demuxer _demux = new();
    private readonly Decoder _decode = new();
    private readonly Scaler _scale = new();
    private readonly Encoder _encode = new();
    private readonly Muxer _mux = new();

    public byte[] ToMp4_1080p(byte[] source)
    {
        var streams = _demux.Split(source);
        var frames  = _scale.To1080p(_decode.Decode(streams.Video));
        var video   = _encode.Encode(frames, Codec.H264);
        return _mux.Combine(video, streams.Audio); // client never sees a single subsystem type
    }
}
```

**Takeaway:** callers write `new VideoTranscoder().ToMp4_1080p(bytes)` and never learn that five subsystems exist, let alone the order they must run in. The subsystem types stay `internal` — the facade is the only public door.

**🧬 Related:** Vs [Adapter](#adapter): a Facade defines a **new, simpler** interface over **many** objects to *reduce complexity*; an Adapter conforms to an **existing, expected** interface over **one** object to *fix compatibility*. Vs [Mediator](c-03-behavioral.md#mediator): a Mediator handles *bidirectional* coordination *between* peer objects; a Facade is a *one-way* simplifying front. Its role-name form is the [Facade-service](../part-d-lingo-concepts/d-02-boundaries-and-access.md#facade-service) (and, at a system border, a [Gateway](../part-d-lingo-concepts/d-02-boundaries-and-access.md#gateway)); a defensive facade over a foreign model is an [Anti-Corruption Layer](c-07-resilience-and-integration.md#anti-corruption-layer).

**🚨 Pitfalls & smells:** The "god-facade" that grows a method per use case until it *is* the application. Leaking subsystem types through its parameters/returns, which re-couples clients to the internals you meant to hide.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). Authoritative reference: [Refactoring.Guru — Facade](https://refactoring.guru/design-patterns/facade).

**🔗 Cross-refs:** [Lens 7 — Forces Check](../00-start-here/00-03-the-decomposition-method.md) (coupling reduction); the boundary role-names in [d-02](../part-d-lingo-concepts/d-02-boundaries-and-access.md#facade-service).

---

## Flyweight

**🎯 TL;DR:** A forest of 10,000 trees 🌲 rendered from just three shared meshes/textures. The heavy, identical data (the *intrinsic* state — mesh, bark texture) is shared across every tree; the tiny per-tree data (the *extrinsic* state — position, scale) is passed in when drawing. You fit a forest in the RAM of a shrub.

**✅ When to use / 🚫 when NOT:** Use it when you have a **vast number of similar objects** and **memory is the binding constraint** — glyphs in a document, tiles in a map, particles, tree instances. **Avoid** it prematurely (it adds real indirection and a factory), and never store *extrinsic* state inside the flyweight (that defeats the sharing).

**🧩 Structure:** a **Flyweight** holds only **intrinsic** (shared, immutable) state; a **factory** caches and hands back shared instances; the client keeps the **extrinsic** state and passes it in per operation.

```csharp
// INTRINSIC state — shared and immutable. Thousands of trees reuse ONE of these.
public sealed record TreeKind(string Species, Mesh Mesh, Texture Bark);

// A factory hands back a cached shared instance instead of allocating duplicates.
public sealed class TreeKindFactory
{
    private readonly Dictionary<string, TreeKind> _cache = new();
    public TreeKind Get(string species, Func<TreeKind> create) =>
        _cache.TryGetValue(species, out var kind) ? kind : _cache[species] = create();
}

// EXTRINSIC state — unique per tree, passed in at draw time, NOT stored in the flyweight.
public readonly record struct TreePlacement(int X, int Y, float Scale);

public sealed class Forest(TreeKindFactory kinds)
{
    private readonly List<(TreeKind Kind, TreePlacement Where)> _trees = [];

    public void Plant(string species, TreePlacement at, Func<TreeKind> create) =>
        _trees.Add((kinds.Get(species, create), at)); // 10k entries, a handful of TreeKind objects

    public void Render(Canvas canvas)
    {
        foreach (var (kind, where) in _trees)
            canvas.Draw(kind.Mesh, kind.Bark, where); // shared mesh/texture + per-tree placement
    }
}
```

**Takeaway:** ten thousand trees, but only as many `TreeKind` objects as there are species. The heavy mesh/texture data is shared; per-tree cost collapses to a position and a scale.

**🧬 Related:** Contrast with [Object Pool](c-01-creational.md#object-pool): a pool reuses interchangeable *whole* objects, lending each out *exclusively* then reclaiming it; a Flyweight *shares* immutable state *concurrently* across many holders. Immutability is what makes that sharing safe — see [Value Object](c-04-ddd-tactical-patterns.md#value-object). [Prototype](c-01-creational.md#prototype) is the cousin when you clone rather than share.

**🚨 Pitfalls & smells:** Applying it before memory is actually a problem (complexity with no payoff). Storing extrinsic state inside the flyweight (now it can't be shared). Sharing *mutable* flyweights — one client's write corrupts everyone.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP). Authoritative reference: [Refactoring.Guru — Flyweight](https://refactoring.guru/design-patterns/flyweight).

**🔗 Cross-refs:** [Lens 6](../00-start-here/00-03-the-decomposition-method.md); [Object Pool](c-01-creational.md#object-pool) for the "reuse whole objects" alternative.

---

## Proxy

**🎯 TL;DR:** A debit card is a proxy for the cash in your account. 💳 Same "pay for things" interface as cash, but it gate-keeps (checks your balance and PIN), works remotely, and only moves real money when needed. A **proxy** wears the *exact interface* of the real subject and stands in front of it to **control access**.

**✅ When to use / 🚫 when NOT:** Use it to control access to an object — **Virtual** (defer expensive creation until first use), **Protection** (check permissions), **Remote** (stand in for an object living elsewhere), or **Caching** (memoize results). **Avoid** it when the "control" grows into genuine business logic — a proxy that decides *business* outcomes isn't a proxy anymore.

| Variant | Controls access by… | Classic use |
| --- | --- | --- |
| **Virtual** | deferring creation | lazy-load a heavy object |
| **Protection** | checking permission | redact/deny for unauthorized callers |
| **Remote** | crossing a boundary | local stand-in for a remote service |
| **Caching** | memoizing | skip repeat work |

**🧩 Structure:** the proxy implements the **same interface** as the real subject and holds (or lazily creates, or remotely reaches) it, interposing on each call. The client can't tell the difference.

Rust shows two flavors cleanly. First a **Virtual** proxy — `Deref` gives transparent access while deferring the expensive build (use `Deref` *only* because this genuinely models a smart-pointer-to-`T`):

```rust
use std::cell::OnceCell;
use std::ops::Deref;

// A heavyweight resource we don't want to build until it's first touched.
pub struct HeavyModel { /* large weights … */ }
impl HeavyModel { fn load() -> Self { /* expensive … */ HeavyModel {} } }

// VIRTUAL proxy: behaves like &HeavyModel via Deref, but construction is deferred to first use.
pub struct LazyModel { cell: OnceCell<HeavyModel> }
impl LazyModel {
    pub fn new() -> Self { Self { cell: OnceCell::new() } }
}
impl Deref for LazyModel {
    type Target = HeavyModel;
    fn deref(&self) -> &HeavyModel { self.cell.get_or_init(HeavyModel::load) } // built on first touch
}
```

And a **Protection** proxy — same trait as the real document, but it gate-checks before delegating:

```rust
// The real subject and the interface both it and its proxy expose.
pub trait Document { fn contents(&self) -> &str; }

pub struct RealDocument { text: String }
impl Document for RealDocument { fn contents(&self) -> &str { &self.text } }

// PROTECTION proxy: SAME trait, gate-checks first. The client can't tell them apart.
pub struct GuardedDocument { inner: RealDocument, role: Role }
impl Document for GuardedDocument {
    fn contents(&self) -> &str {
        match self.role {
            Role::Owner | Role::Reader => self.inner.contents(), // allowed: delegate
            _ => "[redacted]",                                   // denied: control, don't augment
        }
    }
}
```

**Takeaway:** both proxies wear the *exact* interface of the thing they front, so callers are none the wiser. The virtual proxy decides *when* the real object exists; the protection proxy decides *whether* you may use it. That "control access" intent is precisely what separates Proxy from [Decorator](#decorator) — a Decorator would *add* to `contents()`, never *gate* it.

**🧬 Related:** Vs [Decorator](#decorator): same-interface wrappers, opposite intent (control access vs. add behavior). Vs [Adapter](#adapter): a Proxy keeps the *same* interface; an Adapter *changes* it. Out-of-process proxies are the [Ambassador](c-07-resilience-and-integration.md#ambassador) and [Sidecar](c-07-resilience-and-integration.md#sidecar); a virtual proxy over persistence is [Lazy Load](c-05-enterprise-patterns.md#lazy-load); the role-name form is [Proxy](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy) (with [Broker](../part-d-lingo-concepts/d-02-boundaries-and-access.md#broker) for the remote flavor).

**🚨 Pitfalls & smells:** A remote proxy that *looks* local but hides network latency and failure — callers write code that assumes it's free. A proxy that accretes logic it shouldn't own. Protection proxies that fail *open* (default-allow) instead of *closed*.

**🌍 Real-world exemplars:** [iluwatar/java-design-patterns](https://github.com/iluwatar/java-design-patterns) · [DesignPatternsPHP](https://github.com/DesignPatternsPHP/DesignPatternsPHP) · [envoyproxy/envoy](https://github.com/envoyproxy/envoy) — a production service/edge proxy. In .NET, EF Core's lazy-loading proxies and `DispatchProxy` are everyday examples. Authoritative reference: [Refactoring.Guru — Proxy](https://refactoring.guru/design-patterns/proxy).

**🔗 Cross-refs:** [Lens 6](../00-start-here/00-03-the-decomposition-method.md); [Lazy Load](c-05-enterprise-patterns.md#lazy-load) (virtual proxy over persistence); the boundary role-names in [d-02](../part-d-lingo-concepts/d-02-boundaries-and-access.md#proxy).

---

## 🎁 Takeaways

- **Structural patterns wire objects together** — they absorb friction in *interface shape and composition*, the Lens-6 variation that isn't about algorithms.
- **The four wrappers, untangled:** Adapter **changes** the interface; Facade **replaces** it with a simpler one over *many* things; Proxy **keeps** it and *gate-keeps*; Decorator **keeps** it and *adds* (and stacks). Same skeleton, four jobs.
- **Bridge ≠ Adapter, Bridge ≠ Strategy:** Bridge is a *designed-up-front* split of two independent axes (structural, avoids N×M); Adapter is a *retrofit*; Strategy shares Bridge's shape but is *behavioral* (a swappable algorithm).
- **Composite** makes leaves and trees uniform (recursion hidden inside); **Decorator** is a one-child Composite that adds behavior — literal [composition over inheritance](../part-b-oo-foundations/b-04-principles-and-heuristics.md#composition-over-inheritance).
- **Flyweight** splits intrinsic (shared, immutable) from extrinsic (passed-in) state to survive massive object counts; it *shares*, where an Object Pool *lends*.
- As always: start from the **force** ([Lens 6](../00-start-here/00-03-the-decomposition-method.md)), then pick the pattern — never the reverse. A wrapper with no force behind it is just a layer of fog.

Next up: the **behavioral** patterns — how objects *talk*, delegate, and decide who does what. 🗣️

---

[← Prev: Creational Patterns](c-01-creational.md) · **C · Design Patterns → Structural Patterns** · [Next: Behavioral Patterns →](c-03-behavioral.md)
