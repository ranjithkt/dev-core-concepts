---
concept: Reducer
source: Redux Toolkit configureStore (redux-toolkit.js.org)
url: https://redux-toolkit.js.org/api/configureStore
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Redux Toolkit configureStore (redux-toolkit.js.org)

**Concepts:** Reducer

**Evidence:** Accepts an object of slice reducers and automatically calls combineReducers.

**Extract:**

> configureStore accepts a single configuration object with a 'reducer' parameter. If this is a single function, it is used as the root reducer. If it is an object of slice reducers, configureStore will automatically create the root reducer by passing this object to the Redux combineReducers utility. Each slice reducer is a (state, action) => newState function.
