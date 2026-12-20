"""Readable production report. It never schedules work or creates approvals."""

import json
from importlib.resources import files
from pathlib import Path

from studio import assignments, coverage, dependencies, recipes, specialists
from studio.plan import read

from . import runtime
from .queue import STAGES, readable
from .store import ACTIVE, atomic, limits, rows, uncertain


def details(root, rec):
    directory = root / "orchestration/jobs" / str(rec["id"])
    data = {}
    if (directory / "review.json").exists():
        data = read(directory, "review")
    elif (directory / "submitted.json").exists():
        data = read(directory, "submitted")
    elif rec["task"] and rec["actor"] and rec["state"] in ("approved", "returned", "done"):
        folder = root / "workflow/tasks" / rec["task"]
        if (folder / "result.json").exists():
            data = read(folder, "result")["answer"]
    notes = []
    for key in (
        "questions",
        "sources",
        "method",
        "acceptance",
        "sequence",
        "constraints",
        "proof",
        "evidence",
        "checks",
        "items",
        "scenes",
        "selection",
        "fix",
        "retest",
    ):
        value = data.get(key)
        if not value:
            continue
        if isinstance(value, str):
            notes.append([key.capitalize(), value])
        elif isinstance(value, dict):
            for k, v in value.items():
                if isinstance(v, dict):
                    v = (
                        v.get("observation")
                        or v.get("evidence")
                        or v.get("fix")
                        or v.get("decision")
                    )
                if isinstance(v, str) and v.strip():
                    notes.append([k, v])
    return [[readable(k), readable(v)] for k, v in notes]


def breakdown(root, run):
    if not run.direction_approved:
        return []
    sections = {s["id"]: s for s in read(root, "film")["sections"]}
    scenes = []
    for n, s in enumerate(read(root, "techniques"), 1):
        shape = dependencies.resolve(s)
        selection = []
        for key in recipes.keys(s):
            cues = [c["at"] for c in s["choices"] if (c["category"], c["technique"]) == key]
            selection.append(
                {
                    "name": key[1],
                    "cues": cues,
                    "steps": list(recipes.BOOK[key]["steps"]),
                    "team": [specialists.role(key, p) for p in specialists.PHASES],
                }
            )
        scenes.append(
            {
                "id": s["id"],
                "name": s.get("screen_title")
                or sections[s["section"]].get("chapter")
                or f"Scene {n}",
                "start": s["start"],
                "end": s["end"],
                "primary": s["technique"],
                "choices": selection,
                "branches": [b.replace("_", " ") for b in shape if b != "techniques"],
            }
        )
    return scenes


