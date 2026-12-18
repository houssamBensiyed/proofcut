"""Bind each Three.js clip to the exact set, textures, light rig, camera and runner."""

import json
import sys
from pathlib import Path

from .assets import layer_index
from .plan import digest, local, locked, read, require
from .spotting import checksum


def reject_wipes(value):
    """A 3D renderer cannot mask a scene, object, camera or light track."""
    if isinstance(value, dict):
        require(not {"wipe", "wipes"}.intersection(value), "Unsupported 3D wipe")
        for child in value.values():
            reject_wipes(child)
    elif isinstance(value, list):
        for child in value:
            reject_wipes(child)


def inputs(root, scene):
    sid = scene["id"]
    base = "shots/" + sid
    spec = read(root, base + ".scene")
    if scene.get("renderer"):
        require(
            scene["renderer"] == spec.get("renderer", "standard"),
            "Renderer differs from approved direction",
        )
    if spec.get("renderer") == "cinema":
        from .cinema.engine import signature as cinema_signature

        return cinema_signature(root, scene), {}
    require("standard" in scene.get("renderers", ["standard"]), "Standard outside assignment")
    reject_wipes(spec)
    for suffix in (".camera", ".lights"):
        reject_wipes(read(root, base + suffix))
    files = {base + suffix for suffix in (".camera.json", ".lights.json", ".scene.json")}
    if spec.get("file"):
        files.add(spec["file"])
    textures = {}
    if spec.get("textures"):
        layers = layer_index(root, sid)
        for mesh, key in spec["textures"].items():
            entry = layers.get(key)
            require(entry and not entry["reference_only"], f"{sid} needs texture {key}")
            textures[mesh] = entry["file"]
            files.add(entry["file"])
    checkout = Path(__file__).resolve().parents[1]
    runtime = [
        "package-lock.json",
        "tools/render-three.mjs",
        "tools/three-rig.mjs",
        "tools/three-scene.mjs",
        "tools/three-set.mjs",
    ]
    signature = digest(
        {
            "shot": [sid, scene["start"], scene["end"], scene["disclosure"]],
            "files": {name: checksum(local(root, name)) for name in files},
            "runtime": {name: checksum(checkout / name) for name in runtime},
            "textures": textures,
        }
    )
    return signature, textures


def fresh(root, sid, signature):
    clip = local(root, f"shots/{sid}.mp4")
    receipt = f"shots/{sid}.render"
    if not (root / (receipt + ".json")).exists() or not clip.is_file():
        return False
    record = read(root, receipt)
    return record.get("signature") == signature and record.get("clip") == checksum(clip)


def verify(root, scene, shot):
    sid = scene["id"]
    require(
        shot["file"] == f"shots/{sid}.mp4"
        and shot["offset"] == 0
        and fresh(root, sid, inputs(root, scene)[0]),
        f"Missing or stale Three.js render for {sid}. Run npm run render:3d -- PROJECT {sid}",
    )


def preflight(root, sid):
    locked(root, "techniques")
    from .workflow import render_ready

    render_ready(root, sid)
    scene = next(
        (s for s in read(root, "techniques") if s["id"] == sid and s["mode"] == "3d"), None
    )
    require(scene, "Choose a 3D shot")
    signature, textures = inputs(root, scene)
    return {"signature": signature, "textures": textures, "cached": fresh(root, sid, signature)}


if __name__ == "__main__":
    try:
        print(json.dumps(preflight(Path(sys.argv[1]), sys.argv[2])))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"studio: {exc}")
