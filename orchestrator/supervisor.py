"""Launch assigned specialists, reconcile durable monitor results and bound retries."""

import json
import subprocess
import sys
import time
from pathlib import Path

from studio import delegation
from studio.plan import read, require

from . import board, engine, handoff, runtime
from .store import ACTIVE, job, limits, log, move, one, rows, session, uncertain

ROOT = Path(__file__).resolve().parents[1]


def launch(root, number, timeout):
    with runtime.exclusive(runtime.lock_path(root, number)) as lock:
        require(lock is not None, "Assignment already has a monitor")
        packet = engine.claim(root, number)
        fd = lock.fileno()
        # The child owns the lock before this process closes its copy. A scheduler crash
        # cannot lose a running assignment or let another scheduler launch it twice.
        return subprocess.Popen(
            [
                sys.executable,
                "-m",
                "orchestrator.worker",
                str(root),
                str(number),
                str(fd),
                str(timeout),
                json.dumps(packet["spawn"]),
            ],
            cwd=ROOT,
            start_new_session=True,
            pass_fds=(fd,),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def failure(root, number, reason, retries):
    """Only retry stopped writers. Ambiguous effects require explicit reconciliation."""
    with session(root) as db:
        rec = job(db, number)
        if rec["state"] not in ACTIVE:
            return False
        run = runtime.require_stopped(root, db, number)
        if any(r["job"] == number for r in uncertain(db)):
            return False
        paid = one(db, "SELECT id FROM calls WHERE job=? AND state!='retry-authorized'", number)
        # A command that already changed its external review/queue must never be replayed.
        changed = not rec["present"] or rec["state"] == "submitting"
        if paid or changed or run["attempt"] > retries:
            if paid:
                reason += ". Check prior media requests before release"
            elif changed:
                reason += ". Queue changed. Reconcile the existing files before continuing"
            else:
                reason += ". Retry limit reached"
            db.execute(
                "UPDATE executions SET phase='blocked', detail=? WHERE job=?", (reason, number)
            )
            log(db, number, "blocked", reason)
            return False
        active, _, _ = delegation.history(root)
        if rec["label"] in active:
            delegation.append(
                root, "superseded", task_name=rec["label"], role=rec["role"], name=rec["name"]
            )
        db.execute("UPDATE executions SET phase='failed',detail=? WHERE job=?", (reason, number))
        move(db, number, ACTIVE, "failed", reason)
        return True


def reconcile(root, retries):
    """Return retry labels. Successful monitor exits still require normal file validation."""
    retry = set()
    with session(root) as db:
        pending = {r["job"] for r in uncertain(db)}
        records = rows(db, "SELECT * FROM jobs WHERE state IN ('reserved','running','submitting')")
        for rec in records:
            rec["run"] = runtime.execution(db, rec["id"])
    for rec in records:
        n, run = rec["id"], rec["run"]
        if not run or n in pending or runtime.owned(root, n):
            continue
        state = runtime.status(root, n, run)
        if state in ("unknown", "blocked"):
            continue
        if state == "exited":
            try:
                folder = handoff.directory(root, n)
                if (folder / "return.json").is_file():
                    request = read(folder, "return")
                    engine.return_work(
                        root,
                        n,
                        request["reason"],
                        clarify=request["clarify"],
                        dependency=request.get("dependency"),
                    )
                else:
                    engine.submit(root, n)
                continue
            except (ValueError, KeyError, TypeError, OSError) as exc:
                reason = f"Submission check failed: {exc}"
        else:
            reason = run["detail"] or "Monitor interrupted before recording a clean exit"
        if failure(root, n, reason, retries):
            retry.add(rec["label"])
    return retry


def wait_for_change(root, plan, info, children):
    """While waiting, refresh observations without rehashing the whole movie on every tick."""
    watching = {j["id"] for j in info["in_progress"] if j["state"] in ("launching", "running")}
    while watching:
        for _ in range(10):
            time.sleep(0.25)
            if any(p.poll() is not None for p in children):
                return
        with session(root) as db:
            update = board.publish(root, db, plan, list(info["check"]), [])
        active = {j["id"] for j in update["in_progress"] if j["state"] in ("launching", "running")}
        if active != watching or update["pending_requests"] != info["pending_requests"]:
            return


def run(root, *, once=False, timeout=900, retries=1):
    """One scheduler, many independent monitors. Never hold the database across a launch."""
    require(timeout >= 1 and 0 <= retries <= 5, "Use a positive timeout and 0–5 retries")
    require((root / "workflow/brief.json").is_file(), "Initialize the project first")
    folder = root / "orchestration"
    folder.mkdir(exist_ok=True)
    with runtime.exclusive(folder / "scheduler.lock") as scheduler:
        require(scheduler is not None, "A scheduler is already running for this production")
        children = []
        started = False
        retry_labels = set()
        while True:
            children = [p for p in children if p.poll() is None]
            info, plan = engine.snapshot(root)
            if info["in_progress"]:
                started = True
                if any(
                    r["state"] in ("exited", "failed", "interrupted") for r in info["in_progress"]
                ):
                    retry_labels.update(reconcile(root, retries))
                    info, plan = engine.snapshot(root)
            if info["masters"]:
                return info
            with session(root) as db:
                caps = limits(db)
                slots = caps["parallel"] - len(info["in_progress"])
                if caps["launches"] >= 0:
                    used = db.execute(
                        "SELECT count(*) FROM jobs WHERE actor IS NOT NULL OR state='reserved'"
                    ).fetchone()[0]
                    slots = min(slots, caps["launches"] - used)
                ready = rows(
                    db, "SELECT id,label FROM jobs WHERE state='ready' AND present=1 ORDER BY id"
                )
            if once:
                slots = min(1 - len(info["in_progress"]), slots)
                if started:
                    ready = [r for r in ready if r["label"] in retry_labels]
            if not info["check"] and not info["pending_requests"] and ready and slots > 0:
                for row in ready[:slots]:
                    children.append(launch(root, row["id"], timeout))
                    retry_labels.discard(row["label"])
                    started = True
                info, plan = engine.snapshot(root)
            live = [r for r in info["in_progress"] if r["state"] in ("launching", "running")]
            if not live and not children:
                pending = {p["job"] for p in info["pending_requests"]}
                if any(
                    j["state"] in ("exited", "failed", "interrupted") and j["id"] not in pending
                    for j in info["in_progress"]
                ):
                    continue  # Monitor closed between the snapshot and the lock check.
                return info
            if live:
                wait_for_change(root, plan, info, children)
            else:
                time.sleep(0.25)
