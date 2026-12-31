# 数据来源与许可说明

## 当前实际使用

### 地图底图样式
- 来源：MapLibre Demo Tiles
- 地址：https://demotiles.maplibre.org/style.json
- 用途：当前版本的在线地图演示样式。
- 注意：演示服务不构成生产级 SLA；正式版本应迁移到稳定、许可清晰且可持续的瓦片服务，并遵守其使用条款。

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

## 后续候选数据源

| 数据主题 | 候选来源 | 接入要求 |
|---|---|---|
| 全球国界与海岸线 | Natural Earth | 标注比例尺、版本、公共领域声明及适用精度 |
| 道路、地名、水系 | OpenStreetMap | 遵守 ODbL、归属要求与服务政策 |
| 人口与经济 | 联合国、世界银行、各国统计机构 | 标注年份、统计口径、缺失值与修订情况 |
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
