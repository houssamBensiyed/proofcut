"""Exercise the real graph for each pyramid entry with synthetic prerequisite receipts.

This isolates scheduling from media validation. test_queue exercises completion and playback gates.
"""

from unittest.mock import patch

from test_studio import Project

from studio import dependencies, plan, recipes, specialists, workflow


class Trace(workflow.Run):
    def __init__(self, root, scene):
        super().__init__(root)
        self.scene = scene
        self.trace = []

    def preproduction(self, through):
        pass

    def direction(self):
        pass

    def visuals(self):
        self.context = {k: {} for k in ("picture", "music", "sfx")}
        self.done["style"] = "fixture"
        self.narration[self.scene["section"]] = {"file": "voice/test.wav", "sha256": "fixture"}
        tree = dependencies.resolve(self.scene)
        for placement in tree.get("assembly", {}).values():
            placement.update(first_frame=0, end_frame=24)
        self.visual(self.scene, tree, plan.film(self.root)["sections"][0])

    def task(self, name, role, action, needs, **kwargs):
        super().task(name, role, action, needs, **kwargs)
        assert self.ready, f"Missing prerequisites for {name}"
        job = self.ready.pop()
        self.trace.append(job)
        self.done[name] = "fixture"
        self.products[name] = dict.fromkeys(job["outputs"], "fixture")
        if job["kind"] == "art":
            self.products[name]["art/sample.png"] = "fixture"
        answer = job["form"].copy()
        if job["kind"] == "spot":
            answer["cues"] = plan.read(self.root, name.split(".")[0])
        if job["kind"] == "select":
            for cue in answer["cues"]:
                if cue["category"] != "rest":
                    self.products[name][cue["file"]] = plan.digest(cue["file"])
        self.answers[name] = answer


class Coverage(Project):
    @patch("studio.workflow.files", return_value={"fixture.mp4": "fixture"})
    def test_every_selected_branch_has_three_specialists_and_all_leaves(self, _):
        sources = self.get("techniques")
        self.put("locks/techniques", {"signature": "fixture"})
        for key, recipe in recipes.BOOK.items():
            with self.subTest(key=key):
                route = recipe["route"]
                spatial = route in ("spatial", "camera", "look")
                scene = {
                    **sources[0 if spatial else 1],
                    "id": "Shot",
                    "section": "S01",
                    "start": 0,
                    "end": 10,
                    "visual_parts": [],
                }
                primary = ("01", "3D reconstructions") if spatial else ("04", "Route animation")
                if route in ("source", "interview", "evidence", "spatial", "motion"):
                    primary = key
                    scene["mode"] = {"spatial": "3d", "motion": "2d", "evidence": "evidence"}.get(
                        route, "footage"
                    )
                if route == "art":
                    scene["visual_parts"] = [{"id": "paper", "method": "generate"}]
                scene["technique"] = primary[1]
                scene["choices"] = [
                    {"category": k[0], "technique": k[1], "at": 0}
                    for k in dict.fromkeys([primary, key])
                ]
                self.put("techniques", [scene])
                run = Trace(self.root, scene)
                run.run("sfx")
                roles = [specialists.role(key, p) for p in specialists.PHASES]
                active = [job for job in run.trace if job["role"] in roles]
                self.assertEqual([j["role"] for j in active[:3]], roles)
                planner, worker, reviewer = active[:3]
                self.assertIn(planner["name"], worker["upstream"])
                self.assertEqual(worker["inputs"]["planner"], planner["name"])
                self.assertIn("plan_receipt", worker["form"])
                self.assertIn(worker["name"], reviewer["inputs"]["targets"])
                self.assertIn(planner["name"], reviewer["inputs"]["targets"])
                self.assertIn("playback_method", reviewer["form"])
                self.assertIn(worker["name"], reviewer["upstream"])
                self.assertEqual(
                    worker["inputs"]["implementation_plan"], run.answers[planner["name"]]
                )
                leaves = planner["form"]["decisions"].keys()
                self.assertEqual(leaves, planner["form"]["tests"].keys())
                self.assertEqual(leaves, worker["form"]["evidence"].keys())
                self.assertEqual(leaves, reviewer["form"]["checks"].keys())
                for group, fields in recipe["dependencies"].items():
                    for field in fields:
                        self.assertTrue(any(k.endswith(f"/{group}/{field}") for k in leaves), field)
                self.assertTrue(reviewer["inputs"]["still"] or reviewer["inputs"]["video"])
                if route in recipes.AUDIO or route == "interview":
                    self.assertTrue(reviewer["inputs"]["audio"] and reviewer["inputs"]["video"])
                    self.assertIn("synchronized", reviewer["form"])
