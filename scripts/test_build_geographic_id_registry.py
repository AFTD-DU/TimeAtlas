import csv, json, tempfile, unittest
from pathlib import Path
from build_geographic_id_registry import build_registry, read_iso_rows, read_json_records

class GeographicIdRegistryTests(unittest.TestCase):
    def setUp(self): self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
    def tearDown(self): self.temp.cleanup()
    def write_iso(self,rows):
        path=self.root/"iso.csv"
        with path.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=["Country or Area","Alpha-2","Alpha-3","Numeric"]); writer.writeheader(); writer.writerows(rows)
        return path
    def test_builds_source_scoped_ids_and_keeps_unmapped_codes(self):
        iso=read_iso_rows(self.write_iso([{"Country or Area":"Germany","Alpha-2":"DE","Alpha-3":"DEU","Numeric":"276"}]))
        rows=[{"boundaryID":"DEU-1-abc","boundaryISO":"DEU","boundaryType":"ADM1","boundaryName":"Bavaria"},
              {"boundaryID":"ZZZ-0-xyz","boundaryISO":"ZZZ","boundaryType":"ADM0","boundaryName":"Example"}]
        result=build_registry(iso,rows,"iso-hash","gb-hash","gb90-2027-01-01")
        self.assertEqual(iso[0]["entity_id"],"iso3166-1:DEU")
        self.assertEqual(result["administrative_units"][0]["admin_unit_id"],"geoboundaries:DEU-1-abc")
        self.assertEqual(result["administrative_units"][0]["country_entity_id"],"iso3166-1:DEU")
        self.assertIsNone(result["administrative_units"][1]["country_entity_id"])
        self.assertEqual(result["quality"]["unmapped_geoBoundaries_iso3"],["ZZZ"])
        self.assertFalse(iso[0]["sovereignty_assertion"])
    def test_iso_numeric_code_is_zero_padded(self):
        rows = read_iso_rows(self.write_iso([{"Country or Area":"Example","Alpha-2":"EX","Alpha-3":"EXM","Numeric":"8"}]))
        self.assertEqual(rows[0]["iso3166_1_numeric"], "008")

    def test_duplicate_iso_code_rejected(self):
        p=self.write_iso([{"Country or Area":"A","Alpha-2":"AA","Alpha-3":"AAA","Numeric":"1"},
                          {"Country or Area":"B","Alpha-2":"BB","Alpha-3":"AAA","Numeric":"2"}])
        with self.assertRaisesRegex(ValueError,"Duplicate ISO"): read_iso_rows(p)
    def test_duplicate_boundary_id_rejected(self):
        iso=[{"entity_id":"iso3166-1:DEU","iso3166_1_alpha3":"DEU"}]
        with self.assertRaisesRegex(ValueError,"Duplicate geoBoundaries"):
            build_registry(iso,[{"boundaryID":"same"},{"boundaryID":"same"}],"a","b","snapshot")
    def test_geojson_metadata_wrapper_supported(self):
        p=self.root/"gb.json"; p.write_text(json.dumps({"geoBoundaries":[{"boundaryID":"x"}]}),encoding="utf-8")
        self.assertEqual(read_json_records(p),[{"boundaryID":"x"}])
    def test_missing_boundary_id_rejected(self):
        with self.assertRaisesRegex(ValueError,"missing boundaryID"):
            build_registry([], [{"boundaryISO":"DEU"}],"a","b","snapshot")
    def test_no_name_matching_or_sovereignty_inference(self):
        iso=[{"entity_id":"iso3166-1:DEU","iso3166_1_alpha3":"DEU","name":"Germany"}]
        result=build_registry(iso,[{"boundaryID":"x","boundaryName":"Germany"}],"a","b","snapshot")
        self.assertIsNone(result["administrative_units"][0]["country_entity_id"])
        self.assertEqual(result["quality"]["name_based_matches_performed"],0)
        self.assertEqual(result["quality"]["sovereignty_claims_inferred"],0)
if __name__=="__main__": unittest.main()
