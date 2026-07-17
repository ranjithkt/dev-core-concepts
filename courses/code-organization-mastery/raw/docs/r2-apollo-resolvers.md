---
concept: Resolver
source: Apollo Server resolvers (apollographql.com)
url: https://www.apollographql.com/docs/apollo-server/data/resolvers
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Apollo Server resolvers (apollographql.com)

**Concepts:** Resolver

**Evidence:** A resolver is a function that populates data for a single schema field; grouped in a resolver map.

**Extract:**

> A resolver is a function that's responsible for populating the data for a single field in your schema. It can populate that data in any way you define, such as by fetching data from a back-end database or a third-party API. You define all of your server's resolvers in a single object called the resolver map.
