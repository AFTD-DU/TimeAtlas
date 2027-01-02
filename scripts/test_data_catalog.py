import copy
import unittest

from check_data_catalog import validate_catalog


VALID = {
    "schema_version": 2,
    "datasets": [{
        "id": "sample_dataset", "topic": "population", "name": "Sample",
        "status": "candidate", "coverage": "Global", "resolution": "1 km",
        "value": "Population count", "license": "See source terms",
        "url": "https://example.org/data", "caveat": "Test fixture only",
        "access_mode": "official_catalog", "license_status": "unresolved",
        "estimated_size_bytes": None, "sha256": None, "checksum_status": "not_published",
    }],
}


class DataCatalogTests(unittest.TestCase):
    def test_valid_catalog(self):
        result = validate_catalog(copy.deepcopy(VALID))
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["status_counts"]["candidate"], 1)

    def test_rejects_duplicate_ids(self):
        data = copy.deepcopy(VALID)
        data["datasets"].append(copy.deepcopy(data["datasets"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_catalog(data)

    def test_rejects_non_https_url(self):
        data = copy.deepcopy(VALID)
        data["datasets"][0]["url"] = "http://example.org/data"
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            validate_catalog(data)

    def test_rejects_invalid_sha256(self):
        data = copy.deepcopy(VALID)
        data["datasets"][0]["sha256"] = "abc123"
        with self.assertRaisesRegex(ValueError, "64 hexadecimal"):
            validate_catalog(data)

    def test_verified_checksum_requires_hash(self):
        data = copy.deepcopy(VALID)
        data["datasets"][0]["checksum_status"] = "verified"
        with self.assertRaisesRegex(ValueError, "requires a SHA-256"):
            validate_catalog(data)

    def test_rejects_negative_size(self):
        data = copy.deepcopy(VALID)
        data["datasets"][0]["estimated_size_bytes"] = -1
        with self.assertRaisesRegex(ValueError, "non-negative"):
            validate_catalog(data)

    def test_rejects_unknown_license_state(self):
        data = copy.deepcopy(VALID)
        data["datasets"][0]["license_status"] = "free"
        with self.assertRaisesRegex(ValueError, "license_status"):
            validate_catalog(data)

    def hydrolakes_catalog(self):
        data = copy.deepcopy(VALID)
        regions = ["af", "ar", "as", "au", "eu", "gr", "na", "sa", "si"]
        data["datasets"].append({
            "id": "hydrolakes_v1", "topic": "hydrology", "name": "HydroLAKES v1",
            "status": "verified_not_integrated", "coverage": "Global", "resolution": "Polygon",
            "value": "Lake polygons", "license": "CC BY 4.0",
            "url": "https://example.org/hydrolakes", "caveat": "Audit fixture",
            "access_mode": "official_download", "license_status": "verified_open",
            "estimated_size_bytes": None, "sha256": None, "checksum_status": "not_published",
            "verification": {
                "spatial_join_status": "global_nine_region_passed",
                "global_nine_region_join": {
                    "region_counts": [{"region": code, "uniquely_matched_lake_points": 1} for code in regions],
                    "uniquely_matched_lake_points": 9,
                    "lake_points_within_region_mask": 9,
                    "regions_present": 9, "regions_passed": 9,
                    "global_coverage_complete": True,
                    "unmatched_lake_points": 0, "ambiguous_lake_points": 0,
                    "aggregate_match_rate": 1,
                },
            },
        })
        return data

    def test_validates_hydrolakes_nine_region_join_totals(self):
        result = validate_catalog(self.hydrolakes_catalog())
        self.assertEqual(result["total"], 2)

    def test_rejects_hydrolakes_regional_count_mismatch(self):
        data = self.hydrolakes_catalog()
        join = data["datasets"][1]["verification"]["global_nine_region_join"]
        join["region_counts"][0]["uniquely_matched_lake_points"] = 2
        with self.assertRaisesRegex(ValueError, "regional counts must sum"):
            validate_catalog(data)

    def test_rejects_missing_hydrolakes_region(self):
        data = self.hydrolakes_catalog()
        join = data["datasets"][1]["verification"]["global_nine_region_join"]
        join["region_counts"].pop()
        with self.assertRaisesRegex(ValueError, "each of the nine"):
            validate_catalog(data)

    def test_rejects_false_hydrolakes_global_pass(self):
        data = self.hydrolakes_catalog()
        join = data["datasets"][1]["verification"]["global_nine_region_join"]
        join["global_coverage_complete"] = False
        with self.assertRaisesRegex(ValueError, "global coverage flag"):
            validate_catalog(data)


if __name__ == "__main__":
    unittest.main()
