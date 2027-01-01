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


## NASA POWER 气候数据（0.6.0 起接入）

- 发布机构：NASA Langley Research Center，POWER 项目。
- API：`https://power.larc.nasa.gov/api/temporal/climatology/point`。
- 已接入字段：T2M（2 米气温）、RH2M（2 米相对湿度）、WS10M（10 米风速）、IMERG_PRECTOT（IMERG 卫星降水）。
- 查询方式：用户搜索并定位地点后，使用地点经纬度请求点位气候常年值；应用优先读取 API 年值，没有年值时对有效月份值求平均。
- 数据性质：气候统计值，不是实时天气；应用不自行推断未返回的值。
- 官方文档：https://power.larc.nasa.gov/docs/services/api/temporal/climatology/
- 服务说明：https://power.larc.nasa.gov/docs/services/
- 注意：NASA POWER 参数有各自的时间覆盖、空间分辨率与适用范围；后续需在详情中补齐参数元数据和代表时期。气候值不可直接当作地面气象站观测。

## 已核验的后续数据源（尚未作为原生地图图层接入）

| 主题 | 数据集 | 版本/覆盖 | 许可与限制 | 状态 |
|---|---|---|---|---|
| 全球河网 | HydroRIVERS v1 | 全球约 850 万河段，提取自 15 arc-second HydroSHEDS | 遵循 HydroSHEDS 许可条款；需署名 | 已核验，待地图切片/查询服务 |
| 全球湖泊 | HydroLAKES v1 | 全球面积至少 10 ha 的湖泊与水库，约 140 万个 | CC BY 4.0 | 已核验，待地图切片/查询服务 |
| 流域 | HydroBASINS | 全球多级流域边界 | 遵循 HydroSHEDS 数据许可 | 已核验，待地图切片/查询服务 |
| 语言与语系 | Glottolog 5.3 / 5.4 | 语言、方言、语系及地理点位数据 | CC BY 4.0；点位是语言位置参考，不等于连续语言领土边界 | 已核验，待制作地图专题 |
| 近现代历史疆域 | CShapes 2.0 | 独立国家与属地边界，1886–2019；CShapes-Europe 可追溯至 1816 | CC BY-NC-SA 4.0，存在非商业与相同方式共享限制 | 已接入 0.8.2 时间轴；仅近现代国家体系 |
| 全球人口栅格 | WorldPop Global2 R2025A | 100 m；2015–2030；国家和行政单元可查询 GeoTIFF | CC BY 4.0；移动端需瓦片化/按需裁切 | API 已接入国家摘要，栅格仍待实现 |
| 历史人口 | GHSL GHS-POP | 100 m / 1 km；1975–2030，五年间隔 | CC BY 4.0 | 已核验，待时间序列栅格接入 |
| 全球 DEM | Copernicus DEM GLO-30 / GLO-90 | 全球 30 m（公开覆盖范围）及 90 m；DSM 而非纯裸地 DTM | 按 Copernicus 数据条款使用；数据空缺和表面模型属性需说明 | 已核验；当前仅接入 Esri Hillshade 可视化 |
| 气候 | NASA POWER Climatology | 点位气候统计；参数和时间覆盖因指标而异 | NASA POWER 服务说明与数据引用要求 | 已接入点位气候常年值 |

### 许可与语义边界

- Glottolog 语言位置点不能被渲染为语言实际覆盖的完整面域；方言、双语区和语言使用者比例需独立来源。
- CShapes 只覆盖其研究定义的国家/属地体系和时间范围，不等于古代王朝或所有历史政权疆域；其 CC BY-NC-SA 许可限制必须在产品分发前评估。
- HydroRIVERS 有河流规模筛选阈值，不代表全球所有季节性溪流；HydroLAKES 的面积阈值意味着小于 10 ha 的水体可能缺失。
- Copernicus DEM GLO-30 是 DSM，建筑与植被可能影响高程；当前 hillshade 不能替代可查询高程 DEM。
- WorldPop 与 GHSL 是模型化/栅格化人口估算，不应称为逐户普查或官方实时人口。


## 已接入的全球语言与水文参考图层（0.7.0）

