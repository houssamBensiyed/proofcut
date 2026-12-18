"""Astra direction and scoped scene contracts. No inference from narration or style names."""

from graphlib import CycleError, TopologicalSorter

from . import dialogue, library, plan
from .direction import details
from .plan import digest, intersects, local, read, require, save
from .spotting import checksum

DIRECTOR = "astra_orchestrator"
OWNER = "astra_scene"
RENDERERS = {"custom", "cinema", "standard", "source"}


def unique(values, allowed, label):
    require(
        isinstance(values, list)
        and len(values) == len(set(values))
        and set(values) <= set(allowed),
        f"Duplicate or unknown {label}",
    )


def ordered(scenes):
    graph = {s["id"]: s["needs"] for s in scenes}
    for key, needs in graph.items():
        unique(needs, graph, f"dependency of {key}")
    try:
        return list(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError(f"Scene dependency cycle {exc.args[1]}") from exc


def validate(root, scenes, story):
    identity = read(root, "identity")
    details(identity, "Film identity", "revision", "principles", "permissions")
    tokens, assets = identity["tokens"], identity["assets"]
    require(isinstance(tokens, dict) and isinstance(assets, dict), "Supply token and asset maps")
    sections = {r["id"]: r for r in story["sections"]}
    offsets = set()
    for scene in scenes:
        sid = scene["id"]
        require(scene["technique"] in library.INDEX["techniques"], f"Unknown technique for {sid}")
        require(scene["mode"] in ("2d", "3d", "mixed", "still", "footage"), f"Unknown mode {sid}")
        require(scene.get("transition") == "cut", "Only hard cuts are supported between clips")
        details(
            scene,
            sid,
            "revision",
            "question",
            "why",
            "movement",
            "evidence",
            "entry",
            "exit",
            "acceptance",
            "constraints",
        )
        if scene["mode"] == "3d":
            details(scene, sid, "disclosure")
        require(
            scene["section"] in sections and intersects(scene, sections[scene["section"]]),
            f"Missing or unrelated narration section for {sid}",
        )
        if "voice_offset" in scene:
            require(
                scene["section"] not in offsets
                and plan.number(scene["voice_offset"])
                and scene["voice_offset"] >= 0,
                f"Invalid or duplicate voice offset for {sid}",
            )
            offsets.add(scene["section"])
        require(
            "choices" not in scene and "icons" not in scene,
            "Convert legacy choices and icons to the Astra scene contract",
        )
        require(scene["renderers"], f"No permitted renderer for {sid}")
        unique(scene["renderers"], RENDERERS, "renderer")
        if scene["mode"] not in ("2d", "3d"):
            require(
                not {"cinema", "standard"}.intersection(scene["renderers"]),
                "Native engines need a 2d or 3d implementation mode",
            )
        if "source" in scene["renderers"]:
            require(scene["assets"], "Source renderer requires an approved asset")
        unique(scene["tokens"], tokens, "identity token")
        unique(scene["assets"], assets, "shared asset")
        require(isinstance(scene["guides"], dict), "Use a map of selected guide IDs")
        for key, use in scene["guides"].items():
            library.resource(key)
            require(use["scope"] in library.SCOPES - {"incompatible"}, f"Invalid scope for {key}")
            details(use, key, "controls", "exclude", "why")
        require(isinstance(scene["cues"], list), "Supply explicit cue points")
        for cue in scene["cues"]:
            details(cue, sid, "action")
            require(
                plan.number(cue["at"]) and scene["start"] <= cue["at"] < scene["end"],
                f"Cue outside {sid}",
            )
        if scene.get("visual_parts"):
            from .art_direction import validate as validate_parts

            validate_parts(root, scene)
        dialogue.sources(root, scene)
    ordered(scenes)


def referenced_files(root, scene):
    names = set(dialogue.sources(root, scene))
    names.update(p["reference"] for p in scene.get("visual_parts", []) if "reference" in p)
    return names


def approve_direction(root):
    """Freeze only the selected originals and referenced files. No upstream code is run."""
    from .sound import capture
    from .workflow import files

    plan.validate(root, "techniques")
    scenes = read(root, "techniques")
    identity = read(root, "identity")
    # Exercise the mixer's actual sample boundaries before any owner renders.
    capture(root, plan.film(root))
    locks, names = {}, set()
    for scene in scenes:
        names.update(referenced_files(root, scene))
        for key in scene["assets"]:
            asset = identity["assets"][key]
            details(asset, key, "revision", "file", "source", "license")
            require(asset.get("approved") is True, f"Unapproved shared asset {key}")
            names.add(asset["file"])
        for key in scene["guides"]:
            if key not in locks:
                item = library.resource(key)
                locks[key] = {**item, "bytes": library.guide(key).stat().st_size}
    lock = {"catalog": library.VERSION, "guides": locks, "files": files(root, names)}
    save(root / "visual-lock.json", lock)
    return ["visual-lock.json", *sorted(names)]


def schedule(run):
    from .assets import voice_file
    from .sound import voice_offsets
    from .workflow import edits

    root = run.root
    questions = [row for row in edits(root, "scene.plan") if "question" in row]
    scenes = read(root, "techniques")
    identity = read(root, "identity")
    lock = read(root, "visual-lock")
    story = plan.film(root)
    offsets = voice_offsets(root)
    by_id = {s["id"]: i for i, s in enumerate(scenes)}
    for sid in ordered(scenes):
        i = by_id[sid]
        scene = scenes[i]
        section_audio = []
        for section in story["sections"]:
            if intersects(scene, section):
                take = str(voice_file(root, section).relative_to(root))
                section_audio.append(
                    {
                        "section": section,
                        "file": take,
                        "sha256": run.products["voice.record"][take],
                        "offset": offsets.get(section["id"], 0),
                    }
                )
        guides = {k: lock["guides"][k] for k in scene["guides"]}
        for key, guide in guides.items():
            path = local(library.CACHE / guide["commit"], guide["path"])
            require(checksum(path) == guide["sha256"], f"Stale guide {key}")
        assets = {k: identity["assets"][k] for k in scene["assets"]}
        names = {a["file"] for a in assets.values()} | referenced_files(root, scene)
        # The global plan has already passed its gate. Bind this receipt only to its slice.
        needs = [name + ".scene" for name in scene["needs"]]
        inputs = {
            "scene": scene,
            "frames": round(scene["end"] * 24) - round(scene["start"] * 24),
            "first_frame": round(scene["start"] * 24),
            "fps": 24,
            "size": [1920, 1080],
            "narration": section_audio,
            "film": {k: story[k] for k in ("title", "audience", "illustration_style")},
            "research": {"path": "research.md", "sha256": checksum(root / "research.md")},
            "identity": {k: identity[k] for k in ("revision", "principles", "permissions")},
            "tokens": {k: identity["tokens"][k] for k in scene["tokens"]},
            "assets": assets,
            "sources": {k: lock["files"][k] for k in names},
            "guides": guides,
            "check": library.INDEX["techniques"][scene["technique"]]["check"],
            "previous_exit": scenes[i - 1]["exit"] if i else None,
            "next_entry": scenes[i + 1]["entry"] if i + 1 < len(scenes) else None,
            "references": {n: run.answers[n]["clip"] for n in needs if n in run.done},
        }
        replies = [
            {**row, "resolution": run.answers["scene.plan"]["resolutions"][row["request"]]}
            for row in questions
            if row["shot"] == sid
        ]
        if replies:
            inputs["clarifications"] = replies
        run.task(
            sid + ".scene",
            OWNER,
            "Own design, code, assets, render and inspection. Work in the task folder. "
            "Run take, inspect the frames and play review.mp4 with narration. "
            "Record the take fingerprint and observations. See docs/astra.md.",
            needs,
            kind="scene",
            inputs=inputs,
            form={
                "decision": "pending",
                "take": "",
                "clip": "",
                "watched": False,
                "heard": False,
                "synchronized": False,
                "playback_method": "",
                "observations": [],
                "entry": "",
                "exit": "",
                "source": "",
                "license": "",
                "guides": {k: {"read": False, "applied": ""} for k in guides},
                "fix": "",
                "retest": "",
            },
        )


def shot_rows(run):
    rows = []
    for scene in read(run.root, "techniques"):
        answer = run.answers[scene["id"] + ".scene"]
        rows.append(
            {
                "id": scene["id"],
                "offset": 0,
                "file": answer["clip"],
                "source": answer["source"],
                "license": answer["license"],
                "review": answer["take"],
            }
        )
    return rows


def picture(run):
    scenes = read(run.root, "techniques")
    needs = [s["id"] + ".scene" for s in scenes]
    run.task(
        "picture",
        DIRECTOR,
        "Run python -m studio picture PROJECT to assemble accepted takes.",
        ["scene.plan", *needs],
        inputs={"shots": shot_rows(run)},
        outputs=["shots.json", "out/Picture.mp4", "viewing/music.json", "out/picture.json"],
    )
    if run.ready:
        return
    run.review(
        "picture.review",
        DIRECTOR,
        ["picture"],
        [*needs, "scene.plan"],
        ["out/Picture.mp4"],
        {s["id"]: [s["start"], s["end"]] for s in scenes},
        video=True,
        audio=True,
        reference={
            "tests": {s["id"]: s["acceptance"] for s in scenes},
            "boundaries": {n: {k: run.answers[n][k] for k in ("entry", "exit")} for n in needs},
        },
    )


def picture_signature(root):
    return digest(
        [
            read(root, "shots"),
            checksum(root / "out/Picture.mp4"),
            checksum(root / "out/picture-voice.wav"),
            read(root, "locks/techniques"),
        ]
    )
