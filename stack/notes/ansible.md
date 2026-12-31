<a name="zh"></a>

← [开发实践](../README.md#development)　/　自动化　·　[EN](#en)

## Ansible

以 control 和三个受控节点为例，先使用临时命令，再通过 Playbook 一次为多台主机搭建网站。结合三次执行的回显，看 notify 和 handlers 如何根据 changed 状态执行后续操作。

<details>
<summary>问题目录 · 共 9 问</summary>

- [由 control 克隆出 node1、node2、node3 后，如何配置本地网络并区分各个受控节点？](#zh-control-hosts)
- [如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？](#zh-control-trust)
- [使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？](#zh-inventory-actions)
- [使用 Playbook 一次为多台主机搭建本地 YUM 仓库，如何验证搭建成功？](#zh-offline-packages)
- [在 Playbook 中实现循环，什么时候可以直接使用列表，什么时候需要使用 loop 参数？](#zh-ansible-loop)
- [为受控节点安装并启动 vsftpd，怎样分别用多个 Play 和多个 Task 来完成？](#zh-plays-tasks)
- [使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？](#zh-site-rollout)
- [同一个 Playbook 执行三次，为什么第二次没有触发重启 httpd 的 Handler？](#zh-notify-changed)
- [使用 ignore_errors 忽略错误后，为什么仍然触发了重启 httpd 的 Handler？](#zh-ignored-failure)

</details>

<a name="zh-control-hosts"></a>

### 01　由 control 克隆出 node1、node2、node3 后，如何配置本地网络并区分各个受控节点？

实训先安装 CentOS，再由 control 克隆出三台主机作为受控节点。四台主机的地址依次为 172.20.10.10、172.20.10.11、172.20.10.12 和 172.20.10.13，子网掩码均为 /24，网关为 VMnet8 虚拟网卡的 IP 地址 172.20.10.2。

使用 hostnamectl 配置各自的主机名，修改 /etc/hosts 文件，添加主机名和 IP 的绑定关系。使用 ip addr 验证各主机的 IP 配置信息，再测试内网连通性及 SSH 免密登录。

在 Ansible 的清单文件 inventory 中，设置 node1 为 test 组，node2、node3 为 prod 组。第 7 页清单截图中，[webservers:children] 下面还列出了 prod。使用 Ansible 的 ping 模块测试 control 节点和所有受控节点的连通性，三个节点分别返回了 pong。

[PDF · 自动化运维 · 第 4–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=4)

> <sub>思考链　<strong>配置受控节点与清单</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh/control-trust" title="SSH · 如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？">配置 SSH 免密登录</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/inventory-actions" title="Ansible · 使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？">使用 Ansible 临时命令</a></sub>

<a name="zh-control-trust"></a>

### 02　如何从 control 主机的 root 用户免密登录到受控节点的 root 用户上？

首先在 control 节点上通过 ssh-keygen 生成 SSH 密钥对，然后将对应的公钥复制给所有受控节点。/root/.ssh/ 下的 id_rsa 为私钥，id_rsa.pub 为公钥。通过 ssh-copy-id 将公钥复制到各受控节点，对应的 /root/.ssh/authorized_keys 中存放的就是 id_rsa.pub 的内容。

最后在 control 上依次尝试免密登录三个受控节点的 root 用户，再使用 Ansible 的 ping 模块测试 control 和所有受控节点之间的连通性。

《由 SSH 引发的思考》进一步区分了主机认证和用户认证。客户端用 known_hosts 记录主机公钥。用户认证时，客户端在本地用用户私钥生成数字签名，服务器检查公钥授权并验证签名。

[PDF · 自动化运维 · 第 5–7 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · 由 SSH 引发的思考 · 第 8–11、13–17、20–23 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>思考链　<strong>配置 SSH 免密登录</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/inventory-actions" title="Ansible · 使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？">使用 Ansible 临时命令</a></sub>

<a name="zh-inventory-actions"></a>

### 03　使用 Ansible 临时命令时，如何指定只向 node1 复制文件、只在 node2 创建用户？

在工作目录下配置 ansible.cfg，指定清单文件 inventory。清单中既可以指定单台主机，也可以通过 test、prod 区分主机组。远程登录用户及执行任务时需要切换到的用户分别在配置文件中设置。

在清单中设置 node1 为 test 组，node2、node3 为 prod 组。先使用 ansible all -m ping 测试 control 节点和所有受控节点的连通性。下面利用临时命令来进行两个实验。

第一个实验，使用 ansible-doc 帮助文档查找 copy 模块使用方式，从 control 节点复制 hosts 文件到 node1 的家目录下。

第二个实验，参考 ansible-doc，使用 user 模块为 node2 创建用户 user0，UID 为 1200，登录环境为 /sbin/nologin。再使用 shell 模块查看 node2 主机上 /etc/passwd 的最后一项。

两个临时命令分别指定 node1、node2，通过 -m 指定模块，通过 -a 参数列表传递参数。

[PDF · 自动化运维 · 第 6–8 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=7)

<a name="zh-offline-packages"></a>

### 04　使用 Playbook 一次为多台主机搭建本地 YUM 仓库，如何验证搭建成功？

在 control 上挂载安装 CentOS 时使用的镜像，将存放软件包的 Packages 和存放元数据的 repodata 复制到 /opt/yumrepo 下，再编写 Playbook，将 yumrepo 文件夹复制到所有受控节点。

实验给本地仓库起名为 epel。epel.repo 中的 baseurl 指向 `file:///opt/yumrepo/`。第 9 页通过查看目录验证文件传输结果，第 10 页只保留该仓库配置生效，再通过 yum repolist all 和 yum info httpd 验证。

第 10 页写的是「请注意 Repo 来源，是否名为 epel 的仓库」。看 yum info httpd 的回显，node3 和 node2 显示的是 Installed Packages，Repo 为 installed，From repo 为 epel。node1 显示的是 Available Packages，Repo 为 epel。

第 13 页再使用这个本地 YUM 仓库，为 prod 组中的主机批量安装软件包。

[PDF · 自动化运维 · 第 8–10、13 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=10)

> <sub>思考链　<strong>验证本地 YUM 仓库</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/ansible-loop" title="Ansible · 在 Playbook 中实现循环，什么时候可以直接使用列表，什么时候需要使用 loop 参数？">使用列表和 loop</a></sub>

<a name="zh-ansible-loop"></a>

### 05　在 Playbook 中实现循环，什么时候可以直接使用列表，什么时候需要使用 loop 参数？

第 13 页「Playbook 中实现循环——使用列表和 loop」先以从本地 YUM 仓库批量安装软件包为例。引用变量里的 packages 列表，yum 模块的 name 参数直接使用 {{ packages }}，prod 组中的主机将安装 httpd、php、mariadb 和 mariadb-server。

再看 user 模块。在所有受控节点上创建多个用户时，可以在一个 Play 下创建多个 Task，或在一个 Playbook 中创建多个 Play，但这样会使 Playbook 过于冗长。

实训中先用多个 Task 为所有受控节点创建 tom、jerry 和 david 三个用户，再使用 loop 参数删除这三个用户。在一个 Task 中使用 {{ item }} 调用 loop 参数中的内容，截图中 state 为 absent，remove 为 yes。

操作前后分别查看 /etc/passwd 的最后三项。对比前后的用户列表，可以明显地看到多个用户从添加到删除的过程。

[PDF · 自动化运维 · 第 13–14 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=13)

<a name="zh-plays-tasks"></a>

### 06　为受控节点安装并启动 vsftpd，怎样分别用多个 Play 和多个 Task 来完成？

当需要受控节点完成一系列工作时，无须编写过多的 yml 文件，可在一个 Playbook 中编写多个 Play 或者多个 Tasks，受控节点将从上往下依次执行 Playbook 中的代码。

首先在 Playbook 中使用多个 Play，为 node2 安装并启动 vsftpd。第一个 Play 通过 yum 模块安装 vsftpd，第二个 Play 通过 service 模块启动服务。

再为 node3 编写 Playbook。将安装和启动写成同一个 Play 下的两个 Task。第 11、12 页从执行过程中也可以看出两个 Play 和两个 Task 的区别。使用 systemctl status vsftpd 验证服务启动状态，从 Active 项中可知，vsftpd 服务正在运行。

后面一次为多台主机搭建网站时，也是在一个 Play 中创建多个 Task 完成安装、启动和部署，再用另一个 Play 从 test 组测试 HTTP 连通性。

[PDF · 自动化运维 · 第 8、11–12、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=12)

> <sub>思考链　<strong>多个 Play 与多个 Task</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/site-rollout" title="HTTP · 使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？">测试 HTTP 连通性</a></sub>

<a name="zh-site-rollout"></a>

### 07　使用 Playbook 为 prod 组搭建网站后，如何从 test 组测试 HTTP 连通性？

清单中的 node2、node3 属于 prod 组，node1 属于 test 组。第 15 页的操作说明中有一处将 hosts 写成了 all，具体的执行主机可以对照第 16 页的 Playbook 和回显。

第一个 Play 中，hosts 为 prod。使用 yum 模块安装软件包，使用 service 模块启动 httpd 服务，通过 copy 模块将 index.php 复制到 /var/www/html/index.php，并配置防火墙允许 HTTP 流量通过。

接下来使用 uri 模块进行 HTTP 连通性的测试。第二个 Play 中，hosts 为 test，分别访问 `http://172.20.10.12` 和 `http://172.20.10.13`。两个 Task 的执行结果均为 ok，执行这两个 Task 的主机都是 node1。

最后从 control 和 node1 节点的浏览器上分别访问 `http://node2` 和 `http://172.20.10.13`（node3）。第 16 页的两张截图均显示 PHP 信息页。HTTP 连通性和 Playbook 中使用 uri 模块测试的连通性一致，该页面在内网可达。

[PDF · 自动化运维 · 第 7、15–16 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="zh-notify-changed"></a>

### 08　同一个 Playbook 执行三次，为什么第二次没有触发重启 httpd 的 Handler？

Playbook 通过捕获复制任务做出的改变（changed），由 notify 触发对应的 handlers，对相应的改变做出重启 httpd 服务的操作。handlers 和 notify 通过名称一一匹配。图中二者均为 restart apache service。

第 17 页的操作说明以复制 httpd.conf 为例。同页的 Playbook 截图中，copy 模块的 src 写的是 /etc/hosts。下面观察三次执行的输出情况。

第一次执行，node2 和 node3 的复制任务均为 changed，于是触发 handlers。回显中出现 RUNNING HANDLER，两台主机的执行汇总均为 changed=2。

第二次执行，未对源文件进行修改，复制任务的状态为 ok，没有 changed 过程，因而没有 handlers 过程。汇总中 changed=0。

修改源文件后再次执行，观察返回情况与第一次相同。报告用这三次执行说明了幂等性，以及 notify 捕获 changed、handlers 进行 changed 后操作的过程。

[PDF · 自动化运维 · 第 11–12、17–18 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=18)

> <sub>思考链　<strong>notify 与 handlers</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ansible/ignored-failure" title="Ansible · 使用 ignore_errors 忽略错误后，为什么仍然触发了重启 httpd 的 Handler？">ignore_errors 与后续任务</a></sub>

<a name="zh-ignored-failure"></a>

### 09　使用 ignore_errors 忽略错误后，为什么仍然触发了重启 httpd 的 Handler？

第 19 页「Playbook 忽略错误继续执行——使用 ignore_errors」中，一个 Task 出现错误时，会影响后续多个 Task 或多个 Play 的进行。为此，Playbook 提供了忽略某个 Task 错误继续执行的参数 ignore_errors。第 19 页的例子是在第一个 Task 中将这一参数设置为 true。

执行 ignore.yml，node2 和 node3 均返回 FAILED，紧接着出现 ignoring。Playbook 忽略了第一个 Task 的错误，继续执行下面的第二个 Task。

再看第二个 Task，使用 shell 模块执行 echo，回显中为 changed，因而触发了第二个 Task 中 notify 指定的 Handler。两个 Task 中写的名称分别为 restart apache service1 和 restart apache service2，实际执行的 RUNNING HANDLER 后面是 restart apache service2。

最后的 PLAY RECAP 中，两个受控节点均显示 ignored=1。

[PDF · 自动化运维 · 第 17–19 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=19)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Automation　·　[简中](#zh)

## Ansible

The lab moves from ad hoc commands to a playbook that deploys a site on several hosts. Three runs of another playbook show how changed, notify and handlers work together.

<details>
<summary>Contents · 9 questions</summary>

- [After cloning a CentOS machine three times, how does Ansible distinguish the nodes?](#en-control-hosts)
- [How does root on control log in to the root account on each of the three nodes without a password?](#en-control-trust)
- [All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?](#en-inventory-actions)
- [How did the lab verify that Linux nodes actually used the local package repository?](#en-offline-packages)
- [Why can one Ansible task take a package list while another needs a loop over users?](#en-ansible-loop)
- [How does the lab install and start vsftpd with two plays or two tasks in one play?](#en-plays-tasks)
- [After Ansible installs a site on two servers, why send HTTP requests from a third machine?](#en-site-rollout)
- [Why did httpd restart only on the first and third runs of the same Ansible playbook?](#en-notify-changed)
- [Ansible shows FAILED, yet httpd restarts. Which task actually notified a handler?](#en-ignored-failure)

</details>

<a name="en-control-hosts"></a>

### 01　After cloning a CentOS machine three times, how does Ansible distinguish the nodes?

The lab clones the CentOS host control to make node1, node2 and node3. The four machines use 172.20.10.10, 172.20.10.11, 172.20.10.12 and 172.20.10.13 on a /24. Their gateway is the VMnet8 adapter at 172.20.10.2.

Each machine gets a host name using hostnamectl. The lab records the names and IP addresses in /etc/hosts, uses ip addr to check each address, then tests connectivity and passwordless SSH login.

In the Ansible inventory, node1 belongs to test and node2 and node3 belong to prod. In the screenshot on page 7, prod is also listed under [webservers:children]. The Ansible ping test returns pong from each of the three managed nodes.

[PDF · IT automation · pp. 4–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=4)

> <sub>Reading path　<strong>Nodes and inventory</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh/control-trust" title="SSH · How does root on control log in to the root account on each of the three nodes without a password?">Passwordless SSH login</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/inventory-actions" title="Ansible · All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?">Ansible ad hoc commands</a></sub>

<a name="en-control-trust"></a>

### 02　How does root on control log in to the root account on each of the three nodes without a password?

The lab signs in from the root account on control to root on three nodes. Under /root/.ssh/ on control, id_rsa is the private key and id_rsa.pub is the public key. After ssh-copy-id, each node has the public key in its own /root/.ssh/authorized_keys.

Page 6 checks SSH login from control to each node in turn. Page 7 then uses the Ansible ping module to test all the managed nodes in the inventory.

Separate diagrams in the SSH notes explain public-key authentication. The client signs with its private key and the server verifies the signature using a key authorized for the account. The client uses known_hosts to recognize the remote host.

[PDF · IT automation · pp. 5–7 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=6)

[PDF · Reflections on SSH · pp. 8–11, 13–17, 20–23 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=11)

> <sub>Reading path　<strong>Passwordless SSH login</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/inventory-actions" title="Ansible · All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?">Ansible ad hoc commands</a></sub>

<a name="en-inventory-actions"></a>

### 03　All three machines accept SSH logins. How does Ansible copy a file only to node1 and create a user only on node2?

The working directory contains ansible.cfg pointing to the lab inventory. Targets can be individual hosts or groups such as test and prod. The connection identity and the account used to perform a task are separate choices controlled by the remote user and become settings.

First the lab runs the ping module against all the managed nodes. It then uses copy to put the hosts file from control in the user’s home directory on node1. A separate command runs user on node2 to create user0 with UID 1200 and login shell /sbin/nologin. The lab then checks the final entry of /etc/passwd on node2. Both experiments start with the relevant ansible-doc entry.

Each ad hoc command specifies the target, the module with -m and its arguments with -a.

[PDF · IT automation · pp. 6–8 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=7)

<a name="en-offline-packages"></a>

### 04　How did the lab verify that Linux nodes actually used the local package repository?

The controller takes Packages and repodata from the CentOS image. One directory holds packages and the other repository metadata. A playbook distributes both to /opt/yumrepo on each node. The listing on page 9 establishes that the files arrived.

In epel.repo, epel is the lab’s name for the local source. Its baseurl is `file:///opt/yumrepo/`. Page 10 checks enabled sources with yum repolist all and inspects httpd with yum info httpd. Read From repo for an installed package and Repo for an available one.

For node3 and node2 the installed copy of httpd shows installed under Repo and epel under From repo. For node1, httpd appears under Available Packages with epel under Repo. Page 13 then passes httpd and three other packages to a single installation task.

[PDF · IT automation · pp. 8–10, 13 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=10)

> <sub>Reading path　<strong>Checking the local YUM repository</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/ansible-loop" title="Ansible · Why can one Ansible task take a package list while another needs a loop over users?">Lists and loops</a></sub>

<a name="en-ansible-loop"></a>

### 05　Why can one Ansible task take a package list while another needs a loop over users?

The module’s input determines the shape of the task. Page 13 collects httpd, php, mariadb and mariadb-server in a variable called packages. The yum module accepts the entire list in name, so a single task installs the four packages on prod.

The user module handles one account at a time. The lab creates the accounts tom, jerry and david in separate tasks, then removes them with one loop. Each iteration passes {{ item }} as name and sets state to absent and remove to yes. Page 14 compares the per-item results with the last three entries of /etc/passwd before and after the run.

[PDF · IT automation · pp. 13–14 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=13)

<a name="en-plays-tasks"></a>

### 06　How does the lab install and start vsftpd with two plays or two tasks in one play?

Both examples install vsftpd and start it. The node2 file separates these steps into two plays. The node3 file groups them as two tasks in one play. The output shows both structures, and each run checks the Active field from systemctl status.

The yum module handles installation, and the service module starts vsftpd. In the website exercise, the first play installs the packages, starts the service and deploys the site on prod. The second play checks HTTP connectivity from test.

[PDF · IT automation · pp. 8, 11–12, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=12)

> <sub>Reading path　<strong>Plays and tasks</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/site-rollout" title="HTTP · After Ansible installs a site on two servers, why send HTTP requests from a third machine?">Testing HTTP from node1</a></sub>

<a name="en-site-rollout"></a>

### 07　After Ansible installs a site on two servers, why send HTTP requests from a third machine?

One line on page 15 mentions all, while the playbook and output on page 16 clearly separate prod and test.

The first play installs packages on node2 and node3 in prod, starts httpd, copies index.php and allows HTTP through the firewall. The second switches hosts to test. The uri module on node1 contacts 172.20.10.12 and 172.20.10.13. Both requests appear under node1 with an ok result.

Finally, browsers on control and node1 show the PHP information pages for `http://node2` and `http://172.20.10.13` respectively. The log identifies the client that ran the checks, and the screenshots show the content returned.

[PDF · IT automation · pp. 7, 15–16 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=16)

<a name="en-notify-changed"></a>

### 08　Why did httpd restart only on the first and third runs of the same Ansible playbook?

Match the copy task’s notify value to the handler name. Both read restart apache service. When the task reports changed, it notifies this handler to restart httpd.

On pages 17–18 both hosts report changed on the first copy, followed by RUNNING HANDLER and a total of changed=2 on each host. The unchanged second copy reports ok and the recap shows zero changes. After an edit, the third run records one change for the copy and another for the restart on each node.

The prose uses httpd.conf as its example, while the screenshot shows /etc/hosts as the copy source. The report uses the three runs to illustrate idempotence and to show when a change triggers a handler.

[PDF · IT automation · pp. 11–12, 17–18 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=18)

> <sub>Reading path　<strong>notify and handlers</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ansible/ignored-failure" title="Ansible · Ansible shows FAILED, yet httpd restarts. Which task actually notified a handler?">Tasks after ignore_errors</a></sub>

<a name="en-ignored-failure"></a>

### 09　Ansible shows FAILED, yet httpd restarts. Which task actually notified a handler?

Page 19 gives the two tasks different handlers. The first runs /bin/this_should_be_wrong with ignore_errors enabled. Its output includes “No such file or directory”. Both node2 and node3 show FAILED followed by ignoring. Each recap records one ignored error. Execution continues, and the failed task does not trigger its first handler, restart apache service1.

The second shell task prints a line, completes successfully and reports changed. Its notify entry names restart apache service2. That same name appears after RUNNING HANDLER at the end. Matching the two names identifies the task responsible for the restart.

[PDF · IT automation · pp. 17–19 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%87%AA%E5%8A%A8%E5%8C%96%E8%BF%90%E7%BB%B4.pdf#page=19)
