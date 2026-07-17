---
concept: Context
source: React Context (react.dev/legacy) + Go context.Context + Spring ApplicationContext
url: https://legacy.reactjs.org/docs/context.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

React Context: "createContext ... When React renders a component that subscribes to this
Context object it will read the current context value from the closest matching Provider
above it in the tree. ... The Provider component accepts a value prop to be passed to
consuming components that are descendants of this Provider." (purpose: pass data down the
tree without prop drilling.)

Go context.Context: "React's context shares state down a component tree. Go's context does
two things: carries request-scoped values that need to travel with a request, and propagates
cancellation signals across goroutines. ... ctx.Done() returns a channel which closes when
the context is cancelled." (functionally like JS AbortSignal.)

Spring ApplicationContext: "ApplicationContext is ... a fully-featured Spring container [that]
Loads bean definitions, Creates and manages beans, Handles dependency injection, Manages
bean lifecycle, Publishes application events, Resolves resources ... the Spring IoC container."

Evidence for "Context": a carrier of ambient/scoped information for a unit of work — but the
SAME name denotes very different roles: (a) React = shared state down a UI tree; (b) Go =
request-scoped values + cancellation/deadline propagation; (c) Spring = the IoC container
itself. PITFALL/SMELL: "Context" is one of the most overloaded role names — always qualify
which kind. Cousins: SecurityContext, HttpContext, DbContext (which is really a Unit-of-Work),
ExecutionContext.
