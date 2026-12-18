# Visual technique and motion direction

The orchestrator works from narration and evidence. See [Astra direction](astra.md). These examples are prompts for judgment.

## Choose a treatment for the question

| Viewer needs to understand | Primary mode | Shot idea |
| --- | --- | --- |
| Where did something go? | `2d` | Start wide on a dated map, reveal the route on a verb, label the destination and pause |
| How far apart were two events? | `2d` | Establish a shared time axis and bring in the second event on the comparison |
| Why did a number matter? | `2d` | Compare two bars from a common baseline with units and the period visible |
| What exactly does a record establish? | `still` | Show the page and provenance first. Move in to reveal one legible line, then hold |
| What was visible from that position? | `3d` | Reconstruct the documented geometry. Move the camera until the obstruction becomes clear |
| How did people experience the situation? | `footage` | Use a verified place, date and action with a clear link to the narration |
| What remains uncertain? | `still` or `2d` | Put competing accounts on a shared axis and explicitly mark the missing evidence |

Use real footage when its contents add evidence or context. When the voice describes a relationship the camera cannot show, assign an explanation. Inspect the timeline for long runs of interchangeable archive, repeating pans, rapid labels or the same animation in different colors. Replace them where a more precise technique can carry the claim.

## Apply the documentary techniques pyramid

Use the [three-level pyramid](technique-coverage.md). These are editorial questions to consider across techniques.

| Decision | What to decide |
| --- | --- |
| Visual assets | Match the claim to an original record, licensed footage, map, illustration or reconstruction |
| Cinematography | Choose a wide view for orientation, a close view for evidence or a point of view to establish a limitation |
| Visual animation | Decide which physical movement or change of state the viewer needs to see |
| Motion graphics | Bind position, distance, duration and quantity to actual data. Introduce labels progressively |
| Evidence presentation | Keep the archive reference, quotation boundaries, relevant line and uncertainty legible |
| Documentary scene | Establish the setting, reveal one action, then show its consequence |
| Storytelling and narrative | Mark the question, change in knowledge and payoff for every sequence |
| Typography and text | Limit the viewer to one main line of reading at a time. Keep units beside values |
| Editing and composition | Preserve screen direction, visual hierarchy and the next point of attention |
| Transitions | Cut on meaning or an action. Use a shared shape, location or sound to bridge changes |
| Visual styling | Establish a repeatable palette, scale, paper texture, contrast and lighting for the film |
| Audio and sound design | Time visual emphasis to the spoken words. Leave the choice of music and sound to the later screenings |

## Define the shot plan

Use the [scene contract](astra.md). Connect each visual change to the audience question, evidence and cue.

## 2D editorial animation

Use the [layered motion workflow](motion.md) for typography, static composition, artwork and animation. The map utility below is a specialized option for geographic routes.

Use the clarity of a Vox-style explanation. Establish a visual reference, introduce one change and show its meaning. Build separate layers for real sources, route geometry, labels, data and optional illustrations. Preserve the viewer's bearings while introducing detail. Animate the information itself.

The included map helper animates a path at a distance-based speed with eased starts and stops. It moves a requested transparent icon along the route when one exists. It also reveals individual labels. Supply a licensed 16:9 plate, licensed local TrueType font and verified pixel coordinates at 1920 × 1080. In `shots/ID.motion.json` set `plate`, `font`, route `points`, the `reveal` time interval, `accent` color and `labels`. Each label needs `text`, `xy` and an `at` time in seconds.

Run `python -m studio.motion2d "$P" "$ID"` after preparing any route symbol in the assigned scene. The output is `shots/ID.mp4`. Use a custom composition for multiple symbols, comparisons or complex source reveals. Review the movement frame by frame for clipping, overlapping labels and false geography.

## 3D spatial reconstruction

The scene owner implements and inspects geometry, lighting, camera and motion together. Use the [motion guide](motion.md).

The scene owner builds the geometry, animation, lighting, exposure, shadows, camera travel, field of view and focus. Inspect the [rendered scene](astra.md#build-and-inspect-a-take) in motion.

## Footage and evidence

Build the archive inventory before cutting. Record a stable item URL and identifier, collection, depicted date and place, rights terms, source in and out, on-screen label and what the image establishes. Compare thumbnails, source ranges and neighboring cuts to catch repeated material across differently named files. Give a deliberate callback a written reason.

Keep the frame's original aspect ratio and essential details. Label period context, later footage, reenactment and uncertainty where the viewer could infer something false. For a document, reveal the real line and preserve its source. Put translations alongside the original. A manufactured record cannot serve as a historical source.

Return the registered take, rights, source and viewing observations to the orchestrator.

## Inspect the final composite

Inspect the detail at full size, then play through the cut with speech and captions. Send specific fixes to the scene owner and verify the revision on the encoded master.
