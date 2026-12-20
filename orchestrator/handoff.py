"""Only the coordinator handles storage identifiers. A specialist works in a numbered folder."""

import re
import tomllib

from studio import assignments, specialists, workflow
from studio.plan import read, require, save

from .store import atomic


def directory(root, number):
    return root / "orchestration/jobs" / str(number)


def label(number, entry):
    if "folder" in entry and "task" not in entry and entry["role"].endswith("_reviewer"):
        return entry["spawn"]["task_name"]  # External review forms bind the version to the host.
    return entry["role"][: assignments.TASK_ROLE_LENGTH] + f"_job_{number}"


def brief(spec):
    def clean(data):
        if isinstance(data, dict):
            return {
                key: clean(value)
                for key, value in data.items()
                if key
                not in (
                    "sha256",
                    "execution_receipt",
                    "receipts",
                    "catalog",
                    "plan_receipt",
                    "rejected",
                    "request",
                    "agent",
                )
            }
        if isinstance(data, list):
            return [clean(v) for v in data]
        if isinstance(data, str) and re.fullmatch("[0-9a-f]{64}", data):
            return "on file"
        return data

    return clean({k: v for k, v in spec.items() if k not in ("form", "upstream", "replaces")})


def prepare(root, number, spec, entry):
    work = directory(root, number)
    work.mkdir(parents=True, exist_ok=True)
    if entry.get("task"):
        native = workflow.attempt_path(root, spec)
        save(native / "job.json", spec)
        assignments.handoff(native, spec)
        guide = (native / "instructions.md").read_text().split("## Current assignment")[0]
        form = {k: v for k, v in spec["form"].items() if k not in ("agent", "plan_receipt")}
        save(work / "job.json", brief(spec))
        if not (work / "answer.json").exists():
            save(work / "answer.json", form)
        if entry.get("retry"):
            save(work / "failures.json", read(native, "failures"))
            guide += "\nRead failures.json first. Reuse successful work.\n"
        guide = guide.replace(entry["task"], str(number)).replace("TASK_HASH", str(number))
        guide = guide.replace(
            "return plan_receipt from job.upstream[job.inputs.planner] and ", "return "
        )
        guide += "\nFill answer.json in this folder. Preserve every field. Python attaches the launch and current plan automatically. Do not supply agent or plan_receipt.\n"
        guide += "\n" + spec["action"] + "\n"
    else:
        save(work / "job.json", spec)
        guide = tomllib.loads((specialists.ROOT / entry["profile"]).read_text())[
            "developer_instructions"
        ]
        guide += (
            "\n"
            + entry["action"]
            + "\nUse the assigned project form or command in job.json. On external review forms copy identity.json into the agent field.\n"
        )
    atomic(work / "instructions.md", guide)
    return {
        **entry["spawn"],
        "task_name": label(number, entry),
        "message": (
            f"Project {root.resolve()}. Assignment {number}, {entry['role']}. "
            f"Read {work.resolve()}/instructions.md and job.json in the same folder. "
            "Wait for identity.json in the numbered folder before working. "
            "Execute only this assignment. Never launch another agent, start, submit "
            "or release work. Python owns the queue."
        ),
    }


def answer(root, rec, spec):
    folder = directory(root, rec["id"])
    require(
        read(folder, "job") == brief(spec), "The issued brief changed. Reconcile this assignment."
    )
    data = read(folder, "answer")
    require(
        isinstance(data, dict) and not {"agent", "plan_receipt"}.intersection(data),
        "Leave the launch and plan binding to the coordinator.",
    )
    data["agent"] = {
        "role": rec["role"],
        "context": rec["actor"],
        "context_source": rec["source"],
        "model": assignments.expected(rec["role"]),
        "model_source": "requested",
    }
    if "plan_receipt" in spec["form"]:
        data["plan_receipt"] = spec["upstream"][spec["inputs"]["planner"]]
    return data
