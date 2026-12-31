<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## STUN

公网协调服务器观察到的 IP 地址和端口，可能与内网主机使用的不同。STUN 用于发现 NAT 转换后的外部地址和端口。

<a name="zh-public-endpoint"></a>

### 01　主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？

第 51 页假设两台内网主机分别主动与公网协调服务器建立联系，各自的 NAT 设备产生相应的地址和端口映射。

主机 A 的内网地址为 192.168.1.10:5000，公网协调服务器观察到的地址为 203.0.113.10:32001。主机 B 的内网地址为 192.168.2.20:6000，对应的外部地址为 198.51.100.20:45002。

公网协调服务器可以获取双方经过 NAT 转换后的外部 IP 地址及端口，并将相关信息告知对方。第 51 页的时序图中，服务器将 B 的外部地址及端口告知 A，将 A 的外部地址及端口告知 B。

第 55 页列出的 STUN 就用于发现 NAT 转换后的外部地址及端口。双方能否直接通信，还取决于 NAT 的映射行为和过滤策略。

[PDF · 由 SSH 引发的思考 · 第 50–52、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>思考链　<strong>获取外部映射信息</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/first-datagram" title="NAT 打洞 · 可是 NAT 打洞的话，A 和 B 都是家庭主机。A 往 B 发包，B 那边没 DNAT，咋弄的？">没配置 DNAT，怎么进来？</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal/inbound-state" title="NAT 打洞 · 我懂了，NAT 打洞是不是偷偷利用了各自的 SNAT 回包状态？">利用各自的 SNAT 回包状态</a></sub>

<a name="zh-path-roles"></a>

### 02　NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？

第 55 页把 UDP Hole Punching、TCP Hole Punching 和 STUN、TURN、ICE 列在了同一张表中。前两者分别是基于 UDP 和 TCP 实现 NAT 打洞。

STUN 用于发现 NAT 转换后的外部地址及端口。TURN 在无法直接通信时提供中继服务。ICE 则负责收集、测试并选择可用的通信路径。

NAT 打洞并不保证一定成功，其成功与否取决于双方 NAT 的映射行为、过滤策略、防火墙及网络环境。例如，对称型 NAT 往往会增加打洞难度，TCP 打洞还需要考虑握手状态。

这也是为什么许多 P2P 软件会同时提供中继通信作为备用方案。

[PDF · 由 SSH 引发的思考 · 第 51、53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## STUN

The coordination server may see a different address and port from the ones the host uses locally. STUN discovers the external address and port after NAT.

<a name="en-public-endpoint"></a>

### 01　The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?

Page 51 records two viewpoints. A uses 192.168.1.10:5000 locally. The coordinator sees 203.0.113.10:32001. B uses 192.168.2.20:6000, which appears to the coordinator as 198.51.100.20:45002. NAT can change both parts of the endpoint.

The coordinator shares the observed endpoints with the peers. Page 55 assigns this external address discovery role to STUN. Whether the two hosts can communicate directly still depends on how their NAT devices handle mapping and filtering.

[PDF · Reflections on SSH · pp. 50–52, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=51)

> <sub>Reading path　<strong>Discovering an endpoint</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/first-datagram" title="NAT hole punching · B has no static DNAT rule. How can hole punching work even if B’s router drops A’s first packet?">How does a packet get in?</a> → <a href="https://vvangce.github.io/vvangce/#en-note-nat-traversal/inbound-state" title="NAT hole punching · Both hosts send first. Is hole punching making use of the return traffic each host’s SNAT state allows?">SNAT return traffic</a></sub>

<a name="en-path-roles"></a>

### 02　STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?

The table on page 55 lists UDP and TCP hole punching alongside STUN, TURN and ICE. STUN discovers the external address and port after translation. TURN provides a relay when a direct path is unavailable. ICE gathers, tests and selects a usable path.

Success depends on the mapping and filtering behavior of both NAT devices, firewalls and network conditions. Page 53 notes that symmetric NAT can make this harder and that TCP hole punching must also take handshake state into account. Many P2P applications therefore provide a relay as a fallback.

[PDF · Reflections on SSH · pp. 51, 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)
