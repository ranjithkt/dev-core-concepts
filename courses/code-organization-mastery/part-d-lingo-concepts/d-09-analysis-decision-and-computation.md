---
title: "Analysis, Decision & Computation"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-09"
summary: "Twenty-three job titles for components that read inputs and hand back a verdict, score, choice, or computed number — the city's inspectors, judges, and calculators, all bound by one rule: they compute, they don't mutate."
---

[← Prev: Parsing, Encoding & Formatting](d-08-parsing-encoding-and-formatting.md) · **D · Lingo Concepts → Analysis, Decision & Computation** · [Next: Collection, Buffering & Structure →](d-10-collection-buffering-and-structure.md)

# 🧮 Analysis, Decision & Computation

Some components don't *change* the [software city](../00-start-here/00-02-the-big-picture-map.md) — they *study* it and hand back an answer. These are its **inspectors, judges, and calculators** 🧮: they read inputs and return a number, a category, a choice, an ordering, or a plain yes/no. The whole cluster shares one promise that keeps it honest: **they compute, they don't mutate the world.** The moment your `Analyzer` starts *fixing* what it found, or your `Verifier` starts *issuing* the thing it was asked to check, the title is lying — and a lying title is how a tidy pure function quietly grows into a 500-line side-effect swamp. 🐊 Ask each one *what question it answers*, keep it read-only, and the cluster stays trustworthy.

### 🧭 Telling the near-synonyms apart

- **Selector vs Picker vs Matcher:** a *Selector* filters a **set** by criteria; a *Picker* chooses **one** (often via UI); a *Matcher* answers "does this **one** fit the pattern?" (a predicate).
- **Verifier vs Checker vs Inspector vs Detector:** a *Verifier* confirms **one** claim is valid (yes/no); a *Checker* enforces a **rule set** and lists violations; an *Inspector* just **exposes** internals (no verdict); a *Detector* **flags** occurrences of a condition.
- **Evaluator vs Calculator vs Solver:** an *Evaluator* computes an **expression's** value; a *Calculator* computes a **domain** quantity; a *Solver* **searches** for values that satisfy constraints.

---

## Analyzer

