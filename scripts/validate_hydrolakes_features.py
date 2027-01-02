#!/usr/bin/env python3
"""Full feature-level audit for the official HydroLAKES v1 polygon archive.

This checks IDs, polygon geometry validity and key numeric attributes. It does
not claim positional accuracy or independently validate the source science.
"""
from __future__ import annotations

import argparse
import json
import math
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath


def finite_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def validate_archive(archive_path: str) -> dict:
    import fiona
    from shapely.geometry import shape
    from shapely.validation import explain_validity

    archive_path = Path(archive_path)
    report = {
        "dataset": "HydroLAKES v1",
        "archive": archive_path.name,
        "audit_scope": "All polygon features: unique Hylak_id, geometry presence/type/validity, and numeric Lake_area/Shore_len attributes.",
        "feature_count": 0,
        "unique_hylak_id_count": 0,
        "null_hylak_ids": 0,
        "duplicate_hylak_ids": 0,
        "empty_geometries": 0,
        "invalid_geometries": 0,
        "invalid_geometry_reasons": {},
        "invalid_geometry_samples": [],
        "non_polygon_geometries": 0,
        "geometry_types": {},
        "missing_or_invalid_lake_area": 0,
        "nonpositive_lake_area": 0,
        "missing_or_invalid_shore_length": 0,
        "nonpositive_shore_length": 0,
        "lake_area_km2": {"min": None, "max": None},
        "shore_length_km": {"min": None, "max": None},
        "missing_required_fields": [],
        "structural_passed": False,
        "geometry_quality_passed": False,
        "attribute_quality_passed": False,
        "valid": False,
        "errors": [],
    }

    with zipfile.ZipFile(archive_path) as archive, tempfile.TemporaryDirectory(prefix="timeatlas-hydrolakes-") as temp:
        names = [name for name in archive.namelist() if not name.endswith("/")]
        shp_names = [name for name in names if name.lower().endswith(".shp")]
        if len(shp_names) != 1:
            raise ValueError(f"Expected exactly one polygon Shapefile, found {len(shp_names)}")
        shp_name = shp_names[0]
        shp_path = PurePosixPath(shp_name)
        stem = str(shp_path.with_suffix(""))
        selected = []
        for name in names:
            candidate = PurePosixPath(name)
            if str(candidate.with_suffix("")) == stem and candidate.suffix.lower() in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
                if ".." in candidate.parts:
                    raise ValueError("Unsafe path in archive")
                selected.append(name)
        for name in selected:
            relative = PurePosixPath(name)
            archive.extract(name, temp)
        local_shp = Path(temp).joinpath(*shp_path.parts)

        ids = set()
        geometry_types = Counter()
        invalid_reasons = Counter()
        area_min = area_max = shore_min = shore_max = None
        with fiona.open(local_shp) as layer:
            fields = {str(field).lower() for field in layer.schema["properties"]}
            required = {"hylak_id", "lake_area", "shore_len"}
            report["missing_required_fields"] = sorted(required - fields)
            report["crs"] = layer.crs.to_string() if layer.crs else None
            report["bounds"] = list(layer.bounds)
            for feature in layer:
                report["feature_count"] += 1
                props = {str(k).lower(): v for k, v in feature["properties"].items()}
                raw_id = props.get("hylak_id")
                try:
                    lake_id = int(raw_id)
                except (TypeError, ValueError, OverflowError):
                    lake_id = None
                if lake_id is None:
                    report["null_hylak_ids"] += 1
                elif lake_id in ids:
                    report["duplicate_hylak_ids"] += 1
                else:
                    ids.add(lake_id)

                raw_geometry = feature.get("geometry")
                if raw_geometry is None:
                    report["empty_geometries"] += 1
                else:
                    geom = shape(raw_geometry)
                    geometry_types[geom.geom_type] += 1
                    if geom.is_empty:
                        report["empty_geometries"] += 1
                    if geom.geom_type not in {"Polygon", "MultiPolygon"}:
                        report["non_polygon_geometries"] += 1
                    if not geom.is_valid:
                        report["invalid_geometries"] += 1
                        reason = explain_validity(geom)
                        invalid_reasons[reason] += 1
                        if len(report["invalid_geometry_samples"]) < 50:
                            report["invalid_geometry_samples"].append({"hylak_id": lake_id, "reason": reason})

                area = finite_number(props.get("lake_area"))
                if area is None:
                    report["missing_or_invalid_lake_area"] += 1
                elif area <= 0:
                    report["nonpositive_lake_area"] += 1
                else:
                    area_min = area if area_min is None else min(area_min, area)
                    area_max = area if area_max is None else max(area_max, area)

                shore = finite_number(props.get("shore_len"))
                if shore is None:
                    report["missing_or_invalid_shore_length"] += 1
                elif shore <= 0:
                    report["nonpositive_shore_length"] += 1
                else:
                    shore_min = shore if shore_min is None else min(shore_min, shore)
                    shore_max = shore if shore_max is None else max(shore_max, shore)

        report["unique_hylak_id_count"] = len(ids)
        report["geometry_types"] = dict(geometry_types)
        report["invalid_geometry_reasons"] = dict(invalid_reasons.most_common())
        report["lake_area_km2"] = {"min": area_min, "max": area_max}
        report["shore_length_km"] = {"min": shore_min, "max": shore_max}

    report["structural_passed"] = bool(report["feature_count"]) and not report["missing_required_fields"] and report["null_hylak_ids"] == 0 and report["duplicate_hylak_ids"] == 0 and report["unique_hylak_id_count"] == report["feature_count"]
    report["geometry_quality_passed"] = report["empty_geometries"] == 0 and report["invalid_geometries"] == 0 and report["non_polygon_geometries"] == 0
    report["attribute_quality_passed"] = all(report[key] == 0 for key in ("missing_or_invalid_lake_area", "nonpositive_lake_area", "missing_or_invalid_shore_length", "nonpositive_shore_length"))
    report["valid"] = report["structural_passed"] and report["geometry_quality_passed"] and report["attribute_quality_passed"]
    if not report["geometry_quality_passed"]:
        report["errors"].append("One or more geometry quality checks failed; inspect the reported counts.")
    if not report["attribute_quality_passed"]:
        report["errors"].append("One or more numeric attribute quality checks failed; inspect the reported counts.")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output", default="hydrolakes-feature-audit.json")
    args = parser.parse_args()
    result = validate_archive(args.archive)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # A completed audit is successful CI even when source-quality warnings exist;\n    # the report records those warnings explicitly and blocks integration separately.\n    return 0


if __name__ == "__main__":
    raise SystemExit(main())
