"""Project the validated ProofCut queue into a durable list of actual assignments."""

import json
import re
import shutil

from studio import assignments, delegation, workflow
from studio.plan import local, read, require
from studio.spotting import checksum

from .store import log, move, one, rows

STAGES = (
    "Research",
    "Script",
    "Narration",
    "Scene direction",
    "Opening",
    "Scenes",
    "Picture",
    "Music",
    "Effects",
    "Delivery",
)
PREFIX = dict(
    zip(
        (
            "research",
            "script",
            "voice",
            "scene",
            "pilot",
            "shots",
            "picture",
            "music",
            "sfx",
            "export",
        ),
        STAGES,
    )
)
TITLES = {
    "research.plan": "Plan the research",
    "research.collect": "Collect sources",
    "research.review": "Check the sources",
    "script.write": "Write the script",
    "script.review": "Review the script",
    "voice.record": "Record narration",
    "voice.review": "Listen to narration",
    "scene.plan": "Direct the whole film",
    "pilot.review": "Screen the narrated opening",
    "picture": "Assemble picture",
    "export": "Export the masters",
    "style": "Shared visual style",
}
COMMANDS = {
    "Run scene-review": "Prepare the direction review",
    "Listen to the takes": "Review the whole scene plan",
    "Run seal": "Check direction approval",
    "Repair each": "Revise scene direction",
    "Run pilot": "Assemble the narrated opening",
    "Run verify": "Verify the final cut",
    "Review the actual master": "Screen the final cut",
    "Route exact": "Assign master corrections",
}


def readable(text):
    return re.sub(
        r"(?i)(?:0x)?\b[0-9a-f]{12,}\b|0x[0-9a-f]{10,}|(?<=[_-])[0-9a-f]{12,}", "version", str(text)
    )


def title(name):
    if name in TITLES:
        return TITLES[name]
    name = re.sub(r"(part|insert)_[0-9a-f]{12,}", r"\1", name)
    return readable(name.replace(".", " ").replace("_", " ")).capitalize()


def command(entry):
    action = entry["action"]
    label = next((v for k, v in COMMANDS.items() if action.startswith(k)), action.split(".")[0])
    if action.startswith("Review the actual master"):
        label += " · " + entry["role"].removesuffix("_reviewer").replace("_", " ")
    stage = (
        "Opening"
        if action.startswith("Run pilot")
        else (
            "Delivery"
            if action.startswith(
                ("Run verify", "Review the actual master", "Route exact", "Report the stale")
            )
            else "Scene direction"
        )
    )
    return label, stage


