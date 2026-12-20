"""One independent monitor per CLI process. Never persist prompts, output or reasoning."""

import json
import os
import selectors
import signal
import subprocess
import sys
import time
from pathlib import Path

from studio.plan import local, read, require

from . import engine, handoff, runtime
from .store import job, log, session

ROOT = Path(__file__).resolve().parents[1]


def command(root, spawn):
    args = [
        "codex",
        "exec",
        "--json",
        "--sandbox",
        "workspace-write",
        "--model",
        spawn["model"],
        "-c",
        "model_reasoning_effort=" + json.dumps(spawn["reasoning_effort"]),
    ]
    if not root.is_relative_to(ROOT):
        args.extend(["--add-dir", str(root)])
    return [*args, spawn["message"]]


def stamp(path):
    try:
        st = path.stat()
        return st.st_size, st.st_mtime_ns
    except FileNotFoundError:
        return None


class Observation:
    def __init__(self, root, number):
        self.root, self.number = root, number
        folder = handoff.directory(root, number)
        spec = read(folder, "job")
        self.outputs = [folder / "answer.json"]
        self.outputs.extend(local(root, name) for name in spec.get("outputs", ()))
        if spec["kind"] == "command" and spec["role"].endswith("_reviewer"):
            from studio import direction, review

            role = spec["role"]
            name = (
                "review"
                if role == direction.REVIEWER
                else next(key for key, value in review.ROLES.items() if value[0] == role)
            )
            self.outputs.append(local(root, spec["inputs"]["folder"] + "/" + name + ".json"))
        self.before = self.last = [stamp(p) for p in self.outputs]
        self.events = self.items = self.tokens = 0
        self.thread = self.turn = self.completed = False
        self.last_event = None
        self.activity = None
        self.since = self.tick = time.monotonic()

    def active(self):
        self.since = time.monotonic()
        self.activity = int(time.time())

    def event(self, line, process):
        event = json.loads(line)
        require(isinstance(event, dict), "Invalid CLI event")
        kind = event.get("type")
        progress = True
        if kind in ("turn.failed", "error"):
            raise ValueError("CLI reported failure")
        if kind == "thread.started":
            actor = event.get("thread_id")
            require(not self.thread and isinstance(actor, str) and actor, "Invalid thread")
            engine._started(self.root, self.number, actor, process)
            self.thread = True
        elif kind == "turn.started":
            require(self.thread and not self.turn, "Unexpected turn")
            self.turn = True
        elif kind == "turn.completed":
            require(self.turn and not self.completed, "Unexpected completion")
            self.completed = True
            usage = event.get("usage") or {}
            for key in ("input_tokens", "output_tokens"):
                count = usage.get(key, 0)
                if type(count) is int and 0 <= count < 2**60:
                    self.tokens += count
        elif kind in ("item.started", "item.updated", "item.completed"):
            require(self.turn and not self.completed, "Item outside turn")
            if kind == "item.completed":
                self.items += 1
            item = event.get("item", {}).get("type")
            progress = item in ("command_execution", "file_change", "web_search", "mcp_tool_call")
            if progress:
                kind += " (" + item + ")"
        else:
            return  # Unknown metadata and message contents are never progress signals.
        self.events += 1
        self.last_event = kind
        # Chat messages and reasoning may describe work that never happened. Only
        # lifecycle events, known tool events and filesystem changes reset the timer.
        if progress:
            self.active()

    def sample(self, *, final=False):
        current = [stamp(p) for p in self.outputs]
        if current != self.last:
            self.active()
            self.last = current
        if not final and time.monotonic() - self.tick < runtime.HEARTBEAT:
            return
        changed = sum(x is not None and x != y for x, y in zip(current, self.before))
        with session(self.root, checkpoint=False) as db:
            db.execute(
                """UPDATE executions SET heartbeat=unixepoch(),activity=?,last_event=?,
                   events=?,items=?,changed=? WHERE job=?""",
                (self.activity, self.last_event, self.events, self.items, changed, self.number),
            )
        self.tick = time.monotonic()


def watch(proc, observation, timeout):
    # Nonblocking reads keep the watchdog running on partial lines and on a closed pipe.
    buf = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(proc.stdout, selectors.EVENT_READ)
        while True:
            code = proc.poll()
            if code is not None and not selector.get_map():
                break
            if selector.select(0.25):
                data = os.read(proc.stdout.fileno(), 65536)
                if not data:
                    selector.unregister(proc.stdout)
                buf.extend(data)
                while b"\n" in buf:
                    line, _, buf = buf.partition(b"\n")
                    if line.strip():
                        observation.event(line, proc)
                require(len(buf) <= 16 * 1024 * 1024, "Oversized event")
            elif code is not None:
                raise ValueError("CLI exited with an open output pipe")
            if code is None:
                observation.sample()
            if time.monotonic() - observation.since >= timeout:
                raise TimeoutError("CLI idle timeout")
        if buf.strip():
            observation.event(buf, proc)
    require(proc.wait() == 0 and observation.completed, "Incomplete CLI turn")


def stop(proc):
    # Only signal the process group we just created, never a PID read from the database.
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait()


def monitor(root, number, fd, timeout, spawn):
    require(os.path.samestat(os.fstat(fd), runtime.lock_path(root, number).stat()), "Wrong lock")
    with session(root) as db:
        require(
            job(db, number)["state"] == "reserved"
            and runtime.execution(db, number)["phase"] == "launching"
            and runtime.owned(root, number),
            "Missing active reservation",
        )
    observation = Observation(root, number)
    proc = None
    phase, detail = "failed", "CLI monitor interrupted"
    try:
        proc = subprocess.Popen(
            command(root, spawn),
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            pass_fds=(fd,),
        )
        with session(root) as db:
            db.execute(
                "UPDATE executions SET pid=?,heartbeat=unixepoch() WHERE job=?",
                (proc.pid, number),
            )
            log(db, number, "process", f"Started CLI process {proc.pid}")
        watch(proc, observation, timeout)
        phase, detail = "exited", ""
    except TimeoutError:
        detail = f"No tool activity or output changes for {timeout} seconds"
    except FileNotFoundError:
        detail = "Codex CLI or required file unavailable"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        detail = "Failed CLI process, invalid event stream or missing turn completion"
    finally:
        if proc is not None:
            stop(proc)
            proc.stdout.close()
        observation.sample(final=True)
        code = proc.returncode if proc is not None else None
        with session(root) as db:
            db.execute(
                "UPDATE executions SET phase=?,exit_code=?,detail=? WHERE job=?",
                (phase, code, detail, number),
            )
            if observation.tokens:
                db.execute("INSERT OR REPLACE INTO usage VALUES(?,?)", (number, observation.tokens))
            log(db, number, "process_exit", f"{phase} (exit {code}). {detail}")


if __name__ == "__main__":
    monitor(
        Path(sys.argv[1]),
        int(sys.argv[2]),
        int(sys.argv[3]),
        int(sys.argv[4]),
        json.loads(sys.argv[5]),
    )
