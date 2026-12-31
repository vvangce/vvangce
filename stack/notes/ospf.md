<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## OSPF

通过调整接口带宽和 cost 实现主备路径冗余，再查看 MultiSw0 学习到的路由条目，使用 traceroute 追踪到达最远网段两端接口所经过的路由器。

<details>
<summary>问题目录 · 共 6 问</summary>

- [同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？](#zh-campus-reach)
- [如何通过调整带宽和 OSPF 的 cost 实现主备路径冗余？](#zh-ospf-cost)
- [到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？](#zh-ospf-trace)
- [实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？](#zh-ospf-failure)
- [主公司内网主机可以 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？](#zh-branch-return)
- [R1 用三个回环接口模拟分公司内网，为什么只宣告这三个网段，不将 10.0.0.0/24 加入 OSPF？](#zh-branch-prefixes)

</details>

<a name="zh-campus-reach"></a>

### 01　同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？

IT 部门和财务部门接在 MultiSw0 下，销售部门和后勤部门接在 MultiSw2 下。配置好网关后，两两部门通过三层交换机可进行跨 VLAN 通信，且各部门形成 VLAN 隔离，但各部门尚不能跨三层交换机通信。

要实现四个部门之间跨 VLAN 通信，报告中考虑了两种思路。

一是不在 MultiSw0 和 MultiSw2 上配置 NAT，此时仅将各直连 VLAN 网段通过 OSPF 宣告即可，生成路由后即可通信。另一种是在 MultiSw0 和 MultiSw2 两端尝试配置 SNAT，考虑的是隐藏内部网络拓扑。

鉴于财务部门的敏感性，实验中先尝试了两端 SNAT。对于三层交换机，尝试开启三层口且其他配置均正常后，仍无法配置 ip nat outside，故选用 OSPF 宣告内网网段。

再看第 9 页的 OSPF 路由条目和后勤部门对 IT 部门的连通性测试。MultiSw0 本地直连的网段标记为 C，学习到的销售和后勤部门网段标记为 O。后勤部门主机 ping IT 部门主机，可以正常收到回包。

[PDF · 企业网络搭建 · 第 7–9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="zh-ospf-cost"></a>

### 02　如何通过调整带宽和 OSPF 的 cost 实现主备路径冗余？

计划书和《企业网络搭建》第 5 页的链路冗余需求中，主路径为 R6–R9–R7，备用路径为 R6–R8–R7。主路径的 OSPF 成本较低，优先被选择。

再看第 6 页的「拓扑搭建和上层 OSPF」。这里的主链路为 MultiSw0–MultiSw1–MultiSw2，备用链路为 MultiSw0–R0–MultiSw2。

实验将主链路的 bandwidth 设为 100000，备用链路设为 50000。为了确保主路径优先，主链路的带宽设为备用链路的 2 倍，对应地将主链路 ip ospf cost 设为备用链路的 1/2，即主链路为 10，备用链路为 20。

接下来查看 MultiSw0 学习到的路由条目，使用 traceroute 追踪数据包所经过的路由器。《网络搭建实验 2》也在公网的 R1、R2、R3 之间配置了 OSPF，这里的 10 和 20 则是前一份实验的主备链路配置。

[PDF · 企业内网搭建计划书 · 第 3、6–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · 企业网络搭建 · 第 5–7、17–18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=6)

[PDF · 网络搭建实验 2 · 第 4、12、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=12)

> <sub>思考链　<strong>带宽与 OSPF 代价</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-trace" title="OSPF · 到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？">最远网段的两条等价路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-failure" title="OSPF · 实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？">邻居失效与 OSPF 收敛</a></sub>

<a name="zh-ospf-trace"></a>

### 03　到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？

第 7 页是 MultiSw0 学习到的路由条目。到达最远网段 192.168.12.0/24 有两条路由，下一跳分别为 192.168.10.2、192.168.11.2，图中均为 [110/40]。

下面验证是否进行了最短路由。使用 traceroute 追踪所经过的路由器（下一跳），从 MultiSw0 分别追踪最远端网段的两个接口。

追踪 192.168.12.1，回显中依次出现 192.168.10.2 和 192.168.13.1。追踪 192.168.12.2，回显中只有 192.168.10.2。

报告在这两次追踪结果下写道，「192.168.12.1 是 MultiSw2 的 F0/1 接口，以上结果表明到达该接口首选主路径」，而到达 192.168.12.2 选择备用路径开销最小。

[PDF · 企业网络搭建 · 第 6–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

> <sub>思考链　<strong>最远网段的两条等价路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-failure" title="OSPF · 实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？">邻居失效与 OSPF 收敛</a></sub>

<a name="zh-ospf-failure"></a>

### 04　实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？

计划书中要求主路径出现故障时及时切换到备用路径，并在整体联调时模拟突发链路故障。为实现快速收敛，《企业网络搭建》第 7 页提出缩短 Hello 报文的发送间隔及邻居失效的判定时间。

通过 ip ospf hello-interval 1 将 Hello 报文的发送间隔设为 1 秒，通过 ip ospf dead-interval 3 将邻居失效的判定时间设为 3 秒。如果在 deadline 时没有收到邻居的 Hello 包，则认为邻居失效，触发路由重新计算，网络重新收敛。

[PDF · 企业内网搭建计划书 · 第 3、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=8)

[PDF · 企业网络搭建 · 第 5–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

---

#### 延伸阅读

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

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## OSPF

The lab sets bandwidth and OSPF costs for primary and backup paths, then checks the routes on MultiSw0 and traces packets to both ends of the farthest subnet.

<details>
<summary>Contents · 6 questions</summary>

- [Why can departments on one layer-3 switch communicate while departments on different switches still cannot?](#en-campus-reach)
- [When two OSPF paths can reach one subnet, how do the design’s primary and backup links translate into interface costs?](#en-ospf-cost)
- [With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?](#en-ospf-trace)
- [How did the lab propose to make OSPF detect a lost neighbor sooner?](#en-ospf-failure)
- [Why can headquarters ping the near end at 10.0.0.1 but still get no reply from 10.0.0.2?](#en-branch-return)
- [R1 simulates three branch networks. Which belong in branch OSPF, and when is the default route used?](#en-branch-prefixes)

</details>

<a name="en-campus-reach"></a>

### 01　Why can departments on one layer-3 switch communicate while departments on different switches still cannot?

Page 8 first tests two local pairs. IT and Finance share MultiSw0, while Sales and Logistics share MultiSw2. The two departments under each switch can communicate with one another, but the four departments cannot yet communicate across the two switches.

Page 9 considers two approaches, advertising the directly connected VLAN networks through OSPF or using source NAT at both ends. To hide the internal topology, the lab first tried source NAT at both ends but could not complete the required NAT outside interface configuration on the simulated switches. The lab advertised the connected department networks through OSPF instead.

On page 9, MultiSw0 shows C for local VLANs and O for the remote Sales and Logistics prefixes. A neighboring test shows replies from the IT host reaching Logistics.

[PDF · Building an enterprise network · pp. 7–9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="en-ospf-cost"></a>

### 02　When two OSPF paths can reach one subnet, how do the design’s primary and backup links translate into interface costs?

In the plan and in the requirements on page 5 of the report, R6 reaches R7 through R9 on the primary path and R8 on the backup. On page 6 of the simulation report, MultiSw0 and MultiSw2 are the endpoints. The alternatives run through MultiSw1 and R0 respectively.

The report sets the primary and backup bandwidth parameters to 100000 and 50000. With twice the bandwidth on the primary links, the lab assigns them half the interface cost, 10 on the primary and 20 on the backup. It then checks the routing table and runs traceroute on MultiSw0.

A separate lab uses OSPF between R1, R2 and R3 on its simulated public network. The particular 10/20 primary and backup costs belong to the first report.

[PDF · Enterprise network plan · pp. 3, 6–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · Building an enterprise network · pp. 5–7, 17–18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=6)

[PDF · Networking lab 2 · pp. 4, 12, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=12)

> <sub>Reading path　<strong>Bandwidth and OSPF cost</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-trace" title="OSPF · With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?">Equal-cost next hops</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-failure" title="OSPF · How did the lab propose to make OSPF detect a lost neighbor sooner?">Neighbor loss and convergence</a></sub>

<a name="en-ospf-trace"></a>

### 03　With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?

The table learned by MultiSw0 on page 7 has two routes to 192.168.12.0/24, one via 192.168.10.2 and one via 192.168.11.2. Both display [110/40].

The report then runs traceroute from MultiSw0 to the interfaces at the two ends of the subnet. For 192.168.12.1 the output lists 192.168.10.2 and then 192.168.13.1. For 192.168.12.2 it lists only 192.168.10.2.

The text below the two traces identifies 192.168.12.1 as F0/1 on MultiSw2. It describes the primary path as preferred for that interface and the backup as the lower-cost path to 192.168.12.2.

[PDF · Building an enterprise network · pp. 6–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

> <sub>Reading path　<strong>Equal-cost next hops</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-failure" title="OSPF · How did the lab propose to make OSPF detect a lost neighbor sooner?">Neighbor loss and convergence</a></sub>

<a name="en-ospf-failure"></a>

### 04　How did the lab propose to make OSPF detect a lost neighbor sooner?

The plan calls for a prompt switch to the backup path when the primary fails and includes a simulated link failure in acceptance testing. Page 7 of the report focuses on the Hello packets exchanged between neighbors.

The proposal sets the Hello interval to one second and the dead interval to three seconds. If no Hello arrives before that interval expires, the device declares the neighbor down and triggers route recalculation so the network can converge again.

[PDF · Enterprise network plan · pp. 3, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=8)

[PDF · Building an enterprise network · pp. 5–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

---

#### Further reading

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
