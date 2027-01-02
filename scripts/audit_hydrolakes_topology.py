#!/usr/bin/env python3
"""Audit repaired HydroLAKES invalid polygons against nearby valid lake polygons.

The source archive is read-only. Invalid lake polygons are repaired in memory
for diagnostic comparison only; no source geometry is replaced.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from shapely import STRtree, make_valid
from shapely.geometry import MultiPolygon, shape


def extract_shapefile(archive_path: str | Path, destination: Path) -> Path:
    with zipfile.ZipFile(archive_path) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".shp")]
        if len(members) != 1:
            raise ValueError(f"Expected exactly one Shapefile, found {len(members)}")
        shp_name = members[0]
        stem = str(PurePosixPath(shp_name).with_suffix(""))
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError(f"Unsafe archive member: {name}")
            if str(member.with_suffix("")) != stem or member.suffix.lower() not in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
                continue
            target = destination.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(name) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
    return destination.joinpath(*PurePosixPath(shp_name).parts)


def polygonal_only(geometry):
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
        return None
    return polygons[0] if len(polygons) == 1 else MultiPolygon(polygons)


def finite_nonnegative(value: float) -> bool:
    return math.isfinite(value) and value >= 0


def audit_topology(archive_path: str | Path) -> dict:
    import fiona

    report = {
        "dataset": "HydroLAKES v1",
        "audit": "make_valid preview topology against source-valid neighboring lake polygons",
        "source_geometry_mutated": False,
        "features_scanned": 0,
        "invalid_source_candidates": 0,
        "repair_candidates_without_polygonal_output": 0,
        "valid_neighbor_intersections": 0,
        "positive_area_overlap_pairs": 0,
        "topology_errors": 0,
        "invalid_neighbor_features_skipped": 0,
        "candidates_with_positive_area_overlap": 0,
        "candidates_with_neighbor_intersections": 0,
        "max_overlap_fraction_of_repaired_candidate": 0.0,
        "max_overlap_fraction_of_valid_neighbor": 0.0,
        "max_overlap_area_degrees_squared": 0.0,
        "candidate_candidate_overlap_pairs": 0,
        "candidate_samples": [],
        "largest_overlap_samples": [],
        "errors": [],
        "interpretation": "Intersections with zero planar area may be shared boundaries/touches. Positive-area overlap is a review flag, not proof of an error. Fractions use EPSG:4326 planar degree-squared areas for relative screening, not physical area.",
    }

    with tempfile.TemporaryDirectory(prefix="timeatlas-hydrolakes-topology-") as temp:
        shp_path = extract_shapefile(archive_path, Path(temp) / "lakes")
        candidates = []
        with fiona.open(shp_path) as layer:
            report["crs"] = layer.crs.to_string() if layer.crs else None
            if not report["crs"] or not any(token in report["crs"].upper() for token in ("4326", "WGS 84")):
                raise ValueError(f"Expected WGS84 HydroLAKES CRS, got {report['crs']!r}")
            fields = {str(key).lower() for key in layer.schema["properties"]}
            if not {"hylak_id"}.issubset(fields):
                raise ValueError("HydroLAKES is missing hylak_id")
            for feature in layer:
                report["features_scanned"] += 1
                raw = feature.get("geometry")
                if not raw:
                    continue
                geometry = shape(raw)
                if geometry.is_valid:
                    continue
                report["invalid_source_candidates"] += 1
                props = {str(key).lower(): value for key, value in feature["properties"].items()}
                lake_id = str(props.get("hylak_id"))
                repaired = polygonal_only(make_valid(geometry))
                if repaired is None or repaired.is_empty or not repaired.is_valid:
                    report["repair_candidates_without_polygonal_output"] += 1
                    continue
                candidates.append({"id": lake_id, "geometry": repaired, "area": float(repaired.area), "neighbors": 0, "overlaps": 0, "max_candidate_fraction": 0.0, "max_neighbor_fraction": 0.0})

        if not candidates:
            report["errors"].append("No valid polygonal repair candidates were available")
            return report

        candidate_geometries = [item["geometry"] for item in candidates]
        tree = STRtree(candidate_geometries)
        candidate_ids = [item["id"] for item in candidates]
        candidate_id_to_index = {lake_id: index for index, lake_id in enumerate(candidate_ids)}

        # Detect overlap between independently repaired invalid candidates.
        for left_index, left in enumerate(candidate_geometries):
            for right_index in tree.query(left, predicate="intersects"):
                right_index = int(right_index)
                if right_index <= left_index:
                    continue
                intersection_area = float(left.intersection(candidate_geometries[right_index]).area)
                if intersection_area > 0:
                    report["candidate_candidate_overlap_pairs"] += 1

        # Stream the 1.4M source features; retain only 770 repair candidates in memory.
        with fiona.open(shp_path) as layer:
            for feature in layer:
                raw = feature.get("geometry")
                if not raw:
                    continue
                geometry = shape(raw)
                if not geometry.is_valid:
                    report["invalid_neighbor_features_skipped"] += 1
                    continue
                props = {str(key).lower(): value for key, value in feature["properties"].items()}
                neighbor_id = str(props.get("hylak_id"))
                hits = tree.query(geometry, predicate="intersects")
                for raw_index in hits:
                    index = int(raw_index)
                    if candidate_ids[index] == neighbor_id:
                        continue
                    candidate = candidates[index]
                    try:
                        intersection_area = float(candidate["geometry"].intersection(geometry).area)
                    except Exception as exc:
                        report["topology_errors"] += 1
                        if len(report["errors"]) < 20:
                            report["errors"].append(f"Intersection failed for candidate {candidate['id']} and neighbor {neighbor_id}: {exc}")
                        continue
                    candidate["neighbors"] += 1
                    report["valid_neighbor_intersections"] += 1
                    if intersection_area <= 0:
                        continue
                    neighbor_area = float(geometry.area)
                    candidate_area = candidate["area"]
                    candidate_fraction = intersection_area / candidate_area if candidate_area > 0 else 0.0
                    neighbor_fraction = intersection_area / neighbor_area if neighbor_area > 0 else 0.0
                    if not finite_nonnegative(candidate_fraction) or not finite_nonnegative(neighbor_fraction):
                        report["topology_errors"] += 1
                        continue
                    candidate["overlaps"] += 1
                    candidate["max_candidate_fraction"] = max(candidate["max_candidate_fraction"], candidate_fraction)
                    candidate["max_neighbor_fraction"] = max(candidate["max_neighbor_fraction"], neighbor_fraction)
                    report["positive_area_overlap_pairs"] += 1
                    report["max_overlap_fraction_of_repaired_candidate"] = max(report["max_overlap_fraction_of_repaired_candidate"], candidate_fraction)
                    report["max_overlap_fraction_of_valid_neighbor"] = max(report["max_overlap_fraction_of_valid_neighbor"], neighbor_fraction)
                    report["max_overlap_area_degrees_squared"] = max(report["max_overlap_area_degrees_squared"], intersection_area)
                    report["largest_overlap_samples"].append({
                        "invalid_hylak_id": candidate["id"],
                        "valid_neighbor_hylak_id": neighbor_id,
                        "intersection_area_degrees_squared": intersection_area,
                        "fraction_of_repaired_candidate": candidate_fraction,
                        "fraction_of_valid_neighbor": neighbor_fraction,
                    })

        report["candidates_with_positive_area_overlap"] = sum(item["overlaps"] > 0 for item in candidates)
        report["candidates_with_neighbor_intersections"] = sum(item["neighbors"] > 0 for item in candidates)
        report["candidate_samples"] = [
            {"hylak_id": item["id"], "valid_neighbor_intersections": item["neighbors"], "positive_area_overlaps": item["overlaps"]}
            for item in candidates[:50]
        ]
        report["largest_overlap_samples"] = sorted(
            report["largest_overlap_samples"],
            key=lambda item: item["intersection_area_degrees_squared"],
            reverse=True,
        )[:50]
        report["candidate_count_matches_invalid_source_count"] = (
            len(candidates) + report["repair_candidates_without_polygonal_output"] == report["invalid_source_candidates"]
        )
        report["audit_completed"] = report["topology_errors"] == 0 and report["candidate_count_matches_invalid_source_count"]
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output", default="hydrolakes-topology-audit.json")
    args = parser.parse_args()
    report = audit_topology(args.archive)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("audit_completed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
