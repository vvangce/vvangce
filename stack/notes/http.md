<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## HTTP

以房价预测系统为例，前端需要通过 HTTP 向 Flask 提交表单。再看 GitHub 的 Webhook，自动化部署服务器反而要提供 HTTP 接口，等待 GitHub 主动发起请求。

<details>
<summary>问题目录 · 共 18 问</summary>

- [同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？](#zh-http-route)
- [点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？](#zh-click-serialize)
- [预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？](#zh-ajax-price)
- [以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？](#zh-push-delivery)
- [从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？](#zh-poll-push)
- [家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？](#zh-keep-alive-role)
- [假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？](#zh-upgrade)
- [SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？](#zh-sse-stream)
- [由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？](#zh-callback-pointer)
- [内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？](#zh-public-http)
- [由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？](#zh-push-home)
- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？](#zh-tunnel-scope)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？](#zh-site-rollout)
- [点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？](#zh-two-updates)
- [房价预测和投资建议分别对应 /predict 和 /aigc 两个路由，如何通过 session 实现跨页面的参数传递？](#zh-session-handoff)
- [同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？](#zh-log-options)

</details>

<a name="zh-http-route"></a>

### 01　同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？

后端首先要进行的就是 Flask 设计。前端设置了 AJAX 触发条件，需要设计一个后端函数来响应。此外，其他前端的页面请求（超链接）也需要设计不同的后端函数来响应。

图 5.8 中一共定义了五个主要路由，涵盖起始页、欢迎页、预测页、AIGC 页的页面跳转及核心业务逻辑处理。第 79 页写道，「每个路由函数通过 @app.route() 装饰器绑定到对应的 URL，并设置请求方法」。具体看图 5.8，根路径写的是 @app.route('/')，而 /predict 出现了两次，一处指定 GET，另一处指定 POST。

点击左侧导航栏中的「房价预测」，浏览器发起 GET /predict 请求。对应的路由函数为 pre_pg，通过 render_template 返回 predict.html，用户可以在该页面填写房屋信息。

点击「一键预测」后，前端通过 AJAX 发起 POST /predict 请求。此时执行的是 get_parameter 函数，负责提取表单参数、补全经纬度、构造特征并调用估价模型，最后通过 price 字段返回预测结果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80、106 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>/predict 的 GET 和 POST</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/ajax-price" title="AJAX · 预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？">预测结果的返回与展示</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-click-serialize"></a>

### 02　点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？

图 5.6 中，按钮的 id 为 submit，建筑面积输入框的 name 为 s，表单下方 h1 标签的 id 为 price。前端通过 id 定位按钮和结果标签，提交给后端的键值对则使用表单控件的 name。

首先通过 JavaScript 和 jQuery 绑定点击事件，触发一个 AJAX 异步请求。该请求会将整个表单通过 serialize() 方法序列化成键值对数据。例如图 5.13 中的建筑面积为 90，对应的输入框 name 为 s。楼盘名称、楼层层数和建成年代分别对应 buildings_name、total_floor 和 build_time。

AJAX 以 POST 方式将数据提交至 Flask 的 /predict 路由。后端通过 request.values.get("s") 获取建筑面积并通过 float 转换为数值。对于房屋朝向等多选项，则通过 getlist() 获取。

[PDF · 毕业设计 · 技术节选 · 原第 70–71、76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>表单序列化与参数提取</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

<a name="zh-ajax-price"></a>

### 03　预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？

第 83 页讲的是 Flask 与模型的交互。图 5.12 中，predict(x) 加载先前训练好的、保存在本地 static/models 目录下的模型。调用 model.predict(x)[0] 对用户输入的特征数据进行预测，并返回第一个也是唯一一个预测结果。

模型给出价格后返回到 Flask 出口，图 5.8 中以字典形式 {"price": predict(x)} 返回给前端。

再回到图 5.6。前端脚本中通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。$("#price") 定位到表单下方 id 为 price 的 h1 标签，将「你的这套房子目前预测价值」和预测价格、单位「万元」显示在这里。

同一段代码中还写了 error 回调，请求失败时提示「连接服务器失败」。

[PDF · 毕业设计 · 技术节选 · 原第 71–73、76–77、79–80、83 页 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>思考链　<strong>预测结果的返回与展示</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-push-delivery"></a>

### 04　以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？

以 GitHub 的代码推送事件为例，用户可以提前在 GitHub 仓库中配置 Webhook。这里关注的事件为 Push，Payload URL 填写自动化部署服务器提供的 HTTP 回调地址。

当有人向该仓库推送代码时，GitHub 服务器会自动向预先注册的回调地址发送 HTTP POST 请求。第 40 页的请求报文中，repository.name 为 step-by-step，ref 为 refs/heads/main。

再看下面的时序图。GitHub 检测到 Push 事件，主动发送请求。自动化部署服务器校验请求并创建部署任务，返回 HTTP 200 OK，接下来才是代码拉取、项目构建及应用部署。

这里需要注意，在事件发生之前，接收方的地址就已经注册到了事件提供方的系统中。等指定事件发生，由事件提供方主动触发回调。

[PDF · 由 SSH 引发的思考 · 第 39–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>思考链　<strong>GitHub 的 Push 事件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/poll-push" title="Webhook · 从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？">轮询与 Webhook 的区别</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

<a name="zh-poll-push"></a>

### 05　从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？

以 GitHub 和自动化部署服务器之间的通信为例，两种方式均需要 HTTP 接口，但 HTTP 接口的提供方及请求发起方有所不同。

轮询是客户端主动查询。GitHub 提供 HTTP 接口，监听 TCP 端口。自动化部署服务器作为 HTTP 客户端，周期性地向 GitHub 发送请求，查询是否有更新。轮询频率越高，资源消耗越大，轮询频率越低，事件通知延迟越高。

Webhook 是服务器在事件发生后主动通知接收方。此时由自动化部署服务器提供 HTTP 接口并监听 TCP 端口，GitHub 反过来作为 HTTP 客户端，主动发送请求。这样可以减少无效请求，但接收方还需要考虑请求校验、重复投递及通知失败等问题。

假设自动化部署服务器部署在家庭局域网中，采用轮询方式时，只需要能够主动访问 GitHub 即可。采用 Webhook 方式时，则需要保证 GitHub 能够主动访问该自动化部署服务器。

[PDF · 由 SSH 引发的思考 · 第 39–41 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>思考链　<strong>轮询与 Webhook 的区别</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

<a name="zh-keep-alive-role"></a>

### 06　家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？

这条连接本身就是家庭主机主动发起的。从传输层的角度来看，TCP 具有全双工通信特性，家庭电脑主动建立连接后，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。

然而，TCP 连接的复用方式还取决于应用层协议及其交互模式。以普通的 HTTP 请求与响应为例，家庭电脑作为 HTTP 客户端，借助 Keep-Alive 保持 TCP 连接，后续可以通过已有连接继续发送请求。此时 GitHub 仍然是 HTTP 服务端，通信双方的 HTTP 角色并未因此发生互换。

而 Webhook 要求事件提供方作为 HTTP 客户端，主动向事件接收方提供的 HTTP 接口发送请求。因此，GitHub 无法直接复用家庭电脑此前作为 HTTP 客户端建立的连接。由此也就引出了 WebSocket 和 Webhook 的对比。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>思考链　<strong>为何不能直接复用 TCP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/upgrade" title="WebSocket · 假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？">WebSocket 长连接推送</a></sub>

<a name="zh-upgrade"></a>

### 07　假设 GitHub 采用 WebSocket 实现仓库更新事件推送，能否利用家庭电脑主动建立的 TCP 连接？

可以。WebSocket 与 HTTP 是两个相互独立的应用层协议，在传统实现中，二者均基于 TCP。WebSocket 在连接建立阶段借助 HTTP 完成握手及协议升级。

第 43 页的时序图中，家庭电脑主动建立 TCP 连接，家庭路由器维持 SNAT 状态。随后家庭电脑发送 HTTP Upgrade 请求，GitHub 返回 101 Switching Protocols，协议切换为 WebSocket。

协议升级后，双方通过已有的 TCP 连接，按照 WebSocket 协议收发数据帧。GitHub 检测到 Push 事件后，就可以通过这条连接主动推送事件数据。

如果采用这种方式，则属于 WebSocket 长连接推送。Webhook 本身是一种基于 HTTP 回调的事件通知机制。

[PDF · 由 SSH 引发的思考 · 第 43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="zh-sse-stream"></a>

### 08　SSE 用于 AI 流式输出、实时日志时，客户端是否需要额外监听 TCP 端口？

SSE（Server-Sent Events）由客户端主动建立 HTTP 连接，服务器通过已有的连接持续向客户端发送数据。

这里主动建立连接的是客户端，持续发送数据的是服务器。客户端接收这些数据，无须额外监听 TCP 端口。与 SSE 对照，WebSocket 允许通信双方通过已有的长连接主动发送消息。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>思考链　<strong>SSE 的通信方式</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-websocket/log-options" title="WebSocket · 同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？">长轮询、SSE 与 WebSocket</a></sub>

<a name="zh-callback-pointer"></a>

### 09　由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？

以 Codex CLI 的授权过程为例，浏览器最开始向认证服务器发起授权请求时，就已经通过 redirect_uri 指定了回调地址 `http://127.0.0.1:1455/auth/callback`。

授权完成后，认证服务器通过 HTTP 重定向，让浏览器向本地临时启动的 HTTP 服务发送携带授权码的请求。这里实际访问 127.0.0.1 的是浏览器。

再看 C 语言中的回调函数。在最开始调用 download(notify) 时，就已经通过函数参数传入了回调函数 notify 的地址。正是因为提前传入了该地址，download() 才能在下载完成后，通过函数指针 callback 调用指定的函数并传递执行结果。

二者的共同之处在于，在任务发起之初，就已经将后续回调所需的目标信息一并传入。待任务完成后，再根据先前传入的信息触发回调并传递执行结果。

[PDF · 由 SSH 引发的思考 · 第 28、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>思考链　<strong>HTTP 回调与回调函数</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/hook-callback" title="Webhook · 由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？">回调函数、Hook 与 Webhook</a></sub>

<a name="zh-public-http"></a>

### 10　内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？

《网络搭建实验 2》中，先在 R1 上配置 ACL，配置 NAT 的出、入接口，引用 ACL 进行源地址转换，完成对企业内网中出网流量的回包。第 13 页中，内网 PC 先 ping 124.126.200.1，再使用域名访问公网 HTTP 服务器。

另一个方向是在 R1 上配置 NAT 端口映射。外网 PC 可实现通过 R1 的 8080 端口对企业内网 HTTP 服务器 80 端口的访问。第 12 页的配置对应第 13 页最后一张图，浏览器中访问的是 100.1.1.1:8080，企业内网 HTTP 服务器为 172.16.1.1:80。

《由 SSH 引发的思考》中也有一张端口映射图。家庭路由器将公网 8080 端口映射到 Flask 服务的 5000 端口。这里的 R1 则将 8080 端口映射到企业内网 HTTP 服务器的 80 端口。

[PDF · 网络搭建实验 2 · 第 4–5、12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

---

#### 延伸阅读

<a name="zh-push-home"></a>

### 11　由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？

以家庭电脑与 GitHub 服务器之间的通信为例，假设自动化部署服务运行在家庭电脑上。在典型的家庭 IPv4 NAT 网络环境中，路由器通常默认启用 SNAT，但未配置相应的 DNAT 端口映射规则。

轮询时，家庭电脑主动与 GitHub 建立 TCP 连接。家庭路由器将源 IP 地址转换为路由器的外网 IP 地址，并维持 SNAT 状态，即 NAT 映射及相关连接跟踪状态。GitHub 服务器的回包可以据此正确转发至家庭电脑。

采用 Webhook 时，GitHub 检测到 Push 事件，要主动与家庭电脑建立一条新的 TCP 连接。此时既没有匹配的 SNAT 状态，也没有相应的 DNAT 规则，路由器无法确定应该将这个连接请求转发给哪台内网主机。

如果家庭路由器具有公网 IPv4 地址，可以配置目的端口映射，将发往指定外网 IP 地址及端口的数据包转发至相应的内网 IP 地址及端口，防火墙也需要允许该入站连接。

[PDF · 由 SSH 引发的思考 · 第 41–42、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>思考链　<strong>家庭路由器的 NAT</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping/home-map" title="端口映射 · 如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？">目的端口映射（DNAT）</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-two-loopbacks"></a>

### 12　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-tunnel-scope"></a>

### 13　SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？

第 25 页把「是否需要监听」和「是否需要公网放行」分成了两列。仍以 Azure 服务器上的 Codex 登录回调为例。

Windows SSH 客户端的 1455、Azure SSH 服务器的 22、Azure Codex 服务的 1455，三个端口均需要监听。其中，只有 Azure SSH 服务器的 22 端口需要公网放行，另外两个 1455 端口均用于各自主机内部的通信。

SSH 隧道并没有消除通信双方对端口的依赖。参与通信的各个服务仍然需要在相应端口正常监听，且各段连接均需满足所在网络的防火墙规则，只是部分端口无须再直接向公网开放。

即使应用层协议本身没有提供加密功能，例如 HTTP，经过 SSH 隧道传输后，也能够在 SSH 隧道两端之间获得加密保护。中间网络设备通常只能直接观察到外层 IP 地址、TCP 端口、数据长度等信息，无法直接读取被封装的应用层数据。

[PDF · 由 SSH 引发的思考 · 第 24–25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

<a name="zh-relay-webhook"></a>

### 14　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-site-rollout"></a>

### 15　使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？

清单中的 node2、node3 属于 prod 组，node1 属于 test 组。第 15 页的操作说明中有一处将 hosts 写成了 all，具体的执行主机可以对照第 16 页的 Playbook 和回显。

第一个 Play 中，hosts 为 prod。使用 yum 模块安装软件包，使用 service 模块启动 httpd 服务，通过 copy 模块将 index.php 复制到 /var/www/html/index.php，并配置防火墙允许 HTTP 流量通过。

接下来使用 uri 模块进行 HTTP 连通性的测试。第二个 Play 中，hosts 为 test，分别访问 `http://172.20.10.12` 和 `http://172.20.10.13`。两个 Task 的执行结果均为 ok，执行这两个 Task 的主机都是 node1。

最后从 control 和 node1 节点的浏览器上分别访问 `http://node2` 和 `http://172.20.10.13`（node3）。第 16 页的两张截图均显示 PHP 信息页。HTTP 连通性和 Playbook 中使用 uri 模块测试的连通性一致，该页面在内网可达。

[PDF · 自动化运维 · 第 7、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="zh-two-updates"></a>

### 16　点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？

图 5.7 是经左侧导航栏跳转的局部刷新的预测页面。点击「房价预测」这个超链接，浏览器发起 GET /predict 请求。配合 target="index" 与 name="index"，将对应的 predict.html 加载到右侧的 iframe 中，跳转页面仅对中间模块进行刷新，不影响其余页面结构。

再看预测页面内部。用户填写完房屋信息，点击「一键预测」，通过 JavaScript 和 jQuery 绑定的点击事件触发 AJAX 异步请求，以 POST 方式将表单提交至 /predict。

预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。图 5.6 中更新的是表单下方 id 为 price 的 h1 标签。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>iframe 与 AJAX 的局部刷新</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-session-handoff"></a>

### 17　房价预测和投资建议分别对应 /predict 和 /aigc 两个路由，如何通过 session 实现跨页面的参数传递？

房价预测与 AIGC 作为两个相对独立但业务逻辑紧密相关的模块，分别对应后端的 /predict 路由与 /aigc 路由。完成房价预测后，后面的投资建议模块还需要用到前面得到的楼盘名称和预测价格。

第 5 章中，/predict 直接返回 {"price": predict(x)}。再看第 6 章图 6.2，先在 /predict 中设定 session。用 session["last_price"] = predict(x) 保存预测价格，用 session["buildings_name"] = request.values.get("buildings_name") 保存楼盘名称。返回给前端的 price 取自 session["last_price"]。

在 /aigc 路由中，使用 /predict 路由中设定的 session。通过 session.get("last_price") 和 session.get("buildings_name") 即可直接获取前一步中存储的预测价格与楼盘名称，无须前端额外传递。

在这次用户会话中，session 状态一直保留，直至用户下一次在 /predict 中提交表单。

[PDF · 毕业设计 · 技术节选 · 原第 79–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>思考链　<strong>使用 session 进行参数传递</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-session/empty-session" title="会话管理 · 未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？">未进行价格预测的情况</a></sub>

<a name="zh-log-options"></a>

### 18　同样基于 TCP Socket，长轮询、SSE 和 WebSocket 的通信方式有何区别？

单独看第 34 页的「基于 TCP Socket 的常见通信方式与端口监听」。以消息通知和实时状态更新为例，采用长轮询时，服务器暂时保留客户端发来的请求，待有新数据或超时后返回响应。

对于 AI 流式输出和实时日志，可以使用 SSE。客户端主动建立 HTTP 连接，服务器通过已有连接持续向客户端发送数据。

即时通信、远程控制和在线协作则是表中列举的 WebSocket 应用场景。WebSocket 在建立连接时借助 HTTP 完成握手和协议升级。升级后，通信双方都可以通过已有的 TCP 连接主动发送 WebSocket 数据帧。

这三种通信方式都由客户端主动建立连接，本地应用无须额外监听 TCP 端口。

[PDF · 由 SSH 引发的思考 · 第 34–35、43–44 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## HTTP

The housing app sends a form from the browser to Flask. The deployment example sends a repository event from GitHub to a receiver. Tracing each HTTP request identifies the roles at both ends.

<details>
<summary>Contents · 18 questions</summary>

- [Why does /predict return an HTML page on one visit and a price on the next?](#en-http-route)
- [When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?](#en-click-serialize)
- [How do p.price and #price in the AJAX callback relate, and where does the number come from?](#en-ajax-price)
- [In the step-by-step example, how does GitHub notify the deployment server after a push?](#en-push-delivery)
- [Who exposes the HTTP endpoint for polling and for webhooks?](#en-poll-push)
- [Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?](#en-keep-alive-role)
- [If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?](#en-upgrade)
- [Does a client need an extra listening port to receive live logs or streamed AI output over SSE?](#en-sse-stream)
- [HTTP and C callbacks both pass an address. When is the address supplied?](#en-callback-pointer)
- [Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?](#en-public-http)
- [Why can a home server poll for commits yet miss GitHub webhooks?](#en-push-home)
- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?](#en-tunnel-scope)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [After Ansible installs a site on two servers, why send HTTP requests from a third machine?](#en-site-rollout)
- [The menu and the prediction button both leave the window in place. Do they update it the same way?](#en-two-updates)
- [How do /predict and /aigc use a Flask session to pass the estimated price and development name between pages?](#en-session-handoff)
- [Long polling, SSE and WebSocket all start at the client. How does data come back?](#en-log-options)

</details>

<a name="en-http-route"></a>

### 01　Why does /predict return an HTML page on one visit and a price on the next?

Figure 5.8 shows four page routes for the index, welcome, prediction and analysis pages, plus a handler for the submitted data. The root route is written as @app.route('/'). Two other decorators use /predict, one for GET and one for POST.

Compare the menu on page 74, the script on page 77 and the routes on page 80. The menu links to /predict. Following it sends a GET. Flask calls pre_pg, which renders predict.html, giving the browser a complete form.

The button sends another request to /predict, this time with POST. Flask calls get_parameter, which reads the fields, fills in the coordinates, runs the prediction and returns the result under price to the page script.

The path and the HTTP method together explain whether to expect an HTML document or a price.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80, 106 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>GET and POST on /predict</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/ajax-price" title="AJAX · How do p.price and #price in the AJAX callback relate, and where does the number come from?">Displaying the estimate</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-click-serialize"></a>

### 02　When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?

Figure 5.6 uses three different names. The button has id submit. The area input has name s. The result area has id price. The two IDs let the script find elements, while the field name travels with the data.

The jQuery click handler finds the form and calls serialize(). The value 90 in figure 5.13 is the entry in the area field named s. The development, floor count and construction year use buildings_name, total_floor and build_time.

AJAX sends those pairs in a POST to /predict. In figure 5.8 Flask reads the string through request.values.get("s") and converts it to a number. For the multiple selections under orientation, the handler calls request.values.getlist("orientation").

[PDF · Housing project · excerpts · original pp. 70–71, 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Serializing the form</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>

<a name="en-ajax-price"></a>

### 03　How do p.price and #price in the AJAX callback relate, and where does the number come from?

Read back from the model. In figure 5.12 predict(x) loads the saved model from static/models, passes one row to model.predict(x) and selects that row’s result with [0]. The view on page 80 returns the number under the key price.

In figure 5.6 success(p) runs in the browser. The argument p holds the response object, so p.price reads the number. The jQuery selector #price locates the empty h1 below the form. The callback writes the number there with a caption and the unit 万元, ten thousand yuan.

The error callback in the same figure displays “连接服务器失败” when the request fails.

[PDF · Housing project · excerpts · original pp. 71–73, 76–77, 79–80, 83 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>Reading path　<strong>Displaying the estimate</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-push-delivery"></a>

### 04　In the step-by-step example, how does GitHub notify the deployment server after a push?

In this example, the repository owner selects Push and enters the deployment server’s HTTP callback address as the Payload URL.

When someone pushes code, GitHub sends an HTTP POST to the registered address. On page 40 the payload has step-by-step in repository.name and refs/heads/main in ref.

The diagram follows the Push event. The deployment server checks the request, creates a job and returns HTTP 200 OK. The code pull, build and deployment follow that response.

The key point is the order. The receiver registers an address before the event occurs. When the event occurs, the provider initiates the callback.

[PDF · Reflections on SSH · pp. 39–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>Reading path　<strong>Git push notification</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/poll-push" title="Webhook · Who exposes the HTTP endpoint for polling and for webhooks?">Polling vs. webhooks</a> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>

<a name="en-poll-push"></a>

### 05　Who exposes the HTTP endpoint for polling and for webhooks?

With polling, the deployment server periodically queries an endpoint that GitHub listens on. Requests still use resources when nothing changes. A longer interval increases the possible delay before a new commit is discovered.

With a webhook, the deployment server provides the endpoint and GitHub sends a request when the event occurs. This avoids idle queries, but the receiver must be reachable, validate requests and handle duplicate or failed deliveries.

Page 41 puts the deployer on a home LAN. Polling requires the deployer to reach GitHub. Direct webhook delivery also requires GitHub to reach the deployer.

[PDF · Reflections on SSH · pp. 39–41 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=41)

> <sub>Reading path　<strong>Polling vs. webhooks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>

<a name="en-keep-alive-role"></a>

### 06　Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?

Page 43 keeps the TCP connection open and asks whether the HTTP roles can switch. Full duplex gives both peers the ability to send bytes. In the HTTP/1.1 exchange shown, the home computer can issue another request over the connection and GitHub can respond. Keeping the connection alive does not swap their HTTP roles.

A webhook requires GitHub to act as the HTTP client and send a request to the receiver’s endpoint. This leads into the comparison with WebSocket.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

> <sub>Reading path　<strong>Reusing the TCP connection</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/upgrade" title="WebSocket · If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?">WebSocket upgrade</a></sub>

<a name="en-upgrade"></a>

### 07　If GitHub pushed events over WebSocket, could it reuse the TCP connection opened from home?

The notes pose a hypothetical repository notification service. The home computer opens a TCP connection, sends an HTTP Upgrade request and receives 101 Switching Protocols in the classic handshake.

The same transport now carries WebSocket frames. Either peer can initiate a message, so the platform could deliver an event down that channel. The notes call this WebSocket event push over a persistent connection. A Webhook uses an HTTP callback.

[PDF · Reflections on SSH · pp. 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=43)

<a name="en-sse-stream"></a>

### 08　Does a client need an extra listening port to receive live logs or streamed AI output over SSE?

Page 34 lists live logs and streamed AI output as uses for SSE. The client establishes an HTTP connection, and the server keeps sending data over it.

Page 35 explains why the receiver needs no separate listening port. Data can travel over an established connection. The table also lists WebSocket, which lets both sides send messages over a persistent connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)

> <sub>Reading path　<strong>Streaming with SSE</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-websocket/log-options" title="WebSocket · Long polling, SSE and WebSocket all start at the client. How does data come back?">Long polling, SSE and WebSocket</a></sub>

<a name="en-callback-pointer"></a>

### 09　HTTP and C callbacks both pass an address. When is the address supplied?

The command-line application starts a temporary HTTP service. The request sent by the browser already includes a redirect_uri. On page 37 that address is `http://127.0.0.1:1455/auth/callback`.

After authorization the identity service returns a redirect. The browser follows it to 127.0.0.1, carrying the authorization code to the listening program.

The notes compare this with download(notify) in C. A function address is supplied up front and notify receives the result later. Both examples specify a recipient before the event. One uses a function address and the other an HTTP address.

[PDF · Reflections on SSH · pp. 28, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>Reading path　<strong>HTTP and function callbacks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/hook-callback" title="Webhook · How do the function pointer, the callback and the hook in the download example relate to a Webhook?">Callbacks, hooks and webhooks</a></sub>

<a name="en-public-http"></a>

### 10　Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?

The internal PC on page 13 first pings 124.126.200.1, then reaches the public HTTP server by name. Edge router R1 translates the source for this outbound request and delivers the response to the original device.

The other browser runs on the simulated public PC and connects to port 8080 on R1’s outside interface. Page 12 maps 100.1.1.1:8080 to 172.16.1.1:80. It is the destination endpoint that changes on the way in.

The home Flask example also exposes 8080, but forwards to 5000.

[PDF · Networking lab 2 · pp. 4–5, 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

---

#### Further reading

<a name="en-push-home"></a>

### 11　Why can a home server poll for commits yet miss GitHub webhooks?

Page 42 contrasts two connections. For polling, the home computer connects to GitHub. Its gateway applies source NAT (SNAT) and keeps mapping and connection-tracking state. A response matching that state can be delivered to the originating machine.

A webhook is a separate request initiated by GitHub. The first packet of this new connection cannot match the return path for the earlier poll. In the home IPv4 network shown, the gateway has no internal destination for it without a destination NAT (DNAT) rule pointing to the service.

That is why page 46 draws a port mapping separately. It identifies the internal destination for new connections. The public endpoint must also be reachable and the firewall must allow the traffic.

[PDF · Reflections on SSH · pp. 41–42, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=42)

> <sub>Reading path　<strong>Reaching a home server</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-port-mapping/home-map" title="Port mapping · Why does a request to public port 8080 reach Flask on port 5000 at home?">Mapping 8080 to 5000</a> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-two-loopbacks"></a>

### 12　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-tunnel-scope"></a>

### 13　Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?

The table on page 25 identifies three listeners. The SSH client on Windows accepts the browser connection on 1455. The SSH server on Azure accepts the SSH connection on 22. The login program listens on Azure’s own port 1455 for the callback.

Only the middle segment crosses the public network. SSH protects its channel information and HTTP data. Devices on that path can still observe the outer IP addresses, TCP ports and data lengths. The two loopback connections are independent, and SSH protection ends at the SSH processes.

The table distinguishes listening from public reachability. Both instances of port 1455 require a listener, but only the SSH service on port 22 needs to be reachable across the public network in this example.

[PDF · Reflections on SSH · pp. 24–25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

<a name="en-relay-webhook"></a>

### 14　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-site-rollout"></a>

### 15　After Ansible installs a site on two servers, why send HTTP requests from a third machine?

One line on page 15 mentions all, while the playbook and output on page 16 clearly separate prod and test.

The first play installs packages on node2 and node3 in prod, starts httpd, copies index.php and allows HTTP through the firewall. The second switches hosts to test. The uri module on node1 contacts 172.20.10.12 and 172.20.10.13. Both requests appear under node1 with an ok result.

Finally, browsers on control and node1 show the PHP information pages for `http://node2` and `http://172.20.10.13` respectively. The log identifies the client that ran the checks, and the screenshots show the content returned.

[PDF · IT automation · pp. 7, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="en-two-updates"></a>

### 16　The menu and the prediction button both leave the window in place. Do they update it the same way?

The Layui shell stays visible when a menu link targets the iframe. The browser loads the GET response from /predict into that frame. A whole child document replaces the welcome page.

By the time the prediction button is clicked, the form is already loaded. jQuery sends it in an AJAX POST to the same path. The success callback reads p.price and updates only the element with id price. The first action replaces a child document. The second changes a node inside that document.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Updates with iframe and AJAX</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-session-handoff"></a>

### 17　How do /predict and /aigc use a Flask session to pass the estimated price and development name between pages?

The basic handler on page 80 sends predict(x) straight back under price. Pages 88–90 add a requirement. A later request also needs the development name and estimate from this submission.

In figure 6.2, /predict stores the estimate as last_price in the session and the name as buildings_name. It then returns the same saved estimate under price so the prediction page can display it immediately.

The sidebar later sends a separate GET /aigc. Its handler reads those two keys from the current session to prepare the analysis page. Each subsequent prediction updates the pair, so the page uses the latest estimate.

[PDF · Housing project · excerpts · original pp. 79–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>Reading path　<strong>Sharing data through session</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-session/empty-session" title="Session management · What does the investment advice page show when there is no estimate in the session?">Before the first estimate</a></sub>

<a name="en-log-options"></a>

### 18　Long polling, SSE and WebSocket all start at the client. How does data come back?

Page 34 gives notifications and live status updates as examples of long polling. In this case, the server holds the request until it has data or the request times out. With SSE, used for live logs and streamed AI output, the client establishes an HTTP connection and the server can keep sending data to it.

The table lists instant messaging, remote control and online collaboration as WebSocket examples. In the WebSocket example on pages 43–44, the client requests a protocol upgrade. Once it succeeds, either side can send WebSocket frames over the existing TCP connection. The table on page 34 shows that none of the three requires the local application to listen on a separate TCP port.

[PDF · Reflections on SSH · pp. 34–35, 43–44 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=34)
