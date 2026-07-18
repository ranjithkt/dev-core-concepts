---
title: "OO Design Metrics"
course: "Code Organization Mastery"
part: "B · OO Foundations"
lesson: "b-07"
summary: "The numbers behind the gauges — the Chidamber & Kemerer suite (WMC, DIT, NOC, CBO, RFC, LCOM), Martin's package metrics (Ca, Ce, I, A, D on the Main Sequence), and fan-in/fan-out — each with what it measures, its formula, what a bad value signals, and how to act. Read as smells to investigate, never as targets to game."
---

[← Prev: Package & Module Principles](b-06-package-and-module-principles.md) · **B · OO Foundations → OO Design Metrics** · [Next: Laws & Principles Catalog →](b-08-laws-and-principles-catalog.md)

# 📊 OO Design Metrics

Everything so far in Part B has been *qualitative*. [b-03](b-03-cohesion-coupling-connascence.md) gave you three gauges you read by eye — cohesion, coupling, connascence — and [b-06](b-06-package-and-module-principles.md) gave you package principles you check by judgment. This lesson puts *numbers* on those judgments. When a linter or a tool like NDepend or SonarQube tells you a class scores `WMC 84, CBO 21, LCOM4 3`, this is the lesson that tells you what that sentence *means* and whether to care.

There are two families here, and one loner:

