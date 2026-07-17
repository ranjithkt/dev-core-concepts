---
concept: PoEAA enterprise patterns (Service Layer, Data Mapper, Active Record, Unit of Work, Identity Map, Lazy Load, DTO, Table/Row Data Gateway, Money, Special Case)
source: Martin Fowler — Catalog of Patterns of Enterprise Application Architecture
url: https://martinfowler.com/eaaCatalog/
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Martin Fowler — P of EAA Catalog (→ course c-05)

Book anchor: *Patterns of Enterprise Application Architecture* (Addison-Wesley, 2002), ISBN 0-321-12742-0. Online catalog with per-pattern summaries and deep links to the O'Reilly ebook chapters.

Book description (from https://martinfowler.com/books/eaa.html):
> "The bulk of the book is the reference to forty or so patterns. ... The main topic areas are: how to layer an enterprise application, how to organize domain logic, how to tie that logic to a relational database, how to design a web based presentation, some important principles in distributed design, and handling of ... 'offline concurrency'."

## Per-pattern verbatim extracts (→ c-05 anchors)
- **Service Layer** (https://martinfowler.com/eaaCatalog/serviceLayer.html): "Defines an application's boundary with a layer of services that establishes a set of available operations and coordinates the application's response in each operation. ... It encapsulates the application's business logic, controlling transactions and coordinating responses in the implementation of its operations." (Ch. 09)
- **Data Mapper** (https://martinfowler.com/eaaCatalog/dataMapper.html): "A layer of mappers that moves data between objects and a database while keeping them independent of each other and the mapper itself. ... With Data Mapper the in-memory objects needn't know even that there's a database present." (Ch. 10)
- **Active Record** (https://martinfowler.com/eaaCatalog/activeRecord.html): "An object that wraps a row in a database table or view, encapsulates the database access, and adds domain logic on that data."
- **Unit of Work** (https://martinfowler.com/eaaCatalog/unitOfWork.html): "Maintains a list of objects affected by a business transaction and coordinates the writing out of changes and the resolution of concurrency problems."
- **Identity Map** (https://martinfowler.com/eaaCatalog/identityMap.html): "Ensures that each object gets loaded only once by keeping every loaded object in a map. Looks up objects using the map when referring to them."
- **Lazy Load** (https://martinfowler.com/eaaCatalog/lazyLoad.html): "An object that doesn't contain all of the data you need but knows how to get it."
- **Data Transfer Object (DTO)** (https://martinfowler.com/eaaCatalog/dataTransferObject.html): "An object that carries data between processes in order to reduce the number of method calls."
- **Table Data Gateway** (https://martinfowler.com/eaaCatalog/tableDataGateway.html): "An object that acts as a Gateway to a database table. One instance handles all the rows in the table."
- **Row Data Gateway** (https://martinfowler.com/eaaCatalog/rowDataGateway.html): "An object that acts as a Gateway to a single record in a data source. There is one instance per row."
- **Money** (https://martinfowler.com/eaaCatalog/money.html): "Represents a monetary value. ... The lack of a [money] type causes problems ... surrounding currencies ... [and] rounding. ... you can fix these problems by creating a Money class that handles them." (Ch. 18)
- **Special Case** (https://martinfowler.com/eaaCatalog/specialCase.html): "A subclass that provides special behavior for particular cases." (basis of the Null Object pattern)

Real-world exemplars for c-05: Ruby on Rails ActiveRecord (rails/rails), Hibernate/EF Core (Data Mapper + Unit of Work + Identity Map + Lazy Load), Joda-Money / JSR-354 Moneta (Money). See hubs extracts.
