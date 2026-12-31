<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　地址转换　·　[EN](#en)

## SNAT

家庭主机主动访问 GitHub 时，家庭路由器维持 SNAT 状态。GitHub 返回响应和 GitHub 主动发送 Webhook 请求，对路由器而言有什么区别？

<details>
<summary>问题目录 · 共 12 问</summary>

- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？](#zh-branch-pat)
- [我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？](#zh-inbound-state)
- [可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？](#zh-first-datagram)
- [主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？](#zh-branch-return)
- [R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？](#zh-branch-prefixes)
- [当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？](#zh-nat-acl-view)
- [如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？](#zh-home-map)
- [家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？](#zh-home-reverse)
- [手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？](#zh-relay-two-clients)
- [同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？](#zh-campus-reach)
- [内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？](#zh-public-http)

</details>

<a name="zh-push-home"></a>

### 01　由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？

以家庭电脑与 GitHub 服务器之间的通信为例，假设自动化部署服务运行在家庭电脑上。在典型的家庭 IPv4 NAT 网络环境中，路由器通常默认启用 SNAT，但未配置相应的 DNAT 端口映射规则。

轮询时，家庭电脑主动与 GitHub 建立 TCP 连接。家庭路由器将源 IP 地址转换为路由器的外网 IP 地址，并维持 SNAT 状态，即 NAT 映射及相关连接跟踪状态。GitHub 服务器的回包可以据此正确转发至家庭电脑。

采用 Webhook 时，GitHub 检测到 Push 事件，要主动与家庭电脑建立一条新的 TCP 连接。此时既没有匹配的 SNAT 状态，也没有相应的 DNAT 规则，路由器无法确定应该将这个连接请求转发给哪台内网主机。

如果家庭路由器具有公网 IPv4 地址，可以配置目的端口映射，将发往指定外网 IP 地址及端口的数据包转发至相应的内网 IP 地址及端口，防火墙也需要允许该入站连接。

[PDF · 由 SSH 引发的思考 · 第 41–42、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>思考链　<strong>家庭路由器的 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping/home-map" title="端口映射 · 如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？">目的端口映射（DNAT）</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-branch-pat"></a>

### 02　分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？

分公司在 R1 上使用回环口模拟三个内网网段。第 12 页写的是配置内网 OSPF、配置外网默认路由、配置 ACL + NAT 重载，再对主公司网络所有主机进行连通性测试。

看第 13 页的配置截图，Loopback 1、2、3 均配置为 ip nat inside，与主公司相连的 g0/0/0 配置为 ip nat outside。ACL 1 分别匹配 172.20.10.0/24、172.20.20.0/24 和 172.20.30.0/24 三个源网段。

接下来配置 ip nat inside source list 1 interface g0/0/0 overload。这里 list 1 引用前面的 ACL 1，指定需要转换的流量。通过 NAT 重载，将三个分公司内网网段的源 IP 转换成同一个出口 IP。

第 14 页从 R1 分别 ping 主公司各部门主机。图中 192.168.0.1、192.168.1.1 的结果为 5/5，192.168.0.129、192.168.1.129 的结果为 4/5。报告据此记录了 R1 对主公司各部门主机可达。

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>ACL 与 NAT 重载</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-inbound-state"></a>

### 03　我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？

对，双方分别利用各自主动发包所建立的 SNAT 映射及回包放行状态，实现双向通信。

为什么没有配置 DNAT 也能进来？因为 SNAT 建立的动态映射本身就支持反向地址转换。静态 DNAT 是人工配置入站端口映射，SNAT 动态映射则是内网主动发包时建立映射，支持符合条件的反向流量。

A 向 B 发包，给自己的路由器建立回包放行状态。B 向 A 发包，给自己的路由器建立回包放行状态。即使最初的数据包被丢弃，也不影响各自出站状态的建立。

对于 UDP 而言，路由器通常只关心数据包是否符合已有的映射和过滤条件，并不知道它在应用层究竟是不是一个真正的回包。

从应用层看，双方都在主动发包。从 NAT 的角度看，双方收到的却都可以是符合放行条件的「回包」。这就是所谓的「打洞」。

[PDF · 由 SSH 引发的思考 · 第 45–46、52–54 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>思考链　<strong>利用各自的 SNAT 回包状态</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ice/path-roles" title="ICE · NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？">STUN、TURN 与 ICE</a></sub>

<a name="zh-first-datagram"></a>

### 04　可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？

A 主动向 B 发包时，B 的路由器没有对应的 NAT 映射，数据包就会被丢弃。那么，如果 B 也主动向 A 发包呢？

先看第 52 页的图。双方借助公网服务器交换地址。这一页用的是另一组示例，主机 A 为 192.168.1.2:5000，主机 B 为 192.168.2.2:6000，映射后的公网端口分别为 30001 和 40001。以 UDP 打洞为例，假设 NAT 能复用上述公网端口，并采用地址和端口相关的过滤策略。

A 主动向 B 发包。此时 B 尚未向 A 发包，数据包被 B 的路由器丢弃。但 A 自己的路由器依然已经建立了 NAT 状态，因为 A 的路由器根本不需要知道 B 是否成功接收了这个数据包。

当 B 再主动向 A 发包时，A 的路由器就可以将其视为符合已有状态的入站流量，允许通过。同理，B 的路由器也建立了相应状态。A 再次向 B 发包时，B 已向 A 发过包，允许通过。

这就是图中双方尝试直接通信的过程。能否打洞成功还取决于 NAT 的映射行为、过滤策略、防火墙及网络环境。

[PDF · 由 SSH 引发的思考 · 第 51–55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>思考链　<strong>没配置 DNAT，怎么进来？</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

<a name="zh-branch-return"></a>

### 05　主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？

主公司 R0 与分公司 R1 之间的网段为 10.0.0.0/24，R0 侧为 10.0.0.1，R1 侧为 10.0.0.2。首先在 R0 的 OSPF 中引入直连的 10.0.0.0/24 外部网段，此时所有内网主机可以通过 ping 测试 10.0.0.1，但因没有回包路由无法通过 10.0.0.2 的 ping 测试。

对此考虑为 R1 配置静态路由或 OSPF。为不暴露主公司内网拓扑，实验中不让分公司路由器 R1 参与主公司内网的 OSPF，仅为回包路由创建一条指向 10.0.0.1 的默认路由。

《企业内网搭建计划书》提出在不使用 NAT 的情况下隐藏主公司明细路由。实验报告中又单独讨论了配置 NAT 之后的情况。R0、R1 直连，由主公司发往分公司的流量经过 NAT 转换后，源 IP 已是直连网段的接口 IP，因而这里的回包不需要默认路由参与。

[PDF · 企业网络搭建 · 第 5、11–13 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · 企业内网搭建计划书 · 第 3、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>思考链　<strong>分公司的回包路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/branch-prefixes" title="静态路由 · R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？">内网 OSPF 与出口默认路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a></sub>

<a name="zh-branch-prefixes"></a>

### 06　R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？

计划书提出在 R10 上创建多个回环接口，模拟分部的多个网段。《企业网络搭建》第 12–13 页给出的是 R1 的配置，三个回环口的 IP 分别是 172.20.10.1/24、172.20.20.1/24、172.20.30.1/24。

在 R1 上开启 OSPF，将模拟的内网网段加入 OSPF，注意不要加入 10.0.0.0/24 网段。报告中这样做的考虑是，避免主公司内网拓扑暴露给 R1。

这里还要区分两个方向。设置默认路由，指明的是分公司流量主动发往主公司的路由路径。由主公司发往分公司的流量，经过 NAT 转换后源 IP 已经是直连网段的接口 IP，因而回包不需要默认路由参与。

在 R1 上同样配置 SNAT，将分公司内网源 IP 转换成出口 IP。接下来是配置回环接口、内网 OSPF、外网默认路由和 ACL + NAT 重载的截图，以及对主公司各部门主机的连通性测试。

[PDF · 企业内网搭建计划书 · 第 3–5、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>内网 OSPF 与出口默认路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-nat-acl-view"></a>

### 07　当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？

第 13 页使用 ACL 1 匹配需要进行 NAT 转换的源网段。第 14 页则希望限制分公司 172.20.30.0/24 对主公司的访问，把ACL 100 应用到接口的出方向。示例中该规则的目的网段为互联段 10.0.0.0/24。

这里涉及一个当 NAT 和 ACL 同时配置时，先后处理顺序的问题。报告中对于分公司的出方向 NAT（SNAT），先考虑 ACL 对私网网段流量的限制，再进行对源地址的 NAT 转换。原因是「若先执行 SNAT 转换，则 ACL 配置的私网网段对出口公网 IP 无效」。

对于入方向 NAT（DNAT）和 ACL 同时配置的情形，报告中讨论的是先将公网地址映射成某个私网地址，再应用 ACL 对私网网段进行访问控制。

[PDF · 企业网络搭建 · 第 12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

---

#### 延伸阅读

<a name="zh-home-map"></a>

### 08　如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？

既然外部服务器无法访问内网主机的原因之一是路由器缺少相应的 DNAT 规则，那么最直接的解决方式就是手动配置该规则。

假设家庭电脑上的 Flask 服务监听 5000 端口，家庭路由器的公网地址为 203.0.113.10。在家庭路由器上配置如下端口映射关系。

203.0.113.10:8080 → 192.168.1.100:5000

此时，GitHub 即可通过访问家庭路由器的公网地址，间接访问家庭电脑上的 Flask 服务。GitHub 访问公网 8080 端口，路由器根据 DNAT 规则转换目的地址，将请求转发至内网 5000 端口。Flask 返回响应，路由器进行地址转换并转发响应。

这种方式通常要求家庭路由器具有公网 IPv4 地址，用户具有路由器的配置权限，防火墙允许相应的入站连接。

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>目的端口映射（DNAT）</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-home-reverse"></a>

### 09　家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？

由于 TCP 具有全双工通信特性，内网主机主动建立连接后，外部服务器同样可以通过已有连接向内网主机发送数据。SSH 反向隧道正是利用了这一特性。

假设家庭电脑运行着一个 Flask 服务，远程服务器需要访问该服务，并且家庭电脑具有远程服务器的 SSH 登录及端口转发权限。

家庭电脑主动向远程服务器建立 SSH 连接，并请求远程服务器监听本机的 8080 端口，将该端口接收到的流量转发至家庭电脑的 5000 端口。

此时，远程服务器上的应用程序只需要访问 `http://127.0.0.1:8080`，即可间接访问家庭电脑上的 `http://127.0.0.1:5000`。虽然两个地址均为 127.0.0.1，但它们分别属于两台不同的主机。

从远程服务器上的应用程序视角来看，它访问的是本地端口，而实际提供服务的程序却运行在另一台内网主机上。回到 GitHub Webhook 的场景，还需要考虑 GitHub 是否允许相应的端口转发操作。

[PDF · 由 SSH 引发的思考 · 第 45–48 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>思考链　<strong>SSH 反向隧道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/git-ssh-service" title="SSH 反向端口转发 · GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？">SSH 反向隧道的局限性</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-two-clients"></a>

### 10　手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？

以手机远程控制电脑为例。手机和电脑分别主动连接公网中继服务器。手机通过移动网络，电脑通过家庭网络。由于双方均为连接的主动发起方，各自的 NAT 设备均可以维持相应的 SNAT 状态。

手机发送远程操作指令，公网中继服务器通过已有连接将指令转发给电脑。电脑执行本地任务，返回执行结果，再由公网中继服务器转发给手机。

这里双方可以直接通过应用程序主动建立并维持 TCP 长连接，由公网服务器负责转发，无须额外建立 SSH 隧道。与前面的 GitHub Webhook 例子一样，公网服务器需要持续参与业务数据的转发。

第 55 页的相关技术表中也列出了 TURN，用于在无法直接通信时提供中继服务。

[PDF · 由 SSH 引发的思考 · 第 48–50、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>思考链　<strong>双方主动连接公网服务器</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-p2p/relay-or-peer" title="P2P · 能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？">由公网中继到 P2P 直连</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

<a name="zh-campus-reach"></a>

### 11　同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？

IT 部门和财务部门接在 MultiSw0 下，销售部门和后勤部门接在 MultiSw2 下。配置好网关后，两两部门通过三层交换机可进行跨 VLAN 通信，且各部门形成 VLAN 隔离，但各部门尚不能跨三层交换机通信。

要实现四个部门之间跨 VLAN 通信，报告中考虑了两种思路。

一是不在 MultiSw0 和 MultiSw2 上配置 NAT，此时仅将各直连 VLAN 网段通过 OSPF 宣告即可，生成路由后即可通信。另一种是在 MultiSw0 和 MultiSw2 两端尝试配置 SNAT，考虑的是隐藏内部网络拓扑。

鉴于财务部门的敏感性，实验中先尝试了两端 SNAT。对于三层交换机，尝试开启三层口且其他配置均正常后，仍无法配置 ip nat outside，故选用 OSPF 宣告内网网段。

再看第 9 页的 OSPF 路由条目和后勤部门对 IT 部门的连通性测试。MultiSw0 本地直连的网段标记为 C，学习到的销售和后勤部门网段标记为 O。后勤部门主机 ping IT 部门主机，可以正常收到回包。

[PDF · 企业网络搭建 · 第 7–9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="zh-public-http"></a>

### 12　内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？

《网络搭建实验 2》中，先在 R1 上配置 ACL，配置 NAT 的出、入接口，引用 ACL 进行源地址转换，完成对企业内网中出网流量的回包。第 13 页中，内网 PC 先 ping 124.126.200.1，再使用域名访问公网 HTTP 服务器。

另一个方向是在 R1 上配置 NAT 端口映射。外网 PC 可实现通过 R1 的 8080 端口对企业内网 HTTP 服务器 80 端口的访问。第 12 页的配置对应第 13 页最后一张图，浏览器中访问的是 100.1.1.1:8080，企业内网 HTTP 服务器为 172.16.1.1:80。

《由 SSH 引发的思考》中也有一张端口映射图。家庭路由器将公网 8080 端口映射到 Flask 服务的 5000 端口。这里的 R1 则将 8080 端口映射到企业内网 HTTP 服务器的 80 端口。

[PDF · 网络搭建实验 2 · 第 4–5、12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　NAT　·　[简中](#zh)

## SNAT

When a home computer contacts GitHub, its router keeps SNAT state. How does GitHub’s reply differ from a new Webhook request arriving at the same router?

<details>
<summary>Contents · 12 questions</summary>

- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [When three branch subnets share an outside address, what do the ACL and overload setting each do?](#en-branch-pat)
- [Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?](#en-inbound-state)
- [B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?](#en-first-datagram)
- [Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?](#en-branch-return)
- [R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?](#en-branch-prefixes)
- [When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?](#en-nat-acl-view)
- [Why does a request to public port 8080 reach Flask on port 5000 at home?](#en-home-map)
- [Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?](#en-home-reverse)
- [How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?](#en-relay-two-clients)
- [Why can departments on one layer-3 switch communicate while departments on different switches still cannot?](#en-campus-reach)
- [Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?](#en-public-http)

</details>

<a name="en-push-home"></a>

### 01　Why can a home server poll for commits yet miss GitHub webhooks?

Page 42 contrasts two connections. For polling, the home computer connects to GitHub. Its gateway applies source NAT (SNAT) and keeps mapping and connection-tracking state. A response matching that state can be delivered to the originating machine.

A webhook is a separate request initiated by GitHub. The first packet of this new connection cannot match the return path for the earlier poll. In the home IPv4 network shown, the gateway has no internal destination for it without a destination NAT (DNAT) rule pointing to the service.

That is why page 46 draws a port mapping separately. It identifies the internal destination for new connections. The public endpoint must also be reachable and the firewall must allow the traffic.

[PDF · Reflections on SSH · pp. 41–42, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>Reading path　<strong>Reaching a home server</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-port-mapping/home-map" title="Port mapping · Why does a request to public port 8080 reach Flask on port 5000 at home?">Mapping 8080 to 5000</a> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-branch-pat"></a>

### 02　When three branch subnets share an outside address, what do the ACL and overload setting each do?

The lab uses three loopback interfaces to represent the branch networks. Page 13 marks those interfaces as inside and the link to headquarters as outside. ACL 1 selects traffic from 172.20.10.0/24, 172.20.20.0/24 and 172.20.30.0/24 for source translation.

The NAT rule references the list, names the outside interface g0/0/0 and enables overload so all three subnets can share its address. Page 14 then uses ping to test reachability from R1 to the departments at headquarters. R1 receives five out of five replies from 192.168.0.1 and 192.168.1.1, and four out of five from 192.168.0.129 and 192.168.1.129.

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>ACL and NAT overload</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-inbound-state"></a>

### 03　Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?

Page 53 compares static DNAT, dynamic SNAT state and hole punching. A static rule defines the internal destination in advance. An outbound packet can create a temporary mapping that translates matching incoming traffic back to its origin.

Page 54 switches to the application’s viewpoint. Both applications may initiate messages. The UDP gateway checks the existing mapping and filtering conditions. Those conditions say nothing about which application message is an answer. Suitable state on each side can allow traffic both ways.

[PDF · Reflections on SSH · pp. 45–46, 52–54 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=54)

> <sub>Reading path　<strong>SNAT return traffic</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ice/path-roles" title="ICE · STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?">STUN, TURN and ICE</a></sub>

<a name="en-first-datagram"></a>

### 04　B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?

Page 52 switches to a different pair of example ports, 30001 for A (192.168.1.2:5000) and 40001 for B (192.168.2.2:6000). It assumes that the observed public ports can be reused and that filtering depends on the peer address and port. When A sends first, B’s gateway may lack matching state and discard the datagram. A’s gateway has nevertheless recorded the outbound send. No receipt from B is required for that state to exist.

When B sends to A, A’s gateway may accept the datagram as matching return traffic. B’s outbound send also creates state on its side, so a later datagram from A may get through.

The diagram illustrates how state develops at each gateway. Different mapping or filtering policies may lead to a different result. Page 55 also notes the roles of firewall policy and network conditions.

[PDF · Reflections on SSH · pp. 51–55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=52)

> <sub>Reading path　<strong>How does a packet get in?</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>

<a name="en-branch-return"></a>

### 05　Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?

On page 11, 10.0.0.1 belongs to headquarters router R0 and 10.0.0.2 to branch router R1. R0 advertises their 10.0.0.0/24 interconnect into headquarters OSPF. Traffic to .1 reaches R0, which already knows the department networks.

A request to .2 adds a return-path question. R1 must know where to send a reply addressed to the original department host. The report first gives R1 a default route through 10.0.0.1 so it need not learn every headquarters subnet.

The later experiment translates the source to the interconnect address. A reply then goes to a directly connected destination. The plan asks for a design without NAT, while the simulation also tests NAT. The two results rely on different assumptions.

[PDF · Building an enterprise network · pp. 5, 11–13 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · Enterprise network plan · pp. 3, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>Reading path　<strong>The return path</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/branch-prefixes" title="Static routing · R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?">Branch OSPF and default route</a> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a></sub>

<a name="en-branch-prefixes"></a>

### 06　R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?

The plan proposes using loopbacks on R10 to simulate the branch. The configuration on pages 12–13 of the report shows three loopbacks on R1 with the addresses 172.20.10.1/24, 172.20.20.1/24 and 172.20.30.1/24. R1 includes those subnets in OSPF. The notes leave out the 10.0.0.0/24 interconnect to avoid exposing the headquarters routes to the branch.

The default route toward R0 provides the path for traffic initiated at the branch. In the example initiated at headquarters, source NAT on the other end makes the reply destination a directly connected address. The reply in that case needs no default route.

R1 also translates source addresses from the branch. The screenshots show the loopbacks, internal OSPF, the default route, an ACL with NAT overload, and the tests from R1 to the departments at headquarters.

[PDF · Enterprise network plan · pp. 3–5, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>Branch OSPF and default route</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-nat-acl-view"></a>

### 07　When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?

Start with what uses the list. On page 13 a NAT rule references ACL 1 to select three source subnets for translation. On page 14 another ACL is attached to an interface and expresses an access policy.

Page 14 considers restricting the branch subnet 172.20.30.0/24. The example applies ACL 100 outbound and names the 10.0.0.0/24 interconnect as the destination.

The report then asks which address the ACL sees when NAT is also present. In its outbound example, matching the source by private subnet requires seeing it before SNAT rewrites it. In the inbound DNAT discussion, the report considers matching the private destination after translation.

[PDF · Building an enterprise network · pp. 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

---

#### Further reading

<a name="en-home-map"></a>

### 08　Why does a request to public port 8080 reach Flask on port 5000 at home?

Page 46 uses two concrete endpoints. GitHub addresses the home router at the example public endpoint 203.0.113.10:8080. A configured DNAT rule changes the destination to 192.168.1.100:5000, the Flask service on the home computer.

Flask replies, and the router translates the address and forwards the response to GitHub. The DNAT rule specifies which internal host and port should receive the incoming connection.

The example assumes a public IPv4 address on the home router, control over its mapping rules and a firewall that admits the connection.

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Mapping 8080 to 5000</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-home-reverse"></a>

### 09　Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?

A TCP connection is full duplex, allowing the remote server to send data over a connection the home computer opened. The home computer connects to an SSH server that permits forwarding, and the home gateway retains state for that outbound connection. The remote SSH service listens on its own port 8080.

When a program on the remote host visits localhost:8080, its request travels over the existing SSH connection. The client at home connects to its own localhost:5000 and carries the Flask response back. Each localhost belongs to a different machine.

Page 47 explains access by an application running on the remote host. In the GitHub Webhook example, the next question is whether the GitHub SSH service allows that kind of forwarding.

[PDF · Reflections on SSH · pp. 45–48 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>Reading path　<strong>Reverse forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/git-ssh-service" title="Reverse SSH port forwarding · If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?">GitHub forwarding limits</a> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-two-clients"></a>

### 10　How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?

The remote-control diagram on pages 49–50 shows the phone and PC connecting out via different networks. Each NAT keeps its own state. The relay receives a command from the phone, forwards it over the PC’s existing connection and carries the result back to the phone.

An application can maintain these two full-duplex TCP connections itself. No extra SSH tunnel is required in this example. The relay continues to carry the application traffic. Page 55 lists TURN as one relay option when a direct path fails. The earlier diagram illustrates the general idea.

[PDF · Reflections on SSH · pp. 48–50, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>Reading path　<strong>Both ends contact the relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-p2p/relay-or-peer" title="P2P · Can a public server just exchange the addresses and let the two hosts communicate directly?">Relay vs. direct</a> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>

<a name="en-campus-reach"></a>

### 11　Why can departments on one layer-3 switch communicate while departments on different switches still cannot?

Page 8 first tests two local pairs. IT and Finance share MultiSw0, while Sales and Logistics share MultiSw2. The two departments under each switch can communicate with one another, but the four departments cannot yet communicate across the two switches.

Page 9 considers two approaches, advertising the directly connected VLAN networks through OSPF or using source NAT at both ends. To hide the internal topology, the lab first tried source NAT at both ends but could not complete the required NAT outside interface configuration on the simulated switches. The lab advertised the connected department networks through OSPF instead.

On page 9, MultiSw0 shows C for local VLANs and O for the remote Sales and Logistics prefixes. A neighboring test shows replies from the IT host reaching Logistics.

[PDF · Building an enterprise network · pp. 7–9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="en-public-http"></a>

### 12　Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?

The internal PC on page 13 first pings 124.126.200.1, then reaches the public HTTP server by name. Edge router R1 translates the source for this outbound request and delivers the response to the original device.

The other browser runs on the simulated public PC and connects to port 8080 on R1’s outside interface. Page 12 maps 100.1.1.1:8080 to 172.16.1.1:80. It is the destination endpoint that changes on the way in.

The home Flask example also exposes 8080, but forwards to 5000.

[PDF · Networking lab 2 · pp. 4–5, 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)
