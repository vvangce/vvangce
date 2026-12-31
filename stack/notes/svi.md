<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## SVI

三层交换机的 SVI 接口可以作为相应 VLAN 的网关。配置 VLAN 间路由后，再看 DHCP 服务器是怎样根据 SVI 接口的 IP 地址判断主机所在网段的。

<details>
<summary>问题目录 · 共 9 问</summary>

- [交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？](#zh-svi-route)
- [网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？](#zh-department-dhcp)
- [DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？](#zh-dhcp-return)
- [IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？](#zh-pool-size)
- [同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？](#zh-campus-reach)
- [分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？](#zh-branch-router)
- [如何根据各部门的主机数量划分 IP 网段和 VLAN？](#zh-vlsm-budget)
- [如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？](#zh-management-access)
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

<a name="zh-department-dhcp"></a>

### 02　网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？

《企业网络搭建》中，由 MultiSw0 和 MultiSw2 完成 DHCP 分发和 VLAN 配置。以 MultiSw0 为例，VLAN 10 的 SVI 接口收到 DHCP 请求后，DHCP 服务器根据该 SVI 接口的 IP 地址判断主机所在网段，使用与之匹配的地址池分配 IP。财务部门因主机数量少且数据敏感，使用静态 IP，以便后续配置防火墙规则和访问控制策略。

《网络搭建实验 2》中，各部门的网关仍然位于核心交换机的 SVI 接口上，DHCP 服务器却位于出口路由器 R1 上。因此需要通过 ip helper-address 指定 DHCP 请求的中继路径，并在 R1 上配置回包路由。

[PDF · 企业网络搭建 · 第 7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · 网络搭建实验 2 · 第 4、7–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>DHCP 分发与中继</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/dhcp-return" title="静态路由 · DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？">DHCP 响应的回包路由</a></sub>

<a name="zh-dhcp-return"></a>

### 03　DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？

《网络搭建实验 2》中，企业内网由出口路由器 R1 完成 DHCP 的分发和出网流量的路由，由核心交换机 multiSw1 完成 VLAN 间路由。

在 R1 的 g0/0 接口上配置 IP 为 192.168.10.1，在 multiSw1 的 f0/1 接口上配置 IP 为 192.168.10.2。配置 ip helper-address 192.168.10.1，用以指定 DHCP 请求的中继路径。再在 R1 上配置到各部门网段的静态路由，下一跳为 192.168.10.2，将所有入网流量和 DHCP 响应转发到 multiSw1。

这段互联地址在报告里有两种写法。第 4、7 页的实训任务写的是 192.168.10.0/30，第 10 页的配置说明写的是 192.168.10.1/24 和 192.168.10.2/24。

接下来在 R1 上开启 DHCP 服务，配置各 VLAN 的地址池，排除各网段的 .1 至 .100 作为保留地址，从 .101 开始分配。服务器手动配置静态 IP。第 11 页的截图中，财务部主机自动获取的 IP 为 192.168.1.101，子网掩码为 255.255.255.0，默认网关为 192.168.1.254。

[PDF · 网络搭建实验 2 · 第 4、7、9–11、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="zh-pool-size"></a>

### 04　IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？

第 4 页将 IT 部门划入 VLAN 10，网段为 192.168.0.0/25，网关为 192.168.0.126。第 7 页以 MultiSw0 为例，配置 DHCP 时写的是「设子网掩码为 26 位，网段为 192.168.0.0 的地址池」。

再看第 8 页的配置截图。进入 dep_IT 地址池后，配置的是 network 192.168.0.0 255.255.255.128，默认网关为 192.168.0.126。进入 VLAN 10 的 SVI 接口，配置的是 ip add 192.168.0.126 255.255.255.128。

截图中地址池和 VLAN 10 的 SVI 接口使用的子网掩码均为 255.255.255.128，即 /25，与第 4 页的网段划分一致。

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

<a name="zh-campus-reach"></a>

### 05　同一台三层交换机下的部门已经可以跨 VLAN 通信，为什么四个部门之间还不能互通？

IT 部门和财务部门接在 MultiSw0 下，销售部门和后勤部门接在 MultiSw2 下。配置好网关后，两两部门通过三层交换机可进行跨 VLAN 通信，且各部门形成 VLAN 隔离，但各部门尚不能跨三层交换机通信。

要实现四个部门之间跨 VLAN 通信，报告中考虑了两种思路。

一是不在 MultiSw0 和 MultiSw2 上配置 NAT，此时仅将各直连 VLAN 网段通过 OSPF 宣告即可，生成路由后即可通信。另一种是在 MultiSw0 和 MultiSw2 两端尝试配置 SNAT，考虑的是隐藏内部网络拓扑。

鉴于财务部门的敏感性，实验中先尝试了两端 SNAT。对于三层交换机，尝试开启三层口且其他配置均正常后，仍无法配置 ip nat outside，故选用 OSPF 宣告内网网段。

再看第 9 页的 OSPF 路由条目和后勤部门对 IT 部门的连通性测试。MultiSw0 本地直连的网段标记为 C，学习到的销售和后勤部门网段标记为 O。后勤部门主机 ping IT 部门主机，可以正常收到回包。

[PDF · 企业网络搭建 · 第 7–9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

---

#### 延伸阅读

<a name="zh-branch-router"></a>

### 06　分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？

企业内网使用三层交换机的 SVI 接口实现 VLAN 间通信，下面在分支网络中使用单臂路由实现跨 VLAN 通信。分支的核心交换机 multiSw2 只承担二层转发功能，由 R4 路由器承担 VLAN 间路由和出网流量的路由。

PC7、PC8 分别位于 VLAN 70 和 VLAN 80。在 multiSw2 的上联接口上配置 Trunk，在接入接口上配置 Access，将 70 和 80 网段分别划入 VLAN 70 和 VLAN 80。

配置 R4 的子接口 g0/1.10 和 g0/1.20，分别配置 encapsulation dot1q 70 和 encapsulation dot1q 80，使其响应来自指定 VLAN 的 802.1Q 封装流量。

将两个子接口的 IP 分别配置为所在 VLAN 的默认网关 192.168.70.254 和 192.168.80.254，再启用物理接口 g0/1。此时分支内网主机之间可实现跨 VLAN 通信。

[PDF · 网络搭建实验 2 · 第 5、7、9–10、14–15 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="zh-vlsm-budget"></a>

### 07　如何根据各部门的主机数量划分 IP 网段和 VLAN？

首先明确各部门主机数量和通信需求。《企业内网搭建计划书》中，部门的网络划分从 192.168.0.0/16 开始。《企业网络搭建》第 4 页写的是从 192.168.0.0/24 开始划分，下面按这一页的「部门隔离与通信」和「网关配置需求」来列。

IT 部门主机数量为 125 台。为满足最大主机需求的最小地址占用，该网段需要占用 7 个末尾二进制位，划入 VLAN 10。部门 IP 网段为 192.168.0.0/25，可用 IP 范围为 192.168.0.1 至 192.168.0.126，网关为 192.168.0.126。

财务部门主机数为 15 台，需要占用 5 个末尾二进制位，划入 VLAN 20。网段为 192.168.1.0/27，可用 IP 范围为 192.168.1.1 至 192.168.1.30，网关为 192.168.1.30。

销售部门主机数为 63 台，同样需要占用 7 个末尾二进制位，划入 VLAN 30。网段为 192.168.0.128/25，可用 IP 范围为 192.168.0.129 至 192.168.0.254，网关为 192.168.0.254。

后勤部门主机数为 31 台，需要占用 6 个末尾二进制位，划入 VLAN 40。网段为 192.168.1.128/26，可用 IP 范围为 192.168.1.129 至 192.168.1.190，网关为 192.168.1.190。

再看第 6 页的拓扑图，后勤主机下方标的是 192.168.1.32/26，和第 4 页写的 192.168.1.128/26 不同。

[PDF · 企业网络搭建 · 第 4、6–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · 企业内网搭建计划书 · 第 2–5 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>思考链　<strong>四个部门的网段划分</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-svi/pool-size" title="SVI · IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？">DHCP 地址池与 SVI</a></sub>

<a name="zh-management-access"></a>

### 08　如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？

《企业内网搭建计划书》中由 IT 部门远程运维 R8。《企业网络搭建》中以 R0 为例，要求启用 SSH 远程访问并禁用 Telnet，通过配置 ACL 允许 IT 部门的主机访问 R0 的远程管理接口。

在 R0 上配置域名和主机名，生成 RSA 密钥，创建本地管理用户，启用 SSH 版本 2。在远程连接线路中仅允许 SSH 连接，并将只允许 192.168.0.0/25 通过的 ACL 应用到 VTY 线路上。

第 10 页写道，「IT 部门某主机通过 SSH 远程登录，而 Telnet 的访问被拒绝」。看同页的命令行，退出 SSH 后，再用 Telnet 访问 192.168.10.2，先显示 Open，随后显示「Connection to 192.168.10.2 closed by foreign host」。

《网络搭建实验 2》中的要求是允许管理部门通过 Telnet 管理内网设备。为管理流量划分 VLAN 99，在核心交换机上配置 VLAN 99 的 SVI 接口，地址为 192.168.99.100。ACL 仅允许管理部门的 192.168.3.0/24 网段访问。

第 11 页的截图中，PC3 可以 ping 通 192.168.99.100，但使用 Telnet 访问时显示「Connection refused by remote host」。PC5 则可以正常登录核心交换机。

[PDF · 企业内网搭建计划书 · 第 3、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · 企业网络搭建 · 第 5、9–10、18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · 网络搭建实验 2 · 第 4、11 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="zh-finance-reply"></a>

### 09　ACL 只限制发往财务部门的入站流量，为什么财务部门主动 ping 其他部门也不通了？

正常来说，配置 VLAN 已经实现了局域网的隔离。但因为上面配置了 VLAN 间路由，实现了四部门的相互通信，再次实现外部主机对财务部门隔离的方法是定义 ACL 规则。即不对财务部门的出站流量进行限制，仅对入站流量进行限制。

这会产生一个问题。财务部门主机尝试 ping 其他部门主机时，可以正常发送 ICMP 数据包，但回包因其目的地址为财务部门网段而被阻止。

因此，尝试额外定义一条 ACL 规则，允许向财务部门主机发送 ICMP 回包（echo-reply）。这条规则应放在阻止规则前，优先匹配该条目。此时财务部门主机可以通过 ICMP 测试与其他各部门的连通性，但其他各部门无法测试与财务部门的连通性。

再将回包限制去掉，即匹配所有 ICMP 入站流量，不论该流量是否为 ICMP 回包。第 16 页最后两张图是两部门相互进行连通性测试的结果。此处仅展示了 ICMP 报文的通过。

对照第 15–16 页，正文举例用的是 192.168.10.0 0.0.0.255。第 16 页左上角的配置图中，echo-reply 和 deny 两条规则写的是 192.168.1.0 0.0.0.31。

[PDF · 企业网络搭建 · 第 8–9、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## SVI

A host plugs into a physical port, yet its gateway can be a virtual interface for the VLAN. Two labs also use that interface to select a local address pool or relay a DHCP request.

<details>
<summary>Contents · 9 questions</summary>

- [If switches are linked by trunks, why does traffic between departments still need an SVI gateway?](#en-svi-route)
- [Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?](#en-department-dhcp)
- [Once the core relays a DHCP request to R1, how does the reply reach the department subnet?](#en-dhcp-return)
- [The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?](#en-pool-size)
- [Why can departments on one layer-3 switch communicate while departments on different switches still cannot?](#en-campus-reach)
- [How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?](#en-branch-router)
- [How did the report divide addresses and VLANs among four departments with different host counts?](#en-vlsm-budget)
- [If a management PC can reach a router, why check both the login protocol and its source?](#en-management-access)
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

<a name="en-department-dhcp"></a>

### 02　Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?

In the enterprise network report, MultiSw0 and MultiSw2 serve as gateways and DHCP servers. For IT, the switch uses the IP of the VLAN 10 SVI that received the request to identify the subnet and select its pool. Finance uses static addresses because it has few hosts and handles sensitive data. The report links that choice to later firewall and access control rules.

In networking lab 2, the core switch hosts the gateways and the edge router R1 maintains the pools. The core uses ip helper-address to relay requests to R1. R1 also has routes back to the department subnets.

[PDF · Building an enterprise network · pp. 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · Networking lab 2 · pp. 4, 7–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>Local DHCP and relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/dhcp-return" title="Static routing · Once the core relays a DHCP request to R1, how does the reply reach the department subnet?">The return route</a></sub>

<a name="en-dhcp-return"></a>

### 03　Once the core relays a DHCP request to R1, how does the reply reach the department subnet?

The core switch relays the request to 192.168.10.1 on R1. On R1, each department subnet has a static route via the core at 192.168.10.2. Page 10 explicitly includes DHCP replies in the traffic returned along these routes.

Pages 4 and 7 specify 192.168.10.0/30 for the link between the router and switch. The procedure on page 10 gives 192.168.10.1/24 on R1 g0/0 and 192.168.10.2/24 on multiSw1 f0/1.

Finance, Engineering and Management each reserve .1 through .100. The server has a static address. The Finance client on page 11 received 192.168.1.101, a mask of 255.255.255.0 and gateway 192.168.1.254.

[PDF · Networking lab 2 · pp. 4, 7, 9–11, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="en-pool-size"></a>

### 04　The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?

Two entries in the screenshot on page 8 agree. The IT pool uses 255.255.255.128 and the VLAN 10 SVI uses 192.168.0.126 with that same mask. Both are /25, matching the plan on page 4.

The procedure on page 7 says 26 bits. The plan on page 4 and the configuration on page 8 agree on a /25, with room for 125 IT hosts and their gateway.

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

<a name="en-campus-reach"></a>

### 05　Why can departments on one layer-3 switch communicate while departments on different switches still cannot?

Page 8 first tests two local pairs. IT and Finance share MultiSw0, while Sales and Logistics share MultiSw2. The two departments under each switch can communicate with one another, but the four departments cannot yet communicate across the two switches.

Page 9 considers two approaches, advertising the directly connected VLAN networks through OSPF or using source NAT at both ends. To hide the internal topology, the lab first tried source NAT at both ends but could not complete the required NAT outside interface configuration on the simulated switches. The lab advertised the connected department networks through OSPF instead.

On page 9, MultiSw0 shows C for local VLANs and O for the remote Sales and Logistics prefixes. A neighboring test shows replies from the IT host reaching Logistics.

[PDF · Building an enterprise network · pp. 7–9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

---

#### Further reading

<a name="en-branch-router"></a>

### 06　How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?

PC7 is in VLAN 70 and PC8 in VLAN 80. The branch switch handles layer 2 forwarding. It uses access ports for the hosts and a trunk to R4, allowing frames from both VLANs to reach one physical router interface.

Subinterface g0/1.10 uses dot1q 70 and g0/1.20 uses dot1q 80. The encapsulation identifies each VLAN.

The gateways are 192.168.70.254 and 192.168.80.254. With the physical interface g0/1 enabled, the two branch hosts can communicate across VLANs.

[PDF · Networking lab 2 · pp. 5, 7, 9–10, 14–15 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="en-vlsm-budget"></a>

### 07　How did the report divide addresses and VLANs among four departments with different host counts?

The plan starts with 192.168.0.0/16. Page 4 of the implementation report says the allocation starts at 192.168.0.0/24. The following subnets and gateways come from the requirements on page 4.

IT has 125 hosts and uses seven host bits. VLAN 10 gets 192.168.0.0/25, with usable addresses 192.168.0.1 through 192.168.0.126 and the gateway at 192.168.0.126.

Finance has 15 hosts and uses five host bits. VLAN 20 gets 192.168.1.0/27, with usable addresses 192.168.1.1 through 192.168.1.30 and the gateway at 192.168.1.30.

Sales has 63 hosts and also uses seven host bits. VLAN 30 gets 192.168.0.128/25, with usable addresses 192.168.0.129 through 192.168.0.254 and the gateway at 192.168.0.254.

Logistics has 31 hosts and uses six host bits. VLAN 40 gets 192.168.1.128/26, with usable addresses 192.168.1.129 through 192.168.1.190 and the gateway at 192.168.1.190.

The diagram on page 6 labels the Logistics host with 192.168.1.32/26. The requirements on page 4 give 192.168.1.128/26.

[PDF · Building an enterprise network · pp. 4, 6–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · Enterprise network plan · pp. 2–5 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>Reading path　<strong>Four department subnets</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-svi/pool-size" title="SVI · The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?">Pool and gateway</a></sub>

<a name="en-management-access"></a>

### 08　If a management PC can reach a router, why check both the login protocol and its source?

The plan names R8 as the IT team’s target. The enterprise simulation demonstrates R0, with an RSA host key, a local account, SSH version 2 and an IT source restriction of 192.168.0.0/25. Page 10 compares two attempts from the same IT machine. The report describes SSH as successful and Telnet as refused. The terminal shows the user exiting SSH and trying Telnet on 192.168.10.2. It displays “Open” and then “Connection to 192.168.10.2 closed by foreign host”.

The other lab puts the device management address 192.168.99.100 in VLAN 99 and allows Telnet from the management department subnet 192.168.3.0/24. On page 11, PC3 can ping 192.168.99.100, but its Telnet attempt returns “Connection refused by remote host”. PC5 logs in to the core switch.

[PDF · Enterprise network plan · pp. 3, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · Building an enterprise network · pp. 5, 9–10, 18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · Networking lab 2 · pp. 4, 11 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="en-finance-reply"></a>

### 09　Why did a Finance-initiated ping fail after an ACL was added between already separate VLANs?

After inter-VLAN routing is enabled, Finance can send an Echo Request to another department. Its Echo Reply comes back with a Finance destination. A broad rule denying all traffic to Finance therefore blocks the reply Finance is waiting for.

Pages 15–16 first place an Echo Reply exception ahead of the deny rule. Finance can then receive responses to its own pings while new inbound Echo Requests are still restricted. The example broadens the permit to ICMP before showing successful pings in both directions.

This tests ICMP direction and rule order. The sample lines in the text use 192.168.10.0 0.0.0.255. In the upper-left screenshot on page 16, both the echo-reply and deny entries use 192.168.1.0 0.0.0.31.

[PDF · Building an enterprise network · pp. 8–9, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)
