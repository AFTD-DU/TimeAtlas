## HydroLAKES MVT 工程试点（2027-01-02，已通过 CI）

Android 接入进展（2027-01-02）：已增加独立 MapLibre VectorSource/FillLayer 与图层开关，瓦片 URL 指向 `gh-pages/hydrolakes/europe/{z}/{x}/{y}.pbf`。HydroLAKES MVT 工作流 run `53292219103`（#8）已成功完成逐瓦片验证并发布到 gh-pages，保留既有 GHSL 文件；20 张瓦片已在 `gh-pages/hydrolakes/europe/` 树中核实，`metadata.json` 与 `validation.json` 已读取确认。Android CI run `53292984646`（#1020）已成功：八种语言/数据目录/脚本测试、Gradle Debug APK 编译和 Artifact 上传全部通过；Artifact 33,034,923 bytes，SHA-256 `7b739ea970864f9a4b18ec0a54b24099ee89b676292fc54334fa21479c529950`。当前仍为欧洲 bbox [-5,42,25,60]、zoom 3—5 的视觉预览，不支持湖泊点击详情、全球覆盖或分析用途。数据署名：HydroLAKES v1 / HydroSHEDS，CC BY 4.0。

欧洲区域试点 WGS84 bbox [-5,42,25,60]、zoom 3—5，采用 Web Mercator XYZ 切片、逐瓦片裁剪/简化和有限属性白名单。HydroLAKES 官方 v1 档案已真实下载并构建成功：区域内源要素 28,187 条，生成 20 个 MVT 文件、82,892 个要素瓦片实例；13 个无效源多边形跳过，空几何跳过 0。所有瓦片均成功解码，缺失 Hylak_id 0、异常几何类型 0、超出属性白名单 0。工作流：[run 53260337297](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53260337297)，Artifact `18450486946`（2,519,579 bytes，SHA-256 `854a4f881c683e1164a33b7449dc5fea215f331a4ede87f2fa0cb022cfa700b0`）。源数据只读，无效源多边形跳过，不将诊断性修复预览写入瓦片。该结果不代表全球覆盖、公共托管或 Android 集成。上一轮原始瓦片共 4,822,758 bytes，最大单瓦片 1,307,261 bytes；新版已通过 CI：20 张瓦片全部解码；缺失 Hylak_id 0、异常几何类型 0；最大单瓦片 1,307,261 bytes，低于 2,000,000-byte 上限。按 zoom 统计为 z3 2 张/1,408,168 bytes、z4 6 张/1,604,820 bytes、z5 12 张/1,809,770 bytes（run 53267851301）。

# TimeAtlas 全球数据覆盖矩阵

> 更新时间：2027-01-02。本文区分“数据源宣称覆盖范围”“TimeAtlas 已真实获取/验证范围”和“Android 已集成范围”。全球数据源不等于 TimeAtlas 已完成全球下载、质量验收或地图展示。

## 当前全球覆盖概览

