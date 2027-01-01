import tempfile
import unittest
import zipfile
from pathlib import Path

import fiona
from shapely.geometry import LineString, mapping

from validate_hydrosheds_features import validate_archive


class HydroRiversFeatureTests(unittest.TestCase):
    def test_validates_ids_geometries_and_local_downstream_link(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shp = root / "HydroRIVERS_test.shp"
            schema = {
                "geometry": "LineString",
                "properties": {"HYRIV_ID": "int:18", "NEXT_DOWN": "int:18", "HYBAS_L12": "int:18"},
            }
            with fiona.open(shp, "w", driver="ESRI Shapefile", crs="EPSG:4326", schema=schema) as sink:
                sink.write({"geometry": mapping(LineString([(0, 0), (1, 1)])), "properties": {"HYRIV_ID": 1, "NEXT_DOWN": 2, "HYBAS_L12": 100}})
                sink.write({"geometry": mapping(LineString([(1, 1), (2, 2)])), "properties": {"HYRIV_ID": 2, "NEXT_DOWN": 0, "HYBAS_L12": 100}})
            archive = root / "sample.zip"
            with zipfile.ZipFile(archive, "w") as output:
                for file in root.glob("HydroRIVERS_test.*"):
                    output.write(file, file.name)
            report = validate_archive(archive)
            layer = report["layers"][0]
            self.assertTrue(report["valid"])
            self.assertEqual(layer["record_count"], 2)
            self.assertEqual(layer["unique_hyriv_ids"], 2)
            self.assertEqual(layer["downstream_links_resolving_inside_region"], 1)
            self.assertEqual(layer["invalid_geometries"], 0)


if __name__ == "__main__":
    unittest.main()