def add(db, spec, label, task, state, *, actor=None, note=""):
    if spec["kind"] == "command":
        caption, stage = command(spec)
        name = "command." + caption
        shot = None
    else:
        name = spec["name"]
        head = name.split(".")[0]
        stage = PREFIX.get(head, "Scenes")
        shot = head if stage == "Scenes" and head != "style" else None
        caption = title(name)
    role = spec["role"]
    phase = (
        "Review"
        if role.endswith("_reviewer")
        else ("Plan" if assignments.expected(role) == assignments.ASTRA else "Build")
    )
    if role in assignments.catalog():
        key, _ = assignments.catalog()[role]
        caption = key[1] + " · " + caption
    revision = db.execute("SELECT COUNT(*)+1 FROM jobs WHERE name=?", (name,)).fetchone()[0]
    number = db.execute(
        """INSERT INTO jobs(name,revision,role,phase,stage,shot,title,task,label,state,actor,note)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        (name, revision, role, phase, stage, shot, caption, task, label, state, actor, note),
    ).lastrowid
    log(db, number, state, note)
    return number


def archive(root, db, number, result):
    # Copy each submitted output before a later revision can overwrite the working file.
    for path, expected in result["files"].items():
        src = local(root, path)
        require(checksum(src) == expected, f"{path} changed during submission")
        dest = local(root, f"orchestration/jobs/{number}/outputs/{path}")
        dest.parent.mkdir(exist_ok=True, parents=True)
        if not dest.exists() or checksum(dest) != expected:
            tmp = dest.with_suffix(dest.suffix + ".partial")
            shutil.copyfile(src, tmp)
            require(checksum(tmp) == expected, f"Output changed while saving {path}")
            tmp.replace(dest)
        db.execute(
            "INSERT OR REPLACE INTO files VALUES(?,?,?)",
            (number, path, str(dest.relative_to(root))),
        )


def decision(answer):
    if answer.get("decision") == "revise":
        return (
            "returned",
            f"{title(answer['target'])} — {answer['fix']} Check again: {answer['retest']}",
        )
    if answer.get("decision") == "approve":
        return "approved", ""
    return "done", ""


def bind(db, number, spec, accepted):
    """Keep direct links to the inspection that released an input and to film-level direction."""
    upstream = [accepted[key] for key in spec.get("upstream", {}) if key in accepted]
    if not upstream and "scene.plan" in accepted:
        rec = one(db, "SELECT stage FROM jobs WHERE id=?", number)
        if rec["stage"] in ("Scenes", "Opening", "Scene direction"):
            previous = one(
                db,
                """SELECT id FROM jobs WHERE id<? AND id>=? AND stage='Scene direction'
                      AND state NOT IN ('failed','released','superseded') ORDER BY id DESC LIMIT 1""",
                number,
                accepted["scene.plan"],
            )
            upstream.append(previous["id"] if previous else accepted["scene.plan"])
        elif rec["stage"] == "Delivery" and "export" in accepted:
            upstream.append(accepted["export"])
    for parent in upstream:
        db.execute("INSERT OR IGNORE INTO needs VALUES(?,?)", (number, parent))


def discover(root, db):
    """A draft never expands into scene assignments. Only Run.direction can unlock visuals."""
    import_history(root, db)
    run = workflow.Run(root)
    run.run()
    entries = workflow.describe_ready(root, run)
    audit = delegation.snapshot(root, run, entries)
    active, history, _ = delegation.history(root)
    current = set()
    accepted = {}
    waiting = {}
    # run.products includes workers awaiting inspection. Their completion is not an approval.
    for name in run.products:
        spec = run.visited[name]
        task = run.ids[name]
        prev = one(
            db,
            "SELECT * FROM jobs WHERE task=? AND state IN ('done','approved','submitting') ORDER BY id DESC LIMIT 1",
            task,
        )
        if prev and prev["state"] != "submitting":
            number = prev["id"]
        else:
            result = read(root / "workflow/tasks" / task, "result")
            answer = result["answer"]
            actor = answer["agent"]["context"]
            state, note = decision(answer)
            if prev:
                number = prev["id"]
                require(prev["actor"] == actor, "Returned answer belongs to a different launch")
                require(
                    result["receipt"] in history,
                    "Submission interrupted. Reconcile the launch before resuming.",
                )
                archive(root, db, number, result)
                move(db, number, ("submitting",), state, note)
            else:
                event = history.get(result["receipt"], {})
                number = add(
                    db,
                    spec,
                    event.get("task_name"),
                    task,
                    state,
                    actor=actor,
                    note="From the existing project",
                )
                for path in result["files"]:
                    db.execute("INSERT INTO files VALUES(?,?,NULL)", (number, path))
            bind(db, number, spec, accepted)
        current.add(number)
        accepted[name] = number
        if name.endswith(".inspect"):
            accepted[name.removesuffix(".inspect")] = number
    for spec, entry in zip(run.ready, entries, strict=True):
        label = entry["spawn"]["task_name"]
        task = entry.get("task")
        earlier = one(
            db,
            """SELECT * FROM jobs WHERE label=? AND state IN
            ('ready','reserved','running','submitting') ORDER BY id DESC LIMIT 1""",
            label,
        )
        if earlier:
            number = earlier["id"]
        else:
            actor = active[label].get("context")
            number = add(db, spec, label, task, "running" if actor else "ready", actor=actor)
            if actor:
                log(
                    db,
                    number,
                    "imported",
                    "Check this previously launched assignment before continuing.",
                )
            bind(db, number, spec, accepted)
        current.add(number)
        waiting[number] = (spec, entry)
    for rec in rows(db, "SELECT id,present,task,state FROM jobs"):
        number = rec["id"]
        value = int(
            number in current or (rec["task"] is None and rec["state"] in ("done", "approved"))
        )
        if value != rec["present"]:
            db.execute("UPDATE jobs SET present=? WHERE id=?", (value, number))
            if not value and rec["state"] == "ready":
                move(db, number, ("ready",), "superseded", "The queue changed before dispatch.")
            if not value and rec["state"] in ("done", "approved"):
                log(db, number, "inactive", "Inputs changed or an earlier review reopened.")
    return run, waiting, audit


def inspect_issues(db, audit):
    issues = []
    for key, label in [
        ("discrepancies", "Launch discrepancies"),
        ("unlogged_receipts", "Unlogged results"),
    ]:
        if audit[key]:
            issues.append(
                f"{label}: " + ", ".join(title(x.get("name", "assignment")) for x in audit[key][:6])
            )
    for row in rows(
        db, "SELECT * FROM jobs WHERE present=0 AND state IN ('reserved','running','submitting')"
    ):
        issues.append(
            f"Check assignment {row['id']} · {row['title']} before dispatching more work."
        )
    return issues


def import_history(root, db):
    """Bring earlier attempts into the board without treating old outcomes as current."""
    if one(db, "SELECT id FROM jobs LIMIT 1") or not delegation.journal(root).is_file():
        return
    opened = {}
    parents = {}
    for line in delegation.journal(root).read_text().splitlines():
        event = json.loads(line)
        label = event["task_name"]
        kind = event["event"]
        if kind == "ready":
            opened[label] = event
        elif kind == "launched" and label in opened:
            opened[label]["actor"] = event["context"]
        elif label in opened:
            original = opened.pop(label)
            task = original.get("task")
            spec = {"kind": "command", "role": original["role"], "action": original["name"]}
            result = None
            if task:
                folder = root / "workflow/tasks" / task
                if not (folder / "job.json").is_file():
                    continue
                spec = read(folder, "job")
                if kind == "completed" and (folder / "result.json").exists():
                    result = read(folder, "result")
            state, note = (
                decision(result["answer"])
                if result
                else ("failed" if kind == "failed" else "archived", "Historical record")
            )
            number = add(db, spec, label, task, state, actor=original.get("actor"), note=note)
            db.execute(
                "UPDATE jobs SET created=?,updated=?,present=0 WHERE id=?",
                (original["at"], event["at"], number),
            )
            bind(db, number, spec, parents)
            if result:
                parents[spec["name"]] = number
                for path in result["files"]:
                    db.execute("INSERT INTO files VALUES(?,?,NULL)", (number, path))
