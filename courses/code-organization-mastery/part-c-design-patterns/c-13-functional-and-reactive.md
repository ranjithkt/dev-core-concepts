---
title: "Functional & Reactive Patterns"
course: "Code Organization Mastery"
part: "C · Design Patterns"
lesson: "c-13"
summary: "The 31 functional and reactive patterns as a dictionary — from algebraic data types and the type-class ladder (Functor → Monad → Monoid) through function-level moves (currying, composition, transducers) to reactive streams, backpressure, and signals — each mapped to the force it tames and a real C#/Rust exemplar, with the scary Greek names demystified as 'laws some type already obeys.'"
---

[← Prev: Concurrency Patterns](c-12-concurrency-patterns.md) · **C · Design Patterns → Functional & Reactive Patterns** · [Next: Part D — What Is a Role Name? →](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)

# 🔗 Functional & Reactive Patterns

Every prior chapter in Part C arranged code in *space* or *time*; this one arranges it by **composition** — instead of wiring objects, you wire **pure functions and the algebraic laws that let them snap together**. Two lineages run through it and never overlap in v1: the **algebraic** side (Fantasy Land / Scala Cats / Haskell — functors, monads, monoids) and the **reactive** side (Reactive Streams / ReactiveX — values that arrive over time). This course speaks C#/Rust, so every entry shows an `Option`/`Result`/LINQ/`IObservable` you *already* use — the intimidating Greek names are just the laws those types quietly obey. (A monad really is "just a monoid in the category of endofunctors" — and now you never have to say that again. 🧙)

In [7-Lens](../00-start-here/00-03-the-decomposition-method.md) terms these are **Lens 6** tactics ("absorb the variation") where the variation is *how values are combined and sequenced*: how do I chain fallible steps, thread state without mutation, or react to a value that hasn't arrived yet. Only **three** entries get full code — [Either and Result](#either-and-result), [Function Composition](#function-composition), and [Observable and Reactive Streams](#observable-and-reactive-streams) — because if you can trace those, the other 28 are variations on *make a value, combine two values, or sequence effects*.

---

**🔤 Algebraic thinking — data as a closed set of shapes you can name and take apart.** The foundation: model the domain as sums (this *or* that) and products (this *and* that), then let the compiler prove you handled every case.

