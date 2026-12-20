"""Audit the queue against coordinator-reported launches, independently of answers."""

import json
from datetime import UTC, datetime

from . import assignments
from .plan import require, save


def journal(root):
    return root / "workflow/delegations.jsonl"


def append(root, event, **fields):
    row = {"at": datetime.now(UTC).isoformat(), "event": event, **fields}
    with journal(root).open("a", encoding="utf8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def history(root):
    active, results, gaps = {}, {}, []
    path = journal(root)
    if path.exists():
        with path.open(encoding="utf8") as stream:
            for line in stream:
                row = json.loads(line)
                label = row["task_name"]
                event = row["event"]
                if event == "ready":
                    active[label] = row
                elif event == "launched":
                    active[label].update(context=row["context"], launched_at=row["at"])
                else:
                    previous = active.pop(label, {})
                    if event == "completed":
                        results[row["receipt"]] = row
                    if event in ("completed", "failed", "command_left_queue") and not previous.get(
                        "context"
                    ):
                        gaps.append({**row, "issue": "no_launch_record"})
                    elif event == "completed" and previous.get("context") != row["context"]:
                        gaps.append(
                            {
                                **row,
                                "issue": "context_mismatch",
                                "launched_context": previous["context"],
                            }
                        )
    return active, results, gaps


def observe(root, entries):
    """Capture the entire ready set before any shot filter or batching."""
    active, _, _ = history(root)
    current = set()
    for entry in entries:
        label = entry["spawn"]["task_name"]
        current.add(label)
        if label not in active:
            append(
                root,
                "ready",
                task_name=label,
                role=entry["role"],
                model=entry["model"],
                name=entry.get("name", entry["action"]),
                task=entry.get("task"),
            )
    for label in active.keys() - current:
        item = active[label]
        # Commands have no task receipt. Disappearance alone cannot establish success.
        event = "superseded" if item["task"] else "command_left_queue"
        append(root, event, task_name=label, role=item["role"], name=item["name"])


def launched(root, label, context, source, *, launch_name=None):
    active, _, _ = history(root)
    require(label in active, "Unknown or closed assignment. Run next PROJECT.")
    item = active[label]
    agent = {
        "role": item["role"],
        "model": item["model"],
        "model_source": "requested",
        "context": context,
        "context_source": source,
    }
    assignments.identity(item, {"agent": agent}, {}, task_name=launch_name or label)
    if item.get("context") == context:
        return
    append(
        root, "launched", task_name=label, role=item["role"], context=context, context_source=source
    )


def audit(root):
    from .workflow import Run, describe_ready, enabled

    require(enabled(root), "Enable the workflow first")
    run = Run(root)
    run.run()
    return snapshot(root, run, describe_ready(root, run))


def snapshot(root, run, entries):
    observe(root, entries)
    active, results, gaps = history(root)
    missing, pending = [], []
    for row in active.values():
        (pending if row.get("context") else missing).append(row)
    # A project may predate this journal, or a receipt may have been copied in.
    unknown = [
        {"name": name, "task": run.ids[name], "receipt": receipt}
        for name, receipt in run.done.items()
        if receipt not in results
    ]
    report = {
        "checked_at": datetime.now(UTC).isoformat(),
        "missing_launch": missing,
        "awaiting_result": pending,
        "discrepancies": gaps,
        "unlogged_receipts": unknown,
        "current_receipts": len(run.done),
    }
    save(root / "workflow/delegation-audit.json", report)
    return report
