---
concept: Router, Resolver
source: Apollo Router request lifecycle (apollographql.com)
url: https://www.apollographql.com/docs/graphos/routing/request-lifecycle
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Apollo Router request lifecycle (apollographql.com)

**Concepts:** Router, Resolver

**Evidence:** Router generates a query plan and routes operations across subgraphs, merging responses.

**Extract:**

> Every client request made to an Apollo Router goes through the router request lifecycle: a multi-stage pipeline of services. The router generates a query plan: a blueprint for dividing a single incoming operation into one or more operations that are each resolvable by a single subgraph. The query planner determines the optimal set of subgraph queries, then merges the subgraph responses into a single response.
