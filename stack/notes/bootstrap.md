<a name="zh"></a>

← [开发实践](../README.md#development)　/　前端开发　·　[EN](#en)

## Bootstrap

前端使用 Bootstrap 构建响应式页面。起始页通过三个滑块介绍系统功能，预测页面则通过文本框、单选框、复选框和下拉选择框获取房屋信息。

<a name="zh-form-design"></a>

### 01　房价预测表单中，如何根据房屋信息的不同选择文本框、单选框、复选框和下拉选择框？

在后端处理前端的表单数据时，需要将其转化为模型能够接收的参数。因此，预测页面使用 Bootstrap 和响应式布局组件，设计了一个字段齐全的 HTML 表单，用于采集用户输入的房屋相关信息。

每个输入字段均设置了合适的控件类型，如文本输入框 input、单选框 radio、复选框 checkbox 与下拉选择框 select。

图 5.6 中，楼盘名称、建筑面积、楼层层数、建成年代和房屋配置各占一行。正文讲的户型，在图中对应「房屋配置」这一行，输入示例为「3室2厅1厨1卫」。这五行都通过 input-group 组合字段说明和输入框，输入框使用 form-control。其余选项通过 row 和栅格列进行排列。

以所在楼层和房屋朝向为例。所在楼层只需在高、中、低楼层中选择一项，使用单选框。房屋朝向可以同时选择东和南，使用复选框。户型结构、建筑类型等则使用下拉选择框。

表单中展示的字段说明是「建筑面积」，对应输入框的 name 为 s。第 76 页写到，点击「一键预测」后，整个表单通过 serialize() 方法序列化成键值对数据。后端接收到请求后，使用 request.values 提取参数。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、76–78、95 页 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>思考链　<strong>预测表单与输入控件</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-jquery/click-serialize" title="jQuery · 点击「一键预测」后，如何使用 jQuery 将表单序列化，再由 Flask 提取相应参数？">表单序列化与参数提取</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-values" title="Flask · 房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？">get 与 getlist</a></sub>

<a name="zh-form-values"></a>

### 02　房屋朝向可以多选，Flask 如何通过同一个 orientation 字段获取「东」和「南」两项？

图 5.13 中，房屋朝向同时勾选了东和南。前端通过 serialize() 方法将整个表单序列化成键值对数据，再以 POST 请求方式提交给后端的 /predict 路由处理。

在提取用户输入时，采用 request.values.get() 方法获取单选和文本框数据，配合 request.values.getlist() 获取多选项如「房屋朝向」。

再看图 5.8 的代码。通过 request.values.getlist("orientation") 取得多选的朝向，使用 for 循环逐项取出，并通过 f-string 定位到各特征列，将相应列置为 1.0。

对照图 5.13 勾选的两项，分别对应「房屋朝向_东」和「房屋朝向_南」。图 5.8 的列名中，「房屋朝向_东南」又是单独的一列。

[PDF · 毕业设计 · 技术节选 · 原第 76–80、84 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>get 与 getlist</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-flask/form-features" title="Flask · 用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？">模型输入参数的处理</a></sub>

<a name="zh-welcome-slides"></a>

### 03　起始页如何利用三个滑块对系统名和系统两大功能进行介绍？

起始页的详细内容由 welcome.html 完成，分别设置三个滑块，介绍系统名和系统的两大功能，并辅以背景图和介绍文字。

图 5.4 中，三个滑块分别对应三个 carousel-item，第一个还设置了 active。第一个标题为「基于机器学习的二手房分析 Web 端应用」，介绍文字为「预测二手房房价水平，给出综合投资建议」。

第二个标题为「梯度上升模型经超参数调优」，介绍文字写的是「使用可量化特征」和「模型给出预测价格」。第三个标题为「结合 AIGC」，介绍对非量化特征结合上级政策和城市发展方向给予综合投资建议。

图 5.5 展示的是尚未构建 Flask 时起始页的运行效果。页面内容仅在右侧的中间展示，左侧为导航栏，上下均存在预留空间。同样，也实现了利用三个滑块对系统名和系统两大功能的介绍。

[PDF · 毕业设计 · 技术节选 · 原第 73–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>起始页的三个滑块</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-animate-css/text-animation" title="Animate.css · 同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？">标题与介绍文字的动画</a></sub>

<a name="zh-text-animation"></a>

### 04　同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？

图 5.4 中，三个滑块都配有背景图和介绍文字。以第一个滑块为例，标题「基于机器学习的二手房分析 Web 端应用」写在 h2 标签中，介绍文字「预测二手房房价水平，给出综合投资建议」写在 p 标签中。

再看这两个标签的 class。h2 使用 animated fadeInDown，对应标题从上方淡入。p 使用 animated fadeInUp，对应介绍文字从下方淡入。下面两个滑块沿用了相同的写法。

图 5.5 展示了三个滑块运行后的画面。具体的类名在图 5.4 中，Animate.css 样式文件的引入可以在房价项目的 welcome.html 中核对。

[PDF · 毕业设计 · 技术节选 · 原第 74–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Frontend　·　[简中](#zh)

## Bootstrap

The welcome page uses three slides to introduce the site. The responsive prediction form uses text fields, radio buttons, checkboxes and select menus.

<a name="en-form-design"></a>

### 01　How does the Bootstrap form lay out typed values, floor choices and multiple orientations?

Figure 5.6 begins with five rows for the development name, floor area, number of floors, year of construction and room layout. The fifth row is labeled 房屋配置 and shows 3室2厅1厨1卫 as the example. Each input-group pairs a label with a form-control field. Rows and grid columns arrange related options horizontally below them.

The floor level uses radio buttons for a single choice among high, middle and low. The orientation checkboxes allow more than one direction, such as east and south. Select menus hold layout and building types. Page 78 shows the completed form.

The visible area label in figure 5.6 is 建筑面积. The field name is s. Page 76 describes how serialize() converts the form to key–value pairs and how the server reads the parameters through request.values.

[PDF · Housing project · excerpts · original pp. 70–73, 76–78, 95 ↗](../papers/housing-excerpts.pdf#page=14)

> <sub>Reading path　<strong>Prediction form controls</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-jquery/click-serialize" title="jQuery · When the prediction button is clicked, where does jQuery get the values and how does Flask identify them?">Serializing the form</a> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-values" title="Flask · How does a single field named orientation carry both east and south into Flask?">get and getlist</a></sub>

<a name="en-form-values"></a>

### 02　How does a single field named orientation carry both east and south into Flask?

In Figure 5.13, both east and south are checked. The front end uses serialize() on the form and submits the key-value pairs to /predict by POST.

On pages 79–80, Flask uses request.values.get() for text fields and single choices, and request.values.getlist("orientation") for the selected directions. A loop uses each value in an f-string to select the corresponding column and set it to 1.0.

The two selections correspond to 房屋朝向_东 and 房屋朝向_南. Figure 5.8 lists 房屋朝向_东南 as a separate column.

[PDF · Housing project · excerpts · original pp. 76–80, 84 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>get and getlist</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-flask/form-features" title="Flask · Why does Flask build a full row of zeros to estimate the price of just one home?">Preparing model inputs</a></sub>

<a name="en-welcome-slides"></a>

### 03　What do the three slides on the welcome page introduce?

The welcome page uses three carousel-item elements, with active on the first one. The slides pair background images with the application name and two features.

Figure 5.4 introduces a web application for analyzing second-hand homes. The second slide describes a tuned model using quantifiable features to estimate prices. The third covers the use of policy and urban development information for investment suggestions.

Figure 5.5 shows the page before Flask was built. The content changes in the middle of the right-hand side, with a menu on the left and space reserved above and below.

[PDF · Housing project · excerpts · original pp. 73–75 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>The three welcome slides</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-animate-css/text-animation" title="Animate.css · Why do the heading and caption on the same slide enter from different directions?">Animating the title and caption</a></sub>

<a name="en-text-animation"></a>

### 04　Why do the heading and caption on the same slide enter from different directions?

Figure 5.4 places the background image on the outer carousel-item. Inside it, the h2 heading and p caption have their own classes. Both include animated. The heading uses fadeInDown to enter from above, while the caption uses fadeInUp to enter from below.

All three slides use this pairing. The stills on page 75 show text placement and background. The class names on page 74 give the directions, and the project’s welcome.html confirms the Animate.css stylesheet.

[PDF · Housing project · excerpts · original pp. 74–75 ↗](../papers/housing-excerpts.pdf#page=11)
