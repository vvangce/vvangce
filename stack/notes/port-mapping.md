<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　地址转换　·　[EN](#en)

## 端口映射

由 Webhook 引出的第一个内网穿透方式是目的端口映射。家庭网络的例子将公网 8080 映射到内网 5000，企业内网实训则映射到 HTTP 服务器的 80 端口。

<details>
<summary>问题目录 · 共 7 问</summary>

- [如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？](#zh-home-map)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？](#zh-carrier-boundary)
- [内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？](#zh-public-http)
- [我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？](#zh-inbound-state)
- [家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？](#zh-home-reverse)
- [家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？](#zh-overlay-services)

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

<a name="zh-home-reverse"></a>

### 06　家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？

由于 TCP 具有全双工通信特性，内网主机主动建立连接后，外部服务器同样可以通过已有连接向内网主机发送数据。SSH 反向隧道正是利用了这一特性。

假设家庭电脑运行着一个 Flask 服务，远程服务器需要访问该服务，并且家庭电脑具有远程服务器的 SSH 登录及端口转发权限。

家庭电脑主动向远程服务器建立 SSH 连接，并请求远程服务器监听本机的 8080 端口，将该端口接收到的流量转发至家庭电脑的 5000 端口。

此时，远程服务器上的应用程序只需要访问 `http://127.0.0.1:8080`，即可间接访问家庭电脑上的 `http://127.0.0.1:5000`。虽然两个地址均为 127.0.0.1，但它们分别属于两台不同的主机。

从远程服务器上的应用程序视角来看，它访问的是本地端口，而实际提供服务的程序却运行在另一台内网主机上。回到 GitHub Webhook 的场景，还需要考虑 GitHub 是否允许相应的端口转发操作。

[PDF · 由 SSH 引发的思考 · 第 45–48 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>思考链　<strong>SSH 反向隧道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/git-ssh-service" title="SSH 反向端口转发 · GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？">SSH 反向隧道的局限性</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-overlay-services"></a>

### 07　家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？

前面介绍的各种技术主要解决两台主机或某项具体服务之间的通信问题。如果用户拥有多台分布在不同网络环境中的设备，希望它们之间能够像处于同一局域网中一样相互访问，那么逐一配置端口映射或建立隧道就显得较为繁琐。

虚拟组网是在已有物理网络之上构建一个逻辑网络，给不同网络环境中的主机分配虚拟 IP 地址。

按第 55 页的例子，家庭电脑的虚拟 IP 为 100.64.0.1，实验室电脑为 100.64.0.2，Azure 服务器为 100.64.0.3。

加入同一个虚拟网络后，访问家庭电脑的 Flask 服务使用 100.64.0.1:5000，远程登录实验室 Linux 主机使用 100.64.0.2:22，访问 Azure 上的 MySQL 服务使用 100.64.0.3:3306。

[PDF · 由 SSH 引发的思考 · 第 55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>思考链　<strong>虚拟组网与虚拟 IP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking/overlay-routes" title="虚拟组网 · 加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？">虚拟组网的底层通信方式</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　NAT　·　[简中](#zh)

## Port mapping

Read a port mapping from both ends. A visitor knows the public endpoint, while the internal service listens on its own port. The home and enterprise diagrams give two concrete mappings.

<details>
<summary>Contents · 7 questions</summary>

- [Why does a request to public port 8080 reach Flask on port 5000 at home?](#en-home-map)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?](#en-carrier-boundary)
- [Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?](#en-public-http)
- [Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?](#en-inbound-state)
- [Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?](#en-home-reverse)
- [Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?](#en-overlay-services)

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

<a name="en-home-reverse"></a>

### 06　Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?

A TCP connection is full duplex, allowing the remote server to send data over a connection the home computer opened. The home computer connects to an SSH server that permits forwarding, and the home gateway retains state for that outbound connection. The remote SSH service listens on its own port 8080.

When a program on the remote host visits localhost:8080, its request travels over the existing SSH connection. The client at home connects to its own localhost:5000 and carries the Flask response back. Each localhost belongs to a different machine.

Page 47 explains access by an application running on the remote host. In the GitHub Webhook example, the next question is whether the GitHub SSH service allows that kind of forwarding.

[PDF · Reflections on SSH · pp. 45–48 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>Reading path　<strong>Reverse forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/git-ssh-service" title="Reverse SSH port forwarding · If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?">GitHub forwarding limits</a> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-overlay-services"></a>

### 07　Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?

The previous examples deal with two hosts or an individual service. With several devices on different physical networks, setting up mappings or tunnels one by one becomes cumbersome. The example on page 55 builds a logical network on top of those networks and assigns virtual IP addresses to the three hosts.

The home Flask service uses 100.64.0.1:5000, the lab Linux login uses 100.64.0.2:22 and MySQL in Azure uses 100.64.0.3:3306.

[PDF · Reflections on SSH · pp. 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>Reading path　<strong>Virtual addresses</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-overlay-networking/overlay-routes" title="Overlay networking · Do two hosts on a virtual network communicate directly over P2P or through a public relay?">Direct or relayed</a></sub>
