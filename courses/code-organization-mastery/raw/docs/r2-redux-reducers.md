---
concept: Reducer
source: Redux reducers (redux.js.org)
url: https://redux.js.org/tutorials/fundamentals/part-3-state-actions-reducers
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Redux reducers (redux.js.org)

**Concepts:** Reducer

**Evidence:** (state, action) => newState; pure functions; slice reducers per state section.

**Extract:**

> Reducers are functions that take the current state and an action as arguments, and return a new state result. In other words, (state, action) => newState. Redux reducers are typically split apart based on the section of the Redux state that they update ('slice reducers'). Reducers must be pure and predictable.
