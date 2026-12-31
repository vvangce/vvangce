<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　网络编程　·　[EN](#en)

## TCP/IP 网络栈

网络层通过 IP 寻址与路由实现主机到主机的通信，传输层通过端口号等信息区分通信端点。那同一台主机上的进程间通信是否也需要经过 TCP/IP 协议栈？

<details>
<summary>问题目录 · 共 10 问</summary>

- [IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？](#zh-ip-port)
- [同一台主机上的进程间通信，使用 Unix Domain Socket 和使用回环地址，有什么区别？](#zh-unix-loopback)
- [浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？](#zh-port-listen)
- [浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？](#zh-local-two-processes)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？](#zh-tunnel-payload)
- [SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？](#zh-tunnel-scope)
- [自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？](#zh-uri-or-http)
- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [SSH 采用公钥登录时，为什么要有主机密钥对和用户密钥对？两个阶段分别由谁验证谁？](#zh-ssh-two-identities)

</details>

<a name="zh-ip-port"></a>

### 01　IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？

以 Codex 的本地 HTTP 回调为例，回调地址中有 127.0.0.1:1455。127.0.0.1 是回环地址，表示访问本机。那本机有这么多进程，请求具体交给哪个进程？

在 TCP/IP 协议栈中，网络层通过 IP 寻址与路由实现主机到主机的通信。传输层在此基础上，通过端口号等信息区分不同的通信端点，实现进程到进程的通信。这里的 1455 就是本地 HTTP 服务监听的端口号。

TCP Socket 提供可靠的字节流通信，UDP Socket 提供无连接的数据报通信。两种方式都要用到端口号。那么，使用端口和监听端口又有什么区别？

[PDF · 由 SSH 引发的思考 · 第 33–34、37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>主机到主机，进程到进程</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

<a name="zh-unix-loopback"></a>

### 02　同一台主机上的进程间通信，使用 Unix Domain Socket 和使用回环地址，有什么区别？

Unix Domain Socket 通过本地套接字进行通信，不依赖 IP 协议栈，也无须使用 TCP 或 UDP 端口。

同一台主机上的两个进程也可以通过 TCP Socket 进行通信。以 127.0.0.1 为例，数据仍然经过 TCP/IP 协议栈，但无须经过物理网卡。

第 33 页的表格将「是否经过 IP 协议栈」和「是否需要经过物理网卡」分开列出。同一主机通信，目标 IP 地址为 127.0.0.1 时，前者为「是」，后者为「否」。不同主机通信，以 192.168.1.100 为例，相应的数据要经过物理网络，这两项均为「是」。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>回环地址与 IP 协议栈</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-ip-stack/ip-port" title="TCP/IP 网络栈 · IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？">主机到主机，进程到进程</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

<a name="zh-port-listen"></a>

### 03　浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？

以客户端访问 Web 服务器为例，客户端为 192.168.1.10:52346，服务端为 192.168.1.20:443。双方都使用了端口，但只有服务端监听端口。

使用端口，是指进程通过 TCP 或 UDP 进行通信时，需要使用端口号标识通信端点。监听端口，是指在 TCP 通信中，进程通过 listen() 进入监听状态，等待其他进程主动建立连接。

这里需要区分「主动建立连接」与「主动发送数据」。由于 TCP 具有全双工通信的特性，连接建立后，通信双方均可通过已有连接同时发送和接收数据。即使服务器主动向客户端推送数据，客户端也无需额外监听端口。

因此，决定一个进程是否需要监听端口的关键，在于它是否需要接受其他进程主动发起的新连接，与数据的传输方向没有必然关系。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>思考链　<strong>使用端口与监听端口</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/event-directions" title="Webhook · 采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？">TCP 端口监听</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a></sub>

<a name="zh-local-two-processes"></a>

### 04　浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？

浏览器和 Codex 是两个独立的进程，即使运行在同一台计算机上，它们之间也涉及进程间通信。以授权过程为例，浏览器需要将授权码传递给 Codex。

如果二者在同一台主机上，Codex 可以临时启动 HTTP 服务，监听 1455 端口。浏览器根据重定向地址访问 127.0.0.1:1455。这个过程经过 TCP/IP 协议栈，无须经过物理网卡。

回到笔记前面的例子，浏览器在 Windows 上，Codex 运行在 Azure 服务器上。这里涉及的就是跨主机的进程间通信。

[PDF · 由 SSH 引发的思考 · 第 28、33–34、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>浏览器与 Codex 的进程间通信</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/two-loopbacks" title="本地端口转发 · 在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？">localhost 指哪台主机</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a></sub>

<a name="zh-three-legs"></a>

### 05　浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？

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

### 06　SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输，待数据到达隧道另一端后，再进行解封装，恢复原始数据。

三层 VPN 通常通过虚拟网卡获取操作系统已经封装完成的 IP 数据包，将整个 IP 数据包作为载荷进行再次封装。从第 24 页的图中可以看到，外层 IP 数据包中还保留着内层 IP 数据包。

SSH 隧道采用了相似的思想。只不过 SSH 端口转发所封装的是应用层数据，而上述 VPN 所封装的是完整的 IP 数据包。

这是因为 SSH 本身属于应用层协议，其进程通过操作系统提供的 TCP Socket 接口获取数据。当其他应用程序向 SSH 进程发送数据时，操作系统的网络协议栈已经完成了 IP 层和 TCP 层的解封装。因此，SSH 进程实际读取到的仅为应用层数据，原有的 TCP 首部和 IP 首部不会被保留。

随后，SSH 对这些应用层数据进行重新封装和加密，并通过自身建立的 TCP 连接进行传输，由操作系统重新添加相应的 TCP 首部和 IP 首部。

[PDF · 由 SSH 引发的思考 · 第 24–25、30–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>思考链　<strong>SSH 与 VPN 的数据封装</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

<a name="zh-tunnel-scope"></a>

### 07　SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？

第 25 页把「是否需要监听」和「是否需要公网放行」分成了两列。仍以 Azure 服务器上的 Codex 登录回调为例。

Windows SSH 客户端的 1455、Azure SSH 服务器的 22、Azure Codex 服务的 1455，三个端口均需要监听。其中，只有 Azure SSH 服务器的 22 端口需要公网放行，另外两个 1455 端口均用于各自主机内部的通信。

SSH 隧道并没有消除通信双方对端口的依赖。参与通信的各个服务仍然需要在相应端口正常监听，且各段连接均需满足所在网络的防火墙规则，只是部分端口无须再直接向公网开放。

即使应用层协议本身没有提供加密功能，例如 HTTP，经过 SSH 隧道传输后，也能够在 SSH 隧道两端之间获得加密保护。中间网络设备通常只能直接观察到外层 IP 地址、TCP 端口、数据长度等信息，无法直接读取被封装的应用层数据。

[PDF · 由 SSH 引发的思考 · 第 24–25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

---

#### 延伸阅读

<a name="zh-uri-or-http"></a>

### 08　自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？

以第三方授权回调为例。假设应用程序在安装时向操作系统注册了 myapp 这一 URI Scheme，授权完成后，浏览器访问 `myapp://callback`?code=123456。

这里 myapp 是自定义的 URI Scheme，callback 是该 URI 的主机（host）部分，具体含义由应用程序定义。code=123456 是要传递给应用程序的查询参数。操作系统可以唤起目标应用程序，由目标应用程序接收并解析该 URI。

再看本地 HTTP 回调，回调地址为 `http://localhost:1455/callback`。它基于 TCP Socket 实现，目标应用需要提前运行，在本机监听相应的 TCP 端口，等待浏览器发起 HTTP 请求。

两种方式均可实现本地应用之间的信息传递。自定义 URI Scheme 借助操作系统的 URI 注册与分发机制，完成应用的定位、唤起及参数传递，这一交互过程本身无须依赖 TCP/IP 协议栈，也无须监听网络端口。

[PDF · 由 SSH 引发的思考 · 第 35–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>思考链　<strong>URI Scheme 与本地 HTTP 回调</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-callback/callback-pointer" title="HTTP 回调 · 由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？">HTTP 回调与回调函数</a></sub>

<a name="zh-two-loopbacks"></a>

### 09　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-ssh-two-identities"></a>

### 10　SSH 采用公钥登录时，为什么要有主机密钥对和用户密钥对？两个阶段分别由谁验证谁？

以 Windows 客户端通过 SSH 登录 Linux 服务器为例。建立到服务器 22 端口的 TCP 连接后，还需要解决两个问题。客户端连接的是不是目标服务器？服务器是否允许该用户登录？

阶段一，客户端验证服务器。服务器是身份证明方，客户端是身份验证方。客户端检查主机公钥是否可信，并验证数字签名，确认服务器是否真正持有对应的主机私钥。

阶段二，服务器验证客户端用户。此时证明方和验证方互换。采用公钥认证时，服务器检查用户公钥是否被授权，再验证客户端使用对应用户私钥生成的数字签名。

两个阶段均可以抽象为两层检查。第一层为公钥检查，用于初步判断对方提供的公钥是否可信或被授权。第二层为数字签名验证，用于确认对方是否真正持有对应的私钥。由于公钥可以公开和复制，仅凭公钥匹配无法完成身份认证。

阶段一的主机密钥对通常由服务器在安装 OpenSSH Server 或系统首次初始化时自动生成。采用公钥登录时，还需要额外配置阶段二的用户密钥对。如果不配置用户密钥对，且服务器允许密码认证，可以直接使用密码登录。

[PDF · 由 SSH 引发的思考 · 第 1、4–10 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=4)

> <sub>思考链　<strong>SSH 身份认证的两个阶段</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/known-hosts" title="SSH · 第一次 SSH 连接时如何确认主机公钥是否可信？再次连接时，为什么还要验证数字签名？">主机公钥检查与签名验证</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair/key-locations" title="公钥与私钥 · known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？">主机公钥与用户公钥</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Sockets　·　[简中](#zh)

## TCP/IP network stack

IP addresses and routes connect hosts. Ports help identify the processes on those hosts. Do two processes on the same machine always use the TCP/IP stack?

<details>
<summary>Contents · 10 questions</summary>

- [If a loopback address already identifies this host, why do TCP and UDP need ports?](#en-ip-port)
- [When two processes run on the same machine, do Unix domain sockets and loopback TCP take the same path?](#en-unix-loopback)
- [How can a browser use a local port without listening on it?](#en-port-listen)
- [Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?](#en-local-two-processes)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?](#en-tunnel-payload)
- [Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?](#en-tunnel-scope)
- [How does handing a result to a registered application differ from calling a local HTTP listener?](#en-uri-or-http)
- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Why are there two key pairs in an SSH public-key login, and who verifies whom in each phase?](#en-ssh-two-identities)

</details>

<a name="en-ip-port"></a>

### 01　If a loopback address already identifies this host, why do TCP and UDP need ports?

After login, the browser must deliver a result to the local program awaiting authorization. The callback URL on page 37 contains 127.0.0.1:1455. The address 127.0.0.1 keeps the exchange on this computer, but it cannot identify which program should receive the result.

The number after the colon is the port, 1455. Page 33 explains the two layers. IP handles host addressing and routing. The transport layer distinguishes endpoints using ports. This lets data reaching the host be delivered to the appropriate process.

TCP provides a reliable byte stream and UDP delivers connectionless datagrams. Both use ports even for local traffic. On page 34 even the browser initiating a connection has a local port of its own. Does that mean it is listening for incoming connections?

[PDF · Reflections on SSH · pp. 33–34, 37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>From hosts to processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

<a name="en-unix-loopback"></a>

### 02　When two processes run on the same machine, do Unix domain sockets and loopback TCP take the same path?

A Unix domain socket is a local socket. It does not rely on the IP stack or require a TCP or UDP port.

Two processes on the same host can also use TCP. The table on page 33 asks two separate questions. Does the data go through the IP stack? Does it have to pass through a physical network adapter?

For 127.0.0.1, the loopback address, the answers are yes and no. For communication with another host over the physical network, the table uses 192.168.1.100 and answers yes to both.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Loopback uses IP</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-ip-stack/ip-port" title="TCP/IP network stack · If a loopback address already identifies this host, why do TCP and UDP need ports?">From hosts to processes</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

<a name="en-port-listen"></a>

### 03　How can a browser use a local port without listening on it?

On page 34, the browser connects from 192.168.1.10:52346 to 192.168.1.20:443. The server calls listen() and listens on 443 for incoming connections. The browser initiates the connection and identifies its own end with 52346.

Page 35 distinguishes starting a connection from sending data. An established TCP connection is full duplex. Either endpoint can send data over the connection, so the browser can receive a message the server sends back over it. A program needs to listen when it must accept a new incoming TCP connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>Reading path　<strong>Using a port vs. listening</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/event-directions" title="Webhook · When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?">Which side listens</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a></sub>

<a name="en-local-two-processes"></a>

### 04　Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?

The browser and Codex are separate processes. When authorization finishes, the browser has to deliver the code to Codex.

On one host, Codex can temporarily listen for HTTP on port 1455 and the browser follows the redirect to 127.0.0.1:1455. The request uses the TCP/IP stack without going through a physical network adapter.

In the earlier example the browser runs on Windows and Codex runs on the Azure server. In that case the two processes are on separate hosts.

[PDF · Reflections on SSH · pp. 28, 33–34, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Browser and Codex processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/two-loopbacks" title="Local port forwarding · Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?">What localhost refers to</a> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a></sub>

<a name="en-three-legs"></a>

### 05　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-payload"></a>

### 06　Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?

A layer 3 VPN usually receives a complete IP packet through a virtual network interface. In the diagram on page 24, the outer IP packet still contains the inner IP packet, including the TCP segment and its application data.

SSH port forwarding uses a TCP socket. The operating system has already removed the IP and TCP headers when the SSH process reads the application data. In the HTTP example below the VPN diagram, SSH encapsulates and encrypts that data and sends it over its own TCP connection. The operating system adds new TCP and IP headers.

[PDF · Reflections on SSH · pp. 24–25, 30–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>Reading path　<strong>Tunnel payloads</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-scope"></a>

### 07　Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?

The table on page 25 identifies three listeners. The SSH client on Windows accepts the browser connection on 1455. The SSH server on Azure accepts the SSH connection on 22. The login program listens on Azure’s own port 1455 for the callback.

Only the middle segment crosses the public network. SSH protects its channel information and HTTP data. Devices on that path can still observe the outer IP addresses, TCP ports and data lengths. The two loopback connections are independent, and SSH protection ends at the SSH processes.

The table distinguishes listening from public reachability. Both instances of port 1455 require a listener, but only the SSH service on port 22 needs to be reachable across the public network in this example.

[PDF · Reflections on SSH · pp. 24–25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

---

#### Further reading

<a name="en-uri-or-http"></a>

### 08　How does handing a result to a registered application differ from calling a local HTTP listener?

The example on page 36 uses `myapp://callback`?code=123456 to return an authorization code. The application registered myapp with the OS when it was installed. The host part, callback, is interpreted by the application. The query parameter code=123456 is the information passed to it. The OS can launch the application and hand it the URI.

The local HTTP example is `http://localhost:1455/callback`. It reaches an HTTP server over a TCP socket on the loopback interface, so the application must already be running and listening on that port.

Both methods pass information between local applications. With a registered custom URI scheme, the operating system can find and open the application and pass it the parameters without using the TCP/IP stack or a listening network port.

[PDF · Reflections on SSH · pp. 35–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>Reading path　<strong>URI scheme or HTTP callback</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-callback/callback-pointer" title="HTTP callbacks · HTTP and C callbacks both pass an address. When is the address supplied?">HTTP and function callbacks</a></sub>

<a name="en-two-loopbacks"></a>

### 09　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-ssh-two-identities"></a>

### 10　Why are there two key pairs in an SSH public-key login, and who verifies whom in each phase?

When a Windows client opens a TCP connection to port 22 on a Linux server, two questions remain. Is this the intended server? Will the server allow this user to log in?

In the first phase, the client verifies the server. It checks whether it trusts the host public key, then verifies the server’s signature on the key exchange. The signature shows that the server holds the matching host private key.

In the second phase, the roles reverse. The server now verifies the user. With public-key authentication, it checks that the account authorizes the user’s public key, then verifies the signature generated with the user’s private key.

Page 1 describes the same two checks in each phase, a public-key check and a signature verification. Using a password in the second phase still leaves host authentication in the first. The server usually generates its host keys when OpenSSH Server is installed or the system is initialized. User keys are an additional setup step for public-key login.

[PDF · Reflections on SSH · pp. 1, 4–10 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=4)

> <sub>Reading path　<strong>Two phases of SSH login</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/known-hosts" title="SSH · How do you check the host key on the first SSH connection, and why verify a fresh signature on each later login?">Host key and signature</a> → <a href="https://vvangce.github.io/vvangce/#en-note-key-pair/key-locations" title="Public and private keys · Why do known_hosts and authorized_keys live on opposite sides of the connection?">Host keys and user keys</a></sub>
