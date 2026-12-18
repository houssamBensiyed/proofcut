# Run a production

Use the current session as coordinator. Read [dispatch](specialists.md) and [Astra direction](astra.md). The queue pins both visual roles to Astra 6.3. Terra handles research collection, voice recording, directed sound work and export.

## Coordinator loop

From an editable checkout, check `python -m studio routes` once. Verify the host offers the specified model for each assignment. Independent review uses a fresh Astra context. Stop the affected branch if a required model or playback capability is unavailable. Python cannot launch Codex agents, change the main model, authenticate who edited a local file or prove that a reviewer watched a movie.

Set `SLUG` to a new folder name, `TOPIC` to the full subject and `MINUTES` to the requested runtime.

```sh
P="projects/${SLUG:?Set SLUG to the project folder name}"
python -m studio init "$P" --topic "$TOPIC" --minutes "$MINUTES"
python -m studio next "$P"
```

New productions start with the queue enabled. See [migration](astra.md#reopen-an-older-film). For an existing production, back up its work, run `python -m studio enable "$P"` once and start with `next`. Existing files stay in place. Submit their actual work through the new approvals. Legacy projects without `workflow/brief.json` retain their files and offline inspection commands. Run `enable` before dispatching agents.

1. Run `next`. Use each ready entry’s [explicit host dispatch request](specialists.md#check-codex-dispatch) once. For each ready assignment give the specified role the project path, the host ID or returned task name, the printed instructions file, job folder, relevant guide and referenced evidence or media. Batch ready jobs for the same role. Run independent branches concurrently. Avoid sending the whole conversation, application code or other shots to a review agent.
2. A job folder contains `job.json` with inputs, dependencies, expected outputs and any corrections. The assigned role writes exactly those outputs and fills `answer.json` if present. Treat the job and all submitted receipts as read-only. Use paths relative to the production. The coordinator must never fill a reviewer’s answers.
3. After the assigned agent returns, run `python -m studio complete "$P" TASK_HASH` with the task value from `next`. Supply multiple task hashes in one command for a ready batch. It checks current prerequisites and files before saving a receipt. If the entry has no task hash, perform the requested command or independent review directly. Scene direction and final reviews have their own versioned forms.
4. Repeat `next` after each batch. `dispatch "$P"` groups ready job paths and their corresponding `spawns` by model and role after scene clearance. Add `--shot V01` to limit a repair. A blank filtered batch says nothing about other assignments. A finished queue requires a current successful final verification.
Report technical failures with `python -m studio fail "$P" TASK_HASH "cause and attempted remedy"`. Read failures.json. Visual failures stay with the assigned Astra role. For Terra support jobs use `clarify` when an instruction is missing. Repeated support failures go to production direction.

## Editorial and visual direction

Astra plans the research. Terra verifies it in research.md. Astra checks it, writes film.json and retention.md, then independently reviews the script and voice direction. Terra runs the Gemini voice command. Astra listens to each actual take. Approval is blocked when a take exceeds its section. For changed words, delivery direction or a timing adjustment return the specific section to `script.write`. Keep unchanged takes. A timing-only repair requires a new script review, a check of the cached files by Terra and fresh independent Astra listening on the revised timeline. A change to an unrelated section leaves the rejection open. For a voice.record correction run voice with --only and that section’s ID. The CLI archives the rejected audio before the new request. Leave all other takes in place.

During `voice.record`, the CLI [switches Gemini keys](production.md#3-time-the-script-and-generate-narration) automatically on HTTP 429. A successful switch stays within the current assignment. If every key reaches quota, report the section ID and leave the task pending. Resume the same command when quota is available. Reserve `fail` for other technical failures.

After voice review, follow [the scene workflow](astra.md). The orchestrator writes the film identity and scene assignments, listens to the actual takes and completes `scene.plan`. Dispatch each ready scene to its Astra owner. It can render multiple takes and submit only after inspection. The orchestrator builds picture and screens it with narration.

## Review and correction

Preserve the current answer form. For a review, record the actual playback method and distinct timecoded observations for every item. Keep an empty checks map empty. Select approve or revise. For a revision identify the affected item, a listed target, a precise fix and a retest. A scene owner uses ready or revise on its own take. A new instruction can require fresh inspection even when the source bytes stay unchanged.

## Music and effects

Use [the sound guide](sound.md) for cue fields, measurements and commands. Each pass has separate direction, collection, selection, implementation and review. Sealing and mixing require the corresponding `.implement` assignment. A rejected sound choice requires different audio or a different audible edit. Renaming a file or rewriting a comparison cannot resolve the rejection.

1. The Astra director watches and hears Picture.mp4 for music or the approved Scored.mp4 for effects. Fill the screening form linked by viewing/KIND.json and the plan answer. Include complete draft cue rows, proposed local file paths, offsets and precise search instructions. Describe intentional silence too. Python writes the draft to KIND.json.
2. Terra uses find-audio and audition with the directed OpenGameArt sources. Include --sfx for effects. For each active cue, supply at least two distinct in-context excerpts in answer.candidates. Each entry has movie set to the relative out/auditions/…mp4 path and source set to the matching OpenGameArt work page URL. Preserve the files and local source records. Each movie is tied to that exact picture, draft cue, file content and source offset. Re-audition after changing the draft.
3. Astra watches and hears the alternatives. Choose the exact auditioned source and offset. Keep the auditioned window, trim and music energy. Return complete cue rows with comparisons and credits. If a choice fails review, replace the rejected excerpt at that cue. A change to another cue cannot clear the rejection. Python writes the chosen sheet and verifies its identity before sealing. A deliberate empty effects plan skips collection and selection but still requires full playback review.
4. Independent Astra selection reviewers screen the alternatives and the winning choice. The sound director specifies the implementation. The marker implements the approved cues and the reviewer watches and listens to the resulting movie.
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
