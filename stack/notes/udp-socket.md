<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　网络编程　·　[EN](#en)

## UDP Socket

UDP Socket 提供无连接的数据报通信。以 NAT 打洞为例，两台内网主机各自向对方发包后，路由器会维持怎样的映射与过滤状态？

<a name="zh-ip-port"></a>

### 01　IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？

以 Codex 的本地 HTTP 回调为例，回调地址中有 127.0.0.1:1455。127.0.0.1 是回环地址，表示访问本机。那本机有这么多进程，请求具体交给哪个进程？

在 TCP/IP 协议栈中，网络层通过 IP 寻址与路由实现主机到主机的通信。传输层在此基础上，通过端口号等信息区分不同的通信端点，实现进程到进程的通信。这里的 1455 就是本地 HTTP 服务监听的端口号。

TCP Socket 提供可靠的字节流通信，UDP Socket 提供无连接的数据报通信。两种方式都要用到端口号。那么，使用端口和监听端口又有什么区别？

[PDF · 由 SSH 引发的思考 · 第 33–34、37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>主机到主机，进程到进程</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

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

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Sockets　·　[简中](#zh)

## UDP Socket

The IPC table introduces UDP datagrams. Later diagrams distinguish a packet being sent, reaching its peer and creating gateway state.

<a name="en-ip-port"></a>

### 01　If a loopback address already identifies this host, why do TCP and UDP need ports?

After login, the browser must deliver a result to the local program awaiting authorization. The callback URL on page 37 contains 127.0.0.1:1455. The address 127.0.0.1 keeps the exchange on this computer, but it cannot identify which program should receive the result.

The number after the colon is the port, 1455. Page 33 explains the two layers. IP handles host addressing and routing. The transport layer distinguishes endpoints using ports. This lets data reaching the host be delivered to the appropriate process.

TCP provides a reliable byte stream and UDP delivers connectionless datagrams. Both use ports even for local traffic. On page 34 even the browser initiating a connection has a local port of its own. Does that mean it is listening for incoming connections?

[PDF · Reflections on SSH · pp. 33–34, 37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>From hosts to processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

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
