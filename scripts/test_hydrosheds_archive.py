import struct, tempfile, unittest, zipfile
from pathlib import Path
from inspect_hydrosheds_archive import inspect_archive, read_dbf_header, read_shp_header

def fake_shp(shape_type=3):
    header = bytearray(100)
    struct.pack_into(">I", header, 0, 9994)
    struct.pack_into(">I", header, 24, 50)
    struct.pack_into("<II", header, 28, 1000, shape_type)
    struct.pack_into("<4d", header, 36, -180.0, -90.0, 180.0, 90.0)
    return bytes(header)

def fake_dbf(field="HYRIV_ID", records=1):
    header = bytearray(65)
    struct.pack_into("<I", header, 4, records)
    struct.pack_into("<HH", header, 8, 65, 16)
    name = field.encode("ascii")[:10]
    header[32:32 + len(name)] = name
    header[43] = ord("N")
    header[48] = 8
    header[64] = 0x0D
    return bytes(header)

class HydroArchiveTests(unittest.TestCase):
    def test_reads_shapefile_header(self):
        info = read_shp_header(fake_shp())
        self.assertEqual(info["shape_type"], 3)
        self.assertEqual(info["bbox"], [-180.0, -90.0, 180.0, 90.0])

    def test_reads_dbf_identity_fields(self):
        info = read_dbf_header(fake_dbf())
        self.assertEqual(info["record_count"], 1)
        self.assertEqual(info["fields"], ["HYRIV_ID"])

    def test_valid_river_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rivers.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("river.shp", fake_shp(3))
                z.writestr("river.shx", b"index")
                z.writestr("river.dbf", fake_dbf("HYRIV_ID"))
                z.writestr("river.prj", 'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984"]]')
            result = inspect_archive(str(path), "hydrorivers")
            self.assertTrue(result["valid"], result["errors"])
            self.assertEqual(result["layers"][0]["dbf_records"], 1)

    def test_missing_identity_field_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "basins.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("basin.shp", fake_shp(5))
                z.writestr("basin.shx", b"index")
                z.writestr("basin.dbf", fake_dbf("OTHER_ID"))
                z.writestr("basin.prj", 'GEOGCS["GCS_WGS_1984"]')
            result = inspect_archive(str(path), "hydrobasins")
            self.assertFalse(result["valid"])
            self.assertTrue(any("hybas_id" in e.lower() for e in result["errors"]))

    def test_rejects_geodatabase_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gdb.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("data.gdb/a00000001.gdbtable", b"binary")
            with self.assertRaisesRegex(ValueError, "no .shp"):
                inspect_archive(str(path), "hydrolakes")

if __name__ == "__main__": unittest.main()
