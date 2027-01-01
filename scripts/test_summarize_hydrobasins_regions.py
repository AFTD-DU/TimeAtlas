import json
import tempfile
import unittest
from pathlib import Path

from summarize_hydrobasins_regions import summarize, render


class GlobalHydroBASINSSummaryTests(unittest.TestCase):
    def test_summarize_all_region_reports_without_treating_nested_levels_as_unique(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "af-status.json").write_text(json.dumps({"region": "af", "status": "downloaded"}))
            (root / "af-audit.json").write_text(json.dumps({
                "region_code": "af", "valid": True, "geometry_valid": False,
                "total_features_across_nested_levels": 120,
                "levels": [
                    {"level": 11, "feature_count": 40, "invalid_geometries": 1, "out_of_range_bounds": 0},
                    {"level": 12, "feature_count": 30, "invalid_geometries": 2, "out_of_range_bounds": 0},
                ],
                "errors": [], "warnings": ["source geometry issue"],
            }))
            report = summarize(root)
            self.assertEqual(report["downloaded_region_count"], 1)
            self.assertEqual(report["l12_feature_total"], 30)
            self.assertEqual(report["nested_level_feature_total"], 120)
            self.assertEqual(report["invalid_geometry_l12_total"], 2)
            self.assertEqual(report["regions"][0]["structural_valid"], True)
            self.assertEqual(report["regions"][0]["geometry_valid"], False)
            markdown = render(report)
            self.assertIn("非洲 (af)", markdown)
            self.assertIn("不可视为独立流域数", markdown)

    def test_missing_region_is_not_reported_as_zero_data(self):
        with tempfile.TemporaryDirectory() as temp:
            report = summarize(temp)
            self.assertEqual(report["downloaded_region_count"], 0)
            self.assertEqual(report["regions"][0]["download_status"], "missing_report")
            self.assertIsNone(report["regions"][0]["finest_level_features"])


if __name__ == "__main__":
    unittest.main()
