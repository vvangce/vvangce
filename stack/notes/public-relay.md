<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## 公网中继

既然 NAT 通常允许内网主机主动访问外部服务器，并通过维持 SNAT 状态实现后续的双向通信，那么能否让通信双方均作为连接的主动发起方？

<details>
<summary>问题目录 · 共 6 问</summary>

- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？](#zh-relay-two-clients)
- [能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？](#zh-relay-or-peer)
- [NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？](#zh-path-roles)
- [如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？](#zh-carrier-boundary)
- [加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？](#zh-overlay-routes)

</details>

<a name="zh-relay-webhook"></a>

### 01　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-relay-two-clients"></a>

### 02　手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？

以手机远程控制电脑为例。手机和电脑分别主动连接公网中继服务器。手机通过移动网络，电脑通过家庭网络。由于双方均为连接的主动发起方，各自的 NAT 设备均可以维持相应的 SNAT 状态。

手机发送远程操作指令，公网中继服务器通过已有连接将指令转发给电脑。电脑执行本地任务，返回执行结果，再由公网中继服务器转发给手机。

这里双方可以直接通过应用程序主动建立并维持 TCP 长连接，由公网服务器负责转发，无须额外建立 SSH 隧道。与前面的 GitHub Webhook 例子一样，公网服务器需要持续参与业务数据的转发。

第 55 页的相关技术表中也列出了 TURN，用于在无法直接通信时提供中继服务。

[PDF · 由 SSH 引发的思考 · 第 48–50、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>思考链　<strong>双方主动连接公网服务器</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-p2p/relay-or-peer" title="P2P · 能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？">由公网中继到 P2P 直连</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

<a name="zh-relay-or-peer"></a>

### 03　能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？

采用公网服务器中继时，双方分别主动连接公网服务器，后续业务数据仍需要经过中继服务器转发，因此会产生额外的带宽消耗和转发延迟。

采用 NAT 打洞时，公网协调服务器主要负责前期协调，获取并交换双方经过 NAT 转换后的公网 IP 地址及端口。随后双方尝试主动向对方发包。

如果打洞成功，两台内网主机就可以实现 P2P 直接通信。此时，业务数据无须经过公网协调服务器。

[PDF · 由 SSH 引发的思考 · 第 50–53、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=53)

> <sub>思考链　<strong>由公网中继到 P2P 直连</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

<a name="zh-path-roles"></a>

### 04　NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？

第 55 页把 UDP Hole Punching、TCP Hole Punching 和 STUN、TURN、ICE 列在了同一张表中。前两者分别是基于 UDP 和 TCP 实现 NAT 打洞。

STUN 用于发现 NAT 转换后的外部地址及端口。TURN 在无法直接通信时提供中继服务。ICE 则负责收集、测试并选择可用的通信路径。

NAT 打洞并不保证一定成功，其成功与否取决于双方 NAT 的映射行为、过滤策略、防火墙及网络环境。例如，对称型 NAT 往往会增加打洞难度，TCP 打洞还需要考虑握手状态。

这也是为什么许多 P2P 软件会同时提供中继通信作为备用方案。

[PDF · 由 SSH 引发的思考 · 第 51、53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

---

#### 延伸阅读

<a name="zh-carrier-boundary"></a>

### 05　如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？

如果家庭网络处于运营商级 NAT（CGNAT）之后，仅配置家庭路由器的端口映射通常无法实现公网访问，因为运营商侧还存在一层用户无法直接控制的 NAT。

以前面 8080 映射到 5000 的例子来说，家庭路由器上的 DNAT 规则明确的是，外部发起的连接到达该路由器后，应该被转发至哪台内网主机的哪个端口。外部发起的连接若未到达家庭路由器，这条规则便无法起作用。

那么，如果家庭路由器没有公网 IP 地址，或者用户无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？接下来讨论的就是 SSH 反向隧道和公网服务器中继。

[PDF · 由 SSH 引发的思考 · 第 46–49、56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>运营商级 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-overlay-routes"></a>

### 06　加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？

两种方式都有可能。第 56 页的流程图中，两台设备先通过协调服务器交换连接信息，再尝试 NAT 打洞。打洞成功则建立 P2P 直接连接，否则通过公网中继服务器通信。

这两条路径最后都指向「通过虚拟 IP 实现通信」。虚拟组网可以综合利用 NAT 打洞、加密隧道及公网中继等技术实现跨网络通信。其核心思想是将底层复杂的跨网通信过程进行封装，向上层应用提供统一的逻辑网络环境。笔记中列举了 Tailscale 和 ZeroTier。

同页还专门比较了对运营商级 NAT 的支持。只在家庭路由器上做端口映射通常无法解决这个问题。NAT 打洞要看 NAT 的具体行为，虚拟组网则还可以通过公网中继实现通信。

[PDF · 由 SSH 引发的思考 · 第 53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## Public relay

A home PC needs a GitHub callback, and a phone needs to reach a computer. Both examples show how a public server joins two connections that were initiated independently.

<details>
<summary>Contents · 6 questions</summary>

- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?](#en-relay-two-clients)
- [Can a public server just exchange the addresses and let the two hosts communicate directly?](#en-relay-or-peer)
- [STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?](#en-path-roles)
- [The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?](#en-carrier-boundary)
- [Do two hosts on a virtual network communicate directly over P2P or through a public relay?](#en-overlay-routes)

</details>

<a name="en-relay-webhook"></a>

### 01　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-relay-two-clients"></a>

### 02　How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?

The remote-control diagram on pages 49–50 shows the phone and PC connecting out via different networks. Each NAT keeps its own state. The relay receives a command from the phone, forwards it over the PC’s existing connection and carries the result back to the phone.

An application can maintain these two full-duplex TCP connections itself. No extra SSH tunnel is required in this example. The relay continues to carry the application traffic. Page 55 lists TURN as one relay option when a direct path fails. The earlier diagram illustrates the general idea.

[PDF · Reflections on SSH · pp. 48–50, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>Reading path　<strong>Both ends contact the relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-p2p/relay-or-peer" title="P2P · Can a public server just exchange the addresses and let the two hosts communicate directly?">Relay vs. direct</a> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>

<a name="en-relay-or-peer"></a>

### 03　Can a public server just exchange the addresses and let the two hosts communicate directly?

Follow the application traffic on page 53. With a relay, each peer connects to the public server and the server keeps forwarding messages and replies. That consumes extra bandwidth and adds forwarding delay.

In the direct example, the public server helps the peers exchange their external addresses and ports. The peers then try sending to one another. If that succeeds, their traffic crosses the two NAT devices without passing through the coordination server.

[PDF · Reflections on SSH · pp. 50–53, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=53)

> <sub>Reading path　<strong>Relay vs. direct</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>

<a name="en-path-roles"></a>

### 04　STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?

The table on page 55 lists UDP and TCP hole punching alongside STUN, TURN and ICE. STUN discovers the external address and port after translation. TURN provides a relay when a direct path is unavailable. ICE gathers, tests and selects a usable path.

Success depends on the mapping and filtering behavior of both NAT devices, firewalls and network conditions. Page 53 notes that symmetric NAT can make this harder and that TCP hole punching must also take handshake state into account. Many P2P applications therefore provide a relay as a fallback.

[PDF · Reflections on SSH · pp. 51, 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

---

#### Further reading

<a name="en-carrier-boundary"></a>

### 05　The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?

Follow a new connection from outside in. The public address belongs to a NAT device managed by the carrier. That device must first deliver the connection to the home router before the local 8080-to-5000 rule can apply. The home rule covers only the second leg.

Page 46 explains why a home mapping alone is usually insufficient behind carrier-grade NAT. Page 56 compares the requirements of alternatives. A reverse tunnel relies on a connection initiated from home and forwarding permission at the far end. A general relay lets each peer initiate its own connection to a public service.

[PDF · Reflections on SSH · pp. 46–49, 56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Carrier-grade NAT</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-overlay-routes"></a>

### 06　Do two hosts on a virtual network communicate directly over P2P or through a public relay?

Page 56 has two devices exchange information through a coordinator and try NAT traversal. A successful attempt leads to a P2P path. Otherwise a public server relays the traffic. Both branches converge on communication through the virtual IP.

The virtual network gives applications one logical network over either path. The notes mention Tailscale and ZeroTier as examples.

The comparison on page 56 also covers carrier-grade NAT. A port mapping on the home router alone is usually insufficient. Hole punching depends on NAT behavior, while an overlay can also use a public relay.

[PDF · Reflections on SSH · pp. 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)
