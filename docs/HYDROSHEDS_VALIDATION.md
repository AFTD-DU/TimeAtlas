# HydroSHEDS / HydroATLAS 数据接入验证

> 当前状态：官方产品、覆盖门槛和属性语义已核验；欧洲区域 HydroRIVERS 官方 Shapefile ZIP 已真实下载并通过结构检查。Android 中尚未接入 HydroRIVERS、HydroLAKES、HydroBASINS 原始矢量。现有 Esri Hydro Reference Overlay 仍只是底图参考层，不能冒充这些数据产品。

## 已确认的真实产品

| 产品 | 几何与规模 | 可核验属性 / 关联 | 限制 |
|---|---|---|---|
| HydroRIVERS v1 | 河段线；全球约 850 万河段；汇水区至少 10 km² 或平均流量至少 0.1 m³/s | 河段长度、河流级序、上下游距离、估算长期平均流量；关联 HydroBASINS | 小溪和未达到阈值的河段不会完整出现；不是逐条河流名称库 |
| HydroLAKES v1 | 湖泊/水库岸线面；至少 10 ha；约 140 万个水体 | 面积、岸线长度、估算平均深度/水量/停留时间；与河段及子流域有 ID 关联 | 小于阈值的水体可能缺失；名称不能从该产品普遍可靠取得 |
| HydroBASINS v1 | 全球嵌套子流域面；Pfafstetter 1–12 级；最高细分层约 100 万个面 | HYBAS_ID、Pfafstetter 层级编码、面积、上下游拓扑 | 不覆盖南极洲；不同层级代表不同尺度，不应混作同一统计口径 |
| HydroATLAS v1 | 与上述河流、湖泊、子流域要素对应的扩展属性库 | BasinATLAS、RiverATLAS、LakeATLAS；每类约 56 个变量，覆盖水文、地形、气候、土地覆盖、土壤/地质和人类影响 | 数据量更大；属性是模型/汇编变量，需逐字段显示来源、年份和单位 |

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

当前状态：脚本、离线测试和工作流已提交；Actions run 尚在排队/执行，尚未验证真实 MVT 输出、瓦片数量和解码结果。尚未发布到 gh-pages，也未接入 Android。HydroRIVERS 产品许可仍需随再分发数据包核对，CI Artifact 暂仅用于内部构建验证。
