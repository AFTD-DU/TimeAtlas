from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReleaseAndTimelineContractTests(unittest.TestCase):
    def test_app_version_matches_gradle_version(self):
        gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
        activity = (ROOT / "app/src/main/java/cn/timeatlas/app/MainActivity.kt").read_text(encoding="utf-8")
        gradle_version = re.search(r'versionName\s*=\s*"([^"]+)"', gradle)
        app_version = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', activity)
        self.assertIsNotNone(gradle_version)
        self.assertIsNotNone(app_version)
        self.assertEqual(gradle_version.group(1), app_version.group(1))

    def test_timeline_covers_hyde_period_without_claiming_data_is_integrated(self):
        timeline = (ROOT / "app/src/main/java/cn/timeatlas/app/HistoricalTimeline.kt").read_text(encoding="utf-8")
        self.assertIn("valueRange = -9999f..2023f", timeline)
        self.assertIn("selectedYear in 1886..2019", timeline)
        self.assertIn('labelProperty = "statename"', timeline)
        self.assertIn('idProperty = "fid"', timeline)
        self.assertIn("require(year in 1886..2019)", timeline)
        self.assertIn("1 - selectedYear", timeline)
        self.assertIn("yearInput", timeline)
        self.assertIn("era_prehistory", timeline)

    def test_cshapes_fetch_is_gated_to_its_actual_coverage(self):
        timeline = (ROOT / "app/src/main/java/cn/timeatlas/app/HistoricalTimeline.kt").read_text(encoding="utf-8")
        self.assertIn("enabled = !loading && hasCShapesData", timeline)
        self.assertNotIn("valueRange = 1886f..2019f", timeline)


if __name__ == "__main__":
    unittest.main()
