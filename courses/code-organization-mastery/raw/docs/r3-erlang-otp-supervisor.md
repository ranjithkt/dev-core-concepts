---
concept: Supervisor / supervision tree (lifecycle & fault tolerance)
source: Erlang/OTP — Supervisor Behaviour (OTP Design Principles)
url: https://www.erlang.org/doc/system/sup_princ.md
hub_or_docs: docs
captured_at: 2026-07-17T16:39:10-04:00
captured_by: research-r3
---

# Erlang/OTP — Supervisor Behaviour (→ d-05 #supervisor)

stdlib module ref: https://www.erlang.org/doc/apps/stdlib/supervisor.html

## Verbatim extracts
> "A supervisor is responsible for starting, stopping, and monitoring its child processes. The basic idea of a supervisor is that it is to keep its child processes alive by restarting them when necessary."
> "Supervisors are used to build a hierarchical process structure called a **supervision tree**, a nice way to structure a fault-tolerant application."

### Restart strategies (verbatim)
> `one_for_one` | `one_for_all` | `rest_for_one` | `simple_one_for_one` — with **restart intensity** (maximum restart frequency) to prevent infinite crash loops.

### Child specification (verbatim)
```erlang
child_spec() = #{id => child_id(),             % mandatory
                 start => mfargs(),            % mandatory
                 restart => restart(),         % permanent | transient | temporary
                 shutdown => shutdown(),       % brutal_kill | timeout()
                 type => worker(),             % worker | supervisor
                 modules => modules()}
```
> "type specifies whether the child process is a supervisor or a worker."
> "In addition to the static supervision tree ... dynamic child processes can be added ... by calling `supervisor:start_child(Sup, ChildSpec)`."
> "a supervisor terminates all child processes in reverse start order ... before terminating."

## Significance
The Erlang/OTP supervisor + "let it crash" philosophy (Joe Armstrong, 2003 thesis *Making reliable distributed systems in the presence of software errors*) is the canonical origin of the **Supervisor** role name; Akka/Akka.NET borrowed its model directly.

Real-world exemplars: erlang/otp (the OTP libraries themselves), Elixir/OTP (elixir-lang), RabbitMQ (written in Erlang, uses OTP supervision trees). See hubs notes.
