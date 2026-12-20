"""One writer per film. The queue validates work, SQLite remembers dispatch and revisions."""

import fcntl
import json
import os
import sqlite3
from contextlib import contextmanager
from tempfile import NamedTemporaryFile

from studio.plan import require

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, revision INTEGER NOT NULL,
 role TEXT NOT NULL, phase TEXT NOT NULL, stage TEXT NOT NULL, shot TEXT,
 title TEXT NOT NULL, task TEXT, label TEXT, state TEXT NOT NULL,
 actor TEXT, source TEXT, note TEXT DEFAULT '', present INTEGER NOT NULL DEFAULT 1,
 created TEXT DEFAULT CURRENT_TIMESTAMP, updated TEXT DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(name,revision)
);
CREATE INDEX IF NOT EXISTS by_task ON jobs(task);
CREATE INDEX IF NOT EXISTS by_label ON jobs(label);
CREATE TABLE IF NOT EXISTS needs(
 job INTEGER REFERENCES jobs, parent INTEGER REFERENCES jobs,
 PRIMARY KEY(job,parent), CHECK(job<>parent)
);
CREATE TABLE IF NOT EXISTS events(
 id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP, job INTEGER REFERENCES jobs,
 action TEXT NOT NULL, detail TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS files(
 job INTEGER REFERENCES jobs, path TEXT, stored TEXT, PRIMARY KEY(job,path)
);
CREATE TABLE IF NOT EXISTS calls(
 id INTEGER PRIMARY KEY, job INTEGER NOT NULL REFERENCES jobs, item TEXT NOT NULL,
 state TEXT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS settings(name TEXT PRIMARY KEY, value INTEGER NOT NULL);
INSERT OR IGNORE INTO settings VALUES('parallel', 3), ('launches', -1), ('paid', -1), ('tokens', -1);
CREATE TABLE IF NOT EXISTS usage(job INTEGER PRIMARY KEY REFERENCES jobs, tokens INTEGER CHECK(tokens>=0));
"""
RUNTIME_SCHEMA = """
CREATE TABLE IF NOT EXISTS executions(
 job INTEGER PRIMARY KEY REFERENCES jobs, attempt INTEGER NOT NULL,
 phase TEXT NOT NULL, pid INTEGER, hostname TEXT NOT NULL,
 started INTEGER NOT NULL DEFAULT (unixepoch()), heartbeat INTEGER,
 activity INTEGER, last_event TEXT, items INTEGER NOT NULL DEFAULT 0,
 events INTEGER NOT NULL DEFAULT 0, changed INTEGER NOT NULL DEFAULT 0,
 exit_code INTEGER, detail TEXT NOT NULL DEFAULT ''
);
PRAGMA user_version=2;
"""
ACTIVE = ("reserved", "running", "submitting")


def location(root):
    return root / "orchestration" / "studio.sqlite"


def managed(root):
    return location(root).is_file() or (location(root).parent / "checkpoint.sqlite").exists()


def rows(db, sql, *values):
    return [dict(r) for r in db.execute(sql, values)]


def one(db, sql, *values):
    return next(iter(rows(db, sql, *values)), None)


def job(db, number):
    record = one(db, "SELECT * FROM jobs WHERE id=?", number)
    require(record, f"No assignment {number}")
    return record


def log(db, number, action, detail=""):
    db.execute("INSERT INTO events(job,action,detail) VALUES(?,?,?)", (number, action, detail))


def move(db, number, before, state, note=""):
    item = job(db, number)
    require(item["state"] in before, f"Assignment {number} is {item['state']}. Run resume.")
    db.execute(
        "UPDATE jobs SET state=?,note=?,updated=CURRENT_TIMESTAMP WHERE id=?", (state, note, number)
    )
    log(db, number, state, note)


def atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def snapshot(db, target):
    temp = target.with_suffix(".tmp")
    temp.unlink(missing_ok=True)
    copy = sqlite3.connect(temp)
    try:
        db.backup(copy)
        require(copy.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Checkpoint failed")
    finally:
        copy.close()
    os.replace(temp, target)


def commit(db, root):
    db.commit()
    snapshot(db, location(root).parent / "checkpoint.sqlite")
    # A portable activity feed derived from the committed database.
    atomic(
        location(root).parent / "events.jsonl",
        "".join(
            json.dumps(dict(row), ensure_ascii=False) + "\n"
            for row in db.execute("SELECT * FROM events ORDER BY id")
        ),
    )
    db.execute("BEGIN IMMEDIATE")


@contextmanager
def session(root, *, checkpoint=True):
    path = location(root)
    require(
        (root / "workflow/brief.json").is_file(), "Run studio init or enable on this project first."
    )
    path.parent.mkdir(exist_ok=True)
    require(path.exists() or not managed(root), "Database missing. Restore the checkpoint first.")
    lock = (path.parent / "coordinator.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX)
    db = sqlite3.connect(path, timeout=60)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        require(version in (0, 1, 2), "This studio needs a newer version of ProofCut.")
        if not version:
            require(
                not (path.parent / "checkpoint.sqlite").exists(),
                "Empty database. Restore the checkpoint first.",
            )
            db.executescript(SCHEMA)
        if version < 2:
            db.executescript(RUNTIME_SCHEMA)
        db.execute("BEGIN IMMEDIATE")
        yield db
        if db.total_changes:
            if checkpoint:
                commit(db, root)
            else:
                # Polling never changes the queue. Avoid copying the whole database per tick.
                db.commit()
    finally:
        db.close()
        lock.close()


def limits(db):
    return dict(db.execute("SELECT name,value FROM settings"))


def check_budget(db, name, used):
    cap = limits(db)[name]
    require(
        cap < 0 or used < cap,
        f"{name.capitalize()} limit reached ({cap}). Check usage before continuing.",
    )


def uncertain(db):
    return rows(db, "SELECT id, job, item FROM calls WHERE state='pending'")


@contextmanager
def paid(root, name, item):
    """Commit intent before network access. A killed process cannot silently repeat a request."""
    if not managed(root):
        yield
        return
    from . import runtime

    with session(root) as db:
        active = one(db, "SELECT id FROM jobs WHERE name=? AND present=1 AND state='running'", name)
        require(
            active
            and runtime.status(root, active["id"], runtime.execution(db, active["id"]))
            == "running",
            "Start the assigned worker before generating media.",
        )
        require(
            not one(db, "SELECT id FROM calls WHERE item=? AND state='pending'", item),
            f"{item} has an unresolved provider request. Check the provider before using resolve.",
        )
        check_budget(db, "paid", db.execute("SELECT COUNT(*) FROM calls").fetchone()[0])
        number = active["id"]
        request = db.execute(
            "INSERT INTO calls(job,item,state) VALUES(?,?,'pending')", (number, item)
        ).lastrowid
        log(db, number, "requested", item)
    try:
        yield
    except Exception as exc:
        from studio.assets import ProviderError, QuotaExhausted

        if isinstance(exc, QuotaExhausted) or (
            isinstance(exc, ProviderError) and exc.status in (400, 401, 403, 429)
        ):
            resolve(root, request, "declined", "Provider declined the request")
        raise
    else:
        resolve(root, request, "saved", "Output saved")


def resolve(root, request, state, note):
    require(note.strip(), "Record how the provider outcome was checked.")
    with session(root) as db:
        row = one(db, "SELECT * FROM calls WHERE id=? AND state='pending'", request)
        require(row, "Unknown or previously reconciled request")
        db.execute("UPDATE calls SET state=? WHERE id=?", (state, request))
        log(db, row["job"], state, row["item"] + " — " + note)
