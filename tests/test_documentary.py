import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from project_fixture import write_project

from studio import coverage, direction, pilot, plan, render_specs, review, tracker, workflow
from studio.spotting import checksum


def scene(n, length=48):
    name = "Technical diagrams" if n % 2 else "Process animation"
    return {
        "id": f"V{n:02}",
        "start": (n - 1) * length,
        "end": n * length,
        "mode": "2d",
        "technique": name,
        "renderer": "cinema",
        "choices": [{"technique": name, "category": "04", "at": (n - 1) * length, "cue": "Ice"}],
    }


class Documentary(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.scenes = [scene(i) for i in range(1, 16)]
        plan.save(self.root / "workflow/brief.json", {"target_seconds": 720})
        plan.save(self.root / "techniques.json", self.scenes)

    def test_reject_template_before_dependency_forms_or_render(self):
        report = coverage.report(self.root)
        self.assertEqual(report["graphics_seconds"], 720)
        self.assertEqual(sorted(report["primary_seconds"].values()), [336, 384])
        self.assertEqual(len(report["warnings"]), 3)
        with self.assertRaisesRegex(ValueError, "720 of 720"):
            coverage.check(self.root)
        self.assertFalse((self.root / "plans").exists())

    def test_runtime_not_label_count(self):
        # Many short inserts and a photograph on a slide do not disguise the long sequence.
        s = self.scenes
        s[0]["visual_parts"] = [{"method": "source", "kind": "record"}]
        s[0]["choices"].append({"category": "01", "technique": "Archival photographs", "at": 2})
        for row in s[1:]:
            row.update(
                mode="footage",
                technique="Archival videos",
                choices=[{"category": "01", "technique": "Archival videos", "at": row["start"]}],
            )
        self.assertFalse(coverage.sequence(s)["blockers"])
        s[0]["end"] = 200
        for n, row in enumerate(s[1:]):
            row.update(start=200 + n, end=201 + n)
            row["choices"][0]["at"] = row["start"]
        self.assertTrue(coverage.sequence(s)["blockers"])

    def test_explicit_format_retains_warning_and_pilot(self):
        plan.save(
            self.root / "workflow/brief.json",
            {"visual_constraint": "Use only animated blueprints."},
        )
        coverage.check(self.root)
        self.assertTrue(coverage.report(self.root)["warnings"])
        self.assertEqual(pilot.opening(self.scenes), self.scenes[:2])
        self.assertEqual(pilot.opening(self.scenes[:1]), [])
        self.assertEqual(len(pilot.opening([scene(i, 10) for i in range(1, 16)])), 3)

    def test_source_leads_before_speech(self):
        story = {"target_seconds": 120, "sections": [{"id": "A"}]}
        (self.root / "research.md").write_text("1943 report, page 45")
        with self.assertRaisesRegex(ValueError, "visual_lead"):
            coverage.leads(self.root, story)
        lead = {"subject": "Lake", "reference": "page 49", "action": "Show the July model record"}
        story["sections"][0]["visual_lead"] = lead
        with self.assertRaisesRegex(ValueError, "locator"):
            coverage.leads(self.root, story)
        lead["reference"] = "page 45"
        coverage.leads(self.root, story)
        story["sections"].append(dict(story["sections"][0], id="B"))
        with self.assertRaisesRegex(ValueError, "repeats"):
            coverage.leads(self.root, story)

    def test_individual_checks_do_not_replace_sequence_review(self):
        rows = {
            s["id"]: {"decision": "approve", **{k: k + s["id"] for k in direction.CHECKS}}
            for s in self.scenes
        }
        packet = {
            "rechecks": {key: [] for key in rows},
            "inputs": {"scenes": self.scenes, "sequence": {}},
        }
        report = {"version": self.root.name, "reviewer": direction.REVIEWER, "scenes": rows}

        def status():
            plan.save(self.root / "review.json", report)
            return direction.evaluate(self.root, packet)["status"]

        self.assertEqual(status(), "pending")
        report["sequence"] = dict.fromkeys(coverage.sequence_checks(self.scenes), "V01 seen")
        self.assertEqual(status(), "pending")
        report["sequence"].update(
            repetition="V02 repeats a hull to show its depth",
            transition="V03 cuts from diagram to paper",
        )
        self.assertEqual(status(), "approved")

    def test_native_motion_only(self):
        path = "shots/V01.motion.json"
        job = {"inputs": {"deliverables": [path], "scene": scene(1)}}
        spec = {"renderer": "cinema", "draw": {"module": "build/cinema.py"}}
        with self.assertRaisesRegex(ValueError, "unsupported draw"):
            render_specs.validate(job, {path: spec})
        del spec["draw"]
        with self.assertRaisesRegex(ValueError, "layers and tracks"):
            render_specs.validate(job, {path: spec})
        spec.update(layers=[{"id": "ice"}], tracks={"ice": [{"frame": 0}, {"frame": 12}]})
        with self.assertRaisesRegex(ValueError, "must move"):
            render_specs.validate(job, {path: spec})
        spec["tracks"]["ice"][1]["dy"] = 40
        render_specs.validate(job, {path: spec})

    def test_pilot_requires_fresh_reviewed_clips_and_synchronized_screening(self):
        shots = self.scenes[:2]
        run = workflow.Run(self.root)
        self.assertFalse(pilot.ready(run, shots))
        (self.root / "shots").mkdir()
        for s in shots:
            (self.root / "shots" / (s["id"] + ".mp4")).write_bytes(b"scene")
        names = ["scene.plan", "voice.review", "V01.review", "V02.review"]
        run.done = dict.fromkeys(names, "receipt")
        run.ids = dict.fromkeys(names, "id")
        self.assertFalse(pilot.ready(run, shots))
        self.assertEqual(run.ready.pop()["action"], pilot.COMMAND)
        path = self.root / pilot.MOVIE
        path.parent.mkdir()
        path.write_bytes(b"pilot")
        plan.save(
            path.with_suffix(".json"),
            {"signature": pilot.signature(run, shots), "movie": checksum(path)},
        )
        self.assertFalse(pilot.ready(run, shots))
        job = run.ready.pop()
        self.assertEqual(job["name"], "pilot.review")
        self.assertTrue(job["inputs"]["audio"] and job["inputs"]["video"])
        self.assertIn("synchronized", job["form"])
        self.assertIn("scene.plan", job["inputs"]["targets"])
        path.write_bytes(b"replacement")
        self.assertFalse(pilot.ready(run, shots))
        self.assertEqual(run.ready.pop()["action"], pilot.COMMAND)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
    def test_real_pilot_conform_and_mux(self):
        root = self.root
        (root / "shots").mkdir()
        shots = [scene(1, 0.5), scene(2, 0.5)]
        for s in shots:
            subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=blue:s=320x180:r=24:d=0.5",
                    str(root / "shots" / (s["id"] + ".mp4")),
                ],
                check=True,
            )
        with (
            patch("studio.workflow.Run") as cls,
            patch("studio.pilot.opening", return_value=shots),
            patch("studio.pilot.film", return_value={}),
            patch("studio.sound.capture", return_value=np.sin(np.arange(24000) * 0.03) * 0.1),
        ):
            run = cls.return_value
            run.root = root
            run.ready = [{"action": pilot.COMMAND}]
            run.done = dict.fromkeys(
                ["scene.plan", "voice.review", "V01.review", "V02.review"], "receipt"
            )
            result = pilot.build(root)
            workflow.playable(result, frames=24)
            self.assertEqual(plan.read(root, "out/Pilot")["movie"], checksum(result))

    def test_custom_export_cannot_be_delivered(self):
        (self.root / "out").mkdir()
        (self.root / "out/Film.mp4").write_bytes(b"custom")
        with self.assertRaisesRegex(ValueError, "manifest"):
            review.delivery(self.root)

    def test_tracker_has_only_selected_choices_no_raw_planning_fields(self):
        write_project(self.root)
        out = self.root / "out"
        out.mkdir(exist_ok=True)
        movie = out / "Film.mp4"
        movie.write_bytes(b"test")
        shots = plan.read(self.root, "techniques")
        shots[0].update(
            screen_title="</script><script>boom()", source_plan="sensitive internal reference"
        )
        plan.save(self.root / "techniques.json", shots)
        page = tracker.build(self.root).read_text()
        self.assertNotIn("sensitive internal reference", page)
        self.assertNotIn("</script><script>boom", page)
        self.assertNotIn("Witness interviews", page)
        self.assertIn("Route animation", page)
        with self.assertRaisesRegex(ValueError, "different movie"):
            tracker.build(self.root, labels={"sha256": "bad"})

    def test_opening_blocks_later_visual_branches(self):
        run = workflow.Run(self.root)
        shots = [dict(s, section="S") for s in self.scenes]
        plans = {"shot/" + s["id"]: {} for s in shots}
        run.products["voice.record"] = {"take.wav": "hash"}
        plan.save(self.root / "techniques.json", shots)
        with (
            patch("studio.workflow.dependencies.forms", return_value=plans),
            patch("studio.workflow.plan.film", return_value={"sections": [{"id": "S"}]}),
            patch("studio.assets.voice_file", return_value=self.root / "take.wav"),
            patch.object(run, "visual") as visual,
            patch("studio.pilot.ready") as passed,
        ):
            passed.return_value = False
            run.visuals()
            self.assertEqual([c.args[0]["id"] for c in visual.call_args_list], ["V01", "V02"])
            visual.reset_mock()
            passed.return_value = True
            run.visuals()
            self.assertEqual(len(visual.call_args_list), 15)

    def test_delivery_requires_clean_audit_and_matching_verdict(self):
        folder = self.root / "reviews" / "cut"
        plan.save(self.root / "reviews/current.json", {})
        packet = {
            "queued": True,
            "cut": "cut",
            "fingerprint": {"outputs": {"Film.mp4": "a", "Voice-only.mp4": "b"}},
        }
        verdict = {"cut": "cut", "reviews": "signature", "changes": 0, "status": "passed"}
        plan.save(folder / "verdict.json", verdict)
        plan.save(self.root / "out/review-status.json", verdict)
        with (
            patch("studio.review.current", return_value=(folder, packet)),
            patch("studio.review.check_current"),
            patch("studio.workflow.gate"),
            patch("studio.review.review_digest", return_value="signature"),
            patch("studio.delegation.audit") as audit,
        ):
            audit.return_value = {"missing_launch": ["worker"]}
            with self.assertRaisesRegex(ValueError, "audit"):
                review.delivery(self.root)
            audit.return_value = {
                k: []
                for k in ("missing_launch", "awaiting_result", "discrepancies", "unlogged_receipts")
            }
            self.assertEqual(review.delivery(self.root)["masters"]["out/Film.mp4"], "a")
            plan.save(self.root / "out/review-status.json", {**verdict, "status": "pending"})
            with self.assertRaisesRegex(ValueError, "incomplete"):
                review.delivery(self.root)
