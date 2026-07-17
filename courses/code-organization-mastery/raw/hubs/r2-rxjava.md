---
concept: Observer-role, Stream, Publisher/Subscriber
source: RxJava (ReactiveX/RxJava)
url: https://github.com/ReactiveX/RxJava
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# RxJava (ReactiveX/RxJava)

**Concepts:** Observer-role, Stream, Publisher/Subscriber

**Evidence:** ReactiveX for the JVM: Observable/Flowable (Publisher) consumed by Observer/Subscriber.

**Extract:**

> RxJava is a Java VM implementation of Reactive Extensions: a library for composing asynchronous and event-based programs by using observable sequences. Type table: Flowable -> Publisher / Subscriber (backpressured); Observable -> ObservableSource / Observer (unbounded). Heavily influenced by the Reactive Streams specification.
