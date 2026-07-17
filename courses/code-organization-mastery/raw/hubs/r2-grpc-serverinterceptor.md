---
concept: Interceptor
source: gRPC ServerInterceptor (grpc/grpc-java)
url: https://github.com/grpc/grpc-java/blob/master/api/src/main/java/io/grpc/ServerInterceptor.java
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# gRPC ServerInterceptor (grpc/grpc-java)

**Concepts:** Interceptor

**Evidence:** interceptCall adds cross-cutting behavior (auth, logging, delegation) around ServerCallHandler.

**Extract:**

> Interface for intercepting incoming calls before they are dispatched by ServerCallHandler. Implementers use this mechanism to add cross-cutting behavior to server-side calls: enforcing valid authentication credentials, logging and monitoring call behavior, delegating calls to other servers. interceptCall(call, headers, next).
