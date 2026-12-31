<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## 三层交换

企业内网由核心交换机的 SVI 接口充当网关，分支内网由路由器的子接口充当网关。实现 VLAN 间通信后，还要解决不同三层交换机下各部门之间的通信问题。

<details>
<summary>问题目录 · 共 10 问</summary>

- [交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？](#zh-svi-route)
- [同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？](#zh-campus-reach)
- [如何通过调整带宽和 OSPF 的 cost 实现主备路径冗余？](#zh-ospf-cost)
- [到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？](#zh-ospf-trace)
- [网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？](#zh-department-dhcp)
- [DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？](#zh-dhcp-return)
- [分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？](#zh-branch-router)
- [IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？](#zh-pool-size)
- [同一 VLAN 内，交换机是怎样根据 Access 和 Trunk 端口的不同处理 VLAN 标签的？](#zh-access-trunk)
- [ACL 只限制发往财务部门的入站流量，为什么财务部门主动 ping 其他部门也不通了？](#zh-finance-reply)

</details>

<a name="zh-svi-route"></a>

### 01　交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？

Trunk 可以承载多个 VLAN 的流量，不同 VLAN 之间仍然存在二层隔离。《网络搭建实验 2》中，财务部、技术部、管理部和服务器分别划入 VLAN 10、20、30 和 100，四个 VLAN 的网关都配置在核心交换机相应的 SVI 接口上。

在 multiSw1 上进入上述四个 SVI 接口，分别配置所在 VLAN 的默认网关。其中，财务部的网关为 192.168.1.254。启用 ip routing 后，就可以通过三层交换机实现企业内网中的 VLAN 间通信。

《企业网络搭建》第 4 页还写到了这个过程中 SVI 的作用。不同 VLAN 的流量交由 SVI 处理，SVI 将实现二到三层的功能，包括脱去 VLAN 标记，跨 IP 路由，重新封装不同的 VLAN 标记。

分支内网的网关则设置在 R4 的子接口上，由路由器实现单臂路由。

[PDF · 网络搭建实验 2 · 第 4、7、9–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>思考链　<strong>SVI 实现 VLAN 间路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick/branch-router" title="单臂路由 · 分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？">单臂路由与子接口</a></sub>

<a name="zh-campus-reach"></a>

### 02　同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？

IT 部门和财务部门接在 MultiSw0 下，销售部门和后勤部门接在 MultiSw2 下。配置好网关后，两两部门通过三层交换机可进行跨 VLAN 通信，且各部门形成 VLAN 隔离，但各部门尚不能跨三层交换机通信。

要实现四个部门之间跨 VLAN 通信，报告中考虑了两种思路。

一是不在 MultiSw0 和 MultiSw2 上配置 NAT，此时仅将各直连 VLAN 网段通过 OSPF 宣告即可，生成路由后即可通信。另一种是在 MultiSw0 和 MultiSw2 两端尝试配置 SNAT，考虑的是隐藏内部网络拓扑。

鉴于财务部门的敏感性，实验中先尝试了两端 SNAT。对于三层交换机，尝试开启三层口且其他配置均正常后，仍无法配置 ip nat outside，故选用 OSPF 宣告内网网段。

再看第 9 页的 OSPF 路由条目和后勤部门对 IT 部门的连通性测试。MultiSw0 本地直连的网段标记为 C，学习到的销售和后勤部门网段标记为 O。后勤部门主机 ping IT 部门主机，可以正常收到回包。

[PDF · 企业网络搭建 · 第 7–9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="zh-ospf-cost"></a>

### 03　如何通过调整带宽和 OSPF 的 cost 实现主备路径冗余？

计划书和《企业网络搭建》第 5 页的链路冗余需求中，主路径为 R6–R9–R7，备用路径为 R6–R8–R7。主路径的 OSPF 成本较低，优先被选择。

再看第 6 页的「拓扑搭建和上层 OSPF」。这里的主链路为 MultiSw0–MultiSw1–MultiSw2，备用链路为 MultiSw0–R0–MultiSw2。

实验将主链路的 bandwidth 设为 100000，备用链路设为 50000。为了确保主路径优先，主链路的带宽设为备用链路的 2 倍，对应地将主链路 ip ospf cost 设为备用链路的 1/2，即主链路为 10，备用链路为 20。

接下来查看 MultiSw0 学习到的路由条目，使用 traceroute 追踪数据包所经过的路由器。《网络搭建实验 2》也在公网的 R1、R2、R3 之间配置了 OSPF，这里的 10 和 20 则是前一份实验的主备链路配置。

[PDF · 企业内网搭建计划书 · 第 3、6–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · 企业网络搭建 · 第 5–7、17–18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=6)

[PDF · 网络搭建实验 2 · 第 4、12、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=12)

> <sub>思考链　<strong>带宽与 OSPF 代价</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-trace" title="OSPF · 到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？">最远网段的两条等价路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-failure" title="OSPF · 实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？">邻居失效与 OSPF 收敛</a></sub>

<a name="zh-ospf-trace"></a>

### 04　到达最远网段的两条链路开销均为 40，如何用 traceroute 验证是否进行了最短路由？

第 7 页是 MultiSw0 学习到的路由条目。到达最远网段 192.168.12.0/24 有两条路由，下一跳分别为 192.168.10.2、192.168.11.2，图中均为 [110/40]。

下面验证是否进行了最短路由。使用 traceroute 追踪所经过的路由器（下一跳），从 MultiSw0 分别追踪最远端网段的两个接口。

追踪 192.168.12.1，回显中依次出现 192.168.10.2 和 192.168.13.1。追踪 192.168.12.2，回显中只有 192.168.10.2。

报告在这两次追踪结果下写道，「192.168.12.1 是 MultiSw2 的 F0/1 接口，以上结果表明到达该接口首选主路径」，而到达 192.168.12.2 选择备用路径开销最小。

[PDF · 企业网络搭建 · 第 6–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

> <sub>思考链　<strong>最远网段的两条等价路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ospf/ospf-failure" title="OSPF · 实验要求主路径快速收敛，如何调整 OSPF 的 Hello 间隔和 Dead 间隔？">邻居失效与 OSPF 收敛</a></sub>

<a name="zh-department-dhcp"></a>

### 05　网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？

《企业网络搭建》中，由 MultiSw0 和 MultiSw2 完成 DHCP 分发和 VLAN 配置。以 MultiSw0 为例，VLAN 10 的 SVI 接口收到 DHCP 请求后，DHCP 服务器根据该 SVI 接口的 IP 地址判断主机所在网段，使用与之匹配的地址池分配 IP。财务部门因主机数量少且数据敏感，使用静态 IP，以便后续配置防火墙规则和访问控制策略。

《网络搭建实验 2》中，各部门的网关仍然位于核心交换机的 SVI 接口上，DHCP 服务器却位于出口路由器 R1 上。因此需要通过 ip helper-address 指定 DHCP 请求的中继路径，并在 R1 上配置回包路由。

[PDF · 企业网络搭建 · 第 7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · 网络搭建实验 2 · 第 4、7–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>DHCP 分发与中继</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/dhcp-return" title="静态路由 · DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？">DHCP 响应的回包路由</a></sub>

<a name="zh-dhcp-return"></a>

### 06　DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？

《网络搭建实验 2》中，企业内网由出口路由器 R1 完成 DHCP 的分发和出网流量的路由，由核心交换机 multiSw1 完成 VLAN 间路由。

在 R1 的 g0/0 接口上配置 IP 为 192.168.10.1，在 multiSw1 的 f0/1 接口上配置 IP 为 192.168.10.2。配置 ip helper-address 192.168.10.1，用以指定 DHCP 请求的中继路径。再在 R1 上配置到各部门网段的静态路由，下一跳为 192.168.10.2，将所有入网流量和 DHCP 响应转发到 multiSw1。

这段互联地址在报告里有两种写法。第 4、7 页的实训任务写的是 192.168.10.0/30，第 10 页的配置说明写的是 192.168.10.1/24 和 192.168.10.2/24。

接下来在 R1 上开启 DHCP 服务，配置各 VLAN 的地址池，排除各网段的 .1 至 .100 作为保留地址，从 .101 开始分配。服务器手动配置静态 IP。第 11 页的截图中，财务部主机自动获取的 IP 为 192.168.1.101，子网掩码为 255.255.255.0，默认网关为 192.168.1.254。

[PDF · 网络搭建实验 2 · 第 4、7、9–11、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

#### 延伸阅读

<a name="zh-branch-router"></a>

### 07　分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？

企业内网使用三层交换机的 SVI 接口实现 VLAN 间通信，下面在分支网络中使用单臂路由实现跨 VLAN 通信。分支的核心交换机 multiSw2 只承担二层转发功能，由 R4 路由器承担 VLAN 间路由和出网流量的路由。

PC7、PC8 分别位于 VLAN 70 和 VLAN 80。在 multiSw2 的上联接口上配置 Trunk，在接入接口上配置 Access，将 70 和 80 网段分别划入 VLAN 70 和 VLAN 80。

配置 R4 的子接口 g0/1.10 和 g0/1.20，分别配置 encapsulation dot1q 70 和 encapsulation dot1q 80，使其响应来自指定 VLAN 的 802.1Q 封装流量。

将两个子接口的 IP 分别配置为所在 VLAN 的默认网关 192.168.70.254 和 192.168.80.254，再启用物理接口 g0/1。此时分支内网主机之间可实现跨 VLAN 通信。

[PDF · 网络搭建实验 2 · 第 5、7、9–10、14–15 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="zh-pool-size"></a>

### 08　IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？

第 4 页将 IT 部门划入 VLAN 10，网段为 192.168.0.0/25，网关为 192.168.0.126。第 7 页以 MultiSw0 为例，配置 DHCP 时写的是「设子网掩码为 26 位，网段为 192.168.0.0 的地址池」。

再看第 8 页的配置截图。进入 dep_IT 地址池后，配置的是 network 192.168.0.0 255.255.255.128，默认网关为 192.168.0.126。进入 VLAN 10 的 SVI 接口，配置的是 ip add 192.168.0.126 255.255.255.128。

截图中地址池和 VLAN 10 的 SVI 接口使用的子网掩码均为 255.255.255.128，即 /25，与第 4 页的网段划分一致。

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

<a name="zh-access-trunk"></a>

### 09　同一 VLAN 内，交换机是怎样根据 Access 和 Trunk 端口的不同处理 VLAN 标签的？

《网络搭建实验 2》中，在 Sw1、Sw2、Sw3 和 Sw4 的主机接入接口上配置 Access，两台主机为一个部门，分配到同一 VLAN。在与核心交换机 multiSw1 相连的接口上配置 Trunk。

再看《企业网络搭建》第 4–5 页。三层交换机会在二层物理接口接收 802.1Q 帧或普通以太网未标记帧。同一 VLAN（本征 VLAN 除外）时，视源和目的端口 Access/Trunk 状态进行二层转发、添加、去除 VLAN 标签。两端均为 Trunk 时，转发时保留标签。

第 5 页又单独写到了「当接收普通以太网未标记帧时」。报告按源端口和目的端口列了四种情况。

Access 到 Trunk，原文写的是「将未标记帧划入本征 VLAN」。Access 到 Access，直接转发未标记帧。

Trunk 到 Access，按本征 VLAN 所在 VLAN 进行转发。Trunk 到 Trunk，原文写的是「转发时保留标签」。

不同 VLAN 之间的通信则交由 SVI 处理。

[PDF · 企业网络搭建 · 第 4–5 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · 网络搭建实验 2 · 第 9–10 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>Access 与 Trunk</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-svi/svi-route" title="SVI · 交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？">SVI 实现 VLAN 间路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick/branch-router" title="单臂路由 · 分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？">单臂路由与子接口</a></sub>

<a name="zh-finance-reply"></a>

### 10　ACL 只限制发往财务部门的入站流量，为什么财务部门主动 ping 其他部门也不通了？

正常来说，配置 VLAN 已经实现了局域网的隔离。但因为上面配置了 VLAN 间路由，实现了四部门的相互通信，再次实现外部主机对财务部门隔离的方法是定义 ACL 规则。即不对财务部门的出站流量进行限制，仅对入站流量进行限制。

这会产生一个问题。财务部门主机尝试 ping 其他部门主机时，可以正常发送 ICMP 数据包，但回包因其目的地址为财务部门网段而被阻止。

因此，尝试额外定义一条 ACL 规则，允许向财务部门主机发送 ICMP 回包（echo-reply）。这条规则应放在阻止规则前，优先匹配该条目。此时财务部门主机可以通过 ICMP 测试与其他各部门的连通性，但其他各部门无法测试与财务部门的连通性。

再将回包限制去掉，即匹配所有 ICMP 入站流量，不论该流量是否为 ICMP 回包。第 16 页最后两张图是两部门相互进行连通性测试的结果。此处仅展示了 ICMP 报文的通过。

对照第 15–16 页，正文举例用的是 192.168.10.0 0.0.0.255。第 16 页左上角的配置图中，echo-reply 和 deny 两条规则写的是 192.168.1.0 0.0.0.31。

[PDF · 企业网络搭建 · 第 8–9、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## Layer 3 switching

The main network uses SVIs on the core switch as gateways. The branch uses router subinterfaces. Another lab connects departments served by different layer 3 switches.

<details>
<summary>Contents · 10 questions</summary>

- [If switches are linked by trunks, why does traffic between departments still need an SVI gateway?](#en-svi-route)
- [Why can departments on one layer-3 switch communicate while departments on different switches still cannot?](#en-campus-reach)
- [When two OSPF paths can reach one subnet, how do the design’s primary and backup links translate into interface costs?](#en-ospf-cost)
- [With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?](#en-ospf-trace)
- [Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?](#en-department-dhcp)
- [Once the core relays a DHCP request to R1, how does the reply reach the department subnet?](#en-dhcp-return)
- [How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?](#en-branch-router)
- [The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?](#en-pool-size)
- [How do access and trunk ports handle VLAN tags when forwarding within a VLAN?](#en-access-trunk)
- [Why did a Finance-initiated ping fail after an ACL was added between already separate VLANs?](#en-finance-reply)

</details>

<a name="en-svi-route"></a>

### 01　If switches are linked by trunks, why does traffic between departments still need an SVI gateway?

A trunk carries frames for multiple VLANs while preserving their separate layer 2 domains. The integrated lab places Finance, Engineering, Management and Servers in VLANs 10, 20, 30 and 100. Each VLAN gets a switched virtual interface, or SVI, on the core switch.

In the lab, each of the four SVIs on multiSw1 has the gateway address of its VLAN. The Finance gateway, for example, is 192.168.1.254. Enabling ip routing lets the core switch route packets between VLANs.

Page 4 of the enterprise network report describes removing a VLAN tag, routing the IP packet and encapsulating it again. In the branch, router R4 handles inter-VLAN routing through subinterfaces on a single physical link.

[PDF · Networking lab 2 · pp. 4, 7, 9–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>Reading path　<strong>Routing with SVIs</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-router-on-a-stick/branch-router" title="Router-on-a-stick · How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?">Router subinterfaces</a></sub>

<a name="en-campus-reach"></a>

### 02　Why can departments on one layer-3 switch communicate while departments on different switches still cannot?

Page 8 first tests two local pairs. IT and Finance share MultiSw0, while Sales and Logistics share MultiSw2. The two departments under each switch can communicate with one another, but the four departments cannot yet communicate across the two switches.

Page 9 considers two approaches, advertising the directly connected VLAN networks through OSPF or using source NAT at both ends. To hide the internal topology, the lab first tried source NAT at both ends but could not complete the required NAT outside interface configuration on the simulated switches. The lab advertised the connected department networks through OSPF instead.

On page 9, MultiSw0 shows C for local VLANs and O for the remote Sales and Logistics prefixes. A neighboring test shows replies from the IT host reaching Logistics.

[PDF · Building an enterprise network · pp. 7–9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

<a name="en-ospf-cost"></a>

### 03　When two OSPF paths can reach one subnet, how do the design’s primary and backup links translate into interface costs?

In the plan and in the requirements on page 5 of the report, R6 reaches R7 through R9 on the primary path and R8 on the backup. On page 6 of the simulation report, MultiSw0 and MultiSw2 are the endpoints. The alternatives run through MultiSw1 and R0 respectively.

The report sets the primary and backup bandwidth parameters to 100000 and 50000. With twice the bandwidth on the primary links, the lab assigns them half the interface cost, 10 on the primary and 20 on the backup. It then checks the routing table and runs traceroute on MultiSw0.

A separate lab uses OSPF between R1, R2 and R3 on its simulated public network. The particular 10/20 primary and backup costs belong to the first report.

[PDF · Enterprise network plan · pp. 3, 6–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

[PDF · Building an enterprise network · pp. 5–7, 17–18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=6)

[PDF · Networking lab 2 · pp. 4, 12, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=12)

> <sub>Reading path　<strong>Bandwidth and OSPF cost</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-trace" title="OSPF · With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?">Equal-cost next hops</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-failure" title="OSPF · How did the lab propose to make OSPF detect a lost neighbor sooner?">Neighbor loss and convergence</a></sub>

<a name="en-ospf-trace"></a>

### 04　With both routes to the far subnet at a cost of 40, how did the lab check the paths to its two interfaces?

The table learned by MultiSw0 on page 7 has two routes to 192.168.12.0/24, one via 192.168.10.2 and one via 192.168.11.2. Both display [110/40].

The report then runs traceroute from MultiSw0 to the interfaces at the two ends of the subnet. For 192.168.12.1 the output lists 192.168.10.2 and then 192.168.13.1. For 192.168.12.2 it lists only 192.168.10.2.

The text below the two traces identifies 192.168.12.1 as F0/1 on MultiSw2. It describes the primary path as preferred for that interface and the backup as the lower-cost path to 192.168.12.2.

[PDF · Building an enterprise network · pp. 6–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=7)

> <sub>Reading path　<strong>Equal-cost next hops</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ospf/ospf-failure" title="OSPF · How did the lab propose to make OSPF detect a lost neighbor sooner?">Neighbor loss and convergence</a></sub>

<a name="en-department-dhcp"></a>

### 05　Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?

In the enterprise network report, MultiSw0 and MultiSw2 serve as gateways and DHCP servers. For IT, the switch uses the IP of the VLAN 10 SVI that received the request to identify the subnet and select its pool. Finance uses static addresses because it has few hosts and handles sensitive data. The report links that choice to later firewall and access control rules.

In networking lab 2, the core switch hosts the gateways and the edge router R1 maintains the pools. The core uses ip helper-address to relay requests to R1. R1 also has routes back to the department subnets.

[PDF · Building an enterprise network · pp. 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · Networking lab 2 · pp. 4, 7–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>Local DHCP and relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/dhcp-return" title="Static routing · Once the core relays a DHCP request to R1, how does the reply reach the department subnet?">The return route</a></sub>

<a name="en-dhcp-return"></a>

### 06　Once the core relays a DHCP request to R1, how does the reply reach the department subnet?

The core switch relays the request to 192.168.10.1 on R1. On R1, each department subnet has a static route via the core at 192.168.10.2. Page 10 explicitly includes DHCP replies in the traffic returned along these routes.

Pages 4 and 7 specify 192.168.10.0/30 for the link between the router and switch. The procedure on page 10 gives 192.168.10.1/24 on R1 g0/0 and 192.168.10.2/24 on multiSw1 f0/1.

Finance, Engineering and Management each reserve .1 through .100. The server has a static address. The Finance client on page 11 received 192.168.1.101, a mask of 255.255.255.0 and gateway 192.168.1.254.

[PDF · Networking lab 2 · pp. 4, 7, 9–11, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

#### Further reading

<a name="en-branch-router"></a>

### 07　How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?

PC7 is in VLAN 70 and PC8 in VLAN 80. The branch switch handles layer 2 forwarding. It uses access ports for the hosts and a trunk to R4, allowing frames from both VLANs to reach one physical router interface.

Subinterface g0/1.10 uses dot1q 70 and g0/1.20 uses dot1q 80. The encapsulation identifies each VLAN.

The gateways are 192.168.70.254 and 192.168.80.254. With the physical interface g0/1 enabled, the two branch hosts can communicate across VLANs.

[PDF · Networking lab 2 · pp. 5, 7, 9–10, 14–15 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="en-pool-size"></a>

### 08　The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?

Two entries in the screenshot on page 8 agree. The IT pool uses 255.255.255.128 and the VLAN 10 SVI uses 192.168.0.126 with that same mask. Both are /25, matching the plan on page 4.

The procedure on page 7 says 26 bits. The plan on page 4 and the configuration on page 8 agree on a /25, with room for 125 IT hosts and their gateway.

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

<a name="en-access-trunk"></a>

### 09　How do access and trunk ports handle VLAN tags when forwarding within a VLAN?

In networking lab 2, the host-facing ports on Sw1 through Sw4 are access ports. The two hosts in a department belong to the same VLAN. The links to the core switch multiSw1 use trunk ports.

Pages 4–5 of the enterprise report describe a switch receiving an 802.1Q frame or an untagged Ethernet frame. Within the same VLAN, apart from the native VLAN, adding or removing a tag depends on the source and destination port types. A frame sent between two trunk ports retains its tag.

In its discussion of untagged Ethernet frames, page 5 lists four combinations of source and destination ports.

For access to trunk, the report says to assign the untagged frame to the native VLAN. For access to access, it says to forward the untagged frame directly.

For trunk to access, the report describes forwarding according to the native VLAN. For trunk to trunk, the report says to retain the tag when forwarding.

Traffic between different VLANs goes to an SVI.

[PDF · Building an enterprise network · pp. 4–5 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · Networking lab 2 · pp. 9–10 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>VLANs on a trunk</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-svi/svi-route" title="SVI · If switches are linked by trunks, why does traffic between departments still need an SVI gateway?">Routing with SVIs</a> → <a href="https://vvangce.github.io/vvangce/#en-note-router-on-a-stick/branch-router" title="Router-on-a-stick · How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?">Router subinterfaces</a></sub>

<a name="en-finance-reply"></a>

### 10　Why did a Finance-initiated ping fail after an ACL was added between already separate VLANs?

After inter-VLAN routing is enabled, Finance can send an Echo Request to another department. Its Echo Reply comes back with a Finance destination. A broad rule denying all traffic to Finance therefore blocks the reply Finance is waiting for.

Pages 15–16 first place an Echo Reply exception ahead of the deny rule. Finance can then receive responses to its own pings while new inbound Echo Requests are still restricted. The example broadens the permit to ICMP before showing successful pings in both directions.

This tests ICMP direction and rule order. The sample lines in the text use 192.168.10.0 0.0.0.255. In the upper-left screenshot on page 16, both the echo-reply and deny entries use 192.168.1.0 0.0.0.31.

[PDF · Building an enterprise network · pp. 8–9, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)
