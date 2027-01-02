import json
from pathlib import Path
import tempfile
import unittest

from summarize_hydrolakes_hydrobasins_join import summarize


class HydroLAKESJoinSummaryTests(unittest.TestCase):
    def write_report(self, root, region, valid=True, matched=10, within=10):
        report = {
            "region_code": region,
            "valid": valid,
            "lake_features_scanned": 100,
            "lake_points_within_region_mask": within,
            "uniquely_matched_lake_points": matched,
            "unmatched_lake_points": within - matched,
            "ambiguous_lake_points": 0,
            "lake_points_missing_or_invalid": 0,
            "distinct_hybas_ids_referenced": 5,
            "unreferenced_basin_ids_within_region_layer": 2,
            "errors": [] if valid else ["sample mismatch"],
        }
        (root / f"hydrolakes-{region}-hydrobasins-join.json").write_text(json.dumps(report), encoding="utf-8")

    def test_nine_region_summary_requires_all_nine_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for region in ("af", "ar", "as", "au", "eu", "gr", "na", "sa"):
                self.write_report(root, region)
            result = summarize(root)
        self.assertEqual(result["region_count"], 9)
        self.assertEqual(result["regions_passed"], 8)
        self.assertFalse(result["all_regions_passed"])
        self.assertEqual(result["regions_failed_or_incomplete"]["si"], "missing_report")
        self.assertAlmostEqual(result["aggregate_match_rate"], 1.0)
        self.assertFalse(result["global_coverage_complete"])
        self.assertFalse(result["all_regions_passed"])
        self.assertFalse(result["all_selected_regions_passed"])

    def test_quality_failure_and_download_failure_are_not_hidden(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_report(root, "eu", valid=False, matched=8, within=10)
            (root / "hydrolakes-af-join-status.json").write_text(
                json.dumps({"region": "af", "status": "download_failed", "source_url": "https://example.invalid/data.zip"}),
                encoding="utf-8",
            )
            result = summarize(root, ["eu", "af"])
        self.assertFalse(result["all_regions_passed"])
        self.assertEqual(result["regions_failed_or_incomplete"]["eu"], "quality_failed")
        self.assertEqual(result["regions_failed_or_incomplete"]["af"], "download_failed")
        self.assertAlmostEqual(result["aggregate_match_rate"], 0.8)
        self.assertFalse(result["global_coverage_complete"])
        self.assertFalse(result["all_regions_passed"])

    def test_region_mismatch_is_not_counted_as_success(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_report(root, "eu")
            path = root / "hydrolakes-eu-hydrobasins-join.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["region_code"] = "af"
            path.write_text(json.dumps(payload), encoding="utf-8")
            result = summarize(root, ["eu"])
        self.assertFalse(result["all_regions_passed"])
        self.assertEqual(result["regions_failed_or_incomplete"]["eu"], "region_mismatch")

    def test_selected_region_pass_is_not_mislabeled_as_global_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_report(root, "eu")
            result = summarize(root, ["eu"])
        self.assertTrue(result["all_selected_regions_passed"])
        self.assertFalse(result["all_regions_passed"])
        self.assertFalse(result["global_coverage_complete"])
        self.assertTrue(result["all_expected_regions_present"])

    def test_unknown_status_does_not_count_as_present_region(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "hydrolakes-eu-join-status.json").write_text(
                json.dumps({"region": "eu", "status": "maybe_passed"}),
                encoding="utf-8",
            )
            result = summarize(root, ["eu"])
        self.assertEqual(result["regions_present"], 0)
        self.assertFalse(result["all_expected_regions_present"])
        self.assertFalse(result["global_coverage_complete"])
        self.assertFalse(result["all_selected_regions_passed"])

    def test_unknown_region_is_rejected(self):
        with self.assertRaises(ValueError):
            summarize(".", ["xx"])


if __name__ == "__main__":
    unittest.main()
