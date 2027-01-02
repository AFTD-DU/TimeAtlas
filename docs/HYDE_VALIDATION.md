# HYDE 3.3 数据验证记录

> 状态：格式规则已按官方说明修正；尚未下载、抽样验证完整官方人口栅格包；未接入 Android 地图；许可尚未解决。

## 官方资料确认的内容

- 数据集：History Database of the Global Environment (HYDE) 3.3。
- 时间：10,000 BCE—2023 CE。
- 空间网格：4320 列 × 2160 行，全球经纬度网格，5 arc-minute；ASCII Grid 头包含 `xllcorner -180`、`yllcorner -90`、`cellsize 0.0833333`、`NODATA_value -9999`。
- 人口指标：总人口（`popc`）、人口密度（`popd`）、农村人口（`rurc`）、城市人口（`urb`）、建成区面积（`uopp`）。
- 时间采样：BCE 每 1000 年；其后到约 1700 CE 每 100 年；到约 1950 CE 每 10 年；1950—2023 年逐年。实际文件目录优先于规则摘要。
- 情景：Baseline、Lower、Upper；必须把情景作为数据维度保留。

## 文件名和年份解析

官方说明将人口文件描述为 `yearBC_pop.zip` / `yearAD_pop.zip`，内部文件名形如 `popc_<yr>.asc`。因此文件本身可能只有数字年份，不带 BCE/CE 后缀。检查器必须结合外层 ZIP 名称解析纪元；不能只依赖文件名后缀，也不能把 1000 BCE 与 1000 CE 混为一谈。

当前工具：
- `scripts/inspect_hyde_archive.py`：仅读 ZIP 内部 ASCII Grid 的前 6 行头信息，不解压栅格主体。
- `scripts/test_hyde_archive.py`：测试 BCE/CE 年份映射、无公元 0 年、全球网格头和 ZIP 包名纪元识别。
- 检查器新增可选 `--scan-values` 流式扫描：逐行读取栅格主体，核对像元总数、NoData、真实零值、负值、非有限值和有效值范围/总和；不将 NoData 计入人口统计，也不把零值当作缺失。该扫描属于结构与数值卫生检查，不证明模型科学准确性。

## 接入前的强制验证

1. 获取官方发布包，记录下载地址、时间、文件大小、SHA-256、情景和版本。
2. 核对包名与目录清单，枚举实际年份，不能仅按时间采样规则合成年份。
3. 随机抽样读取 ASCII Grid：网格头、NoData、负值、零值、极值、单位、数据类型和压缩完整性。
4. 将样本转换为 GeoTIFF/COG 或按需瓦片，检查纬度方向、经度环绕、像元对齐、面积权重和 Web Mercator 重采样偏差。
5. 设计独立的数据服务或按视野加载的轻量瓦片；原始全球栅格不打包进 Android APK。
6. UI 明确显示模型重建、情景、时间步长、空间分辨率、单位、数据来源与不确定性；不得把 NoData 画成零人口。
7. HYDE、GHSL、WorldPop 保持独立数据层，不自动拼接为同质时间序列。

## 许可状态

当前证据存在冲突：
- Utrecht University 官方 HYDE 3.3 模型 README 明确写明全部 HYDE 数据适用 CC BY 3.0：`https://github.com/UtrechtUniversity/Hyde-Platform/blob/master/backend/README-HYDE-MODEL-v3.3.txt`。
- Our World in Data 的 HYDE 快照 DVC 元数据将 DOI 记录为 CC BY 4.0：`https://github.com/owid/etl/blob/master/snapshots/hyde/2024-01-02/all_indicators.zip.dvc`。这是下游数据快照元数据，不足以单独推翻原始发布说明。
- 一个第三方项目对 DOI rights 字段的转录称为 CC BY-NC-SA 4.0；该信息属于二手转录，尚未能直接复核 DOI 原始元数据。
- DOI 落地页自动访问受到防护，尚未能独立确认其 rights 字段和实际下载包内许可文件。

因此当前许可标记为 **未解决**。在人工核验 DOI 页面、下载包许可文件及署名要求前，不在 APK 中捆绑、不托管镜像、不再分发原始栅格。仅做格式研究与本地元数据验证。

## 官方与辅助参考

- [Utrecht University HYDE 3.3 官方模型说明](https://github.com/UtrechtUniversity/Hyde-Platform/blob/master/backend/README-HYDE-MODEL-v3.3.txt)
- [HYDE 3.3 DOI](https://doi.org/10.24416/UU01-AEZZIT)
- [Our World in Data HYDE 快照元数据](https://github.com/owid/etl/blob/master/snapshots/hyde/2024-01-02/all_indicators.zip.dvc)
