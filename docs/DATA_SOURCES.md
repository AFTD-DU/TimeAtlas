# 数据来源与许可说明

## 当前实际使用

### 全球矢量底图
- 来源：OpenFreeMap Liberty，基于 OpenMapTiles / OpenStreetMap 数据。
- 样式地址：https://tiles.openfreemap.org/styles/liberty
- 用途：全球道路、聚落、地名、水系、土地覆盖等矢量底图。
- 许可与归属：底层 OpenStreetMap 数据遵守 ODbL 并须署名；OpenFreeMap 服务及样式使用须遵守其服务条款。地图界面显示 OpenFreeMap / OpenMapTiles / © OpenStreetMap 归属信息。
- 多语言标签：按当前应用语言优先读取 `name:xx`、`name_xx` 等字段；缺少译名时回退数据源原名或可用英文名称。不能保证每个地名都有目标语言翻译。
- 服务说明：https://openfreemap.org/quick_start/；OpenStreetMap 归属：https://www.openstreetmap.org/copyright

### 全球地形阴影
- 来源：Esri World Hillshade。
- 瓦片地址：`https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}`
- 用途：可开关的全球地形阴影叠加层，用于辅助识别山地、丘陵和地形起伏。
- 注意：这是预渲染阴影图，不是可查询高程的 DEM，也不提供 3D 地形高程分析。使用时遵守 Esri 服务条款并保留归属信息。

### 地点检索
- 来源：OpenStreetMap Nominatim
- 用途：将用户输入的地点关键词转换为候选地点与坐标。
- 应用会设置 User-Agent，并限制每次检索返回数量。
- 使用时应遵守 Nominatim 使用政策：https://operations.osmfoundation.org/policies/nominatim/
- OpenStreetMap 数据归属与许可说明：https://www.openstreetmap.org/copyright

## 当前接入的数据

### 全球行政区划边界
- 来源：geoBoundaries Open API。
- API：`https://www.geoboundaries.org/api/current/gbOpen/{ISO-3}/{ADM}/`。
- 当前接入范围：全球 ADM0 元数据目录；用户选择国家后优先请求 ADM1，仅当接口明确返回 404 或无可用元数据时才尝试 ADM2；网络错误、服务器错误和数据解析错误不会被误判为层级缺失。支持时继续下钻 ADM2 及更深层级。
- 地图交互：全球 ADM0 使用 CGAZ 复合边界总览；进入国家后使用逐国 gbOpen 边界绘制行政区。点击多边形或列表条目会选中要素，独立 GeoJSON 高亮层突出其边界，并在详情卡片展示要素 ID、父级 ID；用户再选择进入下一级。ADM2 及更深几何按当前父级 ID 过滤。
- 名称标注：行政区 SymbolLayer 读取 GeoJSON `shapeName` 属性；缩放级别低于 3 时不显示，达到该级别后由 MapLibre 符号碰撞检测自动抑制重叠标签。名称沿用数据源原始名称，不宣称已完成全部语言的行政区名称翻译。
- 几何：优先使用元数据中的 `simplifiedGeometryGeoJSON`，缺失时回退 `gjDownloadURL`。
- 展示属性：国家 ISO-3、行政层级、数据代表年份、来源和原始许可字段。
- 层级说明：各国行政制度不同，ADM1–ADM5 是数据集的层级标记，不等同于各国统一的“省/市/县”。部分国家可能缺少某一层级。
- 覆盖率审计：`scripts/audit_admin_coverage.py` 从 `ALL/ADM3`、`ALL/ADM4`、`ALL/ADM5` 汇总当前元数据；可选深度模式下载简化 GeoJSON，检查子级 `ADM{n-1}_ID` 是否存在及其值能否匹配父级 `shapeID`。通过仓库 Actions 的“审计全球 ADM3-ADM5 覆盖率”工作流每周自动生成元数据报告；也可手动启动深度检查。报告以 JSON/Markdown Artifact 输出，并按 ADM0 ISO 代码目录计算覆盖率和列出缺少记录的国家/地区。元数据记录数不等于主权国家数，字段匹配也不代表边界准确性已经人工验证。
- 父级关联：ADM1/ADM2 常见 `ADM0_ID`、`ADM1_ID`；ADM3 及以上只有在具体 GeoJSON 明确提供对应 `ADM{n-1}_ID` 时才允许按父级过滤下钻。字段缺失、覆盖不完整或父级 ID 为空时应用停止下钻，不将不完整的下级集合显示为某个父级的子区域。
- 许可：geoBoundaries Open 的边界可能适用 CC-BY 4.0 或 ODbL 兼容许可；必须逐图层核对 `boundaryLicense`、`licenseDetail` 和来源说明，不能把所有边界概括成同一种许可。
- 说明：全球 ADM0、选定国家的 ADM1/ADM2 已绘制为地图多边形；点击全球国家进入逐国数据，点击 ADM1 进入对应 ADM2 列表。ADM2–ADM5 可按数据情况逐级尝试；更深层级若缺少父级 ID 字段则停止下钻。

