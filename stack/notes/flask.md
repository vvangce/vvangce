<a name="zh"></a>

← [开发实践](../README.md#development)　/　后端开发　·　[EN](#en)

## Flask

房价预测系统基于 Flask 搭建 Web 服务器。后端既要响应页面跳转请求，又要提取表单参数、查询经纬度、调用估价模型，并通过 session 在两个模块之间传递数据。

<details>
<summary>问题目录 · 共 19 问</summary>

- [同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？](#zh-http-route)
- [点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？](#zh-click-serialize)
- [房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？](#zh-form-values)
- [用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？](#zh-form-features)
- [用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？](#zh-location)
- [预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？](#zh-ajax-price)
- [房价预测和投资建议分别对应 /predict 和 /aigc 两个路由，如何通过 session 实现跨页面的参数传递？](#zh-session-handoff)
- [未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？](#zh-empty-session)
- [session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？](#zh-template-context)
- [为什么要把 app.run 写在 if `__name__` == "`__main__`" 下面？直接运行和作为模块导入有什么区别？](#zh-module-entry)
- [将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？](#zh-test-address)
- [同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？](#zh-template-or-callback)
- [如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？](#zh-navigation-shell)
- [点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？](#zh-two-updates)
- [爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？](#zh-dataset-database)
- [如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？](#zh-home-map)
- [家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？](#zh-home-reverse)
- [既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？](#zh-relay-webhook)
- [家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？](#zh-overlay-services)

</details>

<a name="zh-http-route"></a>

### 01　同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？

后端首先要进行的就是 Flask 设计。前端设置了 AJAX 触发条件，需要设计一个后端函数来响应。此外，其他前端的页面请求（超链接）也需要设计不同的后端函数来响应。

图 5.8 中一共定义了五个主要路由，涵盖起始页、欢迎页、预测页、AIGC 页的页面跳转及核心业务逻辑处理。第 79 页写道，「每个路由函数通过 @app.route() 装饰器绑定到对应的 URL，并设置请求方法」。具体看图 5.8，根路径写的是 @app.route('/')，而 /predict 出现了两次，一处指定 GET，另一处指定 POST。

点击左侧导航栏中的「房价预测」，浏览器发起 GET /predict 请求。对应的路由函数为 pre_pg，通过 render_template 返回 predict.html，用户可以在该页面填写房屋信息。

点击「一键预测」后，前端通过 AJAX 发起 POST /predict 请求。此时执行的是 get_parameter 函数，负责提取表单参数、补全经纬度、构造特征并调用估价模型，最后通过 price 字段返回预测结果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80、106 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>/predict 的 GET 和 POST</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/ajax-price" title="AJAX · 预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？">预测结果的返回与展示</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-click-serialize"></a>

### 02　点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？

图 5.6 中，按钮的 id 为 submit，建筑面积输入框的 name 为 s，表单下方 h1 标签的 id 为 price。前端通过 id 定位按钮和结果标签，提交给后端的键值对则使用表单控件的 name。

首先通过 JavaScript 和 jQuery 绑定点击事件，触发一个 AJAX 异步请求。该请求会将整个表单通过 serialize() 方法序列化成键值对数据。例如图 5.13 中的建筑面积为 90，对应的输入框 name 为 s。楼盘名称、楼层层数和建成年代分别对应 buildings_name、total_floor 和 build_time。

AJAX 以 POST 方式将数据提交至 Flask 的 /predict 路由。后端通过 request.values.get("s") 获取建筑面积并通过 float 转换为数值。对于房屋朝向等多选项，则通过 getlist() 获取。

[PDF · 毕业设计 · 技术节选 · 原第 70–71、76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>表单序列化与参数提取</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

<a name="zh-form-values"></a>

### 03　房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？

图 5.13 中，房屋朝向同时勾选了东和南。前端通过 serialize() 方法将整个表单序列化成键值对数据，再以 POST 请求方式提交给后端的 /predict 路由处理。

在提取用户输入时，采用 request.values.get() 方法获取单选和文本框数据，配合 request.values.getlist() 获取多选项如「房屋朝向」。

再看图 5.8 的代码。通过 request.values.getlist("orientation") 取得多选的朝向，使用 for 循环逐项取出，并通过 f-string 定位到各特征列，将相应列置为 1.0。

对照图 5.13 勾选的两项，分别对应「房屋朝向_东」和「房屋朝向_南」。图 5.8 的列名中，「房屋朝向_东南」又是单独的一列。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>get 与 getlist</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-features" title="Flask · 用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？">模型输入参数的处理</a></sub>

<a name="zh-form-features"></a>

### 04　用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？

由于模型输入参数的格式要求与用户填写的内容存在一定差异，系统后端需要对这些原始参数进行加工处理。图 5.8 的 get_parameter 函数首先初始化一个包含所有模型所需特征的 DataFrame，并全部置零，目的是统一输入结构，避免缺失特征影响模型预测。

建筑面积、建成年代、楼层层数通过 float 进行数值转换。对于户型，第 71 页举例将「3室1厅1厨1卫」分解成独立字段。图 5.8 分别通过 [:1]、[2:3]、[4:5]、[6:7] 对 house_room 进行字符串切片，提取室、厅、厨、卫的数量。第 84 页实际填写的户型是「3室2厅1厨1卫」。

在处理分类变量时，使用独热编码（One-Hot），通过 f-string 精确定位到各特征列，将相应列置为 1。地理位置则通过调用 get_location() 获取经纬度信息。

《Python 笔记》中还单独介绍了 DataFrame 的列索引，即列标签。图 5.8 中的 columns=col 就是按模型训练时的特征结构指定各列的名称。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、79–80、83–84 页 ↗](../papers/housing-excerpts.pdf#page=17)

[PDF · Python 笔记 · 第 57–59 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=57)

> <sub>思考链　<strong>模型输入参数的处理</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/location" title="MySQL · 用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？">楼盘名称与经纬度的映射</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/test-address" title="MySQL · 将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？">预测实证分析</a></sub>

<a name="zh-location"></a>

### 05　用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？

这个功能的设计初衷在于，用户通过表单输入楼盘名称等基本信息，但用户并不会直接提供房产经纬度等精准地理数据。这时，数据库的任务就是通过楼盘名称，自动检索对应的经度和纬度信息，为模型补全关键数值特征。

图 5.8 中，Flask 通过 request.values.get("buildings_name") 获取用户输入的楼盘名称。调用的 get_location() 函数本质上封装了一个数据库查询操作。查询语句为 select * from house.location where 楼盘名称=%s，通过调用 query(sql, name) 执行该语句。

图中 x["经度"] 取 get_location() 返回结果的 [0]，x["纬度"] 取 [1]。这个过程完成了用户输入的「楼盘名称」向「经度」和「纬度」的映射。两个特征将填充模型预测所需特征的空缺。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、79–80、83、95 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>楼盘名称与经纬度的映射</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/test-address" title="MySQL · 将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？">预测实证分析</a></sub>

<a name="zh-ajax-price"></a>

### 06　预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？

第 83 页讲的是 Flask 与模型的交互。图 5.12 中，predict(x) 加载先前训练好的、保存在本地 static/models 目录下的模型。调用 model.predict(x)[0] 对用户输入的特征数据进行预测，并返回第一个也是唯一一个预测结果。

模型给出价格后返回到 Flask 出口，图 5.8 中以字典形式 {"price": predict(x)} 返回给前端。

再回到图 5.6。前端脚本中通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。$("#price") 定位到表单下方 id 为 price 的 h1 标签，将「你的这套房子目前预测价值」和预测价格、单位「万元」显示在这里。

同一段代码中还写了 error 回调，请求失败时提示「连接服务器失败」。

[PDF · 毕业设计 · 技术节选 · 原第 71–73、76–77、79–80、83 页 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>思考链　<strong>预测结果的返回与展示</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-session-handoff"></a>

### 07　房价预测和投资建议分别对应 /predict 和 /aigc 两个路由，如何通过 session 实现跨页面的参数传递？

房价预测与 AIGC 作为两个相对独立但业务逻辑紧密相关的模块，分别对应后端的 /predict 路由与 /aigc 路由。完成房价预测后，后面的投资建议模块还需要用到前面得到的楼盘名称和预测价格。

第 5 章中，/predict 直接返回 {"price": predict(x)}。再看第 6 章图 6.2，先在 /predict 中设定 session。用 session["last_price"] = predict(x) 保存预测价格，用 session["buildings_name"] = request.values.get("buildings_name") 保存楼盘名称。返回给前端的 price 取自 session["last_price"]。

在 /aigc 路由中，使用 /predict 路由中设定的 session。通过 session.get("last_price") 和 session.get("buildings_name") 即可直接获取前一步中存储的预测价格与楼盘名称，无须前端额外传递。

在这次用户会话中，session 状态一直保留，直至用户下一次在 /predict 中提交表单。

[PDF · 毕业设计 · 技术节选 · 原第 79–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>思考链　<strong>使用 session 进行参数传递</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-session/empty-session" title="会话管理 · 未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？">未进行价格预测的情况</a></sub>

<a name="zh-empty-session"></a>

### 08　未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？

从左侧导航栏跳转到 aigc.html 时，分为已完成房价预测和未完成房价预测两种情况。

先看图 6.2 中 /aigc 对应的 GET 路由。通过 session.get("last_price") 和 session.get("buildings_name") 分别获取预测价格和楼盘名称，接下来判断 price is None。

在未完成房价预测的情况下，price 为空。此时将会返回「还没有进行过价格预测。」这段纯文本。

在完成房价预测的情况下，继续执行后面的语句，最后通过 render_template 将相应的变量传递给 aigc.html。图 6.6 展示的就是完成房价预测后，从左侧导航栏跳转到该页面的视觉效果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="zh-template-context"></a>

### 09　session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？

再看 /aigc GET 的 Flask 路由函数。前面使用 buildings_name = session.get("buildings_name") 获取楼盘名称，最后一句为 render_template("aigc.html", result=result, price=price, name=buildings_name)。

Flask 会查找名为 aigc.html 的模板文件，随后会将函数中以关键字形式传入的变量（这里是 result、price 和 name）传递给模板引擎 Jinja2。

其中 name=buildings_name，传递给模板的变量名为 name，对应的值才是前面取得的楼盘名称。因此，图 6.5 在 aigc.html 中用 {{ name }} 展示楼盘名称。

Jinja2 会自动将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。图 6.6 展示了最终效果。

[PDF · 毕业设计 · 技术节选 · 原第 88、90、92–93、106 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>向 Jinja2 模板传递变量</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-module-entry"></a>

### 10　为什么要把 app.run 写在 if `__name__` == "`__main__`" 下面？直接运行和作为模块导入有什么区别？

第 27 页以 test.py 为例。直接运行当前文件时，`__name__` 的值为 "`__main__`"。被其他模块导入时，执行 import test，截图中 test.py 内的 `__name__` 为 "test"。

为什么常与 if 搭配使用？因为 import 模块时，模块中的顶层代码也会执行。将测试代码、演示代码或程序入口代码放到 if `__name__` == "`__main__`" 下面，可以防止作为导入模块导入时自动执行测试代码。

第 29–33 页还讨论了导入后，哪些名字会加入当前模块的命名空间。import utils 加入的是 utils。from utils import my_fun 则先通过 from 定位到一个命名空间，再从这个命名空间里取出一个更具体的名字 my_fun，直接绑定到当前模块命名空间。

房价项目的图 5.8 和附录也用了这个入口判断。app.run(debug=True, port=9999) 写在 if `__name__` == "`__main__`" 下面，直接运行文件时才执行这行启动代码。

[PDF · Python 笔记 · 第 25–33 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · 毕业设计 · 技术节选 · 原第 80、106 页 ↗](../papers/housing-excerpts.pdf#page=28)

---

#### 延伸阅读

<a name="zh-test-address"></a>

### 11　将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？

第 86 页的「预测实证分析」中，我们尝试更改楼盘名称为「擂鼓石大街 466 号」（岱宗山居）。经查地图，此房源临近泰山风景区、泰山学院等，周边配套完善。文中据此提出，该地段的二手房预测价格应该显著高于城市平均水平，下面来验证测试。

根据文中资料，岱宗山居多数房源建筑面积为 90–120 平方米。此次设定建筑面积为 100 平方米，户型为 2 室 2 厅 1 厨 1 卫，建筑总层数为 5 层，朝向选择南和北。介绍楼盘情况时写的建成年代为 2011 年，图 5.15 的表单中实际填写的是 2022 年。

楼盘名称通过 get_location() 映射为经纬度，再作为特征输入模型。第 87 页写的是「最终预测价格为 181.38 万元」。文中认为该地段的房价显著高于城市平均水平，并进一步讨论了将地理特征纳入建模流程的意义。

[PDF · 毕业设计 · 技术节选 · 原第 72–73、80、83、86–87 页 ↗](../papers/housing-excerpts.pdf#page=21)

<a name="zh-template-or-callback"></a>

### 12　同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？

在 predict.html 中，用户填写完房屋信息后，点击「一键预测」，前端通过 AJAX 异步提交表单。预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容，从而在无需刷新整个页面的前提下，将房价预测结果展示给用户。

在 aigc.html 中，使用的是前面 /predict 路由中设定的 session。Flask 获取楼盘名称和预测价格，再通过 render_template 将 result、price 和 name 传递给模板引擎 Jinja2。

Jinja2 将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>AJAX 回调与模板渲染</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-context" title="Jinja2 · session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？">向 Jinja2 模板传递变量</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-navigation-shell"></a>

### 13　如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？

起始页左端为导航栏，上端和下端为预留，主要内容在中间展示。在这个需求下，一个完整的起始页包含两个 HTML 文件，一个是框架的 index.html，另一个则是展示起始页详细内容的 welcome.html。

图 5.3 在 index.html 中实现左侧导航页跳转和前端局部刷新。左侧使用 layui-side、layui-nav-tree 等设置导航栏，两个超链接的 target 均为 index，href 分别为 /predict 和 /aigc。

对于主要内容仅在中间模块展示的实现，在网页主体区域嵌入一个 name="index" 的 iframe 内联框架，加载 welcome.html 页面，并通过设置 width 和 height 为 100% 使其占满整个内容区域。

配合前面的 target="index"，点击导航菜单项时，就可以将对应页面加载到该 iframe 中，不影响其余页面结构。对照图 5.5 和图 5.7，右侧由欢迎页变为房价预测表单，左侧仍为导航栏。

[PDF · 毕业设计 · 技术节选 · 原第 73–75、78–80 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>左侧导航页跳转</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-browser/two-updates" title="浏览器 · 点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？">iframe 与 AJAX 的局部刷新</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-two-updates"></a>

### 14　点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？

图 5.7 是经左侧导航栏跳转的局部刷新的预测页面。点击「房价预测」这个超链接，浏览器发起 GET /predict 请求。配合 target="index" 与 name="index"，将对应的 predict.html 加载到右侧的 iframe 中，跳转页面仅对中间模块进行刷新，不影响其余页面结构。

再看预测页面内部。用户填写完房屋信息，点击「一键预测」，通过 JavaScript 和 jQuery 绑定的点击事件触发 AJAX 异步请求，以 POST 方式将表单提交至 /predict。

预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。图 5.6 中更新的是表单下方 id 为 price 的 h1 标签。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>iframe 与 AJAX 的局部刷新</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-dataset-database"></a>

### 15　爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？

第 14 页「数据爬取和存储」中，先将提取的每套房源数据按行写入 CSV 文件，使用现代化工具 DataGrip 将 CSV 数据存储至 MySQL 数据库。第 33 页「数据清洗」中演示的则是通过 pandas 直接读入 CSV 文件、进行行去重，再将结果保存为 lianjia_data.csv。

再看第 5 章「估价模型的本地部署和应用」。用户通过前端输入楼盘名、面积、房间数等信息，但用户并不会直接提供房产经纬度等精准地理数据。

这时，数据库的任务就是通过楼盘名称，自动检索对应的经度和纬度信息，为模型补全关键数值特征。图 5.8 中调用的 get_location() 函数，本质上封装了一个数据库查询操作。

[PDF · 毕业设计 · 技术节选 · 原第 13–14、16、31–33、70–72、80 页 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>思考链　<strong>数据爬取与存储</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/location" title="MySQL · 用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？">楼盘名称与经纬度的映射</a></sub>

<a name="zh-home-map"></a>

### 16　如何通过目的端口映射（DNAT），让 GitHub 访问家庭主机上的 Flask 服务？

既然外部服务器无法访问内网主机的原因之一是路由器缺少相应的 DNAT 规则，那么最直接的解决方式就是手动配置该规则。

假设家庭电脑上的 Flask 服务监听 5000 端口，家庭路由器的公网地址为 203.0.113.10。在家庭路由器上配置如下端口映射关系。

203.0.113.10:8080 → 192.168.1.100:5000

此时，GitHub 即可通过访问家庭路由器的公网地址，间接访问家庭电脑上的 Flask 服务。GitHub 访问公网 8080 端口，路由器根据 DNAT 规则转换目的地址，将请求转发至内网 5000 端口。Flask 返回响应，路由器进行地址转换并转发响应。

这种方式通常要求家庭路由器具有公网 IPv4 地址，用户具有路由器的配置权限，防火墙允许相应的入站连接。

[PDF · 由 SSH 引发的思考 · 第 45–46 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>思考链　<strong>目的端口映射（DNAT）</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-cgnat/carrier-boundary" title="CGNAT · 如果家庭网络处于运营商级 NAT（CGNAT）之后，为何只配置家庭路由器的端口映射还不够？">运营商级 NAT</a></sub>

<a name="zh-home-reverse"></a>

### 17　家庭路由器没有公网 IP 地址，或无法配置 DNAT 规则，能否利用内网主机主动访问外部服务器的能力实现内网穿透？

由于 TCP 具有全双工通信特性，内网主机主动建立连接后，外部服务器同样可以通过已有连接向内网主机发送数据。SSH 反向隧道正是利用了这一特性。

假设家庭电脑运行着一个 Flask 服务，远程服务器需要访问该服务，并且家庭电脑具有远程服务器的 SSH 登录及端口转发权限。

家庭电脑主动向远程服务器建立 SSH 连接，并请求远程服务器监听本机的 8080 端口，将该端口接收到的流量转发至家庭电脑的 5000 端口。

此时，远程服务器上的应用程序只需要访问 `http://127.0.0.1:8080`，即可间接访问家庭电脑上的 `http://127.0.0.1:5000`。虽然两个地址均为 127.0.0.1，但它们分别属于两台不同的主机。

从远程服务器上的应用程序视角来看，它访问的是本地端口，而实际提供服务的程序却运行在另一台内网主机上。回到 GitHub Webhook 的场景，还需要考虑 GitHub 是否允许相应的端口转发操作。

[PDF · 由 SSH 引发的思考 · 第 45–48 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>思考链　<strong>SSH 反向隧道</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-reverse-forwarding/git-ssh-service" title="SSH 反向端口转发 · GitHub 支持通过 SSH 操作 Git 仓库，能否直接和 GitHub 建立 SSH 反向隧道来接收 Webhook？">SSH 反向隧道的局限性</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-public-relay/relay-webhook" title="公网中继 · 既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？">公网服务器中继</a></sub>

<a name="zh-relay-webhook"></a>

### 18　既然 NAT 通常允许内网主机主动访问外部服务器，能否让通信双方均作为连接的主动发起方？

以家庭电脑接收 GitHub Webhook 请求为例。由于家庭电脑无法直接与 GitHub 建立 SSH 反向隧道，而 GitHub 又无法直接访问家庭电脑，因此可以引入一台具有公网 IP 地址的 Azure 服务器作为中继节点。

家庭电脑可以与自己具有管理权限的 Azure 服务器建立 SSH 反向隧道，并将 GitHub 的 Webhook 回调地址设置为 Azure 服务器提供的公网访问地址。

从第 49 页的时序图来看，家庭电脑主动向 Azure 服务器建立 SSH 连接。检测到 Push 事件后，GitHub 主动向 Azure 服务器建立 TCP 连接并发送 HTTP 请求。Azure 服务器负责在两条连接之间转发流量。

从 GitHub 的视角来看，它访问的是 Azure 的公网地址，而实际处理 Webhook 请求的是家庭电脑上的 Flask 服务。引入第三方公网中继服务器后，家庭电脑无须获得 GitHub 的 SSH 端口转发权限，GitHub 也无须改变原有的 Webhook 通信机制。

[PDF · 由 SSH 引发的思考 · 第 48–49 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="zh-overlay-services"></a>

### 19　家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？

前面介绍的各种技术主要解决两台主机或某项具体服务之间的通信问题。如果用户拥有多台分布在不同网络环境中的设备，希望它们之间能够像处于同一局域网中一样相互访问，那么逐一配置端口映射或建立隧道就显得较为繁琐。

虚拟组网是在已有物理网络之上构建一个逻辑网络，给不同网络环境中的主机分配虚拟 IP 地址。

按第 55 页的例子，家庭电脑的虚拟 IP 为 100.64.0.1，实验室电脑为 100.64.0.2，Azure 服务器为 100.64.0.3。

加入同一个虚拟网络后，访问家庭电脑的 Flask 服务使用 100.64.0.1:5000，远程登录实验室 Linux 主机使用 100.64.0.2:22，访问 Azure 上的 MySQL 服务使用 100.64.0.3:3306。

[PDF · 由 SSH 引发的思考 · 第 55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>思考链　<strong>虚拟组网与虚拟 IP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking/overlay-routes" title="虚拟组网 · 加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？">虚拟组网的底层通信方式</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Backend　·　[简中](#zh)

## Flask

The Flask backend serves pages, reads the prediction form, looks up coordinates and calls the model. A session carries the result to the investment advice page.

<details>
<summary>Contents · 19 questions</summary>

- [Why does /predict return an HTML page on one visit and a price on the next?](#en-http-route)
- [When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?](#en-click-serialize)
- [How does a single field named orientation carry both east and south into Flask?](#en-form-values)
- [Why does Flask build a full row of zeros to estimate the price of just one home?](#en-form-features)
- [How does Flask look up the longitude and latitude in MySQL from the development name?](#en-location)
- [How do p.price and #price in the AJAX callback relate, and where does the number come from?](#en-ajax-price)
- [How do /predict and /aigc use a Flask session to pass the estimated price and development name between pages?](#en-session-handoff)
- [What does the investment advice page show when there is no estimate in the session?](#en-empty-session)
- [Where does buildings_name in the session become name in the Jinja2 template?](#en-template-context)
- [Why put app.run under if `__name__` == "`__main__`"? What changes when a module is imported?](#en-module-entry)
- [How does the housing project use location in its Daizong Shanju test?](#en-test-address)
- [The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?](#en-template-or-callback)
- [Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?](#en-navigation-shell)
- [The menu and the prediction button both leave the window in place. Do they update it the same way?](#en-two-updates)
- [Why use MySQL if Selenium has already written the property data to CSV?](#en-dataset-database)
- [Why does a request to public port 8080 reach Flask on port 5000 at home?](#en-home-map)
- [Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?](#en-home-reverse)
- [GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?](#en-relay-webhook)
- [Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?](#en-overlay-services)

</details>

<a name="en-http-route"></a>

### 01　Why does /predict return an HTML page on one visit and a price on the next?

Figure 5.8 shows four page routes for the index, welcome, prediction and analysis pages, plus a handler for the submitted data. The root route is written as @app.route('/'). Two other decorators use /predict, one for GET and one for POST.

Compare the menu on page 74, the script on page 77 and the routes on page 80. The menu links to /predict. Following it sends a GET. Flask calls pre_pg, which renders predict.html, giving the browser a complete form.

The button sends another request to /predict, this time with POST. Flask calls get_parameter, which reads the fields, fills in the coordinates, runs the prediction and returns the result under price to the page script.

The path and the HTTP method together explain whether to expect an HTML document or a price.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80, 106 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>GET and POST on /predict</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/ajax-price" title="AJAX · How do p.price and #price in the AJAX callback relate, and where does the number come from?">Displaying the estimate</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-click-serialize"></a>

### 02　When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?

Figure 5.6 uses three different names. The button has id submit. The area input has name s. The result area has id price. The two IDs let the script find elements, while the field name travels with the data.

The jQuery click handler finds the form and calls serialize(). The value 90 in figure 5.13 is the entry in the area field named s. The development, floor count and construction year use buildings_name, total_floor and build_time.

AJAX sends those pairs in a POST to /predict. In figure 5.8 Flask reads the string through request.values.get("s") and converts it to a number. For the multiple selections under orientation, the handler calls request.values.getlist("orientation").

[PDF · Housing project · excerpts · original pp. 70–71, 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Serializing the form</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>

<a name="en-form-values"></a>

### 03　How does a single field named orientation carry both east and south into Flask?

In Figure 5.13, both east and south are checked. The front end uses serialize() on the form and submits the key-value pairs to /predict by POST.

On pages 79–80, Flask uses request.values.get() for text fields and single choices, and request.values.getlist("orientation") for the selected directions. A loop uses each value in an f-string to select the corresponding column and set it to 1.0.

The two selections correspond to 房屋朝向_东 and 房屋朝向_南. Figure 5.8 lists 房屋朝向_东南 as a separate column.

[PDF · Housing project · excerpts · original pp. 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>get and getlist</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-features" title="Flask · Why does Flask build a full row of zeros to estimate the price of just one home?">Preparing model inputs</a></sub>

<a name="en-form-features"></a>

### 04　Why does Flask build a full row of zeros to estimate the price of just one home?

Page 71 explains the difference between a form and the model input. One property becomes a single row of named features. Figure 5.8 lists the columns and builds a one-row DataFrame from zeros. Pages 57–59 of the Python notes also cover column labels and selecting columns by name.

The code converts floor area, construction year and the number of floors to numbers. The example 3室1厅1厨1卫 gives separate room, living room, kitchen and bathroom counts. In Figure 5.8 the slices [:1], [2:3], [4:5] and [6:7] select the first, third, fifth and seventh characters. The form in figure 5.13 shows 3室2厅1厨1卫 for the actual test.

The code uses f-strings to choose the one-hot columns for floor level, renovation and orientation and sets the selected columns to 1. The remaining indicators stay at 0. Longitude and latitude have no form controls. The application looks them up using the development name.

[PDF · Housing project · excerpts · original pp. 70–73, 79–80, 83–84 ↗](../papers/housing-excerpts.pdf#page=17)

[PDF · Python notes · pp. 57–59 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=57)

> <sub>Reading path　<strong>Preparing model inputs</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/location" title="MySQL · How does Flask look up the longitude and latitude in MySQL from the development name?">Mapping a name to coordinates</a> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/test-address" title="MySQL · How does the housing project use location in its Daizong Shanju test?">The Daizong Shanju test</a></sub>

<a name="en-location"></a>

### 05　How does Flask look up the longitude and latitude in MySQL from the development name?

The form asks for the development name. The model needs longitude and latitude, so the application stores the mapping in MySQL.

Figure 5.8 reads the name with request.values.get("buildings_name"). On page 80, get_location() uses the statement select * from house.location where 楼盘名称=%s. The call query(sql, name) supplies the name.

Figure 5.8 uses [0] of the pair returned by get_location() for longitude and [1] for latitude. Once the feature row is complete, it calls predict(x).

[PDF · Housing project · excerpts · original pp. 70–73, 79–80, 83, 95 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>Mapping a name to coordinates</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/test-address" title="MySQL · How does the housing project use location in its Daizong Shanju test?">The Daizong Shanju test</a></sub>

<a name="en-ajax-price"></a>

### 06　How do p.price and #price in the AJAX callback relate, and where does the number come from?

Read back from the model. In figure 5.12 predict(x) loads the saved model from static/models, passes one row to model.predict(x) and selects that row’s result with [0]. The view on page 80 returns the number under the key price.

In figure 5.6 success(p) runs in the browser. The argument p holds the response object, so p.price reads the number. The jQuery selector #price locates the empty h1 below the form. The callback writes the number there with a caption and the unit 万元, ten thousand yuan.

The error callback in the same figure displays “连接服务器失败” when the request fails.

[PDF · Housing project · excerpts · original pp. 71–73, 76–77, 79–80, 83 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>Reading path　<strong>Displaying the estimate</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-session-handoff"></a>

### 07　How do /predict and /aigc use a Flask session to pass the estimated price and development name between pages?

The basic handler on page 80 sends predict(x) straight back under price. Pages 88–90 add a requirement. A later request also needs the development name and estimate from this submission.

In figure 6.2, /predict stores the estimate as last_price in the session and the name as buildings_name. It then returns the same saved estimate under price so the prediction page can display it immediately.

The sidebar later sends a separate GET /aigc. Its handler reads those two keys from the current session to prepare the analysis page. Each subsequent prediction updates the pair, so the page uses the latest estimate.

[PDF · Housing project · excerpts · original pp. 79–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>Reading path　<strong>Sharing data through session</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-session/empty-session" title="Session management · What does the investment advice page show when there is no estimate in the session?">Before the first estimate</a></sub>

<a name="en-empty-session"></a>

### 08　What does the investment advice page show when there is no estimate in the session?

The sidebar link is available from the start. A first visit to /aigc can arrive before the session contains last_price. The handler on page 90 reads the price and the development with session.get, then explicitly checks price is None.

If the price is absent, the handler immediately returns a short message that no prediction has been made. The text shown in the code is “还没有进行过价格预测。”

With a saved estimate, the handler continues to rendering. Page 93 describes the empty case in prose. Figure 6.6 shows the populated page.

[PDF · Housing project · excerpts · original pp. 73–74, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="en-template-context"></a>

### 09　Where does buildings_name in the session become name in the Jinja2 template?

Follow the development from page 90 to page 92. The view reads buildings_name from the session into a local variable of the same name. In render_template, the argument name=buildings_name takes the value on the right and exposes it under the template name on the left.

That lets aigc.html display the development with {{ name }}. The estimate and analysis text follow the same path as price and result. The appendix on page 106 preserves the call, while page 93 shows the three values in the rendered page.

The browser receives populated HTML.

[PDF · Housing project · excerpts · original pp. 88, 90, 92–93, 106 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>Passing variables to Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-module-entry"></a>

### 10　Why put app.run under if `__name__` == "`__main__`"? What changes when a module is imported?

Page 27 of the Python notes compares two ways to load test.py. When run directly, its `__name__` is `__main__`. With import test, the initial import still runs the top-level statements, but `__name__` is test and the entry condition is false.

Pages 29–33 discuss a related distinction. The statement import utils binds utils in the caller. The statement from utils import my_fun binds my_fun directly. Those forms determine which names the caller uses. The entry guard determines whether the startup code runs.

Figure 5.8 and the appendix of the housing project use the same guard. The call app.run(debug=True, port=9999) is inside if `__name__` == "`__main__`" and runs when the file is executed directly.

[PDF · Python notes · pp. 25–33 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=27)

[PDF · Housing project · excerpts · original pp. 80, 106 ↗](../papers/housing-excerpts.pdf#page=28)

---

#### Further reading

<a name="en-test-address"></a>

### 11　How does the housing project use location in its Daizong Shanju test?

On page 86, the report changes the property name to Daizong Shanju at 466 Leigushi Street. Its proximity to attractions and universities led to the expectation that the estimate would be above the city average.

The form supplies the property name, and get_location() maps it to longitude and latitude. The report describes typical floor areas of 90–120 m². Figure 5.15 uses 100 m², five floors, two bedrooms, two living rooms, one kitchen, one bathroom and south and north orientations. The description of the development gives 2011 as the construction year. The form in the figure shows 2022.

The estimate was about 1.8138 million yuan. On page 87 the author describes the result as above the city average and discusses the role of the location features.

[PDF · Housing project · excerpts · original pp. 72–73, 80, 83, 86–87 ↗](../papers/housing-excerpts.pdf#page=21)

<a name="en-template-or-callback"></a>

### 12　The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?

The form on page 77 submits through AJAX. When the estimate returns, the JavaScript success callback reads p.price and updates #price on the current page.

The analysis link requests a fresh page. Flask reads the session first, then Jinja2 renders the name, price and text into HTML. The first path updates an existing element in the browser. The second prepares the next document on the server.

[PDF · Housing project · excerpts · original pp. 76–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>AJAX callback and Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-context" title="Jinja2 · Where does buildings_name in the session become name in the Jinja2 template?">Passing variables to Jinja2</a> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-navigation-shell"></a>

### 13　Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?

Look for the two matching uses of index in figure 5.3. The layui-side and layui-nav-tree classes lay out the sidebar in index.html. The main area holds an iframe named index, initially showing the welcome page and sized to fill that area.

The links have /predict and /aigc as their destinations and both target the frame named index. The browser uses href to choose the address and target to find the frame that receives the response. The GET response replaces only the welcome page in that frame.

Compare pages 75 and 78. The form has replaced the slides, while the menu remains. Layui provides the layout. The matching link target and frame name determine where navigation lands.

[PDF · Housing project · excerpts · original pp. 73–75, 78–80 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>Navigation in the sidebar</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-browser/two-updates" title="Browser · The menu and the prediction button both leave the window in place. Do they update it the same way?">Updates with iframe and AJAX</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-two-updates"></a>

### 14　The menu and the prediction button both leave the window in place. Do they update it the same way?

The Layui shell stays visible when a menu link targets the iframe. The browser loads the GET response from /predict into that frame. A whole child document replaces the welcome page.

By the time the prediction button is clicked, the form is already loaded. jQuery sends it in an AJAX POST to the same path. The success callback reads p.price and updates only the element with id price. The first action replaces a child document. The second changes a node inside that document.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Updates with iframe and AJAX</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-dataset-database"></a>

### 15　Why use MySQL if Selenium has already written the property data to CSV?

Start with data preparation. Page 14 describes importing CSV data into MySQL through DataGrip. The deduplication example on pages 32–33 reads and writes CSV directly, saving the deduplicated rows in lianjia_data.csv.

At prediction time the form supplies a development name, while the model expects two coordinate columns. Pages 70–72 introduce a location table for that purpose. On page 80 get_location looks up the submitted name in MySQL, retrieving the location needed for this request.

The first stage preserves and cleans a batch of transactions. The second fills two missing inputs for one estimate.

[PDF · Housing project · excerpts · original pp. 13–14, 16, 31–33, 70–72, 80 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>Reading path　<strong>CSV and MySQL</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/location" title="MySQL · How does Flask look up the longitude and latitude in MySQL from the development name?">Mapping a name to coordinates</a></sub>

<a name="en-home-map"></a>

### 16　Why does a request to public port 8080 reach Flask on port 5000 at home?

Page 46 uses two concrete endpoints. GitHub addresses the home router at the example public endpoint 203.0.113.10:8080. A configured DNAT rule changes the destination to 192.168.1.100:5000, the Flask service on the home computer.

Flask replies, and the router translates the address and forwards the response to GitHub. The DNAT rule specifies which internal host and port should receive the incoming connection.

The example assumes a public IPv4 address on the home router, control over its mapping rules and a firewall that admits the connection.

[PDF · Reflections on SSH · pp. 45–46 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=46)

> <sub>Reading path　<strong>Mapping 8080 to 5000</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-cgnat/carrier-boundary" title="CGNAT · The home router maps 8080 to 5000. Why can carrier-grade NAT still stop the request from arriving?">Carrier-grade NAT</a></sub>

<a name="en-home-reverse"></a>

### 17　Both ends say localhost. Why does port 8080 on the remote host reach Flask on port 5000 at home?

A TCP connection is full duplex, allowing the remote server to send data over a connection the home computer opened. The home computer connects to an SSH server that permits forwarding, and the home gateway retains state for that outbound connection. The remote SSH service listens on its own port 8080.

When a program on the remote host visits localhost:8080, its request travels over the existing SSH connection. The client at home connects to its own localhost:5000 and carries the Flask response back. Each localhost belongs to a different machine.

Page 47 explains access by an application running on the remote host. In the GitHub Webhook example, the next question is whether the GitHub SSH service allows that kind of forwarding.

[PDF · Reflections on SSH · pp. 45–48 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=47)

> <sub>Reading path　<strong>Reverse forwarding</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-reverse-forwarding/git-ssh-service" title="Reverse SSH port forwarding · If Git pushes work over SSH, why can’t that same GitHub service forward callbacks to the developer’s computer?">GitHub forwarding limits</a> → <a href="https://vvangce.github.io/vvangce/#en-note-public-relay/relay-webhook" title="Public relay · GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?">Relaying a Webhook via Azure</a></sub>

<a name="en-relay-webhook"></a>

### 18　GitHub sends the webhook and Flask handles it at home. Which two connections meet on Azure?

Two connections are established at different times. First, the home computer initiates a reverse SSH tunnel to an Azure host the user controls. That host also has a public endpoint configured to accept callbacks. When a push occurs, GitHub connects to that endpoint and delivers the HTTP request.

Azure passes the request into the existing tunnel. Flask processes it at home and sends the response back through the tunnel. Azure then returns it to GitHub. GitHub sees a callback address on Azure, while the home router sees an SSH connection initiated from inside. The home computer does not need SSH forwarding permission on GitHub, and GitHub still delivers an ordinary Webhook request.

[PDF · Reflections on SSH · pp. 48–49 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=49)

<a name="en-overlay-services"></a>

### 19　Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?

The previous examples deal with two hosts or an individual service. With several devices on different physical networks, setting up mappings or tunnels one by one becomes cumbersome. The example on page 55 builds a logical network on top of those networks and assigns virtual IP addresses to the three hosts.

The home Flask service uses 100.64.0.1:5000, the lab Linux login uses 100.64.0.2:22 and MySQL in Azure uses 100.64.0.3:3306.

[PDF · Reflections on SSH · pp. 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>Reading path　<strong>Virtual addresses</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-overlay-networking/overlay-routes" title="Overlay networking · Do two hosts on a virtual network communicate directly over P2P or through a public relay?">Direct or relayed</a></sub>
