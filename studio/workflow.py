"""Offline production queue. Codex delegates, Python checks files and orders work."""

from . import (
    art_direction,
    assembly,
    assignments,
    coverage,
    cycles,
    delegation,
    dependencies,
    direction,
    plan,
    recipes,
    render_specs,
    spotting,
)
from .plan import digest, local, read, require, save
from .spotting import checksum

CATALOG_VERSION = digest([direction.CATALOG, list(recipes.BOOK.items())])


def enabled(root):
    return (root / "workflow/brief.json").exists()


def enable(root):
    if not enabled(root):
        story = read(root, "film")
        save(
            root / "workflow/brief.json",
            {k: story[k] for k in ("title", "audience", "target_seconds")},
        )


def files(root, names):
    found = {}
    for name in set(names):
        path = local(root, name)
        require(path.is_file() and path.stat().st_size, f"Missing or empty output {name}")
        found[name] = checksum(path)
    return found


def relative(root, path):
    return str(path.relative_to(root))


def attempt_path(root, job):
    return root / "workflow/tasks" / digest(job)


def edits(root, name):
    path = root / f"workflow/changes/{name}.json"
    return read(path.parent, path.stem) if path.exists() else []


def effective_methods(scene, images):
    # Reviewer edits supersede the original generation instruction for downstream jobs.
    return {p["id"]: p["method"] for p in [*scene["visual_parts"], *images]}


def ranges(rows):
    return {s["id"]: [s["start"], s["end"]] for s in rows}


def verify_render(root, job):
    """Recheck external dependencies on resume as well as on submission."""
    data = job["inputs"]
    if job["kind"] == "insert" and "virtual" in data:
        from .cinema.engine import signature
        from .three import fresh

        require(
            fresh(root, data["layer"], signature(root, data["virtual"])), "Stale component render"
        )
    elif job["name"].endswith(".render"):
        from . import three
        from .cinema.engine import verify_motion

        scene = data["scene"]
        shot = {"file": "shots/" + data["shot"] + ".mp4", "offset": 0}
        if scene["mode"] == "3d":
            three.verify(root, scene, shot)
        elif scene["mode"] == "2d":
            verify_motion(root, scene, shot)


def record(root, job, contexts=None):
    folder = attempt_path(root, job)
    if not (folder / "result.json").is_file():
        return None
    result = read(folder, "result")
    require(
        result["task"] == digest(job)
        and result["receipt"] == digest([result["task"], result["answer"], result["files"]]),
        "Corrupt workflow receipt",
    )
    try:
        if files(root, result["files"]) != result["files"]:
            return None
        if job["kind"] == "scene_plan":
            coverage.check(root)
        if job["kind"] == "implementation_plan" and "render_specs" in job["form"]:
            render_specs.validate(job, result["answer"].get("render_specs"))
        verify_render(root, job)
        if job["name"] == "voice.review":
            check_voice_timing(root)
        # Reissue an obsolete identity through the same replacement chain as stale
        # media. Register the context only after the rest of the receipt is current.
        assignments.identity(job, result["answer"], contexts if contexts is not None else {})
    except (ValueError, OSError, KeyError, TypeError):
        return None
    return result


