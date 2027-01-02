# HydroSHEDS / HydroATLAS 数据接入验证

> 当前状态：HydroBASINS v1c 与 HydroRIVERS v1 九区域官方档案均已真实下载并完成首轮审计。HydroBASINS 九区域结构/ID 检查 9/9 通过，但 6,932 条 L12 源几何无效；HydroRIVERS 九区域要素质量 9/9 通过，共 8,477,883 条河段。Android 中尚未接入全球 HydroRIVERS、HydroLAKES、HydroBASINS 原始矢量；现有 Esri Hydro Reference Overlay 仍只是底图参考层，不能冒充这些数据产品。

## 已确认的真实产品

| 产品 | 几何与规模 | 可核验属性 / 关联 | 限制 |
|---|---|---|---|
| HydroRIVERS v1 | 河段线；全球约 850 万河段；汇水区至少 10 km² 或平均流量至少 0.1 m³/s | 河段长度、河流级序、上下游距离、估算长期平均流量；关联 HydroBASINS | 小溪和未达到阈值的河段不会完整出现；不是逐条河流名称库 |
| HydroLAKES v1 | 湖泊/水库岸线面；至少 10 ha；约 140 万个水体 | 面积、岸线长度、估算平均深度/水量/停留时间；与河段及子流域有 ID 关联 | 小于阈值的水体可能缺失；名称不能从该产品普遍可靠取得 |
| HydroBASINS v1 | 全球嵌套子流域面；Pfafstetter 1–12 级；最高细分层约 100 万个面 | HYBAS_ID、Pfafstetter 层级编码、面积、上下游拓扑 | 不覆盖南极洲；不同层级代表不同尺度，不应混作同一统计口径 |
| HydroATLAS v1 | 与上述河流、湖泊、子流域要素对应的扩展属性库 | BasinATLAS、RiverATLAS、LakeATLAS；每类约 56 个变量，覆盖水文、地形、气候、土地覆盖、土壤/地质和人类影响 | 数据量更大；属性是模型/汇编变量，需逐字段显示来源、年份和单位 |



## HydroBASINS 九区域首轮真实审计结果（2027-01-02）

GitHub Actions 首轮九区域运行：[HydroBASINS 全球区域覆盖验证](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53167704004)。九个官方区域档案均成功下载，L12 要素数如下：

| 区域代码 | 区域 | L12 要素数 | 结构/ID/Pfafstetter |
|---|---|---:|---|
| af | 非洲 | 230,028 | 通过 |
| ar | 北美洲北极 | 46,882 | 通过 |
| as | 中亚与东南亚 | 160,508 | 通过 |
| au | 澳大利亚与大洋洲 | 83,929 | 结构/ID/Pfafstetter 通过；几何仍有无效要素 |
| eu | 欧洲与中东 | 137,658 | 通过 |
| gr | 格陵兰 | 16,990 | 通过 |
| na | 北美洲与加勒比 | 122,251 | 通过 |
| sa | 南美洲 | 136,157 | 通过 |
| si | 西伯利亚 | 99,680 | 通过 |

L12 合计 **1,034,083** 条记录。跨 1—12 级合计 3,786,228 条，是嵌套层级记录，不是独立流域数量。九区域 L12 中有 6,932 条几何未通过 Shapely validity 检查（约 0.67%）；所有区域 `geometry_valid=false`，不应把结构检查通过写成几何全部有效。AU 另有经纬度范围异常，导致该区域任务未通过质量门槛。源数据未被自动修复。

第二轮 Actions run `53168195201` 已完成九区域结构/ID/Pfafstetter 检查，9/9 通过；随后 `53168301561` 完成全球汇总报告与汇总器测试。AU 初检最大经度约 180.000643°，加入 0.001° 浮点容差后未再触发越界；原始坐标未被修改。所有区域仍存在源几何无效要素，L12 合计 6,932 条（约 0.67%）。HydroRIVERS 九区域现已全部通过要素级审计：8,477,883 条河段、0 个无效/非线几何、8,321,721 条非零 NEXT_DOWN 引用全部区域内解析。下一步：联合 HydroBASINS 九区域数据检查 NEXT_DOWN / NEXT_SINK / MAIN_BAS 跨区引用，并完成 HydroRIVERS 与 HydroBASINS 的全球联查。HydroBASINS 产品本身不覆盖南极洲。

