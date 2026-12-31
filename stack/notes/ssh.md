<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　远程接入与代理　·　[EN](#en)

## SSH

以 Windows 客户端登录 Linux 服务器为例，阶段一由客户端验证服务器，阶段二由服务器验证客户端用户。身份认证完成后，SSH 又是怎样实现数据封装、多路复用和端口转发的？

<details>
<summary>问题目录 · 共 19 问</summary>

- [SSH 采用公钥登录时，为什么要有主机密钥对和用户密钥对？两个阶段分别由谁验证谁？](#zh-ssh-two-identities)
- [第一次 SSH 连接时如何确认主机公钥是否可信？再次连接时，为什么还要验证数字签名？](#zh-known-hosts)
- [known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？](#zh-key-locations)
- [SSH 用户密钥对由客户端本地生成和由 Azure 代为生成，区别在哪里？](#zh-cloud-keys)
- [客户端如何根据指定的私钥找到公钥，又如何根据服务器接受的公钥定位对应的私钥？](#zh-candidate-files)
- [阶段二中，先发送公钥进行预检查，再生成数字签名，究竟减少了哪些开销？](#zh-key-precheck)
- [服务器已经返回 PK_OK，为什么还要再次检查公钥并验证数字签名？](#zh-key-acceptance)
- [建立 SSH 连接时，命令中没有明确指定需要启动哪个应用程序，为什么通常会直接进入远程服务器的 Shell？](#zh-session-shell)
- [Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？](#zh-ssh-channels)
- [在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？](#zh-two-loopbacks)
- [配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？](#zh-forward-channels)
- [SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？](#zh-tunnel-payload)
- [GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？](#zh-git-ssh-service)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？](#zh-overlay-services)
- [如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？](#zh-management-access)
- [由 control 克隆出 node1、node2、node3 后，如何配置本地网络并区分各个受控节点？](#zh-control-hosts)
- [如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？](#zh-control-trust)
- [使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？](#zh-inventory-actions)

</details>

<a name="zh-ssh-two-identities"></a>

### 01　SSH 采用公钥登录时，为什么要有主机密钥对和用户密钥对？两个阶段分别由谁验证谁？

以 Windows 客户端通过 SSH 登录 Linux 服务器为例。建立到服务器 22 端口的 TCP 连接后，还需要解决两个问题。客户端连接的是不是目标服务器？服务器是否允许该用户登录？

阶段一，客户端验证服务器。服务器是身份证明方，客户端是身份验证方。客户端检查主机公钥是否可信，并验证数字签名，确认服务器是否真正持有对应的主机私钥。

阶段二，服务器验证客户端用户。此时证明方和验证方互换。采用公钥认证时，服务器检查用户公钥是否被授权，再验证客户端使用对应用户私钥生成的数字签名。

两个阶段均可以抽象为两层检查。第一层为公钥检查，用于初步判断对方提供的公钥是否可信或被授权。第二层为数字签名验证，用于确认对方是否真正持有对应的私钥。由于公钥可以公开和复制，仅凭公钥匹配无法完成身份认证。

阶段一的主机密钥对通常由服务器在安装 OpenSSH Server 或系统首次初始化时自动生成。采用公钥登录时，还需要额外配置阶段二的用户密钥对。如果不配置用户密钥对，且服务器允许密码认证，可以直接使用密码登录。

[PDF · 由 SSH 引发的思考 · 第 1、4–10 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=4)

> <sub>思考链　<strong>SSH 身份认证的两个阶段</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/known-hosts" title="SSH · 第一次 SSH 连接时如何确认主机公钥是否可信？再次连接时，为什么还要验证数字签名？">主机公钥检查与签名验证</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair/key-locations" title="公钥与私钥 · known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？">主机公钥与用户公钥</a></sub>

<a name="zh-known-hosts"></a>

### 02　第一次 SSH 连接时如何确认主机公钥是否可信？再次连接时，为什么还要验证数字签名？

第一次连接时，客户端在 known_hosts 中找不到对应的主机公钥，会提示用户确认主机指纹。以 Azure 为例，可以通过管理平台独立获取服务器的主机公钥指纹，与客户端收到的同一算法的指纹进行核对。

确认一致后，客户端将服务器地址与主机公钥的对应关系保存到 known_hosts 中。再次连接时，先将服务器发来的主机公钥与历史记录进行比较，再验证本次密钥交换的数字签名。由于公钥本身可以公开和复制，即使当前公钥与历史公钥完全一致，也无法仅凭这一点确认对方真正持有对应的主机私钥。

如果两次收到的主机公钥不一致，可能是系统重装、管理员更换密钥、公网 IP 地址重新分配，也可能有人冒充目标服务器。此时应当通过可信渠道重新核实主机公钥指纹，确认变更合法后再更新本地记录。

[PDF · 由 SSH 引发的思考 · 第 6–9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=7)

> <sub>思考链　<strong>主机公钥检查与签名验证</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair/key-locations" title="公钥与私钥 · known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？">主机公钥与用户公钥</a></sub>

<a name="zh-key-locations"></a>

### 03　known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？

阶段一，客户端通过 known_hosts 保存服务器地址和主机公钥的对应关系。阶段二，服务器通过相应用户账户下的 authorized_keys 保存被授权的用户公钥。

一个用户账户可以同时授权多把公钥，从而允许多个客户端使用各自独立的私钥登录同一个账户。例如，同一个服务器账户可以同时授权台式机、笔记本电脑及其他设备各自独立的用户公钥。通过删除其中某把公钥，可以撤销对应密钥的后续登录权限，无须修改其他用户密钥对。

《自动化运维》中，control 将自己的用户公钥分发给三个受控节点。每个节点把该公钥写入相应账户下的 authorized_keys，私钥仍然保存在 control 上。正式认证时还要通过数字签名验证私钥的持有情况。

[PDF · 由 SSH 引发的思考 · 第 2、5–7、10–11、17–18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

[PDF · 自动化运维 · 第 5–6 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

> <sub>思考链　<strong>主机公钥与用户公钥</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/candidate-files" title="SSH · 客户端如何根据指定的私钥找到公钥，又如何根据服务器接受的公钥定位对应的私钥？">公钥与私钥的双向定位</a></sub>

<a name="zh-cloud-keys"></a>

### 04　SSH 用户密钥对由客户端本地生成和由 Azure 代为生成，区别在哪里？

本地生成时，用户私钥保存在客户端，只需将用户公钥部署到目标服务器相应账户下。由 Azure 代为生成时，Azure 管理平台通过 HTTPS 将用户私钥文件交付给 Windows 客户端，同时将用户公钥部署到目标服务器。这种方式增加了私钥的暴露范围。

这里还要区分 Azure 管理平台和运行 SSH 服务的 Linux 服务器。服务器本身有用于阶段一的主机密钥对。以上两种生成与分发方式讨论的都是阶段二的用户密钥对，后续公钥认证过程相同。

[PDF · 由 SSH 引发的思考 · 第 1–2、10–11、19–23 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=19)

> <sub>思考链　<strong>用户密钥对的生成与分发</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/candidate-files" title="SSH · 客户端如何根据指定的私钥找到公钥，又如何根据服务器接受的公钥定位对应的私钥？">公钥与私钥的双向定位</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair/key-precheck" title="公钥与私钥 · 阶段二中，先发送公钥进行预检查，再生成数字签名，究竟减少了哪些开销？">公钥预检查的开销</a></sub>

<a name="zh-candidate-files"></a>

### 05　客户端如何根据指定的私钥找到公钥，又如何根据服务器接受的公钥定位对应的私钥？

客户端根据目标主机的 SSH 配置、默认身份文件及 SSH Agent 提供的身份确定候选密钥，并不会将 .ssh 目录下的所有文件都作为候选密钥。OpenSSH 的私钥文件通常没有扩展名，公钥文件通常带有 .pub 后缀，Azure 交付的私钥文件还可以是 .pem 文件。

客户端能够维护候选公钥与对应私钥文件之间的关联关系，在已建立关联的情况下可以实现双向定位。客户端既可以根据指定的私钥文件获取对应的公钥，也可以根据服务器接受的公钥定位对应的私钥文件，因此，无须提前将所有私钥加载到内存中。

笔记中的 Azure 登录示例通过 IdentityFile 指定私钥文件，并配合 IdentitiesOnly 限制候选身份，减少逐个遍历密钥所产生的无效认证请求。

[PDF · 由 SSH 引发的思考 · 第 1、5、11–13、19–22 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=12)

> <sub>思考链　<strong>公钥与私钥的双向定位</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-key-pair/key-precheck" title="公钥与私钥 · 阶段二中，先发送公钥进行预检查，再生成数字签名，究竟减少了哪些开销？">公钥预检查的开销</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/key-acceptance" title="SSH · 服务器已经返回 PK_OK，为什么还要再次检查公钥并验证数字签名？">PK_OK 与 SUCCESS</a></sub>

<a name="zh-key-precheck"></a>

### 06　阶段二中，先发送公钥进行预检查，再生成数字签名，究竟减少了哪些开销？

这里需要区分逻辑上的分层检查与网络上的公钥预检查。

逻辑上的分层检查，先检查公钥授权，再验证数字签名，能够避免服务器对未授权公钥执行无效验签。网络上的公钥预检查，额外进行一轮无签名请求，主要用于避免客户端生成无效签名。

仍以第 16 页的三套密钥为例。假设只有 C 被授权，按 A、B、C 逐个直接签名，客户端签名 3 次，认证请求往返 3 次。若逐个进行公钥预检查，只有 C 需要签名，但 3 次预检查加 1 次正式认证，反而要往返 4 次。

若通过 IdentityFile 提前指定 C，先预检查再签名需要 2 次往返，直接签名只需 1 次。四种方式中服务器均只验签 1 次，公钥授权检查次数依次为 3、4、2、1。以上为简化的流程示例，不包含其他 SSH 协议交互。

这种设计体现了两个通用的软件设计思想。在执行成本较高的操作之前，先通过成本较低的条件判断，排除不满足条件的情况。当能够提前确定目标对象时，通过显式配置缩小搜索范围，减少不必要的遍历、计算及网络通信。

[PDF · 由 SSH 引发的思考 · 第 12–18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=16)

> <sub>思考链　<strong>公钥预检查的开销</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/key-acceptance" title="SSH · 服务器已经返回 PK_OK，为什么还要再次检查公钥并验证数字签名？">PK_OK 与 SUCCESS</a></sub>

<a name="zh-key-acceptance"></a>

### 07　服务器已经返回 PK_OK，为什么还要再次检查公钥并验证数字签名？

PK_OK 表示公钥预检查通过，服务器接受这把公钥用于当前账户的认证。由于公钥可以公开和复制，仅凭客户端能够提供一把被授权的公钥，还无法完成身份认证。

客户端在本地使用对应的用户私钥，对本次会话标识和认证请求数据生成数字签名。正式认证请求中携带用户名、公钥、数字签名及相关参数，私钥仍然保存在客户端。

公钥预检查属于可选机制。即使省略公钥预检查，正式认证时的公钥授权检查仍然需要进行。服务器先检查用户公钥是否被授权，再使用对应的用户公钥验证数字签名。

时序图中的 PK_OK 和 SUCCESS 对应用户身份认证中的两个不同步骤。前者仅表示公钥预检查通过，后者才表示用户身份认证成功。

[PDF · 由 SSH 引发的思考 · 第 13–18、21–23 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=18)

<a name="zh-session-shell"></a>

### 08　建立 SSH 连接时，命令中没有明确指定需要启动哪个应用程序，为什么通常会直接进入远程服务器的 Shell？

这是因为 SSH 客户端具有默认的交互式登录行为。完成密钥交换、主机身份验证以及用户身份认证后，SSH 客户端向服务器申请创建一个 session 类型的逻辑通道，请求分配伪终端（PTY），并请求启动当前用户的默认 Shell。

在 Linux 系统中，用户的默认 Shell 通常记录在 /etc/passwd 文件中。第 26 页例子中的最后一个字段 /bin/bash 指定了该用户的默认 Shell。Azure SSH 服务器查询用户的默认 Shell，分配并关联 PTY，启动 Bash 进程，向 Windows 客户端返回命令提示符。

这里需要区分三个概念。SSH 连接是建立在 TCP 之上的安全加密连接，session 逻辑通道用于承载远程会话，Shell 进程才是远程服务器上实际负责解释和执行命令的程序。我们默认进入的 Shell 仅占用了其中一个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 25–27 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=26)

> <sub>思考链　<strong>Shell 与 session 通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/ssh-channels" title="SSH 多路复用 · Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？">SSH 的多路复用机制</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-ssh-channels"></a>

### 09　Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？

SSH 可以在一条已经建立的加密连接中同时创建多个相互独立的逻辑通道（Channel），这就是 SSH 的多路复用机制。

第 27 页的示意图中，一条连接到 22 端口的 TCP 连接承载一条 SSH 加密连接。其中 0 号通道用于 Shell，1 号通道用于 HTTP，2 号通道用于 MySQL。每个逻辑通道具有自己的通道编号、流量控制机制以及生命周期。

这也解释了前面封装图中 SSH 通道信息的作用。发送方在封装应用层数据时，会在 SSH 消息中携带相应的通道编号。接收方完成解密后，根据通道编号将数据分发至对应的逻辑通道。

再看第 27 页的时序图。依次发出的是 Shell 命令、HTTP 请求和 MySQL 请求，返回时却是 1 号通道的 HTTP 响应在前，0 号通道的 Shell 执行结果在后，最后才是 2 号通道的 MySQL 响应。

[PDF · 由 SSH 引发的思考 · 第 26–27、32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>思考链　<strong>SSH 的多路复用机制</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-two-loopbacks"></a>

### 10　在 Azure 服务器上登录 Codex，浏览器却运行在 Windows 上。回调地址中的 localhost 指的是哪台主机？

以之前在 Azure 服务器上登录 Codex 为例。执行 codex login 时，Codex 会启动一个临时 HTTP 服务，默认监听 Azure 服务器自身的 localhost:1455，用于接收浏览器完成身份认证后的回调请求。

然而，我们使用的浏览器运行在 Windows 本地计算机上。浏览器完成身份认证后，认证服务器会要求浏览器访问类似 `http://localhost:1455/auth/callback`?code=… 的回调地址。

由于浏览器运行在 Windows 上，此处的 localhost 指向 Windows 自身。Windows 本地的 1455 端口无人监听，浏览器连接失败。与此同时，Azure 上的 Codex 仍在等待回调请求。

此时，Codex 和浏览器分别运行在两台不同的计算机上，二者的 localhost 指向不同的主机。配置 SSH 本地端口转发后，由 Windows SSH 客户端监听本地 1455 端口，接收浏览器发起的连接。再由 Azure SSH 服务器访问本机的 127.0.0.1:1455，将回调请求交给 Codex。

[PDF · 由 SSH 引发的思考 · 第 28–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>思考链　<strong>localhost 指哪台主机</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-local-forwarding/forward-channels" title="本地端口转发 · 配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？">何时创建转发通道</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-forward-channels"></a>

### 11　配置本地端口转发时，两个 1455 会不会冲突？此时 SSH 转发通道已经建立了吗？

在 Windows 上配置 SSH 本地端口转发，例子中的转发规则为 -L 1455:127.0.0.1:1455。

第一个 1455 是 Windows SSH 客户端监听的端口。127.0.0.1 是从 Azure 服务器视角访问的目标地址，第二个 1455 是 Azure 上 Codex 监听的端口。两台计算机上分别有一个进程监听 1455 端口，二者处于不同的主机中，因此不存在端口冲突。

再看第 29 页的时序图。此时 SSH 加密连接已经建立，Shell 会话通道也已建立，但仅完成了端口转发规则的配置，尚未创建承载回调数据的转发逻辑通道。

浏览器发起回调请求，Windows SSH 客户端接收新的 TCP 连接，这时才申请创建 direct-tcpip 逻辑通道，由 Azure SSH 服务器连接目标服务。每当被转发的监听端口接受一条新的 TCP 连接时，SSH 都会为其申请一个新的转发逻辑通道。因此，一条端口转发规则可以对应多个逻辑通道。

[PDF · 由 SSH 引发的思考 · 第 29–30 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>思考链　<strong>何时创建转发通道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/three-legs" title="TCP Socket · 浏览器只发起了一次 HTTP 回调，为何 SSH 本地端口转发过程中涉及三条 TCP 连接？">三条 TCP 连接</a></sub>

<a name="zh-tunnel-payload"></a>

### 12　SSH 端口转发与三层 VPN 在数据封装上有什么区别？原 TCP 首部和 IP 首部是否保留？

隧道技术的核心思想是将一种协议的数据封装到另一种协议内部进行传输，待数据到达隧道另一端后，再进行解封装，恢复原始数据。

三层 VPN 通常通过虚拟网卡获取操作系统已经封装完成的 IP 数据包，将整个 IP 数据包作为载荷进行再次封装。从第 24 页的图中可以看到，外层 IP 数据包中还保留着内层 IP 数据包。

SSH 隧道采用了相似的思想。只不过 SSH 端口转发所封装的是应用层数据，而上述 VPN 所封装的是完整的 IP 数据包。

这是因为 SSH 本身属于应用层协议，其进程通过操作系统提供的 TCP Socket 接口获取数据。当其他应用程序向 SSH 进程发送数据时，操作系统的网络协议栈已经完成了 IP 层和 TCP 层的解封装。因此，SSH 进程实际读取到的仅为应用层数据，原有的 TCP 首部和 IP 首部不会被保留。

随后，SSH 对这些应用层数据进行重新封装和加密，并通过自身建立的 TCP 连接进行传输，由操作系统重新添加相应的 TCP 首部和 IP 首部。

[PDF · 由 SSH 引发的思考 · 第 24–25、30–31 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>思考链　<strong>SSH 与 VPN 的数据封装</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tunneling/tunnel-scope" title="隧道 · SSH 端口转发过程中，哪些端口需要监听，哪些端口需要向公网开放？加密的是哪一段？">监听端口与公网开放端口</a></sub>

---

#### 延伸阅读

<a name="zh-git-ssh-service"></a>

### 13　GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？

建立 SSH 反向隧道，除了内网主机能够主动连接远程 SSH 服务器，还要求远程 SSH 服务器允许相应的端口转发操作。

GitHub 允许用户通过 SSH 进行 Git 仓库操作，但并未向普通用户提供通用的 SSH 反向端口转发服务。仅仅能够通过 SSH 推送代码，还无法让 GitHub 在指定端口上监听并转发请求。

既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？由此引入一个双方均可主动访问的第三方公网节点，负责接收连接并转发数据。第 48–49 页以 Azure 服务器作为中继节点。

[PDF · 由 SSH 引发的思考 · 第 47–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>思考链　<strong>SSH 反向隧道的局限性</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-webhook"></a>

### 14　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-overlay-services"></a>

### 15　家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？

前面介绍的各种技术主要解决两台主机或某项具体服务之间的通信问题。如果用户拥有多台分布在不同网络环境中的设备，希望它们之间能够像处于同一局域网中一样相互访问，那么逐一配置端口映射或建立隧道就显得较为繁琐。

虚拟组网是在已有物理网络之上构建一个逻辑网络，给不同网络环境中的主机分配虚拟 IP 地址。

按第 55 页的例子，家庭电脑的虚拟 IP 为 100.64.0.1，实验室电脑为 100.64.0.2，Azure 服务器为 100.64.0.3。

加入同一个虚拟网络后，访问家庭电脑的 Flask 服务使用 100.64.0.1:5000，远程登录实验室 Linux 主机使用 100.64.0.2:22，访问 Azure 上的 MySQL 服务使用 100.64.0.3:3306。

[PDF · 由 SSH 引发的思考 · 第 55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>思考链　<strong>虚拟组网与虚拟 IP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking/overlay-routes" title="虚拟组网 · 加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？">虚拟组网的底层通信方式</a></sub>

<a name="zh-management-access"></a>

### 16　如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？

《企业内网搭建计划书》中由 IT 部门远程运维 R8。《企业网络搭建》中以 R0 为例，要求启用 SSH 远程访问并禁用 Telnet，通过配置 ACL 允许 IT 部门的主机访问 R0 的远程管理接口。

在 R0 上配置域名和主机名，生成 RSA 密钥，创建本地管理用户，启用 SSH 版本 2。在远程连接线路中仅允许 SSH 连接，并将只允许 192.168.0.0/25 通过的 ACL 应用到 VTY 线路上。

第 10 页写道，「IT 部门某主机通过 SSH 远程登录，而 Telnet 的访问被拒绝」。看同页的命令行，退出 SSH 后，再用 Telnet 访问 192.168.10.2，先显示 Open，随后显示「Connection to 192.168.10.2 closed by foreign host」。

《网络搭建实验 2》中的要求是允许管理部门通过 Telnet 管理内网设备。为管理流量划分 VLAN 99，在核心交换机上配置 VLAN 99 的 SVI 接口，地址为 192.168.99.100。ACL 仅允许管理部门的 192.168.3.0/24 网段访问。

第 11 页的截图中，PC3 可以 ping 通 192.168.99.100，但使用 Telnet 访问时显示「Connection refused by remote host」。PC5 则可以正常登录核心交换机。

[PDF · 企业内网搭建计划书 · 第 3、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · 企业网络搭建 · 第 5、9–10、18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · 网络搭建实验 2 · 第 4、11 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="zh-control-hosts"></a>

### 17　由 control 克隆出 node1、node2、node3 后，如何配置本地网络并区分各个受控节点？

实训先安装 CentOS，再由 control 克隆出三台主机作为受控节点。四台主机的地址依次为 172.20.10.10、172.20.10.11、172.20.10.12 和 172.20.10.13，子网掩码均为 /24，网关为 VMnet8 虚拟网卡的 IP 地址 172.20.10.2。

使用 hostnamectl 配置各自的主机名，修改 /etc/hosts 文件，添加主机名和 IP 的绑定关系。使用 ip addr 验证各主机的 IP 配置信息，再测试内网连通性及 SSH 免密登录。

在 Ansible 的清单文件 inventory 中，设置 node1 为 test 组，node2、node3 为 prod 组。第 7 页清单截图中，[webservers:children] 下面还列出了 prod。使用 Ansible 的 ping 模块测试 control 节点和所有受控节点的连通性，三个节点分别返回了 pong。

[PDF · 自动化运维 · 第 4–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=4)

> <sub>思考链　<strong>配置受控节点与清单</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/control-trust" title="SSH · 如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？">配置 SSH 免密登录</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/inventory-actions" title="Ansible · 使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？">使用 Ansible 临时命令</a></sub>

<a name="zh-control-trust"></a>

### 18　如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？

首先在 control 节点上通过 ssh-keygen 生成 SSH 密钥对，然后将对应的公钥复制给所有受控节点。/root/.ssh/ 下的 id_rsa 为私钥，id_rsa.pub 为公钥。通过 ssh-copy-id 将公钥复制到各受控节点，对应的 /root/.ssh/authorized_keys 中存放的就是 id_rsa.pub 的内容。

最后在 control 上依次尝试免密登录三个受控节点的 root 用户，再使用 Ansible 的 ping 模块测试 control 和所有受控节点之间的连通性。

《由 SSH 引发的思考》进一步区分了主机认证和用户认证。客户端用 known_hosts 记录主机公钥。用户认证时，客户端在本地用用户私钥生成数字签名，服务器检查公钥授权并验证签名。

[PDF · 自动化运维 · 第 5–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · 由 SSH 引发的思考 · 第 8–11、13–17、20–23 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>思考链　<strong>配置 SSH 免密登录</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/inventory-actions" title="Ansible · 使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？">使用 Ansible 临时命令</a></sub>

<a name="zh-inventory-actions"></a>

### 19　使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？

在工作目录下配置 ansible.cfg，指定清单文件 inventory。清单中既可以指定单台主机，也可以通过 test、prod 区分主机组。远程登录用户及执行任务时需要切换到的用户分别在配置文件中设置。

在清单中设置 node1 为 test 组，node2、node3 为 prod 组。先使用 ansible all -m ping 测试 control 节点和所有受控节点的连通性。下面利用临时命令来进行两个实验。

第一个实验，使用 ansible-doc 帮助文档查找 copy 模块使用方式，从 control 节点复制 hosts 文件到 node1 的家目录下。

第二个实验，参考 ansible-doc，使用 user 模块为 node2 创建用户 user0，UID 为 1200，登录环境为 /sbin/nologin。再使用 shell 模块查看 node2 主机上 /etc/passwd 的最后一项。

两个临时命令分别指定 node1、node2，通过 -m 指定模块，通过 -a 参数列表传递参数。

[PDF · 自动化运维 · 第 6–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=7)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Remote access　·　[简中](#zh)

## SSH

When Windows connects to Linux, the client verifies the server first. The server then verifies the user. How does SSH encapsulate data, share the connection between channels and forward ports after login?

<details>
<summary>Contents · 19 questions</summary>

- [Why are there two key pairs in an SSH public-key login, and who verifies whom in each phase?](#en-ssh-two-identities)
- [How do you check the host key on the first SSH connection, and why verify a fresh signature on each later login?](#en-known-hosts)
- [Why do known_hosts and authorized_keys live on opposite sides of the connection?](#en-key-locations)
- [What changes when Azure generates the SSH user key pair instead of the client?](#en-cloud-keys)
- [How does the SSH client find a public key from a private key file, then locate the private key for an accepted public key?](#en-candidate-files)
- [When SSH has three candidate keys, what does checking each public key in advance actually save?](#en-key-precheck)
- [SSH has replied with PK_OK. Why is the user still not signed in?](#en-key-acceptance)
- [Once SSH authentication completes, who starts the Linux shell and returns the prompt?](#en-session-shell)
- [Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?](#en-ssh-channels)
- [Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?](#en-two-loopbacks)
- [Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?](#en-forward-channels)
- [Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?](#en-tunnel-payload)
- [If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?](#en-git-ssh-service)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?](#en-overlay-services)
- [If a management PC can reach a router, why check both the login protocol and its source?](#en-management-access)
- [After cloning a CentOS machine three times, how does Ansible distinguish the nodes?](#en-control-hosts)
- [How does root on control log in to the root account on each of the three nodes without a password?](#en-control-trust)
- [All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?](#en-inventory-actions)

</details>

<a name="en-ssh-two-identities"></a>

### 01　Why are there two key pairs in an SSH public-key login, and who verifies whom in each phase?

When a Windows client opens a TCP connection to port 22 on a Linux server, two questions remain. Is this the intended server? Will the server allow this user to log in?

In the first phase, the client verifies the server. It checks whether it trusts the host public key, then verifies the server’s signature on the key exchange. The signature shows that the server holds the matching host private key.

In the second phase, the roles reverse. The server now verifies the user. With public-key authentication, it checks that the account authorizes the user’s public key, then verifies the signature generated with the user’s private key.

Page 1 describes the same two checks in each phase, a public-key check and a signature verification. Using a password in the second phase still leaves host authentication in the first. The server usually generates its host keys when OpenSSH Server is installed or the system is initialized. User keys are an additional setup step for public-key login.

[PDF · Reflections on SSH · pp. 1, 4–10 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=4)

> <sub>Reading path　<strong>Two phases of SSH login</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/known-hosts" title="SSH · How do you check the host key on the first SSH connection, and why verify a fresh signature on each later login?">Host key and signature</a> → <a href="https://vvangce.github.io/vvangce/#en-note-key-pair/key-locations" title="Public and private keys · Why do known_hosts and authorized_keys live on opposite sides of the connection?">Host keys and user keys</a></sub>

<a name="en-known-hosts"></a>

### 02　How do you check the host key on the first SSH connection, and why verify a fresh signature on each later login?

On first contact, known_hosts contains no key for this machine. The example checks the fingerprint through an independent channel, the Azure management console. Once trusted, the client records the host name or address together with its public key.

On a later connection the server still presents its host key. The client compares it with the saved record and verifies a fresh signature. The record establishes trust in the key. The signature shows that the peer holds the corresponding private key.

Page 8 lists several reasons for a change, including a reinstall, administrative key rotation, reassignment of a public address or an impostor. The warning alone cannot distinguish them. Confirm the change through a trusted channel.

[PDF · Reflections on SSH · pp. 6–9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=7)

> <sub>Reading path　<strong>Host key and signature</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-key-pair/key-locations" title="Public and private keys · Why do known_hosts and authorized_keys live on opposite sides of the connection?">Host keys and user keys</a></sub>

<a name="en-key-locations"></a>

### 03　Why do known_hosts and authorized_keys live on opposite sides of the connection?

The client’s known_hosts records trusted hosts. On the server, an account’s authorized_keys lists the user keys permitted to log in. In the Ansible exercise the control host distributes its public key to three nodes, each of which keeps an authorization record. The user private key stays on the control host.

One account can authorize separate keys for a desktop and a laptop. Removing one public key revokes future logins with that key and leaves the other keys in place. Because a public key can be copied, a signature still has to establish possession of the corresponding private key.

[PDF · Reflections on SSH · pp. 2, 5–7, 10–11, 17–18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

[PDF · IT automation · pp. 5–6 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

> <sub>Reading path　<strong>Host keys and user keys</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/candidate-files" title="SSH · How does the SSH client find a public key from a private key file, then locate the private key for an accepted public key?">Matching public and private keys</a></sub>

<a name="en-cloud-keys"></a>

### 04　What changes when Azure generates the SSH user key pair instead of the client?

With local generation, the user private key starts and stays on the client. Only its public half is installed for the account. In the Azure example, the management platform creates the pair, delivers the private-key file to Windows over HTTPS and installs the user public key during initialization.

The notes distinguish the management platform from the Linux machine running SSH. That machine generates its own host keys independently. Both user-key workflows lead to the same authentication steps, but generation and delivery expose the user private key to different environments.

[PDF · Reflections on SSH · pp. 1–2, 10–11, 19–23 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=19)

> <sub>Reading path　<strong>Generating a key pair</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/candidate-files" title="SSH · How does the SSH client find a public key from a private key file, then locate the private key for an accepted public key?">Matching public and private keys</a> → <a href="https://vvangce.github.io/vvangce/#en-note-key-pair/key-precheck" title="Public and private keys · When SSH has three candidate keys, what does checking each public key in advance actually save?">Cost of a pre-check</a></sub>

<a name="en-candidate-files"></a>

### 05　How does the SSH client find a public key from a private key file, then locate the private key for an accepted public key?

Page 12 shows private keys, public keys, configuration and known_hosts in one directory. The client builds a candidate list from the host configuration, default identity files and identities available through the SSH agent. The directory’s file count does not tell you how many identities will be tried.

In the example, IdentityFile names an identity file and IdentitiesOnly limits selection to configured identities. A private key might have no extension or arrive as a .pem file. A public key often has a .pub extension. File contents and configuration determine the role.

Page 1 describes the lookup in both directions. A configured private-key file identifies the public key to offer. Once the server accepts a public key, the client can find its corresponding private key for signing. This also means the client need not load every private key into memory in advance. Page 21 illustrates both steps in an Azure login.

[PDF · Reflections on SSH · pp. 1, 5, 11–13, 19–22 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=12)

> <sub>Reading path　<strong>Matching public and private keys</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-key-pair/key-precheck" title="Public and private keys · When SSH has three candidate keys, what does checking each public key in advance actually save?">Cost of a pre-check</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/key-acceptance" title="SSH · SSH has replied with PK_OK. Why is the user still not signed in?">PK_OK and SUCCESS</a></sub>

<a name="en-key-precheck"></a>

### 06　When SSH has three candidate keys, what does checking each public key in advance actually save?

The notes distinguish two checks. The server can reject an unauthorized public key before spending time verifying the signature. A separate, unsigned pre-check can also save the client the cost of signing a request for a key the server will reject.

Page 16 assumes the client tries A, B and C in order and only C is authorized. Signing each request takes three client signatures and three round trips. Checking each key first avoids signing with A and B, but three checks followed by one signed request take four round trips.

If the client already knows to use C, checking it first takes two round trips and a directly signed request takes one. The table counts one server-side signature verification in all four cases, with 3, 4, 2 and 1 authorization checks respectively.

The table counts authentication requests only. The pre-check is optional. Authorization is still checked on the signed request. The notes distinguish two ideas below the table. A cheap check can avoid unnecessary signatures. If the correct key is known, naming it in IdentityFile also avoids trying the other candidates.

[PDF · Reflections on SSH · pp. 12–18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=16)

> <sub>Reading path　<strong>Cost of a pre-check</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/key-acceptance" title="SSH · SSH has replied with PK_OK. Why is the user still not signed in?">PK_OK and SUCCESS</a></sub>

<a name="en-key-acceptance"></a>

### 07　SSH has replied with PK_OK. Why is the user still not signed in?

The diagram on page 18 puts the public-key pre-check in an optional block. PK_OK says that the server will accept the key as a candidate for this account. A public key can be copied, so that response alone cannot prove possession of the private key.

The client signs the session identifier and authentication request data locally. Its signed request includes the user name, public key, signature and associated parameters. The private key stays on the client. Even when the pre-check is omitted, the server still checks the public key’s authorization on the signed request, then verifies the signature.

Page 22 lists PK_OK and SUCCESS separately. The first confirms the pre-check. The second means all required user authentication steps have completed.

[PDF · Reflections on SSH · pp. 13–18, 21–23 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=18)

<a name="en-session-shell"></a>

### 08　Once SSH authentication completes, who starts the Linux shell and returns the prompt?

The SSH client in the example opens an interactive session by default after the key exchange, host authentication and user authentication. On page 26 the client opens a session channel, requests a pseudo-terminal (PTY) and asks for the default shell. The server associates the terminal with a process and sends back the prompt.

The last field in the example /etc/passwd record is /bin/bash. That Bash process on the Linux host interprets the commands. Input and output use the session channel, leaving other channels available for forwarding.

[PDF · Reflections on SSH · pp. 25–27 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=26)

> <sub>Reading path　<strong>The shell session channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/ssh-channels" title="SSH multiplexing · Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?">SSH multiplexing</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-ssh-channels"></a>

### 09　Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?

Page 27 draws a TCP connection to port 22, an encrypted SSH connection above it and separate logical channels inside. In this diagram, channel 0 carries the shell, 1 carries HTTP and 2 carries MySQL.

The sender includes a channel number. The receiver decrypts the message and dispatches its bytes by that number. The diagram sends a shell command, an HTTP request and a MySQL request in that order. The HTTP reply comes back first, followed by the shell output and then the MySQL reply. Each is dispatched to its own channel. Each channel has its own flow control and lifetime. The numbers belong to this example.

[PDF · Reflections on SSH · pp. 26–27, 32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>Reading path　<strong>SSH multiplexing</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-two-loopbacks"></a>

### 10　Codex runs on Azure and the browser runs on Windows. Which machine does localhost refer to in the redirect?

The example starts with codex login on the Azure server. Codex starts a temporary HTTP service on the server’s own localhost:1455 to receive the browser callback.

The browser is running on Windows. After authentication it is redirected to an address such as `http://localhost:1455/auth/callback`?code=… . Here localhost means Windows itself. Nothing is listening on port 1455 there, so the browser fails to connect while Codex on Azure keeps waiting for the callback.

The two programs have different hosts in mind when they use localhost. With local port forwarding, the SSH client listens on port 1455 on Windows, and the SSH server on Azure connects to 127.0.0.1:1455 on its own machine to deliver the browser callback to Codex.

[PDF · Reflections on SSH · pp. 28–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=28)

> <sub>Reading path　<strong>What localhost refers to</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-local-forwarding/forward-channels" title="Local port forwarding · Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?">Opening a channel</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-forward-channels"></a>

### 11　Windows and Azure both use port 1455. Is there a conflict, and when does SSH open the forwarding channel?

In the example, -L 1455:127.0.0.1:1455 specifies a listener on Windows and a destination reached from Azure. The SSH client listens on port 1455 on Windows and Codex listens on 1455 on Azure. The listeners are on different hosts, so the port numbers do not conflict. By the end of page 29 the SSH connection, shell session and forwarding rule are already in place.

Page 30 shows when the forwarding channel appears. The browser connects to 1455 on Windows, the SSH client requests a direct-tcpip channel, and the SSH server on Azure connects to Codex. One listening port can accept many TCP connections, each with its own forwarding channel.

[PDF · Reflections on SSH · pp. 29–30 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=30)

> <sub>Reading path　<strong>Opening a channel</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/three-legs" title="TCP Socket · Why does one forwarded HTTP callback involve three TCP connections?">Three TCP connections</a></sub>

<a name="en-tunnel-payload"></a>

### 12　Where do the original IP and TCP headers go during SSH forwarding, and how does this differ from a layer 3 VPN?

A layer 3 VPN usually receives a complete IP packet through a virtual network interface. In the diagram on page 24, the outer IP packet still contains the inner IP packet, including the TCP segment and its application data.

SSH port forwarding uses a TCP socket. The operating system has already removed the IP and TCP headers when the SSH process reads the application data. In the HTTP example below the VPN diagram, SSH encapsulates and encrypts that data and sends it over its own TCP connection. The operating system adds new TCP and IP headers.

[PDF · Reflections on SSH · pp. 24–25, 30–31 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=25)

> <sub>Reading path　<strong>Tunnel payloads</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tunneling/tunnel-scope" title="Tunneling · Which part of a forwarded HTTP callback does SSH protect, and which ports still need listeners?">Listening and public access</a></sub>

---

#### Further reading

<a name="en-git-ssh-service"></a>

### 13　If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?

The example on page 47 assumes the home computer can log in to the remote SSH server and has permission to forward ports. Page 48 explains the limitation. GitHub supports Git operations over SSH, but it does not provide general SSH reverse port forwarding to ordinary users.

Could both sides initiate a connection instead? The example introduces an Azure server with a public IP address. The home computer connects to it over SSH, and GitHub sends the Webhook request to the public address on that server.

[PDF · Reflections on SSH · pp. 47–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=48)

> <sub>Reading path　<strong>GitHub forwarding limits</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-webhook"></a>

### 14　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-overlay-services"></a>

### 15　Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?

The previous examples deal with two hosts or an individual service. With several devices on different physical networks, setting up mappings or tunnels one by one becomes cumbersome. The example on page 55 builds a logical network on top of those networks and assigns virtual IP addresses to the three hosts.

The home Flask service uses 100.64.0.1:5000, the lab Linux login uses 100.64.0.2:22 and MySQL in Azure uses 100.64.0.3:3306.

[PDF · Reflections on SSH · pp. 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>Reading path　<strong>Virtual addresses</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-overlay-networking/overlay-routes" title="Overlay networking · Do two hosts on a virtual network communicate directly over P2P or through a public relay?">Direct or relayed</a></sub>

<a name="en-management-access"></a>

### 16　If a management PC can reach a router, why check both the login protocol and its source?

The plan names R8 as the IT team’s target. The enterprise simulation demonstrates R0, with an RSA host key, a local account, SSH version 2 and an IT source restriction of 192.168.0.0/25. Page 10 compares two attempts from the same IT machine. The report describes SSH as successful and Telnet as refused. The terminal shows the user exiting SSH and trying Telnet on 192.168.10.2. It displays “Open” and then “Connection to 192.168.10.2 closed by foreign host”.

The other lab puts the device management address 192.168.99.100 in VLAN 99 and allows Telnet from the management department subnet 192.168.3.0/24. On page 11, PC3 can ping 192.168.99.100, but its Telnet attempt returns “Connection refused by remote host”. PC5 logs in to the core switch.

[PDF · Enterprise network plan · pp. 3, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · Building an enterprise network · pp. 5, 9–10, 18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · Networking lab 2 · pp. 4, 11 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

<a name="en-control-hosts"></a>

### 17　After cloning a CentOS machine three times, how does Ansible distinguish the nodes?

The lab clones the CentOS host control to make node1, node2 and node3. The four machines use 172.20.10.10, 172.20.10.11, 172.20.10.12 and 172.20.10.13 on a /24. Their gateway is the VMnet8 adapter at 172.20.10.2.

Each machine gets a host name using hostnamectl. The lab records the names and IP addresses in /etc/hosts, uses ip addr to check each address, then tests connectivity and passwordless SSH login.

In the Ansible inventory, node1 belongs to test and node2 and node3 belong to prod. In the screenshot on page 7, prod is also listed under [webservers:children]. The Ansible ping test returns pong from each of the three managed nodes.

[PDF · IT automation · pp. 4–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=4)

> <sub>Reading path　<strong>Nodes and inventory</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/control-trust" title="SSH · How does root on control log in to the root account on each of the three nodes without a password?">Passwordless SSH login</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/inventory-actions" title="Ansible · All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?">Ansible ad hoc commands</a></sub>

<a name="en-control-trust"></a>

### 18　How does root on control log in to the root account on each of the three nodes without a password?

The lab signs in from the root account on control to root on three nodes. Under /root/.ssh/ on control, id_rsa is the private key and id_rsa.pub is the public key. After ssh-copy-id, each node has the public key in its own /root/.ssh/authorized_keys.

Page 6 checks SSH login from control to each node in turn. Page 7 then uses the Ansible ping module to test all the managed nodes in the inventory.

Separate diagrams in the SSH notes explain public-key authentication. The client signs with its private key and the server verifies the signature using a key authorized for the account. The client uses known_hosts to recognize the remote host.

[PDF · IT automation · pp. 5–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · Reflections on SSH · pp. 8–11, 13–17, 20–23 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>Reading path　<strong>Passwordless SSH login</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/inventory-actions" title="Ansible · All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?">Ansible ad hoc commands</a></sub>

<a name="en-inventory-actions"></a>

### 19　All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?

The working directory contains ansible.cfg pointing to the lab inventory. Targets can be individual hosts or groups such as test and prod. The connection identity and the account used to perform a task are separate choices controlled by the remote user and become settings.

First the lab runs the ping module against all the managed nodes. It then uses copy to put the hosts file from control in the user’s home directory on node1. A separate command runs user on node2 to create user0 with UID 1200 and login shell /sbin/nologin. The lab then checks the final entry of /etc/passwd on node2. Both experiments start with the relevant ansible-doc entry.

Each ad hoc command specifies the target, the module with -m and its arguments with -a.

[PDF · IT automation · pp. 6–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=7)
