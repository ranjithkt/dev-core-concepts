---
concept: Resolver
source: graphql-java DataFetcher / resolver (graphql-java.com)
url: https://graphql-java.com/documentation/execution/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# graphql-java DataFetcher / resolver (graphql-java.com)

**Concepts:** Resolver

**Evidence:** Each field has a DataFetcher; other implementations call these 'resolvers' / 'field resolvers'.

**Extract:**

> Each graphql field type has a graphql.schema.DataFetcher associated with it. Other graphql implementations often call this type of code resolvers. Each DataFetcher is passed a DataFetchingEnvironment object which contains what field is being fetched, arguments, and the field's parent object. 'these are sometimes called Resolvers or Field Resolvers, because that is their function.'
