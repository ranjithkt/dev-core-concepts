---
concept: Runner
source: GitLab Runner (GitLab Docs)
url: https://docs.gitlab.com/runner/
hub_or_docs: gitlab
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"GitLab Runner is an application that works with GitLab CI/CD to run jobs in a pipeline.
... GitLab Runner is the application that executes these tasks on computing infrastructure.
GitLab Runner connects to your GitLab instance and waits for CI/CD jobs. When a pipeline
runs, GitLab sends jobs to available runners. The runner executes the job and reports the
results back to GitLab."

Glossary from same docs:
- "Runner: A configured instance of GitLab Runner that can execute jobs."
- "Executor: The method GitLab Runner uses to execute jobs (Docker, Shell, Kubernetes,
  etc.)."

Execution flow (sequence): GitLabRunner POSTs /api/v4/jobs/request → receives job payload →
hands payload to an Executor → Executor clones sources + downloads artifacts → returns job
output/status → Runner updates GitLab.

Evidence for "Runner": the agent that pulls units of work from a queue/server and runs them
to completion in some environment, reporting status back. Note GitLab cleanly separates
Runner (the polling agent) from Executor (the environment/mechanism that actually runs the
job) — a textbook Runner-vs-Executor distinction. Cousins: GitHub Actions runner,
test runners (Jest/pytest/JUnit runner). Hub note: captured from GitLab's official docs.
