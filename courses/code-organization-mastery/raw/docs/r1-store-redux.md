---
concept: Store
source: Redux — Store & Three Principles (redux.js.org) + Vuex/Pinia
url: https://redux.js.org/understanding/thinking-in-redux/glossary
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Redux glossary: "A store is an object that holds the application's state tree. There should
only be a single store in a Redux app, as the composition happens on the reducer level."
Store shape: `{ dispatch, getState, subscribe, replaceReducer }`. "getState() returns the
current state of the store. subscribe(listener) registers a function to be called on state
changes."
Three Principles: "Single source of truth — The global state of your application is stored
in an object tree within a single store. ... The only way to change the state is to emit an
action ... all changes are centralized and happen one by one in a strict order."

Vuex: "Vuex is a state management pattern + library ... It serves as a centralized store for
all the components in an application, with rules ensuring that the state can only be mutated
in a predictable fashion." (Its successor Pinia is "the official state management library
for Vue" and organizes data into stores of state/getters/actions.)

Evidence for "Store": a centralized holder of application state (a single source of truth),
with controlled read (getState) and write (dispatch/mutation) paths. Distinguished from
"Repository" (persistence abstraction) and "Cache" (transient copy). Cousins: Redux store,
Vuex/Pinia store, Flux store, NgRx Store, key-value datastore.
