<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## WebSocket

TCP 具有全双工通信特性，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。那为何 Webhook 不复用这条连接？由此引出 WebSocket 和 Webhook 的对比。

<details>
<summary>问题目录 · 共 5 问</summary>

- [假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？](#zh-upgrade)
- [家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？](#zh-keep-alive-role)
- [采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？](#zh-event-directions)
- [同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？](#zh-log-options)
- [SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？](#zh-sse-stream)

</details>

<a name="zh-upgrade"></a>

### 01　假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？

可以。WebSocket 与 HTTP 是两个相互独立的应用层协议，在传统实现中，二者均基于 TCP。WebSocket 在连接建立阶段借助 HTTP 完成握手及协议升级。

第 43 页的时序图中，家庭电脑主动建立 TCP 连接，家庭路由器维持 SNAT 状态。随后家庭电脑发送 HTTP Upgrade 请求，GitHub 返回 101 Switching Protocols，协议切换为 WebSocket。

协议升级后，双方通过已有的 TCP 连接，按照 WebSocket 协议收发数据帧。GitHub 检测到 Push 事件后，就可以通过这条连接主动推送事件数据。

如果采用这种方式，则属于 WebSocket 长连接推送。Webhook 本身是一种基于 HTTP 回调的事件通知机制。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="zh-keep-alive-role"></a>

### 02　家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

这条连接本身就是家庭主机主动发起的。从传输层的角度来看，TCP 具有全双工通信特性，家庭电脑主动建立连接后，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。

然而，TCP 连接的复用方式还取决于应用层协议及其交互模式。以普通的 HTTP 请求与响应为例，家庭电脑作为 HTTP 客户端，借助 Keep-Alive 保持 TCP 连接，后续可以通过已有连接继续发送请求。此时 GitHub 仍然是 HTTP 服务端，通信双方的 HTTP 角色并未因此发生互换。

而 Webhook 要求事件提供方作为 HTTP 客户端，主动向事件接收方提供的 HTTP 接口发送请求。因此，GitHub 无法直接复用家庭电脑此前作为 HTTP 客户端建立的连接。由此也就引出了 WebSocket 和 Webhook 的对比。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>思考链　<strong>为何不能直接复用 TCP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-event-directions"></a>

### 03　采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？

第 44 页的表格以 HTTP/1.1 及经典 WebSocket 实现为例，并假设 GitHub 支持 WebSocket 事件推送。

HTTP 轮询由家庭电脑主动建立 TCP 连接，主动查询是否有更新。WebSocket 同样由家庭电脑主动建立连接，协议升级后，GitHub 可以通过已有的连接主动推送事件。两种方式均无须家庭电脑额外监听 TCP 端口。

Webhook 则由 GitHub 主动建立 TCP 连接。家庭电脑直接接收 Webhook 请求时，需要监听相应的 TCP 端口，还需要解决 NAT 入站问题。

这里需要区分主动建立连接和主动发送数据。TCP 支持全双工通信。服务器能够主动发送数据，并不意味着 TCP 连接一定是由服务器主动建立的。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>思考链　<strong>TCP 端口监听</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-log-options"></a>

### 04　同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？

单独看第 34 页的「基于 TCP Socket 的常见通信方式与端口监听」。以消息通知和实时状态更新为例，采用长轮询时，服务器暂时保留客户端发来的请求，待有新数据或超时后返回响应。

对于 AI 流式输出和实时日志，可以使用 SSE。客户端主动建立 HTTP 连接，服务器通过已有连接持续向客户端发送数据。

即时通信、远程控制和在线协作则是表中列举的 WebSocket 应用场景。WebSocket 在建立连接时借助 HTTP 完成握手和协议升级。升级后，通信双方都可以通过已有的 TCP 连接主动发送 WebSocket 数据帧。

这三种通信方式都由客户端主动建立连接，本地应用无须额外监听 TCP 端口。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

---

#### 延伸阅读

<a name="zh-sse-stream"></a>

### 05　SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？

SSE（Server-Sent Events）由客户端主动建立 HTTP 连接，服务器通过已有的连接持续向客户端发送数据。

这里主动建立连接的是客户端，持续发送数据的是服务器。客户端接收这些数据，无须额外监听 TCP 端口。与 SSE 对照，WebSocket 允许通信双方通过已有的长连接主动发送消息。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>SSE 的通信方式</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## WebSocket

If the home computer opens a TCP connection to GitHub, can GitHub send data back on its own initiative? The notes use full-duplex TCP to compare WebSocket with Webhooks.

<details>
<summary>Contents · 5 questions</summary>

- [If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?](#en-upgrade)
- [Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?](#en-keep-alive-role)
- [When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?](#en-event-directions)
- [Long polling, SSE and WebSocket all start at the client. How does data come back?](#en-log-options)
- [Does a client need an extra listening port to receive live logs or streamed AI output over SSE?](#en-sse-stream)

</details>

<a name="en-upgrade"></a>

### 01　If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?

The notes pose a hypothetical repository notification service. The home computer opens a TCP connection, sends an HTTP Upgrade request and receives 101 Switching Protocols in the classic handshake.

The same transport now carries WebSocket frames. Either peer can initiate a message, so the platform could deliver an event down that channel. The notes call this WebSocket event push over a persistent connection. A Webhook uses an HTTP callback.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="en-keep-alive-role"></a>

### 02　Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?

Page 43 keeps the TCP connection open and asks whether the HTTP roles can switch. Full duplex gives both peers the ability to send bytes. In the HTTP/1.1 exchange shown, the home computer can issue another request over the connection and GitHub can respond. Keeping the connection alive does not swap their HTTP roles.

A webhook requires GitHub to act as the HTTP client and send a request to the receiver’s endpoint. This leads into the comparison with WebSocket.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>Reading path　<strong>Reusing the TCP connection</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-event-directions"></a>

### 03　When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?

The comparison on page 44 assumes HTTP/1.1, the classic WebSocket handshake and a hypothetical GitHub WebSocket push service.

With polling, the home computer opens a TCP connection and checks for updates. With WebSocket it also starts the connection, but after the upgrade GitHub can send events over that connection. Neither case requires a separate listener at home.

For a Webhook, GitHub initiates a new connection. A computer receiving the Webhook directly needs a reachable TCP listener, including a way for incoming traffic to reach it through NAT.

Initiating a connection and sending data are separate questions. TCP is full duplex, so sending data first does not determine who opened the connection.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>Reading path　<strong>Which side listens</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-log-options"></a>

### 04　Long polling, SSE and WebSocket all start at the client. How does data come back?

Page 34 gives notifications and live status updates as examples of long polling. In this case, the server holds the request until it has data or the request times out. With SSE, used for live logs and streamed AI output, the client establishes an HTTP connection and the server can keep sending data to it.

The table lists instant messaging, remote control and online collaboration as WebSocket examples. In the WebSocket example on pages 43–44, the client requests a protocol upgrade. Once it succeeds, either side can send WebSocket frames over the existing TCP connection. The table on page 34 shows that none of the three requires the local application to listen on a separate TCP port.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

---

#### Further reading

<a name="en-sse-stream"></a>

### 05　Does a client need an extra listening port to receive live logs or streamed AI output over SSE?

Page 34 lists live logs and streamed AI output as uses for SSE. The client establishes an HTTP connection, and the server keeps sending data over it.

Page 35 explains why the receiver needs no separate listening port. Data can travel over an established connection. The table also lists WebSocket, which lets both sides send messages over a persistent connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Streaming with SSE</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>
