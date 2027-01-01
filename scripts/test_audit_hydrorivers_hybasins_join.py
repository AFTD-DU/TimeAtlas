import unittest
from audit_hydrorivers_hybasins_join import normalize_id


class HydroRIVERSHydroBASINSJoinTests(unittest.TestCase):
    def test_normalize_numeric_ids(self):
        self.assertEqual(normalize_id(1234567890), "1234567890")
        self.assertEqual(normalize_id(1234567890.0), "1234567890")
        self.assertEqual(normalize_id("1234567890.0"), "1234567890")

    def test_normalize_missing_or_invalid_ids(self):
        self.assertIsNone(normalize_id(None))
        self.assertIsNone(normalize_id(""))
        self.assertIsNone(normalize_id(True))

    def test_preserve_non_numeric_source_identifier(self):
        self.assertEqual(normalize_id("  basin-A "), "basin-A")


if __name__ == "__main__":
    unittest.main()
