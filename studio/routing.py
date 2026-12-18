"""Read Codex profiles and produce compact, approved handoffs without calling a model."""

import tomllib
from pathlib import Path

from .plan import film, locked, read, require

VISUAL_ROLES = {"astra_orchestrator", "astra_scene"}
ASTRA_ROLES = VISUAL_ROLES | {
    "production_director",
    "editorial_reviewer",
    "story_editor",
    "export_planner",
    "music_selection_reviewer",
    "sfx_selection_reviewer",
    "music_director",
    "music_reviewer",
    "sfx_director",
    "sfx_reviewer",
}
SUPPORT_ROLES = {"researcher", "narrator", "finishing_editor", "music_marker", "sfx_marker"}
WORKERS = {"gpt-6.1-terra"}


def profiles(directory=None):
    directory = directory or Path(__file__).resolve().parents[1] / ".codex/agents"
    routes = {}
    for path in sorted(directory.rglob("*.toml")):
        profile = tomllib.loads(path.read_text(encoding="utf8"))
        role = path.stem
        require(
            path.parent == directory and role in ASTRA_ROLES | SUPPORT_ROLES,
            f"Unregistered profile {path}",
        )
        model = profile.get("model")
        effort = profile.get("model_reasoning_effort")
        expected = "gpt-6.3-astra" if role in ASTRA_ROLES else "gpt-6.1-terra"
        require(
            role == profile["name"]
            and model == expected
            and effort in (("high",) if role in VISUAL_ROLES else ("low", "medium"))
            and profile["developer_instructions"].strip(),
            f"Invalid model or effort for {role}. Expected {expected}.",
        )
        routes[role] = {"model": model, "effort": effort}
    missing = (ASTRA_ROLES | SUPPORT_ROLES) - routes.keys()
    require(not missing, f"Missing Codex profiles {sorted(missing)}")
    return routes


def dispatch(root, only=None):
    """One file per scene and one assignment per role, even for a long film."""
    from . import workflow

    require(
        workflow.enabled(root),
        "Run enable PROJECT before dispatch. Legacy briefs are for inspection only.",
    )
    locked(root, "techniques")
    batches = {}
    for item in workflow.ready(root, only):
        if "task" in item:
            role = item["role"]
            batches.setdefault(
                role,
                {
                    "model": item["model"],
                    "effort": item["effort"],
                    "profile": item["profile"],
                    "briefs": [],
                    "spawns": [],
                },
            )["briefs"].append(item["folder"] + "/job.json")
            batches[role]["spawns"].append(item["spawn"])
    return batches


def legacy_briefs(root, only=None):
    """Read an old project's approved shot specifications without issuing work."""
    locked(root, "techniques")
    sections = {s["id"]: s for s in film(root)["sections"]}
    scenes = read(root, "techniques")
    if only:
        require(set(only) <= {s["id"] for s in scenes}, "Unknown shot in dispatch")
    version = read(root, "locks/techniques")["signature"]
    briefs = {}
    for scene in scenes:
        sid = scene["id"]
        if only and sid not in only:
            continue
        start = round(scene["start"] * 24)
        count = round(scene["end"] * 24) - start
        brief = {
            "approval": version,
            "section": sections[scene["section"]],
            "scene": scene,
            "frames": count,
            "cue_frames": [
                min(count - 1, max(0, round(choice["at"] * 24) - start))
                for choice in scene["choices"]
            ],
            "deliver": f"shots/{sid}.mp4",
        }
        if scene.get("renderer") == "cinema":
            brief["render"] = {
                "guide": "docs/cinema.md",
                "recipe": f"shots/{sid}."
                + ("motion.json" if scene["mode"] == "2d" else "scene.json"),
                "proof": ["python", "-m", "studio", "render", str(root), sid, "--proof"],
                "encode": ["python", "-m", "studio", "render", str(root), sid],
            }
        briefs[sid] = brief
    return briefs
