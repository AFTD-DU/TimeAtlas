#!/usr/bin/env python3
"""Build a bounded HydroLAKES v1 MVT preview from the official Shapefile ZIP.

This deliberately creates a small Europe pilot, not a global tileset. Source
geometries are never modified; invalid polygons are skipped and counted.
"""
from __future__ import annotations

import argparse
import json
import math
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

WEB_MERCATOR_LIMIT = 20037508.342789244
MAX_LATITUDE = 85.0511287798066
EXTENT = 4096
LAYER_NAME = "hydrolakes"
ATTRIBUTES = ("Hylak_id", "Lake_area", "Shore_len", "Vol_total", "Depth_avg", "Dis_avg")


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[int, int]:
    if zoom < 0 or zoom > 8:
        raise ValueError("zoom must be between 0 and 8")
    n = 1 << zoom
    lat = max(-MAX_LATITUDE, min(MAX_LATITUDE, float(lat)))
    x = math.floor((float(lon) + 180.0) / 360.0 * n)
    radians = math.radians(lat)
    y = math.floor((1.0 - math.asinh(math.tan(radians)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def mercator_tile_bounds(x: int, y: int, zoom: int) -> tuple[float, float, float, float]:
    n = 1 << zoom
    if not (0 <= x < n and 0 <= y < n):
        raise ValueError("tile coordinates outside zoom matrix")
    span = 2.0 * WEB_MERCATOR_LIMIT / n
    min_x = -WEB_MERCATOR_LIMIT + x * span
    max_y = WEB_MERCATOR_LIMIT - y * span
    return min_x, max_y - span, min_x + span, max_y


def tile_range(bounds, zoom: int) -> tuple[int, int, int, int]:
    min_x, min_y, max_x, max_y = bounds
    n = 1 << zoom
    span = 2.0 * WEB_MERCATOR_LIMIT / n
    x0 = max(0, min(n - 1, math.floor((min_x + WEB_MERCATOR_LIMIT) / span)))
    x1 = max(0, min(n - 1, math.floor((max_x - span * 1e-9 + WEB_MERCATOR_LIMIT) / span)))
    y0 = max(0, min(n - 1, math.floor((WEB_MERCATOR_LIMIT - max_y) / span)))
    y1 = max(0, min(n - 1, math.floor((WEB_MERCATOR_LIMIT - (min_y + span * 1e-9)) / span)))
    return x0, y0, x1, y1


def summarize_tile_sizes(sizes: list[int]) -> dict:
    if not sizes:
        return {"tile_bytes_total": 0, "tile_bytes_min": 0, "tile_bytes_max": 0}
    return {
        "tile_bytes_total": sum(sizes),
        "tile_bytes_min": min(sizes),
        "tile_bytes_max": max(sizes),
    }


def summarize_zoom_stats(stats: dict) -> dict:
    return {
        str(zoom): {
            "tile_count": values["tile_count"],
            **summarize_tile_sizes(values["sizes"]),
            "feature_tile_instances": values["feature_tile_instances"],
        }
        for zoom, values in sorted(stats.items())
    }


def clean_properties(properties: dict) -> dict:
    result = {}
    for key in ATTRIBUTES:
        value = properties.get(key)
        if value is None:
            continue
        if isinstance(value, bool):
            result[key] = value
        elif isinstance(value, int):
            result[key] = value
        elif isinstance(value, float):
            if math.isfinite(value):
                result[key] = value
        else:
            try:
                number = float(value)
                if math.isfinite(number):
                    result[key] = int(number) if number.is_integer() else number
            except (TypeError, ValueError, OverflowError):
                text = str(value).strip()
                if text:
                    result[key] = text
    return result


def extract_shapefile(archive_path: Path, destination: Path) -> Path:
    with zipfile.ZipFile(archive_path) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".shp")]
        if len(members) != 1:
            raise ValueError(f"Expected exactly one Shapefile, found {len(members)}")
        shp_name = members[0]
        stem = PurePosixPath(shp_name).with_suffix("")
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError(f"Unsafe archive member: {name}")
            if member.with_suffix("") != stem or member.suffix.lower() not in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
                continue
            target = destination.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
    return destination.joinpath(*PurePosixPath(shp_name).parts)


def build_tiles(archive_path: Path, output_dir: Path, bbox, min_zoom: int, max_zoom: int, max_tile_bytes: int = 2_000_000) -> dict:
    import fiona
    import mapbox_vector_tile
    from pyproj import Transformer
    from shapely.geometry import box, shape
    from shapely.ops import transform

    if min_zoom < 0 or max_zoom < min_zoom or max_zoom > 8:
        raise ValueError("zoom range must be between 0 and 8")
    if max_tile_bytes <= 0:
        raise ValueError("max_tile_bytes must be positive")
    west, south, east, north = bbox
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError("invalid WGS84 bbox")
    output_dir.mkdir(parents=True, exist_ok=True)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
    counts = {"source_features_in_bbox": 0, "invalid_geometries_skipped": 0, "empty_geometries_skipped": 0}
    tile_count = 0
    encoded_features = 0
    tile_sizes = []
    zoom_stats = {z: {"tile_count": 0, "sizes": [], "feature_tile_instances": 0} for z in range(min_zoom, max_zoom + 1)}

    with tempfile.TemporaryDirectory(prefix="timeatlas-hydrolakes-") as temp:
        shp_path = extract_shapefile(archive_path, Path(temp))
        with fiona.open(shp_path) as source:
            crs = source.crs.to_string() if source.crs else ""
            if "4326" not in crs and "WGS 84" not in crs.upper():
                raise ValueError(f"Expected WGS84 source, got {crs!r}")
            fields = set(source.schema["properties"])
            if "Hylak_id" not in fields:
                raise ValueError("HydroLAKES source is missing Hylak_id")
            for zoom in range(min_zoom, max_zoom + 1):
                tile_features = {}
                with fiona.open(shp_path) as layer:
                    for feature in layer.filter(bbox=(west, south, east, north)):
                        counts["source_features_in_bbox"] += int(zoom == min_zoom)
                        raw = feature.get("geometry")
                        if not raw:
                            counts["empty_geometries_skipped"] += int(zoom == min_zoom)
                            continue
                        geometry = shape(raw)
                        if geometry.is_empty:
                            counts["empty_geometries_skipped"] += int(zoom == min_zoom)
                            continue
                        if not geometry.is_valid:
                            counts["invalid_geometries_skipped"] += int(zoom == min_zoom)
                            continue
                        if geometry.geom_type not in ("Polygon", "MultiPolygon"):
                            continue
                        props = clean_properties(dict(feature["properties"]))
                        lake_id = props.get("Hylak_id")
                        if lake_id is None:
                            continue
                        geometry = transform(transformer.transform, geometry)
                        x0, y0, x1, y1 = tile_range(geometry.bounds, zoom)
                        for tx in range(x0, x1 + 1):
                            for ty in range(y0, y1 + 1):
                                bounds = mercator_tile_bounds(tx, ty, zoom)
                                clipped = geometry.intersection(box(*bounds))
                                if clipped.is_empty or clipped.area <= 0:
                                    continue
                                if clipped.geom_type not in ("Polygon", "MultiPolygon"):
                                    continue
                                tolerance = (bounds[2] - bounds[0]) / EXTENT * 1.0
                                clipped = clipped.simplify(tolerance, preserve_topology=True)
                                if clipped.is_empty or clipped.area <= 0:
                                    continue
                                tile_features.setdefault((tx, ty), []).append({
                                    "id": int(lake_id), "geometry": clipped, "properties": props
                                })
                for (tx, ty), features in tile_features.items():
                    payload = mapbox_vector_tile.encode(
                        {"name": LAYER_NAME, "features": features},
                        default_options={"quantize_bounds": mercator_tile_bounds(tx, ty, zoom), "extents": EXTENT},
                    )
                    decoded = mapbox_vector_tile.decode(payload).get(LAYER_NAME, {})
                    feature_count = len(decoded.get("features", []))
                    encoded_features += feature_count
                    target = output_dir / str(zoom) / str(tx) / f"{ty}.pbf"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(payload)
                    tile_size = len(payload)
                    if tile_size > max_tile_bytes:
                        raise ValueError(f"tile {zoom}/{tx}/{ty} is {tile_size} bytes, above max_tile_bytes={max_tile_bytes}; split the region or adjust zoom strategy")
                    tile_sizes.append(tile_size)
                    zoom_stats[zoom]["tile_count"] += 1
                    zoom_stats[zoom]["sizes"].append(tile_size)
                    zoom_stats[zoom]["feature_tile_instances"] += feature_count
                    tile_count += 1

    metadata = {
        "product": "HydroLAKES v1",
        "layer": LAYER_NAME,
        "source_crs": "EPSG:4326",
        "tile_crs": "EPSG:3857 / XYZ",
        "bbox_wgs84": list(bbox),
        "minzoom": min_zoom,
        "maxzoom": max_zoom,
        "extent": EXTENT,
        **counts,
        "tile_count": tile_count,
        "max_tile_bytes_limit": max_tile_bytes,
        "per_zoom": summarize_zoom_stats(zoom_stats),
        **summarize_tile_sizes(tile_sizes),
        "encoded_feature_tile_instances": encoded_features,
        "attributes": list(ATTRIBUTES),
        "attribution": "HydroLAKES v1 / HydroSHEDS; modified by TimeAtlas for regional XYZ vector-tile preview.",
        "license": "CC BY 4.0",
        "citation": "HydroSHEDS / HydroLAKES v1. https://www.hydrosheds.org/products/hydrolakes",
        "limitations": [
            "Bounded Europe pilot only; not a global tileset.",
            "Invalid source geometries are skipped, not repaired or silently altered.",
            "Polygons are clipped and simplified for display; tile geometry is not an analytical source.",
            "Europe pilot only; tiles are not suitable for global analysis.",
            "Source polygons are simplified for visualization and must not be used for area or hydrological analysis.",
            "HydroLAKES v1 is distributed under CC BY 4.0; retain the attribution and citation in metadata."
        ]
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bbox", nargs=4, type=float, default=(-5, 42, 25, 60), metavar=("W", "S", "E", "N"))
    parser.add_argument("--min-zoom", type=int, default=3)
    parser.add_argument("--max-zoom", type=int, default=5)
    parser.add_argument("--max-tile-bytes", type=int, default=2_000_000, help="Fail if any single tile exceeds this byte limit")
    args = parser.parse_args()
    print(json.dumps(build_tiles(args.archive, args.output, args.bbox, args.min_zoom, args.max_zoom, args.max_tile_bytes), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
