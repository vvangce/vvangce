<a name="zh"></a>

← [开发实践](../README.md#development)　/　运行与调试　·　[EN](#en)

## Python 调试

《Python 笔记》从异常的捕获讲到异常的传递，特别记录了 `__traceback__` 的头插法和精细错误标记。房价项目的 Flask 入口中也设置了 debug=True。

<a name="zh-module-entry"></a>

### 01　为什么要把 app.run 写在 if `__name__` == "`__main__`" 下面？直接运行和作为模块导入有什么区别？

第 27 页以 test.py 为例。直接运行当前文件时，`__name__` 的值为 "`__main__`"。被其他模块导入时，执行 import test，截图中 test.py 内的 `__name__` 为 "test"。

为什么常与 if 搭配使用？因为 import 模块时，模块中的顶层代码也会执行。将测试代码、演示代码或程序入口代码放到 if `__name__` == "`__main__`" 下面，可以防止作为导入模块导入时自动执行测试代码。

第 29–33 页还讨论了导入后，哪些名字会加入当前模块的命名空间。import utils 加入的是 utils。from utils import my_fun 则先通过 from 定位到一个命名空间，再从这个命名空间里取出一个更具体的名字 my_fun，直接绑定到当前模块命名空间。

房价项目的图 5.8 和附录也用了这个入口判断。app.run(debug=True, port=9999) 写在 if `__name__` == "`__main__`" 下面，直接运行文件时才执行这行启动代码。

[PDF · Python 笔记 · 第 25–33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · 毕业设计 · 技术节选 · 原第 80、106 页 ↗](../papers/housing-excerpts.pdf#page=28)

<a name="zh-traceback"></a>

### 02　异常是由内向外层层上报的，为什么打印的调用链却是 most recent call last？

先看异常的捕获。程序运行中出现异常，可以使用 try…except 捕获。进入 except 之后，程序可以正常退出 except，继续执行后面的代码。异常若被捕获，需要使用 raise 才会重新向外传播。

再看异常的传递。异常抛出后会层层上报，异常传播会记录当前栈帧和异常位置到异常对象的 `__traceback__`。若最外层函数最终未捕获异常，会打印从最初调用到最近调用的完整函数调用链。

这里为什么是 most recent call last？异常传播过程中，Python 会逐层记录执行帧，并将新的 traceback 节点插入链表头部（头插法）。如此打印时，从头到尾遍历节点即是 most recent call last 链条。

第 40 页还记录了精细错误标记。~~~~ 标记与当前异常相关的表达式范围，^^^^ 进一步标记表达式中实际执行并导致异常的位置。

[PDF · Python 笔记 · 第 35、39–40 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=40)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Run & debug　·　[简中](#zh)

## Python debugging

The Python notes follow exception propagation, the insertion of frames at the head of `__traceback__` and the markers under a failing expression. The Flask project also sets debug=True at its entry point.

<a name="en-module-entry"></a>

### 01　Why put app.run under if `__name__` == "`__main__`"? What changes when a module is imported?

Page 27 of the Python notes compares two ways to load test.py. When run directly, its `__name__` is `__main__`. With import test, the initial import still runs the top-level statements, but `__name__` is test and the entry condition is false.

Pages 29–33 discuss a related distinction. The statement import utils binds utils in the caller. The statement from utils import my_fun binds my_fun directly. Those forms determine which names the caller uses. The entry guard determines whether the startup code runs.

Figure 5.8 and the appendix of the housing project use the same guard. The call app.run(debug=True, port=9999) is inside if `__name__` == "`__main__`" and runs when the file is executed directly.

[PDF · Python notes · pp. 25–33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · Housing project · excerpts · original pp. 80, 106 ↗](../papers/housing-excerpts.pdf#page=28)

<a name="en-traceback"></a>

### 02　If exceptions propagate outward, why does the traceback print the most recent call last?

Pages 39–40 begin with exception handling. A matching except clause can handle an exception. An unhandled exception continues outward, and raise can propagate a caught exception again.

As the exception propagates, each call contributes its frame and the location to the exception’s `__traceback__`. The notes highlight insertion at the head of the chain. The outer frames are recorded later and placed at the front.

If the exception remains unhandled, printing from the head gives the earliest call first and the most recent call last. The notes also distinguish the tildes marking the relevant expression from the carets pointing to the part that raised the exception.

[PDF · Python notes · pp. 35, 39–40 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=40)
