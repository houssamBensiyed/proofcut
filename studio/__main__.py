import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

from . import (
    assets,
    delegation,
    dependencies,
    direction,
    opengameart,
    plan,
    recipes,
    routing,
    workflow,
)


def init(root, args):
    plan.require(not root.exists(), "Choose a new project directory")
    plan.require(
        math.isfinite(args.minutes) and args.minutes * 60 * 24 >= 1, "Use at least one frame"
    )
    plan.require(args.topic.strip(), "Give this project a topic")
    root.mkdir(parents=True)
    for sub in ("shots", "voice", "audio", "out", "icons"):
        (root / sub).mkdir()
    plan.save(
        root / "film.json",
        {
            "title": args.topic,
            "audience": "Adults 35+, TV",
            "target_seconds": round(args.minutes * 60 * 24) / 24,
            "fps": 24,
            "illustration_style": "Choose a visual treatment from the evidence for each sequence",
            "sections": [],
        },
    )
    for k in (*plan.STAGES, "shots"):
        plan.save(root / (k + ".json"), [])
    workflow.enable(root)
    if getattr(args, "visual_constraint", None):
        brief = plan.read(root, "workflow/brief")
        plan.save(
            root / "workflow/brief.json", {**brief, "visual_constraint": args.visual_constraint}
        )
    from orchestrator.engine import resume

    print(json.dumps(resume(root), indent=2))


