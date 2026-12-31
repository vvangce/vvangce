<a name="zh"></a>

← [开发实践](../README.md#development)　/　后端开发　·　[EN](#en)

## Jinja2

在 /aigc 路由中，Flask 通过 render_template 将楼盘名称、预测价格和投资建议传递给模板。再看 aigc.html 如何使用 Jinja2 模板语法引用这三个变量。

<details>
<summary>问题目录 · 共 5 问</summary>

- [同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？](#zh-template-or-callback)
- [session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？](#zh-template-context)
- [预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？](#zh-template-format)
- [未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？](#zh-empty-session)
- [同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？](#zh-http-route)

</details>

<a name="zh-template-or-callback"></a>

### 01　同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？

在 predict.html 中，用户填写完房屋信息后，点击「一键预测」，前端通过 AJAX 异步提交表单。预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容，从而在无需刷新整个页面的前提下，将房价预测结果展示给用户。

在 aigc.html 中，使用的是前面 /predict 路由中设定的 session。Flask 获取楼盘名称和预测价格，再通过 render_template 将 result、price 和 name 传递给模板引擎 Jinja2。

Jinja2 将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>AJAX 回调与模板渲染</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-context" title="Jinja2 · session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？">向 Jinja2 模板传递变量</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-template-context"></a>

### 02　session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？

再看 /aigc GET 的 Flask 路由函数。前面使用 buildings_name = session.get("buildings_name") 获取楼盘名称，最后一句为 render_template("aigc.html", result=result, price=price, name=buildings_name)。

Flask 会查找名为 aigc.html 的模板文件，随后会将函数中以关键字形式传入的变量（这里是 result、price 和 name）传递给模板引擎 Jinja2。

其中 name=buildings_name，传递给模板的变量名为 name，对应的值才是前面取得的楼盘名称。因此，图 6.5 在 aigc.html 中用 {{ name }} 展示楼盘名称。

Jinja2 会自动将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。图 6.6 展示了最终效果。

[PDF · 毕业设计 · 技术节选 · 原第 88、90、92–93、106 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>向 Jinja2 模板传递变量</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-template-format"></a>

### 03　预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？

先看预测页面 predict.html。图 5.6 中，AJAX 的 success 回调函数直接将 p.price 拼接到显示文字中。图 5.13 和图 5.14 的预测结果分别为 62.09814206065939 万元和 93.50484030847043 万元。

再看投资建议页面 aigc.html。图 6.5 的代码引用了后端通过 render_template 传递来的三个变量，即 name、price 和 result。

其中，{{ name }} 用于展示楼盘名称，{{ '%.2f' % price }} 用于格式化并显示预测价格到小数点后两位，后面再加上单位「万元」。图 6.6 是另一套房源的页面，图中显示的预测价格为 106.95 万元。

同一段代码中的 {{ result | safe }} 用于输出投资建议内容。safe 过滤器的作用是防止 HTML 标签被自动转义，从而允许富文本格式的内容正确呈现在网页上。

[PDF · 毕业设计 · 技术节选 · 原第 77、83–85、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

<a name="zh-empty-session"></a>

### 04　未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？

从左侧导航栏跳转到 aigc.html 时，分为已完成房价预测和未完成房价预测两种情况。

先看图 6.2 中 /aigc 对应的 GET 路由。通过 session.get("last_price") 和 session.get("buildings_name") 分别获取预测价格和楼盘名称，接下来判断 price is None。

在未完成房价预测的情况下，price 为空。此时将会返回「还没有进行过价格预测。」这段纯文本。

在完成房价预测的情况下，继续执行后面的语句，最后通过 render_template 将相应的变量传递给 aigc.html。图 6.6 展示的就是完成房价预测后，从左侧导航栏跳转到该页面的视觉效果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="zh-http-route"></a>

### 05　同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？

后端首先要进行的就是 Flask 设计。前端设置了 AJAX 触发条件，需要设计一个后端函数来响应。此外，其他前端的页面请求（超链接）也需要设计不同的后端函数来响应。

图 5.8 中一共定义了五个主要路由，涵盖起始页、欢迎页、预测页、AIGC 页的页面跳转及核心业务逻辑处理。第 79 页写道，「每个路由函数通过 @app.route() 装饰器绑定到对应的 URL，并设置请求方法」。具体看图 5.8，根路径写的是 @app.route('/')，而 /predict 出现了两次，一处指定 GET，另一处指定 POST。

点击左侧导航栏中的「房价预测」，浏览器发起 GET /predict 请求。对应的路由函数为 pre_pg，通过 render_template 返回 predict.html，用户可以在该页面填写房屋信息。

点击「一键预测」后，前端通过 AJAX 发起 POST /predict 请求。此时执行的是 get_parameter 函数，负责提取表单参数、补全经纬度、构造特征并调用估价模型，最后通过 price 字段返回预测结果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80、106 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>/predict 的 GET 和 POST</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/ajax-price" title="AJAX · 预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？">预测结果的返回与展示</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Backend　·　[简中](#zh)

## Jinja2

The /aigc route passes a development name, a price and investment advice to render_template. How does aigc.html refer to those three values using Jinja2?

<details>
<summary>Contents · 5 questions</summary>

- [The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?](#en-template-or-callback)
- [Where does buildings_name in the session become name in the Jinja2 template?](#en-template-context)
- [Why does the investment advice page show two decimal places when the prediction form shows a longer number?](#en-template-format)
- [What does the investment advice page show when there is no estimate in the session?](#en-empty-session)
- [Why does /predict return an HTML page on one visit and a price on the next?](#en-http-route)

</details>

<a name="en-template-or-callback"></a>

### 01　The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?

The form on page 77 submits through AJAX. When the estimate returns, the JavaScript success callback reads p.price and updates #price on the current page.

The analysis link requests a fresh page. Flask reads the session first, then Jinja2 renders the name, price and text into HTML. The first path updates an existing element in the browser. The second prepares the next document on the server.

[PDF · Housing project · excerpts · original pp. 76–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>AJAX callback and Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-context" title="Jinja2 · Where does buildings_name in the session become name in the Jinja2 template?">Passing variables to Jinja2</a> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-template-context"></a>

### 02　Where does buildings_name in the session become name in the Jinja2 template?

Follow the development from page 90 to page 92. The view reads buildings_name from the session into a local variable of the same name. In render_template, the argument name=buildings_name takes the value on the right and exposes it under the template name on the left.

That lets aigc.html display the development with {{ name }}. The estimate and analysis text follow the same path as price and result. The appendix on page 106 preserves the call, while page 93 shows the three values in the rendered page.

The browser receives populated HTML.

[PDF · Housing project · excerpts · original pp. 88, 90, 92–93, 106 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>Passing variables to Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-template-format"></a>

### 03　Why does the investment advice page show two decimal places when the prediction form shows a longer number?

The success callback in predict.html inserts p.price directly into the text. Figures 5.13 and 5.14 show 62.09814206065939 and 93.50484030847043 in units of ten thousand yuan.

The template in Figure 6.5 uses {{ name }} for the development name and {{ '%.2f' % price }} to format the estimate to two decimal places. Figure 6.6 shows a different property, with the price displayed as 106.95 万元.

The template uses {{ result | safe }} for the analysis. The safe filter prevents the HTML tags in that content from being automatically escaped, allowing the formatting to appear on the page.

[PDF · Housing project · excerpts · original pp. 77, 83–85, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

<a name="en-empty-session"></a>

### 04　What does the investment advice page show when there is no estimate in the session?

The sidebar link is available from the start. A first visit to /aigc can arrive before the session contains last_price. The handler on page 90 reads the price and the development with session.get, then explicitly checks price is None.

If the price is absent, the handler immediately returns a short message that no prediction has been made. The text shown in the code is “还没有进行过价格预测。”

With a saved estimate, the handler continues to rendering. Page 93 describes the empty case in prose. Figure 6.6 shows the populated page.

[PDF · Housing project · excerpts · original pp. 73–74, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="en-http-route"></a>

### 05　Why does /predict return an HTML page on one visit and a price on the next?

Figure 5.8 shows four page routes for the index, welcome, prediction and analysis pages, plus a handler for the submitted data. The root route is written as @app.route('/'). Two other decorators use /predict, one for GET and one for POST.

Compare the menu on page 74, the script on page 77 and the routes on page 80. The menu links to /predict. Following it sends a GET. Flask calls pre_pg, which renders predict.html, giving the browser a complete form.

The button sends another request to /predict, this time with POST. Flask calls get_parameter, which reads the fields, fills in the coordinates, runs the prediction and returns the result under price to the page script.

The path and the HTTP method together explain whether to expect an HTML document or a price.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80, 106 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>GET and POST on /predict</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/ajax-price" title="AJAX · How do p.price and #price in the AJAX callback relate, and where does the number come from?">Displaying the estimate</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>
