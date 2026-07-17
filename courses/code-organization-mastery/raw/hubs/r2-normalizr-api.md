---
concept: Normalizer
source: normalizr API docs (paularmstrong/normalizr)
url: https://github.com/paularmstrong/normalizr/blob/master/docs/api.md
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# normalizr API docs (paularmstrong/normalizr)

**Concepts:** Normalizer

**Evidence:** normalize(data, schema) / denormalize(input, schema, entities); schema.Entity definitions.

**Extract:**

> normalizr API: normalize(data, schema) — normalizes input data per schema, returns { entities, result }. denormalize(input, schema, entities) — the inverse, reconstructs the original nested structure. Schemas: schema.Entity(key, definition, options) declares a normalizable entity keyed by id; schema.Array, schema.Object, schema.Union for nested collections.
