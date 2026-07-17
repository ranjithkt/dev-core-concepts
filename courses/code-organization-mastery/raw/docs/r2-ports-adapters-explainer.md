---
concept: Port, Adapter-role
source: Ports & Adapters explained (DEV Community)
url: https://dev.to/rafaeljcamara/ports-and-adapters-hexagonal-architecture-547c
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Ports & Adapters explained (DEV Community)

**Concepts:** Port, Adapter-role

**Evidence:** Ports are interfaces defined by the hexagon; driver vs driven ports; adapters bridge actors to ports.

**Extract:**

> Ports are interfaces defined by the hexagon. Adapters outside the hexagon implement these interfaces (for driven ports) or consume them (for driving ports). Driver ports are used to call the use cases; driven ports represent the contract that stores/retrieves objects from a database. Adapters are the middle elements between the actors and the ports.
