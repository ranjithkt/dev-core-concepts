---
concept: Repository
source: Spring Data Commons — Core concepts + EF Core persistence (Microsoft Learn)
url: https://docs.spring.io/spring-data/commons/reference/repositories/core-concepts.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Spring Data Commons: "The central interface in the Spring Data repository abstraction is
Repository. It takes the domain class to manage as well as the identifier type of the
domain class as type arguments. ... Spring Data considers domain types to be entities, more
specifically aggregates. ... We consider domain objects in the sense of DDD."
CrudRepository<T, ID> exposes save/findById/findAll/count/delete/existsById — "commonly
referred to as CRUD methods."

Microsoft Learn (EF Core): "The Repository Pattern ... acts as an abstraction layer between
your application's domain model and the underlying data storage." "At the implementation
level, a repository is simply a class with data persistence code coordinated by a unit of
work (DBContext in EF Core) when performing updates. ... The Unit of Work and Repository
patterns are intended to encapsulate the infrastructure persistence layer so it is decoupled
from the application and domain-model layers."

Evidence for "Repository": a collection-like abstraction over persistence for a domain
aggregate — hides the data store behind CRUD/query methods. Pattern-DNA: Repository (PoEAA/
DDD), often paired with Unit-of-Work. Cousins: Spring Data JpaRepository, EF Core custom
repositories, Hibernate DAO. Smell: "repository" that leaks SQL/ORM specifics defeats the
purpose (a generic `IRepository<T>` exposing IQueryable is a common anti-pattern).
