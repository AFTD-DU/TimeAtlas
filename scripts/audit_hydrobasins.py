#!/usr/bin/env python3
"""Audit HydroBASINS regional Shapefile geometry, IDs and topology fields."""
from __future__ import annotations

import argparse
import json
import re
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


COORDINATE_BOUNDARY_TOLERANCE_DEGREES = 0.001


def bounds_outside_wgs84(bounds, tolerance=COORDINATE_BOUNDARY_TOLERANCE_DEGREES):
    """Allow tiny floating-point overshoot at the antimeridian/poles without editing source coordinates."""
    min_x, min_y, max_x, max_y = bounds
    return (
        min_x < -180.0 - tolerance or max_x > 180.0 + tolerance
        or min_y < -90.0 - tolerance or max_y > 90.0 + tolerance
    )


def normalize_identifier(value):
    """Normalize DBF numeric/string identifiers without converting nulls to zero."""
    if value is None:
        return None
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not value.is_integer():
            return str(value)
        return str(int(value))
    text = str(value).strip()
    if not text:
        return None
    if re.fullmatch(r"-?\d+\.0+", text):
        return text.split(".", 1)[0]
    return text


def parent_pfaf_code(value):
    code = normalize_identifier(value)
    if not code or not code.isdigit() or len(code) < 2:
        return None
    return code[:-1]