def publish(root, db, run, issues, masters):
    scenes = breakdown(root, run)
    requests = uncertain(db)
    records = rows(db, "SELECT * FROM jobs ORDER BY id")
    links = {}
    for r in rows(db, "SELECT * FROM needs"):
        links.setdefault(r["job"], []).append(r["parent"])
    outputs = {}
    for r in rows(db, "SELECT job,path,stored FROM files"):
        outputs.setdefault(r["job"], []).append(
            {"name": readable(Path(r["path"]).name), "path": r["stored"]}
        )
    executions = {e["job"]: e for e in rows(db, "SELECT * FROM executions")}
    jobs = []
    for rec in records:
        row = {
            k: rec[k]
            for k in (
                "id",
                "revision",
                "phase",
                "title",
                "stage",
                "shot",
                "state",
                "present",
                "updated",
            )
        }
        row["active"] = rec["state"] in ACTIVE
        observation = executions.get(rec["id"])
        if observation:
            row["progress"] = {
                k: observation[k]
                for k in (
                    "attempt",
                    "pid",
                    "started",
                    "heartbeat",
                    "activity",
                    "last_event",
                    "items",
                    "events",
                    "changed",
                    "exit_code",
                    "detail",
                )
            }
            row["progress"]["thread"] = rec["actor"]
        if row["active"]:
            row["state"] = runtime.status(root, rec["id"], observation)
        team = assignments.catalog().get(rec["role"])
        row.update(
            role=(team[0][1] + " " + team[1]) if team else rec["role"].replace("_", " "),
            specialist=rec["role"],
            note=readable(rec["note"]),
            needs=links.get(rec["id"], []),
            files=outputs.get(rec["id"], []),
            notes=details(root, rec),
        )
        jobs.append(row)
    ready = [r for r in jobs if r["state"] == "ready" and r["present"]]
    live = [r for r in jobs if r["active"]]
    stages = [r["stage"] for r in live + ready]
    stage = stages[0] if stages else "Delivery"
    if (
        stage == "Scenes"
        and run.direction_approved
        and "pilot.review" not in run.done
        and scenes
        and scenes[-1]["end"] >= 120
        and len(scenes) > 1
    ):
        stage = "Opening"
    if (
        not run.direction_approved
        and stage == "Scene direction"
        and (root / "techniques.json").exists()
    ):
        try:
            if read(root, "techniques"):
                issues.extend(coverage.report(root)["blockers"])
        except (ValueError, KeyError, TypeError):
            pass
    usage = {
        "launches": sum(bool(r["actor"]) for r in records),
        "reported": db.execute("SELECT count(*) FROM usage").fetchone()[0],
        "tokens": db.execute("SELECT sum(tokens) FROM usage").fetchone()[0],
        "paid": db.execute("SELECT count(*) FROM calls").fetchone()[0],
    }
    caps = limits(db)
    for name in ("launches", "tokens", "paid"):
        if caps[name] >= 0 and (usage[name] or 0) >= caps[name]:
            issues.append(f"{name.capitalize()} limit reached ({caps[name]})")
    title = read(root, "workflow/brief")["title"]
    videos = [
        p
        for p in ("Film.mp4", "Effects.mp4", "Scored.mp4", "Picture.mp4", "Pilot.mp4")
        if (root / "out" / p).is_file()
    ]
    data = {
        "title": title,
        "stage": stage,
        "stages": STAGES,
        "cleared": run.direction_approved,
        "scenes": scenes,
        "jobs": jobs,
        "issues": list(dict.fromkeys(issues)),
        "requests": requests,
        "masters": masters,
        "usage": usage,
        "limits": caps,
        "videos": videos,
        "tracker": (root / "out/Tracker.html").is_file(),
    }
    template = files("orchestrator").joinpath("board.html").read_text()
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    atomic(root / "Studio.html", template.replace("@@PRODUCTION@@", payload))
    summary = "Delivery verified" if masters else stage
    md = [f"# {title}", "", f"**{summary}**", "", *data["issues"], "", "## Current assignments", ""]
    for r in live + ready:
        md.append(f"- {r['id']} · {r['title']} · {r['phase']} · {r['state']}")
        if progress := r.get("progress"):
            md.append(
                f"  - Attempt {progress['attempt']}, {progress['items']} completed CLI items, "
                f"{progress['changed']} changed files. {progress['detail']}"
            )
    for r in requests:
        md.append(f"- Check provider request {r['id']} for {r['item']} before retrying.")
    md.extend(["", "## Approved scene direction", ""])
    if not scenes:
        md.append("Waiting for independent approval of the film plan.")
    for s in scenes:
        md.append(f"- {s['name']} · " + ", ".join(c["name"] for c in s["choices"]))
    md.extend(["", "## Assignment history", ""])
    for r in jobs:
        status = (
            r["state"]
            if r["present"] or r["state"] not in ("done", "approved")
            else "previous version"
        )
        md.append(
            f"- {r['id']} · {r['stage']} · {r['title']} · {r['role']} · {status} {r['note']}".rstrip()
        )
    atomic(root / "STATUS.md", "\n".join(md) + "\n")

    def short(r):
        return {
            k: r[k] for k in ("id", "title", "phase", "state", "revision", "progress") if k in r
        }

    return {
        "stage": summary,
        "direction_approved": run.direction_approved,
        "ready": [short(r) for r in ready[:10]],
        "total_ready": len(ready),
        "in_progress": [short(r) for r in live],
        "check": issues,
        "pending_requests": requests,
        "usage": usage,
        "masters": masters,
        "board": "Studio.html",
    }
