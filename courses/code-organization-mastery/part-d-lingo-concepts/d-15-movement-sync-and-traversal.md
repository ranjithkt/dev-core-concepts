---
title: "Movement, Sync & Traversal"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-15"
summary: "The mover-and-surveyor vocabulary — Fetcher, Syncer, Replicator, Crawler, Walker, Visitor, Pump — roles that relocate data across locations or walk a structure node by node."
---

[← Prev: Observation, Metrics & Reporting](d-14-observation-metrics-and-reporting.md) · **D · Lingo Concepts → Movement, Sync & Traversal** · [Next: Distribution & Routing →](d-16-distribution-and-routing.md)

# 🚚 Movement, Sync & Traversal

Part D's couriers, delivery trucks, and surveyors. Where `d-04` *transforms* data in place, this cluster **moves** it — pulling it down, pushing it out, keeping two copies in step — or **walks** a structure to touch every node. Picture the city's bike couriers (Fetcher, Downloader, Uploader, Pump), its logistics fleet keeping warehouses in sync (Syncer, Replicator, Mirror, Shadow), and its surveyors mapping every street (Crawler, Spider, Walker, Traverser, Visitor). The through-line: a mover promises to relocate bytes *faithfully* and a traverser promises to *visit* — a courier that starts rewriting your mail is no longer a courier.

## Telling the near-synonyms apart

- **Get vs put:** **Fetcher** grabs on demand (often into memory/cache); **Downloader** persists remote → disk; **Uploader** pushes local → remote.
- **Keeping copies in step:** **Syncer** *converges* two sides (diff → delta); **Replicator** streams one-way to replicas; **Mirror** holds a full read copy; **Shadow** clones *live traffic* to a throwaway target.
- **Covering a structure:** **Crawler** follows links to *discover*; **Spider** is a crawler that *extracts* structured data; **Walker** visits every node of a known shape in order; **Traverser** follows a *path/query* through a graph.

## Fetcher
🎯 **Retrieve data from a source on demand.** Reach for it when a caller needs a value *now* and shouldn't care whether it comes from cache, a DB, or a remote API. **DNA:** Proxy + Command. *Looks like:* `DataFetcher.fetch(key)`. **Keep it honest:** a Fetcher *gets* — if it also writes back or transforms, it's drifting into Repository/Service. *Exemplars:* GraphQL `DataFetcher`, `git fetch`, CPU prefetchers.

## Downloader
🎯 **Pull a remote resource down to local storage.** Use when the point is persistence to disk — files, media, artifacts — with resume and retry over a flaky link. **DNA:** Command. *Looks like:* `Downloader.download(url, dest)`. **Keep it honest:** it lands bytes on disk; parsing or installing them is a different job. *Exemplars:* `yt-dlp`, browser download managers.

## Uploader
🎯 **Push a local resource to a remote.** The mirror image of the Downloader — chunk, retry, and confirm the bytes landed on the far side. **DNA:** Command. *Looks like:* `Uploader.upload(path)`. **Keep it honest:** it moves bytes outward; it shouldn't own auth policy or business validation. *Exemplars:* S3 multipart uploader.

## Syncer
🎯 **Keep two locations in agreement.** Reach for it when both sides drift and you want them to *converge*: compute the diff between source and dest, then apply only the delta. **DNA:** Observer + Command. *Looks like:* `Syncer.reconcile(source, dest)`. **Keep it honest:** a Syncer converges state — if it starts transforming payloads it's a pipeline, not a Syncer. *Exemplars:* `rsync`, Dropbox sync.

```rust
/// Syncer: make `dest` match `source` by diffing, then applying the delta.
fn reconcile(source: &Snapshot, dest: &mut Store) -> Result<Delta> {
    let mut delta = Delta::default();
    for (key, src) in source.entries() {
        match dest.get(key) {
            Some(cur) if cur.hash == src.hash => {}                  // already in agreement
            Some(_) => delta.updates.push((key.clone(), src.clone())),
            None => delta.creates.push((key.clone(), src.clone())),
        }
    }
    for key in dest.keys() {
        if !source.contains(key) {
            delta.deletes.push(key.clone());                        // in dest, gone from source
        }
    }
    dest.apply(&delta)?;                                            // apply the delta in one pass
    Ok(delta)
}
```

