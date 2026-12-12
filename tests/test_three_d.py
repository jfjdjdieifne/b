"""Tests for the native 3D backend: geometry, projection, shading, encoding."""
from __future__ import annotations

import unittest
from pathlib import Path

import numpy as np

from video_engine.three_d import SceneSpec, render_frame
from video_engine.three_d.primitives import mesh_for
from video_engine.three_d.procedural import BUILDERS, build, profile
from video_engine.three_d.raster import camera_basis
from video_engine.three_d.sets import arch, arcade, dish, pylon

SCENE = Path("examples/scenes/backbone.json")


class GeometryTests(unittest.TestCase):
    def test_every_primitive_has_faces_and_unit_normals(self) -> None:
        for shape in ("box", "sphere", "cylinder", "cone", "torus", "plane", "grid_plane"):
            mesh = mesh_for(shape)
            self.assertGreater(len(mesh.faces), 0, shape)
            lengths = np.linalg.norm(mesh.normals, axis=1)
            self.assertTrue(np.allclose(lengths, 1.0, atol=1e-4), shape)
            self.assertTrue(np.isfinite(mesh.vertices).all(), shape)

    def test_procedural_builders_produce_real_geometry(self) -> None:
        self.assertGreater(len(BUILDERS), 5)
        sweep = build("sweep", {"path": [[0, 0, 0], [0, 1, 0], [1, 1.5, 0]],
                                "profile": profile("square"), "radius": 0.2})
        self.assertGreater(len(sweep.faces), 10)
        self.assertGreater(float(np.ptp(sweep.vertices[:, 1])), 1.0)

    def test_loft_requires_matching_sections(self) -> None:
        with self.assertRaises(ValueError):
            build("loft", {"sections": [{"z": 0, "points": [[0, 0], [1, 0], [1, 1], [0, 1]]},
                                        {"z": 1, "points": [[0, 0], [1, 0], [0, 1]]}]})

    def test_arch_is_curved_not_a_box(self) -> None:
        item = arch("a", "stone", span=4.0, height=3.0)
        self.assertEqual(item["shape"], "sweep")
        ys = [point[1] for point in item["params"]["path"]]
        self.assertGreater(max(ys), 2.0)
        self.assertLess(ys[0], 0.01)

    def test_set_pieces_are_placeable(self) -> None:
        for item in (pylon("p", "metal"), dish("d", "metal")) + tuple(arcade("g", "stone", count=2)):
            self.assertIn(item["shape"], ("loft", "revolve", "sweep"))
            self.assertIn("params", item)

    def test_icosphere_displacement_changes_shape(self) -> None:
        smooth = build("icosphere", {"subdivisions": 1})
        rough = build("icosphere", {"subdivisions": 1, "noise": 0.3, "seed": 4})
        self.assertNotAlmostEqual(float(np.abs(rough.vertices).max()), float(np.abs(smooth.vertices).max()), places=3)


