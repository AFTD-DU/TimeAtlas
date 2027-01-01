import unittest
from inspect_ghsl_s3_inventory import build_inventory, classify_key, parse_listing_xml


class GhslS3InventoryTests(unittest.TestCase):
    def test_classifies_global_100m_mollweide_key(self):
        item = classify_key("ghs-pop/GHS_POP_E1975_GLOBE_R2023A_54009_100_V1_0.tif")
        self.assertEqual(item["epoch"], 1975)
        self.assertEqual(item["temporal_status"], "estimate")
        self.assertEqual(item["crs"], "EPSG:54009")
        self.assertEqual(item["resolution"], 100)
        self.assertEqual(item["resolution_unit"], "metre")
        self.assertEqual(item["version"], "V1_0")

    def test_classifies_wgs84_arcsecond_key(self):
        item = classify_key("GHS_POP_E2030_GLOBE_R2023A_4326_30ss_V1_0.tif")
        self.assertEqual(item["epoch"], 2030)
        self.assertEqual(item["temporal_status"], "projection")
        self.assertEqual(item["crs"], "EPSG:4326")
        self.assertEqual(item["resolution"], 30)
        self.assertEqual(item["resolution_unit"], "arc-second")

    def test_classifies_wgs84_three_arcsecond_key(self):
        item = classify_key("GHS_POP_E2000_GLOBE_R2023A_4326_3ss_V1_0.tif")
        self.assertEqual(item["epoch"], 2000)
        self.assertEqual(item["temporal_status"], "estimate")
        self.assertEqual(item["crs"], "EPSG:4326")
        self.assertEqual(item["resolution"], 3)
        self.assertEqual(item["resolution_unit"], "arc-second")

    def test_rejects_unexpected_epoch_or_product(self):
        self.assertIsNone(classify_key("GHS_POP_E2040_GLOBE_R2023A_54009_100_V1_0.tif"))
        self.assertIsNone(classify_key("GHS_BUILT_E2020_GLOBE_R2023A_54009_100_V1_0.tif"))

    def test_parses_s3_xml_and_builds_epoch_inventory(self):
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
          <IsTruncated>false</IsTruncated>
          <Contents><Key>ghs-pop/GHS_POP_E1975_GLOBE_R2023A_54009_100_V1_0.tif</Key>
            <LastModified>2026-01-01T00:00:00.000Z</LastModified><ETag>"opaque-tag"</ETag><Size>1234</Size></Contents>
          <Contents><Key>ghs-pop/GHS_POP_E1980_GLOBE_R2023A_54009_100_V1_0.tif</Key>
            <ETag>"another-tag"</ETag><Size>2345</Size></Contents>
          <Contents><Key>ghs-pop/readme.txt</Key><Size>10</Size></Contents>
        </ListBucketResult>"""
        page = parse_listing_xml(xml)
        self.assertFalse(page["is_truncated"])
        self.assertEqual(len(page["objects"]), 3)
        report = build_inventory(page["objects"])
        self.assertEqual(report["object_count"], 2)
        profile = report["profiles"][0]
        self.assertEqual(profile["epochs"], [1975, 1980])
        self.assertEqual(profile["epoch_semantics"], [
            {"epoch": 1975, "status": "estimate"},
            {"epoch": 1980, "status": "estimate"},
        ])
        self.assertIn(1985, profile["missing_expected_epochs"])
        self.assertEqual(profile["total_bytes"], 3579)
        self.assertEqual(report["ignored_keys"], ["ghs-pop/readme.txt"])
        self.assertIn("not assumed to be MD5", " ".join(report["limitations"]))

    def test_reads_pagination_token(self):
        page = parse_listing_xml("<ListBucketResult><IsTruncated>true</IsTruncated><NextContinuationToken>next-page-token</NextContinuationToken></ListBucketResult>")
        self.assertTrue(page["is_truncated"])
        self.assertEqual(page["next_token"], "next-page-token")


if __name__ == "__main__":
    unittest.main()
