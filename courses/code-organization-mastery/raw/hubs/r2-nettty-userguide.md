---
concept: Handler, Channel, Serializer/Codec
source: Netty user guide (netty/netty wiki)
url: https://github.com/netty/netty/wiki/User-guide-for-4.x
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Netty user guide (netty/netty wiki)

**Concepts:** Handler, Channel, Serializer/Codec

**Evidence:** Asynchronous event-driven network framework; ChannelHandlers + decoders/encoders (codecs).

**Extract:**

> The Netty project is an effort to provide an asynchronous event-driven network application framework. DiscardServerHandler extends ChannelInboundHandlerAdapter (an implementation of ChannelInboundHandler) which provides event handler methods. Netty provides out-of-the-box decoders/encoders (codecs) so you avoid a monolithic handler.