class CameraTests(unittest.TestCase):
    def test_basis_is_orthonormal(self) -> None:
        right, up, forward = camera_basis((0, 0, 5), (0, 0, 0))
        for vector in (right, up, forward):
            self.assertAlmostEqual(float(np.linalg.norm(vector)), 1.0, places=6)
        self.assertAlmostEqual(float(np.dot(right, up)), 0.0, places=6)
        self.assertAlmostEqual(float(np.dot(right, forward)), 0.0, places=6)

    def test_camera_never_looks_at_itself(self) -> None:
        spec = SceneSpec.from_dict({"name": "degenerate", "duration": 1.0,
                                    "objects": [{"id": "o", "shape": "box", "material": "m"}],
                                    "materials": {"m": {}},
                                    "lights": [{"type": "directional"}],
                                    "camera": {"position": [0, 0, 0], "target": [0, 0, 0]}})
        frame = render_frame(spec, 0.0)
        self.assertTrue(np.isfinite(frame.colour).all())


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = SceneSpec.from_dict({
            "name": "unit",
            "duration": 2.0, "fps": 12, "width": 96, "height": 54,
            "camera": {"position": [0, 1.2, 4], "target": [0, 0.4, 0], "fov": 45},
            "materials": {"mat": {"albedo": [0.6, 0.5, 0.4], "roughness": 0.5},
                          "glow": {"albedo": [1, 0.6, 0.2], "emission": 3.0}},
            "objects": [
                {"id": "ground", "shape": "plane", "material": "mat", "scale": [8, 1, 8], "position": [0, 0, 0]},
                {"id": "ball", "shape": "sphere", "material": "glow", "position": [0, 0.6, 0], "scale": 0.4,
                 "path": [{"t": 0, "position": [-1.2, 0.6, 0]}, {"t": 2, "position": [1.2, 0.6, 0]}]},
            ],
            "lights": [{"type": "directional", "direction": [-0.4, -1, -0.3], "intensity": 2.0}],
            "environment": {"ambient": [0.05, 0.06, 0.08],
                            "fog": {"colour": [0.01, 0.02, 0.03], "density": 0.02},
                            "sky": [[0.01, 0.02, 0.04], [0.03, 0.05, 0.09]]},
            "render": {"samples": 1, "supersample": 1.0, "shadows": True, "exposure": 1.0},
        })

    def test_frame_is_well_formed(self) -> None:
        frame = render_frame(self.spec, 0.5)
        self.assertEqual(frame.colour.shape, (54, 96, 3))
        self.assertTrue(np.isfinite(frame.colour).all())
        self.assertGreaterEqual(float(frame.colour.min()), 0.0)
        self.assertLessEqual(float(frame.colour.max()), 1.0)
        self.assertGreater(frame.triangles, 0)

    def test_moving_object_moves_on_screen(self) -> None:
        first = render_frame(self.spec, 0.0).colour
        last = render_frame(self.spec, 1.9).colour
        self.assertGreater(float(np.abs(first - last).max()), 0.3)

    def test_object_is_actually_drawn(self) -> None:
        frame = render_frame(self.spec, 1.0)
        self.assertTrue(np.isfinite(frame.depth).all())
        lit = frame.colour.mean(axis=2)
        self.assertGreater(float(lit.max()), 0.2)

    def _variant(self, **changes):
        import copy
        spec = copy.deepcopy(self.spec)
        for key, value in changes.items():
            setattr(spec, key, value)
        return spec

    def test_supersampling_downscales_to_target(self) -> None:
        frame = render_frame(self._variant(supersample=2.0), 0.5)
        self.assertEqual(frame.colour.shape, (54, 96, 3))

    def test_shadow_map_darkens_the_ground_under_an_occluder(self) -> None:
        from video_engine.three_d.raster import _shadow_map, scene_triangles
        spec = SceneSpec.from_dict({
            "name": "shadow_probe", "width": 64, "height": 36,
            "camera": {"position": [0, 3.0, 5.0], "target": [0, 0.5, 0]},
            "materials": {"m": {}},
            "objects": [
                {"id": "ground", "shape": "plane", "material": "m", "scale": [10, 1, 10]},
                {"id": "block", "shape": "box", "material": "m", "position": [0, 1.5, 0], "scale": [0.6, 0.3, 0.6]},
            ],
            "lights": [{"type": "directional", "direction": [-0.05, -1.0, 0.0], "intensity": 2.0}],
        })
        sampler = _shadow_map(spec, scene_triangles(spec, 0.0)[0], 0.0)
        under = sampler(np.array([[0.0, 0.0, 0.0]]))[0]
        away = sampler(np.array([[4.0, 0.0, 4.0]]))[0]
        self.assertFalse(bool(under), "the ground under the block must be in shadow")
        self.assertTrue(bool(away), "far ground must stay lit")

    def test_shadow_toggle_changes_a_lit_surface(self) -> None:
        from video_engine.three_d.raster import _shadow_map, scene_triangles
        spec = SceneSpec.from_dict({
            "name": "shadow_render", "width": 120, "height": 68,
            "camera": {"position": [-1.5, 2.4, 4.2], "target": [0.6, 0.2, 0]},
            "materials": {"m": {"albedo": [0.8, 0.8, 0.8]}},
            "objects": [
                {"id": "ground", "shape": "plane", "material": "m", "scale": [10, 1, 10]},
                {"id": "block", "shape": "box", "material": "m", "position": [-1.2, 1.2, 0], "scale": [0.8, 0.4, 0.8]},
            ],
            "lights": [{"type": "directional", "direction": [-0.6, -1.0, -0.2], "intensity": 2.5}],
            "environment": {"ambient": [0.02, 0.02, 0.02]},
        })
        shadowed = render_frame(spec, 0.0).colour
        lit = render_frame(self._variant(shadows=False) if False else _with_shadows_off(spec), 0.0).colour
        self.assertGreater(float(np.abs(shadowed - lit).max()), 0.02)


def _with_shadows_off(spec):
    import copy
    clone = copy.deepcopy(spec)
    clone.shadows = False
    return clone