### 国家级人口统计
- 来源：WorldPop API v3，University of Southampton / WorldPop。
- API：`https://api.worldpop.org/v3/countries/{ISO-3}?year=2025`。
- 当前接入范围：国家级 2025 人口总量、面积/人口密度（仅展示接口实际返回字段中的人口总量、人口密度、数据年份和数据来源）。
- 使用方式：用户进入国家行政区浏览器后，按 ISO-3 请求统计摘要；本地缓存 24 小时；接口异常或字段缺失时显示不可用，不将缺失值当作 0。
- 重要限制：目前没有把 WorldPop GeoTIFF 转成地图瓦片，因此尚未接入全球人口栅格热力图；国家级统计摘要也不代表县市级人口已接入。
- 数据版本与许可：WorldPop Global2 R2025A，100 m 人口栅格汇总；API catalog 标示许可为 CC BY 4.0，正式分发时保留 WorldPop 数据集引用与署名。API 目录：https://api.worldpop.org/v3/catalog
- 数据范围与方法：https://api.worldpop.org/v3/documentation；数据年份、模型及来源以 API 响应为准。

## 后续候选数据源

| 数据主题 | 候选来源 | 接入要求 |
|---|---|---|
| 全球国界与海岸线 | Natural Earth | 标注比例尺、版本、公共领域声明及适用精度 |
| 道路、地名、水系 | OpenStreetMap | 遵守 ODbL、归属要求与服务政策 |
| 人口与经济 | WorldPop、联合国、世界银行、各国统计机构 | 已接入 WorldPop 国家级人口估算；栅格热力图、历史序列和各国官方统计仍需单独接入并标注口径 |
| 民族与语言 | 学术研究、官方统计与公开数据集 | 避免将复杂身份与分布简化成无争议边界 |
| 历史疆域 | 学术历史地图集、公开历史 GIS 数据 | 标注时代、史料依据、边界不确定性与研究者解释 |

## 数据展示规范
每个专题数据集正式上线前，必须记录：
- 数据集名称、发布机构与原始链接
- 版本号、发布日期、统计年份
- 空间尺度、地理口径与坐标参考系
- 许可、署名要求及再分发限制
- 精度限制、争议点与缺失范围

本文件列出的“候选来源”不代表相关数据已经下载或集成。


## 全球 ADM0 总览复合边界

- 数据产品：geoBoundaries CGAZ ADM0 全球复合边界。
- 当前地图服务：Esri Feature Service 图层 `geoBoundariesCGAZ_ADM0`，查询字段 `shapeGroup`（ISO-3）和 `shapeName`，几何以 EPSG:4326 GeoJSON 返回。
- 数据时效提示：该托管 Feature Service 元数据所示数据最后编辑时间为 2024-10-23；全球地图目前作为总览/点击入口，不应被描述为 2026 年最新国界快照。国家目录与进入国家后的 gbOpen 边界元数据则从 geoBoundaries current API 实时获取。后续应优先切换到有明确版本号的官方 CGAZ 下载，或在客户端使用当前 gbOpen 国家边界构建缓存总览。
- 用途：全球国家轮廓总览与点击入口；进入国家后，行政区数据仍通过 geoBoundaries gbOpen 国家级 API 加载。
- 重要差异：CGAZ 为全球拼接复合边界，争议区域按其发布定义处理；它不等同于每个国家自行主张的 gbOpen ADM0 边界。展示时必须保留该说明和数据归属。
- 数据说明与来源：https://www.geoboundaries.org/globalDownloads；geoBoundaries 文档说明 CGAZ 是简化、补齐边界的全球复合数据，需注明来源并遵守其 attribution 要求。


## 客户端缓存策略

- 行政区目录与层级元数据默认缓存 24 小时；全球 CGAZ 总览 GeoJSON 缓存 7 天；逐国行政区 GeoJSON 缓存 7 天。
- 缓存文件写入应用专属 cacheDir，以请求 URL 的 SHA-256 作为文件名；临时文件写入完成后再替换目标文件，降低写入中断造成损坏的概率。
- 缓存过期后优先尝试网络更新；网络请求失败时可回退已有缓存，提升弱网与短时离线情况下的可用性。
- HTTP 404 不回退旧缓存，避免将数据源明确表示的“该层级不存在”伪装成有效的旧边界。
- 这是应用缓存，不是用户可管理的离线地图包；系统可能清理 cacheDir，当前也没有缓存清理/下载管理界面。
