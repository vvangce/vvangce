# 更新个人主页

在仓库根目录使用 Python 3.9 或更高版本运行下列命令。只读取公开数据，无需安装依赖、登录或配置令牌。脚本不会创建提交或推送。

| 目的 | 命令 |
| --- | --- |
| 刷新全部公开数据 | `python tools/refresh.py` |
| 只同步 GitHub 置顶仓库及顺序 | `python tools/refresh.py --pins-only` |
| 更新近一年和历年日历、近期与更早动态 | `python tools/refresh.py --activity-only` |
| 从本地快照重新排版 | `python tools/refresh.py --offline` |
| 检查文件是否与本地快照一致 | `python tools/refresh.py --offline --check` |
| 核对 SVG 高度与中英文首页、年度页的行高 | `python -B tools/test_layout.py` |

GitHub 原生置顶会跟随你在网站上的操作。纸面上的入口在运行脚本后同步。检查 `git status` 和 `git diff`，确认后自行提交、推送。网站限流时可以分开更新置顶和活动。脚本无法确认公开数据时会保留原有内容。

## 日历与动态

- 首页显示近一年的贡献。「历年贡献」和「更早动态」都能点开右侧的小三角就地展开。选中年份后可查看当年的日历和动态，也可以从[独立年份列表](../years/README.md)进入。各年度页都可以切换语言、选择其他年份或返回主页。
- 年份列表中，每行的 12 个方块依次代表 1 至 12 月。按当月公开贡献次数分为 0、1、2 至 3、4 至 7、8 次及以上五档。右侧为年度合计。
- 首页的「近期动态」直接展示当月记录。点「更早动态」可以查看过去一年中其他有公开贡献的月份。月份和贡献次数仅供阅读。点仓库提交记录可查看当月提交，点具体的仓库或 Issue 可查看对应页面。
- GitHub README 用原生 `<details>` 实现折叠，用普通 Markdown 链接切换年份。浏览无需脚本或第三方服务。本地 HTML 预览把这些页面打包到一起，可以原地切换。

## 在同名仓库发布交互主页

将 `vvangce/` 作为仓库根目录推到 `vvangce/vvangce` 的 `main` 分支。[中文主页](../README.md)、[英文主页](../README.en.md)、[交互主页](../index.html) 和空文件 `.nojekyll` 都放在这一层。

推送前在仓库根目录运行 `git status --short --untracked-files=all`，检查新增文件是否一并纳入提交。以下四个目录保留原有路径。

- `assets/` 存放中英文图片。两种语言各自的 `archive.svg` 和 `housing.svg` 会被 `pins.py` 读取，生成置顶项目插图。
- `years/` 存放[年份选择页](../years/README.md)和各年的贡献日历、动态页面。
- `stack/` 存放[技术表](../stack/README.md)、双语笔记、PDF 阅读页和技术节选。
- `tools/` 存放生成脚本、模板和数据。交互主页还会从这里加载 `PaperLatin.woff2` 和 `PaperSC.woff2`，字体和许可文件一并保留。

