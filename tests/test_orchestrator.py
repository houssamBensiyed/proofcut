"""Restart and delegation tests using only disposable fixture evidence."""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from test_queue import fill, fixture_start
from test_studio import Project

from orchestrator import backup, engine, handoff, store
from studio import assets, dependencies, direction, plan, workflow


class Studio(Project):
    def setUp(self):
        super().setUp()
        workflow.enable(self.root)
        self.audio()
        (self.root / "retention.md").write_text("Timing fixture")
        (self.root / "research.md").write_text("Example evidence")

    def reserve(self, expected, actor=None):
        packet = engine.claim(self.root)
        n = packet["number"]
        work = handoff.directory(self.root, n)
        spec = plan.read(work, "job")
        self.assertEqual(spec.get("name", spec["role"]), expected)
        fixture_start(self.root, n, actor or f"context-{n}", "host_id")
        return n, work

    def finish(self, name, **changes):
        n, work = self.reserve(name)
        form = plan.read(work, "answer")
        self.assertFalse({"agent", "plan_receipt"}.intersection(form))
        if name == "research.plan":
            form = fill(form)
        for k in ("evidence", "checks"):
            if k in form:
                form[k] = {key: f"Observed {key} in {name}" for key in form[k]}
        if "items" in form:
            for key, item in form["items"].items():
                item["observation"] = "Fixture finding for " + key
            form.update(decision="approve", heard=True, playback_method="Fixture only")
        plan.save(work / "answer.json", {**form, **changes})
        return engine.submit(self.root, n)

    def direct(self):
        for name in (
            "research.plan",
            "research.collect",
            "research.review",
            "script.write",
            "script.review",
            "voice.record",
            "voice.review",
        ):
            info = self.finish(name)
            self.assertFalse(info["direction_approved"])
            self.assertEqual(len(info["ready"]), 1)
        self.assertEqual(info["stage"], "Scene direction")
        scenes = self.get("techniques")
        scenes[1]["icons"] = []
        for scene in scenes:
            scene["visual_parts"] = [
                {
                    "id": "main",
                    "kind": "geometry" if scene["mode"] == "3d" else "data",
                    "method": "native",
                    "why": "Fixture only",
                    "implementation": "Use metric dimensions",
                    "subject": "Measured object",
                    "purpose": "Show movement",
                }
            ]
        self.put("techniques", scenes)
        for path in dependencies.forms(self.root, create=True).values():
            self.put(path[:-5], fill(self.get(path[:-5])))
        info = self.finish(
            "scene.plan",
            heard=True,
            playback_method="Fixture only",
            selection="Techniques for this fixture",
        )
        self.assertFalse(info["direction_approved"])
        n, _ = self.reserve("finishing_editor")
        folder = direction.prepare(self.root)
        info = engine.submit(self.root, n)
        self.assertEqual(info["stage"], "Scene direction")
        self.assertFalse(info["direction_approved"])
        return folder

    def test_one_film_direction_before_any_scene_or_pyramid_work(self):
        folder = self.direct()
        n, _ = self.reserve("scene_director_reviewer", "fixture-scene-review")
        with self.assertRaisesRegex(ValueError, "still pending"):
            engine.submit(self.root, n)
        plan.save(folder / "review.json", self.reviewed(folder))
        info = engine.submit(self.root, n)
        self.assertFalse(info["direction_approved"])
        with store.session(self.root) as db:
            self.assertFalse(store.rows(db, "SELECT * FROM jobs WHERE shot IS NOT NULL"))
        n, _ = self.reserve("finishing_editor")
        plan.seal(self.root, "techniques")
        with self.assertRaisesRegex(ValueError, "Check assignment"):
            engine.claim(self.root)
        info = engine.submit(self.root, n)
        self.assertTrue(info["direction_approved"])
        self.assertTrue(all(r["phase"] == "Plan" for r in info["ready"]))
        self.assertIn("Rack focus", (self.root / "Studio.html").read_text())
        with store.session(self.root) as db:
            for ready in info["ready"]:
                self.assertEqual(
                    store.one(db, "SELECT parent FROM needs WHERE job=?", ready["id"])["parent"], n
                )
        self.assertEqual(len(info["ready"]), 2)
        # Editing a plan reopens direction, including after process restart.
        plan_path = next((self.root / "plans/shots/V01").glob("*.json"))
        plan_path.write_text(plan_path.read_text() + " ")
        info = engine.resume(self.root)
        self.assertFalse(info["direction_approved"])
        self.assertEqual(info["stage"], "Scene direction")
        self.assertEqual(info["total_ready"], 1)

    def test_director_revision_holds_all_scenes(self):
        folder = self.direct()
        n, _ = self.reserve("scene_director_reviewer", "fixture-scene-review")
        form = self.reviewed(folder)
        form["scenes"]["V01"].update(
            decision="revise", fix="Use the verified ticket", retest="Check the date"
        )
        plan.save(folder / "review.json", form)
        engine.submit(self.root, n)
        n, _ = self.reserve("finishing_editor")
        with self.assertRaisesRegex(ValueError, "blocked"):
            plan.seal(self.root, "techniques")
        info = engine.submit(self.root, n)
        self.assertFalse(info["direction_approved"])
        self.assertEqual(info["stage"], "Scene direction")
        self.assertEqual(info["ready"][0]["revision"], 2)

    def test_atomic_claim_and_host_name(self):
        def compete(_):
            try:
                return engine.claim(self.root)
            except ValueError:
                return None

        with ThreadPoolExecutor(2) as pool:
            winners = [a for a in pool.map(compete, range(2)) if a]
        self.assertEqual(len(winners), 1)
        self.assertNotRegex(json.dumps(winners), r"[a-f0-9]{12}")
        self.assertFalse(engine.resume(self.root)["ready"])
        with self.assertRaises(ValueError):
            fixture_start(self.root, 1, "/root/unrelated", "task_name")
        fixture_start(self.root, 1, "/root/" + winners[0]["spawn"]["task_name"], "task_name")
        with self.assertRaises(ValueError):
            engine.submit(self.root, 1)
        folder = handoff.directory(self.root, 1)
        plan.save(folder / "answer.json", fill(plan.read(folder, "answer")))
        self.assertEqual(engine.submit(self.root, 1)["ready"][0]["phase"], "Build")
        with self.assertRaises(ValueError):
            engine.submit(self.root, 1)
        with self.assertRaises(ValueError):
            engine.resume(self.root, deliver=True)

    def test_worker_cannot_approve_own_result_and_outputs_are_preserved(self):
        self.finish("research.plan")
        self.finish("research.collect")
        engine.claim(self.root)
        with self.assertRaisesRegex(ValueError, "fresh agent"):
            fixture_start(self.root, 3, "context-2", "host_id")
        engine.release(self.root, 3, "No reviewer actually started")
        self.finish(
            "research.review",
            decision="revise",
            target="research.collect",
            fix="Correct the date",
            retest="Compare page four",
        )
        (self.root / "research.md").write_text("Replacement")
        self.finish("research.collect")
        self.assertEqual(
            (handoff.directory(self.root, 2) / "outputs/research.md").read_text(),
            "Example evidence",
        )
        self.assertIn("Correct the date", (self.root / "STATUS.md").read_text())
        self.assertEqual(engine.resume(self.root)["ready"][0]["phase"], "Review")

    def test_restore_and_checkpoint_recovery(self):
        self.finish("research.plan")
        (self.root / ".env").write_text("private fixture")
        dest = self.root.parent / "restored"
        arc = self.root.parent / "project.zip"
        backup.backup(self.root, arc)
        backup.restore(arc, dest)
        self.assertFalse((dest / ".env").exists())
        self.assertEqual(engine.resume(dest)["ready"][0]["phase"], "Build")
        store.location(self.root).write_bytes(b"invalid")
        with self.assertRaises(sqlite3.DatabaseError):
            engine.resume(self.root)
        backup.recover(self.root)
        self.assertEqual(engine.resume(self.root)["ready"][0]["phase"], "Build")

    def test_crash_after_validation_does_not_repeat_worker(self):
        self.finish("research.plan")
        with (
            patch(
                "orchestrator.engine.recover_submission",
                side_effect=RuntimeError("process stopped"),
            ),
            self.assertRaises(RuntimeError),
        ):
            self.finish("research.collect")
        result = engine.resume(self.root)
        self.assertEqual(result["ready"][0]["phase"], "Review")
        self.assertEqual(result["usage"]["launches"], 2)

    @patch("orchestrator.runtime.status", return_value="running")
    def test_unknown_provider_outcome_never_retries_automatically(self, _status):
        for name in (
            "research.plan",
            "research.collect",
            "research.review",
            "script.write",
            "script.review",
        ):
            self.finish(name)
        self.reserve("voice.record")
        section = self.get("film")["sections"][0]
        assets.voice_file(self.root, section).unlink()
        with (
            patch("studio.assets.gemini_keys", return_value=["fixture"]),
            patch("studio.assets.request_take", side_effect=TimeoutError) as provider,
        ):
            with self.assertRaises(TimeoutError):
                assets.narrate(self.root)
            info = engine.resume(self.root)
            with self.assertRaisesRegex(ValueError, "unresolved"):
                assets.narrate(self.root)
            self.assertEqual(provider.call_count, 1)
            with self.assertRaisesRegex(ValueError, "outstanding"):
                engine.release(self.root, 6, "Stop")
            self.assertEqual(len(info["pending_requests"]), 1)
            store.resolve(self.root, 1, "declined", "Checked with the fixture provider")
            with store.session(self.root) as db:
                db.execute("UPDATE settings SET value=1 WHERE name='paid'")
            with self.assertRaisesRegex(ValueError, "limit"):
                assets.narrate(self.root)
            self.assertEqual(provider.call_count, 1)

    def test_caps_and_retries(self):
        with store.session(self.root) as db:
            db.execute("UPDATE settings SET value=0 WHERE name='launches'")
        with self.assertRaisesRegex(ValueError, "limit"):
            engine.claim(self.root)
        with store.session(self.root) as db:
            db.execute("UPDATE settings SET value=-1 WHERE name='launches'")
        self.finish("research.plan")
        for reason in ("First interrupted drive", "Drive still missing"):
            n, _ = self.reserve("research.collect")
            info = engine.return_work(self.root, n, reason)
        self.assertEqual(info["ready"][0]["phase"], "Plan")
        self.assertIn("recovery", info["ready"][0]["title"])
