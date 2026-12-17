---
name: documentary-three
description: Plan, stage, light, animate and check original Fern-inspired documentary reconstructions at 24 fps with real Three.js geometry. Use for approved spatial shots, GLB blocking, camera and lighting work, and independent cinematography review.
---

# Reconstruct a point of view

Follow [the technique and image workflow](../../../docs/pyramid.md). Astra makes every design decision described here, including whether to edit a reference, reuse matching artwork or generate a missing subject. Terra implements the sealed prompts, measurements and keyframes. Review the actual moving result and direct any image repair to the master or named piece with exact preservation instructions.

**Director.** State the question a viewer can answer only after seeing depth or a change of viewpoint. Mark the line and frame when the answer becomes visible. If the archive already proves it, use the original. For dates, abstract comparisons and routes on a map, consider [documentary-motion](../documentary-motion/SKILL.md). A request for a cinematic look alone does not justify reconstructing an event.

Start with the last informative frame. Work backwards to the vantage point that conceals the relationship. Plan a foreground edge, subject, and distant landmark with different parallax. Set a clear visual axis. Give the artist the evidence locator, known dimensions, approximations, scale anchors, silhouette and material cues. Give the lens and light specialists positions relative to those anchors. Put these instructions in `spatial` and an observable test in `acceptance` using [the plan format](../../../docs/direction.md). State what must stay unknown. Keep illustrative reconstruction visible throughout.

For new rigid, technical or macro shots prefer [cinema](../../../docs/cinema.md). Mark renderer cinema on the approved row. Specify dimensions, local joints, angle at each cue, direction of the key, falloff of the fill, contact shadow bounds, lens, roll, and the closest proof frame. Read the vinyl and Cassini assemblies for construction techniques. Author geometry for the actual subject. For the cinema path use its light and camera formats and run python -m studio render PROJECT ID --proof before encoding. For skinned GLB animation, mapped textures, focus pulls and complex lights, use the standard path below.

## Check the chosen design before rendering

Astra owns each [render specification](../../../docs/specialists.md#lock-render-settings). Set the exact mesh or model, materials, camera and light rig. Name the closest visible surface, specify how it should respond to the key light, and identify the near and far landmarks that should separate during the move. Give each preliminary proof its own explicit viewing angle and lighting. Terra applies the issued settings without adjusting the look.

Inspect the hardest frame as well as the moving shot. At the closest approach check edges, joins, material response and silhouettes against the source. At the reveal check whether the viewer can read the intended relationship without relying on a caption. If a technically correct render still looks like a blockout, return the responsible design decision to Astra with the time, visible defect, precise change and retest.

## Production passes after clearance

Use only assigned [dispatch briefs](../../../docs/production.md) and [the shot contracts](../../../docs/motion.md). Reuse the same named set, props, roughness values, wardrobe and world axes across angles. Fix continuity in one place. Keep the camera on the established side unless the move visibly crosses the axis.

1. **motion_3d** builds the set in metres, +Y up. In `shots/ID.scene.json` use a self-contained GLB for articulated subjects or detailed architecture. For measured interiors, use editable named solid geometry as in [the harbour set](../../../examples/harbour/shots/V01.scene.json). Split moving parts around real local pivots. Anchor the hinge before the door. Give every touch a frame and a contact plane. For human movement use a rig with believable proportions, planted feet, weight transfer and an unidentifiable face where identity is unknown. Keep undocumented actors out. No flat cutout people, sliding mannequins or speculative likenesses.
2. **Block** the physical event before adding detail. Hand a short table of world points, action frames, projected direction, near obstruction and final silhouette to camera and lighting. Use the same coordinates for any later plan view. Align a step, shadow and mark to the same landing. Never imply measured precision in a hypothetical layout.
3. **lighting_3d** places a motivated key from a real opening or fixture. Use cool diffuse fill to separate the far wall and warm grazing light to pick out the clue when warranted. Preserve dark-side detail. Put shadow resolution on the contact, check scale and bias before adding fill. Use matte surfaces, fine bevels and roughness changes where fingers touch. Keep the brightest edge on the point of interest. A red accent needs a stable meaning in the film. Avoid glossy grey plastic, pervasive bloom and arbitrary neon.
4. **camera_3d** implements Astra’s choice of a human vantage, one motivated move and a quiet end pose. Start with a 32–45° vertical field of view for an interior, then adjust for the actual sensor framing. A dolly changes parallax. A zoom alone cannot discover a hidden object. Aim at world coordinates. Use distance to the subject for focus. Check occlusion through the entire move. Keep the viewer oriented with a fixed landmark. End focus travel by the spoken reveal, then hold long enough to inspect. Use a wider plan view only if it answers the next question.
5. **motion_3d** integrates lighting and lens files. Time animation from local frame / 24. Use the renderer’s existing color conversion once. Keep the fine texture on the moving subject stable. Do a dry check, then render representative frames before committing to the full encode.

```sh
npm run render:3d -- "$P" "$ID" --check
npm run render:3d -- "$P" "$ID" --proof
npm run render:3d -- "$P" "$ID"
```

## Review a reveal

Compare the opening, frames just before and at the cue, closest approach and last hold. In the harbour study the rim hides the ticket at 0, a small movement ends at 78 and the ink remains anonymous through 239. If the ticket is visible on entry, adjust the line of sight. If it disappears in shadow, adjust the source angle. If it swims, check contact, focus and sampling. Do not hide these problems with grain or motion blur.

Watch the rendered move in sequence with adjacent cuts, speech, subtitles and disclosure. Compare against the measured layout. Inspect shadow crawl, texture shimmer, pops, implausible acceleration and depth blur leaking over edges. On the encoded master, independent reviewers record the failing object, time, frame, exact change and retest under [review](../../../docs/review.md). Return geometry to motion_3d, occlusion or lens errors to camera_3d and visibility or contact-light issues to lighting_3d. A proof sheet cannot establish playback.

[Design sources and adaptations](../../../docs/design-sources.md)