class Run:
    def __init__(self, root):
        self.root = root
        self.ready = []
        self.done = {}
        self.answers = {}
        self.ids = {}
        self.agents = {}
        self.products = {}
        self.plans = set()
        self.narration = {}
        self.techniques = {}
        self.visited = {}
        self.direction_approved = False

    def task(self, name, role, action, needs, *, outputs=(), inputs=None, form=None, kind="work"):
        if any(n not in self.done for n in needs):
            return
        if kind != "implementation_plan" and (inputs or {}).get("recipes"):
            form = {
                **(form or {}),
                "execution": {
                    r["technique"]: dict.fromkeys(r["implementation"], "")
                    for r in inputs["recipes"]
                },
            }
        if kind == "review":
            require(
                assignments.expected(role) == assignments.ASTRA and role.endswith("_reviewer"),
                f"{name} needs an independent Astra reviewer",
            )
        if kind in ("plan", "implementation_plan", "spot", "scene_plan") or name == "script.write":
            require(
                assignments.expected(role) == assignments.ASTRA and not role.endswith("_reviewer"),
                f"{name} must be planned by Astra",
            )
            self.plans.add(name)
        if assignments.expected(role) == assignments.TERRA:
            planner = (inputs or {}).get("planner")
            require(
                planner in needs
                and planner in self.plans
                and "plan_receipt" in (form or {})
                and (form or {}).get("evidence"),
                f"Worker {name} needs a direct approved plan and evidence fields",
            )
        form = {**(form or {}), "agent": assignments.actor_form(role)}
        job = {
            "name": name,
            "role": role,
            "kind": kind,
            "action": action,
            "upstream": {n: self.done[n] for n in needs},
            "outputs": list(outputs),
            "inputs": inputs or {},
            "form": form or {},
            "corrections": edits(self.root, name),
        }
        if kind == "implementation_plan" and "render_specs" in form:
            # A correction addressed to the operator may require new creative values.
            # Reissue the owning Astra plan before releasing any revised implementation.
            job["corrections"].extend(edits(self.root, name.removesuffix(".plan")))
        # An edited output needs a clean answer. Never reissue the old completed
        # form or let the previous task hash sign off different bytes.
        while True:
            folder = attempt_path(self.root, job)
            result = record(self.root, job, self.agents)
            if result or not (folder / "result.json").is_file():
                break
            job = {**job, "replaces": read(folder, "result")["receipt"]}
        self.ids[name] = folder.name
        self.visited[name] = job
        if result:
            self.done[name] = result["receipt"]
            answer = result["answer"].copy()
            answer.pop("agent")
            self.answers[name] = answer
            self.products[name] = result["files"]
            return
        if (folder / "failures.json").exists():
            failures = read(folder, "failures")
            if len(failures) >= 2:
                job = {
                    "name": name + ".recovery",
                    "role": "production_director",
                    "kind": "recovery",
                    "action": "Diagnose the blocked implementation. Specify exact recovery steps and test. Preserve creative scope or return the plan to its Astra owner.",
                    "inputs": {"failed": job, "errors": failures},
                    "outputs": [],
                    "form": {
                        "fix": "",
                        "retest": "",
                        "agent": assignments.actor_form("production_director"),
                    },
                }
        self.ready.append(job)

    def review(
        self,
        name,
        role,
        needs,
        targets,
        media,
        items,
        *,
        video=False,
        audio=False,
        still=False,
        reference=None,
    ):
        if any(n not in self.done for n in needs):
            return
        observations = {key: {"at": span[0], "observation": ""} for key, span in items.items()}
        self.task(
            name,
            role,
            "Review the actual deliverable in full. Give specific evidence for each item. For revise, name one target, exact fix and retest. Leave pending without access.",
            needs,
            kind="review",
            inputs={
                "media": files(self.root, media),
                "ranges": items,
                "video": video,
                "still": still,
                "audio": audio,
                "compare_against": reference,
                "targets": targets,
                "rechecks": {t: r[-1] for t in targets if (r := edits(self.root, t))},
                "receipts": {n: self.ids[n] for n in needs},
            },
            form={
                "checks": dict.fromkeys(reference.get("tests", {}), "")
                if isinstance(reference, dict)
                else {},
                "reviewer": role,
                "decision": "pending",
                "item": "",
                "watched": False,
                "heard": False,
                **({"inspected": False} if still else {}),
                **({"synchronized": False} if audio and video else {}),
                **({"playback_method": ""} if audio or video or still else {}),
                "items": observations,
                "target": "",
                "fix": "",
                "retest": "",
            },
        )

    def external(self, role, action, **inputs):
        self.ready.append({"role": role, "action": action, "inputs": inputs, "kind": "command"})

    def preproduction(self, through):
        from .assets import voice_file

        root = self.root
        self.task(
            "research.plan",
            "production_director",
            "Specify questions, sources, evidence standard and exclusions.",
            [],
            inputs=read(root, "workflow/brief"),
            form={"questions": "", "sources": "", "method": "", "acceptance": ""},
            kind="plan",
        )
        if self.ready:
            return
        self.task(
            "research.collect",
            "researcher",
            "Execute this research plan. Record claim IDs, evidence and gaps.",
            ["research.plan"],
            inputs={
                "planner": "research.plan",
                "implementation_plan": self.answers["research.plan"],
            },
            form={"plan_receipt": "", "evidence": dict.fromkeys(self.answers["research.plan"], "")},
            outputs=["research.md"],
        )
        self.review(
            "research.review",
            "editorial_reviewer",
            ["research.collect"],
            ["research.collect", "research.plan"],
            ["research.md"],
            {"research": [0, 1]},
            reference={"tests": self.answers["research.plan"]},
        )
        self.task(
            "script.write",
            "story_editor",
            "Write the complete timed script, retention outline and per-section voice directions from the verified research.",
            ["research.review"],
            inputs={"source": "research.md", **read(root, "workflow/brief")},
            outputs=["film.json", "retention.md"],
        )
        if self.ready:
            return
        story = plan.film(root)
        items = ranges(story["sections"])
        self.review(
            "script.review",
            "editorial_reviewer",
            ["script.write"],
            ["script.write"],
            ["film.json", "retention.md", "research.md"],
            items,
        )
        if self.ready or through == "script":
            return
        takes = [relative(root, voice_file(root, s)) for s in story["sections"]]
        self.task(
            "voice.record",
            "narrator",
            "Run voice for the directed sections. Use Gemini only. Preserve every take except the exact rejected recording.",
            ["script.review", "script.write"],
            inputs={"planner": "script.write", "directions": "film.json"},
            form={"plan_receipt": "", "evidence": dict.fromkeys(items, "")},
            outputs=takes,
        )
        self.review(
            "voice.review",
            "editorial_reviewer",
            ["voice.record"],
            ["voice.record", "script.write"],
            takes,
            items,
            audio=True,
            reference={
                "script": "film.json",
                "tests": {section["id"]: section["direction"] for section in story["sections"]},
            },
        )

        if self.ready or through == "voice":
            return
        self.task(
            "scene.plan",
            direction.DIRECTOR,
            "Listen to the approved takes. Select the techniques and visual_parts for each beat in techniques.json. Run dependencies PROJECT and fill every returned plan file. Resolve review requests by ID. Return the selection rationale and listening method.",
            ["voice.review"],
            kind="scene_plan",
            inputs={
                "script": "film.json",
                "research": "research.md",
                "takes": takes,
                "catalog": CATALOG_VERSION,
                "plan_directory": "plans/",
            },
            outputs=["techniques.json"],
            form={"heard": False, "playback_method": "", "selection": ""},
        )

    def direction(self):
        root = self.root
        try:
            plan.locked(root, "techniques")
            folder, _ = direction.current(root)
            assignments.identity({"role": direction.REVIEWER}, read(folder, "review"), self.agents)
            return
        except (ValueError, KeyError, OSError):
            pass
        try:
            paths = dependencies.forms(root, create=True)
            dependencies.forms(root)
            current = direction.snapshot(root)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            self.external(
                "scene_director",
                "Choose techniques and alternatives. Specify visual_parts including exact generation prompts or edit references and preservation instructions. Run dependencies and fill every implementation field.",
                reason=str(exc),
            )
            return
        if (root / "direction/current.json").exists():
            folder, packet = direction.current(root)
            if packet["inputs"] == current:
                report = read(folder, "review")
                state = read(folder, "result") if (folder / "result.json").exists() else {}
                missing = []
                assignments.check_reviewer(direction.REVIEWER, report, missing, self.agents)
                if (
                    missing
                    or report.get("heard") is not True
                    or not direction.specific(report.get("playback_method"))
                ):
                    self.external(
                        "scene_director_reviewer",
                        "Listen to the takes. Review the complete plans and record your host identity and playback method in review.json.",
                        folder=relative(root, folder),
                    )
                elif state.get("requests") and state.get("review") == digest(report):
                    self.external(
                        "scene_director",
                        "Repair each returned plan and respond by ID. Update dependencies.",
                        corrections=relative(root, folder / "corrections.csv"),
                    )
                elif any(r["decision"] == "revise" for r in report["scenes"].values()) or (
                    all(r["decision"] == "approve" for r in report["scenes"].values())
                    and (state.get("status") != "pending" or state.get("review") != digest(report))
                ):
                    self.external(
                        "finishing_editor",
                        "Run seal PROJECT techniques to process the independent review.",
                    )
                else:
                    self.external(
                        "scene_director_reviewer",
                        "Listen to the takes. Inspect the complete plans including dependencies and fill review.json.",
                        folder=relative(root, folder),
                    )
                return
        self.external("finishing_editor", "Run scene-review PROJECT.", plans=paths)

    def visuals(self):
        root = self.root
        scenes = read(root, "techniques")
        plans = dependencies.forms(root)
        self.context = {k: {} for k in ("picture", "music", "sfx")}
        sections = {s["id"]: s for s in plan.film(root)["sections"]}
        from . import pilot

        opening = pilot.opening(scenes)

        def shared_style():
            cycles.build(
                self,
                "style",
                "style_2d",
                "Implement the shared style once.",
                [],
                outputs=["style.json"],
                inputs={"build": plans["style"]},
            )

        from .assets import voice_file

        for section in sections.values():
            take = relative(root, voice_file(root, section))
            self.narration[section["id"]] = {
                "file": take,
                "sha256": self.products["voice.record"][take],
            }
        needs_style = any(s["mode"] == "2d" for s in opening)
        if "style" in plans and needs_style:
            shared_style()
        for scene in opening:
            self.visual(scene, plans["shot/" + scene["id"]], sections[scene["section"]])
        if opening and not pilot.ready(self, opening):
            return
        if "style" in plans and not needs_style:
            shared_style()
        for scene in scenes[len(opening) :]:
            self.visual(scene, plans["shot/" + scene["id"]], sections[scene["section"]])

    def visual(self, s, instructions, section):
        sid, mode = s["id"], s["mode"]
        base = "shots/" + sid
        frames = assembly.count(s)
        host, inserts = recipes.layers(s)
        keys = recipes.keys(s)
        base_keys = [
            k for k in keys if k not in inserts and recipes.BOOK[k]["route"] not in recipes.AUDIO
        ]
        for stage, routes in (
            ("picture", {"speech", "story", "join"}),
            ("music", {"music", "mix", "speech", "join", "story"}),
            ("sfx", {"sfx", "mix", "speech"}),
        ):
            work = recipes.branches(
                s, instructions, [k for k in keys if recipes.BOOK[k]["route"] in routes]
            )
            if work:
                self.context[stage][sid] = work
        art_keys = [k for k in base_keys if recipes.BOOK[k]["route"] == "art"]
        base_keys = [k for k in base_keys if k not in art_keys]
        images = art_direction.directed_images(self.root, s)
        art = []
        if images:
            art = [sid + ".art"]
            cycles.build(
                self,
                art[0],
                "frame_2d",
                "Use artwork PROJECT --shot "
                + sid
                + ". Generate or edit exactly the sealed prompts. Reuse registered masters and complete every reference edit.",
                [],
                inputs={
                    "shot": sid,
                    "parts": images,
                    "source": s["source_plan"],
                    "recipes": recipes.branches(s, instructions, art_keys),
                },
                outputs=["out/" + sid + ".layers.json"],
                department="artwork",
                items=ranges([s]),
                kind="art",
            )
        common = {
            "shot": sid,
            "scene": s,
            "section": section,
            "narration": self.narration[s["section"]],
            "frames": frames,
            "visual_methods": effective_methods(s, images),
            "cue_frames": [
                min(frames - 1, max(0, round(c["at"] * 24) - round(s["start"] * 24)))
                for c in s["choices"]
            ],
        }
        base_art = art if any("placement" not in p and "layer" not in p for p in images) else []
        targets = list(base_art)

        def part(label, role, needs, suffixes, fields, selected=()):
            name = sid + "." + label
            targets.append(name)
            cycles.build(
                self,
                name,
                role,
                "Execute the directed steps in order. Keep supplied assets, cue frames and acceptance tests.",
                needs,
                outputs=[base + x for x in suffixes],
                integrate=label == "render" and host not in selected,
                audio=label == "clip" and recipes.BOOK[host]["route"] == "interview",
                inputs={
                    **common,
                    "build": fields,
                    "recipes": recipes.branches(
                        s, instructions, sorted(selected, key=lambda k: k != host)
                    ),
                },
            )
            return name

        if mode == "3d":
            rig = instructions["cinematography"]
            light_keys = [k for k in base_keys if recipes.BOOK[k]["route"] == "look"]
            camera_keys = [k for k in base_keys if recipes.BOOK[k]["route"] == "camera"]
            set_keys = [k for k in base_keys if recipes.BOOK[k]["route"] in recipes.LAYERS]
            build = part(
                "set",
                "motion_3d",
                base_art,
                [".scene.json"],
                {
                    k: v
                    for k, v in instructions.items()
                    if k in ("subjects", "environment", "components")
                },
                set_keys,
            )
            light = part(
                "light", "lighting_3d", [build], [".lights.json"], rig["lighting"], light_keys
            )
            camera = part(
                "camera",
                "camera_3d",
                [build],
                [".camera.json"],
                {k: v for k, v in rig.items() if k != "lighting"},
                camera_keys,
            )
            last = part(
                "render",
                "motion_3d",
                [build, light, camera],
                [".mp4", ".render.json"],
                instructions["finish"],
                [k for k in base_keys if k not in light_keys + camera_keys + set_keys],
            )
        elif mode == "2d":
            targets.append("style")
            static = [
                k
                for k in base_keys
                if recipes.BOOK[k]["route"] in {"type", "layout", "look", "evidence", "source"}
            ]
            frame = part(
                "frame",
                "frame_2d",
                ["style", *base_art],
                [".frame.json"],
                {
                    k: v
                    for k, v in instructions.items()
                    if k in ("subjects", "background", "components")
                },
                static,
            )
            last = part(
                "render",
                "motion_2d",
                ["style", frame],
                [".motion.json", ".mp4", ".render.json"],
                {
                    k: v
                    for k, v in instructions.items()
                    if k in ("animation", "finish", "components")
                },
                [k for k in base_keys if k not in static],
            )
        else:
            last = part(
                "clip",
                "footage_assignator",
                base_art,
                [".mp4", ".json"],
                {
                    k: v
                    for k, v in instructions.items()
                    if k not in ("techniques", "assembly", "insert_builds")
                },
                base_keys,
            )
        reviewer = {"3d": "motion_3d_reviewer", "2d": "motion_2d_reviewer"}.get(
            mode, "editorial_reviewer"
        )
        base_work = recipes.branches(s, instructions, base_keys)
        clip = base + ".mp4"
        if assembly.combined(s):
            if recipes.BOOK[host]["complex"]:
                self.review(
                    sid + ".base-review",
                    reviewer,
                    [last],
                    list(targets),
                    [clip],
                    ranges([s]),
                    video=True,
                    audio=recipes.BOOK[host]["route"] == "interview",
                    reference={"stage": "base", "scene": sid, "tests": recipes.tests(base_work)},
                )
                last = sid + ".base-review"
            needs = [last]
            if art and not base_art:
                targets.extend(art)
            if any("placement" in p for p in images):
                needs.extend(art)
            for layer in assembly.layers(s, instructions):
                job, approval = self.insert(s, instructions, layer, art)
                needs.append(approval)
                targets.append(job)
            last = sid + ".assemble"
            targets.append(last)
            cycles.build(
                self,
                last,
                "finishing_editor",
                f"Run assemble PROJECT {sid} using the approved components. Preserve all timings and positions.",
                needs,
                inputs={
                    "shot": sid,
                    "scene": s,
                    "visual_methods": effective_methods(s, images),
                    "plan": {"assembly": instructions.get("assembly", {})},
                    "finish": instructions["finish"],
                },
                outputs=[assembly.shot_file(s), base + ".assembly.json"],
                kind="assembly",
            )
            clip = assembly.shot_file(s)
        checks = cycles.integrated(
            self,
            sid,
            last,
            clip,
            audio=not assembly.combined(s) and recipes.BOOK[host]["route"] == "interview",
        )
        self.review(
            sid + ".review",
            reviewer,
            [last, *checks],
            targets,
            [clip],
            ranges([s]),
            video=True,
            audio=not assembly.combined(s) and recipes.BOOK[host]["route"] == "interview",
            reference={
                "scene": sid,
                "test": s["acceptance"],
                "proof": instructions["finish"],
                "tests": recipes.tests(
                    base_work + recipes.branches(s, instructions, art_keys + inserts)
                ),
            },
        )

    def insert(self, scene, plan, layer, art):
        sid = scene["id"]
        key = layer["key"]
        spec = recipes.BOOK[key]
        route = spec["route"]
        name = sid + "." + layer["id"]
        role, reviewer = {
            "motion": ("motion_2d", "motion_2d_reviewer"),
            "spatial": ("motion_3d", "motion_3d_reviewer"),
        }.get(route, ("footage_assignator", "editorial_reviewer"))
        work = recipes.branch(scene, plan, key)
        frames = layer["end_frame"] - layer["first_frame"]
        data = {
            "build": plan["insert_builds"][recipes.label(key)],
            "shot": sid,
            "layer": layer["id"],
            "narration": self.narration[scene["section"]],
            "frames": frames,
            "recipes": [work],
            "key": list(key),
            "source": scene["source_plan"],
        }
        outputs = [layer["file"]]
        if route in ("motion", "spatial"):
            data["virtual"] = assembly.virtual(scene, layer)
            base = "shots/" + layer["id"]
            outputs.extend(
                [
                    base + ".render.json",
                    base + (".motion.json" if route == "motion" else ".scene.json"),
                ]
            )
            if route == "spatial":
                outputs.extend([base + ".lights.json", base + ".camera.json"])
            action = "Build the directed cinema insert and run render PROJECT " + layer["id"] + "."
        else:
            action = "Prepare the directed source range at 24 fps. Keep original speech for interview material."
            outputs.append("shots/" + layer["id"] + ".json")
        parts = [
            p
            for p in art_direction.directed_images(self.root, scene)
            if p.get("layer") == list(key)
        ]
        image_task = art if parts else []
        data["parts"] = parts
        start = (round(24 * scene["start"]) + layer["first_frame"]) / 24
        cycles.build(
            self,
            name,
            role,
            action,
            image_task,
            inputs=data,
            outputs=outputs,
            kind="insert",
            audio=route == "interview",
            items={sid: [start, start + frames / 24]},
        )
        if not spec["complex"]:
            return name, name
        start = (round(24 * scene["start"]) + layer["first_frame"]) / 24
        self.review(
            name + ".review",
            reviewer,
            [name],
            [name, *image_task],
            [layer["file"]],
            {sid: [start, start + frames / 24]},
            video=True,
            audio=route == "interview",
            reference={"stage": "insert", "tests": recipes.tests([work])},
        )
        return name, name + ".review"

    def audio(self, kind, through):
        root = self.root
        music = kind == "music"
        source = "out/" + spotting.CUTS[kind]
        output = "out/Scored.mp4" if music else "out/Effects.mp4"
        director, worker = kind + "_director", kind + "_marker"
        start, collect, select, implement = [
            kind + "." + x for x in ("plan", "collect", "select", "implement")
        ]
        upstream = "picture" if music else "music.review"
        self.task(
            start,
            director,
            "Watch and hear the entire input. Fill the screening form, supply timed draft cues with search terms and instructions for OpenGameArt comparisons.",
            [upstream],
            inputs={
                "movie": source,
                "viewing": "viewing/" + kind + ".json",
                "direction": self.context[kind],
            },
            form={
                "watched": False,
                "heard": False,
                "synchronized": False,
                "playback_method": "",
                "instructions": "",
                "cues": [],
            },
            kind="spot",
        )
        if self.ready:
            return
        draft = self.answers[start]
        active = [c["id"] for c in draft["cues"] if c["category"] != "rest"]
        if active:
            self.task(
                collect,
                worker,
                "Retrieve the requested OpenGameArt alternatives. Run audition against the current draft for each, return movie paths and work pages per cue. Never select a winner.",
                [start],
                inputs={**draft, "planner": start},
                form={
                    "candidates": {c: [] for c in active},
                    "plan_receipt": "",
                    "evidence": dict.fromkeys(active, ""),
                },
                kind="collect",
            )
            if self.ready:
                if read(root, kind) != draft["cues"]:
                    self.ready.clear()
                    self.external(
                        worker,
                        f"Restore {kind}.json to the directed draft before auditioning alternatives.",
                        source="workflow/tasks/" + self.ids[start] + "/result.json",
                    )
                return
            self.task(
                select,
                director,
                "Watch and listen to each in-context comparison. Choose the exact auditioned files and offsets. Keep draft timing, trim and energy. Supply provenance and comparisons in complete cue rows.",
                [collect],
                inputs={"draft": draft, "candidates": self.answers[collect]["candidates"]},
                form={
                    "watched": False,
                    "heard": False,
                    "synchronized": False,
                    "playback_method": "",
                    "cues": draft["cues"],
                },
                kind="select",
            )
            if self.ready:
                return
            movies = [
                c["movie"]
                for choices in self.answers[collect]["candidates"].values()
                for c in choices
            ]
            self.review(
                kind + ".selection-review",
                kind + "_selection_reviewer",
                [select],
                [collect, select, start],
                movies,
                ranges([c for c in draft["cues"] if c["id"] in active]),
                video=True,
                audio=True,
                reference={
                    "options": self.answers[collect],
                    "selection": self.answers[select],
                    "selected_audio": {
                        cue["id"]: self.products[select][cue["file"]]
                        for cue in self.answers[select]["cues"]
                        if cue["category"] != "rest"
                    },
                    "tests": {c["id"]: c["why"] for c in draft["cues"] if c["id"] in active},
                },
            )
            if self.ready:
                return
        chosen = self.answers[select] if active else draft
        changes = [
            r
            for r in edits(root, implement)
            if r.get("plan") == self.done[start] and r.get("selection") == self.done.get(select)
        ]
        cues = next((r["cues"] for r in reversed(changes) if "cues" in r), chosen["cues"])
        if read(root, kind) != cues:
            self.external(
                worker,
                f"Restore {kind}.json verbatim from Astra's approved cues.",
                source=(
                    "workflow/changes/" + implement + ".json"
                    if changes
                    else "workflow/tasks/" + self.ids[select if active else start] + "/result.json"
                ),
            )
            return
        if through == kind + ".selection":
            return
        cycles.build(
            self,
            implement,
            worker,
            "Run seal PROJECT "
            + kind
            + " and "
            + ("preview" if music else "effects")
            + " PROJECT. Keep the approved cue sheet unchanged.",
            [kind + ".selection-review" if active else start],
            department=kind,
            audio=True,
            final=True,
            items=ranges(read(root, "techniques")),
            inputs={
                "sheet": kind + ".json",
                "build": {"instructions": draft["instructions"], "cues": cues},
                "movie": source,
                "recipes": self.timed_recipes(kind),
            },
            outputs=[
                output,
                "locks/" + kind + ".json",
                "out/" + ("score-preview" if music else "mix") + ".wav",
            ],
        )
        checks = cycles.integrated(self, implement, implement, output, audio=True)
        targets = [implement, implement + ".plan", start] + (
            [] if music else ["music.implement", "music.implement.plan", "music.plan"]
        )
        self.review(
            kind + ".review",
            kind + "_reviewer",
            [implement, *checks],
            targets,
            [output],
            ranges(read(root, "techniques")),
            video=True,
            audio=True,
            reference={
                "sheet": kind + ".json",
                "plan": self.answers.get(implement + ".plan", {}),
                "tests": {
                    **recipes.tests(self.timed_recipes(kind)),
                    **self.answers.get(implement + ".plan", {}).get("tests", {}),
                },
            },
        )

    def timed_recipes(self, stage):
        scenes = {s["id"]: s for s in read(self.root, "techniques")}
        # Speech is checked against narrated picture. Story and join cues already
        # have visual components, and are checked again across the actual edit.
        active = {"picture": {"speech"}, "music": {"music", "mix"}, "sfx": {"sfx", "mix"}}[stage]
        return [
            {**r, "scene": scenes[sid], "technique": sid + " / " + r["technique"]}
            for sid, rows in self.context[stage].items()
            for r in rows
            if r["route"] in active
        ]

    def run(self, through=None):
        self.preproduction(through)
        if self.ready or through in ("script", "voice", "scene.plan"):
            return
        self.direction()
        if self.ready:
            return
        self.direction_approved = True
        self.visuals()
        if self.ready or through == "visuals":
            return
        cycles.build(
            self,
            "picture",
            "finishing_editor",
            "Assemble shots.json in order from the reviewed clips and run picture PROJECT.",
            [s["id"] + ".review" for s in read(self.root, "techniques")],
            department="picture",
            audio=True,
            items=ranges(read(self.root, "techniques")),
            inputs={
                "seal": read(self.root, "locks/techniques"),
                "direction": self.context["picture"],
                "recipes": self.timed_recipes("picture"),
                "clips": {s["id"]: assembly.shot_file(s) for s in read(self.root, "techniques")},
            },
            outputs=["shots.json", "out/Picture.mp4", "viewing/music.json"],
        )
        if self.ready:
            return
        cycles.integrated(self, "picture", "picture", "out/Picture.mp4", audio=True)
        for owner, (reviewer, reference, items, targets) in self.techniques.items():
            if reference["techniques"] and reference["techniques"][0]["route"] in (
                "story",
                "join",
                "edit",
                "interview",
            ):
                self.review(
                    owner + ".continuity",
                    reviewer,
                    ["picture", owner],
                    targets + ["picture"],
                    ["out/Picture.mp4"],
                    items,
                    video=True,
                    audio=True,
                    reference=reference,
                )
        if self.ready or through == "picture":
            return
        for kind in ("music", "sfx"):
            self.audio(kind, through)
            if self.ready or through in (kind, kind + ".selection"):
                return
        cycles.brief(
            self,
            "export.plan",
            "export_planner",
            ["sfx.review"],
            {"source": "out/Effects.mp4", "script": "film.json", "voice": "out/narration.wav"},
            ["out/Film.mp4", "out/Voice-only.mp4", "out/English.srt"],
            dict.fromkeys(
                [
                    "subtitle alignment",
                    "chapters",
                    "voice only",
                    "mixed picture",
                    "delivery checks",
                ],
                "",
            ),
        )
        if self.ready or through == "export.plan":
            return
        self.delivery(through)

    def delivery(self, through):
        from . import review

        self.task(
            "export",
            "finishing_editor",
            "Align captions to the script. Export the exact approved mix, voice-only master and English subtitles.",
            ["export.plan"],
            inputs={
                "planner": "export.plan",
                "implementation_plan": self.answers["export.plan"],
                "proof_files": [],
            },
            outputs=["out/Film.mp4", "out/Voice-only.mp4", "out/English.srt"],
            form={
                "plan_receipt": "",
                "evidence": dict.fromkeys(self.answers["export.plan"]["tests"], ""),
            },
        )
        if self.ready or through == "export":
            return
        try:
            status, folder = review.status(self.root)
            _, packet = review.current(self.root)
        except (ValueError, KeyError, OSError):
            self.external(
                "finishing_editor",
                "Report the stale export and request a new export via the workflow.",
            )
            return
        if status == "passed":
            return
        if status == "changes requested":
            self.external(
                "production_director",
                "Route exact repairs through the affected stage. Reopen affected tasks with return-task.",
                requests=relative(self.root, folder / "fixes.csv"),
            )
            return
        for group, tasks in packet["assignments"].items():
            if tasks or group in ("music", "sfx"):
                gaps, issues = review.evaluate(group, read(folder, group), packet, self.agents)
                if gaps and not issues:
                    self.external(
                        review.ROLES[group][0],
                        "Review the actual master and complete your independent playback form.",
                        folder=relative(self.root, folder),
                    )
        if not self.ready:
            self.external("finishing_editor", "Run verify PROJECT and return the current verdict.")


