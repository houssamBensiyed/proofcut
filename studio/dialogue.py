"""Keep verified recorded speech in the voice stem through picture, auditions and export."""

from . import recipes
from .direction import details
from .plan import local, number, read, require
from .spotting import checksum


def sources(root, scene):
    """Pin standalone recordings. Interview clips are already pinned by the visual jobs."""
    sid = scene["id"]
    keys = recipes.keys(scene) if "guides" not in scene else []
    recordings = {k for k in keys if recipes.BOOK[k]["route"] == "interview"}
    spoken = {k for k in keys if recipes.BOOK[k]["route"] == "speech" and k[1] != "Voice-over"}
    cues = scene.get("speech", [])
    require(isinstance(cues, list), f"{sid} speech must be an ordered list")
    if recordings and not cues:
        details(scene, sid, "source_mute_reason")
    require(not spoken or cues, f"{sid} needs a verified speech excerpt")
    previous = scene["start"]
    references = {}
    for cue in cues:
        require(isinstance(cue, dict), f"{sid} needs a speech cue object")
        require(
            all(number(cue.get(k)) for k in ("start", "end", "offset", "trim_db")),
            f"{sid} give speech timing, source offset and trim_db",
        )
        require(
            previous <= cue["start"] < cue["end"] <= scene["end"]
            and cue["offset"] >= 0
            and abs(cue["trim_db"]) <= 3,
            f"{sid} invalid speech placement or trim",
        )
        if "overlap_reason" in cue:
            details(cue, sid, "overlap_reason")
        previous = cue["end"]
        require(
            ("file" in cue) != ("clip" in cue), f"{sid} choose a recording file or interview clip"
        )
        if "file" in cue:
            details(cue, sid, "file", "source")
            references[cue["file"]] = checksum(local(root, cue["file"]))
        else:
            require(
                tuple(cue["clip"]) in recordings,
                f"{sid} select an interview technique on this shot",
            )
    return references


def place(root, stem, start, takes):
    from .sound import excerpt, frames, gain, measure

    for scene in read(root, "techniques"):
        for cue in scene.get("speech", []):
            a, b = frames(cue["start"], cue["end"])
            left, right = max(a, start), min(b, start + len(stem))
            if right <= left:
                continue
            require(
                all(y <= a or x >= b for x, y in takes)
                or ("guides" in scene and bool(cue.get("overlap_reason"))),
                f"{scene['id']} reserve a narration pause for recorded speech",
            )
            if "clip" in cue:
                key = tuple(cue["clip"])
                name = scene["id"] if key == recipes.layers(scene)[0] else recipes.token(scene, key)
                cue = {**cue, "file": f"shots/{name}.mp4"}
            sample = excerpt(root, {"id": scene["id"], **cue}).mean(axis=1)
            sample *= gain(-20 - measure(sample)["typical_dbfs"] + cue["trim_db"])
            stem[left - start : right - start] += sample[left - a : right - a]
