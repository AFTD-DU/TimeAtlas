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


if __name__ == "__main__":
    unittest.main()
