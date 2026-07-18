---
title: "P2 — Near-Exhaustive Design-Patterns Taxonomy Backbone"
captured_by: p2-taxonomy (deep-thinker-executor)
captured_at: 2026-07-17 (ET)
status: inventory/taxonomy backbone — enumeration + dedup + proposed-file anchor contract (NOT lessons)
scope: 6 pattern families enumerated near-exhaustively, deduped against v1 c-01..c-07, grouped into proposed new files c-08..c-13
inputs:
  - raw/docs/p2-refactoring-guru-gof-catalog.md
  - raw/docs/p2-fowler-eaa-catalog.md
  - raw/docs/p2-eip-messaging-toc.md
  - raw/docs/p2-azure-cloud-design-patterns.md
  - raw/docs/p2-wikipedia-concurrency-pattern.md
  - raw/docs/p2-reactivex-and-fantasyland.md
  - existing course files c-01..c-07 (dedup anchors verified from their `##` headings)
---

# P2 — Design-Patterns Taxonomy Backbone

This is the **enumeration + dedup + anchor-contract backbone** for the reference expansion of Part C.
v1 already ships a getting-started catalog in `c-01`…`c-07` (64 patterns). This inventory lists the
**near-complete universe** of well-known design patterns across six families, marks which are already
covered (dedup, with exact v1 home), assigns every NEW pattern a proposed home file + anchor, and ends
with the exact **`## Heading → #slug` contract** downstream authors must follow for `c-08`…`c-13`.

> This is an **inventory**, not a set of lessons. Intents are one line. No code examples.

## Legend / conventions
- **Status** column: `v1: <file>#<anchor>` (already covered → do NOT re-author) or `NEW`.
- **Proposed home** column: for NEW rows, the `<file>#<anchor>` a downstream author will create; `—` for dedup rows.
- Anchors follow **GitHub slug rules**: lowercase, spaces→hyphens, punctuation (`/ ( ) & , .`) dropped. To keep slugs clean the anchor contract specifies author-facing headings that avoid slashes/parentheses (e.g. `## Half-Sync Half-Async`, `## Future and Promise`).
- New files are **append-only** (`c-08`…`c-13`); only `c-00`…`c-07` exist today. New files live in `part-c-design-patterns/`.
- **Single-home rule:** a pattern that appears in multiple catalogs (e.g. Claim Check in both EIP and Azure) gets exactly ONE home; the other appearance is a dedup cross-reference.

---

## Family 1 — GoF remainder & lesser-known classic OO patterns  → proposed home `c-08-gof-variants-and-lesser-known.md`

