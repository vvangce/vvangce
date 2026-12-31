<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## 单臂路由

分支内网中，交换机仅承担二层转发功能，网关设置在 R4 的不同子接口上。如何通过同一条物理链路实现跨 VLAN 通信？

<a name="zh-branch-router"></a>

### 01　分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？

企业内网使用三层交换机的 SVI 接口实现 VLAN 间通信，下面在分支网络中使用单臂路由实现跨 VLAN 通信。分支的核心交换机 multiSw2 只承担二层转发功能，由 R4 路由器承担 VLAN 间路由和出网流量的路由。

PC7、PC8 分别位于 VLAN 70 和 VLAN 80。在 multiSw2 的上联接口上配置 Trunk，在接入接口上配置 Access，将 70 和 80 网段分别划入 VLAN 70 和 VLAN 80。

配置 R4 的子接口 g0/1.10 和 g0/1.20，分别配置 encapsulation dot1q 70 和 encapsulation dot1q 80，使其响应来自指定 VLAN 的 802.1Q 封装流量。

将两个子接口的 IP 分别配置为所在 VLAN 的默认网关 192.168.70.254 和 192.168.80.254，再启用物理接口 g0/1。此时分支内网主机之间可实现跨 VLAN 通信。

[PDF · 网络搭建实验 2 · 第 5、7、9–10、14–15 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="zh-svi-route"></a>

### 02　交换机之间已经配置了 Trunk，为何还要在核心交换机的 SVI 接口上配置网关？

Trunk 可以承载多个 VLAN 的流量，不同 VLAN 之间仍然存在二层隔离。《网络搭建实验 2》中，财务部、技术部、管理部和服务器分别划入 VLAN 10、20、30 和 100，四个 VLAN 的网关都配置在核心交换机相应的 SVI 接口上。

在 multiSw1 上进入上述四个 SVI 接口，分别配置所在 VLAN 的默认网关。其中，财务部的网关为 192.168.1.254。启用 ip routing 后，就可以通过三层交换机实现企业内网中的 VLAN 间通信。

《企业网络搭建》第 4 页还写到了这个过程中 SVI 的作用。不同 VLAN 的流量交由 SVI 处理，SVI 将实现二到三层的功能，包括脱去 VLAN 标记，跨 IP 路由，重新封装不同的 VLAN 标记。

分支内网的网关则设置在 R4 的子接口上，由路由器实现单臂路由。

[PDF · 网络搭建实验 2 · 第 4、7、9–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · 企业网络搭建 · 第 4、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>思考链　<strong>SVI 实现 VLAN 间路由</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick/branch-router" title="单臂路由 · 分支内网只有一条链路连接 R4，如何通过单臂路由实现 VLAN 70 和 VLAN 80 之间的通信？">单臂路由与子接口</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## Router-on-a-stick

The branch switch only forwards at layer 2. PC7 and PC8 are in separate VLANs and share one uplink to R4. The lab places both gateways on that physical interface.

<a name="en-branch-router"></a>

### 01　How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?

PC7 is in VLAN 70 and PC8 in VLAN 80. The branch switch handles layer 2 forwarding. It uses access ports for the hosts and a trunk to R4, allowing frames from both VLANs to reach one physical router interface.

Subinterface g0/1.10 uses dot1q 70 and g0/1.20 uses dot1q 80. The encapsulation identifies each VLAN.

The gateways are 192.168.70.254 and 192.168.80.254. With the physical interface g0/1 enabled, the two branch hosts can communicate across VLANs.

[PDF · Networking lab 2 · pp. 5, 7, 9–10, 14–15 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

<a name="en-svi-route"></a>

### 02　If switches are linked by trunks, why does traffic between departments still need an SVI gateway?

A trunk carries frames for multiple VLANs while preserving their separate layer 2 domains. The integrated lab places Finance, Engineering, Management and Servers in VLANs 10, 20, 30 and 100. Each VLAN gets a switched virtual interface, or SVI, on the core switch.

In the lab, each of the four SVIs on multiSw1 has the gateway address of its VLAN. The Finance gateway, for example, is 192.168.1.254. Enabling ip routing lets the core switch route packets between VLANs.

Page 4 of the enterprise network report describes removing a VLAN tag, routing the IP packet and encapsulating it again. In the branch, router R4 handles inter-VLAN routing through subinterfaces on a single physical link.

[PDF · Networking lab 2 · pp. 4, 7, 9–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

[PDF · Building an enterprise network · pp. 4, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

> <sub>Reading path　<strong>Routing with SVIs</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-router-on-a-stick/branch-router" title="Router-on-a-stick · How can R4 be the gateway for VLANs 70 and 80 over one branch uplink?">Router subinterfaces</a></sub>
