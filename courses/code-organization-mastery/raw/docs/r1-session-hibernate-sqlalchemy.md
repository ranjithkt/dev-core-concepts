---
concept: Session
source: Hibernate Session (Hibernate Javadocs/docs) + SQLAlchemy Session
url: https://docs.hibernate.org/stable/orm/javadocs/org/hibernate/Session.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Hibernate Session javadoc: "The main runtime interface between a Java application and
Hibernate. Represents the notion of a persistence context, a set of managed entity instances
associated with a logical transaction. ... Persistent instances are held in a managed state
by the persistence context. Any change to the state of a persistent instance is
automatically detected and eventually flushed to the database (dirty checking). ... a Session
is a short-lived object, and must be discarded as soon as a logical transaction ends."
Hibernate intro docs: "A persistence context ... absolutely positively must not be shared
between multiple threads or between concurrent transactions."

SQLAlchemy Session (session_basics): "the Session establishes all conversations with the
database and represents a 'holding zone' for all the objects which you've loaded or
associated with it during its lifespan ... maintained inside ... the identity map — a data
structure that maintains unique copies of each object."

Evidence for "Session": a stateful, short-lived conversation/scope between an application and
a resource, holding per-conversation state (identity map, first-level cache, pending changes)
and bound to a transaction/thread. Cousins: HTTP session, Spark session, DB session,
Hibernate/SQLAlchemy ORM session. Note overlap with Unit-of-Work (an ORM Session IS a
unit-of-work + identity map). SMELL: sharing a session across threads → corruption.
