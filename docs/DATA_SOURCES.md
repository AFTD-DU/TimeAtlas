# 数据来源与许可说明

## 数据托管与分发原则（2027-01-02）

TimeAtlas 由个人维护，不依赖自建数据中心或付费专属服务器。大型原始数据优先由官方机构托管，应用按需访问；GitHub 主要保存代码、文档、机器可读目录、校验报告和小型许可合规资源。区域/专题离线包规划由用户自主选择下载到本地。

- 第三方免费服务存在配额、速率限制、条款和可用性边界，不视为无限或永久资源。
- 未核验许可、署名、衍生作品和再分发条款前，不将原始数据复制到 GitHub、Pages、CDN 或离线包。
- 公开托管的派生瓦片必须记录生成脚本、输入数据版本、参数、许可依据和校验和。
- 数据目录应指向官方原始来源，并区分官方直连、项目静态资源、用户本地导入和可选社区镜像。
- 具体分层、缓存与下载验收规范见 [零自建服务器与数据分发架构](FREE_INFRASTRUCTURE_AND_DISTRIBUTION.md)。

## HydroSHEDS v2 版本策略（2027-01-02）

HydroSHEDS v2 已于 2026 年 7 月发布美洲首批数据，不应再简单描述为“只有核心栅格”。官方首批包括：
- 1 arc-second（约 30 m）核心栅格：Flow Direction、Flow Accumulation 等。
- 河流网络矢量（RIV），官方发布说明称美洲区域约 2,100 万条河段。
- HydroBASINS v2 Beta 排水流域数据。
- 首批空间范围为北美洲、中美洲和南美洲，不是全球完整覆盖；其他区域仍在分阶段发布。
- 来源：HydroSHEDS 官方发布说明 https://www.hydrosheds.org/news/hydrosheds-v2-for-the-americas；官方 v2 页面 https://www.hydrosheds.org/hydrosheds-v2；DLR 数据门户 https://eodata.dlr.de/en/datasets/hydrosheds_v2。

TimeAtlas 的版本策略：
- 保留已审计的 HydroRIVERS v1、HydroBASINS v1c 和 HydroLAKES v1 全球次级矢量产品，作为当前全球连续覆盖基线。
- 将 HydroSHEDS v2 美洲 RIV、BAS Beta 和 1 arc-second 栅格作为独立新版本候选，先核实实际下载包、字段、拓扑、许可和区域边界，再考虑接入。
- v2 美洲数据可用于补充和对比美洲高分辨率河网/流域，但不能直接覆盖全球 v1 其余区域，也不能将 v1/v2 拼接后隐去版本差异。
- 下载包的再分发许可必须逐包核对；官方产品介绍、第三方门户元数据和实际压缩包许可证不能互相替代。
- HydroLAKES v1 是独立的全球湖泊次级产品；目前不能把它标注为 HydroSHEDS v2 湖泊数据。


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

### HydroLAKES v1 实际下载与结构审计记录（2027-01-02）

- 官方产品页：https://www.hydrosheds.org/products/hydrolakes
- 实际下载 URL：https://data.hydrosheds.org/file/hydrolakes/HydroLAKES_polys_v10_shp.zip
- GitHub Actions 下载审计：成功，run 53231158069；Artifact 18437393357。
- 实际压缩包大小：820,295,132 bytes。
- SHA-256：`9ef63498569dd7ccd0b8d8852da026e009a75f42d293f00e483f3b9fcfe8e1f9`。
- Shapefile 记录数：1,427,688；必需 ID 字段 `Hylak_id` 存在；Polygon shape type 5；WGS84 PRJ 标记存在；SHP/SHX/DBF/PRJ 四个配套文件齐全。
- 数据范围：经度约 -180 至 +180；纬度约 -55.865 至 +83.576。
- 第一轮检查是 ZIP/文件结构/DBF 记录数/字段/坐标系审计，不等同于 1,427,688 个多边形的几何有效性检查。
- 第二轮全要素审计已加入 GitHub Actions：唯一 ID、空/无效/非 Polygon 几何、Lake_area 与 Shore_len 数值质量；完成后再决定是否生成可发布的瓦片或接入 Android。
- 许可：官方产品页标注 CC BY 4.0；分发时保留 HydroSHEDS 数据署名与引用。

### HydroLAKES 全球湖泊数据库（官方档案已下载，结构审计通过）

