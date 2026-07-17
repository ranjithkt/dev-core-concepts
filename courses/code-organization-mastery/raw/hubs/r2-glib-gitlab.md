---
concept: Signal, Emitter, Bus
source: GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib)
url: https://gitlab.gnome.org/GNOME/glib
hub_or_docs: gitlab
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# GNOME GLib / GObject signals (gitlab.gnome.org/GNOME/glib)

**Concepts:** Signal, Emitter, Bus

**Evidence:** GLib/GObject provide a per-type, string-identified signal (callback) system + GDBus.

**Extract:**

> GLib is the low-level core library that forms the basis for GTK and GNOME... interfaces for runtime functionality as an event loop, threads, dynamic loading, and an object system. GObject signals are a per-type, string-identified callback system; emission invokes class-specific and user-provided handlers. GDBus (D-Bus impl) is part of GLib; g_dbus_connection_signal_subscribe subscribes to D-Bus signals.
