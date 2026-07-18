# Extract — Wikipedia: software architecture styles & patterns

Source URLs (both fetched 2026-07-17 ET via WebFetch; real sources):
- https://en.wikipedia.org/wiki/List_of_software_architecture_styles_and_patterns
- https://en.wikipedia.org/wiki/Architectural_pattern  (redirects to / renders "Software architecture")

## Styles vs patterns (the distinction the course needs)
- **Architecture style** = high-level structural organization; defines overall system organization,
  a vocabulary of component/connector types, and constraints on interactions. Most coarse-grained.
  Examples: Layered, Microservices, Event-Driven.
- **Architecture pattern** = reusable proven solution to a recurring *system-level* problem
  (structure, component interaction, quality attributes). Higher abstraction than design patterns.
  The style/pattern boundary is "sometimes blurry" (e.g., Circuit Breaker).

## List of architecture STYLES (Wikipedia)
Event-driven · Hexagonal (Ports and Adapters) · Layered · Microkernel · Pipes and Filters ·
Microservices · (Modular) monolithic · Service-oriented (SOA) · "Service-based" · Space-based.

## List of architecture PATTERNS (Wikipedia)
Inbox/outbox · Queue-Based Load Leveling (Storage-First) · Backends-for-Frontends (BFF) ·
Public vs Published Interfaces (Fowler) · Asynchronous messaging · Batch request · **Blackboard** ·
Circuit Breaker · **Client–server** · Competing Consumers · **Model–view–controller** ·
Claim-Check · **Peer-to-peer** · **Publish–subscribe** · Rate limiting · Request–response ·
Retry · **Rule-based** · Saga · Strangler fig · Throttling.

## Software-architecture page — decision-framing material
- **Quality attributes / -ilities** ("quality-driven"): fault-tolerance, backward compatibility,
  extensibility, reliability, maintainability, availability, security, usability, testability,
  performance, scalability, deployability, etc. = non-functional / architecturally-significant reqs.
- **Fitness functions** — "software architects should use fitness functions to continuously keep the
  architecture in check" (Ford/Richards, evolutionary architecture).
- **Architecture Decision Record (ADR)** — single record of a decision + technical/business
  rationale, kept in an accessible repository (wiki), a single source of truth.
- **Conway's Law** — organizations produce designs that copy their communication structures
  (Melvin Conway, 1967; popularized by Brooks). [v1 a-04 already invokes this.]
- **Client–server** cited as the canonical *architectural (strategic)* style example (Locality
  Criterion: can be expanded into non-client-server, e.g. adding peer-to-peer nodes).
- **Serverless / FaaS** — cloud paradigm shifting server management to provider; event-driven small
  task-specific functions (Function as a Service), pay-as-you-go, dynamic scaling.
- **4+1 view model** (Kruchten) and views (static/dynamic/deployment) — architecture documentation.
- **ATAM** (Architecture Tradeoff Analysis Method) — architecture evaluation technique.
- **Architecture erosion** — gap between intended and implemented architecture over time.
