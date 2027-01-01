#!/usr/bin/env python3
"""Validate HydroRIVERS feature IDs, geometries and regional downstream links."""
import argparse
import json
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

REQUIRED_FIELDS = ("HYRIV_ID", "NEXT_DOWN", "HYBAS_L12")


def _number(value):
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return None


def validate_archive(archive_path, region='unspecified'):
    import fiona
    from shapely.geometry import shape

    reports = []
    with zipfile.ZipFile(archive_path) as archive, tempfile.TemporaryDirectory(prefix="timeatlas-hydrorivers-") as temp:
        names = [name for name in archive.namelist() if not name.endswith("/")]
        shapefiles = [name for name in names if name.lower().endswith(".shp")]
        if not shapefiles:
            raise ValueError("No Shapefile layer found in archive")
        for shp_name in shapefiles:
            shp_path = PurePosixPath(shp_name)
            base = str(shp_path.with_suffix(""))
            extracted = Path(temp) / shp_path.parent
            extracted.mkdir(parents=True, exist_ok=True)
            selected = []
            for name in names:
                candidate = PurePosixPath(name)
                if str(candidate.with_suffix("")) == base and candidate.suffix.lower() in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
                    selected.append(name)
            for name in selected:
                relative = PurePosixPath(name)
                target = Path(temp) / Path(*relative.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
            local_shp = Path(temp) / Path(*shp_path.parts)
            ids, downstream = set(), []
            duplicates = null_ids = empty_geometries = invalid_geometries = non_line_geometries = 0
            geometry_types = Counter()
            with fiona.open(local_shp) as layer:
                fields = {name.upper() for name in layer.schema["properties"]}
                missing = [field for field in REQUIRED_FIELDS if field not in fields]
                bounds = list(layer.bounds)
                crs = layer.crs.to_string() if layer.crs else None
                record_count = 0
                for feature in layer:
                    record_count += 1
                    properties = feature["properties"]
                    upper = {str(key).upper(): value for key, value in properties.items()}
                    feature_id = _number(upper.get("HYRIV_ID"))
                    if feature_id is None:
                        null_ids += 1
                    elif feature_id in ids:
                        duplicates += 1
                    else:
                        ids.add(feature_id)
                    next_id = _number(upper.get("NEXT_DOWN"))
                    if next_id not in (None, 0):
                        downstream.append(next_id)
                    geometry = feature.get("geometry")
                    if geometry is None:
                        empty_geometries += 1
                        continue
                    geom = shape(geometry)
                    geometry_types[geom.geom_type] += 1
                    if geom.is_empty:
                        empty_geometries += 1
                    if not geom.is_valid:
                        invalid_geometries += 1
                    if geom.geom_type not in ("LineString", "MultiLineString"):
                        non_line_geometries += 1
            local_links = sum(1 for value in downstream if value in ids)
            external_links = len(downstream) - local_links
            report = {
                "layer": shp_name,
                "record_count": record_count,
                "crs": crs,
                "bounds": bounds,
                "required_fields": list(REQUIRED_FIELDS),
                "missing_required_fields": missing,
                "unique_hyriv_ids": len(ids),
                "null_hyriv_ids": null_ids,
                "duplicate_hyriv_ids": duplicates,
                "empty_geometries": empty_geometries,
                "invalid_geometries": invalid_geometries,
                "non_line_geometries": non_line_geometries,
                "geometry_types": dict(geometry_types),
                "downstream_links_nonzero": len(downstream),
                "downstream_links_resolving_inside_region": local_links,
                "downstream_links_not_in_regional_file": external_links,
                "valid": bool(record_count) and not missing and not null_ids and not duplicates and not empty_geometries and not invalid_geometries and not non_line_geometries,
            }
            reports.append(report)
    return {
        "product": "HydroRIVERS v1",
        "region_code": region.lower(),
        "archive": Path(archive_path).name,
        "layers": reports,
        "valid": bool(reports) and all(item["valid"] for item in reports),
        "limitations": [
            "Downstream IDs not found in this regional extract may refer to reaches outside the regional file; they are not automatically treated as broken links.",
            "This is a structural and feature-level sample audit, not a complete hydrological topology or positional-accuracy assessment.",
            "No Android vector-tile integration is performed."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output", default="hydrosheds-feature-validation.json")
    parser.add_argument("--region", default="unspecified", help="HydroRIVERS region code: af/ar/as/au/eu/gr/na/sa/si")
    args = parser.parse_args()
    report = validate_archive(args.archive, args.region)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
