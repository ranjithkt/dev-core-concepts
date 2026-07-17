---
concept: Runner
source: Forgejo Actions (Codeberg Documentation) + Forgejo runner repos on Codeberg
url: https://docs.codeberg.org/ci/actions/
hub_or_docs: codeberg
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Codeberg docs (docs.codeberg.org/ci/actions): "Actions is a continuous integration and
continuous delivery (CI/CD) feature that allows you to automate your build, test and
deployment pipelines in Forgejo, the software Codeberg uses. ... you can already connect
your own Runner to Codeberg. CI jobs will run on your machine ... The Runner does not need a
public IP address since it will connect to Codeberg and then wait for jobs to run."
"You can add Runners to your account, organization, or repository. Choosing where you
obtain the registration token will determine where your Runner will accept workflows from."

Real repos on codeberg.org:
- forgejo-contrib/delightful-forgejo lists "Forgejo Runner - supports LXC & Docker & shell".
- pierreprinetti/forgejo-hetzner-runner: "Deploy Forgejo Actions runners on Hetzner
  infrastructure" (README: "Spawn a new Forgejo runner ... register a runner").
- nico-the-tall/deploy2nekoweb: workflow file `.forgejo/workflows/deploy.yml` with
  `runs-on: forgejo-runner-local`.

Evidence for "Runner" (Codeberg/Forgejo hub): the same Runner-registers-then-polls-for-jobs
agent model as GitLab/GitHub, on a fourth hub. Also evidences "Workflow" (Forgejo workflow
YAML) and "Actions" on Codeberg. Forgejo is a hard fork of Gitea, so this lingo is shared
across the Gitea/Forgejo/Codeberg family.
