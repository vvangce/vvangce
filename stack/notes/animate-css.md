<a name="zh"></a>

← [开发实践](../README.md#development)　/　前端开发　·　[EN](#en)

## Animate.css

起始页分别设置了三个滑块，辅以背景图和介绍文字。图 5.4 中，标题和说明分别使用 fadeInDown 和 fadeInUp，样式文件可在项目的 welcome.html 中核对。

<a name="zh-text-animation"></a>

### 01　同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？

图 5.4 中，三个滑块都配有背景图和介绍文字。以第一个滑块为例，标题「基于机器学习的二手房分析 Web 端应用」写在 h2 标签中，介绍文字「预测二手房房价水平，给出综合投资建议」写在 p 标签中。

再看这两个标签的 class。h2 使用 animated fadeInDown，对应标题从上方淡入。p 使用 animated fadeInUp，对应介绍文字从下方淡入。下面两个滑块沿用了相同的写法。

图 5.5 展示了三个滑块运行后的画面。具体的类名在图 5.4 中，Animate.css 样式文件的引入可以在房价项目的 welcome.html 中核对。

[PDF · 毕业设计 · 技术节选 · 原第 74–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

<a name="zh-welcome-slides"></a>

### 02　起始页如何利用三个滑块对系统名和系统两大功能进行介绍？

起始页的详细内容由 welcome.html 完成，分别设置三个滑块，介绍系统名和系统的两大功能，并辅以背景图和介绍文字。

图 5.4 中，三个滑块分别对应三个 carousel-item，第一个还设置了 active。第一个标题为「基于机器学习的二手房分析 Web 端应用」，介绍文字为「预测二手房房价水平，给出综合投资建议」。

第二个标题为「梯度上升模型经超参数调优」，介绍文字写的是「使用可量化特征」和「模型给出预测价格」。第三个标题为「结合 AIGC」，介绍对非量化特征结合上级政策和城市发展方向给予综合投资建议。

图 5.5 展示的是尚未构建 Flask 时起始页的运行效果。页面内容仅在右侧的中间展示，左侧为导航栏，上下均存在预留空间。同样，也实现了利用三个滑块对系统名和系统两大功能的介绍。

[PDF · 毕业设计 · 技术节选 · 原第 73–75 页 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>思考链　<strong>起始页的三个滑块</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-animate-css/text-animation" title="Animate.css · 同一个滑块中的标题和介绍文字，为什么会分别从上方和下方淡入？">标题与介绍文字的动画</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Frontend　·　[简中](#zh)

## Animate.css

Figure 5.4 gives each of the three slides a heading with fadeInDown and a caption with fadeInUp. The project’s welcome.html imports the corresponding stylesheet.

<a name="en-text-animation"></a>

### 01　Why do the heading and caption on the same slide enter from different directions?

Figure 5.4 places the background image on the outer carousel-item. Inside it, the h2 heading and p caption have their own classes. Both include animated. The heading uses fadeInDown to enter from above, while the caption uses fadeInUp to enter from below.

All three slides use this pairing. The stills on page 75 show text placement and background. The class names on page 74 give the directions, and the project’s welcome.html confirms the Animate.css stylesheet.

[PDF · Housing project · excerpts · original pp. 74–75 ↗](../papers/housing-excerpts.pdf#page=11)

<a name="en-welcome-slides"></a>

### 02　What do the three slides on the welcome page introduce?

The welcome page uses three carousel-item elements, with active on the first one. The slides pair background images with the application name and two features.

Figure 5.4 introduces a web application for analyzing second-hand homes. The second slide describes a tuned model using quantifiable features to estimate prices. The third covers the use of policy and urban development information for investment suggestions.

Figure 5.5 shows the page before Flask was built. The content changes in the middle of the right-hand side, with a menu on the left and space reserved above and below.

[PDF · Housing project · excerpts · original pp. 73–75 ↗](../papers/housing-excerpts.pdf#page=11)

> <sub>Reading path　<strong>The three welcome slides</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-animate-css/text-animation" title="Animate.css · Why do the heading and caption on the same slide enter from different directions?">Animating the title and caption</a></sub>
