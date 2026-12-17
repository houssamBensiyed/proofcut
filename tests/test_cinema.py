"""Production routing, layer timing, render provenance and shot boundaries."""

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image
from test_studio import Project

from studio import routing, three
from studio.cinema import engine, layout


def diagram():
    return {
        "renderer": "cinema",
        "layers": [
            {"id": "edge", "kind": "dimension", "length": 800, "xy": [960, 560], "color": "accent"},
            {
                "id": "readout",
                "kind": "counter",
                "range": [0, 35],
                "suffix": " mm",
                "xy": [960, 432],
                "size": 156,
                "face": "tall",
                "align": 0.5,
            },
        ],
        "tracks": {name: [{"frame": 0, "wipe": 0}, {"frame": 23}] for name in ["edge", "readout"]},
    }


class Cinema(Project):
    def test_director_to_worker_and_render_gate(self):
        scenes = self.get("techniques")
        scenes[1]["renderer"] = "cinema"
        self.put("techniques", scenes)
        self.put("shots/V02.motion", diagram())
        with self.assertRaisesRegex(ValueError, "stale"):
            engine.production(self.root, "V02", "proof")
        self.audio()
        self.approve_plan()
        brief = routing.legacy_briefs(self.root, ["V02"])["V02"]
        self.assertEqual(brief["render"]["recipe"], "shots/V02.motion.json")
        engine.production(self.root, "V02", "check")
        with self.assertRaisesRegex(ValueError, "stale"):
            engine.verify_motion(self.root, scenes[1], {"file": "shots/V02.mp4", "offset": 0})

    def test_signal_segments_share_one_clock_and_require_registered_art(self):
        scene = dict(self.get("techniques")[1], start=20, end=25, renderer="cinema")
        spec = {
            "renderer": "cinema",
            "design": "playback",
            "frameOffset": 240,
            "images": {"label": "red.png"},
        }
        Image.new("RGB", (4, 4), "red").save(self.root / "red.png")
        self.put("shots/V02.motion", spec)
        with self.assertRaisesRegex(ValueError, "art_scene"):
            engine.render(self.root, scene, "check")
        spec["art_scene"] = "V02"
        self.put("shots/V02.motion", spec)
        label = {"file": "red.png", "reference_only": False}
        with mock.patch("studio.assets.layer_index", return_value={"label": label}):
            engine.render(self.root, scene, "check")
            key = engine.signature(self.root, scene)
            for invalid in (-1, 3.5, True, 241):
                self.put("shots/V02.motion", dict(spec, frameOffset=invalid))
                with self.assertRaisesRegex(ValueError, "frameOffset|frames"):
                    engine.render(self.root, scene, "check")
        self.assertNotEqual(key, engine.signature(self.root, scene))

    def test_motion_and_input_validation(self):
        spec = diagram()
        layout.layout(self.root, spec, 24)
        with self.assertRaisesRegex(ValueError, "out-of-range"):
            layout.layout(self.root, spec, 20)
        spec["layers"][0]["length"] = -1
        with self.assertRaisesRegex(ValueError, "positive"):
            layout.layout(self.root, spec, 24)
        spec["images"] = {"bad": "../missing.png"}
        with self.assertRaisesRegex(ValueError, "outside project"):
            layout.layout(self.root, spec, 24)

    def test_changed_files_invalidate_cinema_renders(self):
        a, b = self.get("techniques")[:2]
        self.put("shots/V02.motion", diagram())
        kl = engine.signature(self.root, b)
        spec = diagram()
        spec["layers"][1]["range"] = [0, 42]
        self.put("shots/V02.motion", spec)
        self.assertNotEqual(kl, engine.signature(self.root, b))
        s = self.get("shots/V01.scene")
        s["renderer"] = "cinema"
        self.put("shots/V01.scene", s)
        key = three.inputs(self.root, a)[0]
        camera = self.get("shots/V01.camera")
        camera["keys"][0]["fov"] += 1
        self.put("shots/V01.camera", camera)
        self.assertNotEqual(key, three.inputs(self.root, a)[0])
        with self.assertRaisesRegex(ValueError, "disclosure"):
            engine.render(self.root, dict(a, disclosure=""), "check")

    def test_halftone_image(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            Image.new("RGB", (100, 80), "#808080").save(root / "plate.png")
            result = layout.image(root, "plate.png", 9)
            self.assertEqual((result.width(), result.height()), (100, 80))

    @unittest.skipUnless(
        shutil.which("node") and (engine.BASE / "node_modules/three").exists(), "npm ci required"
    )
    def test_rigid_animation_and_cuts(self):
        from studio.cinema.gl import compile_set

        plan3 = {
            "renderer": "cinema",
            "materials": {"paint": {"color": "#344455"}},
            "objects": [
                {
                    "name": "pin",
                    "shape": "tube",
                    "path": [[0, 0, 0], [0, 2, 0]],
                    "radius": 0.2,
                    "position": [0, 0, 0],
                    "material": "paint",
                    "keys": [{"frame": 0}, {"frame": 1, "offset": [0, 1, 0]}],
                }
            ],
        }
        key = {"frame": 0, "position": [0, 2, 8], "look": [0, 0, 0], "fov": 30}
        camera = {"cuts": [{"frame": 0, "keys": [key]}, {"frame": 1, "keys": [{**key, "fov": 40}]}]}
        tracks, data = compile_set(plan3, camera, 2)
        self.assertGreater(len(data), 0)
        start, end = tracks["samples"]
        self.assertNotEqual(start[0], end[0])
        self.assertEqual(end[2][0][13], 1)
