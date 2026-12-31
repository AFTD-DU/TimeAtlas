# 多语言与术语规范

## 当前支持语言

应用界面目前提供八种语言：

| 语言 | Android 资源目录 | 界面语言代码 |
|---|---|---|
| 简体中文 | `values` | `zh-CN` |
| English | `values-en` | `en` |
| Deutsch | `values-de` | `de` |
| Français | `values-fr` | `fr` |
| Español | `values-es` | `es` |
| 日本語 | `values-ja` | `ja` |
| 한국어 | `values-ko` | `ko` |
| Bahasa Melayu（马来语） | `values-ms` | `ms` |

## 翻译原则

1. 地理术语优先采用目标语言的通行学术/地图用语，不逐字硬译。
2. 国家、地区、行政区、城市、聚落、河流、山地等类别要区分，不把行政区误译成自然地理区域。
3. 民族、语言、语系等人文概念避免混为一谈；地图数据中的自称、当地名称和研究分类应保留来源语境。
4. 历史疆域应区分历史政权、文化区域、实际控制范围和现代国界，不把不同概念都翻译成“边界”。
5. 地名优先使用所选语言的常用名称；无法可靠本地化时保留数据源名称，不自行编造译名。
6. 数据集名称、机构名称和引用标题应保留可追溯的原文信息。

## 术语对照（核心界面）

| 中文 | English | Deutsch | Français | Español | 日本語 | 한국어 |
|---|---|---|---|---|---|---|
| 地图图层 | Map layers | Kartenebenen | Couches cartographiques | Capas del mapa | 地図レイヤー | 지도 레이어 |
| 自然地理 | Physical geography | Physische Geografie | Géographie physique | Geografía física | 自然地理 | 자연지리 |
| 人文地理 | Human geography | Humangeografie | Géographie humaine | Geografía humana | 人文地理 | 인문지리 |
| 行政区划 | Administrative divisions | Verwaltungsgliederung | Découpage administratif | Divisiones administrativas | 行政区画 | 행정구역 |
| 历史疆域 | Historical territories | Historische Territorien | Territoires historiques | Territorios históricos | 歴史的領域 | 역사적 영토 |
| 人口密度 | Population density | Bevölkerungsdichte | Densité de population | Densidad de población | 人口密度 | 인구 밀도 |
| 语言族系 | Language families | Sprachfamilien | Familles linguistiques | Familias lingüísticas | 語族 | 어족 |

## 语言选择与数据语言

- 应用界面语言由 AndroidX AppCompat 的应用语言机制管理，并由系统保存。
- 地点搜索向 OpenStreetMap Nominatim 发送当前语言偏好，尽可能返回相应语言的名称。
- 全球底图使用 OpenFreeMap Liberty；地图标签会按当前界面语言优先读取 `name:zh`、`name:de`、`name:fr`、`name:ms` 等本地化字段，并兼容 `name_zh`、`name_de`。缺少译名时回退数据源原名、英文名称或道路编号，不会自行编造翻译。
- geoBoundaries 行政区名称优先读取其数据中实际存在的本地化字段；若只有 `shapeName`，仍显示数据源原名。
- 搜索数据可能缺少某些语言的名称；此时保留数据源提供的可用名称。
- 本版本为首批界面翻译。正式发布前仍应持续进行母语审校，尤其是历史、民族、行政区划和跨地区地理术语。

## 自动化一致性检查

GitHub Actions 在每次 APK 编译前运行 `python scripts/check_locales.py`：

- 检查八种语言资源文件是否存在且 XML 格式有效。
- 检查每种语言的字符串资源键是否与简体中文完全一致。
- 检查同一资源键的格式化占位符（例如 `%1$s`、`%1$d`）是否一致。
- 检查重复的字符串资源键。

该检查只能发现资源结构和占位符问题，不能代替母语审校、术语准确性检查或实际设备布局测试。

## 新增或修改翻译

1. 先更新默认资源 `app/src/main/res/values/strings.xml`。
2. 同步更新其余七种语言目录，保持所有资源键一致。
3. 核对占位符（例如 `%1$s`、`%1$d`）在每种语言中均保留正确类型。
4. 检查长文本在窄屏、字体放大和横屏下的布局。
5. 在更新日志和 README 中记录新增/调整的语言。
6. 本地运行 `python scripts/check_locales.py`，通过后再提交。


## 0.8.1 新增人口查询术语

- 新增人口栅格点位查询、数据年份、查询状态、结果和模型估算免责声明，已同步简体中文、英语、德语、法语、西班牙语、日语、韩语及马来语。
- 新增资源键后，CI 会验证八种语言的键和格式化占位符一致；这不等于母语者审校或小屏实机验收。
- 人口查询结果采用紧凑纵向布局，避免在窄屏将年份选择器和查询按钮挤在同一行；结果文本允许换行。
