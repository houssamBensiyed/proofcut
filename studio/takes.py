"""Bind an owner's authored inputs, full clip and narrated inspection media to one task."""

import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from . import plan
from .direction import details
from .plan import digest, local, read, require, save
from .spotting import checksum


def native(root, scene, renderer):
    from . import art_direction, motion2d, three
    from .cinema import engine

    sid = scene["id"]
    require(scene["mode"] in ("2d", "3d"), "Choose a native animation mode")
    art_direction.check_bindings(root, scene)
    if renderer == "cinema":
        signature = engine.signature(root, scene)
    elif scene["mode"] == "3d":
        require(
            read(root, f"shots/{sid}.scene").get("renderer", "standard") == "standard",
            "Use the actual renderer",
        )
        signature = three.inputs(root, scene)[0]
    else:
        signature = motion2d.standard_signature(root, scene)
    require(three.fresh(root, sid, signature), f"Missing or stale native render {sid}")
    return signature


def sample_frames(data):
    last = data["frames"] - 1
    return sorted(
        {
            0,
            last,
            last // 2,
            *(min(last, round(c["at"] * 24) - data["first_frame"]) for c in data["scene"]["cues"]),
        }
    )


def inspect(clip, data):
    from .export import probe

    streams = [s for s in probe(clip)["streams"] if s["codec_type"] == "video"]
    require(len(streams) == 1, "Supply one video stream")
    video = streams[0]
    require(
        [video["width"], video["height"]] == data["size"]
        and Fraction(video["avg_frame_rate"]) == 24
        and Fraction(video["r_frame_rate"]) == 24
        and int(video.get("nb_frames", 0)) == data["frames"]
        and video.get("sample_aspect_ratio", "1:1") == "1:1",
        "Wrong size, rate or frame count",
    )
    # Decode every frame. Repackaging the same rejected pixels is not a repair.
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-i",
            clip,
            "-an",
            "-pix_fmt",
            "yuv420p",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    ).strip()


def proof(root, folder, data):
    from .sound import RATE, capture, wav

    start = round(data["first_frame"] * RATE / 24)
    end = start + round(data["frames"] * RATE / 24)
    wav(folder / "voice.wav", capture(root, plan.film(root), start, end))
    frames = sample_frames(data)
    selector = "+".join(f"eq(n\\,{i})" for i in frames)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-i",
            folder / "clip.mp4",
            "-i",
            folder / "voice.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            folder / "review.mp4",
            "-map",
            "0:v:0",
            "-vf",
            "select=" + selector,
            "-fps_mode",
            "passthrough",
            "-threads",
            "1",
            "-start_number",
            "0",
            folder / "proof-%d.png",
        ],
        check=True,
    )
    return {
        "review.mp4": checksum(folder / "review.mp4"),
        **{f"proof-{i}.png": checksum(folder / f"proof-{i}.png") for i in range(len(frames))},
    }


def prepare(root, task, renderer, entry, inputs, command, offset=0):
    from .workflow import files, pending

    job, folder, _ = pending(root, task)
    require(job["kind"] == "scene", "Choose a ready scene task")
    data = job["inputs"]
    scene = data["scene"]
    require(renderer in scene["renderers"], "Renderer outside assignment")
    require(
        plan.number(offset) and offset >= 0 and (not offset or renderer == "source"),
        "Only source clips take a nonnegative offset",
    )
    if renderer in ("cinema", "standard"):
        suffix = "scene" if scene["mode"] == "3d" else "motion"
        require(entry == f"shots/{scene['id']}.{suffix}.json", "Use the renderer's actual entry")
    sources = files(root, [entry, *inputs])
    if scene.get("visual_parts"):
        from .assets import cached, jobs, layer_index

        require(all(cached(root, j) for j in jobs(root, scene["id"])), "Unresolved scene artwork")
        for item in layer_index(root, scene["id"]).values():
            if not item["reference_only"] and renderer == "custom":
                require(item["file"] in sources, "Declare each artwork input")
            sources.update(files(root, [item["file"], item["file"][:-4] + ".json"]))
    if renderer != "source":
        details({"command": command}, "Reproduction", "command")
    else:
        require(
            entry in {a["file"] for a in data["assets"].values()}, "Use an approved source asset"
        )
        command = "studio take --renderer source"
    manifest = {
        "runtime": {
            "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
            "size": data["size"],
            "fps": data["fps"],
        },
        "task": task,
        "renderer": renderer,
        "entry": entry,
        "inputs": sources,
        "command": command,
        "offset": offset,
        "frames": sample_frames(data),
    }
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        clip = stage / "clip.mp4"
        if renderer == "source":
            from .export import conform

            if scene["mode"] == "still":
                require(offset == 0, "Still images cannot have a trim offset")
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-nostdin",
                        "-loop",
                        "1",
                        "-framerate",
                        "24",
                        "-i",
                        local(root, entry),
                        "-vf",
                        (
                            "scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
                        ),
                        "-frames:v",
                        str(data["frames"]),
                        "-c:v",
                        "libx264",
                        "-preset",
                        "veryfast",
                        "-crf",
                        "17",
                        clip,
                    ],
                    check=True,
                )
            else:
                asset = next(a for a in data["assets"].values() if a["file"] == entry)
                conform(
                    root,
                    scene,
                    {
                        **asset,
                        "file": entry,
                        "id": scene["id"],
                        "offset": offset,
                        "review": asset["revision"],
                    },
                    clip,
                )
        elif renderer == "custom":
            shutil.copyfile(local(root, str((folder / "scene.mp4").relative_to(root))), clip)
        else:
            manifest["native"] = native(root, scene, renderer)
            shutil.copyfile(local(root, f"shots/{scene['id']}.mp4"), clip)
        manifest["pixels"] = inspect(clip, data)
        manifest["clip"] = checksum(clip)
        manifest["proof"] = proof(root, stage, data)
        require(files(root, sources) == sources, "Source changed during inspection render")
        pending(root, task)
        token = digest(manifest)
        dest = folder / "takes" / token
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            save(stage / "manifest.json", manifest)
            stage.rename(dest)
        save(folder / "take.json", manifest)
        return {
            "take": token,
            "clip": str((dest / "clip.mp4").relative_to(root)),
            "review": str((dest / "review.mp4").relative_to(root)),
            "proof_frames": manifest["frames"],
        }


