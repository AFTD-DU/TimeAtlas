#!/usr/bin/env python3
"""Download and validate one official GHSL GHS-POP GeoTIFF sample."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

SAMPLE_KEY_TEMPLATE = "ghs-pop/r2023a/54009/1000m/{epoch}/GHS_POP_E{epoch}_GLOBE_R2023A_54009_1000_V1_0.tif"


def sample_key(epoch):
    """Build the official 1 km / EPSG:54009 object key for a supported epoch."""
    allowed = (1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030)
    if epoch not in allowed:
        raise ValueError(f"Unsupported GHSL epoch: {epoch}")
    return SAMPLE_KEY_TEMPLATE.format(epoch=epoch)
S3_BASE = "https://jrc-ghsl.s3.eu-central-1.amazonaws.com/"


def download(url, destination):
    digest = hashlib.sha256()
    size = 0
    request = urllib.request.Request(url, headers={"User-Agent": "TimeAtlas-GHSL-Sample-Validator/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response, open(destination, "wb") as target:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            target.write(chunk)
            digest.update(chunk)
            size += len(chunk)
    return size, digest.hexdigest()


def scan_all_pixels(dataset, np):
    """Scan all raster pixels in native block windows."""
    total_pixels = dataset.width * dataset.height
    nodata_pixels = zero_pixels = negative_pixels = non_finite_pixels = 0
    valid_pixels = windows_scanned = 0
    minimum = float("inf")
    maximum = float("-inf")
    total = 0.0
    for _, window in dataset.block_windows(1):
        block = dataset.read(1, window=window, masked=True)
        data = np.asarray(block.data)
        mask = np.ma.getmaskarray(block)
        nodata_pixels += int(mask.sum())
        values = data[~mask]
        finite = np.isfinite(values)
        non_finite_pixels += int((~finite).sum())
        values = values[finite].astype(np.float64, copy=False)
        negative_pixels += int((values < 0).sum())
        zero_pixels += int((values == 0).sum())
        valid = values[values >= 0]
        if valid.size:
            valid_pixels += int(valid.size)
            minimum = min(minimum, float(valid.min()))
            maximum = max(maximum, float(valid.max()))
            total += float(valid.sum(dtype=np.float64))
        windows_scanned += 1
    return {
        "scan_method": "native raster block windows",
        "windows_scanned": windows_scanned,
        "total_pixels": total_pixels,
        "nodata_pixels": nodata_pixels,
        "zero_pixels": zero_pixels,
        "negative_valid_pixels": negative_pixels,
        "non_finite_valid_pixels": non_finite_pixels,
        "valid_nonnegative_pixels": valid_pixels,
        "valid_min": None if valid_pixels == 0 else minimum,
        "valid_max": None if valid_pixels == 0 else maximum,
        "valid_sum": total,
        "pixel_scan_passed": (
            nodata_pixels + valid_pixels + negative_pixels + non_finite_pixels == total_pixels
            and negative_pixels == 0
            and non_finite_pixels == 0
            and valid_pixels > 0
        ),
    }


def inspect_raster(path, scan_all=False):
    import numpy as np
    import rasterio

    with rasterio.open(path) as dataset:
        crs = dataset.crs.to_string() if dataset.crs else None
        bounds = [dataset.bounds.left, dataset.bounds.bottom, dataset.bounds.right, dataset.bounds.top]
        resolution = [abs(dataset.transform.a), abs(dataset.transform.e)]
        sample = dataset.read(1, out_shape=(min(512, dataset.height), min(512, dataset.width)), masked=True)
        values = sample.compressed()
        if not crs or not np.isfinite(values).all() or values.size == 0:
            raise RuntimeError("Raster CRS or sampled valid pixel values are missing/invalid")
        if crs != "ESRI:54009" and crs != "EPSG:54009":
            raise RuntimeError(f"Unexpected CRS: {crs}")
        if any(abs(value - 1000.0) > 0.01 for value in resolution):
            raise RuntimeError(f"Unexpected pixel resolution: {resolution}")
        if bounds[0] > -17000000 or bounds[2] < 17000000 or bounds[1] > -8000000 or bounds[3] < 8000000:
            raise RuntimeError(f"Raster bounds do not appear global: {bounds}")
        if float(values.min()) < 0:
            raise RuntimeError("Population count sample contains negative valid values")
        report = {
            "driver": dataset.driver,
            "crs": crs,
            "width": dataset.width,
            "height": dataset.height,
            "bands": dataset.count,
            "dtype": dataset.dtypes[0],
            "nodata": dataset.nodata,
            "pixel_size": resolution,
            "bounds": bounds,
            "sample_method": "nearest-neighbour overview read, at most 512x512 pixels",
            "sample_valid_pixels": int(values.size),
            "sample_min": float(values.min()),
            "sample_max": float(values.max()),
            "sample_mean": float(values.mean()),
        }
        if scan_all:
            report["full_pixel_scan"] = scan_all_pixels(dataset, np)
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="ghsl-sample-validation.json")
    parser.add_argument("--file", default="ghsl-sample.tif")
    parser.add_argument("--scan-all", action="store_true", help="Scan every pixel in native block windows")
    parser.add_argument("--epoch", type=int, default=2020, help="GHSL epoch (1975-2030, five-year steps)")
    args = parser.parse_args()
    object_key = sample_key(args.epoch)
    url = S3_BASE + object_key
    size, sha256 = download(url, args.file)
    raster = inspect_raster(args.file, scan_all=args.scan_all)
    if args.scan_all and not raster["full_pixel_scan"]["pixel_scan_passed"]:
        raise RuntimeError("Full-pixel scan found invalid population cells")
    report = {
        "dataset": "GHSL GHS-POP R2023A",
        "epoch": args.epoch,
        "temporal_status": "estimate" if args.epoch <= 2020 else "projection",
        "object_key": object_key,
        "source_url": url,
        "license": "CC BY 4.0 (retain European Commission/JRC attribution)",
        "file_size_bytes": size,
        "sha256": sha256,
        "validation": raster,
        "limitations": [
            f"This validates one 1 km {args.epoch} GeoTIFF sample only, not all epochs or all resolutions.",
            "Full pixel coverage is verified only when --scan-all is supplied; otherwise statistics are sampled.",
            "The sampled statistics use a nearest-neighbour overview and are not a population total.",
            "No Android map layer or tile service is created by this validation."
        ]
    }
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
