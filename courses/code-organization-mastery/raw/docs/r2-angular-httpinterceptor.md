---
concept: Interceptor, Middleware
source: Angular HTTP Interceptors (HttpInterceptorFn)
url: https://angular.dev/guide/http/interceptors
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Angular HTTP Interceptors (HttpInterceptorFn)

**Concepts:** Interceptor, Middleware

**Evidence:** HttpInterceptorFn middleware modifies outgoing requests / incoming responses; runs in order.

**Extract:**

> In modern Angular, an interceptor is a pure function that adheres to the HttpInterceptorFn type signature. HttpHandlerFn represents the next interceptor in the chain (calling next(req) passes the request forward). HttpInterceptorFn is a middleware function; interceptors run sequentially in the order they are listed; for responses the order is reversed.
