<a name="zh"></a>

← [开发实践](../README.md#development)　/　进程间通信　·　[EN](#en)

## Unix Domain Socket

以浏览器和 Codex 为例，即使运行在同一台计算机上，也涉及进程间通信。使用本地套接字和使用回环地址，是否都需要经过 IP 协议栈？

<a name="zh-unix-loopback"></a>

### 01　同一台主机上的进程间通信，使用 Unix Domain Socket 和使用回环地址，有什么区别？

Unix Domain Socket 通过本地套接字进行通信，不依赖 IP 协议栈，也无须使用 TCP 或 UDP 端口。

同一台主机上的两个进程也可以通过 TCP Socket 进行通信。以 127.0.0.1 为例，数据仍然经过 TCP/IP 协议栈，但无须经过物理网卡。

第 33 页的表格将「是否经过 IP 协议栈」和「是否需要经过物理网卡」分开列出。同一主机通信，目标 IP 地址为 127.0.0.1 时，前者为「是」，后者为「否」。不同主机通信，以 192.168.1.100 为例，相应的数据要经过物理网络，这两项均为「是」。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>思考链　<strong>回环地址与 IP 协议栈</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-ip-stack/ip-port" title="TCP/IP 网络栈 · IP 地址已经可以确定主机，为何 TCP 和 UDP 还需要使用端口号？">主机到主机，进程到进程</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-tcp-socket/port-listen" title="TCP Socket · 浏览器访问 Web 服务器时也使用了端口，为何浏览器无须监听端口？">使用端口与监听端口</a></sub>

---

#### 延伸阅读

<a name="zh-pipe-ipc"></a>

### 02　进程各自有独立的虚拟地址空间，管道是怎样实现进程间通信的？

在现代操作系统中，每个进程通常拥有独立的虚拟地址空间。默认情况下，一个进程无法直接访问另一个进程的私有内存。因此，不同进程之间需要借助一定的通信机制实现数据交换。

以管道（Pipe）为例，进程之间通过内核缓冲区传递字节流。再看共享内存，多个进程共享同一块内存区域。Unix Domain Socket 则是通过本地套接字进行通信。

这几种本地通信机制均不依赖 IP 协议栈，也无须使用 TCP 或 UDP 端口。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　IPC　·　[简中](#zh)

## Unix Domain Socket

Two processes can communicate through a Unix domain socket or open a TCP connection to 127.0.0.1. Both stay on the same machine, but they address and deliver data differently.

<a name="en-unix-loopback"></a>

### 01　When two processes run on the same machine, do Unix domain sockets and loopback TCP take the same path?

A Unix domain socket is a local socket. It does not rely on the IP stack or require a TCP or UDP port.

Two processes on the same host can also use TCP. The table on page 33 asks two separate questions. Does the data go through the IP stack? Does it have to pass through a physical network adapter?

For 127.0.0.1, the loopback address, the answers are yes and no. For communication with another host over the physical network, the table uses 192.168.1.100 and answers yes to both.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

> <sub>Reading path　<strong>Loopback uses IP</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-ip-stack/ip-port" title="TCP/IP network stack · If a loopback address already identifies this host, why do TCP and UDP need ports?">From hosts to processes</a> → <a href="https://vvangce.github.io/vvangce/#en-note-tcp-socket/port-listen" title="TCP Socket · How can a browser use a local port without listening on it?">Using a port vs. listening</a></sub>

---

#### Further reading

<a name="en-pipe-ipc"></a>

### 02　If two processes have private memory, where do bytes go when they use a pipe?

Processes normally have separate virtual address spaces. Even on one computer, a process cannot freely read another process’s private memory.

In the table on page 33, a pipe carries a byte stream through a kernel buffer. Shared memory gives processes access to the same region, and a Unix domain socket uses a local socket interface. None of these local mechanisms depends on the IP stack or requires a TCP or UDP port.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)
