<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　二层交换　·　[EN](#en)

## Trunk

主机接入接口配置为 Access，连接核心交换机的接口配置为 Trunk。同一 VLAN 内，二层转发和 VLAN 标签的处理与源、目的端口的类型有什么关系？

<a name="zh-access-trunk"></a>

### 01　同一 VLAN 内，交换机是怎样根据 Access 和 Trunk 端口的不同处理 VLAN 标签的？

《网络搭建实验 2》中，在 Sw1、Sw2、Sw3 和 Sw4 的主机接入接口上配置 Access，两台主机为一个部门，分配到同一 VLAN。在与核心交换机 multiSw1 相连的接口上配置 Trunk。

再看《企业网络搭建》第 4–5 页。三层交换机会在二层物理接口接收 802.1Q 帧或普通以太网未标记帧。同一 VLAN（本征 VLAN 除外）时，视源和目的端口 Access/Trunk 状态进行二层转发、添加、去除 VLAN 标签。两端均为 Trunk 时，转发时保留标签。

第 5 页又单独写到了「当接收普通以太网未标记帧时」。报告按源端口和目的端口列了四种情况。

Access 到 Trunk，原文写的是「将未标记帧划入本征 VLAN」。Access 到 Access，直接转发未标记帧。

Trunk 到 Access，按本征 VLAN 所在 VLAN 进行转发。Trunk 到 Trunk，原文写的是「转发时保留标签」。

不同 VLAN 之间的通信则交由 SVI 处理。

[PDF · 企业网络搭建 · 第 4–5 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · 网络搭建实验 2 · 第 9–10 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>Access 与 Trunk</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-svi/svi-route" title="SVI · 交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？">SVI 实现 VLAN 间路由</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick/branch-router" title="单臂路由 · 分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？">单臂路由与子接口</a></sub>

<a name="zh-svi-route"></a>

### 02　交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？

Trunk 可以承载多个 VLAN 的流量，不同 VLAN 之间仍然存在二层隔离。《网络搭建实验 2》中，财务部、技术部、管理部和服务器分别划入 VLAN 10、20、30 和 100，四个 VLAN 的网关都配置在核心交换机相应的 SVI 接口上。

在 multiSw1 上进入上述四个 SVI 接口，分别配置所在 VLAN 的默认网关。其中，财务部的网关为 192.168.1.254。启用 ip routing 后，就可以通过三层交换机实现企业内网中的 VLAN 间通信。

《企业网络搭建》第 4 页还写到了这个过程中 SVI 的作用。不同 VLAN 的流量交由 SVI 处理，SVI 将实现二到三层的功能，包括脱去 VLAN 标记，跨 IP 路由，重新封装不同的 VLAN 标记。

分支内网的网关则设置在 R4 的子接口上，由路由器实现单臂路由。

[PDF · 网络搭建实验 2 · 第 4、7、9–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>思考链　<strong>SVI 实现 VLAN 间路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick/branch-router" title="单臂路由 · 分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？">单臂路由与子接口</a></sub>

<a name="zh-branch-router"></a>

### 03　分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？

企业内网使用三层交换机的 SVI 接口实现 VLAN 间通信，下面在分支网络中使用单臂路由实现跨 VLAN 通信。分支的核心交换机 multiSw2 只承担二层转发功能，由 R4 路由器承担 VLAN 间路由和出网流量的路由。

PC7、PC8 分别位于 VLAN 70 和 VLAN 80。在 multiSw2 的上联接口上配置 Trunk，在接入接口上配置 Access，将 70 和 80 网段分别划入 VLAN 70 和 VLAN 80。

配置 R4 的子接口 g0/1.10 和 g0/1.20，分别配置 encapsulation dot1q 70 和 encapsulation dot1q 80，使其响应来自指定 VLAN 的 802.1Q 封装流量。

将两个子接口的 IP 分别配置为所在 VLAN 的默认网关 192.168.70.254 和 192.168.80.254，再启用物理接口 g0/1。此时分支内网主机之间可实现跨 VLAN 通信。

[PDF · 网络搭建实验 2 · 第 5、7、9–10、14–15 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L2 switching　·　[简中](#zh)

## Trunk

The host-facing ports use access mode and the links to the core switch use trunk mode. How do the two port types affect forwarding and VLAN tags within one VLAN?

<a name="en-access-trunk"></a>

### 01　How do access and trunk ports handle VLAN tags when forwarding within a VLAN?

In networking lab 2, the host-facing ports on Sw1 through Sw4 are access ports. The two hosts in a department belong to the same VLAN. The links to the core switch multiSw1 use trunk ports.

Pages 4–5 of the enterprise report describe a switch receiving an 802.1Q frame or an untagged Ethernet frame. Within the same VLAN, apart from the native VLAN, adding or removing a tag depends on the source and destination port types. A frame sent between two trunk ports retains its tag.

In its discussion of untagged Ethernet frames, page 5 lists four combinations of source and destination ports.

For access to trunk, the report says to assign the untagged frame to the native VLAN. For access to access, it says to forward the untagged frame directly.

For trunk to access, the report describes forwarding according to the native VLAN. For trunk to trunk, the report says to retain the tag when forwarding.

Traffic between different VLANs goes to an SVI.

[PDF · Building an enterprise network · pp. 4–5 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=4)

[PDF · Networking lab 2 · pp. 9–10 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>VLANs on a trunk</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-svi/svi-route" title="SVI · If switches are linked by trunks, why does traffic between departments still need an SVI gateway?">Routing with SVIs</a> → <a href="https://vvangce.github.io/vvangce/#en-note-router-on-a-stick/branch-router" title="Router-on-a-stick · How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?">Router subinterfaces</a></sub>

<a name="en-svi-route"></a>

### 02　If switches are linked by trunks, why does traffic between departments still need an SVI gateway?

A trunk carries frames for multiple VLANs while preserving their separate layer 2 domains. The integrated lab places Finance, Engineering, Management and Servers in VLANs 10, 20, 30 and 100. Each VLAN gets a switched virtual interface, or SVI, on the core switch.

In the lab, each of the four SVIs on multiSw1 has the gateway address of its VLAN. The Finance gateway, for example, is 192.168.1.254. Enabling ip routing lets the core switch route packets between VLANs.

Page 4 of the enterprise network report describes removing a VLAN tag, routing the IP packet and encapsulating it again. In the branch, router R4 handles inter-VLAN routing through subinterfaces on a single physical link.

[PDF · Networking lab 2 · pp. 4, 7, 9–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>Reading path　<strong>Routing with SVIs</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-router-on-a-stick/branch-router" title="Router-on-a-stick · How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?">Router subinterfaces</a></sub>

<a name="en-branch-router"></a>

### 03　How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?

PC7 is in VLAN 70 and PC8 in VLAN 80. The branch switch handles layer 2 forwarding. It uses access ports for the hosts and a trunk to R4, allowing frames from both VLANs to reach one physical router interface.

Subinterface g0/1.10 uses dot1q 70 and g0/1.20 uses dot1q 80. The encapsulation identifies each VLAN.

The gateways are 192.168.70.254 and 192.168.80.254. With the physical interface g0/1 enabled, the two branch hosts can communicate across VLANs.

[PDF · Networking lab 2 · pp. 5, 7, 9–10, 14–15 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)
