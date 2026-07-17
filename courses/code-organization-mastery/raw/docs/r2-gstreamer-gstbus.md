---
concept: Bus
source: GStreamer GstBus (gstreamer.freedesktop.org)
url: https://gstreamer.freedesktop.org/documentation/gstreamer/gstbus.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# GStreamer GstBus (gstreamer.freedesktop.org)

**Concepts:** Bus

**Evidence:** GstBus delivers GstMessages FIFO from streaming threads to the application; thread marshalling.

**Extract:**

> The GstBus is an object responsible for delivering GstMessage packets in a first-in first-out way from the streaming threads to the application. Since the application typically only wants to deal with delivery of these messages from one thread, the GstBus will marshall the messages between different threads. A message is posted on the bus with gst_bus_post; add async watch via gst_bus_add_watch.
