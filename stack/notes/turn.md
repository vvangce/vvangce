<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　内网穿透　·　[EN](#en)

## TURN

如果两台内网主机无法直接通信，还可以借助公网服务器转发业务数据。第 55 页将 TURN 列为提供中继服务的相关技术。

<a name="zh-path-roles"></a>

### 01　NAT 打洞不一定成功，STUN、TURN 和 ICE 各有什么作用？

第 55 页把 UDP Hole Punching、TCP Hole Punching 和 STUN、TURN、ICE 列在了同一张表中。前两者分别是基于 UDP 和 TCP 实现 NAT 打洞。

STUN 用于发现 NAT 转换后的外部地址及端口。TURN 在无法直接通信时提供中继服务。ICE 则负责收集、测试并选择可用的通信路径。

NAT 打洞并不保证一定成功，其成功与否取决于双方 NAT 的映射行为、过滤策略、防火墙及网络环境。例如，对称型 NAT 往往会增加打洞难度，TCP 打洞还需要考虑握手状态。

这也是为什么许多 P2P 软件会同时提供中继通信作为备用方案。

[PDF · 由 SSH 引发的思考 · 第 51、53、55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

<a name="zh-relay-two-clients"></a>

### 02　手机和电脑分别位于不同的内网中，能否通过公网服务器中继实现远程操作？一定需要 SSH 隧道吗？

以手机远程控制电脑为例。手机和电脑分别主动连接公网中继服务器。手机通过移动网络，电脑通过家庭网络。由于双方均为连接的主动发起方，各自的 NAT 设备均可以维持相应的 SNAT 状态。

手机发送远程操作指令，公网中继服务器通过已有连接将指令转发给电脑。电脑执行本地任务，返回执行结果，再由公网中继服务器转发给手机。

这里双方可以直接通过应用程序主动建立并维持 TCP 长连接，由公网服务器负责转发，无须额外建立 SSH 隧道。与前面的 GitHub Webhook 例子一样，公网服务器需要持续参与业务数据的转发。

第 55 页的相关技术表中也列出了 TURN，用于在无法直接通信时提供中继服务。

[PDF · 由 SSH 引发的思考 · 第 48–50、55 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>思考链　<strong>双方主动连接公网服务器</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-p2p/relay-or-peer" title="P2P · 能否仅借助公网服务器完成初始协调，随后让两台分别处于不同 NAT 内网中的主机直接通信？">由公网中继到 P2P 直连</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-stun/public-endpoint" title="STUN · 主机 A 的本地端口是 5000，为何公网协调服务器观察到的端口却是 32001？">获取外部映射信息</a></sub>

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Traversal　·　[简中](#zh)

## TURN

When two hosts cannot reach one another directly, a public server can relay the data. The table on page 55 identifies the role of TURN.

<a name="en-path-roles"></a>

### 01　STUN reveals an external address, yet a direct path may fail. Where do ICE and TURN come in?

The table on page 55 lists UDP and TCP hole punching alongside STUN, TURN and ICE. STUN discovers the external address and port after translation. TURN provides a relay when a direct path is unavailable. ICE gathers, tests and selects a usable path.

Success depends on the mapping and filtering behavior of both NAT devices, firewalls and network conditions. Page 53 notes that symmetric NAT can make this harder and that TCP hole punching must also take handshake state into account. Many P2P applications therefore provide a relay as a fallback.

[PDF · Reflections on SSH · pp. 51, 53, 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

<a name="en-relay-two-clients"></a>

### 02　How can a public relay pass messages between a phone and a PC behind NAT? Is SSH required?

The remote-control diagram on pages 49–50 shows the phone and PC connecting out via different networks. Each NAT keeps its own state. The relay receives a command from the phone, forwards it over the PC’s existing connection and carries the result back to the phone.

An application can maintain these two full-duplex TCP connections itself. No extra SSH tunnel is required in this example. The relay continues to carry the application traffic. Page 55 lists TURN as one relay option when a direct path fails. The earlier diagram illustrates the general idea.

[PDF · Reflections on SSH · pp. 48–50, 55 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=50)

> <sub>Reading path　<strong>Both ends contact the relay</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-p2p/relay-or-peer" title="P2P · Can a public server just exchange the addresses and let the two hosts communicate directly?">Relay vs. direct</a> → <a href="https://vvangce.github.io/vvangce/#en-note-stun/public-endpoint" title="STUN · The local UDP port is 5000. Why does the coordination server tell the peer to use 32001?">Discovering an endpoint</a></sub>
