---
concept: Processor
source: Kafka Streams Processor API (Apache Kafka docs)
url: https://kafka.apache.org/documentation/streams/developer-guide/processor-api/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Kafka Streams Processor API (Apache Kafka docs)

**Concepts:** Processor

**Evidence:** Implement the Processor interface; process() per record; init()/ProcessorContext.forward().

**Extract:**

> The Processor API allows developers to define and connect custom processors and to interact with state stores. You can define a customized stream processor by implementing the Processor interface, which provides the process() API method. The Processor interface also has an init() method... The init() method passes in a ProcessorContext instance, which provides access to the metadata of the currently processed record.
