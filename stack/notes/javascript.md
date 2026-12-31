<a name="zh"></a>

← [开发实践](../README.md#development)　/　前端开发　·　[EN](#en)

## JavaScript

在预测页面中，使用 JavaScript 结合 jQuery 绑定按钮的点击事件，触发 AJAX 异步请求，再通过回调函数动态更新标签内容。

<details>
<summary>问题目录 · 共 8 问</summary>

- [点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？](#zh-click-serialize)
- [房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？](#zh-form-values)
- [预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？](#zh-ajax-price)
- [更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？](#zh-request-test)
- [点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？](#zh-two-updates)
- [同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？](#zh-http-route)
- [同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？](#zh-template-or-callback)
- [房价预测表单中，如何根据房屋信息的不同选择文本框、单选框、复选框和下拉选择框？](#zh-form-design)

</details>

<a name="zh-click-serialize"></a>

### 01　点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？

图 5.6 中，按钮的 id 为 submit，建筑面积输入框的 name 为 s，表单下方 h1 标签的 id 为 price。前端通过 id 定位按钮和结果标签，提交给后端的键值对则使用表单控件的 name。

首先通过 JavaScript 和 jQuery 绑定点击事件，触发一个 AJAX 异步请求。该请求会将整个表单通过 serialize() 方法序列化成键值对数据。例如图 5.13 中的建筑面积为 90，对应的输入框 name 为 s。楼盘名称、楼层层数和建成年代分别对应 buildings_name、total_floor 和 build_time。

AJAX 以 POST 方式将数据提交至 Flask 的 /predict 路由。后端通过 request.values.get("s") 获取建筑面积并通过 float 转换为数值。对于房屋朝向等多选项，则通过 getlist() 获取。

[PDF · 毕业设计 · 技术节选 · 原第 70–71、76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>表单序列化与参数提取</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

<a name="zh-form-values"></a>

### 02　房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？

图 5.13 中，房屋朝向同时勾选了东和南。前端通过 serialize() 方法将整个表单序列化成键值对数据，再以 POST 请求方式提交给后端的 /predict 路由处理。

在提取用户输入时，采用 request.values.get() 方法获取单选和文本框数据，配合 request.values.getlist() 获取多选项如「房屋朝向」。

再看图 5.8 的代码。通过 request.values.getlist("orientation") 取得多选的朝向，使用 for 循环逐项取出，并通过 f-string 定位到各特征列，将相应列置为 1.0。

对照图 5.13 勾选的两项，分别对应「房屋朝向_东」和「房屋朝向_南」。图 5.8 的列名中，「房屋朝向_东南」又是单独的一列。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>get 与 getlist</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-features" title="Flask · 用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？">模型输入参数的处理</a></sub>

<a name="zh-ajax-price"></a>

### 03　预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？

第 83 页讲的是 Flask 与模型的交互。图 5.12 中，predict(x) 加载先前训练好的、保存在本地 static/models 目录下的模型。调用 model.predict(x)[0] 对用户输入的特征数据进行预测，并返回第一个也是唯一一个预测结果。

模型给出价格后返回到 Flask 出口，图 5.8 中以字典形式 {"price": predict(x)} 返回给前端。

再回到图 5.6。前端脚本中通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。$("#price") 定位到表单下方 id 为 price 的 h1 标签，将「你的这套房子目前预测价值」和预测价格、单位「万元」显示在这里。

同一段代码中还写了 error 回调，请求失败时提示「连接服务器失败」。

[PDF · 毕业设计 · 技术节选 · 原第 71–73、76–77、79–80、83 页 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>思考链　<strong>预测结果的返回与展示</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-request-test"></a>

### 04　更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？

图 5.13 中，建筑面积为 90 平方米，装修情况为简装，建成年代为 2015 年。其余变量包括 12 层且所在楼层为中楼层、配备电梯、普通住宅、房屋朝向为东与南、非共有房产。建筑类型一项，正文写的是「板楼结合」，图 5.13 的下拉框中显示的是「板塔结合」。点击「一键预测」，图中显示 62.09814206065939 万元，正文写的是 62.09 万元。

尝试更改该房产建筑面积为 120，装修情况为精装，建成年代为 2022，再次预测，观察预测价格变化。图 5.14 中显示 93.50484030847043 万元。

报告对这两次预测的观察是，在建筑面积由 90 提升为 120，装修情况变好、建成年代较新后，二手房价格有明显提高。

两次预测的结果都显示在「一键预测」按钮下方。对照图 5.6，AJAX 的 success 回调函数将返回的 p.price 和单位「万元」更新到 id 为 price 的 h1 标签中。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、83–85 页 ↗](../papers/housing-excerpts.pdf#page=19)

<a name="zh-two-updates"></a>

### 05　点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？

图 5.7 是经左侧导航栏跳转的局部刷新的预测页面。点击「房价预测」这个超链接，浏览器发起 GET /predict 请求。配合 target="index" 与 name="index"，将对应的 predict.html 加载到右侧的 iframe 中，跳转页面仅对中间模块进行刷新，不影响其余页面结构。

再看预测页面内部。用户填写完房屋信息，点击「一键预测」，通过 JavaScript 和 jQuery 绑定的点击事件触发 AJAX 异步请求，以 POST 方式将表单提交至 /predict。

预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。图 5.6 中更新的是表单下方 id 为 price 的 h1 标签。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>iframe 与 AJAX 的局部刷新</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-http-route"></a>

### 06　同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？

后端首先要进行的就是 Flask 设计。前端设置了 AJAX 触发条件，需要设计一个后端函数来响应。此外，其他前端的页面请求（超链接）也需要设计不同的后端函数来响应。

图 5.8 中一共定义了五个主要路由，涵盖起始页、欢迎页、预测页、AIGC 页的页面跳转及核心业务逻辑处理。第 79 页写道，「每个路由函数通过 @app.route() 装饰器绑定到对应的 URL，并设置请求方法」。具体看图 5.8，根路径写的是 @app.route('/')，而 /predict 出现了两次，一处指定 GET，另一处指定 POST。

点击左侧导航栏中的「房价预测」，浏览器发起 GET /predict 请求。对应的路由函数为 pre_pg，通过 render_template 返回 predict.html，用户可以在该页面填写房屋信息。

点击「一键预测」后，前端通过 AJAX 发起 POST /predict 请求。此时执行的是 get_parameter 函数，负责提取表单参数、补全经纬度、构造特征并调用估价模型，最后通过 price 字段返回预测结果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80、106 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>/predict 的 GET 和 POST</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/ajax-price" title="AJAX · 预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？">预测结果的返回与展示</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

---

#### 延伸阅读

<a name="zh-template-or-callback"></a>

### 07　同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？

在 predict.html 中，用户填写完房屋信息后，点击「一键预测」，前端通过 AJAX 异步提交表单。预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容，从而在无需刷新整个页面的前提下，将房价预测结果展示给用户。

在 aigc.html 中，使用的是前面 /predict 路由中设定的 session。Flask 获取楼盘名称和预测价格，再通过 render_template 将 result、price 和 name 传递给模板引擎 Jinja2。

Jinja2 将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>AJAX 回调与模板渲染</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-context" title="Jinja2 · session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？">向 Jinja2 模板传递变量</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-form-design"></a>

### 08　房价预测表单中，如何根据房屋信息的不同选择文本框、单选框、复选框和下拉选择框？

在后端处理前端的表单数据时，需要将其转化为模型能够接收的参数。因此，预测页面使用 Bootstrap 和响应式布局组件，设计了一个字段齐全的 HTML 表单，用于采集用户输入的房屋相关信息。

每个输入字段均设置了合适的控件类型，如文本输入框 input、单选框 radio、复选框 checkbox 与下拉选择框 select。

图 5.6 中，楼盘名称、建筑面积、楼层层数、建成年代和房屋配置各占一行。正文讲的户型，在图中对应「房屋配置」这一行，输入示例为「3室2厅1厨1卫」。这五行都通过 input-group 组合字段说明和输入框，输入框使用 form-control。其余选项通过 row 和栅格列进行排列。

以所在楼层和房屋朝向为例。所在楼层只需在高、中、低楼层中选择一项，使用单选框。房屋朝向可以同时选择东和南，使用复选框。户型结构、建筑类型等则使用下拉选择框。

表单中展示的字段说明是「建筑面积」，对应输入框的 name 为 s。第 76 页写到，点击「一键预测」后，整个表单通过 serialize() 方法序列化成键值对数据。后端接收到请求后，使用 request.values 提取参数。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、76–78、95 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>预测表单与输入控件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jquery/click-serialize" title="jQuery · 点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？">表单序列化与参数提取</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Frontend　·　[简中](#zh)

## JavaScript

On the prediction page, jQuery binds a click event to a button. The handler sends an AJAX request, and its callback updates the element that displays the estimate.

<details>
<summary>Contents · 8 questions</summary>

- [When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?](#en-click-serialize)
- [How does a single field named orientation carry both east and south into Flask?](#en-form-values)
- [How do p.price and #price in the AJAX callback relate, and where does the number come from?](#en-ajax-price)
- [How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?](#en-request-test)
- [The menu and the prediction button both leave the window in place. Do they update it the same way?](#en-two-updates)
- [Why does /predict return an HTML page on one visit and a price on the next?](#en-http-route)
- [The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?](#en-template-or-callback)
- [How does the Bootstrap form lay out typed values, floor choices and multiple orientations?](#en-form-design)

</details>

<a name="en-click-serialize"></a>

### 01　When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?

Figure 5.6 uses three different names. The button has id submit. The area input has name s. The result area has id price. The two IDs let the script find elements, while the field name travels with the data.

The jQuery click handler finds the form and calls serialize(). The value 90 in figure 5.13 is the entry in the area field named s. The development, floor count and construction year use buildings_name, total_floor and build_time.

AJAX sends those pairs in a POST to /predict. In figure 5.8 Flask reads the string through request.values.get("s") and converts it to a number. For the multiple selections under orientation, the handler calls request.values.getlist("orientation").

[PDF · Housing project · excerpts · original pp. 70–71, 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Serializing the form</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>

<a name="en-form-values"></a>

### 02　How does a single field named orientation carry both east and south into Flask?

In Figure 5.13, both east and south are checked. The front end uses serialize() on the form and submits the key-value pairs to /predict by POST.

On pages 79–80, Flask uses request.values.get() for text fields and single choices, and request.values.getlist("orientation") for the selected directions. A loop uses each value in an f-string to select the corresponding column and set it to 1.0.

The two selections correspond to 房屋朝向_东 and 房屋朝向_南. Figure 5.8 lists 房屋朝向_东南 as a separate column.

[PDF · Housing project · excerpts · original pp. 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>get and getlist</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-features" title="Flask · Why does Flask build a full row of zeros to estimate the price of just one home?">Preparing model inputs</a></sub>

<a name="en-ajax-price"></a>

### 03　How do p.price and #price in the AJAX callback relate, and where does the number come from?

Read back from the model. In figure 5.12 predict(x) loads the saved model from static/models, passes one row to model.predict(x) and selects that row’s result with [0]. The view on page 80 returns the number under the key price.

In figure 5.6 success(p) runs in the browser. The argument p holds the response object, so p.price reads the number. The jQuery selector #price locates the empty h1 below the form. The callback writes the number there with a caption and the unit 万元, ten thousand yuan.

The error callback in the same figure displays “连接服务器失败” when the request fails.

[PDF · Housing project · excerpts · original pp. 71–73, 76–77, 79–80, 83 ↗](../papers/housing-excerpts.pdf#page=18)

> <sub>Reading path　<strong>Displaying the estimate</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-request-test"></a>

### 04　How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?

Look immediately below the prediction button. Figure 5.13 uses 90 square meters, basic renovation and 2015. The other inputs include a middle floor in a 12-floor building, an elevator, and both east and south checked. For building type the text says 板楼结合, while the form in Figure 5.13 shows 板塔结合. The display reads 62.09814206065939 in units of ten thousand yuan, abbreviated to 62.09 in the prose. Figure 5.14 changes the inputs to 120 square meters, premium renovation and 2022. The same spot now reads 93.50484030847043 in those units.

The test changes all three inputs together. The report records a higher estimate for the larger, more recently built property with the upgraded finish.

Figure 5.6 places an h1 with the ID price below the button. On each successful request the success callback writes the returned p.price and its unit to that same place.

[PDF · Housing project · excerpts · original pp. 76–80, 83–85 ↗](../papers/housing-excerpts.pdf#page=19)

<a name="en-two-updates"></a>

### 05　The menu and the prediction button both leave the window in place. Do they update it the same way?

The Layui shell stays visible when a menu link targets the iframe. The browser loads the GET response from /predict into that frame. A whole child document replaces the welcome page.

By the time the prediction button is clicked, the form is already loaded. jQuery sends it in an AJAX POST to the same path. The success callback reads p.price and updates only the element with id price. The first action replaces a child document. The second changes a node inside that document.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Updates with iframe and AJAX</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-http-route"></a>

### 06　Why does /predict return an HTML page on one visit and a price on the next?

Figure 5.8 shows four page routes for the index, welcome, prediction and analysis pages, plus a handler for the submitted data. The root route is written as @app.route('/'). Two other decorators use /predict, one for GET and one for POST.

Compare the menu on page 74, the script on page 77 and the routes on page 80. The menu links to /predict. Following it sends a GET. Flask calls pre_pg, which renders predict.html, giving the browser a complete form.

The button sends another request to /predict, this time with POST. Flask calls get_parameter, which reads the fields, fills in the coordinates, runs the prediction and returns the result under price to the page script.

The path and the HTTP method together explain whether to expect an HTML document or a price.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80, 106 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>GET and POST on /predict</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/ajax-price" title="AJAX · How do p.price and #price in the AJAX callback relate, and where does the number come from?">Displaying the estimate</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

---

#### Further reading

<a name="en-template-or-callback"></a>

### 07　The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?

The form on page 77 submits through AJAX. When the estimate returns, the JavaScript success callback reads p.price and updates #price on the current page.

The analysis link requests a fresh page. Flask reads the session first, then Jinja2 renders the name, price and text into HTML. The first path updates an existing element in the browser. The second prepares the next document on the server.

[PDF · Housing project · excerpts · original pp. 76–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>AJAX callback and Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-context" title="Jinja2 · Where does buildings_name in the session become name in the Jinja2 template?">Passing variables to Jinja2</a> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-form-design"></a>

### 08　How does the Bootstrap form lay out typed values, floor choices and multiple orientations?

Figure 5.6 begins with five rows for the development name, floor area, number of floors, year of construction and room layout. The fifth row is labeled 房屋配置 and shows 3室2厅1厨1卫 as the example. Each input-group pairs a label with a form-control field. Rows and grid columns arrange related options horizontally below them.

The floor level uses radio buttons for a single choice among high, middle and low. The orientation checkboxes allow more than one direction, such as east and south. Select menus hold layout and building types. Page 78 shows the completed form.

The visible area label in figure 5.6 is 建筑面积. The field name is s. Page 76 describes how serialize() converts the form to key–value pairs and how the server reads the parameters through request.values.

[PDF · Housing project · excerpts · original pp. 70–73, 76–78, 95 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Prediction form controls</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jquery/click-serialize" title="jQuery · When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?">Serializing the form</a> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>
