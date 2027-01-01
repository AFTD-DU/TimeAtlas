import json
import tempfile
import unittest
from pathlib import Path

from summarize_hydrorivers_regions import summarize, render


class HydroRIVERSGlobalSummaryTests(unittest.TestCase):
    def test_summarize_region_and_preserve_unresolved_as_regional(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "eu-status.json").write_text(json.dumps({"region": "eu", "status": "downloaded"}))
            (root / "eu-basins-status.json").write_text(json.dumps({"region": "eu", "status": "downloaded"}))
            (root / "eu-basins-join.json").write_text(json.dumps({
                "region_code": "eu", "valid": True,
                "basin_feature_count": 30, "river_feature_count": 100,
                "matched_hybas_l12_references": 100,
                "unmatched_hybas_l12_references": 0,
                "null_hybas_l12_references": 0,
            }))
            (root / "eu-features.json").write_text(json.dumps({
                "region_code": "eu", "valid": True,
                "layers": [{
                    "record_count": 100, "unique_hyriv_ids": 100,
                    "invalid_geometries": 0, "non_line_geometries": 0,
                    "downstream_links_nonzero": 80,
                    "downstream_links_resolving_inside_region": 70,
                    "downstream_links_not_in_regional_file": 10,
                }],
            }))
            report = summarize(root)
            self.assertEqual(report["downloaded_region_count"], 1)
            self.assertEqual(report["valid_region_count"], 1)
            self.assertEqual(report["record_count_total"], 100)
            self.assertEqual(report["downstream_links_outside_region_total"], 10)
            self.assertEqual(report["regions"][4]["basins_download_status"], "downloaded")
            self.assertEqual(report["basin_join_valid_region_count"], 1)
            self.assertEqual(report["basin_join_matched_total"], 100)
            self.assertEqual(report["basin_join_unmatched_total"], 0)
            self.assertIn("global link resolution", " ".join(report["limitations"]))
            self.assertIn("可能属于其他区域", render(report))

    def test_missing_region_report_is_not_zero_record_success(self):
        with tempfile.TemporaryDirectory() as temp:
            report = summarize(temp)
            self.assertEqual(report["downloaded_region_count"], 0)
            self.assertEqual(report["regions"][0]["download_status"], "missing_report")
            self.assertIsNone(report["regions"][0]["valid"])


if __name__ == "__main__":
    unittest.main()
