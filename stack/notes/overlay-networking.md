<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## 虚拟组网

多台设备分别位于不同的网络环境中，如何使它们像处于同一局域网中一样相互访问？从虚拟 IP 地址再看底层的 NAT 打洞、加密隧道和公网中继。

<a name="zh-overlay-services"></a>

### 01　家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？

前面介绍的各种技术主要解决两台主机或某项具体服务之间的通信问题。如果用户拥有多台分布在不同网络环境中的设备，希望它们之间能够像处于同一局域网中一样相互访问，那么逐一配置端口映射或建立隧道就显得较为繁琐。

虚拟组网是在已有物理网络之上构建一个逻辑网络，给不同网络环境中的主机分配虚拟 IP 地址。

按第 55 页的例子，家庭电脑的虚拟 IP 为 100.64.0.1，实验室电脑为 100.64.0.2，Azure 服务器为 100.64.0.3。

加入同一个虚拟网络后，访问家庭电脑的 Flask 服务使用 100.64.0.1:5000，远程登录实验室 Linux 主机使用 100.64.0.2:22，访问 Azure 上的 MySQL 服务使用 100.64.0.3:3306。

[PDF · 由 SSH 引发的思考 · 第 55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>思考链　<strong>虚拟组网与虚拟 IP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking/overlay-routes" title="虚拟组网 · 加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？">虚拟组网的底层通信方式</a></sub>

<a name="zh-overlay-routes"></a>

### 02　加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？

两种方式都有可能。第 56 页的流程图中，两台设备先通过协调服务器交换连接信息，再尝试 NAT 打洞。打洞成功则建立 P2P 直接连接，否则通过公网中继服务器通信。

这两条路径最后都指向「通过虚拟 IP 实现通信」。虚拟组网可以综合利用 NAT 打洞、加密隧道及公网中继等技术实现跨网络通信。其核心思想是将底层复杂的跨网通信过程进行封装，向上层应用提供统一的逻辑网络环境。笔记中列举了 Tailscale 和 ZeroTier。

同页还专门比较了对运营商级 NAT 的支持。只在家庭路由器上做端口映射通常无法解决这个问题。NAT 打洞要看 NAT 的具体行为，虚拟组网则还可以通过公网中继实现通信。

[PDF · 由 SSH 引发的思考 · 第 53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## Overlay networking

How can devices on separate networks communicate as if they were on one LAN? The example assigns virtual IP addresses, then looks at hole punching, encrypted tunnels and relays.

<a name="en-overlay-services"></a>

### 01　Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?

The previous examples deal with two hosts or an individual service. With several devices on different physical networks, setting up mappings or tunnels one by one becomes cumbersome. The example on page 55 builds a logical network on top of those networks and assigns virtual IP addresses to the three hosts.

The home Flask service uses 100.64.0.1:5000, the lab Linux login uses 100.64.0.2:22 and MySQL in Azure uses 100.64.0.3:3306.

[PDF · Reflections on SSH · pp. 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>Reading path　<strong>Virtual addresses</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-overlay-networking/overlay-routes" title="Overlay networking · Do two hosts on a virtual network communicate directly over P2P or through a public relay?">Direct or relayed</a></sub>

<a name="en-overlay-routes"></a>

### 02　Do two hosts on a virtual network communicate directly over P2P or through a public relay?

Page 56 has two devices exchange information through a coordinator and try NAT traversal. A successful attempt leads to a P2P path. Otherwise a public server relays the traffic. Both branches converge on communication through the virtual IP.

The virtual network gives applications one logical network over either path. The notes mention Tailscale and ZeroTier as examples.

The comparison on page 56 also covers carrier-grade NAT. A port mapping on the home router alone is usually insufficient. Hole punching depends on NAT behavior, while an overlay can also use a public relay.

[PDF · Reflections on SSH · pp. 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=56)