- 产品：HydroLAKES v1，官方产品页：https://www.hydrosheds.org/products/hydrolakes
- 官方 Shapefile 湖泊多边形压缩包：https://data.hydrosheds.org/file/hydrolakes/HydroLAKES_polys_v10_shp.zip；官方页面标示约 820 MB。Geodatabase 多边形包约 763 MB。
- 覆盖：约 140 万个湖泊/水库，目标最小水面面积约 10 ha；小于该阈值的水体不保证收录。
- 属性：Hylak_id、面积、岸线长度，以及估算平均深度、水量和停留时间等；并通过共享 ID 关联 HydroRIVERS 河段与 HydroBASINS 子流域。不能假设每个湖泊都有可靠名称。
- 许可：官方产品页明确为 CC BY 4.0；再分发时必须保留署名与引用。
- 当前工程状态：已新增 GitHub Actions 官方压缩包下载与结构审计工作流，计划核验 ZIP 内 SHP/SHX/DBF/PRJ、要素记录数、Hylak_id 字段、几何类型、WGS84 标记、实际下载字节数和 SHA-256。工作流成功前，不宣称档案已下载或通过审计；结构审计也不等同于全量几何有效性检查。
- 数据产品说明及下载体积来自官方页面：https://www.hydrosheds.org/products/hydrolakes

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
- 数据：European Commission Joint Research Centre 的 GHS-POP R2023A，1975—2020 年每五年估算，2025 与 2030 为短期空间显式预测。
- 数据值：每个栅格单元的居住人口数（people per cell），不是人口密度；不得把像元数值标为人/km²。
- 分辨率/坐标系：官方提供 100 m、1 km、3 arc-second、30 arc-second 等组合，但不是每个组合都对所有产品时期可用；EPSG:54009 为 World Mollweide，EPSG:4326 为 WGS84。
- 许可：AWS Open Data Registry 标注 CC BY 4.0；保留 European Commission/JRC 署名和数据集引用。DOI：10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE。
- 官方产品页：https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php；官方下载向导：https://human-settlement.emergency.copernicus.eu/download.php?ds=pop。
- 公共数据访问：AWS Open Data Registry https://registry.opendata.aws/ghs-pop/；S3 前缀 `s3://jrc-ghsl/ghs-pop/`，区域 `eu-central-1`，支持匿名列目录/下载。
- 仓库工具：`scripts/inspect_ghsl_s3_inventory.py` 可检查官方 S3 对象清单的时期、坐标系、分辨率和版本，不下载栅格。独立 Actions 工作流已成功抓取真实对象清单：48 个 GHS-POP GeoTIFF 对象，四种配置均覆盖 12 个时期；已修复 EPSG:4326 的 `3ss` / `30ss` 命名解析。清单不等于栅格内容验证。详见 [GHSL 数据清单与下载验证](GHSL_VALIDATION.md)。
- 实测清单：官方 S3 前缀下共 48 个 GeoTIFF 对象；EPSG:54009 100 m / 1000 m 与 EPSG:4326 3 arc-second / 30 arc-second 四种配置均覆盖 1975—2030 的 12 期。对象体量分别约 58.96 GB、3.31 GB、128.93 GB、4.97 GB。
- 样本验证：2020 年 EPSG:54009 1 km GeoTIFF 已在云端下载并通过结构/抽样检查，文件 283,202,782 bytes，SHA-256 `e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216`；GTiff、36082×18000、Float64、NoData=-200、像元 1000 m。
- 瓦片原型：已新增 `scripts/build_ghsl_xyz_tiles.py`，可将 2020 / 1 km 样本生成 EPSG:3857 XYZ PNG zoom 0—4 预览瓦片；使用平均重采样，输出仅用于视觉预览，不是聚合人口总量或人口密度。独立 Actions 工作流负责构建并上传 Artifact。
- 状态：单个样本内容已验证；瓦片原型脚本/测试/工作流已加入，真实瓦片构建已验证：zoom 0—4 写出 178 张 PNG、跳过 163 张透明空瓦片；其余时期与分辨率、全像元质量、汇总校验、在线瓦片托管和 Android 栅格图层仍未完成。


### GHSL 历史人口栅格预览
- 来源：JRC GHSL GHS-POP R2023A，2020 年 1 km 官方 GeoTIFF 样本。
- 处理：仓库脚本生成 EPSG:3857 XYZ 256 px PNG 瓦片，zoom 0—4；平均重采样只用于低缩放级别视觉预览。
- 许可：CC BY 4.0；地图层保留 JRC/GHSL 数据署名。
- 发布：GHSL Actions 工作流将瓦片推送至仓库 `gh-pages` 分支，应用 MapLibre 图层读取 `raw.githubusercontent.com` 静态地址。首次部署需以 Actions 与 HTTP 检查为准。
- 限制：仅一个 2020/1 km 样本；不代表 1975—2030 全时期已接入；平均值不可解释为人口密度或瓦片范围人口总量；透明像元可能是零值或 NoData。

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
- **真实样本验证**：已从官方链接下载 `HydroRIVERS_v10_eu_shp.zip`（67,648,957 bytes），SHA-256 `500da7d36ceee0aa4c82dd625f5c53d80ba2f7ac14ad022cd3a6601bf55068e5`；结构检查通过，含 938,544 条河段，字段含 `HYRIV_ID` 与上下游/流域关联字段。全要素审计另确认 938,544 个 ID 唯一、所有 LineString 几何有效，914,359 条非零下游引用全部在区域内解析。此项仅为欧洲区域文件质量验证，不代表完整水文拓扑、全球接入或 Android 集成通过。
- **命名限制**：HydroSHEDS 官方 FAQ 明确说明，HydroRIVERS、HydroLAKES、HydroBASINS 无法普遍识别每条河流、水体或流域的名称。应用必须以来源 ID 识别要素；名称若来自 OSM 或国家水文机构，必须作为另一来源字段并披露匹配方法，不得由位置猜名。来源：[官方 FAQ](https://www.hydrosheds.org/faq)。
- **许可注意**：HydroRIVERS 与 HydroBASINS 遵循 HydroSHEDS 产品许可协议；HydroSHEDS 官方 FAQ 提醒不同产品可能因来源和合作关系而有不同限制。不能笼统标注所有产品均为 CC BY。HydroLAKES 与 HydroATLAS 官方产品页声明 CC BY 4.0。