| 专题 | 数据源 | 数据源覆盖 | TimeAtlas 已验证范围 | Android 状态 |
|---|---|---|---|---|
| 国家/行政区 | geoBoundaries CGAZ / gbOpen | CGAZ 全球 ADM0–ADM2；gbOpen ADM3–ADM5 按国家提供 | ADM3 60/233（25.8%）、ADM4 18/233（7.7%）、ADM5 3/233（1.3%）元数据记录；跨洲深度抽样 13 个国家 | 全球 ADM0 总览及按国家加载的 ADM1/ADM2–更深层级浏览已实现；各国覆盖不同 |
| 流域 | HydroBASINS v1c | 九区域，全球主要陆地区域；不覆盖南极洲 | 九区域档案均下载；L12 共 1,034,083 条；结构/ID/Pfafstetter 检查 9/9 通过；L12 几何无效 6,932 条（约 0.67%） | 尚未接入独立流域矢量图层 |
| 河流与流域（新版本候选） | HydroSHEDS v2 Americas | 北、中、南美洲首批发布；约 2,100 万河段，1 arc-second 栅格，HydroBASINS Beta | 官方发布范围与产品类型已核实；实际下载、文件校验、字段/拓扑审计及许可逐包核验未完成 | 未接入；不替代 v1 全球连续覆盖 |
| 河流 | HydroRIVERS v1 | 全球约 850 万河段 | 九区域真实档案全部下载并通过审计：8,477,883 条记录，ID 唯一、0 无效几何/非线几何；8,321,721 条非零下游引用全部区域内解析 | 未接入 Android 全球河网 |
| 湖泊/水库 | HydroLAKES v1 | 全球约 140 万个达到最小制图面积的水体 | 官方 820,295,132-byte Shapefile 已真实下载；1,427,688 条记录、ID 唯一、空/非 Polygon 几何 0、关键数值属性异常 0；770 个源多边形无效（约 0.054%）；770/770 非破坏性 make_valid 预览有效且为纯 Polygon，WGS84 测地线面积比较 770/770 可用；九区域 HydroBASINS L12 关联 9/9 通过，1,426,834 个区域掩膜内 pour point 全部唯一匹配；770 个候选邻接筛查正面积重叠 0；欧洲 MVT 试点生成 20 瓦片/82,892 要素实例并通过解码验证。源几何未替换，人工可视抽样待完成 | 已接入欧洲试点 MVT 预览图层（bbox [-5,42,25,60]，zoom 3—5）；全球覆盖与点击详情未完成 |
| 水文环境属性 | HydroATLAS v1 | 全球流域、河流、湖泊关联属性 | 产品与字段语义已核验；尚未下载并逐区验证 | 未接入 |
| 现代/历史人口 | GHSL GHS-POP R2023A | 全球；1975—2030 五年期，分辨率/配置不同 | 48 个对象清单；1 km 样本 1975、2000、2010、2020 四期全像元扫描通过 | 四期各 178 张 zoom 0—4 低缩放预览瓦片已发布；Android 年份选择器与独立图层已编译通过，真机渲染待验收；其余时期/分辨率未接入 |
| 现代人口 | WorldPop Global2 R2025A | 全球国家与栅格产品，2015—2030 | 国家级统计摘要和点位 API 查询 | 已集成国家摘要/点位查询；未集成全球人口热力瓦片 |
| 高程 | Copernicus DEM GLO-90 | 全球 DSM | 点位 API 查询可用 | 已集成点位高程；未集成全球 DEM 栅格瓦片、坡度/坡向 |
| 语言 | Glottolog 5.4 | 全球语言条目及位置参考 | 语言位置点图层 | 已集成参考点；不代表语言领土边界或人口 |
| 语言区域 | Glottography | 研究绘制的语言区域面 | 候选数据与许可已核验，尚未完整接入 | 未接入 |
| 近现代疆域 | CShapes 2.0 | 独立国家/属地，1886—2019 | OGC API 字段和时间范围已核验 | 已接入按年边界查询；不是古代政权疆域 |
| 长时段历史人口 | HYDE 3.3 | 10000 BCE—2023，全球模型重建 | 文件结构检查工具已完成；原始包与许可仍待核实 | 未接入 |
| 族群空间 | GeoEPR / EPR | 1946—2023 政治相关族群定居范围研究 | 研究数据候选已核验 | 未接入；不等于普查人口或民族边界 |

## HydroLAKES 修复候选邻接拓扑审计（自动筛查已完成，人工抽样待完成）

新增 `scripts/audit_hydrolakes_topology.py`，对全部无效源湖泊多边形执行内存中的 `make_valid` 预览，并用空间索引与 1,427,688 条源记录中的有效湖泊几何做邻接筛查。报告分别统计零面积接触、正面积重叠、候选之间重叠、拓扑计算异常及最大相对重叠比例；重叠比例使用 EPSG:4326 平面平方度，仅作筛查，不能解释为物理面积或直接认定错误。原始 Shapefile 不会被修改。Actions run 53253992498 已完成全量扫描：1,427,688 条要素、770 个无效源候选；与有效邻湖产生 40 组相交关系，涉及 31 个候选；正面积重叠 0、候选间正面积重叠 0、拓扑错误 0。审计未修改源数据。零面积接触可能是共享边界；该结果是自动筛查，不替代空间抽样和人工判读。

## HydroLAKES—HydroBASINS 九区域关联汇总工具

已新增 `scripts/summarize_hydrolakes_hydrobasins_join.py`：按九个 HydroBASINS 区域汇总湖泊 pour-point 与 L12 流域的空间关联报告，分别保留下载失败、审计失败、报告缺失和质量不通过状态。只有九区域全部报告有效且全部通过，`all_regions_passed` 才为 true；部分区域结果不会被误报为全球覆盖。工作流代码变更会触发九区域完整运行，手动运行可选择单区或 all。欧洲区域复测 Actions run 53253142777 已通过：117,604 个区域内 pour-point 唯一匹配，未匹配 0、歧义 0；Artifact 18447038092。九区域完整工作流 run 53254103754 已完成：9/9 区域报告存在且通过，1,426,834 个区域掩膜内 pour point 全部唯一匹配，未匹配 0、歧义 0，汇总器标记 `global_coverage_complete=true`。这验证区域内 pour-point 点落区，不等于湖泊面几何修复或 Android 图层集成。

全球汇总报告：[HydroBASINS 全球区域覆盖验证 Actions run](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168301561)，Artifact `TimeAtlas-HydroBASINS-global-summary`。汇总器自动核对 9/9 下载、9/9 结构检查、各区域 L12 记录数及几何异常。


## HydroRIVERS 全球覆盖状态

