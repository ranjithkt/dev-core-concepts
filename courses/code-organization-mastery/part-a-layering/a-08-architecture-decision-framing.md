---
title: "Architecture Decision Framing"
course: "Code Organization Mastery"
part: "A · Layering"
lesson: "a-08"
summary: "The meta-layer of Part A: how to name the qualities that drive a structure, guard them automatically, record the decision, communicate it, and evaluate it — the paperwork, scoreboard, and inspections of architecture."
---

[← Prev: Deployment Topologies](a-07-deployment-topologies.md) · **A · Layering → Architecture Decision Framing** · [Next: Part B — OO Pillars in Practice →](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md)

# 🏛️ Architecture Decision Framing

Every lesson in Part A taught you a **shape** — layers, styles, the Dependency Rule, deployment topologies. This last one is different: it's not another shape, it's the **city planning office**. 🏙️📋 The zoning board that names what the buildings must withstand, the inspectors who keep checking, the permit archive that remembers *why* the tower was built where it was, the maps that let a newcomer find their way, and the review board that stress-tests a blueprint before the concrete is poured.

Because here's the uncomfortable truth: **a design is only as good as your ability to justify, defend, and remember it.** 🧠 You already know how to *pick* a style ([a-04](a-04-choosing-a-style-decision-guide.md)). This lesson is the thin, practical toolkit for framing that pick so it survives contact with reality — new hires, future you, and the engineer three years from now who's about to "just refactor this real quick." 😬

It's deliberately **brief** — five tools, one flagship. They all orbit two lenses you already met in [the 7-Lens Method](../00-start-here/00-03-the-decomposition-method.md): **Lens 1** hands you the *-ilities* (the qualities that drive structure), and **Lens 7 — the Forces Check** ranks them and pressure-tests the result. Everything below is how you *operationalize* those two lenses: state the qualities, **guard** them, **record** the call, **draw** it, and **evaluate** it. Let's close out Part A. 🎬

## Quality Attributes and the Ilities

🎯 **One-liner:** The **-ilities** are your building codes — the non-functional requirements (performance, scal**ability**, avail**ability**, modifi**ability**, test**ability**, secur**ity**, observ**ability**, deploy**ability**…) that shape a structure as forcefully as any feature does. 🏗️

