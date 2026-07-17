---
concept: Cache
source: Caffeine (ben-manes/caffeine wiki) + Redis/Ehcache comparisons
url: https://github.com/ben-manes/caffeine/wiki/Eviction
hub_or_docs: github
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Caffeine Eviction wiki: "Caffeine provides three types of eviction: size-based eviction,
time-based eviction, and reference-based eviction."
```
LoadingCache<Key, Graph> graphs = Caffeine.newBuilder()
    .maximumSize(10_000)
    .expireAfterWrite(10, TimeUnit.MINUTES)
    .build(key -> createExpensiveGraph(key));
```
Efficiency wiki: "Caffeine uses the Window TinyLfu policy due to its high hit rate and low
memory footprint." (contrasted with LRU, ARC, LIRS).

Comparison sources: "A cache is a reserved storage location that collects temporary data to
help ... load faster. The data stored in a cache might be the result of an earlier
computation or a copy of data stored elsewhere. A cache hit occurs when the requested data
can be found in a cache, while a cache miss occurs when it cannot." Redis = distributed
in-memory store used as cache (LRU/LFU eviction); Ehcache = in-process cache, Hibernate's
default; Caffeine = high-performance local cache (Guava successor, default in Spring 5+).

Evidence for "Cache": a component storing a transient copy of expensive-to-recompute or
remote data, keyed for fast lookup, with an eviction policy (size/time/reference) and
hit/miss semantics. Two-level caching (Caffeine in front of Redis) is a common pattern.
Smell: caching mutable data without invalidation → stale reads.
