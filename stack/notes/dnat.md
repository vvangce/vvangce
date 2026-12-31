<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　地址转换　·　[EN](#en)

## DNAT

外部主机主动发起连接，路由器如何确定请求应该转发到哪台内网主机的哪个端口？笔记分别以家庭主机的 Flask 服务和企业内网 HTTP 服务器为例。

<details>
<summary>问题目录 · 共 7 问</summary>

- [如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？](#zh-home-map)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？](#zh-carrier-boundary)
- [内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？](#zh-public-http)
- [我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？](#zh-inbound-state)
- [当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？](#zh-nat-acl-view)
- [可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？](#zh-first-datagram)

</details>

<a name="zh-home-map"></a>

### 01　如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？

既然外部服务器无法访问内网主机的原因之一是路由器缺少相应的 DNAT 规则，那么最直接的解决方式就是手动配置该规则。

假设家庭电脑上的 Flask 服务监听 5000 端口，家庭路由器的公网地址为 203.0.113.10。在家庭路由器上配置如下端口映射关系。

203.0.113.10:8080 → 192.168.1.100:5000

此时，GitHub 即可通过访问家庭路由器的公网地址，间接访问家庭电脑上的 Flask 服务。GitHub 访问公网 8080 端口，路由器根据 DNAT 规则转换目的地址，将请求转发至内网 5000 端口。Flask 返回响应，路由器进行地址转换并转发响应。

这种方式通常要求家庭路由器具有公网 IPv4 地址，用户具有路由器的配置权限，防火墙允许相应的入站连接。

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>目的端口映射（DNAT）</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-push-home"></a>

### 02　由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？

以家庭电脑与 GitHub 服务器之间的通信为例，假设自动化部署服务运行在家庭电脑上。在典型的家庭 IPv4 NAT 网络环境中，路由器通常默认启用 SNAT，但未配置相应的 DNAT 端口映射规则。

轮询时，家庭电脑主动与 GitHub 建立 TCP 连接。家庭路由器将源 IP 地址转换为路由器的外网 IP 地址，并维持 SNAT 状态，即 NAT 映射及相关连接跟踪状态。GitHub 服务器的回包可以据此正确转发至家庭电脑。

采用 Webhook 时，GitHub 检测到 Push 事件，要主动与家庭电脑建立一条新的 TCP 连接。此时既没有匹配的 SNAT 状态，也没有相应的 DNAT 规则，路由器无法确定应该将这个连接请求转发给哪台内网主机。

如果家庭路由器具有公网 IPv4 地址，可以配置目的端口映射，将发往指定外网 IP 地址及端口的数据包转发至相应的内网 IP 地址及端口，防火墙也需要允许该入站连接。

[PDF · 由 SSH 引发的思考 · 第 41–42、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>思考链　<strong>家庭路由器的 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping/home-map" title="端口映射 · 如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？">目的端口映射（DNAT）</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-carrier-boundary"></a>

### 03　如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？

如果家庭网络处于运营商级 NAT（CGNAT）之后，仅配置家庭路由器的端口映射通常无法实现公网访问，因为运营商侧还存在一层用户无法直接控制的 NAT。

以前面 8080 映射到 5000 的例子来说，家庭路由器上的 DNAT 规则明确的是，外部发起的连接到达该路由器后，应该被转发至哪台内网主机的哪个端口。外部发起的连接若未到达家庭路由器，这条规则便无法起作用。

那么，如果家庭路由器没有公网 IP 地址，或者用户无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？接下来讨论的就是 SSH 反向隧道和公网服务器中继。

[PDF · 由 SSH 引发的思考 · 第 46–49、56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>运营商级 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/home-reverse" title="SSH 反向端口转发 · 家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？">SSH 反向隧道</a></sub>

<a name="zh-public-http"></a>

### 04　内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？

《网络搭建实验 2》中，先在 R1 上配置 ACL，配置 NAT 的出、入接口，引用 ACL 进行源地址转换，完成对企业内网中出网流量的回包。第 13 页中，内网 PC 先 ping 124.126.200.1，再使用域名访问公网 HTTP 服务器。

另一个方向是在 R1 上配置 NAT 端口映射。外网 PC 可实现通过 R1 的 8080 端口对企业内网 HTTP 服务器 80 端口的访问。第 12 页的配置对应第 13 页最后一张图，浏览器中访问的是 100.1.1.1:8080，企业内网 HTTP 服务器为 172.16.1.1:80。

《由 SSH 引发的思考》中也有一张端口映射图。家庭路由器将公网 8080 端口映射到 Flask 服务的 5000 端口。这里的 R1 则将 8080 端口映射到企业内网 HTTP 服务器的 80 端口。

[PDF · 网络搭建实验 2 · 第 4–5、12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

---

#### 延伸阅读

<a name="zh-inbound-state"></a>

### 05　我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？

对，双方分别利用各自主动发包所建立的 SNAT 映射及回包放行状态，实现双向通信。

为什么没有配置 DNAT 也能进来？因为 SNAT 建立的动态映射本身就支持反向地址转换。静态 DNAT 是人工配置入站端口映射，SNAT 动态映射则是内网主动发包时建立映射，支持符合条件的反向流量。

A 向 B 发包，给自己的路由器建立回包放行状态。B 向 A 发包，给自己的路由器建立回包放行状态。即使最初的数据包被丢弃，也不影响各自出站状态的建立。

对于 UDP 而言，路由器通常只关心数据包是否符合已有的映射和过滤条件，并不知道它在应用层究竟是不是一个真正的回包。

从应用层看，双方都在主动发包。从 NAT 的角度看，双方收到的却都可以是符合放行条件的「回包」。这就是所谓的「打洞」。

[PDF · 由 SSH 引发的思考 · 第 45–46、52–54 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>思考链　<strong>利用各自的 SNAT 回包状态</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ice/path-roles" title="ICE · NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？">STUN、TURN 与 ICE</a></sub>

<a name="zh-nat-acl-view"></a>

### 06　当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？

第 13 页使用 ACL 1 匹配需要进行 NAT 转换的源网段。第 14 页则希望限制分公司 172.20.30.0/24 对主公司的访问，把ACL 100 应用到接口的出方向。示例中该规则的目的网段为互联段 10.0.0.0/24。

这里涉及一个当 NAT 和 ACL 同时配置时，先后处理顺序的问题。报告中对于分公司的出方向 NAT（SNAT），先考虑 ACL 对私网网段流量的限制，再进行对源地址的 NAT 转换。原因是「若先执行 SNAT 转换，则 ACL 配置的私网网段对出口公网 IP 无效」。

对于入方向 NAT（DNAT）和 ACL 同时配置的情形，报告中讨论的是先将公网地址映射成某个私网地址，再应用 ACL 对私网网段进行访问控制。

[PDF · 企业网络搭建 · 第 12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

<a name="zh-first-datagram"></a>

### 07　可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？

A 主动向 B 发包时，B 的路由器没有对应的 NAT 映射，数据包就会被丢弃。那么，如果 B 也主动向 A 发包呢？

先看第 52 页的图。双方借助公网服务器交换地址。这一页用的是另一组示例，主机 A 为 192.168.1.2:5000，主机 B 为 192.168.2.2:6000，映射后的公网端口分别为 30001 和 40001。以 UDP 打洞为例，假设 NAT 能复用上述公网端口，并采用地址和端口相关的过滤策略。

A 主动向 B 发包。此时 B 尚未向 A 发包，数据包被 B 的路由器丢弃。但 A 自己的路由器依然已经建立了 NAT 状态，因为 A 的路由器根本不需要知道 B 是否成功接收了这个数据包。

当 B 再主动向 A 发包时，A 的路由器就可以将其视为符合已有状态的入站流量，允许通过。同理，B 的路由器也建立了相应状态。A 再次向 B 发包时，B 已向 A 发过包，允许通过。

这就是图中双方尝试直接通信的过程。能否打洞成功还取决于 NAT 的映射行为、过滤策略、防火墙及网络环境。

[PDF · 由 SSH 引发的思考 · 第 51–55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>思考链　<strong>没配置 DNAT，怎么进来？</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　NAT　·　[简中](#zh)

## DNAT

An incoming connection needs an internal destination. Both the home Flask example and the enterprise web lab accept a request on public port 8080, yet deliver it to different service ports.

<details>
<summary>Contents · 7 questions</summary>

- [Why does a request to public port 8080 reach Flask on port 5000 at home?](#en-home-map)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?](#en-carrier-boundary)
- [Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?](#en-public-http)
- [Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?](#en-inbound-state)
- [When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?](#en-nat-acl-view)
- [B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?](#en-first-datagram)

</details>

<a name="en-home-map"></a>

### 01　Why does a request to public port 8080 reach Flask on port 5000 at home?

Page 46 uses two concrete endpoints. GitHub addresses the home router at the example public endpoint 203.0.113.10:8080. A configured DNAT rule changes the destination to 192.168.1.100:5000, the Flask service on the home computer.

Flask replies, and the router translates the address and forwards the response to GitHub. The DNAT rule specifies which internal host and port should receive the incoming connection.

The example assumes a public IPv4 address on the home router, control over its mapping rules and a firewall that admits the connection.

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Mapping 8080 to 5000</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-push-home"></a>

### 02　Why can a home server poll for commits yet miss GitHub webhooks?

Page 42 contrasts two connections. For polling, the home computer connects to GitHub. Its gateway applies source NAT (SNAT) and keeps mapping and connection-tracking state. A response matching that state can be delivered to the originating machine.

A webhook is a separate request initiated by GitHub. The first packet of this new connection cannot match the return path for the earlier poll. In the home IPv4 network shown, the gateway has no internal destination for it without a destination NAT (DNAT) rule pointing to the service.

That is why page 46 draws a port mapping separately. It identifies the internal destination for new connections. The public endpoint must also be reachable and the firewall must allow the traffic.

[PDF · Reflections on SSH · pp. 41–42, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>Reading path　<strong>Reaching a home server</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-port-mapping/home-map" title="Port mapping · Why does a request to public port 8080 reach Flask on port 5000 at home?">Mapping 8080 to 5000</a> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-carrier-boundary"></a>

### 03　The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?

Follow a new connection from outside in. The public address belongs to a NAT device managed by the carrier. That device must first deliver the connection to the home router before the local 8080-to-5000 rule can apply. The home rule covers only the second leg.

Page 46 explains why a home mapping alone is usually insufficient behind carrier-grade NAT. Page 56 compares the requirements of alternatives. A reverse tunnel relies on a connection initiated from home and forwarding permission at the far end. A general relay lets each peer initiate its own connection to a public service.

[PDF · Reflections on SSH · pp. 46–49, 56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Carrier-grade NAT</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/home-reverse" title="Reverse SSH port forwarding · Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?">Reverse forwarding</a></sub>

<a name="en-public-http"></a>

### 04　Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?

The internal PC on page 13 first pings 124.126.200.1, then reaches the public HTTP server by name. Edge router R1 translates the source for this outbound request and delivers the response to the original device.

The other browser runs on the simulated public PC and connects to port 8080 on R1’s outside interface. Page 12 maps 100.1.1.1:8080 to 172.16.1.1:80. It is the destination endpoint that changes on the way in.

The home Flask example also exposes 8080, but forwards to 5000.

[PDF · Networking lab 2 · pp. 4–5, 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

---

#### Further reading

<a name="en-inbound-state"></a>

### 05　Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?

Page 53 compares static DNAT, dynamic SNAT state and hole punching. A static rule defines the internal destination in advance. An outbound packet can create a temporary mapping that translates matching incoming traffic back to its origin.

Page 54 switches to the application’s viewpoint. Both applications may initiate messages. The UDP gateway checks the existing mapping and filtering conditions. Those conditions say nothing about which application message is an answer. Suitable state on each side can allow traffic both ways.

[PDF · Reflections on SSH · pp. 45–46, 52–54 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>Reading path　<strong>SNAT return traffic</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ice/path-roles" title="ICE · STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?">STUN, TURN and ICE</a></sub>

<a name="en-nat-acl-view"></a>

### 06　When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?

Start with what uses the list. On page 13 a NAT rule references ACL 1 to select three source subnets for translation. On page 14 another ACL is attached to an interface and expresses an access policy.

Page 14 considers restricting the branch subnet 172.20.30.0/24. The example applies ACL 100 outbound and names the 10.0.0.0/24 interconnect as the destination.

The report then asks which address the ACL sees when NAT is also present. In its outbound example, matching the source by private subnet requires seeing it before SNAT rewrites it. In the inbound DNAT discussion, the report considers matching the private destination after translation.

[PDF · Building an enterprise network · pp. 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

<a name="en-first-datagram"></a>

### 07　B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?

Page 52 switches to a different pair of example ports, 30001 for A (192.168.1.2:5000) and 40001 for B (192.168.2.2:6000). It assumes that the observed public ports can be reused and that filtering depends on the peer address and port. When A sends first, B’s gateway may lack matching state and discard the datagram. A’s gateway has nevertheless recorded the outbound send. No receipt from B is required for that state to exist.

When B sends to A, A’s gateway may accept the datagram as matching return traffic. B’s outbound send also creates state on its side, so a later datagram from A may get through.

The diagram illustrates how state develops at each gateway. Different mapping or filtering policies may lead to a different result. Page 55 also notes the roles of firewall policy and network conditions.

[PDF · Reflections on SSH · pp. 51–55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>Reading path　<strong>How does a packet get in?</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>
