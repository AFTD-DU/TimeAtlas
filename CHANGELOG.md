## [Unreleased] - 2027-01-02

### Added
- Clarified the registry field as `iso3166_entity_id` rather than `country_entity_id`, because ISO 3166-1 identifies coded areas and must not imply a sovereign-country relationship.
- Fixed ISO CSV header compatibility for the common `Country or Area` column and added a numeric-code zero-padding regression test.
- Started the global geographic identity registry subtask: added a deterministic builder for ISO 3166-1 and geoBoundaries gbOpen snapshots, a JSON Schema, and tests. The builder preserves source IDs and records input SHA-256 values; it explicitly avoids sovereignty inference and name-based matching. No full registry is claimed until official input snapshots are archived and validated.

- Added reproducibility metadata to GeoJSON audit reports: tool version, Shapely/pyproj versions and SHA-256 of the exact source file bytes.
- Extended the GeoJSON geometry audit to recursively inspect GeometryCollections and added regression coverage for mixed geometry collections and invalid source polygons. The audit remains read-only and does not repair source geometry.
- Started module 01 (Global Geographic Data Foundation) with `docs/GLOBAL_GEOGRAPHIC_DATA_BASELINE.md`: defined CRS roles, axis order, antimeridian/polar handling, source/normalized/published/display data layers, geometry quality states, measurement semantics and module acceptance gates. This is a specification milestone only; it does not claim existing datasets have been normalized or the module is complete.

## [0.9.4] - 2027-01-02

### Added
- Published the validated HydroLAKES v1 Europe pilot MVT tiles to the existing gh-pages branch, preserving existing GHSL content and including CC BY 4.0 attribution/citation metadata.
- Added an Android MapLibre vector-fill layer with an independent visibility switch. The layer is explicitly limited to the Europe pilot bbox and zoom levels 3–5; it is not a global lake service.
- Added a network endpoint regression test and bumped the development build to versionCode 17 / versionName 0.9.4.