## Replicator
🎯 **Copy state to replicas continuously.** Use for one-way, always-on propagation of a change stream to followers — not a converging two-way sync. **DNA:** Observer. *Looks like:* `Replicator.replicate(change)`. **Keep it honest:** one source of truth flows outward; replicas don't write back up the stream. *Exemplars:* Postgres replication, Kafka MirrorMaker.

## Mirror
🎯 **Maintain a full read copy of a source.** Reach for it when you want a complete standby duplicate — a whole registry or repo — rather than just a live change feed. **DNA:** Observer. *Looks like:* `Mirror.sync()`. **Keep it honest:** a mirror is read-only downstream; writes belong to the origin. **Name-clash:** the replication-for-safety sense here (a read copy), not a UI/graphics mirror. *Exemplars:* package/registry mirrors.

## Shadow
🎯 **Duplicate live traffic to a parallel target.** Use to dark-launch a new service: send it a copy of real requests, compare behavior, and throw the responses away. **DNA:** Proxy. *Looks like:* `ShadowProxy.forward(req)`. **Keep it honest:** shadow results never reach the user — the moment they do, it's a canary, not a shadow. **Name-clash:** replication-for-safety sense (shadow traffic), not a shadow DOM/object. *Exemplars:* traffic shadowing / dark launch.

## Crawler
🎯 **Walk links to discover and fetch resources.** Reach for it to explore an unknown, link-connected space, enqueuing what it finds as it goes. **DNA:** Iterator + Visitor. *Looks like:* `Crawler.crawl(seed_url)`. **Keep it honest:** it discovers and fetches; extracting *meaning* is the Spider's job. *Exemplars:* Googlebot, web crawlers.

## Spider
🎯 **Crawl a site extracting structured data.** A crawler with a purpose — follow pages *and* pull typed records out of them. **DNA:** Iterator + Visitor. *Looks like:* `class ProductSpider(Spider)`. **Keep it honest:** if it only downloads pages with no extraction, it's just a Crawler wearing a fancier name. *Exemplars:* Scrapy `Spider`.

## Walker
🎯 **Visit every node of a structure in order.** Use when the shape is already in hand — a tree or filesystem — and you want each node exactly once. **DNA:** Iterator + Visitor. *Looks like:* `walk(root, |node| …)`. **Keep it honest:** a Walker *drives* the traversal; the per-node *operation* belongs to a Visitor. **See:** built on [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator). *Exemplars:* Python `os.walk`, Go `filepath.Walk`.

