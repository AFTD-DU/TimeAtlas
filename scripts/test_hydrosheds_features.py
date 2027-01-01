import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from validate_hydrosheds_features import validate_archive


class FakeGeometry:
    geom_type = "LineString"
    is_empty = False
    is_valid = True


class FakeLayer:
    schema = {"properties": {"HYRIV_ID": "int:18", "NEXT_DOWN": "int:18", "HYBAS_L12": "int:18"}}
    bounds = (0.0, 0.0, 2.0, 2.0)
    crs = types.SimpleNamespace(to_string=lambda: "EPSG:4326")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def __iter__(self):
        yield {"properties": {"HYRIV_ID": 1, "NEXT_DOWN": 2, "HYBAS_L12": 100}, "geometry": {"type": "LineString"}}
        yield {"properties": {"HYRIV_ID": 2, "NEXT_DOWN": 0, "HYBAS_L12": 100}, "geometry": {"type": "LineString"}}


class HydroRiversFeatureTests(unittest.TestCase):
    def test_validates_ids_geometries_and_local_downstream_link_without_gis_runtime(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "sample.zip"
            with zipfile.ZipFile(archive, "w") as output:
                for extension in (".shp", ".shx", ".dbf", ".prj"):
                    output.writestr("HydroRIVERS_test" + extension, b"fixture")
            fiona = types.ModuleType("fiona")
            fiona.open = lambda path: FakeLayer()
            shapely = types.ModuleType("shapely")
            geometry = types.ModuleType("shapely.geometry")
            geometry.shape = lambda value: FakeGeometry()
            with patch.dict(sys.modules, {"fiona": fiona, "shapely": shapely, "shapely.geometry": geometry}):
                report = validate_archive(archive)
            layer = report["layers"][0]
            self.assertTrue(report["valid"])
            self.assertEqual(layer["record_count"], 2)
            self.assertEqual(layer["unique_hyriv_ids"], 2)
            self.assertEqual(layer["downstream_links_resolving_inside_region"], 1)
            self.assertEqual(layer["invalid_geometries"], 0)


if __name__ == "__main__":
    unittest.main()
