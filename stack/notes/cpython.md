<a name="zh"></a>

← [开发实践](../README.md#development)　/　运行与调试　·　[EN](#en)

## CPython

《Python 笔记》将内存模型和对象模型分开讨论。前者涉及对象的存储、引用计数和循环垃圾回收，后者涉及模块对象、类对象、实例对象及各自的命名空间。

<details>
<summary>问题目录 · 共 7 问</summary>

- [在 CPython 的对象模型中，模块对象、类对象和实例对象各自的 `__dict__` 里存放了什么？](#zh-object-map)
- [普通名字查找和对象属性查找都遵循 LEGB 吗？为什么给实例属性赋值会产生同名遮蔽？](#zh-lookup-paths)
- [执行 a = b 后，为什么有时两个变量能共享修改结果，有时却互不影响？](#zh-binding-life)
- [CPython 的垃圾回收已经有了引用计数，为什么还需要循环 GC？](#zh-cycles)
- [为什么要把 app.run 写在 if `__name__` == "`__main__`" 下面？直接运行和作为模块导入有什么区别？](#zh-module-entry)
- [异常是由内向外层层上报的，为什么打印的调用链却是 most recent call last？](#zh-traceback)
- [以「山」字为例，区位码为 4129，为什么写入 load_file.txt 的是 291d，而字模 ROM 的地址却是 0xECC？](#zh-comprehension-rom)

</details>

<a name="zh-object-map"></a>

### 01　在 CPython 的对象模型中，模块对象、类对象和实例对象各自的 `__dict__` 里存放了什么？

第 35 页把 Python 的两大模型分为内存模型和对象模型。对象模型的核心是「一切皆对象」，模块、类和实例都是 Python 对象。

`__dict__` 主要用于维护对象的属性命名空间，本质是名字与对象引用之间的映射。第 36 页将当前模块对象、Person 类对象和 p 实例对象分开画了出来。

当前模块的命名空间中，Person 指向 Person 类对象，p 指向 Person 实例对象。类命名空间通过 Person.`__dict__` 查看，其中有类属性、实例方法、类方法、静态方法等。实例命名空间通过 p.`__dict__` 查看，图中 name 对应 "Tom"，age 对应 20。

再看三个对象的对象头。模块对象的类型指针指向 module，Person 类对象的类型指针指向 type（元类），p 实例对象的类型指针指向 Person 类对象。

`__dict__` 只是对象内部结构的一部分。能访问某个特殊属性，并不代表它一定存储在对象自己的 `__dict__` 中。

[PDF · Python 笔记 · 第 35–39 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=36)

> <sub>思考链　<strong>对象与命名空间</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-cpython/lookup-paths" title="CPython · 普通名字查找和对象属性查找都遵循 LEGB 吗？为什么给实例属性赋值会产生同名遮蔽？">属性查找与同名遮蔽</a></sub>

<a name="zh-lookup-paths"></a>

### 02　普通名字查找和对象属性查找都遵循 LEGB 吗？为什么给实例属性赋值会产生同名遮蔽？

第 37 页将普通名字查找和对象属性查找分开。普通名字查找遵循 LEGB 原则，顺序是 Local → Enclosing → Global → Built-in，即局部、外层函数、模块全局和内置命名空间。

对象属性查找使用「对象.属性名」，根据对象类型、实例属性、继承关系、描述符等机制查找，不直接使用 LEGB 规则。

以第 39 页的 Car 为例，类属性 wheel 的值为 4。通过实例访问属性，优先查找实例属性，找不到再查找类属性。刚创建 c1 和 c2 时，访问 c1.wheel，得到的是类属性的值 4。

但赋值、修改不同。若通过实例修改类属性，则追加同名的实例属性，而非修改类属性。执行 c1.wheel = 8 后，c1.wheel 为 8，Car.wheel 仍然为 4。

所以修改类属性时应按类名来修改。再执行 Car.wheel = 6，c1.wheel 仍为 8，因为 c1 上同名的实例属性遮蔽了类属性。c2 没有同名实例属性，c2.wheel 读到的则是修改后的类属性 6。

[PDF · Python 笔记 · 第 21–22、36–39 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=37)

<a name="zh-binding-life"></a>

### 03　执行 a = b 后，为什么有时两个变量能共享修改结果，有时却互不影响？

第 45 页比较 C++、Python 和 Java 的变量名绑定机制。这里提到的「网红题目的来源」，就是 Python 的绑定机制在涉及可变对象和不可变对象时，表现会出现差异。

看第 46 页的「变量赋值与共享修改机制」。在 Python 中，所有值都是对象，变量名绑定对象。a = b，两个变量绑定同一个对象。

对于 list、dict、set 等可变对象，可以原地修改对象，双方共享修改结果。对于 int、float、str、tuple 等不可变对象，允许对变量重新赋值，但不会修改原对象，而是让变量重新绑定到新值对应的对象。重新绑定变量，不影响另一个变量。

第 15 页有个反转的例子。列表的 lis.reverse() 是原地修改。字符串是不可变序列，没有 s.reverse()，反转字符串写成 s = s[::-1]。第 16 页还提到，元组的槽位一旦确定就不能再改，但若槽位指向的对象本身可变，对象内部仍然可以改。

再看 Java。基本类型赋值复制值，修改互不影响。引用类型赋值后，两个变量引用同一个对象，这一点和 Python 的绑定机制类似。C++ 中普通变量赋值通常复制值，指针赋值复制地址，引用（&amp;）是已有对象的别名。指针可以重新指向其他对象，引用不能重新绑定。

图中最后把修改共享对象和重新绑定变量分开说。对象不可变 ≠ 变量不能重新赋值。

[PDF · Python 笔记 · 第 15–16、45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=46)

<a name="zh-cycles"></a>

### 04　CPython 的垃圾回收已经有了引用计数，为什么还需要循环 GC？

第 35 页把内存模型分为存储模型与垃圾回收机制。以 CPython 为例，Python 对象通常分配在堆中，执行帧管理函数调用和执行状态，维护局部变量与对象的引用关系。图中将这一关系写成「变量 → 引用 → 对象」。

垃圾回收靠引用计数和循环 GC。引用计数记录对象被引用的次数，引用计数归零时，通常立即释放对象。

那为什么有了引用计数还需要循环 GC？对象之间可能存在循环引用。即使这一引用环已经无法访问，环内对象的引用计数仍然可能无法归 0。

因此，引用计数负责大多数对象的及时释放。循环 GC 补充处理引用计数无法解决的循环引用。笔记中概括为「处理不可达循环引用，循环引用的引用计数无法归 0」。

[PDF · Python 笔记 · 第 35 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=35)

<a name="zh-module-entry"></a>

### 05　为什么要把 app.run 写在 if `__name__` == "`__main__`" 下面？直接运行和作为模块导入有什么区别？

第 27 页以 test.py 为例。直接运行当前文件时，`__name__` 的值为 "`__main__`"。被其他模块导入时，执行 import test，截图中 test.py 内的 `__name__` 为 "test"。

为什么常与 if 搭配使用？因为 import 模块时，模块中的顶层代码也会执行。将测试代码、演示代码或程序入口代码放到 if `__name__` == "`__main__`" 下面，可以防止作为导入模块导入时自动执行测试代码。

第 29–33 页还讨论了导入后，哪些名字会加入当前模块的命名空间。import utils 加入的是 utils。from utils import my_fun 则先通过 from 定位到一个命名空间，再从这个命名空间里取出一个更具体的名字 my_fun，直接绑定到当前模块命名空间。

房价项目的图 5.8 和附录也用了这个入口判断。app.run(debug=True, port=9999) 写在 if `__name__` == "`__main__`" 下面，直接运行文件时才执行这行启动代码。

[PDF · Python 笔记 · 第 25–33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · 毕业设计 · 技术节选 · 原第 80、106 页 ↗](../papers/housing-excerpts.pdf#page=28)

<a name="zh-traceback"></a>

### 06　异常是由内向外层层上报的，为什么打印的调用链却是 most recent call last？

先看异常的捕获。程序运行中出现异常，可以使用 try…except 捕获。进入 except 之后，程序可以正常退出 except，继续执行后面的代码。异常若被捕获，需要使用 raise 才会重新向外传播。

再看异常的传递。异常抛出后会层层上报，异常传播会记录当前栈帧和异常位置到异常对象的 `__traceback__`。若最外层函数最终未捕获异常，会打印从最初调用到最近调用的完整函数调用链。

这里为什么是 most recent call last？异常传播过程中，Python 会逐层记录执行帧，并将新的 traceback 节点插入链表头部（头插法）。如此打印时，从头到尾遍历节点即是 most recent call last 链条。

第 40 页还记录了精细错误标记。~~~~ 标记与当前异常相关的表达式范围，^^^^ 进一步标记表达式中实际执行并导致异常的位置。

[PDF · Python 笔记 · 第 35、39–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=40)

---

#### 延伸阅读

<a name="zh-comprehension-rom"></a>

### 07　以「山」字为例，区位码为 4129，为什么写入 load_file.txt 的是 291d，而字模 ROM 的地址却是 0xECC？

计组实验中，欲在 LED 点阵中显示一个字符，需将该字符的 GB2312 位置信息读入汉字显示系统电路，通过 GB2312 位置信息与 ROM 存储单元地址的映射，正确显示所需字符。

如想显示「山」字，已知其区位码为 4129。高两位为区号，低两位为位号。区码 41 转换为 0x29，位码 29 转换为 0x1d。

为了方便区位码向十六进制形式的转换，第 9 页用 Python 脚本把输入的十进制列表转换成十六进制列表，使用多级嵌套列表推导式减少代码量。

按空格分开输入的区号和位号，先通过 int(x) 转换为整数，再用 hex(i) 转换为十六进制字符串。通过 j[2:] 去掉前面的 0x，只有一位的在前面补 0，结果保存在 input_hex_list 中。

《Python 笔记》第 14 页将列表推导式概括为「按照一定规则生成一个列表」。第 37 页又提到，推导式中的循环变量通常不会泄漏到外层。

再看第 9 页的 while 循环。i 从 0 开始，每次将 input_hex_list[i] 和 input_hex_list[i+1] 两两拼接，再令 i += 2。打开 load_file.txt，v2.0 raw 下面的第一项就是 291d。

再回到电路。GB2312 每个区内有 94 个位，区号和位号都从 1 开始，字符位置从 0 计。第 7 页的运算是 (0x29 − 0x1) × 0x5e + (0x1d − 0x1) = 0xeb0 + 0x1c = 0xecc，也就是 3788。

8 个 ROM 同时从第 3788 个（0xECC）存储单元读取存储值并输出，最终组合出字形「山」。

[PDF · Python 笔记 · 第 6–7、12–15、35–37 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=37)

[PDF · 计算机组成原理实验 · 第 6–10 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%AE%A1%E7%BB%84%E5%B0%8F%E5%AE%9E%E9%AA%8C.pdf#page=9)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Run & debug　·　[简中](#zh)

## CPython

The Python notes distinguish memory management from the object model. The first covers reference counts and cyclic garbage collection. The second traces namespaces for a module, a class and its instances.

<details>
<summary>Contents · 7 questions</summary>

- [What goes into `__dict__` for the module, class and instance in the CPython diagram?](#en-object-map)
- [Does LEGB apply to attribute lookup? Why does c1.wheel shadow Car.wheel?](#en-lookup-paths)
- [After a = b, when is a change visible through both names, and when is it not?](#en-binding-life)
- [Why does CPython need cyclic garbage collection as well as reference counting?](#en-cycles)
- [Why put app.run under if `__name__` == "`__main__`"? What changes when a module is imported?](#en-module-entry)
- [If exceptions propagate outward, why does the traceback print the most recent call last?](#en-traceback)
- [For the character 山, why does Python write 291d for code 4129 while the glyph ROM reads address 0xECC?](#en-comprehension-rom)

</details>

<a name="en-object-map"></a>

### 01　What goes into `__dict__` for the module, class and instance in the CPython diagram?

The notes distinguish the memory model from the object model and start the second one with the idea that everything is an object. The diagram on page 36 shows a module, a class and an instance. Each has its own attribute namespace. A `__dict__` maps names to object references.

In the module, Person points to the class and p to an instance. Person.`__dict__` exposes the class attributes and methods. In p.`__dict__`, name points to "Tom" and age to 20.

The type pointers in the three object headers point to module, type and Person respectively. A dictionary is only part of the object’s structure. Access to a special attribute does not by itself mean that attribute is in the object’s own `__dict__`.

[PDF · Python notes · pp. 35–39 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=36)

> <sub>Reading path　<strong>Objects and namespaces</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-cpython/lookup-paths" title="CPython · Does LEGB apply to attribute lookup? Why does c1.wheel shadow Car.wheel?">Lookup and shadowing</a></sub>

<a name="en-lookup-paths"></a>

### 02　Does LEGB apply to attribute lookup? Why does c1.wheel shadow Car.wheel?

Inside an ordinary function, a bare name follows LEGB lookup through the local scope, enclosing function scopes, the module globals and the built-ins.

Attribute lookup depends on the object type, its instance attributes, inheritance and descriptors. It does not directly follow LEGB.

Page 39 illustrates shadowing with Car.wheel. The class attribute starts at 4, which is also what c1.wheel reads before an instance attribute is added. Assigning 8 to c1.wheel leaves Car.wheel at 4. After Car.wheel changes to 6, c1.wheel still reads 8 while c2.wheel reads 6.

[PDF · Python notes · pp. 21–22, 36–39 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=37)

<a name="en-binding-life"></a>

### 03　After a = b, when is a change visible through both names, and when is it not?

Pages 45–46 compare how Python, Java and C++ handle assignment and shared changes. In the Python diagram a = b binds both names to the same object.

A mutable object such as a list, dictionary or set can be changed in place, and both names see that change. With an int, float, string or tuple, a variable can still be assigned a new value. Rebinding that name leaves the other binding in place.

Page 15 compares lis.reverse(), which reverses a list in place, with s = s[::-1], which rebinds a string variable. Page 16 adds that a tuple has fixed slots while an object referenced by a slot may itself be mutable.

In Java, assignment of a primitive copies a value. Assignment of a reference can leave two variables referring to one object, much like Python name binding. In C++ ordinary assignment typically copies a value, pointer assignment copies an address and a reference aliases an existing object. A pointer can be redirected, while a reference cannot be rebound.

The note at the bottom of the diagram separates object immutability from the ability to reassign a variable.

[PDF · Python notes · pp. 15–16, 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=46)

<a name="en-cycles"></a>

### 04　Why does CPython need cyclic garbage collection as well as reference counting?

On page 35 the CPython diagram shows objects normally allocated on the heap and execution frames managing function calls. Its summary reads “variable → reference → object”. Names refer to objects, and function frames maintain references for local variables. Reference counting records how many references an object has. Once the count reaches zero, the object is usually released.

A cycle can become unreachable from outside while its members still hold references to one another. Their counts may never reach zero. The notes assign complementary roles to the two mechanisms. Reference counting releases most objects promptly, and cyclic GC handles unreachable cycles.

[PDF · Python notes · p. 35 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=35)

<a name="en-module-entry"></a>

### 05　Why put app.run under if `__name__` == "`__main__`"? What changes when a module is imported?

Page 27 of the Python notes compares two ways to load test.py. When run directly, its `__name__` is `__main__`. With import test, the initial import still runs the top-level statements, but `__name__` is test and the entry condition is false.

Pages 29–33 discuss a related distinction. The statement import utils binds utils in the caller. The statement from utils import my_fun binds my_fun directly. Those forms determine which names the caller uses. The entry guard determines whether the startup code runs.

Figure 5.8 and the appendix of the housing project use the same guard. The call app.run(debug=True, port=9999) is inside if `__name__` == "`__main__`" and runs when the file is executed directly.

[PDF · Python notes · pp. 25–33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · Housing project · excerpts · original pp. 80, 106 ↗](../papers/housing-excerpts.pdf#page=28)

<a name="en-traceback"></a>

### 06　If exceptions propagate outward, why does the traceback print the most recent call last?

Pages 39–40 begin with exception handling. A matching except clause can handle an exception. An unhandled exception continues outward, and raise can propagate a caught exception again.

As the exception propagates, each call contributes its frame and the location to the exception’s `__traceback__`. The notes highlight insertion at the head of the chain. The outer frames are recorded later and placed at the front.

If the exception remains unhandled, printing from the head gives the earliest call first and the most recent call last. The notes also distinguish the tildes marking the relevant expression from the carets pointing to the part that raised the exception.

[PDF · Python notes · pp. 35, 39–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=40)

---

#### Further reading

<a name="en-comprehension-rom"></a>

### 07　For the character 山, why does Python write 291d for code 4129 while the glyph ROM reads address 0xECC?

Separate row 41 from column 29. Read the comprehension on page 9 of the hardware lab from the inside out. x is an input token, i its integer value, j the hexadecimal string with 0x and k the digits after removing that prefix. The outer expression pads short results. Decimal 41 becomes 29 in hex and decimal 29 becomes 1d.

A separate loop starts at i = 0, appends input_hex_list[i] + input_hex_list[i+1] and advances by two entries each time. In load_file.txt, 291d is the first entry under v2.0 raw.

Page 14 of the Python notes describes a list comprehension as a way to generate a list according to a rule. Page 37 adds that a comprehension’s loop variable usually stays within the comprehension.

The file stores the two codes. The glyph ROM needs a zero-based position. With 94 positions per row, the circuit computes (0x29 − 0x1) × 0x5e + (0x1d − 0x1) = 0xeb0 + 0x1c = 0xecc, or 3788 in decimal. Pages 7–10 show eight ROMs reading the same address to form the dot pattern for 山.

[PDF · Python notes · pp. 6–7, 12–15, 35–37 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=37)

[PDF · Computer organization lab · pp. 6–10 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E8%AE%A1%E7%BB%84%E5%B0%8F%E5%AE%9E%E9%AA%8C.pdf#page=9)
