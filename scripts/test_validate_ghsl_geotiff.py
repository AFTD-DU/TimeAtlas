import unittest
try:
    import numpy as np
except ImportError:
    np = None
from validate_ghsl_geotiff import scan_all_pixels, sample_key


class FakeDataset:
    width = 4
    height = 2

    def block_windows(self, band):
        yield (0, 0), (0, 0, 4, 1)
        yield (0, 1), (0, 1, 4, 1)

    def read(self, band, window, masked=True):
        row = window[1]
        data = np.array([[0, 1, 2, 3] if row == 0 else [4, -200, 6, 7]], dtype=np.float32)
        mask = [[False, False, False, False] if row == 0 else [False, True, False, False]]
        return np.ma.array(data, mask=mask)


@unittest.skipIf(np is None, "NumPy is installed only in the dedicated GHSL workflow")
class GhslFullRasterScanTests(unittest.TestCase):
    def test_builds_epoch_specific_official_object_keys(self):
        epochs = (1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030)
        for epoch in epochs:
            self.assertIn(f'/{epoch}/GHS_POP_E{epoch}_', sample_key(epoch))
        with self.assertRaises(ValueError):
            sample_key(2022)

    def test_scans_every_pixel_and_distinguishes_nodata_from_zero(self):
        result = scan_all_pixels(FakeDataset(), np)
        self.assertTrue(result["pixel_scan_passed"])
        self.assertEqual(result["total_pixels"], 8)
        self.assertEqual(result["nodata_pixels"], 1)
        self.assertEqual(result["zero_pixels"], 1)
        self.assertEqual(result["valid_nonnegative_pixels"], 7)
        self.assertEqual(result["valid_min"], 0)
        self.assertEqual(result["valid_max"], 7)
        self.assertEqual(result["valid_sum"], 23)

    def test_detects_negative_valid_pixels(self):
        class NegativeDataset(FakeDataset):
            height = 1
            def block_windows(self, band):
                yield (0, 0), (0, 0, 4, 1)
            def read(self, band, window, masked=True):
                return np.ma.array([[-1, 1, 2, 3]], mask=[[False, False, False, False]])
        result = scan_all_pixels(NegativeDataset(), np)
        self.assertEqual(result["negative_valid_pixels"], 1)
        self.assertFalse(result["pixel_scan_passed"])

    def test_detects_non_finite_valid_pixels(self):
        class NonFiniteDataset(FakeDataset):
            height = 1
            def block_windows(self, band):
                yield (0, 0), (0, 0, 4, 1)
            def read(self, band, window, masked=True):
                return np.ma.array([[float("nan"), 1, 2, 3]], mask=[[False, False, False, False]])
        result = scan_all_pixels(NonFiniteDataset(), np)
        self.assertEqual(result["non_finite_valid_pixels"], 1)
        self.assertFalse(result["pixel_scan_passed"])


if __name__ == "__main__":
    unittest.main()
