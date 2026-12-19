# Scene direction and independent review

The script determines what to communicate. The director chooses how to show it. An independent reviewer can return any scene to the director before the visual team starts work.

Before submitting any new production for review, run `python -m studio dependencies PROJECT` and have Astra complete the generated implementation forms. See [the workflow](workflow.md) for branch options, required fields and revision handling.

## Check the edit before full production

Follow the [sequence checks](sequence.md). Confirm synchronized review capability before paid calls. For documentaries of at least two minutes, require source-backed visual leads, check the full timeline with `python -m studio coverage PROJECT` before dependency work, and screen the queued narrated pilot before releasing later scenes. Use `next PROJECT --compact` to keep large job lists on disk. Use `python -m studio delivery PROJECT` after verification. If it fails, report the block. Do not supply a custom render as a completed movie.

## Read the complete pyramid

Run `python -m studio pyramid` or read [the master catalog](../studio/pyramid.json). It preserves all 12 categories, 63 groups and 276 technique entries from the Documentary Production Techniques Pyramid. Both the director and reviewer use the same catalog. These questions guide the choice in each category.

| Code | Category | Question for the current line |
| --- | --- | --- |
| 01 | Visual Assets | What can a real source show? What would need to be illustrated? |
| 02 | Cinematography | Where should the viewer look, and when should focus or viewpoint change? |
| 03 | Visual Animation | Which change of state or spatial relationship needs movement? |
| 04 | Motion Graphics | Would a measured comparison, route, timeline or diagram explain the claim? |
| 05 | Evidence Presentation | Which original passage or comparison lets the viewer check the claim? |
| 06 | Documentary Scenes | Does the beat need a place, person, object, interview, investigation or concept? |
| 07 | Storytelling and Narrative | Which question, discovery or resolution moves the story forward? |
| 08 | Typography and Text | Which words or figures must stay readable across the room? |
| 09 | Editing and Composition | What should the viewer see together or in sequence? |
| 10 | Transitions | How does the viewer follow a change of time, location or medium? |
| 11 | Visual Styling | Which treatment distinguishes archive, illustration and interpretation? |
| 12 | Audio and Sound Design | How should the sound support the voice, action and emotion? |

Consider the full range for each beat. Record only relevant choices. A single purposeful shot can be enough. Techniques can have more than one function. For example, `Match cut` belongs to both 09 and 10, `Morphing` to 03 and 10, and `Quotation reveals` to 05 and 08. The catalog preserves the original wording, including `Visual metaphors` in 06 and `Visual metaphor` in 07. If two uses help, record each with its own reason.

## Choose the medium before the effect

Use [documentary-motion](../.agents/skills/documentary-motion/SKILL.md) and [documentary-three](../.agents/skills/documentary-three/SKILL.md) for the relevant branches. The reviewer should independently describe what the words establish before judging the proposed treatment.

| Viewer question | First candidate | Reason to change it |
| --- | --- | --- |
| What does the original record show? | Evidence with an exact passage, source and highlight | Use two aligned views if the viewer must compare records |
| What actually happened on camera? | Verified footage at the correct place and time | Where footage is missing, label any illustrative reconstruction and preserve uncertainty |
| Which route, number or relationship changed? | A 2D route, timeline, comparison or diagram with a stable reference | Use 3D if height, sightline or contact determines the answer |
| How could an obstacle, distance or spatial mechanism explain this? | Three.js geometry with a motivated change of viewpoint | Choose a flat diagram if the same fact reads faster there. Never invent unsupported detail |

Name the simplest useful alternative. Test both against evidence, what changes at the spoken phrase, reading time, continuity and the cost of inventing detail. A transition, styling, editing operation, sound or narrative device may support a visual primary. It cannot substitute for one. Use a different visual treatment for the alternative.

## Direct a scene

The coordinator supplies `scene_director` with `research.md`, `film.json` and the actual section takes. The director owns `techniques.json`.

1. Listen to the section in sequence. Write what changes in the viewer's knowledge and feeling. Separate fact, inference and uncertainty.
2. Find the categories that serve that change. Compare individual techniques and consider a plausible alternative. Choose the simplest combination that makes the point clear.
3. Describe what appears on screen, what changes when a phrase is spoken and what remains still long enough to read. Keep neighboring geography, time, scale, viewpoint and evidence consistent.
4. Test the cut. Would the same picture work just as well over unrelated narration? If so, find a more specific action or source. Avoid decorating every sentence or repeating interchangeable footage.

Use a consecutive array of scenes spanning the film. Split at narration section boundaries. Keep an ID stable across revisions whenever possible.

