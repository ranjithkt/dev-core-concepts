---
concept: Actor model + Supervision/Monitoring (Actor, Supervisor, Monitor)
source: Akka (Lightbend) documentation — Actors + Classic Supervision/Monitoring
url: https://doc.akka.io/libraries/akka-core/current/typed/actors.html
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Akka — Actor Model & Supervision (→ c-06 #actor, d-05 #supervisor, #monitor)

Also: https://doc.akka.io/docs/akka/current/general/supervision.html and Akka.NET https://getakka.net/articles/concepts/supervision.html

## Actor model (verbatim)
> "The Actor Model provides a higher level of abstraction for writing concurrent and distributed systems. It alleviates the developer from having to deal with explicit locking and thread management... Actors were defined in the 1973 paper by Carl Hewitt but have been popularized by the Erlang language, and used for example at Ericsson ... to build highly concurrent and reliable telecom systems."
> (Akka.NET) "Akka.NET actors only process messages one-at-a-time and they do so in first in, first out (FIFO) order; this means that any application state internal to an actor is automatically thread-safe without having to use locks..."

## Supervision (verbatim) → d-05 #supervisor
> "Supervision describes a dependency relationship between actors: the supervisor delegates tasks to subordinates and therefore must respond to their failures. When a subordinate detects a failure (i.e. throws an exception), it suspends itself and all its subordinates and sends a message to its supervisor, signaling failure."
> The supervisor chooses among four options: **Resume** (keep accumulated internal state), **Restart** (clear internal state), **Stop** (permanently terminate), **Escalate** (fail itself, pass to its own parent).
> Strategies: **OneForOneStrategy** (applies to the failed child only) vs **AllForOneStrategy** (applies to all siblings).

## Monitoring (verbatim) → d-05 #monitor
> "In contrast to the special relationship between parent and child ... each actor may monitor any other actor. ... Monitoring is thus used to tie one actor to another so that it may react to the other actor's termination, in contrast to supervision which reacts to failure. Lifecycle monitoring is implemented using a `Terminated` message... invoke `ActorContext.watch(targetActorRef)`."

## Error Kernel (verbatim, buildplease.com)
> "Risk-taking Actors are pushed lower in the hierarchy, away from the life-sustaining parts of the system (a.k.a. the Error Kernel). Since Actors don't share state, failure can be isolated from the Error Kernel."

Akka.Persistence natively supports Event Sourcing + CQRS (getakka.net/articles/persistence/event-sourcing.html) — cross-ref c-06 #event-sourcing, #cqrs.

Real-world exemplars: akka/akka (JVM), akkadotnet/akka.net (.NET/CLR), dotnet/orleans (virtual actors), actix (Rust), Erlang/OTP. See hubs + erlang extracts.
