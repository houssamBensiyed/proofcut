"""Schedule a single writer per artifact. Dependencies travel with their implementation
and each has a separate decision, execution trace and observable playback test.
"""

from . import direction, render_specs, specialists
from .plan import digest, local, read, require

# A department owns a concrete output even if the shot has no modifier of that kind.
DEPARTMENT = {
    "style_2d": "style_2d",
    "frame_2d": "frame_2d",
    "motion_2d": "motion_2d",
    "motion_3d": "motion_3d",
    "camera_3d": "camera_3d",
    "lighting_3d": "lighting_3d",
    "footage_assignator": "footage",
    "finishing_editor": "assembly",
}
STILLS = {"style", "frame", "light"}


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


def build(
    run,
    name,
    worker,
    action,
    needs,
    *,
    inputs,
    outputs,
    kind="work",
    department=None,
    integrate=False,
    items=None,
    audio=False,
    final=False,
):
    """One specialist owns the main output. Additional techniques have separately
    reviewed implementation files, so workers never race on the same shot recipe.
    """
    if any(n not in run.done for n in needs):
        return
    dept = department or DEPARTMENT[worker]
    work = inputs.get("recipes", [])
    # A modifier can supply a reviewed contribution without owning the movie.
    split = 0 if integrate or department in ("picture", "music", "sfx") else 1
    owner, extras = work[:split], work[split:]
    needs = list(needs)
    components = {}
    for r in extras:
        token = name + ".part_" + digest(r["technique"])[:16]
        child = {**inputs, "recipes": [r]}
        if department in ("picture", "music", "sfx"):
            # Each timed contribution is rendered only over its own shot.
            scene = r["scene"]
            child["frames"] = round(scene["end"] * 24) - round(scene["start"] * 24)
            child_items = {scene["id"]: [scene["start"], scene["end"]]}
        else:
            child_items = items
        # Never ask a modifier to re-implement the entire host or own its files.
        child["context"] = child.pop("build", {})
        child["build"] = {"binding": f"Apply to {name} without overwriting the other components"}
        unit(
            run,
            token,
            worker,
            "Build the exact reusable component in the assigned JSON and render an isolated preview in context. Use the directed assets and duration. Supply the actual keyframes, layers, source windows or cue parameters needed by the integrator.",
            needs,
            child,
            ["out/components/" + token + ".json"],
            "contribution",
            dept,
            child_items,
            audio,
            False,
        )
        components[token] = run.products.get(token, {})
    if any(c not in run.done for c in components):
        return
    data = {**inputs, "recipes": owner}
    if components:
        data["components"] = components
        action += " Incorporate every approved component in inputs.components verbatim and identify its binding in evidence."
    unit(
        run,
        name,
        worker,
        action,
        needs + list(components),
        data,
        outputs,
        kind,
        dept,
        items,
        audio,
        final,
    )


def unit(run, name, worker, action, needs, data, outputs, kind, dept, items, audio, final):
    from .workflow import ranges

    work = data.get("recipes", [])
    if work:
        key = tuple(work[0]["key"])
        planner, operator, reviewer = [specialists.role(key, p) for p in specialists.PHASES]
    else:
        planner, operator, reviewer = dept + "_planner", worker, dept + "_reviewer"
        if dept in ("music", "sfx"):
            planner = dept + "_director"
    scene = data.get("scene")
    items = items or (ranges([scene]) if scene else {name: [0, 1]})
    outputs = list(outputs)
    media = [p for p in outputs if p.endswith(".mp4")]
    if not media and kind != "art":
        suffix = ".png" if name.split(".")[-1] in STILLS and not audio else ".mp4"
        media = ["out/proofs/" + name + suffix]
        outputs.extend(media)
    checks = leaves(data)
    checks.update(render_specs.quality_checks(data, outputs))
    if "shot" in data:
        parts = data.get("parts", []) if scene is None else scene.get("visual_parts", [])
        methods = data.get("visual_methods") or {part["id"]: part["method"] for part in parts}
        if methods:
            data = {**data, "visual_methods": methods}
            checks.update(
                dict.fromkeys(
                    (f"visual_parts/{part}/{method}" for part, method in methods.items()), ""
                )
            )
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
        kind=kind,
        form={"plan_receipt": "", "evidence": checks},
    )
    if name not in run.done:
        return
    if kind == "art":
        media = [p for p in run.products[name] if p.endswith(".png")]
        require(media, "Inspect actual registered artwork")
    targets = [name, plan_name]
    reference = {
        "department": dept,
        "tests": approved["tests"],
        # Reviewers judge the rendered result against the decisions and tests.
        # Do not send the full implementation data back through every screening.
        "plan": {k: v for k, v in approved.items() if k != "render_specs"},
        "execution_receipt": run.ids[name],
        "outputs": run.products[name],
        "techniques": work,
        "proof": approved["proof"],
    }
    if work or (dept in {"frame_2d", "lighting_3d", "camera_3d", "artwork"} and "shot" in data):
        run.techniques[name] = (reviewer, reference, items, targets)
    # Final picture and sound have a dedicated whole-film screening below.
    if final:
        return
    review_name = name + ".inspect"
    run.review(
        review_name,
        reviewer,
        [name],
        targets,
        media,
        items,
        video=any(f.endswith(".mp4") for f in media),
        audio=audio,
        still=all(f.endswith(".png") for f in media),
        reference=reference,
    )
    # Release the *approval* receipt to consumers, never the unreviewed output.
    if review_name in run.done:
        run.done[name] = run.done[review_name]
    else:
        del run.done[name]


def integrated(run, prefix, upstream, movie, *, audio=False):
    """Recheck isolated contributions where they really appear, including cut boundaries."""
    checks = []
    if upstream not in run.done:
        return checks
    for owner, (reviewer, reference, items, targets) in run.techniques.items():
        if not owner.startswith(prefix + ".") or owner not in run.done:
            continue
        # A direct proof of this same movie was already inspected.
        if movie in run.products[owner]:
            continue
        name = owner + ".integrated"
        run.review(
            name,
            reviewer,
            [upstream, owner],
            list(dict.fromkeys(targets + [upstream])),
            [movie],
            items,
            video=True,
            audio=audio,
            reference=reference,
        )
        checks.append(name)
    return checks
