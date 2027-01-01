#!/usr/bin/env python3
"""Inspect the public GHSL GHS-POP S3 object listing without downloading rasters."""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

DEFAULT_ENDPOINT = "https://jrc-ghsl.s3.eu-central-1.amazonaws.com/"
DEFAULT_PREFIX = "ghs-pop/"
EXPECTED_EPOCHS = (1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030)
DATASET_RE = re.compile(
    r"GHS[_-]?POP[_-]?E(?P<epoch>1975|1980|1985|1990|1995|2000|2005|2010|2015|2020|2025|2030)"
    r"[_-]GLOBE[_-]R2023A[_-](?P<crs>54009|4326)[_-](?P<resolution>1000|100|30ss|3ss|3|30)"
    r"[_-]V(?P<major>\d+)[_-](?P<minor>\d+)", re.IGNORECASE
)


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def parse_listing_xml(xml_text):
    root = ET.fromstring(xml_text)
    objects = []
    for node in root.iter():
        if local_name(node.tag) != "Contents":
            continue
        fields = {local_name(child.tag): (child.text or "") for child in node}
        key = fields.get("Key", "")
        if not key:
            continue
        try:
            size = int(fields.get("Size", "0"))
        except ValueError:
            size = 0
        objects.append({"key": key, "size_bytes": size,
                        "etag": fields.get("ETag", "").strip('"'),
                        "last_modified": fields.get("LastModified", "")})
    truncated = next((n.text for n in root.iter() if local_name(n.tag) == "IsTruncated"), "false")
    token = next((n.text for n in root.iter() if local_name(n.tag) == "NextContinuationToken"), None)
    return {"objects": objects, "is_truncated": str(truncated).lower() == "true", "next_token": token}


def classify_key(key):
    match = DATASET_RE.search(Path(key).name)
    if not match:
        return None
    item = match.groupdict()
    item["epoch"] = int(item["epoch"])
    item["temporal_status"] = "estimate" if item["epoch"] <= 2020 else "projection"
    raw_resolution = item["resolution"].lower()
    item["resolution_unit"] = "arc-second" if raw_resolution.endswith("ss") or item["crs"] == "4326" else "metre"
    item["resolution"] = int(raw_resolution.removesuffix("ss"))
    item["version"] = f"V{item.pop('major')}_{item.pop('minor')}"
    item["crs"] = "EPSG:54009" if item["crs"] == "54009" else "EPSG:4326"
    return item


def build_inventory(objects):
    profiles = defaultdict(lambda: {"epochs": set(), "object_count": 0, "bytes": 0, "keys": []})
    ignored, total_bytes = [], 0
    for obj in objects:
        parsed = classify_key(obj["key"])
        if parsed is None:
            ignored.append(obj["key"])
            continue
        profile = (parsed["crs"], parsed["resolution"], parsed["resolution_unit"], parsed["version"])
        row = profiles[profile]
        row["epochs"].add(parsed["epoch"])
        row["object_count"] += 1
        row["bytes"] += obj["size_bytes"]
        row["keys"].append(obj["key"])
        total_bytes += obj["size_bytes"]
    normalized = []
    for (crs, resolution, resolution_unit, version), row in sorted(profiles.items()):
        epochs = sorted(row["epochs"])
        normalized.append({
            "crs": crs, "resolution": resolution, "resolution_unit": resolution_unit, "version": version,
            "epochs": epochs,
            "epoch_semantics": [
                {"epoch": year, "status": "estimate" if year <= 2020 else "projection"}
                for year in epochs
            ],
            "missing_expected_epochs": [year for year in EXPECTED_EPOCHS if year not in row["epochs"]],
            "object_count": row["object_count"], "total_bytes": row["bytes"],
            "keys": sorted(row["keys"]),
        })
    return {
        "dataset": "GHSL GHS-POP R2023A",
        "expected_epochs": list(EXPECTED_EPOCHS),
        "object_count": sum(row["object_count"] for row in normalized),
        "recognized_bytes": total_bytes,
        "profiles": normalized,
        "ignored_keys": sorted(ignored),
        "limitations": [
            "This is an S3 object-name inventory, not a raster-content validation.",
            "S3 ETags are opaque identifiers and are not assumed to be MD5 or SHA-256 checksums.",
            "Object listing completeness depends on the supplied prefix and all continuation pages.",
            "Epoch availability in a profile does not by itself prove global spatial coverage.",
        ],
    }


def fetch_listing(endpoint=DEFAULT_ENDPOINT, prefix=DEFAULT_PREFIX, timeout=30):
    objects, token, pages = [], None, 0
    while True:
        params = {"list-type": "2", "prefix": prefix}
        if token:
            params["continuation-token"] = token
        url = endpoint + ("&" if "?" in endpoint else "?") + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, headers={"User-Agent": "TimeAtlas-GHSL-Inventory/1.0"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read()
        page = parse_listing_xml(payload.decode("utf-8"))
        objects.extend(page["objects"])
        pages += 1
        if not page["is_truncated"]:
            break
        if not page["next_token"]:
            raise RuntimeError("S3 listing is truncated but has no continuation token")
        token = page["next_token"]
        if pages >= 1000:
            raise RuntimeError("S3 listing exceeded the 1000-page safety limit")
    return objects, pages


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--xml", action="append", help="Local S3 ListObjectsV2 XML page; may be repeated")
    source.add_argument("--fetch", action="store_true", help="Fetch the public S3 object listing")
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--output", help="Write JSON inventory to this path")
    parser.add_argument("--require-all-epochs", action="store_true")
    args = parser.parse_args(argv)
    if args.fetch:
        objects, pages = fetch_listing(args.endpoint, args.prefix)
    else:
        objects, pages = [], 0
        for filename in args.xml:
            page = parse_listing_xml(Path(filename).read_text(encoding="utf-8"))
            objects.extend(page["objects"])
            pages += 1
            if page["is_truncated"]:
                print(f"warning: {filename} is truncated; provide every continuation page", file=sys.stderr)
    report = build_inventory(objects)
    report["listing_pages"] = pages
    report["prefix"] = args.prefix
    report["endpoint"] = args.endpoint
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    incomplete = any(profile["missing_expected_epochs"] for profile in report["profiles"])
    if not report["profiles"]:
        return 2
    if args.require_all_epochs and incomplete:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
