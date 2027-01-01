#!/usr/bin/env python3
"""Build a bounded HydroRIVERS regional MVT preview from an official Shapefile ZIP.

The output is a small validation prototype, not a global HydroRIVERS tileset.
"""
import argparse
import json
import math
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

WEB_MERCATOR_LIMIT = 20037508.342789244
MAX_LATITUDE = 85.0511287798066
EXTENT = 4096
LAYER_NAME = "hydrorivers"
ATTRIBUTES = (
    "HYRIV_ID", "NEXT_DOWN", "MAIN_RIV", "HYBAS_L12",
    "LENGTH_KM", "DIST_DN_KM", "DIST_UP_KM",
    "CATCH_SKM", "UPLAND_SKM", "ENDORHEIC",
    "DIS_AV_CMS", "ORD_STRA", "ORD_CLAS", "ORD_FLOW",
)
ATTRIBUTE_DEFINITIONS = {
    "HYRIV_ID": {"description": "Unique identifier for each river reach", "unit": None},
    "NEXT_DOWN": {"description": "HYRIV_ID of the next downstream line segment; 0 means no downstream connection", "unit": None},
    "MAIN_RIV": {"description": "HYRIV_ID of the most downstream reach of the connected river basin", "unit": None},
    "HYBAS_L12": {"description": "HYBAS_ID of the corresponding HydroBASINS level-12 sub-basin", "unit": None},
    "LENGTH_KM": {"description": "Length of the river reach segment", "unit": "km"},
    "DIST_DN_KM": {"description": "Distance from the reach outlet to the final downstream location", "unit": "km"},
    "DIST_UP_KM": {"description": "Distance from the reach outlet to the furthest upstream point", "unit": "km"},
    "CATCH_SKM": {"description": "Catchment area contributing directly to this reach", "unit": "km2"},
    "UPLAND_SKM": {"description": "Total directly connected upstream area to the reach pour point", "unit": "km2"},
    "ENDORHEIC": {"description": "Indicator for endorheic inland basins without surface flow connection to the ocean; 0=no, 1=yes", "unit": None},
    "DIS_AV_CMS": {"description": "Average long-term (1971-2000) discharge estimate for the river reach", "unit": "m3/s"},
    "ORD_STRA": {"description": "Strahler river order", "unit": None},
    "ORD_CLAS": {"description": "Classical river order; identifies tributary hierarchy and backbone rivers", "unit": None},
    "ORD_FLOW": {"description": "Logarithmic river-flow size class", "unit": None},
}

