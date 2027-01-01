from pathlib import Path
import tempfile
import unittest
import zipfile

from inspect_hyde_archive import inspect_archive, parse_year, read_ascii_header

HEADER = """ncols 4320
nrows 2160
xllcorner -180
yllcorner -90
cellsize 0.0833333333333
NODATA_value -9999
"""


class HydeArchiveTests(unittest.TestCase):
    def test_bce_and_ce_year_conversion_has_no_year_zero(self):
        self.assertEqual(parse_year("popc_10000BC.asc"), (-9999, "BCE"))
        self.assertEqual(parse_year("popc_10000.asc", "yearBC_pop.zip"), (-9999, "BCE"))
        self.assertEqual(parse_year("popc_2023.asc", "yearAD_pop.zip"), (2023, "CE"))
        self.assertIsNone(parse_year("popc_1000.asc"))
        self.assertEqual(parse_year("popc_1AD.asc"), (1, "CE"))
        self.assertIsNone(parse_year("popc_10001BC.asc"))

    def test_ascii_header_matches_global_five_arc_minute_grid(self):
        header = read_ascii_header(HEADER.encode("ascii"))
        self.assertEqual(header["ncols"], 4320)
        self.assertEqual(header["nrows"], 2160)
        self.assertAlmostEqual(header["cellsize"], 1 / 12, places=5)
        self.assertEqual(header["nodata_value"], -9999)


    def test_streaming_value_scan_checks_cell_count_nodata_and_zero(self):
        import io
        from inspect_hyde_archive import scan_ascii_values

        header = {"ncols": 3, "nrows": 2, "nodata_value": -9999.0}
        result = scan_ascii_values(io.StringIO("0 1 2\n3 -9999 5\n"), header)
        self.assertTrue(result["values_valid"])
        self.assertEqual(result["actual_cell_count"], 6)
        self.assertEqual(result["nodata_cell_count"], 1)
        self.assertEqual(result["zero_cell_count"], 1)
        self.assertEqual(result["valid_min"], 0)
        self.assertEqual(result["valid_max"], 5)

    def test_streaming_value_scan_rejects_truncated_and_negative_grids(self):
        import io
        from inspect_hyde_archive import scan_ascii_values

        header = {"ncols": 3, "nrows": 2, "nodata_value": -9999.0}
        truncated = scan_ascii_values(io.StringIO("1 2 3\n4 5\n"), header)
        self.assertFalse(truncated["cell_count_matches"])
        self.assertFalse(truncated["values_valid"])
        negative = scan_ascii_values(io.StringIO("1 2 3\n4 -2 6\n"), header)
        self.assertEqual(negative["negative_cell_count"], 1)
        self.assertFalse(negative["values_valid"])

    def test_streaming_value_scan_rejects_non_finite_cells(self):
        import io
        from inspect_hyde_archive import scan_ascii_values

        header = {"ncols": 2, "nrows": 1, "nodata_value": -9999.0}
        result = scan_ascii_values(io.StringIO("1 NaN\n"), header)
        self.assertEqual(result["non_finite_cell_count"], 1)
        self.assertFalse(result["values_valid"])


    def test_zip_report_reads_headers_without_extracting_grid(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "yearBC_pop.zip"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("popc_10000.asc", HEADER + "0 0 0\n")
                archive.writestr("popd_1000.asc", HEADER + "0 0 0\n")
                archive.writestr("readme.txt", "not a raster")
            report = inspect_archive(str(path))
        self.assertEqual(report["raster_count"], 2)
        self.assertTrue(report["archive_header_validation_passed"])
        self.assertEqual(report["rasters"][0]["year_display"], "10000 BCE")
        self.assertEqual(report["rasters"][1]["year_display"], "1000 BCE")


if __name__ == "__main__":
    unittest.main()
