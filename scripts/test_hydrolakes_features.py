import unittest
from shapely.geometry import Polygon
from validate_hydrolakes_features import diagnose_repair, finite_number, geodesic_polygonal_area_m2


class HydroLakesAuditTests(unittest.TestCase):
    def test_finite_number_accepts_numeric_values(self):
        self.assertEqual(finite_number(12), 12.0)
        self.assertEqual(finite_number("0.25"), 0.25)

    def test_repair_diagnostic_reports_valid_polygonal_output(self):
        invalid = Polygon([(0, 0), (4, 0), (4, 4), (0, 4), (0, 0)], holes=[[(5, 5), (6, 5), (6, 6), (5, 6), (5, 5)]])
        self.assertFalse(invalid.is_valid)
        result = diagnose_repair(invalid)
        self.assertTrue(result["repaired_is_valid"])
        self.assertGreater(result["polygon_part_count"], 0)
        self.assertIn("relative_planar_area_change", result)
        self.assertIn("relative_geodesic_area_change", result)
        self.assertIn("geodesic_area_method", result)
        self.assertGreater(result["repaired_geodesic_area_m2"], 0)

    def test_geodesic_area_uses_wgs84_square_meters(self):
        # A one-degree square near the equator is approximately 12,300 km².
        polygon = Polygon([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)])
        area = geodesic_polygonal_area_m2(polygon)
        self.assertGreater(area, 12.0e9)
        self.assertLess(area, 12.5e9)

    def test_finite_number_rejects_missing_and_nonfinite_values(self):
        self.assertIsNone(finite_number(None))
        self.assertIsNone(finite_number("not-a-number"))
        self.assertIsNone(finite_number(float("nan")))
        self.assertIsNone(finite_number(float("inf")))


if __name__ == "__main__":
    unittest.main()
