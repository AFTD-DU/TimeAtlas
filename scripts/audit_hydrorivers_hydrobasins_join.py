#!/usr/bin/env python3
"""Verify the official HydroRIVERS HYBAS_L12 to HydroBASINS L12 ID join."""
from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from audit_hydrobasins import normalize_identifier


def extract_shapefiles(archive_path: str, destination: Path) -> list[Path]:
    shapefiles = []
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError(f"unsafe archive member: {name}")
            if member.suffix.lower() not in {".shp", ".shx", ".dbf", ".prj", ".cpg", ".sbn", ".sbx"}:
                continue
            target = destination.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
            if member.suffix.lower() == ".shp":
                shapefiles.append(target)
    return shapefiles


def audit_join(rivers_archive: str, basins_archive: str) -> dict:
    import fiona

    report = {
        "rivers_archive": Path(rivers_archive).name,
        "basins_archive": Path(basins_archive).name,
        "join_key": "HydroRIVERS.HYBAS_L12 = HydroBASINS_L12.HYBAS_ID",
        "errors": [],
    }
    with tempfile.TemporaryDirectory(prefix="timeatlas-hydro-join-") as temp:
        root = Path(temp)
        rivers_paths = extract_shapefiles(rivers_archive, root / "rivers")
        basin_paths = extract_shapefiles(basins_archive, root / "basins")
        rivers_path = next((p for p in rivers_paths if "hydrorivers" in p.stem.lower()), None)
        basins_path = next((p for p in basin_paths if "lev12" in p.stem.lower()), None)
        if rivers_path is None or basins_path is None:
            raise ValueError("could not locate HydroRIVERS or HydroBASINS L12 shapefile")

        with fiona.open(basins_path) as basins:
            basin_ids = {
                normalize_identifier(feature["properties"].get("HYBAS_ID"))
                for feature in basins
            }
            basin_ids.discard(None)
            basin_crs = basins.crs.to_string() if basins.crs else ""

        river_count = 0
        river_ids = set()
        duplicate_river_ids = 0
        missing_river_ids = 0
        missing_basin_ids = 0
        unmatched_basin_ids = 0
        unmatched_examples = []
        referenced_basins = set()
        with fiona.open(rivers_path) as rivers:
            river_crs = rivers.crs.to_string() if rivers.crs else ""
            for feature in rivers:
                river_count += 1
                properties = feature["properties"]
                river_id = normalize_identifier(properties.get("HYRIV_ID"))
                basin_id = normalize_identifier(properties.get("HYBAS_L12"))
                if river_id is None:
                    missing_river_ids += 1
                elif river_id in river_ids:
                    duplicate_river_ids += 1
                else:
                    river_ids.add(river_id)

                if basin_id in (None, "0"):
                    missing_basin_ids += 1
                elif basin_id not in basin_ids:
                    unmatched_basin_ids += 1
                    if len(unmatched_examples) < 20:
                        unmatched_examples.append({"HYRIV_ID": river_id, "HYBAS_L12": basin_id})
                else:
                    referenced_basins.add(basin_id)

    report.update({
        "hydrorivers_features": river_count,
        "unique_hyriv_ids": len(river_ids),
        "duplicate_hyriv_ids": duplicate_river_ids,
        "missing_hyriv_ids": missing_river_ids,
        "hydrobasins_l12_ids": len(basin_ids),
        "rivers_without_hybas_l12": missing_basin_ids,
        "unmatched_hybas_l12_references": unmatched_basin_ids,
        "distinct_basins_referenced_by_rivers": len(referenced_basins),
        "basins_without_a_river_reach_in_this_region": len(basin_ids - referenced_basins),
        "unmatched_examples": unmatched_examples,
        "hydrorivers_crs": river_crs,
        "hydrobasins_crs": basin_crs,
    })
    report["valid"] = (
        river_count > 0
        and duplicate_river_ids == 0
        and missing_river_ids == 0
        and missing_basin_ids == 0
        and unmatched_basin_ids == 0
        and bool(basin_ids)
    )
    if not report["valid"]:
        report["errors"].append("HydroRIVERS to HydroBASINS L12 ID join contains missing, duplicate or unmatched references")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hydrorivers_archive")
    parser.add_argument("hydrobasins_archive")
    parser.add_argument("--output", default="hydro-id-join-report.json")
    args = parser.parse_args()
    try:
        report = audit_join(args.hydrorivers_archive, args.hydrobasins_archive)
    except Exception as exc:
        report = {"valid": False, "errors": [f"{type(exc).__name__}: {exc}"]}
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("valid") else 1


if __name__ == "__main__":
    raise SystemExit(main())
