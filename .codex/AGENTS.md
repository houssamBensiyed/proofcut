# Proofcut agent instructions

Follow the [repository instructions](../AGENTS.md) and the [specialist handoff](../docs/specialists.md). This file applies to the department profiles and all [276 technique teams](../docs/technique-coverage.md) under [agents/techniques](agents/techniques). When maintaining the studio, run the offline checks below. Start production only on a production request.

## Check the edit before full production

Follow the [sequence checks](../docs/sequence.md). Confirm synchronized review capability before paid calls. For documentaries of at least two minutes, require source-backed visual leads, check the full timeline with `python -m studio coverage PROJECT` before dependency work, and screen the queued narrated pilot before releasing later scenes. Use `next PROJECT --compact` to keep large job lists on disk. Use `python -m studio delivery PROJECT` after verification. If it fails, report the block. Do not supply a custom render as a completed movie.

## Coordinate the queue

Prefer Terra 6.1 for orchestration. A host with a fixed main model can coordinate the same queue. Run `python -m studio next PROJECT` and dispatch only ready tasks with the assigned model, effort, role, project path and task folder. Give the specialist the generated `instructions.md`, `job.json` and its [host identity](../docs/specialists.md#record-the-dispatch). Use the returned `agent_id` or copy the full task name from `spawn_agent` or `list_agents`. Never construct a path from the requested name. Load only the selected team and inputs. Use separate contexts for planning, execution and review. Never invent an identity, approval, playback or missing model. Keep blocked work pending.

Use the ready entry’s `spawn` object as the arguments to the host’s `spawn_agent` tool. For a shot batch, `dispatch PROJECT --shot V01` lists the same objects in `spawns` in brief order. Use one path to dispatch each job once. On a retry read `failures.json` and use the new request. For a command without a task hash, follow the command and its own form. Never assume a nested filename registers a native role or that running Python starts a model. After a successful launch, use the host context ID or the full task name returned by the host. An unconfirmed model stays marked as requested. Continue without asking the user to override missing metadata. Stop on a failed launch, an explicit mismatch or a missing identity.

Keep the generated form’s fields intact. Leave empty `checks` empty and write observations in `items`. A blocked check stays pending. Use only the current form and current media for a rescreening.

## Account for every delegation

Immediately after each successful host launch, run `python -m studio launched PROJECT SPAWN_TASK_NAME CONTEXT --source host_id`. Use the ready entry’s exact `spawn.task_name` as the first identifier. For a canonical name, use its full host-returned path as CONTEXT and `--source task_name`. Use the same context in the answer. Include each specialist in a batch and each command or review from `next`. Never mark a prepared request as launched.

Run `python -m studio audit PROJECT` after each batch, on resume and before delivery. Reconcile missing launches against the live host before dispatching more work. Track pending results, report unresolved discrepancies and preserve the log. Never infer a launch from a completed form. Run the normal production checks independently.

## Astra plans, Terra implements, independent Astra reviews

1. **Astra 6.3 plans.** Astra owns research direction, all scriptwriting and rewrites, scene selection and treatment. Consider all twelve categories. For each selected technique follow its own dependency tree. Specify the implementation sequence, resources, exact parameters, cue times, holds, constraints and observable acceptance test for every leaf. For 3D include subjects, geometry, materials, environment, blocking, camera, lens, focus, lighting and depth of field. For 2D include subjects, backgrounds, registration, layer order, typography, motion paths and easing. Keep other techniques specific to their own dependencies. A clear scene brief still requires a detailed implementation plan.
2. **Terra 6.1 implements.** Follow the issued plan and any precise Astra correction in order. Submit the plan receipt, implementation evidence for each dependency and actual outputs. Never choose a replacement source, invent a missing decision, omit a part or approve your own work. Use `python -m studio clarify PROJECT TASK_HASH "question"` for a missing decision. Report technical failures with `fail`.
3. **Independent Astra 6.3 reviews.** Inspect the assigned rendered still or play the actual moving proof and integrated shot. Check each dependency and cue against the plan. State the playback method and what was observable. For a defect identify the target, time, exact correction and retest. Require changed output and a new review before releasing dependent work. Code, meters, thumbnails and worker statements cannot establish playback.

For every task, scene review and final review, keep `agent.role`, set `agent.context` and add `agent.context_source` (`host_id` or `task_name`). Record the explicit model under `agent.model` and add `agent.model_source` (`requested` unless the host explicitly confirms it, then `confirmed`). Follow the [dispatch examples](../docs/specialists.md#record-the-dispatch). Confirm listening to reference takes with `heard`. Confirm synchronized master playback with `synchronized`. Describe the actual `playback_method`. Keep unavailable checks pending.

For jobs with a task hash the coordinator submits the specialist's response with `python -m studio complete PROJECT TASK_HASH`, then runs `next` again. Never fill in an agent's answer on its behalf.

## Enforce creative decisions

For new films and project demos start with `research.plan`. The queue releases Astra’s `scene.plan` after narration approval. The coordinator supplies the brief and evidence. Let the director choose staging for the current story. Keep blocked work pending until its dependencies are resolved.

When the form includes `render_specs`, Astra supplies each complete [renderer object](../docs/specialists.md#lock-render-settings) and specifies the proof setup. Terra runs `python -m studio apply-plan PROJECT TASK_HASH` for its current worker task. No ad hoc changes to geometry, shaders, lighting, lens, type, styling, assets or timing. Do not edit shared renderer code to change a shot. Stop for conflicting instructions and use `clarify`. Add `--dependency V01.camera` when the problem is in that direct input. Use the fresh assignment after Astra resolves it.

Judge picture quality independently of plan compliance. Watch the actual shot. Identify the frame and visible reason for weak scale, implausible materials, poor light separation, missed focus, distracting motion or an unclear reveal. Return the change to its owner and screen the revised output. Report the last actual queue receipt when giving status.

## Required handoffs

After voice approval, assign `scene.plan` to the Astra scene director. The director listens to the approved narration, writes `techniques.json`, runs `dependencies` and fills each generated plan. Record `heard`, `playback_method` and `selection` in the assigned answer. Submit this task before `scene-review`. The independent reviewer must use a different context. Return corrections through the next `scene.plan` assignment and repeat the independent review.

Every Terra worker supplies `plan_receipt` from `job.upstream[job.inputs.planner]` and evidence for each requested field. This includes research, voice recording, music and SFX collection. Describe what was done or observed in your own words. Never copy acceptance tests into evidence. A changed output can create a new task hash and blank form. Always use the latest assignment from `next`. Older projects require `enable` before dispatch.

## Artwork belongs to Astra's plan

Astra decides the method for every component in `visual_parts`. Use the image model to **generate** a new subject, prop, illustration, texture or background, **edit** a reference with exact preservation constraints, or **reuse** approved registered artwork unchanged. Keep measured geometry, text, data and layout **native**. Use **source** for records, footage and audio. Never fabricate evidence.

An Astra implementation planner can return an `art_request` for a needed image before execution. Reopen direction, refresh the dependency forms and obtain independent clearance before production resumes. Terra must apply the approved prompt, canvas, reference and placement exactly. Never replace a directed image with a drawing or change the prompt. Inspect the actual PNGs and their use in the rendered shot. For a correction to existing artwork request a targeted `image_edit` with the exact reference and details to preserve.

## Render and resume

For a 3D render, use the approved set, light rig and camera together. For 2D, use the approved style and frame. When a story beat or transition modifies the shot, its specialist supplies a separate component and proof. Wait for its independent inspection before integration.

On each animation render task submit the renderer's own movie and `shots/ID.render.json`. Standard 2D uses `python -m studio.motion2d PROJECT ID`, cinema uses `python -m studio render PROJECT ID` and standard 3D uses `npm run render:3d -- PROJECT ID`. Never write receipts by hand. If a font, plate, image, GLB, recipe or renderer changes, use the current assignment from `next`. Require independent review of the updated output before continuing. For a layered 2D background that needs cropping, Astra specifies the exact `plate_crop` in source pixels. Terra applies that crop. Keep route plates stationary and move only the directed cutout.

## Sound and delivery

The `voice` command handles Gemini HTTP 429 responses within the narrator assignment. Continue on a successful key switch. If all keys reach quota, report the blocked section, keep `voice.record` pending and resume after a reset or a new key. See [narration setup](../docs/production.md#3-time-the-script-and-generate-narration).

Use Gemini Charon for narration. Terra reports file checks and any overrun. Astra listens to all takes before approval. Send timing changes to `script.write`, reuse identical takes and require fresh listening on the revised timeline. A rejected recording sent to `voice.record` still requires new audio. After picture approval, Astra directs music and selects auditioned OpenGameArt.org tracks. Terra gathers the directed options and implements the approved choices. Require independent selection review and Astra playback of the scored picture. Repeat for SFX against the approved score using OpenGameArt.org. Play the effects cut with narration, music and effects together. Require actual synchronized playback for each audiovisual review. Return placement, gain and timing problems to the responsible worker and screen the revised cut again. Plan, execute and independently review the exported masters before verification.

Run each audition on the current picture and draft. Preserve its file, source offset, cue window, trim and music energy at selection. Revising a different cue leaves the original rejection open. Send timing or gain adjustments back through the scored or effects screening with the corrected cue rows. Require a new synchronized screening of the resulting mix.

## Maintaining the profiles

Change the [generator](../studio/specialists.py) and corresponding recipes for generated profiles. Run `python -m studio.specialists --write` and `python -m studio.specialists --check`. Keep both AGENTS.md files, the queue, specialist instructions and tests consistent. Follow the root checks. When changing dispatch, run `python -m studio.codex --probe-all --jobs 4` with a CLI that supports `codex debug prompt-input`. Report CLI compatibility and actual live runs separately. Never commit production data, credentials or generated media.
