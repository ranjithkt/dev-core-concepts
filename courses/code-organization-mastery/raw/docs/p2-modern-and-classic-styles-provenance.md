# Extract — Provenance roundup: modern & classic architecture styles

Captured: 2026-07-17 (ET). Every URL below was surfaced by a real WebSearch/WebFetch this session
(pages written to agent-tools tmp files where fetched). No URL is fabricated. This file confirms
completeness + canonical provenance for styles NOT already covered by the other p2-*.md extracts.

## Classic / interaction styles (Wikipedia canonical pages, confirmed)
- **Presentation-Abstraction-Control (PAC)** — hierarchical tree of agents, each a triad
  (presentation/abstraction/control) communicating only via control parts; interaction-oriented,
  contrast MVC. https://en.wikipedia.org/wiki/Presentation-abstraction-control
- **Data-Context-Interaction (DCI)** — separates domain **data** from **context** (use cases) and
  **interaction** (roles objects play at runtime). Reenskaug & Coplien.
  https://en.wikipedia.org/wiki/Data,_context_and_interaction
- **Naked Objects** — UI generated directly from domain objects; 1:1 UI↔domain mapping. Pawson PhD.
  https://en.wikipedia.org/wiki/Naked_objects
- **Actor model** — concurrent computation as independent actors communicating solely by async
  messages (no shared lock state). Hewitt 1973. https://en.wikipedia.org/wiki/Actor_model
- **Reactive systems** — responsive/resilient/elastic/message-driven. The Reactive Manifesto.
  https://www.reactivemanifesto.org/
- **Broker / Blackboard** — POSA (Buschmann et al., Pattern-Oriented Software Architecture Vol. 1,
  1996). Blackboard also listed at
  https://en.wikipedia.org/wiki/List_of_software_architecture_styles_and_patterns
- **Client–Server / Peer-to-Peer** — listed as architecture patterns on the Wikipedia list page
  (above); client-server used as the canonical "architectural style" example on the Software
  architecture page.

## Data / streaming architectures (confirmed)
- **Lambda Architecture** — batch layer + speed layer + serving layer over an immutable master
  dataset. Nathan Marz (2011). https://en.wikipedia.org/wiki/Lambda_architecture
- **Kappa Architecture** — single streaming layer over a replayable log; reprocess by replay. Jay
  Kreps, "Questioning the Lambda Architecture" (2014, oreilly.com). Summary:
  https://en.wikipedia.org/wiki/Lambda_architecture (Kappa section)
- **Data Mesh** — domain-oriented decentralized data ownership, data-as-a-product, self-serve data
  platform, federated computational governance. Zhamak Dehghani.
  https://martinfowler.com/articles/data-mesh-principles.html
  (origin: https://martinfowler.com/articles/data-monolith-to-mesh.html)

## Deployment / distribution topologies (confirmed)
- **Serverless / FaaS** — BaaS + ephemeral event-triggered Functions-as-a-Service; no always-on
  server. Mike Roberts. https://martinfowler.com/articles/serverless.html
- **Service Mesh** — infrastructure layer (sidecar proxies) for microservice cross-cutting concerns
  (discovery, traffic mgmt, mTLS, observability), configured as code (e.g. Istio).
  https://www.thoughtworks.com/radar/platforms/istio
- **Cell-Based Architecture** — partition a workload into isolated independent **cells** + a thin
  **cell router** + a control plane, to bound the scope of impact (bulkhead at workload scale).
  https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/what-is-a-cell-based-architecture.html
- **Micro-frontends** — "independently deliverable frontend applications composed into a greater
  whole." Cam Jackson / Thoughtworks. https://martinfowler.com/articles/micro-frontends.html
