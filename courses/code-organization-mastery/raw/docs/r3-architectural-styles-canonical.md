---
concept: Architectural styles (Hexagonal/Ports&Adapters, Onion, Clean, Vertical Slice)
source: Cockburn (hexagonal), Palermo (onion), Martin (clean), Bogard (vertical slice)
url: https://alistair.cockburn.us/hexagonal-architecture
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Canonical architectural-style sources (→ course a-02)

## Hexagonal / Ports & Adapters — Alistair Cockburn (2005) → a-02 #hexagonal-ports-and-adapters
URL: https://alistair.cockburn.us/hexagonal-architecture
> "The Pattern: Ports and Adapters (Object Structural). ... there is an application on the inside communicating over some number of ports with things on the outside. The items outside the application can be dealt with symmetrically."
> "The hexagon is not a hexagon because the number six is important, but rather to allow the people doing the drawing to have room to insert ports and adapters as they need..."
> "A port identifies a purposeful conversation. There will typically be multiple adapters for any one port... ports and adapters show up in two flavors, which I'll call primary and secondary ... driving adapters and driven adapters."

## Onion Architecture — Jeffrey Palermo (2008) → a-02 #onion
URL: https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/
> "The fundamental rule is that all code can depend on layers more central, but code cannot depend on layers further out from the core. In other words, all coupling is toward the center."
> "At the very center ... [is the] Domain Model. ... The first [ring out is] where we would find interfaces that provide ... repository interfaces."
> "Hexagonal architecture and Onion Architecture share the following premise: Externalize infrastructure and write adapter code so that the infrastructure does not become tightly coupled."

## Clean Architecture — Robert C. Martin / "Uncle Bob" (2012) → a-02 #clean
URL: https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html
> Integrates: "Hexagonal Architecture (a.k.a. Ports and Adapters) by Alistair Cockburn ... Onion Architecture by Jeffrey Palermo ... Screaming Architecture ... DCI ... BCE by Ivar Jacobson."
> "Interface Adapters ... a set of adapters that convert data from the format most convenient for the use cases and entities, to the format most convenient for some external agency such as the Database or the Web."
> (NDepend synthesis) "Hexagonal (Alistair Cockburn, 2005), onion (Jeffrey Palermo, 2008), and clean architecture (Robert C. Martin, 2012) all push the same dependency-inversion idea."

## Vertical Slice Architecture — Jimmy Bogard → a-02 #vertical-slice
URL: https://www.jimmybogard.com/vertical-slice-architecture/
> "In this style, my architecture is built around distinct requests, encapsulating and grouping all concerns from front-end to back. You take a normal 'n-tier' or hexagonal/whatever architecture and remove the gates and barriers across those layers, and couple along the axis of change..."
> "Instead of coupling across a layer, we couple vertically along a slice. Minimize coupling between slices, and maximize coupling in a slice."

Real-world exemplars: dotnet-architecture/eShopOnContainers (mixes CRUD + DDD/CQRS microservices), ardalis/CleanArchitecture (template), jbogard/MediatR (vertical-slice enabler). See hubs extract.
