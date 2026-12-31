# 时空地图（TimeAtlas）

**探索世界的历史与地理** —— 一款面向全球用户的多语言 Android 地图百科应用，以地图为入口，整合现代地理、行政区划、人口、自然环境、语言与历史时空资料。

## 项目概览

- 当前开发版本：**0.8.0**
- 发布状态：开发中，尚未发布正式 Release
- Android 应用 ID：`cn.timeatlas.app`
- 最低 Android 版本：Android 6.0（API 23）
- 技术栈：Kotlin、Jetpack Compose、MapLibre Native
- 构建方式：GitHub Actions 云端编译

## 项目简介

TimeAtlas（时空地图）是一款持续建设中的全球地图与地理知识探索工具。它希望将地图浏览、全球行政区划、自然地理、人文地理和历史时空信息连接起来：用户可以从世界地图进入国家与地区，再逐级探索可用行政边界，并查看相关人口与气候资料。项目坚持数据可追溯、来源与许可透明、统计口径清晰，不以示意图冒充真实数据，也不把缺失信息推测补齐。

项目面向全球用户，支持八种界面语言，并优先适配手机屏幕。当前地图与数据主要通过在线服务按需加载，部分数据采用本地缓存；项目使用 GitHub Actions 云端构建 Android APK。TimeAtlas 仍在积极开发中，当前构建为测试版，尚未发布正式稳定版。

## 项目愿景

把现代地理、历史疆域、自然地理与人文数据放进同一张可探索的地图。地图是入口，时间是线索，百科是解释。应用提供简体中文、英语、德语、法语、西班牙语、日语、韩语和马来语八种界面语言，可在设置中切换。

## 当前开发版本：0.8.1

### 已实现

- 中文地图首页与地图、图层、时间轴、百科、设置五个入口。
- MapLibre Native 地图引擎与 OpenFreeMap Liberty 全球矢量底图，包含道路、聚落、水系等 OpenStreetMap / OpenMapTiles 地理要素。
- OpenStreetMap Nominatim 地点搜索与地图定位；搜索名称按当前界面语言优先请求。
- 八种界面语言，设置中可切换并保存选择；底图地名标签按所选语言优先匹配 `name:xx` / `name_xx`，缺少译名时回退本地名称、英文或 `ref`。
- GitHub Actions 在构建 APK 前检查八种语言的资源键与格式化占位符，并运行行政区覆盖率审计的离线回归测试。
- 全球行政区划浏览器：通过 geoBoundaries Open API 获取全球 ADM0 国家/地区目录，可按本地化名称或 ISO-3 代码搜索。
- 全球 ADM0 CGAZ 复合边界总览，可点击国家轮廓进入逐国行政区探索。
- 国家/地区名称按当前界面语言本地化；无法映射的特殊代码回退数据源名称。
- 选择国家后优先加载 ADM1；只有 ADM1 明确不存在或无可用元数据时才回退尝试 ADM2，网络/服务器/解析错误不会被误判为缺少层级；数据支持时可继续下钻 ADM2–ADM5。
- ADM2 及更深层级按对应父级 ID 过滤；父级 ID 字段必须在全部要素中完整且非空，否则安全停止，不显示可能不完整的子区域。
- 点击地图多边形或列表条目可选中行政区，地图以琥珀色边界高亮，并显示要素 ID、父级 ID；通过详情卡片进入下一级。
- 行政区地图按当前语言优先读取可用的本地化名称字段；缺少译名时保留数据源原名，标签从缩放级别 3 起出现并通过碰撞检测减少重叠。
- 支持多层级路径返回。
- 行政区地图根据当前 GeoJSON 边界自动缩放；全球总览保持世界视角。
- 行政区地图的 GeoJSON 解析、坐标范围计算和选中要素筛选在后台调度器执行；同一份 GeoJSON 在数据不变时只解析一次，并预建要素 ID 索引，使点击高亮按 ID 直接定位，基础边界图层与选中高亮分离更新。
- 刷新操作保留当前国家、行政层级和父级范围；加载期间拦截重复的国家进入和下钻请求，避免并发加载造成界面状态错乱。
- 展示行政边界的数据代表年份、来源和原始许可字段。
- 新增可开关的全球地形阴影图层（Esri World Hillshade），以及可开关的河流、湖泊和水域矢量要素。
- 国家详情新增 WorldPop 2025 人口总量与人口密度估算，数据缓存 24 小时，并显示实际返回的数据年份和来源。
- 搜索并定位地点后，可选择 2015—2030 年查询 WorldPop 约 100 米栅格单元的人口估算，显示栅格面积与可用的国家/行政单元信息；结果不是建筑或个人级人口。
- 搜索并定位地点后，可查询 NASA POWER 气候常年值（平均气温、相对湿度、风速、降水）；这是气候统计值，不是实时天气预报。
- 新增可开关的全球水文参考图层（Esri Hydro Reference Overlay，全球小比例尺河网参考图层）。
- 新增 Glottolog 5.4 语言位置点图层，按需下载并缓存；只显示有经纬度的语言参考点，不把点位误画成语言领土边界。
- 行政区元数据与 GeoJSON 使用本地磁盘缓存：元数据默认缓存 24 小时，边界几何缓存 7 天；网络更新失败时可回退已有缓存，但 HTTP 404 不会被旧缓存掩盖。

