# Assign a specialist team

The [catalog](technique-coverage.md) links 276 teams. Each team has a planner, worker and independent reviewer. The category is part of the identity. For example, an editing match cut and a transition match cut have separate briefs. Repeat cues for the same technique in one shot share the same specialists and keep their individual times.

## What to load

```sh
python -m studio routes --choice 02 "Rack focus"
python -m studio next "$P"
python -m studio dispatch "$P" --shot V01
```

The Python queue schedules work and checks returned files. Codex delegates it. Give the assigned agent the project path, task folder, model, effort and role. Use a fresh context for each role. Batch compatible tasks for the same role. Send only their instructions, inputs and media. If the host does not list nested roles, launch the explicit model in a fresh context with the task's generated `instructions.md` and `job.json`. The instructions contain the checked-in profile and the relevant department constraints. If the required model or playback is unavailable, leave the task pending.

## Record the dispatch

After a successful launch, send the specialist the identity returned by the host and any explicit model confirmation. A host that returns only a task name provides enough information to proceed. No user override is needed.

In `answer.json`, scene reviews and final reviews, keep the assigned role and add both source fields inside `agent`. For example, if the host returns only `/root/production_director_0123456789ab` after accepting a request for Astra, the specialist records

```json
{
  "agent": {
    "role": "production_director",
    "context": "/root/production_director_0123456789ab",
    "context_source": "task_name",
    "model": "gpt-6.3-astra",
    "model_source": "requested"
  }
}
```

- Prefer the host’s `agent_id` and set `context_source` to `host_id`. Otherwise copy the name returned by `spawn_agent` or listed by `list_agents` and set `context_source` to `task_name`. Keep the entire canonical path when supplied, including parents such as `/root/editor/researcher_a1b2c3d4e5f6`. Never infer an identity from the proposed request label or construct a path.
- Record the explicitly requested model. Set `model_source` to `requested` unless the host explicitly confirms the running model, in which case use `confirmed`. Model availability and a successful launch alone do not confirm it.
- Leave the assignment pending on a failed launch, a missing identity, a reported model or role mismatch, or missing required playback. Never reuse a context across roles.

The queue validates the role and model, checks the returned task name against the current assignment on submission and keeps the source fields in the receipt. Existing three-field records remain readable as declarations without confirmation. Local Python cannot authenticate a remote model or establish that someone watched a movie.

## Check Codex dispatch

From an editable checkout with a Codex CLI that provides `debug prompt-input`, run either command.

```sh
python -m studio.codex --probe t02_rack_focus_worker
python -m studio.codex --probe-all --jobs 4
```

The check first inspects the host's `spawn_agent` tool without injecting a role. The name count describes only names visible in that tool schema. A count of zero is possible even when explicit dispatch works. For each selected role the check compares the TOML, route and generated instructions, checks the request fields against the host signature, then passes the handoff through the CLI's prompt builder. Only aggregate counts are printed. The 276 teams should give 552 Astra and 276 Terra requests. The probe makes zero model calls. Model access, actual execution and playback still need live confirmation.

For a live run, use a Codex host with the requested models and a shared checkout.

