# Codex Documentary Studio

A production workflow for researched YouTube documentaries made for TV viewing. The default brief is a 20-minute English-language film for adults 35 and older.

Terra 6.1 is the preferred coordinator. If Codex fixes the main model, that session can still dispatch the same specialists. Astra 6.3 writes the script, plans how to build each scene and sound cue, and independently reviews the actual results. Terra implements the instructions. The [Python queue](docs/workflow.md) releases ready assignments, preserves completed work and routes corrections.

The [pyramid](studio/pyramid.json) covers 276 techniques across 63 groups. A 3D branch includes subjects, environment, lens, camera movement, lighting and focus. A 2D branch includes editable layers, background and animation timing. Every scene requires playback review. Separate music and effects reviews require watching and listening to the scored and fully mixed movies.

Each technique has an [individual dependency tree and workflow](docs/pyramid.md). Astra decides which parts need image generation, a reference edit, reuse, authentic source material or a native renderer. A repair can edit just one moving part. The queue screens individual components before assembly and every completed scene afterward.

## Inspect the 276 specialist teams

Each technique has [three named profiles](docs/technique-coverage.md). The [queue](docs/specialists.md) activates only the selected teams. Every dependency has a planning decision, implementation evidence and an independent test. For example, see the [rack focus planner](.codex/agents/techniques/02/t02_rack_focus_planner.toml), [worker](.codex/agents/techniques/02/t02_rack_focus_worker.toml) and [reviewer](.codex/agents/techniques/02/t02_rack_focus_reviewer.toml).

```sh
python -m studio routes --choice 02 "Rack focus"
python -m studio.specialists --check
```

