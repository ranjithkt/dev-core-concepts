# Extract — Martin Fowler / Unmesh Joshi: Catalog of Patterns of Distributed Systems

Source URL: https://martinfowler.com/articles/patterns-of-distributed-systems/
Captured: 2026-07-17 (ET) via WebFetch. Real source. (Book: Patterns of Distributed Systems, 2023.)

## Why captured
Provenance for the **Primary-Replica / Leader-Follower** style and for distributed-topology
cross-references. These are mostly *implementation* patterns for distributed data systems (owned in
Part C messaging/concurrency or a future distributed-systems reference), not Part-A layering — cited
here to confirm completeness and to mark cross-reference ownership.

## Catalog (summaries)
- **Leader and Followers** — a single server coordinates replication across a set of servers
  (canonical "primary-replica" / master-slave structure).
- **HeartBeat** — periodic liveness message among servers. (Role name → d-05 #watchdog/#monitor.)
- **Write-Ahead Log (WAL)** — persist every state change as a command to an append-only log
  (substrate of Event Sourcing). **Segmented Log**, **Low/High-Water Mark** ride along.
- **Majority Quorum** — require a majority for every decision (avoid split-brain).
- **Consistent Core** — a small strongly-consistent cluster coordinates a larger data cluster.
- **Emergent Leader** — order nodes by age to pick a leader without explicit election.
- **Lease**, **Generation Clock**, **Lamport/Hybrid Clock**, **Version Vector/Versioned Value** —
  time & ordering.
- **Fixed Partitions**, **Key-Range Partitions** — sharding substrate (cross-ref a-07 sharded/geode).
- **Gossip Dissemination**, **Idempotent Receiver**, **Two-Phase Commit**, **Follower Reads**,
  **Request Batch/Pipeline/Waiting List**, **Single-Socket Channel**, **Singular Update Queue**,
  **State Watch**, **Replicated Log**, **Paxos**.
