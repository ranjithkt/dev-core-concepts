---
concept: Filter
source: Jakarta Servlet Filter (jakarta.ee API)
url: https://jakarta.ee/specifications/platform/10/apidocs/jakarta/servlet/filter
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Jakarta Servlet Filter (jakarta.ee API)

**Concepts:** Filter

**Evidence:** Filter.doFilter(req,resp,chain) performs filtering on request/response; chain invokes next.

**Extract:**

> A filter is an object that performs filtering tasks on either the request to a resource, or on the response from a resource, or both. Filters perform filtering in the doFilter method. A typical implementation would: invoke the next entity in the chain using the FilterChain object (chain.doFilter()), or not pass on the request/response pair to block request processing. Examples: Authentication, Logging, Compression, Encryption filters.
