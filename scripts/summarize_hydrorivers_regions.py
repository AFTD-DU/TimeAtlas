#!/usr/bin/env python3
"""Aggregate HydroRIVERS regional feature audits into a global coverage matrix."""
import argparse
import json
from pathlib import Path

EXPECTED_REGIONS = ("af", "ar", "as", "au", "eu", "gr", "na", "sa", "si")
REGION_NAMES = {
    "af": "非洲", "ar": "北美洲北极", "as": "中亚与东南亚",
    "au": "澳大利亚与大洋洲", "eu": "欧洲与中东", "gr": "格陵兰",
    "na": "北美洲与加勒比", "sa": "南美洲", "si": "西伯利亚",
}


def summarize(input_dir):
    root = Path(input_dir)
    statuses, basin_statuses, audits, joins = {}, {}, {}, {}
    for path in root.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        code = str(data.get("region") or data.get("region_code") or "").lower()
        if code not in EXPECTED_REGIONS:
            continue
        if path.name.endswith("-basins-status.json"):
            basin_statuses[code] = data
        elif path.name.endswith("-status.json"):
            statuses[code] = data
        elif path.name.endswith("-features.json"):
            audits[code] = data
        elif path.name.endswith("-basins-join.json"):
            joins[code] = data

    regions = []
    for code in EXPECTED_REGIONS:
        status, basin_status, audit, join = statuses.get(code, {}), basin_statuses.get(code, {}), audits.get(code, {}), joins.get(code, {})
        layers = audit.get("layers", [])
        regions.append({
            "code": code, "name": REGION_NAMES[code],
            "download_status": status.get("status", "missing_report"),
            "basins_download_status": basin_status.get("status", "missing_report"),
            "audit_present": bool(audit),
            "valid": audit.get("valid"),
            "layer_count": len(layers),
            "record_count": sum(x.get("record_count", 0) for x in layers),
            "unique_hyriv_ids": sum(x.get("unique_hyriv_ids", 0) for x in layers),
            "invalid_geometries": sum(x.get("invalid_geometries", 0) for x in layers),
            "non_line_geometries": sum(x.get("non_line_geometries", 0) for x in layers),
            "downstream_links_nonzero": sum(x.get("downstream_links_nonzero", 0) for x in layers),
            "downstream_links_resolving_inside_region": sum(x.get("downstream_links_resolving_inside_region", 0) for x in layers),
            "downstream_links_not_in_regional_file": sum(x.get("downstream_links_not_in_regional_file", 0) for x in layers),
            "basin_join_valid": join.get("valid"),
            "basin_feature_count": join.get("basin_feature_count"),
            "river_features_joined": join.get("river_feature_count"),
            "basin_join_matched": join.get("matched_hybas_l12_references", 0),
            "basin_join_unmatched": join.get("unmatched_hybas_l12_references", 0),
            "basin_join_null": join.get("null_hybas_l12_references", 0),
            "errors": audit.get("errors", []),
        })
    downloaded = sum(x["download_status"] == "downloaded" for x in regions)
    valid = sum(x["valid"] is True for x in regions)
    return {
        "expected_region_codes": list(EXPECTED_REGIONS),
        "downloaded_region_count": downloaded,
        "valid_region_count": valid,
        "record_count_total": sum(x["record_count"] for x in regions),
        "unique_hyriv_id_total": sum(x["unique_hyriv_ids"] for x in regions),
        "invalid_geometry_total": sum(x["invalid_geometries"] for x in regions),
        "non_line_geometry_total": sum(x["non_line_geometries"] for x in regions),
        "downstream_links_total": sum(x["downstream_links_nonzero"] for x in regions),
        "downstream_links_local_total": sum(x["downstream_links_resolving_inside_region"] for x in regions),
        "downstream_links_outside_region_total": sum(x["downstream_links_not_in_regional_file"] for x in regions),
        "basin_join_valid_region_count": sum(x["basin_join_valid"] is True for x in regions),
        "basin_join_matched_total": sum(x["basin_join_matched"] for x in regions),
        "basin_join_unmatched_total": sum(x["basin_join_unmatched"] for x in regions),
        "basin_join_null_total": sum(x["basin_join_null"] for x in regions),
        "regions": regions,
        "limitations": [
            "HydroRIVERS source product is global but the nine regional archives are audited independently.",
            "A downstream ID not found inside one regional file may belong to another region; global link resolution requires a merged ID index.",
            "HydroRIVERS excludes small streams below its source inclusion thresholds and is not a complete stream inventory.",
            "This audit does not integrate Android vector tiles or verify positional accuracy against independent observations.",
        ],
    }


def render(report):
    lines = [
        "# HydroRIVERS v1 全球区域覆盖汇总", "",
        f"- 成功下载区域：{report['downloaded_region_count']}/9",
        f"- 要素质量通过区域：{report['valid_region_count']}/9",
        f"- 区域总记录数：{report['record_count_total']:,}",
        f"- 唯一 HYRIV_ID 总数（各区域求和）：{report['unique_hyriv_id_total']:,}",
        f"- 无效几何：{report['invalid_geometry_total']:,}",
        f"- 非线几何：{report['non_line_geometry_total']:,}",
        f"- 非零下游引用：{report['downstream_links_total']:,}",
        f"- 区域内可解析：{report['downstream_links_local_total']:,}",
        f"- 区域文件内未解析：{report['downstream_links_outside_region_total']:,}（可能属于其他区域）",
        f"- HydroBASINS 匹配区域下载成功：{sum(x['basins_download_status'] == 'downloaded' for x in report['regions'])}/9",
        f"- HYBAS_L12 ↔ HYBAS_ID 分区联查通过区域：{report['basin_join_valid_region_count']}/9",
        f"- 流域关联匹配：{report['basin_join_matched_total']:,}；未匹配：{report['basin_join_unmatched_total']:,}；空值：{report['basin_join_null_total']:,}",
        "", "| 区域 | 下载 | 河段质量 | 记录数 | 无效几何 | 非线几何 | 下游未解析 | 流域关联未匹配 |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for x in report["regions"]:
        lines.append(f"| {x['name']} ({x['code']}) | {x['download_status']} | {x['valid']} | {x['record_count']:,} | {x['invalid_geometries']:,} | {x['non_line_geometries']:,} | {x['downstream_links_not_in_regional_file']:,} | {x['basin_join_unmatched']:,} |")
    lines += ["", "## 使用限制", ""] + [f"- {x}" for x in report["limitations"]]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", default="regional-reports")
    parser.add_argument("--output-dir", default="global-summary")
    args = parser.parse_args()
    report = summarize(args.input_dir)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hydrorivers-global-summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "hydrorivers-global-summary.md").write_text(render(report), encoding="utf-8")
    print(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