### Glottolog 语言位置点
- 来源：Glottolog 5.4 官方下载页所链接的 `languages_and_dialects_geo.csv`。
- 下载地址：https://zenodo.org/records/24104033/files/languages_and_dialects_geo.csv?download=1
- 数据字段：glottocode、name、ISO 639 代码、level、macroarea、latitude、longitude。
- 接入方式：仅选择 `level=language` 且经纬度有效的条目，转换为 GeoJSON Point 后交由 MapLibre 渲染；客户端缓存 30 天。
- 许可：CC BY 4.0。引用 Glottolog 5.4 并保留署名。
- 限制：这是语言位置点，不是语言领土多边形；不代表语言使用人口、语言活力、官方地位或边界。缺失坐标的语言不会显示。
- 官方下载说明：https://glottolog.org/download

### Esri Hydro Reference Overlay
- 服务：https://tiles.arcgis.com/tiles/P3ePLMYs2RVChkJx/arcgis/rest/services/Esri_Hydro_Reference_Overlay/MapServer
- 类型：全球水文参考栅格瓦片图层，已加入图层开关。
- 来源说明：全球小比例尺综合内容参考 HydroSHEDS 等来源；中等比例尺到大比例尺范围存在仅美国 NHDPlusV2 数据的情况。
- 许可与归属：Esri 服务；地图显示时须保留 Esri 归属，使用前应遵守服务条款。
- 限制：不是 HydroRIVERS 全量全球河网矢量数据库，不提供完整可查询河段属性；不能据此宣称已接入全球所有河流。


## 多语言地名与马来语支持
- 应用支持简体中文、英语、德语、法语、西班牙语、日语、韩语及马来语（Bahasa Melayu，`ms`）。
- 地图标签按界面语言优先匹配对应本地化字段，例如 `name:ms` / `name_ms`；底图未提供目标语言名称时回退数据源名称，不自动生成译名。
- 语言切换仅改变界面与名称字段优先级，不改变底层地理数据的覆盖范围、统计口径或准确度。

## 人口栅格点位查询与历史人口（0.8.1）

### WorldPop Global2 R2025A 点位查询
- API：`GET https://api.worldpop.org/v3/point?lon={longitude}&lat={latitude}&year={year}`。
- 客户端功能：在地图搜索并定位地点后，可选择 2015—2030 年，查询坐标所在的 100 m 栅格单元人口估算；结果显示数据年份、栅格面积、国家/行政单元（接口实际返回时）。
- 数据解释：返回的是包含该坐标的栅格单元人口，不是该地点、建筑或个人的精确人口；海上或未覆盖区域可能无值。接口纬度有效范围为 -60° 至 84°。
- 许可：WorldPop Global2 R2025A，CC BY 4.0；数据集 DOI：10.5258/SOTON/WP00839。API 文档：https://api.worldpop.org/v3/documentation。
- 状态：0.8.1 起已接入点位查询；全球人口栅格渲染瓦片仍未完成，不能将点位查询描述为全球人口热力图。

### GHSL GHS-POP R2023A 历史人口栅格
- 数据：European Commission Joint Research Centre 的 GHS-POP R2023A，全球人口栅格，1975—2030 年、五年间隔；提供 100 m、1 km、3 arc-second、30 arc-second 等分辨率/坐标系统组合。
- 数据值：每个栅格单元的人口数；2025 与 2030 属于短期空间显式预测，不应与历史估算混为实测人口。
- 许可：JRC 标注可在注明来源的条件下复用；GHSL 数据目录及数据包需保留具体产品版本和引用。产品 DOI：10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE。
- 官方产品页：https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php；下载向导：https://human-settlement.emergency.copernicus.eu/downloadWizard.php。
- 状态：数据产品和年份范围已核验；应用尚未完成全球栅格切片、瓦片服务、时间滑块联动与历史年份地图渲染。全球 100 m 文件体量较大，实施时优先评估 1 km/低分辨率全球瓦片与局部高分辨率按需加载。