| Field | What to record |
| --- | --- |
| `id`, `section`, `start`, `end` | Unique scene ID, narration section ID and absolute film seconds. Start is inclusive and end is exclusive. |
| `narrative`, `information`, `emotion` | The role of the beat, what the viewer learns and the intended feeling. |
| `mode` | Production assignment. Use `2d`, `3d`, `footage` or `evidence`. |
| `technique`, `why`, `movement` | Primary catalog technique from the choices, why the composition fits and the timed action or deliberate hold. |
| `visual_parts` | In reviewed projects give every component a [production method](pyramid.md) with rationale. Specify exact edit references and preservation constraints when an existing image needs to change. |
| `source_plan`, `disclosure` | Source or research locator, provenance and limits. Specify visible disclosure for reconstruction, AI media and any potentially misleading illustration. |
| `incoming`, `outgoing` | Opening state, connection to adjoining shots and the last readable state. |
| `choices` | One or more applications. Supply a visual treatment even when narrative and sound choices matter. |
| `alternative` | A different `technique`, its `category` and a `why` explaining the tradeoff. The category can be the same. |
| `acceptance` | Describe a specific visible test including the cue frame and final hold. This follows the assignment into independent review. |
| `spatial` | Required only for mode `3d`. Supply the six fields below. |
| `responses` | On a return, map each full correction ID to the change made. |

A 3D selection and `mode: 3d` must agree. Choose at least one of `01 / 3D reconstructions`, `03 / 3D reconstruction`, `03 / 3D animation` or `04 / 3D object showcases`. A low-poly styling choice alone does not request a 3D build. Give each `spatial` field a distinct instruction.

- `depth_reason` identifies the sightline, contact, distance or change of scale that justifies the cost.
- `geometry` establishes metres, axes, anchor coordinates and measured versus illustrative dimensions.
- `materials` specifies finish, wear, contrast and where the viewer should look.
- `blocking` places the pieces in order and assigns action frames and contact points.
- `lighting` specifies sources, direction, fill, shadow and exposure intent.
- `camera` gives opening and closing vantage, lens, occlusion, focus target and hold.

Each item in `choices` names the two-digit `category` and exact `technique`. Quote the narration verbatim in `cue` and set `at` to the absolute time of that phrase inside the scene. Describe the visible action in `how` and explain what the viewer learns in `why`.

Category 12 and audio-driven transitions describe intent. The music specialist still watches the finished narrated picture before selecting tracks. The SFX specialist watches the scored cut before choosing effects. Follow the [screening order](sound.md).

## Submit and return decisions

After take approval the queue assigns `scene.plan` to the Astra director. The director completes the generated plans and records `selection`, `heard` and `playback_method` in the task answer. The coordinator uses `complete` with that task hash before requesting independent review. The first command checks names, fields, time bounds and quoted phrases. It cannot judge whether a visual is meaningful or a word lands at the proposed time.

Set `SLUG` to the production folder name.

```sh
P="projects/${SLUG:?Set SLUG to the project folder name}"
python -m studio check "$P" --through techniques
python -m studio scene-review "$P"
```

Give a separate `scene_director_reviewer` the printed `direction/<version>/` folder, full pyramid, research and takes. The folder contains the submitted `plan.json` and a pending `review.json`. The reviewer edits only that form. In a queued production fill `agent` using the [dispatch record](specialists.md#record-the-dispatch), listen to each reference take, then report `heard` and `playback_method`. Keep the review pending if playback is unavailable. Repeating the command on the same submission resumes it. Keep previous folders for the production record.

First derive what the words establish and what remains uncertain. Then assess the proposal. Write a decision for every scene. Leave unavailable checks `pending`. Use `approve` only when all four checks pass and any previous defects have been retested.

| Review field | Required observation |
| --- | --- |
| `fit` | Connect this spoken claim to the proposed picture. Name any mismatch or missing information. |
| `selection` | Assess each chosen technique, cue, time, compatibility, TV readability and the alternative. |
| `integrity` | Check sources, labels and uncertainty. Look for changes in place, date, person, scale or cause. |
| `continuity` | Check both sides of the cut, repetition, premature answers and the intended sound. |

Use `revise` for an identifiable defect. Specify a problem in `fit`, a concrete replacement in `fix` and an observable acceptance test in `retest`. A valid technique can still tell the wrong story.

The reviewer returns scene IDs, times and findings to the coordinator. The coordinator processes the decisions, including returns, with the seal command.

```sh
python -m studio seal "$P" techniques
python -m studio status "$P"
```

- **Returned** — The seal fails. Send the timecoded `corrections.csv` to the original director. Each row identifies the worker, scene, section, defect, fix and acceptance test. Keep the original decision intact. Changing the verdict on the same rejected plan cannot clear it.
- **Pending** — The seal fails. Give the reviewer the missing materials or checks. Complete the current form. Never fill it in for the reviewer.
- **Revised** — The director changes the treatment and records the correction under `responses` using the exact request ID from the CSV. Complete the new `scene.plan` task and submit again with `scene-review`. The reviewer checks every scene on the new version and records findings under each generated `rechecks` key. Return continuing defects again. Keep prior responses and verify earlier fixes throughout the correction rounds.
- **Approved** — When every scene passes, the seal succeeds. Run `python -m studio clearance "$P"` before assigning [visual production](motion.md).

Changes to the submitted script, takes, research file, catalog or scene plan require a new review. An edited review invalidates a prior seal. The studio checks version and role records. The coordinator is responsible for assigning a genuinely independent reviewer and providing playback. The [final-film reviews](review.md) still check the actual encoded result.

## Leave space before narration

Astra can set `voice_offset` in seconds on the first scene of a spoken section. For example, a value of `2.15` leaves room for an opening sound before the take starts. The entire take must fit within the section. The mixer, short auditions and draft captions use the same delay. Align final captions against the recording. Omitting the field starts the take at the section boundary.
