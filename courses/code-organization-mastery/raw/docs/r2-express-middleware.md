---
concept: Middleware
source: Express middleware (expressjs.com / MDN)
url: https://expressjs.com/en/guide/using-middleware.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Express middleware (expressjs.com / MDN)

**Concepts:** Middleware

**Evidence:** Functions with access to req/res/next in the request-response cycle; order-dependent.

**Extract:**

> Middleware is a function that has access to the request object, response object, and the next middleware function in the application's request-response cycle. Middleware functions perform some operation and call the next function in the 'stack', which might be more middleware or a route handler. The order in which middleware is called is up to the app developer.
