"""Fixed production recipes. A technique is identified by both category and name."""

import json
from importlib.resources import files

from .direction import CATALOG, INDEX, specific, visual
from .plan import digest, require

LAYERS = {"motion", "source", "interview", "evidence", "spatial"}
AUDIO = {"music", "sfx", "mix", "speech"}
ROUTES = LAYERS | AUDIO | {"art", "type", "camera", "look", "story", "join", "layout", "edit"}


def load():
    result = {}
    for code in CATALOG:
        section = files("studio").joinpath("recipes", code + ".json")
        for name, recipe in json.loads(section.read_text(encoding="utf8")).items():
            key = (code, name)
            require(
                recipe["route"] in ROUTES and type(recipe["complex"]) is bool, f"Bad route {key}"
            )
            require(not recipe["complex"] or recipe["route"] in LAYERS, f"Invalid component {key}")
            for group, leaves in recipe["dependencies"].items():
                require(
                    specific(group)
                    and len(set(leaves)) == len(leaves) >= 2
                    and all(map(specific, leaves)),
                    f"Bad branch {key}",
                )
            require(
                len(recipe["dependencies"]) >= 3
                and len(set(recipe["steps"])) >= 3
                and all(map(specific, [*recipe["steps"], recipe["check"], recipe["repair"]])),
                f"Incomplete recipe {key}",
            )
            result[key] = recipe
    require(result.keys() == INDEX.keys(), "The pyramid and technique recipes disagree")
    return result


BOOK = load()


def label(key):
    return f"{key[0]} / {INDEX[key]} / {key[1]}"


def keys(scene):
    # Keep narration order. Repeated cues share assets and retain all their timestamps.
    return list(dict.fromkeys((c["category"], c["technique"]) for c in scene["choices"]))


def form(key):
    recipe = BOOK[key]
    return {
        "dependencies": {
            name: dict.fromkeys(leaves, "") for name, leaves in recipe["dependencies"].items()
        },
        "implementation": {f"{index}. {step}": "" for index, step in enumerate(recipe["steps"], 1)},
        "playback": {recipe["check"]: ""},
        "repair": {recipe["repair"]: ""},
    }


def layers(scene):
    """Only independent visual sources get their own timelines. Modifiers stay in context."""
    selected = keys(scene)
    candidates = [
        k
        for k in selected
        if k[1] == scene["technique"] and visual(k) and scene.get("primary_category", k[0]) == k[0]
    ]
    require(
        len(candidates) == 1,
        f"{scene['id']} specify primary_category for the selected primary technique",
    )
    host = candidates[0]
    inserts = [k for k in selected if k != host and BOOK[k]["route"] in LAYERS]
    return host, inserts


def token(scene, key):
    return "L" + digest([scene["id"], key])[:16]


def branch(scene, plan, key):
    recipe = BOOK[key]
    return {
        "key": list(key),
        "technique": label(key),
        "route": recipe["route"],
        "complex": recipe["complex"],
        "cues": [c for c in scene["choices"] if (c["category"], c["technique"]) == key],
        **plan["techniques"][label(key)],
    }


def branches(scene, plan, keys):
    return [branch(scene, plan, k) for k in keys]


def tests(work):
    return {w["technique"]: {"check": w["playback"], "on_failure": w["repair"]} for w in work}
