import unittest
from unittest.mock import MagicMock, patch

from check_ghsl_tile_http import (
    PNG_END,
    PNG_SIGNATURE,
    SUPPORTED_EPOCHS,
    USER_AGENT,
    check_tile,
    tile_url,
)


class GhslTileHttpTests(unittest.TestCase):
    def test_builds_only_supported_epoch_urls(self):
        self.assertEqual(
            tile_url(1975, 0, 0, 0),
            "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/1975/1km/0/0/0.png",
        )
        with self.assertRaisesRegex(ValueError, "Unsupported GHSL epoch"):
            tile_url(2025, 0, 0, 0)

    def test_rejects_invalid_xyz_coordinates(self):
        with self.assertRaisesRegex(ValueError, "Invalid XYZ"):
            tile_url(2020, 1, 2, 0)

    @patch("check_ghsl_tile_http.urlopen")
    def test_accepts_valid_png_response(self, mocked_urlopen):
        response = MagicMock()
        response.status = 200
        response.headers.get_content_type.return_value = "image/png"
        response.read.return_value = PNG_SIGNATURE + b'payload' + PNG_END
        response.__enter__.return_value = response
        mocked_urlopen.return_value = response

        result = check_tile(tile_url(2020, 0, 0, 0))

        self.assertEqual(result["status"], 200)
        self.assertTrue(result["png_signature"])
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), USER_AGENT)

    @patch("check_ghsl_tile_http.urlopen")
    def test_rejects_non_png_content_type(self, mocked_urlopen):
        response = MagicMock()
        response.status = 200
        response.headers.get_content_type.return_value = "text/plain"
        response.read.return_value = PNG_SIGNATURE
        response.__enter__.return_value = response
        mocked_urlopen.return_value = response

        with self.assertRaisesRegex(RuntimeError, "Expected image/png"):
            check_tile(tile_url(2020, 0, 0, 0))

    @patch("check_ghsl_tile_http.urlopen")
    def test_rejects_truncated_png(self, mocked_urlopen):
        response = MagicMock()
        response.status = 200
        response.headers.get_content_type.return_value = "image/png"
        response.read.return_value = PNG_SIGNATURE + b"partial"
        response.__enter__.return_value = response
        mocked_urlopen.return_value = response

        with self.assertRaisesRegex(RuntimeError, "missing IEND"):
            check_tile(tile_url(2020, 0, 0, 0))

    @patch("check_ghsl_tile_http.urlopen")
    def test_rejects_invalid_png_signature(self, mocked_urlopen):
        response = MagicMock()
        response.status = 200
        response.headers.get_content_type.return_value = "image/png"
        response.read.return_value = b"not-a-png"
        response.__enter__.return_value = response
        mocked_urlopen.return_value = response

        with self.assertRaisesRegex(RuntimeError, "Invalid PNG signature"):
            check_tile(tile_url(2020, 0, 0, 0))

    def test_expected_epochs_are_four_audited_years(self):
        self.assertEqual(SUPPORTED_EPOCHS, (1975, 2000, 2010, 2020))


if __name__ == "__main__":
    unittest.main()
