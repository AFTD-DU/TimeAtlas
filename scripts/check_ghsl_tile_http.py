"""Check that the published GHSL preview tiles are reachable and valid PNGs."""

from __future__ import annotations

import json
from urllib.request import Request, urlopen

SUPPORTED_EPOCHS = (1975, 2000, 2010, 2020)
SAMPLE_TILES = ((0, 0, 0), (1, 0, 0))
RAW_TILE_ROOT = "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_END = bytes.fromhex("49454e44ae426082")
USER_AGENT = "TimeAtlas-GHSL-HealthCheck/1.0"


def tile_url(epoch: int, z: int, x: int, y: int) -> str:
    if epoch not in SUPPORTED_EPOCHS:
        raise ValueError(f"Unsupported GHSL epoch: {epoch}")
    if z < 0 or x < 0 or y < 0 or x >= 2**z or y >= 2**z:
        raise ValueError("Invalid XYZ tile coordinate")
    return f"{RAW_TILE_ROOT}/{epoch}/1km/{z}/{x}/{y}.png"


def check_tile(url: str, timeout: int = 25) -> dict:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        status = getattr(response, "status", response.getcode())
        content_type = response.headers.get_content_type()
        body = response.read()
    if status != 200:
        raise RuntimeError(f"HTTP {status}: {url}")
    if content_type != "image/png":
        raise RuntimeError(f"Expected image/png, received {content_type}: {url}")
    if not body.startswith(PNG_SIGNATURE):
        raise RuntimeError(f"Invalid PNG signature: {url}")
    if not body.endswith(PNG_END):
        raise RuntimeError(f"PNG is truncated or missing IEND: {url}")
    return {"url": url, "status": status, "content_type": content_type, "png_signature": True, "png_iend": True, "size_bytes": len(body)}


def main() -> None:
    results = []
    failures = []
    for epoch in SUPPORTED_EPOCHS:
        for z, x, y in SAMPLE_TILES:
            url = tile_url(epoch, z, x, y)
            try:
                results.append(check_tile(url))
                print(f"PASS {epoch} z{z}/{x}/{y}")
            except Exception as exc:  # Keep checking all epochs and report every failure.
                failures.append({"url": url, "error": str(exc)})
                print(f"FAIL {epoch} z{z}/{x}/{y}: {exc}")
    summary = {
        "epochs": list(SUPPORTED_EPOCHS),
        "sample_tiles_per_epoch": len(SAMPLE_TILES),
        "checked": len(results) + len(failures),
        "passed": len(results),
        "failed": len(failures),
        "results": results,
        "failures": failures,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
