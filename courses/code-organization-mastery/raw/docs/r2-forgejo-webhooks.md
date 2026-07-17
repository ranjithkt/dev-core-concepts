---
concept: Notifier
source: Forgejo webhooks (forgejo.org docs)
url: https://forgejo.org/docs/latest/user/webhooks/
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Forgejo webhooks (forgejo.org docs)

**Concepts:** Notifier

**Evidence:** Repository webhooks push JSON event payloads to a target URL (notification/notifier).

**Extract:**

> Forgejo supports webhooks for repository events, configured on settings/hooks. Supported webhook types: Forgejo, Gitea, Gogs. Example event headers: X-Forgejo-Event: push. A Test Delivery button and Recent Deliveries list are provided; an encrypted authorization header can be attached.