def gate(root, through, *, contexts=None):
    if not enabled(root):
        return None
    run = Run(root)
    run.run(through)
    require(
        not run.ready,
        f"Workflow blocked before {through}. Run next PROJECT for missing or stale assignments.",
    )
    if contexts is not None:
        contexts.update(run.agents)
    return digest(run.done)


def describe_ready(root, run):
    """Compute the entire frontier without writing specialist handoffs."""
    from .codex import spawn
    from .routing import profiles

    routes = profiles()
    result = []
    for job in run.ready:
        role = job["role"]
        entry = {"role": role, **assignments.resolve(role, routes), "action": job["action"]}
        if job["kind"] == "command":
            result.append({**entry, **job["inputs"]})
            continue
        if job["name"] == "voice.record":
            # Operational guidance belongs outside the hashed job and its existing receipts.
            entry["action"] += (
                " The voice command automatically tries the next Gemini key on HTTP 429. "
                "Continue after a successful switch. If all keys reach quota, keep the task "
                "pending and resume after quota returns or a key is added."
            )
        folder = attempt_path(root, job)
        result.append(
            {
                **entry,
                "task": folder.name,
                "name": job["name"],
                "folder": relative(root, folder),
                "instructions": relative(root, folder / "instructions.md"),
                "retry": (folder / "failures.json").exists(),
            }
        )
    for item in result:
        item["spawn"] = spawn(root, item)
    return result


