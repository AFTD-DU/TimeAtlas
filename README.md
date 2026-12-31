# 时空地图（TimeAtlas）

**探索世界的历史与地理** —— 一款以中文为核心、面向全球的 Android 地图百科应用。

<details>
<summary>项目概览</summary>

- 当前开发版本：**0.4.0**
- 发布状态：开发中，尚未发布正式 Release
- Android 应用 ID：`cn.timeatlas.app`
- 最低 Android 版本：Android 6.0（API 23）
- 技术栈：Kotlin、Jetpack Compose、MapLibre Native
- 构建方式：GitHub Actions 云端编译
</details>

## 项目愿景

把现代地理、历史疆域、自然地理与人文数据放进同一张可探索的地图。地图是入口，时间是线索，百科是解释。应用采用中文优先的内容体系，并提供简体中文、英语、德语、法语、西班牙语、日语和韩语七种界面语言。

## 当前开发版本：0.4.0

### 已实现
- 中文地图首页与五个入口：地图、图层、时间轴、百科、设置。
- MapLibre 地图引擎与在线全球底图。
- 地点搜索：通过 OpenStreetMap Nominatim 搜索地点，并将地图定位到搜索结果。
- 地图缩放、拖动与回到世界视角。
- 七种界面语言：简体中文、英语、德语、法语、西班牙语、日语、韩语；设置中可切换并记住选择。
- 地点搜索按当前界面语言优先返回地名。
- GitHub Actions 在编译 APK 前自动检查七种语言的资源键与格式化占位符。
- 全球行政区划浏览器：从 geoBoundaries 获取全球 ADM0 国家/地区目录，可搜索名称或 ISO-3 代码。
- 全球 ADM0 复合边界地图总览，可点击国家轮廓进入该国行政区探索。
- 国家目录名称按当前界面语言本地化显示；无法映射的特殊代码保留数据源名称。
- 选择国家后按需请求 ADM1 边界元数据和简化 GeoJSON；地图自动缩放至边界范围，点击 ADM1 可进入对应 ADM2。
- ADM2 地图仅显示当前所选 ADM1 的下级区域，避免显示同国其他地区的混合边界。
- 行政区划浏览器展示数据代表年份、来源和原始许可字段；不把各国不同制度强行套成同一层级。

### 全球行政区划当前边界
0.4.0 已实现全球 ADM0 复合边界总览、地图点击国家、国家 ADM1/ADM2 边界绘制，以及点击 ADM1 进入对应 ADM2 数据。全球总览采用 geoBoundaries CGAZ 复合边界，争议区域按该数据集定义；进入国家后使用 geoBoundaries gbOpen 逐国数据。更深层级的完整国家覆盖和跨来源层级对照仍在开发。部分国家缺少 ADM1/ADM2 数据时会如实显示不可用，不会猜测补齐。各国 ADM 层级是数据集层级，不等同于各国统一的“省、市、县”。详见 [数据来源与许可](docs/DATA_SOURCES.md) 和 [产品路线图](docs/ROADMAP.md)。

### 尚未实现
- ADM2 及更深层级的地图点击下钻。
- 国家/地区完整详情页及跨来源边界对照。
- 国家/地区完整详情页及跨来源边界对照。
- 人口、民族、语言、经济等专题数据及统计图表。
- 河流、湖泊、山脉、气候等专题数据层。
- 历史政权、疆域的真实时序图层。
- 离线地图包与离线百科。

## 版本记录

| 版本 | 状态 | 说明 |
|---|---|---|
| 0.4.0 | 开发中 | 全球行政区划目录、国家搜索、按国家加载 ADM1/ADM2 数据与来源许可信息。 |
| 0.3.0 | 已构建 | 七种界面语言与设置页切换；按所选语言请求地点名称。 |
| 0.2.0 | 已构建 | Nominatim 地点搜索与地图定位；完善地图生命周期管理。 |
| 0.1.0 | 初始版本 | Android 工程、中文界面、MapLibre 地图及页面框架。 |

完整记录见 [CHANGELOG.md](CHANGELOG.md)，开发计划见 [docs/ROADMAP.md](docs/ROADMAP.md)，翻译与术语规范见 [docs/LOCALIZATION.md](docs/LOCALIZATION.md)。

## 获取 APK

打开仓库的 **Actions** 页面，进入最新一次成功的“构建时空地图 APK”任务，在 Artifacts 中下载 `TimeAtlas-debug-apk` 并解压安装。Artifacts 有保存期限；正式稳定版本会另行发布 GitHub Release。

- [查看自动构建](https://github.com/AFTD-DU/TimeAtlas/actions)
- [查看正式版本](https://github.com/AFTD-DU/TimeAtlas/releases)

## 地图与数据来源

- 地图渲染引擎：[MapLibre Native](https://maplibre.org/)
- 当前演示底图样式：[MapLibre Demo Tiles](https://demotiles.maplibre.org/style.json)
- 地点检索：[OpenStreetMap Nominatim](https://nominatim.org/)
- 全球行政区划：[geoBoundaries Open API](https://www.geoboundaries.org/api)

各数据集会分别核对许可、归属、更新时间与适用范围。geoBoundaries 各边界图层可能具有不同来源和许可，应用保留并展示原始图层元数据；不能将所有边界概括成单一许可。当前底图、地点搜索和行政区划查询依赖网络。详细说明见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。

## 构建说明

工作流使用 Python 检查多语言资源，随后使用 Java 17 与 Gradle 8.9 执行 `assembleDebug`，并将 APK 作为构建产物上传。也可在 Android Studio 中打开仓库进行开发。应用需要网络权限以加载地图、搜索地点和查询行政区划。

## 参与与反馈

欢迎通过 GitHub Issues 提交错误、数据源建议和功能需求。涉及人口、民族、语言或历史疆域的数据，请尽量提供来源、统计年份、地理口径及许可信息。
