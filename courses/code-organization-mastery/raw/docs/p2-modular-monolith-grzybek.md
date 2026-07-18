# Extract — Kamil Grzybek: Modular Monolith: A Primer

Source URL: https://www.kamilgrzybek.com/blog/posts/modular-monolith-primer
Captured: 2026-07-17 (ET) via WebFetch. Real source. (Companion repo: Modular Monolith with DDD.)

## Definitions
- **Monolith** = a system that has **exactly one deployment unit**. "No less, no more." It says
  nothing about quality — a monolith can be well-designed and modular.
- **Modular Monolith** = an explicit name for a monolith *designed in a modular way*.
- A **module** must be: (a) **independent & interchangeable**, (b) **have everything necessary** to
  provide its functionality (separation by **business area**, not technical layer), and (c) have a
  **well-defined interface / contract** (public API; everything else encapsulated).

## Key points for the topology + layering taxonomy
- Module independence is governed by **number of dependencies, strength of dependencies, and
  stability of depended-on modules** (loose coupling, strong cohesion) — echoes the volatility /
  Dependency-Rule reasoning in v1 a-00/a-01/a-03.
- Modules are **business modules** grouping **Vertical Slices** (v1 a-02 #vertical-slice), not
  technical layers ("GUI module / data-access module" are technical, not business, modules).
- The module **contract** may be a synchronous facade (public method / REST) or a published
  **event** (async) — encapsulation is inseparable from modularity.
- Positioning: Modular Monolith is the recommended default before microservices (matches v1 a-04's
  "don't cargo-cult microservices; start modular monolith, extract under measured pressure").
  Additional canonical refs cited: Simon Brown "Modular Monoliths", Axel Fontaine "Majestic Modular
  Monoliths", Jimmy Bogard "Vertical Slice Architecture".
