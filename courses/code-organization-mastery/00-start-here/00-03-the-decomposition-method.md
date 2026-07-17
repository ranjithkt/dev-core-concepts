---
title: "The Decomposition Method: The 7-Lens Method"
course: "Code Organization Mastery"
part: "00 · Start Here"
lesson: "00-03"
summary: "A repeatable loop of seven questions that turns a requirement into layers, components, patterns, and role names — and the reasoning behind each choice."
---

[← Prev: The Big-Picture Map](00-02-the-big-picture-map.md) · **00 · Start Here → The Decomposition Method** · [Next: Master Index & Glossary →](00-04-master-index-and-glossary.md)

# 🔬 The 7-Lens Method

This is the engine room of the whole course. 🚂 In [00-02](00-02-the-big-picture-map.md) you learned the four *questions* (floor, district, tactic, job title). Here you learn the **procedure** that asks them in the right order and produces a design you can *defend*.

It's called **The 7-Lens Method** because you look at the same requirement through seven lenses, one after another. Each lens is a **question you ask**. Don't memorize a clever acronym — memorize the **questions**, because the questions *are* the skill. 🎯

> 🧠 **The core mantra of the whole method:** *Things that change together stay together; things that change for different reasons get separated.* Almost every good decision below is a corollary of that one sentence.

## 🔁 It's a loop, not a checklist

You don't run the lenses once and walk away. Lenses 3–6 feed each other, and Lens 7 sends you back to iterate. Picture it:

```text
        ┌─────────────────────────────────────────────────────────┐
        │                                                           │
        ▼                                                           │
  1. Capabilities &     2. Axes of        3. Layers                 │
     Language     ───▶     Change    ───▶   (abstraction) ──▶ 4. Slices
   (verbs, nouns,       (what varies       (dependency          (capabilities)
    -ilities)           independently?)     rule)                   │
                                                                    ▼
                                                            5. Responsibilities
                                                               & Role Names
                                                                    │
                                                                    ▼
                                                            6. Patterns
                                                          (absorb the variation)
                                                                    │
                                                                    ▼
                                                            7. Forces Check ──┐
                                                          (cohesion, coupling, │ iterate
                                                           -ilities, YAGNI)    │ lenses 2–6
                                                                    └──────────┘
```

Run it top to bottom, then let Lens 7 kick you back up. Two or three laps and the design *settles*. Let's walk each lens. For every one: **the question · why it matters · how (techniques) · a micro-example · the failure mode when you skip it.**

---

## 1️⃣ Lens 1 — Capabilities & Language

**The question:** *What must the system be able to **do**, in what **words**, and how well?*

