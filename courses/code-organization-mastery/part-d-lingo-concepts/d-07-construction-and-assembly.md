---
title: "Construction & Assembly"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-07"
summary: "Role names for components that bring things into existence and wire them together — the city's construction crew."
---

[← Prev: Events & Reactive](d-06-events-and-reactive.md) · **D · Lingo Concepts → Construction & Assembly** · [Next: Parsing, Encoding & Formatting →](d-08-parsing-encoding-and-formatting.md)

# 🏗️ Construction & Assembly

If Part D is a city, this cluster is the **construction crew**: the roles that bring things *into existence* and wire them together before anyone can use them. A Factory pours the concrete, a Builder raises the frame floor-by-floor, an Injector runs the wiring through the walls, a Loader trucks in the furniture. They share one promise: **hand back something ready-to-use, then get off the site.** The city-wide smell to watch for is the construction role that never leaves and quietly starts *operating* the building it built.

**Telling the near-synonyms apart:**

- **Builder vs Factory:** a Builder assembles *one* complex object step-by-step; a Factory hides *which* concrete class gets created. Both are patterns first, homed in [c-01](../part-c-design-patterns/c-01-creational.md).
- **Injector vs Composer/Assembler:** an Injector *resolves & supplies* a dependency graph; the [Composer](d-05-lifecycle-and-supervision.md#bootstrapper-composer) / [Assembler](d-05-lifecycle-and-supervision.md#assembler) is *where* you compose that graph (the composition root — homed in d-05).
- **Loader vs Provisioner:** a Loader brings a *resource* into memory; a Provisioner stands up *infrastructure*.
- **Provider** — a pluggable capability behind a contract — is construction-adjacent but lives at [d-02](d-02-boundaries-and-access.md#provider), not here.

## Builder

🎯 **Assemble a complex object step by step.** Reach for it when a constructor would need a dozen args or many optional combos. **DNA:** the Builder pattern itself, wearing its role hat. *Looks like:* `Command::new("git").arg("log")`, Java `StringBuilder`. **Keep it honest:** a Builder returns a finished product — if it also *executes* (runs the command, opens the socket) it's really a Runner. **See:** [Builder → c-01](../part-c-design-patterns/c-01-creational.md#builder).

## Factory

🎯 **Create objects without exposing their construction.** Reach for it when callers should ask for *what* they want, not *how* it's built. **DNA:** [Factory Method](../part-c-design-patterns/c-01-creational.md#factory-method) + [Abstract Factory](../part-c-design-patterns/c-01-creational.md#abstract-factory). *Looks like:* Spring `BeanFactory`, `create*()`. **Keep it honest:** a Factory *returns* instances; once it caches, pools, or owns lifetimes it's drifting into Registry/Pool territory. **See:** [Factory → c-01](../part-c-design-patterns/c-01-creational.md#factory-method).

## Configurator

🎯 **Apply configuration and options to a component.** The role that takes a raw component and dials in its settings before use. **DNA:** Strategy + Builder. *Looks like:* ASP.NET `IConfigureOptions<T>`, Symfony configurators. **Keep it honest:** it *sets up*, it doesn't *run* — a Configurator that also starts the thing has become a Bootstrapper.

## Initializer

🎯 **Run the one-time setup that makes a thing ready.** The "before first use" step: allocate, warm caches, open handles. **DNA:** Template Method. *Looks like:* a Java `static {}` block, Kubernetes `initContainers`. **Keep it honest:** initialization runs *once* and idempotently — if it's doing per-request work it's a Handler, not an Initializer.

## Loader

🎯 **Read a resource and construct it in memory.** The bridge from bytes-on-disk (or the wire) to a live object — usually *lazily*, and cached after first use. **DNA:** Factory + Strategy (per source/format). *Looks like:* Java `ClassLoader`, webpack loaders. **Keep it honest:** a Loader *materializes*; if it starts applying business rules or transforming shapes, that work belongs to a Parser/Validator.

```rust
// A Loader reads a resource and builds it in memory — lazily, once.
struct AssetLoader {
    cache: HashMap<String, Arc<Texture>>,
}

impl AssetLoader {
    // On-demand: construct on first ask, then serve the cached copy.
    fn load(&mut self, path: &str) -> Arc<Texture> {
        if let Some(tex) = self.cache.get(path) {
            return Arc::clone(tex); // already resident — no re-read
        }
        let bytes = std::fs::read(path).expect("read asset");
        let tex = Arc::new(Texture::decode(&bytes)); // the Factory step
        self.cache.insert(path.to_owned(), Arc::clone(&tex));
        tex
    }
}
```

## Injector

🎯 **Supply a dependency graph's collaborators into it.** So no class `new`s up its own dependencies: you declare bindings, the Injector resolves and wires them. **DNA:** [Dependency Injection](../part-c-design-patterns/c-01-creational.md#dependency-injection) (and mind [DI vs Dependency Inversion](../part-b-oo-foundations/b-08-laws-and-principles-catalog.md#dependency-injection-vs-dependency-inversion)). *Looks like:* Guice `Injector`, Dagger, .NET `IServiceProvider`. **Keep it honest:** an Injector wires the graph at startup — if code reaches into it mid-flow to *fetch* services, that's the Service-Locator anti-pattern.

```csharp
// An Injector owns the object graph: you declare bindings, and it
// constructs & supplies dependencies so no class 'new's its own.
var services = new ServiceCollection();
services.AddSingleton<IClock, SystemClock>();   // bind contract -> impl
services.AddScoped<IOrderRepo, SqlOrderRepo>();
services.AddTransient<OrderService>();          // needs IClock + IOrderRepo

var injector = services.BuildServiceProvider();
var orders = injector.GetRequiredService<OrderService>();
// The injector saw OrderService's ctor deps and wired them in for you.
```

## Binder

🎯 **Connect a name, route, or value to a target.** The one-hop link from a key to the thing it should resolve to. **DNA:** Strategy. *Looks like:* Guice `bind()`, an ASP.NET model binder. **Keep it honest:** a Binder *records* the mapping; resolving and constructing the target is the Injector's job, not the Binder's.

## Linker

🎯 **Resolve cross-unit references into one image.** Stitches separately-compiled pieces into a single runnable whole by fixing up symbols. **DNA:** build-time resolver. *Looks like:* `ld`, LLVM `lld`, the dynamic linker. **Keep it honest:** a Linker resolves *symbols* — it doesn't execute them; running the image is the loader/runtime's job.

## Provisioner

🎯 **Create and configure infrastructure or resources.** Stands up the machines, buckets, and networks your app assumes already exist. **DNA:** Builder + Command. *Looks like:* Terraform provisioners, Vagrant. **Keep it honest:** a Provisioner brings resources *into being*; ongoing health and lifecycle belong to a Supervisor ([d-05](d-05-lifecycle-and-supervision.md)).

## Generator

🎯 **Emit artifacts or values on demand.** Produces a stream of outputs — code, IDs, sequence values — from a spec or seed. **DNA:** Factory + Iterator. *Looks like:* OpenAPI Generator, UUID/ID generators. **Keep it honest:** a Generator *produces*; if it also persists or dispatches what it makes, split that responsibility out.

## Seeder

🎯 **Populate a store with initial data.** Fills a fresh database with the baseline rows the app needs to run. **DNA:** Command. *Looks like:* Laravel / Rails DB seeders. **Keep it honest:** seeding is an idempotent *setup* action (dev/first-boot) — it isn't your migration tool and isn't runtime writes.

## Spawner

🎯 **Create and launch processes, actors, or entities.** Births a new *running* unit, not just a plain object. **DNA:** Factory + [Actor](../part-c-design-patterns/c-06-messaging-and-concurrency.md#actor). *Looks like:* Erlang `spawn`, game-engine object spawners. **Keep it honest:** a Spawner starts the unit and hands back a handle — managing its whole lifecycle is a Supervisor's job.

## Installer

🎯 **Place and register software or components.** Puts artifacts where they belong and tells the system they now exist. **DNA:** Command + Template Method. *Looks like:* npm / apt, WiX / MSI installers. **Keep it honest:** install is a one-time placement + registration step; *running* the installed thing is someone else's job.

## Fabricator

🎯 **Build objects or test fixtures from a blueprint.** Reach for it when you need many similar instances from a template — especially test data. **DNA:** Builder + [Prototype](../part-c-design-patterns/c-01-creational.md#prototype). *Looks like:* the Ruby `fabrication` gem. **Keep it honest:** a Fabricator makes fully-formed instances from a blueprint — it isn't a Factory's contract-hiding indirection, just convenient construction.

## Populator

🎯 **Fill an *existing* object's fields from a source.** Copies values *into* an object you already hold, rather than creating a new one. **DNA:** Mapper-style copy. *Looks like:* Spring `BeanUtils`, test-data populators. **Keep it honest:** it mutates a target in place — if it's reshaping A→B it's really a [Mapper](d-04-transformation-and-flow.md), and if it's newing objects it's a Builder/Fabricator.

## 🎁 Takeaways

- **Every construction role shares one promise: hand back something ready-to-use, then leave.** The recurring smell is the builder that never leaves and starts *operating* what it built.
- **Know the altitude.** Builder / Factory / Fabricator make *objects*; Loader / Seeder bring in *data & resources*; Provisioner / Installer stand up *infrastructure*; Injector / Binder wire the *graph*.
- **Builder & Factory are Part-C patterns first** — here they wear role hats; the machinery lives in [c-01](../part-c-design-patterns/c-01-creational.md).
- **Composer/Assembler ([d-05](d-05-lifecycle-and-supervision.md#bootstrapper-composer)) and Provider ([d-02](d-02-boundaries-and-access.md#provider)) are construction-adjacent but homed elsewhere** — reach across, don't duplicate.

[← Prev: Events & Reactive](d-06-events-and-reactive.md) · **D · Lingo Concepts → Construction & Assembly** · [Next: Parsing, Encoding & Formatting →](d-08-parsing-encoding-and-formatting.md)
