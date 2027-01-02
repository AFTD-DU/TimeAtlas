# GHSL GHS-POP R2023A 数据清单与下载验证

## 官方数据事实

GHS-POP R2023A 是欧洲委员会联合研究中心（JRC）的全球居住人口栅格，1975—2020 年每五年一个时期，2025 与 2030 为短期空间显式预测。每个像元的值表示该栅格单元人口数，而不是人口密度。官方产品提供多种分辨率和坐标系组合，组合是否可用须以下载目录为准。

- 产品说明与方法：https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php
- 官方下载入口：https://human-settlement.emergency.copernicus.eu/download.php?ds=pop
- AWS Open Data Registry：https://registry.opendata.aws/ghs-pop/
- 公共 S3 bucket：`s3://jrc-ghsl/ghs-pop/`，区域 `eu-central-1`，可匿名列目录；无需 AWS 账号。
- 数据许可：CC BY 4.0；再利用时必须保留署名与引用。

实际公共对象目录审计（2027-01-01）确认 48 个 GHS-POP GeoTIFF 对象，包含四种全球配置，每种均覆盖 1975—2030 的 12 个时期：EPSG:54009 的 100 m、1000 m，以及 EPSG:4326 的 3 arc-second、30 arc-second。各配置对象合计约 58.96 GB、3.31 GB、128.93 GB、4.97 GB。文件名的 `3ss` / `30ss` 后缀已纳入解析规则。对象目录统计不代表全像元内容已验证。

数据集文件名通常包含时期、坐标系、分辨率与版本，例如：
`GHS_POP_E1975_GLOBE_R2023A_54009_100_V1_0.tif`。
坐标系代码 `54009` 表示 World Mollweide，`4326` 表示 WGS84。分辨率数字含义依坐标系而定：100/1000 表示米制像元，3/30 表示 arc-second。实际对象命名和可用组合以 S3 清单为准。

## GeoTIFF 样本验证

`scripts/validate_ghsl_geotiff.py` 支持 `--epoch` 选择官方 1 km / EPSG:54009 时期（1975—2030，每五年一期），默认 2020；逐个样本计算 SHA-256，并检查驱动、CRS、栅格尺寸、波段、数据类型、NoData、像元大小、范围及最多 512×512 的最近邻抽样有效值统计。`--scan-all` 按原生块窗口遍历全部像元，统计 NoData、零值、负值、非有限值、有效值数量、最小值、最大值和总和。独立工作流现同时扫描 1975、2000、2010、2020 四个时期。报告作为 Artifact 保存。抽样统计不是全栅格统计；启用全像元扫描后仅能证明该单个文件的结构/数值卫生，仍不证明其他时期/分辨率、人口模型科学准确性或行政区汇总一致性。文件仅在 GitHub 托管运行器临时处理，不进入 APK。

## 本仓库工具

`scripts/inspect_ghsl_s3_inventory.py` 可以读取一页或多页 S3 ListObjectsV2 XML，或直接匿名列出官方公共 S3 前缀并自动跟进 continuation token；识别时期、坐标系、分辨率和版本；汇总各产品配置的时期覆盖、对象数和字节数，并标出缺失时期与无法识别的对象名。

```bash
python scripts/inspect_ghsl_s3_inventory.py --fetch --output ghsl-inventory.json
python scripts/inspect_ghsl_s3_inventory.py --xml page-1.xml --xml page-2.xml
python scripts/inspect_ghsl_s3_inventory.py --fetch --require-all-epochs
python scripts/validate_ghsl_geotiff.py --epoch 1975 --file ghsl-1975.tif --scan-all --output ghsl-1975-validation.json
python scripts/validate_ghsl_geotiff.py --epoch 2020 --file ghsl-2020.tif --scan-all --output ghsl-2020-validation.json
python scripts/validate_ghsl_geotiff.py --epoch 2000 --file ghsl-2000.tif --scan-all --output ghsl-2000-validation.json
python scripts/validate_ghsl_geotiff.py --epoch 2010 --file ghsl-2010.tif --scan-all --output ghsl-2010-validation.json
```

该工具只读取对象清单，不下载栅格、不解析 TIFF、不验证像元值、空间范围或全球覆盖。S3 ETag 可能是 multipart 或其他对象标识，不能冒充 MD5/SHA-256。完整数据验证仍需下载选定样本，检查 GeoTIFF 元数据、坐标参考系、像元大小、NoData、栅格尺寸、有效值范围和空间覆盖。

## TimeAtlas 接入原则

1. 第一轮优先选择 1 km / 30 arc-second 低体量配置验证历史时期和时间轴，不把 100 m 全球数据直接打入 APK。
2. 选定文件下载后独立计算 SHA-256，并保留原始 URL、对象键、LastModified、文件大小和许可快照。
3. 验证 GHS-POP 值为每格人口数；地图图例不得误标为人/km²。
4. 2025 与 2030 必须标记为预测；1975—2020 标记为估算/重建，不称为逐户普查。 清单审计 JSON 同时为每个时期输出 `temporal_status` / `epoch_semantics`，机器可读地区分 `estimate` 与 `projection`。
5. Android 接入前先构建 COG/栅格瓦片服务或区域缓存原型，并测试 NoData、重投影、跨日期对比和流量。
6. GHSL 与 WorldPop、HYDE 分层展示；不得无说明拼接为同质人口时间序列。

