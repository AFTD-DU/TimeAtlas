#!/usr/bin/env python3
"""Inspect HYDE 3.3 ZIP archives and optionally scan ASCII-grid cells.

Default mode reads raster headers only. --scan-values streams the raster body
without extracting it to disk. The tool does not interpolate time steps or
convert model estimates into census observations.
"""
from __future__ import annotations

import argparse
import io
import json
import math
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
    r"^(popc|popd|rurc|urb|uopp)_(\d+)(BC|BCE|AD|CE)?\.asc$",
    re.IGNORECASE,
)


def parse_year(filename: str, archive_name: str = "") -> tuple[int, str] | None:
    """Parse raster years; official period ZIP names carry era for numeric filenames."""
    match = POPULATION_FILE.match(PurePosixPath(filename).name)
    if not match:
        return None
    magnitude = int(match.group(2))
    suffix = (match.group(3) or "").upper()
    archive_stem = PurePosixPath(archive_name).name.upper()
    if suffix in {"BC", "BCE"}:
        era = "BCE"
    elif suffix in {"AD", "CE"}:
        era = "CE"
    elif "BC" in archive_stem or "BCE" in archive_stem:
        era = "BCE"
    elif "AD" in archive_stem or "CE" in archive_stem:
        era = "CE"
    else:
        return None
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


def scan_ascii_values(stream: io.TextIOBase, header: dict[str, float]) -> dict:
    """Stream all ASCII-grid cells and report structural/value anomalies."""
    expected_cells = int(header["ncols"]) * int(header["nrows"])
    nodata = header["nodata_value"]
    cell_count = nodata_count = zero_count = negative_count = non_finite_count = 0
    valid_min = math.inf
    valid_max = -math.inf
    valid_sum = 0.0
    for line_number, line in enumerate(stream, start=7):
        for token in line.split():
            try:
                value = float(token)
            except ValueError as exc:
                raise ValueError(f"Invalid numeric cell at data line {line_number}: {token!r}") from exc
            cell_count += 1
            if not math.isfinite(value):
                non_finite_count += 1
                continue
            if value == nodata:
                nodata_count += 1
                continue
            if value < 0:
                negative_count += 1
                continue
            if value == 0:
                zero_count += 1
            valid_min = min(valid_min, value)
            valid_max = max(valid_max, value)
            valid_sum += value
    valid_count = cell_count - nodata_count - negative_count - non_finite_count
    return {
        "expected_cell_count": expected_cells,
        "actual_cell_count": cell_count,
        "cell_count_matches": cell_count == expected_cells,
        "nodata_cell_count": nodata_count,
        "zero_cell_count": zero_count,
        "negative_cell_count": negative_count,
        "non_finite_cell_count": non_finite_count,
        "valid_cell_count": valid_count,
        "valid_min": None if valid_count == 0 else valid_min,
        "valid_max": None if valid_count == 0 else valid_max,
        "valid_sum": valid_sum,
        "values_valid": cell_count == expected_cells and negative_count == 0 and non_finite_count == 0,
    }


def inspect_archive(path: str, scan_values: bool = False) -> dict:
    rasters = []
    issues = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir() or not info.filename.lower().endswith(".asc"):
                continue
            parsed = parse_year(info.filename, path)
            if parsed is None:
                continue
            year, era = parsed
            try:
                value_scan = None
                with archive.open(info) as raw_stream:
                    if scan_values:
                        with io.TextIOWrapper(raw_stream, encoding="ascii", errors="strict") as stream:
                            header_lines = [stream.readline() for _ in range(6)]
                            header = read_ascii_header("".join(header_lines).encode("ascii"))
                            value_scan = scan_ascii_values(stream, header)
                    else:
                        header = read_ascii_header(raw_stream.read(2048))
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
                    **({"value_scan": value_scan} if value_scan is not None else {}),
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
        "time_sampling_note": "Per official HYDE 3.3 README: 1000-year intervals in BCE; 100-year intervals through 1700 CE; 10-year intervals through 1950; annual 1950-2023. Actual archive contents are authoritative.",
        "rasters": rasters,
        "issues": issues,
        "archive_header_validation_passed": bool(rasters) and not issues,
        "value_scan_requested": scan_values,
        "archive_value_scan_passed": (bool(rasters) and not issues and all(item.get("value_scan", {}).get("values_valid", False) for item in rasters)) if scan_values else None,
        "ready_for_map_integration": False,
        "warning": ("HYDE values are model reconstructions, not historical census observations. " + ("This report scans raster headers and every ASCII cell for structural/value anomalies; it does not verify scientific accuracy or redistribution rights. " if scan_values else "This report validates archive headers only; it does not verify raster-cell integrity, scientific accuracy or redistribution rights. ") + "Era is inferred from period archive names (yearBC_pop.zip/yearAD_pop.zip) when raster filenames contain only a numeric year."),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to a HYDE population ZIP archive")
    parser.add_argument("--output", help="Write JSON report to this path")
    parser.add_argument("--scan-values", action="store_true", help="Stream every raster cell to validate cell count and population-value anomalies")
    args = parser.parse_args()
    try:
        report = inspect_archive(args.archive, scan_values=args.scan_values)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"Cannot read ZIP archive: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")
    else:
        print(rendered)
    passed = report["raster_count"] and not report["issues"]
    if args.scan_values:
        passed = passed and report["archive_value_scan_passed"]
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
