"""Exercise real POSIX child processes and restart windows without contacting a provider."""

import io
import os
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from orchestrator import engine, runtime, store, supervisor
from orchestrator.__main__ import main
from studio.__main__ import init

CLI = r"""
import json, os, sys, time
from pathlib import Path
def send(kind, **extra):
    print(json.dumps(dict(type=kind, **extra)), flush=True)
args = sys.argv[1:]
assert args[:4] == ["exec", "--json", "--sandbox", "workspace-write"]
assert "--model" in args and "model_reasoning_effort" in " ".join(args)
folder = Path(args[-1].split("Read ")[1].split("/instructions.md")[0])
root = folder.parents[2]
mode = os.environ["FIXTURE_MODE"]
with (root/"attempts").open("a") as f:
    f.write(folder.name+"\n")
if mode == "early":
    sys.exit(19)
send("thread.started", thread_id="local-fixture-"+folder.name)
send("turn.started")
send("item.completed", item={"type":"agent_message", "text":"private fixture text"})
for _ in range(100):
    if (folder/"identity.json").is_file():
        break
    time.sleep(.05)
else:
    sys.exit(33)
if mode == "chatty":
    for _ in range(40):
        send("item.completed", item={"type":"agent_message", "text":"Working on it!"})
        time.sleep(.1)
if mode == "timeout":
    print('{"type":', end='', flush=True)
    time.sleep(30)
if mode == "wait":
    while not (root/"continue").exists():
        time.sleep(.05)
if mode == "failed":
    send("turn.failed")
    sys.exit(0)
if mode == "crash_once" and folder.name == "1":
    sys.exit(7)
if mode != "empty":
    path = folder/"answer.json"
    answer = json.loads(path.read_text())
    path.write_text(json.dumps({k:"Fixture research "+k for k in answer}))
if mode != "incomplete":
    send("turn.completed", usage={"input_tokens":7, "output_tokens":3, "cached_input_tokens":5})
if mode == "late":
    sys.exit(23)
"""


