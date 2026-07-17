---
concept: Pipeline
source: Bitbucket Pipelines (Atlassian Support — Bitbucket Cloud)
url: https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/
hub_or_docs: bitbucket
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"Bitbucket Pipelines is an integrated CI/CD service built into Bitbucket Cloud. It allows
you to automatically build, test, and even deploy your code based on a configuration file
in your repository. ... A pipeline is defined using a YAML file called
`bitbucket-pipelines.yml`, which is located at the root of your repository."

Step options: "The `step` option is used to define a build execution unit. Steps are
executed in the order that they appear in the bitbucket-pipelines.yml file. ... Each step in
your pipeline will start a separate Docker container to run the commands configured in the
`script` option."

Stage options: "Stages allow you to group pipeline steps with shared properties."
Parallel: "Parallel steps allow you to group pipeline steps that can run at the same time
(concurrently) to reduce build time."

Evidence for "Pipeline" (Bitbucket hub): third independent hub using the exact "Pipeline"
lingo for an ordered sequence of steps/stages executed to build/test/deploy. Reinforces
cross-hub ubiquity of Pipeline (GitHub Actions, GitLab CI, Bitbucket Pipelines, Tekton).
Naming-variant note: Bitbucket "step"/"stage" vs GitLab "job"/"stage" vs Tekton "Task".
