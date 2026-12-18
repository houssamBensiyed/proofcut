# Run a production with Terra and Astra

Prefer **Terra 6.1** as coordinator. If the main model is fixed, use that session to run the queue and delegate the returned assignments with their explicit models. Astra 6.3 makes creative decisions, writes the complete script and reviews the actual results. Terra workers implement those decisions. Python performs local scheduling, form generation, hashing, rendering and validation.

Read [the specialist handoff](specialists.md) before dispatch. It defines the per-dependency decisions, proofs, dispatch records, clarification command and correction loop. Follow [the dispatch format](specialists.md#record-the-dispatch) in task answers and separate reviews. The queue accepts legacy receipts with a valid role, model and context. When a saved identity is invalid, `next` issues a replacement task and preserves the original files and receipt. Keep the production files and reuse unchanged inputs.

## Coordinator loop

From an editable checkout, check `python -m studio routes` once. Verify the host offers the specified model for each assignment. Independent review uses a fresh Astra context. Stop the affected branch if a required model or playback capability is unavailable. Python cannot launch Codex agents, change the main model, authenticate who edited a local file or prove that a reviewer watched a movie.

Set `SLUG` to a new folder name, `TOPIC` to the full subject and `MINUTES` to the requested runtime.

```sh
P="projects/${SLUG:?Set SLUG to the project folder name}"
python -m studio init "$P" --topic "$TOPIC" --minutes "$MINUTES"
python -m studio next "$P"
```

New productions start with the queue enabled. For an existing production, back up its work, run `python -m studio enable "$P"` once and start with `next`. Existing files stay in place. Submit their actual work through the new approvals. Legacy projects without `workflow/brief.json` retain their files and offline inspection commands. Run `enable` before dispatching agents.

1. Run `next`. Use each ready entry’s [explicit host dispatch request](specialists.md#check-codex-dispatch) once. For each ready assignment give the specified role the project path, the host ID or returned task name, the printed instructions file, job folder, relevant guide and referenced evidence or media. Batch ready jobs for the same role. Run independent branches concurrently. Avoid sending the whole conversation, application code or other shots to a review agent.
2. A job folder contains `job.json` with inputs, dependencies, expected outputs and any corrections. The assigned role writes exactly those outputs and fills `answer.json` if present. Treat the job and all submitted receipts as read-only. Use paths relative to the production. The coordinator must never fill a reviewer’s answers.
3. After the assigned agent returns, run `python -m studio complete "$P" TASK_HASH` with the task value from `next`. Supply multiple task hashes in one command for a ready batch. It checks current prerequisites and files before saving a receipt. If the entry has no task hash, perform the requested command or independent review directly. Scene direction and final reviews have their own versioned forms.
4. Repeat `next` after each batch. `dispatch "$P"` groups ready job paths and their corresponding `spawns` by model and role after scene clearance. Add `--shot V01` to limit a repair. A blank filtered batch says nothing about other assignments. A finished queue requires a current successful final verification.

If a worker encounters a technical failure, record `python -m studio fail "$P" TASK_HASH "cause and attempted remedy"`. Read failures.json. One retry may fix the technical cause while preserving the brief. A second failure routes the evidence to Astra for a specific recovery plan and retest. A creative change always goes to the relevant Astra planner for renewed approval. Preserve cached takes and assets. Never retry a paid operation blindly. Report only actual usage supplied by the host.

The [render settings](specialists.md#lock-render-settings) for original shots come from the owning Astra planners. A Terra worker with `render_specs` runs `python -m studio apply-plan "$P" TASK_HASH` before building proof or rendering. Use `clarify` for missing values and `--dependency` for a conflict in a direct input. On a recipe revision, wait for the new Astra plan and use the newly issued worker task. Existing productions can request new plans for affected branches after this upgrade.

## Editorial and visual direction

Astra plans the research. Terra verifies it in research.md. Astra checks it, writes film.json and retention.md, then independently reviews the script and voice direction. Terra runs the Gemini voice command. Astra listens to each actual take. Approval is blocked when a take exceeds its section. For changed words, delivery direction or a timing adjustment return the specific section to `script.write`. Keep unchanged takes. A timing-only repair requires a new script review, a check of the cached files by Terra and fresh independent Astra listening on the revised timeline. A change to an unrelated section leaves the rejection open. For a voice.record correction run voice with --only and that section’s ID. The CLI archives the rejected audio before the new request. Leave all other takes in place.

During `voice.record`, the CLI [switches Gemini keys](production.md#3-time-the-script-and-generate-narration) automatically on HTTP 429. A successful switch stays within the current assignment. If every key reaches quota, report the section ID and leave the task pending. Resume the same command when quota is available. Reserve `fail` for other technical failures.

After `voice.review`, assign `scene.plan` to the Astra scene director. Astra splits the spoken sections into scenes in [techniques.json](direction.md). Inspect a branch before choosing it, then generate the actual planning forms.

```sh
python -m studio pyramid --mode 3d --choice 03 "3D reconstruction" --choice 02 "Rack focus"
python -m studio pyramid --mode 2d --choice 04 "Route animation"
python -m studio dependencies "$P"
```

The [resolver](../studio/dependencies.py) combines each mode with [individually authored technique trees](pyramid.md). Astra declares visual_parts before generating the forms. Shot planners confirm visual_methods or request a change through [art_request](specialists.md#deciding-how-to-make-a-component) before execution. Complete each ordered step, playback check, repair and placement. Repeated choices share one branch and retain all timed cues. Only specified components and selected techniques are active.

| Mode | Required build | Optional components | Execution order |
| --- | --- | --- | --- |
| 3d | Geometry, surfaces, blocking, set, camera movement, lens, lighting, shadows and focus | rig, physics, textures, atmosphere | Set → camera and light in parallel → render |
| 2d | Subjects, layer order, background, composition, keyframes, easing and holds | masks, parallax, type | Shared style → frame → motion and render |
| footage | Work, locator, context, source range, crop and continuity | restoration | Source and trim the specified excerpt |
| evidence | Source, exact passage, region, highlight, credit and reading hold | redaction | Prepare the approved record |

Typography, parallax and masks activate when selected. Use standard for a focus pull, mapped textures or skinning. For deep focus specify the intended sharp range and disabled blur. Give Astra the printed form paths under plans/. The director fills each field with concrete instructions, including measurements, frame numbers, subjects, named assets, source windows and observable tests. Blank or placeholder fields block scene review. Plan artwork and any external sources here. Escalate missing source decisions to the director.

The director fills `heard`, `playback_method` and `selection` in the task answer. Submit `scene.plan` with `complete`. This records the selected scenes, all generated implementation files, reference images and recorded excerpts. Changes to these inputs reopen the director assignment. Run scene-review, submit independent decisions with seal techniques and require clearance. The seal covers the plans and reference hashes. Keep completed forms. Use exact 24 fps frame counts at offset zero. Retain recorded speech on interview source clips. Follow the [component and artwork workflow](pyramid.md). Complete execution entries for the assigned steps, review all component proofs before assembly, then screen every finished shot. Use the clips mapping in the picture job.

## Review and correction

Fill checks for each assigned technique using the actual result. A review job lists the actual deliverables, time ranges, repair targets and prior corrections. For text inspect the referenced documents. For video play the full clip and set watched. For audio listen and set heard. For audiovisual assignments, including spotting, audition selection and master review, enter `synchronized` and the actual `playback_method`. Separate listening and frame inspection cannot establish sync. Enter a specific observation per item at a master time inside its interval. For silent clips subtract the scene start to find the local movie time. Leave pending when playback is unavailable.

For approval set decision to approve. For revise set item to the affected ID, name one listed target and give the precise change and observable retest. A change to camera focus reopens the camera job and integrated render. The light rig remains current. Astra watches the changed movie again. A rejected file cannot pass by resubmitting the same bytes.

Animation workers submit the movie and its renderer-generated `shots/ID.render.json`. Standard 2D uses `python -m studio.motion2d PROJECT ID`. The queue rechecks movie and input hashes on resume, including external files used by the renderer. A changed font, plate, image or GLB can reopen work even when the recipe text is unchanged. Older queued 2D jobs without a receipt need a new render and playback review. Use `next` for current tasks and keep the existing history.

## Music and effects

Use [the sound guide](sound.md) for cue fields, measurements and commands. Each pass has separate direction, collection, selection, implementation and review. Sealing and mixing require the corresponding `.implement` assignment. A rejected sound choice requires different audio or a different audible edit. Renaming a file or rewriting a comparison cannot resolve the rejection.

1. The Astra director watches and hears Picture.mp4 for music or the approved Scored.mp4 for effects. Fill the screening form linked by viewing/KIND.json and the plan answer. Include complete draft cue rows, proposed local file paths, offsets and precise search instructions. Describe intentional silence too. Python writes the draft to KIND.json.
2. Terra uses find-audio and audition with the directed OpenGameArt sources. Include --sfx for effects. For each active cue, supply at least two distinct in-context excerpts in answer.candidates. Each entry has movie set to the relative out/auditions/…mp4 path and source set to the matching OpenGameArt work page URL. Preserve the files and local source records. Each movie is tied to that exact picture, draft cue, file content and source offset. Re-audition after changing the draft.
3. Astra watches and hears the alternatives. Choose the exact auditioned source and offset. Keep the auditioned window, trim and music energy. Return complete cue rows with comparisons and credits. If a choice fails review, replace the rejected excerpt at that cue. A change to another cue cannot clear the rejection. Python writes the chosen sheet and verifies its identity before sealing. A deliberate empty effects plan skips collection and selection but still requires full playback review.
4. Independent Astra selection reviewers screen the alternatives and the winning choice. Each selected sound technique gets its own implementation plan, execution and screening. After Astra supplies the integration plan, Terra runs seal music and preview, or seal sfx and effects. Astra reviews Scored.mp4 with voice and music before any effects work. Then Astra reviews Effects.mp4 with picture, narration, music and effects before export.
5. For a timing or level change, target music.implement or sfx.implement and add a complete corrected cues array to the review answer. Keep the selected assets and scene overlaps. To replace a sound or change which scenes contain a cue, target music.plan or sfx.plan for renewed spotting. Effects review can return music. A score change invalidates the effects pass. Rebuild, watch and listen again.

After approval, Astra issues export.plan. Terra aligns captions, runs export and submits the export task. The exporter copies the reviewed Effects.mp4 to Film.mp4, creates the voice-only master and prepares [independent final review](review.md). For a final return use `python -m studio return-task "$P" V01.camera REQUEST_ID` with the current fixes.csv. Use music.plan or sfx.plan for sound requests. Route the first upstream defect, then follow next. Preserve the other outstanding requests for rechecks on the new cut. Only verify can report a final pass.

## Delegation audit

The queue records each newly ready assignment before filtering by shot. A `ready` event means a specialist is needed. A `launched` event records what the coordinator observed in the host. Only the host can confirm that an agent actually started.

After each successful launch, use the exact `spawn.task_name` from the ready entry and the host-returned context. Choose one command according to the identifier the host supplied.

```sh
python -m studio launched "$P" "$SPAWN_TASK_NAME" "$HOST_ID" --source host_id
python -m studio launched "$P" "$SPAWN_TASK_NAME" "$FULL_TASK_PATH" --source task_name
```

Run `python -m studio audit "$P"` after dispatch, when resuming and before delivery. The command rebuilds the current queue and refreshes `workflow/delegation-audit.json`. The snapshot also refreshes on `next`, `status` and queued `dispatch`. The chronological log is `workflow/delegations.jsonl`. Keep both with the private production.

| Finding | What to do |
| --- | --- |
| `missing_launch` | Compare the named job and role against the host’s running agents. Record the actual context if already launched. Otherwise dispatch it when capacity allows. |
| `awaiting_result` | Check the launched agent’s progress before starting another copy. |
| `discrepancies` | Inspect the timestamp, task name and reported contexts. A result or failure without a launch record, a mismatched identity or an unrecorded command leaving the queue needs investigation. |
| `unlogged_receipts` | Verify the original records. Older projects may have valid receipts from before logging began. |

The audit exits with status 1 for missing launches, discrepancies or unlogged receipts. Pending results alone are expected while agents work. Historical findings persist even when the next stage starts. A superseded task may have been invalidated by an upstream change. A command leaving the queue does not prove a review passed. Check the review form and verdict separately.

The audit covers the work the queue requires at each stage it observes. It cannot discover an assignment missing from the workflow definition, independently authenticate host activity or certify playback. Keep the production gates and final `verify` check in place.

### One host context for several ready tasks

For compatible jobs of the same role and model, include every assigned folder
in the one host handoff. Record the first launch as usual. Before completing
any member, record each additional task with the same canonical context.

```sh
python -m studio launched "$P" "$FIRST" "$CONTEXT" --source task_name
python -m studio launched "$P" "$SECOND" "$CONTEXT" --source task_name --batch-leader "$FIRST"
```

Both task names must be active. The first task must have its own launch.
Use the host-returned context in every answer. Each task still needs its own
evidence, validation and result. Never group different roles or mark work as
launched merely because it appeared in the queue.
