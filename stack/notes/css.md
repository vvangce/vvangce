<a name="zh"></a>

← [开发实践](../README.md#development)　/　前端开发　·　[EN](#en)

## CSS

前端页面中使用了输入框和滑块对应的样式类。数据爬取时，自动化程序也使用 CSS 选择器，根据 HTML 标签结构获取房源链接及各项属性。

<details>
<summary>问题目录 · 共 6 问</summary>

- [房价预测表单中，如何根据房屋信息的不同选择文本框、单选框、复选框和下拉选择框？](#zh-form-design)
- [起始页如何利用三个滑块对系统名和系统两大功能进行介绍？](#zh-welcome-slides)
- [同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？](#zh-text-animation)
- [预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？](#zh-template-format)
- [为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？](#zh-browser-inspector)
- [如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？](#zh-listing-flow)

</details>

<a name="zh-form-design"></a>

### 01　房价预测表单中，如何根据房屋信息的不同选择文本框、单选框、复选框和下拉选择框？

在后端处理前端的表单数据时，需要将其转化为模型能够接收的参数。因此，预测页面使用 Bootstrap 和响应式布局组件，设计了一个字段齐全的 HTML 表单，用于采集用户输入的房屋相关信息。

每个输入字段均设置了合适的控件类型，如文本输入框 input、单选框 radio、复选框 checkbox 与下拉选择框 select。

图 5.6 中，楼盘名称、建筑面积、楼层层数、建成年代和房屋配置各占一行。正文讲的户型，在图中对应「房屋配置」这一行，输入示例为「3室2厅1厨1卫」。这五行都通过 input-group 组合字段说明和输入框，输入框使用 form-control。其余选项通过 row 和栅格列进行排列。

以所在楼层和房屋朝向为例。所在楼层只需在高、中、低楼层中选择一项，使用单选框。房屋朝向可以同时选择东和南，使用复选框。户型结构、建筑类型等则使用下拉选择框。

表单中展示的字段说明是「建筑面积」，对应输入框的 name 为 s。第 76 页写到，点击「一键预测」后，整个表单通过 serialize() 方法序列化成键值对数据。后端接收到请求后，使用 request.values 提取参数。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、76–78、95 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>预测表单与输入控件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jquery/click-serialize" title="jQuery · 点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？">表单序列化与参数提取</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

<a name="zh-welcome-slides"></a>

### 02　起始页如何利用三个滑块对系统名和系统两大功能进行介绍？

起始页的详细内容由 welcome.html 完成，分别设置三个滑块，介绍系统名和系统的两大功能，并辅以背景图和介绍文字。

图 5.4 中，三个滑块分别对应三个 carousel-item，第一个还设置了 active。第一个标题为「基于机器学习的二手房分析 Web 端应用」，介绍文字为「预测二手房房价水平，给出综合投资建议」。

第二个标题为「梯度上升模型经超参数调优」，介绍文字写的是「使用可量化特征」和「模型给出预测价格」。第三个标题为「结合 AIGC」，介绍对非量化特征结合上级政策和城市发展方向给予综合投资建议。

图 5.5 展示的是尚未构建 Flask 时起始页的运行效果。页面内容仅在右侧的中间展示，左侧为导航栏，上下均存在预留空间。同样，也实现了利用三个滑块对系统名和系统两大功能的介绍。

[PDF · 毕业设计 · 技术节选 · 原第 73–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>起始页的三个滑块</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-animate-css/text-animation" title="Animate.css · 同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？">标题与介绍文字的动画</a></sub>

<a name="zh-text-animation"></a>

### 03　同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？

图 5.4 中，三个滑块都配有背景图和介绍文字。以第一个滑块为例，标题「基于机器学习的二手房分析 Web 端应用」写在 h2 标签中，介绍文字「预测二手房房价水平，给出综合投资建议」写在 p 标签中。

再看这两个标签的 class。h2 使用 animated fadeInDown，对应标题从上方淡入。p 使用 animated fadeInUp，对应介绍文字从下方淡入。下面两个滑块沿用了相同的写法。

图 5.5 展示了三个滑块运行后的画面。具体的类名在图 5.4 中，Animate.css 样式文件的引入可以在房价项目的 welcome.html 中核对。

[PDF · 毕业设计 · 技术节选 · 原第 74–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

<a name="zh-template-format"></a>

### 04　预测页面显示了很长的小数，为什么投资建议页面的预测价格只保留了两位小数？

先看预测页面 predict.html。图 5.6 中，AJAX 的 success 回调函数直接将 p.price 拼接到显示文字中。图 5.13 和图 5.14 的预测结果分别为 62.09814206065939 万元和 93.50484030847043 万元。

再看投资建议页面 aigc.html。图 6.5 的代码引用了后端通过 render_template 传递来的三个变量，即 name、price 和 result。

其中，{{ name }} 用于展示楼盘名称，{{ '%.2f' % price }} 用于格式化并显示预测价格到小数点后两位，后面再加上单位「万元」。图 6.6 是另一套房源的页面，图中显示的预测价格为 106.95 万元。

同一段代码中的 {{ result | safe }} 用于输出投资建议内容。safe 过滤器的作用是防止 HTML 标签被自动转义，从而允许富文本格式的内容正确呈现在网页上。

[PDF · 毕业设计 · 技术节选 · 原第 77、83–85、90、92–93 页 ↗](../papers/housing-excerpts.pdf#page=25)

---

#### 延伸阅读

<a name="zh-browser-inspector"></a>

### 05　为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？

分析二手房成交查询页面中的 HTML 标签结构时，需要分别查看一级成交列表页面和二级成交二手房详细信息页面。

图 3.5 是二手房成交一级列表页面。浏览器开发者工具的 Elements 中选中了一条房源对应的 li，展开后能看到 class 为 img 的 a 标签和 class 为 info 的 div。再看图 3.7 的程序，获取该页所有房子的 URL 时，用的是选择器 div.title &gt; a，取出的是 href。

图 3.6 是二手房成交二级详情页面。在「基本信息」中，图上标出的是「基本属性」右边的 div.content。展开后能看到一个 ul，下面的 li 分别列出房屋户型、所在楼层、建筑面积、户型结构等属性。图 3.7 用 div.introContent ul &gt; li 逐项取得这些信息。

[PDF · 毕业设计 · 技术节选 · 原第 31–32 页 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>思考链　<strong>分析一、二级页面的标签结构</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-selenium/listing-flow" title="Selenium WebDriver · 如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？">爬取结果的转换与保存</a></sub>

<a name="zh-listing-flow"></a>

### 06　如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？

图 3.7 中，house_url_all 存放当前页所有房子的 URL。遍历 house_url_all，通过 b.get(i) 依次进入每套二手房的详情页面。

val_all 存放单页的详细数据，val 存放单个房子的详细数据。进入一个详情页面后，先创建 val，再依次添加区域、子区域、楼盘名称、经度、纬度、成交时间、成交价和成交单价。其中经纬度从 b.page_source 中的 resblockPosition 提取。

接下来遍历 div.msg label，取得挂牌价格、成交周期、调价、带看、关注、浏览等信息。再遍历 div.introContent ul &gt; li，取得房屋户型、所在楼层、建筑面积等属性。最后通过 val_all.append(val) 将单个房子的详细数据加入当前页的列表。

图 3.8 设置 CSV 格式的属性名。图 3.7 中通过 csv_writer.writerow(x) 按行写入。最终我们爬取到 3030 条未经处理的二手房详细数据。

打开 CSV 文件，查看爬取效果。第 33 页使用 pandas 库，对读入的 CSV 文件进行行去重，最终得到 lianjia_data.csv。完成去重后，二手房数据刚好 3000 条。

[PDF · 毕业设计 · 技术节选 · 原第 31–33 页 ↗](../papers/housing-excerpts.pdf#page=5)

> <sub>思考链　<strong>爬取结果的转换与保存</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/dataset-database" title="MySQL · 爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？">数据爬取与存储</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Frontend　·　[简中](#zh)

## CSS

The prediction form and the welcome carousel use CSS classes for presentation. Figure 3.7 also shows the selectors used to locate property links and details during data collection.

<details>
<summary>Contents · 6 questions</summary>

- [How does the Bootstrap form lay out typed values, floor choices and multiple orientations?](#en-form-design)
- [What do the three slides on the welcome page introduce?](#en-welcome-slides)
- [Why do the heading and caption on the same slide enter from different directions?](#en-text-animation)
- [Why does the investment advice page show two decimal places when the prediction form shows a longer number?](#en-template-format)
- [Once a script controls Chrome, why inspect both listings and detail pages in DevTools?](#en-browser-inspector)
- [How does the script visit the detail pages and save one CSV row for each property?](#en-listing-flow)

</details>

<a name="en-form-design"></a>

### 01　How does the Bootstrap form lay out typed values, floor choices and multiple orientations?

Figure 5.6 begins with five rows for the development name, floor area, number of floors, year of construction and room layout. The fifth row is labeled 房屋配置 and shows 3室2厅1厨1卫 as the example. Each input-group pairs a label with a form-control field. Rows and grid columns arrange related options horizontally below them.

The floor level uses radio buttons for a single choice among high, middle and low. The orientation checkboxes allow more than one direction, such as east and south. Select menus hold layout and building types. Page 78 shows the completed form.

The visible area label in figure 5.6 is 建筑面积. The field name is s. Page 76 describes how serialize() converts the form to key–value pairs and how the server reads the parameters through request.values.

[PDF · Housing project · excerpts · original pp. 70–73, 76–78, 95 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Prediction form controls</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jquery/click-serialize" title="jQuery · When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?">Serializing the form</a> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>

<a name="en-welcome-slides"></a>

### 02　What do the three slides on the welcome page introduce?

The welcome page uses three carousel-item elements, with active on the first one. The slides pair background images with the application name and two features.

Figure 5.4 introduces a web application for analyzing second-hand homes. The second slide describes a tuned model using quantifiable features to estimate prices. The third covers the use of policy and urban development information for investment suggestions.

Figure 5.5 shows the page before Flask was built. The content changes in the middle of the right-hand side, with a menu on the left and space reserved above and below.

[PDF · Housing project · excerpts · original pp. 73–75 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>The three welcome slides</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-animate-css/text-animation" title="Animate.css · Why do the heading and caption on the same slide enter from different directions?">Animating the title and caption</a></sub>

<a name="en-text-animation"></a>

### 03　Why do the heading and caption on the same slide enter from different directions?

Figure 5.4 places the background image on the outer carousel-item. Inside it, the h2 heading and p caption have their own classes. Both include animated. The heading uses fadeInDown to enter from above, while the caption uses fadeInUp to enter from below.

All three slides use this pairing. The stills on page 75 show text placement and background. The class names on page 74 give the directions, and the project’s welcome.html confirms the Animate.css stylesheet.

[PDF · Housing project · excerpts · original pp. 74–75 ↗](../papers/housing-excerpts.pdf#page=11)

<a name="en-template-format"></a>

### 04　Why does the investment advice page show two decimal places when the prediction form shows a longer number?

The success callback in predict.html inserts p.price directly into the text. Figures 5.13 and 5.14 show 62.09814206065939 and 93.50484030847043 in units of ten thousand yuan.

The template in Figure 6.5 uses {{ name }} for the development name and {{ '%.2f' % price }} to format the estimate to two decimal places. Figure 6.6 shows a different property, with the price displayed as 106.95 万元.

The template uses {{ result | safe }} for the analysis. The safe filter prevents the HTML tags in that content from being automatically escaped, allowing the formatting to appear on the page.

[PDF · Housing project · excerpts · original pp. 77, 83–85, 90, 92–93 ↗](../papers/housing-excerpts.pdf#page=25)

---

#### Further reading

<a name="en-browser-inspector"></a>

### 05　Once a script controls Chrome, why inspect both listings and detail pages in DevTools?

The first page supplies the property URLs. The second supplies the details of each property.

Figure 3.5 highlights a listing’s li in the Elements panel. Its children include an a element with class img and a div with class info. The code in Figure 3.7 uses div.title &gt; a to find the title links and reads their href values.

Figure 3.6 highlights div.content next to 基本属性, the basic attributes in the property information section. Its ul contains entries for the layout, floor, area and other attributes. The program in Figure 3.7 reads those entries with div.introContent ul &gt; li.

[PDF · Housing project · excerpts · original pp. 31–32 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>Reading path　<strong>Listing and detail pages</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-selenium/listing-flow" title="Selenium WebDriver · How does the script visit the detail pages and save one CSV row for each property?">Saving the data as CSV</a></sub>

<a name="en-listing-flow"></a>

### 06　How does the script visit the detail pages and save one CSV row for each property?

Figure 3.7 stores each property link in house_url_all and opens the detail pages with b.get(i). The page’s records go into val_all, with a fresh val for each property.

The script collects the district, subdistrict, development name, longitude, latitude, transaction time, sale price and unit price. It extracts the coordinates from resblockPosition in b.page_source. The div.msg label elements supply the listing and transaction statistics. The div.introContent ul &gt; li elements supply the layout, floor, area and other attributes. Each record is added with val_all.append(val).

Figure 3.8 defines the CSV header. Figure 3.7 uses csv_writer.writerow(x) for each row. The report counts 3,030 raw records. Page 33 reads the CSV into pandas, removes duplicate rows and saves 3,000 records in lianjia_data.csv.

[PDF · Housing project · excerpts · original pp. 31–33 ↗](../papers/housing-excerpts.pdf#page=5)

> <sub>Reading path　<strong>Saving the data as CSV</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/dataset-database" title="MySQL · Why use MySQL if Selenium has already written the property data to CSV?">CSV and MySQL</a></sub>
