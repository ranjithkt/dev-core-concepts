---
source_url: https://en.wikipedia.org/wiki/Concurrency_pattern
captured_by: p2-taxonomy (deep-thinker-executor)
captured_at: 2026-07-17 (ET)
purpose: Concurrency patterns (family 5). The Wikipedia page is a stub citing POSA2 as canonical; the enumeration below is grounded in POSA2 (Schmidt/Stal/Rohnert/Buschmann, "Pattern-Oriented Software Architecture Vol 2: Patterns for Concurrent and Networked Objects", Wiley 2000) + Doug Lea "Concurrent Programming in Java".
canonical_refs:
  - https://en.wikipedia.org/wiki/Pattern-Oriented_Software_Architecture  (POSA series)
  - https://en.wikipedia.org/wiki/Active_object
  - https://en.wikipedia.org/wiki/Double-checked_locking
  - https://en.wikipedia.org/wiki/Read%E2%80%93write_lock_pattern
  - https://gobyexample.com/  (Go concurrency idioms: worker pools, fan-out/fan-in, pipelines)
---

# Wikipedia — Concurrency pattern (stub) + POSA2 canonical list

The Wikipedia stub confirms the category and cites POSA2 as the authoritative reference.
Canonical concurrency patterns (POSA2 "Patterns for Concurrent and Networked Objects" + Doug Lea + Go/Rust idioms):

## Service Access & Configuration / Event Handling (POSA2)
Wrapper Facade · Component Configurator · Interceptor · Extension Interface ·
Reactor (v1 c-06) · Proactor (v1 c-06) · Asynchronous Completion Token · Acceptor-Connector

## Synchronization (POSA2)
Scoped Locking · Strategized Locking · Thread-Safe Interface · Double-Checked Locking

## Concurrency (POSA2)
Active Object · Monitor Object · Half-Sync/Half-Async · Leader/Followers · Thread-Specific Storage

## Doug Lea / classic Java concurrency
Guarded Suspension · Balking · Read-Write Lock · Thread Pool (Worker) · Future/Promise ·
Fork-Join · Barrier · Latch (CountDownLatch) · Semaphore · Immutable Object · Copy-on-Write

## Go / Rust / modern idioms
Work Stealing · Fan-out/Fan-in · Pipeline (concurrency) · Worker Pool

## v1 dedup notes
- Reactor → v1 c-06 #reactor · Proactor → v1 c-06 #proactor · Producer-Consumer → v1 c-06 #producer-consumer.
- Actor is in v1 c-06 #actor (a concurrency model; kept there).
