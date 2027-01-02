#!/usr/bin/env python3
"""Aggregate per-region HydroLAKES pour-point / HydroBASINS L12 audit reports.

The summary distinguishes missing/download-failed/quality-failed regions and
never treats a partial regional run as a global pass.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

REGIONS = ("af", "ar", "as", "au", "eu", "gr", "na", "sa", "si")
COUNT_FIELDS = (
    "lake_features_scanned",
    "lake_points_missing_or_invalid",
    "lake_points_in_region_bbox",
    "lake_points_within_region_mask",
    "lake_points_outside_region_mask",
    "uniquely_matched_lake_points",
    "unmatched_lake_points",
    "ambiguous_lake_points",
)


def load_region_report(directory: Path, region: str) -> dict:
    report_path = directory / f"hydrolakes-{region}-hydrobasins-join.json"
    status_path = directory / f"hydrolakes-{region}-join-status.json"
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return {"region": region, "status": "invalid_report", "error": str(exc)}
        if str(report.get("region_code", "")).lower() != region:
            return {"region": region, "status": "region_mismatch", "reported_region": report.get("region_code")}
        return {
            "region": region,
            "status": "passed" if report.get("valid") is True else "quality_failed",
            "valid": report.get("valid") is True,
            "report_file": report_path.name,
            "counts": {key: int(report.get(key, 0) or 0) for key in COUNT_FIELDS},
            "match_rate": report.get("match_rate"),
            "distinct_hybas_ids_referenced": int(report.get("distinct_hybas_ids_referenced", 0) or 0),
            "unreferenced_basin_ids_within_region_layer": int(report.get("unreferenced_basin_ids_within_region_layer", 0) or 0),
            "errors": report.get("errors", []),
        }
    if status_path.is_file():
        try:
            status = json.loads(status_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return {"region": region, "status": "invalid_status", "error": str(exc)}
        return {
            "region": region,
            "status": str(status.get("status", "unknown")),
            "source_url": status.get("source_url"),
            "error": status.get("error"),
        }
    return {"region": region, "status": "missing_report"}


def summarize(directory: str | Path, expected_regions: list[str] | tuple[str, ...] = REGIONS) -> dict:
    root = Path(directory)
    expected = tuple(dict.fromkeys(str(region).lower() for region in expected_regions))
    invalid_regions = sorted(set(expected) - set(REGIONS))
    if not expected or invalid_regions:
        raise ValueError(f"Expected regions must be a non-empty subset of {REGIONS}; invalid={invalid_regions}")
    regions = [load_region_report(root, region) for region in expected]
    totals = {key: sum(item.get("counts", {}).get(key, 0) for item in regions) for key in COUNT_FIELDS}
    within = totals["lake_points_within_region_mask"]
    matched = totals["uniquely_matched_lake_points"]
    statuses = {item["region"]: item["status"] for item in regions}
    all_selected_passed = all(status == "passed" for status in statuses.values())
    all_present = all(status not in {"missing_report", "download_failed", "audit_failed", "invalid_report", "invalid_status", "region_mismatch"} for status in statuses.values())
    is_global_scope = set(expected) == set(REGIONS)
    return {
        "dataset": "HydroLAKES v1 pour-point to HydroBASINS v1c L12",
        "expected_regions": list(expected),
        "scope": "global_nine_region" if set(expected) == set(REGIONS) else "selected_regions",
        "region_count": len(expected),
        "regions_present": sum(status not in {"missing_report", "download_failed", "audit_failed", "invalid_report", "invalid_status", "region_mismatch"} for status in statuses.values()),
        "regions_passed": sum(status == "passed" for status in statuses.values()),
        "regions_failed_or_incomplete": {key: value for key, value in statuses.items() if value != "passed"},
        "all_expected_regions_present": all_present,
        "global_coverage_complete": is_global_scope and all_present,
        "all_selected_regions_passed": all_selected_passed,
        "all_regions_passed": is_global_scope and all_present and all_selected_passed,
        "counts": totals,
        "aggregate_match_rate": matched / within if within else None,
        "sum_of_region_distinct_hybas_ids_referenced": sum(item.get("distinct_hybas_ids_referenced", 0) for item in regions),
        "note": "The distinct HydroBASINS ID total is a sum of per-region counts, not a deduplicated global count. A partial or failed region never qualifies as a global pass.",
        "regions": regions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_directory")
    parser.add_argument("--regions", nargs="+", choices=REGIONS, default=list(REGIONS))
    parser.add_argument("--output", default="hydrolakes-hydrobasins-global-summary.json")
    args = parser.parse_args()
    report = summarize(args.report_directory, args.regions)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    Path(args.output).write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["all_selected_regions_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
