---
concept: Translator, Processor
source: Apache Camel Message Translator EIP (camel.apache.org)
url: https://camel.apache.org/components/next/eips/message-translator.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Apache Camel Message Translator EIP (camel.apache.org)

**Concepts:** Translator, Processor

**Evidence:** Camel implements Message Translator via Transform/SetBody, a Processor/bean, templates, or Data Format.

**Extract:**

> Camel supports the Message Translator from the EIP patterns. The Message Translator can be done in different ways in Camel: Using Transform or Set Body in the DSL; Calling a Processor or bean to perform the transformation; Using template-based Components; Using Data Format to marshal and unmarshal messages in different encodings.
