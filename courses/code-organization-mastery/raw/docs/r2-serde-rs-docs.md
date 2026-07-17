---
concept: Serializer/Codec
source: Serde overview (serde.rs)
url: https://serde.rs/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Serde overview (serde.rs)

**Concepts:** Serializer/Codec

**Evidence:** Serde is the layer via which data structures and data formats interact.

**Extract:**

> The Serde ecosystem consists of data structures that know how to serialize and deserialize themselves along with data formats that know how to serialize and deserialize other things. Serde provides the layer by which these two groups interact, allowing any supported data structure to be serialized/deserialized using any supported data format.
