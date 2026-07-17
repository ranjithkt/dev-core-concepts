---
concept: Reducer, Aggregator
source: Redux combineReducers (redux.js.org API)
url: https://redux.js.org/api/combinereducers
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Redux combineReducers (redux.js.org API)

**Concepts:** Reducer, Aggregator

**Evidence:** Combines slice reducers into one root reducer; aggregates their results into one state object.

**Extract:**

> The combineReducers helper turns an object whose values are slice reducer functions into a single combined reducer. The resulting combined reducer calls every slice reducer any time an action is dispatched, and gathers their results into a single state object.
