---
concept: Aggregator
source: Aggregator EIP (enterpriseintegrationpatterns.com)
url: https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Aggregator EIP (enterpriseintegrationpatterns.com)

**Concepts:** Aggregator

**Evidence:** Combine related but individual messages so they can be processed as a whole.

**Extract:**

> How do we combine the results of individual, but related, messages so that they can be processed as a whole? Use a stateful filter, an Aggregator, to collect and store individual messages until a complete set of related messages has been received, then publish a single message distilled from the individual messages.
