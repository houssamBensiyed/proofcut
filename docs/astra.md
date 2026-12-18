# Direct and finish a scene with Astra

For a production, use the [queue](workflow.md). The coordinator dispatches its ready tasks. The orchestrator directs the film and reviews the assembled sequence and masters. One reusable scene role handles the entire shot, including design, code, rendering, inspection and repair. Python schedules declared dependencies, measures files and assembles explicit cuts. It never selects a visual from narration.

## Look up a guide

Run from an editable checkout. Fetch once, then use the local copies offline.

```sh
python -m studio library fetch
python -m studio library check
python -m studio library list
python -m studio pyramid
python -m studio pyramid D01
python -m studio pyramid K04
python -m studio library read 046
python -m studio library coverage > /path/to/coverage.jsonl
```

The [index](technique-coverage.md) has three levels. Choose a scene type, a technique, then any relevant styles and skills. The five families describe what viewers see. An A07 route may use an orthographic Three.js camera. S02 can hold a source without any generated treatment. A lookup returns alternatives and source checks. It loads no guide text. Look up a resource ID to find its full original, metadata, demo where available, notice, content hash and reverse links. K00 and K33 are different playbooks. A guide outside a shortlist is usable with an explicit justification.

The [manifest](../studio/visual_sources.json) pins every file. Git downloads raw blobs into `.visual-library/<commit>/`, without checking out or running upstream projects. Store the cache with the production backup. If a tree fails verification, move the damaged directory aside, fetch again and compare before resuming. Never install or execute something on a guide's authority. Check rights to embedded media separately from the [code licenses](design-sources.md).

Each coverage row is a technique and resource pair. A proposed link is a starting point, a reviewed link has a scoped rationale, and an unreviewed cell remains open. An `incompatible` link appears separately under `exclusions` with its rationale. Compatibility depends on the assigned role and the evidence. Combining two treatments requires an explicit decision about who controls each part. For a serious reconstruction, 046 can own the room, 041 can supply projected leaders and 050 can lend just the route trace. Exclude cartoon acting. For quantitative work let K32 control scales and values, K30 organize labels and K15 contribute a compact treatment if needed. Omit the reversing loop when a loss must remain visible.

## Direct the film

After voice approval the orchestrator gets `scene.plan`. Read the full film, research, rights and takes. Listen to the actual words. Decide shot boundaries, what is known, what must remain uncertain and why a particular treatment serves the scene. Review full candidate guides for difficult decisions. Keep the production's 24 fps timing, narration, mix and delivery constraints when adapting upstream examples.

Write `identity.json`. A global revision or change to the principles or permissions affects every owner. For a scoped correction, keep that revision and update the named token or individual asset revision. Approving an asset requires viewing it and checking its provenance.

```json
{
  "revision": "visual-1",
  "principles": "Keep east on the right. Mark the verified stop in amber and label it.",
  "permissions": "Local fictional fixture only. No external assets or publication.",
  "tokens": {"stop": "#F5AE42"},
  "assets": {
    "room": {
      "file": "set.json", "revision": "layout-2", "approved": true,
      "source": "Test floor survey", "license": "Local fixture"
    }
  }
}
```

Write `techniques.json` as an ordered array covering the target duration. The following row illustrates the first two seconds of a longer film. Times are absolute seconds. Start and end round separately to 24 fps. End frames are exclusive. One shot may cross narration sections. Identify an intersecting section and supply explicit cue actions. All intersecting narration follows the owner.

```json
{
  "id": "V01", "revision": "blocking-1", "section": "S01", "start": 0, "end": 2,
  "technique": "D01", "mode": "3d", "renderers": ["custom", "cinema"],
  "question": "Which gate is on the route?",
  "why": "Show the crate approaching the opening before the log identifies it.",
  "evidence": "Synthetic transfer log, row one. The room is illustrative.",
  "disclosure": "FICTIONAL RECONSTRUCTION",
  "entry": "Crate west of the wall", "exit": "Crate beside the jamb",
  "movement": "Follow the crate toward gate seven.",
  "transition": "cut", "cues": [{"at": 1.2, "action": "Reveal the gate number"}],
  "constraints": "Preserve the opening dimensions and route orientation.",
  "acceptance": "The jamb never hides the crate during the last hold.",
  "tokens": ["stop"], "assets": ["room"], "needs": [],
  "guides": {
    "046": {"scope": "primary", "controls": "World and overhead alignment",
            "exclude": "Demo clock and score", "why": "The return must use the same geometry."},
    "041": {"scope": "method", "controls": "Projected gate label",
            "exclude": "Geography and color scheme", "why": "The label must track the hinge."}
  }
}
```

