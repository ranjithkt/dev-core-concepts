---
concept: Emitter, Listener
source: Node.js EventEmitter (nodejs.org)
url: https://nodejs.org/dist/latest/docs/api/events.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Node.js EventEmitter (nodejs.org)

**Concepts:** Emitter, Listener

**Evidence:** 'emitters' emit named events causing 'listeners' to be called; emitter.on()/emitter.emit().

**Extract:**

> Much of the Node.js core API is built around an idiomatic asynchronous event-driven architecture in which certain kinds of objects (called 'emitters') emit named events that cause Function objects ('listeners') to be called. All objects that emit events are instances of the EventEmitter class. eventEmitter.on() attaches listeners; emitter.emit(eventName, ...args) synchronously calls each listener.
