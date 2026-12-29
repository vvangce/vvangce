# 更新个人主页

在仓库根目录使用 Python 3.9 或更高版本运行下列命令。只读取公开数据，无需安装依赖、登录或配置令牌。脚本不会创建提交或推送。

| 目的 | 命令 |
| --- | --- |
| 刷新全部公开数据 | `python tools/refresh.py` |
| 只同步 GitHub 置顶仓库及顺序 | `python tools/refresh.py --pins-only` |
| 更新近一年和历年日历、近期与更早动态 | `python tools/refresh.py --activity-only` |
| 从本地快照重新排版 | `python tools/refresh.py --offline` |
| 检查文件是否与本地快照一致 | `python tools/refresh.py --offline --check` |

GitHub 原生置顶会跟随你在网站上的操作。纸面上的入口在运行脚本后同步。检查 `git status` 和 `git diff`，确认后自行提交、推送。网站限流时可以分开更新置顶和活动。脚本无法确认公开数据时会保留原有内容。

## 日历与动态

- 首页默认显示近一年的贡献。点击日历下方的年份，进入同一语言的[年度页](../years/)。每页都能切换其他年份、中英文，或返回近一年。点击日历本身可查看 GitHub 原生记录。
- 「近期动态」默认展开，点击标题可收起。展开「更早动态」可以查看过去一年中有公开贡献的其他月份。点击月份查看原始动态，点击仓库提交记录查看该月对应的提交。
- GitHub README 用原生 `<details>` 实现折叠，用普通 Markdown 链接切换年份。浏览无需脚本或第三方服务。本地 HTML 预览把这些页面打包到一起，可以原地切换。

## 如何统计

- `snapshot.json` 保留置顶列表、近一年和各个自然年的起止日期、非零日期的贡献次数和等级、按月整理的公开动态，以及各项目的语言字节数。
- 日历按 GitHub 公开贡献记录逐日绘制，包含提交、开设议题、创建仓库等多种贡献。动态从个人资料中读取本人的仓库提交和公开里程碑，其他事件可点击对应月份查看。语言统计排除 Fork，动态照常保留 GitHub 展示的建仓事件。
- 语言分布把同一种语言的代码字节相加，再除以所有语言的总字节数。圆环直接按原始字节比例绘制，图例保留两位小数，低于 0.01% 的语言仍会显示。
- 公开代码项目的字节数取自 [GitHub 仓库语言接口](https://docs.github.com/en/rest/repos/repos#list-repository-languages)。排除 Fork、私有仓库和个人主页。学习仓库 `step-by-step` 仅计入从算法 PDF 中提取的代码。
- [逐文件字节记录](./algorithm-notes.json) 保存 PDF 固定版本、SHA-256 和每份代码摘录的字节数。截图按可见内容转录，保留代码内注释，统一使用 UTF-8 无 BOM 和 LF 换行。没有语言标记且 C 和 C++ 都适用的片段归到 C，只计算一次。排除 PDF 文件体积、正文、公式和伪代码。
- 日常刷新只在绘图时合并两份记录。PDF 版本变化时，核查新代码，更新逐文件字节记录和来源，再运行 `python tools/refresh.py --offline`。保留原始接口数据可避免重复累加。

## 保持排版

中英文 README 和各年度页共用图表数据。每行图片的宽度合计为 90%，右边留出 GitHub 原生折叠标记的位置。相邻链接之间不要插入空格，保留普通行末尾的 `&emsp;`。脚本会改写两组 HTML 注释标记内的项目入口和统计图，并重建年度页。

`pins.py` 维护项目插图映射，新仓库默认显示文件夹。`history.py` 读取公开年份和月份，`timeline.py` 生成动态及年度页面，`graphics.py` 绘制图表。`lettering.json` 使用 [Noto Serif SC](./NotoSerifSC-OFL.txt) 和 [Source Serif 4](./SourceSerif4-OFL.txt) 的部分字形轮廓，阅读时无需安装字体。
