"""Validate queue transitions independently of the process supervisor."""

from studio import delegation, direction, review, workflow
from studio.plan import read, require, save

from . import handoff, runtime
from .queue import archive, decision, discover, inspect_issues
from .store import ACTIVE, check_budget, commit, job, move, one, rows, session, uncertain


def claim(root, number=None):
    with session(root) as db:
        run, waiting, audit = discover(root, db)
        issues = inspect_issues(db, audit)
        require(not issues, " ".join(issues))
        require(not uncertain(db), "Resolve outstanding provider requests before more launches.")
        choices = [n for n in waiting if job(db, n)["state"] == "ready"]
        if number is None and choices:
            number = choices[0]
        require(number in choices, "Assignment unavailable. Run resume to see what is ready.")
        spec, entry = waiting[number]
        rec = job(db, number)
        if rec["stage"] in ("Scenes", "Opening", "Picture", "Music", "Effects", "Delivery"):
            require(run.direction_approved, "Independent scene direction review is still pending.")
        busy = db.execute(
            "SELECT count(*) FROM jobs WHERE state IN ('reserved','running','submitting')"
        ).fetchone()[0]
        check_budget(db, "parallel", busy)
        check_budget(
            db,
            "launches",
            db.execute(
                "SELECT count(*) FROM jobs WHERE actor IS NOT NULL OR state='reserved'"
            ).fetchone()[0],
        )
        check_budget(
            db, "tokens", db.execute("SELECT coalesce(sum(tokens),0) FROM usage").fetchone()[0]
        )
        request = handoff.prepare(root, number, spec, entry)
        runtime.reserve(db, rec)
        move(db, number, ("ready",), "reserved")
        return {"number": number, "assignment": rec["title"], "spawn": request}


def _started(root, number, actor, process, source="host_id"):
    """Only called for a thread.started event on the monitor's private stdout pipe."""
    with session(root) as db:
        runtime.require_monitor(root, db, number, process)
        _, waiting, _ = discover(root, db)
        row = job(db, number)
        require(
            row["state"] == "reserved" and number in waiting,
            "Only a current reservation can start.",
        )
        require(
            not one(db, "SELECT id FROM jobs WHERE actor=?", actor),
            "A fresh agent is required for each launch.",
        )
        entry = waiting[number][1]
        delegation.launched(
            root, row["label"], actor, source, launch_name=handoff.label(number, entry)
        )
        db.execute("UPDATE jobs SET actor=?,source=? WHERE id=?", (actor, source, number))
        db.execute(
            "UPDATE executions SET phase='running', heartbeat=unixepoch() WHERE job=?", (number,)
        )
        move(db, number, ("reserved",), "running")
        save(
            handoff.directory(root, number) / "identity.json",
            {
                "context": actor,
                "context_source": source,
                "model": entry["model"],
                "role": row["role"],
                "model_source": "requested",
            },
        )


def external_result(root, rec, run, folder):
    """Commands change the native queue before they return. Validate the product of that change."""
    spec = read(folder, "job")
    action = spec["action"]
    role = rec["role"]
    if role.endswith("_reviewer"):
        if role == direction.REVIEWER:
            directory, packet = direction.current(root)
            report = read(directory, "review")
            decisions = [s["decision"] for s in report["scenes"].values()]
            require(
                decisions and all(x in ("approve", "revise") for x in decisions),
                "Finish every direction decision.",
            )
            fixes = [s["fix"] for s in report["scenes"].values() if s["decision"] == "revise"]
        else:
            directory, packet = review.current(root)
            team = next(k for k, v in review.ROLES.items() if v[0] == role)
            report = read(directory, team)
            gaps, issues = review.evaluate(team, report, packet)
            require(not gaps, "Unfinished final review. Check the playback form.")
            fixes = [i["fix"] for i in issues]
        require(
            str(directory.relative_to(root)) == spec["inputs"]["folder"],
            "The screening changed. Reopen the current version.",
        )
        require(
            report.get("agent", {}).get("context") == rec["actor"],
            "The independent reviewer must match the recorded launch.",
        )
        save(folder / "review.json", report)
        return ("returned", " ".join(fixes)) if fixes else ("done", "Submitted for verification")
    if action.startswith("Run scene-review"):
        directory, packet = direction.current(root)
        require(packet["inputs"] == direction.snapshot(root), "The scene plan has changed.")
    elif action.startswith("Run seal"):
        directory, _ = direction.current(root)
        status = read(directory, "result")
        if status["status"] == "returned":
            return "returned", "Direction needs revision"
        require(run.direction_approved, "Direction has not passed independent review.")
        return "approved", "Independent direction review passed"
    elif action.startswith("Run pilot"):
        require(
            any(j.get("name") == "pilot.review" for j in run.ready),
            "The opening must be ready for review.",
        )
    elif action.startswith("Run verify"):
        state, _ = review.status(root)
        require(state in ("passed", "changes requested"), "No final verdict.")
        return (
            ("approved", "Final playback passed")
            if state == "passed"
            else ("returned", "Master repairs requested")
        )
    else:
        require(run.ready, "No follow-up assignment after the repair.")
    return "done", ""


