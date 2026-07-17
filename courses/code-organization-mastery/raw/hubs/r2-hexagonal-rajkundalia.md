---
concept: Port, Adapter-role
source: Hexagonal demo (rajkundalia/hexagonal-architecture-demo)
url: https://github.com/rajkundalia/hexagonal-architecture-demo
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Hexagonal demo (rajkundalia/hexagonal-architecture-demo)

**Concepts:** Port, Adapter-role

**Evidence:** Primary ports (OrderUseCase) / secondary ports (OrderRepository); OrderController (primary adapter), OrderRepositoryAdapter (secondary adapter).

**Extract:**

> Primary Ports (OrderUseCase): Define what the application can do. Secondary Ports (OrderRepository): Define what the application needs from external services. Primary Adapters (OrderController): Drive the application (HTTP requests). Secondary Adapters (OrderRepositoryAdapter): Provide external services (database).