第一次使用时按 [GitHub Pages 发布源设置](https://docs.github.com/zh/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) 进入 **Settings → Pages**，选择 **Deploy from a branch → main → /(root) → Save**。不需要另建仓库或自行编写工作流。

等 Pages 显示发布成功后，打开 [Git 笔记](https://vvangce.github.io/vvangce/#zh-note-git) 和 [英文 SSH 笔记](https://vvangce.github.io/vvangce/#en-note-ssh) 检查弹窗。再从 [GitHub 个人资料](https://github.com/vvangce) 点击一个星标。之后推送的静态文件会随该分支再次发布。需要更新贡献数、活跃项目等内容时，先在本地刷新数据，再提交和推送。

如果更换用户名、仓库名或 Pages 地址，更新 [reading.py](./reading.py) 中的 `PAGES`，同步修改本文示例链接，并重新生成主页。原生简介使用同名公开仓库的 README。

## 技术栈

主页在语言分布上方直接展示每个小栏目。技术名右上角的橙色星号表示这项技术已连接到 [step-by-step](https://github.com/vvangce/step-by-step) 的学习笔记。行尾的「…」表示这个栏目还收录了其他技术。点击分类可查看完整列表。主页和年度页右上角的橙色文字代表当前语言。

[stack.json](./stack.json) 统一维护中英文名称。把要优先展示的技术放进 `terms`，其余技术放进 `more`。只填写 `more` 时，主页优先显示前两项。每个小栏目按当前宽度补入能完整放下的名称，始终给右侧箭头留出空白。只有仍有条目未显示时，末尾才会出现「…」。一个名称可用单个字符串表示，也可按中文、英文的顺序写成数组。

设置 `"single_line": true` 可以收紧分隔点两侧的空白，窄屏上仍会为必显项目换行。「运行与调试」将 Node.js 和 CPython 固定在行首，用 `"more_first": "GDB"` 优先给 GDB 留出位置。其余名称根据宽度补入，显示顺序与详情一致。将窄屏上也要显示的名称放进 `terms`，其余名称按优先级放进 `more`。包管理与分发通过 `"more_before": "Docker Registry"` 把补入的条目放在 Docker Registry 前面。完整列表始终展示全部名称。

在仓库根目录运行 `python tools/refresh.py --offline` 即可重新生成两种语言的图和列表。[stack.py](./stack.py) 会检查分类和重复的技术名。常规数据刷新保留这份手动维护的技术栈，技术名不参与代码字节统计。

## 学习笔记

用浏览器打开仓库根目录的 [index.html](../index.html)。点带上标 `*` 的技术名，可以先读这个场景的背景，再逐题展开答案、查看对应的 PDF 页。较长的笔记把跨主题实例放在「延伸阅读」里。点击「展开全部」可在当前笔记内查找全文。

有关联的问答下方会出现灰色「思考链」。粗体是当前问题的要点。点带下划线的下一步，直接打开对应问题和答案。比如从 [Git 推送通知](../index.html#zh-note-git/push-delivery) 可以继续读[轮询与 Webhook](../index.html#zh-note-webhook/poll-push)，再追问[为什么家里能查更新，却收不到回调](../index.html#zh-note-dnat/push-home)。同一技术内的不同问题也可以直接跳转。

单题小窗的「下一问」只沿当前思考链前进。独立问题和末尾的问题都没有「下一问」。点底部的「查看全部」可以回到该技术的问题列表，并保持这一问展开。点「返回」或使用浏览器后退，能恢复之前展开的问题和阅读位置。按 Esc 或点 × 会关闭整组笔记。

地址保留语言、可选的年份、技术和具体问题。可以复制地址，直接分享[为什么回环通信也要用端口](../index.html#zh-note-tcp-ip-stack/ip-port)，或[英文版 SSH 认证](../index.html#en-2025-note-ssh/key-acceptance)。网页上的思考链和 Markdown 笔记使用同一套问题编号。问答可离线阅读，外部 PDF 需要联网。

GitHub 个人资料里的「开发实践」和「网络通信」各保留一张自适应图。点击名称或星号，浏览器会把图内坐标附在链接的 `#` 之后。交互页读取同一份排版数据，定位技术并打开小窗，地址会换成可复制的笔记链接。位置只用于这次匹配。直接分享笔记时，复制弹窗打开后的地址。

原生图片只传坐标，不传显示宽度。匹配按 GitHub 网页版个人资料的列宽计算。若换了窗口大小、从其他宽度的仓库视图打开，或客户端不传坐标，可能落到分类或另一条笔记。需要精确链接时，可从[中文技术表](../stack/README.md)或[英文技术表](../stack/README.en.md)点带星名称。每个名称直接链接到对应技术，无需计算位置。表格下方的折叠目录保留同一批 [Markdown 笔记](../stack/notes)，可在 GitHub 内阅读。

- [reading.json](./reading.json) 按 `stack.json` 的中文键匹配。技术名称出现在 PDF 正文、表格、图示或能核实来源的代码截图中才标星。单独出现在项目或个人补充中的技术保留原样。比如 VS Code 对应《由 SSH 引发的思考》第 36 页，Animate.css 对应《毕业设计》图 5.4 中的动画类，并结合[项目欢迎页的样式表](https://github.com/vvangce/house-price-prediction-web/blob/27e00d67cfc16ca5b161b5c023ce824128ea2c9e/myflask2/flaskProject/templates/welcome.html)确认。
- `entries` 中每项技术用稳定的 `id` 标识。`intro` 为场景介绍，`questions` 为这项技术的阅读顺序，`primary` 表示前几问属于正文。余下的问题放在「延伸阅读」中。
- 顶层 `questions` 按独立编号保存题目和回答，文字按中文、英文顺序填写。一个问题可以出现在多处，各技术的顺序互不影响。`refs` 每项为文档编号和 PDF 阅读器页序，范围可写成 `6-7,17-18`。`focus` 给出优先打开的原文页，省略时用第一处页码。
- 仅在前一问能自然引出后一问时添加 `chain`，每一步用 `[技术 ID, 问题 ID]` 定位。比如 `push-delivery` 的 `chain` 为 `[["webhook", "poll-push"], ["dnat", "push-home"]]`。当前问题和每个目标都需要一对中英文 `step` 短标题。第一步是下一问，第二步可省略。若提供第二步，它必须恰好是第一步的下一问。
- 同一道题无论收录在哪个技术下，后续问题都相同。独立问题和终点省略 `chain`。构建时检查问题归属、双语标题、引用页、重复目标、越级跳转和循环。更新内容后可用 `python tools/refresh.py --offline --check` 核对生成结果。
- 原文按 `step-by-step` 的固定版本引用，避免更新后页码漂移。[技术节选](../stack/papers/housing-excerpts.pdf) 仅包含已核对的毕业设计页面，`included` 记录原文页序。生成脚本会把原页码换算成节选内的位置。保留节选和对应校验值即可，无需上传原始毕业设计。
- 修改资料后运行 `python tools/refresh.py --offline`。它会同步重建首页、两份技术表、[独立笔记](../stack/notes)、交互版和 PDF 阅读页。常规更新保留手写问答。若替换来源，请核对版本、文档校验值和引用页。两种语言共用相同的来源和跳转位置。
- [interactive.py](./interactive.py) 把生成的图表和资料填入 [profile.html](./profile.html)。点击区域按 SVG 字形位置计算。小窗使用随附的 Source Serif 4 和 Noto Serif SC 字体子集。修改交互请编辑模板，生成的 `index.html` 会在下次运行时更新。

## 查看语言分布

用浏览器直接打开本地的 [中文 SVG](../assets/zh/languages.svg) 或 [英文 SVG](../assets/en/languages.svg)。鼠标移到扇区上，对应的语言行会高亮。移到语言名上也能定位扇区。细小的扇区会显示一个圆点，弧长仍按字节比例绘制。键盘可用 Tab 在图例之间移动。

GitHub README 以静态图片展示圆环和完整图例。右上角只显示语言总数。悬停联动需要在浏览器中直接打开 SVG 文件或本地 HTML 预览。刷新脚本会同时更新静态图形与独立 SVG 的交互样式。

## 如何统计

- `snapshot.json` 保留置顶列表、近一年和各个自然年的起止日期、非零日期的贡献次数和等级、按月整理的公开动态，以及各项目的语言字节数。
- 日历按 GitHub 公开贡献记录逐日绘制，包含提交、开设议题、创建仓库等多种贡献。动态从个人资料中读取本人的仓库提交和公开里程碑，其他事件可点击对应月份查看。语言统计排除 Fork，动态照常保留 GitHub 展示的建仓事件。
- 语言分布先把同一种语言的代码字节相加，再剔除 HTML，用剩余总字节数计算各语言占比。圆环按实际字节比例绘制，图例保留两位小数，低于 0.01% 的语言仍会显示。原始快照保留 HTML 字节数，排除项在 `refresh.py` 的 `EXCLUDED_LANGUAGES` 中设置。
- 公开代码项目的字节数取自 [GitHub 仓库语言接口](https://docs.github.com/en/rest/repos/repos#list-repository-languages)。排除 Fork、私有仓库和个人主页。学习仓库 `step-by-step` 仅计入从算法 PDF 中提取的代码。
- [逐文件字节记录](./algorithm-notes.json) 保存 PDF 固定版本、SHA-256 和每份代码摘录的字节数。截图按可见内容转录，保留代码内注释，统一使用 UTF-8 无 BOM 和 LF 换行。没有语言标记且 C 和 C++ 都适用的片段归到 C，只计算一次。排除 PDF 文件体积、正文、公式和伪代码。
- 日常刷新只在绘图时合并两份记录。PDF 版本变化时，核查新代码，更新逐文件字节记录和来源，再运行 `python tools/refresh.py --offline`。保留原始接口数据可避免重复累加。

## 保持排版

SVG 根元素的宽度用 `100%`，高度填这行实际占用的像素数，和 README 里的 `<img height="…">` 一致。比如标题行写 `height="44"`。如果宽高都用百分比，浏览器按图片自身尺寸排版时可能为这一行留出 150 像素，文字下面会多一大片空白。

Firefox 开启显示缩放时，图片占用的行高可能完全正确，里面的字和插图却被拉长。[graphics.py](./graphics.py) 的 `panel_layout()` 根据图片实际宽高比和行高还原绘图宽度，让横纵坐标等比缩放。布局断点也按同一宽高比判断。新增图块沿用 `Panel.finish()`。手工维护的 `hello.svg`、`archive.svg`、`housing.svg` 要保留同样的外层尺寸容器和内层绘图区。

改排版后，在 Firefox 和 Edge 里分别看 GitHub 主页和 Pages，检查标题字形、插图和语言圆环，再点星号核对笔记。可选的 `node tools/test_firefox.cjs` 需要 Playwright 和它的 Firefox 浏览器。它在独立测试环境里设置 Firefox 自身的显示缩放，对比桌面和窄屏在 1 倍、1.5 倍、2 倍下的实际截图。只改 Playwright 的 `deviceScaleFactor` 会漏掉这类变形。日常离线更新仍只需要 Python 标准库。

**限速回归。** 用本地 HTTP 服务分别打开 `index.html`、`index.html#en` 和 `index.html#zh-note-ssh`。禁用缓存并限速，看首屏图片请求是否集中在当前语言，标题和插图到齐时字形有没有移动。展开年份、更早动态并切换语言后，确认相应图片能显示。打包版 `file://` 也应能独立打开。详细原理见[维护约定](../AGENTS.md#慢网下的首屏)。

中英文 README、历年贡献列表和各年度页共用图表数据。每行内容的宽度合计为 90%，右边留出 GitHub 原生折叠标记的位置。相邻链接之间不要插入空格，保留普通行末尾的 `&emsp;`。脚本会改写两组 HTML 注释标记内的项目入口和统计图，并重建年份列表和年度页。

「历年贡献」与「更早动态」共用 `<summary dir="rtl">`。GitHub 会在折叠区下方留出 16 像素，`timeline.py` 生成的 `assets/year-margin.svg` 负责补齐这段底色，收起和展开各用一次。检查时两种状态都要看。Pages 和独立预览用自己的样式，无需这张图。

中英文首页左上角按 GitHub 置顶顺序显示前两个项目。Pinned 标题和两个仓库共占 58%，右侧语言切换占 32%。其余置顶项目在下方按顺序排列。项目插图沿用 `archive.svg` 和 `housing.svg`，新项目使用文件夹图标。中英文问候语和插图保存在各自的 `hello.svg` 中，刷新统计时会保留。

`pins.py` 维护项目插图映射，新仓库默认显示文件夹。`history.py` 读取公开年份和月份，`timeline.py` 生成动态及年度页面，`graphics.py` 绘制图表。`lettering.json` 使用 [Noto Serif SC](./NotoSerifSC-OFL.txt) 和 [Source Serif 4](./SourceSerif4-OFL.txt) 的部分字形轮廓，阅读时无需安装字体。
