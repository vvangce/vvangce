<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## P2P

公网服务器中继需要持续参与业务数据的转发。那么，能否仅借助公网服务器完成初始协调，随后让两台内网主机直接通信？

<details>
<summary>问题目录 · 共 7 问</summary>

- [能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？](#zh-relay-or-peer)
- [主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？](#zh-public-endpoint)
- [可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？](#zh-first-datagram)
- [我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？](#zh-inbound-state)
- [NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？](#zh-path-roles)
- [加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？](#zh-overlay-routes)
- [手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？](#zh-relay-two-clients)

</details>

<a name="zh-relay-or-peer"></a>

### 01　能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？

采用公网服务器中继时，双方分别主动连接公网服务器，后续业务数据仍需要经过中继服务器转发，因此会产生额外的带宽消耗和转发延迟。

采用 NAT 打洞时，公网协调服务器主要负责前期协调，获取并交换双方经过 NAT 转换后的公网 IP 地址及端口。随后双方尝试主动向对方发包。

如果打洞成功，两台内网主机就可以实现 P2P 直接通信。此时，业务数据无须经过公网协调服务器。

[PDF · 由 SSH 引发的思考 · 第 50–53、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=53)

> <sub>思考链　<strong>由公网中继到 P2P 直连</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

<a name="zh-public-endpoint"></a>

### 02　主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？

第 51 页假设两台内网主机分别主动与公网协调服务器建立联系，各自的 NAT 设备产生相应的地址和端口映射。

主机 A 的内网地址为 192.168.1.10:5000，公网协调服务器观察到的地址为 203.0.113.10:32001。主机 B 的内网地址为 192.168.2.20:6000，对应的外部地址为 198.51.100.20:45002。

公网协调服务器可以获取双方经过 NAT 转换后的外部 IP 地址及端口，并将相关信息告知对方。第 51 页的时序图中，服务器将 B 的外部地址及端口告知 A，将 A 的外部地址及端口告知 B。

第 55 页列出的 STUN 就用于发现 NAT 转换后的外部地址及端口。双方能否直接通信，还取决于 NAT 的映射行为和过滤策略。

[PDF · 由 SSH 引发的思考 · 第 50–52、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>思考链　<strong>获取外部映射信息</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/first-datagram" title="NAT 打洞 · 可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？">没配置 DNAT，怎么进来？</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

<a name="zh-first-datagram"></a>

### 03　可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？

A 主动向 B 发包时，B 的路由器没有对应的 NAT 映射，数据包就会被丢弃。那么，如果 B 也主动向 A 发包呢？

先看第 52 页的图。双方借助公网服务器交换地址。这一页用的是另一组示例，主机 A 为 192.168.1.2:5000，主机 B 为 192.168.2.2:6000，映射后的公网端口分别为 30001 和 40001。以 UDP 打洞为例，假设 NAT 能复用上述公网端口，并采用地址和端口相关的过滤策略。

A 主动向 B 发包。此时 B 尚未向 A 发包，数据包被 B 的路由器丢弃。但 A 自己的路由器依然已经建立了 NAT 状态，因为 A 的路由器根本不需要知道 B 是否成功接收了这个数据包。

当 B 再主动向 A 发包时，A 的路由器就可以将其视为符合已有状态的入站流量，允许通过。同理，B 的路由器也建立了相应状态。A 再次向 B 发包时，B 已向 A 发过包，允许通过。

这就是图中双方尝试直接通信的过程。能否打洞成功还取决于 NAT 的映射行为、过滤策略、防火墙及网络环境。

[PDF · 由 SSH 引发的思考 · 第 51–55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>思考链　<strong>没配置 DNAT，怎么进来？</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

<a name="zh-inbound-state"></a>

### 04　我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？

对，双方分别利用各自主动发包所建立的 SNAT 映射及回包放行状态，实现双向通信。

为什么没有配置 DNAT 也能进来？因为 SNAT 建立的动态映射本身就支持反向地址转换。静态 DNAT 是人工配置入站端口映射，SNAT 动态映射则是内网主动发包时建立映射，支持符合条件的反向流量。

A 向 B 发包，给自己的路由器建立回包放行状态。B 向 A 发包，给自己的路由器建立回包放行状态。即使最初的数据包被丢弃，也不影响各自出站状态的建立。

对于 UDP 而言，路由器通常只关心数据包是否符合已有的映射和过滤条件，并不知道它在应用层究竟是不是一个真正的回包。

从应用层看，双方都在主动发包。从 NAT 的角度看，双方收到的却都可以是符合放行条件的「回包」。这就是所谓的「打洞」。

[PDF · 由 SSH 引发的思考 · 第 45–46、52–54 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>思考链　<strong>利用各自的 SNAT 回包状态</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ice/path-roles" title="ICE · NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？">STUN、TURN 与 ICE</a></sub>

<a name="zh-path-roles"></a>

### 05　NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？

第 55 页把 UDP Hole Punching、TCP Hole Punching 和 STUN、TURN、ICE 列在了同一张表中。前两者分别是基于 UDP 和 TCP 实现 NAT 打洞。

STUN 用于发现 NAT 转换后的外部地址及端口。TURN 在无法直接通信时提供中继服务。ICE 则负责收集、测试并选择可用的通信路径。

NAT 打洞并不保证一定成功，其成功与否取决于双方 NAT 的映射行为、过滤策略、防火墙及网络环境。例如，对称型 NAT 往往会增加打洞难度，TCP 打洞还需要考虑握手状态。

这也是为什么许多 P2P 软件会同时提供中继通信作为备用方案。

[PDF · 由 SSH 引发的思考 · 第 51、53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

<a name="zh-overlay-routes"></a>

### 06　加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？

两种方式都有可能。第 56 页的流程图中，两台设备先通过协调服务器交换连接信息，再尝试 NAT 打洞。打洞成功则建立 P2P 直接连接，否则通过公网中继服务器通信。

这两条路径最后都指向「通过虚拟 IP 实现通信」。虚拟组网可以综合利用 NAT 打洞、加密隧道及公网中继等技术实现跨网络通信。其核心思想是将底层复杂的跨网通信过程进行封装，向上层应用提供统一的逻辑网络环境。笔记中列举了 Tailscale 和 ZeroTier。

同页还专门比较了对运营商级 NAT 的支持。只在家庭路由器上做端口映射通常无法解决这个问题。NAT 打洞要看 NAT 的具体行为，虚拟组网则还可以通过公网中继实现通信。

[PDF · 由 SSH 引发的思考 · 第 53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)

---

#### 延伸阅读

<a name="zh-relay-two-clients"></a>

### 07　手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？

以手机远程控制电脑为例。手机和电脑分别主动连接公网中继服务器。手机通过移动网络，电脑通过家庭网络。由于双方均为连接的主动发起方，各自的 NAT 设备均可以维持相应的 SNAT 状态。

手机发送远程操作指令，公网中继服务器通过已有连接将指令转发给电脑。电脑执行本地任务，返回执行结果，再由公网中继服务器转发给手机。

这里双方可以直接通过应用程序主动建立并维持 TCP 长连接，由公网服务器负责转发，无须额外建立 SSH 隧道。与前面的 GitHub Webhook 例子一样，公网服务器需要持续参与业务数据的转发。

第 55 页的相关技术表中也列出了 TURN，用于在无法直接通信时提供中继服务。

[PDF · 由 SSH 引发的思考 · 第 48–50、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>思考链　<strong>双方主动连接公网服务器</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-p2p/relay-or-peer" title="P2P · 能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？">由公网中继到 P2P 直连</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## P2P

A public relay forwards data throughout the exchange. Could the server coordinate only the initial contact, leaving the two hosts to communicate directly?

<details>
<summary>Contents · 7 questions</summary>

- [Can a public server just exchange the addresses and let the two hosts communicate directly?](#en-relay-or-peer)
- [The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?](#en-public-endpoint)
- [B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?](#en-first-datagram)
- [Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?](#en-inbound-state)
- [STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?](#en-path-roles)
- [Do two hosts on a virtual network communicate directly over P2P or through a public relay?](#en-overlay-routes)
- [How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?](#en-relay-two-clients)

</details>

<a name="en-relay-or-peer"></a>

### 01　Can a public server just exchange the addresses and let the two hosts communicate directly?

Follow the application traffic on page 53. With a relay, each peer connects to the public server and the server keeps forwarding messages and replies. That consumes extra bandwidth and adds forwarding delay.

In the direct example, the public server helps the peers exchange their external addresses and ports. The peers then try sending to one another. If that succeeds, their traffic crosses the two NAT devices without passing through the coordination server.

[PDF · Reflections on SSH · pp. 50–53, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=53)

> <sub>Reading path　<strong>Relay vs. direct</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>

<a name="en-public-endpoint"></a>

### 02　The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?

Page 51 records two viewpoints. A uses 192.168.1.10:5000 locally. The coordinator sees 203.0.113.10:32001. B uses 192.168.2.20:6000, which appears to the coordinator as 198.51.100.20:45002. NAT can change both parts of the endpoint.

The coordinator shares the observed endpoints with the peers. Page 55 assigns this external address discovery role to STUN. Whether the two hosts can communicate directly still depends on how their NAT devices handle mapping and filtering.

[PDF · Reflections on SSH · pp. 50–52, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>Reading path　<strong>Discovering an endpoint</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/first-datagram" title="NAT hole punching · B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?">How does a packet get in?</a> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>

<a name="en-first-datagram"></a>

### 03　B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?

Page 52 switches to a different pair of example ports, 30001 for A (192.168.1.2:5000) and 40001 for B (192.168.2.2:6000). It assumes that the observed public ports can be reused and that filtering depends on the peer address and port. When A sends first, B’s gateway may lack matching state and discard the datagram. A’s gateway has nevertheless recorded the outbound send. No receipt from B is required for that state to exist.

When B sends to A, A’s gateway may accept the datagram as matching return traffic. B’s outbound send also creates state on its side, so a later datagram from A may get through.

The diagram illustrates how state develops at each gateway. Different mapping or filtering policies may lead to a different result. Page 55 also notes the roles of firewall policy and network conditions.

[PDF · Reflections on SSH · pp. 51–55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>Reading path　<strong>How does a packet get in?</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>

<a name="en-inbound-state"></a>

### 04　Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?

Page 53 compares static DNAT, dynamic SNAT state and hole punching. A static rule defines the internal destination in advance. An outbound packet can create a temporary mapping that translates matching incoming traffic back to its origin.

Page 54 switches to the application’s viewpoint. Both applications may initiate messages. The UDP gateway checks the existing mapping and filtering conditions. Those conditions say nothing about which application message is an answer. Suitable state on each side can allow traffic both ways.

[PDF · Reflections on SSH · pp. 45–46, 52–54 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>Reading path　<strong>SNAT return traffic</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ice/path-roles" title="ICE · STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?">STUN, TURN and ICE</a></sub>

<a name="en-path-roles"></a>

### 05　STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?

The table on page 55 lists UDP and TCP hole punching alongside STUN, TURN and ICE. STUN discovers the external address and port after translation. TURN provides a relay when a direct path is unavailable. ICE gathers, tests and selects a usable path.

Success depends on the mapping and filtering behavior of both NAT devices, firewalls and network conditions. Page 53 notes that symmetric NAT can make this harder and that TCP hole punching must also take handshake state into account. Many P2P applications therefore provide a relay as a fallback.

[PDF · Reflections on SSH · pp. 51, 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

<a name="en-overlay-routes"></a>

### 06　Do two hosts on a virtual network communicate directly over P2P or through a public relay?

Page 56 has two devices exchange information through a coordinator and try NAT traversal. A successful attempt leads to a P2P path. Otherwise a public server relays the traffic. Both branches converge on communication through the virtual IP.

The virtual network gives applications one logical network over either path. The notes mention Tailscale and ZeroTier as examples.

The comparison on page 56 also covers carrier-grade NAT. A port mapping on the home router alone is usually insufficient. Hole punching depends on NAT behavior, while an overlay can also use a public relay.

[PDF · Reflections on SSH · pp. 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)

---

#### Further reading

<a name="en-relay-two-clients"></a>

### 07　How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?

The remote-control diagram on pages 49–50 shows the phone and PC connecting out via different networks. Each NAT keeps its own state. The relay receives a command from the phone, forwards it over the PC’s existing connection and carries the result back to the phone.

An application can maintain these two full-duplex TCP connections itself. No extra SSH tunnel is required in this example. The relay continues to carry the application traffic. Page 55 lists TURN as one relay option when a direct path fails. The earlier diagram illustrates the general idea.

[PDF · Reflections on SSH · pp. 48–50, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>Reading path　<strong>Both ends contact the relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-p2p/relay-or-peer" title="P2P · Can a public server just exchange the addresses and let the two hosts communicate directly?">Relay vs. direct</a> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>
