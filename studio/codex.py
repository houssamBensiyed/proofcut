"""Prepare one explicit Codex assignment at a time and inspect the installed CLI."""

import argparse
import json
import subprocess
import sys
import tomllib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from . import assignments, routing, specialists
from .plan import digest, require, save


def task_name(root, role, task, retry=False):
    """Use the same label when dispatching and checking the current attempt."""
    token = digest([str(root.resolve()), task])
    if retry:
        token = digest([token, "retry"])
    return assignments.task_label(role, token)


def spawn(root, item):
    """Build host arguments for an already resolved queue entry, without starting a turn."""
    role = item["role"]
    require(item["model"] == assignments.expected(role), "Unexpected model for " + role)
    if "task" in item:
        name = task_name(root, role, item["task"], item.get("retry", False))
        request = (
            f"Read {root.resolve() / item['instructions']} and "
            f"{root.resolve() / item['folder'] / 'job.json'}. "
            "Write only the assigned outputs and answer.json. Leave complete to the coordinator."
        )
        if item.get("retry"):
            request += (
                " Read failures.json beside job.json. Retry only the technical failure, "
                "preserve the plan and keep successful files."
            )
    else:
        # Versioned review forms have no queue hash. Their folder identifies the
        # scene plan or master cut even when the instructions change on resume.
        if role.endswith("_reviewer") and "folder" in item:
            name = assignments.task_label(role, Path(item["folder"]).name)
        else:
            name = task_name(root, role, item)
        details = {
            k: v
            for k, v in item.items()
            if k not in {"role", "action", "profile", "model", "effort"}
        }
        request = f"Read {specialists.ROOT / item['profile']}. {item['action']} " + json.dumps(
            details, ensure_ascii=False
        )
    return {
        "task_name": name,
        "fork_turns": "none",
        "model": item["model"],
        "reasoning_effort": item["effort"],
        "message": (
            f"Assigned role {role}. Requested model {item['model']}. Project {root.resolve()}. "
            f"Use {specialists.ROOT} as the working directory for repository guides and "
            f"commands. Run studio with {sys.executable} -m studio. "
            f"{request} {assignments.AGENT_REPORT}"
        ),
    }


def prompt_input(*args):
    """Return local prompt construction data. Never log the host's private context."""
    result = subprocess.run(
        ["codex", "debug", "prompt-input", *args],
        check=False,
        capture_output=True,
        timeout=45,
        cwd=specialists.ROOT,
    )
    require(
        result.returncode == 0, "Codex prompt construction failed. Check codex debug prompt-input."
    )
    return json.loads(result.stdout)


def spawn_tools(messages):
    """Find the host's actual tool definitions, including namespaced tools."""

    def tools(items):
        for item in items:
            if item.get("name") == "spawn_agent":
                yield item
            yield from tools(item.get("tools", []))

    return [
        tool
        for msg in messages
        if msg.get("type") == "additional_tools"
        for tool in tools(msg.get("tools", []))
    ]


def surface(messages):
    """Report only what a clean CLI prompt exposes, independently of studio injection."""
    visible = spawn_tools(messages)
    fields = sorted(
        {k for tool in visible for k in tool.get("parameters", {}).get("properties", {})}
    )
    descriptions = json.dumps(visible)
    return {
        "spawn_fields": fields,
        "technique_names_in_spawn_schema": sum(
            role in descriptions for role in assignments.catalog()
        ),
    }


def compatible(params, tool):
    """Check the explicit string arguments against one installed spawn signature."""
    schema = tool.get("parameters", {})
    fields = schema.get("properties", {})
    return set(schema.get("required", ())) <= params.keys() <= fields.keys() and all(
        isinstance(value, str)
        and fields[key].get("type") == "string"
        and ("enum" not in fields[key] or value in fields[key]["enum"])
        for key, value in params.items()
    )


def probe(role, routes, tools=None):
    """Exercise the real queue handoff and CLI developer input without calling a model."""
    route = assignments.resolve(role, routes)
    with (specialists.ROOT / route["profile"]).open("rb") as stream:
        profile = tomllib.load(stream)
    require(
        profile["name"] == role
        and profile["model"] == route["model"] == assignments.expected(role)
        and profile["model_reasoning_effort"] == route["effort"]
        and profile["developer_instructions"].strip(),
        f"Profile mismatch for {role}",
    )
    job = {"role": role, "kind": "probe", "inputs": {}, "action": "Offline profile check."}
    with TemporaryDirectory() as scratch:
        project = Path(scratch)
        task = digest(job)
        folder = project / "workflow/tasks" / task
        save(folder / "job.json", job)
        assignments.handoff(folder, job)
        instructions = (folder / "instructions.md").read_text(encoding="utf8")
        require(profile["developer_instructions"] in instructions, f"Wrong handoff for {role}")
        params = spawn(
            project,
            {
                **route,
                "role": role,
                "task": task,
                "folder": f"workflow/tasks/{task}",
                "instructions": f"workflow/tasks/{task}/instructions.md",
            },
        )
        if tools is not None:
            require(
                any(compatible(params, tool) for tool in tools),
                f"Installed Codex spawn_agent cannot dispatch the explicit arguments for {role}",
            )
        # Use the CLI's real config parser. Echoing a plain user prompt is insufficient.
        messages = prompt_input(
            "-c",
            "model=" + json.dumps(params["model"]),
            "-c",
            "model_reasoning_effort=" + json.dumps(params["reasoning_effort"]),
            "-c",
            "developer_instructions=" + json.dumps(instructions, ensure_ascii=False),
            params["message"],
        )
        for actor, expected in (("developer", instructions), ("user", params["message"])):
            require(
                any(
                    part.get("text", "").strip() == expected.strip()
                    for msg in messages
                    if msg.get("role") == actor
                    for part in msg.get("content", [])
                ),
                f"Codex did not include the expected {actor} input for {role}",
            )
    return params["model"]


def audit(roles, jobs):
    routes = routing.profiles()
    messages = prompt_input("Inspect the available delegation tools.")
    tools = spawn_tools(messages)
    report = surface(messages)
    require(tools, "Codex does not expose spawn_agent. Check the host's multi-agent capability.")
    results = Counter()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for i, model in enumerate(
            pool.map(lambda role: probe(role, routes, tools), roles), start=1
        ):
            results[model] += 1
            if i % 50 == 0:
                print(f"Checked {i} of {len(roles)}", file=sys.stderr, flush=True)
    return {
        "cli": report,
        "compatible_spawn_requests": sum(results.values()),
        "explicit_prompts_checked": sum(results.values()),
        "requested_models": dict(results),
        "model_calls": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--probe-all", action="store_true", help="Check every technique role")
    group.add_argument("--probe", metavar="ROLE", help="Check one department or technique role")
    parser.add_argument("--jobs", type=int, default=2, choices=range(1, 9))
    args = parser.parse_args()
    try:
        report = audit(list(assignments.catalog()) if args.probe_all else [args.probe], args.jobs)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        sys.exit(
            "Studio Codex check failed. "
            + ("CLI timed out" if isinstance(exc, subprocess.TimeoutExpired) else str(exc))
        )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