class SceneValidationTests(unittest.TestCase):
    def test_unknown_material_is_rejected(self) -> None:
        with self.assertRaises(Exception):
            SceneSpec.from_dict({"name": "x", "objects": [{"id": "o", "shape": "box", "material": "nope"}],
                                 "materials": {"m": {}}, "lights": [{"type": "directional"}]})

    def test_unknown_shape_is_rejected(self) -> None:
        with self.assertRaises(Exception):
            SceneSpec.from_dict({"name": "x", "objects": [{"id": "o", "shape": "dragon", "material": "m"}],
                                 "materials": {"m": {}}, "lights": [{"type": "directional"}]})

    def test_odd_dimensions_are_refused_by_the_encoder(self) -> None:
        from video_engine.three_d.renderer import render_scene
        spec = SceneSpec.from_dict({"name": "odd", "width": 97, "height": 55, "duration": 0.1,
                                    "objects": [{"id": "o", "shape": "box", "material": "m"}],
                                    "materials": {"m": {}}, "lights": [{"type": "directional"}]})
        with self.assertRaises(ValueError):
            render_scene(spec, "/tmp/nope.mp4")

    def test_capability_probe_reports_the_native_backend(self) -> None:
        from video_engine.three_d.renderer import probe
        report = probe()
        self.assertTrue(report["available"])
        self.assertTrue(report["checks"]["ffmpeg"])
        self.assertTrue(report["limitations"])


class MeshIntegrityTests(unittest.TestCase):
    """Geometry bugs that are invisible in unit terms but ruin a render.

    Each of these was found by looking at a path-traced frame: inverted winding
    made every surface self-shadow, cap fans referencing a vertex past the ring
    sprayed stray triangles, and degenerate faces from duplicated profile points
    turned into NaNs (white speckle).
    """

    SHAPES = ("box", "sphere", "cylinder", "cone", "torus", "plane")

    def build_all(self):
        from video_engine.three_d.primitives import mesh_for
        from video_engine.three_d.procedural import build
        meshes = {name: mesh_for(name) for name in self.SHAPES}
        meshes["sweep"] = build("sweep", {"path": [[0, 0, 0], [0, 0, 2], [0, 1, 3]],
                                          "profile": [[-0.3, -0.3], [0.3, -0.3], [0.3, 0.3], [-0.3, 0.3]]})
        meshes["extrude"] = build("extrude", {"profile": [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]],
                                              "depth": 1.0})
        meshes["loft"] = build("loft", {"sections": [{"z": 0, "rect": [1, 1], "round": 0.2},
                                                     {"z": 1, "rect": [0.7, 0.7], "round": 0.2}]})
        return meshes

    def test_face_indices_are_in_range(self) -> None:
        for name, mesh in self.build_all().items():
            self.assertLess(int(mesh.faces.max()), len(mesh.vertices), f"{name} indexes past its vertices")
            self.assertGreaterEqual(int(mesh.faces.min()), 0, name)

    def test_no_degenerate_triangles(self) -> None:
        for name, mesh in self.build_all().items():
            a, b, c = (mesh.vertices[mesh.faces[:, i]] for i in range(3))
            area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
            self.assertEqual(int((area < 1e-10).sum()), 0, f"{name} has zero-area triangles")

    def test_winding_agrees_with_shading_normals(self) -> None:
        for name, mesh in self.build_all().items():
            a, b, c = (mesh.vertices[mesh.faces[:, i]] for i in range(3))
            geometric = np.cross(b - a, c - a)
            agree = (np.einsum("ij,ij->i", geometric, mesh.normals[mesh.faces].mean(axis=1)) > 0).mean()
            self.assertGreater(float(agree), 0.9, f"{name}: {agree:.2f} of faces face inward")

    def test_closed_meshes_have_positive_volume(self) -> None:
        meshes = self.build_all()
        for name in ("box", "sphere", "cylinder", "cone", "torus", "sweep", "extrude"):
            mesh = meshes[name]
            a, b, c = (mesh.vertices[mesh.faces[:, i]] for i in range(3))
            volume = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0
            self.assertGreater(volume, 0.0, f"{name} is wound inside-out")


@unittest.skipUnless(SCENE.is_file(), "authored scene not present")
class AuthoredSceneTests(unittest.TestCase):
    def test_backbone_scene_uses_designed_geometry(self) -> None:
        spec = SceneSpec.load(SCENE)
        shapes = {item.shape for item in spec.objects}
        self.assertTrue(shapes & {"sweep", "loft", "revolve", "icosphere", "terrain"},
                        f"expected authored geometry, got {shapes}")

    def test_backbone_renders_a_real_space(self) -> None:
        spec = SceneSpec.load(SCENE)
        spec.width, spec.height = 160, 90
        spec.samples = 1
        frame = render_frame(spec, 1.0)
        self.assertGreater(frame.triangles, 5000)
        self.assertLess(float(frame.depth.min()), 2.0)   # something near the lens
        self.assertGreater(float(np.percentile(frame.depth[np.isfinite(frame.depth)], 50)), 3.0)


if __name__ == "__main__":
    unittest.main()
