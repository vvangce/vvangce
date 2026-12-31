<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　三层路由　·　[EN](#en)

## DHCP 中继

各部门的网关位于核心交换机的 SVI 接口上，而 DHCP 服务器位于出口路由器 R1 上。如何指定 DHCP 请求的中继路径，配置对应的回包路由？

<a name="zh-department-dhcp"></a>

### 01　网关都位于三层交换机的 SVI 接口上，哪种情况下还需要配置 DHCP 中继？

《企业网络搭建》中，由 MultiSw0 和 MultiSw2 完成 DHCP 分发和 VLAN 配置。以 MultiSw0 为例，VLAN 10 的 SVI 接口收到 DHCP 请求后，DHCP 服务器根据该 SVI 接口的 IP 地址判断主机所在网段，使用与之匹配的地址池分配 IP。财务部门因主机数量少且数据敏感，使用静态 IP，以便后续配置防火墙规则和访问控制策略。

《网络搭建实验 2》中，各部门的网关仍然位于核心交换机的 SVI 接口上，DHCP 服务器却位于出口路由器 R1 上。因此需要通过 ip helper-address 指定 DHCP 请求的中继路径，并在 R1 上配置回包路由。

[PDF · 企业网络搭建 · 第 7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · 网络搭建实验 2 · 第 4、7–10、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>思考链　<strong>DHCP 分发与中继</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing/dhcp-return" title="静态路由 · DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？">DHCP 响应的回包路由</a></sub>

<a name="zh-dhcp-return"></a>

### 02　DHCP 请求已经中继到 R1，为何还需要在 R1 上配置回包路由？

《网络搭建实验 2》中，企业内网由出口路由器 R1 完成 DHCP 的分发和出网流量的路由，由核心交换机 multiSw1 完成 VLAN 间路由。

在 R1 的 g0/0 接口上配置 IP 为 192.168.10.1，在 multiSw1 的 f0/1 接口上配置 IP 为 192.168.10.2。配置 ip helper-address 192.168.10.1，用以指定 DHCP 请求的中继路径。再在 R1 上配置到各部门网段的静态路由，下一跳为 192.168.10.2，将所有入网流量和 DHCP 响应转发到 multiSw1。

这段互联地址在报告里有两种写法。第 4、7 页的实训任务写的是 192.168.10.0/30，第 10 页的配置说明写的是 192.168.10.1/24 和 192.168.10.2/24。

接下来在 R1 上开启 DHCP 服务，配置各 VLAN 的地址池，排除各网段的 .1 至 .100 作为保留地址，从 .101 开始分配。服务器手动配置静态 IP。第 11 页的截图中，财务部主机自动获取的 IP 为 192.168.1.101，子网掩码为 255.255.255.0，默认网关为 192.168.1.254。

[PDF · 网络搭建实验 2 · 第 4、7、9–11、14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　L3 routing　·　[简中](#zh)

## DHCP relay

In the enterprise network lab, the gateway selects an address pool. In networking lab 2, the pools are on R1. The core switch relays requests and R1 routes replies back.

<a name="en-department-dhcp"></a>

### 01　Both labs put the gateways on a Layer 3 switch. Where does each DHCP request go?

In the enterprise network report, MultiSw0 and MultiSw2 serve as gateways and DHCP servers. For IT, the switch uses the IP of the VLAN 10 SVI that received the request to identify the subnet and select its pool. Finance uses static addresses because it has few hosts and handles sensitive data. The report links that choice to later firewall and access control rules.

In networking lab 2, the core switch hosts the gateways and the edge router R1 maintains the pools. The core uses ip helper-address to relay requests to R1. R1 also has routes back to the department subnets.

[PDF · Building an enterprise network · pp. 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=8)

[PDF · Networking lab 2 · pp. 4, 7–10, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)

> <sub>Reading path　<strong>Local DHCP and relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-static-routing/dhcp-return" title="Static routing · Once the core relays a DHCP request to R1, how does the reply reach the department subnet?">The return route</a></sub>

<a name="en-dhcp-return"></a>

### 02　Once the core relays a DHCP request to R1, how does the reply reach the department subnet?

The core switch relays the request to 192.168.10.1 on R1. On R1, each department subnet has a static route via the core at 192.168.10.2. Page 10 explicitly includes DHCP replies in the traffic returned along these routes.

Pages 4 and 7 specify 192.168.10.0/30 for the link between the router and switch. The procedure on page 10 gives 192.168.10.1/24 on R1 g0/0 and 192.168.10.2/24 on multiSw1 f0/1.

Finance, Engineering and Management each reserve .1 through .100. The server has a static address. The Finance client on page 11 received 192.168.1.101, a mask of 255.255.255.0 and gateway 192.168.1.254.

[PDF · Networking lab 2 · pp. 4, 7, 9–11, 14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=10)
