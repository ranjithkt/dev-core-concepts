---
concept: Interceptor
source: Spring HandlerInterceptor (spring.io docs)
url: https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-servlet/handlermapping-interceptor.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Spring HandlerInterceptor (spring.io docs)

**Concepts:** Interceptor

**Evidence:** preHandle/postHandle/afterCompletion callbacks around the MVC handler.

**Extract:**

> All HandlerMapping implementations support handler interception. A HandlerInterceptor can implement: preHandle(..) - callback before the actual handler is run that returns a boolean (false bypasses the chain); postHandle(..) - callback after the handler is run; afterCompletion(..) - callback after the complete request has finished.
