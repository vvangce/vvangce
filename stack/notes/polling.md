<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## 长短轮询

短轮询和长轮询都由客户端主动发送请求，区别在于服务器何时返回响应。以扫码登录、任务状态查询和消息通知为例，再看轮询频率与事件通知延迟的关系。

<details>
<summary>问题目录 · 共 5 问</summary>

- [从扫码登录到消息通知，短轮询和长轮询有什么区别？](#zh-poll-wait)
- [从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？](#zh-poll-push)
- [采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？](#zh-event-directions)
- [同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？](#zh-log-options)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)

</details>

<a name="zh-poll-wait"></a>

### 01　从扫码登录到消息通知，短轮询和长轮询有什么区别？

以扫码登录、任务状态查询为例。采用短轮询时，客户端周期性地向服务器发送请求以获取最新数据。

第 39 页又提到了轮询频率难以平衡的问题。即使没有事件发生，也需要周期性地发送请求，消耗网络带宽和服务器资源。轮询频率越高，资源消耗越大，轮询频率越低，事件通知延迟越高。

消息通知和实时状态更新可以使用长轮询。它同样由客户端发起请求。服务器暂时保留该请求，待有新数据或请求超时后再返回响应。

再看第 34 页表格中的 SSE。客户端主动建立 HTTP 连接后，服务器可以持续向客户端发送数据。

[PDF · 由 SSH 引发的思考 · 第 34、39 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>短轮询与长轮询</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-sse/sse-stream" title="SSE · SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？">SSE 的通信方式</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

<a name="zh-poll-push"></a>

### 02　从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？

以 GitHub 和自动化部署服务器之间的通信为例，两种方式均需要 HTTP 接口，但 HTTP 接口的提供方及请求发起方有所不同。

轮询是客户端主动查询。GitHub 提供 HTTP 接口，监听 TCP 端口。自动化部署服务器作为 HTTP 客户端，周期性地向 GitHub 发送请求，查询是否有更新。轮询频率越高，资源消耗越大，轮询频率越低，事件通知延迟越高。

Webhook 是服务器在事件发生后主动通知接收方。此时由自动化部署服务器提供 HTTP 接口并监听 TCP 端口，GitHub 反过来作为 HTTP 客户端，主动发送请求。这样可以减少无效请求，但接收方还需要考虑请求校验、重复投递及通知失败等问题。

假设自动化部署服务器部署在家庭局域网中，采用轮询方式时，只需要能够主动访问 GitHub 即可。采用 Webhook 方式时，则需要保证 GitHub 能够主动访问该自动化部署服务器。

[PDF · 由 SSH 引发的思考 · 第 39–41 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>思考链　<strong>轮询与 Webhook 的区别</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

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

<a name="zh-push-home"></a>

### 05　由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？

以家庭电脑与 GitHub 服务器之间的通信为例，假设自动化部署服务运行在家庭电脑上。在典型的家庭 IPv4 NAT 网络环境中，路由器通常默认启用 SNAT，但未配置相应的 DNAT 端口映射规则。

轮询时，家庭电脑主动与 GitHub 建立 TCP 连接。家庭路由器将源 IP 地址转换为路由器的外网 IP 地址，并维持 SNAT 状态，即 NAT 映射及相关连接跟踪状态。GitHub 服务器的回包可以据此正确转发至家庭电脑。

采用 Webhook 时，GitHub 检测到 Push 事件，要主动与家庭电脑建立一条新的 TCP 连接。此时既没有匹配的 SNAT 状态，也没有相应的 DNAT 规则，路由器无法确定应该将这个连接请求转发给哪台内网主机。

如果家庭路由器具有公网 IPv4 地址，可以配置目的端口映射，将发往指定外网 IP 地址及端口的数据包转发至相应的内网 IP 地址及端口，防火墙也需要允许该入站连接。

[PDF · 由 SSH 引发的思考 · 第 41–42、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>思考链　<strong>家庭路由器的 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping/home-map" title="端口映射 · 如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？">目的端口映射（DNAT）</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## Long and short polling

The table lists QR code login and task status checks under short polling, and message notifications under long polling. When does the server respond in each case?

<details>
<summary>Contents · 5 questions</summary>

- [How does short polling for a QR code login differ from long polling for a new message?](#en-poll-wait)
- [Who exposes the HTTP endpoint for polling and for webhooks?](#en-poll-push)
- [When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?](#en-event-directions)
- [Long polling, SSE and WebSocket all start at the client. How does data come back?](#en-log-options)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)

</details>

<a name="en-poll-wait"></a>

### 01　How does short polling for a QR code login differ from long polling for a new message?

Page 34 lists short polling for a QR code login and the status of a task. The client periodically asks the server for the latest data.

Page 39 explains why the polling frequency is hard to choose. Requests consume network bandwidth and server resources even when no event occurs. More frequent polling uses more resources. Less frequent polling delays notification of an event.

For notifications and live status updates, the table gives long polling as an example. The client still initiates the request. The server holds it until an update arrives or a timeout occurs. With SSE, the client establishes an HTTP connection and the server keeps sending data over it.

[PDF · Reflections on SSH · pp. 34, 39 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Short and long polling</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-sse/sse-stream" title="SSE · Does a client need an extra listening port to receive live logs or streamed AI output over SSE?">Streaming with SSE</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>

<a name="en-poll-push"></a>

### 02　Who exposes the HTTP endpoint for polling and for webhooks?

With polling, the deployment server periodically queries an endpoint that GitHub listens on. Requests still use resources when nothing changes. A longer interval increases the possible delay before a new commit is discovered.

With a webhook, the deployment server provides the endpoint and GitHub sends a request when the event occurs. This avoids idle queries, but the receiver must be reachable, validate requests and handle duplicate or failed deliveries.

Page 41 puts the deployer on a home LAN. Polling requires the deployer to reach GitHub. Direct webhook delivery also requires GitHub to reach the deployer.

[PDF · Reflections on SSH · pp. 39–41 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>Reading path　<strong>Polling vs. webhooks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>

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

<a name="en-push-home"></a>

### 05　Why can a home server poll for commits yet miss GitHub webhooks?

Page 42 contrasts two connections. For polling, the home computer connects to GitHub. Its gateway applies source NAT (SNAT) and keeps mapping and connection-tracking state. A response matching that state can be delivered to the originating machine.

A webhook is a separate request initiated by GitHub. The first packet of this new connection cannot match the return path for the earlier poll. In the home IPv4 network shown, the gateway has no internal destination for it without a destination NAT (DNAT) rule pointing to the service.

That is why page 46 draws a port mapping separately. It identifies the internal destination for new connections. The public endpoint must also be reachable and the firewall must allow the traffic.

[PDF · Reflections on SSH · pp. 41–42, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>Reading path　<strong>Reaching a home server</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-port-mapping/home-map" title="Port mapping · Why does a request to public port 8080 reach Flask on port 5000 at home?">Mapping 8080 to 5000</a> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>