已完成 `.github/workflows/hydrorivers-global.yml` 九区域真实下载和审计：9/9 区域通过，合计 8,477,883 条河段，0 个无效几何、0 个非线几何；8,321,721 条非零 NEXT_DOWN 引用全部区域内解析。汇总报告：[Actions run 53168971083](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168971083)，Artifact `TimeAtlas-HydroRIVERS-global-summary`。官方技术文档说明 HydroRIVERS 同时提供全球文件和区域文件，区域代码包括上述九区。[HydroRIVERS Technical Documentation v1.0](https://data.hydrosheds.org/file/technical-documentation/HydroRIVERS_TechDoc_v10.pdf#page=4)。

## HydroRIVERS 九区域真实审计结果

| 区域代码 | 区域 | 河段数 |
|---|---|---:|
| af | 非洲 | 1,527,551 |
| ar | 北美洲北极 | 324,078 |
| as | 中亚与东南亚 | 1,428,959 |
| au | 澳大利亚与大洋洲 | 836,472 |
| eu | 欧洲与中东 | 938,544 |
| gr | 格陵兰 | 137,088 |
| na | 北美洲与加勒比 | 986,463 |
| sa | 南美洲 | 1,620,963 |
| si | 西伯利亚 | 677,765 |
| **合计** | **九个区域** | **8,477,883** |

9/9 区域通过要素级质量审计；HYRIV_ID 全部唯一，0 个无效几何、0 个非线几何。8,321,721 条非零 NEXT_DOWN 引用全部在各自区域文件内解析。报告：[HydroRIVERS 全球区域覆盖验证](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53168971083)，Artifact `TimeAtlas-HydroRIVERS-global-summary`。这仍不是 Android 全球图层接入或独立水文观测验收。

## HydroBASINS 九区域真实记录数

| 区域代码 | 区域 | L12 要素数 |
|---|---|---:|
| af | 非洲 | 230,028 |
| ar | 北美洲北极 | 46,882 |
| as | 中亚与东南亚 | 160,508 |
| au | 澳大利亚与大洋洲 | 83,929 |
| eu | 欧洲与中东 | 137,658 |
| gr | 格陵兰 | 16,990 |
| na | 北美洲与加勒比 | 122,251 |
| sa | 南美洲 | 136,157 |
| si | 西伯利亚 | 99,680 |
| **合计** | **九个区域** | **1,034,083** |

跨 1—12 级嵌套记录共 3,786,228 条，但同一流域在不同 Pfafstetter 级别重复表示，不能将其解释为独立流域数。九区域 L12 中有 6,932 条几何未通过 Shapely validity 检查（约 0.67%）。结构/ID/Pfafstetter 通过不等于几何全部有效。

## 行政区全球抽样说明

- geoBoundaries ADM3–ADM5 元数据覆盖以当前 ADM0 ISO-3 目录为分母：ADM3 60/233、ADM4 18/233、ADM5 3/233。
- 深度抽样按六大洲分区，每个层级每个区域最多选择一个国家，共 13 个样本：7 个样本所有有效子级均与父级有正面积重叠；3 个样本出现少量无重叠子级（韩国 ADM3 8 个、乌克兰 ADM3 16 个、瓦努阿图 ADM3 2 个）；3 个样本因父级图层 HTTP 404 暂不可核验。
- 这只是多区域质量抽样，不代表所有未抽样国家已经通过验证。空间重叠不是法定行政归属的证明。

## 后续全球化顺序

1. **先补数据覆盖**：HydroRIVERS 九区域审计已完成；HydroLAKES 全要素几何/属性审计、770 条无效几何的非破坏性修复诊断、自动邻接拓扑筛查和九区域 pour-point—HydroBASINS L12 关联均已完成。下一步是人工空间抽样、生成可复现的关联数据产品并评估分区瓦片方案；GHSL 下一步扩展剩余估算时期与分辨率抽样。
2. **再做跨区关系**：HydroRIVERS `HYBAS_L12` ↔ HydroBASINS `HYBAS_ID` 分区联查代码已实现，真实九区域结果待复核；继续检查 HydroBASINS NEXT_DOWN / NEXT_SINK / MAIN_BAS 跨区引用及河湖关联。
3. **再做地图交付**：按视野和缩放级别构建全球分区瓦片/COG，保留原始 ID、单位、时间和许可信息。
4. **最后验收 Android**：设备端渲染、点击属性、离线缓存、性能与内存；没有实机证据前不宣称地图专题已完整上线。

## 核心规则

- “全球数据源”不能写成“TimeAtlas 全球已集成”。
- 下载失败、未覆盖、NoData、真实零值、接口错误分别记录。
- 不同数据源年份、分辨率、单位、空间边界和模型语义不可无说明拼接。
- 数据许可不允许公开再分发时，不发布镜像或派生瓦片。
- 对不完整或有问题的源几何保留质量标记，不静默修复。


## GHSL 四时期预览补充（2027-01-02）

1975、2000、2010、2020 年 1 km / EPSG:54009 四个样本已完成全像元扫描；GHSL Actions run 53174996501 成功构建并发布四套 XYZ PNG 瓦片，每期 178 张（zoom 0—4），位于 gh-pages 分支。Android 代码已接入四个独立 MapLibre RasterSource/Layer 和年份选择器，修复后的 APK CI run 53230271499 成功。当前尚未完成公网 HTTP 端到端检查和真机渲染；这四期只是低缩放视觉预览，不是行政区人口统计、人口密度或分析级数据。
