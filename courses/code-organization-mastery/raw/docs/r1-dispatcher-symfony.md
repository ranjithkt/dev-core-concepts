---
concept: Dispatcher
source: Symfony EventDispatcher Component (Symfony Docs)
url: https://symfony.com/doc/current/components/event_dispatcher.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"The EventDispatcher component provides tools that allow your application components to
communicate with each other by dispatching events and listening to them. The Symfony
EventDispatcher component implements the Mediator and Observer design patterns to make all
these things possible and to make your projects truly extensible."

"The dispatcher is the central object of the event dispatcher system. In general, a single
dispatcher is created, which maintains a registry of listeners. When an event is dispatched
via the dispatcher, it notifies all listeners registered with that event."

"The dispatch() method notifies all listeners of the given event. It takes two arguments:
the Event instance to pass to each listener of that event and optionally the name of the
event to dispatch."

Evidence for "Dispatcher": a central routing component that receives a message/event/action
and forwards it to the right handler(s)/listener(s), decoupling senders from receivers.
Pattern-DNA: Mediator + Observer. Cousins in the wild: Redux `dispatch(action)` → reducers,
MediatR (send command → handler), Grand Central Dispatch (queue work items to threads).
