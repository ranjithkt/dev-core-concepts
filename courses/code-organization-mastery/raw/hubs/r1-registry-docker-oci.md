---
concept: Registry
source: OCI Distribution Spec + distribution/distribution (OSS registry)
url: https://github.com/opencontainers/distribution-spec/blob/main/spec.md
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

OCI Distribution Spec: "The Open Container Initiative Distribution Specification ... defines
an API protocol to facilitate and standardize the distribution of content. ... The spec is
based on the specification for the Docker Registry HTTP API V2 protocol."
Definitions: "Registry: a service that handles the required APIs defined in this
specification; Client: a tool that communicates with Registries; Push: the act of uploading
Blobs and Manifests to a Registry; Pull: the act of downloading Blobs and Manifests from a
Registry; Blob: the binary form of content ... addressable by a Digest."
Endpoints incl. `GET /v2/`, `GET /v2/<name>/tags/list`, `GET/PUT /v2/<name>/manifests/<ref>`,
`POST /v2/<name>/blobs/uploads/`.

distribution/distribution README: "This repository's main product is the Open Source Registry
implementation for storing and distributing container images and other content using the OCI
Distribution Specification. ... It is a core library for many registry operators including
Docker Hub, GitHub Container Registry, GitLab Container Registry ... CNCF Harbor Project."

Evidence for "Registry" (GitHub hub, standardized): a network service that stores and serves
content-addressed artifacts (manifests + blobs) via a well-defined push/pull HTTP API. This
is the canonical, cross-vendor "Registry" — Gitea's registry (see r1-registry-gitea.md)
implements the same OCI spec. Cousins: npm registry, service registry (Consul catalog/Eureka),
Confluent Schema Registry.
