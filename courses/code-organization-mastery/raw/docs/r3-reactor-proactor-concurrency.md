---
concept: Reactor / Proactor / Producer-Consumer (event demultiplexing + concurrency)
source: Wikipedia (Reactor), java-design-patterns.com (Reactor), POSA2 (Schmidt)
url: https://en.wikipedia.org/wiki/Reactor_pattern
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Reactor / Proactor / Producer-Consumer (→ course c-06)

Authoritative book: *Pattern-Oriented Software Architecture Vol.2: Patterns for Concurrent and Networked Objects* (Schmidt, Stal, Rohnert, Buschmann). Reactor described by Douglas C. Schmidt (1993), "Reactor – An Object Behavioral Pattern for Demultiplexing and Dispatching Handles for Synchronous Events."

## Reactor (verbatim) → c-06 #reactor
URL: https://en.wikipedia.org/wiki/Reactor_pattern
> "The reactor software design pattern is an event handling strategy that can respond to many potential service requests concurrently. The pattern's key component is an event loop, running in a single thread or process, which demultiplexes incoming requests and dispatches them to the correct request handler."
> Components: Handle (socket/fd), Demultiplexer (select/epoll/kqueue/IOCP), Dispatcher (event loop), Event Handler (per-request logic).
> "By default, a reactor does not use multi-threading but invokes a request handler within the same thread as the dispatcher."

## Proactor (verbatim) → c-06 #proactor
> "For particularly complex services, where synchronous and asynchronous demands must be combined, one other alternative is the proactor pattern. ... it still makes use of a reactor subcomponent to solve the problem of blocking IO."
> (Alibaba/Netty) "The event dispatcher has two design models: Reactor and Proactor. Reactor uses synchronous I/O, and Proactor uses asynchronous I/O." — Proactor dispatches on I/O *completion* (application initiates op, OS notifies on finish).

## Producer-Consumer → c-06 #producer-consumer
Decouples the rate of production from consumption via a bounded buffer/queue (Competing Consumers in EIP terms). High-performance lock-free variant: **LMAX Disruptor** (ring buffer, avoids lock contention vs. `java.util.concurrent.BlockingQueue`).

## Real-world exemplars
- Reactor: netty/netty (JVM, `NioEventLoopGroup` boss/worker reactors), Java NIO `Selector`, libuv (Node.js), Twisted (Python), ACE (C++).
- Proactor: Boost.Asio (C++), Windows I/O Completion Ports (IOCP).
- Producer-Consumer: LMAX-Exchange/disruptor, `java.util.concurrent` BlockingQueue, Go channels.
