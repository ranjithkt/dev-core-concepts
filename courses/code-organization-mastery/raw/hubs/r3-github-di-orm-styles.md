---
concept: DI containers, ORMs (Data Mapper/Active Record/UoW), object pools, style exemplars
source: GitHub — Autofac, Guice, EF Core, Rails, Hibernate, Commons-Pool, eShopOnContainers
url: https://github.com/autofac/Autofac
hub_or_docs: github
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# GitHub — DI / ORM / Pool / Architectural-style exemplars

## Dependency Injection containers (→ c-01 #dependency-injection; d-05 #container, #assembler, #bootstrapper-composer)
- **autofac/Autofac** — https://github.com/autofac/Autofac · Topics: dependency-injection, ioc-container
  > "Autofac is an IoC container for Microsoft .NET. It manages the dependencies between classes so that applications stay easy to change as they grow in size and complexity." (links to Fowler https://martinfowler.com/articles/injection.html — the authoritative DI/IoC anchor)
- **google/guice** — https://github.com/google/guice · Java 11+
  > "Guice ... alleviates the need for factories and the use of `new` ... Think of Guice's @Inject as the new `new`."
- Related: google/wire (compile-time DI for Go), spring-projects/spring-framework (`ApplicationContext` DI container).
- **autofac/Autofac.Pooling** — https://github.com/autofac/Autofac.Pooling (→ c-01 #object-pool)
  > "Support for pooled instance lifetime scopes ... implement a pool of components ... pooled instances are stored in a `DefaultObjectPool` sized from the policy's `MaximumRetained` value."

## ORMs — Data Mapper / Active Record / Unit of Work / Identity Map / Lazy Load (→ c-05)
- **dotnet/efcore** — https://github.com/dotnet/efcore
  > "EF Core is a modern object-database mapper for .NET. It supports LINQ queries, change tracking, updates, and schema migrations." (DbContext = Unit of Work + Identity Map; a Data Mapper ORM.)
- **rails/rails** — https://github.com/rails/rails (`ActiveRecord::Base` = the canonical **Active Record** pattern; #active-record).
- **hibernate/hibernate-orm** — https://github.com/hibernate/hibernate-orm (Data Mapper + Unit of Work (Session) + Identity Map (first-level cache) + Lazy Load proxies).
- **doctrine/orm** — https://github.com/doctrine/orm (PHP Data Mapper + UnitOfWork class).

## Architectural-style exemplars (→ a-02)
- **dotnet-architecture/eShopOnContainers** — https://github.com/dotnet-architecture/eShopOnContainers · ~24,411 stars · C# · archived → moved to https://github.com/dotnet/eShop
  > "microservice oriented architecture implementation with multiple autonomous microservices (each one owning its own data/db) ... simple CRUD vs. DDD/CQRS patterns ... HTTP ... asynchronous message based communication ... RabbitMQ or Azure Service Bus ... API Gateway and Backends for Frontends (BFF) patterns ... ASP.NET Core Web MVC and an SPA."
  Evidence covers: #microservices-soa, #cqrs, #event-driven, #mvc-mvvm-mvp, #layered-n-tier.
- **GoogleCloudPlatform/microservices-demo** (Online Boutique) — polyglot microservices reference (#microservices-soa).
- **apache/camel** — https://github.com/apache/camel — Enterprise Integration Patterns DSL; canonical **Pipes & Filters** + routing (#pipes-and-filters).
- **hazelcast/hazelcast** — https://github.com/hazelcast/hazelcast — in-memory data grid; **Space-Based** architecture substrate (#space-based).
- MVC frameworks: rails/rails, spring-projects/spring-framework (Spring MVC), Microsoft ASP.NET Core MVC (#mvc-mvvm-mvp).
