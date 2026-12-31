<a name="zh"></a>

← [开发实践](../README.md#development)　/　开发底座　·　[EN](#en)

## VS Code

以 `vscode://file/…` 为例，点击超链接即可唤起 VS Code 并打开指定文件。除了浏览器地址栏，还有哪些入口支持 URI 的解析与分发？

<a name="zh-uri-link"></a>

### 01　点击 `vscode://file/…`，操作系统是怎样唤起 VS Code 并打开指定文件的？

URI Scheme 是 URI 的组成部分，位于第一个冒号之前，用于指定该 URI 所采用的方案。以 `vscode://file/…` 为例，vscode 就是 VS Code 自定义的 URI Scheme。

点击链接，唤起 VS Code 并打开指定文件。这一过程中，浏览器识别 URI Scheme，并请求操作系统进行处理。操作系统查找与该 URI Scheme 关联的应用程序，经必要的用户确认后，启动或唤起 VS Code。VS Code 接收并解析 URI，获取其中携带的参数。

同一张表里还有 mailto 和 tel，分别用于唤起默认邮件客户端和拨号应用。二者属于标准 URI Scheme，而 wemeet 和 vscode 等属于应用程序自定义的 URI Scheme。

[PDF · 由 SSH 引发的思考 · 第 35–36 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>思考链　<strong>URI Scheme 的注册与分发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme/uri-entry" title="URI Scheme · URI Scheme 除了在浏览器地址栏中使用，还可以在哪些地方使用？">URI 的调用方式</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme/uri-or-http" title="URI Scheme · 自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？">URI Scheme 与本地 HTTP 回调</a></sub>

<a name="zh-uri-entry"></a>

### 02　URI Scheme 除了在浏览器地址栏中使用，还可以在哪些地方使用？

URI Scheme 可以在多种支持 URI 解析与分发的入口中使用，包括浏览器地址栏、文件资源管理器地址栏、运行窗口（Win + R）、命令行终端（CMD、PowerShell），以及网页、Word、PDF 等文档中的超链接。应用程序也可以通过编程接口调用相应的 URI。

以唤起 VS Code 为例，入口可以不同，操作系统仍然根据注册的 URI Scheme 查找对应的应用程序，具体参数由应用程序自行解析。

[PDF · 由 SSH 引发的思考 · 第 35–36 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>思考链　<strong>URI 的调用方式</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme/uri-or-http" title="URI Scheme · 自定义 URI Scheme 与本地 HTTP 回调都能在本机应用之间传递信息，二者有什么区别？">URI Scheme 与本地 HTTP 回调</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http-callback/callback-pointer" title="HTTP 回调 · 由 HTTP 回调联想到用函数指针实现的回调过程。回调地址是什么时候传进去的？">HTTP 回调与回调函数</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Dev platform　·　[简中](#zh)

## VS Code

A `vscode://` link in a web page can open a file in the editor. Following that click separates the browser’s handoff, the operating system’s lookup and the editor’s interpretation of its arguments.

<a name="en-uri-link"></a>

### 01　When a link starts with `vscode://`, what do the browser, OS and editor each do?

The notes use `vscode://file/…` as an example. The part before the first colon identifies the scheme. The browser passes it to the operating system, which looks up a registered handler, requests confirmation where needed, then starts or activates the editor.

VS Code receives the complete URI and interprets its file information. Page 36 also shows mailto opening a message with a recipient already filled in and wemeet starting the meeting client from an invitation. The same table lists tel for opening the dialer. It groups mailto and tel as standard schemes and wemeet and vscode as application-defined schemes.

[PDF · Reflections on SSH · pp. 35–36 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=36)

> <sub>Reading path　<strong>Opening a file by URI</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-uri-scheme/uri-entry" title="URI Scheme · Why can a VS Code file link also work outside a browser?">Other URI entry points</a> → <a href="https://vvangce.github.io/vvangce/#en-note-uri-scheme/uri-or-http" title="URI Scheme · How does handing a result to a registered application differ from calling a local HTTP listener?">URI scheme or HTTP callback</a></sub>

<a name="en-uri-entry"></a>

### 02　Why can a VS Code file link also work outside a browser?

Page 35 lists browser and file-manager address bars, the system Run dialog, command-line tools and hyperlinks in web pages, Word documents and PDFs. Applications can also submit a URI programmatically.

The entry point has to support URI dispatch. The registered scheme determines which application is invoked, and that application interprets the parameters. The editor link illustrates this division of responsibilities.

[PDF · Reflections on SSH · pp. 35–36 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=35)

> <sub>Reading path　<strong>Other URI entry points</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-uri-scheme/uri-or-http" title="URI Scheme · How does handing a result to a registered application differ from calling a local HTTP listener?">URI scheme or HTTP callback</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http-callback/callback-pointer" title="HTTP callbacks · HTTP and C callbacks both pass an address. When is the address supplied?">HTTP and function callbacks</a></sub>
