---
concept: Router, Middleware
source: Express Router (expressjs.com API)
url: https://expressjs.com/en/5x/api/router/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Express Router (expressjs.com API)

**Concepts:** Router, Middleware

**Evidence:** A router object is a mini-app of middleware and routes; router.METHOD() defines routes.

**Extract:**

> A router object is an instance of middleware and routes. You can think of it as a mini-application, capable only of performing middleware and routing functions. The router.METHOD() methods provide the routing functionality (router.get(), router.post(), etc.). A router behaves like middleware itself.