## 全球 HydroBASINS 区域覆盖验证（2027-01-02）

HydroBASINS 官方技术文档将 v1c 区域划分为九个区域：af（非洲）、ar（北美洲北极）、as（中亚与东南亚）、au（澳大利亚与大洋洲）、eu（欧洲与中东）、gr（格陵兰）、na（北美洲与加勒比）、sa（南美洲）、si（西伯利亚）。因此，单独完成 Europe 区域审计不能代表全球覆盖。[HydroBASINS Technical Documentation v1.c, section 3.1](https://data.hydrosheds.org/file/technical-documentation/HydroBASINS_TechDoc_v1c.pdf#page=6)

新增 `.github/workflows/hydrobasins-global.yml`：九区域分别下载官方 Standard 1—12 级 ZIP，并对可获取档案执行全要素几何、ID 与 Pfafstetter 层级审计；各区域独立上传报告。下载失败会单独记录，不能被解释为该区域不存在流域数据。首次九区域运行结果待 Actions 完成后补充。

## 重要的名称限制

HydroSHEDS 官方 FAQ 明确说明：HydroRIVERS、HydroLAKES、HydroBASINS 本身不能普遍提供每条水体/流域的名称。不能把 HYRIV_ID、Hylak_id 或 HYBAS_ID 当成地名，也不能凭地图位置猜测河流名称。

TimeAtlas 应采用双来源呈现：
- HydroSHEDS / HydroATLAS：负责真实几何、稳定 ID、拓扑与环境属性。
- OSM 或国家水文机构名称：只有在空间匹配和来源可追溯时，作为独立的名称字段显示，并注明其来源；匹配不确定时保留“未命名/名称未核实”。

## 许可与归属

- HydroRIVERS 与 HydroBASINS：遵循 HydroSHEDS 产品许可协议；不能简单把所有 HydroSHEDS 产品统一写成 CC BY。下载和再分发前应保存当次产品页、技术文档及许可协议快照。
- HydroLAKES：官方产品页声明 CC BY 4.0。
- HydroATLAS：官方产品页声明 CC BY 4.0。
- 每个发布数据包应保存下载 URL、抓取时间、版本、文件大小、SHA-256、产品区域、数据格式、许可文本和署名信息。

## 本仓库新增的离线检查器

scripts/inspect_hydrosheds_archive.py：
- 不解压大型几何数据，直接读取 ZIP 中的 Shapefile 头、DBF 字段和投影文件。
- 检查 SHP/SHX/DBF/PRJ 配套文件、几何类型、记录数、WGS84 投影标记及核心 ID 字段。
- 当前支持 Shapefile ZIP；File Geodatabase ZIP 尚未支持，不能将其误判为通过。
- 检查器只验证文件结构与字段，不验证空间拓扑正确性、全球覆盖完整性、下载来源真实性或许可。

示例：
```bash
python scripts/inspect_hydrosheds_archive.py hydrorivers /path/to/HydroRIVERS_v1_shp.zip
python scripts/inspect_hydrosheds_archive.py hydrolakes /path/to/HydroLAKES_polys_v10_shp.zip
python scripts/inspect_hydrosheds_archive.py hydrobasins /path/to/HydroBASINS_lev12_v1c_shp.zip
```

## 自动化真实样本验证

仓库工作流 `.github/workflows/hydrosheds-sample.yml` 已从官方 HydroSHEDS 下载欧洲区域 HydroRIVERS Shapefile ZIP，并运行本仓库检查器。真实样本结果：文件 67,648,957 bytes；SHA-256 `500da7d36ceee0aa4c82dd625f5c53d80ba2f7ac14ad022cd3a6601bf55068e5`；包含 938,544 条河段记录；几何类型 PolyLine（SHP type 3）；DBF 包含 `HYRIV_ID`、`NEXT_DOWN`、`MAIN_RIV`、`LENGTH_KM`、`DIST_DN_KM`、`DIST_UP_KM`、`CATCH_SKM`、`UPLAND_SKM`、`ENDORHEIC`、`DIS_AV_CMS`、`ORD_STRA`、`ORD_CLAS`、`ORD_FLOW`、`HYBAS_L12`；PRJ 检测为 WGS84，SHP/SHX/DBF/PRJ 配套齐全，检查器报告 valid=true。检查通过只说明档案结构和关键字段符合预期；不代表拓扑、几何有效性、全球覆盖或属性数值已验证。

## 已完成的真实要素级检查（欧洲区域样本）

工作流 `HydroSHEDS 欧洲区域真实数据验证` 已进一步使用 Fiona + Shapely 遍历全部 938,544 条记录：
- 938,544 个 `HYRIV_ID` 均唯一且非空；重复 ID、空 ID 均为 0。
- 938,544 条几何均为 LineString；空几何、无效几何、非线几何均为 0。
- `HYRIV_ID`、`NEXT_DOWN`、`HYBAS_L12` 三个必需字段齐全。
- 914,359 条非零 `NEXT_DOWN` 引用全部在该欧洲区域文件中找到目标河段。

这属于完整区域文件的要素级质量检查，不等于完整水文拓扑、流向物理正确性、几何位置精度或跨区域全球网络验证。报告 Artifact 仅保存 JSON 结果，不包含原始 ZIP。

## 接入验收顺序

1. 从官方产品页下载，先保存来源 URL、下载时间、版本、SHA-256 和许可文本。
2. 运行 ZIP 检查器，确认核心 ID、记录数、几何类型和 CRS。
3. 使用 GIS 工具抽样验证几何有效性、经度环绕、海岸线、岛屿、跨瓦片边界和拓扑连接。
4. 将原始数据转换为分区 GeoPackage/PMTiles 或矢量瓦片；保留原始 ID 与字段，不在转换中丢失上下游/子流域关联。
5. 以地图视野加载瓦片，点选后按 ID 查询属性；高层级只加载概览，放大后再请求详细河段。
6. 对全球查询做跨日期线、南北半球、内流区、冰川区和数据空缺测试。
7. UI 分别展示数据产品、版本、原始 ID、属性单位、年份、缺失状态和许可；无名称不得显示臆造名称。


## HydroSHEDS v2 的版本与覆盖范围注意事项（2027-01-01）

官方产品目录和 FAQ 已说明：HydroSHEDS v2 的首批数据于 2026 年 7 月发布，目前公开区域为北美和南美；其首批公开内容属于基于 TanDEM-X 的核心栅格水文产品。不能据此声称全球 HydroSHEDS v2 已完成，也不能把 v2 核心栅格与 HydroRIVERS / HydroLAKES / HydroBASINS v1 二级矢量产品视为同一种数据。

当前 TimeAtlas 的全球独立河流、湖泊和流域接入仍以官方 v1 二级矢量产品为第一阶段目标；后续按 HydroSHEDS v2 各区域的正式发布情况评估升级或并行展示。区域覆盖、数据版本、产品类型和许可必须逐项记录。

官方参考：
- [HydroSHEDS 数据产品目录](https://www.hydrosheds.org/products)
- [HydroSHEDS FAQ](https://www.hydrosheds.org/faq)
- [HydroSHEDS v2](https://www.hydrosheds.org/products/hydrosheds-v2)


## HydroRIVERS 区域 MVT 原型（2027-01-01）

已新增：
- `scripts/build_hydrorivers_mvt.py`：从官方 HydroRIVERS 欧洲 Shapefile ZIP 提取 WGS84 河段，在限定范围内投影至 EPSG:3857，按 XYZ z/x/y 生成 MVT/PBF。
- 输出保留 `HYRIV_ID`、`NEXT_DOWN`、`HYBAS_L12`、`LENGTH_KM`、`CATCH_SKM`、`ORD_STRA`、`DIS_AV_CMS` 等字段；不会伪造河流名称。
- 默认样本范围为欧洲中部附近（WGS84 bbox -5,42,25,60），zoom 3—5；按瓦片裁剪和简化，仅用于区域可视化/查询原型。
- `scripts/test_hydrorivers_mvt.py` 覆盖 XYZ 边界、Web Mercator 瓦片范围、属性白名单和非法范围。
- `.github/workflows/hydrorivers-vector-tiles.yml` 将下载官方区域样本、构建瓦片、解码抽样 MVT 并上传 Artifact。

当前状态：脚本、离线测试和工作流已提交；最新 Actions run `53159320040` 已成功完成真实 MVT 构建与全瓦片解码。实际生成 20 张 z3—z5 PBF 瓦片，范围内读取 179,133 条源河段，预编码 538,978 个跨瓦片/级别要素实例，最终编码 534,382 个实例；20/20 瓦片解码成功，0 个缺失 HYRIV_ID、0 个非线几何。Artifact `TimeAtlas-HydroRIVERS-Europe-MVT-preview` 为 21,850,702 bytes，保留 14 项官方属性。尚未发布到 gh-pages，也未接入 Android。


## HydroRIVERS 产品许可核验补充（2027-01-01）

- 官方 [HydroRIVERS 产品页](https://www.hydrosheds.org/products/hydrorivers) 明确说明：数据可用于 scientific、educational 和 commercial use；具体再分发和署名规则以其所指向的 HydroSHEDS License Agreement 为准。
- HydroRIVERS 技术文档 v1.0 第 7 页 4.1 节再次说明可用于商业/非商业用途，并引用 HydroSHEDS License Agreement。该许可的完整文本可在官方 [HydroSHEDS Technical Documentation v1.4（Appendix A）](https://data.hydrosheds.org/file/technical-documentation/HydroSHEDS_TechDoc_v1_4.pdf) 中核验。
- 网站 [Terms of Use](https://www.hydrosheds.org/terms-of-use) 第 16—18 行说明各数据产品适用各自产品页和技术文档中的专门许可；网站材料通用限制不能直接替代数据产品许可。
- Appendix A 第 2.1.1 条允许为集成到衍生作品而使用、复制和展示 Licensed Materials；第 2.1.2 条允许将嵌入 Derivative Works 的材料分发给 End Users，但必须附带至少同等保护的 End User License Agreement，且不得作为 stand-alone product 分发；第 2.1.3 条要求 EULA 包含反向工程/拆解限制，并以保护机密信息同等程度防止未经授权复制或分发；第 2.2 条要求遵守 Exhibit B 署名。
- Exhibit B 要求在交付给 End User 的产品文档或元数据中，以合理醒目的方式展示指定版权声明：产品包含 HydroSHEDS v1 数据库，© World Wildlife Fund, Inc. (2006–2022)，经许可使用；WWF 未评估 TimeAtlas 对数据所作的修改与整合，因此不对其准确性、完整性、时效性或适用性作保证。声明还要求列明相关第三方权利方与科学引用，完整原文见官方 PDF。
- 协议第 10.7 条另要求 Licensee 保存至少两年的活动记录，并允许 WWF 或其指定方审计相关记录；协议还包含赔偿、责任限制、终止和适用法律条款。这些义务意味着公开分发前应由项目维护方审查自身是否能够承担，而不能仅在地图角落增加一个 attribution 字样就视为合规。
- 许可文本已取得并审阅，但 TimeAtlas 还没有符合要求的终端用户许可协议（EULA）、防止未经授权复制/分发的措施和完整归属展示。因此暂不将 MVT 推送到公开 gh-pages，不作为独立瓦片产品分发；仅保留限期 30 天的 CI Artifact 用于工程验证。后续可考虑联系 WWF/HydroSHEDS 确认云端瓦片服务是否满足许可，或实现经审查的 EULA 与访问控制。

## MVT 真实构建报告

- Workflow: [HydroRIVERS 欧洲区域矢量瓦片原型](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159320040)
- Source commit: `12b3cbe5fb555de59aabb7da47a5570e6ef917f5`
- Artifact: `TimeAtlas-HydroRIVERS-Europe-MVT-preview`（21,850,702 bytes；保留至 2027-01-31）
- WGS84 bbox: `[-5, 42, 25, 60]`；XYZ zoom 3—5；MVT extent 4096。
- `metadata.json`: 179,133 source features seen in bbox; 20 tile files; 538,978 pre-encode feature-tile instances; 534,382 encoded feature-tile instances.
- `validation.json`: 20/20 tiles decoded; 534,382 decoded feature instances; all features contain HYRIV_ID and line geometry; protobuf decoding passed.
- 这只是欧洲中部局部样本的构建和编码验证，不证明全球覆盖、完整拓扑、地图端渲染或逐要素属性查询已通过。


## HydroBASINS 欧洲区域真实样本结构验证（2027-01-01）

- 官方下载：`https://data.hydrosheds.org/file/hydrobasins/standard/hybas_eu_lev01-12_v1c.zip`，来自 [HydroBASINS 产品页](https://www.hydrosheds.org/products/hydrobasins) 的 Europe / Standard / Levels 1–12 数据。
- GitHub Actions run：`53158634354` 成功；Artifact：`TimeAtlas-HydroBASINS-Europe-validation`（1,018 bytes，报告 JSON，保留 30 天）。
- 真实检查结果：12 个级别全部存在；几何类型均为 ESRI Polygon（shape type 5）；每层均包含 `HYBAS_ID`、`NEXT_DOWN`、`NEXT_SINK`、`MAIN_BAS`、`SUB_AREA`、`UP_AREA`、`PFAF_ID` 等字段；SHP/SHX/DBF/PRJ 配套文件齐全，PRJ 可识别 WGS84；结构检查器报告 valid=true。
- 各级 DBF 记录数：L1 1、L2 9、L3 50、L4 240、L5 674、L6 2,240、L7 7,820、L8 25,315、L9 66,964、L10 124,502、L11 137,347、L12 137,658。各级是嵌套尺度，跨级求和 502,820 不代表独立流域总数；最高细分层 L12 有 137,658 条记录。
- 随后的 Fiona/Shapely 全要素审计已完成，见下方详细结果。
- HydroBASINS 产品页将其许可指向 HydroSHEDS v1 License Agreement；因此适用前述 EULA、不得独立分发、复制保护和署名门槛。未完成合规交付机制前不公开托管派生瓦片。


## HydroBASINS 全要素几何与拓扑审计（2027-01-01）

- Workflow：[HydroBASINS 欧洲全要素审计](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159203162)，成功；Artifact `TimeAtlas-HydroBASINS-Europe-validation`（3,229 bytes，保留至 2027-01-31）。
- 审计范围：官方 Europe Standard 1—12 级共 12 个图层、502,820 条跨级记录；最高细分层 L12 为 137,658 条。跨级总和是嵌套层级重复覆盖，不代表独立流域数量。
- 结构与标识：12 层全部读取；所有 HYBAS_ID 唯一、无缺失，ID 中编码的层级正确；PFAF_ID 唯一、长度与级别一致；父级 Pfafstetter 前缀全部匹配上一层；没有结构性错误。
- 拓扑字段：在 Europe 区域文件内，NEXT_DOWN、NEXT_SINK、MAIN_BAS 的非零引用均解析到对应层的 HYBAS_ID，未解析引用数均为 0。该结果验证了数据表内部引用完整，不代表河网流向已用独立实测水文资料验证。
- 几何质量：Shapely 检出 5,482 个无效源多边形（约占 502,820 条跨级记录的 1.09%）；其中主要原因为 Ring Self-intersection，另有少量 Interior is disconnected。L12 为 1,123 / 137,658（约 0.816%）。另有 1 条 L12 记录的 SUB_AREA 非正值。
- 审计状态必须区分：`valid=true` 表示结构、ID 与 Pfafstetter/引用关系通过；`geometry_valid=false` 表示原始数据仍存在几何质量警告。没有对原始几何静默执行 make_valid，也没有把源数据“修复后有效”冒充为原始数据有效。
- 后续处理策略：保留原始几何与审计报告；在单独的渲染/瓦片预处理步骤中评估 Shapely `make_valid`，记录修复前后几何类型、面积变化和失败样本，只有在结果仍为 Polygon/MultiPolygon 且质量检查通过时才可进入展示瓦片；原始属性和源 ID 不得改变。
- HydroBASINS v1c 技术文档指出其为 15 arc-second HydroSHEDS 派生数据，并明确说明 Pfafstetter 1—12 级编码、NEXT_DOWN/NEXT_SINK/MAIN_BAS 字段语义，以及超过 60°N 区域的基础 DEM 质量限制。参见 [官方技术文档](https://data.hydrosheds.org/file/technical-documentation/HydroBASINS_TechDoc_v1c.pdf)。


## HydroRIVERS MVT 官方属性扩展验收（2027-01-01）

- 最新工作流：[run 53159320040](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159320040)，提交 `5f6948257951da5c4f3f69687a355c41f6a86d55`，成功；Artifact 为 21,850,702 bytes。
- MVT 属性从最初 7 项扩展为 14 项，按 HydroRIVERS v1.0 技术文档保留：`HYRIV_ID`、`NEXT_DOWN`、`MAIN_RIV`、`HYBAS_L12`、`LENGTH_KM`、`DIST_DN_KM`、`DIST_UP_KM`、`CATCH_SKM`、`UPLAND_SKM`、`ENDORHEIC`、`DIS_AV_CMS`、`ORD_STRA`、`ORD_CLAS`、`ORD_FLOW`。
- 所有字段定义和单位已写入 `metadata.json`；长度/距离为 km，面积为 km²，平均流量为 m³/s；无单位的 ID/等级/标志字段明确标为 null，而不是臆造单位。
- 真实输出仍为 20 张 z3—z5 瓦片，范围内读取 179,133 条源河段，预编码 538,978 个瓦片要素实例，最终编码 534,382 个实例；20/20 解码成功，0 个缺失 HYRIV_ID，0 个非线几何。
- 预编码与最终编码实例数差异来自量化后退化/无法编码的极短几何，分别记录，不把预编码数冒充实际瓦片要素数。
- 字段定义以官方 [HydroRIVERS Technical Documentation v1.0](https://data.hydrosheds.org/file/technical-documentation/HydroRIVERS_TechDoc_v10.pdf) 为准。该文档说明每条河段可通过 HYBAS_L12 关联唯一 HydroBASINS L12 子流域；最新全量联查 run `53159545260` 已验证 938,544 条河段全部匹配。


## HydroRIVERS ↔ HydroBASINS L12 全量 ID 联查（2027-01-01）

- Workflow：[HydroBASINS 欧洲全要素与河网关联审计](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53159545260)，成功；Artifact `TimeAtlas-HydroBASINS-Europe-validation`（3,687 bytes）。
- 关联键：`HydroRIVERS.HYBAS_L12 = HydroBASINS L12.HYBAS_ID`，使用两个官方欧洲区域 ZIP 的真实字段直接连接，没有空间最近邻猜测。
- HydroRIVERS：938,544 条河段，938,544 个唯一 HYRIV_ID，0 重复、0 缺失。
- HydroBASINS L12：137,658 个 HYBAS_ID。
- 联查结果：0 条河段缺少 HYBAS_L12；0 条 HYBAS_L12 引用未匹配；135,158 个不同子流域至少关联一条河段；2,500 个子流域在该区域 HydroRIVERS 文件中没有对应河段。
- 两个数据集 CRS 均为 EPSG:4326，报告 valid=true。没有河段的 2,500 个流域不能直接判为错误：HydroRIVERS 依据 10 km² 上游汇水面积或 0.1 m³/s 长期平均自然流量阈值抽取河网，小型河流可能不在数据集中；应保留“该流域无符合 HydroRIVERS 阈值的河段”状态，不虚构河流。
- 官方 HydroRIVERS 技术文档说明每条河段对应一个 HydroBASINS L12 子流域，且一个子流域可包含零条、一条或多条河段；本次全量 ID 联查与该关系定义吻合。参见 [HydroRIVERS Technical Documentation v1.0](https://data.hydrosheds.org/file/technical-documentation/HydroRIVERS_TechDoc_v10.pdf)。


## HydroLAKES v1 全量几何修复诊断（2027-01-02）

GitHub Actions [全量 HydroLAKES 审计 run 53232398161](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53232398161) 成功完成。审计 Artifact：`18437933744`（`TimeAtlas-HydroLAKES-full-audit`）。本次仍从 HydroSHEDS 官方源下载完整档案，下载大小 820,295,132 bytes，SHA-256 `9ef63498569dd7ccd0b8d8852da026e009a75f42d293f00e483f3b9fcfe8e1f9`。

### 全量源数据质量结果

- 要素总数：1,427,688；Hylak_id 唯一且非空：1,427,688；重复/空 ID：0。
- 几何类型全部为 Polygon；空几何和非 Polygon 几何：0。
- 无效源多边形：770（约 0.054%）；因此源几何质量检查仍为未通过。
- Lake_area 与 Shore_len 缺失、非有限或非正值：均为 0。
- 整体数据质量标志仍为 `valid=false`，不得把源数据称为“几何全部有效”。

### make_valid 非破坏性诊断结果

对全部 770 个无效源多边形运行 Shapely `make_valid`，只分析返回结果，不修改或覆盖源 Shapefile：

| 指标 | 结果 |
|---|---:|
| 修复预览尝试数 | 770 |
| 输出有效几何 | 770 |
| 仅含 Polygon 部件 | 770 |
| 含非 Polygon 残留 | 0 |
| 无法比较平面面积 | 0 |
| 最大相对平面面积变化 | 1.8938177014006935e-14 |

**面积指标限制：**此处比较的是 EPSG:4326 经纬度坐标中的平面面积（平方度），仅用于同一几何修复前后的诊断，不是平方米或测地线面积，也不能代替真实面积精度评估。最大相对变化极小，说明该算法预览在这一指标下没有明显面积改变；但仍需进行测地线面积复核、空间可视抽样、湖泊相邻边界与拓扑检查。

### 当前处理策略

1. 保留官方源几何及其原始 ID，不静默覆盖。
2. 将 770 个要素列为“修复预览通过、待地理复核”的候选，而不是直接标记为可发布。
3. 后续若生成派生数据，必须保留源版本、源 ID、修复算法/版本、修复前后面积指标及质量标志。
4. Android 图层和公开瓦片在上述复核完成前，不得宣称已接入或完成全量几何清洗。


## HydroLAKES Pour Point — HydroBASINS L12 空间关联工具（2027-01-02）

已新增：
- `scripts/audit_hydrolakes_hydrobasins_join.py`：读取 HydroLAKES 的 `Hylak_id`、`Pour_long`、`Pour_lat`，对 HydroBASINS v1c L12 多边形建立 Shapely STRtree 空间索引，执行点落区查询。
- `scripts/test_audit_hydrolakes_hydrobasins_join.py`：覆盖 ID/数值清洗、GeometryCollection 面部件提取、空间命中与边界多重命中检测。
- `.github/workflows/hydrolakes-hydrobasins-join.yml`：全球 HydroLAKES 档案只下载一次，再按 HydroBASINS 九区域逐个下载和执行；默认 push 先跑 Europe 试验，手动运行可选择单一区域或 all。

审计规则：
1. 以 HydroLAKES pour point 坐标与 HydroBASINS L12 多边形空间关系建立流域关联，不把 `Hylak_id` 与 `HYBAS_ID` 当作同一命名空间。
2. 对无效 HydroBASINS 源几何，仅在内存中执行 `make_valid` 以供点查询，并记录修复数量；不改写或发布源几何。
3. 使用 `covered_by` 查询，显式记录未命中和边界多重命中；边界歧义不会被静默分配给任意流域。
4. 报告保留区域范围、扫描湖泊数、有效坐标数、匹配/未匹配/歧义数、流域 ID 覆盖和无效源流域几何数。
5. 当前欧洲试验 GitHub Actions run：[53233169884](https://github.com/AFTD-DU/TimeAtlas/actions/runs/53233169884)。运行尚未结束，暂不发布任何匹配率或全球关联结论。
