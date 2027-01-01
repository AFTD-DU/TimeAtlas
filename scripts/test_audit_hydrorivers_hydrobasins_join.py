import unittest

from audit_hydrobasins import normalize_identifier


class HydroRiversBasinJoinTests(unittest.TestCase):
    def test_join_identifier_normalization(self):
        self.assertEqual(normalize_identifier(2012345670), "2012345670")
        self.assertEqual(normalize_identifier("2012345670.0"), "2012345670")
        self.assertEqual(normalize_identifier(None), None)
        self.assertEqual(normalize_identifier(0), "0")


if __name__ == "__main__":
    unittest.main()
