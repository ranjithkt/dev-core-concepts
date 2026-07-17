---
concept: Middleware
source: ASP.NET Core Middleware (Microsoft Learn)
url: https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# ASP.NET Core Middleware (Microsoft Learn)

**Concepts:** Middleware

**Evidence:** Software assembled into a pipeline; Use/Map/Run; each invokes next or short-circuits.

**Extract:**

> Middleware is software that's assembled into an app pipeline to handle requests and responses. Request delegates are configured using Run, Map, and Use extension methods. Each middleware is responsible for invoking the next middleware or short-circuiting the pipeline. When a middleware short-circuits, it's called a terminal middleware.
