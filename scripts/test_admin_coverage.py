#!/usr/bin/env python3
"""Offline regression tests for the geoBoundaries coverage audit."""
import unittest
from unittest.mock import patch

import audit_admin_coverage as audit


class RowsTests(unittest.TestCase):
    def test_rows_accepts_list_and_wrapped_payload(self):
        self.assertEqual(audit.rows([{"a": 1}, None]), [{"a": 1}])
        self.assertEqual(audit.rows({"geoBoundaries": [{"b": 2}]}), [{"b": 2}])

    def test_rows_accepts_single_object_payload(self):
        self.assertEqual(audit.rows("invalid"), [])
        self.assertEqual(audit.rows({"boundaryName": "Test"}), [{"boundaryName": "Test"}])


class DeepCheckTests(unittest.TestCase):
    def record(self):
        return {"level": 3, "iso3": "TST", "geojson_url": "https://example.test/child.geojson"}

    @patch.object(audit, "fetch_json")
    def test_parent_ids_match(self, fetch):
        fetch.side_effect = [
            {"type": "FeatureCollection", "features": [
                {"properties": {"ADM2_ID": "parent-1"}},
                {"properties": {"ADM2_ID": "parent-1"}},
            ]},
            [{"boundaryID": "parent", "simplifiedGeometryGeoJSON": "https://example.test/parent.geojson"}],
            {"type": "FeatureCollection", "features": [
                {"properties": {"shapeID": "parent-1"}}
            ]},
        ]
        result = audit.deep_check(self.record())
        self.assertEqual(result["deep_status"], "parent_ids_match")
        self.assertEqual(result["features_with_parent_id"], 2)
        self.assertEqual(result["unique_parent_ids"], 1)

    @patch.object(audit, "fetch_json")
    def test_missing_parent_id_uses_spatial_overlap(self, fetch):
        child_geometry = {"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]}
        parent_geometry = {"type": "Polygon", "coordinates": [[[-1, -1], [2, -1], [2, 2], [-1, 2], [-1, -1]]]}
        fetch.side_effect = [
            {"type": "FeatureCollection", "features": [{"properties": {"shapeID": "child"}, "geometry": child_geometry}]},
            [{"boundaryID": "parent", "simplifiedGeometryGeoJSON": "https://example.test/parent.geojson"}],
            {"type": "FeatureCollection", "features": [{"properties": {"shapeID": "parent-1"}, "geometry": parent_geometry}]},
        ]
        result = audit.deep_check(self.record())
        self.assertEqual(result["deep_status"], "spatial_parent_match")
        self.assertFalse(result["parent_field_present"])
        self.assertEqual(result["spatial_children_with_positive_parent_overlap"], 1)
        self.assertIsNone(result["parent_ids_matching_parent_layer"])

    @patch.object(audit, "fetch_json")
    def test_parent_layer_404_is_unavailable_not_generic_error(self, fetch):
        import urllib.error
        fetch.side_effect = [
            {"type": "FeatureCollection", "features": [
                {"properties": {"ADM2_ID": "parent-1"}}
            ]},
            urllib.error.HTTPError("https://example.test/parent", 404, "Not Found", {}, None),
        ]
        result = audit.deep_check(self.record())
        self.assertEqual(result["deep_status"], "parent_layer_unavailable")
        self.assertIn("404", result["deep_error"])

    @patch.object(audit, "fetch_json")
    def test_malformed_child_geojson_is_error(self, fetch):
        fetch.return_value = {"type": "Feature", "properties": {}}
        result = audit.deep_check(self.record())
        self.assertEqual(result["deep_status"], "error")
        self.assertIn("not a FeatureCollection", result["deep_error"])

    @patch.object(audit, "fetch_json")
    def test_parent_ids_not_found_in_parent_layer(self, fetch):
        fetch.side_effect = [
            {"type": "FeatureCollection", "features": [{"properties": {"ADM2_ID": "unknown"}}]},
            [{"boundaryID": "parent", "simplifiedGeometryGeoJSON": "https://example.test/parent.geojson"}],
            {"type": "FeatureCollection", "features": [{"properties": {"shapeID": "known"}}]},
        ]
        result = audit.deep_check(self.record())
        self.assertEqual(result["deep_status"], "partial_or_no_match")
        self.assertEqual(result["unmatched_parent_ids"], 1)


class SpatialParentCheckTests(unittest.TestCase):
    def polygon_feature(self, coordinates):
        return {"type": "Feature", "properties": {}, "geometry": {
            "type": "Polygon", "coordinates": [coordinates]
        }}

    def test_child_inside_parent_has_positive_area_match(self):
        child = self.polygon_feature([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]])
        parent = self.polygon_feature([[-1, -1], [2, -1], [2, 2], [-1, 2], [-1, -1]])
        result = audit.spatial_parent_check([child], [parent])
        self.assertEqual(result["spatial_status"], "all_valid_children_have_parent_overlap")
        self.assertEqual(result["spatial_children_with_positive_parent_overlap"], 1)
        self.assertAlmostEqual(result["spatial_max_best_parent_coverage"], 1.0, places=6)

    def test_disjoint_child_has_no_positive_area_match(self):
        child = self.polygon_feature([[10, 10], [11, 10], [11, 11], [10, 11], [10, 10]])
        parent = self.polygon_feature([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]])
        result = audit.spatial_parent_check([child], [parent])
        self.assertEqual(result["spatial_status"], "no_positive_overlap")
        self.assertEqual(result["spatial_children_without_parent_overlap"], 1)


