<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　网络编程　·　[EN](#en)

## TCP 连接复用

家庭主机已经主动与 GitHub 建立了 TCP 连接，路由器也维持着 SNAT 状态。那为何 Webhook 不直接复用这条 TCP 连接？

<details>
<summary>问题目录 · 共 6 问</summary>

- [家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？](#zh-keep-alive-role)
- [假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？](#zh-upgrade)
- [Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？](#zh-ssh-channels)
- [手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？](#zh-relay-two-clients)
- [采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？](#zh-event-directions)
- [浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？](#zh-port-listen)

</details>

<a name="zh-keep-alive-role"></a>

### 01　家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

这条连接本身就是家庭主机主动发起的。从传输层的角度来看，TCP 具有全双工通信特性，家庭电脑主动建立连接后，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。

然而，TCP 连接的复用方式还取决于应用层协议及其交互模式。以普通的 HTTP 请求与响应为例，家庭电脑作为 HTTP 客户端，借助 Keep-Alive 保持 TCP 连接，后续可以通过已有连接继续发送请求。此时 GitHub 仍然是 HTTP 服务端，通信双方的 HTTP 角色并未因此发生互换。

而 Webhook 要求事件提供方作为 HTTP 客户端，主动向事件接收方提供的 HTTP 接口发送请求。因此，GitHub 无法直接复用家庭电脑此前作为 HTTP 客户端建立的连接。由此也就引出了 WebSocket 和 Webhook 的对比。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>思考链　<strong>为何不能直接复用 TCP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-upgrade"></a>

### 02　假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？

可以。WebSocket 与 HTTP 是两个相互独立的应用层协议，在传统实现中，二者均基于 TCP。WebSocket 在连接建立阶段借助 HTTP 完成握手及协议升级。

第 43 页的时序图中，家庭电脑主动建立 TCP 连接，家庭路由器维持 SNAT 状态。随后家庭电脑发送 HTTP Upgrade 请求，GitHub 返回 101 Switching Protocols，协议切换为 WebSocket。

协议升级后，双方通过已有的 TCP 连接，按照 WebSocket 协议收发数据帧。GitHub 检测到 Push 事件后，就可以通过这条连接主动推送事件数据。

如果采用这种方式，则属于 WebSocket 长连接推送。Webhook 本身是一种基于 HTTP 回调的事件通知机制。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="zh-ssh-channels"></a>

### 03　Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？

SSH 可以在一条已经建立的加密连接中同时创建多个相互独立的逻辑通道（Channel），这就是 SSH 的多路复用机制。

第 27 页的示意图中，一条连接到 22 端口的 TCP 连接承载一条 SSH 加密连接。其中 0 号通道用于 Shell，1 号通道用于 HTTP，2 号通道用于 MySQL。每个逻辑通道具有自己的通道编号、流量控制机制以及生命周期。

这也解释了前面封装图中 SSH 通道信息的作用。发送方在封装应用层数据时，会在 SSH 消息中携带相应的通道编号。接收方完成解密后，根据通道编号将数据分发至对应的逻辑通道。

再看第 27 页的时序图。依次发出的是 Shell 命令、HTTP 请求和 MySQL 请求，返回时却是 1 号通道的 HTTP 响应在前，0 号通道的 Shell 执行结果在后，最后才是 2 号通道的 MySQL 响应。

[PDF · 由 SSH 引发的思考 · 第 26–27、32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>思考链　<strong>SSH 的多路复用机制</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

---

#### 延伸阅读

<a name="zh-relay-two-clients"></a>

### 04　手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？

以手机远程控制电脑为例。手机和电脑分别主动连接公网中继服务器。手机通过移动网络，电脑通过家庭网络。由于双方均为连接的主动发起方，各自的 NAT 设备均可以维持相应的 SNAT 状态。

手机发送远程操作指令，公网中继服务器通过已有连接将指令转发给电脑。电脑执行本地任务，返回执行结果，再由公网中继服务器转发给手机。

这里双方可以直接通过应用程序主动建立并维持 TCP 长连接，由公网服务器负责转发，无须额外建立 SSH 隧道。与前面的 GitHub Webhook 例子一样，公网服务器需要持续参与业务数据的转发。

第 55 页的相关技术表中也列出了 TURN，用于在无法直接通信时提供中继服务。

[PDF · 由 SSH 引发的思考 · 第 48–50、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>思考链　<strong>双方主动连接公网服务器</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-p2p/relay-or-peer" title="P2P · 能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？">由公网中继到 P2P 直连</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

<a name="zh-event-directions"></a>

### 05　采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？

第 44 页的表格以 HTTP/1.1 及经典 WebSocket 实现为例，并假设 GitHub 支持 WebSocket 事件推送。

HTTP 轮询由家庭电脑主动建立 TCP 连接，主动查询是否有更新。WebSocket 同样由家庭电脑主动建立连接，协议升级后，GitHub 可以通过已有的连接主动推送事件。两种方式均无须家庭电脑额外监听 TCP 端口。

Webhook 则由 GitHub 主动建立 TCP 连接。家庭电脑直接接收 Webhook 请求时，需要监听相应的 TCP 端口，还需要解决 NAT 入站问题。

这里需要区分主动建立连接和主动发送数据。TCP 支持全双工通信。服务器能够主动发送数据，并不意味着 TCP 连接一定是由服务器主动建立的。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>思考链　<strong>TCP 端口监听</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-port-listen"></a>

### 06　浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？

以客户端访问 Web 服务器为例，客户端为 192.168.1.10:52346，服务端为 192.168.1.20:443。双方都使用了端口，但只有服务端监听端口。

使用端口，是指进程通过 TCP 或 UDP 进行通信时，需要使用端口号标识通信端点。监听端口，是指在 TCP 通信中，进程通过 listen() 进入监听状态，等待其他进程主动建立连接。

这里需要区分「主动建立连接」与「主动发送数据」。由于 TCP 具有全双工通信的特性，连接建立后，通信双方均可通过已有连接同时发送和接收数据。即使服务器主动向客户端推送数据，客户端也无需额外监听端口。

因此，决定一个进程是否需要监听端口的关键，在于它是否需要接受其他进程主动发起的新连接，与数据的传输方向没有必然关系。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>思考链　<strong>使用端口与监听端口</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/event-directions" title="Webhook · 采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？">TCP 端口监听</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Sockets　·　[简中](#zh)

## TCP connection reuse

The home computer has an open TCP connection to GitHub, and the router holds SNAT state. Why can’t GitHub reuse that connection for its Webhook?

<details>
<summary>Contents · 6 questions</summary>

- [Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?](#en-keep-alive-role)
- [If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?](#en-upgrade)
- [Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?](#en-ssh-channels)
- [How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?](#en-relay-two-clients)
- [When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?](#en-event-directions)
- [How can a browser use a local port without listening on it?](#en-port-listen)

</details>

<a name="en-keep-alive-role"></a>

### 01　Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?

Page 43 keeps the TCP connection open and asks whether the HTTP roles can switch. Full duplex gives both peers the ability to send bytes. In the HTTP/1.1 exchange shown, the home computer can issue another request over the connection and GitHub can respond. Keeping the connection alive does not swap their HTTP roles.

A webhook requires GitHub to act as the HTTP client and send a request to the receiver’s endpoint. This leads into the comparison with WebSocket.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>Reading path　<strong>Reusing the TCP connection</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-upgrade"></a>

### 02　If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?

The notes pose a hypothetical repository notification service. The home computer opens a TCP connection, sends an HTTP Upgrade request and receives 101 Switching Protocols in the classic handshake.

The same transport now carries WebSocket frames. Either peer can initiate a message, so the platform could deliver an event down that channel. The notes call this WebSocket event push over a persistent connection. A Webhook uses an HTTP callback.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="en-ssh-channels"></a>

### 03　Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?

Page 27 draws a TCP connection to port 22, an encrypted SSH connection above it and separate logical channels inside. In this diagram, channel 0 carries the shell, 1 carries HTTP and 2 carries MySQL.

The sender includes a channel number. The receiver decrypts the message and dispatches its bytes by that number. The diagram sends a shell command, an HTTP request and a MySQL request in that order. The HTTP reply comes back first, followed by the shell output and then the MySQL reply. Each is dispatched to its own channel. Each channel has its own flow control and lifetime. The numbers belong to this example.

[PDF · Reflections on SSH · pp. 26–27, 32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>Reading path　<strong>SSH multiplexing</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

---

#### Further reading

<a name="en-relay-two-clients"></a>

### 04　How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?

The remote-control diagram on pages 49–50 shows the phone and PC connecting out via different networks. Each NAT keeps its own state. The relay receives a command from the phone, forwards it over the PC’s existing connection and carries the result back to the phone.

An application can maintain these two full-duplex TCP connections itself. No extra SSH tunnel is required in this example. The relay continues to carry the application traffic. Page 55 lists TURN as one relay option when a direct path fails. The earlier diagram illustrates the general idea.

[PDF · Reflections on SSH · pp. 48–50, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>Reading path　<strong>Both ends contact the relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-p2p/relay-or-peer" title="P2P · Can a public server just exchange the addresses and let the two hosts communicate directly?">Relay vs. direct</a> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>

<a name="en-event-directions"></a>

### 05　When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?

The comparison on page 44 assumes HTTP/1.1, the classic WebSocket handshake and a hypothetical GitHub WebSocket push service.

With polling, the home computer opens a TCP connection and checks for updates. With WebSocket it also starts the connection, but after the upgrade GitHub can send events over that connection. Neither case requires a separate listener at home.

For a Webhook, GitHub initiates a new connection. A computer receiving the Webhook directly needs a reachable TCP listener, including a way for incoming traffic to reach it through NAT.

Initiating a connection and sending data are separate questions. TCP is full duplex, so sending data first does not determine who opened the connection.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>Reading path　<strong>Which side listens</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-port-listen"></a>

### 06　How can a browser use a local port without listening on it?

On page 34, the browser connects from 192.168.1.10:52346 to 192.168.1.20:443. The server calls listen() and listens on 443 for incoming connections. The browser initiates the connection and identifies its own end with 52346.

Page 35 distinguishes starting a connection from sending data. An established TCP connection is full duplex. Either endpoint can send data over the connection, so the browser can receive a message the server sends back over it. A program needs to listen when it must accept a new incoming TCP connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>Reading path　<strong>Using a port vs. listening</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/event-directions" title="Webhook · When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?">Which side listens</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a></sub>