**Why it matters:** You can't structure what you can't name. This lens converts a fuzzy requirement into raw material: **verbs** (candidate behaviors/use cases), **nouns** (candidate types), the **ubiquitous language** (the shared vocabulary you'll use in code *and* conversations), and the **quality attributes** — the *-ilities* (performance, scalability, testability, security, evolvability, observability…). The -ilities matter because **they drive structure as much as features do**. "Must swap the pricing rules without redeploying" is not a feature — but it will shape your whole design.

**How (techniques):**

- Underline every **verb** in the requirement → candidate capabilities/use-cases. Underline every **noun** → candidate domain types.
- Write the **ubiquitous language** as a mini-glossary. If the business says "basket," don't name it `Cart`. Match their words.
- List the **-ilities** explicitly and rank them. "Which two matter most *here*?" (You can't max all of them.)

**Micro-example:** *"Users can export a monthly report as CSV or PDF."* → verbs: *export*; nouns: *report, month, format*; language: "export," "format" (not "serializer" — that's our word, not theirs); -ilities: **evolvability** (new formats later) and **testability** (finance will want to verify totals) rank top.

**Failure mode when skipped:** You invent a vocabulary that doesn't match the business, so every conversation needs translation, and you optimize for -ilities nobody asked for (a distributed cache for 40 users 🙃). *We go deep on turning language into types in [Part B](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md).*

---

## 2️⃣ Lens 2 — Axes of Change

**The question:** *What varies **independently** — now, or plausibly later?*

**Why it matters:** This is the single highest-leverage lens. **Every independent axis of change is a candidate seam** — a place to put a boundary so that a change on one side doesn't ripple to the other. This is the direct application of the mantra: *things that change for different reasons get separated.* Lens 2's output literally becomes Lens 6's input (each axis → a pattern that absorbs it).

**How (techniques):**

- List the **dimensions of variation**: data sources, algorithms, output formats, business policies, protocols, providers, UI channels.
- For each, ask *"could this change for a **different reason** than the others?"* If yes → separate seam.
- Distinguish **variation that exists now** (must design for) from **speculative variation** (note it, but don't build for it yet — that's Lens 7's YAGNI check).

**Micro-example:** In the report exporter: **format** varies (CSV/PDF), and **data source** varies (database now, maybe an API later). Two independent axes → two seams. Format changes for design reasons; source changes for infrastructure reasons. Different reasons ⇒ different seams.

**Failure mode when skipped:** You hard-wire today's choices (`if (format == "csv") … else …` sprinkled through the code), and the first new format is a shotgun-surgery nightmare 🔫🩹 touching a dozen files.

---

## 3️⃣ Lens 3 — Layers (levels of abstraction + the Dependency Rule)

**The question:** *At what **level of abstraction** does each piece live, and which way do dependencies point?*

**Why it matters:** Layering separates by **level of abstraction / volatility**: a stable **domain core**, wrapped by **application/use-cases**, wrapped by **volatile infrastructure**. The rule that makes it real: **dependencies point toward stability** — the volatile stuff depends on the stable stuff, never the reverse. Your business rules must not import your database driver. 🚯

**How (techniques):**

- Sort candidate components by volatility: *"how often, and for what reasons, would this change?"* Stable rules → deep core. Vendors/frameworks → outer edge.
- Define **ports** (interfaces) *owned by the inner layers*; let outer layers implement them (Dependency Inversion). This is how the Dependency Rule is enforced in code.
- Keep the domain **free of framework imports**. If your entity references `HttpContext`, something's on the wrong floor.

**Micro-example:** Report exporter → **Domain:** what a `Report` is and how totals are computed. **Application:** the "produce and export a report" use case. **Infrastructure:** the actual DB reader, the PDF library, the file writer. The application defines a `IReportSource` port; infrastructure implements it.

**Failure mode when skipped:** The dreaded "big ball of mud" 🪵 — business logic tangled with SQL and HTTP, impossible to test without a live database, and every vendor upgrade is a heart attack. *All of [Part A](../part-a-layering/a-00-what-layers-are-and-why.md) is this lens; the [Dependency Rule](../part-a-layering/a-03-the-dependency-rule-and-boundaries.md) is its beating heart, and [a-04](../part-a-layering/a-04-choosing-a-style-decision-guide.md) helps you pick a style.*

---

## 4️⃣ Lens 4 — Slices / Modules (capability boundaries)

**The question:** *Which **capability/domain** does each piece belong to?*

**Why it matters:** Layers answer "what *kind* of code." Slices answer "what *feature/domain*." Grouping by **capability** (vertical slices / bounded contexts) keeps everything about one feature *together* — so a change to Checkout touches the Checkout district, not fourteen scattered files. Layers and slices form the **grid** from [00-02](00-02-the-big-picture-map.md).

**How (techniques):**

- Cluster the verbs/nouns from Lens 1 into **capability groups** ("everything about pricing," "everything about shipping").
- Draw **module boundaries** where the ubiquitous language *shifts meaning* — when "account" means something different to Billing than to Auth, that's a bounded-context seam.
- Prefer **screaming architecture**: the top-level folders should shout the *domain* (`Checkout/`, `Catalog/`), not the *framework* (`Controllers/`, `Services/`).

**Micro-example:** A store app → `Catalog`, `Checkout`, `Shipping`, `Auth` districts. The report exporter might be its own `Reporting` slice, or a capability within an existing one — decided by whose *language* it speaks.

**Failure mode when skipped:** Layer-only structure (`Controllers/`, `Services/`, `Repositories/`) where one feature is smeared across all three, so nobody can find "the checkout code," and two teams collide constantly. *Vertical-slice and bounded-context styles live in [a-02](../part-a-layering/a-02-architectural-styles-catalog.md).*

---

## 5️⃣ Lens 5 — Responsibilities & Role Names

**The question:** *What is each component's **one job**, and what **role name** captures it?*

**Why it matters:** Give each component **one responsibility** (hello, Single Responsibility Principle) and **name it by its role** using a lingo concept: **Engine, Pipeline, Gateway, Repository, Coordinator, Validator…**. The name **encodes intent and constrains scope** — it's a promise that fights the natural tendency of classes to bloat. A well-named `PriceCalculator` resists having a `SendEmail` method bolted on; a `Manager` invites it. 📈🐘

**How (techniques):**

- For each component, finish the sentence *"its job is to ____"* in one clause. Two clauses ⇒ two components.
- Choose the **role name whose promise matches** the job (see the families in [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)): reusable rule-runner → **Engine**; ordered stages → **Pipeline**; border to a system → **Gateway**; collection-facade over storage → **Repository**; use-case orchestrator → **Coordinator/Service**.
- Treat vague names (`Manager`, `Helper`, `Util`, `Processor`-of-everything) as a **smell** to interrogate.

**Micro-example:** In the exporter: the thing that *runs the export rules* → `ExportEngine`; the thing that *reads records from storage* → `ReportRepository`; the thing that *talks to an external data API* → `MarketDataGateway`; the *sequence of stages* → an export `Pipeline`.

**Failure mode when skipped:** God objects. 🦸‍♂️💥 A `ReportManager` that reads the DB, formats CSV, renders PDF, emails the file, and logs metrics — untestable, unowned, unchangeable. *Role names and their promises are all of [Part D](../part-d-lingo-concepts/d-00-what-is-a-role-name.md); the "one job" principle is [SOLID's S](../part-b-oo-foundations/b-01-solid.md) and [GRASP](../part-b-oo-foundations/b-02-grasp.md).*

---

## 6️⃣ Lens 6 — Patterns (absorb the variation)

**The question:** *At each **seam** from Lens 2, which **pattern absorbs** that variation cleanly?*

**Why it matters:** This is where the toolbox meets the design. Each axis of change gets the **pattern engineered to absorb that exact force**. You're not "using patterns because patterns are good" — you're matching a *named tactic* to a *named force*. That's the difference between architecture and cargo-culting. 🚢🙅

**How (techniques):** Match force → pattern:

- Algorithm varies → **[Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)**.
- External system has a foreign shape → **[Adapter](../part-c-design-patterns/c-02-structural.md#adapter)**.
- One event, many reactions → **[Observer](../part-c-design-patterns/c-03-behavioral.md#observer)** / pub-sub.
- A request through ordered handlers → **[Chain of Responsibility](../part-c-design-patterns/c-03-behavioral.md#chain-of-responsibility)** (the guts of a Pipeline).
- Complex construction varies → **[Builder](../part-c-design-patterns/c-01-creational.md#builder)** / **[Factory](../part-c-design-patterns/c-01-creational.md#factory-method)**.
- Behavior depends on mode/lifecycle state → **[State](../part-c-design-patterns/c-03-behavioral.md#state)**.
- Start from *the force*, then pick the pattern — never the reverse. [`c-00`](../part-c-design-patterns/c-00-how-to-choose-a-pattern.md) is a whole lesson on choosing.

**Micro-example:** Exporter seams → **format** axis absorbed by **Strategy** (`IExportFormat` with `Csv`/`Pdf` implementations); **data-source** axis absorbed by an **Adapter** behind a `IReportSource` port (DB adapter now, API adapter later).

**Failure mode when skipped (both directions):** *Under*-patterning → `switch` statements on type that grow forever. *Over*-patterning → an `AbstractSingletonProxyFactoryBean` 🏭🤡 to solve a problem you don't have. Lens 7 catches the second one.

---

## 7️⃣ Lens 7 — Forces Check

**The question:** *Does the design hold up against the forces — and did I over- or under-build?*

**Why it matters:** Lenses 1–6 *generate* a design; Lens 7 *pressure-tests* it and tells you whether to iterate. It's the quality gate that keeps you honest in **both** directions: it splits god-components *and* collapses speculative over-engineering.

**How (techniques):** Re-examine the whole design against:

- **Cohesion** — does each component's contents belong together? (Low cohesion → split.)
- **Coupling & [connascence](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md)** — how tightly are components bound, and by what? (Strong/distant connascence → weaken it.)
- **The -ilities** from Lens 1 — did the structure actually deliver the top two you ranked?
- **Testability** — can you test the core without spinning up infrastructure? If not, a port is missing.
- **Simplicity / YAGNI** — is any seam speculative? If nothing varies along that axis *yet* and the cost of adding it later is low, **collapse it**. A `Strategy` with one implementation is usually just an `if` wearing a costume. 🎭

Then **iterate lenses 2–6** until the design stops changing.

**Micro-example:** Exporter review → "Do I need the API `IReportSource` adapter *today*? No API exists yet, and adding it later is a one-class change." → **collapse it now** (keep the port, skip the second adapter). "Can I test `ExportEngine` without a DB? Yes, via the port." → good. Design settles.

**Failure mode when skipped:** You ship your first draft. First drafts are either over-engineered (patterns for imaginary futures) or under-engineered (god classes). Lens 7 is the difference between "a design" and "a *defensible* design." *The forces themselves — cohesion, coupling, connascence — are [b-03](../part-b-oo-foundations/b-03-cohesion-coupling-connascence.md); the heuristics (DRY/KISS/YAGNI, Law of Demeter…) are [b-04](../part-b-oo-foundations/b-04-principles-and-heuristics.md).*

---

## 🍕 A compact end-to-end taste

Let's run all seven lenses *fast* on one requirement so you feel the loop. (The full, narrated, thinking-out-loud version — with every dead-end and second-guess — is [`e-00`](../part-e-combinations/e-00-the-method-end-to-end.md). This is the trailer, not the movie. 🎬)

> **Requirement:** *"Export a report as **CSV or PDF**, sourced from either our **database** or a partner **API**."*

| Lens | What fires | Result |
| --- | --- | --- |
| **1 Capabilities & Language** | verbs: *export*; nouns: *Report, Format, Source*; -ilities: **evolvability** (new formats/sources), **testability** | vocabulary + ranked qualities |
| **2 Axes of Change** | **format** varies; **source** varies — independently | two seams |
| **3 Layers** | `Report`/totals = Domain; "produce & export" = Application; DB reader, PDF lib, HTTP client = Infrastructure | floors + ports (`IReportSource`) |
| **4 Slices** | it's all the **Reporting** capability | one district |
| **5 Responsibilities & Role Names** | rule-runner → **`ExportEngine`**; ordered stages (fetch → shape → render → write) → **`Pipeline`**; storage facade → **`ReportRepository`**; API border → **`MarketDataGateway`** | named components |
| **6 Patterns** | format seam → **Strategy**; source seam → **Adapter** (behind the port); the stage flow → **Chain of Responsibility** inside the Pipeline | tactics at seams |
| **7 Forces Check** | API source is speculative → **keep the port, drop the 2nd adapter for now**; Engine testable via port → ✅ | settled design |

The resulting shape, sketched in C#. Read it as "the coordinates from the table, turned into code" — an `ExportEngine` that drives a small **Strategy** for formats, fed by a **Repository** behind a port:

```csharp
// --- Application floor · Reporting slice ---
public interface IReportSource                 // LINGO: port for Repository/Gateway impls
{
    Task<Report> LoadAsync(ReportRequest request, CancellationToken ct);
}

public interface IExportFormat                 // PATTERN: Strategy — one per output format
{
    string Extension { get; }
    Task WriteAsync(Report report, Stream output, CancellationToken ct);
}

// LINGO: "Engine" — reusable core logic. Picks the format strategy and drives the flow.
// Internally: Strategy (formats) + a fixed pipeline of stages (Template-Method-ish).
public sealed class ExportEngine(IReportSource source, IReadOnlyDictionary<string, IExportFormat> formats)
{
    public async Task<ExportedFile> ExportAsync(ReportRequest request, string format, CancellationToken ct)
    {
        if (!formats.TryGetValue(format, out var strategy))
            throw new UnsupportedFormatException(format);   // fail loud on unknown seams

        var report = await source.LoadAsync(request, ct);   // through the port (DB adapter today)
        using var buffer = new MemoryStream();
        await strategy.WriteAsync(report, buffer, ct);       // Strategy absorbs the format axis
        return new ExportedFile($"{request.Name}.{strategy.Extension}", buffer.ToArray());
    }
}
```

And because this course speaks Rust too, here's the *same idea* in Rust — a trait as the Strategy seam, and the engine composing over it. Notice the reasoning is identical; only the syntax changes:

```rust
// Strategy seam: each output format is a trait implementor.
pub trait ExportFormat {
    fn extension(&self) -> &str;
    fn write(&self, report: &Report, out: &mut Vec<u8>) -> anyhow::Result<()>;
}

// Port for the data source (Repository/Gateway implementors plug in here).
pub trait ReportSource {
    fn load(&self, request: &ReportRequest) -> anyhow::Result<Report>;
}

// LINGO: the "Engine" — owns the source port + the set of format strategies.
pub struct ExportEngine {
    source: Box<dyn ReportSource>,
    formats: std::collections::HashMap<String, Box<dyn ExportFormat>>,
}

impl ExportEngine {
    pub fn export(&self, request: &ReportRequest, format: &str) -> anyhow::Result<ExportedFile> {
        let strategy = self.formats.get(format)
            .ok_or_else(|| anyhow::anyhow!("unsupported format: {format}"))?;
        let report = self.source.load(request)?;          // through the port
        let mut buffer = Vec::new();
        strategy.write(&report, &mut buffer)?;            // Strategy absorbs the format axis
        Ok(ExportedFile::new(format!("{}.{}", request.name, strategy.extension()), buffer))
    }
}
```

**The takeaway isn't the code — it's the trail.** Every component and every pattern above is *traceable to a lens*: the `Strategy` exists because Lens 2 found a format axis; the port exists because Lens 3 demanded the domain not depend on the DB; the name `ExportEngine` came from Lens 5; and we *didn't* build the API adapter because Lens 7 said "not yet." That trail — the *why* behind each box — is the thing you're learning to produce on your own.

## 🧾 Run-it-in-your-head recap

When you face a fresh requirement, ask, in order:

1. **Capabilities & Language** — what verbs, nouns, and -ilities? 🗣️
2. **Axes of Change** — what varies independently? (→ seams) 🔀
3. **Layers** — what's stable vs volatile? which way do dependencies point? 🏢
4. **Slices** — which capability/district? 🏙️
5. **Responsibilities & Role Names** — one job each; name it. 💼
6. **Patterns** — which tactic absorbs each seam? ♟️
7. **Forces Check** — cohesion, coupling, -ilities, YAGNI → split or collapse, then **loop 2–6**. 🔁

That's the method. Everything in Parts A–E is either a deeper look at one lens or a chance to practice the whole loop. Speaking of which — where does each concept live? That's the next lesson. 🗂️

---

[← Prev: The Big-Picture Map](00-02-the-big-picture-map.md) · **00 · Start Here → The Decomposition Method** · [Next: Master Index & Glossary →](00-04-master-index-and-glossary.md)
