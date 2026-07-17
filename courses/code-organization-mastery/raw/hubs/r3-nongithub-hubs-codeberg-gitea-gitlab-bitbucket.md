---
concept: Non-GitHub hub exemplars (pattern/style usage) + honest hub gap notes
source: Codeberg (forgejo), Gitea (gitea.com), GitLab (gitlab-org/gitlab), Bitbucket (atlassian-python-api)
url: https://codeberg.org/forgejo/forgejo
hub_or_docs: codeberg
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Non-GitHub Git hubs — real exemplars + gap notes

Purpose: satisfy the breadth-across-hubs requirement and document honestly where a hub is sparse for *canonical CS pattern* exemplars.

## Codeberg  (STRONG exemplar)
- **forgejo/forgejo** — https://codeberg.org/forgejo/forgejo · GPL-3.0-or-later · Go
  > "Painless self-hosted all-in-one software development service, including Git hosting, code review, team collaboration, package registry and CI/CD."
  Evidence: a full software forge (Go) — internally exhibits Repository, Service Layer, Middleware/Interceptor, Adapter (git backends), Event/Webhook (Observer/Pub-Sub), and Migration tooling (Strangler-style). A concrete non-GitHub-hosted exemplar for c-04 #repository, c-05 #service-layer, c-06 #pub-sub.
- Codeberg hosts many FOSS projects (KDE mirrors, etc.) governed by Codeberg e.V. nonprofit.

## Gitea
- Canonical source repo is hosted on **GitHub** (go-gitea/gitea, ~56,681 stars, MIT, Go) — but Gitea also self-hosts a public instance at **https://gitea.com** (e.g., gitea.com/gitea/go-sdk, gitea.com/gitea/tea CLI, gitea.com/gitea/act_runner).
  > "Painless self-hosted all-in-one software development service ... which can reuse GitHub Actions."
  Evidence: gitea.com/gitea/tea = a Command-pattern CLI; go-sdk = Client/Gateway adapter (c-02 #adapter, d-02 boundary roles). Gitea shares the same Repository/Service-Layer architecture as Forgejo.

## GitLab
- **gitlab-org/gitlab** — https://gitlab.com/gitlab-org/gitlab (GitLab FOSS is free software; EE proprietary). A very large Ruby on Rails monolith.
  Evidence: canonical **Active Record** usage at scale (Rails ORM), Service Objects (Service Layer), Sidekiq background workers (Producer-Consumer / Competing Consumers). Anchors c-05 #active-record, #service-layer, c-06 #producer-consumer.

## Bitbucket  (SPARSE — gap noted)
- Bitbucket (Atlassian) is a proprietary host and, per Wikipedia's comparison of source-code-hosting facilities, its free tier and open-FOSS canonical examples are limited ("Code ... is only for public open-source code, private repositories exist but are not officially permitted except as needed to support FLOSS projects").
- Closest verifiable, pattern-relevant anchor: **atlassian-api/atlassian-python-api** (mirrored/GitHub) wraps the Bitbucket Cloud REST API — a textbook **Gateway/Client + Adapter** (its `Repository`/`Bitbucket` classes). Bitbucket REST API docs: https://developer.atlassian.com/bitbucket/api/2/reference/resource/repositories
- **GAP NOTE:** No large, canonical, publicly browsable Bitbucket-hosted OSS repo was verified as a clean single-pattern exemplar. Bitbucket is therefore represented via its API surface (Gateway/Adapter role) rather than a hosted flagship repo. Recommend course authors treat Bitbucket coverage as "API-as-adapter" only.

## Overall hub-diversity gap summary (honest)
- **GitHub:** rich — nearly every canonical exemplar (iluwatar, Polly, akka.net, kubernetes, etc.).
- **Codeberg:** one strong flagship (forgejo/forgejo) usable across several concepts.
- **Gitea:** self-hosted instance gitea.com has real repos; primary source on GitHub.
- **GitLab:** gitlab-org/gitlab is a strong large-scale exemplar (Rails/AR/Sidekiq).
- **Bitbucket:** sparse for FOSS flagship repos → represented by API-wrapper (Gateway/Adapter) + official REST docs.
