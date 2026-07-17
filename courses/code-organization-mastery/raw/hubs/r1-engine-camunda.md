---
concept: Engine
source: Camunda Platform 7 — Process Engine Architecture (camunda-docs-manual)
url: https://github.com/camunda/camunda-docs-manual/blob/7.23/content/introduction/architecture.md
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"**BPMN 2.0 Core Engine**: This is the core of the process engine. It features a
lightweight execution engine for graph structures (PVM - Process Virtual Machine), a
BPMN 2.0 parser which transforms BPMN 2.0 XML files into Java Objects and a set of BPMN
Behavior implementations (providing the implementation for BPMN 2.0 constructs such as
Gateways or Service Tasks)."

"Process Engine Public API: Service-oriented API allowing Java applications to interact
with the process engine. The different responsibilities of the process engine (i.e.,
Process Repository, Runtime Process Interaction, Task Management, ...) are separated into
individual services. The public API features a command-style access pattern: Threads
entering the process engine are routed through a Command Interceptor which is used for
setting up Thread Context such as Transactions."

"Job Executor: The Job Executor is responsible for processing asynchronous background work
such as Timers or asynchronous continuations in a process. ... the job executor is also
clustered and runs on each node. This way, there is no single point of failure as far as
the process engine is concerned."

From process-engine-concepts (7.17):
"The process engine is responsible for creating process instances and managing their
state. If you start a process instance which contains a wait state ... the process engine
must make sure that the state of the process instance is captured and stored inside a
database until the wait state is left."

Evidence for "Engine" role: a reusable, embeddable core that parses declarative
definitions into an internal graph and *executes* them, owning execution + state. Named
"Engine" precisely because it is the reusable execution core other code drives.
