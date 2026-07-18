---
source_urls:
  - https://reactivex.io/documentation/operators.html
  - https://github.com/fantasyland/fantasy-land
  - https://www.reactive-streams.org/
captured_by: p2-taxonomy (deep-thinker-executor)
captured_at: 2026-07-17 (ET)
purpose: Ground the Functional/Reactive family (family 6). ReactiveX = reactive operator vocabulary (debounce/throttle/backpressure via observables); Fantasy Land = canonical JS spec for algebraic structures (Functor/Applicative/Monad/Monoid); Reactive Streams = backpressure spec.
---

# ReactiveX operators + Fantasy Land algebra + Reactive Streams (functional/reactive grounding)

## ReactiveX (reactivex.io/documentation/operators.html) — operator categories captured
- Creating: Create, Defer, Empty/Never/Throw, From, Interval, Just, Range, Repeat, Start, Timer
- Transforming: Buffer, FlatMap, GroupBy, **Map**, **Scan**, Window
- Filtering: **Debounce**, Distinct, ElementAt, **Filter**, First, Last, **Sample** (throttle), Skip, Take
- Combining: CombineLatest, Join, **Merge**, StartWith, Switch, **Zip**
- Error handling: Catch, Retry
- Utility: Delay, Do, ObserveOn/SubscribeOn (schedulers), Timeout, Timestamp
- Backpressure operators (documented on reactivex.io/documentation/operators/backpressure.html)
→ Grounds: Observable/Reactive Streams, Debounce/Throttle (FRP), Backpressure, Signal, Map/Filter/Reduce pipeline.

## Fantasy Land (github.com/fantasyland/fantasy-land) — "Specification for interoperability of common algebraic structures in JavaScript"
Canonical algebra hierarchy (spec headings): Setoid, Ord, Semigroupoid, Category, Semigroup, **Monoid**,
Group, **Functor**, Contravariant, **Apply**, **Applicative**, Alt, Plus, Alternative, **Foldable**,
Traversable, **Chain**, ChainRec, **Monad**, Extend, Comonad, Bifunctor, Profunctor.
→ Grounds: Functor, Applicative, Monad, Monoid, Foldable/Traversable, and the derived Reader/Writer/State/Either/Maybe monads.

## Reactive Streams (reactive-streams.org)
Standard for asynchronous stream processing with non-blocking **backpressure** (Publisher/Subscriber/Subscription/Processor).
→ Grounds: Backpressure, Reactive Streams.

## Other canonical FP-pattern sources (stable, well-known)
- Currying / Partial Application: https://en.wikipedia.org/wiki/Currying
- Memoization: https://en.wikipedia.org/wiki/Memoization
- Continuation / CPS: https://en.wikipedia.org/wiki/Continuation-passing_style
- Trampoline: https://en.wikipedia.org/wiki/Trampoline_(computing)
- Lens / Optics: https://hackage.haskell.org/package/lens
- Free Monad / Tagless Final: https://typelevel.org/cats/ (Cats) — datatypes & type-class encodings
- Transducer: https://clojure.org/reference/transducers
- Persistent data structure: https://en.wikipedia.org/wiki/Persistent_data_structure
