<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## Webhook

由回调函数又联想到 Hook 以及 Webhook。第 38 页提到「服务器先手发包」，以 GitHub 的 Push 事件为例，此时谁是 HTTP 客户端？假设接收方是家庭主机，又为何需要端口映射或内网穿透？

<details>
<summary>问题目录 · 共 9 问</summary>

- [以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？](#zh-push-delivery)
- [从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？](#zh-poll-push)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？](#zh-event-directions)
- [家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？](#zh-keep-alive-role)
- [GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？](#zh-git-ssh-service)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？](#zh-home-map)
- [由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？](#zh-hook-callback)

</details>

<a name="zh-push-delivery"></a>

### 01　以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？

以 GitHub 的代码推送事件为例，用户可以提前在 GitHub 仓库中配置 Webhook。这里关注的事件为 Push，Payload URL 填写自动化部署服务器提供的 HTTP 回调地址。

当有人向该仓库推送代码时，GitHub 服务器会自动向预先注册的回调地址发送 HTTP POST 请求。第 40 页的请求报文中，repository.name 为 step-by-step，ref 为 refs/heads/main。

再看下面的时序图。GitHub 检测到 Push 事件，主动发送请求。自动化部署服务器校验请求并创建部署任务，返回 HTTP 200 OK，接下来才是代码拉取、项目构建及应用部署。

这里需要注意，在事件发生之前，接收方的地址就已经注册到了事件提供方的系统中。等指定事件发生，由事件提供方主动触发回调。

[PDF · 由 SSH 引发的思考 · 第 39–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>思考链　<strong>GitHub 的 Push 事件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/poll-push" title="Webhook · 从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？">轮询与 Webhook 的区别</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

<a name="zh-poll-push"></a>

### 02　从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？

以 GitHub 和自动化部署服务器之间的通信为例，两种方式均需要 HTTP 接口，但 HTTP 接口的提供方及请求发起方有所不同。

轮询是客户端主动查询。GitHub 提供 HTTP 接口，监听 TCP 端口。自动化部署服务器作为 HTTP 客户端，周期性地向 GitHub 发送请求，查询是否有更新。轮询频率越高，资源消耗越大，轮询频率越低，事件通知延迟越高。

Webhook 是服务器在事件发生后主动通知接收方。此时由自动化部署服务器提供 HTTP 接口并监听 TCP 端口，GitHub 反过来作为 HTTP 客户端，主动发送请求。这样可以减少无效请求，但接收方还需要考虑请求校验、重复投递及通知失败等问题。

假设自动化部署服务器部署在家庭局域网中，采用轮询方式时，只需要能够主动访问 GitHub 即可。采用 Webhook 方式时，则需要保证 GitHub 能够主动访问该自动化部署服务器。

[PDF · 由 SSH 引发的思考 · 第 39–41 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>思考链　<strong>轮询与 Webhook 的区别</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

<a name="zh-push-home"></a>

### 03　由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？

以家庭电脑与 GitHub 服务器之间的通信为例，假设自动化部署服务运行在家庭电脑上。在典型的家庭 IPv4 NAT 网络环境中，路由器通常默认启用 SNAT，但未配置相应的 DNAT 端口映射规则。

轮询时，家庭电脑主动与 GitHub 建立 TCP 连接。家庭路由器将源 IP 地址转换为路由器的外网 IP 地址，并维持 SNAT 状态，即 NAT 映射及相关连接跟踪状态。GitHub 服务器的回包可以据此正确转发至家庭电脑。

采用 Webhook 时，GitHub 检测到 Push 事件，要主动与家庭电脑建立一条新的 TCP 连接。此时既没有匹配的 SNAT 状态，也没有相应的 DNAT 规则，路由器无法确定应该将这个连接请求转发给哪台内网主机。

如果家庭路由器具有公网 IPv4 地址，可以配置目的端口映射，将发往指定外网 IP 地址及端口的数据包转发至相应的内网 IP 地址及端口，防火墙也需要允许该入站连接。

[PDF · 由 SSH 引发的思考 · 第 41–42、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>思考链　<strong>家庭路由器的 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping/home-map" title="端口映射 · 如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？">目的端口映射（DNAT）</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-event-directions"></a>

### 04　采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？

第 44 页的表格以 HTTP/1.1 及经典 WebSocket 实现为例，并假设 GitHub 支持 WebSocket 事件推送。

HTTP 轮询由家庭电脑主动建立 TCP 连接，主动查询是否有更新。WebSocket 同样由家庭电脑主动建立连接，协议升级后，GitHub 可以通过已有的连接主动推送事件。两种方式均无须家庭电脑额外监听 TCP 端口。

Webhook 则由 GitHub 主动建立 TCP 连接。家庭电脑直接接收 Webhook 请求时，需要监听相应的 TCP 端口，还需要解决 NAT 入站问题。

这里需要区分主动建立连接和主动发送数据。TCP 支持全双工通信。服务器能够主动发送数据，并不意味着 TCP 连接一定是由服务器主动建立的。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>思考链　<strong>TCP 端口监听</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-keep-alive-role"></a>

### 05　家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

这条连接本身就是家庭主机主动发起的。从传输层的角度来看，TCP 具有全双工通信特性，家庭电脑主动建立连接后，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。

然而，TCP 连接的复用方式还取决于应用层协议及其交互模式。以普通的 HTTP 请求与响应为例，家庭电脑作为 HTTP 客户端，借助 Keep-Alive 保持 TCP 连接，后续可以通过已有连接继续发送请求。此时 GitHub 仍然是 HTTP 服务端，通信双方的 HTTP 角色并未因此发生互换。

而 Webhook 要求事件提供方作为 HTTP 客户端，主动向事件接收方提供的 HTTP 接口发送请求。因此，GitHub 无法直接复用家庭电脑此前作为 HTTP 客户端建立的连接。由此也就引出了 WebSocket 和 Webhook 的对比。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>思考链　<strong>为何不能直接复用 TCP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-git-ssh-service"></a>

### 06　GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？

建立 SSH 反向隧道，除了内网主机能够主动连接远程 SSH 服务器，还要求远程 SSH 服务器允许相应的端口转发操作。

GitHub 允许用户通过 SSH 进行 Git 仓库操作，但并未向普通用户提供通用的 SSH 反向端口转发服务。仅仅能够通过 SSH 推送代码，还无法让 GitHub 在指定端口上监听并转发请求。

既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？由此引入一个双方均可主动访问的第三方公网节点，负责接收连接并转发数据。第 48–49 页以 Azure 服务器作为中继节点。

[PDF · 由 SSH 引发的思考 · 第 47–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>思考链　<strong>SSH 反向隧道的局限性</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-webhook"></a>

### 07　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

---

#### 延伸阅读

<a name="zh-home-map"></a>

### 08　如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？

既然外部服务器无法访问内网主机的原因之一是路由器缺少相应的 DNAT 规则，那么最直接的解决方式就是手动配置该规则。

假设家庭电脑上的 Flask 服务监听 5000 端口，家庭路由器的公网地址为 203.0.113.10。在家庭路由器上配置如下端口映射关系。

203.0.113.10:8080 → 192.168.1.100:5000

此时，GitHub 即可通过访问家庭路由器的公网地址，间接访问家庭电脑上的 Flask 服务。GitHub 访问公网 8080 端口，路由器根据 DNAT 规则转换目的地址，将请求转发至内网 5000 端口。Flask 返回响应，路由器进行地址转换并转发响应。

这种方式通常要求家庭路由器具有公网 IPv4 地址，用户具有路由器的配置权限，防火墙允许相应的入站连接。

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>目的端口映射（DNAT）</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-hook-callback"></a>

### 09　由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？

仍以文件下载为例。前面是调用 download 时直接传入 notify 的地址。在 Hook 的写法中，程序先定义一个函数指针 onComplete，用它保存回调函数的地址。

onComplete = notify 把回调函数注册到 Hook 上。下载完成后，程序判断 onComplete 是否为空，再通过它调用 notify，传递「下载成功」这一结果。onComplete 用于实现 Hook，notify 才是具体执行处理逻辑的回调函数。

再看 Webhook。第 38 页写的是「服务器先手发包」。以 GitHub 为例，先指定事件类型和 HTTP 回调地址。Push 事件发生后，由 GitHub 作为 HTTP 客户端，主动向接收方提供的 HTTP 接口发送请求。这里就涉及传统通信中客户端与服务器角色的互换。

《Python 笔记》第 24 页也有一个回调函数的例子。calc(10, 20, add) 传入了两个数和一个函数，calc 执行到 oper(x, y) 时才实际调用 add。

[PDF · 由 SSH 引发的思考 · 第 37–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=38)

[PDF · Python 笔记 · 第 24 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=24)

> <sub>思考链　<strong>回调函数、Hook 与 Webhook</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-git/push-delivery" title="Git · 以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？">GitHub 的 Push 事件</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/poll-push" title="Webhook · 从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？">轮询与 Webhook 的区别</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## Webhook

From a callback function to a hook and a Webhook, who provides the HTTP endpoint and who sends the first request? GitHub’s Push event leads to a question about NAT at home.

<details>
<summary>Contents · 9 questions</summary>

- [In the step-by-step example, how does GitHub notify the deployment server after a push?](#en-push-delivery)
- [Who exposes the HTTP endpoint for polling and for webhooks?](#en-poll-push)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?](#en-event-directions)
- [Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?](#en-keep-alive-role)
- [If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?](#en-git-ssh-service)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [Why does a request to public port 8080 reach Flask on port 5000 at home?](#en-home-map)
- [How do the function pointer, the callback and the hook in the download example relate to a Webhook?](#en-hook-callback)

</details>

<a name="en-push-delivery"></a>

### 01　In the step-by-step example, how does GitHub notify the deployment server after a push?

In this example, the repository owner selects Push and enters the deployment server’s HTTP callback address as the Payload URL.

When someone pushes code, GitHub sends an HTTP POST to the registered address. On page 40 the payload has step-by-step in repository.name and refs/heads/main in ref.

The diagram follows the Push event. The deployment server checks the request, creates a job and returns HTTP 200 OK. The code pull, build and deployment follow that response.

The key point is the order. The receiver registers an address before the event occurs. When the event occurs, the provider initiates the callback.

[PDF · Reflections on SSH · pp. 39–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>Reading path　<strong>Git push notification</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/poll-push" title="Webhook · Who exposes the HTTP endpoint for polling and for webhooks?">Polling vs. webhooks</a> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>

<a name="en-poll-push"></a>

### 02　Who exposes the HTTP endpoint for polling and for webhooks?

With polling, the deployment server periodically queries an endpoint that GitHub listens on. Requests still use resources when nothing changes. A longer interval increases the possible delay before a new commit is discovered.

With a webhook, the deployment server provides the endpoint and GitHub sends a request when the event occurs. This avoids idle queries, but the receiver must be reachable, validate requests and handle duplicate or failed deliveries.

Page 41 puts the deployer on a home LAN. Polling requires the deployer to reach GitHub. Direct webhook delivery also requires GitHub to reach the deployer.

[PDF · Reflections on SSH · pp. 39–41 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>Reading path　<strong>Polling vs. webhooks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>

<a name="en-push-home"></a>

### 03　Why can a home server poll for commits yet miss GitHub webhooks?

Page 42 contrasts two connections. For polling, the home computer connects to GitHub. Its gateway applies source NAT (SNAT) and keeps mapping and connection-tracking state. A response matching that state can be delivered to the originating machine.

A webhook is a separate request initiated by GitHub. The first packet of this new connection cannot match the return path for the earlier poll. In the home IPv4 network shown, the gateway has no internal destination for it without a destination NAT (DNAT) rule pointing to the service.

That is why page 46 draws a port mapping separately. It identifies the internal destination for new connections. The public endpoint must also be reachable and the firewall must allow the traffic.

[PDF · Reflections on SSH · pp. 41–42, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>Reading path　<strong>Reaching a home server</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-port-mapping/home-map" title="Port mapping · Why does a request to public port 8080 reach Flask on port 5000 at home?">Mapping 8080 to 5000</a> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-event-directions"></a>

### 04　When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?

The comparison on page 44 assumes HTTP/1.1, the classic WebSocket handshake and a hypothetical GitHub WebSocket push service.

With polling, the home computer opens a TCP connection and checks for updates. With WebSocket it also starts the connection, but after the upgrade GitHub can send events over that connection. Neither case requires a separate listener at home.

For a Webhook, GitHub initiates a new connection. A computer receiving the Webhook directly needs a reachable TCP listener, including a way for incoming traffic to reach it through NAT.

Initiating a connection and sending data are separate questions. TCP is full duplex, so sending data first does not determine who opened the connection.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=44)

> <sub>Reading path　<strong>Which side listens</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-keep-alive-role"></a>

### 05　Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?

Page 43 keeps the TCP connection open and asks whether the HTTP roles can switch. Full duplex gives both peers the ability to send bytes. In the HTTP/1.1 exchange shown, the home computer can issue another request over the connection and GitHub can respond. Keeping the connection alive does not swap their HTTP roles.

A webhook requires GitHub to act as the HTTP client and send a request to the receiver’s endpoint. This leads into the comparison with WebSocket.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>Reading path　<strong>Reusing the TCP connection</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-git-ssh-service"></a>

### 06　If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?

The example on page 47 assumes the home computer can log in to the remote SSH server and has permission to forward ports. Page 48 explains the limitation. GitHub supports Git operations over SSH, but it does not provide general SSH reverse port forwarding to ordinary users.

Could both sides initiate a connection instead? The example introduces an Azure server with a public IP address. The home computer connects to it over SSH, and GitHub sends the Webhook request to the public address on that server.

[PDF · Reflections on SSH · pp. 47–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>Reading path　<strong>GitHub forwarding limits</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-webhook"></a>

### 07　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

---

#### Further reading

<a name="en-home-map"></a>

### 08　Why does a request to public port 8080 reach Flask on port 5000 at home?

Page 46 uses two concrete endpoints. GitHub addresses the home router at the example public endpoint 203.0.113.10:8080. A configured DNAT rule changes the destination to 192.168.1.100:5000, the Flask service on the home computer.

Flask replies, and the router translates the address and forwards the response to GitHub. The DNAT rule specifies which internal host and port should receive the incoming connection.

The example assumes a public IPv4 address on the home router, control over its mapping rules and a firewall that admits the connection.

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Mapping 8080 to 5000</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-hook-callback"></a>

### 09　How do the function pointer, the callback and the hook in the download example relate to a Webhook?

Pages 37–38 of the SSH notes use a file download to explain callbacks and hooks. The first version passes notify to download directly. The second reserves a function pointer called onComplete. The assignment onComplete = notify registers the callback. When the download finishes, the program checks the pointer and invokes it. The hook lets the caller choose the behavior. The function notify supplies that behavior.

With a Webhook, GitHub sends the first request. The repository owner specifies the event and HTTP callback URL in advance. When a Push event occurs, GitHub acts as the HTTP client. The receiving application now provides the HTTP endpoint, reversing the roles in the polling example.

Page 24 of the Python notes gives a separate function callback example. The call calc(10, 20, add) passes two numbers and a function. The function add runs when calc reaches oper(x, y).

[PDF · Reflections on SSH · pp. 37–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=38)

[PDF · Python notes · p. 24 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=24)

> <sub>Reading path　<strong>Callbacks, hooks and webhooks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-git/push-delivery" title="Git · In the step-by-step example, how does GitHub notify the deployment server after a push?">Git push notification</a> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/poll-push" title="Webhook · Who exposes the HTTP endpoint for polling and for webhooks?">Polling vs. webhooks</a></sub>
