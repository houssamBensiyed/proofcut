"""Disposable signals and scripted decisions test the protocol, never certify real work."""

import shutil
import subprocess
from unittest import mock

from test_studio import Project

from studio import assets, dependencies, direction, export, plan, routing, sound, spotting, workflow


def fill(value):
    return {
        k: fill(v) if isinstance(v, dict) else "Fixture direction for " + k
        for k, v in value.items()
    }


class Queue(Project):
    def setUp(self):
        super().setUp()
        workflow.enable(self.root)

    def task(self, name):
        tasks = {t.get("name", t["role"]): t for t in workflow.ready(self.root)}
        self.assertIn(name, tasks)
        return tasks[name]

    def finish(self, name, **fields):
        task = self.task(name)
        folder = self.root / task["folder"]
        if (folder / "answer.json").exists():
            answer = plan.read(folder, "answer")
            if "items" in answer:
                answer.update(watched=True, heard=True, decision="approve")
                for k, v in answer["items"].items():
                    v["observation"] = "Test observation " + k
            if name == "research.plan":
                answer = fill(answer)
            plan.save(folder / "answer.json", {**answer, **fields})
        workflow.complete(self.root, task["task"])

    def setup_plan(self):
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
        self.put("techniques", scenes)
        paths = dependencies.forms(self.root, create=True)
        for path in paths.values():
            self.put(path[:-5], fill(self.get(path[:-5])))
        self.approve_plan()
        return paths

    def test_entire_catalog_and_mode_boundaries(self):
        self.assertEqual(len(direction.INDEX), 276)
        self.assertEqual(set(direction.INDEX.values()), dependencies.GROUPS.keys())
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

    def test_initial_gate_and_retry_escalation(self):
        with self.assertRaisesRegex(ValueError, "blocked"):
            assets.narrate(self.root)
        self.post.assert_not_called()
        self.finish("research.plan")
        task = self.task("research.collect")
        workflow.fail(self.root, task["task"], "Transport timed out")
        self.assertTrue(self.task("research.collect")["retry"])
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
        self.assertEqual(self.task("finishing_editor")["role"], "finishing_editor")

    def render_receipt(self):
        from studio import three

        signature, _ = three.inputs(self.root, self.get("techniques")[0])
        self.put(
            "shots/V01.render",
            {"signature": signature, "clip": spotting.checksum(self.root / "shots/V01.mp4")},
        )

    def test_camera_repair_keeps_light_and_rejects_same_render(self):
        self.setup_plan()
        self.assertEqual(set(routing.dispatch(self.root)), {"style_2d", "motion_3d"})
        self.put("shots/V01.scene", {"units": "meters"})
        self.finish("V01.set")
        self.assertEqual(set(routing.dispatch(self.root, ["V01"])), {"lighting_3d", "camera_3d"})
        self.put("shots/V01.camera", {"lens": 40})
        self.put("shots/V01.lights", {"key": 5})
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
            self.assertEqual(set(routing.dispatch(self.root, ["V01"])), {"camera_3d"})
            self.put("shots/V01.camera", {"lens": 45})
            self.finish("V01.camera")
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
        self.setup_plan()
        self.put("style", {"ink": "black"})
        self.finish("style")
        for suffix, task in [("scene", "set"), ("camera", "camera"), ("lights", "light")]:
            self.put("shots/V01." + suffix, {"fixture": True})
            self.finish("V01." + task)
        for sid in ("V02", "V03"):
            self.put("shots/" + sid + ".frame", {"fixture": True})
            self.put("shots/" + sid + ".motion", {"fixture": True})
            self.finish(sid + ".frame")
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
            self.finish(sid + ".render")
            self.finish(sid + ".review")
        shots = self.get("shots")
        for row in shots:
            row["review"] = "testing fixture only"
        self.put("shots", shots)

        def small_render(root, scene, shot, out):
            shutil.copy(root / shot["file"], out)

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
            self.finish(kind + ".collect", candidates=choices)
            with self.assertRaisesRegex(ValueError, "listening"):
                self.finish(kind + ".select", watched=True, heard=False)
            self.finish(kind + ".select", watched=True, heard=True)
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
            self.finish(kind + ".implement")
            self.assertEqual(self.task(kind + ".review")["model"], "gpt-6.3-astra")
            with self.assertRaisesRegex(ValueError, "listening"):
                self.finish(kind + ".review", heard=False)
            self.finish(kind + ".review")
        workflow.gate(self.root, "sfx")
        from studio import review

        with mock.patch("studio.review.inspect_export", return_value=[]):
            export.export(self.root)
        assignments = workflow.ready(self.root)
        self.assertEqual(
            {row["role"] for row in assignments}, {v[0] for v in review.ROLES.values()}
        )
        self.assertTrue(all(row["model"] == "gpt-6.3-astra" for row in assignments))
        folder, packet = review.current(self.root)
        for key in packet["assignments"]:
            report = plan.read(folder, key)
            report.update(played_final=True, playback_method="Synthetic queue test")
            report["checks"] = fill(report["checks"])
            for item_id, item in report["items"].items():
                item.update(decision="pass", evidence="Synthetic evidence for " + item_id)
                if "heard_tone" in item:
                    item.update(heard_tone="Synthetic tone", fit_to_words="Synthetic comparison")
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