## 独立水文专题数据（已核验，尚未完成应用级矢量瓦片）
- HydroRIVERS v1：全球约 850 万河段，纳入条件为集水面积至少 10 km² 或平均流量至少 0.1 m³/s；包含河段长度、河流级别、上游距离及估算流量等属性。不是所有季节性小溪的完整清单。官方页：https://www.hydrosheds.org/products/hydrorivers。
- HydroLAKES v1：全球约 140 万湖泊/水库，最小面积约 10 ha，含面积、岸线长度及估算水深/蓄水量等属性；CC BY 4.0。官方页：https://www.hydrosheds.org/products/hydrolakes。
- HydroBASINS：全球分级嵌套流域多边形，编码支持上下游拓扑关系。官方页：https://www.hydrosheds.org/products/hydrobasins。
- HydroSHEDS 不同产品的许可条件并非完全相同，必须按各产品页和随数据附带的许可文件分别核验；不得把某一子产品的 CC BY 许可套用于全部产品。官方 FAQ：https://www.hydrosheds.org/faq。
- 状态：当前应用仍只有 OSM 底图水体和 Esri 全球水文参考栅格；HydroRIVERS/HydroLAKES/HydroBASINS 原始矢量的地图切片、属性查询、流域上下游检索均未完成。

## 语言空间分布与民族数据的边界
- Glottolog 5.4 `languages_and_dialects_geo.csv` 提供有坐标的语言/方言参考点，CC BY 4.0；点位不代表连续语言领土、实际使用人口或语言活力。官方页：https://glottolog.org/download。
- Glottography 的 Asher & Moseley 2007 世界语言区域数据提供当代和传统语言使用区域集合，CC BY 4.0；数据是学术地图数字化和整理成果，传统区域在部分宏区使用当代区域作代理，必须在界面标注其推定/代理性质。来源：https://github.com/Glottography/asher2007world。
- 语言区域、语言位置点、民族自我认同分类、人口普查统计是不同数据对象。不得以语言分布面替代民族分布，也不得将行政区人口总量冒充族群人口。
- 状态：当前已接入 Glottolog 语言位置点；全球语言区域多边形与民族统计人口尚未集成。民族数据需逐国采用可追溯普查/学术来源并显示分类年份与统计口径。

## CShapes 2.0 近现代历史疆域（当前时间轴数据链路）

- 原始数据：ETH Zurich / International Conflict Research 的 CShapes 2.0，官方数据包与代码本入口：https://icr.ethz.ch/data/cshapes/。
- 当前在线读取：ldproxy demonstration deployment 的 CShapes OGC API（https://demo.ldproxy.net/cshapes），按 `datetime=YYYY-01-01` 请求对应日期有效的边界。该服务明确标注为示范部署，不是 ETH Zurich 的官方托管 SLA；若服务停用，客户端应提示数据服务不可用，后续优先迁移到自有数据服务或经许可处理的官方数据包。
- CShapes 2.0 属性语义以官方代码本为准：`fid` 是要素唯一编号，`statename` 是国家/属地名称，`startdate` / `enddate` 表示该记录的有效时期；`status` 区分独立国家、殖民地、保护国、租借地和占领地等政治状态。不得把所有面都解释为独立主权国家。
- 地图标签和点击详情使用 `statename`，要素高亮使用 `fid`。客户端不应使用未经代码本确认的通用字段名 `name`。
- 数据范围 1886—2019；数据记录的是法理边界/政治地位编码，不等于每个地点的实际军事控制范围。CShapes 2.0 许可 CC BY-NC-SA 4.0，非商业、署名、相同方式共享要求须遵守。
- 参考：CShapes 2.0 Codebook（字段定义）；ldproxy 数据集说明（有效日期过滤和服务来源）。该在线接口是访问方式，数据本体仍归属于 CShapes 2.0，不应把示范服务当成数据生产机构。

## 历史疆域数据的时间与许可
- CShapes 2.0：独立国家和属地边界，主体覆盖 1886—2019；CShapes-Europe 扩展可追溯至 1816。它不是古代王朝、帝国或所有历史政治实体的完整疆域库。
- 许可：CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享）；如果 TimeAtlas 未来采用商业分发、收费功能或不兼容的再分发方式，必须先获得许可兼容性审查或选择替代数据。
- 官方项目与许可：https://icr.ethz.ch/data/cshapes/；CRAN 包说明：https://cran.r-project.org/web/packages/cshapes/index.html。
- 状态：数据范围和许可已核验；尚未下载并转成应用可用的历史边界瓦片，也尚未与时间轴联动。每个年份应显示数据有效期、边界编码体系及缺失/争议说明。