def ready(root, only=None):
    require(enabled(root), "Legacy project. Run enable PROJECT to start reviewed production.")
    run = Run(root)
    run.run()
    selected = set(only or [])
    if only:
        scenes = read(root, "techniques")
        require(selected <= {s["id"] for s in scenes}, "Unknown shot")
        if any(s["mode"] == "2d" and s["id"] in selected for s in scenes):
            selected.add("style")
    entries = describe_ready(root, run)
    delegation.snapshot(root, run, entries)
    result = []
    for job, item in zip(run.ready, entries, strict=True):
        if selected and item.get("name", "").split(".")[0] not in selected:
            continue
        result.append(item)
        if job["kind"] == "command":
            continue
        folder = attempt_path(root, job)
        save(folder / "job.json", job)
        assignments.handoff(folder, job)
        if job["form"] and not (folder / "answer.json").exists():
            save(folder / "answer.json", job["form"])
    return result


def collecting(root, kind):
    if enabled(root):
        run = Run(root)
        run.run(kind + ".selection")
        require(
            any(job.get("name") == kind + ".collect" for job in run.ready),
            f"Wait for Astra's {kind} plan before collecting alternatives",
        )
        require(
            read(root, kind) == run.answers[kind + ".plan"]["cues"],
            "Keep the directed search and cue timing unchanged",
        )