## 自动化清单抓取

仓库工作流：`.github/workflows/ghsl-inventory.yml`。可在 GitHub Actions 中手动运行；也会每月执行一次，并在清单检查脚本变化时自动运行。成功时上传 `TimeAtlas-GHSL-inventory` Artifact（JSON，保留 30 天）。该工作流与 Android APK 构建分离。若 S3 请求失败，任务会失败并保留日志；不会将空清单当成有效结果。

## 当前状态

- 官方产品页、时期范围、数据值语义、坐标系/分辨率选项和公共 S3 来源：已核验。
- S3 对象清单工具与离线测试：已加入仓库。
- [x] 2027-01-01 云端实际抓取 S3 清单：48 个 GeoTIFF 对象、4 种全球配置，每种覆盖 12 个时期；审计报告 Artifact 已保存。
- [x] 修正解析器对 EPSG:4326 文件名 `3ss` / `30ss` 的识别，区分米与角秒单位。
- [x] 官方 1 km / 2020 GeoTIFF 样本已下载并完成 SHA-256、CRS、尺寸、分辨率、NoData 与抽样像元检查。文件 283,202,782 bytes；SHA-256 `e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216`；ESRI:54009、36082×18000、Float64、1000 m、NoData=-200；512×512 最近邻抽样有 62,240 个有效像元，样本值范围 0—14,823.84375。
- [x] 2027-01-01 GitHub Actions run `53164551813` 成功完成四期样本下载、SHA-256、GeoTIFF 元数据检查及全像元扫描；Artifact `18411294915`（`TimeAtlas-GHSL-inventory-sample-and-tiles`，5,363,475 bytes）包含四份独立报告。1975、2000、2010、2020 每期均扫描 649,476,000 个像元（2,556 个原生块窗口），NoData 511,394,884、有效非负像元 138,081,116、负值 0、非有限值 0，四份报告的 `pixel_scan_passed` 均为 true。四期 SHA-256 分别为 `279846a1c203983ff6f8b3d06aedc570d67b3abf59c81b080f774b1ddc0b7529`（1975）、`61ad51f8b438b1e7fb4323d8f785c6a02231d561ed6e4ffd05e3268087cf0a5a`（2000）、`af1f68e4be0b53f77c518d1b1fe2e9163d48090b51d6b2656c8b4b7e4320a9a3`（2010）、`e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216`（2020）。该结果仅覆盖 1 km / EPSG:54009 的四个时期样本，不代表其余 8 期或其他三种配置已完成验证；瓦片仍仅由 2020 样本生成。


## XYZ PNG 多时期瓦片预览与 Android 接入（2027-01-02）

新增 scripts/build_ghsl_xyz_tiles.py，将已完成全像元扫描的 1975、2000、2010、2020 年官方 1 km / EPSG:54009 GeoTIFF 样本分别生成 EPSG:3857、256×256 PNG、XYZ 目录结构的低缩放级别预览瓦片。每期 zoom 0—4 共 341 个理论瓦片；无有效人口像元的瓦片不写出。脚本按 epoch 写入时期语义，并拒绝未列入已审计样本清单的年份。

运行示例：

```bash
python -m pip install rasterio numpy pillow
python scripts/build_ghsl_xyz_tiles.py --input ghsl-sample.tif --output ghsl-xyz-preview --report ghsl-tile-build.json --min-zoom 0 --max-zoom 4 --epoch 2020
```

实现约束：
- 输入限定为单波段、1 km、EPSG:54009 且声明 NoData 的 GHS-POP 样本。
- 使用平均重采样生成低缩放级别视觉预览；每个输出像元表示源 1 km 人口计数的视觉平均值，不是该瓦片像元覆盖范围内的总人口，也不是人口密度。
- 源零值与 NoData 在 PNG 中均透明；因此透明像元不能反推为“人口为零”，必须结合源栅格/NoData 语义。
- 颜色映射采用源 1 km 像元人口计数的对数分级，仅为视觉编码，不改变源数据值。
- 独立 GHSL Actions 工作流会下载并验证 1975、2000、2010、2020 四个真实样本后构建 zoom 0—4 瓦片并发布至 gh-pages；Android 主 CI 只运行纯离线测试，不安装 GIS/图像依赖。
- GHSL 工作流已成功将生成的 XYZ 瓦片发布到仓库 `gh-pages` 分支（run `53155112126`，发布步骤成功且分支已创建）。Android MapLibre 代码已加入 2020/1 km 图层开关。首次 Android 构建 run `53155112200` 发现两处调用缺少 `ghslEnabled` 参数及 `TileSet.bounds` 属性不可写，已由提交 `f6b3b51` 修复；修复后的 Android CI、实际 HTTP 瓦片响应和实机渲染仍待验证。不得把预览瓦片当作分析级数据。

