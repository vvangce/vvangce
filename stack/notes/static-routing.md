<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## 静态路由

主公司内网主机能 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？分公司网络和 DHCP 中继两个实验中，都涉及回包路由的配置。

<a name="zh-branch-return"></a>

### 01　主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？

主公司 R0 与分公司 R1 之间的网段为 10.0.0.0/24，R0 侧为 10.0.0.1，R1 侧为 10.0.0.2。首先在 R0 的 OSPF 中引入直连的 10.0.0.0/24 外部网段，此时所有内网主机可以通过 ping 测试 10.0.0.1，但因没有回包路由无法通过 10.0.0.2 的 ping 测试。

对此考虑为 R1 配置静态路由或 OSPF。为不暴露主公司内网拓扑，实验中不让分公司路由器 R1 参与主公司内网的 OSPF，仅为回包路由创建一条指向 10.0.0.1 的默认路由。

《企业内网搭建计划书》提出在不使用 NAT 的情况下隐藏主公司明细路由。实验报告中又单独讨论了配置 NAT 之后的情况。R0、R1 直连，由主公司发往分公司的流量经过 NAT 转换后，源 IP 已是直连网段的接口 IP，因而这里的回包不需要默认路由参与。

[PDF · 企业网络搭建 · 第 5、11–13 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · 企业内网搭建计划书 · 第 3、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>思考链　<strong>分公司的回包路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/branch-prefixes" title="静态路由 · R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？">内网 OSPF 与出口默认路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a></sub>

<a name="zh-branch-prefixes"></a>

### 02　R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？

计划书提出在 R10 上创建多个回环接口，模拟分部的多个网段。《企业网络搭建》第 12–13 页给出的是 R1 的配置，三个回环口的 IP 分别是 172.20.10.1/24、172.20.20.1/24、172.20.30.1/24。

在 R1 上开启 OSPF，将模拟的内网网段加入 OSPF，注意不要加入 10.0.0.0/24 网段。报告中这样做的考虑是，避免主公司内网拓扑暴露给 R1。

这里还要区分两个方向。设置默认路由，指明的是分公司流量主动发往主公司的路由路径。由主公司发往分公司的流量，经过 NAT 转换后源 IP 已经是直连网段的接口 IP，因而回包不需要默认路由参与。

在 R1 上同样配置 SNAT，将分公司内网源 IP 转换成出口 IP。接下来是配置回环接口、内网 OSPF、外网默认路由和 ACL + NAT 重载的截图，以及对主公司各部门主机的连通性测试。

[PDF · 企业内网搭建计划书 · 第 3–5、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>内网 OSPF 与出口默认路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-dhcp-return"></a>

### 03　DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？

《网络搭建实验 2》中，企业内网由出口路由器 R1 完成 DHCP 的分发和出网流量的路由，由核心交换机 multiSw1 完成 VLAN 间路由。

在 R1 的 g0/0 接口上配置 IP 为 192.168.10.1，在 multiSw1 的 f0/1 接口上配置 IP 为 192.168.10.2。配置 ip helper-address 192.168.10.1，用以指定 DHCP 请求的中继路径。再在 R1 上配置到各部门网段的静态路由，下一跳为 192.168.10.2，将所有入网流量和 DHCP 响应转发到 multiSw1。

这段互联地址在报告里有两种写法。第 4、7 页的实训任务写的是 192.168.10.0/30，第 10 页的配置说明写的是 192.168.10.1/24 和 192.168.10.2/24。

接下来在 R1 上开启 DHCP 服务，配置各 VLAN 的地址池，排除各网段的 .1 至 .100 作为保留地址，从 .101 开始分配。服务器手动配置静态 IP。第 11 页的截图中，财务部主机自动获取的 IP 为 192.168.1.101，子网掩码为 255.255.255.0，默认网关为 192.168.1.254。

[PDF · 网络搭建实验 2 · 第 4、7、9–11、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

#### 延伸阅读

<a name="zh-department-dhcp"></a>

### 04　网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？

《企业网络搭建》中，由 MultiSw0 和 MultiSw2 完成 DHCP 分发和 VLAN 配置。以 MultiSw0 为例，VLAN 10 的 SVI 接口收到 DHCP 请求后，DHCP 服务器根据该 SVI 接口的 IP 地址判断主机所在网段，使用与之匹配的地址池分配 IP。财务部门因主机数量少且数据敏感，使用静态 IP，以便后续配置防火墙规则和访问控制策略。

《网络搭建实验 2》中，各部门的网关仍然位于核心交换机的 SVI 接口上，DHCP 服务器却位于出口路由器 R1 上。因此需要通过 ip helper-address 指定 DHCP 请求的中继路径，并在 R1 上配置回包路由。

[PDF · 企业网络搭建 · 第 7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · 网络搭建实验 2 · 第 4、7–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>DHCP 分发与中继</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/dhcp-return" title="静态路由 · DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？">DHCP 响应的回包路由</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## Static routing

Why can a host at headquarters ping 10.0.0.1 but get no reply from 10.0.0.2? The branch connection and the DHCP relay both require return routes.

<a name="en-branch-return"></a>

### 01　Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?

On page 11, 10.0.0.1 belongs to headquarters router R0 and 10.0.0.2 to branch router R1. R0 advertises their 10.0.0.0/24 interconnect into headquarters OSPF. Traffic to .1 reaches R0, which already knows the department networks.

A request to .2 adds a return-path question. R1 must know where to send a reply addressed to the original department host. The report first gives R1 a default route through 10.0.0.1 so it need not learn every headquarters subnet.

The later experiment translates the source to the interconnect address. A reply then goes to a directly connected destination. The plan asks for a design without NAT, while the simulation also tests NAT. The two results rely on different assumptions.

[PDF · Building an enterprise network · pp. 5, 11–13 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · Enterprise network plan · pp. 3, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>Reading path　<strong>The return path</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/branch-prefixes" title="Static routing · R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?">Branch OSPF and default route</a> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a></sub>

<a name="en-branch-prefixes"></a>

### 02　R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?

The plan proposes using loopbacks on R10 to simulate the branch. The configuration on pages 12–13 of the report shows three loopbacks on R1 with the addresses 172.20.10.1/24, 172.20.20.1/24 and 172.20.30.1/24. R1 includes those subnets in OSPF. The notes leave out the 10.0.0.0/24 interconnect to avoid exposing the headquarters routes to the branch.

The default route toward R0 provides the path for traffic initiated at the branch. In the example initiated at headquarters, source NAT on the other end makes the reply destination a directly connected address. The reply in that case needs no default route.

R1 also translates source addresses from the branch. The screenshots show the loopbacks, internal OSPF, the default route, an ACL with NAT overload, and the tests from R1 to the departments at headquarters.

[PDF · Enterprise network plan · pp. 3–5, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>Branch OSPF and default route</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-dhcp-return"></a>

### 03　Once the core relays a DHCP request to R1, how does the reply reach the department subnet?

The core switch relays the request to 192.168.10.1 on R1. On R1, each department subnet has a static route via the core at 192.168.10.2. Page 10 explicitly includes DHCP replies in the traffic returned along these routes.

Pages 4 and 7 specify 192.168.10.0/30 for the link between the router and switch. The procedure on page 10 gives 192.168.10.1/24 on R1 g0/0 and 192.168.10.2/24 on multiSw1 f0/1.

Finance, Engineering and Management each reserve .1 through .100. The server has a static address. The Finance client on page 11 received 192.168.1.101, a mask of 255.255.255.0 and gateway 192.168.1.254.

[PDF · Networking lab 2 · pp. 4, 7, 9–11, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

#### Further reading

<a name="en-department-dhcp"></a>

### 04　Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?

In the enterprise network report, MultiSw0 and MultiSw2 serve as gateways and DHCP servers. For IT, the switch uses the IP of the VLAN 10 SVI that received the request to identify the subnet and select its pool. Finance uses static addresses because it has few hosts and handles sensitive data. The report links that choice to later firewall and access control rules.

In networking lab 2, the core switch hosts the gateways and the edge router R1 maintains the pools. The core uses ip helper-address to relay requests to R1. R1 also has routes back to the department subnets.

[PDF · Building an enterprise network · pp. 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · Networking lab 2 · pp. 4, 7–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>Local DHCP and relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/dhcp-return" title="Static routing · Once the core relays a DHCP request to R1, how does the reply reach the department subnet?">The return route</a></sub>