**Already covered (dedup — do NOT re-author):** the full **GoF 23** plus Object Pool & Dependency Injection live in v1:
Factory Method / Abstract Factory / Builder / Prototype / Singleton / Object Pool / Dependency Injection → `c-01-creational.md`;
Adapter / Bridge / Composite / Decorator / Facade / Flyweight / Proxy → `c-02-structural.md`;
Chain of Responsibility / Command / Interpreter / Iterator / Mediator / Memento / Observer / State / Strategy / Template Method / Visitor / Null Object → `c-03-behavioral.md`.
(See `raw/inventory/r3a-patterns.md` for the per-pattern v1 write-ups.) The rows below are the **remainder/variants** not in the GoF 23.

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Multiton | Registry of named singletons — one managed instance per key. | NEW | `c-08-gof-variants-and-lesser-known.md`#multiton | https://en.wikipedia.org/wiki/Multiton_pattern |
| Monostate | Many instances, one shared state (Borg) — a Singleton alternative. | NEW | `c-08-gof-variants-and-lesser-known.md`#monostate | https://wiki.c2.com/?MonostatePattern |
| Lazy Initialization | Defer creation/computation of a value until first use. | NEW | `c-08-gof-variants-and-lesser-known.md`#lazy-initialization | https://en.wikipedia.org/wiki/Lazy_initialization |
| Marker Interface | Empty interface used purely to tag a type for a capability. | NEW | `c-08-gof-variants-and-lesser-known.md`#marker-interface | https://en.wikipedia.org/wiki/Marker_interface_pattern |
| Fluent Interface | Method-chaining API designed for readable, sentence-like calls. | NEW | `c-08-gof-variants-and-lesser-known.md`#fluent-interface | https://martinfowler.com/bliki/FluentInterface.html |
| Type Object | Represent "kinds" as runtime data objects instead of subclasses. | NEW | `c-08-gof-variants-and-lesser-known.md`#type-object | https://gameprogrammingpatterns.com/type-object.html |
| Property List | Store attributes in a dynamic name→value bag, not fixed fields. | NEW | `c-08-gof-variants-and-lesser-known.md`#property-list | https://martinfowler.com/apsupp/properties.pdf |
| Extension Object | Add new interfaces to an object without changing its class. | NEW | `c-08-gof-variants-and-lesser-known.md`#extension-object | https://wiki.c2.com/?ExtensionObject |
| Role Object | Attach/detach role interfaces to a core object per client context. | NEW | `c-08-gof-variants-and-lesser-known.md`#role-object | https://wiki.c2.com/?RoleObjectPattern |
| Servant | Externalize shared behavior into a servant serving a class group. | NEW | `c-08-gof-variants-and-lesser-known.md`#servant | https://en.wikipedia.org/wiki/Servant_(design_pattern) |
| Twin | Emulate multiple inheritance via paired collaborating objects. | NEW | `c-08-gof-variants-and-lesser-known.md`#twin | https://en.wikipedia.org/wiki/Twin_pattern |
| Delegation | An object handles a request by forwarding to a helper delegate. | NEW | `c-08-gof-variants-and-lesser-known.md`#delegation | https://en.wikipedia.org/wiki/Delegation_pattern |
| Service Locator | Central registry that resolves dependencies on demand (DI's counterpart). | NEW | `c-08-gof-variants-and-lesser-known.md`#service-locator | https://martinfowler.com/articles/injection.html |
| RAII | Bind resource lifetime to object scope; release on destruction. | NEW | `c-08-gof-variants-and-lesser-known.md`#raii | https://en.wikipedia.org/wiki/Resource_acquisition_is_initialization |
| Pimpl | Hide implementation behind an opaque pointer (compilation firewall). | NEW | `c-08-gof-variants-and-lesser-known.md`#pimpl | https://en.cppreference.com/w/cpp/language/pimpl |
| Mixin | Compose reusable behavior into a class without base-class inheritance. | NEW | `c-08-gof-variants-and-lesser-known.md`#mixin | https://en.wikipedia.org/wiki/Mixin |
| Private Class Data | Restrict write access to attributes via a data-holder object. | NEW | `c-08-gof-variants-and-lesser-known.md`#private-class-data | https://sourcemaking.com/design_patterns/private_class_data |
| Object Mother | Factory of ready-made canonical test fixtures/objects. | NEW | `c-08-gof-variants-and-lesser-known.md`#object-mother | https://martinfowler.com/bliki/ObjectMother.html |
| Curiously Recurring Template Pattern | Base parameterized on its derived type for static polymorphism. | NEW | `c-08-gof-variants-and-lesser-known.md`#curiously-recurring-template-pattern | https://en.wikipedia.org/wiki/Curiously_recurring_template_pattern |

---

## Family 2 — Patterns of Enterprise Application Architecture (Fowler) — FULL  → proposed home `c-09-enterprise-poeaa-remainder.md`

v1 `c-05` already covers 11 PoEAA patterns; Repository & Value Object are covered in DDD `c-04`. All other PoEAA patterns are NEW.
Every source URL below is the pattern's own confirmed `martinfowler.com/eaaCatalog/*.html` page (captured in `raw/docs/p2-fowler-eaa-catalog.md`).

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Transaction Script | Organize business logic as one procedure per request. | NEW | `c-09-enterprise-poeaa-remainder.md`#transaction-script | https://martinfowler.com/eaaCatalog/transactionScript.html |
| Domain Model | Rich object model carrying both data and behavior. | NEW | `c-09-enterprise-poeaa-remainder.md`#domain-model | https://martinfowler.com/eaaCatalog/domainModel.html |
| Table Module | One class handling business logic for all rows of a table. | NEW | `c-09-enterprise-poeaa-remainder.md`#table-module | https://martinfowler.com/eaaCatalog/tableModule.html |
| Identity Field | Store the DB key in the in-memory object to keep identity. | NEW | `c-09-enterprise-poeaa-remainder.md`#identity-field | https://martinfowler.com/eaaCatalog/identityField.html |
| Foreign Key Mapping | Map an object reference to a foreign-key column. | NEW | `c-09-enterprise-poeaa-remainder.md`#foreign-key-mapping | https://martinfowler.com/eaaCatalog/foreignKeyMapping.html |
| Association Table Mapping | Map a many-to-many association through a link table. | NEW | `c-09-enterprise-poeaa-remainder.md`#association-table-mapping | https://martinfowler.com/eaaCatalog/associationTableMapping.html |
| Dependent Mapping | One class performs the DB mapping for a child class. | NEW | `c-09-enterprise-poeaa-remainder.md`#dependent-mapping | https://martinfowler.com/eaaCatalog/dependentMapping.html |
| Embedded Value | Map a value object into several columns of the owner's table. | NEW | `c-09-enterprise-poeaa-remainder.md`#embedded-value | https://martinfowler.com/eaaCatalog/embeddedValue.html |
| Serialized LOB | Persist an object graph as one serialized large object. | NEW | `c-09-enterprise-poeaa-remainder.md`#serialized-lob | https://martinfowler.com/eaaCatalog/serializedLOB.html |
| Single Table Inheritance | Map a whole class hierarchy to one wide table. | NEW | `c-09-enterprise-poeaa-remainder.md`#single-table-inheritance | https://martinfowler.com/eaaCatalog/singleTableInheritance.html |
| Class Table Inheritance | One table per class in an inheritance hierarchy. | NEW | `c-09-enterprise-poeaa-remainder.md`#class-table-inheritance | https://martinfowler.com/eaaCatalog/classTableInheritance.html |
| Concrete Table Inheritance | One table per concrete class in a hierarchy. | NEW | `c-09-enterprise-poeaa-remainder.md`#concrete-table-inheritance | https://martinfowler.com/eaaCatalog/concreteTableInheritance.html |
| Inheritance Mappers | Structure the mappers that handle inheritance hierarchies. | NEW | `c-09-enterprise-poeaa-remainder.md`#inheritance-mappers | https://martinfowler.com/eaaCatalog/inheritanceMappers.html |
| Metadata Mapping | Hold object-relational mapping details as metadata. | NEW | `c-09-enterprise-poeaa-remainder.md`#metadata-mapping | https://martinfowler.com/eaaCatalog/metadataMapping.html |
| Query Object | An object that represents a database query (criteria interpreter). | NEW | `c-09-enterprise-poeaa-remainder.md`#query-object | https://martinfowler.com/eaaCatalog/queryObject.html |
| Model View Controller | Split UI interaction into model, view, and controller roles. | NEW | `c-09-enterprise-poeaa-remainder.md`#model-view-controller | https://martinfowler.com/eaaCatalog/modelViewController.html |
| Page Controller | One controller object per page or action. | NEW | `c-09-enterprise-poeaa-remainder.md`#page-controller | https://martinfowler.com/eaaCatalog/pageController.html |
| Front Controller | A single controller handling all web requests. | NEW | `c-09-enterprise-poeaa-remainder.md`#front-controller | https://martinfowler.com/eaaCatalog/frontController.html |
| Template View | Render output by embedding markers in a template page. | NEW | `c-09-enterprise-poeaa-remainder.md`#template-view | https://martinfowler.com/eaaCatalog/templateView.html |
| Transform View | Transform domain data element-by-element into output. | NEW | `c-09-enterprise-poeaa-remainder.md`#transform-view | https://martinfowler.com/eaaCatalog/transformView.html |
| Two Step View | Build a logical page, then render it to the output format. | NEW | `c-09-enterprise-poeaa-remainder.md`#two-step-view | https://martinfowler.com/eaaCatalog/twoStepView.html |
| Application Controller | Centralize screen navigation and application flow. | NEW | `c-09-enterprise-poeaa-remainder.md`#application-controller | https://martinfowler.com/eaaCatalog/applicationController.html |
| Remote Facade | Coarse-grained facade over fine-grained objects for network efficiency. | NEW | `c-09-enterprise-poeaa-remainder.md`#remote-facade | https://martinfowler.com/eaaCatalog/remoteFacade.html |
| Optimistic Offline Lock | Detect concurrent-edit conflict at commit and roll back. | NEW | `c-09-enterprise-poeaa-remainder.md`#optimistic-offline-lock | https://martinfowler.com/eaaCatalog/optimisticOfflineLock.html |
| Pessimistic Offline Lock | Allow only one business transaction at a time to touch data. | NEW | `c-09-enterprise-poeaa-remainder.md`#pessimistic-offline-lock | https://martinfowler.com/eaaCatalog/pessimisticOfflineLock.html |
| Coarse-Grained Lock | Lock a set of related objects with a single lock. | NEW | `c-09-enterprise-poeaa-remainder.md`#coarse-grained-lock | https://martinfowler.com/eaaCatalog/coarseGrainedLock.html |
| Implicit Lock | Framework/layer-supertype code acquires locks automatically. | NEW | `c-09-enterprise-poeaa-remainder.md`#implicit-lock | https://martinfowler.com/eaaCatalog/implicitLock.html |
| Client Session State | Keep session state on the client. | NEW | `c-09-enterprise-poeaa-remainder.md`#client-session-state | https://martinfowler.com/eaaCatalog/clientSessionState.html |
| Server Session State | Keep serialized session state on the server. | NEW | `c-09-enterprise-poeaa-remainder.md`#server-session-state | https://martinfowler.com/eaaCatalog/serverSessionState.html |
| Database Session State | Store session state as committed database data. | NEW | `c-09-enterprise-poeaa-remainder.md`#database-session-state | https://martinfowler.com/eaaCatalog/databaseSessionState.html |
| Gateway | Encapsulate access to an external system or resource. | NEW | `c-09-enterprise-poeaa-remainder.md`#gateway | https://martinfowler.com/eaaCatalog/gateway.html |
| Service Stub | Replace a problematic dependency with a stub during testing. | NEW | `c-09-enterprise-poeaa-remainder.md`#service-stub | https://martinfowler.com/eaaCatalog/serviceStub.html |
| Record Set | In-memory representation of tabular data. | NEW | `c-09-enterprise-poeaa-remainder.md`#record-set | https://martinfowler.com/eaaCatalog/recordSet.html |
| Mapper | Set up communication between two independent objects. | NEW | `c-09-enterprise-poeaa-remainder.md`#mapper | https://martinfowler.com/eaaCatalog/mapper.html |
| Layer Supertype | A common supertype for all types in a layer. | NEW | `c-09-enterprise-poeaa-remainder.md`#layer-supertype | https://martinfowler.com/eaaCatalog/layerSupertype.html |
| Separated Interface | Define an interface in a package separate from its implementation. | NEW | `c-09-enterprise-poeaa-remainder.md`#separated-interface | https://martinfowler.com/eaaCatalog/separatedInterface.html |
| Registry | Well-known object for finding common objects and services. | NEW | `c-09-enterprise-poeaa-remainder.md`#registry | https://martinfowler.com/eaaCatalog/registry.html |
| Plugin | Link concrete classes at configuration time, not compile time. | NEW | `c-09-enterprise-poeaa-remainder.md`#plugin | https://martinfowler.com/eaaCatalog/plugin.html |
| Service Layer | Transactional service boundary coordinating the domain. | v1: `c-05-enterprise-patterns.md`#service-layer | — | https://martinfowler.com/eaaCatalog/serviceLayer.html |
| Data Transfer Object | Carry data across a boundary to reduce round-trips. | v1: `c-05-enterprise-patterns.md`#dto | — | https://martinfowler.com/eaaCatalog/dataTransferObject.html |
| Unit of Work | Track changes in a transaction and commit atomically. | v1: `c-05-enterprise-patterns.md`#unit-of-work | — | https://martinfowler.com/eaaCatalog/unitOfWork.html |
| Data Mapper | Move data between objects and DB keeping them independent. | v1: `c-05-enterprise-patterns.md`#data-mapper | — | https://martinfowler.com/eaaCatalog/dataMapper.html |
| Active Record | Object wraps a row and its DB access plus domain logic. | v1: `c-05-enterprise-patterns.md`#active-record | — | https://martinfowler.com/eaaCatalog/activeRecord.html |
| Table Data Gateway | One gateway object for all rows of a table. | v1: `c-05-enterprise-patterns.md`#table-data-gateway | — | https://martinfowler.com/eaaCatalog/tableDataGateway.html |
| Row Data Gateway | One gateway object per row/record. | v1: `c-05-enterprise-patterns.md`#row-data-gateway | — | https://martinfowler.com/eaaCatalog/rowDataGateway.html |
| Identity Map | Load each object once per transaction via a map. | v1: `c-05-enterprise-patterns.md`#identity-map | — | https://martinfowler.com/eaaCatalog/identityMap.html |
| Lazy Load | Object fetches its data on first access. | v1: `c-05-enterprise-patterns.md`#lazy-load | — | https://martinfowler.com/eaaCatalog/lazyLoad.html |
| Money | Amount+currency value type with safe arithmetic. | v1: `c-05-enterprise-patterns.md`#money | — | https://martinfowler.com/eaaCatalog/money.html |
| Special Case | Polymorphic subclass for particular/absent cases (Null Object basis). | v1: `c-05-enterprise-patterns.md`#special-case | — | https://martinfowler.com/eaaCatalog/specialCase.html |
| Repository | Collection-like interface over the mapping layer. | v1: `c-04-ddd-tactical-patterns.md`#repository | — | https://martinfowler.com/eaaCatalog/repository.html |
| Value Object (PoEAA) | Small immutable object compared by value, not identity. | v1: `c-04-ddd-tactical-patterns.md`#value-object | — | https://martinfowler.com/eaaCatalog/valueObject.html |

---

## Family 3 — Enterprise Integration Patterns (Hohpe & Woolf) — FULL  → proposed home `c-10-enterprise-integration-patterns.md`

Source for every row: the EIP messaging catalog (per-pattern pages live at `enterpriseintegrationpatterns.com/patterns/messaging/<PatternName>.html`; the canonical index captured is the TOC below). Two entries dedup to v1 `c-06`.

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Message Channel | A logical pipe connecting a sender to receivers. | NEW | `c-10-enterprise-integration-patterns.md`#message-channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message | A unit of data transmitted over a channel. | NEW | `c-10-enterprise-integration-patterns.md`#message | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Pipes and Filters | Chain independent processing filters via channels. | NEW | `c-10-enterprise-integration-patterns.md`#pipes-and-filters | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Router | Route a message to a channel based on conditions. | NEW | `c-10-enterprise-integration-patterns.md`#message-router | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Translator | Convert a message between differing data formats. | NEW | `c-10-enterprise-integration-patterns.md`#message-translator | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Endpoint | The point where an app connects to the messaging system. | NEW | `c-10-enterprise-integration-patterns.md`#message-endpoint | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Point-to-Point Channel | Ensure exactly one receiver consumes each message. | NEW | `c-10-enterprise-integration-patterns.md`#point-to-point-channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Datatype Channel | A channel carrying only one data type so receivers know the shape. | NEW | `c-10-enterprise-integration-patterns.md`#datatype-channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Invalid Message Channel | Divert messages a receiver cannot process. | NEW | `c-10-enterprise-integration-patterns.md`#invalid-message-channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Dead Letter Channel | Hold messages the system cannot deliver. | NEW | `c-10-enterprise-integration-patterns.md`#dead-letter-channel | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Guaranteed Delivery | Persist messages so delivery survives failures. | NEW | `c-10-enterprise-integration-patterns.md`#guaranteed-delivery | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Channel Adapter | Connect a non-messaging app to a messaging channel. | NEW | `c-10-enterprise-integration-patterns.md`#channel-adapter | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Messaging Bridge | Connect two messaging systems so messages flow between them. | NEW | `c-10-enterprise-integration-patterns.md`#messaging-bridge | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Command Message | A message that invokes a procedure in another app. | NEW | `c-10-enterprise-integration-patterns.md`#command-message | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Document Message | A message that transfers data between apps. | NEW | `c-10-enterprise-integration-patterns.md`#document-message | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Event Message | A message that transmits an event notification. | NEW | `c-10-enterprise-integration-patterns.md`#event-message | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Request-Reply | Pair a request message with a reply message. | NEW | `c-10-enterprise-integration-patterns.md`#request-reply | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Return Address | Tell the replier which channel to send the reply to. | NEW | `c-10-enterprise-integration-patterns.md`#return-address | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Correlation Identifier | Match a reply to its originating request. | NEW | `c-10-enterprise-integration-patterns.md`#correlation-identifier | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Sequence | Split a large payload across ordered message chunks. | NEW | `c-10-enterprise-integration-patterns.md`#message-sequence | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Expiration | Mark a message stale after a deadline. | NEW | `c-10-enterprise-integration-patterns.md`#message-expiration | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Format Indicator | Version-tag a message's data format for future change. | NEW | `c-10-enterprise-integration-patterns.md`#format-indicator | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Content-Based Router | Route by inspecting message content. | NEW | `c-10-enterprise-integration-patterns.md`#content-based-router | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Filter | Drop messages that don't meet criteria. | NEW | `c-10-enterprise-integration-patterns.md`#message-filter | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Dynamic Router | Route via a table reconfigurable at runtime. | NEW | `c-10-enterprise-integration-patterns.md`#dynamic-router | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Recipient List | Route one message to a computed list of recipients. | NEW | `c-10-enterprise-integration-patterns.md`#recipient-list | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Splitter | Break a composite message into individual messages. | NEW | `c-10-enterprise-integration-patterns.md`#splitter | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Aggregator | Combine related messages into one aggregate. | NEW | `c-10-enterprise-integration-patterns.md`#aggregator | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Resequencer | Reorder out-of-sequence messages into order. | NEW | `c-10-enterprise-integration-patterns.md`#resequencer | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Composed Message Processor | Split, route/process, and re-aggregate a composite message. | NEW | `c-10-enterprise-integration-patterns.md`#composed-message-processor | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Scatter-Gather | Broadcast to recipients then aggregate their replies. | NEW | `c-10-enterprise-integration-patterns.md`#scatter-gather | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Routing Slip | Attach a route of steps a message visits in order. | NEW | `c-10-enterprise-integration-patterns.md`#routing-slip | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Process Manager | Central component orchestrating multi-step message flows. | NEW | `c-10-enterprise-integration-patterns.md`#process-manager | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Broker | Central hub decoupling senders from message destinations. | NEW | `c-10-enterprise-integration-patterns.md`#message-broker | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Envelope Wrapper | Wrap a message so it meets an infrastructure's format. | NEW | `c-10-enterprise-integration-patterns.md`#envelope-wrapper | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Content Enricher | Add missing data to a message from another source. | NEW | `c-10-enterprise-integration-patterns.md`#content-enricher | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Content Filter | Remove unneeded data from a message. | NEW | `c-10-enterprise-integration-patterns.md`#content-filter | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Claim Check | Store a payload externally and pass a reference token. | NEW | `c-10-enterprise-integration-patterns.md`#claim-check | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Normalizer | Map semantically-equivalent messages of differing formats to one. | NEW | `c-10-enterprise-integration-patterns.md`#normalizer | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Canonical Data Model | A shared format that minimizes format-to-format coupling. | NEW | `c-10-enterprise-integration-patterns.md`#canonical-data-model | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Messaging Gateway | Encapsulate messaging access behind a domain interface. | NEW | `c-10-enterprise-integration-patterns.md`#messaging-gateway | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Messaging Mapper | Move data between domain objects and messaging, kept independent. | NEW | `c-10-enterprise-integration-patterns.md`#messaging-mapper | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Transactional Client | Let a client control its messaging transaction. | NEW | `c-10-enterprise-integration-patterns.md`#transactional-client | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Polling Consumer | Consume messages by polling when ready. | NEW | `c-10-enterprise-integration-patterns.md`#polling-consumer | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Event-Driven Consumer | Consume messages automatically as they arrive. | NEW | `c-10-enterprise-integration-patterns.md`#event-driven-consumer | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Competing Consumers | Multiple consumers on one channel process messages concurrently. | NEW | `c-10-enterprise-integration-patterns.md`#competing-consumers | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Dispatcher | One consumer distributes messages to worker performers. | NEW | `c-10-enterprise-integration-patterns.md`#message-dispatcher | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Selective Consumer | A consumer filters which messages it will receive. | NEW | `c-10-enterprise-integration-patterns.md`#selective-consumer | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Durable Subscriber | A subscriber that misses no messages while offline. | NEW | `c-10-enterprise-integration-patterns.md`#durable-subscriber | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Idempotent Receiver | Safely handle duplicate messages without side effects. | NEW | `c-10-enterprise-integration-patterns.md`#idempotent-receiver | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Service Activator | Expose a service to both messaging and non-messaging callers. | NEW | `c-10-enterprise-integration-patterns.md`#service-activator | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Control Bus | A side channel to administer/monitor the messaging system. | NEW | `c-10-enterprise-integration-patterns.md`#control-bus | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Detour | Route messages through extra steps for validation/debug. | NEW | `c-10-enterprise-integration-patterns.md`#detour | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Wire Tap | Copy messages off a channel for inspection. | NEW | `c-10-enterprise-integration-patterns.md`#wire-tap | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message History | Attach a list of components a message has visited. | NEW | `c-10-enterprise-integration-patterns.md`#message-history | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Store | Persist message data for later reporting/analysis. | NEW | `c-10-enterprise-integration-patterns.md`#message-store | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Smart Proxy | Track request/reply messages via a proxy for a service. | NEW | `c-10-enterprise-integration-patterns.md`#smart-proxy | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Test Message | Inject probe messages to verify processing health. | NEW | `c-10-enterprise-integration-patterns.md`#test-message | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Channel Purger | Remove leftover messages from a channel. | NEW | `c-10-enterprise-integration-patterns.md`#channel-purger | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Message Bus | Shared messaging backbone integrating many apps. | v1: `c-06-messaging-and-concurrency.md`#message-bus | — | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |
| Publish-Subscribe Channel | Broadcast each message to all subscribers. | v1: `c-06-messaging-and-concurrency.md`#pub-sub | — | https://www.enterpriseintegrationpatterns.com/patterns/messaging/toc.html |

**EIP Integration Styles (book Part 1, style-level — NOT counted as messaging patterns):** File Transfer, Shared Database, Remote Procedure Invocation, Messaging. These are integration *styles* and belong with the Part A architecture-styles wave; flagged here to avoid future overlap. Source: same TOC.

---

## Family 4 — Cloud & Distributed (Azure Architecture Center + classics)  → proposed home `c-11-cloud-and-distributed.md`

Azure rows cite the catalog index (per-pattern pages are at `learn.microsoft.com/azure/architecture/patterns/<slug>`; captured in `raw/docs/p2-azure-cloud-design-patterns.md`). Many cloud patterns dedup to v1 `c-06`/`c-07` or to EIP `c-10`.

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Asynchronous Request-Reply | Decouple slow backend work from a responsive frontend. | NEW | `c-11-cloud-and-distributed.md`#asynchronous-request-reply | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Backends for Frontends | A tailored backend per frontend/client type. | NEW | `c-11-cloud-and-distributed.md`#backends-for-frontends | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Cache-Aside | Load data into a cache on demand from the store. | NEW | `c-11-cloud-and-distributed.md`#cache-aside | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Choreography | Services self-coordinate via events, no central orchestrator. | NEW | `c-11-cloud-and-distributed.md`#choreography | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Compensating Transaction | Undo a partially-completed eventually-consistent operation. | NEW | `c-11-cloud-and-distributed.md`#compensating-transaction | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Compute Resource Consolidation | Pack multiple tasks into one compute unit for efficiency. | NEW | `c-11-cloud-and-distributed.md`#compute-resource-consolidation | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Deployment Stamps | Deploy independent copies (stamps) of the app + data. | NEW | `c-11-cloud-and-distributed.md`#deployment-stamps | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| External Configuration Store | Centralize config outside the deployment package. | NEW | `c-11-cloud-and-distributed.md`#external-configuration-store | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Federated Identity | Delegate authentication to an external identity provider. | NEW | `c-11-cloud-and-distributed.md`#federated-identity | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Gatekeeper | A hardened broker host validates requests before backends. | NEW | `c-11-cloud-and-distributed.md`#gatekeeper | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Gateway Aggregation | Aggregate multiple backend requests behind one gateway call. | NEW | `c-11-cloud-and-distributed.md`#gateway-aggregation | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Gateway Offloading | Offload shared concerns (TLS, auth) to a gateway. | NEW | `c-11-cloud-and-distributed.md`#gateway-offloading | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Gateway Routing | Route to multiple services behind one endpoint. | NEW | `c-11-cloud-and-distributed.md`#gateway-routing | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Geode | Geo-distributed nodes each serving any client region. | NEW | `c-11-cloud-and-distributed.md`#geode | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Health Endpoint Monitoring | Expose health-check endpoints polled by external tools. | NEW | `c-11-cloud-and-distributed.md`#health-endpoint-monitoring | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Index Table | Secondary indexes over frequently-queried fields. | NEW | `c-11-cloud-and-distributed.md`#index-table | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Leader Election | Elect one instance to coordinate a distributed task set. | NEW | `c-11-cloud-and-distributed.md`#leader-election | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Materialized View | Pre-computed read-optimized view over source data. | NEW | `c-11-cloud-and-distributed.md`#materialized-view | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Priority Queue | Serve higher-priority requests ahead of lower ones. | NEW | `c-11-cloud-and-distributed.md`#priority-queue | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Quarantine | Gate external assets to a quality bar before use. | NEW | `c-11-cloud-and-distributed.md`#quarantine | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Queue-Based Load Leveling | Buffer bursts with a queue between task and service. | NEW | `c-11-cloud-and-distributed.md`#queue-based-load-leveling | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Scheduler Agent Supervisor | Coordinate distributed actions with recovery on failure. | NEW | `c-11-cloud-and-distributed.md`#scheduler-agent-supervisor | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Sequential Convoy | Process related messages in order without blocking others. | NEW | `c-11-cloud-and-distributed.md`#sequential-convoy | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Sharding | Horizontally partition a data store into shards. | NEW | `c-11-cloud-and-distributed.md`#sharding | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Static Content Hosting | Serve static assets directly from storage/CDN. | NEW | `c-11-cloud-and-distributed.md`#static-content-hosting | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Valet Key | Hand clients a scoped token for direct resource access. | NEW | `c-11-cloud-and-distributed.md`#valet-key | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| API Gateway | Single entry point routing/aggregating microservice calls. | NEW | `c-11-cloud-and-distributed.md`#api-gateway | https://microservices.io/patterns/apigateway.html |
| Service Registry | A DB of service instances and their locations. | NEW | `c-11-cloud-and-distributed.md`#service-registry | https://microservices.io/patterns/service-registry.html |
| Service Discovery | Clients/servers locate service instances dynamically. | NEW | `c-11-cloud-and-distributed.md`#service-discovery | https://microservices.io/patterns/client-side-discovery.html |
| Database per Service | Each microservice owns its private database. | NEW | `c-11-cloud-and-distributed.md`#database-per-service | https://microservices.io/patterns/data/database-per-service.html |
| Two-Phase Commit | Atomic distributed commit via prepare + commit phases. | NEW | `c-11-cloud-and-distributed.md`#two-phase-commit | https://en.wikipedia.org/wiki/Two-phase_commit_protocol |
| Access Token | Pass a signed token carrying identity across services. | NEW | `c-11-cloud-and-distributed.md`#access-token | https://microservices.io/patterns/security/access-token.html |
| Ambassador | Client-side helper proxy for outbound calls. | v1: `c-07-resilience-and-integration.md`#ambassador | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Anti-Corruption Layer | Translation layer isolating your model from a foreign one. | v1: `c-07-resilience-and-integration.md`#anti-corruption-layer | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Bulkhead | Isolate resources into pools so one failure is contained. | v1: `c-07-resilience-and-integration.md`#bulkhead | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Circuit Breaker | Fail fast on a failing dependency, then probe to recover. | v1: `c-07-resilience-and-integration.md`#circuit-breaker | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Retry | Retry transient failures, ideally with backoff. | v1: `c-07-resilience-and-integration.md`#retry-and-backoff | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Rate Limiting | Client-side control of consumption to avoid throttling. | v1: `c-07-resilience-and-integration.md`#rate-limiter | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Throttling | Server-side control of resource consumption (dual of Rate Limiting). | v1: `c-07-resilience-and-integration.md`#rate-limiter | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Sidecar | Co-located companion process adding capabilities to an app. | v1: `c-07-resilience-and-integration.md`#sidecar | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Strangler Fig | Incrementally replace a legacy system behind a facade. | v1: `c-07-resilience-and-integration.md`#strangler-fig | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| CQRS | Separate read and write models/interfaces. | v1: `c-06-messaging-and-concurrency.md`#cqrs | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Event Sourcing | Persist state as an append-only event log. | v1: `c-06-messaging-and-concurrency.md`#event-sourcing | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Saga | Consistency across services via local txns + compensations. | v1: `c-06-messaging-and-concurrency.md`#saga | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Publisher-Subscriber | Announce events to many consumers, senders decoupled. | v1: `c-06-messaging-and-concurrency.md`#pub-sub | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Claim Check | Store payload externally, pass a reference (EIP origin). | v1: `c-10-enterprise-integration-patterns.md`#claim-check | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Competing Consumers | Parallel consumers on one channel (EIP origin). | v1: `c-10-enterprise-integration-patterns.md`#competing-consumers | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Messaging Bridge | Connect two messaging systems (EIP origin). | v1: `c-10-enterprise-integration-patterns.md`#messaging-bridge | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |
| Pipes and Filters | Chain reusable processing steps (EIP origin). | v1: `c-10-enterprise-integration-patterns.md`#pipes-and-filters | — | https://learn.microsoft.com/en-us/azure/architecture/patterns/ |

> Note: **Transactional Outbox** (microservices.io) is already v1 `c-06-messaging-and-concurrency.md`#outbox — not re-listed. The `c-10`/`c-06` targets above are the single homes for the four EIP-origin cloud dupes and the messaging dupes.

---

## Family 5 — Concurrency (POSA2 · Doug Lea · Go/Rust idioms)  → proposed home `c-12-concurrency-patterns.md`

POSA2 patterns cite Schmidt's POSA reference site; Java/classic patterns cite Wikipedia/JDK; Go idioms cite the Go blog. Actor/Reactor/Proactor/Producer-Consumer already live in v1 `c-06`; Extension Interface = Extension Object (homed in `c-08`).

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Active Object | Decouple method call from execution via a scheduled request queue. | NEW | `c-12-concurrency-patterns.md`#active-object | https://en.wikipedia.org/wiki/Active_object |
| Monitor Object | Serialize access to an object's methods via a single lock + conditions. | NEW | `c-12-concurrency-patterns.md`#monitor-object | https://en.wikipedia.org/wiki/Monitor_(synchronization) |
| Half-Sync Half-Async | Separate async I/O layer from synchronous processing via a queue. | NEW | `c-12-concurrency-patterns.md`#half-sync-half-async | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Leader-Followers | A pool of threads take turns as the I/O demultiplexing leader. | NEW | `c-12-concurrency-patterns.md`#leader-followers | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Thread-Specific Storage | Per-thread storage giving global-like access without sharing. | NEW | `c-12-concurrency-patterns.md`#thread-specific-storage | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Wrapper Facade | OO wrapper over low-level OS/concurrency APIs. | NEW | `c-12-concurrency-patterns.md`#wrapper-facade | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Component Configurator | Dynamically load/configure/swap service components at runtime. | NEW | `c-12-concurrency-patterns.md`#component-configurator | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Interceptor | Insert out-of-band handlers into a framework's event flow. | NEW | `c-12-concurrency-patterns.md`#interceptor | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Acceptor-Connector | Decouple connection establishment from the service using it. | NEW | `c-12-concurrency-patterns.md`#acceptor-connector | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Asynchronous Completion Token | Carry a token to dispatch async operation completions. | NEW | `c-12-concurrency-patterns.md`#asynchronous-completion-token | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Scoped Locking | Acquire/release a lock tied to a C++ block scope (RAII). | NEW | `c-12-concurrency-patterns.md`#scoped-locking | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Strategized Locking | Parameterize a component with a pluggable locking strategy. | NEW | `c-12-concurrency-patterns.md`#strategized-locking | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Thread-Safe Interface | Public methods lock, private methods assume the lock is held. | NEW | `c-12-concurrency-patterns.md`#thread-safe-interface | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Double-Checked Locking | Check-lock-recheck to lazily init a shared instance safely. | NEW | `c-12-concurrency-patterns.md`#double-checked-locking | https://en.wikipedia.org/wiki/Double-checked_locking |
| Guarded Suspension | Block a call until a precondition becomes true. | NEW | `c-12-concurrency-patterns.md`#guarded-suspension | https://en.wikipedia.org/wiki/Guarded_suspension |
| Balking | Return immediately if the object isn't in a valid state to act. | NEW | `c-12-concurrency-patterns.md`#balking | https://en.wikipedia.org/wiki/Balking_pattern |
| Read-Write Lock | Allow concurrent readers but exclusive writers. | NEW | `c-12-concurrency-patterns.md`#read-write-lock | https://en.wikipedia.org/wiki/Readers%E2%80%93writer_lock |
| Thread Pool | Reuse a bounded pool of worker threads for tasks. | NEW | `c-12-concurrency-patterns.md`#thread-pool | https://en.wikipedia.org/wiki/Thread_pool |
| Future and Promise | A placeholder for a value computed asynchronously. | NEW | `c-12-concurrency-patterns.md`#future-and-promise | https://en.wikipedia.org/wiki/Futures_and_promises |
| Fork-Join | Recursively split work, run in parallel, then join results. | NEW | `c-12-concurrency-patterns.md`#fork-join | https://en.wikipedia.org/wiki/Fork%E2%80%93join_model |
| Barrier | Make threads wait until all reach a synchronization point. | NEW | `c-12-concurrency-patterns.md`#barrier | https://en.wikipedia.org/wiki/Barrier_(computer_science) |
| Latch | A one-shot gate that opens once a count reaches zero. | NEW | `c-12-concurrency-patterns.md`#latch | https://docs.oracle.com/javase/8/docs/api/java/util/concurrent/CountDownLatch.html |
| Semaphore | Limit concurrent access to a resource via permits. | NEW | `c-12-concurrency-patterns.md`#semaphore | https://en.wikipedia.org/wiki/Semaphore_(programming) |
| Immutable Object | Thread-safety by construction — state never changes after creation. | NEW | `c-12-concurrency-patterns.md`#immutable-object | https://en.wikipedia.org/wiki/Immutable_object |
| Copy-on-Write | Share until a writer needs a private copy. | NEW | `c-12-concurrency-patterns.md`#copy-on-write | https://en.wikipedia.org/wiki/Copy-on-write |
| Work Stealing | Idle workers steal tasks from busy workers' queues. | NEW | `c-12-concurrency-patterns.md`#work-stealing | https://en.wikipedia.org/wiki/Work_stealing |
| Fan-Out Fan-In | Distribute work to many workers, then merge their results. | NEW | `c-12-concurrency-patterns.md`#fan-out-fan-in | https://go.dev/blog/pipelines |
| Pipeline | Stages connected by channels, each consuming the prior's output. | NEW | `c-12-concurrency-patterns.md`#pipeline | https://go.dev/blog/pipelines |
| Worker Pool | Fixed set of workers draining a shared task channel. | NEW | `c-12-concurrency-patterns.md`#worker-pool | https://gobyexample.com/worker-pools |
| Reactor | Single-threaded event loop dispatching on I/O readiness. | v1: `c-06-messaging-and-concurrency.md`#reactor | — | https://en.wikipedia.org/wiki/Reactor_pattern |
| Proactor | Dispatch completion handlers for async (completion-based) I/O. | v1: `c-06-messaging-and-concurrency.md`#proactor | — | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |
| Producer-Consumer | Decouple production/consumption via a bounded buffer. | v1: `c-06-messaging-and-concurrency.md`#producer-consumer | — | https://en.wikipedia.org/wiki/Producer%E2%80%93consumer_problem |
| Actor | Isolated actors communicate only via async messages. | v1: `c-06-messaging-and-concurrency.md`#actor | — | https://en.wikipedia.org/wiki/Actor_model |
| Extension Interface | Add interfaces to a component (= Extension Object). | v1: `c-08-gof-variants-and-lesser-known.md`#extension-object | — | https://www.dre.vanderbilt.edu/~schmidt/POSA/ |

---

## Family 6 — Functional & Reactive  → proposed home `c-13-functional-and-reactive.md`

Algebraic structures cite the Fantasy Land spec / typelevel Cats / Haskell; reactive rows cite Reactive Streams and ReactiveX; the rest cite canonical Wikipedia/vendor pages (all captured in `raw/docs/p2-reactivex-and-fantasyland.md`). None overlap v1.

| Pattern | 1-line intent | Status | Proposed home | Canonical source URL |
| --- | --- | --- | --- | --- |
| Algebraic Data Type | Model data as sums (variants) and products (records). | NEW | `c-13-functional-and-reactive.md`#algebraic-data-type | https://en.wikipedia.org/wiki/Algebraic_data_type |
| Pattern Matching | Destructure and branch on a value's shape/variant. | NEW | `c-13-functional-and-reactive.md`#pattern-matching | https://en.wikipedia.org/wiki/Pattern_matching |
| Option and Maybe | Encode presence/absence without null. | NEW | `c-13-functional-and-reactive.md`#option-and-maybe | https://en.wikipedia.org/wiki/Option_type |
| Either and Result | Encode success-or-failure as a typed value. | NEW | `c-13-functional-and-reactive.md`#either-and-result | https://en.wikipedia.org/wiki/Result_type |
| Functor | A container/context that can be mapped over (`map`). | NEW | `c-13-functional-and-reactive.md`#functor | https://github.com/fantasyland/fantasy-land |
| Applicative Functor | Apply a wrapped function to wrapped values (`ap`). | NEW | `c-13-functional-and-reactive.md`#applicative-functor | https://github.com/fantasyland/fantasy-land |
| Monad | Sequence context-carrying computations (`flatMap`/`bind`). | NEW | `c-13-functional-and-reactive.md`#monad | https://github.com/fantasyland/fantasy-land |
| Monoid | An associative combine plus an identity element. | NEW | `c-13-functional-and-reactive.md`#monoid | https://github.com/fantasyland/fantasy-land |
| Semigroup | An associative combine operation (no identity required). | NEW | `c-13-functional-and-reactive.md`#semigroup | https://github.com/fantasyland/fantasy-land |
| Foldable and Traversable | Reduce/traverse a structure, collecting effects. | NEW | `c-13-functional-and-reactive.md`#foldable-and-traversable | https://github.com/fantasyland/fantasy-land |
| Reader Monad | Thread a shared read-only environment through computations. | NEW | `c-13-functional-and-reactive.md`#reader-monad | https://typelevel.org/cats/ |
| Writer Monad | Accumulate a log/output alongside a computation. | NEW | `c-13-functional-and-reactive.md`#writer-monad | https://typelevel.org/cats/ |
| State Monad | Thread mutable-looking state functionally and purely. | NEW | `c-13-functional-and-reactive.md`#state-monad | https://typelevel.org/cats/ |
| Free Monad | Build programs as data, interpreted separately from effects. | NEW | `c-13-functional-and-reactive.md`#free-monad | https://typelevel.org/cats/ |
| Tagless Final | Encode DSLs via type-class methods, interpreter-agnostic. | NEW | `c-13-functional-and-reactive.md`#tagless-final | https://okmij.org/ftp/tagless-final/ |
| Lens and Optics | Composable getters/setters for immutable nested data. | NEW | `c-13-functional-and-reactive.md`#lens-and-optics | https://hackage.haskell.org/package/lens |
| Currying | Turn a multi-arg function into nested single-arg functions. | NEW | `c-13-functional-and-reactive.md`#currying | https://en.wikipedia.org/wiki/Currying |
| Partial Application | Fix some arguments to produce a smaller-arity function. | NEW | `c-13-functional-and-reactive.md`#partial-application | https://en.wikipedia.org/wiki/Partial_application |
| Function Composition | Combine functions so one's output feeds the next (compose/pipe). | NEW | `c-13-functional-and-reactive.md`#function-composition | https://en.wikipedia.org/wiki/Function_composition_(computer_science) |
| Memoization | Cache a pure function's results by its inputs. | NEW | `c-13-functional-and-reactive.md`#memoization | https://en.wikipedia.org/wiki/Memoization |
| Trampoline | Run recursion as a loop of thunks to avoid stack overflow. | NEW | `c-13-functional-and-reactive.md`#trampoline | https://en.wikipedia.org/wiki/Trampoline_(computing) |
| Continuation Passing Style | Pass "what to do next" explicitly as a continuation. | NEW | `c-13-functional-and-reactive.md`#continuation-passing-style | https://en.wikipedia.org/wiki/Continuation-passing_style |
| Transducer | Composable, source-independent transformation of reductions. | NEW | `c-13-functional-and-reactive.md`#transducer | https://clojure.org/reference/transducers |
| Immutable Data | Values that never change after construction. | NEW | `c-13-functional-and-reactive.md`#immutable-data | https://en.wikipedia.org/wiki/Immutable_object |
| Persistent Data Structure | Updates yield new versions sharing structure with old. | NEW | `c-13-functional-and-reactive.md`#persistent-data-structure | https://en.wikipedia.org/wiki/Persistent_data_structure |
| Observable and Reactive Streams | Async streams of values with operators over them. | NEW | `c-13-functional-and-reactive.md`#observable-and-reactive-streams | https://www.reactive-streams.org/ |
| Backpressure | Let a slow consumer signal producers to slow down. | NEW | `c-13-functional-and-reactive.md`#backpressure | https://www.reactive-streams.org/ |
| Debounce and Throttle | Rate-limit event streams by time (settle vs sample). | NEW | `c-13-functional-and-reactive.md`#debounce-and-throttle | https://reactivex.io/documentation/operators/debounce.html |
| Signal | A time-varying reactive value that auto-propagates changes. | NEW | `c-13-functional-and-reactive.md`#signal | https://en.wikipedia.org/wiki/Reactive_programming |
| Effect | Represent side effects as descriptions run by a runtime. | NEW | `c-13-functional-and-reactive.md`#effect | https://en.wikipedia.org/wiki/Effect_system |
| Zipper | A structure with a focused location for local navigation/edits. | NEW | `c-13-functional-and-reactive.md`#zipper | https://en.wikipedia.org/wiki/Zipper_(data_structure) |

---

# Proposed new files & anchor contract (c-08 … c-13)

Downstream authors MUST create these files in `part-c-design-patterns/` and use these `## Headings` **verbatim and in this order** so the anchors below resolve. Headings are chosen so GitHub auto-slugs match the `#slug` shown (no slashes/parentheses in headings). Each file should also carry the usual lesson front-matter + a "How to choose among these" opener + a "Takeaways" closer to match `c-01`…`c-07`, but those non-pattern sections are author's discretion and are NOT anchor targets referenced by the taxonomy.

## `c-08-gof-variants-and-lesser-known.md` (19 patterns)
1. `## Multiton` → `#multiton`
2. `## Monostate` → `#monostate`
3. `## Lazy Initialization` → `#lazy-initialization`
4. `## Marker Interface` → `#marker-interface`
5. `## Fluent Interface` → `#fluent-interface`
6. `## Type Object` → `#type-object`
7. `## Property List` → `#property-list`
8. `## Extension Object` → `#extension-object`
9. `## Role Object` → `#role-object`
10. `## Servant` → `#servant`
11. `## Twin` → `#twin`
12. `## Delegation` → `#delegation`
13. `## Service Locator` → `#service-locator`
14. `## RAII` → `#raii`
15. `## Pimpl` → `#pimpl`
16. `## Mixin` → `#mixin`
17. `## Private Class Data` → `#private-class-data`
18. `## Object Mother` → `#object-mother`
19. `## Curiously Recurring Template Pattern` → `#curiously-recurring-template-pattern`

## `c-09-enterprise-poeaa-remainder.md` (38 patterns)
1. `## Transaction Script` → `#transaction-script`
2. `## Domain Model` → `#domain-model`
3. `## Table Module` → `#table-module`
4. `## Identity Field` → `#identity-field`
5. `## Foreign Key Mapping` → `#foreign-key-mapping`
6. `## Association Table Mapping` → `#association-table-mapping`
7. `## Dependent Mapping` → `#dependent-mapping`
8. `## Embedded Value` → `#embedded-value`
9. `## Serialized LOB` → `#serialized-lob`
10. `## Single Table Inheritance` → `#single-table-inheritance`
11. `## Class Table Inheritance` → `#class-table-inheritance`
12. `## Concrete Table Inheritance` → `#concrete-table-inheritance`
13. `## Inheritance Mappers` → `#inheritance-mappers`
14. `## Metadata Mapping` → `#metadata-mapping`
15. `## Query Object` → `#query-object`
16. `## Model View Controller` → `#model-view-controller`
17. `## Page Controller` → `#page-controller`
18. `## Front Controller` → `#front-controller`
19. `## Template View` → `#template-view`
20. `## Transform View` → `#transform-view`
21. `## Two Step View` → `#two-step-view`
22. `## Application Controller` → `#application-controller`
23. `## Remote Facade` → `#remote-facade`
24. `## Optimistic Offline Lock` → `#optimistic-offline-lock`
25. `## Pessimistic Offline Lock` → `#pessimistic-offline-lock`
26. `## Coarse-Grained Lock` → `#coarse-grained-lock`
27. `## Implicit Lock` → `#implicit-lock`
28. `## Client Session State` → `#client-session-state`
29. `## Server Session State` → `#server-session-state`
30. `## Database Session State` → `#database-session-state`
31. `## Gateway` → `#gateway`
32. `## Service Stub` → `#service-stub`
33. `## Record Set` → `#record-set`
34. `## Mapper` → `#mapper`
35. `## Layer Supertype` → `#layer-supertype`
36. `## Separated Interface` → `#separated-interface`
37. `## Registry` → `#registry`
38. `## Plugin` → `#plugin`

> Cross-ref (do NOT re-author): PoEAA Repository → `c-04-ddd-tactical-patterns.md`#repository; Value Object → `c-04`…#value-object; Service Layer/DTO/Unit of Work/Data Mapper/Active Record/Table Data Gateway/Row Data Gateway/Identity Map/Lazy Load/Money/Special Case → `c-05-enterprise-patterns.md`. Name-clash note: this file's `#gateway` (PoEAA) is distinct from EIP `c-10`#messaging-gateway, and this file's `#mapper` is distinct from EIP `c-10`#messaging-mapper and from `c-05`#data-mapper.

## `c-10-enterprise-integration-patterns.md` (59 patterns)
1. `## Message Channel` → `#message-channel`
2. `## Message` → `#message`
3. `## Pipes and Filters` → `#pipes-and-filters`
4. `## Message Router` → `#message-router`
5. `## Message Translator` → `#message-translator`
6. `## Message Endpoint` → `#message-endpoint`
7. `## Point-to-Point Channel` → `#point-to-point-channel`
8. `## Datatype Channel` → `#datatype-channel`
9. `## Invalid Message Channel` → `#invalid-message-channel`
10. `## Dead Letter Channel` → `#dead-letter-channel`
11. `## Guaranteed Delivery` → `#guaranteed-delivery`
12. `## Channel Adapter` → `#channel-adapter`
13. `## Messaging Bridge` → `#messaging-bridge`
14. `## Command Message` → `#command-message`
15. `## Document Message` → `#document-message`
16. `## Event Message` → `#event-message`
17. `## Request-Reply` → `#request-reply`
18. `## Return Address` → `#return-address`
19. `## Correlation Identifier` → `#correlation-identifier`
20. `## Message Sequence` → `#message-sequence`
21. `## Message Expiration` → `#message-expiration`
22. `## Format Indicator` → `#format-indicator`
23. `## Content-Based Router` → `#content-based-router`
24. `## Message Filter` → `#message-filter`
25. `## Dynamic Router` → `#dynamic-router`
26. `## Recipient List` → `#recipient-list`
27. `## Splitter` → `#splitter`
28. `## Aggregator` → `#aggregator`
29. `## Resequencer` → `#resequencer`
30. `## Composed Message Processor` → `#composed-message-processor`
31. `## Scatter-Gather` → `#scatter-gather`
32. `## Routing Slip` → `#routing-slip`
33. `## Process Manager` → `#process-manager`
34. `## Message Broker` → `#message-broker`
35. `## Envelope Wrapper` → `#envelope-wrapper`
36. `## Content Enricher` → `#content-enricher`
37. `## Content Filter` → `#content-filter`
38. `## Claim Check` → `#claim-check`
39. `## Normalizer` → `#normalizer`
40. `## Canonical Data Model` → `#canonical-data-model`
41. `## Messaging Gateway` → `#messaging-gateway`
42. `## Messaging Mapper` → `#messaging-mapper`
43. `## Transactional Client` → `#transactional-client`
44. `## Polling Consumer` → `#polling-consumer`
45. `## Event-Driven Consumer` → `#event-driven-consumer`
46. `## Competing Consumers` → `#competing-consumers`
47. `## Message Dispatcher` → `#message-dispatcher`
48. `## Selective Consumer` → `#selective-consumer`
49. `## Durable Subscriber` → `#durable-subscriber`
50. `## Idempotent Receiver` → `#idempotent-receiver`
51. `## Service Activator` → `#service-activator`
52. `## Control Bus` → `#control-bus`
53. `## Detour` → `#detour`
54. `## Wire Tap` → `#wire-tap`
55. `## Message History` → `#message-history`
56. `## Message Store` → `#message-store`
57. `## Smart Proxy` → `#smart-proxy`
58. `## Test Message` → `#test-message`
59. `## Channel Purger` → `#channel-purger`

> Cross-ref (do NOT re-author): Message Bus → `c-06-messaging-and-concurrency.md`#message-bus; Publish-Subscribe Channel → `c-06`…#pub-sub. `#process-manager` (orchestration) cross-refs `c-06`#saga; `#message-broker` (routing hub) is distinct from `c-06`#message-bus (shared backbone).

## `c-11-cloud-and-distributed.md` (32 patterns)
1. `## Asynchronous Request-Reply` → `#asynchronous-request-reply`
2. `## Backends for Frontends` → `#backends-for-frontends`
3. `## Cache-Aside` → `#cache-aside`
4. `## Choreography` → `#choreography`
5. `## Compensating Transaction` → `#compensating-transaction`
6. `## Compute Resource Consolidation` → `#compute-resource-consolidation`
7. `## Deployment Stamps` → `#deployment-stamps`
8. `## External Configuration Store` → `#external-configuration-store`
9. `## Federated Identity` → `#federated-identity`
10. `## Gatekeeper` → `#gatekeeper`
11. `## Gateway Aggregation` → `#gateway-aggregation`
12. `## Gateway Offloading` → `#gateway-offloading`
13. `## Gateway Routing` → `#gateway-routing`
14. `## Geode` → `#geode`
15. `## Health Endpoint Monitoring` → `#health-endpoint-monitoring`
16. `## Index Table` → `#index-table`
17. `## Leader Election` → `#leader-election`
18. `## Materialized View` → `#materialized-view`
19. `## Priority Queue` → `#priority-queue`
20. `## Quarantine` → `#quarantine`
21. `## Queue-Based Load Leveling` → `#queue-based-load-leveling`
22. `## Scheduler Agent Supervisor` → `#scheduler-agent-supervisor`
23. `## Sequential Convoy` → `#sequential-convoy`
24. `## Sharding` → `#sharding`
25. `## Static Content Hosting` → `#static-content-hosting`
26. `## Valet Key` → `#valet-key`
27. `## API Gateway` → `#api-gateway`
28. `## Service Registry` → `#service-registry`
29. `## Service Discovery` → `#service-discovery`
30. `## Database per Service` → `#database-per-service`
31. `## Two-Phase Commit` → `#two-phase-commit`
32. `## Access Token` → `#access-token`

> Cross-ref (do NOT re-author): Ambassador/ACL/Bulkhead/Circuit Breaker/Retry/Rate Limiting/Throttling/Sidecar/Strangler Fig → `c-07-resilience-and-integration.md`; CQRS/Event Sourcing/Saga/Publisher-Subscriber/Transactional Outbox → `c-06-messaging-and-concurrency.md`; Claim Check/Competing Consumers/Messaging Bridge/Pipes and Filters → `c-10-enterprise-integration-patterns.md`. Name-clash note: `#gateway-routing`/`#gateway-aggregation`/`#gateway-offloading`/`#api-gateway` are distinct from PoEAA `c-09`#gateway and EIP `c-10`#messaging-gateway.

## `c-12-concurrency-patterns.md` (29 patterns)
1. `## Active Object` → `#active-object`
2. `## Monitor Object` → `#monitor-object`
3. `## Half-Sync Half-Async` → `#half-sync-half-async`
4. `## Leader-Followers` → `#leader-followers`
5. `## Thread-Specific Storage` → `#thread-specific-storage`
6. `## Wrapper Facade` → `#wrapper-facade`
7. `## Component Configurator` → `#component-configurator`
8. `## Interceptor` → `#interceptor`
9. `## Acceptor-Connector` → `#acceptor-connector`
10. `## Asynchronous Completion Token` → `#asynchronous-completion-token`
11. `## Scoped Locking` → `#scoped-locking`
12. `## Strategized Locking` → `#strategized-locking`
13. `## Thread-Safe Interface` → `#thread-safe-interface`
14. `## Double-Checked Locking` → `#double-checked-locking`
15. `## Guarded Suspension` → `#guarded-suspension`
16. `## Balking` → `#balking`
17. `## Read-Write Lock` → `#read-write-lock`
18. `## Thread Pool` → `#thread-pool`
19. `## Future and Promise` → `#future-and-promise`
20. `## Fork-Join` → `#fork-join`
21. `## Barrier` → `#barrier`
22. `## Latch` → `#latch`
23. `## Semaphore` → `#semaphore`
24. `## Immutable Object` → `#immutable-object`
25. `## Copy-on-Write` → `#copy-on-write`
26. `## Work Stealing` → `#work-stealing`
27. `## Fan-Out Fan-In` → `#fan-out-fan-in`
28. `## Pipeline` → `#pipeline`
29. `## Worker Pool` → `#worker-pool`

> Cross-ref (do NOT re-author): Reactor/Proactor/Producer-Consumer/Actor → `c-06-messaging-and-concurrency.md`; Extension Interface = Extension Object → `c-08-gof-variants-and-lesser-known.md`#extension-object. Name-clash note: this file's `#pipeline` (concurrent stages) is distinct from EIP `c-10`#pipes-and-filters and from `c-13`#function-composition.

## `c-13-functional-and-reactive.md` (31 patterns)
1. `## Algebraic Data Type` → `#algebraic-data-type`
2. `## Pattern Matching` → `#pattern-matching`
3. `## Option and Maybe` → `#option-and-maybe`
4. `## Either and Result` → `#either-and-result`
5. `## Functor` → `#functor`
6. `## Applicative Functor` → `#applicative-functor`
7. `## Monad` → `#monad`
8. `## Monoid` → `#monoid`
9. `## Semigroup` → `#semigroup`
10. `## Foldable and Traversable` → `#foldable-and-traversable`
11. `## Reader Monad` → `#reader-monad`
12. `## Writer Monad` → `#writer-monad`
13. `## State Monad` → `#state-monad`
14. `## Free Monad` → `#free-monad`
15. `## Tagless Final` → `#tagless-final`
16. `## Lens and Optics` → `#lens-and-optics`
17. `## Currying` → `#currying`
18. `## Partial Application` → `#partial-application`
19. `## Function Composition` → `#function-composition`
20. `## Memoization` → `#memoization`
21. `## Trampoline` → `#trampoline`
22. `## Continuation Passing Style` → `#continuation-passing-style`
23. `## Transducer` → `#transducer`
24. `## Immutable Data` → `#immutable-data`
25. `## Persistent Data Structure` → `#persistent-data-structure`
26. `## Observable and Reactive Streams` → `#observable-and-reactive-streams`
27. `## Backpressure` → `#backpressure`
28. `## Debounce and Throttle` → `#debounce-and-throttle`
29. `## Signal` → `#signal`
30. `## Effect` → `#effect`
31. `## Zipper` → `#zipper`

---

# Count summary

| Proposed file | Family | NEW patterns | Dedup rows shown in section |
| --- | --- | ---: | ---: |
| `c-08-gof-variants-and-lesser-known.md` | GoF remainder / variants | 19 | (GoF-23 + Object Pool + DI covered — shown as a note, not rows) |
| `c-09-enterprise-poeaa-remainder.md` | PoEAA (Fowler) remainder | 38 | 13 (11→c-05, 2→c-04) |
| `c-10-enterprise-integration-patterns.md` | Enterprise Integration Patterns | 59 | 2 (→c-06) |
| `c-11-cloud-and-distributed.md` | Cloud / Distributed | 32 | 17 (13→v1 c-06/c-07, 4→c-10) |
| `c-12-concurrency-patterns.md` | Concurrency | 29 | 5 (4→c-06, 1→c-08) |
| `c-13-functional-and-reactive.md` | Functional / Reactive | 31 | 0 |
| **Total NEW** | — | **208** | — |

- **v1 baseline (already covered):** 64 patterns across `c-01`…`c-07`.
- **NEW patterns proposed:** **208** across `c-08`…`c-13`.
- **Dedup rows explicitly mapped in the tables:** 37 (13 + 2 + 17 + 5), plus the 25 GoF-23/Object Pool/DI covered via the Family-1 note.
- **Total distinct universe enumerated (single-homed):** ≈ **272** patterns (64 v1 + 208 new), with all cross-family duplicates resolved to exactly one home.
- **Raw provenance:** 6 canonical catalog/index extracts saved under `raw/docs/p2-*.md` (refactoring.guru, martinfowler eaaCatalog, EIP TOC, Azure Cloud Design Patterns, Wikipedia concurrency + POSA2, ReactiveX + Fantasy Land + Reactive Streams).

# Provenance & honesty notes
- Every source URL is either a page actually fetched this session (refactoring.guru catalog, Fowler eaaCatalog with confirmed per-pattern URLs, EIP TOC, Azure catalog, Wikipedia concurrency, ReactiveX operators, Fantasy Land) or a stable, well-known canonical URL (Wikipedia per-pattern articles, Schmidt POSA site, microservices.io, typelevel Cats, Go blog, cppreference). **No URLs were fabricated.**
- EIP and Azure rows cite the canonical **index** URL (per-pattern page filenames were not exposed by the fetched index; citing the index is honest rather than guessing ~100 filenames). PoEAA rows cite confirmed per-pattern `eaaCatalog` URLs (the fetch returned each one).
- A few Family-1 entries are idioms rather than strict GoF patterns (RAII, Pimpl, CRTP, Mixin, Monostate); they are genuinely established and are flagged in-intent. Downstream authors may reclassify.
- MVC and the EIP "Integration Styles" are dual-nature (also architectural styles); homed here per their catalog origin (PoEAA / EIP) and flagged for the Part A styles wave to prevent overlap.
