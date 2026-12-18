"""Schedule a single writer per artifact. Dependencies travel with their implementation
and each has a separate decision, execution trace and observable playback test.
"""

from . import direction, render_specs
from .plan import local, read, require


def flatten(tree, prefix):
    if isinstance(tree, dict):
        for name, value in tree.items():
            yield from flatten(value, f"{prefix}/{name}")
    elif isinstance(tree, list):
        for i, value in enumerate(tree):
            yield from flatten(value, f"{prefix}/{i + 1}")
    else:
        yield prefix


def leaves(data):
    labels = []
    for section in ("build", "parts", "finish", "plan", "clips", "components"):
        labels.extend(flatten(data.get(section, {}), section))
    for r in data.get("recipes", []):
        labels.extend(flatten(r["dependencies"], r["technique"]))
        labels.extend(r["implementation"])
        labels.extend(f"cue {i} at {q['at']}s" for i, q in enumerate(r["cues"], 1))
    return dict.fromkeys(labels or ["timing", "composition", "continuity"], "")


def brief(run, name, role, needs, inputs, outputs, checks):
    methods = inputs.get("visual_methods")
    specs = render_specs.form(outputs)
    run.task(
        name,
        role,
        "Plan only. Turn the sealed instructions into an executable sequence. Give a concrete decision and observable test for every field. Specify assets, paths, units, frame intervals, holds, prohibitions and the proof to render. Resolve all open decisions.",
        needs,
        kind="implementation_plan",
        inputs={**inputs, "deliverables": list(outputs)},
        form={
            "sequence": "",
            "constraints": "",
            "proof": "",
            **({"render_specs": specs} if specs else {}),
            "decisions": checks,
            "tests": checks,
            **({"visual_methods": dict.fromkeys(methods, "")} if methods else {}),
        },
    )


def validate_answer(root, job, answer):
    from PIL import Image

    from .workflow import playable

    def normalized(value):
        return " ".join(value.casefold().split())

    def check_map(field):
        template = job["form"][field]
        actual = answer.get(field)
        require(
            isinstance(actual, dict) and actual.keys() == template.keys(),
            "Playback evidence needs every assigned check"
            if field == "checks"
            else f"Supply every {field} entry",
        )
        direction.details(actual, field, *template)
        values = {normalized(v) for v in actual.values()}
        require(len(values) == len(actual), f"Give distinct {field} for every dependency")
        if field in ("checks", "evidence"):
            reference = job["inputs"].get("compare_against") or {}
            plan = job["inputs"].get("implementation_plan") or reference.get("plan", {})
            sources = (plan.get("decisions", {}), plan.get("tests", {}), reference.get("tests", {}))
            require(
                all(
                    normalized(value) != normalized(source[k])
                    for k, value in actual.items()
                    for source in sources
                    if isinstance(source.get(k), str)
                ),
                f"Supply actual {field} instead of repeating the plan",
            )

    if "visual_methods" in job["form"] or "visual_methods" in answer:
        require(
            answer.get("visual_methods") == job["inputs"].get("visual_methods"),
            "Confirm the approved visual_methods or return an art_request to scene direction",
        )
    if job["kind"] == "implementation_plan":
        direction.details(answer, job["name"], "sequence", "constraints", "proof")
        if "render_specs" in job["form"] or "render_specs" in answer:
            render_specs.validate(job, answer.get("render_specs"))
        for field in ("decisions", "tests"):
            check_map(field)
        require(
            all(
                normalized(answer["decisions"][key]) != normalized(expected)
                for key, expected in answer["tests"].items()
            ),
            "Provide a separate observable test for each decision",
        )
    if "evidence" in job["form"]:
        check_map("evidence")
        data = job["inputs"]
        require(
            answer.get("plan_receipt") == job["upstream"][data["planner"]],
            "Acknowledge the exact Astra plan receipt",
        )
        render_specs.verify(root, job)
        for filename in data.get("proof_files", []):
            path = local(root, filename)
            if filename.endswith(".png"):
                with Image.open(path) as image:
                    require(image.format == "PNG", "Provide an actual rendered PNG")
                    image.verify()
            elif filename.startswith("out/proofs/"):
                playable(path, audio=data["proof_audio"], frames=data.get("frames"))
        if job["kind"] == "contribution":
            spec = read(root, job["outputs"][0][:-5])
            require(isinstance(spec, dict) and spec, "Provide the actual implementation data")
    if job["kind"] in ("spot", "select"):
        require(answer.get("synchronized") is True, "Synchronized playback with listening required")
        direction.details(answer, "Sound direction", "playback_method")
    if job["kind"] == "review":
        check_map("checks")
        if job["inputs"]["video"] and job["inputs"]["audio"]:
            require(
                answer.get("synchronized") is True, "Synchronized playback with listening required"
            )
        if job["inputs"].get("still"):
            require(answer.get("inspected") is True, "Inspect the actual rendered images")
        if job["inputs"]["video"] or job["inputs"]["audio"] or job["inputs"].get("still"):
            direction.details(answer, "Review", "playback_method")


def build(run, name, worker, action, needs, *, inputs, outputs, department, items, audio, final):
    """Retain the directed implementation and independent screening for sound."""
    require(department in ("music", "sfx") and final, "Expected a sound pass")
    if any(n not in run.done for n in needs):
        return
    data = inputs
    operator = worker
    planner = department + "_director"
    dept = department
    media = [p for p in outputs if p.endswith(".mp4")]
    checks = leaves(data)
    plan_name = name + ".plan"
    scope = {
        **data,
        "ranges": items,
        "department": dept,
        "task": action,
        "proof_files": media,
        "proof_audio": audio,
        "materials": {n: run.products.get(n, {}) for n in needs},
    }
    brief(run, plan_name, planner, needs, scope, outputs, checks)
    if plan_name not in run.done:
        return
    approved = run.answers[plan_name]
    run.task(
        name,
        operator,
        action
        + " Execute only the attached plan and any explicit Astra corrections. Record a binding or implementation location for each field. Render the specified proof. Use clarify for missing decisions.",
        [*needs, plan_name],
        outputs=outputs,
        inputs={
            **scope,
            "planner": plan_name,
            "implementation_plan": approved,
            "execution_role": worker,
        },
        form={"plan_receipt": "", "evidence": checks},
    )
