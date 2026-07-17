---
concept: Emitter, Listener
source: Node.js events docs source (nodejs/node)
url: https://github.com/nodejs/node/blob/main/doc/api/events.md
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Node.js events docs source (nodejs/node)

**Concepts:** Emitter, Listener

**Evidence:** Canonical source for the EventEmitter API (emit/on/once/prependListener).

**Extract:**

> Node.js events.md: 'emitters emit named events that cause Function objects (listeners) to be called.' Documents emitter.emit(eventName[, ...args]) (returns boolean if event had listeners), emitter.on(eventName, listener), emitter.once(...), emitter.prependListener(...).
