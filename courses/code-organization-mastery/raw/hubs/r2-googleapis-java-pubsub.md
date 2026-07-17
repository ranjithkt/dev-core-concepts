---
concept: Publisher/Subscriber, Listener, Notifier
source: Google Cloud Pub/Sub Java client (googleapis/java-pubsub)
url: https://github.com/googleapis/java-pubsub
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Google Cloud Pub/Sub Java client (googleapis/java-pubsub)

**Concepts:** Publisher/Subscriber, Listener, Notifier

**Evidence:** Publishers send to a topic; subscribers receive via MessageReceiver; Subscriber.Listener for failures.

**Extract:**

> Cloud Pub/Sub is designed to provide reliable, many-to-many, asynchronous messaging between applications. Publisher applications can send messages to a topic and other applications can subscribe to that topic to receive the messages. By decoupling senders and receivers, Google Cloud Pub/Sub allows developers to communicate between independently written applications. Subscriber.newBuilder(subscriptionName, receiver); subscriber.addListener(new Subscriber.Listener(){...}).
