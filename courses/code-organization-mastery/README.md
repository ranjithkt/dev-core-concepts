# 🧭 Code Organization Mastery

> **The promise:** by the end of this course you will be able to take a plain-language requirement and, *on your own*, reason your way to **layers → modules → classes/design patterns → structural "lingo" concepts** (Engine, Pipeline, Gateway, Repository…). Not by memorizing answers — by running a **repeatable thinking method** in your head. 🧠⚙️

## 🎯 The problem this course fixes

You can already read a requirement. You can probably recite what the Strategy pattern is, what SOLID stands for, and what "loose coupling" means. And yet, staring at a blank editor, there's a gap:

> *"I know the pieces. I just don't know how to **assemble** them for **this** problem."*

You've read "a series of steps → use a **Pipeline**" and "reusable core logic → build an **Engine**"… but nobody showed you the **reasoning** that gets you *there*. So you either over-engineer (17 interfaces to print "hello"), under-engineer (one 2,000-line `Manager` class 😱), or freeze.

This course closes that gap. It teaches the **reasoning**, not a catalog of answers. The catalog is here too — but as a *tool you learn to reach for*, never as a substitute for thinking.

## 🧩 The one idea to hold onto

Four things are **not** competing choices — they're **four different questions** you answer about the *same* design (they're orthogonal, they combine):

| Concept | The question it answers | City analogy 🏙️ |
| --- | --- | --- |
| **Layer** | *What kind of code is this?* (level of abstraction) | which **floor** of the building |
| **Module / Slice** | *What capability does it serve?* (domain) | which **district** of the city |
| **Design Pattern** | *What recurring micro-problem does it solve?* | a named **tactic** you apply |
| **Lingo / Role name** | *What is this component's job?* | the **job title** on its business card |

A component with a **job title** (lingo) works on a **floor** (layer), in a **district** (slice), using **tactics** (patterns). Learn to answer all four and organization stops being guesswork. We unpack this in [The Big-Picture Map](00-start-here/00-02-the-big-picture-map.md).

## 🗺️ The method (the spine of the whole course)

Everything is built around **The 7-Lens Method** — a loop you run in your head that turns a requirement into a design:

1. **Capabilities & Language** — what verbs, nouns, and *-ilities* are in play?
2. **Axes of Change** — what varies independently (now or later)?
3. **Layers** — separate by level of abstraction; dependencies point toward stability.
4. **Slices / Modules** — group by capability across the layers.
5. **Responsibilities & Role Names** — one job each; name it by its role.
6. **Patterns** — at each seam, apply the pattern that absorbs the variation.
7. **Forces Check** — test against cohesion, coupling, the -ilities; collapse over-engineering; iterate.

Full method with worked examples: [The Decomposition Method](00-start-here/00-03-the-decomposition-method.md).

## 📚 Syllabus

| Part | Folder | What you'll learn |
| --- | --- | --- |
| **00 · Start Here** | [`00-start-here/`](00-start-here/00-01-welcome-and-how-to-use.md) | Orientation, the mental model, the 7-Lens Method, and the master index/glossary. |
| **A · Layering** | [`part-a-layering/`](part-a-layering/a-00-what-layers-are-and-why.md) | What layers really are, requirements → layers, the styles catalog (hexagonal, onion, clean…), the Dependency Rule, and a decision guide. |
| **B · OO Foundations** | [`part-b-oo-foundations/`](part-b-oo-foundations/b-00-oo-pillars-in-practice.md) | The pillars, SOLID, GRASP, cohesion/coupling/connascence, and the heuristics that keep designs honest. |
| **C · Design Patterns** | [`part-c-design-patterns/`](part-c-design-patterns/c-00-how-to-choose-a-pattern.md) | How to *choose* a pattern, then creational, structural, behavioral, DDD tactical, enterprise, messaging/concurrency, and resilience patterns — **plus reference-grade catalogs**: GoF variants, the full PoEAA remainder, 59 Enterprise Integration Patterns, cloud/distributed, concurrency, and functional/reactive. |
| **D · Lingo & Role Concepts** | [`part-d-lingo-concepts/`](part-d-lingo-concepts/d-00-what-is-a-role-name.md) | Engine, Pipeline, Gateway, Repository, Coordinator, Supervisor… what each role name *promises*, and which patterns it's usually made of — **~200 role names** across 16 clusters, from construction and parsing to guarding, observation, and distribution. |
| **E · Combinations** | [`part-e-combinations/`](part-e-combinations/e-00-the-method-end-to-end.md) | The method applied end-to-end on real cases (URL shortener, checkout, market-data pipeline, signal engine, notifications), anti-patterns, a final playbook, **plus 3 advanced case studies** (event-streaming/EIP, cloud/gateway platform, distributed job scheduler) that stress the reference-grade catalog. |
| **📚 Reference** | [`reference/`](reference/README.md) | The **Oxford-dictionary layer**: all **660 concepts** — patterns, OO principles, styles, and role names — indexed [A–Z](reference/00-a-z-index.md) and by domain, each linked to its home lesson. |

## 🚀 Recommended learning path

1. **Start here, in order** → [Welcome & How to Use](00-start-here/00-01-welcome-and-how-to-use.md) → [The Big-Picture Map](00-start-here/00-02-the-big-picture-map.md) → [The Decomposition Method](00-start-here/00-03-the-decomposition-method.md) → skim [Master Index & Glossary](00-start-here/00-04-master-index-and-glossary.md) so you know where everything lives.
2. **Build the foundation** → Part A (layers) then Part B (OO). These make Parts C and D make sense.
3. **Stock the toolbox** → Part C (patterns) and Part D (role names). Read these as *reference you skim*, not cover-to-cover. When you just need to look a term up, the **[Reference wing](reference/README.md)** ([A–Z](reference/00-a-z-index.md)) is the fastest door.
4. **Put it together** → Part E. This is where the reasoning becomes muscle memory. If you're impatient, read [`e-00`](part-e-combinations/e-00-the-method-end-to-end.md) early for a taste, then loop back.

> 💡 **In a hurry?** Read 00-01 → 00-02 → 00-03, then jump straight to [`e-00`](part-e-combinations/e-00-the-method-end-to-end.md) to watch the whole method run. Come back for the catalog when you hit something you don't recognize.

## 🛠️ Conventions (so nothing surprises you)

- Every lesson has **YAML front matter** and **prev/next navigation** at the top and bottom.
- Code is **C#** and/or **Rust** — whichever illustrates the idea best. Examples are complete enough to trace end-to-end.
- Cross-references are **relative Markdown links**, so they work on GitHub *and* in your local editor.
- The [Master Index & Glossary](00-start-here/00-04-master-index-and-glossary.md) is the **single source of truth** for where each concept is taught.

---

⬆️ [All courses](../../README.md)  ·  🏁 **Start the course:** [00-01 · Welcome & How to Use →](00-start-here/00-01-welcome-and-how-to-use.md)
