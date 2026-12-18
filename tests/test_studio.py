"""Network-free checks. Create only disposable audio and metadata in temporary projects."""

import base64
import csv
import io
import json
import os
import tempfile
import tomllib
import unittest
import urllib.error
import wave
from pathlib import Path
from unittest import mock

import numpy as np
from project_fixture import write_project

from studio import assets, direction, plan, sound, spotting
from studio.export import captions, chapters

REPO = Path(__file__).resolve().parents[1]


def tone(seconds, freq=310, peak=0.11):
    t = np.arange(round(sound.RATE * seconds)) / sound.RATE
    return (np.sin(2 * np.pi * freq * t) * peak).astype("f")


class Project(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "test"
        write_project(self.root)
        for d in ["voice", "audio", "out", "shots", "icons"]:
            (self.root / d).mkdir(exist_ok=True)
        net = mock.patch(
            "studio.assets.post", side_effect=AssertionError("Unexpected network call")
        )
        self.post = net.start()
        self.addCleanup(net.stop)

    def put(self, key, obj):
        plan.save(self.root / (key + ".json"), obj)

    def get(self, key):
        return plan.read(self.root, key)

    def audio(self):
        for s in self.get("film")["sections"]:
            sound.wav(assets.voice_file(self.root, s), tone(s["end"] - s["start"]))
        for name in ("music", "sfx"):
            cues = self.get(name)
            for i, r in enumerate(cues):
                if "file" not in r:
                    continue
                r.update(
                    source="https://opengameart.org/content/test-" + r["id"],
                    license="Local test",
                    review="Test fixture only",
                    title="Test signal",
                    creator="Unit test",
                    credit="Synthetic audio fixture",
                    license_file="audio/test.txt",
                    comparison="Synthetic alternative for testing",
                )
                (self.root / "audio/test.txt").write_text("Synthetic test data")
                sound.wav(
                    self.root / r["file"],
                    tone(r["end"] - r["start"], 150 + 40 * i, 0.015 if i else 0.7),
                )
            self.put(name, cues)

    def reviewed(self, folder):
        """Synthetic decisions for exercising handoff rules without media playback."""
        packet = plan.read(folder, "plan")
        form = {"version": folder.name, "reviewer": direction.REVIEWER, "scenes": {}}
        if "implementation" in packet["inputs"]:
            form.update(
                agent={
                    "role": direction.REVIEWER,
                    "model": "gpt-6.3-astra",
                    "context": "fixture-scene-review",
                },
                heard=True,
                playback_method="Fixture only",
            )
        for sid, keys in packet["rechecks"].items():
            form["scenes"][sid] = {
                "decision": "approve",
                "fit": f"Fixture claim {sid}",
                "selection": f"Fixture technique {sid}",
                "integrity": f"Fixture source {sid}",
                "continuity": f"Fixture cut {sid}",
                "fix": "",
                "retest": "",
                "rechecks": {key: f"Fixture retest {key}" for key in keys},
            }
        return form

    def approve_plan(self):
        folder = direction.prepare(self.root)
        plan.save(folder / "review.json", self.reviewed(folder))
        plan.seal(self.root, "techniques")
        return folder


class Planning(Project):
    def test_role_files(self):
        expected = {
            "production_director",
            "editorial_reviewer",
            "music_director",
            "sfx_director",
            "researcher",
            "story_editor",
            "narrator",
            "music_marker",
            "sfx_marker",
            "scene_director",
            "scene_director_reviewer",
            "style_2d",
            "frame_2d",
            "lighting_3d",
            "camera_3d",
            "cinematography_reviewer",
            "motion_2d",
            "motion_3d",
            "footage_assignator",
            "finishing_editor",
            "music_reviewer",
            "sfx_reviewer",
            "motion_2d_reviewer",
            "motion_3d_reviewer",
        }
        from studio import routing

        expected.update(routing.ASTRA_ROLES)
        files = list((REPO / ".codex/agents").glob("*.toml"))
        self.assertEqual({p.stem for p in files}, expected)
        for p in files:
            role = tomllib.loads(p.read_text())
            self.assertEqual(role["name"], p.stem)
            self.assertTrue(role["description"] and role["developer_instructions"])

    def test_timeline_validation_and_briefs(self):
        self.assertAlmostEqual(plan.validate(self.root), 29 / 30)
        plan.briefs(self.root)
        with (self.root / "out/music.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 3)
        self.assertIn("ticket", rows[0]["Narration"])
        self.assertIn("opengameart.org/art-search-advanced?keys=", rows[0]["OpenGameArt search"])
        self.assertEqual(rows[0]["Source out s"], "19")
        self.assertEqual(rows[2]["OpenGameArt search"], "")
        self.assertIn("field_art_type_tid%5B%5D=13", (self.root / "out/sfx.csv").read_text())

    def test_unlicensed_cue_cannot_be_sealed(self):
        self.audio()
        self.approve_plan()
        cues = self.get("music")
        cues[0]["source"] = ""
        self.put("music", cues)
        with self.assertRaisesRegex(ValueError, "source"):
            plan.seal(self.root, "music")

    def test_accidental_gap_or_long_crossfade(self):
        cues = self.get("music")
        for start in [20, 15]:
            cues[1]["start"] = start
            self.put("music", cues)
            with self.assertRaisesRegex(ValueError, "Gap|crossfade"):
                plan.validate(self.root)

    def test_long_or_excessive_rests_rejected(self):
        cues = self.get("music")
        for end, reason in [(24, "five seconds"), (26, "90 percent")]:
            cues[1]["end"] = end
            cues[2]["start"] = end
            self.put("music", cues)
            with self.assertRaisesRegex(ValueError, reason):
                plan.validate(self.root)

    def test_music_exception_has_to_be_specific_and_time_limited(self):
        cues = self.get("music")
        for kind in [
            "guitar",
            "dramatic orchestra",
            "loud trailer",
            "brass fanfare",
            "heavy drums",
        ]:
            cues[0]["instrumentation"] = kind
            self.put("music", cues)
            with self.assertRaisesRegex(ValueError, "exception"):
                plan.validate(self.root)
        cues[0]["exception"] = "On-screen action rises and stops at the cut."
        self.put("music", cues)
        f = self.get("film")
        f["sections"][0]["intensity"] = "action"
        self.put("film", f)
        with self.assertRaisesRegex(ValueError, "outside action"):
            plan.validate(self.root)
        f["sections"][1]["intensity"] = "climax"
        self.put("film", f)
        plan.validate(self.root)

    def test_wrong_sfx_reference(self):
        fx = self.get("sfx")
        fx[0]["music"] = "M02"
        self.put("sfx", fx)
        with self.assertRaisesRegex(ValueError, "Wrong music"):
            plan.validate(self.root)

    def test_visual_timeline_and_disclosure(self):
        shots = self.get("techniques")
        shots[0].pop("disclosure")
        self.put("techniques", shots)
        with self.assertRaisesRegex(ValueError, "disclosure"):
            plan.validate(self.root)
        shots[0].update(disclosure="Reconstruction", end=9)
        self.put("techniques", shots)
        with self.assertRaisesRegex(ValueError, "Gap"):
            plan.validate(self.root)

    def test_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            plan.local(self.root, "../something")

    def test_draft_captions_and_chapters(self):
        f = plan.film(self.root)
        captions(self.root, f)
        self.assertTrue((self.root / "out/Draft.srt").is_file())
        self.assertEqual(chapters(self.root, f), 2)
        self.put("captions", [{"start": 0, "end": 1, "text": "wrong"}])
        with self.assertRaisesRegex(ValueError, "wording"):
            captions(self.root, f)


class Animation(unittest.TestCase):
    def test_motion_path_by_distance(self):
        from studio.motion2d import ease, trace

        points = [[100, 100], [150, 100], [150, 250]]
        self.assertEqual(trace(points, 0.5)[-1], (150, 150))
        self.assertEqual(trace(points, ease(2))[-1], (150, 250))
        self.assertEqual(trace(points, ease(-1))[-1], (100, 100))
        with self.assertRaisesRegex(ValueError, "distinct"):
            trace([[0, 0], [0, 0]], 0.5)


class NarrationQuota(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "project"
        write_project(self.root)
        self.enterContext(
            mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-primary"}, clear=True)
        )
        self.open = self.enterContext(mock.patch("urllib.request.urlopen"))
        self.log = self.enterContext(mock.patch("sys.stderr", new_callable=io.StringIO))

    @staticmethod
    def audio_reply():
        part = {"type": "audio", "data": base64.b64encode(bytes(9600)).decode()}
        return io.StringIO(json.dumps({"steps": [{"type": "model_output", "content": [part]}]}))

    @staticmethod
    def error(status):
        return urllib.error.HTTPError("https://example.org", status, "private detail", {}, None)

    def test_quota_retries_same_section_in_numeric_order_and_keeps_working_key(self):
        os.environ.update(
            GEMINI_API_KEY_10="test-last",
            GEMINI_API_KEY_2="test-second",
            GEMINI_API_KEY_3="  ",
            GEMINI_API_KEY_4="test-second",
            GEMINI_API_KEY_OTHER="ignored",
        )
        self.open.side_effect = [
            self.audio_reply(),
            self.error(429),
            self.error(429),
            self.audio_reply(),
            self.audio_reply(),
        ]
        assets.narrate(self.root)
        requests = [call.args[0] for call in self.open.call_args_list]
        self.assertEqual(
            [req.get_header("X-goog-api-key") for req in requests],
            ["test-primary", "test-primary", "test-second", "test-last", "test-last"],
        )
        self.assertEqual(requests[1].data, requests[2].data)
        self.assertEqual(requests[2].data, requests[3].data)
        self.assertNotEqual(requests[3].data, requests[4].data)
        self.assertEqual(self.log.getvalue().count("S02"), 2)
        self.assertNotIn("test-", self.log.getvalue())
        self.assertEqual(len(list((self.root / "voice").glob("*.wav"))), 3)

    def test_exhaustion_preserves_completed_takes_and_resume_finds_a_new_key(self):
        os.environ["GEMINI_API_KEY_2"] = "test-second"
        self.open.side_effect = [self.audio_reply(), self.error(429), self.error(429)]
        with self.assertRaisesRegex(ValueError, "quota exhausted.*S02") as error:
            assets.narrate(self.root)
        self.assertNotIn("test-", str(error.exception))
        self.assertNotIn("private detail", str(error.exception))
        self.assertEqual(self.open.call_count, 3)
        self.assertEqual(len(list((self.root / "voice").iterdir())), 1)
        self.open.side_effect = [self.audio_reply(), self.audio_reply()]
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY_7": "test-new"}, clear=True):
            assets.narrate(self.root)
        self.assertEqual(self.open.call_count, 5)
        self.assertEqual(len(list((self.root / "voice").glob("*.wav"))), 3)

    def test_only_uses_cached_take_without_credentials(self):
        os.environ["GEMINI_API_KEY_2"] = "test-second"
        self.open.side_effect = [self.error(429), self.audio_reply()]
        assets.narrate(self.root, only="S02")
        with mock.patch.dict(os.environ, {}, clear=True):
            assets.narrate(self.root, only="S02")
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
                assets.narrate(self.root, only="S03")
        self.assertEqual(self.open.call_count, 2)

    @mock.patch("studio.assets.time.sleep")
    def test_temporary_unavailability_preserves_key(self, sleep):
        os.environ["GEMINI_API_KEY_2"] = "test-second"
        self.open.side_effect = [self.error(503), self.audio_reply()]
        assets.narrate(self.root, only="S02")
        sleep.assert_called_once_with(3)
        first, second = self.open.call_args_list
        self.assertEqual(first.args[0].headers, second.args[0].headers)
        self.assertEqual(first.args[0].data, second.args[0].data)

    @mock.patch("studio.assets.time.sleep")
    def test_persistent_unavailability_is_bounded(self, sleep):
        self.open.side_effect = self.error(503)
        with self.assertRaisesRegex(ValueError, "HTTP 503"):
            assets.narrate(self.root, only="S02")
        self.assertEqual(self.open.call_count, 4)
        self.assertEqual(sleep.call_args_list, [mock.call(n) for n in (3, 9, 27)])

    def test_other_errors_do_not_switch_keys(self):
        os.environ["GEMINI_API_KEY_2"] = "test-second"
        for status in (400, 401, 403, 500):
            with self.subTest(status=status):
                self.open.reset_mock()
                self.open.side_effect = self.error(status)
                with self.assertRaisesRegex(ValueError, f"HTTP {status}"):
                    assets.narrate(self.root, only="S02")
                self.open.assert_called_once()


class Pronunciation(unittest.TestCase):
    def test_spelling_is_separate_from_caption_and_changes_cache(self):
        s = {"id": "R", "text": "Read, reader. Read!", "direction": "Calm"}
        original = assets.voice_file(Path("."), s)
        s["pronunciations"] = {"Read": "Reed"}
        self.assertEqual(assets.spoken_text(s), "Reed, reader. Reed!")
        self.assertEqual(s["text"], "Read, reader. Read!")
        self.assertNotEqual(assets.voice_file(Path("."), s), original)
        for invalid in [{"reader": "multiple words"}, {"Bad": "word"}, {"Read": ""}, []]:
            with self.assertRaises(ValueError):
                assets.spoken_text(dict(s, pronunciations=invalid))


class Providers(Project):
    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "unit-test"})
    def test_per_section_voice_and_retry(self):
        self.post.side_effect = None
        pcm = base64.b64encode(tone(0.2).astype("<i2").tobytes()).decode()
        self.post.return_value = {
            "steps": [{"type": "model_output", "content": [{"type": "audio", "data": pcm}]}]
        }
        assets.narrate(self.root)
        assets.narrate(self.root)
        self.assertEqual(self.post.call_count, 3)
        f = self.get("film")
        for call, section in zip(self.post.call_args_list, f["sections"]):
            body = call.args[2]
            self.assertEqual(body["model"], "gemini-3.8-flash-tts")
            self.assertEqual(body["generation_config"]["speech_config"][0]["voice"], "Charon")
            self.assertEqual(len(body["input"]), 1)
            part = body["input"][0]["content"][0]
            self.assertEqual(part["text"], section["text"])
            self.assertIn(section["direction"], part["annotations"][0]["style"])
        f["sections"][1]["direction"] = "Speak slowly."
        self.put("film", f)
        assets.narrate(self.root, only="S02")
        self.assertEqual(self.post.call_count, 4)

    @mock.patch.dict(os.environ, {"GEMINI_API_KEY": "unit-test"})
    def test_gemini_wav_preserves_samples_and_caches_take(self):
        raw = (tone(0.2) * 32767).astype("<i2").tobytes()
        audio = io.BytesIO()
        with wave.open(audio, "wb") as output:
            output.setparams((1, 2, 24000, 0, "NONE", "NONE"))
            output.writeframes(raw)
        part = {
            "type": "audio",
            "mime_type": "audio/wav",
            "data": base64.b64encode(audio.getvalue()).decode(),
        }
        self.post.side_effect = None
        self.post.return_value = {"steps": [{"type": "model_output", "content": [part]}]}
        assets.narrate(self.root, only="S01")
        assets.narrate(self.root, only="S01")
        self.post.assert_called_once()
        path = assets.voice_file(self.root, self.get("film")["sections"][0])
        with wave.open(str(path)) as result:
            self.assertEqual(result.getparams()[:3], (1, 2, 24000))
            self.assertEqual(result.readframes(result.getnframes()), raw)
        part.pop("mime_type")
        self.assertEqual(assets.voice_pcm(part), raw)
        part["data"] = base64.b64encode(audio.getvalue()[:-100]).decode()
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            assets.voice_pcm(part)

    def test_invalid_voice_formats_are_rejected(self):
        for channels, width, rate in [(2, 2, 24000), (1, 1, 24000), (1, 2, 48000)]:
            audio = io.BytesIO()
            with wave.open(audio, "wb") as output:
                output.setparams((channels, width, rate, 0, "NONE", "NONE"))
                output.writeframes(bytes(9600))
            with self.assertRaisesRegex(ValueError, "mono"):
                assets.voice_pcm({"data": base64.b64encode(audio.getvalue()).decode()})
        for mime in ["audio/wav", "audio/mpeg"]:
            with self.assertRaises(ValueError):
                assets.voice_pcm({"mime_type": mime, "data": base64.b64encode(bytes(9600))})

    def test_no_whole_script_tts(self):
        f = self.get("film")
        f["sections"] = f["sections"][:1]
        f["sections"][0]["end"] = 30
        self.put("film", f)
        with self.assertRaisesRegex(ValueError, "Divide"):
            assets.narrate(self.root)
        self.post.assert_not_called()

    def test_on_demand_icons_follow_context(self):
        current = assets.jobs(self.root)
        self.assertEqual(len(current), 1)
        shot = self.get("techniques")
        shot[1]["icons"].append(shot[1]["icons"][0])
        self.put("techniques", shot)
        self.assertEqual(len(assets.jobs(self.root)), 1)
        f = self.get("film")
        f["illustration_style"] = "Screen print"
        self.put("film", f)
        self.assertNotEqual(current[0]["key"], assets.jobs(self.root)[0]["key"])
        with self.assertRaisesRegex(ValueError, "stale"):
            assets.icons(self.root, generate=True)
        self.post.assert_not_called()

    def test_empty_icon_list_never_calls_provider(self):
        shots = self.get("techniques")
        shots[1]["icons"] = []
        self.put("techniques", shots)
        with mock.patch("studio.assets.locked"):
            self.assertEqual(assets.icons(self.root, generate=True), [])
        self.post.assert_not_called()
        self.assertEqual(list((self.root / "icons").iterdir()), [])


class Audio(Project):
    def screening(self, role, complete=True):
        if role == "music":
            self.audio()
            scenes = self.get("techniques")
            scenes[1]["icons"] = []
            self.put("techniques", scenes)
            self.approve_plan()
            for row in self.get("shots"):
                (self.root / row["file"]).write_bytes(b"test file for hashing")
        (self.root / "out" / spotting.CUTS[role]).write_bytes(b"reference for contract test")
        path = spotting.issue(self.root, role)
        if complete:
            import json

            data = json.loads(path.read_text())
            for scene in self.get("techniques"):
                data["scenes"][scene["id"]].update(
                    watched=True,
                    seen="Fixture " + scene["id"],
                    decision="Technical test",
                    cues=[q["id"] for q in self.get(role) if plan.intersects(scene, q)],
                )
            plan.save(path, data)
        return path

    def test_techniques_without_any_soundtrack(self):
        self.audio()
        for name in ("music", "sfx", "shots"):
            (self.root / (name + ".json")).rename(self.root / (name + ".pending"))
        self.approve_plan()
        plan.locked(self.root, "techniques")
        self.assertTrue(assets.artwork(self.root))
        self.post.assert_not_called()

    def test_unseen_scene_blocks_both_stages(self):
        self.screening("music", False)
        with self.assertRaisesRegex(ValueError, "Watch Picture"):
            plan.seal(self.root, "music")
        self.screening("music")
        plan.seal(self.root, "music")
        sound.mix(self.root, True)
        self.screening("sfx", False)
        with self.assertRaisesRegex(ValueError, "Watch Scored"):
            plan.seal(self.root, "sfx")

    def test_each_form_requires_actual_overlapping_cues(self):
        import json

        path = self.screening("music")
        data = json.loads(path.read_text())
        data["scenes"]["V02"]["cues"] = ["M01"]
        plan.save(path, data)
        with self.assertRaisesRegex(ValueError, "V02 must list"):
            plan.seal(self.root, "music")

    def test_visual_edits_require_new_screenings(self):
        self.screening("music")
        plan.seal(self.root, "music")
        sound.mix(self.root, True)
        self.screening("sfx")
        plan.seal(self.root, "sfx")
        for shot, kind in [
            ("V01", "lights"),
            ("V01", "camera"),
            ("V01", "scene"),
            ("V02", "frame"),
            ("V02", "motion"),
        ]:
            path = self.root / "shots" / f"{shot}.{kind}.json"
            old = path.read_bytes() if path.exists() else None
            path.write_text('{"edited":true}')
            with self.assertRaisesRegex(ValueError, "Stale music"):
                plan.locked(self.root, "sfx")
            if old is None:
                path.rename(path.with_suffix(".old"))
            else:
                path.write_bytes(old)
        plan.locked(self.root, "sfx")

    def test_changed_picture_stales_music(self):
        self.screening("music")
        plan.seal(self.root, "music")
        (self.root / "shots/V01.mp4").write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "Stale music"):
            plan.locked(self.root, "music")
        plan.locked(self.root, "techniques")

    def test_quiet_word_trailing_into_pause(self):
        v = tone(8, peak=0.14)
        v[3 * sound.RATE : 4 * sound.RATE] = 0
        v[3 * sound.RATE : 3 * sound.RATE + 2400] = tone(0.1, peak=0.13)
        m = np.repeat(tone(8, 130, 0.04)[:, None], 2, axis=1)
        fx = np.zeros_like(m)
        sound.balance(v, m, fx)
        report, _ = sound.audit(v, m, fx)
        self.assertFalse(report["masked_seconds"])
        self.assertEqual(report["audible_music_fraction"], 1.0)

    def test_audition_does_not_change_plan(self):
        self.screening("music")
        cues = self.get("music")
        with mock.patch("studio.sound.subprocess.run", wraps=__import__("subprocess").run) as run:
            real = run._mock_wraps
            run.side_effect = lambda cmd, **kwargs: (
                Path(cmd[-1]).write_bytes(b"test audition")
                if "libx264" in cmd
                else real(cmd, **kwargs)
            )
            report = sound.audition(self.root, "M02", "audio/question.wav", 1)
            self.assertTrue(any("libx264" in c.args[0] for c in run.call_args_list))
        self.assertEqual(cues, self.get("music"))
        self.assertEqual(len(list((self.root / "out/auditions").glob("*.wav"))), 2)
        self.assertFalse(report["problems"])
        self.assertFalse((self.root / "locks/music.json").exists())

    def test_audition_effect_against_preview_with_context(self):
        self.screening("music")
        plan.seal(self.root, "music")
        sound.mix(self.root, True)
        self.screening("sfx")
        before = self.get("sfx")
        with mock.patch("studio.sound.subprocess.run", wraps=__import__("subprocess").run) as run:
            real = run._mock_wraps
            run.side_effect = lambda cmd, **kw: (
                Path(cmd[-1]).write_bytes(b"test audition") if "libx264" in cmd else real(cmd, **kw)
            )
            report = sound.audition(self.root, "F01", "audio/ticket.wav", 0, sfx=True)
        cmd = run.call_args.args[0]
        self.assertIn(str(self.root / "out/Scored.mp4"), cmd)
        self.assertEqual(cmd[cmd.index("-t") + 1], "4.75")
        self.assertEqual(report["contact_s"], 2.0)
        self.assertEqual(self.get("sfx"), before)
        self.assertFalse((self.root / "locks/sfx.json").exists())

    def test_screening_before_search_and_audition(self):
        from studio import opengameart

        self.screening("music", False)
        with mock.patch("studio.opengameart.urlopen") as fetch:
            with self.assertRaisesRegex(ValueError, "Watch Picture"):
                opengameart.find(self.root, "music", "M01")
            fetch.assert_not_called()
        with self.assertRaisesRegex(ValueError, "Watch Picture"):
            sound.audition(self.root, "M01", "audio/question.wav", 0)

    def test_listening_excerpts_have_finalized_headers(self):
        sound.wav(self.root / "audio/test.wav", tone(1))
        for stereo, rate, channels in [(False, 16000, 1), (True, 48000, 2)]:
            path = sound.listen(self.root, "audio/test.wav", 0.1, 0.5, stereo)
            with wave.open(str(path), "rb") as fp:
                self.assertEqual(fp.getframerate(), rate)
                self.assertEqual(fp.getnchannels(), channels)
                self.assertEqual(fp.getnframes(), rate // 2)
                self.assertEqual(len(fp.readframes(rate)), rate * channels)
        with self.assertRaisesRegex(ValueError, "outside project"):
            sound.listen(self.root, "../oops.mp4", 0, 5)
        with self.assertRaisesRegex(ValueError, "duration"):
            sound.listen(self.root, "audio/test.wav", 0, 35)

    def test_delayed_narration_respects_section_and_captions(self):
        self.audio()
        f = self.get("film")
        s = f["sections"][0]
        rows = self.get("techniques")
        rows[0]["voice_offset"] = 1.25
        self.put("techniques", rows)
        plan.validate(self.root, "techniques")
        with self.assertRaisesRegex(ValueError, "runs long"):
            sound.capture(self.root, f)
        sound.wav(assets.voice_file(self.root, s), tone(8))
        full = sound.capture(self.root, f)
        a, b = sound.frames(1.25, 1.75)
        self.assertFalse(full[:a].any())
        self.assertGreater(abs(full[a:b]).max(), 0.05)
        np.testing.assert_array_equal(full[a - 500 : b], sound.capture(self.root, f, a - 500, b))
        captions(self.root, f)
        draft = (self.root / "out/Draft.srt").read_text()
        self.assertIn("00:00:01,250 -->", draft)
        self.assertIn("--> 00:00:10,000", draft)
        for offset in [-0.5, True, 10]:
            with self.assertRaisesRegex(ValueError, "voice_offset"):
                direction.validate_scene(dict(rows[0], voice_offset=offset), s)
        with self.assertRaisesRegex(ValueError, "voice_offset"):
            direction.validate_scene(dict(rows[0], start=0.5), s)

    def test_audition_slices_only_intersecting_voice_takes(self):
        self.audio()
        film = self.get("film")
        master = sound.capture(self.root, film)
        with mock.patch("studio.sound.decode", wraps=sound.decode) as decode:
            partial = sound.capture(self.root, film, 10 * sound.RATE, 12 * sound.RATE)
            self.assertEqual(decode.call_count, 1)
            np.testing.assert_array_equal(partial, master[10 * sound.RATE : 12 * sound.RATE])

    def test_reject_unsafe_trim(self):
        m = self.get("music")
        m[0]["trim_db"] = 9
        self.put("music", m)
        with self.assertRaisesRegex(ValueError, "trim_db"):
            plan.validate(self.root)

    def test_meter_reports_masked_speech_and_missing_bed(self):
        v = tone(12)
        m = np.repeat(v[:, None], 2, axis=1)
        m[: 6 * sound.RATE] = 0
        report, _ = sound.audit(v, m, np.zeros_like(m))
        self.assertEqual(report["longest_quiet_run_s"], 6)
        self.assertEqual(report["audible_music_fraction"], 0.5)
        self.assertTrue(report["masked_seconds"])
        self.assertTrue(report["problems"])

    def test_silent_or_short_source(self):
        self.screening("music")
        path = self.root / "audio/question.wav"
        sound.wav(path, tone(19, peak=0))
        with self.assertRaisesRegex(ValueError, "Silent"):
            plan.seal(self.root, "music")
        sound.wav(path, tone(1))
        with self.assertRaisesRegex(ValueError, "source length"):
            plan.seal(self.root, "music")

    def test_musical_order_and_audibility(self):
        self.audio()
        with self.assertRaisesRegex(ValueError, "techniques review"):
            plan.seal(self.root, "music")
        self.screening("music")
        with self.assertRaisesRegex(ValueError, "music review"):
            plan.seal(self.root, "sfx")
        plan.seal(self.root, "music")
        with self.assertRaisesRegex(ValueError, "Scored.mp4"):
            plan.seal(self.root, "sfx")
        sound.mix(self.root, True)
        self.screening("sfx")
        plan.seal(self.root, "sfx")
        report = sound.mix(self.root)
        self.assertGreaterEqual(report["audible_music_fraction"], 0.90)
        self.assertFalse(report["masked_seconds"])
        self.assertLessEqual(report["median_lead_db"], 19)
        plan.locked(self.root, "sfx")
        self.assertEqual(len(assets.artwork(self.root)), 0)
        self.post.assert_not_called()
        self.assertFalse(list((self.root / "icons").iterdir()))
        sound.wav(assets.voice_file(self.root, self.get("film")["sections"][0]), tone(10, 250))
        with self.assertRaisesRegex(ValueError, "stale techniques"):
            plan.locked(self.root, "sfx")

    def test_stale_preview_or_replaced_track(self):
        self.screening("music")
        plan.seal(self.root, "music")
        sound.mix(self.root, True)
        self.screening("sfx")
        (self.root / "out/score-preview.wav").write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "Stale sfx"):
            plan.seal(self.root, "sfx")
        sound.wav(self.root / "audio/answer.wav", tone(11, 220))
        with self.assertRaisesRegex(ValueError, "stale music"):
            plan.locked(self.root, "music")


if __name__ == "__main__":
    unittest.main()
