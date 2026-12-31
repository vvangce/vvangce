<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## SSH 反向端口转发

远程端口转发和本地端口转发的原理相同，变化的是监听端口的位置和主动建立目标 TCP 连接的一方。笔记分别以代理服务和家庭主机上的 Flask 为例。

<details>
<summary>问题目录 · 共 6 问</summary>

- [Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？](#zh-reverse-listener)
- [家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？](#zh-home-reverse)
- [GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？](#zh-git-ssh-service)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？](#zh-forward-choices)
- [如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？](#zh-carrier-boundary)

</details>

<a name="zh-reverse-listener"></a>

### 01　Windows 上的代理服务监听 10808 端口，Azure 上的应用程序如何通过 SSH 使用该服务？

Windows 本地运行着一个监听 10808 端口的代理服务，希望 Azure 服务器能够使用该代理。这个例子用到的是远程端口转发。

远程端口转发与本地端口转发的原理相同，只是监听端口的位置以及主动建立目标 TCP 连接的一方发生了变化。

仍然由 Windows SSH 客户端主动与 Azure 建立 SSH 连接，随后请求 Azure SSH 服务器监听 10808 端口。Azure 上的应用程序连接该端口后，SSH 服务器申请创建 forwarded-tcpip 逻辑通道，由 Windows SSH 客户端连接本地代理服务。

即使 Windows 没有独立的公网 IP，Azure 仍然能够利用 Windows 主动建立的 SSH 连接访问其本地服务。

[PDF · 由 SSH 引发的思考 · 第 28–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>思考链　<strong>远程端口转发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-home-reverse"></a>

### 02　家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？

由于 TCP 具有全双工通信特性，内网主机主动建立连接后，外部服务器同样可以通过已有连接向内网主机发送数据。SSH 反向隧道正是利用了这一特性。

假设家庭电脑运行着一个 Flask 服务，远程服务器需要访问该服务，并且家庭电脑具有远程服务器的 SSH 登录及端口转发权限。

家庭电脑主动向远程服务器建立 SSH 连接，并请求远程服务器监听本机的 8080 端口，将该端口接收到的流量转发至家庭电脑的 5000 端口。

此时，远程服务器上的应用程序只需要访问 `http://127.0.0.1:8080`，即可间接访问家庭电脑上的 `http://127.0.0.1:5000`。虽然两个地址均为 127.0.0.1，但它们分别属于两台不同的主机。

从远程服务器上的应用程序视角来看，它访问的是本地端口，而实际提供服务的程序却运行在另一台内网主机上。回到 GitHub Webhook 的场景，还需要考虑 GitHub 是否允许相应的端口转发操作。

[PDF · 由 SSH 引发的思考 · 第 45–48 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>思考链　<strong>SSH 反向隧道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/git-ssh-service" title="SSH 反向端口转发 · GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？">SSH 反向隧道的局限性</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-git-ssh-service"></a>

### 03　GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？

建立 SSH 反向隧道，除了内网主机能够主动连接远程 SSH 服务器，还要求远程 SSH 服务器允许相应的端口转发操作。

GitHub 允许用户通过 SSH 进行 Git 仓库操作，但并未向普通用户提供通用的 SSH 反向端口转发服务。仅仅能够通过 SSH 推送代码，还无法让 GitHub 在指定端口上监听并转发请求。

既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？由此引入一个双方均可主动访问的第三方公网节点，负责接收连接并转发数据。第 48–49 页以 Azure 服务器作为中继节点。

[PDF · 由 SSH 引发的思考 · 第 47–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>思考链　<strong>SSH 反向隧道的局限性</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-webhook"></a>

### 04　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-forward-choices"></a>

### 05　一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？

由于 Shell 会话和端口转发分别使用独立的逻辑通道，因此 SSH 可以在不启动远程 Shell 的情况下提供端口转发服务。通过 -N 参数即可实现。

同时，得益于 SSH 的多路复用机制，还可以在一条 SSH 连接中配置多条端口转发规则。第 32 页最后一个例子中，-L 指定了两条本地端口转发规则，端口分别为 1455、5000，-R 指定了一条远程端口转发规则，端口为 10808。

这两种端口转发方式均需要预先指定目标地址和端口。再看动态端口转发（-D），SSH 客户端在 Windows 本地监听 1080 端口，并充当 SOCKS 代理服务器，浏览器等应用程序可以在建立连接时动态指定访问目标。

[PDF · 由 SSH 引发的思考 · 第 31–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

#### 延伸阅读

<a name="zh-carrier-boundary"></a>

### 06　如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？

如果家庭网络处于运营商级 NAT（CGNAT）之后，仅配置家庭路由器的端口映射通常无法实现公网访问，因为运营商侧还存在一层用户无法直接控制的 NAT。

以前面 8080 映射到 5000 的例子来说，家庭路由器上的 DNAT 规则明确的是，外部发起的连接到达该路由器后，应该被转发至哪台内网主机的哪个端口。外部发起的连接若未到达家庭路由器，这条规则便无法起作用。

那么，如果家庭路由器没有公网 IP 地址，或者用户无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？接下来讨论的就是 SSH 反向隧道和公网服务器中继。

[PDF · 由 SSH 引发的思考 · 第 46–49、56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>运营商级 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## Reverse SSH port forwarding

Local and remote forwarding change which side listens and which connects to the destination. The notes use a Windows proxy and a Flask server at home as examples.

<details>
<summary>Contents · 6 questions</summary>

- [The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?](#en-reverse-listener)
- [Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?](#en-home-reverse)
- [If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?](#en-git-ssh-service)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [Can one SSH connection handle multiple forwards without an interactive shell?](#en-forward-choices)
- [The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?](#en-carrier-boundary)

</details>

<a name="en-reverse-listener"></a>

### 01　The proxy on Windows listens on port 10808. How can an application on Azure use it through SSH?

In the local-forward example, Windows listens and Azure connects to the destination. Page 31 reverses the requirement. A proxy runs on Windows port 10808 and its consumer runs in Azure. Windows still initiates SSH, then asks the server to listen on port 10808 in Azure.

When the Azure app connects, the server requests a forwarded-tcpip channel. The Windows client connects to the local proxy. Requests and replies travel over the existing SSH connection. The reversal concerns who listens and who connects to the destination. Windows can provide this local service to the application on Azure over the SSH connection it initiated, even without a public IP address of its own.

[PDF · Reflections on SSH · pp. 28–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=31)

> <sub>Reading path　<strong>Remote port forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-home-reverse"></a>

### 02　Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?

A TCP connection is full duplex, allowing the remote server to send data over a connection the home computer opened. The home computer connects to an SSH server that permits forwarding, and the home gateway retains state for that outbound connection. The remote SSH service listens on its own port 8080.

When a program on the remote host visits localhost:8080, its request travels over the existing SSH connection. The client at home connects to its own localhost:5000 and carries the Flask response back. Each localhost belongs to a different machine.

Page 47 explains access by an application running on the remote host. In the GitHub Webhook example, the next question is whether the GitHub SSH service allows that kind of forwarding.

[PDF · Reflections on SSH · pp. 45–48 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>Reading path　<strong>Reverse forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/git-ssh-service" title="Reverse SSH port forwarding · If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?">GitHub forwarding limits</a> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-git-ssh-service"></a>

### 03　If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?

The example on page 47 assumes the home computer can log in to the remote SSH server and has permission to forward ports. Page 48 explains the limitation. GitHub supports Git operations over SSH, but it does not provide general SSH reverse port forwarding to ordinary users.

Could both sides initiate a connection instead? The example introduces an Azure server with a public IP address. The home computer connects to it over SSH, and GitHub sends the Webhook request to the public address on that server.

[PDF · Reflections on SSH · pp. 47–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>Reading path　<strong>GitHub forwarding limits</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-webhook"></a>

### 04　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-forward-choices"></a>

### 05　Can one SSH connection handle multiple forwards without an interactive shell?

The example on page 32 keeps two local rules (-L, ports 1455 and 5000) and one remote rule (-R, port 10808) on the same SSH connection. Incoming connections get separate logical channels. SSH processes handle the listeners and forwarding. An interactive shell has its own session channel, so forwarding can run without starting a remote shell by using -N.

The comparison table distinguishes three cases. For local forwarding the client listens and the server connects to a fixed target. For remote forwarding the server listens and the client connects to a fixed target. With dynamic forwarding (-D) the client listens on port 1080 in this example and a SOCKS-aware application supplies the destination in its request.

[PDF · Reflections on SSH · pp. 31–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

---

#### Further reading

<a name="en-carrier-boundary"></a>

### 06　The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?

Follow a new connection from outside in. The public address belongs to a NAT device managed by the carrier. That device must first deliver the connection to the home router before the local 8080-to-5000 rule can apply. The home rule covers only the second leg.

Page 46 explains why a home mapping alone is usually insufficient behind carrier-grade NAT. Page 56 compares the requirements of alternatives. A reverse tunnel relies on a connection initiated from home and forwarding permission at the far end. A general relay lets each peer initiate its own connection to a public service.

[PDF · Reflections on SSH · pp. 46–49, 56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Carrier-grade NAT</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>
