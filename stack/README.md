[← 返回主页](../README.md)　/　[EN](./README.en.md)

# 技术栈

[开发实践](#development) · [网络通信](#infrastructure) · [硬件通识](#hardware)

点带 <sup>&#42;</sup> 的技术，打开交互主页上的对应笔记。也可以在页末展开 GitHub 版笔记目录。

<a name="development"></a>

## 开发实践

| 方&nbsp;向 | 技&nbsp;术 |
| --- | --- |
| 开发底座 | <a href="https://vvangce.github.io/vvangce/#zh-note-linux" title="由 control 克隆出三个受控节点，配置主机名与 IP 的绑定关系、SSH 免密登录及 Ansible 清单。后续实训从搭建本地 YUM 仓库到安装、启动和验证服务，都在这几台主机上完成。 · 13 个问题">Linux<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-vs-code" title="以 vscode://file/… 为例，点击超链接即可唤起 VS Code 并打开指定文件。除了浏览器地址栏，还有哪些入口支持 URI 的解析与分发？ · 2 个问题">VS Code<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-git" title="以 GitHub 的代码推送事件为例。用户向仓库推送代码后，自动化部署服务器如何得知仓库有了更新？从传统轮询到 Webhook，再看接收方位于家庭局域网时会遇到什么问题。 · 5 个问题">Git<sup>&#42;</sup></a> · Dev Containers |
| 虚拟化与容器 | WSL · Docker · VMware · Windows Sandbox |
| 包管理与分发 | pip · npm · APT · RPM · WinGet · Docker Registry |
| 构建与链接 | Make · <a href="https://vvangce.github.io/vvangce/#zh-note-gcc" title="《算法总结》在介绍 MinGW 组成时提到了 GCC，接着给出了代码最顶端的 #pragma 指令。后面的 C++ 例子还涉及对象拷贝、引用和数组退化。 · 4 个问题">GCC<sup>&#42;</sup></a> · Maven · Vite · DLL |
| 运行与调试 | Node.js · <a href="https://vvangce.github.io/vvangce/#zh-note-cpython" title="《Python 笔记》将内存模型和对象模型分开讨论。前者涉及对象的存储、引用计数和循环垃圾回收，后者涉及模块对象、类对象、实例对象及各自的命名空间。 · 7 个问题">CPython<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-browser" title="在房价预测系统中，浏览器既可以通过超链接跳转到预测页面，也可以通过 AJAX 提交表单并局部刷新。回到 Codex 的授权过程，浏览器还负责根据重定向地址发起 HTTP 回调。 · 15 个问题">浏览器<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-gdb" title="《算法总结》第 9 页在介绍 MinGW 的组成时，将 GCC 列为编译器、GDB 列为调试器，同时提到了 MinGW-w64 提供的适配代码。 · 1 个问题">GDB<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-python-debugger" title="《Python 笔记》从异常的捕获讲到异常的传递，特别记录了 __traceback__ 的头插法和精细错误标记。房价项目的 Flask 入口中也设置了 debug=True。 · 2 个问题">Python 调试<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-browser-devtools" title="以二手房成交查询页面为例，分别查看一级列表页面和二级详情页面的 HTML 标签结构，再根据相应的 CSS 选择器定位房源链接及各项属性。 · 3 个问题">浏览器调试器<sup>&#42;</sup></a> |
| 打包与发布 | Electron · PyInstaller · Docker Compose |
| 前端开发 | <a href="https://vvangce.github.io/vvangce/#zh-note-javascript" title="在预测页面中，使用 JavaScript 结合 jQuery 绑定按钮的点击事件，触发 AJAX 异步请求，再通过回调函数动态更新标签内容。 · 8 个问题">JavaScript<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-bootstrap" title="前端使用 Bootstrap 构建响应式页面。起始页通过三个滑块介绍系统功能，预测页面则通过文本框、单选框、复选框和下拉选择框获取房屋信息。 · 4 个问题">Bootstrap<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-jquery" title="在 predict.html 中为「一键预测」绑定 click 事件，通过 serialize() 将整个表单序列化为键值对数据。预测完成后，再根据 id 更新相应标签的内容。 · 8 个问题">jQuery<sup>&#42;</sup></a> · React · <a href="https://vvangce.github.io/vvangce/#zh-note-ajax" title="用户在表单中填写房屋信息后，怎样在无须刷新整个页面的情况下提交数据并显示预测结果？毕业设计从 AJAX 请求的发起一直写到 success 回调函数的处理。 · 11 个问题">AJAX<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-css" title="前端页面中使用了输入框和滑块对应的样式类。数据爬取时，自动化程序也使用 CSS 选择器，根据 HTML 标签结构获取房源链接及各项属性。 · 6 个问题">CSS<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-layui" title="起始页左侧为导航栏，主要内容在中间展示。如何配合使用超链接的 target 和 iframe 的 name，实现页面跳转时只刷新中间的内容区域？ · 5 个问题">Layui<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-animate-css" title="起始页分别设置了三个滑块，辅以背景图和介绍文字。图 5.4 中，标题和说明分别使用 fadeInDown 和 fadeInUp，样式文件可在项目的 welcome.html 中核对。 · 2 个问题">Animate.css<sup>&#42;</sup></a> |
| 后端开发 | <a href="https://vvangce.github.io/vvangce/#zh-note-flask" title="房价预测系统基于 Flask 搭建 Web 服务器。后端既要响应页面跳转请求，又要提取表单参数、查询经纬度、调用估价模型，并通过 session 在两个模块之间传递数据。 · 19 个问题">Flask<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2" title="在 /aigc 路由中，Flask 通过 render_template 将楼盘名称、预测价格和投资建议传递给模板。再看 aigc.html 如何使用 Jinja2 模板语法引用这三个变量。 · 5 个问题">Jinja2<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-session" title="房价预测与投资建议是两个相对独立、业务逻辑又紧密相关的模块。如何通过 Flask 的 session 机制，在 /predict 与 /aigc 两个路由之间传递楼盘名称和预测价格？ · 4 个问题">会话管理<sup>&#42;</sup></a> |
| 进程间通信 | <a href="https://vvangce.github.io/vvangce/#zh-note-unix-domain-socket" title="以浏览器和 Codex 为例，即使运行在同一台计算机上，也涉及进程间通信。使用本地套接字和使用回环地址，是否都需要经过 IP 协议栈？ · 2 个问题">Unix Domain Socket<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-shared-memory" title="进程通常拥有独立的虚拟地址空间。在常见的进程间通信机制中，共享内存的基本原理是什么？信号量在进程同步与互斥中又起什么作用？ · 3 个问题">共享内存<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-pipes" title="在常见的进程间通信机制中，管道通过内核缓冲区传递字节流。对照共享内存和本地消息队列，可以看到进程之间还有哪些数据交换方式。 · 2 个问题">管道<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-semaphores" title="进程间通信既包括数据交换和信息传递，也包括协调进程的运行。第 33 页将信号与信号量分开，分别说明异步事件通知、进程同步与互斥。 · 2 个问题">信号量<sup>&#42;</sup></a> |
| Web 通信 | <a href="https://vvangce.github.io/vvangce/#zh-note-http" title="以房价预测系统为例，前端需要通过 HTTP 向 Flask 提交表单。再看 GitHub 的 Webhook，自动化部署服务器反而要提供 HTTP 接口，等待 GitHub 主动发起请求。 · 18 个问题">HTTP<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-websocket" title="TCP 具有全双工通信特性，GitHub 完全可以通过已有连接向家庭电脑主动发送数据。那为何 Webhook 不复用这条连接？由此引出 WebSocket 和 Webhook 的对比。 · 5 个问题">WebSocket<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-webhook" title="由回调函数又联想到 Hook 以及 Webhook。第 38 页提到「服务器先手发包」，以 GitHub 的 Push 事件为例，此时谁是 HTTP 客户端？假设接收方是家庭主机，又为何需要端口映射或内网穿透？ · 9 个问题">Webhook<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-polling" title="短轮询和长轮询都由客户端主动发送请求，区别在于服务器何时返回响应。以扫码登录、任务状态查询和消息通知为例，再看轮询频率与事件通知延迟的关系。 · 5 个问题">长短轮询<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-http-keep-alive" title="HTTP 的连接复用允许客户端通过已有连接继续发送请求。那为何 Webhook 不复用家庭主机与 GitHub 已有的 TCP 连接？ · 2 个问题">HTTP Keep-Alive<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-http-callback" title="由 HTTP 回调联想到用函数指针实现的回调过程。以 Codex 的授权请求为例，回调地址是什么时候传进去的？授权完成后又是由谁发起 HTTP 请求？ · 7 个问题">HTTP 回调<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-uri-scheme" title="点击一个链接，可以唤起 VS Code、腾讯会议或本地邮件客户端。操作系统是怎样根据 URI Scheme 找到对应的应用程序并传递参数的？ · 3 个问题">URI Scheme<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-sse" title="基于 TCP Socket 的通信方式有多种。以 AI 流式输出和实时日志为例，SSE 如何实现服务器持续向客户端发送数据？客户端是否需要额外监听 TCP 端口？ · 3 个问题">SSE<sup>&#42;</sup></a> |
| 数据库 | <a href="https://vvangce.github.io/vvangce/#zh-note-mysql" title="在 MySQL 中建立楼盘名称与经纬度的映射表，通过楼盘名称补全模型需要的两个特征。延伸阅读中的中间表和 SQL 视图出自另一份世界杯信息查询系统的数据库实训。 · 8 个问题">MySQL<sup>&#42;</sup></a> |
| 自动化 | <a href="https://vvangce.github.io/vvangce/#zh-note-ansible" title="以 control 和三个受控节点为例，先使用临时命令，再通过 Playbook 一次为多台主机搭建网站。结合三次执行的回显，看 notify 和 handlers 如何根据 changed 状态执行后续操作。 · 9 个问题">Ansible<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-selenium" title="以 Chrome WebDriver 为例，创建 Selenium 浏览器实例，分析一、二级页面的 HTML 标签结构，获取每套二手房的详细信息，再将爬取结果按行保存为 CSV。 · 4 个问题">Selenium WebDriver<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-chromedriver" title="安装 Chrome 浏览器及对应版本的 ChromeDriver。图 3.4 中，自动化程序先启动 Chrome，再通过指定的调试地址接管该浏览器实例。 · 3 个问题">ChromeDriver<sup>&#42;</sup></a> |
| 灾备 | Veeam · OneDrive |

<a name="infrastructure"></a>

## 网络通信

| 方&nbsp;向 | 技&nbsp;术 |
| --- | --- |
| 远程接入与代理 | <a href="https://vvangce.github.io/vvangce/#zh-note-ssh" title="以 Windows 客户端登录 Linux 服务器为例，阶段一由客户端验证服务器，阶段二由服务器验证客户端用户。身份认证完成后，SSH 又是怎样实现数据封装、多路复用和端口转发的？ · 19 个问题">SSH<sup>&#42;</sup></a> · RDP · <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing" title="我们默认进入的 Shell 仅占用了一个逻辑通道。如果再通过同一条 SSH 连接传输 HTTP 和 MySQL 的数据，SSH 如何区分这些数据并交付给相应的应用程序？ · 6 个问题">SSH 多路复用<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling" title="隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输。对比第 24 页的两张封装图，SSH 端口转发与三层 VPN 所封装的数据有什么区别？ · 9 个问题">隧道<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding" title="在 Azure 服务器上运行 Codex，浏览器却在 Windows 上。授权完成后，浏览器访问的 localhost:1455 是 Windows 本机，怎样将 HTTP 回调交给 Azure 上的 Codex？ · 7 个问题">本地端口转发<sup>&#42;</sup></a> |
| 内网穿透 | <a href="https://vvangce.github.io/vvangce/#zh-note-p2p" title="公网服务器中继需要持续参与业务数据的转发。那么，能否仅借助公网服务器完成初始协调，随后让两台内网主机直接通信？ · 7 个问题">P2P<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay" title="既然 NAT 通常允许内网主机主动访问外部服务器，并通过维持 SNAT 状态实现后续的双向通信，那么能否让通信双方均作为连接的主动发起方？ · 6 个问题">公网中继<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding" title="远程端口转发和本地端口转发的原理相同，变化的是监听端口的位置和主动建立目标 TCP 连接的一方。笔记分别以代理服务和家庭主机上的 Flask 为例。 · 6 个问题">SSH 反向端口转发<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-nat-traversal" title="A 和 B 都是家庭主机，A 往 B 发包，B 那边没配 DNAT，咋弄的？再看双方主动发包的过程，是不是利用了各自的 SNAT 回包状态？ · 6 个问题">NAT 打洞<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-ice" title="NAT 打洞并不保证一定成功。第 55 页把 ICE 的作用概括为收集、测试并选择可用的通信路径。 · 1 个问题">ICE<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-stun" title="公网协调服务器观察到的 IP 地址和端口，可能与内网主机使用的不同。STUN 用于发现 NAT 转换后的外部地址和端口。 · 2 个问题">STUN<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-turn" title="如果两台内网主机无法直接通信，还可以借助公网服务器转发业务数据。第 55 页将 TURN 列为提供中继服务的相关技术。 · 2 个问题">TURN<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking" title="多台设备分别位于不同的网络环境中，如何使它们像处于同一局域网中一样相互访问？从虚拟 IP 地址再看底层的 NAT 打洞、加密隧道和公网中继。 · 2 个问题">虚拟组网<sup>&#42;</sup></a> |
| 二层交换 | <a href="https://vvangce.github.io/vvangce/#zh-note-vlan" title="先根据各部门的主机数量划分网段和 VLAN，实现部门间的二层隔离。再考虑同一 VLAN 内的二层转发，以及配置 VLAN 间路由后如何限制部门间的访问。 · 9 个问题">VLAN<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-trunk" title="主机接入接口配置为 Access，连接核心交换机的接口配置为 Trunk。同一 VLAN 内，二层转发和 VLAN 标签的处理与源、目的端口的类型有什么关系？ · 3 个问题">Trunk<sup>&#42;</sup></a> · Docker 桥接网络 |
| 三层路由 | <a href="https://vvangce.github.io/vvangce/#zh-note-layer-3-switching" title="企业内网由核心交换机的 SVI 接口充当网关，分支内网由路由器的子接口充当网关。实现 VLAN 间通信后，还要解决不同三层交换机下各部门之间的通信问题。 · 10 个问题">三层交换<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-ospf" title="通过调整接口带宽和 cost 实现主备路径冗余，再查看 MultiSw0 学习到的路由条目，使用 traceroute 追踪到达最远网段两端接口所经过的路由器。 · 6 个问题">OSPF<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-dhcp-relay" title="各部门的网关位于核心交换机的 SVI 接口上，而 DHCP 服务器位于出口路由器 R1 上。如何指定 DHCP 请求的中继路径，配置对应的回包路由？ · 2 个问题">DHCP 中继<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-static-routing" title="主公司内网主机能 ping 通 10.0.0.1，为何却无法 ping 通 10.0.0.2？分公司网络和 DHCP 中继两个实验中，都涉及回包路由的配置。 · 4 个问题">静态路由<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-router-on-a-stick" title="分支内网中，交换机仅承担二层转发功能，网关设置在 R4 的不同子接口上。如何通过同一条物理链路实现跨 VLAN 通信？ · 2 个问题">单臂路由<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-svi" title="三层交换机的 SVI 接口可以作为相应 VLAN 的网关。配置 VLAN 间路由后，再看 DHCP 服务器是怎样根据 SVI 接口的 IP 地址判断主机所在网段的。 · 9 个问题">SVI<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-vlsm" title="首先明确各部门的主机数量。为满足最大主机需求的最小地址占用，应该保留几位主机位，如何确定子网掩码、可用 IP 范围及网关？ · 2 个问题">VLSM<sup>&#42;</sup></a> |
| 地址转换 | <a href="https://vvangce.github.io/vvangce/#zh-note-snat" title="家庭主机主动访问 GitHub 时，家庭路由器维持 SNAT 状态。GitHub 返回响应和 GitHub 主动发送 Webhook 请求，对路由器而言有什么区别？ · 12 个问题">SNAT<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-dnat" title="外部主机主动发起连接，路由器如何确定请求应该转发到哪台内网主机的哪个端口？笔记分别以家庭主机的 Flask 服务和企业内网 HTTP 服务器为例。 · 7 个问题">DNAT<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat" title="如果家庭网络处于运营商级 NAT 之后，家庭路由器之外还存在一层用户无法直接控制的 NAT。此时，几种内网穿透方式各有什么限制？ · 4 个问题">CGNAT<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-pat" title="分公司使用三个回环接口模拟三个内网网段。如何在 R1 上结合 ACL 配置 NAT 重载，使三个网段共用一个出口 IP？ · 5 个问题">PAT<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-port-mapping" title="由 Webhook 引出的第一个内网穿透方式是目的端口映射。家庭网络的例子将公网 8080 映射到内网 5000，企业内网实训则映射到 HTTP 服务器的 80 端口。 · 7 个问题">端口映射<sup>&#42;</sup></a> |
| 网络编程 | <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket" title="同样是基于 TCP Socket 的通信，为什么有的进程需要监听端口，有的进程无须监听端口？这里需要区分主动建立连接和主动发送数据。 · 11 个问题">TCP Socket<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-udp-socket" title="UDP Socket 提供无连接的数据报通信。以 NAT 打洞为例，两台内网主机各自向对方发包后，路由器会维持怎样的映射与过滤状态？ · 4 个问题">UDP Socket<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-reuse" title="家庭主机已经主动与 GitHub 建立了 TCP 连接，路由器也维持着 SNAT 状态。那为何 Webhook 不直接复用这条 TCP 连接？ · 6 个问题">TCP 连接复用<sup>&#42;</sup></a> · <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-ip-stack" title="网络层通过 IP 寻址与路由实现主机到主机的通信，传输层通过端口号等信息区分通信端点。那同一台主机上的进程间通信是否也需要经过 TCP/IP 协议栈？ · 10 个问题">TCP/IP 网络栈<sup>&#42;</sup></a> |
| 权限与安全 | <a href="https://vvangce.github.io/vvangce/#zh-note-acl" title="结合 ACL 配置 NAT 重载、限制设备的远程登录、限制其他部门对财务部门的访问，三处 ACL 分别匹配什么流量，又应用在哪里？ · 4 个问题">ACL<sup>&#42;</sup></a> · 组策略 · <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair" title="SSH 采用公钥认证时，两个阶段均可以抽象为两层检查。第一层是公钥检查，第二层是数字签名验证。主机密钥对和用户密钥对分别用在哪个阶段？ · 9 个问题">公钥与私钥<sup>&#42;</sup></a> |
| 局域网共享 | NAS 存储共享 · SMB 文件共享 · ICS 网络共享 |
| 云存储挂载 | AList · RaiDrive |
| 邮件与日历 | IMAP 邮件同步 · Webcal 日历订阅 |
| 内容分发 | PCDN · BitTorrent |

<a name="hardware"></a>

## 硬件通识

| 方&nbsp;向 | 技&nbsp;术 |
| --- | --- |
| 总线拓展 | Thunderbolt · 雷电隧道 · PCIe |
| 显示器扩展 | KVM · USB Hub（上行 / 下行） |
| 数据与供电 | 全功能 Type-C · USB PD |
| 显示与串流 | 音视频串流 · DisplayPort (DP) · HDMI · VGA |
| 有线网络 | 雷电组网 · RJ45 以太网口 |
| 系统安装 | Ventoy 启动盘 · 双系统 |

<details>
<summary>在 GitHub 阅读笔记</summary>

- **开发底座**　[Linux](./notes/linux.md#zh) · [VS Code](./notes/vs-code.md#zh) · [Git](./notes/git.md#zh)
- **构建与链接**　[GCC](./notes/gcc.md#zh)
- **运行与调试**　[CPython](./notes/cpython.md#zh) · [浏览器](./notes/browser.md#zh) · [GDB](./notes/gdb.md#zh) · [Python 调试](./notes/python-debugger.md#zh) · [浏览器调试器](./notes/browser-devtools.md#zh)
- **前端开发**　[JavaScript](./notes/javascript.md#zh) · [Bootstrap](./notes/bootstrap.md#zh) · [jQuery](./notes/jquery.md#zh) · [AJAX](./notes/ajax.md#zh) · [CSS](./notes/css.md#zh) · [Layui](./notes/layui.md#zh) · [Animate.css](./notes/animate-css.md#zh)
- **后端开发**　[Flask](./notes/flask.md#zh) · [Jinja2](./notes/jinja2.md#zh) · [会话管理](./notes/session.md#zh)
- **进程间通信**　[Unix Domain Socket](./notes/unix-domain-socket.md#zh) · [共享内存](./notes/shared-memory.md#zh) · [管道](./notes/pipes.md#zh) · [信号量](./notes/semaphores.md#zh)
- **Web 通信**　[HTTP](./notes/http.md#zh) · [WebSocket](./notes/websocket.md#zh) · [Webhook](./notes/webhook.md#zh) · [长短轮询](./notes/polling.md#zh) · [HTTP Keep-Alive](./notes/http-keep-alive.md#zh) · [HTTP 回调](./notes/http-callback.md#zh) · [URI Scheme](./notes/uri-scheme.md#zh) · [SSE](./notes/sse.md#zh)
- **数据库**　[MySQL](./notes/mysql.md#zh)
- **自动化**　[Ansible](./notes/ansible.md#zh) · [Selenium WebDriver](./notes/selenium.md#zh) · [ChromeDriver](./notes/chromedriver.md#zh)
- **远程接入与代理**　[SSH](./notes/ssh.md#zh) · [SSH 多路复用](./notes/ssh-multiplexing.md#zh) · [隧道](./notes/tunneling.md#zh) · [本地端口转发](./notes/local-forwarding.md#zh)
- **内网穿透**　[P2P](./notes/p2p.md#zh) · [公网中继](./notes/public-relay.md#zh) · [SSH 反向端口转发](./notes/reverse-forwarding.md#zh) · [NAT 打洞](./notes/nat-traversal.md#zh) · [ICE](./notes/ice.md#zh) · [STUN](./notes/stun.md#zh) · [TURN](./notes/turn.md#zh) · [虚拟组网](./notes/overlay-networking.md#zh)
- **二层交换**　[VLAN](./notes/vlan.md#zh) · [Trunk](./notes/trunk.md#zh)
- **三层路由**　[三层交换](./notes/layer-3-switching.md#zh) · [OSPF](./notes/ospf.md#zh) · [DHCP 中继](./notes/dhcp-relay.md#zh) · [静态路由](./notes/static-routing.md#zh) · [单臂路由](./notes/router-on-a-stick.md#zh) · [SVI](./notes/svi.md#zh) · [VLSM](./notes/vlsm.md#zh)
- **地址转换**　[SNAT](./notes/snat.md#zh) · [DNAT](./notes/dnat.md#zh) · [CGNAT](./notes/cgnat.md#zh) · [PAT](./notes/pat.md#zh) · [端口映射](./notes/port-mapping.md#zh)
- **网络编程**　[TCP Socket](./notes/tcp-socket.md#zh) · [UDP Socket](./notes/udp-socket.md#zh) · [TCP 连接复用](./notes/tcp-reuse.md#zh) · [TCP/IP 网络栈](./notes/tcp-ip-stack.md#zh)
- **权限与安全**　[ACL](./notes/acl.md#zh) · [公钥与私钥](./notes/key-pair.md#zh)

</details>

[← 返回主页](../README.md)　/　[EN](./README.en.md)
