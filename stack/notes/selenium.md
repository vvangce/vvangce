<a name="zh"></a>

← [开发实践](../README.md#development)　/　自动化　·　[EN](#en)

## Selenium WebDriver

以 Chrome WebDriver 为例，创建 Selenium 浏览器实例，分析一、二级页面的 HTML 标签结构，获取每套二手房的详细信息，再将爬取结果按行保存为 CSV。

<a name="zh-driver-path"></a>

### 01　创建 Selenium 浏览器实例时，如何启动 Chrome 并使自动化程序接管？

首先安装 Chrome 浏览器及对应版本的 ChromeDriver，确保与本地浏览器兼容。下面以 Chrome WebDriver 为例，创建 Selenium 浏览器实例，启动 Chrome 并使得自动化程序接管。

看图 3.4。先创建 ops = ChromeOptions()，使用 Popen 启动 Chrome，指定的远程调试端口为 13141。接下来通过 ops.add_experimental_option 将 debuggerAddress 设置为 localhost:13141。

图中最后一行写的是 b = Chrome(options=ops, service=service)，旁边的注释是「接管浏览器」。再看图 3.7，后面通过 b.get 访问二手房成交查询页面。

[PDF · 毕业设计 · 技术节选 · 原第 13–14、31–32 页 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>思考链　<strong>创建 Chrome 浏览器实例</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-browser-devtools/browser-inspector" title="浏览器调试器 · 为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？">分析一、二级页面的标签结构</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-selenium/listing-flow" title="Selenium WebDriver · 如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？">爬取结果的转换与保存</a></sub>

<a name="zh-browser-inspector"></a>

### 02　为什么要分别分析二手房成交一级列表页面和二级详情页面的 HTML 标签结构？

分析二手房成交查询页面中的 HTML 标签结构时，需要分别查看一级成交列表页面和二级成交二手房详细信息页面。

图 3.5 是二手房成交一级列表页面。浏览器开发者工具的 Elements 中选中了一条房源对应的 li，展开后能看到 class 为 img 的 a 标签和 class 为 info 的 div。再看图 3.7 的程序，获取该页所有房子的 URL 时，用的是选择器 div.title &gt; a，取出的是 href。

图 3.6 是二手房成交二级详情页面。在「基本信息」中，图上标出的是「基本属性」右边的 div.content。展开后能看到一个 ul，下面的 li 分别列出房屋户型、所在楼层、建筑面积、户型结构等属性。图 3.7 用 div.introContent ul &gt; li 逐项取得这些信息。

[PDF · 毕业设计 · 技术节选 · 原第 31–32 页 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>思考链　<strong>分析一、二级页面的标签结构</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-selenium/listing-flow" title="Selenium WebDriver · 如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？">爬取结果的转换与保存</a></sub>

<a name="zh-listing-flow"></a>

### 03　如何从一级列表页面依次进入二级详情页面，并将每套二手房的详细数据按行保存为 CSV？

图 3.7 中，house_url_all 存放当前页所有房子的 URL。遍历 house_url_all，通过 b.get(i) 依次进入每套二手房的详情页面。

val_all 存放单页的详细数据，val 存放单个房子的详细数据。进入一个详情页面后，先创建 val，再依次添加区域、子区域、楼盘名称、经度、纬度、成交时间、成交价和成交单价。其中经纬度从 b.page_source 中的 resblockPosition 提取。

接下来遍历 div.msg label，取得挂牌价格、成交周期、调价、带看、关注、浏览等信息。再遍历 div.introContent ul &gt; li，取得房屋户型、所在楼层、建筑面积等属性。最后通过 val_all.append(val) 将单个房子的详细数据加入当前页的列表。

图 3.8 设置 CSV 格式的属性名。图 3.7 中通过 csv_writer.writerow(x) 按行写入。最终我们爬取到 3030 条未经处理的二手房详细数据。

打开 CSV 文件，查看爬取效果。第 33 页使用 pandas 库，对读入的 CSV 文件进行行去重，最终得到 lianjia_data.csv。完成去重后，二手房数据刚好 3000 条。

[PDF · 毕业设计 · 技术节选 · 原第 31–33 页 ↗](../papers/housing-excerpts.pdf#page=5)

> <sub>思考链　<strong>爬取结果的转换与保存</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/dataset-database" title="MySQL · 爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？">数据爬取与存储</a></sub>

<a name="zh-dataset-database"></a>

### 04　爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？

第 14 页「数据爬取和存储」中，先将提取的每套房源数据按行写入 CSV 文件，使用现代化工具 DataGrip 将 CSV 数据存储至 MySQL 数据库。第 33 页「数据清洗」中演示的则是通过 pandas 直接读入 CSV 文件、进行行去重，再将结果保存为 lianjia_data.csv。

再看第 5 章「估价模型的本地部署和应用」。用户通过前端输入楼盘名、面积、房间数等信息，但用户并不会直接提供房产经纬度等精准地理数据。

这时，数据库的任务就是通过楼盘名称，自动检索对应的经度和纬度信息，为模型补全关键数值特征。图 5.8 中调用的 get_location() 函数，本质上封装了一个数据库查询操作。

[PDF · 毕业设计 · 技术节选 · 原第 13–14、16、31–33、70–72、80 页 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>思考链　<strong>数据爬取与存储</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/location" title="MySQL · 用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？">楼盘名称与经纬度的映射</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Automation　·　[简中](#zh)

## Selenium WebDriver

A property’s information spans a list and a detail page. The notes follow the browser session through to the fields written to CSV and the difference between raw and deduplicated records.

<a name="en-driver-path"></a>

### 01　Why does Figure 3.4 use the same port when starting Chrome and connecting WebDriver?

Page 14 pairs the installed Chrome browser with a compatible version of ChromeDriver. In Figure 3.4 the script creates ops = ChromeOptions() and then starts Chrome using Popen with its remote debugging port set to 13141.

The ChromeOptions object sets debuggerAddress to localhost:13141, pointing to that browser instance. The last line, b = Chrome(options=ops, service=service), is annotated as the point where the program takes control of the browser.

In Figure 3.7 the script uses b.get to open the listings page, collects the property links and then visits the detail pages.

[PDF · Housing project · excerpts · original pp. 13–14, 31–32 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>Reading path　<strong>Creating the Chrome instance</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-browser-devtools/browser-inspector" title="Browser debugger · Once a script controls Chrome, why inspect both listings and detail pages in DevTools?">Listing and detail pages</a> → <a href="https://vvangce.github.io/vvangce/#en-note-selenium/listing-flow" title="Selenium WebDriver · How does the script visit the detail pages and save one CSV row for each property?">Saving the data as CSV</a></sub>

<a name="en-browser-inspector"></a>

### 02　Once a script controls Chrome, why inspect both listings and detail pages in DevTools?

The first page supplies the property URLs. The second supplies the details of each property.

Figure 3.5 highlights a listing’s li in the Elements panel. Its children include an a element with class img and a div with class info. The code in Figure 3.7 uses div.title &gt; a to find the title links and reads their href values.

Figure 3.6 highlights div.content next to 基本属性, the basic attributes in the property information section. Its ul contains entries for the layout, floor, area and other attributes. The program in Figure 3.7 reads those entries with div.introContent ul &gt; li.

[PDF · Housing project · excerpts · original pp. 31–32 ↗](../papers/housing-excerpts.pdf#page=4)

> <sub>Reading path　<strong>Listing and detail pages</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-selenium/listing-flow" title="Selenium WebDriver · How does the script visit the detail pages and save one CSV row for each property?">Saving the data as CSV</a></sub>

<a name="en-listing-flow"></a>

### 03　How does the script visit the detail pages and save one CSV row for each property?

Figure 3.7 stores each property link in house_url_all and opens the detail pages with b.get(i). The page’s records go into val_all, with a fresh val for each property.

The script collects the district, subdistrict, development name, longitude, latitude, transaction time, sale price and unit price. It extracts the coordinates from resblockPosition in b.page_source. The div.msg label elements supply the listing and transaction statistics. The div.introContent ul &gt; li elements supply the layout, floor, area and other attributes. Each record is added with val_all.append(val).

Figure 3.8 defines the CSV header. Figure 3.7 uses csv_writer.writerow(x) for each row. The report counts 3,030 raw records. Page 33 reads the CSV into pandas, removes duplicate rows and saves 3,000 records in lianjia_data.csv.

[PDF · Housing project · excerpts · original pp. 31–33 ↗](../papers/housing-excerpts.pdf#page=5)

> <sub>Reading path　<strong>Saving the data as CSV</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/dataset-database" title="MySQL · Why use MySQL if Selenium has already written the property data to CSV?">CSV and MySQL</a></sub>

<a name="en-dataset-database"></a>

### 04　Why use MySQL if Selenium has already written the property data to CSV?

Start with data preparation. Page 14 describes importing CSV data into MySQL through DataGrip. The deduplication example on pages 32–33 reads and writes CSV directly, saving the deduplicated rows in lianjia_data.csv.

At prediction time the form supplies a development name, while the model expects two coordinate columns. Pages 70–72 introduce a location table for that purpose. On page 80 get_location looks up the submitted name in MySQL, retrieving the location needed for this request.

The first stage preserves and cleans a batch of transactions. The second fills two missing inputs for one estimate.

[PDF · Housing project · excerpts · original pp. 13–14, 16, 31–33, 70–72, 80 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>Reading path　<strong>CSV and MySQL</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/location" title="MySQL · How does Flask look up the longitude and latitude in MySQL from the development name?">Mapping a name to coordinates</a></sub>
