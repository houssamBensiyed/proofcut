"""Static, relocatable production backups. Restore only into a new folder."""

import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path

from studio.plan import require

from .store import location, session, snapshot, uncertain


def backup(root, dest):
    dest = dest.resolve()
    require(not dest.is_relative_to(root.resolve()), "Keep the backup outside the project.")
    with session(root) as db:
        require(
            not db.execute(
                "SELECT 1 FROM jobs WHERE state IN ('running','submitting','reserved')"
            ).fetchone()
            and not uncertain(db),
            "Finish or reconcile active work before moving this project.",
        )
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(dest, "x") as z:
            snap = Path(tmp) / "studio.sqlite"
            db.commit()
            snapshot(db, snap)
            z.write(snap, "orchestration/studio.sqlite")
            for f in root.rglob("*"):
                path = f.relative_to(root)
                if any(
                    p.startswith(".") or p in ("__pycache__", "node_modules") for p in path.parts
                ):
                    continue
                if (
                    f.is_symlink()
                    or not f.is_file()
                    or f.suffix.lower() in (".key", ".pem", ".zip", ".p12", ".env", ".lock")
                    or "credential" in f.name.lower()
                    or "secret" in f.name.lower()
                ):
                    continue
                if path.parts[0] == "orchestration" and (
                    f.name.startswith("studio.sqlite") or f.name == "checkpoint.sqlite"
                ):
                    continue
                z.write(
                    f,
                    str(path),
                    compress_type=zipfile.ZIP_DEFLATED
                    if f.suffix in (".json", ".md", ".html", ".jsonl")
                    else zipfile.ZIP_STORED,
                )


def restore(source, dest):
    require(not dest.exists(), "Restore into a new project directory.")
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp, zipfile.ZipFile(source) as z:
        for name in z.namelist():
            p = Path(name)
            require(not p.is_absolute() and ".." not in p.parts, "Unsafe path in archive")
        require(
            "orchestration/studio.sqlite" in z.namelist() and "workflow/brief.json" in z.namelist(),
            "Incomplete production archive",
        )
        z.extractall(tmp)
        db = sqlite3.connect(location(Path(tmp)))
        try:
            require(db.execute("pragma integrity_check").fetchone()[0] == "ok", "Damaged archive")
        finally:
            db.close()
        Path(tmp).rename(dest)


def recover(root):
    """Offline recovery. Retain the damaged files for inspection."""
    import fcntl

    path = location(root)
    checkpoint = path.parent / "checkpoint.sqlite"
    require(checkpoint.is_file(), "No saved checkpoint")
    with (path.parent / "coordinator.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db = sqlite3.connect(checkpoint)
        try:
            require(
                db.execute("pragma integrity_check").fetchone()[0] == "ok", "Damaged checkpoint"
            )
        finally:
            db.close()
        saved = Path(tempfile.mkdtemp(prefix="previous-", dir=path.parent))
        for old in path.parent.glob("studio.sqlite*"):
            old.rename(saved / old.name)
        shutil.copyfile(checkpoint, path)
