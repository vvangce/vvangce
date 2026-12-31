<a name="zh"></a>

← [网络通信](../README.md#infrastructure)　/　权限与安全　·　[EN](#en)

## 公钥与私钥

SSH 采用公钥认证时，两个阶段均可以抽象为两层检查。第一层是公钥检查，第二层是数字签名验证。主机密钥对和用户密钥对分别用在哪个阶段？

<details>
<summary>问题目录 · 共 9 问</summary>

- [SSH 采用公钥登录时，为什么要有主机密钥对和用户密钥对？两个阶段分别由谁验证谁？](#zh-ssh-two-identities)
- [第一次 SSH 连接时如何确认主机公钥是否可信？再次连接时，为什么还要验证数字签名？](#zh-known-hosts)
- [known_hosts 和 authorized_keys 保存的都是公钥，二者有什么区别？](#zh-key-locations)
- [SSH 用户密钥对由客户端本地生成和由 Azure 代为生成，区别在哪里？](#zh-cloud-keys)
- [客户端如何根据指定的私钥找到公钥，又如何根据服务器接受的公钥定位对应的私钥？](#zh-candidate-files)
- [阶段二中，先发送公钥进行预检查，再生成数字签名，究竟减少了哪些开销？](#zh-key-precheck)
- [服务器已经返回 PK_OK，为什么还要再次检查公钥并验证数字签名？](#zh-key-acceptance)
- [如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？](#zh-control-trust)
- [如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？](#zh-management-access)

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

---

#### 延伸阅读

<a name="zh-control-trust"></a>

### 08　如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？

首先在 control 节点上通过 ssh-keygen 生成 SSH 密钥对，然后将对应的公钥复制给所有受控节点。/root/.ssh/ 下的 id_rsa 为私钥，id_rsa.pub 为公钥。通过 ssh-copy-id 将公钥复制到各受控节点，对应的 /root/.ssh/authorized_keys 中存放的就是 id_rsa.pub 的内容。

最后在 control 上依次尝试免密登录三个受控节点的 root 用户，再使用 Ansible 的 ping 模块测试 control 和所有受控节点之间的连通性。

《由 SSH 引发的思考》进一步区分了主机认证和用户认证。客户端用 known_hosts 记录主机公钥。用户认证时，客户端在本地用用户私钥生成数字签名，服务器检查公钥授权并验证签名。

[PDF · 自动化运维 · 第 5–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · 由 SSH 引发的思考 · 第 8–11、13–17、20–23 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>思考链　<strong>配置 SSH 免密登录</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/inventory-actions" title="Ansible · 使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？">使用 Ansible 临时命令</a></sub>

<a name="zh-management-access"></a>

### 09　如何限制只有指定部门的主机可以远程登录设备？能 ping 通设备就一定能登录吗？

《企业内网搭建计划书》中由 IT 部门远程运维 R8。《企业网络搭建》中以 R0 为例，要求启用 SSH 远程访问并禁用 Telnet，通过配置 ACL 允许 IT 部门的主机访问 R0 的远程管理接口。

在 R0 上配置域名和主机名，生成 RSA 密钥，创建本地管理用户，启用 SSH 版本 2。在远程连接线路中仅允许 SSH 连接，并将只允许 192.168.0.0/25 通过的 ACL 应用到 VTY 线路上。

第 10 页写道，「IT 部门某主机通过 SSH 远程登录，而 Telnet 的访问被拒绝」。看同页的命令行，退出 SSH 后，再用 Telnet 访问 192.168.10.2，先显示 Open，随后显示「Connection to 192.168.10.2 closed by foreign host」。

《网络搭建实验 2》中的要求是允许管理部门通过 Telnet 管理内网设备。为管理流量划分 VLAN 99，在核心交换机上配置 VLAN 99 的 SVI 接口，地址为 192.168.99.100。ACL 仅允许管理部门的 192.168.3.0/24 网段访问。

第 11 页的截图中，PC3 可以 ping 通 192.168.99.100，但使用 Telnet 访问时显示「Connection refused by remote host」。PC5 则可以正常登录核心交换机。

[PDF · 企业内网搭建计划书 · 第 3、7–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · 企业网络搭建 · 第 5、9–10、18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · 网络搭建实验 2 · 第 4、11 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)

---

<a name="en"></a>

← [Networking](../README.en.md#infrastructure)　/　Permissions & security　·　[简中](#zh)

## Public and private keys

SSH public-key login has two phases. Each involves checking a public key and verifying a signature. Where do the host key pair and the user key pair come in?

<details>
<summary>Contents · 9 questions</summary>

- [Why are there two key pairs in an SSH public-key login, and who verifies whom in each phase?](#en-ssh-two-identities)
- [How do you check the host key on the first SSH connection, and why verify a fresh signature on each later login?](#en-known-hosts)
- [Why do known_hosts and authorized_keys live on opposite sides of the connection?](#en-key-locations)
- [What changes when Azure generates the SSH user key pair instead of the client?](#en-cloud-keys)
- [How does the SSH client find a public key from a private key file, then locate the private key for an accepted public key?](#en-candidate-files)
- [When SSH has three candidate keys, what does checking each public key in advance actually save?](#en-key-precheck)
- [SSH has replied with PK_OK. Why is the user still not signed in?](#en-key-acceptance)
- [How does root on control log in to the root account on each of the three nodes without a password?](#en-control-trust)
- [If a management PC can reach a router, why check both the login protocol and its source?](#en-management-access)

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

---

#### Further reading

<a name="en-control-trust"></a>

### 08　How does root on control log in to the root account on each of the three nodes without a password?

The lab signs in from the root account on control to root on three nodes. Under /root/.ssh/ on control, id_rsa is the private key and id_rsa.pub is the public key. After ssh-copy-id, each node has the public key in its own /root/.ssh/authorized_keys.

Page 6 checks SSH login from control to each node in turn. Page 7 then uses the Ansible ping module to test all the managed nodes in the inventory.

Separate diagrams in the SSH notes explain public-key authentication. The client signs with its private key and the server verifies the signature using a key authorized for the account. The client uses known_hosts to recognize the remote host.

[PDF · IT automation · pp. 5–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · Reflections on SSH · pp. 8–11, 13–17, 20–23 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>Reading path　<strong>Passwordless SSH login</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/inventory-actions" title="Ansible · All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?">Ansible ad hoc commands</a></sub>

<a name="en-management-access"></a>

### 09　If a management PC can reach a router, why check both the login protocol and its source?

The plan names R8 as the IT team’s target. The enterprise simulation demonstrates R0, with an RSA host key, a local account, SSH version 2 and an IT source restriction of 192.168.0.0/25. Page 10 compares two attempts from the same IT machine. The report describes SSH as successful and Telnet as refused. The terminal shows the user exiting SSH and trying Telnet on 192.168.10.2. It displays “Open” and then “Connection to 192.168.10.2 closed by foreign host”.

The other lab puts the device management address 192.168.99.100 in VLAN 99 and allows Telnet from the management department subnet 192.168.3.0/24. On page 11, PC3 can ping 192.168.99.100, but its Telnet attempt returns “Connection refused by remote host”. PC5 logs in to the core switch.

[PDF · Enterprise network plan · pp. 3, 7–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E5%86%85%E7%BD%91%E6%90%AD%E5%BB%BA%E8%AE%A1%E5%88%92%E4%B9%A6.pdf#page=7)

[PDF · Building an enterprise network · pp. 5, 9–10, 18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E4%BC%81%E4%B8%9A%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA.pdf#page=9)

[PDF · Networking lab 2 · pp. 4, 11 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/network/cs-network-%E7%BD%91%E7%BB%9C%E6%90%AD%E5%BB%BA%E5%AE%9E%E9%AA%8C2.pdf#page=11)
