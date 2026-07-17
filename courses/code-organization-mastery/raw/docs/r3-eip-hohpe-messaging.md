---
concept: Messaging patterns (Pub/Sub, Message Bus, Message Channel, Producer-Consumer/Competing Consumers)
source: Gregor Hohpe & Bobby Woolf — Enterprise Integration Patterns
url: https://www.enterpriseintegrationpatterns.com/
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Enterprise Integration Patterns (Hohpe/Woolf) — (→ course c-06)

Book anchor: *Enterprise Integration Patterns: Designing, Building, and Deploying Messaging Solutions* (Addison-Wesley, 2003), ISBN 0-321-20068-3. A pattern language of **65 integration patterns** in 9 categories (the "GregorGrams" iconography).

## Verbatim extracts
Site home (https://www.enterpriseintegrationpatterns.com/):
> "This pattern language consisting of 65 integration patterns helps developers design and build distributed applications or integrate existing ones. ... they share common 'gotchas' ... the patterns spurred the development of a whole generation of open source Enterprise Service Bus (ESB) implementations, such as Apache Camel, Mule, WSO2, Oracle Service Bus, Open ESB, SonicESB, or Fuse ServiceMix."
> "Asynchronous messaging architectures have proven to be the best strategy for enterprise integration because they allow for a loosely coupled solution that overcomes the limitations of remote communication, such as latency and unreliability."

Per-pattern anchors:
- **Publish-Subscribe Channel** (https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html): "How can the sender broadcast an event to all interested receivers?" → c-06 #pub-sub
- **Message Bus** (https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBus.html): a shared "messaging infrastructure" + common command structure enabling separate applications to work together in a decoupled fashion. → c-06 #message-bus
- **Point-to-Point Channel / Competing Consumers** (…/CompetingConsumers.html): decouples production from consumption; multiple consumers process messages concurrently from one channel. → c-06 #producer-consumer
- **Message Channel, Message, Pipes and Filters, Message Router, Message Translator, Message Endpoint** are the 6 root categories (per Wikipedia summary https://en.wikipedia.org/wiki/Enterprise_Integration_Patterns).

## Cross-reference note (verbatim, book sample PDF)
> "JMS Publish-Subscribe Example ... The Observer Pattern ... Publish-Subscribe" — EIP explicitly relates Pub/Sub to the GoF Observer pattern (course maps Observer→c-03, Pub/Sub→c-06).

Real-world exemplars: Apache Kafka, RabbitMQ, Apache Camel (EIP DSL), MassTransit (.NET message bus), NServiceBus. See hubs extracts.
