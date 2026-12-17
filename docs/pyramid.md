# From a spoken cue to a reviewed scene

Astra 6.3 designs the shot and its individual parts. Terra runs the queue and executes the approved instructions. A fresh Astra context watches the result, identifies any defects and gives exact repair instructions. Apply the [queue protocol](workflow.md) throughout.

## Choose the technique and inspect its tree

```sh
python -m studio pyramid --choice 06 "Witness interviews"
python -m studio pyramid --mode 2d --choice 04 "Route animation"
python -m studio pyramid --mode 3d --choice 01 "3D reconstructions" --choice 02 "Rack focus"
```

The [twelve recipe files](../studio/recipes) cover the 276 category and technique pairs. Each recipe names its own dependencies, ordered actions, playback question and repair guidance. For example, a route needs dated borders, verified waypoints, gaps and reveal frames. A witness interview needs the recording, speaker context and an intact answer. Repeated uses of one technique in a shot share the branch and retain all cues.

1. Astra chooses the primary treatment, mode, alternatives and timed choices in [techniques.json](direction.md). Use `primary_category` if two selected entries have the same primary name. Specify `visual_parts` for **every** scene. The independent reviewer checks these decisions before any paid artwork call.
2. Run `python -m studio dependencies "$P"`. Fill the returned files under `plans/`. Name real assets, source coordinates, measurements, frames, easing, proof frames and failure tests. For each numbered step say exactly how Terra should implement it. Specify what viewers should be able to see or hear in each check. A change to the selection or recipe gives the shot a fresh plan path.
3. Submit the director’s `scene.plan` task with `complete`. Run scene-review, seal techniques and clearance. Follow `next`. Workers fill each `answer.json` execution entry with its output and location. Reviewers fill `checks` from playback against the matching question and Astra's test. Give a timecoded observation in `items`. A revision goes to one listed target with a precise fix and retest. Missing creative direction goes back to Astra.

## Choose a method for each part

