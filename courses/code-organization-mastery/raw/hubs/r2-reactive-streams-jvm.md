---
concept: Publisher/Subscriber, Stream, Processor, Sink/Source, Observer-role
source: Reactive Streams (reactive-streams/reactive-streams-jvm)
url: https://github.com/reactive-streams/reactive-streams-jvm
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Reactive Streams (reactive-streams/reactive-streams-jvm)

**Concepts:** Publisher/Subscriber, Stream, Processor, Sink/Source, Observer-role

**Evidence:** Standard for async stream processing with non-blocking backpressure: Publisher, Subscriber, Subscription, Processor.

**Extract:**

> The purpose of Reactive Streams is to provide a standard for asynchronous stream processing with non-blocking backpressure. The interfaces to be provided by Reactive Stream implementations: 1. Publisher 2. Subscriber 3. Subscription 4. Processor. A fast data source must not overwhelm the stream destination.
