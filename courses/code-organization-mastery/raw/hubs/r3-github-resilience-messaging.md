---
concept: Resilience + messaging/concurrency real-world exemplars
source: GitHub — Polly, resilience4j, Hystrix, akka.net, orleans, EventStore, MassTransit
url: https://github.com/App-vNext/Polly
hub_or_docs: github
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# GitHub — Resilience (c-07) & Messaging/Concurrency (c-06) exemplars

## App-vNext/Polly  (→ c-07 Circuit Breaker, Retry, Timeout, Bulkhead, Rate Limiter)
URL: https://github.com/App-vNext/Polly · .NET Foundation project
> "Polly is a .NET resilience and transient-fault-handling library that allows developers to express resilience strategies such as Retry, Circuit Breaker, Hedging, Timeout, Rate Limiter and Fallback in a fluent and thread-safe manner."
> Circuit-breaker family: "When a system is seriously struggling, failing fast is better than making users/callers wait. ... Breaks the circuit (blocks executions) for a period, when faults exceed some pre-configured threshold."

## resilience4j/resilience4j  (→ c-07 Circuit Breaker, Rate Limiter, Retry, Bulkhead, Timeout)
URL: https://github.com/resilience4j/resilience4j · Stars: ~10,684 · Java · Apache-2.0 · Topics: bulkhead, circuitbreaker, metrics, rate-limiter, resilience, retry
> "Resilience4j is a lightweight fault tolerance library designed for functional programming. ... provides higher-order functions (decorators) to enhance any functional interface ... with a Circuit Breaker, Rate Limiter, Retry or Bulkhead."
> Modules: resilience4j-circuitbreaker, -ratelimiter, -bulkhead, -retry, -timelimiter, -cache. States: CLOSED / OPEN / HALF-OPEN.

## Netflix/Hystrix  (→ c-07 Circuit Breaker, Bulkhead — historical)
URL: https://github.com/Netflix/Hystrix
> "Hystrix is a latency and fault tolerance library designed to isolate points of access to remote systems ... stop cascading failure and enable resilience... Thread and semaphore isolation with circuit breakers."
> "We intend to ... leverage open and active projects like resilience4j for new internal projects. We are beginning to recommend others do the same." (Hystrix in maintenance mode — note the migration story for the course.)

## akkadotnet/akka.net  (→ c-06 Actor, Event Sourcing, CQRS; d-05 Supervisor)
URL: https://github.com/akkadotnet/akka.net
> "Canonical actor model implementation for .NET ... built on top of the .NET Common Language Runtime. ... actors only process messages one-at-a-time ... FIFO order ... automatically thread-safe. ... Akka.Persistence natively supports event sourcing. Akka.Persistence.Query can be used to compute CQRS-style projections..."

## dotnet/orleans  (→ c-06 Actor — virtual actors)
URL: https://github.com/dotnet/orleans
> "Orleans ... introduced the Virtual Actor Model ... The main component of the runtime is the *silo*, which is responsible for hosting grains. ... silos coordinate ... to distribute work, detect and recover from failures."

## Other c-06 exemplars (verified names)
- EventStore/EventStore — purpose-built append-only event-sourcing database (#event-sourcing).
- AxonFramework/AxonFramework — Java CQRS + Event Sourcing framework (#cqrs, #event-sourcing).
- MassTransit/MassTransit — .NET message bus over RabbitMQ/Azure Service Bus (#message-bus, #saga).
- debezium/debezium — CDC platform commonly used to implement the transactional **Outbox** (#outbox).
- LMAX-Exchange/disruptor — lock-free ring buffer for Producer-Consumer (#producer-consumer).
- netty/netty — Reactor-pattern event loops (#reactor).
