---
concept: Executor
source: Java ExecutorService (Oracle JDK docs) + Tokio async executor (Rust)
url: https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/util/concurrent/ExecutorService.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Java ExecutorService:
"An Executor that provides methods to manage termination and methods that can produce a
Future for tracking progress of one or more asynchronous tasks. ... Method submit extends
base method Executor.execute(Runnable) by creating and returning a Future that can be used
to cancel execution and/or wait for completion. ... Methods invokeAny and invokeAll perform
the most commonly useful forms of bulk execution."
"Upon termination, an executor has no tasks actively executing, no tasks awaiting
execution, and no new tasks can be submitted."
Backed by ThreadPoolExecutor: task queue + worker threads + rejection policy; "Separates
task submission from task execution."

Tokio (Rust async runtime):
"Tokio is a part of the Asynchronous Rust ecosystem and provides an executor for
asynchronous tasks ... It can also be multi threaded with work stealing thread pool ...
tokio::spawn will create a Tokio task to run a provided Future. Tokio implements a
cooperative event loop."

Evidence for "Executor": the component that actually RUNS submitted units of work (Runnables/
Futures/tasks), abstracting away the threads/scheduling behind them. Key promise: decouple
"what to run" (task) from "how/where it runs" (threads, pool, event loop). Cousins: Spark
executor, Airflow executor, GitLab Runner's Executor.
