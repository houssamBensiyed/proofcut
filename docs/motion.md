# Making the visual sequence

Run `python -m studio clearance "$P"` before production. Use the [independently approved plan](direction.md), [visual guide](visuals.md), timed narration and research. Finish the motion and footage before music selection. Use the approved project directory for `P` and the assigned shot for `ID`. Setup and plan checks generate no pictures.

## Cinema shots

Use the [cinema renderer](cinema.md) for custom graphic layers, procedural materials, rigid moving assemblies and editorial titles. Its shot recipe and lens and light formats are documented there. Use the standard formats below for GLB and legacy shots. Coordinate one renderer across the shot. Analytic geometry and procedural textures are appropriate for measured diagrams and illustrations of mechanisms. Preserve registered artwork and original evidence.

## Who owns each file

| Owner | Inputs | Files in the production |
| --- | --- | --- |
| style_2d | Audience, period, evidence, technique plan | `style.json`, `style-notes.md` |
| frame_2d | Style and the specific shot purpose | `shots/ID.frame.json` and assigned artwork jobs in any mode |
| motion_2d | Approved layout and registered layers | `shots/ID.motion.json`, rendered clip and `shots/ID.render.json` |
| motion_3d | Reconstruction brief and set dimensions | `shots/ID.scene.json`, optional GLB, registered textures, integrated render and shot record |
| lighting_3d | Blocked geometry, scale and reveal | `shots/ID.lights.json` |
| camera_3d | Timed blocking, viewing direction and focus target | `shots/ID.camera.json` |
| cinematography_reviewer | Encoded master, adjacent cuts and intended reveal | The current review's `cinematography.json` |

Astra defines [visual_parts](pyramid.md) with a method for each component. The assigned worker executes the sealed prompt or source instructions. Keep all animation and typography editable. Use image generation or reference edits for illustrative subjects and props. Preserve real 3D geometry for spatial reconstructions.

## Prepare moving parts

In `techniques.json` give each object in `visual_parts` an ID, method, subject and purpose. For generated artwork include the directed prompt and canvas size. Add `parts` only when components move independently. Each part needs an `id`, an edit `instruction` and a `pivot`.

Generate and inspect the complete object first. For each part, edit that same reference. Keep the part at its original coordinates on a transparent full-size canvas. Preserve the surfaces revealed by the movement.

The required pivot is a pair of fractions of the original canvas measured from its top left. Adjust it to the actual hinge. One pivot applies to each layer. Order layers from back to front in the frame file. Check the closed reconstruction against the original. Look for missing surfaces, seams, edge halos and changes of scale. Test the fully opened position too. A generated edit can shift a piece even when the dimensions match. Request a corrected edit if it drifts.

### Use the GPT Image tool in Codex

```sh
python -m studio artwork "$P" --shot "$ID"
python -m studio artwork "$P" --shot "$ID" --import-png KEY FILE.png --model MODEL
```

The first command writes the pending jobs to `out/ID.art-requests.json` locally. Use the supplied prompt, requested canvas and method. For every edit pass the listed reference PNG to GPT Image. Import each output with its current key and actual model name. The master unlocks the part jobs. Request a directed edit for any further pixel changes.

### Optional API route

```sh
python -m studio artwork "$P" --shot "$ID" --generate
```

With authorized API access and `OPENAI_API_KEY`, this processes only missing jobs with `gpt-image-1.5` by default. It supports initial generation, direct edits of an existing PNG, edits of split parts and review corrections. Use 1024 × 1024, 1536 × 1024 or 1024 × 1536 for API edit references. Other PNG sizes can use the import route with matching output dimensions and at least 512 pixels on each side. Check the actual registration visually.

The project keeps the original, layer files and provenance under `art/`. Changing the parent bytes invalidates its parts. The local `out/ID.layers.json` lists bindings when ready. A split master is reference-only. Animate its registered parts. Each output stays inside the production.

## 2D design, composition and motion

**Style.** The style specialist implements Astra's specified fonts and checks contrast and readability for TV. Set palette names, sizes and weights once. Document grid, safe areas, source labels and timing in the style notes. Define the palette in `colors` and give each role under `type` a licensed `font` path, `size` in pixels and `color`.

**Composition.** The Astra planner specifies how the viewer discovers the detail. Terra implements that layout. Position each registered part with the same canvas origin and width. Coordinates are 1920 × 1080 pixels. Use one approved role per text layer. A directed `plate` can replace the flat background. Use the exact registered path for an image model background. If the source aspect ratio differs, Astra specifies a 16∶9 `plate_crop` as `[left, top, right, bottom]` in source pixels. Request clarification for a missing crop. In `shots/ID.frame.json` specify a `background` and ordered `layers`. Give each layer an `id` and `xy`. Use `art` and `width` for registered parts, or `type` and `text` for typography.

