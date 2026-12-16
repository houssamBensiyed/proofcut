"""Deterministic, recipe-specific agent profiles."""

import argparse
import json
import re
import tomllib
import unicodedata
from pathlib import Path

from . import recipes
from .direction import CATALOG

ROOT = Path(__file__).resolve().parent.parent
PHASES = ("planner", "worker", "reviewer")
GUIDANCE = {
    "motion": "Specify timing, easing, trajectories and anchors; play through entrances and exits for jitter.",
    "source": "Specify source, trim points, attribution and aspect ratio; play edits for mismatches.",
    "interview": "Specify framing, sync, continuity and cut points; play dialogue for jumps.",
    "evidence": "Specify provenance, legibility, scale and duration; play to verify claims and readability.",
    "spatial": "Specify coordinate system, depth, perspective and scale; play camera moves for clipping.",
    "music": "Specify instrumentation, tempo, levels and transitions; listen for masking and abrupt cuts. Use OpenGameArt.org only for music and sound effects.",
    "sfx": "Specify source, timing, levels and spatial placement; listen for sync and clipping. Use OpenGameArt.org only for music and sound effects.",
    "mix": "Specify gain, pan, dynamics and loudness; listen across transitions for masking and clipping.",
    "speech": "Specify voice, pronunciation, pacing and levels; listen for intelligibility and sync.",
    "art": "Specify generation or reference edit, composition, palette, preservation constraints and native precision; inspect rendered changes for unintended alterations.",
    "type": "Specify font, size, alignment, contrast and safe margins; play at delivery size for legibility.",
    "camera": "Specify framing, focal length, path and timing; play for clipping and discontinuity.",
    "look": "Specify color, exposure, contrast and matching references; play for flicker and inconsistent shots.",
    "story": "Specify narrative intent, ordering and cue timing; play for clarity and continuity.",
    "join": "Specify transition duration, alignment and audio continuity; play across both sides for jumps.",
    "layout": "Specify hierarchy, positions, margins and scaling; inspect playback for collisions and cropping.",
    "edit": "Specify in/out points, pacing and continuity; play every cut for sync and visual jumps.",
}


def role(key, phase):
    if key not in recipes.BOOK or phase not in PHASES:
        raise ValueError("Unknown technique or phase")
    slug = unicodedata.normalize("NFKD", key[1]).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "_", slug).strip("_")
    return f"t{key[0].lower()}_{slug}_{phase}"


def path(key, phase):
    return f".codex/agents/techniques/{key[0]}/{role(key, phase)}.toml"


def profile(key, phase):
    name = role(key, phase)
    recipe = recipes.BOOK[key]
    deps = "\n".join(
        f"- {group}: {', '.join(leaves)}" for group, leaves in recipe["dependencies"].items()
    )
    steps = "\n".join(f"{i}. {step}" for i, step in enumerate(recipe["steps"], 1))
    duty = {
        "planner": "The scene director owns the sealed brief. Verify its scope and source details. Turn the assigned portion into an executable sequence with units, paths, exact frame ranges, holds and acceptance tests for every leaf and timed cue. Specify every decision. Leave Terra no creative discretion. For each visual component confirm the visual_methods in the brief. Choose image model generation (generate), reference editing (edit with preserve) or registered reuse for illustrations, native for measured geometry, data and text, and source for records. When a shot needs different artwork return an art_request before execution.",
        "worker": 'Apply the exact numbered steps in order without inventing or omitting decisions. Return real implementation files and rendered proof as assigned, with evidence for every leaf. Use only approved visual_methods and exact image prompts, reference edits and bindings. Never draw a substitute or choose a new asset. When blocked by missing instructions, use studio clarify PROJECT TASK_HASH "question" to ask Astra.',
        "reviewer": "In fresh context judge actual output, including the integrated output when assigned; code and worker proof cannot substitute for inspecting it. For video+audio reviews play the full synchronized picture with sound. Observe each dependency and cue independently and compare the director's reference. Inspect registered images and their integrated placement where applicable. Identify the exact defective area and time, parameterized repair and observable retest.",
    }[phase]
    guidance = GUIDANCE[recipe["route"]]
    if phase != "planner":
        guidance = guidance.replace("Specify ", "Check the approved ")
    instructions = (
        f"Work in fresh context from job.json and write answer.json; do not assume specific fields. "
        f"Do not simulate reviews or change creative scope. {duty}\n\n"
        f"Technique: {recipes.label(key)}\nDependencies and leaves:\n{deps}\n"
        f"Steps:\n{steps}\nPlayback: {recipe['check']}\nRepair: {recipe['repair']}\n"
        f"Craft guidance: {guidance}"
    )
    return {
        "name": name,
        "model": "gpt-6.1-terra" if phase == "worker" else "gpt-6.3-astra",
        "model_reasoning_effort": "medium",
        "description": f"{phase.title()} for {recipes.label(key)}",
        "developer_instructions": instructions,
    }


def route(key, phase):
    relative = path(key, phase)
    try:
        with (ROOT / relative).open("rb") as handle:
            actual = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"Invalid profile {relative}") from exc
    expected = profile(key, phase)
    if actual != expected:
        raise ValueError(f"Profile mismatch: {relative}")
    return {
        "model": expected["model"],
        "effort": expected["model_reasoning_effort"],
        "profile": relative,
    }


def content(data):
    parts = []
    for key, value in data.items():
        if key == "developer_instructions":
            escaped = value.replace("\\", "\\\\").replace('"', '\\"')
            parts.append(f'{key} = """\n{escaped}"""\n')
        else:
            parts.append(f"{key} = {json.dumps(value, ensure_ascii=True)}\n")
    return "".join(parts)


def coverage():
    lines = ["# Technique coverage", ""]
    for code, category in CATALOG.items():
        lines += [f"## {code} — {category['name']}", ""]
        for group, techniques in category["groups"].items():
            lines += [f"### {group}", ""]
            for technique in techniques:
                key = (code, technique)
                r = recipes.BOOK[key]
                lines += [f"#### {technique}", "", "Specialists", ""]
                lines += [f"- [{technique} {p}](../{path(key, p)})" for p in PHASES]
                lines += ["", "Dependencies", ""]
                lines += [f"- **{g}** — {', '.join(v)}" for g, v in r["dependencies"].items()]
                lines += ["", "Steps", ""]
                lines += [f"{i}. {step}" for i, step in enumerate(r["steps"], 1)]
                lines += ["", "Playback review", "", r["check"], "", "Repair", "", r["repair"], ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = {path(k, p): content(profile(k, p)) for k in recipes.BOOK for p in PHASES}
    if len(expected) != len(recipes.BOOK) * len(PHASES):
        raise ValueError("Duplicate profile names")
    expected["docs/technique-coverage.md"] = coverage()
    directory = ROOT / ".codex/agents/techniques"
    stale = {
        str(p.relative_to(ROOT)) for p in directory.rglob("*") if p.is_file()
    } - expected.keys()
    if args.write:
        if stale:
            raise ValueError(f"Unexpected catalog files: {sorted(stale)}")
        for file, text in expected.items():
            target = ROOT / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf8")
    else:
        bad = [
            file
            for file, text in expected.items()
            if not (ROOT / file).is_file() or (ROOT / file).read_text(encoding="utf8") != text
        ]
        if bad or stale:
            raise ValueError(f"Stale or missing catalog files: {bad + sorted(stale)}")
        for key in recipes.BOOK:
            for phase in PHASES:
                route(key, phase)


if __name__ == "__main__":
    main()
