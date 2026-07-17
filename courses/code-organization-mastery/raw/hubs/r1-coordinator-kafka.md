---
concept: Coordinator
source: Apache Kafka — GroupCoordinator & TransactionCoordinator (apache/kafka)
url: https://github.com/apache/kafka/blob/trunk/core/src/main/scala/kafka/coordinator/transaction/TransactionCoordinator.scala
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

TransactionCoordinator.scala doc comment:
"Transaction coordinator handles message transactions sent by producers and communicate
with brokers to update ongoing transaction's status. Each Kafka server instantiates a
transaction coordinator which is responsible for a set of producers. Producers with
specific transactional ids are assigned to their corresponding coordinators; Producers
with no specific transactional id may talk to a random broker as their coordinators."

GroupCoordinator.scala doc comment:
"GroupCoordinator handles general group membership and offset management. Each Kafka server
instantiates a coordinator which is responsible for a set of groups. Groups are assigned to
coordinators based on their group names."

From DeepWiki (apache/kafka Group Coordinator Architecture):
"The Group Coordinator is a sharded, replicated state machine that manages group
membership, rebalancing, and metadata for all group types. It stores all state in the
`__consumer_offsets` topic ... Each partition is managed by a separate coordinator shard
running on the broker that leads that partition."

Evidence for "Coordinator": a component that manages agreement/consistency across many
distributed participants (members, offsets, or a two-phase-commit transaction). Named
"Coordinator" because its job is reaching/maintaining consensus & assignment, not doing the
domain work itself. Cousin: ZooKeeper (cluster coordination), tx coordinator (2PC).
