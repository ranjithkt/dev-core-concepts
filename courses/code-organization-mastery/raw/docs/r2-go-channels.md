---
concept: Channel
source: Go channels (concurrency primitive)
url: https://go.dev/tour/concurrency/2
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Go channels (concurrency primitive)

**Concepts:** Channel

**Evidence:** Channels are typed conduits to send/receive values between goroutines with <- operator.

**Extract:**

> Channels are a typed conduit through which you can send and receive values with the channel operator, <-. Channels are like pipes: one goroutine puts data in, another takes it out. ch := make(chan User); go fetch(ch); user := <-ch. Coordinate concurrent goroutines by passing messages rather than sharing memory.
