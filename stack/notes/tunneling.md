<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　远程接入与代理　·　[EN](#en)

## 隧道

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输。对比第 24 页的两张封装图，SSH 端口转发与三层 VPN 所封装的数据有什么区别？

<details>
<summary>问题目录 · 共 9 问</summary>

- [SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？](#zh-tunnel-payload)
- [SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？](#zh-tunnel-scope)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？](#zh-ssh-channels)
- [Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？](#zh-reverse-listener)
- [家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？](#zh-home-reverse)
- [一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？](#zh-forward-choices)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？](#zh-overlay-routes)

</details>

<a name="zh-tunnel-payload"></a>

### 01　SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输，待数据到达隧道另一端后，再进行解封装，恢复原始数据。

三层 VPN 通常通过虚拟网卡获取操作系统已经封装完成的 IP 数据包，将整个 IP 数据包作为载荷进行再次封装。从第 24 页的图中可以看到，外层 IP 数据包中还保留着内层 IP 数据包。

SSH 隧道采用了相似的思想。只不过 SSH 端口转发所封装的是应用层数据，而上述 VPN 所封装的是完整的 IP 数据包。

这是因为 SSH 本身属于应用层协议，其进程通过操作系统提供的 TCP Socket 接口获取数据。当其他应用程序向 SSH 进程发送数据时，操作系统的网络协议栈已经完成了 IP 层和 TCP 层的解封装。因此，SSH 进程实际读取到的仅为应用层数据，原有的 TCP 首部和 IP 首部不会被保留。

随后，SSH 对这些应用层数据进行重新封装和加密，并通过自身建立的 TCP 连接进行传输，由操作系统重新添加相应的 TCP 首部和 IP 首部。

[PDF · 由 SSH 引发的思考 · 第 24–25、30–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>思考链　<strong>SSH 与 VPN 的数据封装</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

<a name="zh-tunnel-scope"></a>

### 02　SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？

第 25 页把「是否需要监听」和「是否需要公网放行」分成了两列。仍以 Azure 服务器上的 Codex 登录回调为例。

Windows SSH 客户端的 1455、Azure SSH 服务器的 22、Azure Codex 服务的 1455，三个端口均需要监听。其中，只有 Azure SSH 服务器的 22 端口需要公网放行，另外两个 1455 端口均用于各自主机内部的通信。

SSH 隧道并没有消除通信双方对端口的依赖。参与通信的各个服务仍然需要在相应端口正常监听，且各段连接均需满足所在网络的防火墙规则，只是部分端口无须再直接向公网开放。

即使应用层协议本身没有提供加密功能，例如 HTTP，经过 SSH 隧道传输后，也能够在 SSH 隧道两端之间获得加密保护。中间网络设备通常只能直接观察到外层 IP 地址、TCP 端口、数据长度等信息，无法直接读取被封装的应用层数据。

[PDF · 由 SSH 引发的思考 · 第 24–25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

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

<a name="zh-ssh-channels"></a>

### 04　Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？

SSH 可以在一条已经建立的加密连接中同时创建多个相互独立的逻辑通道（Channel），这就是 SSH 的多路复用机制。

第 27 页的示意图中，一条连接到 22 端口的 TCP 连接承载一条 SSH 加密连接。其中 0 号通道用于 Shell，1 号通道用于 HTTP，2 号通道用于 MySQL。每个逻辑通道具有自己的通道编号、流量控制机制以及生命周期。

这也解释了前面封装图中 SSH 通道信息的作用。发送方在封装应用层数据时，会在 SSH 消息中携带相应的通道编号。接收方完成解密后，根据通道编号将数据分发至对应的逻辑通道。

再看第 27 页的时序图。依次发出的是 Shell 命令、HTTP 请求和 MySQL 请求，返回时却是 1 号通道的 HTTP 响应在前，0 号通道的 Shell 执行结果在后，最后才是 2 号通道的 MySQL 响应。

[PDF · 由 SSH 引发的思考 · 第 26–27、32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>思考链　<strong>SSH 的多路复用机制</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-reverse-listener"></a>

### 05　Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？

Windows 本地运行着一个监听 10808 端口的代理服务，希望 Azure 服务器能够使用该代理。这个例子用到的是远程端口转发。

远程端口转发与本地端口转发的原理相同，只是监听端口的位置以及主动建立目标 TCP 连接的一方发生了变化。

仍然由 Windows SSH 客户端主动与 Azure 建立 SSH 连接，随后请求 Azure SSH 服务器监听 10808 端口。Azure 上的应用程序连接该端口后，SSH 服务器申请创建 forwarded-tcpip 逻辑通道，由 Windows SSH 客户端连接本地代理服务。

即使 Windows 没有独立的公网 IP，Azure 仍然能够利用 Windows 主动建立的 SSH 连接访问其本地服务。

[PDF · 由 SSH 引发的思考 · 第 28–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>思考链　<strong>远程端口转发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-home-reverse"></a>

### 06　家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？

由于 TCP 具有全双工通信特性，内网主机主动建立连接后，外部服务器同样可以通过已有连接向内网主机发送数据。SSH 反向隧道正是利用了这一特性。

假设家庭电脑运行着一个 Flask 服务，远程服务器需要访问该服务，并且家庭电脑具有远程服务器的 SSH 登录及端口转发权限。

家庭电脑主动向远程服务器建立 SSH 连接，并请求远程服务器监听本机的 8080 端口，将该端口接收到的流量转发至家庭电脑的 5000 端口。

此时，远程服务器上的应用程序只需要访问 `http://127.0.0.1:8080`，即可间接访问家庭电脑上的 `http://127.0.0.1:5000`。虽然两个地址均为 127.0.0.1，但它们分别属于两台不同的主机。

从远程服务器上的应用程序视角来看，它访问的是本地端口，而实际提供服务的程序却运行在另一台内网主机上。回到 GitHub Webhook 的场景，还需要考虑 GitHub 是否允许相应的端口转发操作。

[PDF · 由 SSH 引发的思考 · 第 45–48 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>思考链　<strong>SSH 反向隧道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/git-ssh-service" title="SSH 反向端口转发 · GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？">SSH 反向隧道的局限性</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-forward-choices"></a>

### 07　一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？

由于 Shell 会话和端口转发分别使用独立的逻辑通道，因此 SSH 可以在不启动远程 Shell 的情况下提供端口转发服务。通过 -N 参数即可实现。

同时，得益于 SSH 的多路复用机制，还可以在一条 SSH 连接中配置多条端口转发规则。第 32 页最后一个例子中，-L 指定了两条本地端口转发规则，端口分别为 1455、5000，-R 指定了一条远程端口转发规则，端口为 10808。

这两种端口转发方式均需要预先指定目标地址和端口。再看动态端口转发（-D），SSH 客户端在 Windows 本地监听 1080 端口，并充当 SOCKS 代理服务器，浏览器等应用程序可以在建立连接时动态指定访问目标。

[PDF · 由 SSH 引发的思考 · 第 31–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

#### 延伸阅读

<a name="zh-relay-webhook"></a>

### 08　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-overlay-routes"></a>

### 09　加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？

两种方式都有可能。第 56 页的流程图中，两台设备先通过协调服务器交换连接信息，再尝试 NAT 打洞。打洞成功则建立 P2P 直接连接，否则通过公网中继服务器通信。

这两条路径最后都指向「通过虚拟 IP 实现通信」。虚拟组网可以综合利用 NAT 打洞、加密隧道及公网中继等技术实现跨网络通信。其核心思想是将底层复杂的跨网通信过程进行封装，向上层应用提供统一的逻辑网络环境。笔记中列举了 Tailscale 和 ZeroTier。

同页还专门比较了对运营商级 NAT 的支持。只在家庭路由器上做端口映射通常无法解决这个问题。NAT 打洞要看 NAT 的具体行为，虚拟组网则还可以通过公网中继实现通信。

[PDF · 由 SSH 引发的思考 · 第 53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Remote access　·　[简中](#zh)

## Tunneling

Two diagrams compare tunnels by their starting point. A socket supplies application bytes, while a virtual interface can supply a complete IP packet. The choice determines what emerges at the other end.

<details>
<summary>Contents · 9 questions</summary>

- [Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?](#en-tunnel-payload)
- [Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?](#en-tunnel-scope)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?](#en-ssh-channels)
- [The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?](#en-reverse-listener)
- [Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?](#en-home-reverse)
- [Can one SSH connection handle multiple forwards without an interactive shell?](#en-forward-choices)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [Do two hosts on a virtual network communicate directly over P2P or through a public relay?](#en-overlay-routes)

</details>

<a name="en-tunnel-payload"></a>

### 01　Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?

A layer 3 VPN usually receives a complete IP packet through a virtual network interface. In the diagram on page 24, the outer IP packet still contains the inner IP packet, including the TCP segment and its application data.

SSH port forwarding uses a TCP socket. The operating system has already removed the IP and TCP headers when the SSH process reads the application data. In the HTTP example below the VPN diagram, SSH encapsulates and encrypts that data and sends it over its own TCP connection. The operating system adds new TCP and IP headers.

[PDF · Reflections on SSH · pp. 24–25, 30–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>Reading path　<strong>Tunnel payloads</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-tunnel-scope"></a>

### 02　Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?

The table on page 25 identifies three listeners. The SSH client on Windows accepts the browser connection on 1455. The SSH server on Azure accepts the SSH connection on 22. The login program listens on Azure’s own port 1455 for the callback.

Only the middle segment crosses the public network. SSH protects its channel information and HTTP data. Devices on that path can still observe the outer IP addresses, TCP ports and data lengths. The two loopback connections are independent, and SSH protection ends at the SSH processes.

The table distinguishes listening from public reachability. Both instances of port 1455 require a listener, but only the SSH service on port 22 needs to be reachable across the public network in this example.

[PDF · Reflections on SSH · pp. 24–25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

<a name="en-three-legs"></a>

### 03　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-ssh-channels"></a>

### 04　Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?

Page 27 draws a TCP connection to port 22, an encrypted SSH connection above it and separate logical channels inside. In this diagram, channel 0 carries the shell, 1 carries HTTP and 2 carries MySQL.

The sender includes a channel number. The receiver decrypts the message and dispatches its bytes by that number. The diagram sends a shell command, an HTTP request and a MySQL request in that order. The HTTP reply comes back first, followed by the shell output and then the MySQL reply. Each is dispatched to its own channel. Each channel has its own flow control and lifetime. The numbers belong to this example.

[PDF · Reflections on SSH · pp. 26–27, 32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>Reading path　<strong>SSH multiplexing</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-reverse-listener"></a>

### 05　The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?

In the local-forward example, Windows listens and Azure connects to the destination. Page 31 reverses the requirement. A proxy runs on Windows port 10808 and its consumer runs in Azure. Windows still initiates SSH, then asks the server to listen on port 10808 in Azure.

When the Azure app connects, the server requests a forwarded-tcpip channel. The Windows client connects to the local proxy. Requests and replies travel over the existing SSH connection. The reversal concerns who listens and who connects to the destination. Windows can provide this local service to the application on Azure over the SSH connection it initiated, even without a public IP address of its own.

[PDF · Reflections on SSH · pp. 28–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>Reading path　<strong>Remote port forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-home-reverse"></a>

### 06　Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?

A TCP connection is full duplex, allowing the remote server to send data over a connection the home computer opened. The home computer connects to an SSH server that permits forwarding, and the home gateway retains state for that outbound connection. The remote SSH service listens on its own port 8080.

When a program on the remote host visits localhost:8080, its request travels over the existing SSH connection. The client at home connects to its own localhost:5000 and carries the Flask response back. Each localhost belongs to a different machine.

Page 47 explains access by an application running on the remote host. In the GitHub Webhook example, the next question is whether the GitHub SSH service allows that kind of forwarding.

[PDF · Reflections on SSH · pp. 45–48 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>Reading path　<strong>Reverse forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/git-ssh-service" title="Reverse SSH port forwarding · If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?">GitHub forwarding limits</a> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-forward-choices"></a>

### 07　Can one SSH connection handle multiple forwards without an interactive shell?

The example on page 32 keeps two local rules (-L, ports 1455 and 5000) and one remote rule (-R, port 10808) on the same SSH connection. Incoming connections get separate logical channels. SSH processes handle the listeners and forwarding. An interactive shell has its own session channel, so forwarding can run without starting a remote shell by using -N.

The comparison table distinguishes three cases. For local forwarding the client listens and the server connects to a fixed target. For remote forwarding the server listens and the client connects to a fixed target. With dynamic forwarding (-D) the client listens on port 1080 in this example and a SOCKS-aware application supplies the destination in its request.

[PDF · Reflections on SSH · pp. 31–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

#### Further reading

<a name="en-relay-webhook"></a>

### 08　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-overlay-routes"></a>

### 09　Do two hosts on a virtual network communicate directly over P2P or through a public relay?

Page 56 has two devices exchange information through a coordinator and try NAT traversal. A successful attempt leads to a P2P path. Otherwise a public server relays the traffic. Both branches converge on communication through the virtual IP.

The virtual network gives applications one logical network over either path. The notes mention Tailscale and ZeroTier as examples.

The comparison on page 56 also covers carrier-grade NAT. A port mapping on the home router alone is usually insufficient. Hole punching depends on NAT behavior, while an overlay can also use a public relay.

[PDF · Reflections on SSH · pp. 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)
