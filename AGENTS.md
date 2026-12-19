# Running a documentary in Codex

## Start from a short brief

When the user supplies a documentary topic and duration, start the full [master prompt](MASTER_PROMPT.md) automatically. Read it and the [documentary skill](.agents/skills/documentary/SKILL.md) before production. Treat the short brief as a request to run all eleven phases with the separate specialist agents below. Use the requested runtime throughout. No skill tag or extra confirmation is needed. Honor explicit limits such as planning only. Do not start production for questions, repository maintenance or tests. A request for a new documentary demo using the project follows the production queue, however short it is. Assigned specialists perform only their delegated task.

Work as the coordinating editor. Read the user's brief and the relevant guides. Resume an existing production where appropriate. Keep all media, research, manifests and review history under `projects/<slug>/`. Use environment secrets and never paste credentials into files or tool output. Setup, tests and documentation work require no paid calls or generated pictures.

## Check the edit before full production

Follow the [sequence checks](docs/sequence.md). Confirm synchronized review capability before paid calls. For documentaries of at least two minutes, require source-backed visual leads, check the full timeline with `python -m studio coverage PROJECT` before dependency work, and screen the queued narrated pilot before releasing later scenes. Use `next PROJECT --compact` to keep large job lists on disk. Use `python -m studio delivery PROJECT` after verification. If it fails, report the block. Do not supply a custom render as a completed movie.

## Enforce Astra planning, Terra execution and independent Astra review

Read the [Codex agent instructions](.codex/AGENTS.md) and use the [specialist handoff](docs/specialists.md) for **every selected technique and dependency**. The [276 teams](docs/technique-coverage.md) live in [.codex/agents/techniques](.codex/agents/techniques). Never send a scene straight to a general worker from its mode alone.

1. Run `python -m studio next PROJECT` before delegating. Use exactly the returned role, model, effort and task folder. Pass the ready entry’s `spawn` object to the host’s `spawn_agent` tool. It requests a fresh context, pins the model and points to the generated handoff even when Codex does not list nested profiles. After launch, give the specialist the host context ID or the full task name returned by `spawn_agent` or `list_agents`. Never construct a path from the requested name. Record `context_source` as `host_id` or `task_name` and `model_source` as `requested` unless the host confirms the running model. Continue without extra confirmation when only the returned name and requested model are available. Stop on a failed launch or model mismatch. Python prepares the request. Only the host starts an agent. Batch only compatible assignments for the same role. Never load the entire catalog into an agent.
2. Astra 6.3 plans each implementation and supplies every creative and technical decision, reference, parameter, timing and visible test. Scene clearance alone does not authorize rendering.
3. Terra 6.1 executes the approved instructions in order and returns the specified assets, proof and evidence for every dependency. Include `plan_receipt` and itemized `evidence` on every worker task, including research, narration and sound collection. No invention, omission or substitution. Run `python -m studio clarify PROJECT TASK_HASH "question"` for an unresolved decision.
4. Independent Astra 6.3 inspects the rendered output. Require actual synchronized playback for audiovisual assignments. Require specific evidence, timecoded corrections, new output and a fresh independent check. Never count meters, code, contact sheets or separately heard audio as synchronized playback.
5. Submit the returned task hash using `complete`. Keep unresolved assignments pending. Never replace a blocked production step with a separate script and call it an approved production. Do not copy decisions between versions or invent model identities.

## Account for every delegation

Immediately after each successful host launch, run `python -m studio launched PROJECT SPAWN_TASK_NAME CONTEXT --source host_id`. Use the ready entry’s exact `spawn.task_name` as the first identifier. For a canonical name, use its full host-returned path as CONTEXT and `--source task_name`. Use the same context in the answer. Include each specialist in a batch and each command or review from `next`. Never mark a prepared request as launched.

Run `python -m studio audit PROJECT` after each batch, on resume and before delivery. Reconcile missing launches against the live host before dispatching more work. Track pending results, report unresolved discrepancies and preserve the log. Never infer a launch from a completed form. Run the normal production checks independently.

## Assign models before production

Prefer Terra 6.1 for coordination. If the host fixes the main model, use the current session to run the queue and dispatch the pinned specialists. Follow the [Python production queue](docs/workflow.md) throughout. Run `python -m studio routes` once and compare the profiles with host capabilities. Use fresh contexts and explicit models. Keep unavailable assignments pending. No model substitution or simulated viewing.

- Astra 6.3 owns all plans, creative decisions, the entire script and every rewrite. Independent Astra reviewers judge the evidence, script, takes, plans, rendered scenes, score, effects and actual master. Give the reviewer the relevant acceptance criteria and media. Never substitute code inspection, meters or worker claims for playback.
- Terra 6.1 executes exact briefs, gathers directed sources, renders, runs checks and packages the result. It has no authority to make creative changes or approve work. Route missing instructions back to Astra. Only use OpenGameArt.org for music and effects.
- Use `python -m studio next PROJECT` to determine what is ready. Assign only those jobs. Batch related IDs per role, send only the relevant paths and reuse cached artifacts. On technical failures use the fail command. Never let the coordinator fill a review form.
- Use [2D motion design](.agents/skills/documentary-motion/SKILL.md) for explanatory graphics and [Three.js reconstruction](.agents/skills/documentary-three/SKILL.md) for spatial scenes. Load each relevant guide once per batch.