**Why it matters when choosing/justifying:** Features tell you *what* the system does; the -ilities tell you *how well*, and **that's what dictates structure.** "Swap the pricing engine without a redeploy" isn't a feature — it's the modifiability requirement that makes you reach for a plugin core. This is literally [Lens 1's](../00-start-here/00-03-the-decomposition-method.md) non-functional output, and ranking the top two is [Lens 7's](../00-start-here/00-03-the-decomposition-method.md) Forces Check. **You cannot maximize all of them** — a choice that nails testability and evolvability usually spends some raw performance, and that's fine *if those were your top two.*

**The concrete artifact — a Quality Attribute Scenario (QAS):** vague -ilities are useless ("must be fast" 🙄). Make each one *testable* with the SEI's six-part scenario shape — **source → stimulus → artifact → environment → response → response measure**:

> *"When (**source**) 1,000 concurrent users (**stimulus**) submit checkout (**artifact**) the order service (**environment**) under normal load, the system (**response**) confirms the order (**measure**) at p99 ≤ 300 ms."*

Now "performance" is a number you can hold a design accountable to — and, next section, **automate.**

**Pitfall:** gold-plating -ilities nobody ranked (a distributed cache for 40 users 🤡) — Lens 7's YAGNI check exists to kill exactly this.

**See:** [Lens 1 & Lens 7 in the method](../00-start-here/00-03-the-decomposition-method.md) · [choosing a style from your top-2 -ilities](a-04-choosing-a-style-decision-guide.md).

## Fitness Functions

🎯 **One-liner:** An **executable, automated check that guards an architectural characteristic** — the smoke detector wired into your CI that screams the moment a boundary rots. 🚨

**Why it matters when choosing/justifying:** A -ility written in a wiki decays into fiction the first busy sprint. A **fitness function** turns "the domain must not depend on infrastructure" from a *hope* into a **failing build**. It's how the Dependency Rule ([a-03](a-03-the-dependency-rule-and-boundaries.md)) stops being a diagram and starts being enforced — the design defends *itself*. Coined in ThoughtWorks' *Building Evolutionary Architectures* (Ford, Parsons & Kua).

**The concrete artifact — a tiny architecture test** (C#, using the real `NetArchTest` library; the Java world uses `ArchUnit`):

```csharp
// FITNESS FUNCTION: the Dependency Rule (a-03), made executable.
// Runs in CI on every push. The build goes red the instant the core leaks.
[Fact]
public void Domain_must_not_depend_on_Infrastructure()
{
    var result = Types.InAssembly(typeof(Report).Assembly)
        .That().ResideInNamespace("Shop.Domain")
        .ShouldNot().HaveDependencyOn("Shop.Infrastructure")
        .GetResult();

    Assert.True(result.IsSuccessful, "Domain leaked into Infrastructure. 🚨");
}
```

Others in the wild: assert no package cycles, cap p99 latency in a load test, fail if a layer is skipped, or block a public API change without a version bump.

**Pitfall:** writing the test but never running it in CI — an unwired smoke detector is just ceiling decoration.

**See:** [ThoughtWorks — architectural fitness functions](https://www.thoughtworks.com/radar/techniques/architectural-fitness-function) · [ArchUnit](https://www.archunit.org/) · [the Dependency Rule](a-03-the-dependency-rule-and-boundaries.md).

## Architecture Decision Records (ADR)

🎯 **One-liner:** A short, **dated, immutable record of one significant decision** — its context, the choice, and the consequences — kept in the repo as the single source of truth. It's the **permit archive at city hall.** 🗄️ ⭐ *This is the flagship of the lesson — the one habit that pays off forever.*

**Why it matters when choosing/justifying:** Six months from now, nobody remembers *why* you chose a modular monolith over microservices, so someone "helpfully" re-litigates it — badly. An **ADR** freezes the reasoning at the moment you had the most context. It's cheap (a markdown file), it makes onboarding trivial ("read the ADRs"), and it kills the two most expensive words in engineering: *"wait, why?"* 🤔 Because they're **immutable**, you never edit a decision — you write a *new* ADR that supersedes the old one, leaving an honest trail of how thinking evolved.

**The concrete artifact — a copyable ADR template** (the classic Michael Nygard format, collected at [adr.github.io](https://adr.github.io/)). Drop this in `docs/adr/0007-modular-monolith.md`, fill the blanks, commit it:

```text
# ADR-0007: Use a Modular Monolith Instead of Microservices

Date: 2026-07-17
Status: Accepted        (Proposed | Accepted | Deprecated | Superseded by ADR-NNNN)
Deciders: @you, @architecture-guild

## Context
What forces are at play? Which -ilities are we optimizing, and what constraints
(team size, deadline, expected scale) bound the choice? State the problem
neutrally, with NO solution yet. This is your Lens 1 + Lens 2 output.

## Decision
The choice, in one active-voice sentence:
"We will ship a single deployable with strict internal module boundaries."
Then the rationale: why THIS beats the alternatives, tied to the top-2 -ilities.

## Alternatives Considered
- Microservices — rejected: 5-person team, no independent-deploy pressure yet;
  would pay the full ops tax for none of the autonomy (see a-04's warning).
- Unstructured monolith — rejected: no internal boundaries => big ball of mud.

## Consequences
Positive:  one pipeline, no network tax, refactoring across modules stays cheap.
Negative:  boundaries are enforced by discipline + fitness functions, not a
           process wall — so we WILL add the NetArchTest above.
Neutral:   extracting a service later is cheap *if* the boundaries stay clean.
```

**What you're looking at:** four headings that map straight onto the method — **Context** = the forces (Lens 1/2), **Decision** = the pick (Lens 6/style choice), **Alternatives** = the roads not taken, **Consequences** = the costs Lens 7 told you to accept. That last section is the honest part most people skip and later regret.

**Takeaway:** ADRs are the cheapest high-leverage habit in this entire course. One file per real decision, numbered, immutable, in the repo next to the code. Tooling like `adr-tools` or the `MADR` template automates the numbering, but even a hand-written folder beats a team's fading memory. 🧠➡️💾

**Pitfall:** ADR theater — recording trivia ("we will use 2-space indentation") until nobody reads them, or editing an old ADR in place and erasing the trail. Record *significant, hard-to-reverse* decisions; supersede, never overwrite.

**See:** [adr.github.io](https://adr.github.io/) (templates + tooling) · the [cargo-cult-microservices warning](a-04-choosing-a-style-decision-guide.md) an ADR should cite · [the method end-to-end](../part-e-combinations/e-00-the-method-end-to-end.md).

## Architecture Views and the C4 Model

🎯 **One-liner:** One diagram can't show everything, so you draw the system at **multiple zoom levels** for multiple audiences — like Google Maps going region → neighborhood → street. 🗺️ The **C4 model** (Simon Brown) is the modern, no-nonsense standard.

**Why it matters when choosing/justifying:** A decision nobody can *see* can't be defended, reviewed, or onboarded onto. C4 gives you a shared vocabulary so "the architecture" isn't one overwhelming wall-chart of 200 boxes and mystery arrows. 🍝 Zoom to the level your audience needs — execs get Context, new devs get Containers/Components.

**The concrete artifact — the four C4 levels** (each is *"the same system, one click deeper"*):

1. **Level 1 — System Context:** your system as a single box among its users and external systems. Audience: *everyone*, including non-technical stakeholders.
2. **Level 2 — Containers:** the separately deployable/runnable units (web app, API service, database, SPA) and how they talk. *"Container" ≠ Docker* — it predates and is broader than that.
3. **Level 3 — Components:** the major building blocks inside one container and their responsibilities (here's where your [role names](../part-d-lingo-concepts/d-00-what-is-a-role-name.md) show up).
4. **Level 4 — Code:** classes/interfaces (UML-ish). Simon Brown's own advice: **usually skip it** — your IDE already draws this, and it rots instantly.

The classic predecessor is Kruchten's **4+1 view model** (logical, process, development, physical, + scenarios) — same instinct, heavier notation.

**Pitfall:** the "one true diagram" that tries to show all four levels at once and communicates none of them; or diagrams that drift from the code because they're hand-maintained (tools like Structurizr generate them from a model to fight this).

**See:** [c4model.com](https://c4model.com/) · [role names live at the Component level](../part-d-lingo-concepts/d-00-what-is-a-role-name.md).

## Architecture Evaluation (ATAM)

🎯 **One-liner:** A **structured design review that stress-tests an architecture against its quality attributes *before* you build it** — the review board that pokes the blueprint for cracks. 🔍 ATAM = *Architecture Tradeoff Analysis Method* (from Carnegie Mellon's SEI).

**Why it matters when choosing/justifying:** Choosing a style ([a-04](a-04-choosing-a-style-decision-guide.md)) is *one person's* Forces Check; ATAM is the **team's**, done deliberately, with the tradeoffs made explicit and written down. It's how you catch "optimizing availability just quietly wrecked our modifiability" while it's still a whiteboard eraser away instead of a six-month migration. 🧯

**The concrete artifact — the ATAM shape** (run a lightweight "mini-ATAM" for most teams; the full ceremony is for big, expensive systems):

- **Build a utility tree:** quality attributes → refined into concrete [QAS scenarios](#quality-attributes-and-the-ilities) → each tagged `(importance, difficulty)`. This *ranks* what to scrutinize — pure Lens 7.
- **Walk the high-priority scenarios** against the proposed architecture and classify what you find:
  - **Risks** — decisions that endanger a quality goal. 🚩
  - **Non-risks** — decisions confirmed safe. ✅
  - **Sensitivity points** — one decision strongly drives *one* attribute.
  - **Tradeoff points** — one decision moves *multiple* attributes in *opposite* directions (e.g., caching ↑ performance but ↓ consistency). These are the crown jewels: name them, decide them on purpose, and — you guessed it — **write an ADR.** 📝

**Pitfall:** turning it into a rubber-stamp meeting with no ranked scenarios (you'll "review" the easy stuff and miss the tradeoff points), or reserving it only for post-mortems when its value is *up front*.

**See:** [ATAM overview](https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method) · [Lens 7 — the Forces Check](../00-start-here/00-03-the-decomposition-method.md) it formalizes.

## 🔗 Already covered — don't re-derive these

Two forces belong to *decision framing* but are already owned earlier in Part A — link them, don't repeat them:

- **Conway's Law** ("systems mirror the org that builds them") — the reason your service boundaries should follow team boundaries. Lives in [a-04's cargo-cult-microservices warning](a-04-choosing-a-style-decision-guide.md).
- **The Forces Check / -ility ranking** — the actual mechanic of picking your top-two qualities and iterating. That's [Lens 7](../00-start-here/00-03-the-decomposition-method.md), applied to whole-system choice in [a-04](a-04-choosing-a-style-decision-guide.md). This lesson only *records, guards, draws, and evaluates* its output.

## 🎁 Takeaways

- Architecture isn't done when you pick a shape — it's done when you can **name, guard, record, draw, and evaluate** it. 🏛️
- **Quality Attributes (-ilities)** drive structure; make each one a testable **Quality Attribute Scenario**, not a vibe.
- **Fitness Functions** turn a -ility into a failing build — the [Dependency Rule](a-03-the-dependency-rule-and-boundaries.md) that defends itself in CI.
- **ADRs are the flagship habit:** one immutable, dated markdown file per significant decision, in the repo. Cheap now, priceless later. Copy the template above today. ⭐
- **C4** gives you zoomable views (Context → Container → Component → ~~Code~~) so a decision can actually be seen and defended.
- **ATAM** is the team's Forces Check: rank scenarios in a utility tree, then hunt **risks, sensitivity points, and tradeoff points** — and ADR the tradeoffs.

🏁 **That's all of Part A.** You can now define a layer, derive layers from a requirement, name the styles, enforce the Dependency Rule, choose a topology, *and* frame the decision so it survives. Next we descend one floor — into the **object-oriented principles** that keep the code *inside* those boxes clean. 🧱

---

[← Prev: Deployment Topologies](a-07-deployment-topologies.md) · **A · Layering → Architecture Decision Framing** · [Next: Part B — OO Pillars in Practice →](../part-b-oo-foundations/b-00-oo-pillars-in-practice.md)
