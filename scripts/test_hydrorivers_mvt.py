import math
import unittest

from build_hydrorivers_mvt import (
    ATTRIBUTES,
    ATTRIBUTE_DEFINITIONS,
    WEB_MERCATOR_LIMIT,
    clean_properties,
    lonlat_to_tile,
    mercator_tile_bounds,
    tile_range_for_mercator_bounds,
    tiles_for_bbox,
)


class HydroRiversMvtTests(unittest.TestCase):
    def test_world_tile_bounds_cover_web_mercator_world(self):
        bounds = mercator_tile_bounds(0, 0, 0)
        self.assertAlmostEqual(bounds[0], -WEB_MERCATOR_LIMIT)
        self.assertAlmostEqual(bounds[1], -WEB_MERCATOR_LIMIT)
        self.assertAlmostEqual(bounds[2], WEB_MERCATOR_LIMIT)
        self.assertAlmostEqual(bounds[3], WEB_MERCATOR_LIMIT)

    def test_lonlat_xyz_index_is_valid_and_clamped(self):
        self.assertEqual(lonlat_to_tile(0, 0, 0), (0, 0))
        x, y = lonlat_to_tile(180, 90, 4)
        self.assertEqual(x, 15)
        self.assertEqual(y, 0)
        self.assertEqual(lonlat_to_tile(-180, -90, 4), (0, 15))

    def test_regional_bbox_returns_nonempty_tile_range(self):
        x0, y0, x1, y1 = tiles_for_bbox((-5, 42, 25, 60), 4)
        self.assertLessEqual(x0, x1)
        self.assertLessEqual(y0, y1)
        self.assertGreater((x1 - x0 + 1) * (y1 - y0 + 1), 1)

    def test_mercator_bounds_map_to_their_own_xyz_tile(self):
        for zoom in range(0, 6):
            x, y = lonlat_to_tile(12.0, 48.0, zoom)
            bounds = mercator_tile_bounds(x, y, zoom)
            self.assertEqual(tile_range_for_mercator_bounds(bounds, zoom), (x, y, x, y))

    def test_only_documented_source_attributes_are_retained(self):
        values = {
            "HYRIV_ID": 123,
            "NEXT_DOWN": 456,
            "HYBAS_L12": 789,
            "LENGTH_KM": 12.5,
            "CATCH_SKM": None,
            "ORD_STRA": 4,
            "DIS_AV_CMS": math.nan,
            "UNEXPECTED": "must not leak",
        }
        cleaned = clean_properties(values)
        self.assertEqual(set(cleaned), {"HYRIV_ID", "NEXT_DOWN", "HYBAS_L12", "LENGTH_KM", "ORD_STRA"})
        self.assertEqual(cleaned["HYRIV_ID"], 123)
        self.assertNotIn("CATCH_SKM", cleaned)
        self.assertNotIn("DIS_AV_CMS", cleaned)
        self.assertNotIn("UNEXPECTED", cleaned)
        self.assertEqual(len(ATTRIBUTES), 14)

    def test_attribute_definitions_cover_every_retained_field(self):
        self.assertEqual(set(ATTRIBUTE_DEFINITIONS), set(ATTRIBUTES))
        self.assertEqual(ATTRIBUTE_DEFINITIONS["LENGTH_KM"]["unit"], "km")
        self.assertEqual(ATTRIBUTE_DEFINITIONS["CATCH_SKM"]["unit"], "km2")
        self.assertEqual(ATTRIBUTE_DEFINITIONS["DIS_AV_CMS"]["unit"], "m3/s")
        self.assertEqual(ATTRIBUTE_DEFINITIONS["DIST_DN_KM"]["unit"], "km")
        self.assertEqual(ATTRIBUTE_DEFINITIONS["UPLAND_SKM"]["unit"], "km2")
        self.assertIn("MAIN_RIV", ATTRIBUTES)
        self.assertIn("ENDORHEIC", ATTRIBUTES)

    def test_invalid_bbox_is_rejected(self):
        with self.assertRaises(ValueError):
            tiles_for_bbox((20, 10, -20, 30), 4)


if __name__ == "__main__":
    unittest.main()
