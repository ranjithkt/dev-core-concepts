---
concept: Reducer
source: Redux 'Using combineReducers' (redux.js.org usage)
url: https://redux.js.org/usage/structuring-reducers/using-combinereducers
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Redux 'Using combineReducers' (redux.js.org usage)

**Concepts:** Reducer

**Evidence:** Slice reducers each own one key of state; combineReducers assembles the new root state.

**Extract:**

> The most common state shape for a Redux app is a plain JS object containing 'slices' of domain-specific data at each top-level key. Each slice reducer is responsible for handling updates to that slice; combineReducers generates a function that calls each slice reducer with the corresponding key of state and combines the results into one object. Rules: each slice reducer must have signature (state, action) => newState.
