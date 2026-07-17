---
concept: Resilience & Integration patterns (Circuit Breaker, Bulkhead, Retry, Throttling, ACL, Sidecar, Ambassador, Strangler Fig) + CQRS/Event Sourcing/Saga
source: Microsoft Learn — Azure Architecture Center: Cloud Design Patterns
url: https://learn.microsoft.com/en-us/azure/architecture/patterns/
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Microsoft Cloud Design Patterns (→ course c-07, parts of c-06)

Authoritative, vendor-maintained catalog of cloud/distributed-system patterns with reliability/security/performance pillar tags.

## Verbatim table extracts
- **Anti-Corruption Layer** (https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer): "Implement a façade or adapter layer between a modern application and a legacy system. ... Eric Evans first described this pattern in Domain-Driven Design." → c-07 #anti-corruption-layer
- **Bulkhead** (https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead): "Isolate elements of an application into pools so that if one fails, the others continue to function. ... also known as a cell-based architecture." → c-07 #bulkhead
- **Circuit Breaker** (https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker): "Handle faults that might take a variable amount of time to fix when an application connects to a remote service or resource." → c-07 #circuit-breaker
- **Retry** (https://learn.microsoft.com/en-us/azure/architecture/patterns/retry): "Enable applications to handle anticipated temporary failures by retrying failed operations." → c-07 #retry-and-backoff
- **Throttling** (https://learn.microsoft.com/en-us/azure/architecture/patterns/throttling): "Control the consumption of resources from applications, tenants, or services." → c-07 #rate-limiter
- **Sidecar** (https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar): "Deploy components into a separate process or container to provide isolation and encapsulation." → c-07 #sidecar
- **Ambassador** (https://learn.microsoft.com/en-us/azure/architecture/patterns/ambassador): "Create helper services that send network requests on behalf of a consumer service or application." → c-07 #ambassador
- **Strangler Fig** (https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig): "Incrementally migrate a legacy system by gradually replacing pieces of functionality with new applications and services." → c-07 #strangler-fig
- **CQRS** (https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs): "Separate operations that read data from those that update data by using distinct interfaces." → c-06 #cqrs / a-02 #cqrs
- **Event Sourcing** (https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing): "Use an append-only store to record a full series of events that describe actions taken on data in a domain." → c-06 #event-sourcing
- **Saga** (referenced): "Build Saga on Compensating Transaction to maintain data consistency across services when a distributed operation fails partway through." → c-06 #saga

## Combination guidance (verbatim)
> "Pair Retry with Circuit Breaker so that an application retries transient faults but stops retrying when a fault persists."
> "Combine Queue-Based Load Leveling with Competing Consumers to buffer load and then scale the processing of that load."

Microservices-specific catalog: https://learn.microsoft.com/en-us/azure/architecture/microservices/design/patterns
> "Bulkhead isolates critical resources ... prevents a single workload or service from consuming all resources. This pattern increases workload resiliency by preventing one service from causing cascading failures."

Real-world exemplars: App-vNext/Polly (.NET), resilience4j/resilience4j (Java), Netflix/Hystrix (legacy). See hubs extract.
