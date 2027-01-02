#!/usr/bin/env python3
"""Audit HydroLAKES pour points against HydroBASINS v1c level-12 polygons.

The source lake geometries are not changed. Invalid basin polygons are repaired
only in-memory for the spatial query and are counted in the report.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

import numpy as np


def normalize_id(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
        if math.isfinite(number) and number.is_integer():
            return str(int(number))
    except (TypeError, ValueError, OverflowError):
        pass
    text = str(value).strip()
    if not text:
        return None
    if text.endswith(".0") and text[:-2].isdigit():
        return text[:-2]
    return text


def finite_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def extract_bundle(archive_path: str, suffix: str, destination: Path) -> Path:
    with zipfile.ZipFile(archive_path) as archive:
        candidates = [n for n in archive.namelist() if n.lower().endswith(suffix.lower())]
        if len(candidates) != 1:
            raise ValueError(f"Expected exactly one {suffix} layer, found {len(candidates)}")
        shp_name = candidates[0]
        stem = str(PurePosixPath(shp_name).with_suffix(""))
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError(f"Unsafe archive member: {name}")
            if str(member.with_suffix("")) != stem or member.suffix.lower() not in {
                ".shp", ".shx", ".dbf", ".prj", ".cpg"
            }:
                continue
            target = destination.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(name) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)
    return destination.joinpath(*PurePosixPath(shp_name).parts)


def polygonal_only(geometry):
    from shapely.geometry import MultiPolygon

    polygons = []

    def visit(part):
        if part.geom_type == "Polygon":
            if not part.is_empty:
                polygons.append(part)
        elif part.geom_type in {"MultiPolygon", "GeometryCollection"}:
            for child in part.geoms:
                visit(child)

    visit(geometry)
    if not polygons:
        return None, 0
    return (polygons[0] if len(polygons) == 1 else MultiPolygon(polygons)), len(polygons)


def query_batch(tree, basin_ids, region_mask_tree, lons, lats, lake_ids):
    from shapely import points

    point_geometries = points(np.asarray(lons, dtype="float64"), np.asarray(lats, dtype="float64"))
    mask_pairs = region_mask_tree.query(point_geometries, predicate="covered_by")
    in_region = np.unique(mask_pairs[0]) if mask_pairs.size else np.asarray([], dtype="int64")
    outside_count = len(lake_ids) - len(in_region)
    if not len(in_region):
        return {
            "bbox_candidate_points": len(lake_ids),
            "within_region_mask": 0,
            "outside_region_mask": outside_count,
            "uniquely_matched": 0,
            "unmatched": 0,
            "ambiguous": 0,
            "referenced_basin_ids": set(),
            "unmatched_samples": [],
            "ambiguous_samples": [],
        }

    regional_points = point_geometries[in_region]
    pairs = tree.query(regional_points, predicate="covered_by")
    counts = np.bincount(pairs[0], minlength=len(in_region)) if pairs.size else np.zeros(len(in_region), dtype="int64")
    unique = counts == 1
    unmatched = counts == 0
    ambiguous = counts > 1
    matched_basin_ids = set()
    for point_index, basin_index in zip(pairs[0], pairs[1]):
        if unique[point_index]:
            matched_basin_ids.add(basin_ids[int(basin_index)])
    regional_lake_ids = [lake_ids[int(i)] for i in in_region]
    unmatched_samples = [regional_lake_ids[i] for i in np.flatnonzero(unmatched)[:10]]
    ambiguous_samples = [regional_lake_ids[i] for i in np.flatnonzero(ambiguous)[:10]]
    return {
        "bbox_candidate_points": len(lake_ids),
        "within_region_mask": len(in_region),
        "outside_region_mask": outside_count,
        "uniquely_matched": int(unique.sum()),
        "unmatched": int(unmatched.sum()),
        "ambiguous": int(ambiguous.sum()),
        "referenced_basin_ids": matched_basin_ids,
        "unmatched_samples": unmatched_samples,
        "ambiguous_samples": ambiguous_samples,
    }

def audit_join(lakes_archive: str, basins_archive: str, region: str, batch_size: int = 10000) -> dict:
    import fiona
    from shapely import STRtree, make_valid
    from shapely.geometry import shape

    report = {
        "dataset": "HydroLAKES v1 pour-point to HydroBASINS v1c L12",
        "region_code": region.lower(),
        "join_method": "HydroLAKES.Pour_long/Pour_lat point-in-polygon against HydroBASINS L12 polygons; no ID equality is assumed",
        "source_lake_archive": Path(lakes_archive).name,
        "source_basin_archive": Path(basins_archive).name,
        "lake_features_scanned": 0,
        "lake_points_missing_or_invalid": 0,
        "lake_points_in_region_bbox": 0,
        "lake_points_within_region_mask": 0,
        "lake_points_outside_region_mask": 0,
        "region_mask_features": 0,
        "invalid_source_region_mask_geometries": 0,
        "region_mask_geometries_repaired_for_query": 0,
        "basin_features": 0,
        "unique_hybas_ids": 0,
        "invalid_source_basin_geometries": 0,
        "basin_geometries_repaired_for_query": 0,
        "basin_geometries_without_polygonal_output": 0,
        "basin_polygon_parts_in_index": 0,
        "uniquely_matched_lake_points": 0,
        "unmatched_lake_points": 0,
        "ambiguous_lake_points": 0,
        "distinct_hybas_ids_referenced": 0,
        "unmatched_hylak_id_samples": [],
        "ambiguous_hylak_id_samples": [],
        "errors": [],
    }

    with tempfile.TemporaryDirectory(prefix="timeatlas-lake-basin-join-") as temp:
        root = Path(temp)
        lake_shp = extract_bundle(lakes_archive, ".shp", root / "lakes")
        basin_shp = extract_bundle(basins_archive, "_lev12_v1c.shp", root / "basins")

        basin_geometries = []
        basin_ids = []
        basin_id_set = set()
        with fiona.open(basin_shp) as basins:
            report["basin_crs"] = basins.crs.to_string() if basins.crs else None
            if not report["basin_crs"] or not any(token in report["basin_crs"].upper() for token in ("4326", "WGS 84")):
                raise ValueError(f"Expected WGS84 HydroBASINS CRS, got {report['basin_crs']!r}")
            bounds = basins.bounds
            report["basin_bounds"] = list(bounds)
            fields = {str(name).upper() for name in basins.schema["properties"]}
            if "HYBAS_ID" not in fields:
                raise ValueError("HydroBASINS L12 is missing HYBAS_ID")
            for feature in basins:
                report["basin_features"] += 1
                props = {str(k).upper(): v for k, v in feature["properties"].items()}
                basin_id = normalize_id(props.get("HYBAS_ID"))
                if basin_id is None:
                    continue
                basin_id_set.add(basin_id)
                geom_value = feature.get("geometry")
                if not geom_value:
                    continue
                geometry = shape(geom_value)
                if not geometry.is_valid:
                    report["invalid_source_basin_geometries"] += 1
                    geometry = make_valid(geometry)
                    report["basin_geometries_repaired_for_query"] += 1
                polygonal, part_count = polygonal_only(geometry)
                if polygonal is None:
                    report["basin_geometries_without_polygonal_output"] += 1
                    continue
                basin_geometries.append(polygonal)
                basin_ids.append(basin_id)
                report["basin_polygon_parts_in_index"] += part_count

        report["unique_hybas_ids"] = len(basin_id_set)
        if not basin_geometries:
            raise ValueError("No polygonal HydroBASINS geometries available for spatial index")
        tree = STRtree(basin_geometries)

        # Use level-1 polygons as the true regional footprint. The level-12
        # layer's rectangular bounds also contain large areas outside the
        # region and must not be used as the match-rate denominator.
        mask_shp = extract_bundle(basins_archive, "_lev01_v1c.shp", root / "basin-mask")
        region_mask_geometries = []
        with fiona.open(mask_shp) as masks:
            mask_crs = masks.crs.to_string() if masks.crs else None
            if not mask_crs or not any(token in mask_crs.upper() for token in ("4326", "WGS 84")):
                raise ValueError(f"Expected WGS84 HydroBASINS L1 CRS, got {mask_crs!r}")
            for feature in masks:
                report["region_mask_features"] += 1
                geom_value = feature.get("geometry")
                if not geom_value:
                    continue
                geometry = shape(geom_value)
                if not geometry.is_valid:
                    report["invalid_source_region_mask_geometries"] += 1
                    geometry = make_valid(geometry)
                    report["region_mask_geometries_repaired_for_query"] += 1
                polygonal, _ = polygonal_only(geometry)
                if polygonal is not None:
                    region_mask_geometries.append(polygonal)
        if not region_mask_geometries:
            raise ValueError("No polygonal HydroBASINS L1 regional mask geometries available")
        region_mask_tree = STRtree(region_mask_geometries)

        total = {"bbox_candidate_points": 0, "within_region_mask": 0, "outside_region_mask": 0, "uniquely_matched": 0, "unmatched": 0, "ambiguous": 0}
        referenced = set()
        with fiona.open(lake_shp) as lakes:
            report["lake_crs"] = lakes.crs.to_string() if lakes.crs else None
            if not report["lake_crs"] or not any(token in report["lake_crs"].upper() for token in ("4326", "WGS 84")):
                raise ValueError(f"Expected WGS84 HydroLAKES CRS, got {report['lake_crs']!r}")
            fields = {str(name).upper() for name in lakes.schema["properties"]}
            required = {"HYLAK_ID", "POUR_LONG", "POUR_LAT"}
            missing = sorted(required - fields)
            if missing:
                raise ValueError(f"HydroLAKES is missing required pour-point fields: {missing}")

            ids, lons, lats = [], [], []

            def flush():
                if not ids:
                    return
                result = query_batch(tree, basin_ids, region_mask_tree, lons, lats, ids)
                for key in ("bbox_candidate_points", "within_region_mask", "outside_region_mask", "uniquely_matched", "unmatched", "ambiguous"):
                    total[key] += result[key]
                referenced.update(result["referenced_basin_ids"])
                if len(report["unmatched_hylak_id_samples"]) < 20:
                    report["unmatched_hylak_id_samples"].extend(result["unmatched_samples"][:20-len(report["unmatched_hylak_id_samples"])])
                if len(report["ambiguous_hylak_id_samples"]) < 20:
                    report["ambiguous_hylak_id_samples"].extend(result["ambiguous_samples"][:20-len(report["ambiguous_hylak_id_samples"])])
                ids.clear()
                lons.clear()
                lats.clear()

            minx, miny, maxx, maxy = bounds
            for feature in lakes:
                report["lake_features_scanned"] += 1
                props = {str(k).upper(): v for k, v in feature["properties"].items()}
                lake_id = normalize_id(props.get("HYLAK_ID"))
                lon = finite_number(props.get("POUR_LONG"))
                lat = finite_number(props.get("POUR_LAT"))
                if lake_id is None or lon is None or lat is None or not (-180 <= lon <= 180 and -90 <= lat <= 90):
                    report["lake_points_missing_or_invalid"] += 1
                    continue
                if minx <= lon <= maxx and miny <= lat <= maxy:
                    report["lake_points_in_region_bbox"] += 1
                    ids.append(lake_id)
                    lons.append(lon)
                    lats.append(lat)
                    if len(ids) >= batch_size:
                        flush()
            flush()

        report["lake_points_within_region_mask"] = total["within_region_mask"]
        report["lake_points_outside_region_mask"] = total["outside_region_mask"]
        report["uniquely_matched_lake_points"] = total["uniquely_matched"]
        report["unmatched_lake_points"] = total["unmatched"]
        report["ambiguous_lake_points"] = total["ambiguous"]
        report["distinct_hybas_ids_referenced"] = len(referenced)
        report["unreferenced_basin_ids_within_region_layer"] = len(basin_id_set - referenced)
        report["match_rate"] = (
            total["uniquely_matched"] / total["within_region_mask"]
            if total["within_region_mask"] else None
        )
        report["quality_passed"] = (
            report["lake_features_scanned"] > 0
            and report["lake_points_missing_or_invalid"] == 0
            and total["within_region_mask"] > 0
            and total["unmatched"] == 0
            and total["ambiguous"] == 0
            and report["basin_geometries_without_polygonal_output"] == 0
        )
        report["valid"] = report["quality_passed"]
        if total["unmatched"]:
            report["errors"].append("One or more pour points inside the HydroBASINS L1 regional mask did not match a HydroBASINS L12 polygon.")
        if total["ambiguous"]:
            report["errors"].append("One or more pour points matched multiple basin polygons, often indicating boundary ambiguity.")
        if report["lake_points_missing_or_invalid"]:
            report["errors"].append("One or more HydroLAKES pour-point coordinates or IDs are missing or invalid.")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lakes_archive")
    parser.add_argument("basins_archive")
    parser.add_argument("--region", required=True)
    parser.add_argument("--batch-size", type=int, default=10000)
    parser.add_argument("--output", default="hydrolakes-hydrobasins-join.json")
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    result = audit_join(args.lakes_archive, args.basins_archive, args.region, args.batch_size)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