Codex hosts differ in how they discover nested profiles. The queue supplies explicit `spawn_agent` arguments for each ready job. Hosts that return only a task name can [record the name and requested model](docs/specialists.md#record-the-dispatch) and continue. Run `python -m studio.codex --probe t02_rack_focus_worker` to check one role or `python -m studio.codex --probe-all --jobs 4` to check all 828 against your installed CLI without starting any models. See [what the check proves and how to launch a live assignment](docs/specialists.md#check-codex-dispatch).

## Render the demo from this checkout

The [cinema renderer](docs/cinema.md) turns Three.js assemblies and animated vector diagrams into 1080p shots. Start with [The Sound of Vinyl](examples/groove) for the full sequence, or [Cassini](examples/cassini) for the two visual references. The editable models, graphics and shaders live in [tools/designs](tools/designs) and [studio/cinema](studio/cinema). The commands use the same rendering functions as approved production shots.

After setup on Linux with EGL, run the following from the repository root.

```sh
python -m studio reel examples/groove --proof
python -m studio reel examples/groove
```

The result is `examples/groove/build/reel/reel.mp4`. The [rendering guide](docs/cinema.md) includes soundtrack instructions and examples for original subjects. The film examples run without provider keys. They demonstrate rendering and skip documentary research, voice generation, approvals and final production review.

## Model routing and design

Run `python -m studio routes` to inspect the 45 department profiles. Add `--all` for the 828 technique profiles as well. Codex launches the agents. The [coordinator](AGENTS.md#assign-models-before-production) follows `python -m studio next PROJECT` and batches ready tasks by role. Availability, playback access and actual usage depend on your host. New projects use reviewed production by default. Run `python -m studio enable PROJECT` once before dispatching an older project. Resume with `next`. The new `scene.plan` handoff and worker receipt checks require renewed approvals on older productions. Keep previous media and reuse valid cached assets.

The [2D motion skill](.agents/skills/documentary-motion/SKILL.md) covers editorial layout, routes, quantitative graphics and reveal timing. The [Three.js skill](.agents/skills/documentary-three/SKILL.md) covers Fern-inspired reconstructions, real occlusion, staged geometry, lighting and camera motion. [Design sources](docs/design-sources.md) records the adaptations. Both skills are project-local. Music and effects come from OpenGameArt.org with separate search filters, audition tools and credit records.

## Start in Codex

Open the repository root in Codex and send just the topic and duration.

> The Berlin Airlift, 12 minutes

The [repository instructions](AGENTS.md) and [Codex agent instructions](.codex/AGENTS.md) direct Codex to run the [master prompt](MASTER_PROMPT.md) with the specialist agents through final delivery. You can also use separate Topic and Duration lines. No skill tag is required. The requested duration overrides the 20-minute default. Production requires the tools, provider access and independent playback described below.

For a planning pass, add “Stop at the timed draft. Make no media provider calls.” For a continuation, give the production folder and the stage you want to revisit.

## Installation

Use Python 3.11+, FFmpeg with libx264 and AAC, and ffprobe. The cinema path uses Node.js 20+, npm, fontconfig and Linux EGL with OpenGL 3.3. The standard Three.js path needs a local Chromium browser. Run npm ci for the fonts even for 2D cinema work. Run these commands from the repository root on macOS or Linux.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m studio pyramid
python -m studio check examples/harbour
python -m unittest discover -s tests -v
npm ci
npm test
npm run render:3d -- examples/harbour V01 --check
python -m studio routes
```

The [30-second example](examples/harbour) is a fictional ticket puzzle. It contains text only. After installation the checks run offline without generating any artwork. Use `python -m studio --help` for all commands.

## Specialist roles

| Stage | Who owns it | Result |
| --- | --- | --- |
| Research and narration | production_director → researcher → editorial_reviewer → story_editor → editorial_reviewer → narrator → editorial_reviewer | Evidence, timed sections and individual male voice takes |
| Scene direction | scene_director | Script objectives, evidence, individual techniques, spoken cues and cuts |
| Before production | scene_director_reviewer | Independent decisions, timecoded corrections for the director and rechecks |
| 2D | style_2d → frame_2d → motion_2d | Typography and colors, composed layers, then animation |
| Three.js | motion_3d → lighting_3d and camera_3d → motion_3d | Staged geometry, lights, camera movement, focus and depth of field, integrated render |
| Archive | footage_assignator | Verified footage and evidence |
| Assembly | finishing_editor | `Picture.mp4` with narration |
| Music | music_director → music_marker → music_reviewer | Scored picture, cue comparisons and `Scored.mp4` |
| Sound effects | sfx_director → sfx_marker → sfx_reviewer | Effects tied to visible events and the approved score |
| Export | finishing_editor | 1080p mixed and voice-only cuts, chapters, subtitles and source records |
| Review | music_reviewer, sfx_reviewer, motion_2d_reviewer, motion_3d_reviewer, cinematography_reviewer | Independent playback, timecoded repairs and rechecks |

[AGENTS.md](AGENTS.md) coordinates the [agent profiles](.codex/agents) and [documentary skill](.agents/skills/documentary/SKILL.md). Codex delegates the work. The CLI renders and validates the handoffs. It cannot independently establish that a person or model watched a film.

## Production guides

- [Production and delivery](docs/production.md) gives the command sequence and guidance for existing projects.
- [Scene direction and review](docs/direction.md) shows how to submit a plan, return unsuitable scenes and check the corrections.
- [Visual direction](docs/visuals.md) explains how to choose a technique for each beat.
- [Motion and artwork](docs/motion.md) shows a satchel with separate moving pieces, 2D frame and animation files, and a Three.js lighting and camera setup.
- [Music and effects](docs/sound.md) covers watching each scene, OpenGameArt searches, auditioning and dialogue clarity.
- [Independent final review](docs/review.md) covers playback, visual defects, lighting and lens checks, corrections and approval.

## Services and privacy

The explicit `voice` command sends one section and its direction per request to Gemini 3.8 Flash TTS using `GEMINI_API_KEY`. On HTTP 429 the CLI retries the same section with the next [numbered secret](docs/production.md#3-time-the-script-and-generate-narration), such as `GEMINI_API_KEY_2` or `GEMINI_API_KEY_3`. Keys in one Google Cloud project share quota.

Visual artists can use the available GPT Image tool during production. The optional `artwork --generate` path uses `OPENAI_API_KEY` and sends the directed prompts and the actual reference PNG for each edit. Provider costs and quota depend on the account. Plain `artwork` lists tasks locally.

Only an explicit `find-audio` search sends the cue’s search terms and category to OpenGameArt. Keep credentials in an environment secret manager. Keep productions in ignored `projects/` directories. Download only authorized media and record license evidence. No stock library, generated art, API responses or completed film is included.

The original process drew on [Moh4696's cinematic skill](https://github.com/Moh4696/cinematic-skill). This repository includes its own instructions and needs no extra skill installation.