class MetadataDiagnosticsTests(unittest.TestCase):
    def test_counts_duplicate_iso_and_missing_metadata(self):
        records = [
            {"level": 3, "iso3": "TST", "geojson_url": "u", "license": "CC", "boundary_id": "a"},
            {"level": 3, "iso3": "TST", "geojson_url": "", "license": "", "boundary_id": ""},
            {"level": 4, "iso3": "ABC", "geojson_url": "u", "license": "CC", "boundary_id": "b"},
        ]
        result = audit.metadata_diagnostics(records)
        self.assertEqual(result["3"]["record_count"], 2)
        self.assertEqual(result["3"]["unique_iso3_count"], 1)
        self.assertEqual(result["3"]["duplicate_iso3_codes"], ["TST"])
        self.assertEqual(result["3"]["missing_geojson_url_records"], 1)
        self.assertEqual(result["3"]["missing_license_records"], 1)
        self.assertEqual(result["3"]["missing_boundary_id_records"], 1)
        self.assertEqual(result["5"]["record_count"], 0)


class ReportTests(unittest.TestCase):
    def test_unavailable_coverage_is_not_rendered_as_zero(self):
        report = {
            "generated_at": "2026-12-31T00:00:00+00:00",
            "deep_audit": False,
            "records": [],
            "country_codes": ["TST"],
            "country_names": {"TST": "Test"},
            "endpoint_status": {"0": True, "3": False, "4": True, "5": True},
            "missing_by_level": {"3": None, "4": ["TST"], "5": ["TST"]},
            "audit_status": "partial",
            "errors": [{"level": 3, "error": "offline"}],
        }
        markdown = audit.render(report)
        self.assertIn("ADM3 | 0 | N/A | 1 | N/A", markdown)
        self.assertIn("缺失名单无法判定", markdown)
        self.assertIn("总体状态：不完整", markdown)



class GlobalSamplingTests(unittest.TestCase):
    def test_region_mapping_covers_non_european_regions(self):
        self.assertEqual(audit.continent_for_iso("KEN"), "非洲")
        self.assertEqual(audit.continent_for_iso("IND"), "亚洲")
        self.assertEqual(audit.continent_for_iso("BRA"), "南美洲")
        self.assertEqual(audit.continent_for_iso("AUS"), "大洋洲")
        self.assertEqual(audit.continent_for_iso("ASM"), "大洋洲")
        self.assertEqual(audit.continent_for_iso("PRI"), "北美洲")
        self.assertEqual(audit.continent_for_iso("GUF"), "南美洲")
        self.assertEqual(audit.continent_for_iso("REU"), "非洲")

    def test_stratified_sampling_selects_largest_country_per_region_and_level(self):
        records = [
            {"iso3": "KEN", "level": 3, "adm_unit_count": 40, "geojson_url": "k", "boundary_id": "k3"},
            {"iso3": "NGA", "level": 3, "adm_unit_count": 80, "geojson_url": "n", "boundary_id": "n3"},
            {"iso3": "IND", "level": 3, "adm_unit_count": 60, "geojson_url": "i", "boundary_id": "i3"},
            {"iso3": "BRA", "level": 3, "adm_unit_count": 70, "geojson_url": "b", "boundary_id": "b3"},
            {"iso3": "KEN", "level": 4, "adm_unit_count": 20, "geojson_url": "k4", "boundary_id": "k4"},
        ]
        selected = audit.select_stratified_samples(records, 1)
        keys = {(item["level"], item["iso3"]) for item in selected}
        self.assertEqual(keys, {(3, "NGA"), (3, "IND"), (3, "BRA"), (4, "KEN")})


if __name__ == "__main__":
    unittest.main()
