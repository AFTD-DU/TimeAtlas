"""Validate the machine-readable TimeAtlas dataset catalog."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "data-catalog.json"
ALLOWED_STATUS = {"integrated", "verified_not_integrated", "candidate"}
ALLOWED_ACCESS = {"api", "official_download", "ogc_api", "research_dataset", "official_catalog"}
ALLOWED_LICENSE = {"verified_open", "verified_restricted", "unresolved"}
ALLOWED_CHECKSUM = {"verified", "not_published", "not_measured"}
REQUIRED = {
    "id", "topic", "name", "status", "coverage", "resolution", "value",
    "license", "url", "caveat", "access_mode", "license_status",
    "estimated_size_bytes", "sha256", "checksum_status",
}
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_]*$")
SHA256_PATTERN = re.compile(r"^[a-fA-F0-9]{64}$")

HYDROBASINS_V1C_REGIONS = {"af", "ar", "as", "au", "eu", "gr", "na", "sa", "si"}


def validate_hydrolakes_global_join(row):
    verification = row.get("verification", {})
    join = verification.get("global_nine_region_join")
    if join is None:
        if verification.get("spatial_join_status") == "global_nine_region_passed":
            raise ValueError("hydrolakes_v1: global join status requires a verification report")
        return
    if not isinstance(join, dict):
        raise ValueError("hydrolakes_v1: global_nine_region_join must be an object")
    regions = join.get("region_counts")
    if not isinstance(regions, list):
        raise ValueError("hydrolakes_v1: region_counts must be a list")
    codes = [item.get("region") for item in regions if isinstance(item, dict)]
    if len(codes) != len(regions) or set(codes) != HYDROBASINS_V1C_REGIONS or len(codes) != len(set(codes)):
        raise ValueError("hydrolakes_v1: region_counts must contain each of the nine HydroBASINS v1c regions exactly once")
    counts = [item.get("uniquely_matched_lake_points") for item in regions]
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in counts):
        raise ValueError("hydrolakes_v1: regional match counts must be non-negative integers")
    matched = join.get("uniquely_matched_lake_points")
    in_mask = join.get("lake_points_within_region_mask")
    if isinstance(matched, bool) or not isinstance(matched, int) or sum(counts) != matched or matched != in_mask:
        raise ValueError("hydrolakes_v1: regional counts must sum to the global in-mask match count")
    if join.get("regions_present") != 9 or join.get("regions_passed") != 9:
        raise ValueError("hydrolakes_v1: all nine expected regions must be present and passed")
    if join.get("global_coverage_complete") is not True:
        raise ValueError("hydrolakes_v1: global coverage flag requires all nine regions to pass")
    if join.get("unmatched_lake_points") != 0 or join.get("ambiguous_lake_points") != 0:
        raise ValueError("hydrolakes_v1: global join cannot pass with unmatched or ambiguous points")
    if join.get("aggregate_match_rate") != 1:
        raise ValueError("hydrolakes_v1: global join pass requires a 100% in-mask match rate")


def validate_catalog(data):
    if data.get("schema_version") != 2:
        raise ValueError("unsupported catalog schema; expected schema_version=2")
    rows = data.get("datasets")
    if not isinstance(rows, list) or not rows:
        raise ValueError("datasets must be a non-empty list")
    ids = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"datasets[{index}] must be an object")
        missing = REQUIRED - set(row)
        if missing:
            raise ValueError(f"{row.get('id', index)}: missing {sorted(missing)}")
        dataset_id = row["id"]
        if not isinstance(dataset_id, str) or not ID_PATTERN.fullmatch(dataset_id):
            raise ValueError(f"datasets[{index}]: invalid id")
        ids.append(dataset_id)
        for key in REQUIRED - {"estimated_size_bytes", "sha256"}:
            value = row[key]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{dataset_id}: {key} must be a non-empty string")
        if row["status"] not in ALLOWED_STATUS:
            raise ValueError(f"{dataset_id}: invalid status {row['status']!r}")
        if row["access_mode"] not in ALLOWED_ACCESS:
            raise ValueError(f"{dataset_id}: invalid access_mode {row['access_mode']!r}")
        if row["license_status"] not in ALLOWED_LICENSE:
            raise ValueError(f"{dataset_id}: invalid license_status {row['license_status']!r}")
        if row["checksum_status"] not in ALLOWED_CHECKSUM:
            raise ValueError(f"{dataset_id}: invalid checksum_status {row['checksum_status']!r}")
        parsed = urlparse(row["url"])
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"{dataset_id}: url must be an absolute HTTPS URL")
        size = row["estimated_size_bytes"]
        if size is not None and (isinstance(size, bool) or not isinstance(size, int) or size < 0):
            raise ValueError(f"{dataset_id}: estimated_size_bytes must be a non-negative integer or null")
        checksum = row["sha256"]
        if checksum is not None and (not isinstance(checksum, str) or not SHA256_PATTERN.fullmatch(checksum)):
            raise ValueError(f"{dataset_id}: sha256 must be 64 hexadecimal characters or null")
        if checksum is not None and row["checksum_status"] != "verified":
            raise ValueError(f"{dataset_id}: a SHA-256 value requires checksum_status=verified")
        if checksum is None and row["checksum_status"] == "verified":
            raise ValueError(f"{dataset_id}: verified checksum status requires a SHA-256 value")
        if dataset_id == "hydrolakes_v1":
            validate_hydrolakes_global_join(row)
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate dataset id")
    return {
        "total": len(rows),
        "status_counts": {status: sum(row["status"] == status for row in rows) for status in sorted(ALLOWED_STATUS)},
        "license_counts": {status: sum(row["license_status"] == status for row in rows) for status in sorted(ALLOWED_LICENSE)},
    }


def main():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    summary = validate_catalog(data)
    print(
        f"Validated {summary['total']} TimeAtlas datasets (schema v2); statuses: "
        + ", ".join(f"{key}={value}" for key, value in summary["status_counts"].items())
        + "; license states: "
        + ", ".join(f"{key}={value}" for key, value in summary["license_counts"].items())
    )


if __name__ == "__main__":
    main()
