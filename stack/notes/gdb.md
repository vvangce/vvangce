<a name="zh"></a>

← [开发实践](../README.md#development)　/　运行与调试　·　[EN](#en)

## GDB

《算法总结》第 9 页在介绍 MinGW 的组成时，将 GCC 列为编译器、GDB 列为调试器，同时提到了 MinGW-w64 提供的适配代码。

<a name="zh-toolchain"></a>

### 01　为什么说 MinGW 是「拼装」出来的？GCC、MinGW-w64 和 GDB 分别是什么？

第 9 页的图中写道，MinGW 是「拼装」出来的。当你下载 MinGW 时，你其实下载了三波人的成果。

GNU 组织提供了编译器本体 GCC。MinGW-w64 社区提供了让 GCC 在 Windows 跑起来的适配代码。其他开源组织提供了调试器 GDB 和常用的库，如 pthreads。

[PDF · 算法总结 · 第 9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

> <sub>思考链　<strong>MinGW 工具包的组成</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-gcc/compiler-option" title="GCC · 比赛代码最顶端的 #pragma GCC optimize(2) 有什么作用？">GCC 的 O2 优化</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Run & debug　·　[简中](#zh)

## GDB

Page 9 of the algorithm notes lists the GCC compiler, the GDB debugger and the Windows support code supplied by MinGW-w64.

<a name="en-toolchain"></a>

### 01　Why can one Windows MinGW installation contain both GCC and GDB?

Page 9 breaks the Windows toolchain down by component. GNU provides the GCC compiler, and the MinGW-w64 community supplies code that enables GCC to run on Windows.

The bundle also includes the GDB debugger and libraries such as pthreads. These are the components the notes list to explain why a MinGW installation contains a compiler, a debugger and libraries.

[PDF · Algorithms · p. 9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

> <sub>Reading path　<strong>The MinGW toolchain</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-gcc/compiler-option" title="GCC · What does #pragma GCC optimize(2) do at the top of the contest example?">O2 in the source</a></sub>
