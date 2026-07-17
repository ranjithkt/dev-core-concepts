---
concept: Container / Watchdog / Host (OCI runtime, systemd sd_notify watchdog)
source: Open Container Initiative Runtime Spec + systemd/Podman sd_notify docs
url: https://specs.opencontainers.org/runtime-spec/
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# OCI Runtime Spec + systemd Watchdog (→ d-05 #container, #watchdog, #host, #runtime)

## OCI Runtime Spec → d-05 #container, #runtime
URL: https://specs.opencontainers.org/runtime-spec/ (served from opencontainers/runtime-spec on GitHub)
Release note (https://opencontainers.org/posts/blog/2025-11-04-oci-runtime-spec-v1-3/):
> "The OCI Runtime Spec defines the behavior and the configuration interface of low-level container runtimes such as runc. The spec is also implemented by crun, youki, gVisor, Kata Containers, and others. These low-level container runtimes are usually called from high-level container runtimes such as containerd and CRI-O."

The **Container** role = OS-level isolation unit (namespaces + cgroups) defined by a config bundle; **runc/crun** = the container *runtime* that instantiates it. Distinct from language **runtimes** (JVM HotSpot, .NET CLR) which are managed-code execution environments.

## systemd sd_notify Watchdog → d-05 #watchdog, #host
The systemd service manager acts as a **Host** that supervises services; `Type=notify` + the `WATCHDOG_USEC`/`sd_notify(WATCHDOG=1)` protocol implements a **software watchdog**: a service must periodically ping or systemd kills+restarts it.
Podman/OCI proxying (https://docs.podman.io/en/v4.3/markdown/options/sdnotify.html):
> "Determines how to use the NOTIFY_SOCKET, as passed with systemd and Type=notify. Default is container, which means allow the OCI runtime to proxy the socket into the container to receive ready notification."
Red Hat (https://developers.redhat.com/blog/2019/04/24/how-to-run-systemd-in-a-container):
> "Systemd has the ability to hold up secondary services from starting that rely on a containerized service starting. Podman can pass down the SD_NOTIFY Socket to the containerized service, so it can notify systemd when it is ready to begin servicing requests."

## Significance
Anchors three d-05 role names at once: **Container** (OCI isolation unit), **Watchdog** (systemd sd_notify keep-alive / hardware+software watchdog timers), **Host/Runtime** (systemd as service host; the OCI/CLR/JVM runtime as the execution substrate).

Real-world exemplars: opencontainers/runc, moby/moby (Docker), systemd/systemd, containerd/containerd. See hubs notes.
