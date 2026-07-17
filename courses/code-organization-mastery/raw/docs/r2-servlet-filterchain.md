---
concept: Filter
source: Jakarta Servlet FilterChain (jakarta.ee API)
url: https://jakarta.ee/specifications/platform/11/apidocs/jakarta/servlet/filterchain
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Jakarta Servlet FilterChain (jakarta.ee API)

**Concepts:** Filter

**Evidence:** FilterChain.doFilter invokes the next filter, or the target resource if last in chain.

**Extract:**

> A FilterChain is an object provided by the servlet container giving a view into the invocation chain of a filtered request. Filters use the FilterChain to invoke the next filter in the chain, or if the calling filter is the last filter, to invoke the resource at the end of the chain.
