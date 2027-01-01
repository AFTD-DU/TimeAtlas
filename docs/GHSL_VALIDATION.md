# GHSL GHS-POP R2023A 数据清单与下载验证

## 官方数据事实

GHS-POP R2023A 是欧洲委员会联合研究中心（JRC）的全球居住人口栅格，1975—2020 年每五年一个时期，2025 与 2030 为短期空间显式预测。每个像元的值表示该栅格单元人口数，而不是人口密度。官方产品提供多种分辨率和坐标系组合，组合是否可用须以下载目录为准。

- 产品说明与方法：https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php
- 官方下载入口：https://human-settlement.emergency.copernicus.eu/download.php?ds=pop
- AWS Open Data Registry：https://registry.opendata.aws/ghs-pop/
- 公共 S3 bucket：`s3://jrc-ghsl/ghs-pop/`，区域 `eu-central-1`，可匿名列目录；无需 AWS 账号。
- 数据许可：CC BY 4.0；再利用时必须保留署名与引用。

实际公共对象目录审计（2027-01-01）确认 48 个 GHS-POP GeoTIFF 对象，包含四种全球配置，每种均覆盖 1975—2030 的 12 个时期：EPSG:54009 的 100 m、1000 m，以及 EPSG:4326 的 3 arc-second、30 arc-second。首次审计还发现文件名使用 `3ss` / `30ss` 后缀，已纳入解析规则。对象目录统计不代表栅格内容或逐像元全球有效覆盖已经验证。

数据集文件名通常包含时期、坐标系、分辨率与版本，例如：
`GHS_POP_E1975_GLOBE_R2023A_54009_100_V1_0.tif`。
坐标系代码 `54009` 表示 World Mollweide，`4326` 表示 WGS84。分辨率数字含义依坐标系而定：100/1000 表示米制像元，3/30 表示 arc-second。实际对象命名和可用组合以 S3 清单为准。

## GeoTIFF 样本验证

`scripts/validate_ghsl_geotiff.py` 在独立 Actions 工作流中下载官方 1 km、2020 年样本，计算 SHA-256，并使用 Rasterio 检查驱动、CRS、栅格尺寸、波段、数据类型、NoData、像元大小、范围及最多 512×512 的最近邻抽样有效值统计。报告作为 Artifact 保存。该抽样不是全栅格统计，也不证明其他时期/分辨率或每个像元均有效；文件仅在 GitHub 托管运行器临时处理，不进入 APK。

## 本仓库工具

`scripts/inspect_ghsl_s3_inventory.py` 可以读取一页或多页 S3 ListObjectsV2 XML，或直接匿名列出官方公共 S3 前缀并自动跟进 continuation token；识别时期、坐标系、分辨率和版本；汇总各产品配置的时期覆盖、对象数和字节数，并标出缺失时期与无法识别的对象名。

```bash
python scripts/inspect_ghsl_s3_inventory.py --fetch --output ghsl-inventory.json
python scripts/inspect_ghsl_s3_inventory.py --xml page-1.xml --xml page-2.xml
python scripts/inspect_ghsl_s3_inventory.py --fetch --require-all-epochs
```

该工具只读取对象清单，不下载栅格、不解析 TIFF、不验证像元值、空间范围或全球覆盖。S3 ETag 可能是 multipart 或其他对象标识，不能冒充 MD5/SHA-256。完整数据验证仍需下载选定样本，检查 GeoTIFF 元数据、坐标参考系、像元大小、NoData、栅格尺寸、有效值范围和空间覆盖。

## TimeAtlas 接入原则

1. 第一轮优先选择 1 km / 30 arc-second 低体量配置验证历史时期和时间轴，不把 100 m 全球数据直接打入 APK。
2. 选定文件下载后独立计算 SHA-256，并保留原始 URL、对象键、LastModified、文件大小和许可快照。
3. 验证 GHS-POP 值为每格人口数；地图图例不得误标为人/km²。
4. 2025 与 2030 必须标记为预测；1975—2020 标记为估算/重建，不称为逐户普查。
5. Android 接入前先构建 COG/栅格瓦片服务或区域缓存原型，并测试 NoData、重投影、跨日期对比和流量。
6. GHSL 与 WorldPop、HYDE 分层展示；不得无说明拼接为同质人口时间序列。

## 自动化清单抓取

仓库工作流：`.github/workflows/ghsl-inventory.yml`。可在 GitHub Actions 中手动运行；也会每月执行一次，并在清单检查脚本变化时自动运行。成功时上传 `TimeAtlas-GHSL-inventory` Artifact（JSON，保留 30 天）。该工作流与 Android APK 构建分离。若 S3 请求失败，任务会失败并保留日志；不会将空清单当成有效结果。

## 当前状态

- 官方产品页、时期范围、数据值语义、坐标系/分辨率选项和公共 S3 来源：已核验。
- S3 对象清单工具与离线测试：已加入仓库。
- [x] 2027-01-01 云端实际抓取 S3 清单：48 个 GeoTIFF 对象、4 种全球配置，每种覆盖 12 个时期；审计报告 Artifact 已保存。
- [x] 修正解析器对 EPSG:4326 文件名 `3ss` / `30ss` 的识别，区分米与角秒单位。
- [ ] 官方 1 km / 2020 GeoTIFF 样本下载、SHA-256 和栅格元数据/抽样像元验证：已加入自动化工作流，等待该工作流完成并审阅报告。
- GHSL Android 图层和人口热力图：尚未集成。