## Copernicus DEM 与环境数据
- Copernicus DEM GLO-30 / GLO-90：全球 30 m / 90 m 数字表面模型（DSM），包含建筑、基础设施和植被，不等同于去除地物后的裸地 DTM；数据主要采集于 2011—2015 年，存在部分区域访问/公开覆盖差异。
- 官方入口：https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM；GLO-30 公众许可：https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf。
- 状态：当前应用仅有 Esri World Hillshade 阴影图像，不提供真实高程值查询；Copernicus DEM 的 COG/瓦片接入、点位高程查询、坡度/坡向派生专题尚未完成。
- NASA POWER 气候常年值已支持点位查询；其指标代表时期、空间分辨率与适用范围因参数而异，不能当作实时天气或地面气象站实测。

## 数据瓦片化实施规范
- 人口栅格：先处理数据投影、NoData、像元统计单位与色带，再生成 Web Mercator XYZ/PMTiles 或支持范围请求的 COG 服务；瓦片元数据必须携带数据年份、版本、分辨率、单位、色带和许可署名。
- 水文矢量：按 zoom 层级简化几何并生成 MVT/PMTiles；属性查询必须返回原始产品 ID、字段、版本和许可；河段上下游与 HydroBASINS 的共享 ID 关联应保留。
- 历史边界：以有效时间区间而不是单一年份标签表达，处理边界变更日期、争议区和缺失年份；时间轴只显示数据源实际支持的年份。
- Android 客户端不得一次下载全球原始 GeoTIFF/GeoDatabase；采用视野内瓦片、缓存上限、网络失败提示和图层关闭后停止请求。

## 0.8.2 应用可见功能修正

- geoBoundaries 全球行政区探索现可从主地图页直接进入；国家选择后按该国数据覆盖加载 ADM1—ADM5，父子关系以 shapeID / ADM{n}_ID 字段匹配。没有覆盖的层级明确显示无数据，不推测补齐。
- 城市和城镇通过 Nominatim 地点搜索，搜索结果不是全球统一城市行政区边界数据；返回条目按 addresstype 优先分类。
- CShapes 2.0 时间轴服务：`https://demo.ldproxy.net/cshapes/collections/boundary/items?datetime={YYYY}-01-01&limit=1000&f=json`，使用 `fid` 唯一 ID、`name` 名称属性；有效年份 1886—2019。数据源页面说明其为国家核心疆域，并标注 CC BY-NC-SA 4.0。仅限非商业用途，并须遵守署名与相同方式共享要求。来源：https://icr.ethz.ch/data/cshapes/；API 说明：https://github.com/ldproxy/demo/blob/main/doc/cshapes.md。
- 语言设置页使用纵向滚动容器；新增启动器矢量图标。
- 地图快捷入口让国家目录、国家 ADM 边界和下级行政区探索不再隐藏在百科子页内。


## 2027-01-01 数据状态校正与实现约束