def audit_archive(archive_path: str, region: str = 'unspecified') -> dict:
    import fiona
    from shapely.geometry import shape
    from shapely.validation import explain_validity
    from collections import Counter

    report = {
        "archive": Path(archive_path).name,
        "product": f"HydroBASINS v1c {region.upper()} Standard",
        "region_code": region.lower(),
        "levels": [],
        "errors": [],
        "warnings": [],
        "limitations": [
            "Regional files may omit downstream targets located in another HydroBASINS region.",
            "This audit checks source polygon validity and selected attribute relationships, not hydrological correctness against independent observations."
        ],
    }
    with tempfile.TemporaryDirectory(prefix="timeatlas-hybas-audit-") as temp:
        root = Path(temp)
        with zipfile.ZipFile(archive_path) as archive:
            for name in archive.namelist():
                member = PurePosixPath(name)
                if member.suffix.lower() not in {".shp", ".shx", ".dbf", ".prj", ".cpg", ".sbn", ".sbx", ".xml"}:
                    continue
                target = root.joinpath(*member.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))

        level_files = {}
        for path in root.rglob("*.shp"):
            match = re.search(r"lev(\d{2})", path.stem.lower())
            if match:
                level_files[int(match.group(1))] = path

        if set(level_files) != set(range(1, 13)):
            raise ValueError(f"expected HydroBASINS levels 1-12, found {sorted(level_files)}")

        previous_pfaf_ids = None
        for level in range(1, 13):
            path = level_files[level]
            ids = set()
            pfaf_ids = set()
            next_down = []
            next_sink = []
            main_bas = []
            duplicate_ids = 0
            missing_ids = 0
            duplicate_pfaf = 0
            missing_pfaf = 0
            invalid_geometries = 0
            invalid_reasons = Counter()
            invalid_samples = []
            empty_geometries = 0
            wrong_geometry_types = 0
            out_of_range_bounds = 0
            invalid_level_ids = 0
            out_of_range_samples = []
            invalid_pfaf_lengths = 0
            missing_parent_codes = 0
            nonpositive_area = 0
            count = 0

            with fiona.open(path) as source:
                crs = source.crs.to_string() if source.crs else ""
                for feature in source:
                    count += 1
                    properties = feature.get("properties") or {}
                    basin_id = normalize_identifier(properties.get("HYBAS_ID"))
                    if basin_id is None:
                        missing_ids += 1
                    else:
                        if basin_id in ids:
                            duplicate_ids += 1
                        ids.add(basin_id)
                        if len(basin_id) != 10 or not basin_id.isdigit() or basin_id[1:3] != f"{level:02d}":
                            invalid_level_ids += 1

                    pfaf = normalize_identifier(properties.get("PFAF_ID"))
                    if pfaf is None:
                        missing_pfaf += 1
                    else:
                        if pfaf in pfaf_ids:
                            duplicate_pfaf += 1
                        pfaf_ids.add(pfaf)
                        if not pfaf.isdigit() or len(pfaf) != level:
                            invalid_pfaf_lengths += 1
                        if level > 1:
                            parent = parent_pfaf_code(pfaf)
                            if previous_pfaf_ids is not None and parent not in previous_pfaf_ids:
                                missing_parent_codes += 1

                    for field, collection in (("NEXT_DOWN", next_down), ("NEXT_SINK", next_sink), ("MAIN_BAS", main_bas)):
                        value = normalize_identifier(properties.get(field))
                        if value not in (None, "0"):
                            collection.append(value)

                    area = properties.get("SUB_AREA")
                    try:
                        if area is None or float(area) <= 0:
                            nonpositive_area += 1
                    except (TypeError, ValueError):
                        nonpositive_area += 1

                    geometry_data = feature.get("geometry")
                    if geometry_data is None:
                        empty_geometries += 1
                        continue
                    geometry = shape(geometry_data)
                    if geometry.is_empty:
                        empty_geometries += 1
                        continue
                    if geometry.geom_type not in ("Polygon", "MultiPolygon"):
                        wrong_geometry_types += 1
                        continue
                    if not geometry.is_valid:
                        invalid_geometries += 1
                        reason = explain_validity(geometry)
                        invalid_reasons[reason.split("[", 1)[0]] += 1
                        if len(invalid_samples) < 5:
                            invalid_samples.append({"hybas_id": basin_id, "reason": reason})
                    min_x, min_y, max_x, max_y = geometry.bounds
                    if bounds_outside_wgs84((min_x, min_y, max_x, max_y)):
                        out_of_range_bounds += 1
                        if len(out_of_range_samples) < 10:
                            out_of_range_samples.append({"hybas_id": basin_id, "bounds": [min_x, min_y, max_x, max_y]})

            downstream_missing = sum(value not in ids for value in next_down)
            sink_missing = sum(value not in ids for value in next_sink)
            main_basin_missing = sum(value not in ids for value in main_bas)
            result = {
                "level": level,
                "shapefile": path.name,
                "feature_count": count,
                "unique_hybas_ids": len(ids),
                "duplicate_hybas_ids": duplicate_ids,
                "missing_hybas_ids": missing_ids,
                "invalid_level_encoded_ids": invalid_level_ids,
                "unique_pfaf_ids": len(pfaf_ids),
                "duplicate_pfaf_ids": duplicate_pfaf,
                "missing_pfaf_ids": missing_pfaf,
                "invalid_pfaf_code_lengths": invalid_pfaf_lengths,
                "missing_parent_pfaf_codes": missing_parent_codes,
                "invalid_geometries": invalid_geometries,
                "invalid_geometry_reason_counts": dict(invalid_reasons),
                "invalid_geometry_samples": invalid_samples,
                "geometry_validity_rate": round((count - invalid_geometries) / count, 6) if count else 0,
                "empty_geometries": empty_geometries,
                "wrong_geometry_types": wrong_geometry_types,
                "out_of_range_bounds": out_of_range_bounds,
                "out_of_range_samples": out_of_range_samples,
                "nonpositive_sub_area": nonpositive_area,
                "next_down_references": len(next_down),
                "next_down_unresolved_in_region_file": downstream_missing,
                "next_sink_references": len(next_sink),
                "next_sink_unresolved_in_region_file": sink_missing,
                "main_basin_references": len(main_bas),
                "main_basin_unresolved_in_region_file": main_basin_missing,
                "crs": crs,
            }
            report["levels"].append(result)
            if (
                duplicate_ids or missing_ids or invalid_level_ids or duplicate_pfaf or missing_pfaf
                or invalid_pfaf_lengths or missing_parent_codes or empty_geometries
                or wrong_geometry_types or out_of_range_bounds
            ):
                report["errors"].append(f"level {level}: one or more structural/ID/Pfafstetter invariants failed")
            if invalid_geometries:
                report["warnings"].append(f"level {level}: {invalid_geometries} source polygons fail Shapely validity checks; do not silently repair source geometry")
            if nonpositive_area:
                report["warnings"].append(f"level {level}: {nonpositive_area} records have nonpositive SUB_AREA")
            previous_pfaf_ids = pfaf_ids

    report["total_features_across_nested_levels"] = sum(item["feature_count"] for item in report["levels"])
    report["finest_level_features"] = report["levels"][-1]["feature_count"]
    report["geometry_valid"] = all(item["invalid_geometries"] == 0 for item in report["levels"])
    report["valid"] = not report["errors"] and len(report["levels"]) == 12
    report["validity_semantics"] = "valid indicates structural, ID and Pfafstetter checks; geometry_valid separately indicates zero invalid source polygons. Geometry warnings are preserved and do not silently fail the structural audit."
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="official HydroBASINS regional Shapefile ZIP")
    parser.add_argument("--output", default="hydrobasins-audit.json")
    parser.add_argument("--region", default="unspecified", help="HydroBASINS region code: af/ar/as/au/eu/gr/na/sa/si")
    args = parser.parse_args()
    try:
        report = audit_archive(args.archive, args.region)
    except Exception as exc:
        report = {"valid": False, "errors": [f"{type(exc).__name__}: {exc}"]}
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("valid") else 1


if __name__ == "__main__":
    raise SystemExit(main())
