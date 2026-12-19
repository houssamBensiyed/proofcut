"""Screen a continuous excerpt before authorizing the rest of a long shoot."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from . import assembly
from .coverage import LONG_FORM
from .plan import digest, film, local, read, require, save
from .spotting import checksum

MOVIE = "out/Pilot.mp4"
COMMAND = "Run pilot PROJECT to combine the reviewed opening shots with the actual narration."


def opening(scenes):
    """Keep whole shots and at least one edit, usually about 30 seconds."""
    if scenes[-1]["end"] < LONG_FORM or len(scenes) < 2:
        return []
    for i, scene in enumerate(scenes):
        if i >= 1 and scene["end"] >= 30:
            return scenes[: i + 1]
    return scenes


def signature(run, shots):
    return digest(
        {
            "recipe": 1,
            "voice": run.done["voice.review"],
            "direction": run.done["scene.plan"],
            "shots": [
                [
                    s["id"],
                    run.done[s["id"] + ".review"],
                    checksum(local(run.root, assembly.shot_file(s))),
                ]
                for s in shots
            ],
        }
    )


def ready(run, shots):
    """Read-only when checking the queue. Stale media never unlocks downstream work."""
    needs = [s["id"] + ".review" for s in shots]
    if any(name not in run.done for name in needs):
        return False
    root = run.root
    path = local(root, MOVIE)
    receipt = root / "out/Pilot.json"
    if not (
        path.is_file()
        and receipt.is_file()
        and read(root, "out/Pilot") == {"signature": signature(run, shots), "movie": checksum(path)}
    ):
        run.external("finishing_editor", COMMAND)
        return False
    tests = {
        "evidence": "Identify the first subject or record visible without reading the type. "
        "Return a label-only opening or an interchangeable illustration.",
        "motion": "Describe a causal change in the moving image and what the viewer learns. "
        "Reject slides disguised by pans, zooms or animated titles.",
        "cut": "Identify the edit, the exact spoken words across it and whether the image "
        "adds information. Return dead holds, repetition or racing copy.",
    }
    run.review(
        "pilot.review",
        "editorial_reviewer",
        [*needs, "voice.review", "scene.plan"],
        ["scene.plan"]
        + [s["id"] + (".render" if s["mode"] in ("2d", "3d") else ".clip") for s in shots],
        [MOVIE],
        {s["id"]: [s["start"], s["end"]] for s in shots},
        video=True,
        audio=True,
        reference={"tests": tests, "shots": [s["id"] for s in shots]},
    )
    return "pilot.review" in run.done


def build(root):
    from .export import conform_clip, probe
    from .sound import RATE, capture, wav
    from .workflow import Run, enabled

    require(enabled(root), "The pilot requires the production queue")
    run = Run(root)
    run.run("visuals")
    require(any(j["action"] == COMMAND for j in run.ready), "Pilot is not due. Run next PROJECT.")
    scenes = opening(read(root, "techniques"))
    key = signature(run, scenes)
    dest = local(root, MOVIE)
    dest.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        manifest = []
        for i, s in enumerate(scenes):
            clip = work / f"part{i}.mp4"
            # Conform the exact reviewed bytes. No editorial substitutes or new source claims.
            conform_clip(root, s, {"id": s["id"], "file": assembly.shot_file(s), "offset": 0}, clip)
            manifest.append(f"file '{clip.name}'")
        (work / "clips.txt").write_text("\n".join(manifest) + "\n")
        seconds = scenes[-1]["end"]
        sound = capture(root, film(root), end=round(seconds * RATE))
        wav(work / "voice.wav", sound)
        path = work / "pilot.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                str(work / "clips.txt"),
                "-i",
                str(work / "voice.wav"),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                str(path),
            ],
            check=True,
        )
        streams = {s["codec_type"]: s for s in probe(path)["streams"]}
        require(
            int(streams["video"]["nb_frames"]) == round(24 * seconds)
            and all(
                abs(float(streams[k]["duration"]) - seconds) < 1 / 24 for k in ("video", "audio")
            ),
            "Wrong pilot duration",
        )
        require(signature(run, scenes) == key, "Pilot inputs changed")
        path.replace(dest)
    save(dest.with_suffix(".json"), {"signature": key, "movie": checksum(dest)})
    return dest
