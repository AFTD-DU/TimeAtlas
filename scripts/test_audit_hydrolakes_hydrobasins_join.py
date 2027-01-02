import unittest
from shapely import STRtree, points
from shapely.geometry import box
from audit_hydrolakes_hydrobasins_join import normalize_id, finite_number, polygonal_only, query_batch


class HydroLAKESHydroBASINSJoinTests(unittest.TestCase):
    def test_normalize_ids(self):
        self.assertEqual(normalize_id(123), "123")
        self.assertEqual(normalize_id(123.0), "123")
        self.assertEqual(normalize_id("123.0"), "123")
        self.assertEqual(normalize_id(" basin-A "), "basin-A")
        self.assertIsNone(normalize_id(None))
        self.assertIsNone(normalize_id(True))

    def test_finite_number(self):
        self.assertEqual(finite_number("12.5"), 12.5)
        self.assertIsNone(finite_number(None))
        self.assertIsNone(finite_number("nan"))
        self.assertIsNone(finite_number("bad"))

    def test_polygonal_only_preserves_polygon_parts(self):
        from shapely.geometry import GeometryCollection, LineString
        from shapely.geometry import Polygon
        result, parts = polygonal_only(GeometryCollection([
            Polygon([(0,0),(1,0),(1,1),(0,1)]),
            LineString([(0,0),(1,1)])
        ]))
        self.assertEqual(parts, 1)
        self.assertEqual(result.geom_type, "Polygon")

    def test_spatial_query_uses_l1_mask_and_reports_boundary_ambiguity(self):
        polygons = [box(0,0,1,1), box(1,0,2,1)]
        tree = STRtree(polygons)
        query = points([0.5, 1.0, 3.0], [0.5, 0.5, 0.5])
        mask_tree = STRtree([box(0,0,2,1)])
        result = query_batch(tree, ["basin-a", "basin-b"], mask_tree, [0.5, 1.0, 3.0], [0.5, 0.5, 0.5], ["lake-1", "lake-2", "lake-3"])
        self.assertEqual(result["bbox_candidate_points"], 3)
        self.assertEqual(result["within_region_mask"], 2)
        self.assertEqual(result["outside_region_mask"], 1)
        self.assertEqual(result["uniquely_matched"], 1)
        self.assertEqual(result["ambiguous"], 1)
        self.assertEqual(result["unmatched"], 0)


if __name__ == "__main__":
    unittest.main()
