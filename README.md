# 时空地图（TimeAtlas）

**探索世界的历史与地理** —— 一款以中文为核心的 Android 地图百科应用。

<details>
<summary>项目概览</summary>

- 当前版本：**0.3.0**
- Android 应用 ID：`cn.timeatlas.app`
- 最低 Android 版本：Android 6.0（API 23）
- 技术栈：Kotlin、Jetpack Compose、MapLibre Native
- 构建方式：GitHub Actions 云端编译
</details>

## 项目愿景

把现代地理、历史疆域、自然地理与人文数据放进同一张可探索的地图。地图是入口，时间是线索，百科是解释。应用采用中文优先的内容体系，并提供简体中文、英语、德语、法语、西班牙语、日语和韩语七种界面语言。语言可在应用设置或 Android 13 及以上系统的应用语言设置中切换；选择会由 AndroidX AppCompat 保存。

## 当前版本：0.3.0

### 已实现
- 中文地图首页与五个入口：地图、图层、时间轴、百科、设置。
- MapLibre 地图引擎与在线全球底图。
- 地点搜索：通过 OpenStreetMap Nominatim 搜索地点，并将地图定位到搜索结果。
- 地图缩放、拖动与回到世界视角。
- 七种界面语言：简体中文、英语、德语、法语、西班牙语、日语、韩语；设置中可切换并记住选择。
- 地点搜索请求会按当前界面语言优先返回地名，常见地点类别也会本地化显示。
- GitHub Actions 在编译 APK 前自动检查七种语言的资源键与格式化占位符。
- 清晰标注已开放功能与规划中功能，避免将未接入数据的入口误认为已上线。

### 多语言说明
七种界面语言已接入首版资源。地图底图自身的标签语言仍由底图服务决定；搜索数据缺少某种语言名称时会保留数据源可用名称。翻译仍将持续进行母语审校，详见 [多语言规范](docs/LOCALIZATION.md)。

### 尚未实现（明确列出）
- 国家/省/市/县边界点击与逐级行政区探索。
- 人口、民族、语言、经济等专题数据及统计图表。
- 历史王朝、帝国与国家疆域的真实时序图层。
- 河流、湖泊、山脉、气候等专题数据层。
- 离线地图包与离线百科。
- 完整数据源版本管理与地区详情页。

## 版本记录

| 版本 | 说明 |
|---|---|
| 0.3.0 | 新增七种界面语言与设置页切换；按所选语言请求地点名称；同步版本与项目文档。 |
| 0.2.0 | 加入 Nominatim 地点搜索与地图定位；完善地图生命周期管理；同步版本信息。 |
| 0.1.0 | 初始 Android 工程、中文界面、MapLibre 地图、图层/时间轴/百科框架及自动构建。 |

完整记录见 [CHANGELOG.md](CHANGELOG.md)，开发计划见 [docs/ROADMAP.md](docs/ROADMAP.md)，翻译与术语规范见 [docs/LOCALIZATION.md](docs/LOCALIZATION.md)。

## 获取 APK

打开仓库的 **Actions** 页面，进入最新一次“构建时空地图 APK”任务，在 Artifacts 中下载 `TimeAtlas-debug-apk` 并解压安装。Artifacts 有保存期限；正式稳定版本会另行发布 GitHub Release。

- [查看自动构建](https://github.com/AFTD-DU/TimeAtlas/actions)
- [查看全部版本发布](https://github.com/AFTD-DU/TimeAtlas/releases)

## 地图与数据来源

- 地图渲染引擎：[MapLibre Native](https://maplibre.org/)
- 当前演示底图样式：[MapLibre Demo Tiles](https://demotiles.maplibre.org/style.json)
- 地点检索：[OpenStreetMap Nominatim](https://nominatim.org/)
- 后续计划数据：OpenStreetMap、Natural Earth，以及可公开使用的官方统计/历史地理数据。

各数据集会分别核对许可、归属、更新时间与适用范围。当前底图和地点搜索依赖网络；演示样式不代表离线可用，也不代表所有专题数据已接入。详细说明见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。

## 构建说明

工作流使用 Python 检查多语言资源，随后使用 Java 17 与 Gradle 8.9 执行 `assembleDebug`，并将 APK 作为构建产物上传。也可在 Android Studio 中打开仓库进行开发。应用需要网络权限以加载地图和执行地点检索。

## 参与与反馈

欢迎通过 GitHub Issues 提交错误、数据源建议和功能需求。涉及人口、民族、语言或历史疆域的数据，请尽量提供来源、统计年份、地理口径及许可信息。
