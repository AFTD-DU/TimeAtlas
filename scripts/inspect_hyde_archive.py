#!/usr/bin/env python3
"""Inspect a HYDE 3.3 population ZIP without extracting raster cells.

The tool reads only the ASCII-grid headers of population rasters. It does not
interpolate time steps or convert model estimates into census observations.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import PurePosixPath

EXPECTED = {
    "ncols": 4320,
    "nrows": 2160,
    "xllcorner": -180.0,
    "yllcorner": -90.0,
    "cellsize": 1.0 / 12.0,
    "nodata_value": -9999.0,
}
POPULATION_FILE = re.compile(
    r"^(popc|popd|rurc|urb|uopp)_(\d+)(BC|BCE|AD|CE)\.asc$",
    re.IGNORECASE,
)


def parse_year(filename: str) -> tuple[int, str] | None:
    match = POPULATION_FILE.match(PurePosixPath(filename).name)
    if not match:
        return None
    magnitude = int(match.group(2))
    era = match.group(3).upper()
    if era in {"BC", "BCE"}:
        if not 1 <= magnitude <= 10000:
            return None
        return 1 - magnitude, "BCE"
    if not 1 <= magnitude <= 2023:
        return None
    return magnitude, "CE"


def read_ascii_header(raw: bytes) -> dict[str, float]:
    header: dict[str, float] = {}
    for line in raw.decode("ascii", errors="strict").splitlines()[:6]:
        parts = line.strip().split()
        if len(parts) != 2:
            raise ValueError(f"Invalid ASCII-grid header line: {line!r}")
        header[parts[0].lower()] = float(parts[1])
    required = set(EXPECTED)
    if not required.issubset(header):
        raise ValueError(f"Missing ASCII-grid header keys: {sorted(required - set(header))}")
    return header


def inspect_archive(path: str) -> dict:
    rasters = []
    issues = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir() or not info.filename.lower().endswith(".asc"):
                continue
            parsed = parse_year(info.filename)
            if parsed is None:
                continue
            year, era = parsed
            try:
                with archive.open(info) as stream:
                    header = read_ascii_header(stream.read(2048))
                mismatches = {
                    key: {"expected": expected, "actual": header[key]}
                    for key, expected in EXPECTED.items()
                    if abs(header[key] - expected) > (1e-5 if key == "cellsize" else 1e-8)
                }
                if mismatches:
                    issues.append({"file": info.filename, "header_mismatches": mismatches})
                rasters.append({
                    "file": info.filename,
                    "variable": PurePosixPath(info.filename).name.split("_", 1)[0],
                    "year_astronomical": year,
                    "era": era,
                    "year_display": f"{abs(1-year)} BCE" if era == "BCE" else f"{year} CE",
                    "compressed_bytes": info.compress_size,
                    "uncompressed_bytes": info.file_size,
                    "header": header,
                    "grid_valid": not bool(mismatches),
                })
            except (UnicodeDecodeError, ValueError, OSError) as exc:
                issues.append({"file": info.filename, "error": str(exc)})
    rasters.sort(key=lambda item: (item["year_astronomical"], item["variable"]))
    return {
        "dataset": "HYDE 3.3",
        "source_doi": "10.24416/UU01-AEZZIT",
        "source_format": "ESRI ASCII Grid",
        "expected_grid": EXPECTED,
        "raster_count": len(rasters),
        "time_sampling_note": "1000-year intervals in BCE; 100-year intervals through 1700 CE; 10-year intervals through 1950; annual 1950-2023. Actual archive contents are authoritative.",
        "rasters": rasters,
        "issues": issues,
        "archive_header_validation_passed": bool(rasters) and not issues,
        "ready_for_map_integration": False,
        "warning": "HYDE values are model reconstructions, not historical census observations. This report validates archive headers only; it does not verify scientific accuracy or redistribution rights.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to a HYDE population ZIP archive")
    parser.add_argument("--output", help="Write JSON report to this path")
    args = parser.parse_args()
    try:
        report = inspect_archive(args.archive)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"Cannot read ZIP archive: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")
    else:
        print(rendered)
    return 0 if report["raster_count"] and not report["issues"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
