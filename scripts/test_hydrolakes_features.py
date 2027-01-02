import unittest
from shapely.geometry import Polygon
from validate_hydrolakes_features import diagnose_repair, finite_number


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

    def test_finite_number_rejects_missing_and_nonfinite_values(self):
        self.assertIsNone(finite_number(None))
        self.assertIsNone(finite_number("not-a-number"))
        self.assertIsNone(finite_number(float("nan")))
        self.assertIsNone(finite_number(float("inf")))


if __name__ == "__main__":
    unittest.main()
