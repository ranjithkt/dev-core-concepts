---
concept: Lifecycle & supervision role real-world exemplars (Controller, Manager, Monitor, Watchdog, Container, Runtime, Host, Kernel, Supervisor)
source: GitHub — kubernetes, systemd, moby, runc, erlang/otp, dotnet/runtime
url: https://github.com/kubernetes/kubernetes
hub_or_docs: github
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# GitHub — Lifecycle & Supervision exemplars (→ d-05)

- **kubernetes/kubernetes** — https://github.com/kubernetes/kubernetes
  Evidence: `kube-controller-manager` (a **Manager** aggregating dozens of reconciliation **Controllers**), `kubelet` (node-agent **Monitor**), controller-runtime for Operators. Anchors #controller, #manager, #monitor. (Docs: kubernetes.io/docs/concepts/architecture/controller/)
- **systemd/systemd** — https://github.com/systemd/systemd
  Evidence: service **Manager**/**Host** (PID 1), `sd_notify(WATCHDOG=1)` software **Watchdog**, restart policies. Anchors #manager, #watchdog, #host.
- **moby/moby** (Docker Engine) — https://github.com/moby/moby ; **opencontainers/runc** — https://github.com/opencontainers/runc ; **containerd/containerd** — https://github.com/containerd/containerd
  Evidence: **Container** isolation units + container **Runtime**. Anchors #container, #runtime.
- **erlang/otp** — https://github.com/erlang/otp
  Evidence: the `supervisor` behaviour + supervision trees — origin of the **Supervisor** role. Anchors #supervisor. (Docs: erlang.org/doc/system/sup_princ.md)
- **dotnet/runtime** — https://github.com/dotnet/runtime ; **openjdk/jdk** — https://github.com/openjdk/jdk
  Evidence: managed-code **Runtime** / **Kernel** substrate (CLR / HotSpot JVM: JIT, GC, scheduler). Anchors #runtime, #kernel.
- **dotnet/aspnetcore** — https://github.com/dotnet/aspnetcore
  Evidence: Generic **Host** + `IHostedService`/`BackgroundService`; startup **Bootstrapper/Composer** (Composition Root). Anchors #host, #bootstrapper-composer, #assembler.

## Sentinel / Governor / Kernel corroboration
- **Redis Sentinel** — https://github.com/redis/redis (`sentinel.c`; docs https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/): monitors masters/replicas, performs failover — canonical **Sentinel** role (#sentinel).
- **Governor**: PostgreSQL HA "Patroni" template + the general control-theory "governor" (rate/throughput regulator). zalando/patroni — https://github.com/zalando/patroni (#governor; also see resilience4j RateLimiter for throughput governance).
- **Microkernel/Kernel**: torvalds/linux — https://github.com/torvalds/linux (the OS **Kernel**); microkernel/plugin architecture exemplars: microsoft/vscode (extension host), eclipse-platform (OSGi plugins) → a-02 #microkernel-plugin.