- **CShapes 2.0 已在 0.8.2 时间轴中接入**：HistoricalTimeline.kt 直接请求按 datetime 过滤的 OGC API Features，并在应用内展示返回 GeoJSON。它不是待接入的纯数据源；但仅覆盖 1886—2019 年独立国家和属地，不代表古代王朝/帝国疆域。数据许可仍为 CC BY-NC-SA 4.0，商业用途须另行评估。
- **GHSL GHS-POP**：官方 R2023A 提供 1975—2030 年、五年间隔人口栅格；公开下载页面支持按瓦片选择，不能把“可下载”误当成现成 XYZ 瓦片服务。全球 100 m 处理成本高，开发顺序应先做 1 km 全球原型，再做 100 m 局部细节。
- **HydroSHEDS**：HydroRIVERS v1 约 850 万河段、HydroLAKES v1 约 140 万湖泊/水库、HydroBASINS 多级嵌套流域。全球原始矢量不可直接一次性塞入 Android；必须按区域/缩放级别切片或使用可按需读取的归档格式。各产品许可分别遵循官方产品页与随附协议。
- **Copernicus DEM**：GLO-30 Public 并非全球每个地区都完整公开；GLO-90 覆盖更广。Copernicus DEM 是 DSM，含建筑/植被表面影响。CDSE 文档说明部分 30 m 在线服务受授权用户类别限制，故优先验证公开 GLO-90 数据链路。
- **民族空间数据**：GeoEPR 描述政治相关族群的定居范围及相关政治变量，数据覆盖 1946—2023，CC BY-NC-SA 4.0；它不提供全球全体人口普查式族群人数，也不适合直接推算各多民族地区人口占比。其多边形无法表达混居和局部多样性。族群人数必须来自对应国家/地区官方人口普查或可靠统计表，保留原分类与年份。
- **语言区域**：Glottography 的 Asher & Moseley 世界语言区域数字化数据（6,992 个语言区域，CC BY 4.0）可作为语言区域候选；其内容是对 Atlas 地图的数字化，不等同于当代人口普查，也不能替代民族分布。
- **古代疆域**：不使用现代国界或语言分布反推古代疆域。每个政权实体应记录名称、别名、起止时间、史料/学术出处、边界类型（核心控制/声称/势力范围/不确定）、几何精度和置信等级；多来源冲突时并列展示，不强行合并为单一“准确疆界”。
- **设备测试限制**：GitHub Actions 只验证资源结构与 APK 编译，无法代替真实 Android 设备触控、地图渲染、内存和网络验收。需要实体设备或可复现的云设备测试结果后才能标记实机通过。


## Copernicus DEM GLO-90 点位查询（0.8.3 开发）
- Android 地点详情面板新增单点高程查询，调用 Open-Meteo Elevation API（`/v1/elevation`），该服务明确基于 Copernicus DEM 2021 GLO-90，约 90 m 分辨率，返回米制高程。
- 必须同时署名 Copernicus 与 Open-Meteo；应用明确说明这是 DSM（数字表面模型），建筑与植被会影响数值，不等同于裸地 DTM。
- 当前只实现坐标点查询，不是地图高程栅格图层，不提供坡度/坡向，也不代表已完成原生 DEM 瓦片化。
- API 文档：https://open-meteo.com/en/docs/elevation-api


## GHSL GHS-POP 公共对象存储补充核验（2027-01-01）
- AWS Open Data Registry 已登记匿名可读 S3 前缀：`s3://jrc-ghsl/ghs-pop/`，区域 `eu-central-1`，无需 AWS 账号即可用 `aws s3 ls --no-sign-request` 查看对象。该存储包含全球人口栅格产品，支持 100 m/1 km Mollweide 及 WGS84 3/30 arc-second 规格，时间范围 1975—2030、五年间隔。
- 适合 TimeAtlas 第一阶段全球原型的是 WGS84 30 arc-second（约 1 km）数据；100 m 全球数据体量更大，需分区和视野级服务化。
- WFP Source Cooperative 另有 GHSL 2025 epoch 的 3 arc-second COG 瓦片集合（348 个 10°×10°瓦片），其当前集合范围为纬度 -60.9° 至 89.1°，且只包含 2025 投影年；不能把它当作完整 1975—2030 历史全球覆盖。
- 以上是已核验的下载/托管路径，不代表 TimeAtlas 已接入 GHSL。仍需建立可重复的数据下载、瓦片化、托管和 Android 年份切换链路。


## 史前至现代历史数据（2027-01-01 纳入规划；尚未表示为应用已接入）

