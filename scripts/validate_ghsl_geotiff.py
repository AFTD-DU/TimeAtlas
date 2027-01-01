#!/usr/bin/env python3
"""Download and validate one official GHSL GHS-POP GeoTIFF sample."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

SAMPLE_KEY = "ghs-pop/r2023a/54009/1000m/2020/GHS_POP_E2020_GLOBE_R2023A_54009_1000_V1_0.tif"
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


def inspect_raster(path):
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
        return {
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="ghsl-sample-validation.json")
    parser.add_argument("--file", default="ghsl-sample.tif")
    args = parser.parse_args()
    url = S3_BASE + SAMPLE_KEY
    size, sha256 = download(url, args.file)
    raster = inspect_raster(args.file)
    report = {
        "dataset": "GHSL GHS-POP R2023A",
        "object_key": SAMPLE_KEY,
        "source_url": url,
        "license": "CC BY 4.0 (retain European Commission/JRC attribution)",
        "file_size_bytes": size,
        "sha256": sha256,
        "validation": raster,
        "limitations": [
            "This validates one 1 km 2020 GeoTIFF sample only, not all epochs or all pixels.",
            "The sampled statistics use a nearest-neighbour overview and are not a population total.",
            "No Android map layer or tile service is created by this validation."
        ]
    }
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
