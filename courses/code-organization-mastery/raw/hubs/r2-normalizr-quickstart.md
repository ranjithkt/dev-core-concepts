---
concept: Normalizer
source: normalizr quickstart (paularmstrong/normalizr)
url: https://github.com/paularmstrong/normalizr/blob/master/docs/quickstart.md
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# normalizr quickstart (paularmstrong/normalizr)

**Concepts:** Normalizer

**Evidence:** Worked example flattening nested articles/users/comments into id-keyed entity tables.

**Extract:**

> normalizr quickstart: given nested article JSON with author (user) and comments (each with a commenter user), define schema.Entity('users'), schema.Entity('comments', { commenter: user }), schema.Entity('articles', { author: user, comments: [comment] }). normalize(originalData, article) returns a flat, id-keyed 'entities' map plus a 'result' id — the classic normalization transform.
