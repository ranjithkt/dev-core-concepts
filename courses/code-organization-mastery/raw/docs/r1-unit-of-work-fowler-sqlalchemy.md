---
concept: Unit-of-Work
source: Martin Fowler PoEAA + SQLAlchemy Session (SQLAlchemy docs) + EF Core
url: https://martinfowler.com/eaaCatalog/unitOfWork.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Martin Fowler (PoEAA): "Unit of Work — Maintains a list of objects affected by a business
transaction and coordinates the writing out of changes and the resolution of concurrency
problems. ... A Unit of Work keeps track of everything you do during a business transaction
that can affect the database. When you're done, it figures out everything that needs to be
done to alter the database as a result of your work."

SQLAlchemy 2.1 docs: "The overall process used by the Session to persist objects is known as
the unit of work pattern. This generally means it accumulates changes one at a time, but
does not actually communicate them to the database until needed ... When it does emit SQL to
the database to push out the current set of changes, the process is known as a flush."
MSDN (EF): "The pattern shows up in almost every persistence tool ... The ITransaction
interface in NHibernate, the DataContext class in LINQ to SQL, and the ObjectContext class
in the Entity Framework are all examples of a Unit of Work."

Evidence for "Unit-of-Work": an object that tracks all changes within a business transaction
and commits them as one atomic batch (resolving ordering/concurrency), instead of many small
writes. Pattern-DNA: PoEAA Unit of Work; typically paired with Repository. Implementations:
SQLAlchemy Session, EF Core DbContext, NHibernate ISession/ITransaction.
