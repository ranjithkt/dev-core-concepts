---
concept: Registry
source: Gitea Package Registry & Container Registry (Gitea Documentation)
url: https://docs.gitea.com/usage/packages/overview
hub_or_docs: gitea
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Gitea Package Registry overview: "Starting with Gitea 1.17, the Package Registry can be used
as a public or private registry for common package managers." Supported: Cargo (Rust), npm
(JS), Maven (Java), NuGet (.NET), PyPI (Python), Container (any OCI client), Go, Helm, RubyGems,
etc. "A package always belongs to an owner (a user or organisation), not a repository."

Gitea Container Registry: "Publish Open Container Initiative compliant images ... The
container registry follows the OCI specs and supports all compatible images like Docker and
Helm Charts. ... Images must follow this naming convention: {registry}/{owner}/{image}."
```
docker login gitea.example.com
docker push gitea.example.com/{owner}/{image}:{tag}
docker pull gitea.example.com/{owner}/{image}:{tag}
```

Evidence for "Registry" (Gitea hub): a central, named catalog/index of artifacts (packages,
container images) that clients publish to and resolve/pull from, keyed by a naming
convention. Cousins across hubs/docs: Docker Registry / OCI distribution, npm registry,
service registry (Eureka/Consul), schema registry (Confluent). Distinguish from "Catalog"
(discovery/governance metadata) and "Repository" (VCS or persistence abstraction).