**Animation.** Astra chooses frame times from the spoken cue and the technique. In `shots/ID.motion.json` key each moving layer by ID under `tracks`. Start at `frame` zero. Use a separate 3D shot when a part swings toward the camera.

Run `python -m studio.motion2d "$P" "$ID"` after completing the artwork. The renderer interpolates translation in pixels, rotation in degrees about the layer pivot, scale and opacity. Unspecified values on each key reset to defaults. The last key holds. Check the moving shot at full speed, then inspect individual frames with the caption area visible. The [map utility](visuals.md) also supports progressive routes on an authored plate.

Both native paths write `shots/ID.render.json` with the input signature and movie digest. Keep the clip at offset zero. A map needs a full 16∶9 plate of at least 1920 × 1080. A registered plate stays fixed. Only a separate approved cutout can travel along the route. When `next` reopens a render after an input change, rerun the renderer and submit the new assignment for independent playback review.

For measured horizontal marks and separators use a layer with `"rule": [width, height]`, `"color": "accent"` and an `xy` origin. The optional `wipe` track value reveals a fraction from the left, 0 to 1, without scaling the layer. The compositor checks transformed type against TV-safe bounds before encoding. Store the licensed fonts referenced in `style.json` under the production’s `sources/` directory and recheck the fit.

## Three.js production

Install the locked dependencies using `npm ci`. Use the assigned shot’s `.scene.json`, `.lights.json` and `.camera.json` files under `shots/`.

1. **Stage the scene.** Follow the [spatial skill](../.agents/skills/documentary-three/SKILL.md). For complex sets the scene artist uses a self-contained local GLB with named meshes, animation clips, physical scale in metres and no embedded cameras or lights. The scene file points to the GLB with `file`, lists active clip names under `clips` and maps mesh names to artwork layers in `textures`. Each textured mesh needs a single material and matching UVs. Use genuine 3D geometry, joints and occlusion. Set a visible reconstruction label in the technique plan.

   For an original measured set use `materials` and ordered `objects` instead of `file`. A material has a six-digit hex color and optional roughness and metalness from 0 to 1. Give every object a unique name, shape, position and optional rotation in radians. Use a named group as a pivot and declare it before its children. A box has width, height and depth in metres with optional bevel radius. A cylinder has top radius, height and bottom radius. Set the material on each mesh. Per-object `keys` start on frame zero. Each specifies a local `offset` and `turn` relative to the original pose, defaulting to zero. The final pose holds. A `linear` start key gives constant speed. Use GLB for skinned characters or detailed models.

2. **Light the set.** Give the lighting specialist the world coordinates, set dimensions and blocking. Choose hemisphere, directional, spot or point lights, positions, colors, intensity and exposure. Set targets on directional and spot lights. Use shadows where they clarify contact. Check changing silhouettes, dark detail and glare over the full camera path.
3. **Move the camera.** Start on frame zero. Set world-space `position`, `look` and vertical `fov` in degrees on every key. `focus` is a distance in metres and defaults to the distance to the look target. The BokehPass `aperture` and `maxblur` parameters control simulated blur. Keep the focus on the evidence, avoid excessive blur and inspect foreground edges. Smooth interpolation settles at each key. Set `linear` on a starting key for a constant-speed segment.
4. **Integrate.** Check both specialists' files against the set. Set `CHROMIUM_PATH` to the local Chromium executable when it is outside the system path. Use only trusted production files. The renderer loads the set or requested GLB, local modules and selected textures, advances the scene at 24 fps and pipes frames into FFmpeg.

```sh
npm run render:3d -- "$P" "$ID" --check
npm run render:3d -- "$P" "$ID" --proof
npm run render:3d -- "$P" "$ID"
```

The dry check validates the solid set or GLB reference, camera track and lighting without loading external assets. After clearance, `--proof` captures the opening, each camera key, spoken cues and their preceding frames, and the last hold under `out/proofs/ID/`. Inspect those before encoding. Full rendering requires Chromium with WebGL2, FFmpeg, any referenced GLB and current texture layers. The renderer records the inputs and clip digest in `shots/ID.render.json` and reuses a matching clip. Use the emitted clip path with offset zero. Picture assembly rejects a stale 3D render. Keep the receipt with the editable files. Both motion branches deliver silent `shots/ID.mp4` clips and their source records to the finishing editor. Keep all assets project-local.

## Review the result

Watch camera moves at normal speed and inspect individual frames at the closest approach, fastest motion and focus transitions. The [final review protocol](review.md) assigns distinct tasks for lighting and camera on every 3D shot. A light leak goes to lighting_3d. A late focus pull goes to camera_3d. The scene artist rerenders, then the editor rebuilds the picture and downstream sound passes. The independent reviewer verifies the correction in the new encoded master.
