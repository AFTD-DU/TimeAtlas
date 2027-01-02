import unittest
from shapely.geometry import Polygon
from shapely import STRtree

from audit_hydrolakes_topology import polygonal_only


class HydroLAKESTopologyTests(unittest.TestCase):
    def test_polygonal_only_keeps_polygon_components(self):
        polygon = Polygon([(0, 0), (1, 0), (1, 1), (0, 1)])
        self.assertEqual(polygonal_only(polygon).geom_type, "Polygon")

    def test_tree_detects_positive_area_overlap(self):
        left = Polygon([(0, 0), (2, 0), (2, 2), (0, 2)])
        right = Polygon([(1, 1), (3, 1), (3, 3), (1, 3)])
        tree = STRtree([left])
        hits = tree.query(right, predicate="intersects")
        self.assertEqual(len(hits), 1)
        self.assertGreater(left.intersection(right).area, 0)

    def test_touching_polygons_have_zero_intersection_area(self):
        left = Polygon([(0, 0), (1, 0), (1, 1), (0, 1)])
        right = Polygon([(1, 0), (2, 0), (2, 1), (1, 1)])
        self.assertTrue(left.intersects(right))
        self.assertEqual(left.intersection(right).area, 0)


if __name__ == "__main__":
    unittest.main()
