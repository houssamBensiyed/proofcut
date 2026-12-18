"""Disposable signals and scripted decisions test the protocol, never certify real work."""

import shutil
import subprocess
from unittest import mock

from test_studio import Project

from studio import (
    assets,
    delegation,
    dependencies,
    direction,
    export,
    plan,
    recipes,
    routing,
    sound,
    spotting,
    workflow,
)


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
                if job["kind"] == "implementation_plan" or key.endswith(".selection-review"):
                    self.submit(task)
                    break
            else:
                self.fail(f"Expected {name}, got {list(tasks)}")
            tasks = {t.get("name", t["role"]): t for t in workflow.ready(self.root)}
        self.fail("Specialist fixture did not converge")

    def finish(self, name, **fields):
        self.submit(self.task(name), **fields)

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
                for key in ["decisions", "tests"]:
                    answer[key] = {k: f"Fixture {key} {k}" for k in answer[key]}
            if "evidence" in answer:
                answer["plan_receipt"] = job["upstream"][job["inputs"]["planner"]]
                answer["evidence"] = fill(answer["evidence"])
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
        self.put(
            "identity",
            {
                "revision": "i1",
                "principles": "Use equal scales",
                "permissions": "Local tests only",
                "tokens": {"event": "green"},
                "assets": {},
            },
        )
        scenes = []
        for i, row in enumerate(self.get("techniques")):
            scene = {key: row[key] for key in ("id", "start", "end", "section")}
            scene.update(
                revision="r1",
                mode="2d",
                technique="A07",
                transition="cut",
                renderers=["custom", "cinema"],
                needs=[],
                guides={},
                tokens=["event"] if i != 1 else [],
                assets=[],
                question="Which end is marked?",
                why="Show the route endpoint",
                movement="Track the verified line",
                evidence="Synthetic data",
                entry="West edge",
                exit="East edge",
                acceptance="Fixed landmark " + row["id"],
                constraints="No map rotation",
                cues=[],
            )
            scenes.append(scene)
        self.put("techniques", scenes)
        if submit:
            self.finish("scene.plan")
        return scenes

    def register(self, task, color="blue"):
        from studio import takes

        folder = self.root / task["folder"]
        data = plan.read(folder, "job")["inputs"]
        path = folder / "scene.mp4"
        src = folder / "color.txt"
        src.write_text(color)
        command = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color={color}:size=1920x1080:rate=24",
            "-frames:v",
            str(data["frames"]),
            "-threads",
            "2",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            str(path),
        ]
        subprocess.run(command, check=True)
        receipt = takes.prepare(
            self.root,
            task["task"],
            "custom",
            str(src.relative_to(self.root)),
            [],
            " ".join(command),
        )
        return {
            "take": receipt["take"],
            "clip": receipt["clip"],
            "watched": True,
            "heard": True,
            "synchronized": True,
            "playback_method": "Fixture check only",
            "decision": "ready",
            "entry": "West edge",
            "exit": "East edge",
            "source": "Fixture",
            "license": "Local testing",
            "observations": [
                {"frame": f, "observation": f"Fixture {f}"} for f in receipt["proof_frames"]
            ],
        }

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

    def test_scene_plan_cannot_be_skipped_even_with_valid_files(self):
        self.setup_plan(submit=False)
        job = self.task("scene.plan")
        self.assertEqual(job["role"], "astra_orchestrator")
        with self.assertRaisesRegex(ValueError, "Wrong agent"):
            self.submit(
                job, agent={"role": job["role"], "model": "gpt-6.1-terra", "context": "other"}
            )
        with self.assertRaisesRegex(ValueError, "listening"):
            self.submit(job, heard=False)
        self.submit(job)
        plan.locked(self.root, "techniques")
        self.assertEqual({r["role"] for r in workflow.ready(self.root)}, {"astra_scene"})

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
        self.finish("research.plan")
        worker = self.task("research.collect")
        (self.root / "research.md").write_text("Fixture source")
        self.submit(worker)
        inspector = self.task("research.review")
        job = self.get(inspector["folder"] + "/job")
        with self.assertRaisesRegex(ValueError, "actual checks"):
            self.submit(inspector, checks=job["inputs"]["compare_against"]["tests"])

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

    def short_plan(self, *, submit=True):
        # A short first shot keeps real H.264 decode and proof generation cheap.
        scenes = self.setup_plan(submit=False)
        scenes[0]["end"] = scenes[1]["start"] = 0.5
        scenes[0]["cues"] = [{"at": 0.25, "action": "Arrive at the mark"}]
        self.put("techniques", scenes)
        if submit:
            self.finish("scene.plan")
        return scenes

    def test_scene_clarification_returns_to_direction_and_only_changes_its_owner(self):
        self.short_plan()
        task = self.task("V01.scene")["task"]
        other = self.task("V02.scene")["task"]
        workflow.clarify(
            self.root, task, "The caption contradicts the source. Which date is verified?"
        )
        new_plan = self.task("scene.plan")
        self.assertEqual(new_plan["role"], "astra_orchestrator")
        with self.assertRaises(ValueError):
            self.submit(new_plan)
        resolution = "The original supports only a year. Omit the day and month."
        self.submit(new_plan, resolutions={task: resolution})
        new_owner = self.task("V01.scene")
        self.assertNotEqual(new_owner["task"], task)
        self.assertEqual(self.task("V02.scene")["task"], other)
        packet = self.get(new_owner["folder"] + "/job")
        self.assertEqual(packet["inputs"]["clarifications"][0]["resolution"], resolution)

    def test_dependency_errors_stop_direction_before_render(self):
        rows = self.setup_plan(submit=False)
        for deps, error in [(["missing"], "dependency"), (["V02"], "cycle")]:
            rows[0]["needs"] = deps
            rows[1]["needs"] = ["V01"]
            self.put("techniques", rows)
            with self.assertRaisesRegex(ValueError, error):
                self.finish("scene.plan")

    def test_ready_graph_independent_and_scoped(self):

        rows = self.short_plan(submit=False)
        rows[2]["needs"] = ["V01"]
        self.put("techniques", rows)
        self.finish("scene.plan")
        batch = routing.dispatch(self.root)
        self.assertEqual(list(batch), ["astra_scene"])
        self.assertEqual(len(batch["astra_scene"]["spawns"]), 2)
        first = self.task("V01.scene")
        second = self.task("V02.scene")
        self.assertEqual(self.get(second["folder"] + "/job")["inputs"]["tokens"], {})
        data = self.get(first["folder"] + "/job")["inputs"]
        self.assertEqual(data["tokens"], {"event": "green"})
        self.assertEqual(data["next_entry"], rows[1]["entry"])
        self.assertEqual(data["frames"], 12)
        self.assertEqual(len(data["narration"]), 1)
        self.assertEqual(data["guides"], {})
        answer = self.register(first)
        self.submit(first, **answer)
        dependent = self.task("V03.scene")
        self.assertEqual(
            self.get(dependent["folder"] + "/job")["inputs"]["references"],
            {"V01.scene": answer["clip"]},
        )
        (self.root / first["folder"] / "color.txt").write_text("changed input")
        self.assertEqual({x["name"] for x in workflow.ready(self.root)}, {"V01.scene", "V02.scene"})
        self.assertNotEqual(first["task"], self.task("V01.scene")["task"])
        self.assertEqual(second["task"], self.task("V02.scene")["task"])

    def test_timing_and_capability_errors_are_early(self):
        rows = self.setup_plan(submit=False)
        for field, value, message in [
            ("transition", "wipe", "hard cuts"),
            ("voice_offset", -0.1, "voice offset"),
            ("voice_offset", 0.1, "runs long"),
            ("renderers", ["unknown"], "renderer"),
            ("guides", {"K42": {}}, "Unknown visual"),
            ("why", "pending", "specific"),
            ("cues", [{"at": 10, "action": "Outside"}], "Cue outside"),
        ]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                self.put("techniques", [{**rows[0], field: value}, *rows[1:]])
                self.finish("scene.plan")

    def test_selective_asset_and_palette_invalidation(self):
        scenes = self.short_plan(submit=False)
        scenes[0]["assets"] = ["door"]
        self.put("techniques", scenes)
        asset = self.root / "reference.txt"
        asset.write_text("v1")
        identity = self.get("identity")
        identity["assets"] = {
            "door": {
                "file": asset.name,
                "source": "test set",
                "license": "test",
                "approved": True,
                "revision": "a",
            }
        }
        self.put("identity", identity)
        self.finish("scene.plan")
        old = {x["name"]: x["task"] for x in workflow.ready(self.root)}
        first = self.task("V01.scene")
        self.submit(first, **self.register(first))
        asset.write_text("v2")
        identity["assets"]["door"]["approved"] = False
        self.put("identity", identity)
        with self.assertRaisesRegex(ValueError, "Unapproved shared"):
            self.finish("scene.plan")
        identity["assets"]["door"]["approved"] = True
        self.put("identity", identity)
        self.finish("scene.plan")
        self.assertNotEqual(old["V01.scene"], self.task("V01.scene")["task"])
        self.assertEqual(old["V03.scene"], self.task("V03.scene")["task"])
        identity["tokens"]["event"] = "blue"
        self.put("identity", identity)
        self.finish("scene.plan")
        self.assertNotEqual(old["V03.scene"], self.task("V03.scene")["task"])
        self.assertEqual(old["V02.scene"], self.task("V02.scene")["task"])
        with self.assertRaisesRegex(ValueError, "stale"):
            workflow.complete(self.root, old["V01.scene"])

    def test_same_owner_rejects_repackaged_pixels_and_keeps_old_take(self):
        self.short_plan()
        first = self.task("V01.scene")
        old = self.register(first)
        self.submit(
            first,
            **{
                **old,
                "decision": "revise",
                "fix": "Lift the key light",
                "retest": "Read the gate number",
            },
        )
        retry = self.task("V01.scene")
        self.assertEqual(first["role"], retry["role"])
        self.assertNotEqual(first["task"], retry["task"])
        with self.assertRaisesRegex(ValueError, "Rerender"):
            self.submit(retry, **self.register(retry))
        self.submit(retry, **self.register(retry, "green"))
        self.assertTrue((self.root / old["clip"]).is_file())
        self.assertNotIn("V01.scene", [x["name"] for x in workflow.ready(self.root)])

    def test_scene_proof_alone_cannot_approve(self):
        self.short_plan()
        first = self.task("V01.scene")
        fields = self.register(first)
        for key, value in [
            ("heard", False),
            ("synchronized", False),
            ("watched", False),
            ("take", "bad"),
            ("observations", fields["observations"][:1]),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.submit(first, **{**fields, key: value})
        (self.root / fields["clip"]).with_name("review.mp4").write_bytes(b"stale")
        with self.assertRaisesRegex(ValueError, "Changed inspection media"):
            self.submit(first, **fields)

    def test_scene_failures_stay_with_owner(self):
        self.setup_plan()
        task = self.task("V02.scene")
        names = {task["spawn"]["task_name"]}
        for _ in range(2):
            workflow.fail(self.root, task["task"], "Media offline")
            names.add(self.task("V02.scene")["spawn"]["task_name"])
        self.assertEqual(len(names), 3)
        self.assertEqual(self.task("V02.scene")["role"], "astra_scene")
        workflow.change(self.root, "V02.scene", {"fix": "Repeat the inspection with audio"})
        self.assertNotEqual(task["task"], self.task("V02.scene")["task"])

    def test_native_cinema_owns_the_registered_pixels(self):
        from test_cinema import diagram

        from studio import takes
        from studio.cinema import engine

        self.short_plan()
        task = self.task("V01.scene")
        spec = diagram()
        for track in spec["tracks"].values():
            track[-1]["frame"] = 11
        self.put("shots/V01.motion", spec)
        engine.production(self.root, "V01")
        receipt = takes.prepare(
            self.root,
            task["task"],
            "cinema",
            "shots/V01.motion.json",
            [],
            "python -m studio render PROJECT V01",
        )
        job = self.get(task["folder"] + "/job")
        takes.verify(self.root, job, receipt)
        spec["layers"][0]["length"] = 500
        self.put("shots/V01.motion", spec)
        with self.assertRaisesRegex(ValueError, "Changed scene source"):
            takes.verify(self.root, job, receipt)

    def test_recorded_speech_over_narration_needs_explicit_direction(self):
        import numpy as np
        from test_studio import tone

        rows = self.setup_plan(submit=False)
        story = plan.film(self.root)
        before = sound.capture(self.root, story)
        sound.wav(self.root / "audio/field.wav", tone(2, 450))
        rows[0]["speech"] = [
            {
                "start": 1,
                "end": 2,
                "file": "audio/field.wav",
                "source": "Field fixture",
                "offset": 0.25,
                "trim_db": -2,
            }
        ]
        self.put("techniques", rows)
        with self.assertRaisesRegex(ValueError, "reserve a narration pause"):
            self.finish("scene.plan")
        rows[0]["speech"][0]["overlap_reason"] = "Brief audible witness response beneath narration"
        self.put("techniques", rows)
        self.finish("scene.plan")
        after = sound.capture(self.root, story)
        a, b = sound.frames(1, 2)
        self.assertGreater(np.max(np.abs(after[a:b] - before[a:b])), 0.05)
        np.testing.assert_array_equal(after[:a], before[:a])
        np.testing.assert_array_equal(after[b:], before[b:])
        np.testing.assert_array_equal(after[a:b], sound.capture(self.root, story, a, b))

    def test_source_still_can_hold_without_a_style(self):
        from PIL import Image

        from studio import takes

        rows = self.short_plan(submit=False)
        rows[0].update(
            mode="still", technique="S02", renderers=["source"], tokens=[], assets=["original"]
        )
        self.put("techniques", rows)
        Image.new("RGB", (640, 480), "#117743").save(self.root / "record.png")
        identity = self.get("identity")
        identity["assets"]["original"] = {
            "file": "record.png",
            "source": "Test document",
            "license": "Test license",
            "approved": True,
            "revision": "v1",
        }
        self.put("identity", identity)
        self.finish("scene.plan")
        task = self.task("V01.scene")
        proof = takes.prepare(self.root, task["task"], "source", "record.png", [], None)
        with Image.open((self.root / proof["clip"]).with_name("proof-0.png")) as frame:
            self.assertEqual(frame.size, (1920, 1080))
            self.assertLess(max(frame.getpixel((30, 30))), 10)
            self.assertGreater(frame.getpixel((960, 540))[1], 105)

    def test_directed_artwork_and_reuse_still_require_provenance(self):
        rows = self.setup_plan(submit=False)
        part = {
            "id": "bag",
            "kind": "subject",
            "subject": "Leather bag",
            "method": "generate",
            "purpose": "Identify owner",
            "why": "Match the latch",
            "canvas": "cutout",
            "prompt": "Synthetic test artwork",
        }
        rows[0]["visual_parts"] = [part]
        self.put("techniques", rows)
        self.finish("scene.plan")
        (job,) = assets.jobs(self.root, "V01")
        self.assertEqual(job["prompt"], part["prompt"])
        part.update(method="edit", reference="missing.png")
        self.put("techniques", rows)
        with self.assertRaisesRegex(ValueError, "existing PNG"):
            self.finish("scene.plan")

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
        self.setup_plan()
        for sid in ("V01", "V02", "V03"):
            task = self.task(sid + ".scene")
            self.submit(task, **self.register(task))

        def small_render(root, scene, shot, out):
            shutil.copy(root / shot["file"], out)

        self.task("picture")
        with mock.patch("studio.export.conform", side_effect=small_render):
            export.picture(self.root)
        self.finish("picture")
        original = self.get("shots")
        self.finish(
            "picture.review",
            decision="revise",
            target="V01.scene",
            item="V01",
            fix="Change the blue patch to green",
            retest="Check the opening frame",
        )
        self.assertEqual([x["name"] for x in workflow.ready(self.root)], ["V01.scene"])
        repair = self.task("V01.scene")
        self.submit(repair, **self.register(repair, "green"))
        self.task("picture")
        with mock.patch("studio.export.conform", side_effect=small_render):
            export.picture(self.root)
        self.finish("picture")
        revised = self.get("shots")
        self.assertEqual(revised[1:], original[1:])
        self.assertNotEqual(revised[0]["review"], original[0]["review"])
        self.finish("picture.review")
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
            {row["role"] for row in assignments},
            {"astra_orchestrator", "music_reviewer", "sfx_reviewer"},
        )
        self.assertTrue(all(row["model"] == "gpt-6.3-astra" for row in assignments))
        folder, packet = review.current(self.root)
        for key in packet["assignments"]:
            report = plan.read(folder, key)
            report.update(
                played_final=True, playback_method="Synthetic queue test", synchronized=True
            )
            if key == "visual":
                gaps, _ = review.evaluate(key, report, packet)
                self.assertIn("synchronized voice-only master playback", gaps)
                report.update(played_voice_only=True, checked_captions=True)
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
            if key == "visual":
                import copy

                for captions, worker in [(False, "astra_scene"), (True, "finishing_editor")]:
                    changed = copy.deepcopy(report)
                    next(iter(changed["items"].values())).update(
                        decision="revise",
                        caption_only=captions,
                        fix="Check spelling against the original record",
                        retest="Read the corrected line in the opening shot",
                    )
                    gaps, issues = review.evaluate(key, changed, packet)
                    self.assertFalse(gaps)
                    self.assertEqual([issue["worker"] for issue in issues], [worker])
            plan.save(folder / (key + ".json"), report)
        self.assertEqual(self.task("finishing_editor")["role"], "finishing_editor")
        review.verify(self.root)
        self.assertEqual(workflow.ready(self.root), [])
        self.assertEqual(
            spotting.checksum(self.root / "out/Film.mp4"),
            spotting.checksum(self.root / "out/Effects.mp4"),
        )
        (self.root / "out/Scored.mp4").write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "blocked"):
            workflow.gate(self.root, "sfx")
