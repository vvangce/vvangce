<a name="zh"></a>

← [开发实践](../README.md#development)　/　前端开发　·　[EN](#en)

## Layui

起始页左侧为导航栏，主要内容在中间展示。如何配合使用超链接的 target 和 iframe 的 name，实现页面跳转时只刷新中间的内容区域？

<details>
<summary>问题目录 · 共 5 问</summary>

- [如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？](#zh-navigation-shell)
- [点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？](#zh-two-updates)
- [同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？](#zh-http-route)
- [起始页如何利用三个滑块对系统名和系统两大功能进行介绍？](#zh-welcome-slides)
- [未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？](#zh-empty-session)

</details>

<a name="zh-navigation-shell"></a>

### 01　如何配合使用 target="index" 和 name="index"，实现左侧导航页跳转和前端局部刷新？

起始页左端为导航栏，上端和下端为预留，主要内容在中间展示。在这个需求下，一个完整的起始页包含两个 HTML 文件，一个是框架的 index.html，另一个则是展示起始页详细内容的 welcome.html。

图 5.3 在 index.html 中实现左侧导航页跳转和前端局部刷新。左侧使用 layui-side、layui-nav-tree 等设置导航栏，两个超链接的 target 均为 index，href 分别为 /predict 和 /aigc。

对于主要内容仅在中间模块展示的实现，在网页主体区域嵌入一个 name="index" 的 iframe 内联框架，加载 welcome.html 页面，并通过设置 width 和 height 为 100% 使其占满整个内容区域。

配合前面的 target="index"，点击导航菜单项时，就可以将对应页面加载到该 iframe 中，不影响其余页面结构。对照图 5.5 和图 5.7，右侧由欢迎页变为房价预测表单，左侧仍为导航栏。

[PDF · 毕业设计 · 技术节选 · 原第 73–75、78–80 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>左侧导航页跳转</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-browser/two-updates" title="浏览器 · 点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？">iframe 与 AJAX 的局部刷新</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

<a name="zh-two-updates"></a>

### 02　点击左侧「房价预测」和点击表单下的「一键预测」，两处局部刷新分别是如何实现的？

图 5.7 是经左侧导航栏跳转的局部刷新的预测页面。点击「房价预测」这个超链接，浏览器发起 GET /predict 请求。配合 target="index" 与 name="index"，将对应的 predict.html 加载到右侧的 iframe 中，跳转页面仅对中间模块进行刷新，不影响其余页面结构。

再看预测页面内部。用户填写完房屋信息，点击「一键预测」，通过 JavaScript 和 jQuery 绑定的点击事件触发 AJAX 异步请求，以 POST 方式将表单提交至 /predict。

预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容。图 5.6 中更新的是表单下方 id 为 price 的 h1 标签。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>iframe 与 AJAX 的局部刷新</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-http/http-route" title="HTTP · 同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？">/predict 的 GET 和 POST</a></sub>

---

#### 延伸阅读

<a name="zh-http-route"></a>

### 03　同一个 /predict 路由，为什么 GET 请求返回预测页面，POST 请求返回预测价格？

后端首先要进行的就是 Flask 设计。前端设置了 AJAX 触发条件，需要设计一个后端函数来响应。此外，其他前端的页面请求（超链接）也需要设计不同的后端函数来响应。

图 5.8 中一共定义了五个主要路由，涵盖起始页、欢迎页、预测页、AIGC 页的页面跳转及核心业务逻辑处理。第 79 页写道，「每个路由函数通过 @app.route() 装饰器绑定到对应的 URL，并设置请求方法」。具体看图 5.8，根路径写的是 @app.route('/')，而 /predict 出现了两次，一处指定 GET，另一处指定 POST。

点击左侧导航栏中的「房价预测」，浏览器发起 GET /predict 请求。对应的路由函数为 pre_pg，通过 render_template 返回 predict.html，用户可以在该页面填写房屋信息。

点击「一键预测」后，前端通过 AJAX 发起 POST /predict 请求。此时执行的是 get_parameter 函数，负责提取表单参数、补全经纬度、构造特征并调用估价模型，最后通过 price 字段返回预测结果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、76–80、106 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>/predict 的 GET 和 POST</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/ajax-price" title="AJAX · 预测结果是如何从 predict(x) 返回到 AJAX 的 success 回调函数，并显示在前端页面中的？">预测结果的返回与展示</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-ajax/request-test" title="AJAX · 更改建筑面积、装修情况和建成年代后，在线预测的价格有何变化？">更改房源参数再次预测</a></sub>

<a name="zh-welcome-slides"></a>

### 04　起始页如何利用三个滑块对系统名和系统两大功能进行介绍？

起始页的详细内容由 welcome.html 完成，分别设置三个滑块，介绍系统名和系统的两大功能，并辅以背景图和介绍文字。

图 5.4 中，三个滑块分别对应三个 carousel-item，第一个还设置了 active。第一个标题为「基于机器学习的二手房分析 Web 端应用」，介绍文字为「预测二手房房价水平，给出综合投资建议」。

第二个标题为「梯度上升模型经超参数调优」，介绍文字写的是「使用可量化特征」和「模型给出预测价格」。第三个标题为「结合 AIGC」，介绍对非量化特征结合上级政策和城市发展方向给予综合投资建议。

图 5.5 展示的是尚未构建 Flask 时起始页的运行效果。页面内容仅在右侧的中间展示，左侧为导航栏，上下均存在预留空间。同样，也实现了利用三个滑块对系统名和系统两大功能的介绍。

[PDF · 毕业设计 · 技术节选 · 原第 73–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>起始页的三个滑块</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-animate-css/text-animation" title="Animate.css · 同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？">标题与介绍文字的动画</a></sub>

<a name="zh-empty-session"></a>

### 05　未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？

从左侧导航栏跳转到 aigc.html 时，分为已完成房价预测和未完成房价预测两种情况。

先看图 6.2 中 /aigc 对应的 GET 路由。通过 session.get("last_price") 和 session.get("buildings_name") 分别获取预测价格和楼盘名称，接下来判断 price is None。

在未完成房价预测的情况下，price 为空。此时将会返回「还没有进行过价格预测。」这段纯文本。

在完成房价预测的情况下，继续执行后面的语句，最后通过 render_template 将相应的变量传递给 aigc.html。图 6.6 展示的就是完成房价预测后，从左侧导航栏跳转到该页面的视觉效果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Frontend　·　[简中](#zh)

## Layui

The sidebar stays visible as the main pane changes. How do the link’s target and the iframe’s name work together to load a new page in that pane?

<details>
<summary>Contents · 5 questions</summary>

- [Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?](#en-navigation-shell)
- [The menu and the prediction button both leave the window in place. Do they update it the same way?](#en-two-updates)
- [Why does /predict return an HTML page on one visit and a price on the next?](#en-http-route)
- [What do the three slides on the welcome page introduce?](#en-welcome-slides)
- [What does the investment advice page show when there is no estimate in the session?](#en-empty-session)

</details>

<a name="en-navigation-shell"></a>

### 01　Why does only the right pane change when a visitor chooses prediction in the Layui sidebar?

Look for the two matching uses of index in figure 5.3. The layui-side and layui-nav-tree classes lay out the sidebar in index.html. The main area holds an iframe named index, initially showing the welcome page and sized to fill that area.

The links have /predict and /aigc as their destinations and both target the frame named index. The browser uses href to choose the address and target to find the frame that receives the response. The GET response replaces only the welcome page in that frame.

Compare pages 75 and 78. The form has replaced the slides, while the menu remains. Layui provides the layout. The matching link target and frame name determine where navigation lands.

[PDF · Housing project · excerpts · original pp. 73–75, 78–80 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>Navigation in the sidebar</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-browser/two-updates" title="Browser · The menu and the prediction button both leave the window in place. Do they update it the same way?">Updates with iframe and AJAX</a> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

<a name="en-two-updates"></a>

### 02　The menu and the prediction button both leave the window in place. Do they update it the same way?

The Layui shell stays visible when a menu link targets the iframe. The browser loads the GET response from /predict into that frame. A whole child document replaces the welcome page.

By the time the prediction button is clicked, the form is already loaded. jQuery sends it in an AJAX POST to the same path. The success callback reads p.price and updates only the element with id price. The first action replaces a child document. The second changes a node inside that document.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Updates with iframe and AJAX</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-http/http-route" title="HTTP · Why does /predict return an HTML page on one visit and a price on the next?">GET and POST on /predict</a></sub>

---

#### Further reading

<a name="en-http-route"></a>

### 03　Why does /predict return an HTML page on one visit and a price on the next?

Figure 5.8 shows four page routes for the index, welcome, prediction and analysis pages, plus a handler for the submitted data. The root route is written as @app.route('/'). Two other decorators use /predict, one for GET and one for POST.

Compare the menu on page 74, the script on page 77 and the routes on page 80. The menu links to /predict. Following it sends a GET. Flask calls pre_pg, which renders predict.html, giving the browser a complete form.

The button sends another request to /predict, this time with POST. Flask calls get_parameter, which reads the fields, fills in the coordinates, runs the prediction and returns the result under price to the page script.

The path and the HTTP method together explain whether to expect an HTML document or a price.

[PDF · Housing project · excerpts · original pp. 73–74, 76–80, 106 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>GET and POST on /predict</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/ajax-price" title="AJAX · How do p.price and #price in the AJAX callback relate, and where does the number come from?">Displaying the estimate</a> → <a href="https://vvangce.github.io/vvangce/#en-note-ajax/request-test" title="AJAX · How did the estimate change when the area went from 90 to 120 m² and the finish and construction year changed too?">Changing the form inputs</a></sub>

<a name="en-welcome-slides"></a>

### 04　What do the three slides on the welcome page introduce?

The welcome page uses three carousel-item elements, with active on the first one. The slides pair background images with the application name and two features.

Figure 5.4 introduces a web application for analyzing second-hand homes. The second slide describes a tuned model using quantifiable features to estimate prices. The third covers the use of policy and urban development information for investment suggestions.

Figure 5.5 shows the page before Flask was built. The content changes in the middle of the right-hand side, with a menu on the left and space reserved above and below.

[PDF · Housing project · excerpts · original pp. 73–75 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>The three welcome slides</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-animate-css/text-animation" title="Animate.css · Why do the heading and caption on the same slide enter from different directions?">Animating the title and caption</a></sub>

<a name="en-empty-session"></a>

### 05　What does the investment advice page show when there is no estimate in the session?

The sidebar link is available from the start. A first visit to /aigc can arrive before the session contains last_price. The handler on page 90 reads the price and the development with session.get, then explicitly checks price is None.

If the price is absent, the handler immediately returns a short message that no prediction has been made. The text shown in the code is “还没有进行过价格预测。”

With a saved estimate, the handler continues to rendering. Page 93 describes the empty case in prose. Figure 6.6 shows the populated page.

[PDF · Housing project · excerpts · original pp. 73–74, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)
