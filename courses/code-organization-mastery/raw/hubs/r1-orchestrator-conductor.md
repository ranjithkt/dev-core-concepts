---
concept: Orchestrator
source: Netflix Conductor (conductor-oss/conductor) + Netflix TechBlog
url: https://github.com/conductor-oss/conductor
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

From README (conductor-oss/conductor):
"Conductor is an open-source, durable workflow engine built at Netflix for orchestrating
microservices, AI agents, and durable workflows at internet scale. ... Orchestration is
separated from [business] logic — determinism is architectural, not developer discipline."

From Netflix TechBlog (https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40):
"We built Conductor 'as an orchestration engine' to address the following requirements ...
At the heart of the engine is a state machine service aka Decider service. As the workflow
events occur (e.g. task completion, failure etc.), Decider combines the workflow blueprint
with the current state of the workflow, identifies the next state, and schedules
appropriate tasks and/or updates the status of the workflow."

"Tasks, implemented by worker applications, communicate via the API layer. Workers ... are
intended to be idempotent stateless functions. The polling model allows us to handle
backpressure on the workers ..."

Evidence for "Orchestrator": a central component that *directs* other services/workers —
it holds the flow blueprint + current state and decides what runs next (command/control),
contrasted with choreography. "Microservices orchestrator" is the exact term used.
