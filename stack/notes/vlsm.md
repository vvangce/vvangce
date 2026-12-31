<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## VLSM

首先明确各部门的主机数量。为满足最大主机需求的最小地址占用，应该保留几位主机位，如何确定子网掩码、可用 IP 范围及网关？

<a name="zh-vlsm-budget"></a>

### 01　如何根据各部门的主机数量划分 IP 网段和 VLAN？

首先明确各部门主机数量和通信需求。《企业内网搭建计划书》中，部门的网络划分从 192.168.0.0/16 开始。《企业网络搭建》第 4 页写的是从 192.168.0.0/24 开始划分，下面按这一页的「部门隔离与通信」和「网关配置需求」来列。

IT 部门主机数量为 125 台。为满足最大主机需求的最小地址占用，该网段需要占用 7 个末尾二进制位，划入 VLAN 10。部门 IP 网段为 192.168.0.0/25，可用 IP 范围为 192.168.0.1 至 192.168.0.126，网关为 192.168.0.126。

财务部门主机数为 15 台，需要占用 5 个末尾二进制位，划入 VLAN 20。网段为 192.168.1.0/27，可用 IP 范围为 192.168.1.1 至 192.168.1.30，网关为 192.168.1.30。

销售部门主机数为 63 台，同样需要占用 7 个末尾二进制位，划入 VLAN 30。网段为 192.168.0.128/25，可用 IP 范围为 192.168.0.129 至 192.168.0.254，网关为 192.168.0.254。

后勤部门主机数为 31 台，需要占用 6 个末尾二进制位，划入 VLAN 40。网段为 192.168.1.128/26，可用 IP 范围为 192.168.1.129 至 192.168.1.190，网关为 192.168.1.190。

再看第 6 页的拓扑图，后勤主机下方标的是 192.168.1.32/26，和第 4 页写的 192.168.1.128/26 不同。

[PDF · 企业网络搭建 · 第 4、6–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · 企业内网搭建计划书 · 第 2–5 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>思考链　<strong>四个部门的网段划分</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-svi/pool-size" title="SVI · IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？">DHCP 地址池与 SVI</a></sub>

<a name="zh-pool-size"></a>

### 02　IT 部门划分为 /25，DHCP 配置说明却写了 26 位，实际配置的子网掩码是多少？

第 4 页将 IT 部门划入 VLAN 10，网段为 192.168.0.0/25，网关为 192.168.0.126。第 7 页以 MultiSw0 为例，配置 DHCP 时写的是「设子网掩码为 26 位，网段为 192.168.0.0 的地址池」。

再看第 8 页的配置截图。进入 dep_IT 地址池后，配置的是 network 192.168.0.0 255.255.255.128，默认网关为 192.168.0.126。进入 VLAN 10 的 SVI 接口，配置的是 ip add 192.168.0.126 255.255.255.128。

截图中地址池和 VLAN 10 的 SVI 接口使用的子网掩码均为 255.255.255.128，即 /25，与第 4 页的网段划分一致。

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## VLSM

How many host bits does each department need? The report uses the host counts to work out the subnet masks, usable IP ranges and gateways, then shows the IT address pool.

<a name="en-vlsm-budget"></a>

### 01　How did the report divide addresses and VLANs among four departments with different host counts?

The plan starts with 192.168.0.0/16. Page 4 of the implementation report says the allocation starts at 192.168.0.0/24. The following subnets and gateways come from the requirements on page 4.

IT has 125 hosts and uses seven host bits. VLAN 10 gets 192.168.0.0/25, with usable addresses 192.168.0.1 through 192.168.0.126 and the gateway at 192.168.0.126.

Finance has 15 hosts and uses five host bits. VLAN 20 gets 192.168.1.0/27, with usable addresses 192.168.1.1 through 192.168.1.30 and the gateway at 192.168.1.30.

Sales has 63 hosts and also uses seven host bits. VLAN 30 gets 192.168.0.128/25, with usable addresses 192.168.0.129 through 192.168.0.254 and the gateway at 192.168.0.254.

Logistics has 31 hosts and uses six host bits. VLAN 40 gets 192.168.1.128/26, with usable addresses 192.168.1.129 through 192.168.1.190 and the gateway at 192.168.1.190.

The diagram on page 6 labels the Logistics host with 192.168.1.32/26. The requirements on page 4 give 192.168.1.128/26.

[PDF · Building an enterprise network · pp. 4, 6–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · Enterprise network plan · pp. 2–5 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=3)

> <sub>Reading path　<strong>Four department subnets</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-svi/pool-size" title="SVI · The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?">Pool and gateway</a></sub>

<a name="en-pool-size"></a>

### 02　The VLAN 10 plan says /25 and the DHCP paragraph says /26. Which mask does the configuration show?

Two entries in the screenshot on page 8 agree. The IT pool uses 255.255.255.128 and the VLAN 10 SVI uses 192.168.0.126 with that same mask. Both are /25, matching the plan on page 4.

The procedure on page 7 says 26 bits. The plan on page 4 and the configuration on page 8 agree on a /25, with room for 125 IT hosts and their gateway.

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)