## Traverser
🎯 **Navigate a graph along a path.** Reach for it when *edges and a query* decide where to go next — not a fixed pre-order over every node. **DNA:** Iterator + Visitor. *Looks like:* `g.traversal().out("knows")`. **Keep it honest:** it expresses *how to move*, delegating node work to a Visitor. **See:** built on [Iterator](../part-c-design-patterns/c-03-behavioral.md#iterator). *Exemplars:* Gremlin graph traversal.

## Visitor
🎯 **Apply an operation across a structure's nodes.** As a *role*, it's the "what to do at each node" that Walkers and Traversers carry; double-dispatch keeps node types and operations decoupled. **DNA:** [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor) (GoF). **Keep it honest:** the Visitor owns the *operation*, not the traversal *order* — don't fuse the two. **See:** full pattern → [c-03 Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor). *Exemplar:* Roslyn `CSharpSyntaxWalker`.

## Copier
🎯 **Duplicate an object or graph.** Use when you need an independent clone — deep or shallow — so mutating the copy can't reach back and touch the original. **DNA:** Prototype. *Looks like:* `deep_copy(obj)` / `obj.clone()`. **Keep it honest:** be explicit about depth — a "deep" Copier that quietly shares references is a bug in waiting. **See:** [Prototype](../part-c-design-patterns/c-01-creational.md#prototype). *Exemplars:* deep-copy utilities, `clone`.

## Migrator
🎯 **Move or upgrade data/schema across versions.** Reach for it to step a store from vN to vN+1 with ordered, repeatable, reversible changes. **DNA:** Command + Template Method. *Looks like:* `Migration.up()` / `Migration.down()`. **Keep it honest:** each migration is versioned and idempotent; an ad-hoc "just fix the data" script is not a Migrator. **See:** schema/data-mapping patterns in [c-05 enterprise patterns](../part-c-design-patterns/c-05-enterprise-patterns.md). *Exemplars:* Flyway, Alembic, Rails migrations.

## Shipper
🎯 **Forward logs/data to a collector.** Use at the edge to tail a source and stream records into a central pipeline, buffering across hiccups. **DNA:** Producer-Consumer. *Looks like:* `Shipper.ship(batch)`. **Keep it honest:** it moves and buffers; heavy parsing and enrichment belong downstream. *Exemplars:* Filebeat, Logstash shippers.

## Forwarder
🎯 **Relay data onward to another endpoint.** Reach for it when one hop needs to hand traffic to the next without interpreting it. **DNA:** Proxy. *Looks like:* `Forwarder.forward(packet)`. **Keep it honest:** a Forwarder passes through — the moment it rewrites content it's become a transformer. *Exemplars:* port forwarders, log/mail forwarders.

## Relay
🎯 **Pass messages between parties who can't connect directly.** Use as the neutral middle when NAT, firewalls, or trust boundaries block a direct path. **DNA:** Proxy. *Looks like:* `Relay.relay(from, to, msg)`. **Keep it honest:** a Relay bridges *reachability*, not semantics — it shouldn't grow into a broker with routing logic. *Exemplars:* TURN relay, mail relay, Nostr relay.

## Pump
🎯 **Actively move items from one side to another until drained.** Reach for it when *nobody else* drives the loop — the Pump pulls from a source and pushes to a sink on its own steam. **DNA:** Producer-Consumer. *Looks like:* `pump(src, dst)`. **Keep it honest:** a Pump *moves*; if it also decides routing or transforms items, split those responsibilities out. *Exemplars:* Windows message pump, IO pumps.

```rust
/// Pump: move items from `src` to `dst` until the source is drained.
fn pump<T>(src: &mut impl Source<T>, dst: &mut impl Sink<T>) -> Result<usize> {
    let mut moved = 0;
    while let Some(item) = src.next()? {   // pull one from the source end
        dst.push(item)?;                   // push it onward to the sink end
        moved += 1;
    }
    dst.flush()?;                          // nothing left upstream → flush and stop
    Ok(moved)
}
```

## Drainer
🎯 **Flush or evacuate items before shutdown.** Use during a graceful stop: refuse new work, let in-flight items finish or migrate, then exit clean. **DNA:** Command. *Looks like:* `Drainer.drain(timeout)`. **Keep it honest:** draining is bounded and one-way toward empty — it's not a pause you resume from. *Exemplars:* `kubectl drain`, connection draining.

## 🎁 Takeaways
- **Movers answer "get it from A to B"; traversers answer "visit everything in here."** Name the role after the job you're actually doing.
- **Direction and persistence disambiguate the couriers:** Fetcher (on demand, often in-memory) vs Downloader (→ disk) vs Uploader (→ remote).
- **Convergence style disambiguates the copies:** Syncer *converges* two sides, Replicator/Mirror copy *one-way*, Shadow clones *throwaway* traffic.
- **Separate the drive from the work:** Crawlers/Walkers/Traversers *move over* a structure; the per-node *operation* is a [Visitor](../part-c-design-patterns/c-03-behavioral.md#visitor).
- **Hold each role to its promise:** a Forwarder that rewrites payloads, a Mirror that accepts writes, or a Pump that makes routing decisions has outgrown its name — split it.

[← Prev: Observation, Metrics & Reporting](d-14-observation-metrics-and-reporting.md) · **D · Lingo Concepts → Movement, Sync & Traversal** · [Next: Distribution & Routing →](d-16-distribution-and-routing.md)