def require_work(root, name, through):
    """CLI operations must wait for the exact worker assignment, even on direct invocation."""
    if not enabled(root):
        return
    run = Run(root)
    run.run(through)
    require(
        any(j.get("name") == name for j in run.ready),
        f"Workflow blocked before {name}. Run next PROJECT for the assigned plan and approvals.",
    )


def clarify(root, task, question, dependency=None):
    job, _, run = pending(root, task)
    require(
        assignments.expected(job["role"]) == assignments.TERRA,
        "Only Terra workers can request clarification",
    )
    require(direction.specific(question), "Describe the missing decision")
    name = job["name"]
    target = job["inputs"].get("planner")
    require(target in job["upstream"], "Missing Astra owner")
    if dependency:
        # A later worker may discover a problem in a previously reviewed input.
        # Keep the repair on that input's original Astra branch.
        target = dependency + ".plan"
        require(
            dependency in job["upstream"] and run.answers.get(target, {}).get("render_specs"),
            "Choose a direct dependency with an Astra render plan",
        )
    change(root, target, {"request": task, "question": question, "worker": name})


def render_ready(root, sid):
    if enabled(root):
        run = Run(root)
        run.run("visuals")
        job = next((j for j in run.ready if j.get("name") == sid + ".render"), None)
        require(job, f"{sid} rendering must wait for its dependencies. Run next PROJECT.")
        render_specs.verify(root, job)