The [implementation planner](specialists.md#deciding-how-to-make-a-component) confirms each assigned method or submits an `art_request` for renewed direction and review. The director inventories each visible subject, prop, background, texture, record, overlay and editable mark. Include `id`, `subject`, `purpose`, `kind`, `method` and `why` in each decision. Use stable, unique IDs. Compare available references before requesting new pixels.

| Kind | Method | Direction |
| --- | --- | --- |
| subject, prop, illustration, texture, background | reuse | Use an unchanged registered `art/KEY.png` with its matching receipt. |
| Same illustrated kinds | edit | Supply the existing project-relative PNG in `reference`, the localized change in `prompt`, and the invariants in `preserve`. Use this for continuity, corrections, isolation, cleanup and alternate states. |
| Same illustrated kinds | generate | Write an exact prompt for a missing original asset. Specify framing, viewpoint, period, materials, scale, palette, negative space and exclusions. |
| footage, record, audio | source | Give the exact original and extraction instructions in `implementation`. Keep documentary evidence authentic. |
| text, data, layout, geometry | native | Give exact typesetting, coordinates, measured marks, 3D meshes and rig instructions in `implementation`. Keep factual labels editable. |

A 2D illustrated subject goes through the image model or reuses registered art. Never approximate it with coded pictograms. Keep a measured 3D subject volumetric. Use directed image edits for its UV artwork or labels, with native geometry, lighting and camera. Use a transparent `cutout` for free-standing subjects or a `plate` for an opaque background. A generation may specify `size` as `1024x1024`, `1536x1024` or `1024x1536`. Edits retain the source dimensions. Preserve authentic records separately and disclose illustrative material.

Here is a partial scene inventory for a return to a previously illustrated bag.

```json
{
  "visual_parts": [
    {
      "id": "bag", "kind": "subject", "method": "edit", "canvas": "cutout",
      "subject": "Tan leather satchel from the first shot",
      "purpose": "Show the instant before the flap opens",
      "why": "The viewer must recognize the same damaged strap",
      "reference": "sources/satchel.png",
      "prompt": "Lift only the brass latch into its unlocked position. Keep a transparent margin.",
      "preserve": "Front view, dimensions, stitching, worn strap, hinge coordinates, light and color."
    },
    {
      "id": "date", "kind": "text", "method": "native",
      "subject": "Verified date", "purpose": "Orient the viewer in time",
      "why": "The date must exactly match the record",
      "implementation": "Set 1947 in the approved label style at [300,220]. Hold frames 36 through 92."
    }
  ]
}
```

For moving pieces, specify `parts` on the master with an instruction and normalized pivot for each part. See [the complete example](motion.md). The master can itself be an edit. Each extraction uses that same master. The worker runs `python -m studio artwork "$P" --shot V02` to list pending instructions, then uses GPT Image and imports the named result, or uses the authorized API path with `--generate`. That flag processes the directed operation, including edits. Reference hashes, prompts and canvas settings determine reuse. Do not edit the output files in place.

Bind the names from `out/V02.layers.json` to the actual frame layers, Three.js texture map or cinema images. For a cinema insert, `art_scene` is the owning shot ID. Use `layer` with the category and technique pair on art belonging to an animated insert. For a static overlay over any mode, put a `placement` object on the part instead. The queue checks the required bindings. Inspect edges, alignment, identity, contact, text integrity and disclosure during playback.

## Repair the actual returned image

When a reviewed result needs a pixel change, Astra targets the shot's `.art` job. Include this information with the timecoded review. A final master review can also supply `image_edit` on the affected visual review item.

```json
{
  "decision": "revise", "target": "V02.art",
  "fix": "Remove the halo on the moving clasp at frame 48.",
  "retest": "Inspect frames 36–60 on dark leather for a clean edge and stable pivot.",
  "image_edit": {
    "id": "bag.clasp",
    "prompt": "Remove the white fringe along the left edge of the isolated brass clasp.",
    "preserve": "The exact canvas, alpha elsewhere, pivot, scale, contour, metal reflections and placement."
  }
}
```

The queue supplies the reviewed PNG and its checksum. A piece repair leaves its siblings cached. A whole-master repair targets `bag` and invalidates its dependent pieces. Send motion, lighting and timing errors to their respective jobs. Rebuild affected outputs and watch them again.

## Combine techniques and screen the result

Follow the [specialist protocol](specialists.md) for each active branch. The primary treatment uses the scene's mode tree. Other independent visual techniques each receive a mode-specific `insert_builds` tree and an `assembly` placement. Camera, grading, type, cut, story and sound instructions stay with the jobs that apply them. An image asset can belong directly to a layer. No separate shot is required for the AI-generated images choice.

```json
{"first_frame":24,"end_frame":96,"box":[1120,160,640,360],"z":1,"opacity":1}
```

Count from frame zero at 24 fps. End is exclusive. Use x, y, width and height on a 1920 × 1080 canvas and a unique positive z order. The compositor preserves aspect ratio. All components require independent proof approval. Check isolated techniques again in the composite. Complex inserts also receive a department screening. Every finished shot gets a full playback review, including a single technique used alone.

- Use the exact insert ID in the job. For an animated insert build the [cinema](cinema.md) files and run `python -m studio render "$P" LAYER_ID`. A spatial insert has its own lens, lighting and focus instructions. Use a standard 3D primary for GLB, mapped textures or a focus pull.
- For an archive or interview insert prepare the exact frame count and source record. Retain original interview audio for listening. Only after the required approvals run `python -m studio assemble "$P" V02`. The queue checks the input files and assembled movie. Use the reviewed paths in the picture job with offset zero.
- Astra plans a pause in narration for recorded speech. Supply a scene `speech` array with entries such as `{"clip":["06","Witness interviews"],"start":28,"end":29,"offset":0.5,"trim_db":0}`. Use absolute film seconds, offset into the prepared clip and trim within ±3 dB. For an external recording replace `clip` with the project-relative `file` and a `source` locator. Give a `source_mute_reason` for an intentionally silent interview. The picture, auditions and both mixes use the approved speech stem.
- Carry music and SFX directions into the respective OpenGameArt screenings. Astra watches and listens to the entire scored movie and then the effects movie. The [sound review loop](workflow.md#music-and-effects) covers replacements and timing changes.

When migrating, move legacy `icons` and `shots/ID.art.json` decisions into the inventory, archive the old sidecars outside `shots/`, regenerate the forms and obtain a fresh review. The text-only harbour example remains a legacy fixture.
