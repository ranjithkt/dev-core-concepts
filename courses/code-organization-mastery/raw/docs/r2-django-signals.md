---
concept: Signal, Notifier, Publisher/Subscriber
source: Django signals (docs.djangoproject.com)
url: https://docs.djangoproject.com/en/stable/topics/signals/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Django signals (docs.djangoproject.com)

**Concepts:** Signal, Notifier, Publisher/Subscriber

**Evidence:** Signal dispatcher lets senders notify decoupled receivers when actions occur; Signal.connect/@receiver.

**Extract:**

> Django includes a 'signal dispatcher' which helps decoupled applications get notified when actions occur elsewhere in the framework. Signals allow certain senders to notify a set of receivers that some action has taken place. A receiver is connected to a signal via Signal.connect() (or the @receiver decorator); the sender calls Signal.send(sender, **kwargs) to notify all connected receivers. Built-in signals include pre_save/post_save, request_started, etc.