class Supervision(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        folder = Path(temp)
        self.root = folder / "production"
        with redirect_stdout(io.StringIO()):
            init(self.root, Namespace(topic="Runtime checks", minutes=3))
        cli = folder / "codex"
        cli.write_text(f"#!{sys.executable}\n" + CLI)
        cli.chmod(0o700)
        self.enterContext(patch.dict(os.environ, {"PATH": temp, "FIXTURE_MODE": "ok"}))

    def run_once(self, mode, *, retries=0, timeout=10):
        os.environ["FIXTURE_MODE"] = mode
        return supervisor.run(self.root, once=True, timeout=timeout, retries=retries)

    def test_unverified_launch_rejected_and_legacy_marked(self):
        with self.assertRaisesRegex(SystemExit, "Manual launches"):
            main(["start", str(self.root), "1", "invented-context"])
        with store.session(self.root) as db:
            self.assertEqual(store.job(db, 1)["state"], "ready")
            db.execute("UPDATE jobs SET state='running',actor='legacy' WHERE id=1")
        info = engine.resume(self.root)
        self.assertEqual(info["in_progress"][0]["state"], "unverified")
        self.assertTrue(info["check"])
        with self.assertRaisesRegex(ValueError, "completed CLI turn"):
            engine.submit(self.root, 1)
        with (
            self.assertRaisesRegex(ValueError, "assigned worker"),
            store.paid(self.root, "research.plan", "Unverified media request"),
        ):
            self.fail("Unverified worker reached provider")

    def test_success_records_real_process_and_counters(self):
        result = self.run_once("ok")
        self.assertEqual(result["ready"][0]["title"], "Collect sources")
        self.assertEqual(result["usage"]["tokens"], 10)
        with store.session(self.root) as db:
            run = runtime.execution(db, 1)
            self.assertGreater(run["pid"], 0)
            self.assertEqual(store.job(db, 1)["actor"], "local-fixture-1")
            self.assertEqual((run["items"], run["events"], run["changed"]), (1, 4, 1))
            self.assertEqual(run["exit_code"], 0)
        self.assertNotIn("private fixture text", (self.root / "Studio.html").read_text())

    def test_process_crash_retries_once_with_fresh_assignment(self):
        result = self.run_once("crash_once", retries=1)
        self.assertFalse(result["check"])
        self.assertEqual(result["ready"][0]["title"], "Collect sources")
        self.assertEqual((self.root / "attempts").read_text().splitlines(), ["1", "2"])
        with store.session(self.root) as db:
            self.assertEqual(store.job(db, 1)["state"], "failed")
            self.assertEqual(runtime.execution(db, 2)["attempt"], 2)

    def test_missing_turn_or_output_cannot_advance(self):
        for mode in ("early", "failed", "late", "incomplete", "empty"):
            with self.subTest(mode=mode):
                result = self.run_once(mode)
                self.assertEqual(result["in_progress"][0]["state"], "blocked")
                self.assertTrue(result["check"])
                self.assertEqual(result["stage"], "Research")
                engine.release(self.root, result["in_progress"][0]["id"], "Stopped fixture")
        self.assertEqual(len((self.root / "attempts").read_text().splitlines()), 5)

    def test_messages_alone_cannot_keep_assignment_alive(self):
        info = self.run_once("chatty", timeout=1)
        current = info["in_progress"][0]
        self.assertEqual(current["state"], "blocked")
        self.assertGreater(current["progress"]["items"], 1)
        self.assertIn("No tool activity", current["progress"]["detail"])

    def test_idle_timeout_stops_writer_and_caps_attempts(self):
        result = self.run_once("timeout", timeout=1, retries=1)
        current = result["in_progress"][0]
        self.assertEqual(current["state"], "blocked")
        self.assertEqual(current["progress"]["attempt"], 2)
        self.assertIn("No tool activity", current["progress"]["detail"])
        self.assertFalse(runtime.group_exists(current["progress"]["pid"]))
        self.run_once("timeout")
        self.assertEqual(len((self.root / "attempts").read_text().splitlines()), 2)

    def test_monitor_outlives_scheduler_and_cannot_be_duplicated(self):
        os.environ["FIXTURE_MODE"] = "wait"
        proc = supervisor.launch(self.root, 1, 15)
        try:
            for _ in range(100):
                with store.session(self.root) as db:
                    if runtime.execution(db, 1)["items"]:
                        break
                time.sleep(0.1)
            else:
                self.fail("Missing heartbeat progress")
            info = engine.resume(self.root)
            self.assertEqual(info["in_progress"][0]["state"], "running")
            with self.assertRaises(ValueError):
                engine.submit(self.root, 1)
            with self.assertRaises(ValueError):
                engine.release(self.root, 1, "Still alive")
            with self.assertRaises(ValueError):
                supervisor.launch(self.root, 1, 10)
            self.assertFalse(supervisor.reconcile(self.root, 1))
        finally:
            (self.root / "continue").touch()
            proc.wait(timeout=20)
        info = self.run_once("wait")
        self.assertEqual(info["ready"][0]["phase"], "Build")
        self.assertEqual((self.root / "attempts").read_text(), "1\n")

    def test_scheduler_kill_restart_observes_surviving_child(self):
        os.environ["FIXTURE_MODE"] = "wait"
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "orchestrator",
                "run",
                str(self.root),
                "--once",
                "--idle-timeout",
                "15",
            ],
            stdout=subprocess.DEVNULL,
        )
        try:
            for _ in range(100):
                if (self.root / "orchestration/jobs/1/identity.json").is_file():
                    break
                time.sleep(0.1)
            else:
                self.fail("Scheduler did not launch the fixture CLI")
            with self.assertRaisesRegex(ValueError, "already running"):
                supervisor.run(self.root, once=True)
            proc.send_signal(signal.SIGKILL)
            proc.wait(timeout=5)
            self.assertEqual(engine.resume(self.root)["in_progress"][0]["state"], "running")
        finally:
            (self.root / "continue").touch()
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        result = self.run_once("ok")
        self.assertEqual(result["ready"][0]["phase"], "Build")
        self.assertEqual((self.root / "attempts").read_text(), "1\n")

    def test_foreign_machine_cannot_retry_or_release(self):
        engine.claim(self.root, 1)
        with store.session(self.root) as db:
            db.execute("UPDATE executions SET hostname='some-other-host'")
        result = self.run_once("ok", retries=1)
        self.assertEqual(result["in_progress"][0]["state"], "unknown")
        self.assertFalse((self.root / "attempts").exists())
        with self.assertRaisesRegex(ValueError, "writer"):
            engine.release(self.root, 1, "Check host")

    def test_launch_budget_stops_scheduler_and_manual_usage_is_rejected(self):
        with store.session(self.root) as db:
            db.execute("UPDATE settings SET value=1 WHERE name='launches'")
        result = supervisor.run(self.root)
        self.assertEqual(result["usage"]["launches"], 1)
        self.assertEqual(result["ready"][0]["phase"], "Build")
        self.assertIn("limit", result["check"][0])
        with self.assertRaisesRegex(SystemExit, "Monitored usage"):
            main(["usage", str(self.root), "1", "0"])

    def test_closed_writer_without_monitor_receipt_requires_retry(self):
        # No terminal event survives a killed monitor. Recheck process ownership first.
        engine.claim(self.root, 1)
        with store.session(self.root) as db:
            db.execute("UPDATE executions SET pid=1,phase='running',heartbeat=1")
        with patch("orchestrator.runtime.group_exists", return_value=True):
            self.assertEqual(self.run_once("ok")["in_progress"][0]["state"], "unknown")
            self.assertFalse((self.root / "attempts").exists())
        with store.session(self.root) as db:
            db.execute("UPDATE executions SET pid=NULL")
        self.assertEqual(engine.resume(self.root)["in_progress"][0]["state"], "interrupted")
        result = self.run_once("ok", retries=1)
        self.assertEqual(result["ready"][0]["phase"], "Build")

    def test_lost_monitor_and_ambiguous_provider(self):
        engine.claim(self.root, 1)
        with store.session(self.root) as db:
            db.execute("INSERT INTO calls(job,item,state) VALUES(1,'example','pending')")
        result = self.run_once("ok", retries=1)
        self.assertTrue(result["pending_requests"])
        self.assertFalse((self.root / "attempts").exists())
        store.resolve(self.root, 1, "retry-authorized", "Checked test provider")
        result = self.run_once("ok", retries=1)
        self.assertEqual(result["ready"][0]["phase"], "Build")
        self.assertEqual((self.root / "attempts").read_text(), "2\n")

    def test_migrate_v1_without_losing_job_history(self):
        with sqlite3.connect(store.location(self.root)) as db:
            db.execute("DROP TABLE executions")
            db.execute("PRAGMA user_version=1")
        self.assertEqual(engine.resume(self.root)["ready"][0]["id"], 1)
        with store.session(self.root) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)
