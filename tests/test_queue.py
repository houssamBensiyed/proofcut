"""Disposable signals and scripted decisions test the protocol, never certify real work."""

import base64
import io
import os
import shutil
import subprocess
from unittest import mock

from test_studio import Project

from studio import (
    assembly,
    assets,
    delegation,
    dependencies,
    direction,
    export,
    motion2d,
    plan,
    recipes,
    render_specs,
    routing,
    sound,
    spotting,
    workflow,
)


def fixture_start(root, number, actor, source):
    """Synthetic exit evidence for offline workflow tests. Real pipes are tested separately."""
    from orchestrator import engine, store

    with mock.patch("orchestrator.runtime.require_monitor"):
        engine._started(root, number, actor, None, source)
    with store.session(root) as db:
        db.execute("UPDATE executions SET phase='exited',exit_code=0 WHERE job=?", (number,))


def fill(value):
    return {
        k: fill(v) if isinstance(v, dict) else "Fixture direction for " + k
        for k, v in value.items()
    }


def task_agent(entry):
    """Simulate a host that reports only the canonical task path on launch."""
    return {
        "role": entry["role"],
        "context": "/root/" + entry["spawn"]["task_name"],
        "context_source": "task_name",
        "model": entry["spawn"]["model"],
        "model_source": "requested",
    }


