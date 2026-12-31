<a name="zh"></a>

← [开发实践](../README.md#development)　/　运行与调试　·　[EN](#en)

## 浏览器

在房价预测系统中，浏览器既可以通过超链接跳转到预测页面，也可以通过 AJAX 提交表单并局部刷新。回到 Codex 的授权过程，浏览器还负责根据重定向地址发起 HTTP 回调。

<details>
<summary>问题目录 · 共 15 问</summary>

- [如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？](#zh-navigation-shell)
- [点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？](#zh-two-updates)
- [预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？](#zh-ajax-price)
- [session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？](#zh-template-context)
- [浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？](#zh-port-listen)
- [点击 `vscode://file/…`，操作系统是怎样唤起 VS Code 并打开指定文件的？](#zh-uri-link)
- [自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？](#zh-uri-or-http)
- [由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？](#zh-callback-pointer)
- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？](#zh-local-two-processes)
- [一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？](#zh-forward-choices)
- [内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？](#zh-public-http)
- [使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？](#zh-site-rollout)
- [创建 Selenium 浏览器实例时，如何启动 Chrome 并使自动化程序接管？](#zh-driver-path)
- [为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？](#zh-browser-inspector)

</details>

<a name="zh-navigation-shell"></a>

### 01　如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？

起始页左端为导航栏，上端和下端为预留，主要内容在中间展示。在这个需求下，一个完整的起始页包含两个 HTML 文件，一个是框架的 index.html，另一个则是展示起始页详细内容的 welcome.html。

图 5.3 在 index.html 中实现左侧导航页跳转和前端局部刷新。左侧使用 layui-side、layui-nav-tree 等设置导航栏，两个超链接的 target 均为 index，href 分别为 /predict 和 /aigc。

对于主要内容仅在中间模块展示的实现，在网页主体区域嵌入一个 name="index" 的 iframe 内联框架，加载 welcome.html 页面，并通过设置 width 和 height 为 100% 使其占满整个内容区域。

配合前面的 target="index"，点击导航菜单项时，就可以将对应页面加载到该 iframe 中，不影响其余页面结构。对照图 5.5 和图 5.7，右侧由欢迎页变为房价预测表单，左侧仍为导航栏。

[PDF · 毕业设计 · 技术节选 · 原第 73–75、78–80 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>左侧导航页跳转</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-browser/two-updates" title="浏览器 · 点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？">iframe 与 AJAX 的局部刷新</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-two-updates"></a>

### 02　点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？

图 5.7 是经左侧导航栏跳转的局部刷新的预测页面。点击「房价预测」这个超链接，浏览器发起 GET /predict 请求。配合 target="index" 与 name="index"，将对应的 predict.html 加载到右侧的 iframe 中，跳转页面仅对中间模块进行刷新，不影响其余页面结构。

再看预测页面内部。用户填写完房屋信息，点击「一键预测」，通过 JavaScript 和 jQuery 绑定的点击事件触发 AJAX 异步请求，以 POST 方式将表单提交至 /predict。

预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。图 5.6 中更新的是表单下方 id 为 price 的 h1 标签。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>iframe 与 AJAX 的局部刷新</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-ajax-price"></a>

### 03　预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？

第 83 页讲的是 Flask 与模型的交互。图 5.12 中，predict(x) 加载先前训练好的、保存在本地 static/models 目录下的模型。调用 model.predict(x)[0] 对用户输入的特征数据进行预测，并返回第一个也是唯一一个预测结果。

模型给出价格后返回到 Flask 出口，图 5.8 中以字典形式 {"price": predict(x)} 返回给前端。

再回到图 5.6。前端脚本中通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。$("#price") 定位到表单下方 id 为 price 的 h1 标签，将「你的这套房子目前预测价值」和预测价格、单位「万元」显示在这里。

同一段代码中还写了 error 回调，请求失败时提示「连接服务器失败」。

[PDF · 毕业设计 · 技术节选 · 原第 71–73、76–77、79–80、83 页 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>思考链　<strong>预测结果的返回与展示</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-template-context"></a>

### 04　session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？

再看 /aigc GET 的 Flask 路由函数。前面使用 buildings_name = session.get("buildings_name") 获取楼盘名称，最后一句为 render_template("aigc.html", result=result, price=price, name=buildings_name)。

Flask 会查找名为 aigc.html 的模板文件，随后会将函数中以关键字形式传入的变量（这里是 result、price 和 name）传递给模板引擎 Jinja2。

其中 name=buildings_name，传递给模板的变量名为 name，对应的值才是前面取得的楼盘名称。因此，图 6.5 在 aigc.html 中用 {{ name }} 展示楼盘名称。

Jinja2 会自动将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。图 6.6 展示了最终效果。

[PDF · 毕业设计 · 技术节选 · 原第 88、90、92–93、106 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>向 Jinja2 模板传递变量</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-port-listen"></a>

### 05　浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？

以客户端访问 Web 服务器为例，客户端为 192.168.1.10:52346，服务端为 192.168.1.20:443。双方都使用了端口，但只有服务端监听端口。

使用端口，是指进程通过 TCP 或 UDP 进行通信时，需要使用端口号标识通信端点。监听端口，是指在 TCP 通信中，进程通过 listen() 进入监听状态，等待其他进程主动建立连接。

这里需要区分「主动建立连接」与「主动发送数据」。由于 TCP 具有全双工通信的特性，连接建立后，通信双方均可通过已有连接同时发送和接收数据。即使服务器主动向客户端推送数据，客户端也无需额外监听端口。

因此，决定一个进程是否需要监听端口的关键，在于它是否需要接受其他进程主动发起的新连接，与数据的传输方向没有必然关系。

[PDF · 由 SSH 引发的思考 · 第 34–35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>思考链　<strong>使用端口与监听端口</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/event-directions" title="Webhook · 采用 HTTP 轮询、WebSocket 和 Webhook 时，家庭电脑是否需要监听 TCP 端口？">TCP 端口监听</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · 家庭路由器维持着 SNAT 状态，那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？">为何不能直接复用 TCP</a></sub>

<a name="zh-uri-link"></a>

### 06　点击 `vscode://file/…`，操作系统是怎样唤起 VS Code 并打开指定文件的？

URI Scheme 是 URI 的组成部分，位于第一个冒号之前，用于指定该 URI 所采用的方案。以 `vscode://file/…` 为例，vscode 就是 VS Code 自定义的 URI Scheme。

点击链接，唤起 VS Code 并打开指定文件。这一过程中，浏览器识别 URI Scheme，并请求操作系统进行处理。操作系统查找与该 URI Scheme 关联的应用程序，经必要的用户确认后，启动或唤起 VS Code。VS Code 接收并解析 URI，获取其中携带的参数。

同一张表里还有 mailto 和 tel，分别用于唤起默认邮件客户端和拨号应用。二者属于标准 URI Scheme，而 wemeet 和 vscode 等属于应用程序自定义的 URI Scheme。

[PDF · 由 SSH 引发的思考 · 第 35–36 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>思考链　<strong>URI Scheme 的注册与分发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme/uri-entry" title="URI Scheme · URI Scheme 除了在浏览器地址栏中使用，还可以在哪些地方使用？">URI 的调用方式</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme/uri-or-http" title="URI Scheme · 自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？">URI Scheme 与本地 HTTP 回调</a></sub>

<a name="zh-uri-or-http"></a>

### 07　自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？

以第三方授权回调为例。假设应用程序在安装时向操作系统注册了 myapp 这一 URI Scheme，授权完成后，浏览器访问 `myapp://callback`?code=123456。

这里 myapp 是自定义的 URI Scheme，callback 是该 URI 的主机（host）部分，具体含义由应用程序定义。code=123456 是要传递给应用程序的查询参数。操作系统可以唤起目标应用程序，由目标应用程序接收并解析该 URI。

再看本地 HTTP 回调，回调地址为 `http://localhost:1455/callback`。它基于 TCP Socket 实现，目标应用需要提前运行，在本机监听相应的 TCP 端口，等待浏览器发起 HTTP 请求。

两种方式均可实现本地应用之间的信息传递。自定义 URI Scheme 借助操作系统的 URI 注册与分发机制，完成应用的定位、唤起及参数传递，这一交互过程本身无须依赖 TCP/IP 协议栈，也无须监听网络端口。

[PDF · 由 SSH 引发的思考 · 第 35–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>思考链　<strong>URI Scheme 与本地 HTTP 回调</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-callback/callback-pointer" title="HTTP 回调 · 由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？">HTTP 回调与回调函数</a></sub>

<a name="zh-callback-pointer"></a>

### 08　由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？

以 Codex CLI 的授权过程为例，浏览器最开始向认证服务器发起授权请求时，就已经通过 redirect_uri 指定了回调地址 `http://127.0.0.1:1455/auth/callback`。

授权完成后，认证服务器通过 HTTP 重定向，让浏览器向本地临时启动的 HTTP 服务发送携带授权码的请求。这里实际访问 127.0.0.1 的是浏览器。

再看 C 语言中的回调函数。在最开始调用 download(notify) 时，就已经通过函数参数传入了回调函数 notify 的地址。正是因为提前传入了该地址，download() 才能在下载完成后，通过函数指针 callback 调用指定的函数并传递执行结果。

二者的共同之处在于，在任务发起之初，就已经将后续回调所需的目标信息一并传入。待任务完成后，再根据先前传入的信息触发回调并传递执行结果。

[PDF · 由 SSH 引发的思考 · 第 28、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>思考链　<strong>HTTP 回调与回调函数</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/hook-callback" title="Webhook · 由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？">回调函数、Hook 与 Webhook</a></sub>

<a name="zh-two-loopbacks"></a>

### 09　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

---

#### 延伸阅读

<a name="zh-local-two-processes"></a>

### 10　浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？

浏览器和 Codex 是两个独立的进程，即使运行在同一台计算机上，它们之间也涉及进程间通信。以授权过程为例，浏览器需要将授权码传递给 Codex。

如果二者在同一台主机上，Codex 可以临时启动 HTTP 服务，监听 1455 端口。浏览器根据重定向地址访问 127.0.0.1:1455。这个过程经过 TCP/IP 协议栈，无须经过物理网卡。

回到笔记前面的例子，浏览器在 Windows 上，Codex 运行在 Azure 服务器上。这里涉及的就是跨主机的进程间通信。

[PDF · 由 SSH 引发的思考 · 第 28、33–34、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>浏览器与 Codex 的进程间通信</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/two-loopbacks" title="本地端口转发 · 在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？">localhost 指哪台主机</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a></sub>

<a name="zh-forward-choices"></a>

### 11　一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？

由于 Shell 会话和端口转发分别使用独立的逻辑通道，因此 SSH 可以在不启动远程 Shell 的情况下提供端口转发服务。通过 -N 参数即可实现。

同时，得益于 SSH 的多路复用机制，还可以在一条 SSH 连接中配置多条端口转发规则。第 32 页最后一个例子中，-L 指定了两条本地端口转发规则，端口分别为 1455、5000，-R 指定了一条远程端口转发规则，端口为 10808。

这两种端口转发方式均需要预先指定目标地址和端口。再看动态端口转发（-D），SSH 客户端在 Windows 本地监听 1080 端口，并充当 SOCKS 代理服务器，浏览器等应用程序可以在建立连接时动态指定访问目标。

[PDF · 由 SSH 引发的思考 · 第 31–32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

<a name="zh-public-http"></a>

### 12　内网主机访问公网 HTTP 服务器，和公网 PC 通过 R1 访问内网 HTTP 服务器，NAT 配置有什么区别？

《网络搭建实验 2》中，先在 R1 上配置 ACL，配置 NAT 的出、入接口，引用 ACL 进行源地址转换，完成对企业内网中出网流量的回包。第 13 页中，内网 PC 先 ping 124.126.200.1，再使用域名访问公网 HTTP 服务器。

另一个方向是在 R1 上配置 NAT 端口映射。外网 PC 可实现通过 R1 的 8080 端口对企业内网 HTTP 服务器 80 端口的访问。第 12 页的配置对应第 13 页最后一张图，浏览器中访问的是 100.1.1.1:8080，企业内网 HTTP 服务器为 172.16.1.1:80。

《由 SSH 引发的思考》中也有一张端口映射图。家庭路由器将公网 8080 端口映射到 Flask 服务的 5000 端口。这里的 R1 则将 8080 端口映射到企业内网 HTTP 服务器的 80 端口。

[PDF · 网络搭建实验 2 · 第 4–5、12–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

<a name="zh-site-rollout"></a>

### 13　使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？

清单中的 node2、node3 属于 prod 组，node1 属于 test 组。第 15 页的操作说明中有一处将 hosts 写成了 all，具体的执行主机可以对照第 16 页的 Playbook 和回显。

第一个 Play 中，hosts 为 prod。使用 yum 模块安装软件包，使用 service 模块启动 httpd 服务，通过 copy 模块将 index.php 复制到 /var/www/html/index.php，并配置防火墙允许 HTTP 流量通过。

接下来使用 uri 模块进行 HTTP 连通性的测试。第二个 Play 中，hosts 为 test，分别访问 `http://172.20.10.12` 和 `http://172.20.10.13`。两个 Task 的执行结果均为 ok，执行这两个 Task 的主机都是 node1。

最后从 control 和 node1 节点的浏览器上分别访问 `http://node2` 和 `http://172.20.10.13`（node3）。第 16 页的两张截图均显示 PHP 信息页。HTTP 连通性和 Playbook 中使用 uri 模块测试的连通性一致，该页面在内网可达。

[PDF · 自动化运维 · 第 7、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="zh-driver-path"></a>

### 14　创建 Selenium 浏览器实例时，如何启动 Chrome 并使自动化程序接管？

首先安装 Chrome 浏览器及对应版本的 ChromeDriver，确保与本地浏览器兼容。下面以 Chrome WebDriver 为例，创建 Selenium 浏览器实例，启动 Chrome 并使得自动化程序接管。

看图 3.4。先创建 ops = ChromeOptions()，使用 Popen 启动 Chrome，指定的远程调试端口为 13141。接下来通过 ops.add_experimental_option 将 debuggerAddress 设置为 localhost:13141。

图中最后一行写的是 b = Chrome(options=ops, service=service)，旁边的注释是「接管浏览器」。再看图 3.7，后面通过 b.get 访问二手房成交查询页面。

[PDF · 毕业设计 · 技术节选 · 原第 13–14、31–32 页 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>思考链　<strong>创建 Chrome 浏览器实例</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-browser-devtools/browser-inspector" title="浏览器调试器 · 为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？">分析一、二级页面的标签结构</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-selenium/listing-flow" title="Selenium WebDriver · 如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？">爬取结果的转换与保存</a></sub>

<a name="zh-browser-inspector"></a>

### 15　为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？

分析二手房成交查询页面中的 HTML 标签结构时，需要分别查看一级成交列表页面和二级成交二手房详细信息页面。

图 3.5 是二手房成交一级列表页面。浏览器开发者工具的 Elements 中选中了一条房源对应的 li，展开后能看到 class 为 img 的 a 标签和 class 为 info 的 div。再看图 3.7 的程序，获取该页所有房子的 URL 时，用的是选择器 div.title &gt; a，取出的是 href。

图 3.6 是二手房成交二级详情页面。在「基本信息」中，图上标出的是「基本属性」右边的 div.content。展开后能看到一个 ul，下面的 li 分别列出房屋户型、所在楼层、建筑面积、户型结构等属性。图 3.7 用 div.introContent ul &gt; li 逐项取得这些信息。

[PDF · 毕业设计 · 技术节选 · 原第 31–32 页 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>思考链　<strong>分析一、二级页面的标签结构</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-selenium/listing-flow" title="Selenium WebDriver · 如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？">爬取结果的转换与保存</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Run & debug　·　[简中](#zh)

## Browser

In the housing application a browser loads the prediction page and submits a form over AJAX. In the Codex login flow it follows a redirect to a local HTTP service.

<details>
<summary>Contents · 15 questions</summary>

- [Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?](#en-navigation-shell)
- [The menu and the prediction button both leave the window in place. Do they update it the same way?](#en-two-updates)
- [How do p.price and #price in the AJAX callback relate, and where does the number come from?](#en-ajax-price)
- [Where does buildings_name in the session become name in the Jinja2 template?](#en-template-context)
- [How can a browser use a local port without listening on it?](#en-port-listen)
- [When a link starts with `vscode://`, what do the browser, OS and editor each do?](#en-uri-link)
- [How does handing a result to a registered application differ from calling a local HTTP listener?](#en-uri-or-http)
- [HTTP and C callbacks both pass an address. When is the address supplied?](#en-callback-pointer)
- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?](#en-local-two-processes)
- [Can one SSH connection handle multiple forwards without an interactive shell?](#en-forward-choices)
- [Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?](#en-public-http)
- [After Ansible installs a site on two servers, why send HTTP requests from a third machine?](#en-site-rollout)
- [Why does Figure 3.4 use the same port when starting Chrome and connecting WebDriver?](#en-driver-path)
- [Once a script controls Chrome, why inspect both listings and detail pages in DevTools?](#en-browser-inspector)

</details>

<a name="en-navigation-shell"></a>

### 01　Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?

Look for the two matching uses of index in figure 5.3. The layui-side and layui-nav-tree classes lay out the sidebar in index.html. The main area holds an iframe named index, initially showing the welcome page and sized to fill that area.

The links have /predict and /aigc as their destinations and both target the frame named index. The browser uses href to choose the address and target to find the frame that receives the response. The GET response replaces only the welcome page in that frame.

Compare pages 75 and 78. The form has replaced the slides, while the menu remains. Layui provides the layout. The matching link target and frame name determine where navigation lands.

[PDF · Housing project · excerpts · original pp. 73–75, 78–80 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>Navigation in the sidebar</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-browser/two-updates" title="Browser · The menu and the prediction button both leave the window in place. Do they update it the same way?">Updates with iframe and AJAX</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-two-updates"></a>

### 02　The menu and the prediction button both leave the window in place. Do they update it the same way?

The Layui shell stays visible when a menu link targets the iframe. The browser loads the GET response from /predict into that frame. A whole child document replaces the welcome page.

By the time the prediction button is clicked, the form is already loaded. jQuery sends it in an AJAX POST to the same path. The success callback reads p.price and updates only the element with id price. The first action replaces a child document. The second changes a node inside that document.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Updates with iframe and AJAX</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-ajax-price"></a>

### 03　How do p.price and #price in the AJAX callback relate, and where does the number come from?

Read back from the model. In figure 5.12 predict(x) loads the saved model from static/models, passes one row to model.predict(x) and selects that row’s result with [0]. The view on page 80 returns the number under the key price.

In figure 5.6 success(p) runs in the browser. The argument p holds the response object, so p.price reads the number. The jQuery selector #price locates the empty h1 below the form. The callback writes the number there with a caption and the unit 万元, ten thousand yuan.

The error callback in the same figure displays “连接服务器失败” when the request fails.

[PDF · Housing project · excerpts · original pp. 71–73, 76–77, 79–80, 83 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>Reading path　<strong>Displaying the estimate</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-template-context"></a>

### 04　Where does buildings_name in the session become name in the Jinja2 template?

Follow the development from page 90 to page 92. The view reads buildings_name from the session into a local variable of the same name. In render_template, the argument name=buildings_name takes the value on the right and exposes it under the template name on the left.

That lets aigc.html display the development with {{ name }}. The estimate and analysis text follow the same path as price and result. The appendix on page 106 preserves the call, while page 93 shows the three values in the rendered page.

The browser receives populated HTML.

[PDF · Housing project · excerpts · original pp. 88, 90, 92–93, 106 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>Passing variables to Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-port-listen"></a>

### 05　How can a browser use a local port without listening on it?

On page 34, the browser connects from 192.168.1.10:52346 to 192.168.1.20:443. The server calls listen() and listens on 443 for incoming connections. The browser initiates the connection and identifies its own end with 52346.

Page 35 distinguishes starting a connection from sending data. An established TCP connection is full duplex. Either endpoint can send data over the connection, so the browser can receive a message the server sends back over it. A program needs to listen when it must accept a new incoming TCP connection.

[PDF · Reflections on SSH · pp. 34–35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>Reading path　<strong>Using a port vs. listening</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/event-directions" title="Webhook · When a home computer uses polling, WebSocket or a Webhook, which of these requires a listening TCP port?">Which side listens</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http-keep-alive/keep-alive-role" title="HTTP Keep-Alive · Why can’t a Webhook reuse the TCP connection that the home computer opened to GitHub, even with SNAT state in place?">Reusing the TCP connection</a></sub>

<a name="en-uri-link"></a>

### 06　When a link starts with `vscode://`, what do the browser, OS and editor each do?

The notes use `vscode://file/…` as an example. The part before the first colon identifies the scheme. The browser passes it to the operating system, which looks up a registered handler, requests confirmation where needed, then starts or activates the editor.

VS Code receives the complete URI and interprets its file information. Page 36 also shows mailto opening a message with a recipient already filled in and wemeet starting the meeting client from an invitation. The same table lists tel for opening the dialer. It groups mailto and tel as standard schemes and wemeet and vscode as application-defined schemes.

[PDF · Reflections on SSH · pp. 35–36 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>Reading path　<strong>Opening a file by URI</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-uri-scheme/uri-entry" title="URI Scheme · Why can a VS Code file link also work outside a browser?">Other URI entry points</a> → <a href="https://vvangce.github.io/vvangce/#en-note-uri-scheme/uri-or-http" title="URI Scheme · How does handing a result to a registered application differ from calling a local HTTP listener?">URI scheme or HTTP callback</a></sub>

<a name="en-uri-or-http"></a>

### 07　How does handing a result to a registered application differ from calling a local HTTP listener?

The example on page 36 uses `myapp://callback`?code=123456 to return an authorization code. The application registered myapp with the OS when it was installed. The host part, callback, is interpreted by the application. The query parameter code=123456 is the information passed to it. The OS can launch the application and hand it the URI.

The local HTTP example is `http://localhost:1455/callback`. It reaches an HTTP server over a TCP socket on the loopback interface, so the application must already be running and listening on that port.

Both methods pass information between local applications. With a registered custom URI scheme, the operating system can find and open the application and pass it the parameters without using the TCP/IP stack or a listening network port.

[PDF · Reflections on SSH · pp. 35–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>Reading path　<strong>URI scheme or HTTP callback</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-callback/callback-pointer" title="HTTP callbacks · HTTP and C callbacks both pass an address. When is the address supplied?">HTTP and function callbacks</a></sub>

<a name="en-callback-pointer"></a>

### 08　HTTP and C callbacks both pass an address. When is the address supplied?

The command-line application starts a temporary HTTP service. The request sent by the browser already includes a redirect_uri. On page 37 that address is `http://127.0.0.1:1455/auth/callback`.

After authorization the identity service returns a redirect. The browser follows it to 127.0.0.1, carrying the authorization code to the listening program.

The notes compare this with download(notify) in C. A function address is supplied up front and notify receives the result later. Both examples specify a recipient before the event. One uses a function address and the other an HTTP address.

[PDF · Reflections on SSH · pp. 28, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>Reading path　<strong>HTTP and function callbacks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/hook-callback" title="Webhook · How do the function pointer, the callback and the hook in the download example relate to a Webhook?">Callbacks, hooks and webhooks</a></sub>

<a name="en-two-loopbacks"></a>

### 09　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

---

#### Further reading

<a name="en-local-two-processes"></a>

### 10　Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?

The browser and Codex are separate processes. When authorization finishes, the browser has to deliver the code to Codex.

On one host, Codex can temporarily listen for HTTP on port 1455 and the browser follows the redirect to 127.0.0.1:1455. The request uses the TCP/IP stack without going through a physical network adapter.

In the earlier example the browser runs on Windows and Codex runs on the Azure server. In that case the two processes are on separate hosts.

[PDF · Reflections on SSH · pp. 28, 33–34, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Browser and Codex processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/two-loopbacks" title="Local port forwarding · Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?">What localhost refers to</a> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a></sub>

<a name="en-forward-choices"></a>

### 11　Can one SSH connection handle multiple forwards without an interactive shell?

The example on page 32 keeps two local rules (-L, ports 1455 and 5000) and one remote rule (-R, port 10808) on the same SSH connection. Incoming connections get separate logical channels. SSH processes handle the listeners and forwarding. An interactive shell has its own session channel, so forwarding can run without starting a remote shell by using -N.

The comparison table distinguishes three cases. For local forwarding the client listens and the server connects to a fixed target. For remote forwarding the server listens and the client connects to a fixed target. With dynamic forwarding (-D) the client listens on port 1080 in this example and a SOCKS-aware application supplies the destination in its request.

[PDF · Reflections on SSH · pp. 31–32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=32)

<a name="en-public-http"></a>

### 12　Both browser screenshots show a web page. How does the request direction distinguish outbound translation from inbound mapping?

The internal PC on page 13 first pings 124.126.200.1, then reaches the public HTTP server by name. Edge router R1 translates the source for this outbound request and delivers the response to the original device.

The other browser runs on the simulated public PC and connects to port 8080 on R1’s outside interface. Page 12 maps 100.1.1.1:8080 to 172.16.1.1:80. It is the destination endpoint that changes on the way in.

The home Flask example also exposes 8080, but forwards to 5000.

[PDF · Networking lab 2 · pp. 4–5, 12–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=13)

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

<a name="en-site-rollout"></a>

### 13　After Ansible installs a site on two servers, why send HTTP requests from a third machine?

One line on page 15 mentions all, while the playbook and output on page 16 clearly separate prod and test.

The first play installs packages on node2 and node3 in prod, starts httpd, copies index.php and allows HTTP through the firewall. The second switches hosts to test. The uri module on node1 contacts 172.20.10.12 and 172.20.10.13. Both requests appear under node1 with an ok result.

Finally, browsers on control and node1 show the PHP information pages for `http://node2` and `http://172.20.10.13` respectively. The log identifies the client that ran the checks, and the screenshots show the content returned.

[PDF · IT automation · pp. 7, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="en-driver-path"></a>

### 14　Why does Figure 3.4 use the same port when starting Chrome and connecting WebDriver?

Page 14 pairs the installed Chrome browser with a compatible version of ChromeDriver. In Figure 3.4 the script creates ops = ChromeOptions() and then starts Chrome using Popen with its remote debugging port set to 13141.

The ChromeOptions object sets debuggerAddress to localhost:13141, pointing to that browser instance. The last line, b = Chrome(options=ops, service=service), is annotated as the point where the program takes control of the browser.

In Figure 3.7 the script uses b.get to open the listings page, collects the property links and then visits the detail pages.

[PDF · Housing project · excerpts · original pp. 13–14, 31–32 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>Reading path　<strong>Creating the Chrome instance</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-browser-devtools/browser-inspector" title="Browser debugger · Once a script controls Chrome, why inspect both listings and detail pages in DevTools?">Listing and detail pages</a> → <a href="https://vvangce.github.io/vvangce/#en-note-selenium/listing-flow" title="Selenium WebDriver · How does the script visit the detail pages and save one CSV row for each property?">Saving the data as CSV</a></sub>

<a name="en-browser-inspector"></a>

### 15　Once a script controls Chrome, why inspect both listings and detail pages in DevTools?

The first page supplies the property URLs. The second supplies the details of each property.

Figure 3.5 highlights a listing’s li in the Elements panel. Its children include an a element with class img and a div with class info. The code in Figure 3.7 uses div.title &gt; a to find the title links and reads their href values.

Figure 3.6 highlights div.content next to 基本属性, the basic attributes in the property information section. Its ul contains entries for the layout, floor, area and other attributes. The program in Figure 3.7 reads those entries with div.introContent ul &gt; li.

[PDF · Housing project · excerpts · original pp. 31–32 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>Reading path　<strong>Listing and detail pages</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-selenium/listing-flow" title="Selenium WebDriver · How does the script visit the detail pages and save one CSV row for each property?">Saving the data as CSV</a></sub>
