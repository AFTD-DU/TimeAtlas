import unittest

from audit_hydrobasins import bounds_outside_wgs84, normalize_identifier, parent_pfaf_code


class HydroBASINSHelpersTests(unittest.TestCase):
    def test_normalize_identifier_preserves_null_and_integer_values(self):
        self.assertIsNone(normalize_identifier(None))
        self.assertEqual(normalize_identifier(0), "0")
        self.assertEqual(normalize_identifier(123), "123")
        self.assertEqual(normalize_identifier(123.0), "123")
        self.assertEqual(normalize_identifier(" 456 "), "456")
        self.assertEqual(normalize_identifier("789.0"), "789")


    def test_wgs84_bounds_allow_tiny_dateline_rounding_without_clamping(self):
        self.assertFalse(bounds_outside_wgs84((94.0, -55.0, 180.00064, 24.0)))
        self.assertTrue(bounds_outside_wgs84((94.0, -55.0, 180.01, 24.0)))
        self.assertTrue(bounds_outside_wgs84((-181.0, -55.0, 170.0, 24.0)))

    def test_parent_pfaf_code_removes_one_level_digit(self):
        self.assertEqual(parent_pfaf_code("234567"), "23456")
        self.assertEqual(parent_pfaf_code(234567), "23456")
        self.assertIsNone(parent_pfaf_code("2"))
        self.assertIsNone(parent_pfaf_code("2A34"))
        self.assertIsNone(parent_pfaf_code(None))


if __name__ == "__main__":
    unittest.main()
