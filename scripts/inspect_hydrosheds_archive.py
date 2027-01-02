#!/usr/bin/env python3
"""Inspect HydroSHEDS shapefile ZIP archives without extracting large geometries."""
from __future__ import annotations
import argparse, json, struct, zipfile
from pathlib import PurePosixPath

SPECS = {
    "hydrorivers": {"id": "hyriv_id", "shape_types": {3, 13, 23}, "geometry": "polyline"},
    "hydrolakes": {"id": "hylak_id", "shape_types": {5, 15, 25}, "geometry": "polygon"},
    "hydrobasins": {"id": "hybas_id", "shape_types": {5, 15, 25}, "geometry": "polygon"},
}

def read_dbf_header(data: bytes) -> dict:
    if len(data) < 33: raise ValueError("DBF header is truncated")
    records = struct.unpack_from("<I", data, 4)[0]
    header_length, record_length = struct.unpack_from("<HH", data, 8)
    if header_length < 33 or header_length > len(data): raise ValueError("invalid DBF header length")
    fields, offset = [], 32
    while offset < header_length and data[offset] != 0x0D:
        descriptor = data[offset:offset + 32]
        if len(descriptor) != 32: raise ValueError("truncated DBF field descriptor")
        name = descriptor[:11].split(b"\0", 1)[0].decode("ascii", errors="replace").strip()
        if name: fields.append(name)
        offset += 32
    if not fields: raise ValueError("DBF contains no fields")
    if record_length < 1: raise ValueError("invalid DBF record length")
    return {"record_count": records, "fields": fields, "record_length": record_length}

def read_shp_header(data: bytes) -> dict:
    if len(data) < 100: raise ValueError("SHP header is truncated")
    file_code = struct.unpack_from(">I", data, 0)[0]
    version, shape_type = struct.unpack_from("<II", data, 28)
    if file_code != 9994 or version != 1000: raise ValueError("invalid ESRI Shapefile header")
    bbox = list(struct.unpack_from("<4d", data, 36))
    words = struct.unpack_from(">I", data, 24)[0]
    return {"shape_type": shape_type, "bbox": bbox, "declared_bytes": words * 2}

def inspect_archive(archive_path: str, product: str) -> dict:
    product = product.lower()
    if product not in SPECS: raise ValueError(f"unsupported product: {product}")
    spec = SPECS[product]
    result = {"archive": PurePosixPath(archive_path).name, "product": product, "layers": [], "errors": []}
    with zipfile.ZipFile(archive_path) as archive:
        names = [n for n in archive.namelist() if not n.endswith("/")]
        shp_names = [n for n in names if n.lower().endswith(".shp")]
        if not shp_names: raise ValueError("no .shp layers found; currently requires a Shapefile ZIP")
        for shp_name in shp_names:
            base = shp_name[:-4]
            parent = shp_name.rsplit("/", 1)[0] if "/" in shp_name else ""
            siblings = {PurePosixPath(n).name.lower(): n for n in names if (n.rsplit("/", 1)[0] if "/" in n else "") == parent}
            stem = PurePosixPath(base).name.lower()
            expected = {ext: siblings.get(stem + ext) for ext in (".shp", ".shx", ".dbf", ".prj")}
            missing = [ext for ext, name in expected.items() if name is None]
            if missing:
                result["errors"].append(f"{shp_name}: missing companion files {missing}")
                continue
            # Read only fixed/descriptor headers; never load the multi-hundred-MB geometry or DBF body.\n            with archive.open(expected[".shp"]) as stream:\n                shp = read_shp_header(stream.read(100))\n            with archive.open(expected[".dbf"]) as stream:\n                dbf = read_dbf_header(stream.read(65536))
            if shp["shape_type"] not in spec["shape_types"]:
                result["errors"].append(f"{shp_name}: expected {spec['geometry']} shape type, got {shp['shape_type']}")
            if spec["id"] not in {f.lower() for f in dbf["fields"]}:
                result["errors"].append(f"{shp_name}: required ID field {spec['id']} missing")
            if dbf["record_count"] <= 0: result["errors"].append(f"{shp_name}: DBF has no records")
            prj = archive.read(expected[".prj"]).decode("utf-8", errors="replace").lower()
            wgs84 = "wgs_1984" in prj or "wgs 84" in prj or "epsg:4326" in prj
            result["layers"].append({
                "shapefile": shp_name, "shape_type": shp["shape_type"], "bbox": shp["bbox"],
                "dbf_records": dbf["record_count"], "dbf_fields": dbf["fields"],
                "required_id_field": spec["id"], "wgs84_prj_detected": wgs84,
                "companions": expected,
            })
            if not wgs84: result["errors"].append(f"{shp_name}: projection file does not clearly identify WGS84")
    result["valid"] = bool(result["layers"]) and not result["errors"]
    return result

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", choices=sorted(SPECS))
    parser.add_argument("archive", help="path to official HydroSHEDS Shapefile ZIP")
    args = parser.parse_args()
    try: result = inspect_archive(args.archive, args.product)
    except (OSError, ValueError, zipfile.BadZipFile, struct.error) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
