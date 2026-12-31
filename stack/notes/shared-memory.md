<a name="zh"></a>

← [开发实践](../README.md#development)　/　进程间通信　·　[EN](#en)

## 共享内存

进程通常拥有独立的虚拟地址空间。在常见的进程间通信机制中，共享内存的基本原理是什么？信号量在进程同步与互斥中又起什么作用？

<a name="zh-memory-sync"></a>

### 01　进程间通信既涉及数据交换，也涉及协调运行。共享内存和信号量有什么区别？

共享内存（Shared Memory），即多个进程共享同一块内存区域。信号量（Semaphore）则是通过计数器实现进程同步与互斥。

对照表中的「基本原理」一栏，前者用于进程间的数据共享，后者用于协调进程的运行。二者都是本地通信机制，均无须使用 TCP 或 UDP 端口。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

<a name="zh-semaphore-role"></a>

### 02　常见的进程间通信机制中，信号和信号量是一回事吗？

进程间通信（IPC）是指不同进程之间进行数据交换、信息传递以及协调运行的机制。管道通过内核缓冲区传递字节流，共享内存是多个进程共享同一块内存区域，本地消息队列则通过消息队列传递数据。

再看表中的信号和信号量。信号（Signal）通过异步事件通知进程。信号量（Semaphore）通过计数器实现进程同步与互斥。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

<a name="zh-pipe-ipc"></a>

### 03　进程各自有独立的虚拟地址空间，管道是怎样实现进程间通信的？

在现代操作系统中，每个进程通常拥有独立的虚拟地址空间。默认情况下，一个进程无法直接访问另一个进程的私有内存。因此，不同进程之间需要借助一定的通信机制实现数据交换。

以管道（Pipe）为例，进程之间通过内核缓冲区传递字节流。再看共享内存，多个进程共享同一块内存区域。Unix Domain Socket 则是通过本地套接字进行通信。

这几种本地通信机制均不依赖 IP 协议栈，也无须使用 TCP 或 UDP 端口。

[PDF · 由 SSH 引发的思考 · 第 33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　IPC　·　[简中](#zh)

## Shared memory

Page 33 lists shared memory and semaphores in the same IPC table. The entries distinguish the data that processes can share from the way they coordinate access.

<a name="en-memory-sync"></a>

### 01　What roles do shared memory and semaphores play in interprocess communication?

Shared memory gives several processes access to one region of memory. A semaphore uses a counter to coordinate synchronization and mutual exclusion.

Page 33 lists both mechanisms. One shares data and the other coordinates processes. Both are local and require no TCP or UDP port.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

<a name="en-semaphore-role"></a>

### 02　In inter-process communication, how does a signal differ from a semaphore?

Page 33 includes data exchange, notification and coordination under IPC. A pipe carries bytes through a kernel buffer, shared memory gives several processes access to data, and a local message queue passes messages.

A signal announces an asynchronous event. A semaphore uses a counter for synchronization and mutual exclusion.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)

<a name="en-pipe-ipc"></a>

### 03　If two processes have private memory, where do bytes go when they use a pipe?

Processes normally have separate virtual address spaces. Even on one computer, a process cannot freely read another process’s private memory.

In the table on page 33, a pipe carries a byte stream through a kernel buffer. Shared memory gives processes access to the same region, and a Unix domain socket uses a local socket interface. None of these local mechanisms depends on the IP stack or requires a TCP or UDP port.

[PDF · Reflections on SSH · p. 33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=33)