## Algebraic Data Type
🎯 **Model data as a closed set of variants — sums (or) and products (and).** Reach for it when a value has a fixed, known set of shapes you want the compiler to enumerate; skip it for open-ended, extensible hierarchies (that's subtyping). **DNA:** sum + product types — the "algebra" of data. *Looks like:* Rust `enum Shape { Circle(f64), Rect(f64, f64) }`, C# `abstract record` + sealed cases. **Pitfall:** faking an ADT as a class tree loses exhaustiveness checking. **See:** [Pattern Matching](#pattern-matching) · role [d-03 · State](../part-d-lingo-concepts/d-03-data-and-state.md).

## Pattern Matching
🎯 **Destructure a value and branch on its shape in one expression.** Reach for it to consume an ADT exhaustively; avoid deep nested matches when a polymorphic method reads clearer. **DNA:** the eliminator for a sum type — one arm per variant. *Looks like:* Rust `match`, C# `switch` expressions with patterns. **Pitfall:** a wildcard `_` arm silently swallows new variants — prefer exhaustive arms so adding a case is a compile error. **See:** [Algebraic Data Type](#algebraic-data-type).

## Option and Maybe
🎯 **Make "no value" a value the type system tracks — not a null landmine.** Reach for it wherever absence is legal; avoid wrapping things that are never empty (pure ceremony). **DNA:** a sum type `Some(T) | None`; the smallest [Functor](#functor)/[Monad](#monad). *Looks like:* Rust `Option<T>` (`map`, `and_then`, `?`), C# nullable + `Nullable<T>`. **Pitfall:** unwrapping without a fallback (`.unwrap()`) just relocates the null-pointer exception. **See:** [Either and Result](#either-and-result) · [Monad](#monad).

## Either and Result
🎯 **Errors as ordinary return values, not exceptions — success on one track, failure on the other.** Reach for it for recoverable, expected failures you want the caller forced to handle; keep `panic`/exceptions for truly unrecoverable bugs. **DNA:** an error-biased sum type; `Either<L, R>` (Haskell/Scala) is the same shape, `Result<T, E>` is Rust's name for it.

This is the "railway": success flows straight through, and the first error jumps to the error track and skips the rest.

```rust
use std::num::ParseIntError;

// Result<T, E> is a sum type — Ok(T) OR Err(E) — so the compiler forces
// both paths to be handled. No hidden control flow, no swallowed errors.
fn parse(s: &str) -> Result<i64, ParseIntError> {
    s.trim().parse::<i64>()
}

// `?` short-circuits on Err (early return); `map_err` reshapes the error type.
// Success stays on the main line; the first failure switches to the error track.
fn double_from_str(s: &str) -> Result<i64, String> {
    let n = parse(s).map_err(|e| format!("bad number: {e}"))?;
    Ok(n * 2)
}
```

**Pitfall:** stringly-typed errors lose structure — model errors as their own ADT (`thiserror` in Rust) so callers can match on them. **See:** [Option and Maybe](#option-and-maybe) · [Monad](#monad) · the error role [d-05 · Supervisor](../part-d-lingo-concepts/d-05-lifecycle-and-supervision.md).

---

**🪜 The type-class ladder — the abstractions that let you `map`, combine, and sequence *any* container.** Each rung adds one power over the one below: map a function in (Functor), apply a wrapped function (Applicative), sequence dependent steps (Monad); alongside them, ways to *combine* values (Semigroup/Monoid) and *walk* them (Foldable/Traversable). You already use these — they just weren't named.

## Functor
🎯 **Anything you can `map` over without changing its shape.** Reach for it to transform the *inside* of a container (list, option, future) while leaving the container structure intact. **DNA:** `map(f)` obeying identity + composition laws. *Looks like:* Rust `Option::map`/`Iterator::map`, C# LINQ `Select`. **Pitfall:** a "map" that changes length or drops elements isn't a lawful functor. **See:** [Applicative Functor](#applicative-functor) · [Monad](#monad).

## Applicative Functor
🎯 **Apply a wrapped function to wrapped arguments — combine *independent* effects.** Reach for it to run N independent fallible/async computations and gather results (validation that accumulates *all* errors); a step up from [Functor](#functor), below [Monad](#monad). **DNA:** `pure` + `ap`; effects don't depend on each other's values. *Looks like:* Scala Cats `mapN`, validation applicatives; in Rust, zipping `Option`s/`Result`s. **Pitfall:** using a monad where an applicative fits forces needless sequencing and stops error-accumulation. **See:** [Functor](#functor) · [Monad](#monad).

## Monad
🎯 **Sequence *dependent* effectful steps — each step's value feeds the next.** Reach for it when step 2 needs step 1's result and either might fail/be async/carry state; avoid the vocabulary when a plain `map` suffices. **DNA:** `pure` + `flatMap` (`bind`) obeying the monad laws. *Looks like:* Rust `Option::and_then`/`Result::and_then`/`?`, C# LINQ `SelectMany`, async/await itself. **Pitfall:** deeply nested `flatMap`s become "callback hell" — flatten with do-notation/`?`/query syntax. **See:** [Either and Result](#either-and-result) · [Reader Monad](#reader-monad).

## Monoid
🎯 **A type with an associative `combine` *and* an identity element.** Reach for it whenever you fold/aggregate a collection into one value (sum, concat, max, merged config) — it's what makes parallel/`reduce` safe. **DNA:** `combine` (associative) + `empty` (identity). *Looks like:* string concat with `""`, integer `+` with `0`, `HashMap` merge. **Pitfall:** picking the wrong identity (e.g. `0` for a product) silently corrupts the fold. **See:** [Semigroup](#semigroup) · [Foldable and Traversable](#foldable-and-traversable).

## Semigroup
🎯 **A [Monoid](#monoid) without the identity — just an associative `combine`.** Reach for it for things that combine but have no sensible "empty" (non-empty lists, `max` over a non-empty set). **DNA:** associative `combine`, no `empty`. *Looks like:* `NonEmptyList` merge, "keep the latest" combiners. **Pitfall:** if a true identity exists, you want the stronger [Monoid](#monoid) instead. **See:** [Monoid](#monoid).

## Foldable and Traversable
🎯 **Collapse a structure to a summary (fold), or walk it running an effect per element and turn it inside-out (traverse).** Reach for `fold` to aggregate; reach for `traverse` to turn a `List<Result<T>>` into a `Result<List<T>>` in one pass. **DNA:** Foldable = reduce via a [Monoid](#monoid); Traversable = `traverse`/`sequence` over an [Applicative](#applicative-functor). *Looks like:* Rust `Iterator::fold`, and `collect::<Result<Vec<_>, _>>()` (that's `sequence`). **Pitfall:** `traverse` short-circuits on the first `Err`/`None` — use validation applicatives to gather all failures. **See:** [Monoid](#monoid) · [Applicative Functor](#applicative-functor).

---

**🧰 The effect-monad zoo & optics — one shape (`flatMap`) specialized to thread an environment, a log, or state, plus tools to build and focus into immutable data.** These are common in Scala/Haskell and rarer in idiomatic Rust/C#, where the language often bakes the effect in (async, `?`) — but naming them tells you *what* effect is being threaded.

## Reader Monad
🎯 **Thread a read-only environment (config, deps) through a computation without passing it to every function.** Reach for it for dependency injection in pure code; in Rust/C# you usually just pass a `&Config` or use constructor injection instead. **DNA:** a function `Env -> A` given monadic sequencing. *Looks like:* Scala Cats `Reader`/`Kleisli`; the OO analog is dependency injection ([c-01](c-01-creational.md)). **Pitfall:** over-abstracting simple parameter passing. **See:** [Monad](#monad) · [Tagless Final](#tagless-final).

## Writer Monad
🎯 **Accumulate a side output (a log, a metric) alongside a result, as a value.** Reach for it to gather an audit trail purely; avoid it for high-volume logging (the accumulated [Monoid](#monoid) grows in memory). **DNA:** pairs a result with a [Monoid](#monoid)-combined log. *Looks like:* Scala Cats `Writer`; the pragmatic C#/Rust version is returning `(result, Vec<Event>)`. **Pitfall:** the log is a monoid — an unbounded one is a memory leak. **See:** [Monoid](#monoid) · [Effect](#effect).

## State Monad
🎯 **Thread mutable-looking state through pure functions as `State -> (Value, State)`.** Reach for it to model a stateful algorithm without real mutation; in Rust you'd typically take `&mut State` instead. **DNA:** a state-transition function with monadic sequencing. *Looks like:* Scala Cats `State`; the imperative analog is a struct with `&mut self` methods. **Pitfall:** heavy nesting is less readable than plain `&mut` in an impure language. **See:** [Monad](#monad) · role [d-03 · State](../part-d-lingo-concepts/d-03-data-and-state.md).

## Free Monad
🎯 **Describe a program as *data* (a tree of commands), then interpret it separately.** Reach for it to separate *what* to do from *how* (swap a real interpreter for a test one); it's heavyweight and rare outside Scala/Haskell. **DNA:** build an AST of operations; run it with one or more interpreters. *Looks like:* Cats `Free`; the pragmatic analog is the [Command](c-03-behavioral.md#command) + [Interpreter](c-03-behavioral.md#interpreter) patterns. **Pitfall:** boilerplate and indirection that rarely pays off in application code. **See:** [Tagless Final](#tagless-final).

## Tagless Final
🎯 **Encode an effectful DSL as an interface over an abstract effect type `F[_]`, not a data AST.** Reach for it as the lighter-weight alternative to [Free Monad](#free-monad) for "program to an abstract effect, choose the interpreter later." **DNA:** methods returning `F[A]`; instantiate `F` with a real or test monad. *Looks like:* Scala/Cats-Effect `trait Console[F[_]]`; the OO cousin is programming to an interface. **Pitfall:** needs higher-kinded types — awkward-to-impossible in C#/Rust. **See:** [Free Monad](#free-monad) · [Reader Monad](#reader-monad).

## Lens and Optics
🎯 **Composable getters/setters that focus on a piece deep inside an immutable structure and return an updated copy.** Reach for it to update nested immutable records without hand-writing "copy-with" chains. **DNA:** a `(get, set)` pair that composes; prisms focus into sum variants. *Looks like:* Scala Monocle, Haskell `lens`; C# `record with { ... }` covers the shallow case. **Pitfall:** overkill for shallow structures — `with`/spread is simpler. **See:** [Immutable Data](#immutable-data) · [Persistent Data Structure](#persistent-data-structure).

---

**🧩 Function-level patterns — treating functions themselves as the unit you build with.** Adapt arity (curry, partial), glue functions end-to-end (compose), and optimize their execution (memoize, trampoline, CPS, transduce).

## Currying
🎯 **Turn an N-argument function into a chain of single-argument functions.** Reach for it to specialize a general function by fixing arguments one at a time (enables [Partial Application](#partial-application) and clean [Composition](#function-composition)). **DNA:** `f(a, b) → f(a)(b)`. *Looks like:* Rust closures returning closures, C# `Func<A, Func<B, C>>`. **Pitfall:** deep currying hurts readability in languages without native support. **See:** [Partial Application](#partial-application) · [Function Composition](#function-composition).

## Partial Application
🎯 **Fix some of a function's arguments now, get a smaller function taking the rest.** Reach for it to pre-configure a callback/handler (bake in the logger, the config) without a wrapper class. **DNA:** bind arguments → a new function of lower arity. *Looks like:* Rust `move` closures capturing values, C# lambdas / `Func` returned pre-loaded. **Pitfall:** confusing it with [Currying](#currying) — currying is the *shape*, partial application is the *act of fixing args*. **See:** [Currying](#currying) · [Function Composition](#function-composition).

## Function Composition
🎯 **Glue small single-argument functions end-to-end into a pipeline — the FP answer to "arrange the steps."** Reach for it to build a transform from reusable pieces (`parse >> validate >> enrich`); it's the value-level cousin of the [Decorator](c-02-structural.md#decorator) chain. **DNA:** `compose(g, f)(x) = g(f(x))`; `pipe` is the left-to-right reading. Feeds naturally from [Currying](#currying) + [Partial Application](#partial-application).

```csharp
// pipe = left→right reading; compose = mathematical g∘f (g after f).
static Func<A, C> Pipe<A, B, C>(Func<A, B> f, Func<B, C> g)    => x => g(f(x));
static Func<A, C> Compose<A, B, C>(Func<B, C> g, Func<A, B> f) => x => g(f(x));

// Currying + partial application produce the pieces that composition glues:
Func<int, Func<int, int>> add = a => b => a + b;
var add5 = add(5);                 // partial application: fix the first arg
Func<int, int> timesTwo = x => x * 2;

var transform = Pipe(add5, timesTwo); // x → (x + 5) → *2
int y = transform(10);                // 30
```

> ⚠️ **Name-clash alert — "composition/pipeline" is overloaded.** This entry (`#function-composition`) is the **FP compose/pipe of pure functions**. That is **not** the concurrency [Pipeline](c-12-concurrency-patterns.md#pipeline) (concurrent staged workers), and **not** the EIP [Pipes and Filters](c-10-enterprise-integration-patterns.md#pipes-and-filters) (messages over channels). Same picture — boxes with arrows — three different jobs; link the right one.

**Pitfall:** composing functions with mismatched or effectful signatures needs a [Monad](#monad) (Kleisli composition), not plain `∘`. **See:** [Transducer](#transducer) · [Monad](#monad).

## Memoization
🎯 **Cache a pure function's output per input so repeat calls are free.** Reach for it for expensive, deterministic, frequently-repeated calls (parsing, DP subproblems); never for impure or rarely-repeated ones. **DNA:** referential transparency → a function *is* its input→output map. *Looks like:* a `HashMap` cache keyed by args; `once_cell`/`OnceLock` for the nullary case. **Pitfall:** unbounded cache = memory leak; keys must be hashable and truly identify the result. **See:** [Immutable Data](#immutable-data) · [Copy-on-Write](c-12-concurrency-patterns.md#copy-on-write).

## Trampoline
🎯 **Turn deep recursion into a loop over returned "next-step" thunks so the stack can't overflow.** Reach for it in languages without tail-call elimination (JVM, C#) when recursion depth is unbounded. **DNA:** each step returns *either* a result *or* a thunk for the next step; a driver loop runs them. *Looks like:* a `while` loop pumping `Done | More(thunk)`. **Pitfall:** allocates a closure per bounce — a plain loop is faster when you can write one. **See:** [Continuation Passing Style](#continuation-passing-style).

## Continuation Passing Style
🎯 **Pass "what to do next" as an explicit callback instead of returning.** Reach for it to make control flow first-class (implement generators, async, backtracking); it underlies how async/await desugars. **DNA:** every function takes a continuation `k` and calls it with its result. *Looks like:* callback-passing code; the compiler's async state machine. **Pitfall:** hand-written CPS is unreadable — it's a compilation target, not a style to write by hand. **See:** [Trampoline](#trampoline) · [Monad](#monad).

## Transducer
🎯 **Composable, collection-agnostic transformation steps that fuse into one pass — no intermediate collections.** Reach for it to combine map/filter/take *once* and apply the same pipeline to lists, streams, or channels. **DNA:** a reducing-function transformer; composition happens before you know the source. *Looks like:* Clojure transducers; Rust iterator adapters already fuse this way (lazy, no temporaries). **Pitfall:** in Rust/C#, lazy iterators/LINQ already give most of the benefit — don't reinvent it. **See:** [Function Composition](#function-composition) · [Foldable and Traversable](#foldable-and-traversable).

---

**🧊 Immutability — share safely by never mutating; update by producing a new value.** The value-semantics discipline that deletes whole classes of aliasing and concurrency bugs.

## Immutable Data
🎯 **Values that never change after construction — update by returning a copy.** Reach for it as the default for domain values, config, and anything shared across threads; relax only in a measured hot path. **DNA:** no in-place mutation; equality is by value. *Looks like:* Rust's move/borrow defaults + `#[derive(Clone)]`, C# `record` + `with`. **Pitfall:** naive deep-copy-on-every-edit is slow — that's exactly what [Persistent Data Structures](#persistent-data-structure) fix.

> 🔁 **Related, don't duplicate.** The *principle* lives in OOD as [Favor Immutability](../part-b-oo-foundations/b-08-laws-and-principles-catalog.md#favor-immutability); the *concurrency* payoff is the [Immutable Object](c-12-concurrency-patterns.md#immutable-object) pattern (safe sharing without locks). This entry is the **FP value-semantics** framing — the same idea seen through composition rather than threads.

**See:** [Persistent Data Structure](#persistent-data-structure) · [Lens and Optics](#lens-and-optics).

## Persistent Data Structure
🎯 **Immutable collections that share structure between versions, so "copy-with-change" is O(log n), not O(n).** Reach for it when you keep [Immutable Data](#immutable-data) but edit large collections often (undo stacks, snapshots, functional state). **DNA:** trees/tries with structural sharing; old versions stay valid. *Looks like:* Clojure/Scala vectors & maps, Rust's [`im`](https://docs.rs/im/) crate, C# `System.Collections.Immutable`. **Pitfall:** constant factors beat mutable structures for small/rarely-shared data — measure. **See:** [Immutable Data](#immutable-data) · [Copy-on-Write](c-12-concurrency-patterns.md#copy-on-write).

---

**📡 Reactive — values and effects that arrive over *time*.** Flip the iterator around: instead of *pulling* the next value, you *subscribe* and values are *pushed* at you — with operators to transform, combine, throttle, and (crucially) not drown under them.

## Observable and Reactive Streams
🎯 **A stream you subscribe to — "an async iterator that pushes" — composed with `map`/`filter`/`merge` instead of a pull loop.** Reach for it for event streams, UI input, and async data feeds; skip it for a single async value (a [Future/Promise](c-12-concurrency-patterns.md#future-and-promise) fits). **DNA:** push-based [Functor](#functor)/[Monad](#monad) over time; ReactiveX + the Reactive Streams spec standardize it.

```rust
use futures::stream::StreamExt;
use tokio::sync::mpsc;
use tokio_stream::wrappers::ReceiverStream;

// A reactive Stream = values arriving over time; compose with map/filter.
async fn pipeline() {
    // Bounded channel = backpressure: when the buffer fills, `send().await`
    // suspends the PRODUCER until the consumer drains it. Unbounded = OOM risk.
    let (tx, rx) = mpsc::channel::<i64>(16);

    tokio::spawn(async move {
        for i in 0..1000 {
            // awaits here when the buffer is full — the slow consumer throttles us.
            if tx.send(i).await.is_err() { break; }
        }
    });

    let mut out = ReceiverStream::new(rx)
        .map(|x| x * 2)
        .filter(|x| futures::future::ready(x % 3 == 0));

    while let Some(v) = out.next().await {
        let _ = v; // consume slowly → producer naturally slows down
    }
}
```

**Pitfall:** subscriptions that outlive their consumer leak; hot vs cold streams behave differently on late subscribers. **See:** [Backpressure](#backpressure) · role [d-06 · events & reactive](../part-d-lingo-concepts/d-06-events-and-reactive.md).

## Backpressure
🎯 **Let a slow consumer signal "slow down" so a fast producer can't overwhelm it.** Reach for it in every unbounded stream/queue (the failure mode is silent memory blowup then OOM); the fix is a *bounded* buffer + a policy. **DNA:** demand flows upstream (pull/credit), or bound + block/drop/sample. *Looks like:* the bounded `mpsc` in the snippet above, Reactive Streams `request(n)`, Rx `Buffer`/`Sample`. **Pitfall:** "just make the buffer unbounded" hides the problem until production. **See:** [Observable and Reactive Streams](#observable-and-reactive-streams) · concurrency [Pipeline](c-12-concurrency-patterns.md#pipeline).

## Debounce and Throttle
🎯 **Tame a firehose of events by *rate*: debounce waits for a quiet gap; throttle emits at most once per window.** Reach for debounce on "user stopped typing → search"; reach for throttle to cap scroll/resize/sensor floods. **DNA:** time-windowed filtering of an event stream. *Looks like:* Rx `Throttle`/`Debounce`, `tokio` timers gating a stream. **Pitfall:** the two are constantly confused — debounce can emit *nothing* during constant activity; throttle always emits at the cadence. **See:** [Backpressure](#backpressure) · [Observable and Reactive Streams](#observable-and-reactive-streams).

## Signal
🎯 **A time-varying value you read like a variable but that updates reactively, recomputing anything that depends on it.** Reach for it for derived UI/spreadsheet-style state (change an input → dependents refresh automatically). **DNA:** a cell + a dependency graph; the continuous "behavior" half of FRP (vs discrete event streams). *Looks like:* SolidJS/Leptos signals, `computed` values. **Pitfall:** dependency cycles or over-broad subscriptions cause redundant recomputation.

> ⚠️ **Name-clash alert — not an OS signal.** This `Signal` (`#signal`) is a **reactive, time-varying value** (FRP). It is **not** a Unix/POSIX process signal (`SIGTERM`, `SIGINT`) — that's an OS lifecycle/interrupt concept. For the role-name view of reactive vocabulary see [d-06 · events & reactive](../part-d-lingo-concepts/d-06-events-and-reactive.md).

**See:** [Effect](#effect) · [Observable and Reactive Streams](#observable-and-reactive-streams).

## Effect
🎯 **Make a side effect a first-class value you describe now and run later — so pure code stays pure.** Reach for it to keep I/O at the edges and make effects testable/composable; in reactive UIs, an "effect" is code that re-runs when its tracked [Signal](#signal)s change. **DNA:** a deferred description of a side effect (`IO<A>`), sequenced like a [Monad](#monad). *Looks like:* Cats-Effect `IO`, `createEffect` in reactive frameworks. **Pitfall:** running an effect at construction time defeats the purpose — describe, then execute at the boundary. **See:** [Signal](#signal) · [Writer Monad](#writer-monad).

---

**🧭 One more structure — navigating immutable data with a cursor.**

## Zipper
🎯 **A cursor into an immutable structure: a "focus" plus the context around it, so you can move and edit locally in O(1) without mutation.** Reach for it to walk/edit trees and lists purely (editors, undo, tree rewriting). **DNA:** `(focus, path-back-to-root)`; moving updates the pair. *Looks like:* Huet's zipper; a doubly-navigable position over a persistent structure. **Pitfall:** more machinery than a simple index — reserve it for genuinely nested, frequently-edited structures. **See:** [Persistent Data Structure](#persistent-data-structure) · [Lens and Optics](#lens-and-optics).

---

## 🎁 Takeaways

- **The scary names are just laws your types already obey.** You've used [Functor](#functor) (`map`), [Monad](#monad) (`?`/`and_then`/`await`), and [Monoid](#monoid) (`reduce` with an identity) for years. Naming them lets you *reach for the right power*: `map` when shape is preserved, `flatMap` when the next step depends on this one, `combine` when you're folding.
- **Model outcomes as data, not control flow.** [Option](#option-and-maybe) and [Either/Result](#either-and-result) turn "might be absent" and "might fail" into types the compiler forces you to handle — deleting null-pointer and swallowed-error bugs at the source.
- **Compose small pure pieces.** [Currying](#currying) + [Partial Application](#partial-application) + [Function Composition](#function-composition) (and [Transducers](#transducer)) are the FP equivalent of Part C's structural patterns — build a pipeline from reusable functions instead of a class hierarchy.
- **Immutability is the cheapest concurrency strategy there is.** [Immutable Data](#immutable-data) + [Persistent Data Structures](#persistent-data-structure) make sharing safe by construction — the same idea as OOD's [Favor Immutability](../part-b-oo-foundations/b-08-laws-and-principles-catalog.md#favor-immutability) and concurrency's [Immutable Object](c-12-concurrency-patterns.md#immutable-object).
- **Reactive is iteration turned inside-out — so bound it.** [Observables](#observable-and-reactive-streams) and [Signals](#signal) push values at you over time; every one of them needs [Backpressure](#backpressure) (or [Debounce/Throttle](#debounce-and-throttle)) or it becomes a silent OOM.
- **Mind the name-clashes.** FP [Function Composition](#function-composition) ≠ concurrency [Pipeline](c-12-concurrency-patterns.md#pipeline) ≠ EIP [Pipes and Filters](c-10-enterprise-integration-patterns.md#pipes-and-filters); and a reactive [Signal](#signal) is *not* an OS signal.

That closes the pattern catalog. 🎬 Parts A–C named the *moves* — how to layer a system, arrange objects, and compose functions and streams. **Part D changes the question entirely:** it stops asking "what pattern is this?" and starts asking "what do we *call* this part?" — the role-name vocabulary (Manager, Factory, Gateway, Pipeline, Channel…) that lets engineers say one word and mean a precise, shared thing.

[← Prev: Concurrency Patterns](c-12-concurrency-patterns.md) · **C · Design Patterns → Functional & Reactive Patterns** · [Next: Part D — What Is a Role Name? →](../part-d-lingo-concepts/d-00-what-is-a-role-name.md)
