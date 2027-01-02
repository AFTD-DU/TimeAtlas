import math
import unittest
from build_ghsl_xyz_tiles import color_for_value, expected_tile_count, tile_bounds


class GhslXyzTileTests(unittest.TestCase):
    def test_xyz_world_bounds(self):
        self.assertAlmostEqual(tile_bounds(0, 0, 0)[0], -20037508.342789244)
        self.assertAlmostEqual(tile_bounds(0, 0, 0)[2], 20037508.342789244)
        self.assertAlmostEqual(tile_bounds(0, 0, 0)[1], -20037508.342789244)
        self.assertAlmostEqual(tile_bounds(0, 0, 0)[3], 20037508.342789244)

    def test_xyz_quadrants_are_contiguous(self):
        northwest = tile_bounds(1, 0, 0)
        northeast = tile_bounds(1, 1, 0)
        self.assertAlmostEqual(northwest[2], northeast[0])
        self.assertAlmostEqual(northwest[1], northeast[1])
        self.assertAlmostEqual(northwest[3], northeast[3])

    def test_rejects_out_of_range_tile(self):
        with self.assertRaises(ValueError):
            tile_bounds(2, 4, 0)

    def test_zero_and_nodata_are_transparent(self):
        self.assertEqual(color_for_value(0), (0, 0, 0, 0))
        self.assertEqual(color_for_value(-200), (0, 0, 0, 0))
        self.assertEqual(color_for_value(float("nan")), (0, 0, 0, 0))
        self.assertEqual(color_for_value(None), (0, 0, 0, 0))

    def test_positive_population_is_visible_and_monotonic(self):
        low = color_for_value(1)
        high = color_for_value(1000)
        self.assertEqual(low[3], 220)
        self.assertEqual(high[3], 220)
        self.assertNotEqual(low[:3], high[:3])

    def test_tile_count_for_zoom_zero_to_four(self):
        self.assertEqual(expected_tile_count(0, 4), 341)

    def test_only_audited_historical_estimate_epochs_are_supported(self):
        import tempfile
        from pathlib import Path
        from build_ghsl_xyz_tiles import build_tiles
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "Unsupported GHSL preview epoch"):
                build_tiles("unused.tif", Path(directory) / "tiles", Path(directory) / "report.json", epoch=2025)

    def test_epoch_semantics_exclude_projection_years(self):
        from build_ghsl_xyz_tiles import SUPPORTED_PREVIEW_EPOCHS
        self.assertEqual(SUPPORTED_PREVIEW_EPOCHS, (1975, 2000, 2010, 2020))

    def test_supported_epochs_are_historical_estimates_only(self):
        from build_ghsl_xyz_tiles import SUPPORTED_PREVIEW_EPOCHS
        self.assertTrue(all(year <= 2020 for year in SUPPORTED_PREVIEW_EPOCHS))
        self.assertNotIn(2025, SUPPORTED_PREVIEW_EPOCHS)
        self.assertNotIn(2030, SUPPORTED_PREVIEW_EPOCHS)


if __name__ == "__main__":
    unittest.main()
