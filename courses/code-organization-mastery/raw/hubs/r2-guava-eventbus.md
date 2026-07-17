---
concept: Bus, Publisher/Subscriber, Handler
source: Guava EventBus (google/guava wiki)
url: https://github.com/google/guava/wiki/EventBusExplained
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Guava EventBus (google/guava wiki)

**Concepts:** Bus, Publisher/Subscriber, Handler

**Evidence:** In-process publish-subscribe event bus; register subscribers; post events; DeadEvent.

**Extract:**

> EventBus allows publish-subscribe-style communication between components without requiring the components to explicitly register with one another. It is designed exclusively to replace traditional Java in-process event distribution using explicit registration. register(Object) so subscriber methods receive events; post(Object) dispatches; Subscriber method (@Subscribe) delivers posted events; unhandled events become DeadEvent.
