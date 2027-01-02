#!/usr/bin/env python3
"""Build a small XYZ PNG preview from one GHSL GHS-POP GeoTIFF.

The output is a visualization preview only. Average resampling is used to
avoid nearest-neighbour speckling at low zooms; tile pixel values therefore
must not be interpreted as aggregate population or population density.
"""
import argparse
import json
import math
from pathlib import Path

WEB_MERCATOR_LIMIT = 20037508.342789244
TILE_SIZE = 256
SUPPORTED_PREVIEW_EPOCHS = (1975, 2000, 2010, 2020)

COLOR_STOPS = (
    (0.1, (255, 245, 210)),
    (1.0, (254, 215, 140)),
    (5.0, (253, 174, 97)),
    (25.0, (244, 109, 67)),
    (100.0, (215, 48, 39)),
    (500.0, (165, 0, 38)),
    (2500.0, (103, 0, 31)),
    (15000.0, (55, 0, 25)),
)


def tile_bounds(zoom, x, y):
    """Return XYZ tile bounds in EPSG:3857."""
    if zoom < 0 or x < 0 or y < 0 or x >= 2 ** zoom or y >= 2 ** zoom:
        raise ValueError("XYZ tile coordinate is outside its zoom matrix")
    span = (2.0 * WEB_MERCATOR_LIMIT) / (2 ** zoom)
    left = -WEB_MERCATOR_LIMIT + x * span
    right = left + span
    top = WEB_MERCATOR_LIMIT - y * span
    bottom = top - span
    return left, bottom, right, top


def color_for_value(value):
    """Return an interpolated RGBA colour; zero/NoData is transparent."""
    if value is None or not math.isfinite(float(value)) or float(value) <= 0:
        return (0, 0, 0, 0)
    value = float(value)
    stops = COLOR_STOPS
    if value <= stops[0][0]:
        return (*stops[0][1], 220)
    if value >= stops[-1][0]:
        return (*stops[-1][1], 220)
    log_value = math.log10(value)
    for (low, low_rgb), (high, high_rgb) in zip(stops, stops[1:]):
        if low <= value <= high:
            ratio = (log_value - math.log10(low)) / (math.log10(high) - math.log10(low))
            rgb = tuple(round(a + (b - a) * ratio) for a, b in zip(low_rgb, high_rgb))
            return (*rgb, 220)
    return (0, 0, 0, 0)


def colorize_array(values, np):
    """Vectorized colour ramp for a 2D NumPy array."""
    rgba = np.zeros((values.shape[0], values.shape[1], 4), dtype=np.uint8)
    valid = np.isfinite(values) & (values > 0)
    if not valid.any():
        return rgba
    sample = np.maximum(values[valid].astype(np.float64), COLOR_STOPS[0][0])
    x = np.log10(sample)
    stops_x = np.log10(np.array([item[0] for item in COLOR_STOPS], dtype=np.float64))
    for channel in range(3):
        channel_values = np.array([item[1][channel] for item in COLOR_STOPS], dtype=np.float64)
        rgba[:, :, channel][valid] = np.interp(x, stops_x, channel_values).round().astype(np.uint8)
    rgba[:, :, 3][valid] = 220
    return rgba


def expected_tile_count(min_zoom, max_zoom):
    return sum(4 ** zoom for zoom in range(min_zoom, max_zoom + 1))


def build_tiles(input_path, output_dir, report_path, min_zoom=0, max_zoom=4, epoch=2020):
    if epoch not in SUPPORTED_PREVIEW_EPOCHS:
        raise ValueError(f"Unsupported GHSL preview epoch: {epoch}; only audited historical estimates may be tiled")
    if min_zoom < 0 or max_zoom < min_zoom or max_zoom > 8:
        raise ValueError("Zoom range must satisfy 0 <= min_zoom <= max_zoom <= 8")
    import numpy as np
    import rasterio
    from PIL import Image
    from rasterio.transform import from_bounds
    from rasterio.warp import Resampling, reproject

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    skipped = 0

    with rasterio.open(input_path) as source:
        crs = source.crs.to_string() if source.crs else ""
        resolution = [abs(source.transform.a), abs(source.transform.e)]
        if crs not in ("ESRI:54009", "EPSG:54009"):
            raise ValueError(f"Expected GHSL Mollweide EPSG:54009, got {crs}")
        if source.count != 1:
            raise ValueError(f"Expected one population band, got {source.count}")
        if any(abs(value - 1000.0) > 0.01 for value in resolution):
            raise ValueError(f"Expected 1 km pixels, got {resolution}")
        if source.nodata is None:
            raise ValueError("A declared NoData value is required")

        for zoom in range(min_zoom, max_zoom + 1):
            matrix_size = 2 ** zoom
            for x in range(matrix_size):
                for y in range(matrix_size):
                    bounds = tile_bounds(zoom, x, y)
                    pixels = np.full((TILE_SIZE, TILE_SIZE), np.nan, dtype=np.float32)
                    reproject(
                        source=rasterio.band(source, 1),
                        destination=pixels,
                        src_transform=source.transform,
                        src_crs=source.crs,
                        src_nodata=source.nodata,
                        dst_transform=from_bounds(*bounds, TILE_SIZE, TILE_SIZE),
                        dst_crs="EPSG:3857",
                        dst_nodata=np.nan,
                        resampling=Resampling.average,
                        init_dest_nodata=True,
                        num_threads=2,
                    )
                    if not (np.isfinite(pixels) & (pixels > 0)).any():
                        skipped += 1
                        continue
                    image = Image.fromarray(colorize_array(pixels, np), mode="RGBA")
                    destination = output_dir / str(zoom) / str(x) / f"{y}.png"
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    image.save(destination, format="PNG", optimize=True)
                    written += 1

    report = {
        "dataset": "GHSL GHS-POP R2023A",
        "epoch": epoch,
        "temporal_status": "estimate",
        "source_resolution": "1 km",
        "source_crs": "ESRI:54009",
        "source_value_semantics": "population count per source grid cell",
        "tile_scheme": "XYZ / EPSG:3857 / 256px PNG",
        "min_zoom": min_zoom,
        "max_zoom": max_zoom,
        "expected_tile_count": expected_tile_count(min_zoom, max_zoom),
        "written_tiles": written,
        "transparent_tiles_skipped": skipped,
        "resampling": "average",
        "display_semantics": "visual average of source 1 km cell population counts; not aggregate population and not population density",
        "color_scale": [{"people_per_source_cell": value, "rgb": list(rgb)} for value, rgb in COLOR_STOPS],
        "limitations": [
            f"This is a low-zoom visualization prototype from the {epoch} 1 km sample only.",
            "Average-resampled tile pixels are visual averages, not population totals or density estimates.",
            "The four published preview epochs are limited to 1975, 2000, 2010 and 2020 at 1 km; other epochs and resolutions are not included.",
            "Tiles are published on the gh-pages branch; HTTP response checks and Android device rendering remain separate acceptance steps.",
            "Transparent output represents zero or NoData and must not be interpreted as a missing-data value of zero."
        ]
    }
    Path(report_path).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="ghsl-sample.tif")
    parser.add_argument("--output", default="ghsl-xyz-preview")
    parser.add_argument("--report", default="ghsl-tile-build.json")
    parser.add_argument("--min-zoom", type=int, default=0)
    parser.add_argument("--max-zoom", type=int, default=4)
    parser.add_argument("--epoch", type=int, default=2020, help="Audited historical estimate epoch")
    args = parser.parse_args()
    print(json.dumps(build_tiles(args.input, args.output, args.report, args.min_zoom, args.max_zoom, args.epoch), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
