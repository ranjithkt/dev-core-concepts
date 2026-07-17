---
concept: Handler
source: MediatR handlers (mediator pattern, .NET)
url: https://github.com/jbogard/MediatR
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# MediatR handlers (mediator pattern, .NET)

**Concepts:** Handler

**Evidence:** In-process mediator; requests/notifications dispatched to their IRequestHandler/INotificationHandler.

**Extract:**

> MediatR is a library for implementing the mediator pattern in .NET to decouple internal application request handling from execution logic. Requests are routed to a single IRequestHandler; notifications are broadcast to multiple INotificationHandler implementations (handlers).
