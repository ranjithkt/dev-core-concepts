---
concept: Port, Adapter-role, Facade-service
source: Hexagonal Spring reference (emedina/hexagonal-spring-ref-app)
url: https://github.com/emedina/hexagonal-spring-ref-app
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Hexagonal Spring reference (emedina/hexagonal-spring-ref-app)

**Concepts:** Port, Adapter-role, Facade-service

**Evidence:** Ports & Adapters: input/output ports + API adapter (primary) & persistence adapter (secondary); application-core = facade over domain.

**Extract:**

> A comprehensive reference implementation of the Hexagonal Architecture (Ports and Adapters) pattern using the Spring ecosystem. Input Ports (application-core/input-ports): defines interfaces for primary/driving adapters. Output Ports: defines interfaces for secondary/driven adapters to implement. API Adapter implements REST controllers as primary adapters.