class Queue(Project):
    def setUp(self):
        super().setUp()
        workflow.enable(self.root)
        camera = self.get("shots/V01.camera")
        for key in camera["keys"]:
            key.setdefault("focus", 0.46)
            key["maxblur"] = 0.006
        self.put("shots/V01.camera", camera)

    def task(self, name):
        tasks = {t.get("name", t["role"]): t for t in workflow.ready(self.root)}
        # Exercise intermediate specialist stages with disposable test evidence.
        # Stop as soon as the requested task is present. Never auto-complete
        # director assignments, production outputs or their final screenings.
        for _ in range(60):
            if name in tasks:
                return tasks[name]
            for key, task in tasks.items():
                if "task" not in task:
                    continue
                job = self.get(task["folder"] + "/job")
                if job["kind"] == "implementation_plan" and any(
                    path.startswith("shots/") and not (self.root / path).is_file()
                    for path in job["form"].get("render_specs", {})
                ):
                    # Leave unrelated work without a pre-authored fixture pending.
                    continue
                if job["kind"] in {"implementation_plan", "contribution"} or key.endswith(
                    (".inspect", ".integrated", ".continuity", ".selection-review")
                ):
                    self.submit(task)
                    break
            else:
                self.fail(f"Expected {name}, got {list(tasks)}")
            tasks = {t.get("name", t["role"]): t for t in workflow.ready(self.root)}
        self.fail("Specialist fixture did not converge")

    def finish(self, name, **fields):
        self.submit(self.task(name), **fields)

    def reserve_fixture(self, role, context=None, source="host_id", *, task=None):
        from orchestrator import engine, store

        engine.resume(self.root)
        with store.session(self.root) as db:
            row = store.one(
                db,
                "SELECT * FROM jobs WHERE role=? AND task IS ? AND present AND state IN ('ready','running')",
                role,
                task,
            )
        self.assertIsNotNone(row, role)
        number = row["id"]
        if row["state"] == "ready":
            engine.claim(self.root, number)
            fixture_start(self.root, number, context or f"fixture-{number}", source)
        return number

    def submit(self, task, **fields):
        name = task["name"]
        folder = self.root / task["folder"]
        job = plan.read(folder, "job")
        if (folder / "answer.json").exists():
            answer = plan.read(folder, "answer")
            if job["kind"] == "implementation_plan":
                answer.update(
                    sequence="Test step 1 before step 2",
                    constraints="Fixture units in px",
                    proof="Proof at frame 0",
                )
                if "render_specs" in job["form"] and "art_request" not in fields:
                    answer["render_specs"] = {
                        path: (
                            {"fixture": "implementation"}
                            if path.startswith("out/components/")
                            else self.get(path[:-5])
                        )
                        for path in job["form"]["render_specs"]
                    }
                if "visual_methods" in job["form"]:
                    answer["visual_methods"] = job["inputs"]["visual_methods"]
                for key in ["decisions", "tests"]:
                    answer[key] = {k: f"Fixture {key} {k}" for k in answer[key]}
            if "evidence" in answer:
                answer["plan_receipt"] = job["upstream"][job["inputs"]["planner"]]
                answer["evidence"] = fill(answer["evidence"])
                if job["kind"] == "contribution":
                    self.put(job["outputs"][0][:-5], {"fixture": "implementation"})
                for file in job["inputs"].get("proof_files", []):
                    if not file.startswith("out/proofs/"):
                        continue
                    path = self.root / file
                    path.parent.mkdir(parents=True, exist_ok=True)
                    if file.endswith(".png"):
                        path.write_bytes(self.fixture_png("blue"))
                    else:
                        frames = job["inputs"]["frames"]
                        subprocess.run(
                            [
                                "ffmpeg",
                                "-v",
                                "error",
                                "-y",
                                "-f",
                                "lavfi",
                                "-i",
                                "color=yellow:size=96x54:rate=24",
                                "-f",
                                "lavfi",
                                "-i",
                                "sine=frequency=330",
                                "-frames:v",
                                str(frames),
                                "-t",
                                str(frames / 24),
                                "-c:v",
                                "libx264",
                                "-threads",
                                "1",
                                "-c:a",
                                "aac",
                                str(path),
                            ],
                            check=True,
                        )
            if "execution" in answer:
                answer["execution"] = fill(answer["execution"])
            if "checks" in answer:
                answer["checks"] = {k: "Observed fixture " + k for k in answer["checks"]}
            if job["kind"] == "scene_plan":
                answer.update(
                    heard=True,
                    playback_method="Test fixture only",
                    selection="Fixture shot selection",
                )
            if job["kind"] in ("spot", "select"):
                answer.update(synchronized=True, playback_method="Test fixture only")
            if "items" in answer:
                answer.update(
                    watched=True,
                    heard=True,
                    decision="approve",
                    synchronized=True,
                    inspected=True,
                    playback_method="Test fixture only",
                )
                for k, v in answer["items"].items():
                    v["observation"] = "Test observation " + k
            if name == "research.plan":
                answer = fill(answer)
            answer["agent"] = {
                "context": "fixture-" + task["role"],
                "role": task["role"],
                "model": task["model"],
            }
            plan.save(folder / "answer.json", {**answer, **fields})
        if getattr(self, "coordinated", False):
            from orchestrator import engine, handoff

            number = self.reserve_fixture(task["role"], task=task["task"])
            submitted = plan.read(folder, "answer")
            submitted.pop("agent")
            submitted.pop("plan_receipt", None)
            plan.save(handoff.directory(self.root, number) / "answer.json", submitted)
            engine.submit(self.root, number)
        else:
            workflow.complete(self.root, task["task"])

    def setup_plan(self, *, submit=True):
        self.audio()
        (self.root / "research.md").write_text("fixture evidence")
        (self.root / "retention.md").write_text("fixture outline")
        for task in (
            "research.plan",
            "research.collect",
            "research.review",
            "script.write",
            "script.review",
            "voice.record",
            "voice.review",
        ):
            self.finish(task)
        scenes = self.get("techniques")
        scenes[1]["icons"] = []
        for scene in scenes:
            scene["visual_parts"] = [
                {
                    "id": "main",
                    "kind": "geometry" if scene["mode"] == "3d" else "data",
                    "method": "native",
                    "why": "Preserve exact spatial measurements",
                    "implementation": "Apply the fixture coordinates",
                    "subject": "Fixture measurement",
                    "purpose": "Testing a measurement",
                }
            ]
        self.put("techniques", scenes)
        paths = dependencies.forms(self.root, create=True)
        for path in paths.values():
            self.put(path[:-5], fill(self.get(path[:-5])))
        if submit:
            self.finish("scene.plan")
            if getattr(self, "coordinated", False):
                from orchestrator import engine

                number = self.reserve_fixture("finishing_editor")
                folder = direction.prepare(self.root)
                engine.submit(self.root, number)
                number = self.reserve_fixture(direction.REVIEWER, "fixture-scene-review")
                plan.save(folder / "review.json", self.reviewed(folder))
                engine.submit(self.root, number)
                number = self.reserve_fixture("finishing_editor")
                plan.seal(self.root, "techniques")
                engine.submit(self.root, number)
            else:
                self.approve_plan()
        return paths

    def test_audit_distinguishes_preparation_launch_and_completion(self):
        report = delegation.audit(self.root)
        self.assertEqual([row["name"] for row in report["missing_launch"]], ["research.plan"])
        task = self.task("research.plan")
        actor = task_agent(task)
        label = task["spawn"]["task_name"]
        with self.assertRaises(ValueError):
            delegation.launched(self.root, label, "/root/unrelated", "task_name")
        for _ in range(2):
            delegation.launched(self.root, label, actor["context"], "task_name")
        report = delegation.audit(self.root)
        self.assertFalse(report["missing_launch"])
        self.assertEqual(report["awaiting_result"][0]["context"], actor["context"])
        self.submit(task, agent=actor)
        report = delegation.audit(self.root)
        self.assertEqual(report["missing_launch"][0]["name"], "research.collect")
        self.assertEqual(report["current_receipts"], 1)
        self.assertFalse(report["discrepancies"] or report["unlogged_receipts"])
        self.assertEqual(len(delegation.journal(self.root).read_text().splitlines()), 4)
        with self.assertRaises(ValueError):
            delegation.launched(self.root, label, actor["context"], "task_name")

    def test_audit_keeps_missing_launch_visible_after_answer(self):
        self.finish("research.plan")
        report = delegation.audit(self.root)
        self.assertEqual(report["discrepancies"][0]["issue"], "no_launch_record")
        self.assertEqual(report["discrepancies"][0]["name"], "research.plan")
        delegation.journal(self.root).unlink()
        self.assertEqual(
            delegation.audit(self.root)["unlogged_receipts"][0]["name"], "research.plan"
        )

    def test_audit_includes_assignments_omitted_from_shot_batch(self):
        self.setup_plan()
        batch = workflow.ready(self.root, ["V01"])
        for item in batch:
            actor = task_agent(item)
            delegation.launched(
                self.root, item["spawn"]["task_name"], actor["context"], "task_name"
            )
        report = delegation.audit(self.root)
        missing = {row["name"] for row in report["missing_launch"]}
        self.assertTrue(missing)
        self.assertEqual(
            missing, {r["name"] for r in workflow.ready(self.root)} - {r["name"] for r in batch}
        )
        self.assertEqual(len(report["awaiting_result"]), len(batch))

    def test_audit_checks_returned_context(self):
        task = self.task("research.plan")
        delegation.launched(self.root, task["spawn"]["task_name"], "host-123", "host_id")
        self.submit(task)
        report = delegation.audit(self.root)
        self.assertEqual(report["discrepancies"][0]["issue"], "context_mismatch")

    def test_name_only_host_can_resume_research_without_claiming_confirmation(self):
        task = self.task("research.plan")
        agent = task_agent(task)
        for prompt in (task["spawn"]["message"], (self.root / task["instructions"]).read_text()):
            self.assertIn("context_source=task_name", prompt)
            self.assertIn("model_source=requested", prompt)
        for invalid in (
            dict(agent, context=""),
            dict(agent, model="gpt-6.1-terra"),
            dict(agent, model_source="assumed"),
            dict(agent, context_source="host_id"),
            {k: v for k, v in agent.items() if k != "model_source"},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.submit(task, agent=invalid)
        self.submit(task, agent=agent)
        result = self.get(task["folder"] + "/result")
        self.assertEqual(result["answer"]["agent"], agent)
        worker = self.task("research.collect")
        self.assertEqual(
            self.get(worker["folder"] + "/job")["upstream"]["research.plan"], result["receipt"]
        )
        workflow.fail(self.root, worker["task"], "Temporary source outage")
        retry = self.task("research.collect")
        (self.root / "research.md").write_text("Fixture evidence")
        with self.assertRaisesRegex(ValueError, "assignment and attempt"):
            self.submit(retry, agent=task_agent(worker))
        self.submit(retry, agent=task_agent(retry))
        reviewer = self.task("research.review")
        with self.assertRaisesRegex(ValueError, "assignment and attempt"):
            self.submit(reviewer, agent=dict(task_agent(reviewer), context=agent["context"]))
        self.submit(reviewer, agent=task_agent(reviewer))
        self.assertEqual(self.task("script.write")["role"], "story_editor")

    def test_native_context_and_model_confirmation_are_independent(self):
        task = self.task("research.plan")
        agent = dict(task_agent(task), context="agent_0123456789ab", context_source="host_id")
        self.submit(task, agent=agent)
        worker = self.task("research.collect")
        (self.root / "research.md").write_text("Fixture evidence")
        with self.assertRaisesRegex(ValueError, "separate agent contexts"):
            self.submit(worker, agent=dict(agent, role=worker["role"], model=worker["model"]))
        self.submit(
            worker,
            agent=dict(
                task_agent(worker), context=worker["spawn"]["task_name"], model_source="confirmed"
            ),
        )
        self.assertEqual(self.task("research.review")["role"], "editorial_reviewer")

    def test_invalid_saved_identity_reissues_task_and_keeps_legacy_receipt(self):
        task = self.task("research.plan")
        self.submit(task)
        path = task["folder"] + "/result"
        legacy = self.get(path)
        legacy["answer"]["agent"]["context"] = task["spawn"]["task_name"]
        legacy["receipt"] = plan.digest([task["task"], legacy["answer"], legacy["files"]])
        self.put(path, legacy)
        replacement = self.task("research.plan")
        self.assertNotEqual(replacement["task"], task["task"])
        job = self.get(replacement["folder"] + "/job")
        self.assertEqual(job["replaces"], legacy["receipt"])
        self.assertEqual(self.get(path), legacy)
        agent = task_agent(replacement)
        for invalid in ("root", "/root", "agent id", "/root//agent", "editor/agent"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.submit(
                    replacement, agent=dict(agent, context=invalid, context_source="host_id")
                )
        agent["context"] = "/root/editor/" + replacement["spawn"]["task_name"]
        self.submit(replacement, agent=agent)
        self.assertEqual(self.task("research.collect")["role"], "researcher")

    def test_entire_catalog_and_mode_boundaries(self):
        self.assertEqual(len(direction.INDEX), 276)
        for field in ("dependencies", "steps", "check", "repair"):
            self.assertEqual(
                len({plan.digest(recipe[field]) for recipe in recipes.BOOK.values()}), 276
            )
        self.assertEqual(direction.INDEX.keys(), recipes.BOOK.keys())
        for code, name in direction.INDEX:
            choices = [{"category": code, "technique": name}] * 2
            tree = dependencies.resolve({"mode": "3d", "choices": choices})
            self.assertEqual(len(tree["techniques"]), 1)
            self.assertGreaterEqual(len(next(iter(tree["techniques"].values()))), 3)
        a, b, _ = self.get("techniques")
        self.assertIn("depth_of_field", dependencies.resolve(a)["cinematography"])
        tree = dependencies.resolve(b)
        self.assertNotIn("cinematography", tree)
        self.assertIn("type", tree["components"])
        with self.assertRaisesRegex(ValueError, "components"):
            dependencies.resolve(dict(b, components=["rig"]))
        with self.assertRaisesRegex(ValueError, "standard"):
            dependencies.resolve(dict(a, renderer="cinema"))

    def replan(self, scenes):
        self.put("techniques", scenes)
        for path in dependencies.forms(self.root, create=True).values():
            form = fill(self.get(path[:-5]))
            for z, key in enumerate(form.get("assembly", {}), 1):
                form["assembly"][key] = {
                    "first_frame": 5,
                    "end_frame": 29,
                    "box": [160 * (z - 1), 0, 160, 90],
                    "z": z,
                    "opacity": 1,
                }
            self.put(path[:-5], form)
        self.finish("scene.plan")
        self.approve_plan()

    @staticmethod
    def fixture_png(color):
        from PIL import Image

        buf = io.BytesIO()
        test = Image.new("RGBA", (1024, 1024))
        test.paste(color, (20, 20, 700, 900))
        test.save(buf, format="PNG")
        return buf.getvalue()

    @staticmethod
    def subject():
        return {
            "id": "bag",
            "kind": "subject",
            "method": "generate",
            "subject": "A single satchel",
            "purpose": "Mark the passenger's luggage",
            "why": "Preserve the worn leather grain",
            "prompt": "Brown satchel side view with brass buckle, isolated with a clear margin",
            "canvas": "cutout",
        }

    def test_scene_plan_cannot_be_skipped_even_with_valid_files(self):
        self.setup_plan(submit=False)
        with self.assertRaisesRegex(ValueError, "scene.plan"):
            direction.prepare(self.root)
        job = self.task("scene.plan")
        self.assertEqual(job["role"], "scene_director")
        with self.assertRaisesRegex(ValueError, "Wrong agent"):
            self.submit(
                job,
                agent={"role": job["role"], "model": "gpt-6.1-terra", "context": "fixture-other"},
            )
        with self.assertRaisesRegex(ValueError, "listening"):
            self.submit(job, heard=False)
        self.submit(job)
        folder = direction.prepare(self.root)
        report = self.reviewed(folder)
        report["agent"]["context"] = "fixture-scene_director"
        plan.save(folder / "review.json", report)
        self.assertEqual(workflow.ready(self.root)[0]["role"], direction.REVIEWER)
        with self.assertRaisesRegex(ValueError, "approval"):
            plan.seal(self.root, "techniques")
        report["agent"]["context"] = "new-independent-review"
        report["scenes"]["V01"].update(
            decision="revise", fix="Shift the ticket earlier", retest="Hold from 1.5s"
        )
        plan.save(folder / "review.json", report)
        with self.assertRaisesRegex(ValueError, "approval"):
            plan.seal(self.root, "techniques")
        reopened = self.task("scene.plan")
        self.assertNotEqual(job["task"], reopened["task"])
        with self.assertRaisesRegex(ValueError, "rejected treatment"):
            self.submit(reopened)
        scenes = self.get("techniques")
        scenes[0]["movement"] = "Reveal the ticket by 1.5 seconds"
        scenes[0]["responses"] = {folder.name[:12] + "/V01": "Moved the reveal"}
        self.replan(scenes)
        self.assertTrue(self.task("V01.set.plan"))

    def test_standalone_audio_commands_wait_for_the_worker(self):
        with self.assertRaisesRegex(ValueError, "music.implement"):
            sound.mix(self.root, preview=True)
        with self.assertRaisesRegex(ValueError, "sfx.implement"):
            sound.mix(self.root)
        self.setup_plan()
        with self.assertRaisesRegex(ValueError, "music.implement"):
            plan.seal(self.root, "music")
        with self.assertRaisesRegex(ValueError, "voice.record"):
            assets.narrate(self.root)
        self.post.assert_not_called()

    def test_scene_screening_requires_the_astra_reviewer_and_listening(self):
        self.setup_plan()
        folder, _ = direction.current(self.root)
        report = plan.read(folder, "review")
        for changed in (
            dict(report, heard=False),
            dict(report, agent=dict(report["agent"], model="gpt-6.1-terra")),
            dict(report, agent=dict(report["agent"], context="fixture-story_editor")),
        ):
            plan.save(folder / "review.json", changed)
            self.assertEqual([r["role"] for r in workflow.ready(self.root)], [direction.REVIEWER])
        plan.save(folder / "review.json", report)
        self.assertIn("V01.set.plan", {r["name"] for r in workflow.ready(self.root)})

    def test_scene_reviewer_name_must_match_this_version_before_sealing(self):
        self.setup_plan(submit=False)
        self.finish("scene.plan")
        folder = direction.prepare(self.root)
        report = self.reviewed(folder)
        agent = task_agent(self.task(direction.REVIEWER))
        stale = dict(agent, context="/root/" + direction.REVIEWER + "_000000000000")
        for changed in (dict(report, agent=stale), dict(report, agent=agent, heard=False)):
            plan.save(folder / "review.json", changed)
            with self.assertRaisesRegex(ValueError, "approval"):
                plan.seal(self.root, "techniques")
        plan.save(folder / "review.json", dict(report, agent=agent))
        plan.seal(self.root, "techniques")
        self.assertIn("V01.set.plan", {r["name"] for r in workflow.ready(self.root)})

    def test_astra_can_request_image_before_any_worker_is_released(self):
        old_paths = self.setup_plan()
        planner = self.task("V01.set.plan")
        job = self.get(planner["folder"] + "/job")
        self.assertEqual(job["role"], "t01_3d_reconstructions_planner")
        self.assertEqual(job["inputs"]["visual_methods"], {"main": "native"})
        take = job["inputs"]["narration"]
        self.assertEqual(take["sha256"], spotting.checksum(self.root / take["file"]))
        self.assertIn(".codex/AGENTS.md", (self.root / planner["instructions"]).read_text())
        with self.assertRaisesRegex(ValueError, "approved visual_methods"):
            self.submit(planner, visual_methods={"main": "generate"})
        with self.assertRaisesRegex(ValueError, "Preserve native"):
            self.submit(planner, art_request=dict(self.subject(), id="main"))
        part = dict(self.subject(), kind="texture")
        self.submit(planner, art_request=part)
        self.assertFalse((self.root / planner["folder"] / "result.json").exists())
        self.assertEqual(self.get("workflow/art-requests/" + planner["task"])["part"], part)
        self.assertEqual(workflow.ready(self.root)[0]["role"], "scene_director")
        with self.assertRaises(ValueError):
            plan.locked(self.root, "techniques")
        with self.assertRaisesRegex(ValueError, "stale"):
            workflow.complete(self.root, planner["task"])
        new_paths = dependencies.forms(self.root, create=True)
        self.assertNotEqual(old_paths["shot/V01"], new_paths["shot/V01"])
        self.assertEqual(old_paths["shot/V02"], new_paths["shot/V02"])
        self.replan(self.get("techniques"))
        self.assertEqual([i["name"] for i in workflow.ready(self.root, ["V01"])], ["V01.art.plan"])
        with self.assertRaisesRegex(ValueError, "blocked"):
            assets.artwork(self.root, shot="V01", generate=True)
        art = self.task("V01.art")
        self.assertEqual(art["model"], "gpt-6.1-terra")
        self.assertEqual(
            self.get(art["folder"] + "/job")["inputs"]["implementation_plan"]["visual_methods"],
            {"bag": "generate"},
        )
        with self.assertRaisesRegex(ValueError, "Only an Astra shot planner"):
            self.submit(art, art_request=dict(part, prompt="Change the prompt"))
        self.post.assert_not_called()

    def test_astra_reference_edit_needs_preservation_and_renewed_review(self):
        self.setup_plan()
        self.finish("style")
        task = self.task("V02.frame.plan")
        ref = "icons/bag.png"
        (self.root / ref).write_bytes(self.fixture_png("red"))
        part = dict(self.subject(), method="edit", reference=ref)
        with self.assertRaisesRegex(ValueError, "preserve"):
            self.submit(task, art_request=part)
        self.submit(
            task, art_request=dict(part, preserve="Keep the original silhouette and leather grain")
        )
        self.assertEqual(workflow.ready(self.root)[0]["role"], "scene_director")
        self.replan(self.get("techniques"))
        art = self.task("V02.art.plan")
        self.assertEqual(
            self.get(art["folder"] + "/job")["inputs"]["visual_methods"], {"bag": "edit"}
        )
        self.assertEqual(
            self.get("workflow/art-requests/" + task["task"])["references"]["bag"],
            spotting.checksum(self.root / ref),
        )
        self.post.assert_not_called()

    def test_render_specs_block_worker_changes_and_unsupported_designs(self):
        self.setup_plan()
        planner = self.task("V01.set.plan")
        path = "shots/V01.scene.json"
        original = self.get(path[:-5])
        with self.assertRaisesRegex(ValueError, "Unknown graphic design"):
            self.submit(planner, render_specs={path: dict(original, design="unknown")})
        with self.assertRaisesRegex(ValueError, "lighting"):
            self.submit(planner, render_specs={path: dict(original, environment="preset")})
        with self.assertRaisesRegex(ValueError, "complete object"):
            self.submit(planner, render_specs={path: {}})
        with self.assertRaisesRegex(ValueError, "assigned render_specs"):
            self.submit(planner, render_specs={path: original, "other.json": original})
        self.submit(planner)
        worker = self.task("V01.set")
        job = self.get(worker["folder"] + "/job")
        self.assertIn("3D/reference scale and silhouette", job["form"]["evidence"])
        self.assertEqual(job["inputs"]["implementation_plan"]["render_specs"][path], original)
        altered = self.get(path[:-5])
        altered["objects"].pop()
        with mock.patch("studio.workflow.playable"):
            for variant in (altered, dict(original, model="cassini")):
                self.put(path[:-5], variant)
                with self.assertRaisesRegex(ValueError, "differs from Astra"):
                    self.submit(worker)
            import sys

            result = subprocess.run(
                [sys.executable, "-m", "studio", "apply-plan", str(self.root), worker["task"]],
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn(path, result.stdout)
            self.assertEqual(self.get(path[:-5]), original)
            self.submit(worker)
            with self.assertRaisesRegex(ValueError, "stale"):
                render_specs.apply(self.root, worker["task"])
        review = self.task("V01.set.inspect")
        self.assertIn(
            "3D/reference scale and silhouette",
            self.get(review["folder"] + "/job")["form"]["checks"],
        )

    def test_locked_camera_lights_and_cinema_focus_limits(self):
        self.setup_plan()
        self.finish("V01.set")
        self.finish("V01.set.inspect")
        camera = self.task("V01.camera.plan")
        spec = self.get("shots/V01.camera")
        with self.assertRaisesRegex(ValueError, "sharp optics"):
            render_specs.check_camera(spec, cinema=True)
        del spec["keys"][0]["focus"]
        with self.assertRaisesRegex(ValueError, "focus, aperture"):
            self.submit(camera, render_specs={"shots/V01.camera.json": spec})
        self.submit(camera)
        self.finish("V01.light.plan")
        with mock.patch("studio.workflow.playable"):
            for task, path, field in [
                ("V01.camera", "shots/V01.camera", "keys"),
                ("V01.light", "shots/V01.lights", "lights"),
            ]:
                worker = self.task(task)
                spec = self.get(path)
                spec[field][0]["focus" if field == "keys" else "intensity"] = 3.75
                self.put(path, spec)
                with self.assertRaisesRegex(ValueError, "differs from Astra"):
                    self.submit(worker)
                render_specs.apply(self.root, worker["task"])
                self.submit(worker)

    def test_only_directed_worker_and_independent_reviewer_can_advance(self):
        self.setup_plan()
        task = self.task("V01.set.plan")
        launch = task["spawn"]
        self.assertEqual(launch["model"], "gpt-6.3-astra")
        self.assertIn(str(self.root / task["instructions"]), launch["message"])
        self.assertEqual(routing.dispatch(self.root, ["V01"])[task["role"]]["spawns"], [launch])
        with self.assertRaisesRegex(ValueError, "Wrong agent"):
            self.submit(
                task, agent={"role": task["role"], "model": "gpt-6.1-terra", "context": "test"}
            )
        self.submit(task)
        worker = self.task("V01.set")
        self.assertTrue(worker["role"].endswith("_worker"))
        workflow.clarify(self.root, worker["task"], "Which units define the hull dimensions?")
        revised = self.task("V01.set.plan")
        self.assertNotEqual(revised["task"], task["task"])
        self.assertIn("hull", self.get(revised["folder"] + "/job")["corrections"][0]["question"])
        self.submit(revised)
        worker = self.task("V01.set")
        self.assertIn("apply-plan", (self.root / worker["instructions"]).read_text())
        self.assertEqual(render_specs.apply(self.root, worker["task"]), ["shots/V01.scene.json"])
        with self.assertRaisesRegex(ValueError, "exact Astra plan"):
            self.submit(worker, plan_receipt="unapproved")
        self.submit(worker)
        self.assertEqual(
            [i["name"] for i in workflow.ready(self.root, ["V01"])], ["V01.set.inspect"]
        )
        inspection = self.task("V01.set.inspect")
        with self.assertRaisesRegex(ValueError, "separate agent contexts"):
            self.submit(
                inspection,
                agent={
                    "role": inspection["role"],
                    "model": inspection["model"],
                    "context": "fixture-" + task["role"],
                },
            )
        with self.assertRaisesRegex(ValueError, "playback"):
            self.submit(inspection, watched=False)
        self.submit(inspection)
        self.assertEqual(
            {i["name"] for i in workflow.ready(self.root, ["V01"])},
            {"V01.camera.plan", "V01.light.plan"},
        )

    def test_review_returns_directed_edit_and_caches_unchanged_images(self):
        self.setup_plan()
        scenes = self.get("techniques")
        scenes[2]["visual_parts"] = [
            self.subject(),
            dict(
                self.subject(),
                id="tag",
                kind="prop",
                prompt="Single luggage tag, isolated with a clear margin",
            ),
        ]
        self.replan(scenes)
        self.finish("style")
        images = [self.fixture_png(color) for color in ("red", "blue", "green")]
        self.post.side_effect = [
            {"data": [{"b64_json": base64.b64encode(raw).decode()}]} for raw in images
        ]
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test"}):
            self.task("V03.art")
            assets.artwork(self.root, generate=True, shot="V03")
            original = assets.layer_index(self.root, "V03")
            self.finish("V03.art")
            self.put("shots/V03.frame", {"layers": [{"art": "bag"}]})
            self.finish("V03.frame")
            (self.root / "shots/V03.mp4").write_bytes(b"first")
            with mock.patch("studio.workflow.playable"):
                with self.assertRaisesRegex(ValueError, "tag"):
                    self.finish("V03.render")
                task = self.task("V03.render")["task"]
                with self.assertRaisesRegex(ValueError, "direct dependency"):
                    workflow.clarify(self.root, task, "Missing tag binding", "V01.set")
                workflow.clarify(self.root, task, "Missing tag binding", "V03.frame")
                with self.assertRaisesRegex(ValueError, "stale"):
                    render_specs.apply(self.root, task)
                self.assertEqual(self.task("V03.frame.plan")["model"], "gpt-6.3-astra")
                self.put("shots/V03.frame", {"layers": [{"art": "bag"}, {"art": "tag"}]})
                self.finish("V03.frame")
                self.motion_receipt("V03")
                self.finish("V03.render")
            repair = {
                "decision": "revise",
                "target": "V03.art",
                "fix": "Correct the buckle on the bag",
                "retest": "Check the buckle at frame 40",
            }
            with self.assertRaises(ValueError):
                self.finish("V03.review", **repair)
            self.finish(
                "V03.review",
                **repair,
                image_edit={
                    "id": "bag",
                    "prompt": "Close the brass buckle.",
                    "preserve": "Original stitching and silhouette.",
                },
            )
            self.assertEqual(self.task("V03.art")["model"], "gpt-6.1-terra")
            pending = assets.artwork(self.root, shot="V03")
            self.assertEqual([q["operation"] for q in pending], ["edit"])
            self.assertEqual(pending[0]["reference"], original["bag"]["file"])
            assets.artwork(self.root, generate=True, shot="V03")
            assets.artwork(self.root, generate=True, shot="V03")
            self.finish("V03.art")
        next_frame = self.task("V03.frame.plan")
        self.assertEqual(
            self.get(next_frame["folder"] + "/job")["inputs"]["visual_methods"],
            {"bag": "edit", "tag": "generate"},
        )
        self.assertEqual(self.post.call_count, 3)
        url, headers, body = self.post.call_args.args
        self.assertTrue(url.endswith("/images/edits"))
        self.assertIn("multipart/form-data", headers["Content-Type"])
        self.assertIn(images[0], body)
        self.assertIn(b"Close the brass buckle. Preserve Original stitching and silhouette.", body)
        current = assets.layer_index(self.root, "V03")
        self.assertEqual(current["tag"], original["tag"])
        self.assertEqual((self.root / current["bag"]["file"]).read_bytes(), images[2])
        self.assertEqual((self.root / original["bag"]["file"]).read_bytes(), images[0])

    def test_preplanned_edits_bind_reference_and_reuse(self):
        self.setup_plan()
        scenes = self.get("techniques")
        scene = scenes[2]
        s = self.subject()
        scene["visual_parts"] = [s]
        s["method"] = "native"
        with self.assertRaisesRegex(ValueError, "image model"):
            self.replan(scenes)
        ref = self.root / "existing.png"
        ref.write_bytes(self.fixture_png("red"))
        s.update(
            method="edit",
            reference="existing.png",
            preserve="Straps and canvas registration",
            prompt="Remove the old label",
        )
        self.replan(scenes)
        (job,) = assets.jobs(self.root, "V03")
        self.assertEqual(job["operation"], "edit")
        assets.store_art(self.root, job, self.fixture_png("green"), "test-model")
        ref.write_bytes(self.fixture_png("blue"))
        with self.assertRaisesRegex(ValueError, "stale|changed|review"):
            plan.locked(self.root, "techniques")
        s.pop("prompt")
        s.pop("preserve")
        s.update(method="reuse", reference=job["file"])
        self.replan(scenes)
        self.task("V03.art")
        self.assertFalse(assets.artwork(self.root, generate=True, shot="V03"))
        self.finish("V03.art")
        self.post.assert_not_called()

    def test_complex_and_simple_inserts_are_screened_in_order(self):
        self.setup_plan()
        scenes = self.get("techniques")
        scene = scenes[2]
        scene["mode"] = "evidence"
        for key in ("Archival videos", "Newspapers"):
            scene["choices"].append(
                {
                    "category": "01",
                    "technique": key,
                    "at": 20.5,
                    "cue": "A ticket",
                    "why": "Check provenance against the " + key,
                    "how": "Show the dated area alongside the ticket",
                }
            )
        self.replan(scenes)

        def clip(sid, color, frames):
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    f"color={color}:size=160x90:rate=24",
                    "-frames:v",
                    str(frames),
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(self.root / f"shots/{sid}.mp4"),
                ],
                check=True,
            )
            self.put("shots/" + sid, {"fixture": True})

        complex_id, simple_id = [
            recipes.token(scene, ("01", key)) for key in ("Archival videos", "Newspapers")
        ]
        clip("V03", "blue", 240)
        clip(complex_id, "red", 24)
        clip(simple_id, "yellow", 24)
        clip_task = self.task("V03.clip")
        execution = self.get(clip_task["folder"] + "/job")["form"]["execution"]
        with self.assertRaisesRegex(ValueError, "Execution evidence"):
            self.submit(clip_task, execution=execution)
        self.finish("V03.clip")
        self.finish("V03.base-review")
        self.finish("V03." + complex_id)
        self.finish("V03." + simple_id)
        with self.assertRaisesRegex(ValueError, "wait"):
            assembly.assemble(self.root, "V03")
        self.finish("V03." + complex_id + ".review")
        self.task("V03.assemble")
        assembly.assemble(self.root, "V03")
        self.finish("V03.assemble")
        movie = self.root / "shots/V03.assembled.mp4"

        def sample(t):
            return subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    t,
                    "-i",
                    str(movie),
                    "-frames:v",
                    "1",
                    "-vf",
                    "crop=2:2:20:20",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )[:3]

        self.assertGreater(sample("0.5")[0], 230)
        self.assertGreater(sample("1.5")[2], 230)
        with self.assertRaisesRegex(ValueError, "Playback evidence"):
            self.finish("V03.review", checks={})
        self.finish(
            "V03.review",
            checks=fill(self.get(self.task("V03.review")["folder"] + "/job")["form"]["checks"]),
        )
        movie.write_bytes(b"changed")
        self.task("V03.assemble")
        with self.assertRaisesRegex(ValueError, "Stale assembly"):
            self.finish("V03.assemble")

    def test_split_repair_uses_reviewed_piece_and_keeps_other_parts(self):
        from studio import art_direction

        self.setup_plan()
        scenes = self.get("techniques")
        scene = scenes[2]
        scene["choices"].append(
            {
                "category": "01",
                "technique": "AI-generated images",
                "at": 21,
                "cue": "A ticket",
                "why": "Keep an identifiable illustration separate from the record",
                "how": "Label the satchel as illustrative beside the purchase",
            }
        )
        scene["disclosure"] = "Illustrated luggage"
        scene["visual_parts"] = [
            dict(
                self.subject(),
                parts=[
                    {"id": part, "instruction": "Isolate the " + part, "pivot": [0.5, 0.2]}
                    for part in ("strap", "body")
                ],
            )
        ]
        self.replan(scenes)
        self.assertEqual(recipes.layers(scene)[1], [])
        (master,) = assets.jobs(self.root, "V03")
        assets.store_art(self.root, master, self.fixture_png("red"), "test")
        for job, color in zip(assets.jobs(self.root, "V03")[1:], ["green", "blue"], strict=True):
            self.assertEqual(job["reference"], master["file"])
            assets.store_art(self.root, job, self.fixture_png(color), "test")
        before = assets.layer_index(self.root, "V03")
        request = {
            "image_edit": {
                "id": "bag.strap",
                "prompt": "Remove white halo",
                "preserve": "Keep position and leather grain",
            }
        }
        art_direction.bind_correction(self.root, "V03.art", request)
        workflow.change(self.root, "V03.art", request)
        (job,) = assets.artwork(self.root, shot="V03")
        self.assertEqual(job["operation"], "edit")
        self.assertEqual(job["reference"], before["bag.strap"]["file"])
        assets.store_art(self.root, job, self.fixture_png("yellow"), "test")
        after = assets.layer_index(self.root, "V03")
        self.assertEqual(after["bag.body"], before["bag.body"])
        self.assertEqual(after["bag"], before["bag"])
        self.assertNotEqual(after["bag.strap"], before["bag.strap"])
        self.assertEqual(after["bag.strap"]["pivot"], [0.5, 0.2])

    def test_animated_insert_gets_its_own_render_and_review(self):
        from test_cinema import diagram

        from studio.cinema import engine

        self.setup_plan()
        scenes = self.get("techniques")
        scene = scenes[2]
        scene["mode"] = "evidence"
        scene["choices"].append(
            {
                "category": "04",
                "technique": "Animated maps",
                "at": 20.5,
                "cue": "A ticket",
                "why": "Locate the route midpoint",
                "how": "Track the recorded route",
            }
        )
        self.replan(scenes)
        token = recipes.token(scene, ("04", "Animated maps"))
        self.put("shots/" + token + ".motion", diagram())
        task = self.task("V03." + token)
        job = self.get(task["folder"] + "/job")
        self.assertIn("animation", job["inputs"]["build"])
        self.assertNotIn("cinematography", job["inputs"]["build"])
        altered = diagram()
        altered["layers"][0]["length"] += 10
        self.put("shots/" + token + ".motion", altered)
        with self.assertRaisesRegex(ValueError, "differs from Astra"):
            engine.production(self.root, token, "check")
        render_specs.apply(self.root, task["task"])
        engine.production(self.root, token, "check")
        with self.assertRaisesRegex(ValueError, "ready"):
            engine.production(self.root, "Lmissing", "check")
        # The integration test for assembly checks real frames. Exercise the receipt gate here.
        with mock.patch("studio.workflow.playable"):
            path = self.root / f"shots/{token}.mp4"
            path.write_bytes(b"disposable")
            self.put("shots/" + token + ".render", {"signature": "stale"})
            with self.assertRaisesRegex(ValueError, "Stale component"):
                self.finish("V03." + token)
            self.put(
                "shots/" + token + ".render",
                {
                    "signature": engine.signature(self.root, job["inputs"]["virtual"]),
                    "clip": spotting.checksum(path),
                },
            )
            self.finish("V03." + token)
        self.assertEqual(self.task("V03." + token + ".review")["role"], "motion_2d_reviewer")
        from studio import review

        assignments = review.assignments(self.root, [], [])
        self.assertTrue(
            any(v.get("component") == "V03." + token for v in assignments["2d"].values())
        )
        scene["choices"][-1].update(category="01", technique="3D reconstructions")
        tree = dependencies.resolve(scene)
        (spatial,) = tree["insert_builds"].values()
        self.assertIn("depth_of_field", spatial["cinematography"])
        self.assertNotIn("cinematography", tree)
        scene["disclosure"] = "Illustrative reconstruction"
        self.replan(scenes)
        assignments = review.assignments(self.root, [], [])
        component = "V03." + recipes.token(scene, ("01", "3D reconstructions"))
        self.assertEqual(
            {
                q["kind"]
                for q in assignments["cinematography"].values()
                if q.get("component") == component
            },
            {"lighting", "camera"},
        )

    def test_original_recording_survives_picture_and_audition(self):
        import numpy as np
        from test_studio import tone

        from studio import dialogue

        self.audio()
        scenes = self.get("techniques")
        last = scenes[2]
        last["choices"].append({"category": "12", "technique": "Interview audio"})
        with self.assertRaisesRegex(ValueError, "verified"):
            dialogue.sources(self.root, last)
        last["speech"] = [
            {
                "file": "audio/voice.wav",
                "source": "Fixture segment four",
                "start": 28,
                "end": 29,
                "offset": 0.5,
                "trim_db": 0,
            }
        ]
        sound.wav(self.root / "audio/voice.wav", tone(2, 450))
        self.assertIn("audio/voice.wav", dialogue.sources(self.root, last))
        self.put("techniques", scenes)
        f = self.get("film")
        with self.assertRaisesRegex(ValueError, "pause"):
            sound.capture(self.root, f)
        sound.wav(assets.voice_file(self.root, f["sections"][-1]), tone(8))
        full = sound.capture(self.root, f)
        lo, hi = sound.frames(28.25, 28.75)
        self.assertGreater(np.max(full[lo:hi]), 0.05)
        np.testing.assert_array_equal(full[lo:hi], sound.capture(self.root, f, lo, hi))

    def test_research_handoff_and_changed_files_need_a_fresh_answer(self):
        self.finish("research.plan")
        first = self.task("research.collect")
        path = self.root / "research.md"
        path.write_text("First source")
        with self.assertRaisesRegex(ValueError, "exact Astra plan"):
            self.submit(first, plan_receipt="unapproved")
        with self.assertRaisesRegex(ValueError, "Terra cannot"):
            self.submit(first, decision="approve")
        self.put(first["folder"] + "/answer", self.get(first["folder"] + "/job")["form"])
        with self.assertRaisesRegex(ValueError, "Terra cannot"):
            self.submit(first, draft={"cues": []})
        self.put(first["folder"] + "/answer", self.get(first["folder"] + "/job")["form"])
        self.submit(first)
        self.finish("research.review")
        path.write_text("Different source")
        with self.assertRaisesRegex(ValueError, "stale"):
            workflow.complete(self.root, first["task"])
        second = self.task("research.collect")
        self.assertNotEqual(first["task"], second["task"])
        self.assertEqual(self.get(second["folder"] + "/answer")["plan_receipt"], "")
        self.submit(second)
        self.assertEqual(self.task("research.review")["model"], "gpt-6.3-astra")

    def test_review_and_work_must_report_observations_instead_of_plan_text(self):
        self.setup_plan()
        planner = self.task("style.plan")
        keys = self.get(planner["folder"] + "/job")["form"]["decisions"]
        copied = {k: f"Fixture tests {k}" for k in keys}
        with self.assertRaisesRegex(ValueError, "separate observable test"):
            self.submit(planner, decisions=copied)
        self.put("style", {"ink": "black"})
        self.submit(planner)
        worker = self.task("style")
        with self.assertRaisesRegex(ValueError, "actual evidence"):
            self.submit(worker, evidence=copied)
        self.submit(worker)
        inspector = self.task("style.inspect")
        with self.assertRaisesRegex(ValueError, "actual checks"):
            self.submit(inspector, checks=copied)
        self.submit(inspector)

    def test_audio_rejection_compares_the_audible_choice(self):
        cue = {
            "id": "M01",
            "start": 0,
            "end": 2,
            "offset": 0,
            "category": "ambient",
            "energy": "low",
        }
        selection = {"cues": [cue]}
        ref = {"selection": selection, "selected_audio": {"M01": "original"}}
        job = {"name": "music.selection-review", "inputs": {"compare_against": ref}}
        key = workflow.rejection_key(job)
        selection["playback_method"] = "Another player"
        cue.update(why="Changed explanation", file="renamed.wav")
        self.assertEqual(key, workflow.rejection_key(job))
        cue["offset"] = 4
        self.assertNotEqual(key, workflow.rejection_key(job))
        cue["offset"] = 0
        ref["selected_audio"]["M01"] = "different"
        self.assertNotEqual(key, workflow.rejection_key(job))

    def test_review_can_reopen_the_research_brief(self):
        original = self.task("research.plan")
        self.finish("research.plan")
        (self.root / "research.md").write_text("Limited fixture evidence")
        self.finish("research.collect")
        self.finish(
            "research.review",
            decision="revise",
            target="research.plan",
            fix="Narrow the scope to the available evidence",
            retest="Verify each of the new claims against the primary source",
        )
        self.assertNotEqual(self.task("research.plan")["task"], original["task"])
        self.assertEqual([job["name"] for job in workflow.ready(self.root)], ["research.plan"])

    def test_voice_retime_reuses_recording_but_requires_a_new_listen(self):
        from test_studio import tone

        self.audio()
        (self.root / "research.md").write_text("fixture evidence")
        (self.root / "retention.md").write_text("fixture outline")
        for task in (
            "research.plan",
            "research.collect",
            "research.review",
            "script.write",
            "script.review",
        ):
            self.finish(task)
        story = self.get("film")
        left, right = story["sections"][-2:]
        sound.wav(assets.voice_file(self.root, left), tone(8.7))
        last = assets.voice_file(self.root, right)
        sound.wav(last, tone(10.12))
        original = spotting.checksum(last)
        recording = self.task("voice.record")
        self.assertIn("HTTP 429", recording["action"])
        self.assertIn("HTTP 429", (self.root / recording["instructions"]).read_text())
        self.submit(recording)
        initial = self.task("voice.review")
        with self.assertRaisesRegex(ValueError, "runs long"):
            self.submit(initial)
        self.submit(
            initial,
            decision="revise",
            target="script.write",
            item=right["id"],
            fix="Move the last boundary 1.25 seconds earlier",
            retest="Check the entire last word and release",
        )
        prior = self.get(initial["folder"] + "/job")
        correction = workflow.edits(self.root, "script.write")[-1]
        self.assertTrue(workflow.same_rejection(self.root, prior, correction))
        changed = self.get(initial["folder"] + "/job")
        changed["inputs"]["media"]["voice/" + assets.voice_file(self.root, left).name] = "new"
        self.assertTrue(workflow.same_rejection(self.root, changed, correction))
        retake = {**correction, "target": "voice.record"}
        changed["inputs"]["ranges"][right["id"]][0] -= 1.25
        self.assertTrue(workflow.same_rejection(self.root, changed, retake))
        changed["inputs"]["media"]["voice/" + last.name] = "replacement"
        self.assertFalse(workflow.same_rejection(self.root, changed, retake))
        left["end"] -= 1.25
        right["start"] = left["end"]
        self.put("film", story)
        self.finish("script.write")
        self.finish("script.review")
        self.task("voice.record")
        assets.narrate(self.root)
        self.post.assert_not_called()
        self.finish("voice.record")
        review = self.task("voice.review")
        self.assertNotEqual(review["task"], initial["task"])
        self.assertEqual(spotting.checksum(last), original)
        with self.assertRaisesRegex(ValueError, "listening"):
            self.submit(review, heard=False)
        self.submit(review)
        self.assertEqual(self.task("scene.plan")["model"], "gpt-6.3-astra")

    def test_initial_gate_and_retry_escalation(self):
        with self.assertRaisesRegex(ValueError, "blocked"):
            assets.narrate(self.root)
        self.post.assert_not_called()
        self.finish("research.plan")
        task = self.task("research.collect")
        workflow.fail(self.root, task["task"], "Transport timed out")
        retry = self.task("research.collect")
        self.assertTrue(retry["retry"])
        self.assertNotEqual(retry["spawn"]["task_name"], task["spawn"]["task_name"])
        self.assertIn("failures.json", retry["spawn"]["message"])
        workflow.fail(self.root, task["task"], "Archive remains offline")
        self.assertEqual(self.task("research.collect.recovery")["model"], "gpt-6.3-astra")
        self.finish(
            "research.collect.recovery",
            fix="Use the original's institutional mirror",
            retest="Compare index numbers",
        )
        self.assertNotEqual(self.task("research.collect")["task"], task["task"])
        with self.assertRaisesRegex(ValueError, "stale"):
            workflow.complete(self.root, task["task"])

    def test_dependencies_stale_and_incomplete(self):
        paths = self.setup_plan()
        path = paths["shot/V01"][:-5]
        form = self.get(path)
        form["cinematography"]["camera"]["lens"]["fov"] = "TBD"
        self.put(path, form)
        with self.assertRaisesRegex(ValueError, "fov"):
            plan.locked(self.root, "techniques")
        form["cinematography"]["camera"]["lens"]["fov"] = "Hold 45 degrees"
        self.put(path, form)
        with self.assertRaisesRegex(ValueError, "stale"):
            plan.locked(self.root, "techniques")
        self.assertEqual(self.task("scene.plan")["role"], "scene_director")
        self.finish("scene.plan")
        self.assertEqual(self.task("finishing_editor")["role"], "finishing_editor")

    def motion_receipt(self, sid):
        scene = next(row for row in self.get("techniques") if row["id"] == sid)
        self.put(
            f"shots/{sid}.render",
            {
                "renderer": "standard",
                "signature": motion2d.standard_signature(self.root, scene),
                "clip": spotting.checksum(self.root / f"shots/{sid}.mp4"),
            },
        )

    def native_frame(self, sid, **overrides):
        self.put(
            f"shots/{sid}.frame",
            {
                "background": "paper",
                "layers": [{"id": "bar", "rule": [140, 12], "xy": [360, 400], "color": "ink"}],
                **overrides,
            },
        )
        self.put(f"shots/{sid}.motion", {"tracks": {"bar": [{"frame": 0}, {"frame": 4, "dx": 96}]}})
        self.finish(sid + ".frame")

    def test_native_render_tracks_media_and_reopens_only_stale_work(self):
        from PIL import Image

        self.setup_plan()
        self.finish("style")
        plate = self.root / "background.png"
        Image.new("RGB", (320, 180), "white").save(plate)
        self.native_frame("V02", plate="background.png")
        worker = self.task("V02.render")
        self.put("shots/V02.motion", {"tracks": {}})
        with self.assertRaisesRegex(ValueError, "differs from Astra"):
            motion2d.render(self.root, "V02")
        render_specs.apply(self.root, worker["task"])
        clip = self.root / "shots/V02.mp4"
        clip.write_bytes(b"prior render")
        with mock.patch("studio.workflow.playable"), self.assertRaisesRegex(ValueError, "stale 2D"):
            self.submit(worker)
        motion2d.render(self.root, "V02")
        self.assertEqual(self.get("shots/V02.render")["frames"], 240)
        self.submit(worker)
        self.finish("V02.review")
        self.assertFalse(routing.dispatch(self.root, ["V02"]))
        Image.new("RGB", (320, 180), "red").save(plate)
        self.assertEqual(self.task("V02.frame.plan")["model"], "gpt-6.3-astra")
        self.finish("V02.frame")
        pending = self.task("V02.render")
        self.assertNotEqual(worker["task"], pending["task"])
        self.assertEqual(self.get(pending["folder"] + "/answer")["plan_receipt"], "")
        with self.assertRaisesRegex(ValueError, "stale 2D"):
            self.submit(pending)
        motion2d.render(self.root, "V02")
        self.submit(pending)
        self.assertEqual(self.task("V02.review")["model"], "gpt-6.3-astra")

    def test_registered_background_and_icon_have_distinct_bindings(self):
        from PIL import Image

        from studio import art_direction, layers

        self.setup_plan()
        scenes = self.get("techniques")
        scene = scenes[1]
        scene["visual_parts"] = [
            dict(
                self.subject(),
                id="backdrop",
                kind="background",
                canvas="plate",
                size="1536x1024",
                prompt="Soft-focus blue water filling the entire frame",
            ),
            self.subject(),
        ]
        self.replan(scenes)
        buf = io.BytesIO()
        Image.new("RGB", (1536, 1024), "blue").save(buf, format="PNG")
        for job in assets.jobs(self.root, "V02"):
            raw = buf.getvalue() if job["canvas"] == "plate" else self.fixture_png("red")
            assets.store_art(self.root, job, raw, "test-only")
        index = assets.layer_index(self.root, "V02")
        plate = index["backdrop"]["file"]
        with self.assertRaisesRegex(ValueError, "plate_crop"):
            layers.background_plate(self.root, {"plate": plate})
        with self.assertRaisesRegex(ValueError, "in-bounds"):
            layers.background_plate(self.root, {"plate": plate, "plate_crop": [0, -1, 1536, 863]})
        frame = {"plate": plate, "plate_crop": [0, 80, 1536, 944], "layers": [{"art": "bag"}]}
        self.assertEqual(layers.background_plate(self.root, frame).size, (1920, 1080))
        self.put("shots/V02.frame", frame)
        self.put("shots/V02.motion", {"tracks": {}})
        art_direction.check_bindings(self.root, scene)
        route = {"plate": plate, "points": [[400, 300], [500, 300]]}
        self.put("shots/V02.motion", route)
        self.assertEqual(motion2d.route_icon(self.root, scene, route), index["bag"]["file"])
        art_direction.check_bindings(self.root, scene)
        self.put("shots/V02.motion", dict(route, plate="different.png"))
        with self.assertRaisesRegex(ValueError, "backdrop"):
            art_direction.check_bindings(self.root, scene)

    def test_native_map_tracks_external_font_and_recipe(self):
        from PIL import Image, ImageFont

        from studio.cinema.engine import verify_motion

        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 24)
        except OSError:
            self.skipTest("No system DejaVu Sans")
        shutil.copy(font.path, self.root / "label.ttf")
        Image.new("RGB", (1920, 1080), "blue").save(self.root / "map.png")
        scene = dict(self.get("techniques")[1], start=0, end=0.25, renderer="standard", icons=[])
        self.put("techniques", [scene])
        recipe = {
            "plate": "map.png",
            "font": "label.ttf",
            "reveal": [0, 0.16],
            "points": [[300, 450], [650, 400]],
            "labels": [{"text": "Port", "xy": [500, 500], "at": 0}],
        }
        self.put("shots/V02.motion", recipe)
        shot = {"file": "shots/V02.mp4", "offset": 0}
        with mock.patch("studio.motion2d.locked"), mock.patch("studio.workflow.render_ready"):
            motion2d.render(self.root, "V02")
            workflow.playable(self.root / shot["file"], audio=False, frames=6)
            verify_motion(self.root, scene, shot)
            with self.assertRaisesRegex(ValueError, "stale 2D"):
                verify_motion(self.root, scene, dict(shot, offset=2))
            self.put("shots/V02.motion", dict(recipe, accent="#ef8300"))
            with self.assertRaisesRegex(ValueError, "stale 2D"):
                verify_motion(self.root, scene, shot)
            self.put("shots/V02.motion", recipe)
            (self.root / "label.ttf").write_bytes(b"other font")
            with self.assertRaisesRegex(ValueError, "stale 2D"):
                verify_motion(self.root, scene, shot)

    def render_receipt(self):
        from studio import three

        signature, _ = three.inputs(self.root, self.get("techniques")[0])
        self.put(
            "shots/V01.render",
            {"signature": signature, "clip": spotting.checksum(self.root / "shots/V01.mp4")},
        )

    def test_camera_repair_keeps_light_and_rejects_same_render(self):
        self.setup_plan()
        self.assertEqual(
            set(routing.dispatch(self.root)), {"style_2d_planner", "t01_3d_reconstructions_planner"}
        )
        glb = self.root / "desk.glb"
        glb.write_bytes(b"desk")
        self.put("shots/V01.scene", {"units": "meters", "file": "desk.glb"})
        self.finish("V01.set")
        self.finish("V01.set.inspect")
        self.assertEqual(
            set(routing.dispatch(self.root, ["V01"])),
            {"lighting_3d_planner", "t02_rack_focus_planner"},
        )
        camera = self.get("shots/V01.camera")
        camera["keys"][0]["fov"] = 40
        self.put("shots/V01.camera", camera)
        self.finish("V01.camera")
        self.finish("V01.light")
        clip = self.root / "shots/V01.mp4"
        clip.write_bytes(b"first render")
        with mock.patch("studio.workflow.playable"):
            self.render_receipt()
            self.finish("V01.render")
            with self.assertRaisesRegex(ValueError, "Wrong reviewer"):
                self.finish("V01.review", reviewer="motion_3d")
            job = self.task("V01.review")
            path = self.root / job["folder"] / "answer.json"
            plan.save(path, plan.read(path.parent, "job")["form"])
            with self.assertRaisesRegex(ValueError, "playback"):
                self.finish("V01.review", watched=False)
            self.finish(
                "V01.review",
                decision="revise",
                target="V01.camera",
                fix="Change field of view at frame 70",
                retest="Ticket holds center",
            )
            self.assertEqual(set(routing.dispatch(self.root, ["V01"])), {"t02_rack_focus_planner"})
            repair = self.task("V01.camera.plan")
            corrections = self.get(repair["folder"] + "/job")["corrections"]
            self.assertIn("frame 70", corrections[-1]["fix"])
            camera["keys"][0]["fov"] = 45
            self.submit(repair, render_specs={"shots/V01.camera.json": camera})
            worker = self.task("V01.camera")
            with self.assertRaisesRegex(ValueError, "differs from Astra"):
                self.submit(worker)
            render_specs.apply(self.root, worker["task"])
            self.submit(worker)
            with self.assertRaisesRegex(ValueError, "stale Three"):
                self.finish("V01.render")
            self.render_receipt()
            self.finish("V01.render")
            with self.assertRaisesRegex(ValueError, "Re-render"):
                self.finish("V01.review")
            clip.write_bytes(b"corrected render")
            self.render_receipt()
            self.finish("V01.render")
            self.finish("V01.review")
            self.assertFalse(routing.dispatch(self.root, ["V01"]))
            glb.write_bytes(b"replaced desk")
            self.assertEqual(self.task("V01.set.plan")["model"], "gpt-6.3-astra")
            glb.write_bytes(b"desk")
            self.assertFalse(routing.dispatch(self.root, ["V01"]))
            clip.write_bytes(b"unreviewed")
            self.assertEqual(set(routing.dispatch(self.root, ["V01"])), {"motion_3d"})
        with self.assertRaisesRegex(ValueError, "blocked"):
            export.picture(self.root)

    def screen(self, kind):
        pointer = self.get("viewing/" + kind)["form"][:-5]
        data = self.get(pointer)
        for s in self.get("techniques"):
            data["scenes"][s["id"]].update(
                watched=True,
                seen="Fixture sighting " + s["id"],
                decision="Fixture direction",
                cues=[q["id"] for q in self.get(kind) if plan.intersects(s, q)],
            )
        self.put(pointer, data)
        self.finish(
            kind + ".plan",
            watched=True,
            heard=True,
            cues=self.get(kind),
            instructions="Compare the two fixtures",
        )

    def test_full_scored_and_effects_review(self):
        from orchestrator import engine

        self.coordinated = True
        self.setup_plan()
        self.finish("style")
        for task in ("set", "camera", "light"):
            self.finish("V01." + task)
        for sid in ("V02", "V03"):
            self.native_frame(sid)
        clip = self.root / "shots/V01.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=blue:size=160x90:rate=24",
                "-t",
                "10",
                "-c:v",
                "libx264",
                str(clip),
            ],
            check=True,
        )
        self.render_receipt()
        for sid in ("V01", "V02", "V03"):
            if sid != "V01":
                shutil.copy(clip, self.root / f"shots/{sid}.mp4")
                self.motion_receipt(sid)
            self.finish(sid + ".render")
            self.finish(sid + ".review")
        shots = self.get("shots")
        for row in shots:
            row["review"] = "testing fixture only"
        self.put("shots", shots)

        def small_render(root, scene, shot, out):
            shutil.copy(root / shot["file"], out)

        self.task("picture")
        with mock.patch("studio.export.conform", side_effect=small_render):
            export.picture(self.root)
        self.finish("picture")
        for kind in ("music", "sfx"):
            self.screen(kind)
            choices = {}
            for cue in self.get(kind):
                if cue["category"] == "rest":
                    continue
                cid = cue["id"]
                choices[cid] = []
                from test_studio import tone

                alt = f"audio/{cid}-alternative.wav"
                sound.wav(self.root / alt, tone(20, 230))
                for path in (cue["file"], alt):
                    sound.audition(self.root, cid, path, 0, sfx=kind == "sfx")
                    movie = next(
                        p
                        for p in (self.root / "out/auditions").glob(cid + "-*.mp4")
                        if plan.read(p.parent, p.stem)["file"] == path
                    )
                    choices[cid].append(
                        {"movie": str(movie.relative_to(self.root)), "source": cue["source"]}
                    )
            collect = self.task(kind + ".collect")
            outdated = self.get(collect["folder"] + "/job")
            outdated["inputs"]["cues"][0]["trim_db"] = -1
            with self.assertRaisesRegex(ValueError, "Stale audition"):
                workflow.candidates(self.root, outdated, {"candidates": choices})
            self.submit(collect, candidates=choices)
            with self.assertRaisesRegex(ValueError, "listening"):
                self.finish(kind + ".select", watched=True, heard=False)
            with self.assertRaisesRegex(ValueError, "Synchronized"):
                self.finish(kind + ".select", watched=True, heard=True, synchronized=False)
            wrong = self.get(kind)
            wrong[0]["trim_db"] = -1
            with self.assertRaisesRegex(ValueError, "auditioned timing"):
                self.finish(kind + ".select", watched=True, heard=True, cues=wrong)
            self.finish(kind + ".select", watched=True, heard=True, cues=self.get(kind))
            if kind == "music":
                self.finish(
                    "music.selection-review",
                    decision="revise",
                    target="music.select",
                    item="M01",
                    fix="Use the alternate for the first line",
                    retest="Listen again at the opening",
                )
                sheet = self.get(kind)
                sheet[1]["file"] = "audio/M02-alternative.wav"
                self.finish("music.select", watched=True, heard=True, cues=sheet)
                with self.assertRaisesRegex(ValueError, "Re-render"):
                    self.finish("music.selection-review")
                self.finish(
                    "music.selection-review",
                    decision="revise",
                    target="music.select",
                    item="M01",
                    fix="Replace the first excerpt as directed",
                    retest="Check the opening tone",
                )
                sheet[0]["file"] = "audio/M01-alternative.wav"
                sheet[1]["file"] = "audio/answer.wav"
                self.finish("music.select", watched=True, heard=True, cues=sheet)
                self.finish("music.selection-review")
            self.task(kind + ".implement")
            plan.seal(self.root, kind)
            if kind == "music":
                export.preview(self.root)
                self.finish("music.implement")
                with self.assertRaisesRegex(ValueError, "blocked"):
                    spotting.viewing(self.root, "sfx")
                revised = self.get(kind)
                revised[0]["trim_db"] = -2
                self.finish(
                    "music.review",
                    decision="revise",
                    target="music.implement",
                    item="V01",
                    fix="Reduce opening 2 dB",
                    retest="Check the first word",
                    cues=revised,
                )
                self.assertEqual(self.task("music.implement")["model"], "gpt-6.1-terra")
                plan.seal(self.root, kind)
                export.preview(self.root)
            else:
                export.effects(self.root)
                with self.assertRaisesRegex(ValueError, "blocked"):
                    export.export(self.root)
                score = spotting.checksum(self.root / "out/Scored.mp4")
                effects = spotting.checksum(self.root / "out/Effects.mp4")
                self.finish("sfx.implement")
                revised = self.get(kind)
                revised[0]["start"] += 0.125
                self.finish(
                    "sfx.review",
                    decision="revise",
                    target="sfx.implement",
                    item="V01",
                    fix="Move the ticket sound later by three frames",
                    retest="Verify the contact at 2.625 s in the full mix",
                    cues=revised,
                )
                self.assertEqual(self.task("sfx.implement.plan")["model"], "gpt-6.3-astra")
                self.assertEqual(self.task("sfx.implement")["model"], "gpt-6.1-terra")
                plan.seal(self.root, kind)
                export.effects(self.root)
                self.assertEqual(score, spotting.checksum(self.root / "out/Scored.mp4"))
                self.assertNotEqual(effects, spotting.checksum(self.root / "out/Effects.mp4"))
            self.finish(kind + ".implement")
            self.assertEqual(self.task(kind + ".review")["model"], "gpt-6.3-astra")
            with self.assertRaisesRegex(ValueError, "listening"):
                self.finish(kind + ".review", heard=False)
            with self.assertRaisesRegex(ValueError, "Synchronized"):
                self.finish(kind + ".review", synchronized=False)
            self.finish(kind + ".review")
        workflow.gate(self.root, "sfx")
        from studio import review

        self.task("export")
        export.captions(self.root, self.get("film"))
        import textwrap

        cues = []
        for section in self.get("film")["sections"]:
            lines = textwrap.wrap(section["text"], 40)
            for i, text in enumerate(lines):
                cues.append(
                    {"start": section["start"] + i, "end": section["start"] + i + 1, "text": text}
                )
        self.put("captions", cues)
        with mock.patch("studio.review.inspect_export", return_value=[]):
            export.export(self.root)
        self.finish("export")
        assignments = workflow.ready(self.root)
        self.assertEqual(
            {row["role"] for row in assignments}, {v[0] for v in review.ROLES.values()}
        )
        self.assertTrue(all(row["model"] == "gpt-6.3-astra" for row in assignments))
        folder, packet = review.current(self.root)
        for key in packet["assignments"]:
            report = plan.read(folder, key)
            report.update(
                played_final=True, playback_method="Synthetic queue test", synchronized=True
            )
            if key == "sfx":
                # An older host ID with a hex suffix is still valid alongside newer reports.
                report["agent"].update(context="agent_0123456789ab", model="gpt-6.3-astra")
            else:
                entry = next(row for row in assignments if row["role"] == report["reviewer"])
                report["agent"] = task_agent(entry)
            if key == "music":
                stale = dict(report["agent"], context="music_reviewer_000000000000")
                gaps, _ = review.evaluate(key, dict(report, agent=stale), packet)
                self.assertTrue(any("assignment and attempt" in gap for gap in gaps))
                gaps, _ = review.evaluate(key, dict(report, synchronized=False), packet)
                self.assertIn("synchronized master playback", gaps)
                gaps, _ = review.evaluate(
                    key, dict(report, agent=dict(report["agent"], model="gpt-6.1-terra")), packet
                )
                self.assertIn("Wrong agent role or model", gaps)
            report["checks"] = fill(report["checks"])
            for item_id, item in report["items"].items():
                item.update(decision="pass", evidence="Synthetic evidence for " + item_id)
                if "heard_tone" in item:
                    item.update(heard_tone="Synthetic tone", fit_to_words="Synthetic comparison")
            agent = report["agent"]
            number = self.reserve_fixture(
                report["reviewer"], agent["context"], agent.get("context_source", "host_id")
            )
            plan.save(folder / (key + ".json"), report)
            engine.submit(self.root, number)
        self.assertEqual(self.task("finishing_editor")["role"], "finishing_editor")
        number = self.reserve_fixture("finishing_editor")
        review.verify(self.root)
        delivered = engine.submit(self.root, number)
        self.assertEqual(delivered["masters"], ["out/Film.mp4", "out/Voice-only.mp4"])
        self.assertEqual(workflow.ready(self.root), [])
        self.assertEqual(
            spotting.checksum(self.root / "out/Film.mp4"),
            spotting.checksum(self.root / "out/Effects.mp4"),
        )
        (self.root / "out/Scored.mp4").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "blocked"):
            workflow.gate(self.root, "sfx")