1. Run `python -m studio next "$P"`. Give the host's `spawn_agent` tool the exact `spawn` object for one ready entry. The fresh agent reads its own profile instructions and job from disk. This works without a native role selector. After clearance, `dispatch` also groups the same requests in `spawns`, parallel to `briefs`. Dispatch each job once.
2. [Record the dispatch](#record-the-dispatch). On resume, compare an existing answer with the original dispatch or the host’s agent list. Submit a matching, complete answer once. If the host still lists the same specialist for an unfinished assignment, send it the refreshed handoff and its returned identity. For a worker retry, use the new launch from `next`.
3. The specialist writes its assigned files and fills the existing form. Keep an empty `checks` object empty. Record item observations under `items`. The coordinator runs `complete` with the current task hash, then repeats `next`. A command without a task hash uses its own form and command.
4. For a first technical failure, record `fail` and use the retry request. The worker reads `failures.json` without repeating successful paid work. The next failure goes to Astra for a recovery plan.

## Lock render settings

Astra fills `answer.json.render_specs` for exactly the paths in the planning form. Each value is the complete JSON object consumed by the worker. Use the [standard renderer](motion.md) or [cinema renderer](cinema.md) as chosen by scene direction. This applies to style, frame, motion, set, light, camera and technique component files, including animation inserts. Media, renderer receipts and proof files are generated separately.

- **Set.** Supply the named objects and materials, a registered model or a project GLB. Identify source dimensions, silhouette landmarks and the closest material detail. Give a new model an exact construction plan. Existing GLBs, plates and named images are checked by content as well as path.
- **Camera.** Give frame, position, look target and vertical field of view on each key. Start at frame zero. On standard shots explicitly set `focus`, `aperture` and `maxblur` on every key. Use zero aperture and zero blur for deep focus. Cinema uses sharp optics and supports local cuts. Choose standard for focus pulls.
- **Lights.** Specify exposure and the light rig. Standard needs each source's type, position, color and intensity. Cinema needs direction, span, key color and fill. Check contact shadows and edge separation on the moving subject.
- **Proof.** State the framing, lighting, exact time and expected visible result, including how to inspect a set before the final camera and lights exist. Keep temporary proof setups outside the final shot files. A preset with baked timeline or lighting such as the Saturn study cannot stand in for these choices.
- **2D.** Give exact layer order, type, anchors, timing and motion data for the selected renderer. For a generated or edited asset, retain the directed image binding. Never replace a missing asset with a drawing.

Terra receives the confirmed objects under `job.inputs.implementation_plan.render_specs`. From the checkout run the following with the **worker's** current hash.

```sh
python -m studio apply-plan "$P" "$TASK_HASH"
```

The command writes only the listed JSON files. It does not create the media, complete the job or approve anything. Build the directed assets and proofs, run the assigned renderer, and record evidence. The queue checks the submitted data against Astra’s objects. A correct receipt alone cannot authorize a changed value. File order and whitespace are immaterial, while added fields, substitutions and omissions fail.

For a conflict, use `clarify` before continuing. When a renderer discovers an error in a direct input, identify that input explicitly. For example, `python -m studio clarify "$P" "$TASK_HASH" "The lens track crosses the subject on frame 64" --dependency V01.camera` reopens the camera plan. The worker cannot redirect an unrelated assignment. A review correction to an assigned recipe reopens its Astra planner automatically, even if the reviewer named the worker. Run `next` again.

Independent Astra reviewers compare the actual rendered frames in motion with the narrative intent and references. Reject a poor design even if its settings match. A matched recipe cannot establish taste, asset fidelity or playback. Record specific observations and timecoded corrections. Check the new proof and the resulting shot before release.

## From a plan to an approved component

For a camera with a rack focus, the queue issues the following sequence after the set proof passes.

| Task | Role | Required result |
| --- | --- | --- |
| `V01.camera.plan` | `t02_rack_focus_planner` on Astra | Position and target keys, clipping, focal planes, aperture, focus interval and a visible test for every dependency |
| `V01.camera` | `t02_rack_focus_worker` on Terra | Actual camera file, motion proof and exact implementation evidence |
| `V01.camera.inspect` | `t02_rack_focus_reviewer` on Astra | Watch the proof. Compare sightlines, focal transfer, timing and holds to every test |
| `V01.camera.integrated` | Same reviewer role | Watch the final rendered shot. Check the focus and framing against actual lighting and surfaces |

The light rig can proceed independently after set approval. The 3D render planner receives the approved set, camera and lighting together. For a 2D render the planner receives the style and frame together. Each story or transition modifier supplies a separate implementation file and proof. After inspection the animation team integrates the approved components. The modifier reviewer checks the result in the movie. A camera-only rejection preserves the approved lighting. An unrelated technique never needs a planner, worker or reviewer in this shot.

**Planning.** Start from the director's independently cleared brief. Fill `sequence`, `constraints`, `proof`, and every generated entry in `decisions` and `tests`. Use the exact units, timing, references, placement, inputs and parameter values. Define what is visible or audible at the test time. Include an isolated preview setup if a final camera or light rig is not ready. A planner cannot silently change the sealed treatment. Return such a conflict to scene direction.

**Execution.** Copy the value of `job.upstream[job.inputs.planner]` into `plan_receipt`. Read the attached plan and corrections. Use `inputs.implementation_plan` for implementation work, `film.json` for the writer’s voice directions and the draft cues for sound collection. Each research, narration and collection response also requires a plan receipt and distinct evidence. Keep the generated worker fields exactly as supplied. For shot timing, use the approved narration file and hash in `inputs.narration` when present. Produce only the assigned files. Fill `execution` in order and `evidence` for each field with its actual file, binding, coordinates or frame numbers. Multiple techniques sharing an output have one integrating writer. Extra specialists produce reusable implementation data in `out/components/` and a real clip in `out/proofs/`. The owner receives the approved files and their hashes. Preserve their data and report where each was connected.

**Proof.** Style, layout and lighting use rendered PNGs. Artwork uses the exact registered PNGs. Set and camera proofs use the shot's frame count at 24 fps. Use isolated preview files for unfinished components. Never overwrite production shots or approved inputs to make a proof. The shot renderer runs only on its own assignment. A completed movie or insert serves as its own moving proof.

**Review.** Inspect every listed output in `inputs.media` first. Write distinct observations in `checks` and `items`, including a master timestamp inside each assigned range. State the actual `playback_method`. Use `inspected` for the rendered still itself, `watched` for full motion, `heard` for audio, and `synchronized` for simultaneous audiovisual playback. On a still, inspect the assigned pose and identify which timing checks require the integrated screening. Never claim to see movement in a still. A clip, interview, transition, score or effect needs its required playback before that stage can pass.

## Deciding how to make a component

Astra chooses the method in [the scene inventory](pyramid.md). During each shot plan, fill the generated `visual_methods` map with the exact method for every assigned ID in `inputs.visual_methods`. For example, use `{"bag":"edit","date":"native"}` for an edited satchel and a typeset date. Explain the binding and expected result in the corresponding decision and test. Every worker and reviewer gets the same method and checks.

If a shot needs new artwork, a reference edit or registered reuse, the implementation planner can stop before issuing instructions. Keep the generated form and actual agent fields. Add one complete visual part under `art_request` in the plan's `answer.json`. For example, a 2D layout planner can request a new prop with the following addition.

```json
{
  "art_request": {
    "id": "bag",
    "kind": "prop",
    "method": "generate",
    "subject": "A passenger's satchel",
    "purpose": "Identify the same passenger across two departures",
    "why": "The worn strap and stitching need to remain recognizable",
    "canvas": "cutout",
    "prompt": "Front view of a square, worn tan satchel, tarnished brass catch and one stitched repair on the left strap. Diffuse light from upper left. No text or shadow. Transparent margin on all sides."
  }
}
```

For an edit also supply `reference` and `preserve`. Use a separate ID for artwork accompanying a record, measurement or native mesh. On a recorded scene include a placement or name an animated insert. For a 3D reconstruction use mapped artwork on genuine geometry. Review [the full method rules](pyramid.md) before submitting.

On `complete` the queue validates and records the request under `workflow/art-requests/`, updates the draft in `techniques.json` and withholds execution. The scene director refreshes the affected dependency form. Independent scene clearance must pass again. Run `next` for fresh task hashes. The artwork team now plans, executes and inspects the directed PNGs before use. A Terra worker with a missing decision uses `clarify`. For a defect in previously rendered artwork the Astra reviewer uses `image_edit` to preserve the actual returned pixels.

## Return a defect

- Terra reports a missing decision with `python -m studio clarify "$P" TASK_HASH "Which source range covers the last 48 frames?"`. This reopens the responsible Astra plan. Use `fail` for technical errors.
- Astra sets `decision` to `revise`, selects an allowed `target` and `item`, and gives the exact defect time, parameter changes in `fix` and visible or audible `retest`. A worker correction preserves the approved plan. A planning error returns to the listed planner.
- After the assigned agent returns, run `python -m studio complete "$P" TASK_HASH` with the full hash from `next`. Re-run `next`. Reviews block downstream work until they pass. Changing a reviewed file or plan invalidates its dependent receipts. A replaced output gets a fresh task hash and blank answer. Use the new hash and preserve the old task folder. Rejected media must change before that screening can pass. For narration returned to the writer, a changed placement of the affected take also qualifies for fresh listening.

## Maintain the catalog

The [recipe files](../studio/recipes) supply the ordered steps, dependencies, playback checks and repair rules. Edit them and the role guidance in [specialists.py](../studio/specialists.py), then run the offline checks.

```sh
python -m studio.specialists --write
python -m studio.specialists --check
python -m unittest discover -s tests -p 'test_catalog_routing.py'
```

The routing test traces the production graph for all 276 choices with synthetic upstream receipts. It checks role order, prerequisites and every leaf on all three forms. It does not render 276 films. Run the complete suite for live file validation, stale input tests and real FFmpeg fixture encodes.
