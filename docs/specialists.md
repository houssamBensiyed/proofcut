# Assign a specialist team

The [catalog](technique-coverage.md) links 276 teams. Each team has a planner, worker and independent reviewer. The category is part of the identity. For example, an editing match cut and a transition match cut have separate briefs. Repeat cues for the same technique in one shot share the same specialists and keep their individual times.

## What to load

```sh
python -m studio routes --choice 02 "Rack focus"
python -m studio next "$P"
python -m studio dispatch "$P" --shot V01
```

The Python queue schedules work and checks returned files. Codex delegates it. Give the assigned agent the project path, task folder, model, effort, role and its actual host context ID. Use a fresh context for each role. Batch compatible tasks for the same role. Send only their instructions, inputs and media. If the host does not list nested roles, launch the explicit model in a fresh context with the task's generated `instructions.md` and `job.json`. The instructions contain the checked-in profile and the relevant department constraints. If the required model or playback is unavailable, leave the task pending.

Every queued response reports `agent.role` as supplied, `agent.model` as actually dispatched and `agent.context` as the host agent ID. The queue rejects wrong declarations and reuse of a context across roles. These fields are an audit record. Local Python cannot authenticate a remote model or establish that someone watched a movie. The coordinator must check host dispatch and preserve truthful playback reports.

## Check Codex dispatch

From an editable checkout with a Codex CLI that provides `debug prompt-input`, run either command.

```sh
python -m studio.codex --probe t02_rack_focus_worker
python -m studio.codex --probe-all --jobs 4
```

The check first inspects the host's `spawn_agent` tool without injecting a role. The name count describes only names visible in that tool schema. A count of zero is possible even when explicit dispatch works. For each selected role the check compares the TOML, route and generated instructions, checks the request fields against the host signature, then passes the handoff through the CLI's prompt builder. Only aggregate counts are printed. The 276 teams should give 552 Astra and 276 Terra requests. The probe makes zero model calls. Model access, actual execution and playback still need live confirmation.

For a live run, use a Codex host with the requested models and a shared checkout.

1. Run `python -m studio next "$P"`. Give the host's `spawn_agent` tool the exact `spawn` object for one ready entry. The fresh agent reads its own profile instructions and job from disk. This works without a native role selector. After clearance, `dispatch` also groups the same requests in `spawns`, parallel to `briefs`. Dispatch each job once.
2. Confirm the actual requested model was used. Supply the returned host context ID to that specialist. A generated task name is only a routing label. Do not substitute it for the actual ID. Keep blocked assignments pending and report any discrepancy.
3. The specialist writes its assigned files and fills the existing form. Keep an empty `checks` object empty. Record item observations under `items`. The coordinator runs `complete` with the current task hash, then repeats `next`. A command without a task hash uses its own form and command.
4. For a first technical failure, record `fail` and use the retry request. The worker reads `failures.json` without repeating successful paid work. The next failure goes to Astra for a recovery plan.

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
