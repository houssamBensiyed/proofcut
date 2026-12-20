"""Run and inspect a local production."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from studio.plan import require

from . import backup, engine, runtime
from .store import job, log, resolve, session


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m orchestrator")
    sub = p.add_subparsers(dest="action", required=True)
    for name in (
        "init",
        "next",
        "resume",
        "audit",
        "delivery",
        "run",
        "claim",
        "start",
        "submit",
        "fail",
        "clarify",
        "release",
        "resolve",
        "limits",
        "usage",
        "backup",
        "restore",
        "recover",
    ):
        cmd = sub.add_parser(name)
        cmd.add_argument("project", type=Path)
        if name == "init":
            cmd.add_argument("--topic", required=True)
            cmd.add_argument("--minutes", type=float, default=20)
            cmd.add_argument("--visual-constraint")
        if name in ("start", "submit", "release", "fail", "clarify", "resolve", "usage"):
            cmd.add_argument("number", type=int)
        if name == "run":
            cmd.add_argument("--once", action="store_true", help="One assignment including retries")
            cmd.add_argument(
                "--idle-timeout", type=int, default=900, help="Seconds without activity"
            )
            cmd.add_argument("--retries", type=int, default=1, help="Automatic retries, 0 to 5")
        if name == "claim":
            cmd.add_argument("number", type=int, nargs="?")
        if name == "start":
            cmd.add_argument("context")
            cmd.add_argument("--source", choices=("host_id", "task_name"), default="host_id")
        if name == "clarify":
            cmd.add_argument("--dependency")
        if name == "resolve":
            cmd.add_argument("result", choices=("saved", "declined", "retry-authorized"))
        if name in ("fail", "release", "resolve", "clarify"):
            cmd.add_argument("reason")
        if name == "usage":
            cmd.add_argument("tokens", type=int)
        if name == "limits":
            for k in ("launches", "paid", "tokens", "parallel"):
                cmd.add_argument("--" + k, type=int)
        if name in ("backup", "restore"):
            cmd.add_argument("archive", type=Path)
    a = p.parse_args(argv)
    root = a.project.resolve()
    op = a.action
    try:
        output = None
        if op == "init":
            from studio.__main__ import init

            init(root, a)
            return
        if op == "run":
            from .supervisor import run

            output = run(root, once=a.once, timeout=a.idle_timeout, retries=a.retries)
        elif op in ("claim", "start"):
            raise ValueError(
                "Manual launches are disabled. Use python -m orchestrator run PROJECT."
            )
        elif op == "submit":
            output = engine.submit(root, a.number)
        elif op == "release":
            output = engine.release(root, a.number, a.reason)
        elif op in ("fail", "clarify"):
            output = engine.return_work(
                root,
                a.number,
                a.reason,
                clarify=op == "clarify",
                dependency=getattr(a, "dependency", None),
            )
        elif op == "resolve":
            resolve(root, a.number, a.result, a.reason)
        elif op == "usage":
            with session(root) as db:
                require(not runtime.execution(db, a.number), "Monitored usage comes from the CLI.")
                require(
                    a.tokens >= 0 and job(db, a.number)["actor"],
                    "Provide the actual total for a launched assignment.",
                )
                db.execute("INSERT OR REPLACE INTO usage VALUES(?,?)", (a.number, a.tokens))
                log(db, a.number, "usage", str(a.tokens))
        elif op == "limits":
            with session(root) as db:
                for k in ("launches", "paid", "tokens", "parallel"):
                    value = getattr(a, k)
                    if value is not None:
                        require(value > 0 if k == "parallel" else value >= -1, "Invalid limit")
                        db.execute("UPDATE settings SET value=? WHERE name=?", (value, k))
                        log(db, None, "limit", f"{k} {value}")
        elif op == "backup":
            backup.backup(root, a.archive)
            print(a.archive)
            return
        elif op == "restore":
            backup.restore(a.archive, root)
        elif op == "recover":
            backup.recover(root)
        if output is None:
            output = engine.resume(root, deliver=op == "delivery")
        print(json.dumps(output, indent=2, ensure_ascii=False))
        if op in ("audit", "run") and (output["check"] or output["pending_requests"]):
            sys.exit(1)
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error) as e:
        sys.exit(f"ProofCut: {e}")


if __name__ == "__main__":
    main()
