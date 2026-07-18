---
source_url: https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html
captured_by: p2-taxonomy (deep-thinker-executor)
captured_at: 2026-07-17 (ET)
purpose: FULL Hohpe/Woolf Enterprise Integration Patterns catalog (family 3, ~65 messaging patterns). Each pattern has a stable enterpriseintegrationpatterns.com/patterns/messaging/<Slug>.html page.
---

# Enterprise Integration Patterns — Messaging Patterns TOC (Hohpe & Woolf)

## Integration Styles (4)
File Transfer · Shared Database · Remote Procedure Invocation · Messaging

## Messaging Systems (6)
Message Channel · Message · Pipes and Filters · Message Router · Message Translator · Message Endpoint

## Messaging Channels (9)
Point-to-Point Channel · Publish-Subscribe Channel · Datatype Channel · Invalid Message Channel ·
Dead Letter Channel · Guaranteed Delivery · Channel Adapter · Messaging Bridge · Message Bus

## Message Construction (7)
Command Message · Document Message · Event Message · Request-Reply · Return Address ·
Correlation Identifier · Message Sequence · Message Expiration · Format Indicator
(9 entries)

## Message Routing (10)
Content-Based Router · Message Filter · Dynamic Router · Recipient List · Splitter · Aggregator ·
Resequencer · Composed Message Processor · Scatter-Gather · Routing Slip · Process Manager · Message Broker
(12 entries)

## Message Transformation (6)
Envelope Wrapper · Content Enricher · Content Filter · Claim Check · Normalizer · Canonical Data Model

## Messaging Endpoints (10)
Messaging Gateway · Messaging Mapper · Transactional Client · Polling Consumer · Event-Driven Consumer ·
Competing Consumers · Message Dispatcher · Selective Consumer · Durable Subscriber · Idempotent Receiver ·
Service Activator
(11 entries)

## System Management (8)
Control Bus · Detour · Wire Tap · Message History · Message Store · Smart Proxy · Test Message · Channel Purger

## v1 dedup notes
- Message Bus → already v1 c-06 #message-bus.
- Publish-Subscribe Channel → conceptually v1 c-06 #pub-sub (channel form). EIP entry still enumerated as NEW (channel-level) but cross-referenced.
- Integration Styles (File Transfer/Shared DB/RPC/Messaging) are architectural styles, not messaging patterns; enumerated but flagged as style-level.
