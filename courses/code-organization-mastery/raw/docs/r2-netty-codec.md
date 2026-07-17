---
concept: Serializer/Codec, Handler
source: Netty MessageToMessageDecoder (netty.io API)
url: https://netty.io/4.1/api/io/netty/handler/codec/MessageToMessageDecoder.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Netty MessageToMessageDecoder (netty.io API)

**Concepts:** Serializer/Codec, Handler

**Evidence:** Codec base class: decodes one message type to another within the ChannelPipeline.

**Extract:**

> ChannelInboundHandlerAdapter which decodes from one message to another message. Netty provides ByteToMessageDecoder / MessageToByteEncoder and MessageToMessageDecoder/Encoder/Codec to simplify writing codecs. decode(ctx, msg, out) is called for each written message.