def pending(root, task):
    require(enabled(root), "Enable the workflow first")
    run = Run(root)
    run.run()
    job = next((j for j in run.ready if j["kind"] != "command" and digest(j) == task), None)
    require(job, "Task is stale, complete or blocked. Run next PROJECT.")
    folder = attempt_path(root, job)
    require(read(folder, "job") == job, "Changed job. Run next PROJECT.")
    return job, folder, run


def fail(root, task, reason):
    from .routing import WORKERS, profiles

    job, folder, _ = pending(root, task)
    require(
        assignments.resolve(job["role"], profiles())["model"] in WORKERS,
        "Only a worker can report an execution failure",
    )
    require(direction.specific(reason), "Describe the failure")
    failures = read(folder, "failures") if (folder / "failures.json").exists() else []
    save(folder / "failures.json", [*failures, reason])
    from .codex import task_name

    delegation.append(
        root,
        "failed",
        task_name=task_name(root, job["role"], task, bool(failures)),
        name=job["name"],
        task=task,
        role=job["role"],
    )


def change(root, target, request):
    save(root / f"workflow/changes/{target}.json", [*edits(root, target), request])


def return_task(root, target, request_id):
    """Apply a final reviewer's instructions to one upstream job."""
    from . import review

    status, folder = review.status(root)
    require(status == "changes requested", "No current final repairs")
    issue = next((i for i in read(folder, "requests") if i["id"] == request_id), None)
    require(issue, "Unknown final correction")
    run = Run(root)
    run.run("sfx")
    require(target in run.done, "Unknown task")
    allowed = {
        "music_marker": ["music.plan"],
        "sfx_marker": ["sfx.plan"],
        "camera_3d": ["camera"],
        "lighting_3d": ["light"],
        "motion_3d": ["set", "render"],
        "motion_2d": ["render"],
        "frame_2d": ["frame"],
        "style_2d": ["style"],
    }
    options = allowed.get(issue["worker"], [])
    shots = {s["id"] for s in read(root, "techniques") if plan.intersects(s, issue)}
    if issue.get("image_edit"):
        require(
            target in {sid + ".art" for sid in shots}, "Return the edit to the affected artwork job"
        )
        art_direction.bind_correction(root, target, issue)
    elif issue.get("component"):
        require(target == issue["component"], "Return the correction to the displayed component")
    else:
        require(
            target in options or any(target == sid + "." + key for sid in shots for key in options),
            "Return the correction to its assigned worker and shot",
        )
    change(root, target, issue)


def playable(path, video=True, audio=True, frames=None):
    from .export import probe

    info = probe(path)
    streams = {s["codec_type"]: s for s in info["streams"]}
    require(
        (not audio or "audio" in streams) and (not video or "video" in streams),
        f"Missing playback stream in {path.name}",
    )
    if frames is not None:
        from fractions import Fraction

        require(
            int(streams["video"]["nb_frames"]) == frames
            and Fraction(streams["video"]["avg_frame_rate"]) == 24,
            f"Wrong frame count or rate in {path.name}",
        )


def playback(answer, video=True, audio=True):
    if video:
        require(answer.get("watched") is True, "Actual video playback required")
    if audio:
        require(answer.get("heard") is True, "Actual listening required")


def validate_draft(root, kind, cues):
    story = plan.film(root)
    if kind == "music":
        plan.score(root, story, cues)
    else:
        plan.rows(cues, story["target_seconds"])
        for c in cues:
            direction.details(c, c["id"], "category", "search", "why", "music")
            require(c["category"] != "rest", "Omit silent SFX entries")
            plan.check_asset(root, c, False)
            require(
                any(
                    q["id"] == c["music"] and q["start"] <= c["start"] < q["end"]
                    for q in read(root, "music")
                ),
                "SFX needs the active music ID",
            )


def validate_cues(root, kind, cues):
    validate_draft(root, kind, cues)
    screening = read(root, read(root, "viewing/" + kind)["form"][:-5])
    spotting.validate_viewing(
        read(root, "techniques"), cues, screening, screening["cut"], kind, True
    )
    for c in cues:
        if c["category"] != "rest":
            plan.check_asset(root, c, True, audio=True)


def candidates(root, job, answer):
    from .opengameart import WORK
    from .sound import audition_key

    kind = job["name"].split(".")[0]
    cut = spotting.viewing(root, kind, complete=False)
    choices = answer["candidates"]
    draft = {q["id"]: q for q in job["inputs"]["cues"]}
    require(choices.keys() == job["form"]["candidates"].keys(), "Compare each active cue")
    names = []
    for cue, rows in choices.items():
        require(isinstance(rows, list) and len(rows) >= 2, f"Audition two alternatives for {cue}")
        versions = set()
        for row in rows:
            path = row["movie"]
            require(
                WORK.fullmatch(row["source"])
                and path.startswith(f"out/auditions/{cue}-")
                and path.endswith(".mp4"),
                "Use an OpenGameArt work page and the audition movie",
            )
            local(root, path)
            report = read(root, path[:-4])
            proposal = dict(draft[cue], file=report["file"], offset=report["offset"])
            key = audition_key(kind, cut, proposal, report["audio_hash"])
            require(
                path == f"out/auditions/{key}.mp4"
                and report["kind"] == kind
                and report["cut"] == cut
                and report["cue"] == cue
                and report["audio_hash"] == checksum(local(root, report["file"]))
                and report["movie_hash"] == checksum(local(root, path)),
                "Stale audition",
            )
            versions.add((report["audio_hash"], report["offset"]))
            names.extend([path, path[:-4] + ".json", report["file"]])
        require(len(versions) >= 2, "Compare distinct excerpts")
    return names


