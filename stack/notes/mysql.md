<a name="zh"></a>

← [开发实践](../README.md#development)　/　数据库　·　[EN](#en)

## MySQL

在 MySQL 中建立楼盘名称与经纬度的映射表，通过楼盘名称补全模型需要的两个特征。延伸阅读中的中间表和 SQL 视图出自另一份世界杯信息查询系统的数据库实训。

<details>
<summary>问题目录 · 共 8 问</summary>

- [爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？](#zh-dataset-database)
- [用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？](#zh-location)
- [将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？](#zh-test-address)
- [用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？](#zh-form-features)
- [世界杯信息查询系统中，为什么「球队新闻」关系的主码由球队编号和新闻编号共同组成？](#zh-sql-identity)
- [射手榜表中没有「场次」属性，建立射手榜视图时，怎样从小组赛积分榜中取得场次？](#zh-sql-views)
- [Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？](#zh-ssh-channels)
- [家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？](#zh-overlay-services)

</details>

<a name="zh-dataset-database"></a>

### 01　爬取结果已经保存为 CSV，MySQL 数据库在房价预测过程中又起什么作用？

第 14 页「数据爬取和存储」中，先将提取的每套房源数据按行写入 CSV 文件，使用现代化工具 DataGrip 将 CSV 数据存储至 MySQL 数据库。第 33 页「数据清洗」中演示的则是通过 pandas 直接读入 CSV 文件、进行行去重，再将结果保存为 lianjia_data.csv。

再看第 5 章「估价模型的本地部署和应用」。用户通过前端输入楼盘名、面积、房间数等信息，但用户并不会直接提供房产经纬度等精准地理数据。

这时，数据库的任务就是通过楼盘名称，自动检索对应的经度和纬度信息，为模型补全关键数值特征。图 5.8 中调用的 get_location() 函数，本质上封装了一个数据库查询操作。

[PDF · 毕业设计 · 技术节选 · 原第 13–14、16、31–33、70–72、80 页 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>思考链　<strong>数据爬取与存储</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/location" title="MySQL · 用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？">楼盘名称与经纬度的映射</a></sub>

<a name="zh-location"></a>

### 02　用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？

这个功能的设计初衷在于，用户通过表单输入楼盘名称等基本信息，但用户并不会直接提供房产经纬度等精准地理数据。这时，数据库的任务就是通过楼盘名称，自动检索对应的经度和纬度信息，为模型补全关键数值特征。

图 5.8 中，Flask 通过 request.values.get("buildings_name") 获取用户输入的楼盘名称。调用的 get_location() 函数本质上封装了一个数据库查询操作。查询语句为 select * from house.location where 楼盘名称=%s，通过调用 query(sql, name) 执行该语句。

图中 x["经度"] 取 get_location() 返回结果的 [0]，x["纬度"] 取 [1]。这个过程完成了用户输入的「楼盘名称」向「经度」和「纬度」的映射。两个特征将填充模型预测所需特征的空缺。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、79–80、83、95 页 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>思考链　<strong>楼盘名称与经纬度的映射</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/test-address" title="MySQL · 将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？">预测实证分析</a></sub>

<a name="zh-test-address"></a>

### 03　将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？

第 86 页的「预测实证分析」中，我们尝试更改楼盘名称为「擂鼓石大街 466 号」（岱宗山居）。经查地图，此房源临近泰山风景区、泰山学院等，周边配套完善。文中据此提出，该地段的二手房预测价格应该显著高于城市平均水平，下面来验证测试。

根据文中资料，岱宗山居多数房源建筑面积为 90–120 平方米。此次设定建筑面积为 100 平方米，户型为 2 室 2 厅 1 厨 1 卫，建筑总层数为 5 层，朝向选择南和北。介绍楼盘情况时写的建成年代为 2011 年，图 5.15 的表单中实际填写的是 2022 年。

楼盘名称通过 get_location() 映射为经纬度，再作为特征输入模型。第 87 页写的是「最终预测价格为 181.38 万元」。文中认为该地段的房价显著高于城市平均水平，并进一步讨论了将地理特征纳入建模流程的意义。

[PDF · 毕业设计 · 技术节选 · 原第 72–73、80、83、86–87 页 ↗](../papers/housing-excerpts.pdf#page=21)

<a name="zh-form-features"></a>

### 04　用户提交的是表单数据，为什么后端要先初始化一个包含所有特征的 DataFrame，并全部置零？

由于模型输入参数的格式要求与用户填写的内容存在一定差异，系统后端需要对这些原始参数进行加工处理。图 5.8 的 get_parameter 函数首先初始化一个包含所有模型所需特征的 DataFrame，并全部置零，目的是统一输入结构，避免缺失特征影响模型预测。

建筑面积、建成年代、楼层层数通过 float 进行数值转换。对于户型，第 71 页举例将「3室1厅1厨1卫」分解成独立字段。图 5.8 分别通过 [:1]、[2:3]、[4:5]、[6:7] 对 house_room 进行字符串切片，提取室、厅、厨、卫的数量。第 84 页实际填写的户型是「3室2厅1厨1卫」。

在处理分类变量时，使用独热编码（One-Hot），通过 f-string 精确定位到各特征列，将相应列置为 1。地理位置则通过调用 get_location() 获取经纬度信息。

《Python 笔记》中还单独介绍了 DataFrame 的列索引，即列标签。图 5.8 中的 columns=col 就是按模型训练时的特征结构指定各列的名称。

[PDF · 毕业设计 · 技术节选 · 原第 70–73、79–80、83–84 页 ↗](../papers/housing-excerpts.pdf#page=17)

[PDF · Python 笔记 · 第 57–59 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=57)

> <sub>思考链　<strong>模型输入参数的处理</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/location" title="MySQL · 用户填写楼盘名称，不直接提供经纬度，Flask 如何通过 MySQL 补全这两个特征？">楼盘名称与经纬度的映射</a> → <a href="https://vvangce.github.io/vvangce/#zh-note-mysql/test-address" title="MySQL · 将楼盘名称更改为「擂鼓石大街 466 号」后，如何验证该地段的二手房预测价格？">预测实证分析</a></sub>

---

#### 延伸阅读

<a name="zh-sql-identity"></a>

### 05　世界杯信息查询系统中，为什么「球队新闻」关系的主码由球队编号和新闻编号共同组成？

在《数据库实训》的 E-R 图中，球队与新闻之间是多对多的联系。第 28 页「心得总结」中写到，多对多的关系中，新建的关系中间表包含连接两个实体的主码，两个实体的码此时作为组成关系中间表的码的一部分。

具体到球队新闻，第 17 页的关系模式中有新闻编号、球队编号、球队名称和新闻标题。建表语句将球队编号 team_id 和新闻编号 info_id 共同作为主码。第 20–21 页又分别建立到球队表和新闻表的外键约束。

第 22 页以德国队的「球队新闻」视图举例。由于队伍和新闻众多，实训只在「球队新闻」表中为每个国家录入了 1 条数据，共 32 条，故不同国家的「球队新闻」视图中查得只有 1 条数据。

[PDF · 数据库实训 · 第 6–7、11–12、17、20–23、28 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E6%95%B0%E6%8D%AE%E5%BA%93.pdf#page=17)

<a name="zh-sql-views"></a>

### 06　射手榜表中没有「场次」属性，建立射手榜视图时，怎样从小组赛积分榜中取得场次？

《数据库实训》第 24 页中，实现「射手榜」视图需要利用射手榜表并按个人进球数降序排序。由于射手榜表中没有「场次」属性，而场次属性位于小组赛积分榜表中，故需要根据父子关系，连接中间所需表以寻找上游关系模式中的「场次」属性。

对照该页 SQL 语句，先通过排名连接射手榜表和球员表，再通过球队编号连接球员表和球队表，最后根据组别和组内排名连接球队表与小组赛积分榜表，取得场次。

第 19 页将组别和组内排名共同作为小组赛积分榜的主码。第 26 页另行建立「小组赛积分榜」视图时，使用 RANK 函数实现对不同组别的组内排名，按积分降序排序。

第 27 页还有一个单独的例子，以梅西的「球员以往联赛成绩」视图为例，先按中文名查得球员编号，再通过球员编号关联以往联赛成绩。

[PDF · 数据库实训 · 第 16、19–21、24–27 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E6%95%B0%E6%8D%AE%E5%BA%93.pdf#page=24)

<a name="zh-ssh-channels"></a>

### 07　Shell、HTTP 和 MySQL 共用一条 SSH 连接，SSH 是如何区分不同应用程序的数据的？

SSH 可以在一条已经建立的加密连接中同时创建多个相互独立的逻辑通道（Channel），这就是 SSH 的多路复用机制。

第 27 页的示意图中，一条连接到 22 端口的 TCP 连接承载一条 SSH 加密连接。其中 0 号通道用于 Shell，1 号通道用于 HTTP，2 号通道用于 MySQL。每个逻辑通道具有自己的通道编号、流量控制机制以及生命周期。

这也解释了前面封装图中 SSH 通道信息的作用。发送方在封装应用层数据时，会在 SSH 消息中携带相应的通道编号。接收方完成解密后，根据通道编号将数据分发至对应的逻辑通道。

再看第 27 页的时序图。依次发出的是 Shell 命令、HTTP 请求和 MySQL 请求，返回时却是 1 号通道的 HTTP 响应在前，0 号通道的 Shell 执行结果在后，最后才是 2 号通道的 MySQL 响应。

[PDF · 由 SSH 引发的思考 · 第 26–27、32 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>思考链　<strong>SSH 的多路复用机制</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-ssh-multiplexing/forward-choices" title="SSH 多路复用 · 一条 SSH 连接能否同时配置多条端口转发规则？不启动远程 Shell 能否进行端口转发？">多条转发规则共用 SSH 连接</a></sub>

<a name="zh-overlay-services"></a>

### 08　家庭电脑、实验室电脑和 Azure 服务器分别位于三个网络中，如何让它们像处于同一局域网中一样相互访问？

前面介绍的各种技术主要解决两台主机或某项具体服务之间的通信问题。如果用户拥有多台分布在不同网络环境中的设备，希望它们之间能够像处于同一局域网中一样相互访问，那么逐一配置端口映射或建立隧道就显得较为繁琐。

虚拟组网是在已有物理网络之上构建一个逻辑网络，给不同网络环境中的主机分配虚拟 IP 地址。

按第 55 页的例子，家庭电脑的虚拟 IP 为 100.64.0.1，实验室电脑为 100.64.0.2，Azure 服务器为 100.64.0.3。

加入同一个虚拟网络后，访问家庭电脑的 Flask 服务使用 100.64.0.1:5000，远程登录实验室 Linux 主机使用 100.64.0.2:22，访问 Azure 上的 MySQL 服务使用 100.64.0.3:3306。

[PDF · 由 SSH 引发的思考 · 第 55–56 页 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>思考链　<strong>虚拟组网与虚拟 IP</strong> → <a href="https://vvangce.github.io/vvangce/#zh-note-overlay-networking/overlay-routes" title="虚拟组网 · 加入同一虚拟网络的两台主机，是通过 P2P 直接通信，还是通过公网服务器中继？">虚拟组网的底层通信方式</a></sub>

---

<a name="en"></a>

← [Development Practices](../README.en.md#development)　/　Databases　·　[简中](#zh)

## MySQL

The housing project queries MySQL for coordinates by building name. The World Cup examples in further reading come from a separate database lab on join tables and SQL views.

<details>
<summary>Contents · 8 questions</summary>

- [Why use MySQL if Selenium has already written the property data to CSV?](#en-dataset-database)
- [How does Flask look up the longitude and latitude in MySQL from the development name?](#en-location)
- [How does the housing project use location in its Daizong Shanju test?](#en-test-address)
- [Why does Flask build a full row of zeros to estimate the price of just one home?](#en-form-features)
- [Why does the World Cup lab use both the team ID and the news ID as the key for a team–news row?](#en-sql-identity)
- [The scorers table has no matches-played column. How does its SQL view obtain one through three other tables?](#en-sql-views)
- [Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?](#en-ssh-channels)
- [Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?](#en-overlay-services)

</details>

<a name="en-dataset-database"></a>

### 01　Why use MySQL if Selenium has already written the property data to CSV?

Start with data preparation. Page 14 describes importing CSV data into MySQL through DataGrip. The deduplication example on pages 32–33 reads and writes CSV directly, saving the deduplicated rows in lianjia_data.csv.

At prediction time the form supplies a development name, while the model expects two coordinate columns. Pages 70–72 introduce a location table for that purpose. On page 80 get_location looks up the submitted name in MySQL, retrieving the location needed for this request.

The first stage preserves and cleans a batch of transactions. The second fills two missing inputs for one estimate.

[PDF · Housing project · excerpts · original pp. 13–14, 16, 31–33, 70–72, 80 ↗](../papers/housing-excerpts.pdf#page=9)

> <sub>Reading path　<strong>CSV and MySQL</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/location" title="MySQL · How does Flask look up the longitude and latitude in MySQL from the development name?">Mapping a name to coordinates</a></sub>

<a name="en-location"></a>

### 02　How does Flask look up the longitude and latitude in MySQL from the development name?

The form asks for the development name. The model needs longitude and latitude, so the application stores the mapping in MySQL.

Figure 5.8 reads the name with request.values.get("buildings_name"). On page 80, get_location() uses the statement select * from house.location where 楼盘名称=%s. The call query(sql, name) supplies the name.

Figure 5.8 uses [0] of the pair returned by get_location() for longitude and [1] for latitude. Once the feature row is complete, it calls predict(x).

[PDF · Housing project · excerpts · original pp. 70–73, 79–80, 83, 95 ↗](../papers/housing-excerpts.pdf#page=17)

> <sub>Reading path　<strong>Mapping a name to coordinates</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/test-address" title="MySQL · How does the housing project use location in its Daizong Shanju test?">The Daizong Shanju test</a></sub>

<a name="en-test-address"></a>

### 03　How does the housing project use location in its Daizong Shanju test?

On page 86, the report changes the property name to Daizong Shanju at 466 Leigushi Street. Its proximity to attractions and universities led to the expectation that the estimate would be above the city average.

The form supplies the property name, and get_location() maps it to longitude and latitude. The report describes typical floor areas of 90–120 m². Figure 5.15 uses 100 m², five floors, two bedrooms, two living rooms, one kitchen, one bathroom and south and north orientations. The description of the development gives 2011 as the construction year. The form in the figure shows 2022.

The estimate was about 1.8138 million yuan. On page 87 the author describes the result as above the city average and discusses the role of the location features.

[PDF · Housing project · excerpts · original pp. 72–73, 80, 83, 86–87 ↗](../papers/housing-excerpts.pdf#page=21)

<a name="en-form-features"></a>

### 04　Why does Flask build a full row of zeros to estimate the price of just one home?

Page 71 explains the difference between a form and the model input. One property becomes a single row of named features. Figure 5.8 lists the columns and builds a one-row DataFrame from zeros. Pages 57–59 of the Python notes also cover column labels and selecting columns by name.

The code converts floor area, construction year and the number of floors to numbers. The example 3室1厅1厨1卫 gives separate room, living room, kitchen and bathroom counts. In Figure 5.8 the slices [:1], [2:3], [4:5] and [6:7] select the first, third, fifth and seventh characters. The form in figure 5.13 shows 3室2厅1厨1卫 for the actual test.

The code uses f-strings to choose the one-hot columns for floor level, renovation and orientation and sets the selected columns to 1. The remaining indicators stay at 0. Longitude and latitude have no form controls. The application looks them up using the development name.

[PDF · Housing project · excerpts · original pp. 70–73, 79–80, 83–84 ↗](../papers/housing-excerpts.pdf#page=17)

[PDF · Python notes · pp. 57–59 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-py.pdf#page=57)

> <sub>Reading path　<strong>Preparing model inputs</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/location" title="MySQL · How does Flask look up the longitude and latitude in MySQL from the development name?">Mapping a name to coordinates</a> → <a href="https://vvangce.github.io/vvangce/#en-note-mysql/test-address" title="MySQL · How does the housing project use location in its Daizong Shanju test?">The Daizong Shanju test</a></sub>

---

#### Further reading

<a name="en-sql-identity"></a>

### 05　Why does the World Cup lab use both the team ID and the news ID as the key for a team–news row?

Pages 6–7 of the database lab draw the many-to-many relationship between teams and news. A team can have several stories and a story can involve several teams. A row in the join table records one such pairing.

The table on page 17 stores the news ID, team ID, team name and headline. Its definition makes the team ID and news ID a composite primary key. Pages 20–21 connect them to the team and news tables through foreign keys.

Page 22 uses Germany as the example for the news view, with one sample row for each of the 32 teams. Page 28 returns to the design and explains how both entity keys contribute to the key of the join table.

[PDF · Database lab · pp. 6–7, 11–12, 17, 20–23, 28 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E6%95%B0%E6%8D%AE%E5%BA%93.pdf#page=17)

<a name="en-sql-views"></a>

### 06　The scorers table has no matches-played column. How does its SQL view obtain one through three other tables?

Page 24 of the database lab starts with the missing column. The scorers table contains the player name, goals and penalties, while the page also needs matches played. The group standings hold that field.

The view joins scorers to players by rank and players to teams by team ID. It then matches both the group and the team’s rank within it to the group standings, retrieves matches played and sorts the results by goals scored in descending order.

Page 19 defines group and group rank as the composite key of the standings. The view on page 26 uses RANK within each group, ordering by points in descending order. On page 27 the separate view of Messi’s previous league results looks up his player ID by name and matches the statistics by that ID.

[PDF · Database lab · pp. 16, 19–21, 24–27 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/cs-%E6%95%B0%E6%8D%AE%E5%BA%93.pdf#page=24)

<a name="en-ssh-channels"></a>

### 07　Shell, HTTP and MySQL share one SSH connection. How do out-of-order replies reach the right application?

Page 27 draws a TCP connection to port 22, an encrypted SSH connection above it and separate logical channels inside. In this diagram, channel 0 carries the shell, 1 carries HTTP and 2 carries MySQL.

The sender includes a channel number. The receiver decrypts the message and dispatches its bytes by that number. The diagram sends a shell command, an HTTP request and a MySQL request in that order. The HTTP reply comes back first, followed by the shell output and then the MySQL reply. Each is dispatched to its own channel. Each channel has its own flow control and lifetime. The numbers belong to this example.

[PDF · Reflections on SSH · pp. 26–27, 32 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=27)

> <sub>Reading path　<strong>SSH multiplexing</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-ssh-multiplexing/forward-choices" title="SSH multiplexing · Can one SSH connection handle multiple forwards without an interactive shell?">Multiple rules, one connection</a></sub>

<a name="en-overlay-services"></a>

### 08　Once Flask at home, SSH in the lab and MySQL in the cloud share a virtual network, which endpoints do clients use?

The previous examples deal with two hosts or an individual service. With several devices on different physical networks, setting up mappings or tunnels one by one becomes cumbersome. The example on page 55 builds a logical network on top of those networks and assigns virtual IP addresses to the three hosts.

The home Flask service uses 100.64.0.1:5000, the lab Linux login uses 100.64.0.2:22 and MySQL in Azure uses 100.64.0.3:3306.

[PDF · Reflections on SSH · pp. 55–56 ↗](https://raw.githubusercontent.com/vvangce/step-by-step/6e983e72424a7cfc42aee3c1cd5bf19d7f7ac52c/cs/dev/cs-dev-%E7%94%B1SSH%E5%BC%95%E5%8F%91%E7%9A%84%E6%80%9D%E8%80%83.pdf#page=55)

> <sub>Reading path　<strong>Virtual addresses</strong> → <a href="https://vvangce.github.io/vvangce/#en-note-overlay-networking/overlay-routes" title="Overlay networking · Do two hosts on a virtual network communicate directly over P2P or through a public relay?">Direct or relayed</a></sub>