### 长时段历史人口
- **HYDE 3.3（优先接入候选）**：PBL Netherlands Environmental Assessment Agency / Utrecht University，覆盖 10000 BCE—2023 CE，约 5 arc-minute 全球栅格；包含总人口、城市/农村人口、人口密度及土地利用。属于历史模型重建，不是逐年普查；时间步长因时期而异，必须读取产品元数据，不可假设每年都有独立栅格。许可状态暂未解决：官方 HYDE 3.3 模型 README 声明 CC BY 3.0；OWID 快照元数据标为 CC BY 4.0；另有第三方索引将 DOI 权利字段列为 CC BY-NC-SA 4.0。DOI 页面自动访问受限，人工核验 DOI 记录及下载包随附许可文件前，不打包、不再分发。官方模型 README 说明栅格文件名形如 `popc_<yr>.asc`，纪元需结合 `yearBC_pop.zip` / `yearAD_pop.zip` 包名识别。
- 数据 DOI/下载入口：https://doi.org/10.24416/UU01-AEZZIT
- 参考说明：https://ourworldindata.org/population-sources
- 许可：数据发布页标示 CC BY 4.0；集成时保留完整作者、版本、DOI 和署名要求，并复核具体下载包内的许可文件。
- **与现有数据的关系**：GHSL GHS-POP（1975—2030）和 WorldPop（2015—2030）继续保留为各自独立数据集。与 HYDE 的重叠时期不应无说明拼接；必须在图例和详情卡展示数据源、分辨率、年份和估算方法。

### 史前与古代历史地理
- **World Historical Gazetteer（WHG）**：历史地点、名称、时段、来源及关联记录候选；覆盖史前至现代，但具体地区/时期覆盖不均。API 多数端点需要令牌，集成前核验 API 条款、数据导出许可和服务限制。文档：https://docs.whgazetteer.org/
- **Pleiades**：古典地中海历史地点数据库；时间信息附着于地点名称、位置和关系，可表达不完整年代。它是历史地点资源，不是古代帝国疆域边界数据。编辑规范：https://pleiades.stoa.org/help/editorial-guidelines
- **CHGIS**：中国历史地理信息候选来源，需按具体数据版本核验时间覆盖、行政单位语义、授权及可再分发条件后再纳入。
- 古代政权边界必须另行寻找可引用的历史地图集/GIS 研究数据。没有可靠边界证据时显示历史地点、核心区示意或不确定范围，不绘制伪精确国界。
- 史前考古文化区、聚落分布、农业扩散与政治疆域必须使用不同图层类别；文化分布不等于民族身份或国家领土。


## HydroSHEDS 与 HydroATLAS：河流、湖泊和流域的原始矢量数据

- **HydroRIVERS v1**：官方产品页确认约 850 万河段，提取自 15 arc-second HydroSHEDS 栅格；纳入条件为汇水区至少 10 km² 或长期平均流量至少 0.1 m³/s。提供河段长度、级序、上下游距离和流量估算。官方下载支持全球/分区 Shapefile 与 Geodatabase。来源：[官方产品页](https://www.hydrosheds.org/products/hydrorivers)。
- **HydroLAKES v1**：至少 10 ha 的湖泊/水库岸线面，约 140 万个；属性主要为面积、岸线长度和估算水深/水量/停留时间；CC BY 4.0。来源：[官方产品页](https://www.hydrosheds.org/products/hydrolakes)。
- **HydroBASINS v1**：全球嵌套子流域，Pfafstetter 1–12 级，最高细分层约 100 万个面；不覆盖南极洲；有标准（不插入湖泊）和 customized-with-lakes 两类。来源：[官方产品页](https://www.hydrosheds.org/products/hydrobasins)。
- **HydroATLAS v1**：包含 BasinATLAS、RiverATLAS、LakeATLAS，分别对应上述子流域、河段和湖泊，并增加水文、地形、气候、土地覆盖、土壤/地质和人类影响属性；官方页声明 CC BY 4.0。来源：[官方产品页](https://www.hydrosheds.org/hydroatlas)。
- **命名限制**：HydroSHEDS 官方 FAQ 明确说明，HydroRIVERS、HydroLAKES、HydroBASINS 无法普遍识别每条河流、水体或流域的名称。应用必须以来源 ID 识别要素；名称若来自 OSM 或国家水文机构，必须作为另一来源字段并披露匹配方法，不得由位置猜名。来源：[官方 FAQ](https://www.hydrosheds.org/faq)。
- **许可注意**：HydroRIVERS 与 HydroBASINS 遵循 HydroSHEDS 产品许可协议；HydroSHEDS 官方 FAQ 提醒不同产品可能因来源和合作关系而有不同限制。不能笼统标注所有产品均为 CC BY。HydroLAKES 与 HydroATLAS 官方产品页声明 CC BY 4.0。