def select(root, job, answer):
    playback(answer)
    kind = job["name"].split(".")[0]
    choices = job["inputs"]["candidates"]
    cues = answer["cues"]
    validate_cues(root, kind, cues)
    require(
        [q["id"] for q in cues] == [q["id"] for q in job["inputs"]["draft"]["cues"]],
        "Keep the planned cue IDs",
    )
    names = []
    for q, draft in zip(cues, job["inputs"]["draft"]["cues"], strict=True):
        require(
            (q["category"] == "rest") == (draft["category"] == "rest")
            and q["start"] == draft["start"]
            and q["end"] == draft["end"]
            and q.get("trim_db", 0) == draft.get("trim_db", 0)
            and (kind != "music" or q.get("energy") == draft.get("energy")),
            "Keep the auditioned timing, trim and energy. Return changes to sound direction.",
        )
        if q["category"] == "rest":
            continue
        options = [(row["source"], read(root, row["movie"][:-4])) for row in choices[q["id"]]]
        require(
            any(
                src == q["source"]
                and report["file"] == q["file"]
                and report["offset"] == q["offset"]
                for src, report in options
            ),
            "Choose an auditioned work and excerpt",
        )
        names.extend([q["file"], q["license_file"]])
    save(root / (kind + ".json"), cues)
    return names


def rejection_key(job, item=None):
    data = job["inputs"]
    if job["name"].endswith(".selection-review"):
        # Only changes to the chosen sound and audible edit count as a new choice.
        reference = data["compare_against"]
        return digest(
            [
                [
                    reference["selected_audio"][cue["id"]],
                    cue["offset"],
                    cue["start"],
                    cue["end"],
                    cue.get("energy") if job["name"].startswith("music.") else None,
                    cue.get("trim_db", 0),
                ]
                for cue in reference["selection"]["cues"]
                if cue["category"] != "rest" and (item is None or item == cue["id"])
            ]
        )
    return sorted(data["media"].values())


def check_voice_timing(root):
    """A rejected overrun can be fixed by changing the actual section boundary."""
    import wave

    from .assets import voice_file

    for section in plan.film(root)["sections"]:
        try:
            with wave.open(str(voice_file(root, section)), "rb") as take:
                frames, rate = take.getnframes(), take.getframerate()
        except (EOFError, wave.Error) as exc:
            raise ValueError(f"{section['id']} has an unreadable narration WAV") from exc
        require(frames > 0 and rate > 0, f"{section['id']} has an empty narration WAV")
        available = round((section["end"] - section["start"]) * rate)
        require(
            frames <= available,
            f"{section['id']} narration runs long. Return timing to script.write before approval.",
        )


def same_rejection(root, job, correction):
    """Retiming is a valid script correction. A retake must change the affected audio."""
    if job["name"] == "voice.review":
        request = correction["request"]
        prior = read(local(root, "workflow/tasks/" + request), "job")
        require(digest(prior) == request and prior["name"] == job["name"], "Invalid prior review")
        item = correction["item"]

        def placement(inputs):
            # voice_file names end in the request digest. IDs may contain hyphens.
            audio = sorted(
                value
                for path, value in inputs["media"].items()
                if path.rsplit("-", 1)[0] == "voice/" + item
            )
            if correction["target"] == "voice.record":
                return audio
            return inputs["ranges"].get(item), audio

        return placement(prior["inputs"]) == placement(job["inputs"])
    return correction.get("rejected") == rejection_key(job, correction.get("rejected_item"))


def evaluate(root, job, answer):
    data = job["inputs"]
    require(answer["reviewer"] == job["role"], "Wrong reviewer for this assignment")
    playback(answer, data["video"], data["audio"])
    require(answer["items"].keys() == data["ranges"].keys(), "Cover every assigned item")
    notes = set()
    for key, (a, b) in data["ranges"].items():
        item = answer["items"][key]
        direction.details(item, key, "observation")
        require(plan.number(item["at"]) and a <= item["at"] < b, f"Invalid time for {key}")
        notes.add(" ".join(item["observation"].casefold().split()))
    require(len(notes) == len(data["ranges"]), "Give distinct observations for each item")
    if answer["decision"] == "approve":
        require(
            not any(answer.get(k) for k in ("fix", "target", "retest", "cues", "image_edit")),
            "Resolve outstanding corrections before approval",
        )
        if job["name"] == "voice.review":
            check_voice_timing(root)
        for target in data["targets"]:
            for correction in edits(root, target):
                if correction.get("screening") != job["name"]:
                    continue
                require(
                    not same_rejection(root, job, correction),
                    "Re-render the rejected result before approval",
                )
        return
    require(
        answer["decision"] == "revise",
        "Approval or revision required. Leave pending without playback.",
    )
    if len(data["ranges"]) == 1:
        answer["item"] = next(iter(data["ranges"]))
    require(answer["item"] in data["ranges"], "Identify the item with the timecoded defect")
    answer["at"] = answer["items"][answer["item"]]["at"]
    target = answer["target"]
    require(target in data["targets"], "Route the repair to an assigned dependency")
    direction.details(answer, target, "fix", "retest")
    if target.endswith(".art"):
        art_direction.bind_correction(root, target, answer)
    else:
        require(not answer.get("image_edit"), "Send image corrections to the listed .art task")
    if target in ("music.implement", "sfx.implement"):
        kind = target.split(".")[0]
        old = read(root, kind)
        cues = answer.get("cues")
        require(
            isinstance(cues, list) and cues != old, "Supply the corrected cue sheet for the worker"
        )
        validate_cues(root, kind, cues)

        def selections(rows):
            return [(c["id"], c.get("file"), c.get("source")) for c in rows]

        require(selections(old) == selections(cues), "Reopen the sound plan to change assets")
        run = Run(root)
        run.run(kind + ".selection")
        answer["plan"] = run.done[kind + ".plan"]
        answer["selection"] = run.done.get(kind + ".select")
        save(root / (kind + ".json"), cues)
    if target in ("music.collect", "sfx.collect"):
        kind = target.split(".")[0]
        current = Run(root)
        current.run(kind + ".selection")
        save(root / (kind + ".json"), current.answers[kind + ".plan"]["cues"])
    if target == "voice.record":
        from .assets import voice_file

        section = next(s for s in plan.film(root)["sections"] if s["id"] == answer["item"])
        answer["retake"] = checksum(voice_file(root, section))
    change(
        root,
        target,
        {
            **answer,
            "screening": job["name"],
            "request": digest(job),
            "rejected": rejection_key(job, answer["item"]),
            "rejected_item": answer["item"],
        },
    )