def verify(root, job, answer):
    from .workflow import attempt_path, files

    folder = attempt_path(root, job)
    manifest = read(folder, "take")
    token = digest(manifest)
    require(manifest["task"] == digest(job) and token == answer["take"], "Stale take")
    require(
        manifest["renderer"] in job["inputs"]["scene"]["renderers"]
        and manifest["frames"] == sample_frames(job["inputs"])
        and manifest["entry"] in manifest["inputs"],
        "Inconsistent take manifest",
    )
    directory = folder / "takes" / token
    relative = directory.relative_to(root)
    require(
        answer["clip"] == str(relative / "clip.mp4") and read(directory, "manifest") == manifest,
        "Wrong reviewed clip",
    )
    require(files(root, manifest["inputs"]) == manifest["inputs"], "Changed scene source")
    require(
        set(manifest["proof"])
        == {"review.mp4", *(f"proof-{i}.png" for i in range(len(manifest["frames"])))},
        "Missing inspection media",
    )
    media = {"clip.mp4": manifest["clip"], **manifest["proof"]}
    require(files(directory, media) == media, "Changed inspection media")
    if manifest["renderer"] in ("standard", "cinema"):
        scene = job["inputs"]["scene"]
        require(
            native(root, scene, manifest["renderer"]) == manifest["native"]
            and checksum(local(root, f"shots/{scene['id']}.mp4")) == manifest["clip"],
            "Stale native take",
        )
    return manifest


def submit(root, job, answer):
    from .workflow import attempt_path, change, playback

    manifest = verify(root, job, answer)
    data = job["inputs"]
    require(inspect(local(root, answer["clip"]), data) == manifest["pixels"], "Changed pixels")
    playback(answer)
    require(answer["synchronized"] is True, "Watch the synchronized scene")
    details(answer, job["name"], "playback_method", "entry", "exit", "source", "license")
    require(answer["guides"].keys() == data["guides"].keys(), "Report each selected guide")
    for key, use in answer["guides"].items():
        require(use["read"] is True, f"Read the full {key} guide")
        details(use, key, "applied")
    observed = set()
    for item in answer["observations"]:
        frame = item["frame"]
        require(type(frame) is int and 0 <= frame < data["frames"], "Invalid review frame")
        details(item, str(frame), "observation")
        observed.add(frame)
    require(set(sample_frames(data)) <= observed, "Inspect first, midpoint, cue and last frames")
    if answer["decision"] == "revise":
        details(answer, job["name"], "fix", "retest")
        change(root, job["name"], {**answer, "request": digest(job), "pixels": manifest["pixels"]})
    else:
        require(
            answer["decision"] == "ready" and not answer["fix"] and not answer["retest"],
            "Leave incomplete scene inspection pending",
        )
        require(
            all(note.get("pixels") != manifest["pixels"] for note in job["corrections"]),
            "Rerender the rejected take",
        )
    folder = attempt_path(root, job)
    prefix = folder.relative_to(root)
    directory = prefix / "takes" / answer["take"]
    return [
        str(prefix / "take.json"),
        *manifest["inputs"],
        answer["clip"],
        str(directory / "manifest.json"),
        *(str(directory / k) for k in manifest["proof"]),
    ]
