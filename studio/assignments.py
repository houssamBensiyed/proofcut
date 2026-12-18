"""Resolve only active profiles, and bind reported host identities to task receipts."""

import re
import tomllib

from . import routing, specialists
from .direction import REVIEWER, specific
from .plan import require

ASTRA = "gpt-6.3-astra"
TERRA = "gpt-6.1-terra"
TASK_ROLE_LENGTH = 50
TASK_TOKEN_LENGTH = 12

AGENT_REPORT = (
    "When the form has an agent object, keep its role and add both source fields. "
    "Use the host agent_id (context_source=host_id) or, if unavailable, the task name "
    "returned by spawn_agent or list_agents (context_source=task_name) as context. "
    "Copy the full /root/... path when returned. Never infer it from the request label. "
    "Ask the coordinator if needed. "
    "Set model to the explicitly requested model and model_source=requested unless "
    "the host confirms the running model (model_source=confirmed). "
    "A successful launch needs no further confirmation. Stop on a reported mismatch, "
    "failed launch, missing identity or unavailable playback. Never invent an approval."
)


def catalog():
    return sorted(routing.ASTRA_ROLES | routing.SUPPORT_ROLES)


def resolve(role, routes):
    require(role in catalog() and role in routes, f"Unknown specialist {role}")
    require(routes[role]["model"] == expected(role), f"Unexpected model for {role}")
    return {**routes[role], "profile": f".codex/agents/{role}.toml"}


def expected(role):
    # Historical reports still need their original identity checked. They have no dispatch route.
    return ASTRA if role in routing.ASTRA_ROLES or role.endswith("_reviewer") else TERRA


def actor_form(role):
    # This template is part of the job hash. Record dispatch sources in the response
    # only, so an upgrade does not invalidate existing tasks and their downstream work.
    return {"context": "", "model": "", "role": role}


def task_label(role, token):
    return role[:TASK_ROLE_LENGTH] + "_" + token[:TASK_TOKEN_LENGTH]


def check_reviewer(role, report, pending, contexts=None):
    """External scene and master reports must use the same identity rules as tasks."""
    version = report.get("version") if role == REVIEWER else report.get("cut")
    try:
        identity(
            {"role": role},
            report,
            contexts if contexts is not None else {},
            task_name=task_label(role, version) if version else None,
        )
    except ValueError as exc:
        pending.append(str(exc))


def valid_context(actor, role):
    """Accept opaque host IDs and canonical names, including nested agents."""
    if not specific(actor) or not actor.isprintable() or " " in actor:
        return False
    if "/" in actor:
        return re.fullmatch(r"/root(?:/[a-z0-9_]+)+", actor) is not None
    return actor not in ("root", role)


def identity(job, answer, previous, *, task_name=None):
    """Check reported dispatch details. Only the host can attest to a running model."""
    agent = answer.get("agent") if isinstance(answer, dict) else None
    require(
        isinstance(agent, dict)
        and agent.get("role") == job["role"]
        and agent.get("model") == expected(job["role"]),
        "Wrong agent role or model",
    )
    actor = agent.get("context")
    require(
        valid_context(actor, job["role"]),
        "Report the host context ID or the task name returned by the host",
    )
    # A three-field ID is a legacy declaration, never evidence of model confirmation.
    if "context_source" in agent or "model_source" in agent:
        require(
            agent.get("context_source") in ("host_id", "task_name")
            and agent.get("model_source") in ("requested", "confirmed"),
            "Report context_source (host_id or task_name) and model_source (requested or confirmed)",
        )
    name = actor.rsplit("/", 1)[-1]
    token = name.rpartition("_")[2]
    label = len(token) == TASK_TOKEN_LENGTH and re.fullmatch("[0-9a-f]+", token)
    role_label = label and name == task_label(job["role"], token)
    if agent.get("context_source") == "task_name":
        # Compare the exact label at submission, but keep receipts portable when
        # a project moves. The original label incorporates the launch directory.
        require(
            role_label and (task_name is None or name == task_name),
            "Use the host-returned task name for this assignment and attempt",
        )
    elif "/" in actor:
        # Preserve legacy canonical paths while rejecting a path reported as a native ID.
        require(
            "context_source" not in agent and (not label or task_name is None or name == task_name),
            "Record a returned task name with context_source=task_name",
        )
    else:
        # An opaque host ID can also end in a hex token. Reserve only this role's label.
        require(not role_label, "Record a returned task name with context_source=task_name")
    require(
        previous.setdefault(actor, agent) == agent,
        "Use separate agent contexts for planning, work and independent review",
    )
    return agent


def handoff(folder, job):
    """Materialize a concise prompt without relying on recursive Codex discovery."""

    role = job["role"]
    require(role in catalog(), f"Unknown specialist {role}")
    path = specialists.ROOT / ".codex/agents" / (role + ".toml")
    instructions = tomllib.loads(path.read_text(encoding="utf8"))["developer_instructions"]
    lines = [f"# {role}", "", instructions, ""]
    lines.extend(
        [
            "## Current assignment",
            "",
            job["action"],
            "",
            "Read job.json and fill the current answer.json. Preserve all keys in the current form. Keep an empty checks object empty. Put observations under items. Earlier reports in rechecks are context only. Write only assigned outputs and answer.json.",
            AGENT_REPORT,
            "Read .codex/AGENTS.md for operating rules and docs/specialists.md for the response format. The coordinator submits the task hash after the assigned agent returns.",
        ]
    )
    path = folder / "instructions.md"
    text = "\n".join(lines) + "\n"
    if not path.exists() or path.read_text(encoding="utf8") != text:
        path.write_text(text, encoding="utf8")
