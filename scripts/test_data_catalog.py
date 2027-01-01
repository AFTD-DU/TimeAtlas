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


if __name__ == "__main__":
    unittest.main()