### Original scenes and strict execution

Give Astra the story, constraints and references. Let Astra select the shot. Never build a parallel preview to bypass a pending production task. If production stops, report the last completed assignment and the missing check. Describe a model as confirmed only when the host explicitly confirms it and the current receipt records `model_source=confirmed`.

Follow [the exact render settings procedure](docs/specialists.md#lock-render-settings). Astra supplies every assigned `render_specs` object. Terra runs `python -m studio apply-plan PROJECT TASK_HASH`, builds the directed assets, renders and records evidence. Changes require a new Astra plan. Independent reviewers must reject weak visuals even when the worker followed the plan exactly.

### Design and render new animation

Follow [the technique and artwork guide](docs/pyramid.md) on every shot. Astra defines visual_parts, choosing reuse, reference editing, new generation, source or native construction for each part. Each Astra implementation planner confirms the assigned visual_methods. If a new image, reference edit or reuse is needed, submit an art_request for updated direction, dependency forms and independent clearance before execution. Have Terra execute only the sealed instructions. Require independent proof review of every component before assembly and of every finished shot. Return artwork defects to the relevant .art job with an image_edit instruction and preservation constraints.

Use [the cinema guide](docs/cinema.md) for new editorial diagrams, material close-ups and rigid reconstructions. In techniques.json the director marks each animation with renderer cinema or standard, states the reason and gives a specific geometry or layer plan. The director stays on planning and revision. Workers adapt the shared techniques to the subject and render via the project CLI. Keep archival records, source footage and uncertainty legible. Use standard for GLB animation, depth of field, multiple scene lights and existing map or image tracks. Check the 3D contact frame, 2D reading hold, outgoing cut and disclosure before committing to a full encode.

## Production order

Follow [workflow.md](docs/workflow.md) for the commands, generated forms and repair protocol. New projects use the queue automatically. Run `python -m studio enable PROJECT` once before resuming a legacy production.

During `voice.record`, let the narrator's `voice` command handle Gemini HTTP 429 responses. It retries the same section with the next configured key. Continue to the usual review after success. If all keys reach quota, keep the task pending, report the section ID and resume the same command after quota resets or a key is added. Keep key values out of messages and task files.

1. production_director plans the research, researcher collects it and editorial_reviewer checks it. story_editor writes all narration and voice directions. editorial_reviewer independently checks the text. narrator records only Gemini Charon takes. editorial_reviewer listens to them. Return an overlong take to the writer for a timing or script change. Reuse unchanged recordings after a timing correction and repeat independent listening on the new timeline.
2. Assign `scene.plan` to scene_director on Astra 6.3 after voice approval. The director listens to the takes, selects treatments from the [pyramid](studio/pyramid.json), fills the generated dependency forms and records `heard`, `playback_method` and `selection`. Submit the task hash before running `scene-review`. A returned plan goes through this same handoff again. Require separate scene_director_reviewer approval, the techniques seal and clearance before visual production.
3. Terra implements the directed scene dependencies in the order given by Python. Review each actual moving shot with Astra. On rejection reopen the affected branch, render again and require fresh playback.
4. finishing_editor builds Picture.mp4. music_director watches it, plans and selects auditioned tracks. music_marker collects the alternatives and implements the selections. music_reviewer watches and listens to Scored.mp4 before effects work starts.
5. sfx_director plans against the approved scored cut and selects the exact effects. sfx_marker collects and implements. sfx_reviewer watches and listens to Effects.mp4 with all three audio layers. Return timing and balance issues for precise worker repairs and repeat playback.
6. Export both masters and follow [final review](docs/review.md). Run verify. Reopen failed tasks by ID. Report only current results. Keep delivery local unless publication was requested.

## Keep reviews tied to the delivered media

Keep story and transition work in its own reviewed components. The animation team integrates those components into the shot. Terra runs the assigned renderer and submits both the clip and its generated `shots/ID.render.json`. For standard 2D run `python -m studio.motion2d PROJECT ID`. Use Astra's explicit crop for a generated background. Keep a route's stationary plate separate from its moving cutout. If a render input changes, follow the fresh assignment from `next` and have independent Astra check the resulting movie again.

For both music and SFX, audition each excerpt against the current directed draft and picture. Astra selects the actual auditioned edit. A rejected choice must change at the named cue. Return timing and balance changes through the review of the mixed cut, then screen that cut again.

## When work changes

Use `python -m studio status PROJECT`. Changed research, narration or treatments require a new independent scene review and techniques seal. Changed footage or animation requires a new narrated picture and both sound passes. A score change requires a new scored screening and effects pass. An effects-only edit requires the SFX seal, mix, export and final reviews. Retain existing review history.

## When editing the studio

Build test inputs in temporary directories. Run `python -m unittest discover -s tests -v`, `python -m studio.specialists --check` and `npm test`. Keep credentials, production data and generated film assets out of Git.
