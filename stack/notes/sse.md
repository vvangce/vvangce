<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## SSE

基于 TCP Socket 的通信方式有多种。以 AI 流式输出和实时日志为例，SSE 如何实现服务器持续向客户端发送数据？客户端是否需要额外监听 TCP 端口？

<a name="zh-sse-stream"></a>

### 01　SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？

SSE（Server-Sent Events）由客户端主动建立 HTTP 连接，服务器通过已有的连接持续向客户端发送数据。

这里主动建立连接的是客户端，持续发送数据的是服务器。客户端接收这些数据，无须额外监听 TCP 端口。与 SSE 对照，WebSocket 允许通信双方通过已有的长连接主动发送消息。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>SSE 的通信方式</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

<a name="zh-log-options"></a>

### 02　同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？

单独看第 34 页的「基于 TCP Socket 的常见通信方式与端口监听」。以消息通知和实时状态更新为例，采用长轮询时，服务器暂时保留客户端发来的请求，待有新数据或超时后返回响应。

对于 AI 流式输出和实时日志，可以使用 SSE。客户端主动建立 HTTP 连接，服务器通过已有连接持续向客户端发送数据。

即时通信、远程控制和在线协作则是表中列举的 WebSocket 应用场景。WebSocket 在建立连接时借助 HTTP 完成握手和协议升级。升级后，通信双方都可以通过已有的 TCP 连接主动发送 WebSocket 数据帧。

这三种通信方式都由客户端主动建立连接，本地应用无须额外监听 TCP 端口。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

<a name="zh-poll-wait"></a>

### 03　从扫码登录到消息通知，短轮询和长轮询有什么区别？

以扫码登录、任务状态查询为例。采用短轮询时，客户端周期性地向服务器发送请求以获取最新数据。

第 39 页又提到了轮询频率难以平衡的问题。即使没有事件发生，也需要周期性地发送请求，消耗网络带宽和服务器资源。轮询频率越高，资源消耗越大，轮询频率越低，事件通知延迟越高。

消息通知和实时状态更新可以使用长轮询。它同样由客户端发起请求。服务器暂时保留该请求，待有新数据或请求超时后再返回响应。

再看第 34 页表格中的 SSE。客户端主动建立 HTTP 连接后，服务器可以持续向客户端发送数据。

[PDF · 由 SSH 引发的思考 · 第 34、39 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>短轮询与长轮询</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-sse/sse-stream" title="SSE · SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？">SSE 的通信方式</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## SSE

Live logs and streamed AI output are the two examples in the table on page 34. Compare SSE with long polling and WebSocket to see who sends data after the connection opens.

<a name="en-sse-stream"></a>

### 01　Does a client need an extra listening port to receive live logs or streamed AI output over SSE?

Page 34 lists live logs and streamed AI output as uses for SSE. The client establishes an HTTP connection, and the server keeps sending data over it.

Page 35 explains why the receiver needs no separate listening port. Data can travel over an established connection. The table also lists WebSocket, which lets both sides send messages over a persistent connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Streaming with SSE</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>

<a name="en-log-options"></a>

### 02　Long polling, SSE and WebSocket all start at the client. How does data come back?

Page 34 gives notifications and live status updates as examples of long polling. In this case, the server holds the request until it has data or the request times out. With SSE, used for live logs and streamed AI output, the client establishes an HTTP connection and the server can keep sending data to it.

The table lists instant messaging, remote control and online collaboration as WebSocket examples. In the WebSocket example on pages 43–44, the client requests a protocol upgrade. Once it succeeds, either side can send WebSocket frames over the existing TCP connection. The table on page 34 shows that none of the three requires the local application to listen on a separate TCP port.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

<a name="en-poll-wait"></a>

### 03　How does short polling for a QR code login differ from long polling for a new message?

Page 34 lists short polling for a QR code login and the status of a task. The client periodically asks the server for the latest data.

Page 39 explains why the polling frequency is hard to choose. Requests consume network bandwidth and server resources even when no event occurs. More frequent polling uses more resources. Less frequent polling delays notification of an event.

For notifications and live status updates, the table gives long polling as an example. The client still initiates the request. The server holds it until an update arrives or a timeout occurs. With SSE, the client establishes an HTTP connection and the server keeps sending data over it.

[PDF · Reflections on SSH · pp. 34, 39 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Short and long polling</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-sse/sse-stream" title="SSE · Does a client need an extra listening port to receive live logs or streamed AI output over SSE?">Streaming with SSE</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>
