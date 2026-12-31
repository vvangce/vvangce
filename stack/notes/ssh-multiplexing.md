<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　远程接入与代理　·　[EN](#en)

## SSH 多路复用

我们默认进入的 Shell 仅占用了一个逻辑通道。如果再通过同一条 SSH 连接传输 HTTP 和 MySQL 的数据，SSH 如何区分这些数据并交付给相应的应用程序？

<details>
<summary>问题目录 · 共 6 问</summary>

- [Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？](#zh-ssh-channels)
- [建立 SSH 连接时，命令中没有明确指定需要启动哪个应用程序，为什么通常会直接进入远程服务器的 Shell？](#zh-session-shell)
- [配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？](#zh-forward-channels)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？](#zh-forward-choices)
- [Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？](#zh-reverse-listener)

</details>

<a name="zh-ssh-channels"></a>

### 01　Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？

SSH 可以在一条已经建立的加密连接中同时创建多个相互独立的逻辑通道（Channel），这就是 SSH 的多路复用机制。

第 27 页的示意图中，一条连接到 22 端口的 TCP 连接承载一条 SSH 加密连接。其中 0 号通道用于 Shell，1 号通道用于 HTTP，2 号通道用于 MySQL。每个逻辑通道具有自己的通道编号、流量控制机制以及生命周期。

这也解释了前面封装图中 SSH 通道信息的作用。发送方在封装应用层数据时，会在 SSH 消息中携带相应的通道编号。接收方完成解密后，根据通道编号将数据分发至对应的逻辑通道。

再看第 27 页的时序图。依次发出的是 Shell 命令、HTTP 请求和 MySQL 请求，返回时却是 1 号通道的 HTTP 响应在前，0 号通道的 Shell 执行结果在后，最后才是 2 号通道的 MySQL 响应。

[PDF · 由 SSH 引发的思考 · 第 26–27、32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>思考链　<strong>SSH 的多路复用机制</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-session-shell"></a>

### 02　建立 SSH 连接时，命令中没有明确指定需要启动哪个应用程序，为什么通常会直接进入远程服务器的 Shell？

这是因为 SSH 客户端具有默认的交互式登录行为。完成密钥交换、主机身份验证以及用户身份认证后，SSH 客户端向服务器申请创建一个 session 类型的逻辑通道，请求分配伪终端（PTY），并请求启动当前用户的默认 Shell。

在 Linux 系统中，用户的默认 Shell 通常记录在 /etc/passwd 文件中。第 26 页例子中的最后一个字段 /bin/bash 指定了该用户的默认 Shell。Azure SSH 服务器查询用户的默认 Shell，分配并关联 PTY，启动 Bash 进程，向 Windows 客户端返回命令提示符。

这里需要区分三个概念。SSH 连接是建立在 TCP 之上的安全加密连接，session 逻辑通道用于承载远程会话，Shell 进程才是远程服务器上实际负责解释和执行命令的程序。我们默认进入的 Shell 仅占用了其中一个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 25–27 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=26)

> <sub>思考链　<strong>Shell 与 session 通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/ssh-channels" title="SSH 多路复用 · Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？">SSH 的多路复用机制</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-forward-channels"></a>

### 03　配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？

在 Windows 上配置 SSH 本地端口转发，例子中的转发规则为 -L 1455:127.0.0.1:1455。

第一个 1455 是 Windows SSH 客户端监听的端口。127.0.0.1 是从 Azure 服务器视角访问的目标地址，第二个 1455 是 Azure 上 Codex 监听的端口。两台计算机上分别有一个进程监听 1455 端口，二者处于不同的主机中，因此不存在端口冲突。

再看第 29 页的时序图。此时 SSH 加密连接已经建立，Shell 会话通道也已建立，但仅完成了端口转发规则的配置，尚未创建承载回调数据的转发逻辑通道。

浏览器发起回调请求，Windows SSH 客户端接收新的 TCP 连接，这时才申请创建 direct-tcpip 逻辑通道，由 Azure SSH 服务器连接目标服务。每当被转发的监听端口接受一条新的 TCP 连接时，SSH 都会为其申请一个新的转发逻辑通道。因此，一条端口转发规则可以对应多个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 29–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>何时创建转发通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-three-legs"></a>

### 04　浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？

整个端口转发过程涉及三条独立的 TCP 连接。

第一条，Windows 浏览器与 Windows SSH 客户端之间的连接，目标端口为 1455，承载 HTTP 数据。

第二条，Windows SSH 客户端与 Azure SSH 服务器之间已经建立的连接，目标端口为 22，承载 SSH 加密数据。

第三条，Azure SSH 服务器与 Codex 之间的连接，目标端口为 1455，承载 HTTP 数据。

其中，只有第二条 TCP 连接需要经过公网，另外两条 TCP 连接均发生在各自的主机内部。

这也解释了为什么 SSH 端口转发只需要封装应用层数据。原始 TCP 连接在 SSH 客户端处终止，SSH 服务器会向目标服务重新建立一条独立的 TCP 连接。回调请求经过 SSH 封装、加密和传输，另一端解密并解封装，根据通道编号分发，Codex 收到的仍是原始 HTTP 回调请求。HTTP 响应按相反的方向返回。

Codex 收到授权码后，再向认证服务器发起令牌交换请求，完成后续登录流程。

[PDF · 由 SSH 引发的思考 · 第 25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>三条 TCP 连接</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-payload" title="隧道 · SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？">SSH 与 VPN 的数据封装</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

<a name="zh-forward-choices"></a>

### 05　一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？

由于 Shell 会话和端口转发分别使用独立的逻辑通道，因此 SSH 可以在不启动远程 Shell 的情况下提供端口转发服务。通过 -N 参数即可实现。

同时，得益于 SSH 的多路复用机制，还可以在一条 SSH 连接中配置多条端口转发规则。第 32 页最后一个例子中，-L 指定了两条本地端口转发规则，端口分别为 1455、5000，-R 指定了一条远程端口转发规则，端口为 10808。

这两种端口转发方式均需要预先指定目标地址和端口。再看动态端口转发（-D），SSH 客户端在 Windows 本地监听 1080 端口，并充当 SOCKS 代理服务器，浏览器等应用程序可以在建立连接时动态指定访问目标。

[PDF · 由 SSH 引发的思考 · 第 31–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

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

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Remote access　·　[简中](#zh)

## SSH multiplexing

The default shell uses just one SSH channel. If HTTP and MySQL share the connection with it, how does each application receive the right data?

<details>
<summary>Contents · 6 questions</summary>

- [Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?](#en-ssh-channels)
- [Once SSH authentication completes, who starts the Linux shell and returns the prompt?](#en-session-shell)
- [Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?](#en-forward-channels)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [Can one SSH connection handle multiple forwards without an interactive shell?](#en-forward-choices)
- [The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?](#en-reverse-listener)

</details>

<a name="en-ssh-channels"></a>

### 01　Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?

Page 27 draws a TCP connection to port 22, an encrypted SSH connection above it and separate logical channels inside. In this diagram, channel 0 carries the shell, 1 carries HTTP and 2 carries MySQL.

The sender includes a channel number. The receiver decrypts the message and dispatches its bytes by that number. The diagram sends a shell command, an HTTP request and a MySQL request in that order. The HTTP reply comes back first, followed by the shell output and then the MySQL reply. Each is dispatched to its own channel. Each channel has its own flow control and lifetime. The numbers belong to this example.

[PDF · Reflections on SSH · pp. 26–27, 32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>Reading path　<strong>SSH multiplexing</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-session-shell"></a>

### 02　Once SSH authentication completes, who starts the Linux shell and returns the prompt?

The SSH client in the example opens an interactive session by default after the key exchange, host authentication and user authentication. On page 26 the client opens a session channel, requests a pseudo-terminal (PTY) and asks for the default shell. The server associates the terminal with a process and sends back the prompt.

The last field in the example /etc/passwd record is /bin/bash. That Bash process on the Linux host interprets the commands. Input and output use the session channel, leaving other channels available for forwarding.

[PDF · Reflections on SSH · pp. 25–27 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=26)

> <sub>Reading path　<strong>The shell session channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/ssh-channels" title="SSH multiplexing · Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?">SSH multiplexing</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-forward-channels"></a>

### 03　Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?

In the example, -L 1455:127.0.0.1:1455 specifies a listener on Windows and a destination reached from Azure. The SSH client listens on port 1455 on Windows and Codex listens on 1455 on Azure. The listeners are on different hosts, so the port numbers do not conflict. By the end of page 29 the SSH connection, shell session and forwarding rule are already in place.

Page 30 shows when the forwarding channel appears. The browser connects to 1455 on Windows, the SSH client requests a direct-tcpip channel, and the SSH server on Azure connects to Codex. One listening port can accept many TCP connections, each with its own forwarding channel.

[PDF · Reflections on SSH · pp. 29–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Opening a channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-three-legs"></a>

### 04　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

<a name="en-forward-choices"></a>

### 05　Can one SSH connection handle multiple forwards without an interactive shell?

The example on page 32 keeps two local rules (-L, ports 1455 and 5000) and one remote rule (-R, port 10808) on the same SSH connection. Incoming connections get separate logical channels. SSH processes handle the listeners and forwarding. An interactive shell has its own session channel, so forwarding can run without starting a remote shell by using -N.

The comparison table distinguishes three cases. For local forwarding the client listens and the server connects to a fixed target. For remote forwarding the server listens and the client connects to a fixed target. With dynamic forwarding (-D) the client listens on port 1080 in this example and a SOCKS-aware application supplies the destination in its request.

[PDF · Reflections on SSH · pp. 31–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

#### Further reading

<a name="en-reverse-listener"></a>

### 06　The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?

In the local-forward example, Windows listens and Azure connects to the destination. Page 31 reverses the requirement. A proxy runs on Windows port 10808 and its consumer runs in Azure. Windows still initiates SSH, then asks the server to listen on port 10808 in Azure.

When the Azure app connects, the server requests a forwarded-tcpip channel. The Windows client connects to the local proxy. Requests and replies travel over the existing SSH connection. The reversal concerns who listens and who connects to the destination. Windows can provide this local service to the application on Azure over the SSH connection it initiated, even without a public IP address of its own.

[PDF · Reflections on SSH · pp. 28–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>Reading path　<strong>Remote port forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>
