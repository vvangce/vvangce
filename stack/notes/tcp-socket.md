<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　网络编程　·　[EN](#en)

## TCP Socket

同样是基于 TCP Socket 的通信，为什么有的进程需要监听端口，有的进程无须监听端口？这里需要区分主动建立连接和主动发送数据。

<details>
<summary>问题目录 · 共 11 问</summary>

- [浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？](#zh-port-listen)
- [IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？](#zh-ip-port)
- [同一台主机上的进程间通信，使用 Unix Domain Socket 和使用回环地址，有什么区别？](#zh-unix-loopback)
- [浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？](#zh-local-two-processes)
- [采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？](#zh-event-directions)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？](#zh-tunnel-payload)
- [SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？](#zh-sse-stream)
- [配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？](#zh-forward-channels)
- [Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？](#zh-reverse-listener)
- [同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？](#zh-log-options)

</details>

<a name="zh-port-listen"></a>

### 01　浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？

以客户端访问 Web 服务器为例，客户端为 192.168.1.10:52346，服务端为 192.168.1.20:443。双方都使用了端口，但只有服务端监听端口。

使用端口，是指进程通过 TCP 或 UDP 进行通信时，需要使用端口号标识通信端点。监听端口，是指在 TCP 通信中，进程通过 listen() 进入监听状态，等待其他进程主动建立连接。

这里需要区分「主动建立连接」与「主动发送数据」。由于 TCP 具有全双工通信的特性，连接建立后，通信双方均可通过已有连接同时发送和接收数据。即使服务器主动向客户端推送数据，客户端也无需额外监听端口。

因此，决定一个进程是否需要监听端口的关键，在于它是否需要接受其他进程主动发起的新连接，与数据的传输方向没有必然关系。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>思考链　<strong>使用端口与监听端口</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/event-directions" title="Webhook · 采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？">TCP 端口监听</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a></sub>

<a name="zh-ip-port"></a>

### 02　IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？

以 Codex 的本地 HTTP 回调为例，回调地址中有 127.0.0.1:1455。127.0.0.1 是回环地址，表示访问本机。那本机有这么多进程，请求具体交给哪个进程？

在 TCP/IP 协议栈中，网络层通过 IP 寻址与路由实现主机到主机的通信。传输层在此基础上，通过端口号等信息区分不同的通信端点，实现进程到进程的通信。这里的 1455 就是本地 HTTP 服务监听的端口号。

TCP Socket 提供可靠的字节流通信，UDP Socket 提供无连接的数据报通信。两种方式都要用到端口号。那么，使用端口和监听端口又有什么区别？

[PDF · 由 SSH 引发的思考 · 第 33–34、37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>主机到主机，进程到进程</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

<a name="zh-unix-loopback"></a>

### 03　同一台主机上的进程间通信，使用 Unix Domain Socket 和使用回环地址，有什么区别？

Unix Domain Socket 通过本地套接字进行通信，不依赖 IP 协议栈，也无须使用 TCP 或 UDP 端口。

同一台主机上的两个进程也可以通过 TCP Socket 进行通信。以 127.0.0.1 为例，数据仍然经过 TCP/IP 协议栈，但无须经过物理网卡。

第 33 页的表格将「是否经过 IP 协议栈」和「是否需要经过物理网卡」分开列出。同一主机通信，目标 IP 地址为 127.0.0.1 时，前者为「是」，后者为「否」。不同主机通信，以 192.168.1.100 为例，相应的数据要经过物理网络，这两项均为「是」。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>回环地址与 IP 协议栈</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-ip-stack/ip-port" title="TCP/IP 网络栈 · IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？">主机到主机，进程到进程</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

<a name="zh-local-two-processes"></a>

### 04　浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？

浏览器和 Codex 是两个独立的进程，即使运行在同一台计算机上，它们之间也涉及进程间通信。以授权过程为例，浏览器需要将授权码传递给 Codex。

如果二者在同一台主机上，Codex 可以临时启动 HTTP 服务，监听 1455 端口。浏览器根据重定向地址访问 127.0.0.1:1455。这个过程经过 TCP/IP 协议栈，无须经过物理网卡。

回到笔记前面的例子，浏览器在 Windows 上，Codex 运行在 Azure 服务器上。这里涉及的就是跨主机的进程间通信。

[PDF · 由 SSH 引发的思考 · 第 28、33–34、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>浏览器与 Codex 的进程间通信</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/two-loopbacks" title="本地端口转发 · 在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？">localhost 指哪台主机</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a></sub>

<a name="zh-event-directions"></a>

### 05　采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？

第 44 页的表格以 HTTP/1.1 及经典 WebSocket 实现为例，并假设 GitHub 支持 WebSocket 事件推送。

HTTP 轮询由家庭电脑主动建立 TCP 连接，主动查询是否有更新。WebSocket 同样由家庭电脑主动建立连接，协议升级后，GitHub 可以通过已有的连接主动推送事件。两种方式均无须家庭电脑额外监听 TCP 端口。

Webhook 则由 GitHub 主动建立 TCP 连接。家庭电脑直接接收 Webhook 请求时，需要监听相应的 TCP 端口，还需要解决 NAT 入站问题。

这里需要区分主动建立连接和主动发送数据。TCP 支持全双工通信。服务器能够主动发送数据，并不意味着 TCP 连接一定是由服务器主动建立的。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>思考链　<strong>TCP 端口监听</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-three-legs"></a>

### 06　浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？

整个端口转发过程涉及三条独立的 TCP 连接。

第一条，Windows 浏览器与 Windows SSH 客户端之间的连接，目标端口为 1455，承载 HTTP 数据。

第二条，Windows SSH 客户端与 Azure SSH 服务器之间已经建立的连接，目标端口为 22，承载 SSH 加密数据。

第三条，Azure SSH 服务器与 Codex 之间的连接，目标端口为 1455，承载 HTTP 数据。

其中，只有第二条 TCP 连接需要经过公网，另外两条 TCP 连接均发生在各自的主机内部。

这也解释了为什么 SSH 端口转发只需要封装应用层数据。原始 TCP 连接在 SSH 客户端处终止，SSH 服务器会向目标服务重新建立一条独立的 TCP 连接。回调请求经过 SSH 封装、加密和传输，另一端解密并解封装，根据通道编号分发，Codex 收到的仍是原始 HTTP 回调请求。HTTP 响应按相反的方向返回。

Codex 收到授权码后，再向认证服务器发起令牌交换请求，完成后续登录流程。

[PDF · 由 SSH 引发的思考 · 第 25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>三条 TCP 连接</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-payload" title="隧道 · SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？">SSH 与 VPN 的数据封装</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

<a name="zh-tunnel-payload"></a>

### 07　SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输，待数据到达隧道另一端后，再进行解封装，恢复原始数据。

三层 VPN 通常通过虚拟网卡获取操作系统已经封装完成的 IP 数据包，将整个 IP 数据包作为载荷进行再次封装。从第 24 页的图中可以看到，外层 IP 数据包中还保留着内层 IP 数据包。

SSH 隧道采用了相似的思想。只不过 SSH 端口转发所封装的是应用层数据，而上述 VPN 所封装的是完整的 IP 数据包。

这是因为 SSH 本身属于应用层协议，其进程通过操作系统提供的 TCP Socket 接口获取数据。当其他应用程序向 SSH 进程发送数据时，操作系统的网络协议栈已经完成了 IP 层和 TCP 层的解封装。因此，SSH 进程实际读取到的仅为应用层数据，原有的 TCP 首部和 IP 首部不会被保留。

随后，SSH 对这些应用层数据进行重新封装和加密，并通过自身建立的 TCP 连接进行传输，由操作系统重新添加相应的 TCP 首部和 IP 首部。

[PDF · 由 SSH 引发的思考 · 第 24–25、30–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>思考链　<strong>SSH 与 VPN 的数据封装</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

---

#### 延伸阅读

<a name="zh-sse-stream"></a>

### 08　SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？

SSE（Server-Sent Events）由客户端主动建立 HTTP 连接，服务器通过已有的连接持续向客户端发送数据。

这里主动建立连接的是客户端，持续发送数据的是服务器。客户端接收这些数据，无须额外监听 TCP 端口。与 SSE 对照，WebSocket 允许通信双方通过已有的长连接主动发送消息。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>SSE 的通信方式</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

<a name="zh-forward-channels"></a>

### 09　配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？

在 Windows 上配置 SSH 本地端口转发，例子中的转发规则为 -L 1455:127.0.0.1:1455。

第一个 1455 是 Windows SSH 客户端监听的端口。127.0.0.1 是从 Azure 服务器视角访问的目标地址，第二个 1455 是 Azure 上 Codex 监听的端口。两台计算机上分别有一个进程监听 1455 端口，二者处于不同的主机中，因此不存在端口冲突。

再看第 29 页的时序图。此时 SSH 加密连接已经建立，Shell 会话通道也已建立，但仅完成了端口转发规则的配置，尚未创建承载回调数据的转发逻辑通道。

浏览器发起回调请求，Windows SSH 客户端接收新的 TCP 连接，这时才申请创建 direct-tcpip 逻辑通道，由 Azure SSH 服务器连接目标服务。每当被转发的监听端口接受一条新的 TCP 连接时，SSH 都会为其申请一个新的转发逻辑通道。因此，一条端口转发规则可以对应多个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 29–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>何时创建转发通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-reverse-listener"></a>

### 10　Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？

Windows 本地运行着一个监听 10808 端口的代理服务，希望 Azure 服务器能够使用该代理。这个例子用到的是远程端口转发。

远程端口转发与本地端口转发的原理相同，只是监听端口的位置以及主动建立目标 TCP 连接的一方发生了变化。

仍然由 Windows SSH 客户端主动与 Azure 建立 SSH 连接，随后请求 Azure SSH 服务器监听 10808 端口。Azure 上的应用程序连接该端口后，SSH 服务器申请创建 forwarded-tcpip 逻辑通道，由 Windows SSH 客户端连接本地代理服务。

即使 Windows 没有独立的公网 IP，Azure 仍然能够利用 Windows 主动建立的 SSH 连接访问其本地服务。

[PDF · 由 SSH 引发的思考 · 第 28–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>思考链　<strong>远程端口转发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-log-options"></a>

### 11　同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？

单独看第 34 页的「基于 TCP Socket 的常见通信方式与端口监听」。以消息通知和实时状态更新为例，采用长轮询时，服务器暂时保留客户端发来的请求，待有新数据或超时后返回响应。

对于 AI 流式输出和实时日志，可以使用 SSE。客户端主动建立 HTTP 连接，服务器通过已有连接持续向客户端发送数据。

即时通信、远程控制和在线协作则是表中列举的 WebSocket 应用场景。WebSocket 在建立连接时借助 HTTP 完成握手和协议升级。升级后，通信双方都可以通过已有的 TCP 连接主动发送 WebSocket 数据帧。

这三种通信方式都由客户端主动建立连接，本地应用无须额外监听 TCP 端口。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Sockets　·　[简中](#zh)

## TCP Socket

A browser, SSH client and backend can all exchange TCP data. The notes distinguish using a port, listening for a connection and sending data over a connection that already exists.

<details>
<summary>Contents · 11 questions</summary>

- [How can a browser use a local port without listening on it?](#en-port-listen)
- [If a loopback address already identifies this host, why do TCP and UDP need ports?](#en-ip-port)
- [When two processes run on the same machine, do Unix domain sockets and loopback TCP take the same path?](#en-unix-loopback)
- [Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?](#en-local-two-processes)
- [When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?](#en-event-directions)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?](#en-tunnel-payload)
- [Does a client need an extra listening port to receive live logs or streamed AI output over SSE?](#en-sse-stream)
- [Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?](#en-forward-channels)
- [The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?](#en-reverse-listener)
- [Long polling, SSE and WebSocket all start at the client. How does data come back?](#en-log-options)

</details>

<a name="en-port-listen"></a>

### 01　How can a browser use a local port without listening on it?

On page 34, the browser connects from 192.168.1.10:52346 to 192.168.1.20:443. The server calls listen() and listens on 443 for incoming connections. The browser initiates the connection and identifies its own end with 52346.

Page 35 distinguishes starting a connection from sending data. An established TCP connection is full duplex. Either endpoint can send data over the connection, so the browser can receive a message the server sends back over it. A program needs to listen when it must accept a new incoming TCP connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>Reading path　<strong>Using a port vs. listening</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/event-directions" title="Webhook · When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?">Which side listens</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a></sub>

<a name="en-ip-port"></a>

### 02　If a loopback address already identifies this host, why do TCP and UDP need ports?

After login, the browser must deliver a result to the local program awaiting authorization. The callback URL on page 37 contains 127.0.0.1:1455. The address 127.0.0.1 keeps the exchange on this computer, but it cannot identify which program should receive the result.

The number after the colon is the port, 1455. Page 33 explains the two layers. IP handles host addressing and routing. The transport layer distinguishes endpoints using ports. This lets data reaching the host be delivered to the appropriate process.

TCP provides a reliable byte stream and UDP delivers connectionless datagrams. Both use ports even for local traffic. On page 34 even the browser initiating a connection has a local port of its own. Does that mean it is listening for incoming connections?

[PDF · Reflections on SSH · pp. 33–34, 37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>From hosts to processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

<a name="en-unix-loopback"></a>

### 03　When two processes run on the same machine, do Unix domain sockets and loopback TCP take the same path?

A Unix domain socket is a local socket. It does not rely on the IP stack or require a TCP or UDP port.

Two processes on the same host can also use TCP. The table on page 33 asks two separate questions. Does the data go through the IP stack? Does it have to pass through a physical network adapter?

For 127.0.0.1, the loopback address, the answers are yes and no. For communication with another host over the physical network, the table uses 192.168.1.100 and answers yes to both.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Loopback uses IP</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-ip-stack/ip-port" title="TCP/IP network stack · If a loopback address already identifies this host, why do TCP and UDP need ports?">From hosts to processes</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

<a name="en-local-two-processes"></a>

### 04　Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?

The browser and Codex are separate processes. When authorization finishes, the browser has to deliver the code to Codex.

On one host, Codex can temporarily listen for HTTP on port 1455 and the browser follows the redirect to 127.0.0.1:1455. The request uses the TCP/IP stack without going through a physical network adapter.

In the earlier example the browser runs on Windows and Codex runs on the Azure server. In that case the two processes are on separate hosts.

[PDF · Reflections on SSH · pp. 28, 33–34, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Browser and Codex processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/two-loopbacks" title="Local port forwarding · Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?">What localhost refers to</a> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a></sub>

<a name="en-event-directions"></a>

### 05　When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?

The comparison on page 44 assumes HTTP/1.1, the classic WebSocket handshake and a hypothetical GitHub WebSocket push service.

With polling, the home computer opens a TCP connection and checks for updates. With WebSocket it also starts the connection, but after the upgrade GitHub can send events over that connection. Neither case requires a separate listener at home.

For a Webhook, GitHub initiates a new connection. A computer receiving the Webhook directly needs a reachable TCP listener, including a way for incoming traffic to reach it through NAT.

Initiating a connection and sending data are separate questions. TCP is full duplex, so sending data first does not determine who opened the connection.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>Reading path　<strong>Which side listens</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-three-legs"></a>

### 06　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-payload"></a>

### 07　Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?

A layer 3 VPN usually receives a complete IP packet through a virtual network interface. In the diagram on page 24, the outer IP packet still contains the inner IP packet, including the TCP segment and its application data.

SSH port forwarding uses a TCP socket. The operating system has already removed the IP and TCP headers when the SSH process reads the application data. In the HTTP example below the VPN diagram, SSH encapsulates and encrypts that data and sends it over its own TCP connection. The operating system adds new TCP and IP headers.

[PDF · Reflections on SSH · pp. 24–25, 30–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>Reading path　<strong>Tunnel payloads</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

---

#### Further reading

<a name="en-sse-stream"></a>

### 08　Does a client need an extra listening port to receive live logs or streamed AI output over SSE?

Page 34 lists live logs and streamed AI output as uses for SSE. The client establishes an HTTP connection, and the server keeps sending data over it.

Page 35 explains why the receiver needs no separate listening port. Data can travel over an established connection. The table also lists WebSocket, which lets both sides send messages over a persistent connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Streaming with SSE</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>

<a name="en-forward-channels"></a>

### 09　Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?

In the example, -L 1455:127.0.0.1:1455 specifies a listener on Windows and a destination reached from Azure. The SSH client listens on port 1455 on Windows and Codex listens on 1455 on Azure. The listeners are on different hosts, so the port numbers do not conflict. By the end of page 29 the SSH connection, shell session and forwarding rule are already in place.

Page 30 shows when the forwarding channel appears. The browser connects to 1455 on Windows, the SSH client requests a direct-tcpip channel, and the SSH server on Azure connects to Codex. One listening port can accept many TCP connections, each with its own forwarding channel.

[PDF · Reflections on SSH · pp. 29–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Opening a channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-reverse-listener"></a>

### 10　The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?

In the local-forward example, Windows listens and Azure connects to the destination. Page 31 reverses the requirement. A proxy runs on Windows port 10808 and its consumer runs in Azure. Windows still initiates SSH, then asks the server to listen on port 10808 in Azure.

When the Azure app connects, the server requests a forwarded-tcpip channel. The Windows client connects to the local proxy. Requests and replies travel over the existing SSH connection. The reversal concerns who listens and who connects to the destination. Windows can provide this local service to the application on Azure over the SSH connection it initiated, even without a public IP address of its own.

[PDF · Reflections on SSH · pp. 28–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>Reading path　<strong>Remote port forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-log-options"></a>

### 11　Long polling, SSE and WebSocket all start at the client. How does data come back?

Page 34 gives notifications and live status updates as examples of long polling. In this case, the server holds the request until it has data or the request times out. With SSE, used for live logs and streamed AI output, the client establishes an HTTP connection and the server can keep sending data to it.

The table lists instant messaging, remote control and online collaboration as WebSocket examples. In the WebSocket example on pages 43–44, the client requests a protocol upgrade. Once it succeeds, either side can send WebSocket frames over the existing TCP connection. The table on page 34 shows that none of the three requires the local application to listen on a separate TCP port.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)
