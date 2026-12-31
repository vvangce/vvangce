<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　远程接入与代理　·　[EN](#en)

## 本地端口转发

在 Azure 服务器上运行 Codex，浏览器却在 Windows 上。授权完成后，浏览器访问的 localhost:1455 是 Windows 本机，怎样将 HTTP 回调交给 Azure 上的 Codex？

<details>
<summary>问题目录 · 共 7 问</summary>

- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？](#zh-forward-channels)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？](#zh-tunnel-payload)
- [SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？](#zh-tunnel-scope)
- [Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？](#zh-reverse-listener)
- [一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？](#zh-forward-choices)

</details>

<a name="zh-two-loopbacks"></a>

### 01　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-forward-channels"></a>

### 02　配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？

在 Windows 上配置 SSH 本地端口转发，例子中的转发规则为 -L 1455:127.0.0.1:1455。

第一个 1455 是 Windows SSH 客户端监听的端口。127.0.0.1 是从 Azure 服务器视角访问的目标地址，第二个 1455 是 Azure 上 Codex 监听的端口。两台计算机上分别有一个进程监听 1455 端口，二者处于不同的主机中，因此不存在端口冲突。

再看第 29 页的时序图。此时 SSH 加密连接已经建立，Shell 会话通道也已建立，但仅完成了端口转发规则的配置，尚未创建承载回调数据的转发逻辑通道。

浏览器发起回调请求，Windows SSH 客户端接收新的 TCP 连接，这时才申请创建 direct-tcpip 逻辑通道，由 Azure SSH 服务器连接目标服务。每当被转发的监听端口接受一条新的 TCP 连接时，SSH 都会为其申请一个新的转发逻辑通道。因此，一条端口转发规则可以对应多个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 29–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>何时创建转发通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-three-legs"></a>

### 03　浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？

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

### 04　SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输，待数据到达隧道另一端后，再进行解封装，恢复原始数据。

三层 VPN 通常通过虚拟网卡获取操作系统已经封装完成的 IP 数据包，将整个 IP 数据包作为载荷进行再次封装。从第 24 页的图中可以看到，外层 IP 数据包中还保留着内层 IP 数据包。

SSH 隧道采用了相似的思想。只不过 SSH 端口转发所封装的是应用层数据，而上述 VPN 所封装的是完整的 IP 数据包。

这是因为 SSH 本身属于应用层协议，其进程通过操作系统提供的 TCP Socket 接口获取数据。当其他应用程序向 SSH 进程发送数据时，操作系统的网络协议栈已经完成了 IP 层和 TCP 层的解封装。因此，SSH 进程实际读取到的仅为应用层数据，原有的 TCP 首部和 IP 首部不会被保留。

随后，SSH 对这些应用层数据进行重新封装和加密，并通过自身建立的 TCP 连接进行传输，由操作系统重新添加相应的 TCP 首部和 IP 首部。

[PDF · 由 SSH 引发的思考 · 第 24–25、30–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>思考链　<strong>SSH 与 VPN 的数据封装</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

<a name="zh-tunnel-scope"></a>

### 05　SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？

第 25 页把「是否需要监听」和「是否需要公网放行」分成了两列。仍以 Azure 服务器上的 Codex 登录回调为例。

Windows SSH 客户端的 1455、Azure SSH 服务器的 22、Azure Codex 服务的 1455，三个端口均需要监听。其中，只有 Azure SSH 服务器的 22 端口需要公网放行，另外两个 1455 端口均用于各自主机内部的通信。

SSH 隧道并没有消除通信双方对端口的依赖。参与通信的各个服务仍然需要在相应端口正常监听，且各段连接均需满足所在网络的防火墙规则，只是部分端口无须再直接向公网开放。

即使应用层协议本身没有提供加密功能，例如 HTTP，经过 SSH 隧道传输后，也能够在 SSH 隧道两端之间获得加密保护。中间网络设备通常只能直接观察到外层 IP 地址、TCP 端口、数据长度等信息，无法直接读取被封装的应用层数据。

[PDF · 由 SSH 引发的思考 · 第 24–25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

---

#### 延伸阅读

<a name="zh-reverse-listener"></a>

### 06　Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？

Windows 本地运行着一个监听 10808 端口的代理服务，希望 Azure 服务器能够使用该代理。这个例子用到的是远程端口转发。

远程端口转发与本地端口转发的原理相同，只是监听端口的位置以及主动建立目标 TCP 连接的一方发生了变化。

仍然由 Windows SSH 客户端主动与 Azure 建立 SSH 连接，随后请求 Azure SSH 服务器监听 10808 端口。Azure 上的应用程序连接该端口后，SSH 服务器申请创建 forwarded-tcpip 逻辑通道，由 Windows SSH 客户端连接本地代理服务。

即使 Windows 没有独立的公网 IP，Azure 仍然能够利用 Windows 主动建立的 SSH 连接访问其本地服务。

[PDF · 由 SSH 引发的思考 · 第 28–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>思考链　<strong>远程端口转发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-forward-choices"></a>

### 07　一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？

由于 Shell 会话和端口转发分别使用独立的逻辑通道，因此 SSH 可以在不启动远程 Shell 的情况下提供端口转发服务。通过 -N 参数即可实现。

同时，得益于 SSH 的多路复用机制，还可以在一条 SSH 连接中配置多条端口转发规则。第 32 页最后一个例子中，-L 指定了两条本地端口转发规则，端口分别为 1455、5000，-R 指定了一条远程端口转发规则，端口为 10808。

这两种端口转发方式均需要预先指定目标地址和端口。再看动态端口转发（-D），SSH 客户端在 Windows 本地监听 1080 端口，并充当 SOCKS 代理服务器，浏览器等应用程序可以在建立连接时动态指定访问目标。

[PDF · 由 SSH 引发的思考 · 第 31–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Remote access　·　[简中](#zh)

## Local port forwarding

Codex runs on Azure, while the browser on Windows follows a redirect to localhost:1455. How can SSH deliver that HTTP callback to the process waiting on Azure?

<details>
<summary>Contents · 7 questions</summary>

- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?](#en-forward-channels)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?](#en-tunnel-payload)
- [Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?](#en-tunnel-scope)
- [The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?](#en-reverse-listener)
- [Can one SSH connection handle multiple forwards without an interactive shell?](#en-forward-choices)

</details>

<a name="en-two-loopbacks"></a>

### 01　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-forward-channels"></a>

### 02　Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?

In the example, -L 1455:127.0.0.1:1455 specifies a listener on Windows and a destination reached from Azure. The SSH client listens on port 1455 on Windows and Codex listens on 1455 on Azure. The listeners are on different hosts, so the port numbers do not conflict. By the end of page 29 the SSH connection, shell session and forwarding rule are already in place.

Page 30 shows when the forwarding channel appears. The browser connects to 1455 on Windows, the SSH client requests a direct-tcpip channel, and the SSH server on Azure connects to Codex. One listening port can accept many TCP connections, each with its own forwarding channel.

[PDF · Reflections on SSH · pp. 29–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Opening a channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-three-legs"></a>

### 03　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-payload"></a>

### 04　Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?

A layer 3 VPN usually receives a complete IP packet through a virtual network interface. In the diagram on page 24, the outer IP packet still contains the inner IP packet, including the TCP segment and its application data.

SSH port forwarding uses a TCP socket. The operating system has already removed the IP and TCP headers when the SSH process reads the application data. In the HTTP example below the VPN diagram, SSH encapsulates and encrypts that data and sends it over its own TCP connection. The operating system adds new TCP and IP headers.

[PDF · Reflections on SSH · pp. 24–25, 30–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>Reading path　<strong>Tunnel payloads</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-scope"></a>

### 05　Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?

The table on page 25 identifies three listeners. The SSH client on Windows accepts the browser connection on 1455. The SSH server on Azure accepts the SSH connection on 22. The login program listens on Azure’s own port 1455 for the callback.

Only the middle segment crosses the public network. SSH protects its channel information and HTTP data. Devices on that path can still observe the outer IP addresses, TCP ports and data lengths. The two loopback connections are independent, and SSH protection ends at the SSH processes.

The table distinguishes listening from public reachability. Both instances of port 1455 require a listener, but only the SSH service on port 22 needs to be reachable across the public network in this example.

[PDF · Reflections on SSH · pp. 24–25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

---

#### Further reading

<a name="en-reverse-listener"></a>

### 06　The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?

In the local-forward example, Windows listens and Azure connects to the destination. Page 31 reverses the requirement. A proxy runs on Windows port 10808 and its consumer runs in Azure. Windows still initiates SSH, then asks the server to listen on port 10808 in Azure.

When the Azure app connects, the server requests a forwarded-tcpip channel. The Windows client connects to the local proxy. Requests and replies travel over the existing SSH connection. The reversal concerns who listens and who connects to the destination. Windows can provide this local service to the application on Azure over the SSH connection it initiated, even without a public IP address of its own.

[PDF · Reflections on SSH · pp. 28–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>Reading path　<strong>Remote port forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-forward-choices"></a>

### 07　Can one SSH connection handle multiple forwards without an interactive shell?

The example on page 32 keeps two local rules (-L, ports 1455 and 5000) and one remote rule (-R, port 10808) on the same SSH connection. Incoming connections get separate logical channels. SSH processes handle the listeners and forwarding. An interactive shell has its own session channel, so forwarding can run without starting a remote shell by using -N.

The comparison table distinguishes three cases. For local forwarding the client listens and the server connects to a fixed target. For remote forwarding the server listens and the client connects to a fixed target. With dynamic forwarding (-D) the client listens on port 1080 in this example and a SOCKS-aware application supplies the destination in its request.

[PDF · Reflections on SSH · pp. 31–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)
