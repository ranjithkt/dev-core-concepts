---
concept: Serializer/Codec
source: Serde (serde-rs/serde)
url: https://github.com/serde-rs/serde
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Serde (serde-rs/serde)

**Concepts:** Serializer/Codec

**Evidence:** Rust serialization framework; Serialize/Deserialize traits (compile-time, no reflection).

**Extract:**

> Serde is a framework for serializing and deserializing Rust data structures efficiently and generically. A data structure that knows how to serialize and deserialize itself implements Serde's Serialize and Deserialize traits (or uses the derive attribute). Avoids overhead of reflection or runtime type information.
