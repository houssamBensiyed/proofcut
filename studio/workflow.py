"""Offline production queue. Codex delegates, Python checks files and orders work."""

from . import art_direction, assembly, dependencies, direction, plan, recipes, spotting
from .plan import digest, local, read, require, save
from .spotting import checksum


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


def ranges(rows):
    return {s["id"]: [s["start"], s["end"]] for s in rows}


def record(root, job):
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
    except (ValueError, OSError):
        return None
    return result


class Run:
    def __init__(self, root):
        self.root = root
        self.ready = []
        self.done = {}
        self.answers = {}
        self.ids = {}

    def task(self, name, role, action, needs, *, outputs=(), inputs=None, form=None, kind="work"):
        if any(n not in self.done for n in needs):
            return
        if (inputs or {}).get("recipes"):
            form = {
                **(form or {}),
                "execution": {
                    r["technique"]: dict.fromkeys(r["implementation"], "")
                    for r in inputs["recipes"]
                },
            }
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
        self.ids[name] = digest(job)
        result = record(self.root, job)
        if result:
            self.done[name] = result["receipt"]
            self.answers[name] = result["answer"]
            return
        folder = attempt_path(self.root, job)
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
                    "form": {"fix": "", "retest": ""},
                }
        self.ready.append(job)

    def review(
        self, name, role, needs, targets, media, items, *, video=False, audio=False, reference=None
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
                "audio": audio,
                "compare_against": reference,
                "targets": targets,
                "rechecks": {t: r[-1] for t in targets if (r := edits(self.root, t))},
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
            inputs=self.answers["research.plan"],
            outputs=["research.md"],
        )
        self.review(
            "research.review",
            "editorial_reviewer",
            ["research.collect"],
            ["research.collect", "research.plan"],
            ["research.md"],
            {"research": [0, 1]},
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
            "Run voice for the directed sections. Use Gemini only, preserve cached takes.",
            ["script.review"],
            inputs={"directions": "film.json"},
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
        )

    def direction(self):
        root = self.root
        try:
            plan.locked(root, "techniques")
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
                if state.get("requests") and state.get("review") == digest(report):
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
        if "style" in plans:
            self.task(
                "style",
                "style_2d",
                "Implement the shared style once.",
                [],
                outputs=["style.json"],
                inputs=plans["style"],
            )
        for scene in scenes:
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
            self.task(
                art[0],
                "frame_2d",
                "Use artwork PROJECT --shot "
                + sid
                + ". Generate or edit exactly the sealed prompts. Reuse registered masters and complete every reference edit.",
                [],
                inputs={
                    "shot": sid,
                    "parts": images,
                    "recipes": recipes.branches(s, instructions, art_keys),
                },
                outputs=["out/" + sid + ".layers.json"],
                kind="art",
            )
        common = {
            "shot": sid,
            "scene": s,
            "section": section,
            "frames": frames,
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
            self.task(
                name,
                role,
                "Execute the directed steps in order. Keep supplied assets, cue frames and acceptance tests.",
                needs,
                outputs=[base + x for x in suffixes],
                inputs={
                    **common,
                    "build": fields,
                    "recipes": recipes.branches(s, instructions, selected),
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
                [light, camera],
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
                [frame],
                [".motion.json", ".mp4"],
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
            self.task(
                last,
                "finishing_editor",
                f"Run assemble PROJECT {sid} using the approved components. Preserve all timings and positions.",
                needs,
                inputs={
                    "shot": sid,
                    "scene": s,
                    "plan": {"assembly": instructions.get("assembly", {})},
                    "finish": instructions["finish"],
                },
                outputs=[assembly.shot_file(s), base + ".assembly.json"],
                kind="assembly",
            )
            clip = assembly.shot_file(s)
        self.review(
            sid + ".review",
            reviewer,
            [last],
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
        parts = [p for p in art_direction.images(scene) if p.get("layer") == list(key)]
        image_task = art if parts else []
        data["parts"] = [p["id"] for p in parts]
        self.task(name, role, action, image_task, inputs=data, outputs=outputs, kind="insert")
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
            form={"watched": False, "heard": False, "instructions": "", "cues": []},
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
                "Retrieve the requested OpenGameArt alternatives. Run audition for each, return movie paths and work pages per cue. Never select a winner.",
                [start],
                inputs=draft,
                form={"candidates": {c: [] for c in active}},
                kind="collect",
            )
            if self.ready:
                return
            self.task(
                select,
                director,
                "Watch and listen to each in-context comparison. Specify exact winning files, offsets, timing, trim, provenance and fades in complete cue rows.",
                [collect],
                inputs={"draft": draft, **self.answers[collect]},
                form={"watched": False, "heard": False, "cues": draft["cues"]},
                kind="select",
            )
            if self.ready:
                return
        chosen = self.answers[select] if active else draft
        changes = [r for r in edits(root, implement) if r.get("plan") == self.done[start]]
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
        self.task(
            implement,
            worker,
            "Run seal PROJECT "
            + kind
            + " and "
            + ("preview" if music else "effects")
            + " PROJECT. Keep the approved cue sheet unchanged.",
            [select if active else start],
            inputs={"sheet": kind + ".json", "recipes": self.timed_recipes(kind)},
            outputs=[
                output,
                "locks/" + kind + ".json",
                "out/" + ("score-preview" if music else "mix") + ".wav",
            ],
        )
        targets = [implement, start] + ([] if music else ["music.implement", "music.plan"])
        self.review(
            kind + ".review",
            kind + "_reviewer",
            [implement],
            targets,
            [output],
            ranges(read(root, "techniques")),
            video=True,
            audio=True,
            reference={"sheet": kind + ".json", "tests": recipes.tests(self.timed_recipes(kind))},
        )

    def timed_recipes(self, stage):
        return [
            {**r, "technique": sid + " / " + r["technique"]}
            for sid, rows in self.context[stage].items()
            for r in rows
        ]

    def run(self, through=None):
        self.preproduction(through)
        if self.ready or through in ("script", "voice"):
            return
        self.direction()
        if self.ready:
            return
        self.visuals()
        if self.ready or through == "visuals":
            return
        self.task(
            "picture",
            "finishing_editor",
            "Assemble shots.json in order from the reviewed clips and run picture PROJECT.",
            [s["id"] + ".review" for s in read(self.root, "techniques")],
            inputs={
                "seal": read(self.root, "locks/techniques"),
                "recipes": self.timed_recipes("picture"),
                "clips": {s["id"]: assembly.shot_file(s) for s in read(self.root, "techniques")},
            },
            outputs=["shots.json", "out/Picture.mp4", "viewing/music.json"],
        )
        if self.ready:
            return
        for kind in ("music", "sfx"):
            self.audio(kind, through)
            if self.ready or through in (kind, kind + ".selection"):
                return
        self.delivery()

    def delivery(self):
        from . import review

        try:
            status, folder = review.status(self.root)
            _, packet = review.current(self.root)
        except (ValueError, KeyError, OSError):
            self.external(
                "finishing_editor",
                "Align captions and run export PROJECT. Return the master and review packet.",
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
                gaps, issues = review.evaluate(group, read(folder, group), packet)
                if gaps and not issues:
                    self.external(
                        review.ROLES[group][0],
                        "Review the actual master and complete your independent playback form.",
                        folder=relative(self.root, folder),
                    )
        if not self.ready:
            self.external("finishing_editor", "Run verify PROJECT and return the current verdict.")


def gate(root, through):
    if not enabled(root):
        return None
    run = Run(root)
    run.run(through)
    require(
        not run.ready,
        f"Workflow blocked before {through}. Run next PROJECT for the current assignments.",
    )
    return digest(run.done)


def ready(root, only=None):
    from .routing import profiles

    require(enabled(root), "Legacy project. Run enable PROJECT to start reviewed production.")
    routes = profiles()
    run = Run(root)
    run.run()
    if only:
        require(set(only) <= {s["id"] for s in read(root, "techniques")}, "Unknown shot")
    result = []
    shared = only and any(s["mode"] == "2d" and s["id"] in only for s in read(root, "techniques"))
    for job in run.ready:
        if (
            only
            and not (job.get("name") == "style" and shared)
            and job.get("name", "").split(".")[0] not in only
        ):
            continue
        role = job["role"]
        entry = {"role": role, **routes[role], "action": job["action"]}
        if job["kind"] == "command":
            result.append({**entry, **job["inputs"]})
            continue
        folder = attempt_path(root, job)
        save(folder / "job.json", job)
        if job["form"] and not (folder / "answer.json").exists():
            save(folder / "answer.json", job["form"])
        result.append(
            {
                **entry,
                "task": folder.name,
                "name": job["name"],
                "folder": relative(root, folder),
                "retry": (folder / "failures.json").exists(),
            }
        )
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


def render_ready(root, sid):
    if enabled(root):
        run = Run(root)
        run.run("visuals")
        require(
            any(job.get("name") == sid + ".render" for job in run.ready)
            or sid + ".render" in run.done,
            f"{sid} rendering must wait for its dependencies. Run next PROJECT.",
        )


def pending(root, task):
    require(enabled(root), "Enable the workflow first")
    run = Run(root)
    run.run()
    job = next((j for j in run.ready if j["kind"] != "command" and digest(j) == task), None)
    require(job, "Task is stale, complete or blocked. Run next PROJECT.")
    folder = attempt_path(root, job)
    require(read(folder, "job") == job, "Changed job. Run next PROJECT.")
    return job, folder


def fail(root, task, reason):
    from .routing import WORKERS, profiles

    job, folder = pending(root, task)
    require(
        profiles()[job["role"]]["model"] in WORKERS, "Only a worker can report an execution failure"
    )
    require(direction.specific(reason), "Describe the failure")
    failures = read(folder, "failures") if (folder / "failures.json").exists() else []
    save(folder / "failures.json", [*failures, reason])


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

    kind = job["name"].split(".")[0]
    cut = spotting.viewing(root, kind, complete=False)
    choices = answer["candidates"]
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
            require(
                report["kind"] == kind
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
    for q in cues:
        if q["category"] == "rest":
            require(q["id"] not in choices, "Do not silently drop a planned cue")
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


def evaluate(root, job, answer):
    data = job["inputs"]
    require(answer["reviewer"] == job["role"], "Wrong reviewer for this assignment")
    playback(answer, data["video"], data["audio"])
    dependencies.check(job["form"]["checks"], answer["checks"], "Playback evidence")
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
        for previous in data["rechecks"].values():
            forbidden = previous.get("rejected", {})
            require(
                not forbidden or forbidden != data["media"],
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
        save(root / (kind + ".json"), cues)
    change(root, target, {**answer, "request": digest(job), "rejected": data["media"]})


def complete(root, task):
    job, folder = pending(root, task)
    answer = read(folder, "answer") if job["form"] else {}
    require(
        isinstance(answer, dict) and job["form"].keys() <= answer.keys(),
        "Complete the generated answer form",
    )
    if "execution" in job["form"]:
        dependencies.check(job["form"]["execution"], answer["execution"], "Execution evidence")
    category = job["kind"]
    name = job["name"]
    outputs = list(job["outputs"])
    if category == "art":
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
            from .cinema.engine import signature
            from .three import fresh

            require(
                fresh(root, data["layer"], signature(root, data["virtual"])),
                "Stale component render",
            )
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
        direction.details(answer, name, *job["form"])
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
        require(
            story["target_seconds"] == job["inputs"]["target_seconds"], "Preserve requested runtime"
        )
        require(len(story["sections"]) >= 2, "Write at least two independently spoken sections")
    elif name == "voice.record":
        for path in outputs:
            playable(local(root, path), video=False)
    elif name == "picture":
        spotting.viewing_inputs(root, "music")
        playable(root / "out/Picture.mp4")
    elif name in ("music.implement", "sfx.implement"):
        kind = name.split(".")[0]
        plan.locked(root, kind)
        playable(local(root, outputs[0]))
        check_cut(root, kind)
        outputs.append("out/" + kind + "-screening.json")
        if kind == "music":
            spotting.viewing_inputs(root, "sfx")
            outputs.append("viewing/sfx.json")
        else:
            outputs.extend(["out/narration.wav", "out/music-bed.wav", "out/effects.wav"])
    elif name.endswith((".clip", ".render")):
        data = job["inputs"]
        from . import three
        from .cinema.engine import verify_motion

        scene = data["scene"]
        shot = {"file": "shots/" + data["shot"] + ".mp4", "offset": 0}
        art_direction.check_bindings(root, scene)
        playable(
            root / shot["file"],
            audio=recipes.BOOK[recipes.layers(scene)[0]]["route"] == "interview",
            frames=data["frames"],
        )
        if scene["mode"] == "3d":
            three.verify(root, scene, shot)
        elif scene["mode"] == "2d":
            verify_motion(root, scene, shot)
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
