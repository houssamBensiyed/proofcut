# Choose techniques and artwork

Use [the three-level index](technique-coverage.md) and [selective lookup](astra.md#look-up-a-guide). An assignment may include any justified combination of guides. Do not load whole technique rows or treat co-listing as permission to mix styles.

## Choose a method for each part

When using the registered artwork pipeline, declare `visual_parts` on the scene. Give each item a stable `id`, `subject`, `purpose`, `kind`, `method` and `why`. The Astra scene owner implements the components in the assigned scene. The orchestrator revises shared decisions when necessary.

| Kind | Method | Direction |
| --- | --- | --- |
| subject, prop, illustration, texture, background | reuse | Use an unchanged registered `art/KEY.png` with its matching receipt. |
| Same illustrated kinds | edit | Supply the existing project-relative PNG in `reference`, the localized change in `prompt`, and the invariants in `preserve`. Use this for continuity, corrections, isolation, cleanup and alternate states. |
| Same illustrated kinds | generate | Write an exact prompt for a missing original asset. Specify framing, viewpoint, period, materials, scale, palette, negative space and exclusions. |
| footage, record, audio | source | Give the exact original and extraction instructions in `implementation`. Keep documentary evidence authentic. |
| text, data, layout, geometry | native | Give exact typesetting, coordinates, measured marks, 3D meshes and rig instructions in `implementation`. Keep factual labels editable. |


Use `canvas` of `cutout` or `plate` for image work. For moving pieces specify `parts` with an instruction and normalized pivot for each part. See [moving parts](motion.md#prepare-moving-parts). Use the current `out/ID.layers.json` bindings. For custom code declare each rendered layer as a take input.

## Repair artwork

Retain the defective image and record what failed. For a registered edit name the exact reference, prompt and details to preserve. Request new direction for changed shared references or permissions. Render again and inspect placement, movement and edge quality in the actual scene.