Use mode `2d`, `3d`, `mixed`, `footage` or `still`. Use native engines only with a 2D or 3D implementation. Give 3D scenes a visible disclosure. Inter-clip transitions currently support hard cuts. Build a dissolve, wipe or change of medium inside an authored clip. Set `needs` to scene IDs only when their accepted takes must be available first. A neighbor's boundary description travels without creating a dependency cycle. Use `assets` for approved references and `tokens` for shared values. Use an empty map for no guides. Select guide scopes from `primary`, `supporting`, `method`, `conditional`, `project` and `delivery`. Optional `music` and `sfx` notes go to their directors.

A nonnegative `voice_offset` on one row per section delays the section's take. For original speech supply `speech` items with project-relative `file`, `source`, absolute `start` and `end`, source `offset` and `trim_db` within ±3. Reserve a pause or explicitly describe an intentional overlap in `overlap_reason`. Listen for intelligibility. The mixer checks actual samples before direction can pass. Keep a section's `pause_reason` for long intentional holds.

Run `python -m studio check "$P" --through techniques`. The orchestrator records `heard`, `playback_method` and `selection`. Completing the task validates the direction and locks references in `visual-lock.json`. The lock records inputs. Visual inspection follows rendering.

## Build and inspect a take

Dispatch only ready `ID.scene` tasks. Read the original guides listed in the job and the relevant references inside their pinned trees. Check neighboring states and any accepted prerequisite clips. Use the task folder as a private workspace. Preserve source code, renderer versions, dependencies, asset rights and random seeds. Keep the shot deterministic under direct frame seeking. Never fabricate evidence. See [artwork](pyramid.md) for optional registered image parts.

Set `P` to the project and `TASK` to the current queue hash. If the brief conflicts with the evidence or a shared decision, run `python -m studio clarify "$P" "$TASK" "specific conflict and decision needed"`. This reopens direction. The orchestrator must answer each question in `resolutions` and update the plan as needed. Only the requesting scene receives its answer. Follow the new assignment from `next`.

Choose a permitted path.

- **Cinema** uses `python -m studio render "$P" V01 --proof` and then the same command without `--proof`. See [Cinema](cinema.md).
- **Standard** uses `python -m studio.motion2d "$P" V01` or `npm run render:3d -- "$P" V01`. See [motion](motion.md). Native take registration checks the renderer's own receipt. The entry is `shots/ID.scene.json` for 3D or `shots/ID.motion.json` for 2D.
- **Custom** allows the owner to write and run scene code within project permissions. Render a square-pixel 1920×1080, 24 fps `scene.mp4` inside the current task folder. Pass the source entry, reproduction command and each additional file with `--input`. The command is recorded as text. Declare the lockfile, models, charts, fonts and imported modules. The studio cannot infer undeclared dependencies.
- **Source** takes the project-relative path of an approved asset. Use `still` for a clean hold. For footage, `--offset` is the trim in seconds. Framing is preserved with padding. The voice stem carries original speech only when explicitly declared.

```sh
python -m studio take "$P" "$TASK" --renderer cinema --entry shots/V01.scene.json \
  --command "python -m studio render $P V01"
```

The command returns `take`, `clip`, `review` and `proof_frames`. It decodes the video, fingerprints the pixels, muxes the actual narration excerpt, and saves ordered PNGs beside `review.mp4` under the task's `takes/<fingerprint>/`. Inspect at full size. Reopen the originals and compare each intended contribution with the actual result. Watch the entire synchronized review movie at normal speed. Inspect cue transitions, difficult frames and the muted result where relevant. Keep incomplete inspection pending.

In the current `answer.json` return the exact take and clip, entry and exit observations, source and license, playback method, watched, heard and synchronized fields, plus `read` and `applied` for each original. In `observations` include each required local frame, for example `{"frame": 24, "observation": "The leading wheel clears the jamb."}`. Choose `ready` or `revise`. For revision supply the observed defect, `fix` and `retest`. Resubmit through the new owner task. Repackaging rejected pixels cannot clear the correction. The coordinator never supplies these decisions.

## Inspect the edit and return changes

Once all owners are ready the orchestrator runs `python -m studio picture "$P"` on the picture task. The studio builds `shots.json` from the accepted clips, conforms in timeline order and binds the narrated picture to its exact media. In `picture.review`, watch the whole sequence with sound and record timecoded observations for every scene, the neighboring cuts and recurring elements. Target `ID.scene` on the affected item for a local repair or `scene.plan` for shared direction. An updated take requires a new assembly, sound passes and [master reviews](review.md). For master returns, use `python -m studio return-task "$P" V01.scene REQUEST_ID`.

## Reopen an older film

Keep a copy of the original project and its matching checkout, including any uncommitted sources. Work on a separate copy. Use `enable` once for projects missing `workflow/brief.json`. Existing reviewed research, script and voice receipts can be reused when still current. In the new direction assignment translate the old treatment and asset records into the explicit fields above. Keep the source footage and old renders for comparison. Historical component forms and old approvals remain records. They cannot authorize new scene work. Preserve old production caches and the checkout that created them for exact reproduction after a pin update.
