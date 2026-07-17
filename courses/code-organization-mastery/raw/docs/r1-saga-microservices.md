---
concept: Saga
source: microservices.io (Chris Richardson) + Azure Architecture Center — Saga pattern
url: https://microservices.io/patterns/data/saga.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

microservices.io: "Implement each business transaction that spans multiple services as a
saga. A saga is a sequence of local transactions. Each local transaction updates the
database and publishes a message or event to trigger the next local transaction in the
saga. If a local transaction fails because it violates a business rule then the saga
executes a series of compensating transactions that undo the changes that were made by the
preceding local transactions."
"Choreography - each local transaction publishes domain events that trigger local
transactions in other services. Orchestration - an orchestrator (object) tells the
participants what local transactions to execute."

Azure Architecture Center: "Maintain data consistency in distributed systems by
coordinating a sequence of local transactions ... If a step fails, a series of compensating
transactions undoes the changes that the completed steps made."

Evidence for "Saga": a long-running, multi-step transaction across services, made reliable
via compensating actions rather than a distributed 2PC lock. Two flavors: choreography
(event-driven, no central controller) vs orchestration (a Saga Orchestrator/Manager drives
the flow). Implementations in the wild: MassTransit Saga State Machine (.NET), Axon
Framework (Java), Eventuate Tram Sagas, Temporal, Netflix Conductor.
