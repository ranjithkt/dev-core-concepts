---
concept: Host / Bootstrapper / Composition Root / Assembler / Runtime
source: Microsoft Learn — .NET Generic Host / IHostedService; Mark Seemann — Composition Root
url: https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# .NET Generic Host + Composition Root (→ d-05 #host, #bootstrapper-composer, #assembler, #runtime)

## .NET Generic Host / IHostedService → d-05 #host
URL: https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host
The **Host** encapsulates an app's resources and lifetime: DI container, configuration, logging, and `IHostedService`/`BackgroundService` background workers, plus graceful start/stop.
> `IHostedService` defines an interface for background tasks managed by the Generic Host; `BackgroundService` is a base class providing a simplified implementation of `ExecuteAsync`. Registered via DI in `Program.cs` using `AddHostedService`.
Evidence: canonical modern origin of "**Host**" as a lifecycle role — it *starts, runs, and stops* the app's long-lived services (analogous to systemd hosting units, or a servlet container hosting web apps).

## Composition Root / Bootstrapper → d-05 #bootstrapper-composer, #assembler
Concept popularized by Mark Seemann, *Dependency Injection in .NET* (and *…Principles, Practices, and Patterns*).
> The **Composition Root** is the single, unique location in an application — as close as possible to the entry point (`Main`/`Startup`/`Program`) — where the entire object graph is composed by the DI container. All wiring ("assembling") happens here; the rest of the app stays ignorant of the container.
Evidence: this is exactly the course's **Bootstrapper / Composer** and **Assembler** role names — the component that wires collaborators together at startup. See also the DI/IoC authoritative anchor: Fowler, "Inversion of Control Containers and the Dependency Injection pattern" (https://martinfowler.com/articles/injection.html).

## Runtime → d-05 #runtime
Language/managed **runtimes** (JVM HotSpot, .NET CLR/CoreCLR) provide the execution substrate: JIT/GC, threading, type loading. Distinct from container *runtimes* (runc/crun) and from application *hosts* (Generic Host, systemd).

Real-world exemplars: dotnet/runtime (CLR), openjdk (HotSpot JVM), dotnet Generic Host in ASP.NET Core; Spring Boot `SpringApplication.run` (JVM composition root/host analog).
