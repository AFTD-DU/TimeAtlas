"""Regression tests for the non-destructive global GeoJSON geometry audit."""
import unittest

from audit_geographic_geometry import audit_geojson


def feature(fid, geometry):
    return {"type": "Feature", "id": fid, "properties": {}, "geometry": geometry}


class GeographicGeometryAuditTests(unittest.TestCase):
    def test_valid_polygon_and_bounds(self):
        payload = {"type": "FeatureCollection", "features": [
            feature("country-a", {"type": "Polygon", "coordinates": [[[10, 20], [11, 20], [11, 21], [10, 20]]]})
        ]}
        report = audit_geojson(payload)
        self.assertEqual(report["feature_count"], 1)
        self.assertEqual(report["geometry_state_counts"]["valid"], 1)
        self.assertEqual(report["coordinate_bounds_xy"], [10.0, 20.0, 11.0, 21.0])
        self.assertTrue(report["geojson_rfc7946_crs"])
        self.assertFalse(report["source_modified"])

    def test_null_and_empty_geometry_are_distinct(self):
        payload = {"type": "FeatureCollection", "features": [
            feature("null", None),
            feature("empty", {"type": "Polygon", "coordinates": []}),
        ]}
        report = audit_geojson(payload)
        self.assertEqual(report["geometry_state_counts"]["null_geometry"], 1)
        self.assertEqual(report["geometry_state_counts"]["empty"], 1)

    def test_duplicate_ids_are_reported(self):
        point = {"type": "Point", "coordinates": [0, 0]}
        report = audit_geojson({"type": "FeatureCollection", "features": [
            feature("same", point), feature("same", point)
        ]})
        self.assertEqual(report["duplicate_feature_id_count"], 1)

    def test_antimeridian_candidate_is_warning_not_rewrite(self):
        polygon = {"type": "Polygon", "coordinates": [[[179, 10], [-179, 10], [-179, 11], [179, 10]]]}
        report = audit_geojson({"type": "FeatureCollection", "features": [feature("dateline", polygon)]})
        self.assertEqual(report["antimeridian_candidate_feature_count"], 1)
        self.assertTrue(any("antimeridian" in warning for warning in report["warnings"]))
        self.assertFalse(report["source_modified"])

    def test_geometry_collection_coordinates_are_audited(self):
        collection = {"type": "GeometryCollection", "geometries": [
            {"type": "Point", "coordinates": [12, 34]},
            {"type": "LineString", "coordinates": [[13, 35], [14, 36]]},
        ]}
        report = audit_geojson({"type": "FeatureCollection", "features": [feature("mixed", collection)]})
        self.assertEqual(report["geometry_type_counts"]["GeometryCollection"], 1)
        self.assertEqual(report["coordinate_position_count"], 3)
        self.assertEqual(report["coordinate_bounds_xy"], [12.0, 34.0, 14.0, 36.0])
        self.assertNotIn("missing_coordinates", report["geometry_state_counts"])

    def test_invalid_polygon_is_reported_without_repair(self):
        bow_tie = {"type": "Polygon", "coordinates": [[[0, 0], [1, 1], [0, 1], [1, 0], [0, 0]]]}
        report = audit_geojson({"type": "FeatureCollection", "features": [feature("invalid", bow_tie)]})
        self.assertEqual(report["geometry_state_counts"]["invalid_source"], 1)
        self.assertFalse(report["source_modified"])

    def test_report_records_tool_versions_and_source_hash(self):
        report = audit_geojson({"type": "FeatureCollection", "features": []}, source_sha256="abc123")
        self.assertEqual(report["source_sha256"], "abc123")
        self.assertEqual(report["audit_tool_version"], "1.1.0")
        self.assertIn("shapely", report["dependency_versions"])
        self.assertIn("pyproj", report["dependency_versions"])

    def test_non_4326_crs_is_explicitly_flagged(self):
        report = audit_geojson({"type": "FeatureCollection", "features": []}, "EPSG:3857")
        self.assertFalse(report["geojson_rfc7946_crs"])
        self.assertTrue(report["warnings"])


if __name__ == "__main__":
    unittest.main()
