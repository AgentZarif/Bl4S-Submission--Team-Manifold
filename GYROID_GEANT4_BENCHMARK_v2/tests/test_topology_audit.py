import unittest
import numpy as np

from analysis.audit_gyroid_topology import analyze_triangles


def tetrahedron_faces(offset=(0.0, 0.0, 0.0)):
    a = np.array([0.0, 0.0, 0.0]) + offset
    b = np.array([1.0, 0.0, 0.0]) + offset
    c = np.array([0.0, 1.0, 0.0]) + offset
    d = np.array([0.0, 0.0, 1.0]) + offset
    # Consistently outward-oriented tetrahedron.
    return np.array([
        [a, c, b],
        [a, b, d],
        [a, d, c],
        [b, c, d],
    ], dtype=float)


class TopologyAuditTests(unittest.TestCase):
    def test_tetrahedron_is_closed_sphere(self):
        result = analyze_triangles(tetrahedron_faces(), 1e-7)
        self.assertTrue(result["closed_oriented_2manifold_screen"])
        self.assertEqual(result["vertices"], 4)
        self.assertEqual(result["edges"], 6)
        self.assertEqual(result["faces"], 4)
        self.assertEqual(result["euler_characteristic_total_boundary"], 2)
        self.assertEqual(result["surface_connected_components"], 1)
        self.assertEqual(result["components"][0]["genus_if_closed_orientable"], 0)

    def test_two_disjoint_tetrahedra_are_two_components(self):
        faces = np.concatenate([
            tetrahedron_faces(),
            tetrahedron_faces(offset=(3.0, 0.0, 0.0)),
        ], axis=0)
        result = analyze_triangles(faces, 1e-7)
        self.assertTrue(result["closed_oriented_2manifold_screen"])
        self.assertEqual(result["surface_connected_components"], 2)
        self.assertEqual(result["euler_characteristic_total_boundary"], 4)
        self.assertEqual(
            [c["genus_if_closed_orientable"] for c in result["components"]],
            [0, 0],
        )

    def test_weld_tolerance_does_not_merge_a_real_gap(self):
        faces = tetrahedron_faces()
        shifted = tetrahedron_faces(offset=(1.0e-3, 0.0, 0.0))
        result = analyze_triangles(np.concatenate([faces, shifted]), 1e-5)
        self.assertEqual(result["surface_connected_components"], 2)

    def test_non_oriented_face_detects_orientation_inconsistency(self):
        faces = tetrahedron_faces()
        faces[0] = faces[0][::-1]
        result = analyze_triangles(faces, 1e-7)
        self.assertGreater(result["orientation_mismatch_edges"], 0)
        self.assertFalse(result["closed_oriented_2manifold_screen"])


if __name__ == "__main__":
    unittest.main()
