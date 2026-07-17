---
concept: Journal
source: Akka Persistence — event journal (doc.akka.io + akka/akka-core source)
url: https://doc.akka.io/libraries/akka-core/current/persistence-journals.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Akka event sourcing: "The events are persisted by appending to storage (nothing is ever
mutated) which allows for very high transaction rates and efficient replication. A stateful
actor is recovered by replaying the stored events to the actor, allowing it to rebuild its
state. This can be either the full history of changes or starting from a checkpoint in a
snapshot."

Journal plugin API (AsyncWriteJournal.scala, github.com/akka/akka-core):
"Plugin API: asynchronously writes a batch (Seq) of persistent messages to the journal. ...
Journals should aim to persist events in-order for a given persistenceId as otherwise in
case of a failure, the persistent state may end up being inconsistent. ... All PersistentRepr
of the AtomicWrite must be written to the data store atomically, i.e. all or none must be
stored."
Akka Persistence Cassandra: "The plugin uses Cassandra in a pure log-oriented way i.e. data
is only ever inserted but never updated ... an idealized journal is append-only: events are
never deleted."

Evidence for "Journal": an append-only, ordered log of events/changes used as the source of
truth for durable state and replay/recovery (event sourcing, write-ahead log). Closely
related to "Ledger" (a journal specialized for financial double-entry) and "Snapshot" (a
checkpoint that shortens replay). Cousins: WAL (Postgres write-ahead log), journaling
filesystems (ext4 journal), Kafka log.
