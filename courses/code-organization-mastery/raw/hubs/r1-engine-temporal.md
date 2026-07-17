---
concept: Engine
source: Temporal — durable execution platform (temporalio/temporal)
url: https://github.com/temporalio/temporal/
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"Temporal is a durable execution platform that enables developers to build scalable
applications without sacrificing productivity or reliability. The Temporal server executes
units of application logic called Workflows in a resilient manner that automatically
handles intermittent failures, and retries failed operations."

Repo topics (self-described role names): "cronjob-scheduler, distributed-cron,
distributed-systems, durable-execution, golang, microservice-framework,
microservice-orchestration, microservices-architecture, orchestrator, service-bus,
service-fabric, workflow-automation, workflow-engine, workflow-management,
workflow-management-system, workflows".

Stars ~21.5k. Primary language Go. Homepage https://docs.temporal.io

Evidence for "Engine": Temporal's server is a durable *execution* engine (event-sourced;
replays history to reconstruct state after a worker crash). The project self-tags with the
role names workflow-engine + orchestrator, showing the lingo is used interchangeably in
the wild for this class of component.