🎯 **Examine input and report findings.** Reach for it when you need structured insight *about* code/data/text without changing it. **DNA:** [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor) + [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* Roslyn `DiagnosticAnalyzer`; Lucene `Analyzer`. **Keep it honest:** it *reports*, it doesn't fix — an Analyzer that rewrites its input is a code-fixer wearing the wrong badge.

## Evaluator

🎯 **Compute the value/result of an expression.** Use when you have an AST/expression and want its result. **DNA:** [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter). *Looks like:* Spring SpEL evaluator. **Keep it honest:** it returns a value; if it also *performs* the effects the expression describes, it's an executor, not an evaluator.

## Estimator

🎯 **Fit data and produce estimates.** Use when a quantity must be inferred from samples rather than known exactly. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + Template Method. *Looks like:* scikit-learn `Estimator` (`fit`/`predict`). **Keep it honest:** learning updates the *model's* params; scoring an input stays read-only on that input.

## Predictor

🎯 **Output a forecast from a model.** Use when you need a forward-looking value from features. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* ML `predict()`; a CPU branch predictor. **Keep it honest:** features in → forecast out; it doesn't retrain the world on every call.

## Classifier

🎯 **Assign an item to a category.** Reach for it when the output is a discrete label. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* scikit-learn classifiers. **Keep it honest:** it labels the item; it doesn't relabel or mutate the source data.

## Scorer

🎯 **Assign a numeric score to an item.** Use when items need a comparable magnitude (relevance, risk, quality). **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* Lucene `Scorer` (relevance). **Keep it honest:** a number comes out and nothing goes in — no side effects on what it scored.

## Ranker

🎯 **Order items by score/relevance.** Use when the *order* is the deliverable, not just per-item scores. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Comparator](#comparator). *Looks like:* learning-to-rank; search rankers. **Keep it honest:** it returns an ordering (or indices); it shouldn't quietly mutate the caller's collection in place.

## Selector

🎯 **Choose item(s) from a set by criteria.** Use when you filter a population down to the matches. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* CSS selectors; K8s label selectors. **Keep it honest:** it *selects*, it doesn't consume or remove — a selector that mutates the set is doing two jobs. **See:** Strategy home in [c-03](../part-c-design-patterns/c-03-behavioral.md#strategy).

## Picker

🎯 **Choose one option (often interactive).** An informal, UI-flavored cousin of the Selector — pick a date, a file, one row. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* UI date/file pickers. **Keep it honest:** keep the *choosing criteria* out of the widget; the picker returns a choice, it isn't the business rule.

## Matcher

🎯 **Test whether input matches a pattern.** Reach for it when the answer is "fits / doesn't fit" (plus captures). **DNA:** [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) + [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* Java regex `Matcher`; Hamcrest `Matcher`. **Keep it honest:** it's a predicate — true/false or captures — never a mutation.

## Comparator

🎯 **Define a total ordering between two items.** The primitive every [Ranker](#ranker), sort, and priority queue is built on: given two items it returns *less / equal / greater* — and orderings **compose** (primary key, then tie-breaker). It reads two items and touches neither.

```rust
use std::cmp::Ordering;

// A Comparator defines a PURE, total order: it reads two items and returns an
// Ordering. It never mutates either item. Sub-orderings compose with `.then_with`.
#[derive(PartialEq, Eq)]
struct Trade { priority: u8, ts: u64, symbol: String }

impl Ord for Trade {
    fn cmp(&self, other: &Self) -> Ordering {
        self.priority.cmp(&other.priority)            // primary key
            .then_with(|| self.ts.cmp(&other.ts))     // tie-breaker: earlier first
            .then_with(|| self.symbol.cmp(&other.symbol))
    }
}
impl PartialOrd for Trade {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> { Some(self.cmp(other)) }
}
```

**Keep it honest:** the ordering must be consistent (total, transitive) and side-effect-free — a `cmp` that mutates or is inconsistent corrupts every sort that trusts it. In C# this is `IComparer<T>`; the same composition is `.ThenBy(...)`. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy).

## Differ

🎯 **Compute the delta between two states.** Use when you need *what changed* between old and new. **DNA:** [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor). *Looks like:* React's reconciler (diffing); `git diff`. **Keep it honest:** it *emits* a diff; applying it is a separate patcher/merger's job.

## Calculator

🎯 **Compute a domain quantity.** Reach for it when a business number (tax, price, fee) is derived from inputs. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* tax / pricing calculators. **Keep it honest:** ideally a pure function of its inputs — no persistence, no I/O hiding inside the math.

## Solver

🎯 **Search for values satisfying constraints.** Use when the answer is an assignment that makes all constraints hold (or "unsatisfiable"). **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [State](../part-c-design-patterns/c-03-behavioral.md#state). *Looks like:* Z3 SMT solver; Google OR-Tools. **Keep it honest:** it returns a solution; *acting* on that solution belongs downstream.

## Optimizer

🎯 **Improve a plan/model toward an objective.** Use when a workable answer must be made *better* against a cost/utility function. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* a SQL query optimizer; PyTorch optimizers. **Keep it honest:** it proposes the improved plan/weights; executing the plan is someone else's role.

## Planner

🎯 **Build an ordered plan of actions.** Use when you need the *sequence of steps* to reach a goal, computed before anything runs. **DNA:** [State](../part-c-design-patterns/c-03-behavioral.md#state) + [Command](../part-c-design-patterns/c-03-behavioral.md#command). *Looks like:* a SQL query planner; PDDL planners. **Keep it honest:** a Planner that also *executes* the plan is a smell — split the planning from the doing (that's an [Orchestrator](d-01-execution-and-orchestration.md#orchestrator)).

## Arbiter

🎯 **Decide among competing requests/claims.** Use when several contenders want one resource and someone must pick the winner. **DNA:** [Mediator](../part-c-design-patterns/c-03-behavioral.md#mediator) + [State](../part-c-design-patterns/c-03-behavioral.md#state). *Looks like:* a hardware bus arbiter; robotics arbiters. **Keep it honest:** it grants the decision; it doesn't *perform* the winning action.

## Judge

🎯 **Score/decide outcomes against criteria.** An informal cousin of [Scorer](#scorer)/[Arbiter](#arbiter) — render a verdict per explicit rubric. **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* online judges; LLM-as-judge eval. **Keep it honest:** keep the criteria explicit and the verdict reproducible — a judge with hidden rules can't be trusted.

## Inspector

🎯 **Expose/examine an object's internals.** Use when you need a read-only window into runtime state. **DNA:** [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor). *Looks like:* a Rails object inspector; the DevTools Inspector. **Keep it honest:** the moment it *edits* what it shows, it's an editor, not an inspector.

## Detector

🎯 **Flag occurrences of a condition.** Use when the job is "notice when X happens" (anomaly, edge, threshold). **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy) + [Observer](../part-c-design-patterns/c-03-behavioral.md#observer). *Looks like:* anomaly detectors; OpenCV edge detectors. **Keep it honest:** it raises a flag/event; *handling* the condition is a separate responder's job.

## Recognizer

🎯 **Identify a pattern/entity in input.** Use when you must name *what* something is (a token, a face, a phoneme). **DNA:** [Strategy](../part-c-design-patterns/c-03-behavioral.md#strategy). *Looks like:* ANTLR `Recognizer`; speech recognizers. **Keep it honest:** it identifies; it shouldn't consume the stream that downstream stages still need.

## Verifier

🎯 **Confirm a claim/signature/proof is valid.** Use when the question is "is this genuine?" and the answer is yes/no. **DNA:** [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification). *Looks like:* a JWT signature verifier. **Keep it honest:** verifying is *checking*, not *issuing* — the signer/minter is a different role entirely.

## Checker

🎯 **Enforce a set of correctness rules.** Use when many rules must all hold and violations must be listed. **DNA:** [Specification](../part-c-design-patterns/c-04-ddd-tactical-patterns.md#specification) + [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor). *Looks like:* the Rust borrow checker; type/spell checkers. **Keep it honest:** it *reports* violations; a checker that silently rewrites your code to "fix" them has stopped being a checker.

---

## 🎁 Takeaways

- **One rule binds the whole cluster: compute, don't mutate.** Analyzer reports, Verifier confirms, Inspector exposes, Differ emits, Solver/Optimizer/Planner *propose*. The instant one of them starts changing the world it was asked only to read, the title is lying — and lying titles rot into side-effect swamps.
- **Same family, different questions.** Analyzer = *what did I find* · Evaluator = *what's this expression worth* · Scorer = *how much* · Ranker/Comparator = *in what order* · Selector/Picker = *which one(s)* · Matcher/Recognizer = *what is it / does it fit* · Verifier/Checker = *is it valid* · Detector = *did it happen* · Solver/Optimizer/Planner = *what's the best answer/plan*. Pick the title that matches the question.
- **Comparator is the load-bearing primitive.** Rankers, sorts, and priority queues all stand on a pure, consistent, composable ordering; break its consistency and everything above it silently corrupts.
- **Split thinking from doing.** A Planner/Optimizer/Solver that also *executes* its own output is the cluster's cardinal smell — hand the plan to an [Orchestrator](d-01-execution-and-orchestration.md#orchestrator) and keep the compute role pure.
- **Next up:** roles that *hold* the many items these computations chew on — [Collection, Buffering & Structure](d-10-collection-buffering-and-structure.md) (Collector, Buffer, Queue, Index…).

---

[← Prev: Parsing, Encoding & Formatting](d-08-parsing-encoding-and-formatting.md) · **D · Lingo Concepts → Analysis, Decision & Computation** · [Next: Collection, Buffering & Structure →](d-10-collection-buffering-and-structure.md)
