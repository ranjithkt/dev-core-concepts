---
concept: Translator
source: Message Translator EIP (enterpriseintegrationpatterns.com)
url: https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Message Translator EIP (enterpriseintegrationpatterns.com)

**Concepts:** Translator

**Evidence:** Translate one data format into another; the messaging equivalent of the GoF Adapter.

**Extract:**

> Use a special filter, a Message Translator, between other filters or applications to translate one data format into another. The Message Translator is the messaging equivalent of the Adapter pattern described in [GoF]. An adapter converts the interface of a component into another interface so it can be used in a different context.
