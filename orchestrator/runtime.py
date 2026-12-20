"""Process ownership, durable observations and conservative restart checks (local POSIX)."""

import fcntl
import os
import socket
import time
from contextlib import contextmanager

from studio.plan import require

from .store import one

HEARTBEAT = 3
STALE = 30


def lock_path(root, number):
    return root / "orchestration" / f"worker-{number}.lock"


@contextmanager
def exclusive(path):
    """Locks are inherited by the monitor and CLI, not released on scheduler exit."""
    with path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield None
        else:
            yield lock
        # close only. LOCK_UN would drop an inherited lock in a surviving child.


def owned(root, number):
    with exclusive(lock_path(root, number)) as lock:
        return lock is None


def group_exists(pid):
    if not pid:
        return False
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def execution(db, number):
    return one(db, "SELECT * FROM executions WHERE job=?", number)


def reserve(db, row):
    # An explicit release or a successful assignment ends the previous retry chain.
    previous = one(
        db,
        """SELECT j.state,e.attempt FROM jobs j LEFT JOIN executions e ON j.id=e.job
           WHERE j.label=? AND j.id<? ORDER BY j.id DESC LIMIT 1""",
        row["label"],
        row["id"],
    )
    attempt = 1
    if previous and previous["state"] == "failed" and previous["attempt"]:
        attempt += previous["attempt"]
    db.execute(
        "INSERT INTO executions(job,attempt,phase,hostname) VALUES(?,?,'launching',?)",
        (row["id"], attempt, socket.gethostname()),
    )


def status(root, number, run):
    """Neither a stored PID nor a recent timestamp alone proves current activity."""
    if not run:
        return "unverified"
    if run["hostname"] != socket.gethostname():
        return "unknown"
    if owned(root, number):
        if time.time() - (run["heartbeat"] or run["started"]) > STALE:
            return "unknown"
        if run["phase"] == "running" and not group_exists(run["pid"]):
            return "unknown"
        return run["phase"]
    if group_exists(run["pid"]):
        return "unknown"
    if run["phase"] in ("launching", "running"):
        return "interrupted"
    return run["phase"]


def require_stopped(root, db, number):
    run = execution(db, number)
    if run:
        require(
            run["hostname"] == socket.gethostname()
            and not owned(root, number)
            and not group_exists(run["pid"]),
            f"Assignment {number} may still have a writer. Check the monitor and process group.",
        )
    return run


def completed(db, number):
    run = execution(db, number)
    require(
        run and run["phase"] == "exited" and run["exit_code"] == 0,
        "Submission needs a completed CLI turn and successful process exit. Run orchestrator run.",
    )


def require_monitor(root, db, number, process):
    run = execution(db, number)
    require(
        run and run["phase"] == "launching" and run["pid"] == process.pid and owned(root, number),
        "Only the Python monitor can register a thread for its own CLI process.",
    )
