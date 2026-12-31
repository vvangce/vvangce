<a name="zh"></a>

← [开发实践](../README.md#development)　/　开发底座　·　[EN](#en)

## Git

以 GitHub 的代码推送事件为例。用户向仓库推送代码后，自动化部署服务器如何得知仓库有了更新？从传统轮询到 Webhook，再看接收方位于家庭局域网时会遇到什么问题。

<details>
<summary>问题目录 · 共 5 问</summary>

- [以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？](#zh-push-delivery)
- [从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？](#zh-poll-push)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？](#zh-git-ssh-service)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)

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

<a name="zh-git-ssh-service"></a>

### 04　GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？

建立 SSH 反向隧道，除了内网主机能够主动连接远程 SSH 服务器，还要求远程 SSH 服务器允许相应的端口转发操作。

GitHub 允许用户通过 SSH 进行 Git 仓库操作，但并未向普通用户提供通用的 SSH 反向端口转发服务。仅仅能够通过 SSH 推送代码，还无法让 GitHub 在指定端口上监听并转发请求。

既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？由此引入一个双方均可主动访问的第三方公网节点，负责接收连接并转发数据。第 48–49 页以 Azure 服务器作为中继节点。

[PDF · 由 SSH 引发的思考 · 第 47–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>思考链　<strong>SSH 反向隧道的局限性</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-webhook"></a>

### 05　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Dev platform　·　[简中](#zh)

## Git

How does the deployment server learn about a Git push? The SSH notes compare polling with Webhooks, then ask what happens when the server sits behind a home router.

<details>
<summary>Contents · 5 questions</summary>

- [In the step-by-step example, how does GitHub notify the deployment server after a push?](#en-push-delivery)
- [Who exposes the HTTP endpoint for polling and for webhooks?](#en-poll-push)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?](#en-git-ssh-service)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)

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

<a name="en-git-ssh-service"></a>

### 04　If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?

The example on page 47 assumes the home computer can log in to the remote SSH server and has permission to forward ports. Page 48 explains the limitation. GitHub supports Git operations over SSH, but it does not provide general SSH reverse port forwarding to ordinary users.

Could both sides initiate a connection instead? The example introduces an Azure server with a public IP address. The home computer connects to it over SSH, and GitHub sends the Webhook request to the public address on that server.

[PDF · Reflections on SSH · pp. 47–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>Reading path　<strong>GitHub forwarding limits</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-webhook"></a>

### 05　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)