### 数据与精度说明

全球总览使用 geoBoundaries CGAZ 复合边界，争议区域按该数据集的定义处理；当前托管全球总览服务的元数据显示最后编辑时间为 2024-10-23，因此它是浏览入口，不应被视为 2026 年最新国界快照。进入国家后，行政区数据通过 geoBoundaries gbOpen current API 按需获取。各国 ADM 层级是数据集层级，不等同于各国统一的“省、市、县”；ADM3–ADM5 覆盖取决于国家数据和父级 ID 字段。详见[数据来源与许可](docs/DATA_SOURCES.md)。

### 尚未实现 / 仍在规划

- ADM3–ADM5 全球覆盖率和父级关联质量报告（已加入每周自动审计；接口异常时明确标记为不完整并保留报告，真实覆盖率仍待首次成功运行确认）。
- 国家/地区完整详情页、边界差异对照和争议区域专题说明。
- 全球人口栅格热力图与 GHSL 历史人口地图瓦片；民族分布专题；语言领土范围与使用人口分布；经济统计专题。
- HydroRIVERS / HydroLAKES / HydroBASINS 独立专题数据的地图切片与要素查询（当前河流、湖泊仍来自底图，NASA POWER 气候点查询已接入）。
- 历史政权、疆域的真实时序图层。
- 离线地图包与离线百科。
- 国家/地区完整详情页和跨来源边界差异对照。

## 版本记录

| 版本 | 状态 | 说明 |
|---|---|---|
| 0.8.1 | 开发中 | 新增 WorldPop 100 米栅格点位人口查询（2015—2030 年），同步八语言文案；全球热力瓦片仍在开发。 |
| 0.8.0 | 已构建 | 新增马来语（Bahasa Melayu），完善项目简介与八语言自动检查。 |
| 0.7.1 | 已构建 | OpenFreeMap 多语言底图、可切换水系与地形阴影、WorldPop 国家人口统计、行政区浏览体验优化。 |
| 0.4.0 | 已构建 | 全球行政区目录与地图、ADM1–ADM5 条件下钻、层级返回、当前范围刷新及数据缓存。 |
| 0.3.0 | 已构建 | 七种界面语言与设置页切换；按所选语言请求地点名称。 |
| 0.2.0 | 已构建 | Nominatim 地点搜索与地图定位；完善地图生命周期管理。 |
| 0.1.0 | 初始版本 | Android 工程、中文界面、MapLibre 地图及页面框架。 |

完整记录见 [CHANGELOG.md](CHANGELOG.md)，开发计划见 [docs/ROADMAP.md](docs/ROADMAP.md)，翻译与术语规范见 [docs/LOCALIZATION.md](docs/LOCALIZATION.md)。

## 获取 APK

打开仓库的 **Actions** 页面，进入最新一次成功的“构建时空地图 APK”任务，在 Artifacts 中下载 `TimeAtlas-debug-apk` 并解压安装。该文件是 Debug 构建，不是正式签名 Release；Artifacts 有保存期限。全球 ADM3–ADM5 覆盖率每周自动审计；也可在“审计全球 ADM3-ADM5 覆盖率”工作流手动启动父级关联深度检查。

- [查看自动构建](https://github.com/AFTD-DU/TimeAtlas/actions)
- [查看正式版本](https://github.com/AFTD-DU/TimeAtlas/releases)

## 地图与数据来源

- 地图渲染引擎：[MapLibre Native](https://maplibre.org/)
- 全球矢量底图：[OpenFreeMap Liberty](https://tiles.openfreemap.org/styles/liberty)，基于 OpenMapTiles / OpenStreetMap
- 地形阴影：[Esri World Hillshade](https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer)
- 国家级人口估算：[WorldPop API v3](https://api.worldpop.org/v3/documentation)
- 地点检索：[OpenStreetMap Nominatim](https://nominatim.org/)
- 全球行政区划：[geoBoundaries Open API](https://www.geoboundaries.org/api)

各数据集会分别核对许可、归属、更新时间与适用范围。当前底图、地点搜索、人口点位查询、地形阴影和行政区划查询依赖网络；行政区元数据与几何数据具有有限期缓存，WorldPop 国家统计缓存 24 小时。详细说明见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。

## 构建说明

工作流使用 Python 检查多语言资源，随后使用 Java 17 与 Gradle 8.9 执行 `assembleDebug`，并将 APK 作为构建产物上传。也可在 Android Studio 中打开仓库进行开发。应用需要网络权限以加载地图、搜索地点和查询行政区划。

## 参与与反馈

欢迎通过 GitHub Issues 提交错误、数据源建议和功能需求。涉及人口、民族、语言或历史疆域的数据，请尽量提供来源、统计年份、地理口径及许可信息。
