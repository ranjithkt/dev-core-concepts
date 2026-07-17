---
concept: Mapper, Translator, Processor
source: MapStruct (mapstruct/mapstruct)
url: https://github.com/mapstruct/mapstruct
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# MapStruct (mapstruct/mapstruct)

**Concepts:** Mapper, Translator, Processor

**Evidence:** Annotation processor generating type-safe bean mappers at compile time (no reflection).

**Extract:**

> MapStruct is a Java annotation processor designed to generate type-safe and high-performance mappers for Java bean classes, including support for Java 16+ records. At compile time MapStruct will generate an implementation of this interface using plain Java method invocations for mapping between source and target objects, i.e. no reflection is involved.
