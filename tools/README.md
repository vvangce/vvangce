# 更新个人主页

在仓库根目录使用 Python 3.9 或更高版本运行下列命令。只读取公开数据，无需安装依赖、登录或配置令牌。脚本不会创建提交或推送。

| 目的 | 命令 |
| --- | --- |
| 刷新全部公开数据 | `python tools/refresh.py` |
| 只同步 GitHub 置顶仓库及顺序 | `python tools/refresh.py --pins-only` |
| 只更新贡献日历和本月提交 | `python tools/refresh.py --activity-only` |
| 从本地快照重新排版 | `python tools/refresh.py --offline` |
| 检查文件是否与本地快照一致 | `python tools/refresh.py --offline --check` |

GitHub 原生置顶会跟随你在网站上的操作。纸面上的入口在运行脚本后同步。检查 `git status` 和 `git diff`，确认后自行提交、推送。网站限流时可以分开更新置顶和活动。脚本无法确认公开数据时会保留原有内容。

## 如何统计

- `snapshot.json` 保留置顶列表、日历起止日期、非零日期的贡献次数和等级、本月提交链接范围，以及各公开项目的语言字节数。
- 日历按 GitHub 公开贡献记录逐日绘制。近期动态列出本月提交次数最多的四个本人名下仓库，标题链接打开完整动态。日历包含多种贡献，不必与本月提交数相等。
- 代码占比取自 [GitHub 仓库语言接口](https://docs.github.com/en/rest/repos/repos#list-repository-languages)，按语言汇总各项目的字节数。排除 Fork、私有仓库、个人主页和只存笔记的 step-by-step。数值过小的语言保留在列表里。
- [算法笔记记录](./algorithm-notes.json) 包含核查过的 PDF 固定版本、页码和逐页计数。独立代码框算一组。只出现 C 和 C++ 共有语法、且缺少明确语言标记的示例单列。文档大小、行内术语、对照表、公式和伪代码不折算成源码字节。总语言数对两组名称去重。
- PDF 更新后，核对新版内容并手动修改记录中的来源、摘要和页码，再运行离线命令。日常刷新保留这份人工核查结果。

## 保持排版

两份 README 共用图表数据。每行的图片宽度合计为 100%，相邻链接之间不要插入空格。脚本会改写两组 HTML 注释标记内的项目入口和统计图。

`pins.py` 维护项目插图映射，新仓库默认显示文件夹。`graphics.py` 负责图表。`lettering.json` 使用 [Noto Serif SC](./NotoSerifSC-OFL.txt) 和 [Source Serif 4](./SourceSerif4-OFL.txt) 的部分字形轮廓，阅读时无需安装字体。