def complete(root, task, *, launch_name=None):
    job, folder, run = pending(root, task)
    answer = read(folder, "answer") if job["form"] else {}
    require(
        isinstance(answer, dict) and job["form"].keys() <= answer.keys(),
        "Complete the generated answer form",
    )
    from .codex import task_name
    from .routing import profiles

    assignments.resolve(job["role"], profiles())
    assignments.identity(
        job,
        answer,
        run.agents,
        task_name=launch_name
        or task_name(root, job["role"], task, (folder / "failures.json").exists()),
    )
    if assignments.expected(job["role"]) == assignments.TERRA:
        require("art_request" not in answer, "Only an Astra shot planner can submit an art_request")
        require(
            answer.keys() == job["form"].keys(),
            "Terra cannot add fields or override the assigned plan",
        )
    if "art_request" in answer:
        art_direction.request_art(root, job, answer)
        change(
            root,
            "scene.plan",
            {"request": task, "shot": job["inputs"]["shot"], "art_request": answer["art_request"]},
        )
        return
    if "execution" in job["form"]:
        dependencies.check(job["form"]["execution"], answer["execution"], "Execution evidence")
    cycles.validate_answer(root, job, answer)
    category = job["kind"]
    name = job["name"]
    outputs = list(job["outputs"])
    if category == "implementation_plan":
        # Existing references cannot be swapped by the worker. Assets commissioned
        # in this plan are captured on implementation, before the first inspection.
        outputs.extend(
            path
            for path in render_specs.assets(answer.get("render_specs", {}))
            if local(root, path).is_file()
        )
    elif render_specs.assigned(job):
        outputs.extend(render_specs.assets(render_specs.assigned(job)))
    if category == "scene_plan":
        from . import dialogue

        playback(answer, video=False)
        direction.details(answer, name, "playback_method", "selection")
        paths = dependencies.forms(root, create=True)
        implementation = dependencies.forms(root)
        scenes = read(root, "techniques")
        outputs.extend(paths.values())
        for scene in scenes:
            outputs.extend(dialogue.sources(root, scene))
            outputs.extend(p["reference"] for p in art_direction.images(scene) if "reference" in p)
        if (root / "direction/current.json").exists():
            directory, packet = direction.current(root)
            if (directory / "result.json").exists():
                result = read(directory, "result")
                if result["status"] != "approved":
                    direction.require_corrections(
                        scenes, packet["requests"] + result["requests"], implementation
                    )
    elif category == "art":
        from . import assets

        sid = job["inputs"]["shot"]
        index = assets.layer_index(root, sid)
        require(
            read(root, "out/" + sid + ".layers") == {"ready": True, "layers": index},
            "Run artwork to register the exact layers",
        )
        for item in index.values():
            outputs.extend([item["file"], item["file"][:-4] + ".json"])
    elif category == "insert":
        data = job["inputs"]
        scene = next(s for s in read(root, "techniques") if s["id"] == data["shot"])
        playable(
            local(root, outputs[0]),
            audio=data["recipes"][0]["route"] == "interview",
            frames=data["frames"],
        )
        if "virtual" in data:
            verify_render(root, job)
            art_direction.check_bindings(root, scene, data["key"], data["layer"])
    elif category == "assembly":
        data = job["inputs"]
        assembly.verify(root, data["scene"], data["plan"])
        playable(local(root, outputs[0]), audio=False, frames=assembly.count(data["scene"]))
    elif category == "review":
        evaluate(root, job, answer)
    elif category == "recovery":
        direction.details(answer, name, "fix", "retest")
        change(root, job["inputs"]["failed"]["name"], {"request": task, **answer})
    elif category == "plan":
        direction.details(answer, name, *(k for k in job["form"] if k != "agent"))
    elif category == "spot":
        playback(answer)
        kind = name.split(".")[0]
        direction.details(answer, name, "instructions")
        cues = answer["cues"]
        plan.rows(cues, plan.film(root)["target_seconds"])
        require(kind != "music" or cues, "Plan a score")
        for c in cues:
            if c["category"] != "rest":
                direction.details(c, c["id"], "search", "category", "why")
        spotting.viewing(root, kind, complete=False)
        path = read(root, "viewing/" + kind)["form"]
        screening = read(root, path[:-5])
        spotting.validate_viewing(
            read(root, "techniques"), cues, screening, screening["cut"], kind, True
        )
        validate_draft(root, kind, cues)
        outputs.append(path)
        save(root / (kind + ".json"), cues)
    elif category == "collect":
        require(
            read(root, name.split(".")[0]) == job["inputs"]["cues"],
            "Changed the directed draft during collection",
        )
        outputs.extend(candidates(root, job, answer))
    elif category == "select":
        outputs.extend(select(root, job, answer))
    elif name == "script.write":
        story = plan.film(root)
        coverage.leads(root, story)
        require(
            story["target_seconds"] == job["inputs"]["target_seconds"], "Preserve requested runtime"
        )
        require(len(story["sections"]) >= 2, "Write at least two independently spoken sections")
    elif name == "voice.record":
        for section, path in zip(plan.film(root)["sections"], outputs, strict=True):
            take = local(root, path)
            playable(take, video=False)
            for correction in job["corrections"]:
                if correction.get("item") == section["id"] and "retake" in correction:
                    require(
                        checksum(take) != correction["retake"],
                        "Replace the rejected narration take",
                    )
    elif name == "export":
        require(
            checksum(root / "out/Film.mp4") == checksum(root / "out/Effects.mp4"),
            "Export the reviewed mix unchanged",
        )
        from .review import check_current, current

        _, packet = current(root)
        require(packet.get("queued"), "Export a current queued master for independent review")
        check_current(root, packet)
        outputs.append("captions.json")
    elif name == "picture":
        rows = read(root, "shots")
        clips = job["inputs"]["clips"]
        require(
            [r["id"] for r in rows] == list(clips)
            and all(r["file"] == clips[r["id"]] and r["offset"] == 0 for r in rows),
            "Picture must use the approved clips in order at offset zero",
        )
        spotting.viewing_inputs(root, "music")
        playable(root / "out/Picture.mp4", frames=round(plan.film(root)["target_seconds"] * 24))
    elif name in ("music.implement", "sfx.implement"):
        kind = name.split(".")[0]
        plan.locked(root, kind)
        playable(local(root, outputs[0]), frames=round(plan.film(root)["target_seconds"] * 24))
        check_cut(root, kind)
        outputs.append("out/" + kind + "-screening.json")
        if kind == "music":
            spotting.viewing_inputs(root, "sfx")
            outputs.append("viewing/sfx.json")
        else:
            outputs.extend(["out/narration.wav", "out/music-bed.wav", "out/effects.wav"])
    elif name.endswith((".clip", ".render")):
        data = job["inputs"]
        scene = data["scene"]
        art_direction.check_bindings(root, scene)
        playable(
            root / f"shots/{scene['id']}.mp4",
            audio=recipes.BOOK[recipes.layers(scene)[0]]["route"] == "interview",
            frames=data["frames"],
        )
        verify_render(root, job)
    for path in outputs:
        if path.endswith(".json"):
            read(root, path[:-5])
    hashes = files(root, outputs)
    result = {
        "task": task,
        "answer": answer,
        "files": hashes,
        "receipt": digest([task, answer, hashes]),
    }
    save(folder / (result["receipt"] + ".json"), result)
    save(folder / "result.json", result)
    delegation.append(
        root,
        "completed",
        task_name=task_name(root, job["role"], task, (folder / "failures.json").exists()),
        task=task,
        name=name,
        role=job["role"],
        context=answer["agent"]["context"],
        receipt=result["receipt"],
    )


def cut_record(root, kind):
    movie, stem = ("Scored", "score-preview") if kind == "music" else ("Effects", "mix")
    return {
        "lock": read(root, "locks/" + kind),
        "movie": checksum(root / f"out/{movie}.mp4"),
        "audio": checksum(root / f"out/{stem}.wav"),
    }


def check_cut(root, kind):
    require(
        read(root, "out/" + kind + "-screening") == cut_record(root, kind),
        "Rebuild the current sound screening",
    )
