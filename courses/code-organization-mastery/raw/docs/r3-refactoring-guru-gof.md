---
concept: GoF Design Patterns (Creational / Structural / Behavioral)
source: Refactoring.Guru — Design Patterns
url: https://refactoring.guru/design-patterns
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Refactoring.Guru — Design Patterns (GoF catalog)

Authoritative modern reference for the 23 Gang-of-Four patterns (based on Gamma/Helm/Johnson/Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, 1994). Maps to course files **c-01 (creational)**, **c-02 (structural)**, **c-03 (behavioral)**.

Catalog / classification pages:
- https://refactoring.guru/design-patterns/catalog
- https://refactoring.guru/design-patterns/classification
- https://refactoring.guru/design-patterns/creational-patterns
- https://refactoring.guru/design-patterns/structural-patterns
- https://refactoring.guru/design-patterns/behavioral-patterns

## Verbatim extract (classification)
> "Design patterns differ by their complexity, level of detail and scale of applicability to the entire system being designed. ... all patterns can be categorized by their intent, or purpose. This book covers three main groups of patterns:
> - **Creational patterns** provide object creation mechanisms that increase flexibility and reuse of existing code.
> - **Structural patterns** explain how to assemble objects and classes into larger structures, while keeping these structures flexible and efficient.
> - **Behavioral patterns** take care of effective communication and the assignment of responsibilities between objects."

## Creational (→ c-01)
> Factory Method: "Provides an interface for creating objects in a superclass, but allows subclasses to alter the type of objects that will be created."
> Abstract Factory: "Lets you produce families of related objects without specifying their concrete classes."
> Builder: "Lets you construct complex objects step by step. ... produce different types and representations of an object using the same construction code."
> Prototype: "Lets you copy existing objects without making your code dependent on their classes."
> Singleton: "Lets you ensure that a class has only one instance, while providing a global access point to this instance."

(Object Pool and Dependency Injection are course-added creational-adjacent patterns; Object Pool documented at https://refactoring.guru/pattern-object-pool ; DI authoritative anchor is Fowler https://martinfowler.com/articles/injection.html — see hubs/autofac extract.)

## Structural (→ c-02)
> Adapter: "Allows objects with incompatible interfaces to collaborate."
> Bridge: "Lets you split a large class or a set of closely related classes into two separate hierarchies—abstraction and implementation—which can be developed independently of each other."
> Composite: "Lets you compose objects into tree structures and then work with these structures as if they were individual objects."
> Decorator: "Lets you attach new behaviors to objects by placing these objects inside special wrapper objects that contain the behaviors."
> Facade: "Provides a simplified interface to a library, a framework, or any other complex set of classes."
> Flyweight: "Lets you fit more objects into the available amount of RAM by sharing common parts of state between multiple objects instead of keeping all of the data in each object."
> Proxy: "Lets you provide a substitute or placeholder for another object. A proxy controls access to the original object..."

## Behavioral (→ c-03)
Catalog lists: Chain of Responsibility, Command, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor (plus Interpreter from the original GoF book; Null Object is a course-added behavioral pattern, canonical ref Fowler/Woolf https://martinfowler.com/eaaCatalog/specialCase.html and https://en.wikipedia.org/wiki/Null_object_pattern).
> "Behavioral patterns are concerned with algorithms and the assignment of responsibilities between objects."

Note: refactoring.guru groups the classic 22–23 patterns; Interpreter is documented in the original GoF text (course c-03 keeps it). Real-world exemplar repo for all of these: GitHub iluwatar/java-design-patterns (see hubs extract).
