"""Optional offline integration fixture. All queue responses are test doubles, never approvals."""

import shlex
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageStat
from project_fixture import write_project
from test_queue import Queue

from studio import assets, export, library, plan, takes, workflow
from studio.spotting import checksum

SCENES = [
    ("room", "3d", "D01", "A crate moves east.", "Follow the cart up to gate seven."),
    ("document", "still", "S02", "The log says gate seven.", "Hold the unaltered test register."),
    ("plan", "2d", "A07", "It crosses the gate.", "Locate the crossing from above."),
    ("return", "3d", "D01", "It stops at the line.", "Return to the same vault and stop."),
]
GUIDES = {
    "046": ("primary", "One world for the cart, mark and camera", "Fictional heist timing"),
    "041": ("method", "Leader projected from a world anchor", "Source terrain and demo score"),
    "K04": ("supporting", "Orthographic projection and local axes", "Interactive controls"),
    "K05": ("conditional", "Build the door wheel and shared geometry", "Unrelated mesh examples"),
}


def build(root):
    root.mkdir(parents=True)
    write_project(root)
    for name in ("shots", "voice", "audio", "out", "icons"):
        (root / name).mkdir(exist_ok=True)
    fixture = Queue()
    fixture.root = root
    story = plan.read(root, "film")
    story.update(target_seconds=8, title="Fictional vault fixture")
    template = story["sections"][0]
    story["sections"] = []
    scenes = []
    for index, (sid, mode, technique, text, purpose) in enumerate(SCENES):
        start = index * 2
        timing = {"start": start, "end": start + 2}
        section = {
            **template,
            **timing,
            "id": "s" + str(index),
            "text": text,
            "chapter": sid,
            "pause_reason": "Leave time for the cut",
        }
        story["sections"].append(section)
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"flite=text={text}:voice=slt",
                "-ar",
                "24000",
                assets.voice_file(root, section),
            ],
            check=True,
        )
        selected = [] if mode == "still" else ["041", "K04", "K05"]
        if mode == "3d":
            selected.append("046")
        scenes.append(
            {
                **timing,
                "id": sid,
                "section": section["id"],
                "revision": "blocking-1",
                "mode": mode,
                "technique": technique,
                "transition": "cut",
                "question": "Where did the crate go?",
                "why": purpose,
                "movement": purpose,
                "entry": "Keep east to the right",
                "exit": "Hold the verified endpoint",
                "acceptance": purpose,
                "constraints": "Keep test disclosure visible",
                "evidence": "Synthetic transfer register, row one",
                "needs": [],
                "disclosure": "FICTIONAL RECONSTRUCTION",
                "cues": [{"at": start + 1, "action": text}],
                "assets": ["register" if mode == "still" else "set"],
                "tokens": [] if mode == "still" else ["route"],
                "renderers": ["source" if mode == "still" else "custom"],
                "guides": {
                    k: {
                        "scope": GUIDES[k][0],
                        "controls": GUIDES[k][1],
                        "exclude": GUIDES[k][2],
                        "why": purpose,
                    }
                    for k in selected
                },
            }
        )
    plan.save(root / "film.json", story)
    workflow.enable(root)
    plan.save(root / "techniques.json", scenes)
    (root / "research.md").write_text("Synthetic engineering fixture. No historical claim.")
    (root / "retention.md").write_text("Gate, log, overhead crossing, stop.")
    script = Path(__file__).parent / "fixtures/vault.mjs"
    shutil.copyfile(script, root / "vault.mjs")
    shutil.copyfile(script.parents[2] / "package-lock.json", root / "package-lock.json")
    script = root / "vault.mjs"
    setup = {"key": 2, "door": 0, "end": 3.2, "accent": "#f5ae42"}
    plan.save(root / "set.json", setup)
    subprocess.run(["node", script, root / "set.json", "document", root / "log.png"], check=True)
    plan.save(
        root / "identity.json",
        {
            "revision": "v1",
            "permissions": "Local test only",
            "principles": "East remains right",
            "tokens": {"route": setup["accent"]},
            "assets": {
                key: {
                    "file": path,
                    "source": "Synthetic fixture",
                    "approved": True,
                    "license": "Local test",
                    "revision": "v1",
                }
                for key, path in [("register", "log.png"), ("set", "set.json")]
            },
        },
    )
    for name in (
        "research.plan",
        "research.collect",
        "research.review",
        "script.write",
        "script.review",
        "voice.record",
        "voice.review",
        "scene.plan",
    ):
        if name == "scene.plan":
            job = root / fixture.task(name)["folder"] / "job.json"
            print("scene.plan packet bytes", job.stat().st_size)
        fixture.finish(name)
    tasks = workflow.ready(root)
    assert len(tasks) == 4 and all(t["role"] == "astra_scene" for t in tasks)

    def render(task, *, dim=False):
        folder = root / task["folder"]
        sid = task["name"].split(".")[0]
        if sid == "document":
            return takes.prepare(root, task["task"], "source", "log.png", [], None)
        inputs = ["set.json", "package-lock.json"]
        settings = root / "set.json"
        if dim:
            settings = folder / "dim.json"
            plan.save(settings, {**setup, "key": 0.05})
            inputs.append(str(settings.relative_to(root)))
        command = ["node", str(script), str(settings), sid, str(folder / "scene.mp4")]
        subprocess.run(command, check=True)
        return takes.prepare(
            root,
            task["task"],
            "custom",
            "vault.mjs",
            inputs,
            shlex.join(command),
        )

    def respond(task, result, *, reject=False):
        data = plan.read(root / task["folder"], "job")["inputs"]
        print(
            task["name"],
            result["take"],
            "packet bytes",
            (root / task["folder"] / "job.json").stat().st_size,
            "guide bytes",
            sum(library.guide(k).stat().st_size for k in data["guides"]),
        )
        fixture.submit(
            task,
            take=result["take"],
            clip=result["clip"],
            decision="revise" if reject else "ready",
            fix="Restore the key light on the floor and jamb" if reject else "",
            retest="Check the floor and door at frame 24" if reject else "",
            watched=True,
            heard=True,
            synchronized=True,
            playback_method="Synthetic test double",
            observations=[
                {"frame": i, "observation": f"Test double frame {i}"}
                for i in result["proof_frames"]
            ],
            entry=data["scene"]["entry"],
            exit=data["scene"]["exit"],
            source="Fictional data",
            license="Local test",
            guides={k: {"read": True, "applied": GUIDES[k][1]} for k in data["guides"]},
        )

    first = next(t for t in tasks if t["name"] == "room.scene")
    dim = render(first, dim=True)
    respond(first, dim, reject=True)
    prior = {t["name"]: t["task"] for t in tasks}
    tasks = workflow.ready(root)
    assert {t["name"] for t in tasks if t["task"] != prior[t["name"]]} == {"room.scene"}
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(render, tasks))
    for task, result in zip(tasks, results, strict=True):
        if task["name"] == "room.scene":

            def brightness(receipt):
                i = receipt["proof_frames"].index(24)
                path = (root / receipt["clip"]).with_name(f"proof-{i}.png")
                with Image.open(path) as image:
                    patch = image.crop((400, 360, 1520, 810)).convert("L")
                    return ImageStat.Stat(patch).mean[0]

            before, after = brightness(dim), brightness(result)
            print("Room frame 24 mean luma", round(before, 2), round(after, 2))
            assert after > before + 5
        respond(task, result)
    fixture.task("picture")
    export.picture(root)
    fixture.finish("picture")
    assert workflow.ready(root)[0]["name"] == "picture.review"
    movie = root / "out/Picture.mp4"
    streams = export.probe(movie)["streams"]
    assert int(streams[0]["nb_frames"]) == 192 and streams[1]["codec_type"] == "audio"
    print("Unapproved test sequence", movie, checksum(movie))


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
