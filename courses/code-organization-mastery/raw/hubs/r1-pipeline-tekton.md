---
concept: Pipeline
source: Tekton — Pipelines (tektoncd/pipeline docs)
url: https://github.com/tektoncd/pipeline/blob/main/docs/pipelines.md
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"A `Pipeline` is a collection of `Tasks` that you define and arrange in a specific order of
execution as part of your continuous integration flow. Each `Task` in a `Pipeline`
executes as a `Pod` on your Kubernetes cluster. You can configure various execution
conditions to fit your business needs."

"## Configuring the `Task` execution order — You can connect `Tasks` in a `Pipeline` so
[they form a] Directed Acyclic Graph (DAG). Each `Task` in the `Pipeline` becomes a node on
the graph that can be connected with an edge so that one will run before another and the
execution of the `Pipeline` progresses to completion without getting stuck in an infinite
loop." (uses `runAfter` to order tasks)

Evidence for "Pipeline": same role name in the CI/CD domain — an ordered (DAG) arrangement
of discrete stages/Tasks executed to completion. Cross-domain confirmation that "Pipeline"
= ordered multi-stage execution container. Also GStreamer's `Pipeline` (media filter
graph, toplevel Bin owning clock + bus) — same lingo in the multimedia domain.