真实构建结果（2027-01-01）：GHSL Actions run `53153723262` 成功；341 个理论瓦片中写出 178 张 PNG，按缩放级别分别为 z0=1、z1=4、z2=12、z3=37、z4=124；163 张无有效正人口像元的瓦片跳过。瓦片 ZIP 为 5,379,161 bytes；构建报告随 Artifact `TimeAtlas-GHSL-inventory-sample-and-tiles`（ID `18407650884`）上传。

状态：脚本、离线测试、独立 CI 工作流、真实样本瓦片构建和 gh-pages 发布步骤均已验证。当前覆盖 1975、2000、2010、2020 四个 1 km GeoTIFF 样本，四期各有 178 张 zoom 0—4 PNG 已发布；Android GHSL 透明度参数修复后的构建已通过 run `53258549037`（#911）；随后文档/数据目录更新后的 Debug 构建 run `53259407917`（#926）也通过。HTTP 瓦片响应、实机渲染和地图性能验收仍未完成。


### Android 图层接入状态
- MapLibre RasterSource 使用 XYZ 模板地址，TileSet 限制 minzoom=0、maxzoom=4，并保留 GHSL 署名；不设置 Android SDK 中不可写的 bounds 属性。
- 图层开关已加入图层页，八种语言资源均补充了名称、语义说明和数据归属。
- 当前四个年份各有独立 1 km RasterSource/Layer 和年份选择器；没有点击像元值查询、行政区人口汇总或其余 8 个估算时期/2025—2030 预测时期的瓦片。部署和构建结果仍以 Actions 与运行时检查为准。


### 四时期瓦片构建与发布实测（2027-01-02）

- GitHub Actions run 53174996501 成功：四个 1 km / EPSG:54009 样本均完成全像元扫描、瓦片构建和 gh-pages 发布。
- Artifact 18416116471（21,179,390 bytes，SHA-256 d33a6f82a9f4ec1947d6ed0e5747caf68417c22b98fecc5153c5cd83e4b820ae）包含四期 GeoTIFF 验证报告、四期瓦片构建报告和 ghsl-multiyear-xyz-preview.zip（21,267,807 bytes）。
- 每期均扫描 649,476,000 像元、2,556 个原生块窗口；NoData 511,394,884、有效非负像元 138,081,116、负值 0、非有限值 0，pixel_scan_passed=true。
- 四期 SHA-256：1975 279846a1c203983ff6f8b3d06aedc570d67b3abf59c81b080f774b1ddc0b7529；2000 61ad51f8b438b1e7fb4323d8f785c6a02231d561ed6e4ffd05e3268087cf0a5a；2010 af1f68e4be0b53f77c518d1b1fe2e9163d48090b51d6b2656c8b4b7e4320a9a3；2020 e3c70d11f9d2bcf73656af0f2c7cfd5bdea1c8500a27589f97f7fbdc541b6216。
- 四期各写出 178 张有效 PNG，另有 163 张透明空瓦片被跳过；gh-pages 分支树确认四个时期各有 178 个 .png，每期理论瓦片数 341。
- Android MapLibre 已增加四期独立图层和年份选择器。首次 CI 发现 AdminBoundaryMap.kt 未传 ghslYear，已在提交 be60457 修复；新的 Android CI 尚在运行。
- 尚未完成：公网 HTTP 响应探测、真机 MapLibre 渲染/触控/性能验收。当前运行环境不能直接从容器访问公网，不能将分支文件存在等同于设备加载成功。

## 自动 HTTP 瓦片可用性检查（2027-01-02）

新增 `scripts/check_ghsl_tile_http.py` 与 `scripts/test_check_ghsl_tile_http.py`，并加入独立工作流 `.github/workflows/ghsl-http-check.yml`。检查器使用 Android 当前相同的 `raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/{year}/1km/{z}/{x}/{y}.png` 地址模板，对 1975、2000、2010、2020 四期各抽查 z0/0/0 与 z1/0/0，共 8 个端点；检查 HTTPS 请求、HTTP 200、`image/png`、PNG 文件签名与 IEND 结束块，并设置可识别的检查器 User-Agent。

工作流支持手动触发、每周定期检查，并在端点模板、瓦片构建器或检查器变更时运行。离线回归测试覆盖不支持时期、非法 XYZ 坐标、正常 PNG、错误 MIME、错误 PNG 签名和截断 PNG。

**实测结果：** GHSL HTTP health check run `53259656311`（#5）通过，7 项回归测试通过；1975、2000、2010、2020 四期各抽查 z0/0/0 与 z1/0/0，共 8/8 端点成功。全部响应均为 HTTP 200、`image/png`，PNG 签名与 IEND 结束块均正确；样本大小约 22.9—32.9 KB。该结果验证了公开原始瓦片 URL 的端点可达和基本 PNG 完整性，不替代 Android 真机渲染、透明度叠加和性能验收。
