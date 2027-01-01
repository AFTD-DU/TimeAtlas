#!/usr/bin/env python3
"""Aggregate per-region HydroBASINS validation reports into a global coverage matrix."""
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
    statuses, audits = {}, {}
    for path in root.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        code = str(data.get("region") or data.get("region_code") or "").lower()
        if code not in EXPECTED_REGIONS:
            continue
        if path.name.endswith("-status.json"):
            statuses[code] = data
        elif path.name.endswith("-audit.json"):
            audits[code] = data

    regions = []
    for code in EXPECTED_REGIONS:
        status = statuses.get(code, {})
        audit = audits.get(code, {})
        levels = sorted(audit.get("levels", []), key=lambda x: x.get("level", 0))
        finest = next((x for x in reversed(levels) if x.get("level") == 12), {})
        invalid_all = sum(x.get("invalid_geometries", 0) for x in levels)
        invalid_finest = finest.get("invalid_geometries", 0)
        out_of_range = sum(x.get("out_of_range_bounds", 0) for x in levels)
        regions.append({
            "code": code, "name": REGION_NAMES[code],
            "download_status": status.get("status", "missing_report"),
            "audit_present": bool(audit),
            "structural_valid": audit.get("valid"),
            "geometry_valid": audit.get("geometry_valid"),
            "level_count": len(levels),
            "finest_level_features": finest.get("feature_count"),
            "nested_level_features": audit.get("total_features_across_nested_levels"),
            "invalid_geometry_l12": invalid_finest,
            "invalid_geometry_nested": invalid_all,
            "out_of_range_bounds_nested": out_of_range,
            "errors": audit.get("errors", []),
            "warnings": audit.get("warnings", []),
        })

    downloaded = sum(r["download_status"] == "downloaded" for r in regions)
    structural_pass = sum(r["structural_valid"] is True for r in regions)
    geometry_pass = sum(r["geometry_valid"] is True for r in regions)
    l12_total = sum(r["finest_level_features"] or 0 for r in regions)
    nested_total = sum(r["nested_level_features"] or 0 for r in regions)
    invalid_l12_total = sum(r["invalid_geometry_l12"] or 0 for r in regions)
    report = {
        "expected_region_codes": list(EXPECTED_REGIONS),
        "downloaded_region_count": downloaded,
        "structural_pass_region_count": structural_pass,
        "geometry_valid_region_count": geometry_pass,
        "l12_feature_total": l12_total,
        "nested_level_feature_total": nested_total,
        "invalid_geometry_l12_total": invalid_l12_total,
        "invalid_geometry_l12_rate": invalid_l12_total / l12_total if l12_total else None,
        "regions": regions,
        "limitations": [
            "HydroBASINS excludes Antarctica.",
            "Nested levels are hierarchical representations and must not be summed as unique basins.",
            "Regional NEXT_DOWN/NEXT_SINK/MAIN_BAS references may point into another regional file; cross-region resolution requires a merged audit.",
            "Source geometry validity is reported without silently repairing source polygons.",
        ],
    }
    return report


def render(report):
    lines = [
        "# HydroBASINS v1c 全球区域覆盖汇总", "",
        f"- 成功下载区域：{report['downloaded_region_count']}/9",
        f"- 结构/ID/Pfafstetter 检查通过区域：{report['structural_pass_region_count']}/9",
        f"- 几何零无效区域：{report['geometry_valid_region_count']}/9",
        f"- L12 要素总数：{report['l12_feature_total']:,}",
        f"- L12 无效几何：{report['invalid_geometry_l12_total']:,}（{(report['invalid_geometry_l12_rate'] or 0)*100:.3f}%）",
        f"- 跨 1—12 级嵌套记录总数：{report['nested_level_feature_total']:,}（不可视为独立流域数）",
        "", "| 区域 | 下载 | 结构检查 | 几何有效 | L12 要素 | L12 无效几何 | 越界记录（跨层级） |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    for r in report["regions"]:
        lines.append(
            f"| {r['name']} ({r['code']}) | {r['download_status']} | "
            f"{r['structural_valid']} | {r['geometry_valid']} | "
            f"{r['finest_level_features'] or 0:,} | {r['invalid_geometry_l12'] or 0:,} | "
            f"{r['out_of_range_bounds_nested']:,} |"
        )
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
    (out / "hydrobasins-global-summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "hydrobasins-global-summary.md").write_text(render(report), encoding="utf-8")
    print(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
