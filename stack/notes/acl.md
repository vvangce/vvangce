<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　权限与安全　·　[EN](#en)

## ACL

结合 ACL 配置 NAT 重载、限制设备的远程登录、限制其他部门对财务部门的访问，三处 ACL 分别匹配什么流量，又应用在哪里？

<a name="zh-finance-reply"></a>

### 01　ACL 只限制发往财务部门的入站流量，为什么财务部门主动 ping 其他部门也不通了？

正常来说，配置 VLAN 已经实现了局域网的隔离。但因为上面配置了 VLAN 间路由，实现了四部门的相互通信，再次实现外部主机对财务部门隔离的方法是定义 ACL 规则。即不对财务部门的出站流量进行限制，仅对入站流量进行限制。

这会产生一个问题。财务部门主机尝试 ping 其他部门主机时，可以正常发送 ICMP 数据包，但回包因其目的地址为财务部门网段而被阻止。

因此，尝试额外定义一条 ACL 规则，允许向财务部门主机发送 ICMP 回包（echo-reply）。这条规则应放在阻止规则前，优先匹配该条目。此时财务部门主机可以通过 ICMP 测试与其他各部门的连通性，但其他各部门无法测试与财务部门的连通性。

再将回包限制去掉，即匹配所有 ICMP 入站流量，不论该流量是否为 ICMP 回包。第 16 页最后两张图是两部门相互进行连通性测试的结果。此处仅展示了 ICMP 报文的通过。

对照第 15–16 页，正文举例用的是 192.168.10.0 0.0.0.255。第 16 页左上角的配置图中，echo-reply 和 deny 两条规则写的是 192.168.1.0 0.0.0.31。

[PDF · 企业网络搭建 · 第 8–9、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)

<a name="zh-management-access"></a>

### 02　如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？

《企业内网搭建计划书》中由 IT 部门远程运维 R8。《企业网络搭建》中以 R0 为例，要求启用 SSH 远程访问并禁用 Telnet，通过配置 ACL 允许 IT 部门的主机访问 R0 的远程管理接口。

在 R0 上配置域名和主机名，生成 RSA 密钥，创建本地管理用户，启用 SSH 版本 2。在远程连接线路中仅允许 SSH 连接，并将只允许 192.168.0.0/25 通过的 ACL 应用到 VTY 线路上。

第 10 页写道，「IT 部门某主机通过 SSH 远程登录，而 Telnet 的访问被拒绝」。看同页的命令行，退出 SSH 后，再用 Telnet 访问 192.168.10.2，先显示 Open，随后显示「Connection to 192.168.10.2 closed by foreign host」。

《网络搭建实验 2》中的要求是允许管理部门通过 Telnet 管理内网设备。为管理流量划分 VLAN 99，在核心交换机上配置 VLAN 99 的 SVI 接口，地址为 192.168.99.100。ACL 仅允许管理部门的 192.168.3.0/24 网段访问。

第 11 页的截图中，PC3 可以 ping 通 192.168.99.100，但使用 Telnet 访问时显示「Connection refused by remote host」。PC5 则可以正常登录核心交换机。

[PDF · 企业内网搭建计划书 · 第 3、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · 企业网络搭建 · 第 5、9–10、18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · 网络搭建实验 2 · 第 4、11 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="zh-branch-pat"></a>

### 03　分公司在 R1 上结合 ACL 配置 NAT 重载，ACL 和 overload 分别起什么作用？

分公司在 R1 上使用回环口模拟三个内网网段。第 12 页写的是配置内网 OSPF、配置外网默认路由、配置 ACL + NAT 重载，再对主公司网络所有主机进行连通性测试。

看第 13 页的配置截图，Loopback 1、2、3 均配置为 ip nat inside，与主公司相连的 g0/0/0 配置为 ip nat outside。ACL 1 分别匹配 172.20.10.0/24、172.20.20.0/24 和 172.20.30.0/24 三个源网段。

接下来配置 ip nat inside source list 1 interface g0/0/0 overload。这里 list 1 引用前面的 ACL 1，指定需要转换的流量。通过 NAT 重载，将三个分公司内网网段的源 IP 转换成同一个出口 IP。

第 14 页从 R1 分别 ping 主公司各部门主机。图中 192.168.0.1、192.168.1.1 的结果为 5/5，192.168.0.129、192.168.1.129 的结果为 4/5。报告据此记录了 R1 对主公司各部门主机可达。

[PDF · 企业网络搭建 · 第 11–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>思考链　<strong>ACL 与 NAT 重载</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-acl/nat-acl-view" title="ACL · 当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？">NAT 与 ACL 的处理顺序</a></sub>

<a name="zh-nat-acl-view"></a>

### 04　当 NAT 和 ACL 同时配置时，先后处理顺序为什么会影响 ACL 对私网地址的匹配？

第 13 页使用 ACL 1 匹配需要进行 NAT 转换的源网段。第 14 页则希望限制分公司 172.20.30.0/24 对主公司的访问，把ACL 100 应用到接口的出方向。示例中该规则的目的网段为互联段 10.0.0.0/24。

这里涉及一个当 NAT 和 ACL 同时配置时，先后处理顺序的问题。报告中对于分公司的出方向 NAT（SNAT），先考虑 ACL 对私网网段流量的限制，再进行对源地址的 NAT 转换。原因是「若先执行 SNAT 转换，则 ACL 配置的私网网段对出口公网 IP 无效」。

对于入方向 NAT（DNAT）和 ACL 同时配置的情形，报告中讨论的是先将公网地址映射成某个私网地址，再应用 ACL 对私网网段进行访问控制。

[PDF · 企业网络搭建 · 第 12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Permissions & security　·　[简中](#zh)

## ACL

An access list limits management access in one lab and selects traffic for translation in another. A third example follows a rule that also blocked the replies Finance was waiting for.

<a name="en-finance-reply"></a>

### 01　Why did a Finance-initiated ping fail after an ACL was added between already separate VLANs?

After inter-VLAN routing is enabled, Finance can send an Echo Request to another department. Its Echo Reply comes back with a Finance destination. A broad rule denying all traffic to Finance therefore blocks the reply Finance is waiting for.

Pages 15–16 first place an Echo Reply exception ahead of the deny rule. Finance can then receive responses to its own pings while new inbound Echo Requests are still restricted. The example broadens the permit to ICMP before showing successful pings in both directions.

This tests ICMP direction and rule order. The sample lines in the text use 192.168.10.0 0.0.0.255. In the upper-left screenshot on page 16, both the echo-reply and deny entries use 192.168.1.0 0.0.0.31.

[PDF · Building an enterprise network · pp. 8–9, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=15)

<a name="en-management-access"></a>

### 02　If a management PC can reach a router, why check both the login protocol and its source?

The plan names R8 as the IT team’s target. The enterprise simulation demonstrates R0, with an RSA host key, a local account, SSH version 2 and an IT source restriction of 192.168.0.0/25. Page 10 compares two attempts from the same IT machine. The report describes SSH as successful and Telnet as refused. The terminal shows the user exiting SSH and trying Telnet on 192.168.10.2. It displays “Open” and then “Connection to 192.168.10.2 closed by foreign host”.

The other lab puts the device management address 192.168.99.100 in VLAN 99 and allows Telnet from the management department subnet 192.168.3.0/24. On page 11, PC3 can ping 192.168.99.100, but its Telnet attempt returns “Connection refused by remote host”. PC5 logs in to the core switch.

[PDF · Enterprise network plan · pp. 3, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · Building an enterprise network · pp. 5, 9–10, 18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · Networking lab 2 · pp. 4, 11 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="en-branch-pat"></a>

### 03　When three branch subnets share an outside address, what do the ACL and overload setting each do?

The lab uses three loopback interfaces to represent the branch networks. Page 13 marks those interfaces as inside and the link to headquarters as outside. ACL 1 selects traffic from 172.20.10.0/24, 172.20.20.0/24 and 172.20.30.0/24 for source translation.

The NAT rule references the list, names the outside interface g0/0/0 and enables overload so all three subnets can share its address. Page 14 then uses ping to test reachability from R1 to the departments at headquarters. R1 receives five out of five replies from 192.168.0.1 and 192.168.1.1, and four out of five from 192.168.0.129 and 192.168.1.129.

[PDF · Building an enterprise network · pp. 11–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=13)

> <sub>Reading path　<strong>ACL and NAT overload</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-acl/nat-acl-view" title="ACL · When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?">NAT and ACL processing order</a></sub>

<a name="en-nat-acl-view"></a>

### 04　When a lab combines NAT and ACLs, why does the order of processing affect which private addresses an ACL can match?

Start with what uses the list. On page 13 a NAT rule references ACL 1 to select three source subnets for translation. On page 14 another ACL is attached to an interface and expresses an access policy.

Page 14 considers restricting the branch subnet 172.20.30.0/24. The example applies ACL 100 outbound and names the 10.0.0.0/24 interconnect as the destination.

The report then asks which address the ACL sees when NAT is also present. In its outbound example, matching the source by private subnet requires seeing it before SNAT rewrites it. In the inbound DNAT discussion, the report considers matching the private destination after translation.

[PDF · Building an enterprise network · pp. 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=14)
