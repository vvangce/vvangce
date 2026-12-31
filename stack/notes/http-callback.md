<a name="zh"></a>

← [开发实践](../README.md#development)　/　Web 通信　·　[EN](#en)

## HTTP 回调

由 HTTP 回调联想到用函数指针实现的回调过程。以 Codex 的授权请求为例，回调地址是什么时候传进去的？授权完成后又是由谁发起 HTTP 请求？

<details>
<summary>问题目录 · 共 7 问</summary>

- [由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？](#zh-callback-pointer)
- [浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？](#zh-local-two-processes)
- [自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？](#zh-uri-or-http)
- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？](#zh-three-legs)
- [由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？](#zh-hook-callback)
- [以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？](#zh-push-delivery)

</details>

<a name="zh-callback-pointer"></a>

### 01　由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？

以 Codex CLI 的授权过程为例，浏览器最开始向认证服务器发起授权请求时，就已经通过 redirect_uri 指定了回调地址 `http://127.0.0.1:1455/auth/callback`。

授权完成后，认证服务器通过 HTTP 重定向，让浏览器向本地临时启动的 HTTP 服务发送携带授权码的请求。这里实际访问 127.0.0.1 的是浏览器。

再看 C 语言中的回调函数。在最开始调用 download(notify) 时，就已经通过函数参数传入了回调函数 notify 的地址。正是因为提前传入了该地址，download() 才能在下载完成后，通过函数指针 callback 调用指定的函数并传递执行结果。

二者的共同之处在于，在任务发起之初，就已经将后续回调所需的目标信息一并传入。待任务完成后，再根据先前传入的信息触发回调并传递执行结果。

[PDF · 由 SSH 引发的思考 · 第 28、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>思考链　<strong>HTTP 回调与回调函数</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/hook-callback" title="Webhook · 由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？">回调函数、Hook 与 Webhook</a></sub>

<a name="zh-local-two-processes"></a>

### 02　浏览器和 Codex 即使运行在同一台计算机上，为什么也涉及进程间通信？

浏览器和 Codex 是两个独立的进程，即使运行在同一台计算机上，它们之间也涉及进程间通信。以授权过程为例，浏览器需要将授权码传递给 Codex。

如果二者在同一台主机上，Codex 可以临时启动 HTTP 服务，监听 1455 端口。浏览器根据重定向地址访问 127.0.0.1:1455。这个过程经过 TCP/IP 协议栈，无须经过物理网卡。

回到笔记前面的例子，浏览器在 Windows 上，Codex 运行在 Azure 服务器上。这里涉及的就是跨主机的进程间通信。

[PDF · 由 SSH 引发的思考 · 第 28、33–34、36–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>浏览器与 Codex 的进程间通信</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/two-loopbacks" title="本地端口转发 · 在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？">localhost 指哪台主机</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a></sub>

<a name="zh-uri-or-http"></a>

### 03　自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？

以第三方授权回调为例。假设应用程序在安装时向操作系统注册了 myapp 这一 URI Scheme，授权完成后，浏览器访问 `myapp://callback`?code=123456。

这里 myapp 是自定义的 URI Scheme，callback 是该 URI 的主机（host）部分，具体含义由应用程序定义。code=123456 是要传递给应用程序的查询参数。操作系统可以唤起目标应用程序，由目标应用程序接收并解析该 URI。

再看本地 HTTP 回调，回调地址为 `http://localhost:1455/callback`。它基于 TCP Socket 实现，目标应用需要提前运行，在本机监听相应的 TCP 端口，等待浏览器发起 HTTP 请求。

两种方式均可实现本地应用之间的信息传递。自定义 URI Scheme 借助操作系统的 URI 注册与分发机制，完成应用的定位、唤起及参数传递，这一交互过程本身无须依赖 TCP/IP 协议栈，也无须监听网络端口。

[PDF · 由 SSH 引发的思考 · 第 35–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>思考链　<strong>URI Scheme 与本地 HTTP 回调</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-callback/callback-pointer" title="HTTP 回调 · 由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？">HTTP 回调与回调函数</a></sub>

<a name="zh-two-loopbacks"></a>

### 04　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-three-legs"></a>

### 05　浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？

整个端口转发过程涉及三条独立的 TCP 连接。

第一条，Windows 浏览器与 Windows SSH 客户端之间的连接，目标端口为 1455，承载 HTTP 数据。

第二条，Windows SSH 客户端与 Azure SSH 服务器之间已经建立的连接，目标端口为 22，承载 SSH 加密数据。

第三条，Azure SSH 服务器与 Codex 之间的连接，目标端口为 1455，承载 HTTP 数据。

其中，只有第二条 TCP 连接需要经过公网，另外两条 TCP 连接均发生在各自的主机内部。

这也解释了为什么 SSH 端口转发只需要封装应用层数据。原始 TCP 连接在 SSH 客户端处终止，SSH 服务器会向目标服务重新建立一条独立的 TCP 连接。回调请求经过 SSH 封装、加密和传输，另一端解密并解封装，根据通道编号分发，Codex 收到的仍是原始 HTTP 回调请求。HTTP 响应按相反的方向返回。

Codex 收到授权码后，再向认证服务器发起令牌交换请求，完成后续登录流程。

[PDF · 由 SSH 引发的思考 · 第 25、29–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>三条 TCP 连接</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-payload" title="隧道 · SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？">SSH 与 VPN 的数据封装</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

---

#### 延伸阅读

<a name="zh-hook-callback"></a>

### 06　由回调函数又联想到 Hook 以及 Webhook。文件下载的例子里，哪个是 Hook，哪个是回调函数？

仍以文件下载为例。前面是调用 download 时直接传入 notify 的地址。在 Hook 的写法中，程序先定义一个函数指针 onComplete，用它保存回调函数的地址。

onComplete = notify 把回调函数注册到 Hook 上。下载完成后，程序判断 onComplete 是否为空，再通过它调用 notify，传递「下载成功」这一结果。onComplete 用于实现 Hook，notify 才是具体执行处理逻辑的回调函数。

再看 Webhook。第 38 页写的是「服务器先手发包」。以 GitHub 为例，先指定事件类型和 HTTP 回调地址。Push 事件发生后，由 GitHub 作为 HTTP 客户端，主动向接收方提供的 HTTP 接口发送请求。这里就涉及传统通信中客户端与服务器角色的互换。

《Python 笔记》第 24 页也有一个回调函数的例子。calc(10, 20, add) 传入了两个数和一个函数，calc 执行到 oper(x, y) 时才实际调用 add。

[PDF · 由 SSH 引发的思考 · 第 37–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=38)

[PDF · Python 笔记 · 第 24 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=24)

> <sub>思考链　<strong>回调函数、Hook 与 Webhook</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-git/push-delivery" title="Git · 以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？">GitHub 的 Push 事件</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/poll-push" title="Webhook · 从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？">轮询与 Webhook 的区别</a></sub>

<a name="zh-push-delivery"></a>

### 07　以 step-by-step 为例，推送代码后 GitHub 如何通过 Webhook 通知自动化部署服务器？

以 GitHub 的代码推送事件为例，用户可以提前在 GitHub 仓库中配置 Webhook。这里关注的事件为 Push，Payload URL 填写自动化部署服务器提供的 HTTP 回调地址。

当有人向该仓库推送代码时，GitHub 服务器会自动向预先注册的回调地址发送 HTTP POST 请求。第 40 页的请求报文中，repository.name 为 step-by-step，ref 为 refs/heads/main。

再看下面的时序图。GitHub 检测到 Push 事件，主动发送请求。自动化部署服务器校验请求并创建部署任务，返回 HTTP 200 OK，接下来才是代码拉取、项目构建及应用部署。

这里需要注意，在事件发生之前，接收方的地址就已经注册到了事件提供方的系统中。等指定事件发生，由事件提供方主动触发回调。

[PDF · 由 SSH 引发的思考 · 第 39–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>思考链　<strong>GitHub 的 Push 事件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-webhook/poll-push" title="Webhook · 从 HTTP 通信的角度来看，轮询与 Webhook 中客户端与服务端的角色发生了怎样的互换？">轮询与 Webhook 的区别</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-dnat/push-home" title="DNAT · 由 Webhook 引出的一个问题。既然内网主机能够主动访问外部服务器，为什么外部服务器却不能直接主动访问内网主机？">家庭路由器的 NAT</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Web messaging　·　[简中](#zh)

## HTTP callbacks

Where does the Codex login flow specify the callback address? The notes compare the HTTP redirect with a C function callback, then follow the authorization code to the listening process.

<details>
<summary>Contents · 7 questions</summary>

- [HTTP and C callbacks both pass an address. When is the address supplied?](#en-callback-pointer)
- [Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?](#en-local-two-processes)
- [How does handing a result to a registered application differ from calling a local HTTP listener?](#en-uri-or-http)
- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Why does one forwarded HTTP callback involve three TCP connections?](#en-three-legs)
- [How do the function pointer, the callback and the hook in the download example relate to a Webhook?](#en-hook-callback)
- [In the step-by-step example, how does GitHub notify the deployment server after a push?](#en-push-delivery)

</details>

<a name="en-callback-pointer"></a>

### 01　HTTP and C callbacks both pass an address. When is the address supplied?

The command-line application starts a temporary HTTP service. The request sent by the browser already includes a redirect_uri. On page 37 that address is `http://127.0.0.1:1455/auth/callback`.

After authorization the identity service returns a redirect. The browser follows it to 127.0.0.1, carrying the authorization code to the listening program.

The notes compare this with download(notify) in C. A function address is supplied up front and notify receives the result later. Both examples specify a recipient before the event. One uses a function address and the other an HTTP address.

[PDF · Reflections on SSH · pp. 28, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=37)

> <sub>Reading path　<strong>HTTP and function callbacks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/hook-callback" title="Webhook · How do the function pointer, the callback and the hook in the download example relate to a Webhook?">Callbacks, hooks and webhooks</a></sub>

<a name="en-local-two-processes"></a>

### 02　Why is a browser passing an authorization code to Codex an example of interprocess communication, even on one computer?

The browser and Codex are separate processes. When authorization finishes, the browser has to deliver the code to Codex.

On one host, Codex can temporarily listen for HTTP on port 1455 and the browser follows the redirect to 127.0.0.1:1455. The request uses the TCP/IP stack without going through a physical network adapter.

In the earlier example the browser runs on Windows and Codex runs on the Azure server. In that case the two processes are on separate hosts.

[PDF · Reflections on SSH · pp. 28, 33–34, 36–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Browser and Codex processes</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/two-loopbacks" title="Local port forwarding · Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?">What localhost refers to</a> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a></sub>

<a name="en-uri-or-http"></a>

### 03　How does handing a result to a registered application differ from calling a local HTTP listener?

The example on page 36 uses `myapp://callback`?code=123456 to return an authorization code. The application registered myapp with the OS when it was installed. The host part, callback, is interpreted by the application. The query parameter code=123456 is the information passed to it. The OS can launch the application and hand it the URI.

The local HTTP example is `http://localhost:1455/callback`. It reaches an HTTP server over a TCP socket on the loopback interface, so the application must already be running and listening on that port.

Both methods pass information between local applications. With a registered custom URI scheme, the operating system can find and open the application and pass it the parameters without using the TCP/IP stack or a listening network port.

[PDF · Reflections on SSH · pp. 35–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>Reading path　<strong>URI scheme or HTTP callback</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http-callback/callback-pointer" title="HTTP callbacks · HTTP and C callbacks both pass an address. When is the address supplied?">HTTP and function callbacks</a></sub>

<a name="en-two-loopbacks"></a>

### 04　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-three-legs"></a>

### 05　Why does one forwarded HTTP callback involve three TCP connections?

Read the destination ports in the table on page 30 in order. They are 1455, 22 and 1455. First comes the browser’s connection to the local SSH client on Windows. Second is the existing SSH connection between the two machines. Third is the connection from the SSH server on Azure to Codex on that same machine. Only the middle one crosses the public network.

Codex later exchanges the code with the identity service for a token. The three connections in the table describe the forwarded browser callback itself.

The first TCP connection terminates at the SSH client. The client reads the HTTP request, adds channel information, then encapsulates and encrypts the data. The middle connection carries encrypted SSH data. The SSH server on Azure decrypts it, dispatches it by channel number and delivers the original HTTP request to Codex over the third connection. The response follows the reverse path.

[PDF · Reflections on SSH · pp. 25, 29–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Three TCP connections</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-payload" title="Tunneling · Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?">Tunnel payloads</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

---

#### Further reading

<a name="en-hook-callback"></a>

### 06　How do the function pointer, the callback and the hook in the download example relate to a Webhook?

Pages 37–38 of the SSH notes use a file download to explain callbacks and hooks. The first version passes notify to download directly. The second reserves a function pointer called onComplete. The assignment onComplete = notify registers the callback. When the download finishes, the program checks the pointer and invokes it. The hook lets the caller choose the behavior. The function notify supplies that behavior.

With a Webhook, GitHub sends the first request. The repository owner specifies the event and HTTP callback URL in advance. When a Push event occurs, GitHub acts as the HTTP client. The receiving application now provides the HTTP endpoint, reversing the roles in the polling example.

Page 24 of the Python notes gives a separate function callback example. The call calc(10, 20, add) passes two numbers and a function. The function add runs when calc reaches oper(x, y).

[PDF · Reflections on SSH · pp. 37–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=38)

[PDF · Python notes · p. 24 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=24)

> <sub>Reading path　<strong>Callbacks, hooks and webhooks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-git/push-delivery" title="Git · In the step-by-step example, how does GitHub notify the deployment server after a push?">Git push notification</a> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/poll-push" title="Webhook · Who exposes the HTTP endpoint for polling and for webhooks?">Polling vs. webhooks</a></sub>

<a name="en-push-delivery"></a>

### 07　In the step-by-step example, how does GitHub notify the deployment server after a push?

In this example, the repository owner selects Push and enters the deployment server’s HTTP callback address as the Payload URL.

When someone pushes code, GitHub sends an HTTP POST to the registered address. On page 40 the payload has step-by-step in repository.name and refs/heads/main in ref.

The diagram follows the Push event. The deployment server checks the request, creates a job and returns HTTP 200 OK. The code pull, build and deployment follow that response.

The key point is the order. The receiver registers an address before the event occurs. When the event occurs, the provider initiates the callback.

[PDF · Reflections on SSH · pp. 39–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=40)

> <sub>Reading path　<strong>Git push notification</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-webhook/poll-push" title="Webhook · Who exposes the HTTP endpoint for polling and for webhooks?">Polling vs. webhooks</a> → <a href="https://vvangce.github.io/vvangce/#en-note-dnat/push-home" title="DNAT · Why can a home server poll for commits yet miss GitHub webhooks?">Reaching a home server</a></sub>
