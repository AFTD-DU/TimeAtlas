# 全球地理对象统一标识规范

> 状态：模块 01 子任务进行中；规范与构建工具首版已提交。完整注册表尚未发布，须先归档并校验官方输入快照。

## 标识分层

| 对象 | TimeAtlas 标识 | 说明 |
|---|---|---|
| ISO 3166-1 编码对象 | `iso3166-1:<ALPHA-3>` | 识别 ISO 编码对象，不表示主权判断 |
| geoBoundaries 行政边界 | `geoboundaries:<boundaryID>` | 保留来源原始边界 ID |
| 其他来源行政单元 | 后续使用独立来源命名空间 | 不与 geoBoundaries ID 混用 |
| 历史政权/疆域 | 后续使用独立历史实体命名空间 | 不复用现代 ISO 国家代码作为历史政权身份 |

## 语义约束

- ISO 3166-1 是国家/地区编码标准，不是主权国家名单。
- 行政区与 ISO 编码对象的关联只通过明确来源代码映射建立；不根据名称或模糊字符串自动匹配。
- 原始 `boundaryID`、`boundaryISO`、`boundaryType`、`boundaryName`、`boundaryYearRepresented` 和完整源记录均保留。
- 未映射的来源 ISO-3 代码保留并报告，不猜测、不丢弃。
- geoBoundaries `current` 是滚动快照；正式归档必须记录快照标签与输入 SHA-256，不能把 current 冒充固定版本。
- 同一地理对象可以有不同来源几何、有效时期或争议版本；本规范不通过合并几何消除差异。

## 构建

先从 ISO/官方授权渠道取得 ISO 3166-1 CSV，再保存 geoBoundaries gbOpen 元数据 JSON 快照：

```bash
python scripts/build_geographic_id_registry.py \
  --iso-csv /path/to/iso-3166-1.csv \
  --geoboundaries-json /path/to/geoboundaries-gbopen-all.json \
  --snapshot gb90-2027-01-01 \
  --output /path/to/geographic-id-registry.json
```

ISO CSV 至少需包含名称、Alpha-2、Alpha-3、Numeric 字段（支持常见列名变体）。geoBoundaries 输入支持记录数组、单记录对象或 `geoBoundaries[]` 对象。

输出包含来源 SHA-256、生成器版本、ISO 实体、来源级行政区 ID、未映射 ISO-3 列表及质量计数。构建器不会执行名称匹配、主权推断或来源 ID 改写。

## 验证

```bash
python -m unittest scripts.test_build_geographic_id_registry scripts.test_fetch_geoboundaries_metadata -v
python -m json.tool schemas/geographic-id-registry.schema.json >/dev/null
```

## 验收状态

- [x] 定义 ISO 编码对象与来源行政边界的独立命名空间
- [x] 保留原始 geoBoundaries ID 和完整源记录
- [x] 禁止名称模糊匹配和主权推断
- [x] 未映射代码显式报告
- [x] 输入快照 SHA-256 与版本追溯
- [x] 单元测试覆盖重复 ID、缺失 ID、未映射代码和禁止名称匹配
- [ ] 归档并核验正式 ISO 3166-1 CSV 快照
- [x] 新增 geoBoundaries gbOpen 元数据快照归档工具与来源 manifest\n- [ ] 实际抓取并归档 geoBoundaries gbOpen 元数据快照
- [ ] 生成完整机器可读注册表并按 schema 校验
- [ ] 与应用现有国家目录和行政区缓存进行无损映射
- [ ] 跨来源/特殊地区人工抽样验收

工具和规范完成不等于完整注册表已经生成，更不等于模块 01 已验收。
