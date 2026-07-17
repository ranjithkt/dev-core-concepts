---
concept: Sink/Source, Stream
source: GStreamer appsrc/appsink (gstreamer.freedesktop.org)
url: https://gstreamer.freedesktop.org/documentation/applib/gstappsrc.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# GStreamer appsrc/appsink (gstreamer.freedesktop.org)

**Concepts:** Sink/Source, Stream

**Evidence:** appsrc injects data into a pipeline; appsink pulls data out (source/sink elements).

**Extract:**

> The appsrc element can be used by applications to insert data into a GStreamer pipeline. The main way of handing data to the appsrc element is by the gst_app_src_push_buffer method. push mode: the application repeatedly calls the push-buffer method with a new buffer. GstAppSink enables applications to retrieve data from a pipeline (gst_app_sink_pull_sample).
