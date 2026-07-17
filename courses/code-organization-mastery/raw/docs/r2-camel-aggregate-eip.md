---
concept: Aggregator, Filter
source: Apache Camel Aggregate EIP (camel.apache.org)
url: https://camel.apache.org/components/next/eips/aggregate-eip.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Apache Camel Aggregate EIP (camel.apache.org)

**Concepts:** Aggregator, Filter

**Evidence:** Stateful filter that collects+combines messages by correlation key via AggregationStrategy.

**Extract:**

> The Aggregator from the EIP patterns allows you to combine a number of messages into a single message. Use a stateful filter, an Aggregator, to collect and store individual messages until a complete set of related messages has been received. Then the Aggregator publishes a single message. Messages with the same correlation key are aggregated together using an AggregationStrategy.
