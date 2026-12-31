<a name="zh"></a>

← [开发实践](../README.md#development)　/　后端开发　·　[EN](#en)

## 会话管理

房价预测与投资建议是两个相对独立、业务逻辑又紧密相关的模块。如何通过 Flask 的 session 机制，在 /predict 与 /aigc 两个路由之间传递楼盘名称和预测价格？

<a name="zh-session-handoff"></a>

### 01　房价预测和投资建议分别对应 /predict 和 /aigc 两个路由，如何通过 session 实现跨页面的参数传递？

房价预测与 AIGC 作为两个相对独立但业务逻辑紧密相关的模块，分别对应后端的 /predict 路由与 /aigc 路由。完成房价预测后，后面的投资建议模块还需要用到前面得到的楼盘名称和预测价格。

第 5 章中，/predict 直接返回 {"price": predict(x)}。再看第 6 章图 6.2，先在 /predict 中设定 session。用 session["last_price"] = predict(x) 保存预测价格，用 session["buildings_name"] = request.values.get("buildings_name") 保存楼盘名称。返回给前端的 price 取自 session["last_price"]。

在 /aigc 路由中，使用 /predict 路由中设定的 session。通过 session.get("last_price") 和 session.get("buildings_name") 即可直接获取前一步中存储的预测价格与楼盘名称，无须前端额外传递。

在这次用户会话中，session 状态一直保留，直至用户下一次在 /predict 中提交表单。

[PDF · 毕业设计 · 技术节选 · 原第 79–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>思考链　<strong>使用 session 进行参数传递</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-session/empty-session" title="会话管理 · 未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？">未进行价格预测的情况</a></sub>

<a name="zh-empty-session"></a>

### 02　未进行房价预测，直接从左侧导航栏进入「投资建议」，此时 session 中没有预测价格怎么办？

从左侧导航栏跳转到 aigc.html 时，分为已完成房价预测和未完成房价预测两种情况。

先看图 6.2 中 /aigc 对应的 GET 路由。通过 session.get("last_price") 和 session.get("buildings_name") 分别获取预测价格和楼盘名称，接下来判断 price is None。

在未完成房价预测的情况下，price 为空。此时将会返回「还没有进行过价格预测。」这段纯文本。

在完成房价预测的情况下，继续执行后面的语句，最后通过 render_template 将相应的变量传递给 aigc.html。图 6.6 展示的就是完成房价预测后，从左侧导航栏跳转到该页面的视觉效果。

[PDF · 毕业设计 · 技术节选 · 原第 73–74、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="zh-template-or-callback"></a>

### 03　同一个预测价格，在 predict.html 和 aigc.html 中分别是如何展示的？

在 predict.html 中，用户填写完房屋信息后，点击「一键预测」，前端通过 AJAX 异步提交表单。预测完成后，前端脚本通过回调函数 success() 提取预测结果 p.price，并动态更新页面中标签内容，从而在无需刷新整个页面的前提下，将房价预测结果展示给用户。

在 aigc.html 中，使用的是前面 /predict 路由中设定的 session。Flask 获取楼盘名称和预测价格，再通过 render_template 将 result、price 和 name 传递给模板引擎 Jinja2。

Jinja2 将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、83、88、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>AJAX 回调与模板渲染</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-context" title="Jinja2 · session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？">向 Jinja2 模板传递变量</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

<a name="zh-template-context"></a>

### 04　session 中保存的是 buildings_name，为什么在 Jinja2 模板中使用 {{ name }} 就能显示楼盘名称？

再看 /aigc GET 的 Flask 路由函数。前面使用 buildings_name = session.get("buildings_name") 获取楼盘名称，最后一句为 render_template("aigc.html", result=result, price=price, name=buildings_name)。

Flask 会查找名为 aigc.html 的模板文件，随后会将函数中以关键字形式传入的变量（这里是 result、price 和 name）传递给模板引擎 Jinja2。

其中 name=buildings_name，传递给模板的变量名为 name，对应的值才是前面取得的楼盘名称。因此，图 6.5 在 aigc.html 中用 {{ name }} 展示楼盘名称。

Jinja2 会自动将这些变量替换成后端传来的实际值，并将最终渲染好的 HTML 页面返回给用户浏览器。图 6.6 展示了最终效果。

[PDF · 毕业设计 · 技术节选 · 原第 88、90、92–93、106 页 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>思考链　<strong>向 Jinja2 模板传递变量</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jinja2/template-format" title="Jinja2 · 预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？">预测价格的格式化</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Backend　·　[简中](#zh)

## Session management

The prediction and investment advice modules have separate routes. How does a Flask session carry the development name and price from /predict to /aigc?

<a name="en-session-handoff"></a>

### 01　How do /predict and /aigc use a Flask session to pass the estimated price and development name between pages?

The basic handler on page 80 sends predict(x) straight back under price. Pages 88–90 add a requirement. A later request also needs the development name and estimate from this submission.

In figure 6.2, /predict stores the estimate as last_price in the session and the name as buildings_name. It then returns the same saved estimate under price so the prediction page can display it immediately.

The sidebar later sends a separate GET /aigc. Its handler reads those two keys from the current session to prepare the analysis page. Each subsequent prediction updates the pair, so the page uses the latest estimate.

[PDF · Housing project · excerpts · original pp. 79–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

> <sub>Reading path　<strong>Sharing data through session</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-session/empty-session" title="Session management · What does the investment advice page show when there is no estimate in the session?">Before the first estimate</a></sub>

<a name="en-empty-session"></a>

### 02　What does the investment advice page show when there is no estimate in the session?

The sidebar link is available from the start. A first visit to /aigc can arrive before the session contains last_price. The handler on page 90 reads the price and the development with session.get, then explicitly checks price is None.

If the price is absent, the handler immediately returns a short message that no prediction has been made. The text shown in the code is “还没有进行过价格预测。”

With a saved estimate, the handler continues to rendering. Page 93 describes the empty case in prose. Figure 6.6 shows the populated page.

[PDF · Housing project · excerpts · original pp. 73–74, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=24)

<a name="en-template-or-callback"></a>

### 03　The same estimate appears on two pages. When does JavaScript insert it and when does Jinja2 render it?

The form on page 77 submits through AJAX. When the estimate returns, the JavaScript success callback reads p.price and updates #price on the current page.

The analysis link requests a fresh page. Flask reads the session first, then Jinja2 renders the name, price and text into HTML. The first path updates an existing element in the browser. The second prepares the next document on the server.

[PDF · Housing project · excerpts · original pp. 76–80, 83, 88, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>AJAX callback and Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-context" title="Jinja2 · Where does buildings_name in the session become name in the Jinja2 template?">Passing variables to Jinja2</a> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>

<a name="en-template-context"></a>

### 04　Where does buildings_name in the session become name in the Jinja2 template?

Follow the development from page 90 to page 92. The view reads buildings_name from the session into a local variable of the same name. In render_template, the argument name=buildings_name takes the value on the right and exposes it under the template name on the left.

That lets aigc.html display the development with {{ name }}. The estimate and analysis text follow the same path as price and result. The appendix on page 106 preserves the call, while page 93 shows the three values in the rendered page.

The browser receives populated HTML.

[PDF · Housing project · excerpts · original pp. 88, 90, 92–93, 106 ↗](../papers/housing-excerpts.pdf#page=25)

> <sub>Reading path　<strong>Passing variables to Jinja2</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jinja2/template-format" title="Jinja2 · Why does the investment advice page show two decimal places when the prediction form shows a longer number?">Decimal formatting</a></sub>
