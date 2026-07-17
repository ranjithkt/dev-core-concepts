---
concept: Pool
source: HikariCP — JDBC connection pool (brettwooldridge/HikariCP)
url: https://github.com/brettwooldridge/HikariCP
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

README: "HikariCP is a 'zero-overhead' production ready JDBC connection pool."
"maximumPoolSize: This property controls the maximum size that the pool is allowed to
reach, including both idle and in-use connections. ... When the pool reaches this size, and
no idle connections are available, calls to getConnection() will block for up to
connectionTimeout milliseconds before timing out."
"minimumIdle: This property controls the minimum number of idle connections HikariCP tries
to maintain in the pool."

Core architecture (DeepWiki): "HikariPool acts as the central orchestrator for lifecycle,
state management, and background tasks. ConcurrentBag implements a three-tier storage
strategy (thread-local cache, shared list, and handoff queue) to eliminate lock contention
during acquisition. ProxyConnection wraps physical JDBC connections."

Evidence for "Pool": a bounded set of reusable, expensive-to-create resources (DB
connections, threads, objects) that clients borrow and return, avoiding
create/destroy churn and capping concurrency. Key knobs: max size, min idle, borrow
timeout. Cousins: thread pool (ExecutorService), object pool, memory/buffer pool,
connection pools (c3p0, DBCP2). Smell: leaked/unreturned resources exhaust the pool.
