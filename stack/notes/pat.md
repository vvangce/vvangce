<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　地址转换　·　[EN](#en)

## PAT

分公司使用三个回环接口模拟三个内网网段。如何在 R1 上结合 ACL 配置 NAT 重载，使三个网段共用一个出口 IP？

<details>
<summary>问题目录 · 共 5 问</summary>

- [分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？](#zh-branch-pat)
- [当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？](#zh-nat-acl-view)
- [主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？](#zh-public-endpoint)
- [R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？](#zh-branch-prefixes)
- [主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？](#zh-branch-return)

</details>

<a name="zh-branch-pat"></a>

### 01　分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？

分公司在 R1 上使用回环口模拟三个内网网段。第 12 页写的是配置内网 OSPF、配置外网默认路由、配置 ACL + NAT 重载，再对主公司网络所有主机进行连通性测试。

看第 13 页的配置截图，Loopback 1、2、3 均配置为 ip nat inside，与主公司相连的 g0/0/0 配置为 ip nat outside。ACL 1 分别匹配 172.20.10.0/24、172.20.20.0/24 和 172.20.30.0/24 三个源网段。

接下来配置 ip nat inside source list 1 interface g0/0/0 overload。这里 list 1 引用前面的 ACL 1，指定需要转换的流量。通过 NAT 重载，将三个分公司内网网段的源 IP 转换成同一个出口 IP。

第 14 页从 R1 分别 ping 主公司各部门主机。图中 192.168.0.1、192.168.1.1 的结果为 5/5，192.168.0.129、192.168.1.129 的结果为 4/5。报告据此记录了 R1 对主公司各部门主机可达。

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>ACL 与 NAT 重载</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-nat-acl-view"></a>

### 02　当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？

第 13 页使用 ACL 1 匹配需要进行 NAT 转换的源网段。第 14 页则希望限制分公司 172.20.30.0/24 对主公司的访问，把ACL 100 应用到接口的出方向。示例中该规则的目的网段为互联段 10.0.0.0/24。

这里涉及一个当 NAT 和 ACL 同时配置时，先后处理顺序的问题。报告中对于分公司的出方向 NAT（SNAT），先考虑 ACL 对私网网段流量的限制，再进行对源地址的 NAT 转换。原因是「若先执行 SNAT 转换，则 ACL 配置的私网网段对出口公网 IP 无效」。

对于入方向 NAT（DNAT）和 ACL 同时配置的情形，报告中讨论的是先将公网地址映射成某个私网地址，再应用 ACL 对私网网段进行访问控制。

[PDF · 企业网络搭建 · 第 12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

<a name="zh-public-endpoint"></a>

### 03　主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？

第 51 页假设两台内网主机分别主动与公网协调服务器建立联系，各自的 NAT 设备产生相应的地址和端口映射。

主机 A 的内网地址为 192.168.1.10:5000，公网协调服务器观察到的地址为 203.0.113.10:32001。主机 B 的内网地址为 192.168.2.20:6000，对应的外部地址为 198.51.100.20:45002。

公网协调服务器可以获取双方经过 NAT 转换后的外部 IP 地址及端口，并将相关信息告知对方。第 51 页的时序图中，服务器将 B 的外部地址及端口告知 A，将 A 的外部地址及端口告知 B。

第 55 页列出的 STUN 就用于发现 NAT 转换后的外部地址及端口。双方能否直接通信，还取决于 NAT 的映射行为和过滤策略。

[PDF · 由 SSH 引发的思考 · 第 50–52、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>思考链　<strong>获取外部映射信息</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/first-datagram" title="NAT 打洞 · 可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？">没配置 DNAT，怎么进来？</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

---

#### 延伸阅读

<a name="zh-branch-prefixes"></a>

### 04　R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？

计划书提出在 R10 上创建多个回环接口，模拟分部的多个网段。《企业网络搭建》第 12–13 页给出的是 R1 的配置，三个回环口的 IP 分别是 172.20.10.1/24、172.20.20.1/24、172.20.30.1/24。

在 R1 上开启 OSPF，将模拟的内网网段加入 OSPF，注意不要加入 10.0.0.0/24 网段。报告中这样做的考虑是，避免主公司内网拓扑暴露给 R1。

这里还要区分两个方向。设置默认路由，指明的是分公司流量主动发往主公司的路由路径。由主公司发往分公司的流量，经过 NAT 转换后源 IP 已经是直连网段的接口 IP，因而回包不需要默认路由参与。

在 R1 上同样配置 SNAT，将分公司内网源 IP 转换成出口 IP。接下来是配置回环接口、内网 OSPF、外网默认路由和 ACL + NAT 重载的截图，以及对主公司各部门主机的连通性测试。

[PDF · 企业内网搭建计划书 · 第 3–5、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>内网 OSPF 与出口默认路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-branch-return"></a>

### 05　主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？

主公司 R0 与分公司 R1 之间的网段为 10.0.0.0/24，R0 侧为 10.0.0.1，R1 侧为 10.0.0.2。首先在 R0 的 OSPF 中引入直连的 10.0.0.0/24 外部网段，此时所有内网主机可以通过 ping 测试 10.0.0.1，但因没有回包路由无法通过 10.0.0.2 的 ping 测试。

对此考虑为 R1 配置静态路由或 OSPF。为不暴露主公司内网拓扑，实验中不让分公司路由器 R1 参与主公司内网的 OSPF，仅为回包路由创建一条指向 10.0.0.1 的默认路由。

《企业内网搭建计划书》提出在不使用 NAT 的情况下隐藏主公司明细路由。实验报告中又单独讨论了配置 NAT 之后的情况。R0、R1 直连，由主公司发往分公司的流量经过 NAT 转换后，源 IP 已是直连网段的接口 IP，因而这里的回包不需要默认路由参与。

[PDF · 企业网络搭建 · 第 5、11–13 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · 企业内网搭建计划书 · 第 3、7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>思考链　<strong>分公司的回包路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/branch-prefixes" title="静态路由 · R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？">内网 OSPF 与出口默认路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-pat/branch-pat" title="PAT · 分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？">ACL 与 NAT 重载</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　NAT　·　[简中](#zh)

## PAT

How do three branch subnets share one outside address? The lab shows an ACL selecting the source subnets and a NAT rule using overload on the outgoing interface.

<details>
<summary>Contents · 5 questions</summary>

- [When three branch subnets share an outside address, what do the ACL and overload setting each do?](#en-branch-pat)
- [When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?](#en-nat-acl-view)
- [The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?](#en-public-endpoint)
- [R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?](#en-branch-prefixes)
- [Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?](#en-branch-return)

</details>

<a name="en-branch-pat"></a>

### 01　When three branch subnets share an outside address, what do the ACL and overload setting each do?

The lab uses three loopback interfaces to represent the branch networks. Page 13 marks those interfaces as inside and the link to headquarters as outside. ACL 1 selects traffic from 172.20.10.0/24, 172.20.20.0/24 and 172.20.30.0/24 for source translation.

The NAT rule references the list, names the outside interface g0/0/0 and enables overload so all three subnets can share its address. Page 14 then uses ping to test reachability from R1 to the departments at headquarters. R1 receives five out of five replies from 192.168.0.1 and 192.168.1.1, and four out of five from 192.168.0.129 and 192.168.1.129.

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>ACL and NAT overload</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-nat-acl-view"></a>

### 02　When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?

Start with what uses the list. On page 13 a NAT rule references ACL 1 to select three source subnets for translation. On page 14 another ACL is attached to an interface and expresses an access policy.

Page 14 considers restricting the branch subnet 172.20.30.0/24. The example applies ACL 100 outbound and names the 10.0.0.0/24 interconnect as the destination.

The report then asks which address the ACL sees when NAT is also present. In its outbound example, matching the source by private subnet requires seeing it before SNAT rewrites it. In the inbound DNAT discussion, the report considers matching the private destination after translation.

[PDF · Building an enterprise network · pp. 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

<a name="en-public-endpoint"></a>

### 03　The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?

Page 51 records two viewpoints. A uses 192.168.1.10:5000 locally. The coordinator sees 203.0.113.10:32001. B uses 192.168.2.20:6000, which appears to the coordinator as 198.51.100.20:45002. NAT can change both parts of the endpoint.

The coordinator shares the observed endpoints with the peers. Page 55 assigns this external address discovery role to STUN. Whether the two hosts can communicate directly still depends on how their NAT devices handle mapping and filtering.

[PDF · Reflections on SSH · pp. 50–52, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>Reading path　<strong>Discovering an endpoint</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/first-datagram" title="NAT hole punching · B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?">How does a packet get in?</a> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>

---

#### Further reading

<a name="en-branch-prefixes"></a>

### 04　R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?

The plan proposes using loopbacks on R10 to simulate the branch. The configuration on pages 12–13 of the report shows three loopbacks on R1 with the addresses 172.20.10.1/24, 172.20.20.1/24 and 172.20.30.1/24. R1 includes those subnets in OSPF. The notes leave out the 10.0.0.0/24 interconnect to avoid exposing the headquarters routes to the branch.

The default route toward R0 provides the path for traffic initiated at the branch. In the example initiated at headquarters, source NAT on the other end makes the reply destination a directly connected address. The reply in that case needs no default route.

R1 also translates source addresses from the branch. The screenshots show the loopbacks, internal OSPF, the default route, an ACL with NAT overload, and the tests from R1 to the departments at headquarters.

[PDF · Enterprise network plan · pp. 3–5, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>Branch OSPF and default route</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-branch-return"></a>

### 05　Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?

On page 11, 10.0.0.1 belongs to headquarters router R0 and 10.0.0.2 to branch router R1. R0 advertises their 10.0.0.0/24 interconnect into headquarters OSPF. Traffic to .1 reaches R0, which already knows the department networks.

A request to .2 adds a return-path question. R1 must know where to send a reply addressed to the original department host. The report first gives R1 a default route through 10.0.0.1 so it need not learn every headquarters subnet.

The later experiment translates the source to the interconnect address. A reply then goes to a directly connected destination. The plan asks for a design without NAT, while the simulation also tests NAT. The two results rely on different assumptions.

[PDF · Building an enterprise network · pp. 5, 11–13 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=11)

[PDF · Enterprise network plan · pp. 3, 7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>Reading path　<strong>The return path</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/branch-prefixes" title="Static routing · R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?">Branch OSPF and default route</a> → <a href="https://vvangce.github.io/vvangce/#en-note-pat/branch-pat" title="PAT · When three branch subnets share an outside address, what do the ACL and overload setting each do?">ACL and NAT overload</a></sub>
