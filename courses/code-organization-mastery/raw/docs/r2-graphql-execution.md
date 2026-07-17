---
concept: Resolver
source: GraphQL execution & resolvers (graphql.org)
url: https://www.graphql.org/learn/execution/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# GraphQL execution & resolvers (graphql.org)

**Concepts:** Resolver

**Evidence:** Each field is backed by a resolver function that produces the next value.

**Extract:**

> Each field on each type is backed by a resolver function that is written by the GraphQL server developer. When a field is executed, the corresponding resolver is called to produce the next value. Each field in a GraphQL type system will have a corresponding resolver function that provides data for the field from an existing data source. Resolvers may execute asynchronously.
