---
concept: Workflow
source: Argo Workflows (argoproj/argo-workflows) + Core Concepts docs
url: https://github.com/argoproj/argo-workflows
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

README: "Argo Workflows is an open source container-native workflow engine for
orchestrating parallel jobs on Kubernetes. Argo Workflows is implemented as a Kubernetes
CRD (Custom Resource Definition). Define workflows where each step is a container. Model
multi-step workflows as a sequence of tasks or capture the dependencies between tasks using
a directed acyclic graph (DAG)."

Core Concepts (argo-workflows.readthedocs.io): "The Workflow is the most important resource
in Argo Workflows and serves two important functions: (1) It defines the workflow to be
executed. (2) It stores the state of the workflow. Because of these dual responsibilities, a
Workflow should be treated as a 'live' object. It is not only a static definition, but is
also an 'instance' of said definition."
"The core structure of a Workflow spec is a list of templates and an entrypoint. templates
can be loosely thought of as 'functions' ... The entrypoint field defines what the 'main'
function will be."

Evidence for "Workflow": a declarative definition of a multi-step process (often a DAG)
PLUS a running instance/state of that process. Distinguished from "Pipeline" by emphasis on
branching/conditionals/state, and from "Orchestrator" (the engine that runs workflows).
Cousins: GitHub Actions `workflow` (.github/workflows/*.yml), AWS Step Functions state
machine, Temporal Workflows.
