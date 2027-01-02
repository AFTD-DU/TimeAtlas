import unittest
from validate_hydrolakes_features import finite_number


class HydroLakesAuditTests(unittest.TestCase):
    def test_finite_number_accepts_numeric_values(self):
        self.assertEqual(finite_number(12), 12.0)
        self.assertEqual(finite_number("0.25"), 0.25)

    def test_finite_number_rejects_missing_and_nonfinite_values(self):
        self.assertIsNone(finite_number(None))
        self.assertIsNone(finite_number("not-a-number"))
        self.assertIsNone(finite_number(float("nan")))
        self.assertIsNone(finite_number(float("inf")))


if __name__ == "__main__":
    unittest.main()
