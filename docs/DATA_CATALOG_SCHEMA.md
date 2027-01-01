# TimeAtlas 数据目录字段规范

机器可读目录：[data-catalog.json](data-catalog.json)  
JSON Schema：[data-catalog.schema.json](data-catalog.schema.json)

## 目的

目录登记 TimeAtlas 使用、核验或研究中的数据集。它描述来源、当前应用接入状态、访问方式和再分发风险。目录不是数据文件本身，也不代表所有条目都能直接下载、免费再分发或已经进入 Android。

## 核心字段

| 字段 | 含义 |
|---|---|
| `id` | 稳定机器标识 |
| `topic` | 专题分类 |
| `status` | `integrated`、`verified_not_integrated`、`candidate` |
| `coverage` | 来源覆盖范围及时间描述 |
| `resolution` | 原始数据空间/时间分辨率或产品类型 |
| `value` | 数据表达的量及单位语义 |
| `license` | 来源许可摘要及署名要求 |
| `url` | 权威来源或正式访问入口，必须为 HTTPS |
| `access_mode` | `api`、`official_download`、`ogc_api`、`research_dataset`、`official_catalog` |
| `license_status` | `verified_open`、`verified_restricted`、`unresolved` |
| `estimated_size_bytes` | 经实际测量或可靠来源确认的字节数；未知必须为 `null` |
| `sha256` | 对确切文件版本计算并复核的 64 位 SHA-256；未知为 `null` |
| `checksum_status` | `verified`、`not_published`、`not_measured` |

## 重要约束

- `integrated` 仅表示应用中有对应真实代码，不等于完整全球覆盖。
- `verified_not_integrated` 表示数据源已核验但未完成应用接入。
- `candidate` 表示仍处于研究候选阶段。
- `verified_open` 表示已核验为开放许可；`verified_restricted` 表示许可已知但存在非商业、署名或相同方式共享等限制；`unresolved` 表示仍需确认，不能默认再分发。
- 数据体积和校验和不确定时必须使用 `null`，不能用 0 或虚构哈希。
- URL 指向来源/访问入口，不保证它是直接文件下载链接。
- NoData、真实零值、未覆盖和服务失败必须在数据解释层分别处理。
- 修改目录后运行 `python scripts/check_data_catalog.py` 和 `python -m unittest discover -s scripts -p 'test_*.py' -v`。

## 兼容性

当前版本为 schema v2。增加必填字段或改变枚举时必须同步更新 JSON Schema、校验器、测试、应用解析代码（若已接入）和变更日志。
