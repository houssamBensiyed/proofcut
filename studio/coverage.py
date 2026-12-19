"""Cheap documentary checks on a proposed edit, before making its assets."""

from collections import Counter

from . import direction, recipes
from .plan import read, require

LONG_FORM = 120
MAX_GRAPHICS_SHARE = 0.80
MAX_GRAPHICS_RUN = 90


def sequence(scenes):
    """Measure primary screen time once. A modifier or a new label cannot buy variety."""
    require(scenes, "Supply the proposed shots in techniques.json first")
    seconds = Counter()
    modes = Counter()
    durations = Counter()
    choices = []
    runs = []
    for s in scenes:
        host, _ = recipes.layers(s)
        duration = s["end"] - s["start"]
        seconds[host] += duration
        modes[s["mode"]] += duration
        durations[round(duration * 24)] += duration
        group = direction.INDEX[host]
        graphic = s["mode"] == "2d" and (
            host[0] == "04" or recipes.BOOK[host]["route"] in {"motion", "type", "layout"}
        )
        if graphic:
            if not runs or runs[-1]["end"] != s["start"]:
                runs.append({"start": s["start"], "first": s["id"]})
            runs[-1].update(last=s["id"], end=s["end"])
        choices.append(
            {
                "id": s["id"],
                "start": s["start"],
                "end": s["end"],
                "primary": recipes.label(host),
                "category": direction.CATALOG[host[0]]["name"],
                "group": group,
                "mode": s["mode"],
                "cues": [{"at": c["at"], "technique": c["technique"]} for c in s["choices"]],
            }
        )
    total = sum(seconds.values())
    require(total > 0, "Empty screen time")
    graphics = sum(r["end"] - r["start"] for r in runs)
    longest = max(runs, key=lambda r: r["end"] - r["start"], default=None)
    warnings = []
    blockers = []
    if total >= LONG_FORM:
        if graphics >= total * MAX_GRAPHICS_SHARE:
            blockers.append(
                f"2D graphics lead {graphics:g} of {total:g} seconds. Recut around the "
                "people, places, records or physical events that support the story. "
                "A photo in a diagram or a change of label is still the same treatment."
            )
        if longest and longest["end"] - longest["start"] >= MAX_GRAPHICS_RUN:
            warnings.append(
                f"{longest['first']} through {longest['last']} stay in explanatory graphics "
                f"from {longest['start']:g}s to {longest['end']:g}s. Inspect the transition."
            )
        if len(scenes) >= 4 and max(durations.values()) >= total * 0.8:
            warnings.append("Uniform shot lengths. Check cuts against changes in the story.")
        if all(len(s["choices"]) == 1 for s in scenes):
            warnings.append("Only one named cue per scene. Check for long unplanned holds.")
    return {
        "seconds": total,
        "by_mode": dict(modes),
        "graphics_seconds": graphics,
        "primary_seconds": {recipes.label(k): v for k, v in seconds.items()},
        "longest_graphics_run": longest,
        "blockers": blockers,
        "warnings": warnings,
        "timeline": choices,
    }


def report(root):
    result = sequence(read(root, "techniques"))
    brief = root / "workflow/brief.json"
    if brief.exists() and (constraint := read(root, "workflow/brief").get("visual_constraint")):
        direction.details({"brief": constraint}, "Explicit visual constraint", "brief")
        result["brief_constraint"] = constraint
        result["warnings"].extend(result["blockers"])
        result["blockers"] = []
    return result


def check(root):
    if (root / "workflow/brief.json").exists():
        plan = report(root)
        require(not plan["blockers"], " ".join(plan["blockers"] + plan["warnings"]))


def leads(root, story):
    """A source-backed visual premise in the script, before the first voice call."""
    if story["target_seconds"] < LONG_FORM:
        return
    research = (root / "research.md").read_text(encoding="utf8").casefold()
    actions = set()
    for section in story["sections"]:
        lead = section.get("visual_lead")
        sid = section["id"]
        direction.details(lead, sid + " visual_lead", "subject", "reference", "action")
        require(
            lead["reference"].strip().casefold() in research,
            f"{sid} visual_lead.reference must quote a locator in research.md",
        )
        action = " ".join(lead["action"].casefold().split())
        require(action not in actions, f"{sid} repeats another section's visual action")
        actions.add(action)


def sequence_checks(scenes):
    if scenes[-1]["end"] < LONG_FORM:
        return {}
    return {
        "evidence": "Which source changes what viewers can infer, and where?",
        "repetition": "Which stretch is most repetitive? Defend its duration or return the shot.",
        "transition": "What do viewers learn at a cut between two different treatments?",
    }
