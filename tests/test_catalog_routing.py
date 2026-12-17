"""Exercise the real graph for each pyramid entry with synthetic prerequisite receipts.

This isolates scheduling from media validation. test_queue exercises completion and playback gates.
"""

from unittest.mock import patch

from test_studio import Project

from studio import assignments, dependencies, plan, recipes, specialists, workflow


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
        self.done[name] = "fixture-" + name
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
                settings = {
                    path
                    for path in worker["outputs"]
                    if path.endswith(
                        (
                            ".scene.json",
                            ".lights.json",
                            ".camera.json",
                            ".frame.json",
                            ".motion.json",
                        )
                    )
                    or path.startswith("out/components/")
                }
                self.assertEqual(set(planner["form"].get("render_specs", {})), settings)
                self.assertNotIn("render_specs", reviewer["inputs"]["compare_against"]["plan"])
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

    @patch("studio.workflow.files", return_value={"fixture.mp4": "fixture"})
    def test_mixed_scene_dispatches_once_per_component_and_waits_for_inspections(self, _):
        # Cover simultaneous modifiers, inserts, repeated cues and both sound passes.
        scene = self.get("techniques")[0]
        scene.update(visual_parts=[], renderer="standard")
        keys = [
            ("01", "3D reconstructions"),
            ("02", "Rack focus"),
            ("02", "Close-up"),
            ("11", "Dark cinematic"),
            ("04", "Route animation"),
            ("03", "3D animation"),
            ("01", "Stock footage"),
            ("01", "Interviews"),
            ("05", "Annotation overlays"),
            ("09", "Split screen"),
            ("07", "Opening hook"),
            ("09", "Match cut"),
            ("12", "Voice-over"),
            ("12", "Wind"),
            ("12", "Cinematic score"),
            ("10", "J-cut"),
            ("02", "Rack focus"),
        ]
        scene["choices"] = [
            {"category": key[0], "technique": key[1], "at": i / 2} for i, key in enumerate(keys)
        ]
        self.put("techniques", [scene])
        self.put("locks/techniques", {"signature": "fixture"})
        run = Trace(self.root, scene)
        run.run("sfx")
        jobs = {j["name"]: j for j in run.trace}
        self.assertEqual(len(jobs), len(run.trace))
        self.assertEqual(jobs["V01.render.plan"]["role"], "motion_3d_planner")
        self.assertEqual(jobs["V01.render"]["role"], "motion_3d")
        self.assertEqual(jobs["V01.render.inspect"]["role"], "motion_3d_reviewer")
        for part in ("V01.set", "V01.camera", "V01.light"):
            self.assertEqual(
                jobs["V01.render.plan"]["upstream"][part], "fixture-" + part + ".inspect"
            )
            self.assertIn(part, jobs["V01.render"]["inputs"]["materials"])
        outputs = [p for j in run.trace for p in j["outputs"]]
        self.assertEqual(len(outputs), len(set(outputs)))
        for key in keys:
            for phase in specialists.PHASES:
                self.assertTrue(
                    any(j["role"] == specialists.role(key, phase) for j in run.trace), (key, phase)
                )
        for name, job in jobs.items():
            if assignments.expected(job["role"]) != assignments.TERRA:
                continue
            planner = job["inputs"]["planner"]
            self.assertEqual(assignments.expected(jobs[planner]["role"]), assignments.ASTRA)
            self.assertEqual(job["upstream"][planner], "fixture-" + planner)
            self.assertIn("plan_receipt", job["form"])
            if job["kind"] == "collect":
                self.assertIn(name, jobs[name.split(".")[0] + ".select"]["upstream"])
                continue
            for component in job["inputs"].get("components", {}):
                self.assertEqual(
                    jobs[planner]["upstream"][component], "fixture-" + component + ".inspect"
                )
                self.assertEqual(job["upstream"][component], "fixture-" + component + ".inspect")
                self.assertIn(
                    component + ".integrated",
                    jobs[name.split(".")[0] + ".review"]["upstream"] if name != "picture" else jobs,
                )
            review = (
                name.split(".")[0] + ".review" if name.endswith(".implement") else name + ".inspect"
            )
            self.assertIn(name, jobs[review]["upstream"])
            self.assertEqual(assignments.expected(jobs[review]["role"]), assignments.ASTRA)
        focuses = [j for j in run.trace if j["role"] == "t02_rack_focus_worker"]
        self.assertEqual(len(focuses), 1)
        self.assertEqual([q["at"] for q in focuses[0]["inputs"]["recipes"][0]["cues"]], [0.5, 8])
        for phase in ("music", "sfx"):
            self.assertIn(phase + ".selection-review", jobs[phase + ".implement.plan"]["upstream"])
            self.assertTrue(jobs[phase + ".review"]["inputs"]["audio"])
            self.assertTrue(jobs[phase + ".review"]["inputs"]["video"])
        self.assertIn("music.review", jobs["sfx.plan"]["upstream"])

    @patch("studio.workflow.files", return_value={"fixture.mp4": "fixture"})
    def test_static_primary_does_not_give_render_to_transition(self, _):
        scene = self.get("techniques")[2]
        scene.update(visual_parts=[], renderer="standard")
        scene["choices"] = [
            {"category": "05", "technique": "Evidence comparison", "at": 20},
            {"category": "10", "technique": "Match cut", "at": 21},
        ]
        self.put("techniques", [scene])
        self.put("locks/techniques", {"signature": "fixture"})
        run = Trace(self.root, scene)
        run.run("picture")
        jobs = {j["name"]: j for j in run.trace}
        self.assertEqual(jobs["V03.frame"]["role"], "t05_evidence_comparison_worker")
        self.assertEqual(jobs["V03.render"]["role"], "motion_2d")
        self.assertIn("style", jobs["V03.render.plan"]["upstream"])
        modifier = next(j for j in run.trace if j["role"] == "t10_match_cut_worker")
        self.assertEqual(modifier["kind"], "contribution")
        self.assertEqual(
            jobs["V03.render.plan"]["upstream"][modifier["name"]],
            "fixture-" + modifier["name"] + ".inspect",
        )
