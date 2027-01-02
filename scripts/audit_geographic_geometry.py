#!/usr/bin/env python3
"""Audit GeoJSON coordinates, feature IDs and geometry quality without modifying input."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


def iter_positions(value):
    """Yield coordinate positions from arbitrarily nested GeoJSON coordinate arrays."""
    if not isinstance(value, (list, tuple)):
        return
    if len(value) >= 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value[:2]):
        yield value
        return
    for child in value:
        yield from iter_positions(child)


def iter_geometry_positions(geometry):
    """Yield positions from ordinary geometries and nested GeometryCollections."""
    if not isinstance(geometry, dict):
        return
    if geometry.get("type") == "GeometryCollection":
        for part in geometry.get("geometries", []):
            yield from iter_geometry_positions(part)
    else:
        yield from iter_positions(geometry.get("coordinates", []))


def audit_geojson(payload, source_crs="EPSG:4326", source_sha256=None):
    try:
        import pyproj
        import shapely
        from pyproj import CRS
        from shapely.geometry import shape
    except ImportError as exc:
        raise RuntimeError("Install audit dependencies with: python -m pip install shapely pyproj") from exc

    crs = CRS.from_user_input(source_crs)
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        raise ValueError("input must be a GeoJSON FeatureCollection")
    features = payload.get("features")
    if not isinstance(features, list):
        raise ValueError("FeatureCollection.features must be an array")

    ids = []
    geometry_types = Counter()
    geometry_states = Counter()
    invalid_examples = []
    coordinate_count = 0
    non_finite_positions = 0
    out_of_range_positions = 0
    antimeridian_candidates = 0
    all_x, all_y = [], []

    for index, feature in enumerate(features):
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            geometry_states["malformed_feature"] += 1
            continue
        feature_id = feature.get("id")
        if feature_id is not None:
            ids.append(str(feature_id))
        geometry = feature.get("geometry")
        if geometry is None:
            geometry_states["null_geometry"] += 1
            continue
        try:
            geom = shape(geometry)
            geometry_types[geom.geom_type] += 1
            if geom.is_empty:
                geometry_states["empty"] += 1
                continue
            if not geom.is_valid:
                geometry_states["invalid_source"] += 1
                if len(invalid_examples) < 20:
                    invalid_examples.append({"feature_index": index, "reason": "shapely_invalid"})
            else:
                geometry_states["valid"] += 1
            positions = list(iter_geometry_positions(geometry))
            if not positions:
                geometry_states["missing_coordinates"] += 1
            xs = []
            for position in positions:
                coordinate_count += 1
                x, y = position[0], position[1]
                if not math.isfinite(float(x)) or not math.isfinite(float(y)):
                    non_finite_positions += 1
                    continue
                xs.append(float(x))
                all_x.append(float(x))
                all_y.append(float(y))
                if crs.is_geographic and (float(y) < -90 or float(y) > 90 or float(x) < -180 or float(x) > 180):
                    out_of_range_positions += 1
            if crs.is_geographic and xs and max(xs) - min(xs) > 180:
                antimeridian_candidates += 1
        except Exception as exc:
            geometry_states["unparseable"] += 1
            if len(invalid_examples) < 20:
                invalid_examples.append({"feature_index": index, "reason": type(exc).__name__})

    duplicate_ids = len(ids) - len(set(ids))
    bounds = None
    if all_x and all_y:
        bounds = [min(all_x), min(all_y), max(all_x), max(all_y)]

    is_wgs84 = crs.to_epsg() == 4326
    warnings = []
    if not is_wgs84:
        warnings.append("GeoJSON coordinates are not declared as WGS 84 / EPSG:4326; RFC 7946 interoperability may be affected.")
    if out_of_range_positions:
        warnings.append("Geographic coordinates exceed longitude/latitude bounds; check CRS and axis order.")
    if antimeridian_candidates:
        warnings.append("Some features span more than 180 degrees in longitude; inspect antimeridian handling before deriving bounding boxes.")

    return {
        "audit_tool": "TimeAtlas Geographic Geometry Audit",
        "audit_tool_version": "1.1.0",
        "dependency_versions": {"shapely": shapely.__version__, "pyproj": pyproj.__version__},
        "source_sha256": source_sha256,
        "source_crs": crs.to_string(),
        "geojson_rfc7946_crs": is_wgs84,
        "feature_count": len(features),
        "coordinate_position_count": coordinate_count,
        "geometry_type_counts": dict(sorted(geometry_types.items())),
        "geometry_state_counts": dict(sorted(geometry_states.items())),
        "feature_id_count": len(ids),
        "duplicate_feature_id_count": duplicate_ids,
        "non_finite_position_count": non_finite_positions,
        "out_of_geographic_bounds_position_count": out_of_range_positions,
        "antimeridian_candidate_feature_count": antimeridian_candidates,
        "coordinate_bounds_xy": bounds,
        "invalid_examples": invalid_examples,
        "warnings": warnings,
        "source_modified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="GeoJSON FeatureCollection path")
    parser.add_argument("--source-crs", default="EPSG:4326", help="Declared source CRS (default: EPSG:4326)")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    source_bytes = args.input.read_bytes()
    payload = json.loads(source_bytes.decode("utf-8"))
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    report = audit_geojson(payload, args.source_crs, source_sha256)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    if report["geometry_state_counts"].get("invalid_source", 0) or report["geometry_state_counts"].get("unparseable", 0):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
