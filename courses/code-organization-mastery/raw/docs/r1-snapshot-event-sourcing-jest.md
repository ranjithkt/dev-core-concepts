---
concept: Snapshot
source: Event-sourcing snapshotting (eventsourcing.readthedocs.io + KloudVin) + Jest snapshot testing
url: https://eventsourcing.readthedocs.io/en/v5.0.0/topics/snapshotting.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Event sourcing (eventsourcing lib): "Snapshots provide a fast path for obtaining the state
of an entity or aggregate that skips replaying some or all of the entity's events. ... a
snapshotting policy can take snapshots whenever a particular condition occurs, for example
after every ten events."
KloudVin: "Snapshots cap [replay] cost: periodically persist the aggregate's materialized
state at a known version, then load snapshot + events after the snapshot version. ...
Snapshots are a cache, never the source of truth. You must be able to delete every snapshot
and rebuild from events with zero data loss ... Version your snapshot schema."

Jest snapshot testing: "A typical snapshot test case renders a UI component, takes a
snapshot, then compares it to a reference snapshot file stored alongside the test. The test
will fail if the two snapshots do not match: either the change is unexpected, or the
reference snapshot needs to be updated."

Evidence for "Snapshot": a captured point-in-time copy of state used to (a) shortcut
expensive reconstruction (event-sourcing/actor snapshot, VM/DB snapshot) or (b) detect drift
from a known-good baseline (Jest snapshot testing). Key promise: immutable, versioned,
disposable checkpoint. Ties to "Journal"/"Ledger" (snapshot = checkpoint over an append-only
log). SMELL: treating a stale snapshot as source of truth → silent corruption.
