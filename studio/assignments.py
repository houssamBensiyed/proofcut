"""Resolve only active profiles, and bind reported host identities to task receipts."""

import tomllib
from functools import lru_cache

from . import recipes, routing, specialists
from .direction import specific
from .plan import require

ASTRA = "gpt-6.3-astra"
TERRA = "gpt-6.1-terra"


@lru_cache(maxsize=1)
def catalog():
    return {
        specialists.role(k, phase): (k, phase) for k in recipes.BOOK for phase in specialists.PHASES
    }


def resolve(role, routes):
    if role not in catalog() and role in routes:
        return {**routes[role], "profile": f".codex/agents/{role}.toml"}
    require(role in catalog(), f"Unknown specialist {role}")
    return specialists.route(*catalog()[role])


def expected(role):
    if role in catalog():
        return TERRA if catalog()[role][1] == "worker" else ASTRA
    return ASTRA if role in routing.ASTRA_ROLES else TERRA


def actor_form(role):
    return {"context": "", "model": "", "role": role}


def check_reviewer(role, report, pending, contexts=None):
    """External scene and master reports must use the same identity rules as tasks."""
    try:
        identity({"role": role}, report, contexts if contexts is not None else {})
    except ValueError as exc:
        pending.append(str(exc))


def identity(job, answer, previous):
    """Host attestations are a consistency check, not authentication of a local process."""
    agent = answer.get("agent")
    require(
        isinstance(agent, dict)
        and agent.get("role") == job["role"]
        and agent.get("model") == expected(job["role"]),
        "Wrong agent role or model",
    )
    actor = agent.get("context")
    require(specific(actor) and actor == actor.strip(), "Report the assigned host agent context ID")
    require(
        previous.setdefault(actor, agent) == agent,
        "Use separate agent contexts for planning, work and independent review",
    )
    return agent


def handoff(folder, job):
    """Materialize a concise prompt without relying on recursive Codex discovery."""

    def instructions(role):
        if role in catalog():
            return specialists.profile(*catalog()[role])["developer_instructions"]
        path = specialists.ROOT / ".codex/agents" / (role + ".toml")
        return tomllib.loads(path.read_text(encoding="utf8"))["developer_instructions"]

    role = job["role"]
    lines = [f"# {role}", "", instructions(role), ""]
    # A technique specialist also needs the craft constraints of the actual output.
    data = job["inputs"]
    if role in catalog() and job["kind"] != "contribution":
        dept = data.get("department") or (data.get("compare_against") or {}).get("department")
        phase = catalog()[role][1]
        if dept in routing.DEPARTMENTS:
            base = data.get("execution_role") if phase == "worker" else f"{dept}_{phase}"
            if base:
                lines.extend(["## Department constraints", "", instructions(base), ""])
    if "render_specs" in job.get("form", {}):
        lines.append(
            "Astra owns render_specs. Supply the full renderer JSON object for every named path. "
            "Use the current shot and its references. Exclude bundled reel staging. "
            "Specify the proof setup and observable rejection criteria. "
            "Never ask Terra to fill missing values. See docs/specialists.md."
        )
    if job["kind"] == "implementation_plan" and any(
        key.startswith("3D/") for key in job["form"].get("tests", {})
    ):
        lines.append(
            "For this 3D proof specify the camera, lens and lighting or refer to the approved rigs. "
            "Specify observable failure conditions at the closest view and the narrative reveal."
        )
    if data.get("implementation_plan", {}).get("render_specs"):
        lines.append(
            f"Run python -m studio apply-plan PROJECT {folder.name} to write the issued JSON. "
            "Do not edit those files or change the renderer or its sources. Execute the proof "
            "and record evidence. For a missing or conflicting choice, use clarify and stop."
        )
    if job["kind"] == "review" and any(
        key.startswith("3D/") for key in job["form"].get("checks", {})
    ):
        lines.append(
            "Judge the image against the story and the director's references, even if the recipe "
            "matches exactly. Identify weak silhouettes, plastic surfaces, missing contact shadows "
            "or unmotivated camera moves at specific frames. Return an inadequate plan for revision."
        )
    lines.extend(
        [
            "## Current assignment",
            "",
            job["action"],
            "",
            "Read job.json and fill the current answer.json. Preserve all keys in the current form. Keep an empty checks object empty. Put observations under items. Earlier reports in rechecks are context only. Write only assigned outputs and answer.json.",
            "Use the model specified in the confirmed host dispatch and report the actual host context ID, model and assigned role under agent. Ask the coordinator for the host ID if necessary. Leave the task pending on any model mismatch or missing review capability.",
            "Read .codex/AGENTS.md for operating rules and docs/specialists.md for the response format. The coordinator submits the task hash after the assigned agent returns.",
        ]
    )
    path = folder / "instructions.md"
    text = "\n".join(lines) + "\n"
    if not path.exists() or path.read_text(encoding="utf8") != text:
        path.write_text(text, encoding="utf8")
