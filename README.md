<div align="center">

# TimeAtlas · 时空地图

### A Global Spatiotemporal Atlas

**以地图为入口，以时间为线索，探索地球的自然、人文与历史。**

面向全球的多语言 Android 时空探索应用。连接现代地理、行政区划、人口、自然环境、语言与历史资料，让地点、数据与时间在同一张地图上相遇。

[![Android](https://img.shields.io/badge/Android-6.0%2B-3DDC84?logo=android&logoColor=white)](https://developer.android.com/)
[![Kotlin](https://img.shields.io/badge/Kotlin-Compose-7F52FF?logo=kotlin&logoColor=white)](https://kotlinlang.org/)
[![MapLibre](https://img.shields.io/badge/MapLibre-Native-396CB2)](https://maplibre.org/)
[![Build](https://github.com/AFTD-DU/TimeAtlas/actions/workflows/android.yml/badge.svg)](https://github.com/AFTD-DU/TimeAtlas/actions)

[项目路线图](docs/ROADMAP.md) · [全球地理数据基础规范](docs/GLOBAL_GEOGRAPHIC_DATA_BASELINE.md) · [GHSL 历史人口扩展计划](docs/GHSL_HISTORICAL_POPULATION_EXPANSION.md) · [全球数据覆盖](docs/GLOBAL_DATA_COVERAGE.md) · [数据来源与许可](docs/DATA_SOURCES.md) · [获取 APK](https://github.com/AFTD-DU/TimeAtlas/releases)

</div>

---

> **项目定位**：TimeAtlas 正在建设为一个全球时空知识系统，而不只是普通地图浏览器。当前仍处于公开预览与持续开发阶段；以下状态以实际代码、数据审计和自动化构建为准。

## 一览

| 项目 | 当前信息 |
|---|---|
| 应用名称 | 时空地图（TimeAtlas） |
| Android applicationId | `cn.timeatlas.app` |
| 当前开发版本 | **0.9.4**（开发构建；不代表稳定发布） |
| 最新公开预览版 | **0.9.3** |
| 最低系统 | Android 6.0 / API 23 |
| 技术栈 | Kotlin · Jetpack Compose · MapLibre Native |
| 界面语言 | 简体中文、English、Deutsch、Français、Español、日本語、한국어、Bahasa Melayu |
| 构建 | GitHub Actions 云端编译 |
| 数据策略 | 官方源优先、多源容错、有限缓存；设置页支持四种网络偏好。OFFLINE 已阻止部分数据查询请求，但地图样式/瓦片仍可能联网。离线地图目前只有区域预检代码，尚未实现下载；SDK 11.8.0 公开 FileSource API 未发现可设置请求头/User-Agent 的接口，OpenFreeMap 下载仍被合规门槛阻止 |

## 产品愿景

**一张地图，连接空间与时间。**

- **看世界**：全球底图、国家与行政区、河流湖泊、地形与人口。
- **看变化**：从现代人口与环境数据，逐步扩展到历史人口、疆域和史前文化。
- **看证据**：每项专题尽可能显示来源、版本、时间、分辨率、单位、许可与质量状态。
- **看得懂**：八种界面语言；明确区分统计、模型估算、研究成果与参考图层。

## 功能状态

| 专题 | 当前状态 | 说明 |
|---|---|---|
| 全球数据目录 | 已接入 | GitHub Raw JSON；支持缓存、刷新、来源链接；仅元数据，不是数据包下载器 |
| 全球地图与地点搜索 | 已接入 | MapLibre、OpenFreeMap、Nominatim；依赖网络 |
| 全球行政区浏览 | 已接入，覆盖不均 | geoBoundaries；ADM3–ADM5 并非全球普遍可用 |
| 多语言界面 | 已接入 | 八种语言；母语审校仍需完善 |
| 人口查询 | 部分接入 | WorldPop 国家摘要/点位查询；GHSL 目前仅发布 1975/2000/2010/2020 四期 1 km、zoom 0—4 预览。官方完整序列为 1975—2030 每五年一期（10 期历史估算 + 2 期预测）；其余六期历史样本尚待全像元验证与发布。四期公开瓦片 HTTP 抽检 8/8 通过，真机渲染仍待验收 |
| 河流与流域 | 数据审计已推进 | HydroRIVERS、HydroBASINS 九区域真实数据审计；全球 Android 专题图层未完成 |
| 湖泊 | 欧洲区域 MVT 预览图层已接入 Android | HydroLAKES v1 共 1,427,688 条；全球结构/属性审计与九区域流域关联通过；欧洲试点 20 张 MVT 瓦片已通过逐瓦片解码与 2 MB 单瓦片上限检查，并由 Actions 发布至 gh-pages。Android 已增加独立可开关湖泊面图层；仅覆盖 bbox [-5,42,25,60]、zoom 3—5。全球瓦片、点击详情、真机验收仍未完成；源几何未被修改。与全量湖泊记录的 854 条差额仍未分类 |
| 历史疆域 | 部分接入 | CShapes 仅覆盖其定义的 1886—2019 近现代国家/属地体系 |
| 远古历史与史前文化 | 规划阶段 | HYDE 许可与接入待解决；古代政权和考古文化区尚未接入 |
| 高程与气候 | 部分接入 | 点位查询；全球 DEM 栅格专题尚未完成 |

## 可持续架构：不自建数据中心

TimeAtlas 以**个人可持续维护**为约束：不把租用服务器或建设数据中心作为项目运行前提。

1. **应用轻量化**：APK 主要包含程序、界面、查询逻辑和必要的小型资源，不内置全球原始栅格与大型矢量档案。
2. **官方数据源优先**：能直接从数据发布机构合法读取的数据，不重复建设私有数据仓库。
3. **静态资源优先**：索引、元数据、文档和小型派生资源优先使用 GitHub 等免费额度内的静态托管。
4. **按需加载**：按视野、专题、国家/区域和时间请求数据；大型数据不要求用户一次性下载。
5. **用户掌控离线**：用户可选择区域/专题下载到本机，支持容量提示、校验和、版本管理与删除。
6. **多源与可降级**：外部服务失效时明确提示，并尽可能保留替代来源；不承诺免费服务无限流量或永久可用。
7. **许可先行**：只有许可允许时才托管或分发派生数据；不把受限原始档案复制到 GitHub。

详细设计：[零自建服务器与数据分发架构](docs/FREE_INFRASTRUCTURE_AND_DISTRIBUTION.md) · [中国大陆网络兼容方案](docs/CHINA_NETWORK_COMPATIBILITY.md)。

## 数据可信与边界

- 区分数据源覆盖、TimeAtlas 实际下载/验证范围、Android 已集成范围。
- 区分 NoData、真实零值、未覆盖和网络/接口失败。
- 历史疆域、实际控制区、宣称疆域、行政区、考古文化区和聚落点使用不同语义。
- 民族、语言、人口统计与政治相关族群研究数据不可互相替代。
- 模型估算、预测、普查统计和地图参考图层分别标注，不无说明拼接。
- 数据许可未核清前不镜像、不打包、不再分发。

## 快速开始

### 获取应用

- [GitHub Releases（公开版本）](https://github.com/AFTD-DU/TimeAtlas/releases)
- [GitHub Actions（最新构建产物）](https://github.com/AFTD-DU/TimeAtlas/actions)

当前开发版本的 Debug APK 是测试构建，不等同于稳定发行版。Actions Artifact 有保存期限；不同 Debug 构建签名可能不同，覆盖安装失败时可能需要先卸载旧版。

### 从源码构建

1. 安装 Android Studio 与 Java 17。
2. 克隆本仓库并用 Android Studio 打开。
3. 等待 Gradle 同步完成。
4. 运行 `assembleDebug`，或在 GitHub Actions 查看自动构建。

## 项目文档

| 文档 | 内容 |
|---|---|
| [项目总计划](docs/PROJECT_PLAN.md) | 产品目标、数据原则、模块验收标准 |
| [产品路线图](docs/ROADMAP.md) | 当前优先级、阶段与后续任务 |
| [全球数据覆盖矩阵](docs/GLOBAL_DATA_COVERAGE.md) | 全球来源覆盖、实测范围、应用接入状态 |
| [全球地理数据基础规范](docs/GLOBAL_GEOGRAPHIC_DATA_BASELINE.md) | 坐标参考、几何质量、测量语义、边界与拓扑规则 |
| [全球地理对象统一标识规范](docs/GLOBAL_GEOGRAPHIC_ID_REGISTRY.md) | ISO 3166 与来源行政边界 ID 的分层映射规则 |
| [geoBoundaries 元数据归档工作流](.github/workflows/geoboundaries-snapshot.yml) | 手动/每月归档全球边界元数据，并输出含 SHA-256 的 Actions Artifact（保留 90 天） |
| [全球地理数据审计工具](docs/GLOBAL_GEOGRAPHIC_DATA_BASELINE.md#8-geojson-几何审计工具首版) | GeoJSON 质量审计命令、报告字段和限制 |
| [数据来源与许可](docs/DATA_SOURCES.md) | 来源机构、版本、许可、字段语义 |
| [数据目录字段规范](docs/DATA_CATALOG_SCHEMA.md) | 全球数据元数据、许可、大小和校验和字段契约 |
| [零自建服务器架构](docs/FREE_INFRASTRUCTURE_AND_DISTRIBUTION.md) | 托管、下载、缓存、校验和成本边界 |
| [离线地图策略](docs/OFFLINE_MAP_POLICY.md) | MapLibre 11.8.0 API、OpenFreeMap 离线条款与下载验收门槛 |
| [更新日志](CHANGELOG.md) | 功能与工程变更记录 |

## 许可与再分发

仓库当前尚未设置根目录 `LICENSE` 文件，因此项目代码的公开许可尚未明确；请勿仅因仓库公开就推定代码可自由复制、修改或再分发。各外部数据集有各自独立的许可、署名与服务条款，详见[数据来源与许可](docs/DATA_SOURCES.md)。后续确定项目代码许可证后，再添加对应许可证文件与徽章。

## 参与项目

欢迎通过 [GitHub Issues](https://github.com/AFTD-DU/TimeAtlas/issues) 提交问题、数据源建议和功能需求。涉及地理统计或历史资料时，请尽量附上原始来源、年份、空间口径和许可信息。

<div align="center">

**TimeAtlas · Explore the world through space and time.**

持续建设中 · 数据可追溯 · 全球视野 · 个人可持续维护

</div>

---

## 项目概览

- 当前开发版本：**0.9.4**
- 发布状态：0.9.3 公开预览版（Debug 签名，仅供体验，非稳定版）
- Android 应用 ID：`cn.timeatlas.app`
- 最低 Android 版本：Android 6.0（API 23）
- 技术栈：Kotlin、Jetpack Compose、MapLibre Native
- 构建方式：GitHub Actions 云端编译

## 最新公开版本与工程进展（2027-01-02）

- 最新 GitHub Release：[`v0.9.3`](https://github.com/AFTD-DU/TimeAtlas/releases/tag/v0.9.3)，已附带 `app-debug.apk`（61,928,506 bytes，SHA-256 `a149fab040b892796841aefc8e5696091d13b389e06e39ead035d98b5ea63927`）。这是 Debug 签名体验包，不保证跨构建覆盖升级；安装前请备份数据。
- 对应发布工作流已完成；最新主分支提交 `8347be9` 的 Android 工作流 run `53270221668` 结果为 success。CI 成功不等于真机验收。

- HydroLAKES 欧洲 MVT 新版保护验证 run `53267851301` 已通过：20 张 XYZ 瓦片（z3—z5）全部解码成功；82,892 个要素实例，缺失 Hylak_id 0、异常几何类型 0；单瓦片 2,000,000 bytes 上限通过，实测最大 1,307,261 bytes。按 zoom 统计：z3 2 张/1,408,168 bytes，z4 6 张/1,604,820 bytes，z5 12 张/1,809,770 bytes。Artifact `18453840730`，2,519,915 bytes，SHA-256 `7ecc9ec06e8da1c3ea2c5f1a65ff04af5745568168af9efb75c08d5824cc6a68`，预计 2027-02-01 到期。仅为欧洲局部 MVT 原型，不代表全球服务、Android 集成或正式数据发布。
- Android 最新 CI run `53267934717` 已成功：Debug APK 构建和上传通过。Artifact `18453677565`，33,031,295 bytes，SHA-256 `e626ac1ed7a19ba0b7c3d016757595529ac7520bbdc78aa68ef0352203255b54`，预计 2027-02-01 到期。该包为 CI Debug 构建，不是稳定签名包，未完成真机验收。


- HydroLAKES 欧洲 MVT 原型 run `53260337297` 已全部成功：从官方 HydroLAKES v1 档案生成 20 个 XYZ MVT 瓦片（zoom 3—5），区域内源要素 28,187 条，编码 82,892 个瓦片要素实例；13 个无效源几何被跳过，全部瓦片解码校验通过，缺失 Hylak_id 0、异常几何类型 0。Artifact `18450486946`，2,519,579 bytes，SHA-256 `854a4f881c683e1164a33b7449dc5fea215f331a4ede87f2fa0cb022cfa700b0`，预计 2027-02-01 到期。该成果仅为欧洲局部试点，不是全球瓦片服务，也未接入 Android。
- Android Actions run `53260440419`（提交 `ef635828ab22b8ec89510361d8fbaeb50cd33228`）已成功：Debug APK 编译和 Artifact 上传通过。Artifact `18450726625`，33,031,307 bytes，SHA-256 `608cae2fabc7d8f4d0b49bbe96aa1c7ec8cbb1a4c5a50e2e03ca217ec21767a1`，预计 2027-02-01 到期。该构建不代表正式 Release 或真机验收。

- 最新可核验 Android Actions run `53259749670`（#942，提交 `ed0783a`）已全部成功：八种语言资源检查、Python 脚本语法与回归测试、Gradle Debug APK 编译及 Artifact 上传均通过。Artifact `18449919146`，33,031,304 bytes，SHA-256 `f560f1672259e4cba0c394e917d2cfc0b775f1fd5e2d9442aef9f5122ca0a450`，预计 2027-02-01 到期。该结果证明 CI 构建成功，不代表正式 Release 或真机验收。
- 数据目录质量 run `53259749638`（#58）通过：13 个数据集、11 项回归测试及八种语言资源检查均通过。GHSL HTTP run `53259720330`（#6）通过四个时期共 8 个 z0/z1 样本端点检查；仅证明 HTTP/PNG 基本结构，不代表 Android 真机渲染。
- HydroLAKES 九区域关联 run `53254103754` 通过：九个 HydroBASINS v1c 区域（不含南极洲）共 1,426,834 个区域内 pour points 唯一匹配 L12；未匹配 0、歧义 0。与 HydroLAKES 1,427,688 条记录的 854 条差额尚未分类，不得视为已解释。
- HydroLAKES 邻接拓扑审计 run `53253992498`：扫描 1,427,688 条记录，770 个无效源多边形候选；正面积重叠 0、拓扑错误 0。此为非破坏性筛查，原始几何未被修改。
- HydroLAKES 修复候选邻接拓扑审计已完成（run `53253992498`）：全量扫描 1,427,688 条记录，770 个候选中 31 个与有效邻湖发生相交，共 40 组相交关系；正面积重叠 0、拓扑错误 0。该筛查不代表源几何已修复或通过人工地图验收。
- HydroLAKES Pour Point—HydroBASINS L12 九区域关联已通过（run `53254103754`）：9/9 区域报告存在且通过，1,426,834 个区域掩膜内 pour points 全部唯一匹配，未匹配 0、歧义 0，汇总器明确标记 `global_coverage_complete=true`。这验证的是区域内 pour-point 点落区，不等于 Android 已接入或所有湖泊面几何已修复。
- HydroLAKES 质量审计新增 WGS84 椭球测地线面积对比：修复前/后 Polygon 部件以平方米统计，非面几何残余不计入面积；同时保留原平面坐标变化率作为诊断字段。新增 pyproj 单元测试并由 HydroLAKES 审计工作流执行。提交 `ae3afb9` 的全量数据审计（run `53252807162`）已成功完成；770/770 修复预览可计算 WGS84 测地线面积，最大相对变化 6.149756429379429e-16。Android 全部 Python 单元测试与 Debug APK 构建在 run `53253122780` 成功，Artifact `18447209551`（33,027,656 bytes）；尚未进行真机验收。
- 离线地图仍处于安全阻断状态：MapLibre Android 11.8.0 的公开 FileSource API 审核未发现请求头/User-Agent 设置接口；现有 2,000 XYZ 瓦片预检不包含 style/glyph/sprite，也未执行 50 MB 资源总量限制。未找到合规且可验证的请求头方案前，不启用 OpenFreeMap 离线下载。
- HydroLAKES v1 全量质量审计已完成：1,427,688 条记录、ID 唯一，空/非 Polygon 几何为 0，关键面积/岸线属性异常为 0；发现 770 个无效源多边形（约 0.054%）。770 个非破坏性修复预览均为有效 Polygon；最大相对 WGS84 测地线面积变化约 6.15e-16。邻接拓扑筛查未发现正面积重叠。九区域关联 9/9 通过，1,426,834 个区域掩膜内点全部唯一匹配。修复预览仍非正式修复数据，人工空间抽样与 Android 独立湖泊图层仍未完成。详情见 `docs/audits/HYDROLAKES_GLOBAL_VALIDATION_2027-01-02.md`。
- GHSL 1975、2000、2010、2020 四期 1 km 样本已完成全像元扫描并生成低缩放预览瓦片；每期 178 张瓦片已发布。Android 年份选择器与独立图层已编译通过，公网 HTTP 与真机渲染仍待验收。
- 网络模式边界已在 README、CHANGELOG 与八种语言资源中明确：OFFLINE 阻止部分专题查询，但底图样式/瓦片仍可能联网；AUTO、GLOBAL、CHINA 当前仍使用相同官方端点。中国大陆线路适配尚未实测。


## 项目简介

TimeAtlas（时空地图）是一款持续建设中的全球地图与地理知识探索工具。它希望将地图浏览、全球行政区划、自然地理、人文地理和历史时空信息连接起来：用户可以从世界地图进入国家与地区，再逐级探索可用行政边界，并查看相关人口与气候资料。项目坚持数据可追溯、来源与许可透明、统计口径清晰，不以示意图冒充真实数据，也不把缺失信息推测补齐。

项目面向全球用户，支持八种界面语言，并优先适配手机屏幕。当前地图与数据主要通过在线服务按需加载，部分数据采用本地缓存；项目使用 GitHub Actions 云端构建 Android APK。TimeAtlas 仍在积极开发中，当前构建为测试版，尚未发布正式稳定版。

## 项目愿景

把现代地理、历史疆域、自然地理与人文数据放进同一张可探索的地图。地图是入口，时间是线索，百科是解释。应用提供简体中文、英语、德语、法语、西班牙语、日语、韩语和马来语八种界面语言，可在设置中切换。

## 当前开发版本：0.9.4（基于首个公开预览版迭代）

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
- 地图页新增国家与行政区快捷入口，可进入 geoBoundaries 国家目录、国家边界和可用的 ADM1—ADM5 下级行政区探索。
- 历史时间轴交互范围为 10000 BCE—2023 CE，支持年份输入与时代快捷跳转；CShapes 2.0 仅在 1886—2019 年提供近现代国家疆域。HYDE 3.3 历史人口栅格尚未接入，其他时期不伪造地图数据。仓库已加入 HYDE ZIP 栅格头信息检查工具，并按官方 ZIP 命名方式从压缩包名称识别 BCE/CE；尚未接入人口地图。
- CShapes 2.0 历史边界按数据代码本字段 `fid` / `statename` 进行要素识别和名称显示；在线查询使用 ldproxy 示范 API，数据来源仍为 ETH Zurich CShapes 2.0，服务可用性与原始数据来源分别标注。CShapes 记录含独立国家及属地等不同政治状态，不应全部解读为主权国家。
- 搜索并定位地点后，可查询 NASA POWER 气候常年值（平均气温、相对湿度、风速、降水）；这是气候统计值，不是实时天气预报。
- 新增可开关的全球水文参考图层（Esri Hydro Reference Overlay，全球小比例尺河网参考图层）。
- 新增 Glottolog 5.4 语言位置点图层，按需下载并缓存；只显示有经纬度的语言参考点，不把点位误画成语言领土边界。
- 行政区元数据与 GeoJSON 使用本地磁盘缓存：元数据默认缓存 24 小时，边界几何缓存 7 天；网络更新失败时可回退已有缓存，但 HTTP 404 不会被旧缓存掩盖。

### 数据与精度说明

全球总览使用 geoBoundaries CGAZ 复合边界，争议区域按该数据集的定义处理；当前托管全球总览服务的元数据显示最后编辑时间为 2024-10-23，因此它是浏览入口，不应被视为 2026 年最新国界快照。进入国家后，行政区数据通过 geoBoundaries gbOpen current API 按需获取。各国 ADM 层级是数据集层级，不等同于各国统一的“省、市、县”；ADM3–ADM5 覆盖取决于国家数据和父级 ID 字段。详见[数据来源与许可](docs/DATA_SOURCES.md)、[机器可读数据目录](docs/data-catalog.json)、[全球数据覆盖矩阵](docs/GLOBAL_DATA_COVERAGE.md)与[全球数据验证说明](docs/HYDROSHEDS_VALIDATION.md)。

### 已实现（0.8.3 开发版新增）

- 地图地点选中后可查询 Copernicus DEM 2021 GLO-90 单点地表高程，显示米制结果、约 90 米分辨率和 DSM 说明；查询经 Open-Meteo Elevation API 提供。

### 尚未实现 / 仍在规划

- ADM3–ADM5 全球覆盖率和父级关联质量报告（已加入每周自动审计；接口异常时明确标记为不完整并保留报告，真实覆盖率仍待首次成功运行确认）。
- 国家/地区完整详情页、边界差异对照和争议区域专题说明。
- 全球人口热力图、GHSL 1975—2030 完整历史人口栅格地图，以及县市级人口统计与专题地图仍在开发。GHSL 官方 S3 清单已实测取得 48 个 GeoTIFF 对象，四种配置均覆盖 12 期；1975、2000、2010、2020 四个 1 km 样本已完成 SHA-256、GeoTIFF 元数据和每期 649,476,000 像元全量扫描。四期各生成 178 张 zoom 0—4 PNG 瓦片并发布至 gh-pages；Android 已加入年份选择器和四个独立图层，CI 编译通过。其余 8 个估算时期、预测时期、其他分辨率、行政区人口统计和真机渲染仍未完成。
- 全球民族空间分布及族群人口统计（须逐国核对普查分类、年份与空间精度）；语言区域数据仍须与民族统计严格区分。
- Copernicus DEM GLO-90 单点高程查询已进入 0.8.3 开发版；全球高程栅格图层、坡度/坡向仍未完成。当前 Esri Hillshade 只是阴影图像。
- HydroRIVERS 已完成欧洲中部 MVT 真实瓦片原型和 14 项官方属性编码；HydroBASINS 欧洲 1—12 级完成全要素 ID / Pfafstetter / 上下游引用审计，并与 938,544 条 HydroRIVERS 河段完成 HYBAS_L12 全量 ID 联查。Android MapLibre 渲染、点击属性查询和全球分区瓦片仍未完成；HydroLAKES 原始矢量接入仍待推进。
- 史前至现代的完整历史时空图谱仍在规划：古代政权/王朝/帝国疆域、史前考古文化区与聚落图层尚未接入；HYDE 3.3（10000 BCE—2023 CE）历史人口栅格尚未接入，许可状态仍待人工核验。CShapes 仅覆盖 1886—2019 年近现代国家体系。
- 离线地图包与离线百科。
- 国家/地区完整详情页和跨来源边界差异对照。

## 版本记录

| 0.9.2 | 开发构建 | 增加公元前/公元年份输入与时代快捷跳转；修正 10000 BCE 内部年份边界；八种语言同步适配。HYDE 尚未接入。 |
| 0.9.1 | 开发构建 | 修正应用内版本显示；历史时间轴交互范围扩展至公元前10000年—公元2023年，CShapes 加载仍严格限制在1886—2019年；HYDE 尚未接入。 |

**首个公开预览版：0.9.0（2027-01-01）**。首次公开提供 Android APK。该 APK 使用 GitHub Actions Debug 签名，仅供安装体验与反馈；不同构建的签名可能不同，后续覆盖升级可能需要先卸载旧版。

| 版本 | 状态 | 说明 |
|---|---|---|
| 0.9.0 | 首个公开预览版 | 汇总现有功能并首次公开提供 APK；历史人口栅格、古代疆域和史前考古图层仍在开发。 |
| 0.8.3 | 开发构建 | 新增 Copernicus DEM GLO-90 单点高程查询及八语言文案；全球 DEM 瓦片和坡度/坡向仍未完成。 |
| 0.8.2 | 已构建 | 修复语言设置页滚动，增加应用图标、国家/行政区快捷入口，接入 CShapes 历史国家边界时间查询；仍需实机验收。 |
| 0.8.1 | 已构建 | 新增 WorldPop 100 米栅格点位人口查询（2015—2030 年），同步八语言文案；全球热力瓦片仍在开发。 |
| 0.8.0 | 已构建 | 新增马来语（Bahasa Melayu），完善项目简介与八语言自动检查。 |
| 0.7.1 | 已构建 | OpenFreeMap 多语言底图、可切换水系与地形阴影、WorldPop 国家人口统计、行政区浏览体验优化。 |
| 0.4.0 | 已构建 | 全球行政区目录与地图、ADM1–ADM5 条件下钻、层级返回、当前范围刷新及数据缓存。 |
| 0.3.0 | 已构建 | 七种界面语言与设置页切换；按所选语言请求地点名称。 |
| 0.2.0 | 已构建 | Nominatim 地点搜索与地图定位；完善地图生命周期管理。 |
| 0.1.0 | 初始版本 | Android 工程、中文界面、MapLibre 地图及页面框架。 |

完整记录见 [CHANGELOG.md](CHANGELOG.md)，开发计划见 [docs/ROADMAP.md](docs/ROADMAP.md)，历史时空扩展方案见 [docs/HISTORICAL_ATLAS_PLAN.md](docs/HISTORICAL_ATLAS_PLAN.md)，HYDE 3.3 数据格式与许可核验见 [docs/HYDE_VALIDATION.md](docs/HYDE_VALIDATION.md)，翻译与术语规范见 [docs/LOCALIZATION.md](docs/LOCALIZATION.md)。

## 获取 APK

打开仓库的 **Releases** 页面获取首个公开预览版 APK；后续版本发布可在 **Actions → TimeAtlas Android 预览版 → Run workflow** 启动，当前手动发布标签默认值为 `v0.9.2`；发布工作流会校验标签与应用版本一致。也可进入 **Actions** 页面下载最新 `TimeAtlas-debug-apk` 构建产物。首发 APK 使用 Android Debug 签名，适合安装体验；后续若更换签名，覆盖安装可能失败，需要先卸载旧版。Actions 构建产物有保存期限。全球 ADM3–ADM5 覆盖率每周自动审计；也可在“审计全球 ADM3-ADM5 覆盖率”工作流手动启动父级关联深度检查。

- [查看自动构建](https://github.com/AFTD-DU/TimeAtlas/actions)
- [查看正式版本](https://github.com/AFTD-DU/TimeAtlas/releases)

## 地图与数据来源

- 地图渲染引擎：[MapLibre Native](https://maplibre.org/)
- 全球矢量底图：[OpenFreeMap Liberty](https://tiles.openfreemap.org/styles/liberty)，基于 OpenMapTiles / OpenStreetMap
- 地形阴影：[Esri World Hillshade](https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer)
- 国家级人口估算：[WorldPop API v3](https://api.worldpop.org/v3/documentation)
- 地点检索：[OpenStreetMap Nominatim](https://nominatim.org/)
- 全球行政区划：[geoBoundaries Open API](https://www.geoboundaries.org/api)

各数据集会分别核对许可、归属、更新时间与适用范围。当前底图、地点搜索、人口点位查询、地形阴影、行政区划和历史疆域查询依赖网络；行政区元数据与几何数据具有有限期缓存，WorldPop 国家统计缓存 24 小时。详细说明见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。

## 构建说明

工作流使用 Python 检查多语言资源，随后使用 Java 17 与 Gradle 8.9 执行 `assembleDebug`，并将 APK 作为构建产物上传。也可在 Android Studio 中打开仓库进行开发。应用需要网络权限以加载地图、搜索地点和查询行政区划。

## 参与与反馈

欢迎通过 GitHub Issues 提交错误、数据源建议和功能需求。涉及人口、民族、语言或历史疆域的数据，请尽量提供来源、统计年份、地理口径及许可信息。


### 独立水文数据进展
- 已核验 HydroRIVERS、HydroLAKES、HydroBASINS 与 HydroATLAS 官方产品语义、覆盖阈值、属性和许可差异；HydroRIVERS 与 HydroBASINS v1c 均已完成九区域真实下载和首轮质量审计。
- HydroRIVERS MVT 欧洲中部 z3—z5 原型已通过 20/20 解码验证，14 项官方属性含单位/语义元数据；HydroBASINS 全量审计发现 5,482 个无效源多边形（约 1.09%），并确认 938,544 条河段的 HYBAS_L12 全部匹配 L12 子流域。
- 这些数据尚未接入 Android。地图中的 OSM 水体与 Esri Hydro Reference Overlay 不能等同于 HydroSHEDS 原始数据。
- HydroSHEDS 基础产品不保证逐条河流/湖泊/流域均有名称，TimeAtlas 将以原始 ID 为主，外部名称另行注明来源。


### GHSL 公共数据清单审计
- 已新增独立 GitHub Actions 工作流，自动从 JRC 官方公共 S3 前缀抓取对象清单并生成 JSON 报告；首次成功审计取得 48 个对象，确认 100 m、1000 m、3 arc-second、30 arc-second 四种配置均有 12 个时期。
- 工作流支持手动启动、每月定期运行，以及审计脚本变更后自动运行；它只审计对象目录，不代表 GeoTIFF 内容已验证或人口图层已集成。
- [GHSL 清单审计工作流](https://github.com/AFTD-DU/TimeAtlas/actions/workflows/ghsl-inventory.yml)

### GHSL GeoTIFF 样本验证
- 已加入官方 1 km / 2020 样本下载与验证步骤，并新增 XYZ PNG 低缩放级别（0—4）瓦片原型生成流水线；采用平均重采样用于视觉预览，瓦片像元不是人口总量或人口密度。真实工作流已成功构建并上传瓦片 Artifact（178 张有效瓦片）；尚未托管在线服务或接入 Android。

### HydroSHEDS 真实数据验证
- 已从官方来源下载 HydroRIVERS 欧洲区域 Shapefile ZIP 并完成全要素检查：938,544 条河段 ID 唯一、几何有效，914,359 条非零下游引用均解析成功；SHA-256 已记录。
- 最新 MVT 工作流 run `53159320040` 成功：欧洲中部 bbox（-5,42,25,60）、z3—z5 生成 20 张 PBF 瓦片；读取范围内 179,133 条源河段，跨瓦片/级别共形成 538,978 个预编码要素实例，最终写入 534,382 个实例；20/20 瓦片解码通过，0 个缺失 HYRIV_ID、0 个非线几何。Artifact 约 21.85 MB，保留 HydroRIVERS 官方 14 项属性。
- MVT 仍是区域原型；未发布到 gh-pages，未接入 Android。HydroSHEDS v1 许可要求衍生作品交付时附带 EULA、不得独立分发并保护数据不被未授权复制，当前尚未完成合规交付机制。

## 最新自动化构建

- Android APK：[`53292984646`](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53292984646)（#1020）— 成功；Debug APK Artifact 33,034,923 bytes，SHA-256 `7b739ea970864f9a4b18ec0a54b24099ee89b676292fc54334fa21479c529950`，预计 2027-02-01 到期。该包为 CI Debug 构建，不是正式稳定签名版，也未替代真机验收。
- HydroLAKES 欧洲 MVT：[`53292783707`](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53292783707)（#10）— 成功；20/20 瓦片解码通过，82,892 个要素瓦片实例，0 缺失 Hylak_id、0 异常几何；公开 raw 瓦片地址 HTTP 获取并再次解码通过。Artifact 2,520,069 bytes。
- HydroLAKES gh-pages 发布：[`53292219103`](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53292219103)（#8）— 成功；20 张欧洲试点瓦片、metadata.json 与 validation.json 已发布，保留原有 GHSL 文件。
- HydroRIVERS MVT：[`53159320040`](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159320040) — 成功，欧洲区域 20 张真实数据瓦片全部解码，14 项官方属性完整保留。
- HydroBASINS / HydroRIVERS 全量关联：[`53159545260`](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159545260) — 成功，938,544 条河段 HYBAS_L12 全部匹配。

## 后续开发计划

完整阶段目标、当前执行队列与验收标准见 [TimeAtlas 项目总计划](docs/PROJECT_PLAN.md)。水文数据检查规范见 [HydroSHEDS / HydroATLAS 验证文档](docs/HYDROSHEDS_VALIDATION.md)，人口数据清单规范见 [GHSL 验证文档](docs/GHSL_VALIDATION.md)。路线图中的勾选状态以实际代码与数据集成为准。

- HydroRIVERS ↔ HydroBASINS L12 全量 ID 联查已通过：938,544 条河段的 HYBAS_L12 全部匹配，无缺失/未匹配引用。