### Validation
- HydroLAKES MVT run `53292219103` (#8) completed successfully: 20/20 tiles decoded; 82,892 decoded feature-tile instances; 0 missing Hylak_id; 0 invalid geometry types; maximum tile size 1,307,261 bytes. The publish step succeeded and the gh-pages tree contains the Europe pilot tiles plus metadata/validation reports.
- HydroLAKES MVT run `53292783707` (#10) passed the public raw URL download and second decode check; 20/20 tiles decoded, with 0 missing IDs and 0 invalid geometry types. Artifact `TimeAtlas-HydroLAKES-Europe-MVT-preview` is 2,520,069 bytes.
- Android CI run `53292984646` (#1020) passed all locale/data/Python checks, Gradle tests, Debug APK compilation and artifact upload. Artifact 33,034,923 bytes; SHA-256 `7b739ea970864f9a4b18ec0a54b24099ee89b676292fc54334fa21479c529950`.
- Real-device rendering, lake tap details, global partitions and spatial visual review remain pending.

## [0.9.3] - 2027-01-02\n\n### Release verification\n- Confirmed GitHub Release `v0.9.3` is published with `app-debug.apk` (61,928,506 bytes; SHA-256 `a149fab040b892796841aefc8e5696091d13b389e06e39ead035d98b5ea63927`). This is a Debug-signed preview APK, not a production-signed stable build.\n- Latest main-branch Android workflow for commit `8347be9` completed successfully (run `53270221668`).

### Added
- Added per-zoom MVT tile statistics and a configurable 2,000,000-byte per-tile build guard for the HydroLAKES Europe vector-tile prototype.
- Added regression coverage for zoom-level summaries and synchronized project documentation with verified CI results.

### Validation
- HydroLAKES MVT run `53267851301` passed: 20 tiles, 82,892 decoded feature-tile instances, 0 missing lake IDs, 0 invalid geometry types. Maximum tile size was 1,307,261 bytes under the 2,000,000-byte limit. Per-zoom: z3 2 tiles / 1,408,168 bytes; z4 6 / 1,604,820 bytes; z5 12 / 1,809,770 bytes. Artifact `18453840730` (2,519,915 bytes; SHA-256 `7ecc9ec06e8da1c3ea2c5f1a65ff04af5745568168af9efb75c08d5824cc6a68`). Europe pilot only; no Android integration or public hosting.
- Android Actions run `53267934717` passed the Debug APK build and upload. Artifact `18453677565` (33,031,295 bytes; SHA-256 `e626ac1ed7a19ba0b7c3d016757595529ac7520bbdc78aa68ef0352203255b54`). CI Debug build only; no real-device acceptance.

### Notes
- The 2 MB per-tile limit is an engineering guard, not a universal mobile-network guarantee. Global partitions, public hosting, redistribution permissions and Android integration remain open.

## [Unreleased] - 2027-01-02

### Data research
- Verified the official JRC GHS-POP R2023A 12-epoch timeline (1975–2030 at five-year intervals): ten historical estimates (1975–2020) and two projections (2025/2030).
- Added a dedicated expansion specification. The app still exposes only the four validated/published 1 km previews (1975, 2000, 2010, 2020); six historical epochs remain pending file-level validation and publication.
- Added an isolated GitHub Actions audit workflow for the six missing historical epochs (1980, 1985, 1990, 1995, 2005, 2015), with per-file SHA-256, GeoTIFF metadata assertions and full-pixel scans. Its run result is pending verification.
- No new epoch is marked as implemented until its GeoTIFF metadata, SHA-256 and full-pixel scan pass.



### Added
- Added per-zoom MVT tile counts, byte totals/min/max and feature-tile instance summaries.
- Added a configurable hard per-tile byte budget (default 2,000,000 bytes); oversized tiles fail the build with a clear instruction to split the region or adjust zoom strategy.
- Added regression coverage for sorted per-zoom summaries; the Europe workflow now explicitly applies the 2 MB per-tile budget.

### Validation
- Previous MVT pilot run `53262172983` passed: 20 tiles, 82,892 feature-tile instances, 0 missing lake IDs and 0 invalid decoded geometry types. Raw tile bytes total 4,822,758; minimum 21,465; maximum 1,307,261. Artifact `18450533200` is 2,519,647 bytes compressed. This run predates the new 2 MB enforcement and per-zoom summary fields.
- New budget/summary implementation is under validation in MVT run `53267851301`; do not treat the new guard as passed until that run completes.

### Notes
- The 2 MB limit is a conservative engineering guard, not a universal mobile-network guarantee. Global partitions and zoom-level policies still require measurement.

# [Unreleased] - 2027-01-02

### Validation
- Android Actions run `53259749670` (#942, commit `ed0783ad3267e72d706e8c2a34478d3ba213f756`) completed successfully: language-resource checks, Python syntax/regression checks, Debug APK compilation and artifact upload all passed. Artifact `18449919146` is 33,031,304 bytes, SHA-256 `f560f1672259e4cba0c394e917d2cfc0b775f1fd5e2d9442aef9f5122ca0a450`, expires 2027-02-01. This is a CI Debug build, not a stable release or device acceptance.

## [Unreleased] - 2027-01-02

### Fixed
- Fixed the administrative-boundary map style initialization call to pass the required GHSL raster opacity argument, using the same 0.72 default as the main map.

### Added
- Added a full-archive HydroLAKES repair-preview neighbor-topology audit. It checks all 770 invalid source candidates against valid neighboring lake geometries, distinguishes zero-area boundary contact from positive-area overlap, and preserves the original archive unchanged.
- Added a nine-region HydroLAKES pour-point to HydroBASINS L12 summary tool with strict global-pass semantics and regression tests.
- Added WGS84 ellipsoidal geodesic area comparison to the non-destructive HydroLAKES geometry-repair diagnostic.
- Added `docs/audits/HYDROLAKES_GLOBAL_VALIDATION_2027-01-02.md`, preserving the verified nine-region join and topology-audit results.

### Validation
- Android Actions run `53258549037` (#911), commit `ec0c572`, completed successfully: eight-language checks, Python audit checks, Debug APK compilation and artifact upload all passed. Artifact `18448604910`, 33,031,310 bytes, SHA-256 `ab982425b08b4ef20fa4f749a4040ac54fc3a63f2d189b1192509c25664c446e`; expires 2027-02-01. CI Debug build only; not a stable release or device acceptance.
- HydroLAKES nine-region join run `53254103754`: 9/9 expected regions present and passed; 1,426,834 in-region pour points uniquely matched to HydroBASINS L12; unmatched 0, ambiguous 0; `global_coverage_complete=true`.
- HydroLAKES neighbor-topology run `53253992498`: 1,427,688 features scanned; 770 invalid-source candidates; 40 intersections involving 31 candidates; zero positive-area overlap pairs and zero topology errors. Source geometry was not modified.
- HydroLAKES full-data audit run `53252807162`: 1,427,688 features; 770 invalid source polygons; 770/770 non-destructive make_valid previews produced valid polygonal output and geodesic area comparisons; maximum relative WGS84 geodesic area change 6.149756429379429e-16.
- Android CI success does not replace real-device rendering, performance or network acceptance.
- Data catalog quality runs `53259308023` (#57) and `53259749638` (#58) passed: 13 datasets validated, all 11 catalog regression tests passed (including new nine-region completeness/count-consistency guards), and eight-language resource validation passed.
- Added a scheduled/manual GHSL tile HTTP health-check workflow and regression tests. Runs `53259656311` (#5) and `53259720330` (#6) both passed all 7 regression tests and all 8 representative z0/z1 tile endpoints across 1975/2000/2010/2020: HTTP 200, `image/png`, PNG signature and IEND framing all passed. This validates endpoint availability and basic file framing, not Android device rendering.
- Android Actions run `53259407917` (#926) completed successfully and uploaded Debug APK Artifact `18450631272` (33,031,304 bytes; SHA-256 `38b8081e7ce9e1d03536df20efedb09aee3a45d418adfd3f85e222953e5748ec`; expires 2027-02-01). This remains a CI Debug build, not a stable release or device acceptance.

## [Unreleased] - 2027-01-02

### Changed
- Refresh README with the verified latest main-branch commit and Android Actions run #850; distinguish a successful Debug build from device acceptance and a stable release.
- Update the global coverage matrix with the completed HydroLAKES full-feature audit: 1,427,688 records, 770 invalid source polygons, and 770/770 successful non-destructive repair previews; source geometry remains unchanged.
- Record the next validation gates for HydroLAKES geodesic/topology review, nine-region lake-to-basin linkage, and GHSL HTTP/device rendering checks.

### Validation
- Verified latest commit `7c567a4` and Android Actions run `53246850259` (#850): all workflow steps succeeded; Debug APK Artifact `18444427939` is 33,027,661 bytes and expires 2027-02-01.
- Documentation-only commits; no new Android APK or device-level behavior is claimed by this documentation update.

## [Unreleased] - 2027-01-02

### Changed
- Clarified network-mode behavior in all eight UI languages: Offline blocks selected data queries but MapLibre basemap/style/tile requests may still use the network; Automatic, Global direct and Mainland China preferences currently use the same official endpoints.

### Research
- Verified the offline API against the exact MapLibre Android SDK 11.8.0 source tag used by the app: OfflineManager creation/listing, OfflineRegion observer/status/state/deletion, and CJK glyph inclusion are available.
- Reviewed OpenFreeMap's current offline terms for the Liberty basemap: each user-started download must stay within both 3,000 tiles and 50 MB, use the built-in MapLibre Native offline downloader at default concurrency (or no more than four parallel requests), and send an app-identifying unique User-Agent.
- Audited the exact MapLibre Android SDK 11.8.0 FileSource public API: it exposes URL transformation but no public request-header/User-Agent setter was found. Offline downloads therefore remain blocked; URL parameters are not a valid substitute.
- Added docs/OFFLINE_MAP_POLICY.md documenting the SDK/source audit, provider constraints, and implementation gates.

### Notes
- The existing preflight remains capped at 2,000 XYZ tiles, but it does not calculate all style/glyph/sprite resources or enforce the 50 MB ceiling. The pinned SDK's inspected public API does not expose a User-Agent setter.
- No OfflineManager integration, download UI, or complete offline map capability is claimed. Downloads remain blocked until a compliant request-header path, byte-limit enforcement, and device tests are implemented.

### Validation
- Updated the Android workflow to execute Gradle JVM unit tests (testDebugUnitTest) before assembleDebug; run 53245524093 passed all workflow steps for commit 1abbc4d and uploaded a 33,027,174-byte Debug APK (Artifact 18444720723; expires 2027-02-01).

## [Unreleased] - 2027-01-02

### Added
- 新增 `OfflineMapPolicy` 离线区域预检：验证经纬度边界、限制 zoom 0–8、拒绝跨日期变更线范围，并对 XYZ 瓦片数量设置 2,000 上限，防止过大的区域直接进入后续下载流程。
- 新增 `OfflineMapPolicyTest`，覆盖基础瓦片估算、缩放级别变化、非法边界、跨日期变更线、超预算区域和 Web Mercator 高纬度裁剪。

### Notes
- 预检仅为下载前的保守筛选原型，不包含样式 JSON、glyph、sprite 等资源，也不估算真实下载体积；尚未连接 MapLibre OfflineManager，当前 APK 没有新增离线区域下载 UI 或下载能力。

### Research
- 核实 MapLibre Native Android 11.8.0 的 OfflineManager / OfflineRegion 离线区域 API，并在路线图记录小区域优先、资源数限制、许可核验与真机压力测试要求；本轮仅完成技术核查，尚未实现下载管理器。

### Validation
- 修复 `MapPanel` 网络模式参数传递与 `DataCatalogScreen` 可见性问题后，最新 Android CI run `53244435916` 成功编译 Debug APK 并上传 Artifact；数据目录质量检查 run `53244435870` 成功。

### Added
- OFFLINE 模式跳过数据目录与 Glottolog 语言点数据的远程刷新，并优先读取已有缓存；同时阻止 WorldPop、NASA POWER 与 Nominatim 发起远程查询。
- 网络模式策略增加单元测试，验证 OFFLINE 禁止可选数据刷新。

### Notes
- 此为分阶段离线支持：OFFLINE 已阻止数据目录、Glottolog、WorldPop、NASA POWER 与 Nominatim 的远程请求；MapLibre 地图样式/瓦片仍可能联网，不能称为完整离线地图。AUTO、GLOBAL、CHINA 暂未切换不同服务端点。
- 最新 Android Debug APK 构建及数据目录质量检查已于 2027-01-02 通过（主分支 `112c08c`）；Artifact 仅限期保存，不代表正式发布。

## [Unreleased] - 2027-01-02

### Changed
- Glottolog 5.4 language-point data now falls back to the last locally cached GeoJSON when a refresh fails, instead of disabling the layer solely because the network is unavailable. Successful refreshes replace the cache; the fallback does not imply full offline-map support.

### Validation
- Android Debug build and unit tests are pending for this change; no new APK is claimed until GitHub Actions completes successfully.

## [Unreleased] - 2027-01-02

### Added
- Added persistent network mode preferences in Settings: Automatic, Global direct, Mainland China compatible and Offline. The selection is stored locally; actual route switching and offline-only enforcement remain pending.
- Added JVM regression tests for stable mode values and safe fallback to Automatic for unknown stored values.
- Added JVM unit tests for the centralized endpoint registry, covering audited GHSL epochs, coordinate bounds, WorldPop year bounds and encoded place-search parameters.
- Added `NetworkEndpoints.kt` and routed current map, raster, catalog, language, climate, population and place-search URLs through a single endpoint registry; region selection and fallback are not implemented yet.
- Added a China-mainland network compatibility architecture document covering endpoint inventory, selectable routes, offline fallback, mirror licensing and SHA-256 verification.
- Added roadmap items for a unified Android endpoint registry and real network validation in mainland China.

### Changed
- Updated README lake status with the completed Europe regional-mask pilot: all 117,604 lake pour points inside the HydroBASINS L1 regional mask matched exactly one L12 basin.
- Clarified that China-mainland connectivity is planned, not yet device-verified or guaranteed.

### Validation
- HydroLAKES–HydroBASINS Europe pilot succeeded in GitHub Actions run 53233635250. The L1 mask excluded 21,506 bbox-only points outside the actual region; 117,604 in-mask points were uniquely matched, with zero unmatched and zero ambiguous points. This is a Europe pilot result, not a global result.
- Android Debug APK build succeeded in run 53233635214. This confirms compilation only; it does not verify map rendering or China-mainland network access.

## [Unreleased] - 2027-01-02

### Added
- Added HydroLAKES v1 official archive download and structural audit workflow.
- Added full-feature audit for lake ID uniqueness, polygon validity and key numeric attributes.
- Recorded the verified 820,295,132-byte HydroLAKES archive and SHA-256 in the data catalog.

### Changed
- Updated README, data sources, global coverage and roadmap with completed full-feature and non-destructive repair diagnostic results; Android lake integration remains pending.
- Documented the HydroSHEDS v2 Americas first release (RIV network, HydroBASINS Beta and 1 arc-second grids) as a separate candidate, without treating it as global v1 coverage.

### Validation
- HydroLAKES archive structural audit passed: 1,427,688 DBF records, Hylak_id field, Polygon shape type, WGS84 PRJ and required Shapefile companion files.
- Full feature audit completed: 1,427,688 records; 770 invalid source polygons; IDs and numeric attributes passed. Shapely make_valid previews were valid polygon-only outputs for all 770, with no non-polygon remnants and max relative planar-area change 1.8938177014006935e-14. Source geometries remain unchanged; geodesic/topology review and Android integration remain pending.

# 更新日志

## 未发布 GHSL 四时期人口地图预览开发（2027-01-02）

- 将 GHSL XYZ 瓦片构建器扩展为接受明确的 `--epoch`，并仅允许已经完成全像元验证的 1975、2000、2010、2020 年历史估算时期；2025/2030 预测时期不会混入历史人口图层。
- GHSL Actions 工作流新增四时期瓦片构建与统一发布目录，分别写入 `ghsl/{year}/1km/{z}/{x}/{y}.png`。
- Android MapLibre 增加四个独立 GHSL RasterSource/Layer，图层页增加年份选择器；切换年份时只显示所选时期。
- 八种语言新增年份选择器说明。当前仍为 zoom 0—4 的平均重采样视觉预览，不是人口密度或行政区人口总量；需等待本次 Actions 发布完成并检查瓦片，再确认 Android 端真实可见。


## Android 全球数据目录第一版（2027-01-02）

- 新增 Android「数据」导航入口和全球数据目录列表页，读取仓库 `docs/data-catalog.json`。
- 展示目录版本、数据集数量、覆盖、分辨率、内容、许可状态、未知体积/校验和及源数据注意事项；可打开官方来源页面。
- 加入本地缓存与在线刷新；离线时显示缓存，并在刷新失败时提示数据可能过期。
- 新增八种语言资源与独立的轻量 GitHub Actions 数据目录质量检查工作流。
- 当前只实现目录浏览，不代表数据包已托管或可下载；下载器待真实文件直链、许可、大小和 SHA-256 完成核验后开发。

## 未发布数据目录 v2 与质量校验（2027-01-02）

- 将 `docs/data-catalog.json` 升级为 schema v2，为每个数据集增加访问方式、许可核验状态、实测/未知体积、SHA-256 与校验状态字段；未知值显式使用 `null`，不估算或编造。
- 重写 `scripts/check_data_catalog.py`，验证 ID 唯一性、HTTPS 来源、状态枚举、许可状态、体积类型与 SHA-256 一致性。
- 新增 `scripts/test_data_catalog.py`，覆盖有效目录、重复 ID、非 HTTPS、错误哈希、校验状态冲突、负体积和未知许可状态。
- 新增 `docs/data-catalog.schema.json` 与 `docs/DATA_CATALOG_SCHEMA.md`，定义机器可读字段契约与维护规则。
- Android 构建工作流已执行目录校验与全量 Python 单元测试；本次仍未实现应用内数据包下载器，目录下载地址/体积/哈希未知时不会伪造可下载能力。

## 未发布架构与项目首页升级（2027-01-02）

- README 明确披露仓库尚无根目录 LICENSE 文件，移除不准确的许可证徽章，避免把公开仓库误表述为已授予开源许可。
- 重构 README 首页信息层级：新增项目定位、状态矩阵、八语言/技术栈信息、数据可信原则、安装入口和项目文档导航；保留既有详细功能说明与数据审计记录。
- 新增个人可持续运行架构文档，明确不以个人自建数据中心或付费专属服务器为前提。
- 将数据分发划分为 APK 必需资源、公共在线数据、轻量静态目录、用户按需区域/专题包和大型专业数据本地导入。
- 明确 GitHub 主要承载代码、文档、目录和小型合规资源；大型原始数据优先保留在官方来源，不将 Actions 当作长期数据托管。
- 将数据目录、按需下载、SHA-256 校验、本地存储管理、缓存配额和多源容错列入后续开发任务。
- 本次文档更新不代表下载管理器、离线包管理或多源故障切换已经实现；仍需后续代码开发和测试。


## 未发布跨产品水文关联开发（2027-01-02）
- 新增 `scripts/audit_hydrorivers_hybasins_join.py`：逐区将 HydroRIVERS 的 `HYBAS_L12` 与对应 HydroBASINS L12 的 `HYBAS_ID` 精确匹配，输出匹配、空值、未匹配计数和样本。
- 扩展 HydroRIVERS 九区域工作流：同一矩阵任务下载对应 HydroBASINS 区域 ZIP，执行河段—流域 ID 联查，并把结果加入全球汇总器；真实联查结果待本轮 Actions 完成后写入目录。


## 未发布工程进展（2027-01-02，ADM3+ 父级字段语义校正）

- geoBoundaries 官方 API 文档明确列出标准父级字段：ADM1/ADM2 使用 `ADM0_ID`，ADM2 另有 `ADM1_ID`；文档没有为 ADM3–ADM5 规定同样的标准父级字段。审计器因此将高层级缺少 `ADM{n-1}_ID` 归类为 `parent_linkage_not_documented`，而不是 `parent_field_missing`。
- HTTP 404 父级图层现在单独标记为 `parent_layer_unavailable`；报告表区分未文档化字段、父级图层不可用和其他错误。
- Actions run `53166726546` 的真实深度抽样成功（Artifact `18412925502`）：安哥拉 ADM3（558 要素）、奥地利 ADM4（7,850 要素）、中非 ADM5（202 要素）均未发现标准化父级 ID 字段，报告标记 `parent_linkage_not_documented`。
- 后续加入 EPSG:6933 等积投影与 STRtree 空间索引回退：安哥拉 ADM3 558/558、奥地利 ADM4 7,850/7,850 子级要素均与对应父级图层存在正面积相交；平均最佳父级覆盖率分别为 92.95% 和 99.60%。中非 ADM5 父级 ADM4 接口返回 HTTP 404，标记为不可用而非无匹配。
- 这是三个国家/层级的抽样验收，不代表全球全部 ADM3–ADM5 已完成父级关联验证。


- GitHub Actions run `53166173333` 成功，完成 geoBoundaries gbOpen ADM0/ADM3/ADM4/ADM5 元数据请求并上传 Artifact `18412745760`（JSON + Markdown 报告）。
- 本轮 ADM0 分母为 233 个 ISO-3 代码；ADM3 覆盖 60（25.8%）、ADM4 覆盖 18（7.7%）、ADM5 覆盖 3（1.3%）。记录数分别为 61、18、3；ADM3 有一个目录外代码 PRI，需后续核查。
- 元数据质量诊断未发现重复 ISO-3、缺失 GeoJSON URL、许可或边界 ID；这不代表 GeoJSON 几何有效或父级 ID 匹配。
- 后续工作流新增每层最多 1 条 GeoJSON 父级关联抽样，待 Actions run 完成后补充真实深度检查结论。

## 未发布工程进展（2027-01-02，行政区覆盖率审计增强）

- `scripts/audit_admin_coverage.py` 新增 ADM3–ADM5 逐层元数据质量诊断，统计重复 ISO-3、唯一 ISO-3、缺失 GeoJSON URL、许可和边界 ID；原始记录仍保留，不把重复记录静默去重。
- `scripts/test_admin_coverage.py` 新增离线回归测试，覆盖重复 ISO-3 与缺失元数据计数。
- `.github/workflows/admin-coverage.yml` 新增 main 分支相关代码变更触发，并在真实覆盖率请求前运行离线测试。
- 本轮自动运行已触发；覆盖率和父级关联的真实数值须等 Actions 完成后再记录，不能以工作流排队代替审计结果。

## 未发布工程进展（2027-01-02，GHSL 四时期全像元验证完成）

- GHSL 验证器对象键测试扩展为遍历全部 12 个支持时期，逐期检查官方路径模板，并保留非法年份拒绝测试。
- GHSL 专项工作流新增 2000 与 2010 年 1 km 官方样本下载、SHA-256、GeoTIFF 元数据检查和全像元扫描步骤；将两份报告加入 Artifact。
- GitHub Actions run `53164551813` 已成功执行四期真实样本全像元扫描：1975、2000、2010、2020 每期 649,476,000 像元，负值和非有限值均为 0；四份报告均 `pixel_scan_passed=true`。Artifact ID `18411294915`，5,363,475 bytes。
- 目前只覆盖 1 km / EPSG:54009 的四个样本时期；其余 8 期及其他分辨率未验证。地图瓦片仍只由 2020 样本生成，Android 尚无年份切换；实机渲染待验收。

## 未发布工程进展（2027-01-02，GHSL 多时期样本验证）

- `scripts/validate_ghsl_geotiff.py` 新增 `--epoch` 参数，支持 1975—2030 每五年一期的官方 1 km / EPSG:54009 对象键，报告记录 epoch 与 `estimate` / `projection` 时间语义。
- 新增对象键回归测试，覆盖 1975、2020、2030 和非法年份。
- GHSL 独立 Actions 工作流在原有 2020 样本之外，增加 1975 年历史估算样本下载、SHA-256、GeoTIFF 元数据和全像元扫描；两份报告分别上传 Artifact。
- 这是两个时期、一个分辨率的质量验证，不代表 48 个对象全部完成；瓦片仍只由 2020 样本构建，Android 时间轴未接入。

## 未发布工程进展（2027-01-01，GHSL 时期语义标注）

- GHSL S3 对象清单解析结果新增 `temporal_status`，并在每种分辨率/坐标系配置的时期列表中生成 `epoch_semantics`。
- 1975—2020 统一标记为 `estimate`，2025/2030 标记为 `projection`；新增离线测试覆盖早期估算、2020 估算和 2030 预测。
- 这是数据目录元数据能力，不代表预测值已作为历史数据展示，也不改变 Android 当前仅有 2020/1 km 预览图层的状态。

## 未发布工程进展（2027-01-01，GHSL 全像元质量扫描）

- 扩展 `scripts/validate_ghsl_geotiff.py`，新增 `--scan-all`，按 GeoTIFF 原生块窗口遍历 2020 年 1 km 样本全部像元，不将全球栅格一次性载入内存。
- 全量报告包含像元总数、NoData、真实零值、有效负数、非有限值、有效像元数、最小/最大值与总和；发现负值或非有限值时工作流失败。
- 新增离线单元测试，覆盖 NoData/零值区分、负值与 NaN；GHSL 工作流将执行完整扫描并保存报告。
- 仅针对 2020 年 1 km 单个 GeoTIFF，不代表其余 47 个对象已验证；不改变人口估算/预测语义，也不表示 Android 多年份图层已接入。

## 未发布工程进展（2027-01-01，HYDE 全像元数据卫生检查）

- 扩展 `scripts/inspect_hyde_archive.py`，新增 `--scan-values`：流式扫描 ASCII Grid 主体，不解压到磁盘；报告预期/实际像元数、NoData、真实零值、负值、非有限值、有效值最小/最大值与总和。
- 增加离线回归测试，覆盖完整栅格、截断栅格、NoData 与零值区分、负值和 NaN。
- 更新 HYDE 验证说明与历史时空实施方案。本次只增加数据完整性检查能力，不代表已获得或验证官方完整数据包，也不改变 HYDE 的许可未解决状态，不接入 Android。

## 未发布工程进展（2027-01-01，Android CI Python 检查覆盖补强）

- 将 Android 主构建中的 Python 语法检查从手工枚举文件改为 `python -m py_compile scripts/*.py`，覆盖 `scripts/` 下全部 Python 脚本，避免新增审计/验证脚本遗漏在语法检查之外。
- 保留八语言资源检查、数据目录检查和 `unittest discover` 离线回归测试；本次仅调整 CI 检查范围，不改变 Android 功能、应用版本号或 APK 发布状态。

## 未发布工程进展（2027-01-01，水文与人口数据状态同步）

- 根据最新真实 Actions 结果修正路线图：HydroRIVERS 欧洲区域 20/20 MVT 解码与 14 项属性验证已完成；HydroRIVERS ↔ HydroBASINS L12 的 938,544 条河段精确 ID 联查已完成。
- 将 HydroBASINS 全要素审计中的几何质量警告保留为显式状态：5,482 个源多边形无效（约 1.09%），不静默修复。
- 将 GHSL 状态修正为 2020 / 1 km 低缩放预览瓦片已发布至 gh-pages，Android RasterSource 与图层开关已加入；真实设备渲染、其余时期和更高分辨率仍未验收。
- HydroSHEDS 衍生瓦片仍受专用 EULA、访问控制与不得独立分发条款约束，因此没有公开发布 HydroRIVERS MVT，也没有将其标记为 Android 已接入。
- 本次仅同步路线图状态，不改变 Android 代码或应用版本号。

## 未发布工程进展（2027-01-01，HydroRIVERS MVT 数据管线）
- 新增官方 HydroRIVERS 欧洲区域 Shapefile ZIP 到 XYZ MVT/PBF 的构建脚本，限定欧洲中部 bbox 和 zoom 3—5。
- 瓦片保留河段 ID、下游 ID、HydroBASINS L12 关联及长度/汇水面积/级序/流量字段白名单；不臆造河流名称。
- 新增离线测试和 GitHub Actions：真实下载、瓦片构建、抽样解码并上传 Artifact。
- 当前工作流尚待执行完成；尚未把 MVT 发布到 gh-pages 或接入 Android。

## 未发布工程进展（2027-01-01，图层页视觉与数据状态升级）
- 图层页重构为四个专题分组：基础底图、自然地理、人口专题、人文与历史。
- 可操作图层统一采用图标容器、卡片圆角、间距、说明和状态标签；信息卡片区分基础底图、点位查询和建设中专题。
- 新增八种语言的专题标题和状态文案，明确区分已启用、可开启、预览数据、参考图层、点位查询和建设中。
- 修复提交 `f6b3b51` 对应 Android CI 已成功，Debug APK 已上传为 `TimeAtlas-debug-apk` Artifact（约 32.96 MB）。该构建验证的是 GHSL 接入与首页视觉修复，尚不包含本次图层页改造。
- 新增基础自适应导航：窗口宽度低于 600 dp 使用底部 NavigationBar，达到 600 dp 切换 NavigationRail。
- 图层页和自适应导航代码等待当前 Android CI 编译验证；没有发布新版本。

## 未发布工程进展（2027-01-01，Android 编译修复与首页视觉升级）
- 已定位 GHSL 接入后的 Android Kotlin 编译失败：两处调用缺少新增的 `ghslEnabled` 参数，且 MapLibre 11.8.0 的 `TileSet.bounds` 为不可访问属性。
- 已修正地图图层调用参数，并移除不可写的 bounds 赋值；保留 XYZ 瓦片源和 zoom 0—4 限制。
- 首页视觉升级：底部导航改用 Material Icons 并强化选中态；搜索框增加图标并统一圆角/表面颜色；品牌栏采用深海蓝渐变与独立徽标；地图容器圆角统一。
- 本轮以 Material 3 的导航、色彩层级和触控清晰度为参考，未增加 UI 框架依赖。
- GHSL 工作流 run `53155112126` 成功，瓦片发布步骤通过，`gh-pages` 分支已创建；Android run `53155112200` 因上述编译问题失败，修复提交 `f6b3b51` 的 CI 仍待验证。

## 未发布工程进展（2027-01-01，GHSL 地图接入）
- 新增 MapLibre GHSL 2020/1 km 栅格图层与图层开关，瓦片源采用 XYZ、256 px、zoom 0—4，并设置全球 Web Mercator 范围。
- GHSL 工作流增加将生成瓦片发布到 `gh-pages` 分支的步骤，目标地址为 GitHub Raw 静态瓦片路径；需以本次 Actions 成功和实际 HTTP 瓦片检查确认部署。
- 八种语言新增 GHSL 图层名称、数据语义说明和署名信息。
- 该图层仅为 2020 年 1 km 单样本的低缩放级别视觉预览；平均重采样值不是人口密度或区域人口总量，尚无年份切换、像元查询和全时期覆盖。

## 未发布工程进展（2027-01-01，GHSL XYZ 栅格瓦片原型）
- 新增 `scripts/build_ghsl_xyz_tiles.py`：从官方 2020 年 1 km GHS-POP GeoTIFF 生成 EPSG:3857 XYZ PNG 预览瓦片，默认缩放级别 0—4，并输出构建元数据报告。
- 新增不依赖 Rasterio/NumPy/Pillow 的离线单元测试，覆盖 XYZ 边界、瓦片范围校验、透明 NoData/零值、颜色映射和瓦片数量。
- GHSL 独立 Actions 工作流扩展为下载/验证样本后生成瓦片 ZIP Artifact；Android CI 同步运行新脚本语法和离线测试。
- GHSL Actions run `53153723262` 成功：341 个理论瓦片中生成 178 张有效 PNG（zoom 0:1、1:4、2:12、3:37、4:124），163 张无有效正人口像元的透明瓦片被跳过；瓦片 ZIP 为 5,379,161 bytes，Artifact ID `18407650884`。
- Android 主 CI run `53153723257` 的离线测试、Debug APK 编译和上传均成功。
- 瓦片使用平均重采样，仅用于低缩放级别视觉预览；不是聚合人口总量或人口密度。尚未托管瓦片服务，也未接入 Android。

## 未发布工程进展（2027-01-01，HydroRIVERS 全要素检查）
- 新增 `scripts/validate_hydrosheds_features.py`，使用 Fiona + Shapely 对官方欧洲区域 HydroRIVERS 数据执行要素级审计；新增不依赖本机 GIS 库的 mock 回归测试。
- GitHub Actions 全量遍历 938,544 条记录：`HYRIV_ID` 唯一且无空值；938,544 条几何均为有效 LineString；空几何、无效几何和非线几何均为 0。
- 914,359 条非零 `NEXT_DOWN` 下游引用全部在欧洲区域数据中解析成功；`HYRIV_ID`、`NEXT_DOWN`、`HYBAS_L12` 字段齐全。
- 这不是完整水文拓扑、河网物理正确性或全球覆盖证明；PMTiles/MVT 构建和 Android 地图集成尚未完成。

## 未发布工程进展（2027-01-01，HydroRIVERS 欧洲样本真实验证）
- GitHub Actions 成功从 HydroSHEDS 官方链接下载欧洲区域 HydroRIVERS Shapefile ZIP，文件大小 67,648,957 bytes。
- SHA-256：`500da7d36ceee0aa4c82dd625f5c53d80ba2f7ac14ad022cd3a6601bf55068e5`。
- 结构检查通过：938,544 条河段记录，PolyLine 几何，`HYRIV_ID` 核心字段存在；`NEXT_DOWN`、`HYBAS_L12` 等关联字段存在；SHP/SHX/DBF/PRJ 齐全，WGS84 投影标记通过。
- 此结果不代表几何拓扑、ID 唯一性、上下游连通、流域关联、全球覆盖或 Android 地图集成已通过。

## 未发布工程进展（2027-01-01，HydroRIVERS 真实样本下载流水线）
- 新增 `.github/workflows/hydrosheds-sample.yml`：从 HydroSHEDS 官方下载入口获取欧洲区域 HydroRIVERS Shapefile ZIP。
- 工作流运行检查器和离线回归测试，记录下载 URL、文件大小、SHA-256、SHP 几何类型、DBF 核心 ID 字段、配套文件和 WGS84 PRJ 标记，上传结构验证报告。
- 工作流尚未完成真实下载验证前，不将 HydroRIVERS 标记为已下载或已接入 Android；结构检查也不代替几何拓扑抽样。

## 未发布工程进展（2027-01-01，GHSL 样本实测完成）
- GHSL 清单审计确认 48 个全球 GeoTIFF 对象、四种配置均有 12 个时期；对象总量约 196.17 GB。3 arc-second 配置约 128.93 GB，1 km 配置约 3.31 GB。
- GitHub Actions 已从官方 S3 下载 2020 年 EPSG:54009 1 km 样本（283,202,782 bytes），SHA-256：`e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216`。
- Rasterio 检查通过：GTiff、ESRI:54009、36082×18000、单波段 Float64、1000 m 像元、NoData=-200；512×512 最近邻抽样有 62,240 个有效像元，范围 0—14,823.84375。
- 以上只验证一个时期/分辨率的单个文件和抽样窗口；全像元质量、其他 47 个对象、人口统计汇总及 Android 地图图层仍待完成。

## 未发布工程进展（2027-01-01，GHSL GeoTIFF 样本验证自动化）
- 新增 `scripts/validate_ghsl_geotiff.py`：从官方公共 S3 下载 1 km / 2020 GHS-POP 样本，计算 SHA-256，并使用 Rasterio 验证 CRS、栅格尺寸、像元大小、范围、NoData 和抽样有效值。
- GHSL Actions 工作流现在在清单审计通过后执行样本下载与验证，合并上传清单和样本 JSON 报告；样本不打入 APK。
- 单个样本的抽样统计不代表完整栅格统计，也不证明其他时期/分辨率的内容质量；待审阅真实 Artifact 后再决定地图瓦片实现。

## 未发布工程进展（2027-01-01，GHSL 清单实测与解析修正）
- GitHub Actions 已成功匿名抓取 JRC 官方 GHSL 公共 S3 清单，读取 1 页完整对象目录并生成 Artifact。
- 审计发现共 48 个 GHS-POP GeoTIFF 对象：EPSG:54009 的 100 m 与 1000 m，EPSG:4326 的 3 arc-second 与 30 arc-second；四种配置均覆盖 1975—2030 的 12 个时期。
- 首次报告将 24 个 EPSG:4326 对象列为无法识别，原因是官方文件名使用 `3ss` / `30ss` 后缀。已修正解析器并增加 3 arc-second 回归测试，分辨率现在同时记录数值和单位（metre / arc-second）。
- 目录清单不是栅格内容验证；GeoTIFF 下载、CRS/像元/NoData/有效值和 SHA-256 验证仍待执行。

## 未发布工程进展（2027-01-01，GHSL 清单自动化）
- 新增独立工作流 `.github/workflows/ghsl-inventory.yml`：支持手动启动、每月定期执行，并在 GHSL 清单脚本或工作流变更时自动运行。
- 工作流在 GitHub 托管运行器上匿名读取 JRC GHSL 公共 S3 对象清单，生成 `ghsl-inventory.json` 并上传为 30 天 Artifact；Android APK 构建不依赖此任务，数据服务暂时不可用也不会阻塞 Android 主构建。
- 工作流先运行 GHSL 检查器离线测试，再抓取真实对象目录；未成功运行前不把对象目录标记为已获取。对象清单成功也不代表 GeoTIFF 像元、空间覆盖或 Android 图层已验证。

## 未发布工程进展（2027-01-01，GHSL 数据工程）
- 核验 JRC GHS-POP R2023A 官方数据页与 AWS Open Data Registry：1975—2020 年每五年估算，2025/2030 为短期预测；值为每格人口数。
- 确认官方公共 S3 前缀 `s3://jrc-ghsl/ghs-pop/`（eu-central-1）可匿名列目录，AWS Open Data Registry 标注 CC BY 4.0，须保留 JRC 署名与引用。
- 新增 `scripts/inspect_ghsl_s3_inventory.py`，支持 S3 ListObjectsV2 分页、文件名时期/CRS/分辨率/版本识别、时期缺口报告；明确不将 ETag 当作 MD5/SHA-256。
- 新增 5 项离线测试，覆盖文件名解析、XML 命名空间、时期统计和分页标记。
- 新增 `docs/GHSL_VALIDATION.md`，说明真实栅格验证门槛与 Android 接入策略。
- 尚未抓取完整目录、下载 GeoTIFF 样本或集成 Android 图层；不发布新版本。

## 未发布工程进展（2027-01-01，CI 与项目计划）
- 检查最近两次 HydroSHEDS 工程提交的 GitHub Actions：run 53113178341（commit 149eed66）与 run 53113237505（commit 0d5d0eee）均完成成功；Android Debug APK 编译和 Artifact 上传步骤均成功。
- 两个构建产物均已生成，Artifact 名称为 TimeAtlas-debug-apk，保留期至 2027-01-31；它们是 Debug 构建产物，不代表新版本发布。
- 新增 docs/PROJECT_PLAN.md，汇总全球水文、人口、行政区、民族语言、历史时空、地形、地图性能、国际化和质量保障的长期计划与阶段验收标准。
- 官方 HydroSHEDS FAQ 现说明 HydroSHEDS v2 已于 2026 年 7 月开始发布首批核心数据，但目前公开范围仅覆盖美洲；它不能替代覆盖全球的 v1 二级矢量产品。本项目后续将按区域覆盖和产品类型分别评估，不混淆版本。
- 官方 HydroRIVERS 区域下载在当前执行环境中未能成功获取，因此没有真实数据包校验结果，也没有宣称水文图层已集成。


## 未发布全球河网工程进展（2027-01-02）
- HydroRIVERS 九区域真实下载/审计全部完成：9/9 区域通过，共 8,477,883 条记录，HYRIV_ID 全部唯一，0 个无效几何、0 个非线几何。
- 8,321,721 条非零 NEXT_DOWN 引用全部在各自区域文件内解析成功；区域汇总器与回归测试通过。
- Android 端尚未接入全球河网图层；目前仅保留欧洲局部 MVT 原型，全球瓦片、跨区空间查询和设备性能验收仍待完成。


## 全球数据目录与覆盖矩阵（2027-01-02）
- 新增 `docs/GLOBAL_DATA_COVERAGE.md`，统一区分数据源宣称覆盖、TimeAtlas 实际下载/验证范围与 Android 集成状态；覆盖行政区、河流/湖泊/流域、人口、DEM、语言、族群和历史疆域。
- 更新 `docs/data-catalog.json`：记录 GHSL 四期全像元扫描、HydroRIVERS 欧洲样本和 HydroBASINS 九区域真实审计结果，补充可机器读取的验证信息。


## 未发布行政区全球抽样结果（2027-01-02）
- 完成全球分区 ADM3–ADM5 深度抽样（每层每区域最多 1 个国家，共 13 个样本）。
- 7 个样本的全部有效子级均与父级有正面积重叠；3 个样本有少量子级未匹配：韩国 ADM3 8/3,504、乌克兰 ADM3 16/10,375、瓦努阿图 ADM3 2/929。
- 3 个样本的父级图层返回 HTTP 404（捷克 ADM4、斐济 ADM4、法国 ADM5），标记为不可用而非验证失败或通过。
- Puerto Rico 已归入北美洲，French Guiana 归入南美洲，Réunion/Mayotte 归入非洲，太平洋岛屿属地映射继续完善。最新报告：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168123523。


## 未发布全球水文数据工程进展（2027-01-02，首轮真实结果）
- HydroBASINS v1c Standard 九区域真实 ZIP 均成功下载并执行 1—12 级全要素审计：af L12 230,028、ar 46,882、as 160,508、au 83,929、eu 137,658、gr 16,990、na 122,251、sa 136,157、si 99,680，L12 合计 1,034,083 条；所有嵌套层级记录合计 3,786,228 条（不同 Pfafstetter 层级相互嵌套，不能作为独立流域数相加）。
- 九区域 L12 均存在少量 Shapely 几何无效源要素，合计 6,932 / 1,034,083（约 0.67%）；全部嵌套层级共报告 33,477 次无效几何记录，跨层级有重复表达。未自动修复源几何。
- AU 区域初检最大经度约 180.000643°，接近日期变更线；增加 0.001° 边界浮点容差后，第二轮九区域审计 9/9 通过结构/ID/Pfafstetter 检查，源坐标未截断或改写。所有区域几何有效性仍未达到零异常标准。
- 首轮报告：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53167704004；第二轮容差复核成功：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168195201；全球汇总矩阵及汇总器测试成功：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168301561。此结果证明九区域档案均可获取，不代表 HydroBASINS 覆盖南极洲，也不代表全局水文网络拓扑或地图集成验收完成。


## 未发布全球水文数据工程进展（2027-01-02）
- 新增 HydroBASINS 九区域全球覆盖验证工作流，按官方技术文档定义的 af/ar/as/au/eu/gr/na/sa/si 区域分别尝试获取 v1c Standard 1—12 级档案。
- HydroBASINS 审计脚本新增区域代码标识；可下载区域执行原有全要素几何有效性、HYBAS_ID、PFAF_ID、父级编码和区域内拓扑引用检查。
- 区域下载失败以 source_file_unavailable 记录，不作为该区域没有流域数据的证据；区域内下游引用未匹配也不直接等同于全球网络断裂。
- 首次九区域 Actions 运行尚待完成，当前没有声称全球 HydroBASINS 已全部下载或通过验证。


## 未发布全球数据工程进展（2027-01-02）
- 行政区深度审计新增 ISO-3 全球分区抽样，覆盖非洲、亚洲、欧洲、北美洲、南美洲和大洋洲，并保留未归类特殊地区单独统计。
- 每个 ADM3/ADM4/ADM5 层级在每个区域选择行政单元数较大的代表国家，按国家去重，避免审计默认只检查 API 返回顺序靠前的欧洲国家。
- GitHub Actions 默认深度抽样调整为每层每区域最多 1 个国家；完整元数据覆盖率依旧扫描 geoBoundaries ALL 接口，不受抽样限制。
- 新增全球区域识别与分层抽样离线回归测试。该机制扩大验证地域多样性，不代表所有国家或全部边界已通过几何质量验收。


## 未发布数据工程进展（2027-01-01）
- 核验 HydroRIVERS、HydroLAKES、HydroBASINS 与 HydroATLAS 官方产品：补充河段筛选阈值、湖泊面积阈值、流域 Pfafstetter 层级、南极洲覆盖缺口和各产品许可差异。
- 根据 HydroSHEDS 官方 FAQ 修正数据语义：基础 HydroRIVERS/HydroLAKES/HydroBASINS 不保证逐要素名称，地图必须以源 ID 为主，外部名称需要独立来源匹配。
- 新增 scripts/inspect_hydrosheds_archive.py，可不解压地检查官方 Shapefile ZIP 的 SHP/DBF/SHX/PRJ 配套、几何类型、核心 ID 字段、记录数和 WGS84 标记；新增合成档案回归测试。尚未下载或验证真实数据包，也未接入 Android 地图。


## 未发布开发记录（2027-01-01）
- 修正 CShapes 2.0 时间轴地图的真实字段映射：按官方代码本使用 `statename` 显示国家/属地名称、`fid` 识别要素，避免误用通用 `name` 字段导致地图名称为空。
- 数据来源文档补充 CShapes OGC API 的示范服务属性、有效期和服务可用性限制；未改变数据集覆盖范围，也未增加古代疆域数据。

## 0.9.2 — 开发迭代（2027-01-01）
- 历史时间轴增加公元前/公元年份输入、范围校验和史前/古代/中世纪/近代/现代快捷跳转。
- 将内部时间下限修正为 -9999（对应公元前 10000 年），避免滑块错误覆盖公元前 10001 年。
- 八种界面语言补齐年份输入、时代快捷入口和时间轴状态说明。
- HYDE 3.3 数据目录补充 ASCII 栅格结构与真实时间步长；新增并修正 ZIP 头信息检查器 `scripts/inspect_hyde_archive.py`，按官方 `yearBC_pop.zip` / `yearAD_pop.zip` 包名解析无纪元后缀的栅格年份，并增加回归测试。工具仅检查栅格元数据，不抽取全量栅格、不代表地图已接入。
- HYDE 官方模型 README 声明 CC BY 3.0，OWID 快照标 CC BY 4.0，第三方索引另报 CC BY-NC-SA 4.0；DOI 页面自动访问受限，许可暂列未解决，正式再分发前必须人工核验 DOI 页面及下载包许可文件。


## 0.9.1 — 开发迭代（2027-01-01）
- 修正应用内版本页/设置页显示，统一为 0.9.1（versionCode 14）。
- 历史时间轴交互范围扩展至 10000 BCE—2023 CE，按公元前/公元显示并避免出现公元 0 年。
- 只有 1886—2019 年允许调用 CShapes 2.0；其他年份明确显示暂无对应边界数据，不会将现代国界伪装成古代疆域。
- 八种语言同步更新历史时间范围说明。
- HYDE 3.3 人口栅格和古代政权疆域仍未接入；本次时间轴范围扩展不代表这些数据已上线。


## 0.9.0 — 首个公开预览版（2027-01-01）

### 发布内容
- 将应用版本号更新为 0.9.0（versionCode 13），作为 TimeAtlas 首个公开预览版。
- 汇总当前已实现能力：全球地图、行政区划浏览与条件下钻、WorldPop 点位人口查询、气候常年值、高程点位查询及八种界面语言。
- 首发 APK 由 GitHub Actions 自动构建，使用 Android Debug 签名，供公开体验与反馈；不宣称具备正式签名升级通道。
- 历史人口栅格（HYDE 3.3）、古代政权疆域及史前考古文化区仍未接入应用，继续列为后续开发任务。


## 历史时空范围扩展（2027-01-01，文档/数据规划更新）
- 明确 TimeAtlas 历史时间轴目标为“史前至今”，不再以公元 1800 年或 CShapes 的 1886 年作为全局起点。
- 新增 `docs/HISTORICAL_ATLAS_PLAN.md`，规定 BCE/CE 时间轴、无公元零年显示、史前考古文化与政治疆域分层、历史边界证据字段及验收样本。
- 将 HYDE 3.3（10000 BCE—2023 CE，约 5 arc-minute）登记为首期长时段历史人口优先候选；数据属于模型重建，尚未接入 Android。
- 明确 HYDE、GHSL 与 WorldPop 不得无说明拼接；CShapes 仍只表示 1886—2019 年近现代国家/属地边界。
- 同步更新 README、路线图、数据实施规范、数据来源与机器可读数据目录；本次是文档和数据规划提交，不改变 Android 应用版本号，也不宣称新增地图功能已上线。

## 0.8.3（开发中）
- 新增 Copernicus DEM GLO-90 单点高程查询：在地图选中地点后，可通过 Open-Meteo Elevation API 查询地表高程（米）。
- 显示数据分辨率、DSM 语义及 Copernicus/Open-Meteo 来源说明。
- 八种语言新增高程查询界面文案。
- 限制：目前仅点位查询；全球 DEM 栅格瓦片、坡度/坡向和 GLO-30 高分辨率数据仍未完成。


## 数据工程进展（2027-01-01，开发记录）
- 统一明确人口、独立水文、民族/语言、古代历史疆域与 DEM 的数据语义、许可和验收门槛。
- 更正 CShapes 状态：近现代国家疆域已在 0.8.2 时间轴接入；古代政权疆域仍未实现。
- 新增 docs/DATA_IMPLEMENTATION.md，规定全球栅格/矢量数据的分层、瓦片化、属性查询、缺失值和设备验收标准。
- 修正 README 过时的 0.8.0 版本概览，并细化未完成数据专题。


## 0.8.2 - 2026-12-31

### 修复与新增
- 修复设置页语言列表无法上下滚动的问题。
- 新增 TimeAtlas 专用矢量启动器图标，并在 Manifest 中配置 icon / roundIcon。
- 地图页新增国家/行政区快捷入口，可直接打开全球国家目录与 geoBoundaries 行政区探索。
- 行政区地图支持独立标签字段，便于展示历史疆域等非 geoBoundaries 数据。
- 时间轴接入 CShapes 2.0，支持 1886—2019 年有效国家边界按年查询、地图显示和点击查看国家名称。
- 扩展地点搜索返回数量和地址类型识别，改善城市、城镇与行政区搜索分类。
- WorldPop 国家人口摘要字段解析增加兼容性，避免将缺失字段默认为零。

### 限制
- CShapes 仅覆盖 1886—2019 年独立国家和属地疆域，许可为 CC BY-NC-SA 4.0，仅限非商业使用并须署名、相同方式共享。
- 国家下级行政区覆盖因国家而异；城市通过地点搜索定位，不应将城市搜索结果误认为统一全球行政区数据。
- 全球人口热力瓦片、GHSL 历史人口栅格和独立 HydroSHEDS 矢量专题尚未完成。


## 0.8.1 - 2026-12-31

### 新增
- 地图定位地点后可选择 2015—2030 年，查询 WorldPop Global2 R2025A 的约 100 米人口栅格单元估算。
- 结果显示实际数据年份、栅格单元面积及 API 返回的国家/行政单元信息，并明确说明它是栅格模型估算，不是建筑或个人级人口。
- 新增人口点位查询的八语言界面资源，并将应用版本升级至 0.8.1。

### 数据状态说明
- 本次完成的是 WorldPop 点位查询，不是全球人口栅格热力瓦片。
- GHSL 历史人口、HydroSHEDS 独立水文矢量、语言区域、CShapes 历史疆域和 Copernicus DEM 已补充来源/许可核验说明，应用级地图切片与查询仍需后续实现。

## 0.8.0 - 2026-12-31

### 新增
- 新增马来语（Bahasa Melayu，`ms`）界面翻译，设置页可即时切换。
- 将马来语加入 Android 系统应用语言配置、地图地名语言优先级及 GitHub Actions 资源完整性检查。
- 补充面向全球用户的项目简介，明确产品定位、当前能力、数据原则和开发状态。

### 说明
- 马来语地图标签仅在底图数据提供 `name:ms` / `name_ms` 等字段时显示马来语名称；缺少本地化名称时回退数据源名称。
- 马来语翻译已覆盖当前 103 个界面字符串资源，仍需母语使用者审校和设备布局检查。

# 更新日志

## 0.7.1 - 2026-12-31

### 修正
- 将 NASA POWER 气候常年值的降水参数调整为 Climatology 服务支持的 IMERG_PRECTOT，避免使用主要用于其他时间尺度的 PRECTOTCORR。

# 更新日志

## 0.7.0 - 2026-12-31

### 新增
- 新增 Esri Hydro Reference Overlay 全球水文参考图层，可在图层页开关。
- 新增 Glottolog 5.4 语言参考点图层，按需下载，缓存 30 天；仅显示有坐标的语言条目，不绘制未经来源支持的语言领土面。
- 更新七种语言的图层说明与归属信息。

### 说明
- 水文参考图层为全球小比例尺综合参考，非 HydroRIVERS 原始矢量数据库；高比例尺部分存在区域覆盖限制。
- Glottolog 点位是语言位置参考，不代表完整分布边界、使用人口或官方语言地位。

# 更新日志

## 0.6.0 - 2026-12-31

### 新增
- 地图地点定位后可查询 NASA POWER 气候常年值：平均气温、相对湿度、风速与降水。
- 查询使用所选地点的经纬度；失败时显示不可用，不伪造或填充数值。
- 更新七种界面语言的气候查询文案。

### 说明
- NASA POWER Climatology API 返回气候统计值，不是实时天气。
- 全球人口栅格、独立水文专题、历史疆域及民族专题仍未完成地图级集成。

# 更新日志

本文件记录每个公开版本的主要变化。开发中的内容会明确标记，不代表已正式发布。

## 0.5.0 — 开发中

### 全球地图与语言
- 将演示底图替换为 OpenFreeMap Liberty 全球矢量底图，使用 OpenMapTiles / OpenStreetMap 地理要素。
- 地图标签按当前应用语言优先读取本地化字段（例如 `name:zh`、`name:de`），并兼容 `name_zh`、`name_de`；缺少译名时回退数据源名称、英文名称或道路编号，不自行翻译专有地名。
- 行政区地图标签也优先读取数据中实际存在的本地化字段；没有翻译字段时保留 geoBoundaries 原名。
- 新增 Esri World Hillshade 全球地形阴影栅格图层，可在图层页开关。
- 图层页新增真正可操作的水系显示开关，可控制底图河流、湖泊和水体要素。

### 人口数据
- 国家详情接入 WorldPop API v3 的 2025 年人口估算，显示总人口、人口密度、实际数据年份和数据来源。
- 人口统计按国家 ISO-3 代码请求并缓存 24 小时；接口异常时显示不可用状态，不伪造为 0。
- 本次接入的是国家级统计摘要，不代表已接入全球人口栅格热力图。

### 界面
- 图层页改为开关控件与状态说明，区分已接入数据和仍在核验的数据专题。
- 地图控制按钮缩小，地图容器增加圆角，减少遮挡并统一视觉层级。
- 七种语言同步更新图层状态、数据来源和人口统计文案。

## 0.4.0 — 开发中

### 新增
- 新增全球行政区划浏览器，不再局限于中国。
- 接入 geoBoundaries Open 全球 ADM0 元数据目录，可按国家名称或 ISO-3 代码检索。
- 选择国家后按需获取 ADM1 边界元数据和简化 GeoJSON；数据支持时可继续查看 ADM2。
- 展示行政层级、数据代表年份、原始来源与许可信息。
- 新增全球行政区划浏览器的七种语言界面资源。

### 构建与质量修复
- 修复英文、法文 Android 字符串资源中的未转义撇号，避免资源合并阶段失败。
- 扩展多语言检查脚本，提前检查 Android 字符串资源的撇号转义规则。

### 地图交互进展
- 接入 geoBoundaries CGAZ 全球 ADM0 复合边界图层，支持全球国家轮廓总览和地图点击国家进入对应 gbOpen 国家行政区数据。
- 国家目录名称根据当前应用语言本地化显示，ISO-3 无法映射的特殊代码回退数据源名称。
- 全球复合边界和国家逐国边界分开使用，并在地图旁说明 CGAZ 争议区域定义差异。
- 新增 MapLibre 行政区地图组件，支持将选定国家的 ADM1/ADM2 GeoJSON 绘制为填充边界与轮廓线。
- 点击地图多边形或列表条目可选中行政区，使用独立高亮图层突出边界，并显示要素 ID 与父级 ID。
- 通过选中详情卡片进入下一级；更深层级必须在全部要素中具备完整、非空的父级 ID 关联字段，否则安全停止下钻。
- 新增行政区名称标签，读取 GeoJSON 的 `shapeName` 属性；缩放级别 3 以下隐藏标签，并启用碰撞检测减少密集区域的文字重叠。
- 增加层级路径返回；无下级数据时保留当前地图和列表。
- 刷新按钮按当前国家、层级和父级关系重新获取数据。
- 行政区目录与元数据默认缓存 24 小时，GeoJSON 几何缓存 7 天；网络失败时可使用已有缓存，HTTP 404 不使用旧缓存覆盖真实的无数据状态。
- 全球总览与国家选择已接通；国家级 ADM1/ADM2 地图自动缩放至边界范围，ADM2 图层按所选 ADM1 过滤。

### 行政层级加载可靠性
- 加载期间拦截重复的地图国家进入与下钻操作，避免连续点击触发并发请求并相互覆盖页面状态。
- 收紧国家入口的 ADM1→ADM2 回退条件：仅在 ADM1 明确不存在（HTTP 404）或无可用元数据时回退；网络、服务器及解析错误直接显示，不再被误判为层级缺失。

### 父级关系安全检查
- 加强 ADM3–ADM5 下钻条件：父级 ID 字段必须覆盖该层级全部 GeoJSON 要素且值非空；不完整时明确报错，不再只凭任意一个要素含字段就继续过滤。

### 覆盖率审计工具
- 新增离线自动化回归测试，覆盖 API 响应结构、父级 ID 完全匹配、父级字段缺失、父级 ID 无法匹配，以及接口失败时覆盖率不得误报为 0% 等关键场景；Android 构建 CI 在编译前执行这些测试。
- 深度审计现在严格验证父子 GeoJSON 均为合法 FeatureCollection，拒绝缺失 features 数组或包含非对象要素的异常响应，避免把损坏数据误分类为正常的父级字段缺失。
- 加强审计失败处理：ADM0 分母或 ADM3–ADM5 接口不可用时，不再将未知结果伪装成 0% 覆盖或全部缺失；报告标注不完整状态与接口错误，工作流即使审计失败也保留报告 Artifact。
- 新增 `scripts/audit_admin_coverage.py`，按 geoBoundaries 当前 API 汇总 ADM3–ADM5 国家/地区覆盖、行政单元数、代表年份、许可与 GeoJSON 下载入口。
- 新增每周自动运行的 GitHub Actions 元数据审计工作流；也可手动选择下载简化 GeoJSON 深度核查 `ADM{n-1}_ID` 与父级 `shapeID` 的关联情况。
- 审计结果以 JSON 和 Markdown Artifact 输出；未实际运行审计时，不将覆盖率和父级关联质量标记为已完成。

### 技术与数据说明
- GeoJSON 文档在每次地图数据变更时仅解析一次；后台解析阶段预建要素 ID 索引，点击高亮从全量遍历改为 ID 直接查找，并将相机缩放效果与数据解析解耦，减少重复计算。
- 行政区列表选择地图要素时复用 shapeID 索引，避免在大列表中重复线性搜索。
- 当前范围刷新入口增加加载状态保护，避免刷新与其他行政区请求并发执行。
- 优化行政区地图 GeoJSON 渲染：边界坐标遍历与选中要素筛选移至 Default 调度器；基础边界更新、相机范围计算与选中高亮拆分为独立效果，点击行政区不再重复重置整份 GeoJSON 或重新计算边界范围。
- 优化行政区 GeoJSON 过滤后的结果组装，复用已解析对象，避免再次序列化并完整解析大型 GeoJSON，降低深层行政区加载时的额外内存与 CPU 开销。
- 当前已实现全球 ADM0 总览地图、国家地图入口、ADM1–ADM5 条件下钻、父级过滤、层级路径返回和当前范围刷新；更深层级的实际覆盖由国家数据字段决定。
- ADM3–ADM5 的实际国家覆盖取决于各边界文件的父级关联字段；完整国家详情和跨来源边界对照仍未实现。
- 各国 ADM 层级与实际行政制度并非一一对应；缺失层级不推测、不补造。
- 每个边界图层的许可与来源以 geoBoundaries 返回的原始元数据为准。

## 0.3.0 — 2026-12-31

### 新增
- 新增简体中文、英语、德语、法语、西班牙语、日语、韩语七种界面语言。
- 新增设置页语言选择；使用 AndroidX AppCompat 应用语言 API 保存用户选择，并声明 Android 13+ 系统应用语言配置。
- 地点搜索按当前所选语言请求地名，并将常见地点类别本地化显示。

### 改进
- 将界面文本迁移至 Android 字符串资源，便于持续校对和扩展翻译。
- 增加统一地理术语表与多语言校对规范。
- 增加七种语言资源键及格式化占位符的 CI 检查。

### 已知限制
- 地图样式自身的底图标签语言由地图样式/瓦片服务决定，不保证完全随界面语言切换。
- 专题图层、历史疆域与离线地图仍未接入。

## 0.2.0 — 2026-12-31

- 加入 OpenStreetMap Nominatim 地点搜索与地图定位。
- 完善 MapView 生命周期管理。
- 明确区分当前可用功能与规划中功能。

## 0.1.0 — 初始版本

- 建立 Kotlin + Jetpack Compose Android 项目。
- 接入 MapLibre 在线地图。
- 建立中文地图、图层、时间轴、百科页面框架。
- 配置 GitHub Actions 自动构建 Debug APK。


## 0.9.2 开发迭代补充（2027-01-01）

### 验证
- 修复 XYZ MVT 瓦片边界浮点精度回归：使用相对瓦片跨度的 epsilon，避免世界坐标尺度下 `nextafter` 无法改变减法结果的问题。
- HydroRIVERS 欧洲中部真实数据 MVT 构建通过：z3—z5 共 20 张 PBF；范围内读取 179,133 条河段，生成 538,978 个跨瓦片/级别要素实例；20 张瓦片全部成功解码。
- Android Debug APK 最新 CI 构建成功，Artifact 已上传；本次无应用版本号变更。

### 限制
- HydroRIVERS 仅完成区域瓦片生成与解码验证，尚未托管、接入 Android 或完成点击属性查询。
- HydroRIVERS 许可页面允许商业使用，但再分发约束引用了单独 License Agreement；在获得并核对完整条款前不公开镜像衍生瓦片。


### HydroBASINS 欧洲样本验证（2027-01-01）
- 新增官方 Europe Standard levels 1–12 下载与结构检查工作流。
- 真实 ZIP 检查确认 12 个多边形层、核心 HYBAS_ID 与拓扑字段、WGS84 投影及配套文件完整；最高细分层 L12 为 137,658 条记录。
- 当前只通过结构检查；全要素几何、ID 唯一性和上下游/层级拓扑仍待验证。


### HydroBASINS 全要素审计补充（2027-01-01）
- 完成欧洲 1—12 级 502,820 条嵌套记录的 HYBAS_ID / PFAF_ID 唯一性、编码、父级 Pfafstetter 关系及 NEXT_DOWN / NEXT_SINK / MAIN_BAS 引用检查。
- 区域内非零拓扑引用均解析成功；发现 5,482 个无效源多边形（约 1.09%，主要为 Ring Self-intersection）和 1 条 L12 SUB_AREA 非正值。
- 审计报告将结构有效性与源几何质量分开记录；未静默修复原始几何。


### HydroRIVERS MVT 属性扩展（2027-01-01）
- MVT 属性白名单从 7 项扩展到 HydroRIVERS v1.0 官方 14 项，补齐 MAIN_RIV、上下游距离、上游面积、内流标志、经典河流序、流量等级等字段。
- metadata.json 增加全部字段的语义和单位。
- 最新真实构建 run 53159320040 成功：20 张瓦片全部解码，实际编码 534,382 个要素实例；0 缺失 HYRIV_ID、0 非线几何；Artifact 约 21.85 MB。


### HydroRIVERS / HydroBASINS L12 全量 ID 联查（2027-01-01）
- 新增官方欧洲区域 HydroRIVERS.HYBAS_L12 → HydroBASINS L12.HYBAS_ID 全量连接审计。
- 938,544 条河段 ID 唯一，HYBAS_L12 缺失 0、未匹配 0；135,158 个流域关联至少一条河段，2,500 个流域无达到 HydroRIVERS 阈值的河段。
- 两个数据集均为 EPSG:4326；连接通过精确源 ID 完成，不使用空间猜测。


## 2027-01-02

- HydroLAKES v1：完成官方 820,295,132-byte 档案全量要素审计（1,427,688 条）。全部 Hylak_id 唯一，空几何/非 Polygon/关键面积与岸线属性异常均为 0；发现 770 个无效源多边形（约 0.054%），整体几何质量检查未通过。新增无效几何原因分布与最多 50 条样本 ID 诊断输出；不自动修复源数据，不把工作流成功误读为数据质量全通过。
- Android：main HEAD `65f856b` 的 Debug APK 编译和上传步骤通过，Artifact 约 33.0 MB；尚未完成真机安装、渲染和交互验收。

- HydroLAKES：完成 1,427,688 条要素全量审计，确认 770 个无效源多边形；新增 Shapely `make_valid` 非破坏性诊断预览，记录修复几何类型、部件组成及平面面积变化，不修改或覆盖原始数据。新增对应回归测试，等待 GitHub Actions 全量验证。


## 未发布 HydroLAKES 全量几何修复诊断（2027-01-02）

- 完成 HydroLAKES v1 全部 1,427,688 条记录的 ID、几何和关键数值属性审计。
- 识别 770 个无效源多边形；所有 770 个 Shapely make_valid 诊断输出均有效且仅含 Polygon 部件，非 Polygon 残留为 0。
- 最大相对平面面积变化为 1.8938177014006935e-14。该数值基于 EPSG:4326 平面面积（平方度），不能解释为测地线面积精度。
- 诊断未修改源数据；湖泊派生几何仍需测地线面积、可视抽样与拓扑复核后才能批准发布。
- GitHub Actions run 53232398161 成功，Artifact 18437933744 保存结构与要素级审计报告。


## 未发布 HydroLAKES—HydroBASINS 空间关联工具（2027-01-02）

- 新增基于 HydroLAKES Pour_long/Pour_lat 与 HydroBASINS v1c L12 多边形的点落区审计程序，不假设不同产品 ID 可以直接连接。
- 新增 Shapely STRtree 空间索引、批量点查询、边界多重命中与未命中报告。
- 无效 HydroBASINS 几何仅在内存中 make_valid 后用于查询，并保留修复计数；源数据不会被改写。
- 新增欧洲试验及可手动选择九区域全部运行的 GitHub Actions 工作流；单元测试与语法检查已通过。
- 欧洲区域真实关联审计仍在运行，匹配率和覆盖结果待报告生成后更新。

### Added
- Added a user-adjustable opacity control for GHSL 1975/2000/2010/2020 raster preview layers in the Android layer settings. The selected opacity is applied to the active MapLibre raster layer immediately; values are clamped to 15%–100% to keep the overlay visible and prevent invalid rendering values.

### Validation
- Android Gradle unit tests and Debug APK build for this change are running through GitHub Actions; successful compilation and device-side visual behavior are not claimed until CI and device checks complete.


### Added
- Added per-zoom MVT tile counts, byte totals/min/max and feature-tile instance summaries.
- Added a configurable hard per-tile byte budget (default 2,000,000 bytes); oversized tiles fail the build with a clear instruction to split the region or adjust zoom strategy.
- Added regression coverage for sorted per-zoom summaries; the Europe workflow now explicitly applies the 2 MB per-tile budget.

### Validation
- Previous MVT pilot run `53262172983` passed: 20 tiles, 82,892 feature-tile instances, 0 missing lake IDs and 0 invalid decoded geometry types. Raw tile bytes total 4,822,758; minimum 21,465; maximum 1,307,261. Artifact `18450533200` is 2,519,647 bytes compressed. This run predates the new 2 MB enforcement and per-zoom summary fields.
- New budget/summary implementation is under validation in MVT run `53267851301`; do not treat the new guard as passed until that run completes.

### Notes
- The 2 MB limit is a conservative engineering guard, not a universal mobile-network guarantee. Global partitions and zoom-level policies still require measurement.

# [Unreleased] - 2027-01-02

### Validation
- Android Actions run `53259749670` (#942, commit `ed0783ad3267e72d706e8c2a34478d3ba213f756`) completed successfully: language-resource checks, Python syntax/regression checks, Debug APK compilation and artifact upload all passed. Artifact `18449919146` is 33,031,304 bytes, SHA-256 `f560f1672259e4cba0c394e917d2cfc0b775f1fd5e2d9442aef9f5122ca0a450`, expires 2027-02-01. This is a CI Debug build, not a stable release or device acceptance.

## [Unreleased] - 2027-01-02

### Fixed
- Fixed the administrative-boundary map style initialization call to pass the required GHSL raster opacity argument, using the same 0.72 default as the main map.

### Added
- Added a full-archive HydroLAKES repair-preview neighbor-topology audit. It checks all 770 invalid source candidates against valid neighboring lake geometries, distinguishes zero-area boundary contact from positive-area overlap, and preserves the original archive unchanged.
- Added a nine-region HydroLAKES pour-point to HydroBASINS L12 summary tool with strict global-pass semantics and regression tests.
- Added WGS84 ellipsoidal geodesic area comparison to the non-destructive HydroLAKES geometry-repair diagnostic.
- Added `docs/audits/HYDROLAKES_GLOBAL_VALIDATION_2027-01-02.md`, preserving the verified nine-region join and topology-audit results.

### Validation
- Android Actions run `53258549037` (#911), commit `ec0c572`, completed successfully: eight-language checks, Python audit checks, Debug APK compilation and artifact upload all passed. Artifact `18448604910`, 33,031,310 bytes, SHA-256 `ab982425b08b4ef20fa4f749a4040ac54fc3a63f2d189b1192509c25664c446e`; expires 2027-02-01. CI Debug build only; not a stable release or device acceptance.
- HydroLAKES nine-region join run `53254103754`: 9/9 expected regions present and passed; 1,426,834 in-region pour points uniquely matched to HydroBASINS L12; unmatched 0, ambiguous 0; `global_coverage_complete=true`.
- HydroLAKES neighbor-topology run `53253992498`: 1,427,688 features scanned; 770 invalid-source candidates; 40 intersections involving 31 candidates; zero positive-area overlap pairs and zero topology errors. Source geometry was not modified.
- HydroLAKES full-data audit run `53252807162`: 1,427,688 features; 770 invalid source polygons; 770/770 non-destructive make_valid previews produced valid polygonal output and geodesic area comparisons; maximum relative WGS84 geodesic area change 6.149756429379429e-16.
- Android CI success does not replace real-device rendering, performance or network acceptance.
- Data catalog quality runs `53259308023` (#57) and `53259749638` (#58) passed: 13 datasets validated, all 11 catalog regression tests passed (including new nine-region completeness/count-consistency guards), and eight-language resource validation passed.
- Added a scheduled/manual GHSL tile HTTP health-check workflow and regression tests. Runs `53259656311` (#5) and `53259720330` (#6) both passed all 7 regression tests and all 8 representative z0/z1 tile endpoints across 1975/2000/2010/2020: HTTP 200, `image/png`, PNG signature and IEND framing all passed. This validates endpoint availability and basic file framing, not Android device rendering.
- Android Actions run `53259407917` (#926) completed successfully and uploaded Debug APK Artifact `18450631272` (33,031,304 bytes; SHA-256 `38b8081e7ce9e1d03536df20efedb09aee3a45d418adfd3f85e222953e5748ec`; expires 2027-02-01). This remains a CI Debug build, not a stable release or device acceptance.

## [Unreleased] - 2027-01-02

### Changed
- Refresh README with the verified latest main-branch commit and Android Actions run #850; distinguish a successful Debug build from device acceptance and a stable release.
- Update the global coverage matrix with the completed HydroLAKES full-feature audit: 1,427,688 records, 770 invalid source polygons, and 770/770 successful non-destructive repair previews; source geometry remains unchanged.
- Record the next validation gates for HydroLAKES geodesic/topology review, nine-region lake-to-basin linkage, and GHSL HTTP/device rendering checks.

### Validation
- Verified latest commit `7c567a4` and Android Actions run `53246850259` (#850): all workflow steps succeeded; Debug APK Artifact `18444427939` is 33,027,661 bytes and expires 2027-02-01.
- Documentation-only commits; no new Android APK or device-level behavior is claimed by this documentation update.

## [Unreleased] - 2027-01-02

### Changed
- Clarified network-mode behavior in all eight UI languages: Offline blocks selected data queries but MapLibre basemap/style/tile requests may still use the network; Automatic, Global direct and Mainland China preferences currently use the same official endpoints.

### Research
- Verified the offline API against the exact MapLibre Android SDK 11.8.0 source tag used by the app: OfflineManager creation/listing, OfflineRegion observer/status/state/deletion, and CJK glyph inclusion are available.
- Reviewed OpenFreeMap's current offline terms for the Liberty basemap: each user-started download must stay within both 3,000 tiles and 50 MB, use the built-in MapLibre Native offline downloader at default concurrency (or no more than four parallel requests), and send an app-identifying unique User-Agent.
- Audited the exact MapLibre Android SDK 11.8.0 FileSource public API: it exposes URL transformation but no public request-header/User-Agent setter was found. Offline downloads therefore remain blocked; URL parameters are not a valid substitute.
- Added docs/OFFLINE_MAP_POLICY.md documenting the SDK/source audit, provider constraints, and implementation gates.

### Notes
- The existing preflight remains capped at 2,000 XYZ tiles, but it does not calculate all style/glyph/sprite resources or enforce the 50 MB ceiling. The pinned SDK's inspected public API does not expose a User-Agent setter.
- No OfflineManager integration, download UI, or complete offline map capability is claimed. Downloads remain blocked until a compliant request-header path, byte-limit enforcement, and device tests are implemented.

### Validation
- Updated the Android workflow to execute Gradle JVM unit tests (testDebugUnitTest) before assembleDebug; run 53245524093 passed all workflow steps for commit 1abbc4d and uploaded a 33,027,174-byte Debug APK (Artifact 18444720723; expires 2027-02-01).

## [Unreleased] - 2027-01-02

### Added
- 新增 `OfflineMapPolicy` 离线区域预检：验证经纬度边界、限制 zoom 0–8、拒绝跨日期变更线范围，并对 XYZ 瓦片数量设置 2,000 上限，防止过大的区域直接进入后续下载流程。
- 新增 `OfflineMapPolicyTest`，覆盖基础瓦片估算、缩放级别变化、非法边界、跨日期变更线、超预算区域和 Web Mercator 高纬度裁剪。

### Notes
- 预检仅为下载前的保守筛选原型，不包含样式 JSON、glyph、sprite 等资源，也不估算真实下载体积；尚未连接 MapLibre OfflineManager，当前 APK 没有新增离线区域下载 UI 或下载能力。

### Research
- 核实 MapLibre Native Android 11.8.0 的 OfflineManager / OfflineRegion 离线区域 API，并在路线图记录小区域优先、资源数限制、许可核验与真机压力测试要求；本轮仅完成技术核查，尚未实现下载管理器。

### Validation
- 修复 `MapPanel` 网络模式参数传递与 `DataCatalogScreen` 可见性问题后，最新 Android CI run `53244435916` 成功编译 Debug APK 并上传 Artifact；数据目录质量检查 run `53244435870` 成功。

### Added
- OFFLINE 模式跳过数据目录与 Glottolog 语言点数据的远程刷新，并优先读取已有缓存；同时阻止 WorldPop、NASA POWER 与 Nominatim 发起远程查询。
- 网络模式策略增加单元测试，验证 OFFLINE 禁止可选数据刷新。

### Notes
- 此为分阶段离线支持：OFFLINE 已阻止数据目录、Glottolog、WorldPop、NASA POWER 与 Nominatim 的远程请求；MapLibre 地图样式/瓦片仍可能联网，不能称为完整离线地图。AUTO、GLOBAL、CHINA 暂未切换不同服务端点。
- 最新 Android Debug APK 构建及数据目录质量检查已于 2027-01-02 通过（主分支 `112c08c`）；Artifact 仅限期保存，不代表正式发布。

## [Unreleased] - 2027-01-02

### Changed
- Glottolog 5.4 language-point data now falls back to the last locally cached GeoJSON when a refresh fails, instead of disabling the layer solely because the network is unavailable. Successful refreshes replace the cache; the fallback does not imply full offline-map support.

### Validation
- Android Debug build and unit tests are pending for this change; no new APK is claimed until GitHub Actions completes successfully.

## [Unreleased] - 2027-01-02

### Added
- Added persistent network mode preferences in Settings: Automatic, Global direct, Mainland China compatible and Offline. The selection is stored locally; actual route switching and offline-only enforcement remain pending.
- Added JVM regression tests for stable mode values and safe fallback to Automatic for unknown stored values.
- Added JVM unit tests for the centralized endpoint registry, covering audited GHSL epochs, coordinate bounds, WorldPop year bounds and encoded place-search parameters.
- Added `NetworkEndpoints.kt` and routed current map, raster, catalog, language, climate, population and place-search URLs through a single endpoint registry; region selection and fallback are not implemented yet.
- Added a China-mainland network compatibility architecture document covering endpoint inventory, selectable routes, offline fallback, mirror licensing and SHA-256 verification.
- Added roadmap items for a unified Android endpoint registry and real network validation in mainland China.

### Changed
- Updated README lake status with the completed Europe regional-mask pilot: all 117,604 lake pour points inside the HydroBASINS L1 regional mask matched exactly one L12 basin.
- Clarified that China-mainland connectivity is planned, not yet device-verified or guaranteed.

### Validation
- HydroLAKES–HydroBASINS Europe pilot succeeded in GitHub Actions run 53233635250. The L1 mask excluded 21,506 bbox-only points outside the actual region; 117,604 in-mask points were uniquely matched, with zero unmatched and zero ambiguous points. This is a Europe pilot result, not a global result.
- Android Debug APK build succeeded in run 53233635214. This confirms compilation only; it does not verify map rendering or China-mainland network access.

## [Unreleased] - 2027-01-02

### Added
- Added HydroLAKES v1 official archive download and structural audit workflow.
- Added full-feature audit for lake ID uniqueness, polygon validity and key numeric attributes.
- Recorded the verified 820,295,132-byte HydroLAKES archive and SHA-256 in the data catalog.

### Changed
- Updated README, data sources, global coverage and roadmap with completed full-feature and non-destructive repair diagnostic results; Android lake integration remains pending.
- Documented the HydroSHEDS v2 Americas first release (RIV network, HydroBASINS Beta and 1 arc-second grids) as a separate candidate, without treating it as global v1 coverage.

### Validation
- HydroLAKES archive structural audit passed: 1,427,688 DBF records, Hylak_id field, Polygon shape type, WGS84 PRJ and required Shapefile companion files.
- Full feature audit completed: 1,427,688 records; 770 invalid source polygons; IDs and numeric attributes passed. Shapely make_valid previews were valid polygon-only outputs for all 770, with no non-polygon remnants and max relative planar-area change 1.8938177014006935e-14. Source geometries remain unchanged; geodesic/topology review and Android integration remain pending.

# 更新日志

## 未发布 GHSL 四时期人口地图预览开发（2027-01-02）

- 将 GHSL XYZ 瓦片构建器扩展为接受明确的 `--epoch`，并仅允许已经完成全像元验证的 1975、2000、2010、2020 年历史估算时期；2025/2030 预测时期不会混入历史人口图层。
- GHSL Actions 工作流新增四时期瓦片构建与统一发布目录，分别写入 `ghsl/{year}/1km/{z}/{x}/{y}.png`。
- Android MapLibre 增加四个独立 GHSL RasterSource/Layer，图层页增加年份选择器；切换年份时只显示所选时期。
- 八种语言新增年份选择器说明。当前仍为 zoom 0—4 的平均重采样视觉预览，不是人口密度或行政区人口总量；需等待本次 Actions 发布完成并检查瓦片，再确认 Android 端真实可见。


## Android 全球数据目录第一版（2027-01-02）

- 新增 Android「数据」导航入口和全球数据目录列表页，读取仓库 `docs/data-catalog.json`。
- 展示目录版本、数据集数量、覆盖、分辨率、内容、许可状态、未知体积/校验和及源数据注意事项；可打开官方来源页面。
- 加入本地缓存与在线刷新；离线时显示缓存，并在刷新失败时提示数据可能过期。
- 新增八种语言资源与独立的轻量 GitHub Actions 数据目录质量检查工作流。
- 当前只实现目录浏览，不代表数据包已托管或可下载；下载器待真实文件直链、许可、大小和 SHA-256 完成核验后开发。

## 未发布数据目录 v2 与质量校验（2027-01-02）

- 将 `docs/data-catalog.json` 升级为 schema v2，为每个数据集增加访问方式、许可核验状态、实测/未知体积、SHA-256 与校验状态字段；未知值显式使用 `null`，不估算或编造。
- 重写 `scripts/check_data_catalog.py`，验证 ID 唯一性、HTTPS 来源、状态枚举、许可状态、体积类型与 SHA-256 一致性。
- 新增 `scripts/test_data_catalog.py`，覆盖有效目录、重复 ID、非 HTTPS、错误哈希、校验状态冲突、负体积和未知许可状态。
- 新增 `docs/data-catalog.schema.json` 与 `docs/DATA_CATALOG_SCHEMA.md`，定义机器可读字段契约与维护规则。
- Android 构建工作流已执行目录校验与全量 Python 单元测试；本次仍未实现应用内数据包下载器，目录下载地址/体积/哈希未知时不会伪造可下载能力。

## 未发布架构与项目首页升级（2027-01-02）

- README 明确披露仓库尚无根目录 LICENSE 文件，移除不准确的许可证徽章，避免把公开仓库误表述为已授予开源许可。
- 重构 README 首页信息层级：新增项目定位、状态矩阵、八语言/技术栈信息、数据可信原则、安装入口和项目文档导航；保留既有详细功能说明与数据审计记录。
- 新增个人可持续运行架构文档，明确不以个人自建数据中心或付费专属服务器为前提。
- 将数据分发划分为 APK 必需资源、公共在线数据、轻量静态目录、用户按需区域/专题包和大型专业数据本地导入。
- 明确 GitHub 主要承载代码、文档、目录和小型合规资源；大型原始数据优先保留在官方来源，不将 Actions 当作长期数据托管。
- 将数据目录、按需下载、SHA-256 校验、本地存储管理、缓存配额和多源容错列入后续开发任务。
- 本次文档更新不代表下载管理器、离线包管理或多源故障切换已经实现；仍需后续代码开发和测试。


## 未发布跨产品水文关联开发（2027-01-02）
- 新增 `scripts/audit_hydrorivers_hybasins_join.py`：逐区将 HydroRIVERS 的 `HYBAS_L12` 与对应 HydroBASINS L12 的 `HYBAS_ID` 精确匹配，输出匹配、空值、未匹配计数和样本。
- 扩展 HydroRIVERS 九区域工作流：同一矩阵任务下载对应 HydroBASINS 区域 ZIP，执行河段—流域 ID 联查，并把结果加入全球汇总器；真实联查结果待本轮 Actions 完成后写入目录。


## 未发布工程进展（2027-01-02，ADM3+ 父级字段语义校正）

- geoBoundaries 官方 API 文档明确列出标准父级字段：ADM1/ADM2 使用 `ADM0_ID`，ADM2 另有 `ADM1_ID`；文档没有为 ADM3–ADM5 规定同样的标准父级字段。审计器因此将高层级缺少 `ADM{n-1}_ID` 归类为 `parent_linkage_not_documented`，而不是 `parent_field_missing`。
- HTTP 404 父级图层现在单独标记为 `parent_layer_unavailable`；报告表区分未文档化字段、父级图层不可用和其他错误。
- Actions run `53166726546` 的真实深度抽样成功（Artifact `18412925502`）：安哥拉 ADM3（558 要素）、奥地利 ADM4（7,850 要素）、中非 ADM5（202 要素）均未发现标准化父级 ID 字段，报告标记 `parent_linkage_not_documented`。
- 后续加入 EPSG:6933 等积投影与 STRtree 空间索引回退：安哥拉 ADM3 558/558、奥地利 ADM4 7,850/7,850 子级要素均与对应父级图层存在正面积相交；平均最佳父级覆盖率分别为 92.95% 和 99.60%。中非 ADM5 父级 ADM4 接口返回 HTTP 404，标记为不可用而非无匹配。
- 这是三个国家/层级的抽样验收，不代表全球全部 ADM3–ADM5 已完成父级关联验证。


- GitHub Actions run `53166173333` 成功，完成 geoBoundaries gbOpen ADM0/ADM3/ADM4/ADM5 元数据请求并上传 Artifact `18412745760`（JSON + Markdown 报告）。
- 本轮 ADM0 分母为 233 个 ISO-3 代码；ADM3 覆盖 60（25.8%）、ADM4 覆盖 18（7.7%）、ADM5 覆盖 3（1.3%）。记录数分别为 61、18、3；ADM3 有一个目录外代码 PRI，需后续核查。
- 元数据质量诊断未发现重复 ISO-3、缺失 GeoJSON URL、许可或边界 ID；这不代表 GeoJSON 几何有效或父级 ID 匹配。
- 后续工作流新增每层最多 1 条 GeoJSON 父级关联抽样，待 Actions run 完成后补充真实深度检查结论。

## 未发布工程进展（2027-01-02，行政区覆盖率审计增强）

- `scripts/audit_admin_coverage.py` 新增 ADM3–ADM5 逐层元数据质量诊断，统计重复 ISO-3、唯一 ISO-3、缺失 GeoJSON URL、许可和边界 ID；原始记录仍保留，不把重复记录静默去重。
- `scripts/test_admin_coverage.py` 新增离线回归测试，覆盖重复 ISO-3 与缺失元数据计数。
- `.github/workflows/admin-coverage.yml` 新增 main 分支相关代码变更触发，并在真实覆盖率请求前运行离线测试。
- 本轮自动运行已触发；覆盖率和父级关联的真实数值须等 Actions 完成后再记录，不能以工作流排队代替审计结果。

## 未发布工程进展（2027-01-02，GHSL 四时期全像元验证完成）

- GHSL 验证器对象键测试扩展为遍历全部 12 个支持时期，逐期检查官方路径模板，并保留非法年份拒绝测试。
- GHSL 专项工作流新增 2000 与 2010 年 1 km 官方样本下载、SHA-256、GeoTIFF 元数据检查和全像元扫描步骤；将两份报告加入 Artifact。
- GitHub Actions run `53164551813` 已成功执行四期真实样本全像元扫描：1975、2000、2010、2020 每期 649,476,000 像元，负值和非有限值均为 0；四份报告均 `pixel_scan_passed=true`。Artifact ID `18411294915`，5,363,475 bytes。
- 目前只覆盖 1 km / EPSG:54009 的四个样本时期；其余 8 期及其他分辨率未验证。地图瓦片仍只由 2020 样本生成，Android 尚无年份切换；实机渲染待验收。

## 未发布工程进展（2027-01-02，GHSL 多时期样本验证）

- `scripts/validate_ghsl_geotiff.py` 新增 `--epoch` 参数，支持 1975—2030 每五年一期的官方 1 km / EPSG:54009 对象键，报告记录 epoch 与 `estimate` / `projection` 时间语义。
- 新增对象键回归测试，覆盖 1975、2020、2030 和非法年份。
- GHSL 独立 Actions 工作流在原有 2020 样本之外，增加 1975 年历史估算样本下载、SHA-256、GeoTIFF 元数据和全像元扫描；两份报告分别上传 Artifact。
- 这是两个时期、一个分辨率的质量验证，不代表 48 个对象全部完成；瓦片仍只由 2020 样本构建，Android 时间轴未接入。

## 未发布工程进展（2027-01-01，GHSL 时期语义标注）

- GHSL S3 对象清单解析结果新增 `temporal_status`，并在每种分辨率/坐标系配置的时期列表中生成 `epoch_semantics`。
- 1975—2020 统一标记为 `estimate`，2025/2030 标记为 `projection`；新增离线测试覆盖早期估算、2020 估算和 2030 预测。
- 这是数据目录元数据能力，不代表预测值已作为历史数据展示，也不改变 Android 当前仅有 2020/1 km 预览图层的状态。

## 未发布工程进展（2027-01-01，GHSL 全像元质量扫描）

- 扩展 `scripts/validate_ghsl_geotiff.py`，新增 `--scan-all`，按 GeoTIFF 原生块窗口遍历 2020 年 1 km 样本全部像元，不将全球栅格一次性载入内存。
- 全量报告包含像元总数、NoData、真实零值、有效负数、非有限值、有效像元数、最小/最大值与总和；发现负值或非有限值时工作流失败。
- 新增离线单元测试，覆盖 NoData/零值区分、负值与 NaN；GHSL 工作流将执行完整扫描并保存报告。
- 仅针对 2020 年 1 km 单个 GeoTIFF，不代表其余 47 个对象已验证；不改变人口估算/预测语义，也不表示 Android 多年份图层已接入。

## 未发布工程进展（2027-01-01，HYDE 全像元数据卫生检查）

- 扩展 `scripts/inspect_hyde_archive.py`，新增 `--scan-values`：流式扫描 ASCII Grid 主体，不解压到磁盘；报告预期/实际像元数、NoData、真实零值、负值、非有限值、有效值最小/最大值与总和。
- 增加离线回归测试，覆盖完整栅格、截断栅格、NoData 与零值区分、负值和 NaN。
- 更新 HYDE 验证说明与历史时空实施方案。本次只增加数据完整性检查能力，不代表已获得或验证官方完整数据包，也不改变 HYDE 的许可未解决状态，不接入 Android。

## 未发布工程进展（2027-01-01，Android CI Python 检查覆盖补强）

- 将 Android 主构建中的 Python 语法检查从手工枚举文件改为 `python -m py_compile scripts/*.py`，覆盖 `scripts/` 下全部 Python 脚本，避免新增审计/验证脚本遗漏在语法检查之外。
- 保留八语言资源检查、数据目录检查和 `unittest discover` 离线回归测试；本次仅调整 CI 检查范围，不改变 Android 功能、应用版本号或 APK 发布状态。

## 未发布工程进展（2027-01-01，水文与人口数据状态同步）

- 根据最新真实 Actions 结果修正路线图：HydroRIVERS 欧洲区域 20/20 MVT 解码与 14 项属性验证已完成；HydroRIVERS ↔ HydroBASINS L12 的 938,544 条河段精确 ID 联查已完成。
- 将 HydroBASINS 全要素审计中的几何质量警告保留为显式状态：5,482 个源多边形无效（约 1.09%），不静默修复。
- 将 GHSL 状态修正为 2020 / 1 km 低缩放预览瓦片已发布至 gh-pages，Android RasterSource 与图层开关已加入；真实设备渲染、其余时期和更高分辨率仍未验收。
- HydroSHEDS 衍生瓦片仍受专用 EULA、访问控制与不得独立分发条款约束，因此没有公开发布 HydroRIVERS MVT，也没有将其标记为 Android 已接入。
- 本次仅同步路线图状态，不改变 Android 代码或应用版本号。

## 未发布工程进展（2027-01-01，HydroRIVERS MVT 数据管线）
- 新增官方 HydroRIVERS 欧洲区域 Shapefile ZIP 到 XYZ MVT/PBF 的构建脚本，限定欧洲中部 bbox 和 zoom 3—5。
- 瓦片保留河段 ID、下游 ID、HydroBASINS L12 关联及长度/汇水面积/级序/流量字段白名单；不臆造河流名称。
- 新增离线测试和 GitHub Actions：真实下载、瓦片构建、抽样解码并上传 Artifact。
- 当前工作流尚待执行完成；尚未把 MVT 发布到 gh-pages 或接入 Android。

## 未发布工程进展（2027-01-01，图层页视觉与数据状态升级）
- 图层页重构为四个专题分组：基础底图、自然地理、人口专题、人文与历史。
- 可操作图层统一采用图标容器、卡片圆角、间距、说明和状态标签；信息卡片区分基础底图、点位查询和建设中专题。
- 新增八种语言的专题标题和状态文案，明确区分已启用、可开启、预览数据、参考图层、点位查询和建设中。
- 修复提交 `f6b3b51` 对应 Android CI 已成功，Debug APK 已上传为 `TimeAtlas-debug-apk` Artifact（约 32.96 MB）。该构建验证的是 GHSL 接入与首页视觉修复，尚不包含本次图层页改造。
- 新增基础自适应导航：窗口宽度低于 600 dp 使用底部 NavigationBar，达到 600 dp 切换 NavigationRail。
- 图层页和自适应导航代码等待当前 Android CI 编译验证；没有发布新版本。

## 未发布工程进展（2027-01-01，Android 编译修复与首页视觉升级）
- 已定位 GHSL 接入后的 Android Kotlin 编译失败：两处调用缺少新增的 `ghslEnabled` 参数，且 MapLibre 11.8.0 的 `TileSet.bounds` 为不可访问属性。
- 已修正地图图层调用参数，并移除不可写的 bounds 赋值；保留 XYZ 瓦片源和 zoom 0—4 限制。
- 首页视觉升级：底部导航改用 Material Icons 并强化选中态；搜索框增加图标并统一圆角/表面颜色；品牌栏采用深海蓝渐变与独立徽标；地图容器圆角统一。
- 本轮以 Material 3 的导航、色彩层级和触控清晰度为参考，未增加 UI 框架依赖。
- GHSL 工作流 run `53155112126` 成功，瓦片发布步骤通过，`gh-pages` 分支已创建；Android run `53155112200` 因上述编译问题失败，修复提交 `f6b3b51` 的 CI 仍待验证。

## 未发布工程进展（2027-01-01，GHSL 地图接入）
- 新增 MapLibre GHSL 2020/1 km 栅格图层与图层开关，瓦片源采用 XYZ、256 px、zoom 0—4，并设置全球 Web Mercator 范围。
- GHSL 工作流增加将生成瓦片发布到 `gh-pages` 分支的步骤，目标地址为 GitHub Raw 静态瓦片路径；需以本次 Actions 成功和实际 HTTP 瓦片检查确认部署。
- 八种语言新增 GHSL 图层名称、数据语义说明和署名信息。
- 该图层仅为 2020 年 1 km 单样本的低缩放级别视觉预览；平均重采样值不是人口密度或区域人口总量，尚无年份切换、像元查询和全时期覆盖。

## 未发布工程进展（2027-01-01，GHSL XYZ 栅格瓦片原型）
- 新增 `scripts/build_ghsl_xyz_tiles.py`：从官方 2020 年 1 km GHS-POP GeoTIFF 生成 EPSG:3857 XYZ PNG 预览瓦片，默认缩放级别 0—4，并输出构建元数据报告。
- 新增不依赖 Rasterio/NumPy/Pillow 的离线单元测试，覆盖 XYZ 边界、瓦片范围校验、透明 NoData/零值、颜色映射和瓦片数量。
- GHSL 独立 Actions 工作流扩展为下载/验证样本后生成瓦片 ZIP Artifact；Android CI 同步运行新脚本语法和离线测试。
- GHSL Actions run `53153723262` 成功：341 个理论瓦片中生成 178 张有效 PNG（zoom 0:1、1:4、2:12、3:37、4:124），163 张无有效正人口像元的透明瓦片被跳过；瓦片 ZIP 为 5,379,161 bytes，Artifact ID `18407650884`。
- Android 主 CI run `53153723257` 的离线测试、Debug APK 编译和上传均成功。
- 瓦片使用平均重采样，仅用于低缩放级别视觉预览；不是聚合人口总量或人口密度。尚未托管瓦片服务，也未接入 Android。

## 未发布工程进展（2027-01-01，HydroRIVERS 全要素检查）
- 新增 `scripts/validate_hydrosheds_features.py`，使用 Fiona + Shapely 对官方欧洲区域 HydroRIVERS 数据执行要素级审计；新增不依赖本机 GIS 库的 mock 回归测试。
- GitHub Actions 全量遍历 938,544 条记录：`HYRIV_ID` 唯一且无空值；938,544 条几何均为有效 LineString；空几何、无效几何和非线几何均为 0。
- 914,359 条非零 `NEXT_DOWN` 下游引用全部在欧洲区域数据中解析成功；`HYRIV_ID`、`NEXT_DOWN`、`HYBAS_L12` 字段齐全。
- 这不是完整水文拓扑、河网物理正确性或全球覆盖证明；PMTiles/MVT 构建和 Android 地图集成尚未完成。

## 未发布工程进展（2027-01-01，HydroRIVERS 欧洲样本真实验证）
- GitHub Actions 成功从 HydroSHEDS 官方链接下载欧洲区域 HydroRIVERS Shapefile ZIP，文件大小 67,648,957 bytes。
- SHA-256：`500da7d36ceee0aa4c82dd625f5c53d80ba2f7ac14ad022cd3a6601bf55068e5`。
- 结构检查通过：938,544 条河段记录，PolyLine 几何，`HYRIV_ID` 核心字段存在；`NEXT_DOWN`、`HYBAS_L12` 等关联字段存在；SHP/SHX/DBF/PRJ 齐全，WGS84 投影标记通过。
- 此结果不代表几何拓扑、ID 唯一性、上下游连通、流域关联、全球覆盖或 Android 地图集成已通过。

## 未发布工程进展（2027-01-01，HydroRIVERS 真实样本下载流水线）
- 新增 `.github/workflows/hydrosheds-sample.yml`：从 HydroSHEDS 官方下载入口获取欧洲区域 HydroRIVERS Shapefile ZIP。
- 工作流运行检查器和离线回归测试，记录下载 URL、文件大小、SHA-256、SHP 几何类型、DBF 核心 ID 字段、配套文件和 WGS84 PRJ 标记，上传结构验证报告。
- 工作流尚未完成真实下载验证前，不将 HydroRIVERS 标记为已下载或已接入 Android；结构检查也不代替几何拓扑抽样。

## 未发布工程进展（2027-01-01，GHSL 样本实测完成）
- GHSL 清单审计确认 48 个全球 GeoTIFF 对象、四种配置均有 12 个时期；对象总量约 196.17 GB。3 arc-second 配置约 128.93 GB，1 km 配置约 3.31 GB。
- GitHub Actions 已从官方 S3 下载 2020 年 EPSG:54009 1 km 样本（283,202,782 bytes），SHA-256：`e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216`。
- Rasterio 检查通过：GTiff、ESRI:54009、36082×18000、单波段 Float64、1000 m 像元、NoData=-200；512×512 最近邻抽样有 62,240 个有效像元，范围 0—14,823.84375。
- 以上只验证一个时期/分辨率的单个文件和抽样窗口；全像元质量、其他 47 个对象、人口统计汇总及 Android 地图图层仍待完成。

## 未发布工程进展（2027-01-01，GHSL GeoTIFF 样本验证自动化）
- 新增 `scripts/validate_ghsl_geotiff.py`：从官方公共 S3 下载 1 km / 2020 GHS-POP 样本，计算 SHA-256，并使用 Rasterio 验证 CRS、栅格尺寸、像元大小、范围、NoData 和抽样有效值。
- GHSL Actions 工作流现在在清单审计通过后执行样本下载与验证，合并上传清单和样本 JSON 报告；样本不打入 APK。
- 单个样本的抽样统计不代表完整栅格统计，也不证明其他时期/分辨率的内容质量；待审阅真实 Artifact 后再决定地图瓦片实现。

## 未发布工程进展（2027-01-01，GHSL 清单实测与解析修正）
- GitHub Actions 已成功匿名抓取 JRC 官方 GHSL 公共 S3 清单，读取 1 页完整对象目录并生成 Artifact。
- 审计发现共 48 个 GHS-POP GeoTIFF 对象：EPSG:54009 的 100 m 与 1000 m，EPSG:4326 的 3 arc-second 与 30 arc-second；四种配置均覆盖 1975—2030 的 12 个时期。
- 首次报告将 24 个 EPSG:4326 对象列为无法识别，原因是官方文件名使用 `3ss` / `30ss` 后缀。已修正解析器并增加 3 arc-second 回归测试，分辨率现在同时记录数值和单位（metre / arc-second）。
- 目录清单不是栅格内容验证；GeoTIFF 下载、CRS/像元/NoData/有效值和 SHA-256 验证仍待执行。

## 未发布工程进展（2027-01-01，GHSL 清单自动化）
- 新增独立工作流 `.github/workflows/ghsl-inventory.yml`：支持手动启动、每月定期执行，并在 GHSL 清单脚本或工作流变更时自动运行。
- 工作流在 GitHub 托管运行器上匿名读取 JRC GHSL 公共 S3 对象清单，生成 `ghsl-inventory.json` 并上传为 30 天 Artifact；Android APK 构建不依赖此任务，数据服务暂时不可用也不会阻塞 Android 主构建。
- 工作流先运行 GHSL 检查器离线测试，再抓取真实对象目录；未成功运行前不把对象目录标记为已获取。对象清单成功也不代表 GeoTIFF 像元、空间覆盖或 Android 图层已验证。

## 未发布工程进展（2027-01-01，GHSL 数据工程）
- 核验 JRC GHS-POP R2023A 官方数据页与 AWS Open Data Registry：1975—2020 年每五年估算，2025/2030 为短期预测；值为每格人口数。
- 确认官方公共 S3 前缀 `s3://jrc-ghsl/ghs-pop/`（eu-central-1）可匿名列目录，AWS Open Data Registry 标注 CC BY 4.0，须保留 JRC 署名与引用。
- 新增 `scripts/inspect_ghsl_s3_inventory.py`，支持 S3 ListObjectsV2 分页、文件名时期/CRS/分辨率/版本识别、时期缺口报告；明确不将 ETag 当作 MD5/SHA-256。
- 新增 5 项离线测试，覆盖文件名解析、XML 命名空间、时期统计和分页标记。
- 新增 `docs/GHSL_VALIDATION.md`，说明真实栅格验证门槛与 Android 接入策略。
- 尚未抓取完整目录、下载 GeoTIFF 样本或集成 Android 图层；不发布新版本。

## 未发布工程进展（2027-01-01，CI 与项目计划）
- 检查最近两次 HydroSHEDS 工程提交的 GitHub Actions：run 53113178341（commit 149eed66）与 run 53113237505（commit 0d5d0eee）均完成成功；Android Debug APK 编译和 Artifact 上传步骤均成功。
- 两个构建产物均已生成，Artifact 名称为 TimeAtlas-debug-apk，保留期至 2027-01-31；它们是 Debug 构建产物，不代表新版本发布。
- 新增 docs/PROJECT_PLAN.md，汇总全球水文、人口、行政区、民族语言、历史时空、地形、地图性能、国际化和质量保障的长期计划与阶段验收标准。
- 官方 HydroSHEDS FAQ 现说明 HydroSHEDS v2 已于 2026 年 7 月开始发布首批核心数据，但目前公开范围仅覆盖美洲；它不能替代覆盖全球的 v1 二级矢量产品。本项目后续将按区域覆盖和产品类型分别评估，不混淆版本。
- 官方 HydroRIVERS 区域下载在当前执行环境中未能成功获取，因此没有真实数据包校验结果，也没有宣称水文图层已集成。


## 未发布全球河网工程进展（2027-01-02）
- HydroRIVERS 九区域真实下载/审计全部完成：9/9 区域通过，共 8,477,883 条记录，HYRIV_ID 全部唯一，0 个无效几何、0 个非线几何。
- 8,321,721 条非零 NEXT_DOWN 引用全部在各自区域文件内解析成功；区域汇总器与回归测试通过。
- Android 端尚未接入全球河网图层；目前仅保留欧洲局部 MVT 原型，全球瓦片、跨区空间查询和设备性能验收仍待完成。


## 全球数据目录与覆盖矩阵（2027-01-02）
- 新增 `docs/GLOBAL_DATA_COVERAGE.md`，统一区分数据源宣称覆盖、TimeAtlas 实际下载/验证范围与 Android 集成状态；覆盖行政区、河流/湖泊/流域、人口、DEM、语言、族群和历史疆域。
- 更新 `docs/data-catalog.json`：记录 GHSL 四期全像元扫描、HydroRIVERS 欧洲样本和 HydroBASINS 九区域真实审计结果，补充可机器读取的验证信息。


## 未发布行政区全球抽样结果（2027-01-02）
- 完成全球分区 ADM3–ADM5 深度抽样（每层每区域最多 1 个国家，共 13 个样本）。
- 7 个样本的全部有效子级均与父级有正面积重叠；3 个样本有少量子级未匹配：韩国 ADM3 8/3,504、乌克兰 ADM3 16/10,375、瓦努阿图 ADM3 2/929。
- 3 个样本的父级图层返回 HTTP 404（捷克 ADM4、斐济 ADM4、法国 ADM5），标记为不可用而非验证失败或通过。
- Puerto Rico 已归入北美洲，French Guiana 归入南美洲，Réunion/Mayotte 归入非洲，太平洋岛屿属地映射继续完善。最新报告：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168123523。


## 未发布全球水文数据工程进展（2027-01-02，首轮真实结果）
- HydroBASINS v1c Standard 九区域真实 ZIP 均成功下载并执行 1—12 级全要素审计：af L12 230,028、ar 46,882、as 160,508、au 83,929、eu 137,658、gr 16,990、na 122,251、sa 136,157、si 99,680，L12 合计 1,034,083 条；所有嵌套层级记录合计 3,786,228 条（不同 Pfafstetter 层级相互嵌套，不能作为独立流域数相加）。
- 九区域 L12 均存在少量 Shapely 几何无效源要素，合计 6,932 / 1,034,083（约 0.67%）；全部嵌套层级共报告 33,477 次无效几何记录，跨层级有重复表达。未自动修复源几何。
- AU 区域初检最大经度约 180.000643°，接近日期变更线；增加 0.001° 边界浮点容差后，第二轮九区域审计 9/9 通过结构/ID/Pfafstetter 检查，源坐标未截断或改写。所有区域几何有效性仍未达到零异常标准。
- 首轮报告：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53167704004；第二轮容差复核成功：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168195201；全球汇总矩阵及汇总器测试成功：https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168301561。此结果证明九区域档案均可获取，不代表 HydroBASINS 覆盖南极洲，也不代表全局水文网络拓扑或地图集成验收完成。


## 未发布全球水文数据工程进展（2027-01-02）
- 新增 HydroBASINS 九区域全球覆盖验证工作流，按官方技术文档定义的 af/ar/as/au/eu/gr/na/sa/si 区域分别尝试获取 v1c Standard 1—12 级档案。
- HydroBASINS 审计脚本新增区域代码标识；可下载区域执行原有全要素几何有效性、HYBAS_ID、PFAF_ID、父级编码和区域内拓扑引用检查。
- 区域下载失败以 source_file_unavailable 记录，不作为该区域没有流域数据的证据；区域内下游引用未匹配也不直接等同于全球网络断裂。
- 首次九区域 Actions 运行尚待完成，当前没有声称全球 HydroBASINS 已全部下载或通过验证。


## 未发布全球数据工程进展（2027-01-02）
- 行政区深度审计新增 ISO-3 全球分区抽样，覆盖非洲、亚洲、欧洲、北美洲、南美洲和大洋洲，并保留未归类特殊地区单独统计。
- 每个 ADM3/ADM4/ADM5 层级在每个区域选择行政单元数较大的代表国家，按国家去重，避免审计默认只检查 API 返回顺序靠前的欧洲国家。
- GitHub Actions 默认深度抽样调整为每层每区域最多 1 个国家；完整元数据覆盖率依旧扫描 geoBoundaries ALL 接口，不受抽样限制。
- 新增全球区域识别与分层抽样离线回归测试。该机制扩大验证地域多样性，不代表所有国家或全部边界已通过几何质量验收。


## 未发布数据工程进展（2027-01-01）
- 核验 HydroRIVERS、HydroLAKES、HydroBASINS 与 HydroATLAS 官方产品：补充河段筛选阈值、湖泊面积阈值、流域 Pfafstetter 层级、南极洲覆盖缺口和各产品许可差异。
- 根据 HydroSHEDS 官方 FAQ 修正数据语义：基础 HydroRIVERS/HydroLAKES/HydroBASINS 不保证逐要素名称，地图必须以源 ID 为主，外部名称需要独立来源匹配。
- 新增 scripts/inspect_hydrosheds_archive.py，可不解压地检查官方 Shapefile ZIP 的 SHP/DBF/SHX/PRJ 配套、几何类型、核心 ID 字段、记录数和 WGS84 标记；新增合成档案回归测试。尚未下载或验证真实数据包，也未接入 Android 地图。


## 未发布开发记录（2027-01-01）
- 修正 CShapes 2.0 时间轴地图的真实字段映射：按官方代码本使用 `statename` 显示国家/属地名称、`fid` 识别要素，避免误用通用 `name` 字段导致地图名称为空。
- 数据来源文档补充 CShapes OGC API 的示范服务属性、有效期和服务可用性限制；未改变数据集覆盖范围，也未增加古代疆域数据。

## 0.9.2 — 开发迭代（2027-01-01）
- 历史时间轴增加公元前/公元年份输入、范围校验和史前/古代/中世纪/近代/现代快捷跳转。
- 将内部时间下限修正为 -9999（对应公元前 10000 年），避免滑块错误覆盖公元前 10001 年。
- 八种界面语言补齐年份输入、时代快捷入口和时间轴状态说明。
- HYDE 3.3 数据目录补充 ASCII 栅格结构与真实时间步长；新增并修正 ZIP 头信息检查器 `scripts/inspect_hyde_archive.py`，按官方 `yearBC_pop.zip` / `yearAD_pop.zip` 包名解析无纪元后缀的栅格年份，并增加回归测试。工具仅检查栅格元数据，不抽取全量栅格、不代表地图已接入。
- HYDE 官方模型 README 声明 CC BY 3.0，OWID 快照标 CC BY 4.0，第三方索引另报 CC BY-NC-SA 4.0；DOI 页面自动访问受限，许可暂列未解决，正式再分发前必须人工核验 DOI 页面及下载包许可文件。


## 0.9.1 — 开发迭代（2027-01-01）
- 修正应用内版本页/设置页显示，统一为 0.9.1（versionCode 14）。
- 历史时间轴交互范围扩展至 10000 BCE—2023 CE，按公元前/公元显示并避免出现公元 0 年。
- 只有 1886—2019 年允许调用 CShapes 2.0；其他年份明确显示暂无对应边界数据，不会将现代国界伪装成古代疆域。
- 八种语言同步更新历史时间范围说明。
- HYDE 3.3 人口栅格和古代政权疆域仍未接入；本次时间轴范围扩展不代表这些数据已上线。


## 0.9.0 — 首个公开预览版（2027-01-01）

### 发布内容
- 将应用版本号更新为 0.9.0（versionCode 13），作为 TimeAtlas 首个公开预览版。
- 汇总当前已实现能力：全球地图、行政区划浏览与条件下钻、WorldPop 点位人口查询、气候常年值、高程点位查询及八种界面语言。
- 首发 APK 由 GitHub Actions 自动构建，使用 Android Debug 签名，供公开体验与反馈；不宣称具备正式签名升级通道。
- 历史人口栅格（HYDE 3.3）、古代政权疆域及史前考古文化区仍未接入应用，继续列为后续开发任务。


## 历史时空范围扩展（2027-01-01，文档/数据规划更新）
- 明确 TimeAtlas 历史时间轴目标为“史前至今”，不再以公元 1800 年或 CShapes 的 1886 年作为全局起点。
- 新增 `docs/HISTORICAL_ATLAS_PLAN.md`，规定 BCE/CE 时间轴、无公元零年显示、史前考古文化与政治疆域分层、历史边界证据字段及验收样本。
- 将 HYDE 3.3（10000 BCE—2023 CE，约 5 arc-minute）登记为首期长时段历史人口优先候选；数据属于模型重建，尚未接入 Android。
- 明确 HYDE、GHSL 与 WorldPop 不得无说明拼接；CShapes 仍只表示 1886—2019 年近现代国家/属地边界。
- 同步更新 README、路线图、数据实施规范、数据来源与机器可读数据目录；本次是文档和数据规划提交，不改变 Android 应用版本号，也不宣称新增地图功能已上线。

## 0.8.3（开发中）
- 新增 Copernicus DEM GLO-90 单点高程查询：在地图选中地点后，可通过 Open-Meteo Elevation API 查询地表高程（米）。
- 显示数据分辨率、DSM 语义及 Copernicus/Open-Meteo 来源说明。
- 八种语言新增高程查询界面文案。
- 限制：目前仅点位查询；全球 DEM 栅格瓦片、坡度/坡向和 GLO-30 高分辨率数据仍未完成。


## 数据工程进展（2027-01-01，开发记录）
- 统一明确人口、独立水文、民族/语言、古代历史疆域与 DEM 的数据语义、许可和验收门槛。
- 更正 CShapes 状态：近现代国家疆域已在 0.8.2 时间轴接入；古代政权疆域仍未实现。
- 新增 docs/DATA_IMPLEMENTATION.md，规定全球栅格/矢量数据的分层、瓦片化、属性查询、缺失值和设备验收标准。
- 修正 README 过时的 0.8.0 版本概览，并细化未完成数据专题。


## 0.8.2 - 2026-12-31

### 修复与新增
- 修复设置页语言列表无法上下滚动的问题。
- 新增 TimeAtlas 专用矢量启动器图标，并在 Manifest 中配置 icon / roundIcon。
- 地图页新增国家/行政区快捷入口，可直接打开全球国家目录与 geoBoundaries 行政区探索。
- 行政区地图支持独立标签字段，便于展示历史疆域等非 geoBoundaries 数据。
- 时间轴接入 CShapes 2.0，支持 1886—2019 年有效国家边界按年查询、地图显示和点击查看国家名称。
- 扩展地点搜索返回数量和地址类型识别，改善城市、城镇与行政区搜索分类。
- WorldPop 国家人口摘要字段解析增加兼容性，避免将缺失字段默认为零。

### 限制
- CShapes 仅覆盖 1886—2019 年独立国家和属地疆域，许可为 CC BY-NC-SA 4.0，仅限非商业使用并须署名、相同方式共享。
- 国家下级行政区覆盖因国家而异；城市通过地点搜索定位，不应将城市搜索结果误认为统一全球行政区数据。
- 全球人口热力瓦片、GHSL 历史人口栅格和独立 HydroSHEDS 矢量专题尚未完成。


## 0.8.1 - 2026-12-31

### 新增
- 地图定位地点后可选择 2015—2030 年，查询 WorldPop Global2 R2025A 的约 100 米人口栅格单元估算。
- 结果显示实际数据年份、栅格单元面积及 API 返回的国家/行政单元信息，并明确说明它是栅格模型估算，不是建筑或个人级人口。
- 新增人口点位查询的八语言界面资源，并将应用版本升级至 0.8.1。

### 数据状态说明
- 本次完成的是 WorldPop 点位查询，不是全球人口栅格热力瓦片。
- GHSL 历史人口、HydroSHEDS 独立水文矢量、语言区域、CShapes 历史疆域和 Copernicus DEM 已补充来源/许可核验说明，应用级地图切片与查询仍需后续实现。

## 0.8.0 - 2026-12-31

### 新增
- 新增马来语（Bahasa Melayu，`ms`）界面翻译，设置页可即时切换。
- 将马来语加入 Android 系统应用语言配置、地图地名语言优先级及 GitHub Actions 资源完整性检查。
- 补充面向全球用户的项目简介，明确产品定位、当前能力、数据原则和开发状态。

### 说明
- 马来语地图标签仅在底图数据提供 `name:ms` / `name_ms` 等字段时显示马来语名称；缺少本地化名称时回退数据源名称。
- 马来语翻译已覆盖当前 103 个界面字符串资源，仍需母语使用者审校和设备布局检查。

# 更新日志

## 0.7.1 - 2026-12-31

### 修正
- 将 NASA POWER 气候常年值的降水参数调整为 Climatology 服务支持的 IMERG_PRECTOT，避免使用主要用于其他时间尺度的 PRECTOTCORR。

# 更新日志

## 0.7.0 - 2026-12-31

### 新增
- 新增 Esri Hydro Reference Overlay 全球水文参考图层，可在图层页开关。
- 新增 Glottolog 5.4 语言参考点图层，按需下载，缓存 30 天；仅显示有坐标的语言条目，不绘制未经来源支持的语言领土面。
- 更新七种语言的图层说明与归属信息。

### 说明
- 水文参考图层为全球小比例尺综合参考，非 HydroRIVERS 原始矢量数据库；高比例尺部分存在区域覆盖限制。
- Glottolog 点位是语言位置参考，不代表完整分布边界、使用人口或官方语言地位。

# 更新日志

## 0.6.0 - 2026-12-31

### 新增
- 地图地点定位后可查询 NASA POWER 气候常年值：平均气温、相对湿度、风速与降水。
- 查询使用所选地点的经纬度；失败时显示不可用，不伪造或填充数值。
- 更新七种界面语言的气候查询文案。

### 说明
- NASA POWER Climatology API 返回气候统计值，不是实时天气。
- 全球人口栅格、独立水文专题、历史疆域及民族专题仍未完成地图级集成。

# 更新日志

本文件记录每个公开版本的主要变化。开发中的内容会明确标记，不代表已正式发布。

## 0.5.0 — 开发中

### 全球地图与语言
- 将演示底图替换为 OpenFreeMap Liberty 全球矢量底图，使用 OpenMapTiles / OpenStreetMap 地理要素。
- 地图标签按当前应用语言优先读取本地化字段（例如 `name:zh`、`name:de`），并兼容 `name_zh`、`name_de`；缺少译名时回退数据源名称、英文名称或道路编号，不自行翻译专有地名。
- 行政区地图标签也优先读取数据中实际存在的本地化字段；没有翻译字段时保留 geoBoundaries 原名。
- 新增 Esri World Hillshade 全球地形阴影栅格图层，可在图层页开关。
- 图层页新增真正可操作的水系显示开关，可控制底图河流、湖泊和水体要素。

### 人口数据
- 国家详情接入 WorldPop API v3 的 2025 年人口估算，显示总人口、人口密度、实际数据年份和数据来源。
- 人口统计按国家 ISO-3 代码请求并缓存 24 小时；接口异常时显示不可用状态，不伪造为 0。
- 本次接入的是国家级统计摘要，不代表已接入全球人口栅格热力图。

### 界面
- 图层页改为开关控件与状态说明，区分已接入数据和仍在核验的数据专题。
- 地图控制按钮缩小，地图容器增加圆角，减少遮挡并统一视觉层级。
- 七种语言同步更新图层状态、数据来源和人口统计文案。

## 0.4.0 — 开发中

### 新增
- 新增全球行政区划浏览器，不再局限于中国。
- 接入 geoBoundaries Open 全球 ADM0 元数据目录，可按国家名称或 ISO-3 代码检索。
- 选择国家后按需获取 ADM1 边界元数据和简化 GeoJSON；数据支持时可继续查看 ADM2。
- 展示行政层级、数据代表年份、原始来源与许可信息。
- 新增全球行政区划浏览器的七种语言界面资源。

### 构建与质量修复
- 修复英文、法文 Android 字符串资源中的未转义撇号，避免资源合并阶段失败。
- 扩展多语言检查脚本，提前检查 Android 字符串资源的撇号转义规则。

### 地图交互进展
- 接入 geoBoundaries CGAZ 全球 ADM0 复合边界图层，支持全球国家轮廓总览和地图点击国家进入对应 gbOpen 国家行政区数据。
- 国家目录名称根据当前应用语言本地化显示，ISO-3 无法映射的特殊代码回退数据源名称。
- 全球复合边界和国家逐国边界分开使用，并在地图旁说明 CGAZ 争议区域定义差异。
- 新增 MapLibre 行政区地图组件，支持将选定国家的 ADM1/ADM2 GeoJSON 绘制为填充边界与轮廓线。
- 点击地图多边形或列表条目可选中行政区，使用独立高亮图层突出边界，并显示要素 ID 与父级 ID。
- 通过选中详情卡片进入下一级；更深层级必须在全部要素中具备完整、非空的父级 ID 关联字段，否则安全停止下钻。
- 新增行政区名称标签，读取 GeoJSON 的 `shapeName` 属性；缩放级别 3 以下隐藏标签，并启用碰撞检测减少密集区域的文字重叠。
- 增加层级路径返回；无下级数据时保留当前地图和列表。
- 刷新按钮按当前国家、层级和父级关系重新获取数据。
- 行政区目录与元数据默认缓存 24 小时，GeoJSON 几何缓存 7 天；网络失败时可使用已有缓存，HTTP 404 不使用旧缓存覆盖真实的无数据状态。
- 全球总览与国家选择已接通；国家级 ADM1/ADM2 地图自动缩放至边界范围，ADM2 图层按所选 ADM1 过滤。

### 行政层级加载可靠性
- 加载期间拦截重复的地图国家进入与下钻操作，避免连续点击触发并发请求并相互覆盖页面状态。
- 收紧国家入口的 ADM1→ADM2 回退条件：仅在 ADM1 明确不存在（HTTP 404）或无可用元数据时回退；网络、服务器及解析错误直接显示，不再被误判为层级缺失。

### 父级关系安全检查
- 加强 ADM3–ADM5 下钻条件：父级 ID 字段必须覆盖该层级全部 GeoJSON 要素且值非空；不完整时明确报错，不再只凭任意一个要素含字段就继续过滤。

### 覆盖率审计工具
- 新增离线自动化回归测试，覆盖 API 响应结构、父级 ID 完全匹配、父级字段缺失、父级 ID 无法匹配，以及接口失败时覆盖率不得误报为 0% 等关键场景；Android 构建 CI 在编译前执行这些测试。
- 深度审计现在严格验证父子 GeoJSON 均为合法 FeatureCollection，拒绝缺失 features 数组或包含非对象要素的异常响应，避免把损坏数据误分类为正常的父级字段缺失。
- 加强审计失败处理：ADM0 分母或 ADM3–ADM5 接口不可用时，不再将未知结果伪装成 0% 覆盖或全部缺失；报告标注不完整状态与接口错误，工作流即使审计失败也保留报告 Artifact。
- 新增 `scripts/audit_admin_coverage.py`，按 geoBoundaries 当前 API 汇总 ADM3–ADM5 国家/地区覆盖、行政单元数、代表年份、许可与 GeoJSON 下载入口。
- 新增每周自动运行的 GitHub Actions 元数据审计工作流；也可手动选择下载简化 GeoJSON 深度核查 `ADM{n-1}_ID` 与父级 `shapeID` 的关联情况。
- 审计结果以 JSON 和 Markdown Artifact 输出；未实际运行审计时，不将覆盖率和父级关联质量标记为已完成。

### 技术与数据说明
- GeoJSON 文档在每次地图数据变更时仅解析一次；后台解析阶段预建要素 ID 索引，点击高亮从全量遍历改为 ID 直接查找，并将相机缩放效果与数据解析解耦，减少重复计算。
- 行政区列表选择地图要素时复用 shapeID 索引，避免在大列表中重复线性搜索。
- 当前范围刷新入口增加加载状态保护，避免刷新与其他行政区请求并发执行。
- 优化行政区地图 GeoJSON 渲染：边界坐标遍历与选中要素筛选移至 Default 调度器；基础边界更新、相机范围计算与选中高亮拆分为独立效果，点击行政区不再重复重置整份 GeoJSON 或重新计算边界范围。
- 优化行政区 GeoJSON 过滤后的结果组装，复用已解析对象，避免再次序列化并完整解析大型 GeoJSON，降低深层行政区加载时的额外内存与 CPU 开销。
- 当前已实现全球 ADM0 总览地图、国家地图入口、ADM1–ADM5 条件下钻、父级过滤、层级路径返回和当前范围刷新；更深层级的实际覆盖由国家数据字段决定。
- ADM3–ADM5 的实际国家覆盖取决于各边界文件的父级关联字段；完整国家详情和跨来源边界对照仍未实现。
- 各国 ADM 层级与实际行政制度并非一一对应；缺失层级不推测、不补造。
- 每个边界图层的许可与来源以 geoBoundaries 返回的原始元数据为准。

## 0.3.0 — 2026-12-31

### 新增
- 新增简体中文、英语、德语、法语、西班牙语、日语、韩语七种界面语言。
- 新增设置页语言选择；使用 AndroidX AppCompat 应用语言 API 保存用户选择，并声明 Android 13+ 系统应用语言配置。
- 地点搜索按当前所选语言请求地名，并将常见地点类别本地化显示。

### 改进
- 将界面文本迁移至 Android 字符串资源，便于持续校对和扩展翻译。
- 增加统一地理术语表与多语言校对规范。
- 增加七种语言资源键及格式化占位符的 CI 检查。

### 已知限制
- 地图样式自身的底图标签语言由地图样式/瓦片服务决定，不保证完全随界面语言切换。
- 专题图层、历史疆域与离线地图仍未接入。

## 0.2.0 — 2026-12-31

- 加入 OpenStreetMap Nominatim 地点搜索与地图定位。
- 完善 MapView 生命周期管理。
- 明确区分当前可用功能与规划中功能。

## 0.1.0 — 初始版本

- 建立 Kotlin + Jetpack Compose Android 项目。
- 接入 MapLibre 在线地图。
- 建立中文地图、图层、时间轴、百科页面框架。
- 配置 GitHub Actions 自动构建 Debug APK。


## 0.9.2 开发迭代补充（2027-01-01）

### 验证
- 修复 XYZ MVT 瓦片边界浮点精度回归：使用相对瓦片跨度的 epsilon，避免世界坐标尺度下 `nextafter` 无法改变减法结果的问题。
- HydroRIVERS 欧洲中部真实数据 MVT 构建通过：z3—z5 共 20 张 PBF；范围内读取 179,133 条河段，生成 538,978 个跨瓦片/级别要素实例；20 张瓦片全部成功解码。
- Android Debug APK 最新 CI 构建成功，Artifact 已上传；本次无应用版本号变更。

### 限制
- HydroRIVERS 仅完成区域瓦片生成与解码验证，尚未托管、接入 Android 或完成点击属性查询。
- HydroRIVERS 许可页面允许商业使用，但再分发约束引用了单独 License Agreement；在获得并核对完整条款前不公开镜像衍生瓦片。


### HydroBASINS 欧洲样本验证（2027-01-01）
- 新增官方 Europe Standard levels 1–12 下载与结构检查工作流。
- 真实 ZIP 检查确认 12 个多边形层、核心 HYBAS_ID 与拓扑字段、WGS84 投影及配套文件完整；最高细分层 L12 为 137,658 条记录。
- 当前只通过结构检查；全要素几何、ID 唯一性和上下游/层级拓扑仍待验证。


### HydroBASINS 全要素审计补充（2027-01-01）
- 完成欧洲 1—12 级 502,820 条嵌套记录的 HYBAS_ID / PFAF_ID 唯一性、编码、父级 Pfafstetter 关系及 NEXT_DOWN / NEXT_SINK / MAIN_BAS 引用检查。
- 区域内非零拓扑引用均解析成功；发现 5,482 个无效源多边形（约 1.09%，主要为 Ring Self-intersection）和 1 条 L12 SUB_AREA 非正值。
- 审计报告将结构有效性与源几何质量分开记录；未静默修复原始几何。


### HydroRIVERS MVT 属性扩展（2027-01-01）
- MVT 属性白名单从 7 项扩展到 HydroRIVERS v1.0 官方 14 项，补齐 MAIN_RIV、上下游距离、上游面积、内流标志、经典河流序、流量等级等字段。
- metadata.json 增加全部字段的语义和单位。
- 最新真实构建 run 53159320040 成功：20 张瓦片全部解码，实际编码 534,382 个要素实例；0 缺失 HYRIV_ID、0 非线几何；Artifact 约 21.85 MB。


### HydroRIVERS / HydroBASINS L12 全量 ID 联查（2027-01-01）
- 新增官方欧洲区域 HydroRIVERS.HYBAS_L12 → HydroBASINS L12.HYBAS_ID 全量连接审计。
- 938,544 条河段 ID 唯一，HYBAS_L12 缺失 0、未匹配 0；135,158 个流域关联至少一条河段，2,500 个流域无达到 HydroRIVERS 阈值的河段。
- 两个数据集均为 EPSG:4326；连接通过精确源 ID 完成，不使用空间猜测。


## 2027-01-02

- HydroLAKES v1：完成官方 820,295,132-byte 档案全量要素审计（1,427,688 条）。全部 Hylak_id 唯一，空几何/非 Polygon/关键面积与岸线属性异常均为 0；发现 770 个无效源多边形（约 0.054%），整体几何质量检查未通过。新增无效几何原因分布与最多 50 条样本 ID 诊断输出；不自动修复源数据，不把工作流成功误读为数据质量全通过。
- Android：main HEAD `65f856b` 的 Debug APK 编译和上传步骤通过，Artifact 约 33.0 MB；尚未完成真机安装、渲染和交互验收。

- HydroLAKES：完成 1,427,688 条要素全量审计，确认 770 个无效源多边形；新增 Shapely `make_valid` 非破坏性诊断预览，记录修复几何类型、部件组成及平面面积变化，不修改或覆盖原始数据。新增对应回归测试，等待 GitHub Actions 全量验证。


## 未发布 HydroLAKES 全量几何修复诊断（2027-01-02）

- 完成 HydroLAKES v1 全部 1,427,688 条记录的 ID、几何和关键数值属性审计。
- 识别 770 个无效源多边形；所有 770 个 Shapely make_valid 诊断输出均有效且仅含 Polygon 部件，非 Polygon 残留为 0。
- 最大相对平面面积变化为 1.8938177014006935e-14。该数值基于 EPSG:4326 平面面积（平方度），不能解释为测地线面积精度。
- 诊断未修改源数据；湖泊派生几何仍需测地线面积、可视抽样与拓扑复核后才能批准发布。
- GitHub Actions run 53232398161 成功，Artifact 18437933744 保存结构与要素级审计报告。


## 未发布 HydroLAKES—HydroBASINS 空间关联工具（2027-01-02）

- 新增基于 HydroLAKES Pour_long/Pour_lat 与 HydroBASINS v1c L12 多边形的点落区审计程序，不假设不同产品 ID 可以直接连接。
- 新增 Shapely STRtree 空间索引、批量点查询、边界多重命中与未命中报告。
- 无效 HydroBASINS 几何仅在内存中 make_valid 后用于查询，并保留修复计数；源数据不会被改写。
- 新增欧洲试验及可手动选择九区域全部运行的 GitHub Actions 工作流；单元测试与语法检查已通过。
- 欧洲区域真实关联审计仍在运行，匹配率和覆盖结果待报告生成后更新。

### Added
- Added a user-adjustable opacity control for GHSL 1975/2000/2010/2020 raster preview layers in the Android layer settings. The selected opacity is applied to the active MapLibre raster layer immediately; values are clamped to 15%–100% to keep the overlay visible and prevent invalid rendering values.

### Validation
- Android Gradle unit tests and Debug APK build for this change are running through GitHub Actions; successful compilation and device-side visual behavior are not claimed until CI and device checks complete.
