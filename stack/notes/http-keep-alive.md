<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## HTTP Keep-Alive

HTTP 的连接复用允许客户端通过已有连接继续发送请求。那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

<a name="zh-keep-alive-role"></a>

### 01　家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

这条连接本身就是家庭主机主动发起的。从传输层的角度来看，TCP 具有全双工通信特性，家庭电脑主动建立连接后，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。

然而，TCP 连接的复用方式还取决于应用层协议及其交互模式。以普通的 HTTP 请求与响应为例，家庭电脑作为 HTTP 客户端，借助 Keep-Alive 保持 TCP 连接，后续可以通过已有连接继续发送请求。此时 GitHub 仍然是 HTTP 服务端，通信双方的 HTTP 角色并未因此发生互换。

而 Webhook 要求事件提供方作为 HTTP 客户端，主动向事件接收方提供的 HTTP 接口发送请求。因此，GitHub 无法直接复用家庭电脑此前作为 HTTP 客户端建立的连接。由此也就引出了 WebSocket 和 Webhook 的对比。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>思考链　<strong>为何不能直接复用 TCP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

---

#### 延伸阅读

<a name="zh-upgrade"></a>

### 02　假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？

可以。WebSocket 与 HTTP 是两个相互独立的应用层协议，在传统实现中，二者均基于 TCP。WebSocket 在连接建立阶段借助 HTTP 完成握手及协议升级。

第 43 页的时序图中，家庭电脑主动建立 TCP 连接，家庭路由器维持 SNAT 状态。随后家庭电脑发送 HTTP Upgrade 请求，GitHub 返回 101 Switching Protocols，协议切换为 WebSocket。

协议升级后，双方通过已有的 TCP 连接，按照 WebSocket 协议收发数据帧。GitHub 检测到 Push 事件后，就可以通过这条连接主动推送事件数据。

如果采用这种方式，则属于 WebSocket 长连接推送。Webhook 本身是一种基于 HTTP 回调的事件通知机制。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## HTTP Keep-Alive

HTTP Keep-Alive lets a client make more requests over an existing TCP connection. Could GitHub reverse roles and send a Webhook request over that connection?

<a name="en-keep-alive-role"></a>

### 01　Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?

Page 43 keeps the TCP connection open and asks whether the HTTP roles can switch. Full duplex gives both peers the ability to send bytes. In the HTTP/1.1 exchange shown, the home computer can issue another request over the connection and GitHub can respond. Keeping the connection alive does not swap their HTTP roles.

A webhook requires GitHub to act as the HTTP client and send a request to the receiver’s endpoint. This leads into the comparison with WebSocket.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>Reading path　<strong>Reusing the TCP connection</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

---

#### Further reading

<a name="en-upgrade"></a>

### 02　If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?

The notes pose a hypothetical repository notification service. The home computer opens a TCP connection, sends an HTTP Upgrade request and receives 101 Switching Protocols in the classic handshake.

The same transport now carries WebSocket frames. Either peer can initiate a message, so the platform could deliver an event down that channel. The notes call this WebSocket event push over a persistent connection. A Webhook uses an HTTP callback.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)