def submit(root, number):
    with session(root) as db:
        rec = job(db, number)
        require(
            rec["state"] in ("running", "submitting"), "Start this assignment before submitting it."
        )
        require(
            not any(r["job"] == number for r in uncertain(db)),
            "Resolve the provider request first.",
        )
        runtime.require_stopped(root, db, number)
        runtime.completed(db, number)
        folder = handoff.directory(root, number)
        if (
            rec["state"] == "submitting"
            and rec["task"]
            and (root / "workflow/tasks" / rec["task"] / "result.json").exists()
        ):
            recover_submission(root, db, rec)
        else:
            run, waiting, _ = discover(root, db)
            if not rec["task"]:
                require(
                    number not in waiting,
                    "The assigned command or external review is still pending.",
                )
                state, note = external_result(root, rec, run, folder)
                move(db, number, ACTIVE, state, note)
            else:
                require(number in waiting, "Upstream changed. Do not submit this stale assignment.")
                spec, entry = waiting[number]
                answer = handoff.answer(root, rec, spec)
                native = workflow.attempt_path(root, spec)
                save(native / "answer.json", answer)
                if rec["state"] == "running":
                    move(db, number, ("running",), "submitting")
                    commit(db, root)
                try:
                    workflow.complete(root, rec["task"], launch_name=handoff.label(number, entry))
                except (ValueError, KeyError, TypeError, OSError) as exc:
                    move(db, number, ("submitting",), "running", "Check failed: " + str(exc))
                    commit(db, root)
                    raise
                if "art_request" in answer:
                    move(
                        db,
                        number,
                        ("submitting",),
                        "returned",
                        "Artwork requested from scene direction",
                    )
                else:
                    recover_submission(root, db, rec)
        commit(db, root)
    return resume(root)


def recover_submission(root, db, rec):
    """Finish the narrow crash window after native validation but before the board was updated."""
    from studio.plan import digest

    runtime.completed(db, rec["id"])
    folder = root / "workflow/tasks" / rec["task"]
    result = read(folder, "result")
    answer = result["answer"]
    require(
        result["task"] == rec["task"]
        and result["receipt"] == digest([rec["task"], answer, result["files"]])
        and answer["agent"]["context"] == rec["actor"],
        "Unexpected submission. Check the original launch.",
    )
    active, history, _ = delegation.history(root)
    if result["receipt"] not in history:
        require(
            active.get(rec["label"], {}).get("context") == rec["actor"],
            "Missing launch for the saved result.",
        )
        delegation.append(
            root,
            "completed",
            task_name=rec["label"],
            task=rec["task"],
            name=rec["name"],
            role=rec["role"],
            context=rec["actor"],
            receipt=result["receipt"],
        )
    archive(root, db, rec["id"], result)
    state, note = decision(answer)
    save(handoff.directory(root, rec["id"]) / "submitted.json", answer)
    move(db, rec["id"], ("submitting",), state, note)


def release(root, number, reason):
    """Explicit reconciliation only. A reservation never times out into duplicate work."""
    require(reason.strip(), "Describe the host check and why it is safe to release.")
    with session(root) as db:
        rec = job(db, number)
        require(
            not any(r["job"] == number for r in uncertain(db)),
            "Check the outstanding provider request first.",
        )
        runtime.require_stopped(root, db, number)
        require(rec["state"] in ("running", "reserved"), "Only live assignments can be released.")
        require(
            rec["task"] or rec["present"], "Submit the changed external command before continuing."
        )
        active, _, _ = delegation.history(root)
        if rec["label"] in active:
            delegation.append(
                root, "superseded", task_name=rec["label"], role=rec["role"], name=rec["name"]
            )
        move(db, number, ("running", "reserved"), "released", reason)
    return resume(root)


def task_for(root, number):
    with session(root) as db:
        rec = job(db, number)
        require(rec["state"] == "running" and rec["task"], "Start the current worker first.")
        return rec["task"]


def return_work(root, number, reason, *, clarify=False, dependency=None):
    with session(root) as db:
        rec = job(db, number)
        require(rec["state"] == "running" and rec["task"], "Only an active worker can return work.")
        require(
            not any(r["job"] == number for r in uncertain(db)), "Check the provider request first."
        )
        if runtime.owned(root, number):
            # A worker can request a return, but cannot free its own slot while still writing.
            save(
                handoff.directory(root, number) / "return.json",
                {
                    "reason": reason,
                    "clarify": clarify,
                    "dependency": dependency,
                },
            )
            return {"return_requested": number}
        runtime.require_stopped(root, db, number)
        if clarify:
            workflow.clarify(root, rec["task"], reason, dependency)
        else:
            workflow.fail(root, rec["task"], reason)
        move(db, number, ("running",), "returned" if clarify else "failed", reason)
    return resume(root)


def resume(root, *, deliver=False):
    return snapshot(root, deliver=deliver)[0]


def snapshot(root, *, deliver=False):
    """Revalidate the queue once and retain the read-only plan for progress refreshes."""
    from .board import publish

    with session(root) as db:
        for rec in rows(db, "SELECT * FROM jobs WHERE state='submitting'"):
            if (
                runtime.execution(db, rec["id"])
                and (root / "workflow/tasks" / rec["task"] / "result.json").is_file()
            ):
                recover_submission(root, db, rec)
        run, _waiting, audit = discover(root, db)
        issues = inspect_issues(db, audit)
        masters = []
        active = rows(db, "SELECT id FROM jobs WHERE state IN ('reserved','running','submitting')")
        for row in active:
            number = row["id"]
            info = runtime.execution(db, number)
            state = runtime.status(root, number, info)
            if state not in ("launching", "running"):
                detail = info["detail"] if info else "Legacy launch has no process evidence."
                issues.append(f"Assignment {number} · {state}. {detail or 'Run orchestrator run.'}")
        if not active and not run.ready and not issues and not uncertain(db):
            try:
                masters = list(review.delivery(root)["masters"])
            except (ValueError, KeyError, OSError) as exc:
                issues.append(str(exc))
        if deliver:
            require(masters, "Delivery blocked. Finish the queue, provider checks and screenings.")
        info = publish(root, db, run, issues, masters)
    return info, run