- The **Chidamber & Kemerer suite** (CK) — six *per-class* metrics from the 1994 paper *"A Metrics Suite for Object Oriented Design"*: **WMC, DIT, NOC, CBO, RFC, LCOM**. These operationalize the pillars and gauges you already know — LCOM is [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) with a number on it, CBO is [coupling](b-03-cohesion-coupling-connascence.md#coupling) with a number on it, DIT/NOC put a ruler against [inheritance](b-00-oo-pillars-in-practice.md#inheritance).
- **Martin's package metrics** — five *per-package* numbers from Robert C. Martin's *Agile Software Development, Principles, Patterns, and Practices* (2002): **Ca, Ce, I, A, D**. These make the [package principles](b-06-package-and-module-principles.md) and the [Main Sequence](b-06-package-and-module-principles.md#the-main-sequence) computable.
- **Fan-in / fan-out** — the structural-design pair (Henry & Kafura, 1981) that predates OO but still describes any call graph.

That's **12 metrics** in **11 sections** (Ca and Ce always travel together).

> ⚠️ **Read this before anything else: metrics are smells, not targets.** The single most important sentence in this lesson is **Goodhart's law** — *"when a measure becomes a target, it ceases to be a good measure."* A high LCOM doesn't mean "refactor now"; it means "go look at this class, there might be two things hiding in it." A metric is a **question**, not a verdict. The moment your team sets an OKR of "keep CBO under 10," someone will merge two classes to dodge the number and make the design *worse*. Every entry below gives you a "bad value signal" — read every one of them as *"a reason to investigate,"* never as *"a threshold to satisfy."* You are the judge; the metric is only the informant. 🕵️

Each entry follows the same four beats: **what it measures**, **how it's computed** (the formula), **what a "bad" value signals**, and **how to act**.

---

## Weighted Methods per Class (WMC)

**Measures:** the size — and, optionally, the *complexity* — of a class. It's a proxy for how much a class is trying to do and how much effort it takes to develop, test, and maintain.

**Formula:** `WMC = Σ cᵢ` — the sum of the complexities `cᵢ` of the class's `n` methods. If you weight every method as `cᵢ = 1`, WMC is simply the **method count**; weight each `cᵢ` by cyclomatic complexity and it becomes a size-and-branchiness score.

**Bad-value signal:** a high WMC means the class concentrates a lot of behavior — it is more fault-prone, more application-specific (so harder to reuse), and it usually signals a [Single Responsibility](b-01-solid.md#single-responsibility-principle-srp) violation. A class with 60 methods is rarely doing *one* thing.

**Action:** treat it as a prompt to look for seams. If the methods cluster into groups that touch disjoint fields, that's an *extract-class* waiting to happen (this is exactly what [LCOM](#lack-of-cohesion-of-methods-lcom) measures precisely). Push toward [functional cohesion](b-03-cohesion-coupling-connascence.md#cohesion).

---

## Depth of Inheritance Tree (DIT)

**Measures:** how deep a class sits in its inheritance hierarchy — a proxy for how much inherited behavior you must understand to reason about the class.

**Formula:** `DIT` = the length (in edges) of the longest path from the class up to the root of the inheritance tree. A root class has `DIT = 0`.

**Bad-value signal:** deeper is riskier. A deep class inherits and can override a lot, so its behavior is spread across many ancestors — more fault-prone and harder to predict, the [fragile base class problem](b-00-oo-pillars-in-practice.md#inheritance) with a number attached. A common rule of thumb is **DIT ≤ 5**; beyond that, comprehension drops fast.

**Action:** if DIT is high, ask whether the depth buys real substitutability or is just reuse-by-inheritance. Prefer [composition over inheritance](b-04-principles-and-heuristics.md#composition-over-inheritance) to flatten the tree; keep whatever hierarchy remains shallow and honestly [Liskov-substitutable](b-01-solid.md#liskov-substitution-principle-lsp).

---

## Number of Children (NOC)

**Measures:** the *breadth* of inheritance — how many classes directly subclass this one. Where DIT measures depth, NOC measures fan-out of the hierarchy at a single node.

**Formula:** `NOC` = the count of *immediate* subclasses (direct children only, not the whole subtree).

**Bad-value signal:** NOC is genuinely two-faced. High NOC can mean healthy reuse of a well-designed abstraction — *or* misuse of subclassing where composition belonged. The danger combination is **high NOC + high [WMC](#weighted-methods-per-class-wmc)** at the top of a hierarchy: a fat base class with many children means every child inherits the fat, and a change to the base ripples across all of them. High NOC also enlarges your [LSP](b-01-solid.md#liskov-substitution-principle-lsp) test surface — every child must remain substitutable.

**Action:** read it *with* DIT and WMC, never alone. If the children only differ by data, they may want to be one class parameterized by a value (or a [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy)); if the base is fat, thin it before it multiplies.

---

## Coupling Between Objects (CBO)

**Measures:** how many *other* classes this class is coupled to — the numeric form of the [coupling gauge](b-03-cohesion-coupling-connascence.md#coupling) from b-03.

**Formula:** `CBO` = the number of distinct classes to which the class is coupled, where "coupled" means it *uses* their methods/fields **or** is used by them. Each collaborating class is counted **once**, regardless of how many times it's touched.

**Bad-value signal:** high CBO undermines modularity and reuse (the class can't move without dragging its neighbors) and correlates with fault-proneness. A frequently cited rule of thumb flags **CBO > 14** as excessive. A class coupled to 20 others is a class that breaks 20 different ways.

**Action:** reduce the dependency count. Depend on abstractions rather than concretes ([DIP](b-01-solid.md#dependency-inversion-principle-dip)), stop reaching through object graphs ([Law of Demeter](b-04-principles-and-heuristics.md#law-of-demeter)), and consider whether a cluster of collaborators belongs behind one [facade](../part-c-design-patterns/c-02-structural.md#facade). See [b-05's coupling ladder](b-05-cohesion-coupling-and-connascence-complete.md#the-coupling-ladder) for *which kind* of coupling you're counting — not all of it is equally bad.

---

## Response For a Class (RFC)

**Measures:** the size of the class's *response set* — the methods that can potentially execute in response to a message arriving at an object of the class. It's a proxy for how much you must understand to test the class.

**Formula:** `RFC = M + R`, where `M` = the number of methods in the class and `R` = the number of distinct *remote* methods called directly by those methods. The extended variant **RFC′ = M + R′** counts `R′` = remote methods reachable through the *entire* transitive call tree, not just the first hop.

**Bad-value signal:** a large response set means many execution paths converge on this class, so it's more complex and harder to test and debug. RFC tends to move together with [CBO](#coupling-between-objects-cbo) — more collaborators generally means more callable responses.

**Action:** shrink the fan of collaboration — fewer direct remote calls, less delegation sprawl. If RFC is high because the class *orchestrates* many others, that orchestration may itself be a separable responsibility.

---

## Lack of Cohesion of Methods (LCOM)

This is our first **flagship**, because cohesion is the hardest gauge to eyeball and LCOM is where a number genuinely earns its keep. LCOM asks: *do this class's methods actually work on the same data, or are there disconnected islands of methods that merely share a class declaration?* Disconnected islands are a [Single Responsibility](b-01-solid.md#single-responsibility-principle-srp) violation you can *detect mechanically*.

There are several formulations. The two worth knowing:

- **LCOM1** (the original 6th CK metric): `LCOM1 = max(|P| − |Q|, 0)`, where `P` = the number of method *pairs* that share **no** instance field, and `Q` = the number of pairs that share **at least one**. High `P` relative to `Q` ⇒ methods don't touch common state ⇒ low cohesion.
- **LCOM4** (the one most tools recommend today): build a graph with one node per method; draw an edge between two methods if they **share an instance field** *or* **one calls the other**. `LCOM4` = the number of **connected components** of that graph. `1` = cohesive (everything is linked); `> 1` = the class is literally `n` classes glued together.

### Worked example — compute it, then split it

Here is a class that *looks* like one thing (a report) but is secretly two:

```csharp
public sealed class InvoiceReport
{
    private readonly List<LineItem> _items = new();   // accounting state
    private decimal _tax;                              // accounting state
    private string _title = "";                        // presentation state
    private string _footer = "";                       // presentation state

    // --- methods that touch accounting state ---
    public void AddItem(LineItem item) { _items.Add(item); _tax = Recompute(); }
    private decimal Recompute() => _items.Sum(i => i.Amount) * 0.2m;   // touches _items
    public decimal TaxDue() => _tax;                                   // touches _tax

    // --- methods that touch presentation state ---
    public void SetTitle(string t) => _title = t;                      // touches _title
    public void SetFooter(string f) => _footer = f;                    // touches _footer
    public string Render() => $"{_title}\n…rows…\n{_footer}";           // touches _title + _footer
}
```

**Compute LCOM4** (nodes = the 6 methods; edge = shared field *or* a call):

- `AddItem — Recompute`: share `_items` (and `AddItem` calls `Recompute`) → edge.
- `AddItem — TaxDue`: share `_tax` → edge.
- ⇒ **{ AddItem, Recompute, TaxDue }** is one connected component.
- `SetTitle — Render`: share `_title` → edge.
- `SetFooter — Render`: share `_footer` → edge.
- ⇒ **{ SetTitle, SetFooter, Render }** is a second connected component.
- No field and no call bridges the two groups.

**LCOM4 = 2.** Two disconnected islands ⇒ two responsibilities in one class.

**Cross-check with LCOM1:** there are `C(6,2) = 15` method pairs. Pairs that share a field (`Q`): `(AddItem, Recompute)`, `(AddItem, TaxDue)`, `(SetTitle, Render)`, `(SetFooter, Render)` ⇒ `Q = 4`. So `P = 15 − 4 = 11`, and `LCOM1 = max(11 − 4, 0) = 7` — a high value confirming the same story.

**The refactor** the number is pointing at — split along the components:

```csharp
public sealed class InvoiceTotals            // was the accounting island
{
    private readonly List<LineItem> _items = new();
    private decimal _tax;
    public void AddItem(LineItem item) { _items.Add(item); _tax = Recompute(); }
    private decimal Recompute() => _items.Sum(i => i.Amount) * 0.2m;
    public decimal TaxDue() => _tax;
}

public sealed class InvoiceLayout            // was the presentation island
{
    private string _title = "";
    private string _footer = "";
    public void SetTitle(string t) => _title = t;
    public void SetFooter(string f) => _footer = f;
    public string Render(InvoiceTotals totals) => $"{_title}\n…{totals.TaxDue()}…\n{_footer}";
}
```

Each new class now scores **LCOM4 = 1**. The metric didn't *make* the decision — it *surfaced* the seam that [functional cohesion](b-03-cohesion-coupling-connascence.md#cohesion) wanted all along.

**Bad-value signal:** `LCOM4 > 1` (or a large `LCOM1`) says the class has ≥ 2 independent responsibilities — an extract-class candidate.

**Action:** split along the connected components, as above. **Caveat:** a legitimately small utility or a data holder can score `LCOM4 = 2` without being wrong — investigate, don't obey. (Goodhart again: don't add a fake shared field just to fuse the graph and "pass.")

---

## Afferent and Efferent Coupling (Ca, Ce)

We now move from *per-class* to *per-package* metrics. These two are the raw inputs for everything that follows on the [Main Sequence](b-06-package-and-module-principles.md#the-main-sequence).

**Measures:** the two *directions* of package coupling.

- **Afferent coupling (Ca)** — *inbound.* The number of classes **outside** the package that depend on classes **inside** it. High Ca means "a lot of code leans on me" — a measure of the package's **responsibility**.
- **Efferent coupling (Ce)** — *outbound.* The number of classes **inside** the package that depend on classes **outside** it. High Ce means "I lean on a lot of other code" — a measure of the package's **dependence on externalities**.

**Formula:** direct counts of cross-package dependencies in each direction. (These are the package-scoped cousins of the [afferent/efferent coupling types](b-05-cohesion-coupling-and-connascence-complete.md#the-coupling-ladder) catalogued in b-05.)

**Bad-value signal:** neither number is "bad" by itself — they're *positional*. The trouble is a **mismatch** with a package's nature: a high-Ca package (many depend on it) that keeps changing inflicts pain on everyone downstream; a high-Ce package is fragile to churn in everything it imports. The judgment only crystallizes once you combine them into [Instability](#instability-i).

**Action:** don't act on Ca/Ce directly; feed them into `I`, `A`, and `D` below, then apply the [Stable Dependencies](b-06-package-and-module-principles.md#stable-dependencies-principle-sdp) and [Stable Abstractions](b-06-package-and-module-principles.md#stable-abstractions-principle-sap) principles.

---

## Instability (I)

**Measures:** how resilient a package is to change — its position on a stable-to-unstable axis, derived entirely from its couplings.

**Formula:** `I = Ce / (Ca + Ce)`. The range is `0..1`.

- `I = 0` — **maximally stable:** everything depends on it, it depends on nothing. It *cannot* be changed casually because everyone would feel it (think: a core domain package).
- `I = 1` — **maximally unstable:** it depends on everything, nothing depends on it. It's free to change because no one is downstream (think: a top-level app entry point).

**Bad-value signal:** as with Ca/Ce, `I` is not good or bad in isolation — it's a *coordinate*. The failure mode is being **stable and volatile at once**: a low-`I` package that developers keep editing is a rigidity trap, because each edit shakes the whole graph.

**Action:** obey the [Stable Dependencies Principle](b-06-package-and-module-principles.md#stable-dependencies-principle-sdp) — *depend in the direction of stability* (`I` should only decrease as you follow dependencies inward). We'll turn `I` into an actionable target once it's paired with abstractness.

---

## Abstractness (A)

**Measures:** how abstract a package is — the share of its types that are extension points rather than concrete implementations.

**Formula:** `A = (abstract classes + interfaces) / (total types in the package)`. The range is `0..1`: `A = 0` is fully concrete, `A = 1` is fully abstract (nothing but interfaces and abstract base classes).

**Bad-value signal:** once more, not meaningful alone. A concrete leaf utility *should* have `A ≈ 0`; a pure contracts/ports package *should* have `A ≈ 1`. Abstractness only becomes a verdict when weighed against [Instability](#instability-i) — which is precisely what the next metric does.

**Action:** align abstractness with stability per the [Stable Abstractions Principle](b-06-package-and-module-principles.md#stable-abstractions-principle-sap) — *a package should be as abstract as it is stable.* Stable + abstract = good; stable + concrete = trouble. Make that concrete with `D`.

---

## Distance from the Main Sequence (D)

Our second **flagship** — because this is where `Ca`, `Ce`, `I`, and `A` combine into a single, beautifully actionable number that ties straight back to [b-06's Main Sequence](b-06-package-and-module-principles.md#the-main-sequence).

**Measures:** how well a package **balances** abstractness against stability. Martin's insight: the two good states are *abstract-and-stable* (`I=0, A=1`) and *concrete-and-unstable* (`I=1, A=0`). Plot those and every healthy package should sit near the line **`A + I = 1`** — the *Main Sequence*.

**Formula:** `D = |A + I − 1|`. It's the perpendicular distance from that line, ranging `0..1`. `D = 0` is perfectly balanced; `D → 1` is maximally out of balance.

Off the line lie the two danger zones (popularized by **NDepend's** Abstractness-vs-Instability diagram):

- **The Zone of Pain** — `I ≈ 0, A ≈ 0` (stable **and** concrete). Everyone depends on it, yet it's a lump of concrete with no extension points. Changing it hurts; extending it is impossible. `D ≈ 1`.
- **The Zone of Uselessness** — `I ≈ 1, A ≈ 1` (unstable **and** abstract). A pile of abstractions no one depends on — speculative interfaces going nowhere. `D ≈ 1`.

### Worked example — two packages, two verdicts

```text
Package  PaymentCore:  Ca = 8, Ce = 1, types = 10 (8 abstract/interface)
  I = Ce / (Ca + Ce) = 1 / (8 + 1) = 0.11        (stable — many depend on it)
  A = 8 / 10          = 0.80                       (mostly abstract contracts)
  D = |A + I − 1| = |0.80 + 0.11 − 1| = 0.09      → on the Main Sequence ✅
      (abstract + stable: the good corner — safe to depend on, easy to extend)

Package  Utils (grab-bag):  Ca = 20, Ce = 0, types = 12 (0 abstract)
  I = 0 / (20 + 0) = 0.00                          (everyone depends on it)
  A = 0 / 12       = 0.00                           (all concrete helpers)
  D = |0.00 + 0.00 − 1| = 1.00                     → Zone of Pain 🚨
      (stable + concrete: 20 packages are welded to concrete code you can't safely change)
```

`PaymentCore` earns its many dependents by being abstract — callers depend on *interfaces*, so the implementation can change freely behind them ([DIP](b-01-solid.md#dependency-inversion-principle-dip) at package scale). `Utils` is the classic trap: a concrete grab-bag everyone imports, so any edit risks the whole system and you can't extend it without touching it.

**Bad-value signal:** `D` far from `0`. Combine it with `I` to know *which* zone: low `I` + high `D` ⇒ Zone of Pain; high `I` + high `D` ⇒ Zone of Uselessness.

**Action:** move the package toward the line. Out of the **Zone of Pain** → introduce abstractions in front of the stable-but-concrete code (extract interfaces, apply [DIP](b-01-solid.md#dependency-inversion-principle-dip)) so dependents bind to contracts. Out of the **Zone of Uselessness** → delete the speculative abstractions ([YAGNI](b-04-principles-and-heuristics.md#dry-kiss-yagni)); an interface with no implementors and no callers is dead weight.

---

## Fan-in and Fan-out

The loner — older than OO (Henry & Kafura, *"Software Structure Metrics Based on Information Flow,"* 1981) but still the plainest description of any call graph, at the function, module, or class level.

**Measures:**

- **Fan-in** = the number of callers — how many other units *call into* this one.
- **Fan-out** = the number of callees — how many other units *this one calls*.

**Formula:** direct counts of incoming and outgoing calls. Henry & Kafura fold them into an information-flow complexity of roughly `length × (fan-in × fan-out)²`, which spikes for units that both consume and produce a lot.

**Bad-value signal:**

- **High fan-out** is the worrying one — a unit that calls many others is doing coordination across many concerns; it tends to have low [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) and is fragile to churn in any callee (the module-level echo of [efferent coupling](#afferent-and-efferent-coupling-ca-ce)).
- **High fan-in** is usually *fine and even desirable* — a widely-called utility or core service (the module-level echo of [afferent coupling](#afferent-and-efferent-coupling-ca-ce)). It only becomes risky when a high-fan-in hub *also* changes often, because every change radiates outward.

**Action:** attack high fan-out by extracting the coordinated concerns into cohesive units (it usually co-occurs with high [CBO](#coupling-between-objects-cbo)); *protect* high-fan-in hubs by keeping them small, stable, and thoroughly tested rather than by trying to reduce the count.

---

## 🧵 The dashboard, not the scoreboard

Step back and notice what every metric here really did: it put a number on a concept you *already* had a name for. The value isn't the number — it's the number pointing you back at a principle.

| Metric | Puts a number on… | Bad value is a prompt to… |
| --- | --- | --- |
| **WMC** | class size / [SRP](b-01-solid.md#single-responsibility-principle-srp) | look for an extract-class seam |
| **DIT** | inheritance depth ([b-00](b-00-oo-pillars-in-practice.md#inheritance)) | flatten via [composition](b-04-principles-and-heuristics.md#composition-over-inheritance) |
| **NOC** | inheritance breadth | check [LSP](b-01-solid.md#liskov-substitution-principle-lsp) & base-class fat |
| **CBO** | [coupling](b-03-cohesion-coupling-connascence.md#coupling) | depend on abstractions ([DIP](b-01-solid.md#dependency-inversion-principle-dip)) |
| **RFC** | testable surface | shrink delegation fan |
| **LCOM** | [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) | split disconnected islands |
| **Ca / Ce** | package coupling direction | feed `I` / `A` / `D` |
| **I** | resilience to change | obey [Stable Dependencies](b-06-package-and-module-principles.md#stable-dependencies-principle-sdp) |
| **A** | extension surface | obey [Stable Abstractions](b-06-package-and-module-principles.md#stable-abstractions-principle-sap) |
| **D** | [Main Sequence](b-06-package-and-module-principles.md#the-main-sequence) balance | escape Pain / Uselessness |
| **Fan-in/out** | call-graph shape | split high fan-out; protect high fan-in |

These are the instruments you consult during **Lens 7 (Forces Check)** of the [7-Lens Method](../00-start-here/00-03-the-decomposition-method.md) — a way to *pressure-test* a design and find where to look, not a rubric to score it against. Tools compute them for you: **NDepend** for the CK suite and the Abstractness/Instability diagram, **SonarQube** for complexity and cohesion, and most language linters for the per-class numbers. You will almost never compute these by hand — but you must know what they mean, because a tool that says `LCOM4 = 3` is useless to someone who doesn't know it means *"this class is three classes in a trench coat."* 🧥

> ⚠️ **And once more, because it's the whole ballgame:** these are **smells, not targets** ([Goodhart](https://en.wikipedia.org/wiki/Goodhart%27s_law)). The instant a number becomes a KPI, it gets gamed — classes get merged to cut CBO, fields get faked to fuse LCOM, interfaces get deleted to shave `A` — and every one of those moves makes the design worse while the dashboard turns green. Metrics find *questions*. **You** answer them.

## 🎁 Takeaways

- **Metrics are smells, not targets.** [Goodhart's law](https://en.wikipedia.org/wiki/Goodhart%27s_law): the moment a measure becomes a target it stops measuring anything. Every "bad value" below is a *reason to look*, never a *threshold to satisfy*.
- **CK suite (per-class):** **WMC** = Σ method complexities (size/[SRP](b-01-solid.md#single-responsibility-principle-srp)); **DIT** = depth to root (≤ 5 rule of thumb); **NOC** = # children (read with WMC/DIT); **CBO** = # coupled classes ([coupling](b-03-cohesion-coupling-connascence.md#coupling), > 14 is a lot); **RFC** = `M + R` (testable surface); **LCOM** = [cohesion](b-03-cohesion-coupling-connascence.md#cohesion) deficit.
- **LCOM is the cohesion workhorse:** **LCOM4** = connected components of the method/field graph — `> 1` means the class is literally several classes fused, so split along the components. `LCOM1 = max(|P| − |Q|, 0)` is the original field-sharing form.
- **Martin package metrics:** **Ca** (inbound) and **Ce** (outbound) feed **`I = Ce/(Ca+Ce)`** (instability), **`A`** = abstract-share, and **`D = |A + I − 1|`** = distance from the [Main Sequence](b-06-package-and-module-principles.md#the-main-sequence). `D ≈ 0` is balanced; the **Zone of Pain** (stable+concrete) and **Zone of Uselessness** (unstable+abstract) are the far corners.
- **Fan-in/out:** high **fan-out** smells of low cohesion (split it); high **fan-in** is usually a healthy hub (protect it).
- **The point of a metric is the principle it points at.** Use them at [Lens 7](../00-start-here/00-03-the-decomposition-method.md) to find where to look; let tools (NDepend, SonarQube, linters) compute them; keep the judgment for yourself.

> 📚 **Sources:** Chidamber & Kemerer, *"A Metrics Suite for Object Oriented Design,"* IEEE TSE 20(6), 1994 (CK suite) · Robert C. Martin, *Agile Software Development: Principles, Patterns, and Practices*, 2002 (package metrics & the Main Sequence) · Henry & Kafura, *"Software Structure Metrics Based on Information Flow,"* IEEE TSE, 1981 (fan-in/out) · [Aivosto — CK metrics](https://www.aivosto.com/project/help/pm-oo-ck.html) · [Wikipedia — Software package metrics](https://en.wikipedia.org/wiki/Software_package_metrics) · [Wikipedia — Coupling](https://en.wikipedia.org/wiki/Coupling_%28computer_programming%29). Numeric rules of thumb (DIT ≤ 5, CBO > 14) are informal community/NASA-study heuristics — use them as investigation triggers, not gates.

---

[← Prev: Package & Module Principles](b-06-package-and-module-principles.md) · **B · OO Foundations → OO Design Metrics** · [Next: Laws & Principles Catalog →](b-08-laws-and-principles-catalog.md)
