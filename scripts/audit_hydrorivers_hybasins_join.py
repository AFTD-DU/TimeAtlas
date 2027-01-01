#!/usr/bin/env python3
"""Audit HydroRIVERS HYBAS_L12 references against HydroBASINS level-12 IDs for one region."""
import argparse
import json
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


def normalize_id(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
        if number.is_integer():
            return str(int(number))
    except (TypeError, ValueError, OverflowError):
        pass
    text = str(value).strip()
    if not text:
        return None
    if text.endswith(".0") and text[:-2].isdigit():
        return text[:-2]
    return text


def extract_shapefile_bundle(archive, shp_name, destination):
    base = str(PurePosixPath(shp_name).with_suffix(""))
    selected = []
    for name in archive.namelist():
        candidate = PurePosixPath(name)
        if str(candidate.with_suffix("")) == base and candidate.suffix.lower() in {".shp", ".shx", ".dbf", ".prj", ".cpg"}:
            selected.append(name)
    for name in selected:
        relative = PurePosixPath(name)
        target = destination / Path(*relative.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(name))
    return destination / Path(*PurePosixPath(shp_name).parts)


def audit_region_pair(rivers_archive, basins_archive, region):
    import fiona
    with tempfile.TemporaryDirectory(prefix="timeatlas-hydro-join-") as temp:
        root = Path(temp)
        with zipfile.ZipFile(basins_archive) as basin_zip:
            basin_layers = [n for n in basin_zip.namelist() if n.lower().endswith("_lev12_v1c.shp")]
            if len(basin_layers) != 1:
                raise ValueError(f"Expected exactly one HydroBASINS L12 layer, found {len(basin_layers)}")
            basin_shp = extract_shapefile_bundle(basin_zip, basin_layers[0], root / "basins")
            basin_ids = set()
            basin_records = 0
            with fiona.open(basin_shp) as layer:
                fields = {x.upper() for x in layer.schema["properties"]}
                if "HYBAS_ID" not in fields:
                    raise ValueError("HydroBASINS L12 is missing HYBAS_ID")
                for feature in layer:
                    basin_records += 1
                    props = {str(k).upper(): v for k, v in feature["properties"].items()}
                    value = normalize_id(props.get("HYBAS_ID"))
                    if value is not None:
                        basin_ids.add(value)

        with zipfile.ZipFile(rivers_archive) as river_zip:
            river_layers = [n for n in river_zip.namelist() if n.lower().endswith(".shp")]
            if not river_layers:
                raise ValueError("No HydroRIVERS Shapefile layer found")
            river_records = null_refs = matched = unmatched = 0
            unmatched_samples = []
            for index, layer_name in enumerate(river_layers):
                river_shp = extract_shapefile_bundle(river_zip, layer_name, root / f"rivers-{index}")
                with fiona.open(river_shp) as layer:
                    fields = {x.upper() for x in layer.schema["properties"]}
                    if "HYBAS_L12" not in fields:
                        raise ValueError(f"{layer_name} is missing HYBAS_L12")
                    for feature in layer:
                        river_records += 1
                        props = {str(k).upper(): v for k, v in feature["properties"].items()}
                        value = normalize_id(props.get("HYBAS_L12"))
                        if value is None:
                            null_refs += 1
                        elif value in basin_ids:
                            matched += 1
                        else:
                            unmatched += 1
                            if len(unmatched_samples) < 20:
                                unmatched_samples.append(value)

    report = {
        "region_code": region.lower(),
        "basin_layer": basin_layers[0],
        "basin_feature_count": basin_records,
        "unique_hybas_ids": len(basin_ids),
        "river_feature_count": river_records,
        "null_hybas_l12_references": null_refs,
        "matched_hybas_l12_references": matched,
        "unmatched_hybas_l12_references": unmatched,
        "unmatched_reference_samples": unmatched_samples,
        "match_rate": matched / river_records if river_records else None,
        "valid": river_records > 0 and null_refs == 0 and unmatched == 0,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rivers_archive")
    parser.add_argument("basins_archive")
    parser.add_argument("--region", required=True)
    parser.add_argument("--output", default="hydrorivers-hybasins-join.json")
    args = parser.parse_args()
    report = audit_region_pair(args.rivers_archive, args.basins_archive, args.region)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
