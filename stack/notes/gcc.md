<a name="zh"></a>

← [开发实践](../README.md#development)　/　构建与链接　·　[EN](#en)

## GCC

《算法总结》在介绍 MinGW 组成时提到了 GCC，接着给出了代码最顶端的 #pragma 指令。后面的 C++ 例子还涉及对象拷贝、引用和数组退化。

<a name="zh-toolchain"></a>

### 01　为什么说 MinGW 是「拼装」出来的？GCC、MinGW-w64 和 GDB 分别是什么？

第 9 页的图中写道，MinGW 是「拼装」出来的。当你下载 MinGW 时，你其实下载了三波人的成果。

GNU 组织提供了编译器本体 GCC。MinGW-w64 社区提供了让 GCC 在 Windows 跑起来的适配代码。其他开源组织提供了调试器 GDB 和常用的库，如 pthreads。

[PDF · 算法总结 · 第 9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

> <sub>思考链　<strong>MinGW 工具包的组成</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-gcc/compiler-option" title="GCC · 比赛代码最顶端的 #pragma GCC optimize(2) 有什么作用？">GCC 的 O2 优化</a></sub>

<a name="zh-compiler-option"></a>

### 02　比赛代码最顶端的 #pragma GCC optimize(2) 有什么作用？

《算法总结》第 9 页在「代码优化」下面讲到了 #pragma 指令。这里的写法是直接把优化指令写在代码的最顶端。

截图第一行是 #pragma GCC optimize(2)，旁边的注释为「强制开启 O2 优化」。下面依次是 #include &lt;iostream&gt;、using namespace std 和 main 函数。

[PDF · 算法总结 · 第 9 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

---

#### 延伸阅读

<a name="zh-cpp-references"></a>

### 03　用 for 进行全遍历时，原来的 i 和现在的 e 有什么区别？为什么推荐写成 const auto&amp; e？

第 42 页讲的是「for 的语法糖（用于全遍历）」。原本的 i 只是一个独立于任何逻辑的计数器，我们一直在维护这么一个变量 i。要通过 data[i] 才能取到 data 中的对象，而现代 for 中的 e 直接就是 data 中的对象。

第一种，for (auto e : edges)。每循环到一个元素，就用 edges 里的 Edge 对象初始化一份副本 e。图中以 100 万条边为例，将它形容为 100 万次「搬运」操作。

第二种，for (const auto&amp; e : edges)。这是图中推荐的写法。e 只是一个引用（别名），不需要拷贝。const 保证了你不会在循环里意外改掉原始数据。

第三种，for (auto&amp; e : edges)。也是引用，不拷贝，但可以通过 e 修改 edges 容器里的原始数据。

第 50 页对边进行排序时，比较函数也使用 const Edge&amp; 接收两个对象，只读取各自的 weight。第 68 页的凸包代码中有三层循环，p1、p2、p3 均使用引用，代码通过 &amp;p1 == &amp;p2 排除同一个点。

第 76 页又从迭代器的角度讨论了这个问题。*it 解引用得到元素本身，&amp;(*it) 就可以取得该元素的地址，与通过引用取得的点的地址进行比较。

[PDF · 算法总结 · 第 42、50、68、76 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=42)

<a name="zh-array-width"></a>

### 04　数组作为形参时为什么会发生退化？使用数组引用时，为什么必须带上维度 [N]？

第 47 页用 sizeof(5) 和 sizeof(parent) 作了比较。按图中每个 int 占 4 字节的例子，sizeof(5) 返回 4 字节，而 parent 代表 100 个整数，sizeof(parent) 返回 400 字节。

第 93 页讲到数组引用的核心规则。C++ 中，数组的大小是其类型的一部分。普通形参写成 void func(int a[])，这里的 a 退化为指针，丢失了长度信息。

再看数组引用 void func(int (&amp;a)[N])。语法上，必须加括号写成 (&amp;a)。维度上，必须指明 [N]，也可以通过模板推导。因为编译器需要知道这个引用的对象到底是多大的数组，才能匹配到正确的数组本体。

数组引用是原数组的直接别名，不产生任何拷贝。第 93 页最后的表格把这两种传递方式分别写为「传递首地址」和「引用数组本体」。

[PDF · 算法总结 · 第 47、92–93 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=93)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Build & link　·　[简中](#zh)

## GCC

Page 9 of the algorithm notes places GCC in the Windows toolchain and shows a contest example with an O2 directive. Later C++ examples discuss object copies and array types.

<a name="en-toolchain"></a>

### 01　Why can one Windows MinGW installation contain both GCC and GDB?

Page 9 breaks the Windows toolchain down by component. GNU provides the GCC compiler, and the MinGW-w64 community supplies code that enables GCC to run on Windows.

The bundle also includes the GDB debugger and libraries such as pthreads. These are the components the notes list to explain why a MinGW installation contains a compiler, a debugger and libraries.

[PDF · Algorithms · p. 9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

> <sub>Reading path　<strong>The MinGW toolchain</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-gcc/compiler-option" title="GCC · What does #pragma GCC optimize(2) do at the top of the contest example?">O2 in the source</a></sub>

<a name="en-compiler-option"></a>

### 02　What does #pragma GCC optimize(2) do at the top of the contest example?

Page 9 shows a convention used in contest code. To specify the intended optimization in the source, the example places #pragma GCC optimize(2) before the inclusion of &lt;iostream&gt; and the definition of main.

The comment beside the directive identifies O2 optimization. The screenshot then shows #include &lt;iostream&gt;, using namespace std and main.

[PDF · Algorithms · p. 9 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=9)

---

#### Further reading

<a name="en-cpp-references"></a>

### 03　How does the index i differ from e in a range-based for loop, and why use const auto&amp; e?

Page 42 introduces the range-based for loop by comparing i and e. In the indexed loop, i is the counter we maintain. We use data[i] to get the element. In the range-based loop, e represents the current element.

In the example, edges holds Edge objects. With auto e each iteration initializes a separate e from the element. For a million edges, the example counts a million copies. With const auto&amp; e, the variable gives read-only access to that element. With auto&amp; e, it can modify the element in the container. The declarations express three different behaviors.

The sort on page 50 takes two const Edge&amp; arguments and reads their weights. The convex hull example on page 68 binds p1, p2 and p3 by reference in three nested loops. It uses &amp;p1 == &amp;p2 to skip the same point.

Page 76 approaches this through iterators. Dereferencing it with *it gives access to the element. The expression &amp;(*it) gives its address for comparison with the address of a point obtained by reference.

[PDF · Algorithms · pp. 42, 50, 68, 76 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=42)

<a name="en-array-width"></a>

### 04　Why does an array parameter become a pointer, and why does an array reference include [N]?

Page 47 compares sizeof(5) with sizeof(parent). In the example an int is four bytes and parent is an array of 100 integers. The two expressions give 4 and 400 bytes.

On page 93 the size of the array is part of its type. In void func(int a[]), the parameter is adjusted to a pointer and the length information is lost.

In void func(int (&amp;a)[N]), the parentheses make a a reference to the array. The extent [N] must be specified or deduced by a template so that the type matches the array being passed. The reference aliases the original array without copying it.

[PDF · Algorithms · pp. 47, 92–93 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E7%AE%97%E6%B3%95%E6%80%BB%E7%BB%93.pdf#page=93)