def main():
    parser = argparse.ArgumentParser(prog="python -m studio")
    sub = parser.add_subparsers(dest="cmd", required=True)
    pyramid = sub.add_parser(
        "pyramid", help="List all categories, groups and individual production techniques"
    )
    pyramid.add_argument(
        "--mode", choices=dependencies.BASE, help="Show the implementation tree for one mode"
    )
    pyramid.add_argument("--choice", action="append", nargs=2, metavar=("CODE", "TECHNIQUE"))
    routes = sub.add_parser("routes", help="Validate the department and specialist routes")
    routes.add_argument("--all", action="store_true", help="Include the full on-demand catalog")
    routes.add_argument("--choice", nargs=2, metavar=("CODE", "TECHNIQUE"))
    for cmd, helptext in {
        "assemble": "Composite the approved visual components of one scene",
        "enable": "Start reviewed production in an existing project",
        "dependencies": "Prepare the director's implementation forms for selected scenes",
        "audit": "Report ready tasks without launches and delegation discrepancies",
        "coverage": "Check proposed screen time and repetition before generating assets",
        "pilot": "Build the queued opening with narration for synchronized review",
        "launched": "Record the context returned by the host for a ready assignment",
        "next": "Print ready assignments in dependency order",
        "complete": "Validate a ready assignment and record its outputs",
        "apply-plan": "Write the exact render files specified by the assigned Astra planner",
        "clarify": "Return a missing decision to the assigned Astra planner",
        "fail": "Report a technical failure and request retry or recovery",
        "return-task": "Reopen a job for a specific final review correction",
        "effects": "Render the full scored picture with effects for Astra playback",
        "render": "Render one approved cinema shot",
        "dispatch": "Batch approved scene briefs by worker, optionally for specific shots",
        "scene-review": "Submit a complete scene plan for independent preproduction review",
        "clearance": "Check current scene approval before producing picture",
        "init": "Start an empty production",
        "check": "Validate editorial decisions without calling a provider",
        "briefs": "Create music and effects shopping sheets",
        "find-audio": "Search OpenGameArt for a music or effects cue after screening",
        "audition": "Compare music under speech or an effect over the score in stereo and mono",
        "voice": "Generate missing Gemini takes with automatic key switching on HTTP 429",
        "seal": "Record an approved handoff, with source hashes",
        "picture": "Build the narrated picture cut for music spotting",
        "preview": "Build the scored picture cut for SFX spotting",
        "artwork": "List or fulfil scene artwork and separately editable GPT Image layers",
        "icons": "Compatibility alias for artwork",
        "listen": "Extract a short WAV for direct listening during review",
        "mix": "Balance speech, music and effects and report weak passages",
        "captions": "Export a draft or manually aligned captions",
        "export": "Export two 1080p review candidates and prepare independent reviewer assignments",
        "delivery": "Identify only the verified masters after a clean delegation audit",
        "verify": "Validate playback reviews and write timecoded fixes for workers",
        "replay": "Extract one review item with two seconds of context on either side",
        "status": "Show stale handoffs",
    }.items():
        p = sub.add_parser(cmd, help=helptext)
        p.add_argument("project", type=Path)
        if cmd in ("assemble", "render"):
            p.add_argument("shot")
        if cmd == "render":
            g = p.add_mutually_exclusive_group()
            g.add_argument("--proof", dest="mode", action="store_const", const="proof")
            g.add_argument("--check", dest="mode", action="store_const", const="check")
            p.set_defaults(mode="render")
        if cmd == "launched":
            p.add_argument("task_name")
            p.add_argument("context")
            p.add_argument("--source", required=True, choices=("host_id", "task_name"))
        if cmd == "next":
            p.add_argument(
                "--compact",
                action="store_true",
                help="Save full handoffs and print one count per role",
            )
        if cmd == "complete":
            p.add_argument("task", nargs="+")
        if cmd in ("fail", "clarify", "return-task", "apply-plan"):
            p.add_argument("task")
        if cmd == "clarify":
            p.add_argument(
                "--dependency", help="Direct input whose assigned render plan needs revision"
            )
        if cmd in ("fail", "clarify"):
            p.add_argument("reason")
        if cmd == "return-task":
            p.add_argument("request_id")
        if cmd in ("dispatch", "dependencies"):
            p.add_argument(
                "--shot", action="append", help="Limit a repair to this shot (repeatable)"
            )
        if cmd == "listen":
            p.add_argument("file", help="Project-relative audio or movie file")
            p.add_argument("--start", type=float, default=0)
            p.add_argument("--seconds", type=float, default=10)
            p.add_argument(
                "--stereo", action="store_true", help="Export 48 kHz stereo instead of 16 kHz mono"
            )
        if cmd == "replay":
            p.add_argument("item")
        if cmd == "init":
            p.add_argument("--visual-constraint", help="Exact user request for a graphics-led film")
            p.add_argument("--topic", required=True)
            p.add_argument("--minutes", type=float, default=20)
        if cmd == "briefs":
            p.add_argument("--music-only", action="store_true")
        if cmd == "find-audio":
            p.add_argument("kind", choices=opengameart.KINDS)
            p.add_argument("cue")
            p.add_argument("--refresh", action="store_true")
        if cmd == "audition":
            p.add_argument("--sfx", action="store_true", help="Audition effects against Scored.mp4")
            p.add_argument("cue")
            p.add_argument("file", help="Path relative to the project")
            p.add_argument("--offset", type=float, default=0)
        if cmd == "voice":
            p.add_argument("--only", metavar="SECTION")
        if cmd == "check":
            p.add_argument("--through", choices=plan.STAGES, default="sfx")
        if cmd == "seal":
            p.add_argument("stage", choices=plan.STAGES)
        if cmd in ("artwork", "icons"):
            p.add_argument("--shot")
            g = p.add_mutually_exclusive_group()
            g.add_argument(
                "--generate", action="store_true", help="Call the image API for pending jobs only"
            )
            g.add_argument("--import-png", nargs=2, metavar=("KEY", "PNG"))
            p.add_argument("--model")
    p = sub.add_parser("inspect", help="Measure a candidate before selecting an excerpt")
    p.add_argument("audio", type=Path)
    p.add_argument("--offset", type=float, default=0)
    p.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    try:
        if args.cmd == "routes":
            from . import specialists

            routes = {} if args.choice else routing.profiles()
            keys = [tuple(args.choice)] if args.choice else recipes.BOOK if args.all else []
            for k in keys:
                for phase in specialists.PHASES:
                    routes[specialists.role(k, phase)] = specialists.route(k, phase)
            print(json.dumps(routes, indent=2))
            return
        if args.cmd == "pyramid":
            if args.mode:
                selected = [
                    {"category": code, "technique": technique}
                    for code, technique in (args.choice or [])
                ]
                print(
                    json.dumps(
                        {
                            "required": dependencies.resolve(
                                {"mode": args.mode, "choices": selected}
                            ),
                            "optional": dependencies.OPTIONS[args.mode],
                            "workflows": {
                                recipes.label(k): recipes.BOOK[k]
                                for k in recipes.keys({"choices": selected})
                            },
                        },
                        indent=2,
                    )
                )
            else:
                if args.choice:
                    print(
                        json.dumps(
                            {recipes.label(tuple(k)): recipes.BOOK[tuple(k)] for k in args.choice},
                            indent=2,
                        )
                    )
                else:
                    direction.describe()
            return
        if args.cmd in ("audition", "inspect", "mix", "listen"):
            from . import sound
        if args.cmd in ("captions", "picture", "preview", "export"):
            from .export import captions, export, picture, preview
        if args.cmd in ("status", "verify", "replay"):
            from . import review
        if args.cmd == "inspect":
            print(
                json.dumps(
                    sound.measure(sound.decode(args.audio, args.offset, args.seconds)), indent=2
                )
            )
            return
        root = args.project.resolve()
        from orchestrator.store import managed

        if args.cmd in (
            "enable",
            "next",
            "dispatch",
            "audit",
            "complete",
            "fail",
            "clarify",
            "apply-plan",
            "launched",
            "delivery",
            "status",
        ) and (managed(root) or args.cmd in ("enable", "next", "dispatch")):
            from orchestrator import engine
            from orchestrator.__main__ import main as coordinate

            if args.cmd == "enable":
                workflow.enable(root)
            if args.cmd == "apply-plan":
                args.task = engine.task_for(root, int(args.task))
            elif args.cmd == "complete":
                for number in args.task:
                    coordinate(["submit", str(root), number])
                return
            elif args.cmd in ("fail", "clarify"):
                coordinate(
                    [args.cmd, str(root), args.task, args.reason]
                    + (
                        ["--dependency", args.dependency]
                        if getattr(args, "dependency", None)
                        else []
                    )
                )
                return
            elif args.cmd == "launched":
                coordinate(
                    ["start", str(root), args.task_name, args.context, "--source", args.source]
                )
                return
            else:
                coordinate([args.cmd if args.cmd in ("delivery", "audit") else "resume", str(root)])
                return
        match args.cmd:
            case "listen":
                print(sound.listen(root, args.file, args.start, args.seconds, args.stereo))
            case "assemble":
                from .assembly import assemble

                assemble(root, args.shot)
            case "render":
                from .cinema.engine import production

                production(root, args.shot, args.mode)
            case "enable":
                workflow.enable(root)
                print("Run python -m studio next", root)
            case "dependencies":
                print(json.dumps(dependencies.forms(root, create=True, only=args.shot), indent=2))
            case "launched":
                delegation.launched(root, args.task_name, args.context, args.source)
            case "audit":
                report = delegation.audit(root)
                print(json.dumps(report, indent=2))
                if (
                    report["missing_launch"]
                    or report["discrepancies"]
                    or report["unlogged_receipts"]
                ):
                    sys.exit(1)
            case "coverage":
                from .coverage import report

                result = report(root)
                print(json.dumps(result, indent=2))
                if result["blockers"]:
                    sys.exit(1)
            case "pilot":
                from .pilot import build

                print(build(root))
            case "next":
                jobs = workflow.ready(root)
                response = {"ready": jobs, "finished": not jobs}
                if args.compact:
                    from collections import Counter

                    path = root / "workflow/next.json"
                    plan.save(path, response)
                    response = {
                        "handoffs": str(path),
                        "finished": not jobs,
                        "roles": Counter(job["role"] for job in jobs),
                        "count": len(jobs),
                    }
                print(json.dumps(response, indent=2))
            case "apply-plan":
                from .render_specs import apply

                print(json.dumps(apply(root, args.task)))
            case "complete":
                for task in args.task:
                    workflow.complete(root, task)
            case "return-task":
                workflow.return_task(root, args.task, args.request_id)
            case "clarify":
                workflow.clarify(root, args.task, args.reason, args.dependency)
            case "fail":
                workflow.fail(root, args.task, args.reason)
            case "effects":
                from .export import effects

                effects(root)
            case "dispatch":
                print(json.dumps(routing.dispatch(root, args.shot), indent=2))
            case "scene-review":
                direction.prepare(root)
            case "clearance":
                plan.locked(root, "techniques")
                print("Scene plan approved for visual production")
            case "init":
                init(root, args)
            case "check":
                coverage = plan.validate(root, args.through)
                print(
                    f"Plan valid through {args.through}."
                    + (f" Score coverage {coverage:.1%}" if coverage is not None else "")
                )
            case "briefs":
                plan.briefs(root, args.music_only)
            case "audition":
                sound.audition(root, args.cue, args.file, args.offset, sfx=args.sfx)
            case "find-audio":
                print(
                    json.dumps(opengameart.find(root, args.kind, args.cue, args.refresh), indent=2)
                )
            case "voice":
                assets.narrate(root, args.only)
            case "seal":
                plan.seal(root, args.stage)
            case "picture":
                picture(root)
            case "preview":
                preview(root)
            case "mix":
                sound.mix(root)
            case "artwork" | "icons":
                assets.artwork(root, args.generate, args.import_png, args.model, args.shot)
            case "delivery":
                from .review import delivery

                print(json.dumps(delivery(root), indent=2))
            case "verify":
                review.verify(root)
            case "replay":
                review.replay(root, args.item)
            case "export":
                export(root)
            case "captions":
                (root / "out").mkdir(exist_ok=True)
                captions(root, plan.film(root))
            case "status":
                if workflow.enabled(root):
                    for job in workflow.ready(root):
                        print("Ready", job["role"], job.get("name", job["action"]))
                if (root / "direction/current.json").is_file():
                    folder, _ = direction.current(root)
                    print("Scene review folder", folder)
                    if (folder / "result.json").exists():
                        state = plan.read(folder, "result")
                        if state["pending"]:
                            print("Pending scene reviews:", ", ".join(state["pending"]))
                        if state["requests"]:
                            print("Return to scene_director:", folder / "corrections.csv")
                    else:
                        print("Awaiting independent scene review and submission")
                for stage in plan.STAGES:
                    try:
                        plan.locked(root, stage)
                    except (ValueError, KeyError, FileNotFoundError):
                        print(stage, "pending or changed")
                    else:
                        print(stage, "sealed")
                if (root / "reviews/current.json").exists():
                    try:
                        verdict, directory = review.status(root)
                        print("Final review", verdict, directory)
                    except (ValueError, KeyError, FileNotFoundError):
                        print("Final review stale. Re-export the film.")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"studio: {error}")


if __name__ == "__main__":
    main()
