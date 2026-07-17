---
concept: Notifier, Publisher/Subscriber, Handler
source: Forgejo (codeberg.org/forgejo/forgejo)
url: https://codeberg.org/forgejo/forgejo
hub_or_docs: codeberg
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Forgejo (codeberg.org/forgejo/forgejo)

**Concepts:** Notifier, Publisher/Subscriber, Handler

**Evidence:** Self-hosted forge on Codeberg; webhooks + internal pub-sub notifier (services/notify.Notifier).

**Extract:**

> Forgejo is a self-hosted, community-owned Git hosting platform. It supports webhooks for repository events (settings/hooks) delivering JSON payloads (X-Forgejo-Event: push). Internally Forgejo/Gitea use a pub-sub notification system: notifiers implement the Notifier interface (forge/services/notify.Notifier) and are registered via RegisterNotifier to receive events like repo creation, issue updates, PR activity.
