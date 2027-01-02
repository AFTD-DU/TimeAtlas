import unittest

from build_hydrolakes_mvt import (
    ATTRIBUTES, clean_properties, lonlat_to_tile, mercator_tile_bounds, tile_range,
)


class HydroLakesTileTests(unittest.TestCase):
    def test_world_zoom_zero(self):
        self.assertEqual(lonlat_to_tile(0, 0, 0), (0, 0))

    def test_tile_coordinates_clamp_at_mercator_limit(self):
        self.assertEqual(lonlat_to_tile(0, 90, 2), (2, 0))
        self.assertEqual(lonlat_to_tile(0, -90, 2), (2, 3))

    def test_zoom_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            lonlat_to_tile(0, 0, 9)

    def test_tile_bounds_are_ordered(self):
        left, bottom, right, top = mercator_tile_bounds(1, 1, 2)
        self.assertLess(left, right)
        self.assertLess(bottom, top)

    def test_tile_range_contains_single_tile_geometry(self):
        bounds = mercator_tile_bounds(2, 1, 3)
        self.assertEqual(tile_range(bounds, 3), (2, 1, 2, 1))

    def test_property_whitelist_and_finite_values(self):
        props = clean_properties({
            "Hylak_id": 123, "Lake_area": 12.5, "Shore_len": float("nan"),
            "private_note": "must not leak"
        })
        self.assertEqual(props, {"Hylak_id": 123, "Lake_area": 12.5})
        self.assertEqual(set(props).issubset(set(ATTRIBUTES)), True)

    def test_property_string_numbers_normalized(self):
        self.assertEqual(clean_properties({"Hylak_id": "42", "Depth_avg": "3.25"}), {
            "Hylak_id": 42, "Depth_avg": 3.25
        })


if __name__ == "__main__":
    unittest.main()
