"""Offline production queue. Codex delegates, Python checks files and orders work."""

from . import (
    assignments,
    astra,
    cycles,
    delegation,
    direction,
    library,
    plan,
    render_specs,
    spotting,
    takes,
)
from .plan import digest, local, read, require, save
from .spotting import checksum

CATALOG_VERSION = library.VERSION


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


def retries(folder):
    return len(read(folder, "failures")) if (folder / "failures.json").is_file() else 0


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
        if result["answer"].get("decision") == "revise":
            return None
        if job["kind"] == "scene":
            takes.verify(root, job, result["answer"])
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

    def task(self, name, role, action, needs, *, outputs=(), inputs=None, form=None, kind="work"):
        if any(n not in self.done for n in needs):
            return
        if kind == "review":
            require(
                assignments.expected(role) == assignments.ASTRA
                and (role.endswith("_reviewer") or role == astra.DIRECTOR),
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
        if result:
            self.done[name] = result["receipt"]
            answer = result["answer"].copy()
            answer.pop("agent")
            self.answers[name] = answer
            self.products[name] = result["files"]
            return
        if (folder / "failures.json").exists():
            failures = read(folder, "failures")
            if len(failures) >= 2 and role not in (astra.DIRECTOR, astra.OWNER):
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
        questions = {
            item["request"]: "" for item in edits(root, "scene.plan") if "question" in item
        }
        self.task(
            "scene.plan",
            astra.DIRECTOR,
            "Listen to approved narration, direct the film and assign scene owners. "
            "Write identity.json and techniques.json as described in docs/astra.md.",
            ["voice.review"],
            kind="scene_plan",
            inputs={
                "script": "film.json",
                "research": "research.md",
                "takes": takes,
                "catalog": CATALOG_VERSION,
                "browse": "python -m studio pyramid",
            },
            outputs=["identity.json", "techniques.json"],
            form={
                "heard": False,
                "playback_method": "",
                "selection": "",
                **({"resolutions": questions} if questions else {}),
            },
        )

    def audio(self, kind, through):
        root = self.root
        music = kind == "music"
        source = "out/" + spotting.CUTS[kind]
        output = "out/Scored.mp4" if music else "out/Effects.mp4"
        director, worker = kind + "_director", kind + "_marker"
        start, collect, select, implement = [
            kind + "." + x for x in ("plan", "collect", "select", "implement")
        ]
        upstream = "picture.review" if music else "music.review"
        self.task(
            start,
            director,
            "Watch and hear the entire input. Fill the screening form, supply timed draft cues with search terms and instructions for OpenGameArt comparisons.",
            [upstream],
            inputs={
                "movie": source,
                "viewing": "viewing/" + kind + ".json",
                "direction": {s["id"]: s[kind] for s in read(root, "techniques") if kind in s},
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
            },
            outputs=[
                output,
                "locks/" + kind + ".json",
                "out/" + ("score-preview" if music else "mix") + ".wav",
            ],
        )
        targets = [implement, implement + ".plan", start] + (
            [] if music else ["music.implement", "music.implement.plan", "music.plan"]
        )
        self.review(
            kind + ".review",
            kind + "_reviewer",
            [implement],
            targets,
            [output],
            ranges(read(root, "techniques")),
            video=True,
            audio=True,
            reference={
                "sheet": kind + ".json",
                "plan": self.answers.get(implement + ".plan", {}),
                "tests": {
                    **self.answers.get(implement + ".plan", {}).get("tests", {}),
                },
            },
        )

    def run(self, through=None):
        self.preproduction(through)
        if self.ready or through in ("script", "voice", "scene.plan"):
            return
        plan.locked(self.root, "techniques")
        astra.schedule(self)
        if self.ready or through == "visuals":
            return
        astra.picture(self)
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
                astra.DIRECTOR,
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
                "retry": retries(folder),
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
    require(direction.specific(question), "Describe the missing decision")
    if job["kind"] == "scene":
        require(not dependency, "Scene decisions return to the orchestrator")
        change(
            root,
            "scene.plan",
            {"request": task, "shot": job["inputs"]["scene"]["id"], "question": question},
        )
        return
    require(
        assignments.expected(job["role"]) == assignments.TERRA,
        "Only a scene owner or Terra worker can request clarification",
    )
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
        job = next((j for j in run.ready if j.get("name") == sid + ".scene"), None)
        require(job, f"{sid} rendering must wait for its dependencies. Run next PROJECT.")
        require(job["kind"] == "scene", "Expected the assigned scene owner")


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
        assignments.resolve(job["role"], profiles())["model"] in WORKERS
        or job["role"] in (astra.DIRECTOR, astra.OWNER),
        "Only a worker can report an execution failure",
    )
    require(direction.specific(reason), "Describe the failure")
    failures = read(folder, "failures") if (folder / "failures.json").exists() else []
    save(folder / "failures.json", [*failures, reason])
    from .codex import task_name

    delegation.append(
        root,
        "failed",
        task_name=task_name(root, job["role"], task, len(failures)),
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
    run.run("export.plan" if issue["worker"] == "finishing_editor" else "sfx")
    require(target in run.done, "Unknown task")
    if issue["worker"] == astra.OWNER:
        shots = {
            s["id"] + ".scene"
            for s in read(root, "techniques")
            if s["start"] <= issue["at"] < s["end"]
        }
        require(target in shots, "Return to the affected scene owner")
        issue["pixels"] = read(root / "workflow/tasks" / run.ids[target], "take")["pixels"]
    elif issue["worker"] == "finishing_editor":
        require(target == "export.plan", "Return subtitles to the export planner")
    else:
        require(
            target == {"music_marker": "music.plan", "sfx_marker": "sfx.plan"}.get(issue["worker"]),
            "Return the correction to the assigned sound department",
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
    if job["name"] == "picture.review" and target != "scene.plan":
        require(target == answer["item"] + ".scene", "Return the defect to the affected scene")
        current = Run(root)
        current.run("visuals")
        answer["pixels"] = read(root / "workflow/tasks" / current.ids[target], "take")["pixels"]
    require(not answer.get("image_edit"), "Describe scene corrections in fix and retest")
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


def complete(root, task):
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
        task_name=task_name(root, job["role"], task, retries(folder)),
    )
    if assignments.expected(job["role"]) == assignments.TERRA:
        require(
            answer.keys() == job["form"].keys(),
            "Terra cannot add fields or override the assigned plan",
        )
    require("art_request" not in answer, "Scene owners handle artwork in their assignment")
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
        playback(answer, video=False)
        direction.details(answer, name, "playback_method", "selection")
        for request in job["form"].get("resolutions", {}):
            direction.details(answer["resolutions"], name, request)
        outputs.extend(astra.approve_direction(root))
    elif category == "scene":
        outputs.extend(takes.submit(root, job, answer))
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
        require(
            read(root, "shots") == job["inputs"]["shots"]
            and read(root, "out/picture") == astra.picture_signature(root),
            "Rebuild the picture using the exact accepted takes",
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
    if category == "scene_plan":
        plan.seal(root, "techniques")
    delegation.append(
        root,
        "completed",
        task_name=task_name(root, job["role"], task, retries(folder)),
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