def lonlat_to_tile(lon, lat, zoom):
    n = 1 << zoom
    lat = max(-MAX_LATITUDE, min(MAX_LATITUDE, float(lat)))
    x = math.floor((float(lon) + 180.0) / 360.0 * n)
    radians = math.radians(lat)
    y = math.floor((1.0 - math.asinh(math.tan(radians)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def tiles_for_bbox(bbox, zoom):
    west, south, east, north = bbox
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError("bbox must be west,south,east,north within WGS84")
    x0, y1 = lonlat_to_tile(west, south, zoom)
    x1, y0 = lonlat_to_tile(east, north, zoom)
    return x0, y0, x1, y1


def mercator_tile_bounds(x, y, zoom):
    n = 1 << zoom
    span = 2.0 * WEB_MERCATOR_LIMIT / n
    min_x = -WEB_MERCATOR_LIMIT + x * span
    max_x = min_x + span
    max_y = WEB_MERCATOR_LIMIT - y * span
    min_y = max_y - span
    return min_x, min_y, max_x, max_y


def _tile_index_x(x, zoom):
    n = 1 << zoom
    return max(0, min(n - 1, math.floor((x + WEB_MERCATOR_LIMIT) / (2 * WEB_MERCATOR_LIMIT) * n)))


def _tile_index_y(y, zoom):
    n = 1 << zoom
    return max(0, min(n - 1, math.floor((WEB_MERCATOR_LIMIT - y) / (2 * WEB_MERCATOR_LIMIT) * n)))


def tile_range_for_mercator_bounds(bounds, zoom):
    min_x, min_y, max_x, max_y = bounds
    x0 = _tile_index_x(min_x, zoom)
    y0 = _tile_index_y(max_y, zoom)
    span = 2.0 * WEB_MERCATOR_LIMIT / (1 << zoom)
    # nextafter at zero is too small to affect subtraction from world-scale coordinates.
    epsilon = span * 1e-9
    x1 = x0 if max_x == min_x else _tile_index_x(max_x - epsilon, zoom)
    y1 = y0 if max_y == min_y else _tile_index_y(min_y + epsilon, zoom)
    return x0, y0, x1, y1


def clean_properties(properties):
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


def _extract_shapefile(archive_path, destination):
    with zipfile.ZipFile(archive_path) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".shp")]
        if not members:
            raise ValueError("No Shapefile layer found in HydroRIVERS archive")
        shp_name = members[0]
        shp_parent = PurePosixPath(shp_name).parent
        stem = PurePosixPath(shp_name).stem
        extracted = []
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.parent == shp_parent and member.stem == stem and member.suffix.lower() in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
                target = destination.joinpath(*member.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
                extracted.append(target)
        local_shp = destination.joinpath(*PurePosixPath(shp_name).parts)
        if not local_shp.is_file():
            raise ValueError("Unable to extract Shapefile components")
        return local_shp


def build_tiles(archive_path, output_dir, bbox, min_zoom, max_zoom):
    import fiona
    import mapbox_vector_tile
    from pyproj import Transformer
    from shapely.geometry import box, shape
    from shapely.ops import transform

    if min_zoom < 0 or max_zoom < min_zoom or max_zoom > 8:
        raise ValueError("prototype zoom range must be between 0 and 8")
    west, south, east, north = bbox
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError("invalid WGS84 bbox")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
    total_tiles = 0
    total_tile_features = 0
    total_encoded_tile_features = 0
    source_features = None

    with tempfile.TemporaryDirectory(prefix="timeatlas-hydrorivers-") as temp:
        shp_path = _extract_shapefile(archive_path, Path(temp))
        for zoom in range(min_zoom, max_zoom + 1):
            tile_features = {}
            seen = 0
            with fiona.open(shp_path) as source:
                source_crs = source.crs.to_string() if source.crs else ""
                if "4326" not in source_crs and "WGS 84" not in source_crs.upper():
                    raise ValueError(f"Expected WGS84 HydroRIVERS input, got {source_crs}")
                for feature in source.filter(bbox=(west, south, east, north)):
                    geometry_data = feature.get("geometry")
                    if geometry_data is None:
                        continue
                    geometry = shape(geometry_data)
                    if geometry.is_empty or geometry.geom_type not in ("LineString", "MultiLineString"):
                        continue
                    geometry = transform(transformer.transform, geometry)
                    if geometry.is_empty:
                        continue
                    seen += 1
                    props = clean_properties(dict(feature["properties"]))
                    feature_id = props.get("HYRIV_ID")
                    if feature_id is None:
                        continue
                    x0, y0, x1, y1 = tile_range_for_mercator_bounds(geometry.bounds, zoom)
                    for tile_x in range(x0, x1 + 1):
                        for tile_y in range(y0, y1 + 1):
                            bounds = mercator_tile_bounds(tile_x, tile_y, zoom)
                            clipped = geometry.intersection(box(*bounds))
                            if clipped.is_empty:
                                continue
                            if clipped.geom_type == "GeometryCollection":
                                lines = [g for g in clipped.geoms if g.geom_type in ("LineString", "MultiLineString") and not g.is_empty]
                                if not lines:
                                    continue
                                from shapely.geometry import MultiLineString
                                clipped = MultiLineString([line for part in lines for line in (list(part.geoms) if part.geom_type == "MultiLineString" else [part])])
                            if clipped.geom_type not in ("LineString", "MultiLineString") or clipped.length == 0:
                                continue
                            tolerance = (bounds[2] - bounds[0]) / EXTENT * 1.25
                            clipped = clipped.simplify(tolerance, preserve_topology=True)
                            if clipped.is_empty or clipped.length == 0:
                                continue
                            tile_features.setdefault((tile_x, tile_y), []).append({
                                "id": int(feature_id),
                                "geometry": clipped,
                                "properties": props,
                            })
            if source_features is None:
                source_features = seen
            for (tile_x, tile_y), features in tile_features.items():
                bounds = mercator_tile_bounds(tile_x, tile_y, zoom)
                payload = mapbox_vector_tile.encode(
                    {"name": LAYER_NAME, "features": features},
                    default_options={"quantize_bounds": bounds, "extents": EXTENT},
                )
                # Quantization can collapse very short lines to zero-length paths.
                # Count the actual encoded features separately from pre-encode inputs.
                decoded_layer = mapbox_vector_tile.decode(payload).get(LAYER_NAME, {})
                total_encoded_tile_features += len(decoded_layer.get("features", []))
                target = output / str(zoom) / str(tile_x) / f"{tile_y}.pbf"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(payload)
                total_tiles += 1
                total_tile_features += len(features)

    metadata = {
        "product": "HydroRIVERS v1",
        "source_archive": Path(archive_path).name,
        "layer": LAYER_NAME,
        "source_crs": "EPSG:4326",
        "tile_crs": "EPSG:3857 / XYZ",
        "bbox_wgs84": list(bbox),
        "minzoom": min_zoom,
        "maxzoom": max_zoom,
        "extent": EXTENT,
        "source_features_seen_in_bbox": source_features or 0,
        "tile_count": total_tiles,
        "feature_tile_instances": total_tile_features,
        "encoded_feature_tile_instances": total_encoded_tile_features,
        "attributes": list(ATTRIBUTES),
        "attribute_definitions": ATTRIBUTE_DEFINITIONS,
        "citation": "Lehner, B., Grill G. (2013). Global river hydrography and network routing: baseline data and new approaches to study the world’s large river systems. Hydrological Processes, 27(15): 2171–2186. https://doi.org/10.1002/hyp.9740",
        "attribution": "HydroRIVERS v1 / HydroSHEDS; modified by TimeAtlas for regional XYZ vector-tile preview.",
        "limitations": [
            "This is a bounded Europe regional prototype, not a global HydroRIVERS tileset.",
            "The source omits streams below its published catchment/flow thresholds.",
            "HydroRIVERS does not provide verified common names for every reach; HYRIV_ID is a source identifier, not a name.",
            "Tile geometry is clipped and simplified for display; query attributes must be interpreted from retained source fields.",
            "The HydroSHEDS product license and attribution must accompany any redistribution."
        ]
    }
    (output / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output", default="hydrorivers-mvt")
    parser.add_argument("--bbox", nargs=4, type=float, default=(-5.0, 42.0, 25.0, 60.0),
                        metavar=("WEST", "SOUTH", "EAST", "NORTH"))
    parser.add_argument("--min-zoom", type=int, default=3)
    parser.add_argument("--max-zoom", type=int, default=5)
    args = parser.parse_args()
    report = build_tiles(args.archive, args.output, tuple(args.bbox), args.min_zoom, args.max_zoom)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["tile_count"] == 0:
        raise SystemExit("No vector tiles were produced for the requested region")


if __name__ == "__main__":
    main()
