---
name: documentary-motion
description: Direct, compose, animate and review documentary 2D graphics in Codex. Use for narrated evidence, diagrams, geographic routes, quantitative comparisons, typography and match cuts rendered at 1920 by 1080 and 24 fps.
---

# Design a visual explanation

Follow the [scene contract](../../../docs/astra.md). Read the selected originals before design. As scene owner, create and inspect the actual assets, code, motion and finished take. Reopen the references during review. Route conflicts with shared decisions to the orchestrator.

**Director.** Complete this sentence before choosing the primary technique. “When the narrator says ___, the viewer sees ___ change, which establishes ___.” Name the strongest alternative, the inference it would distort or hide, and a final-frame test the reviewer can perform muted. If another story could use the same shot unchanged, replace it. Preserve the distinction between a record, an illustration and a hypothesis.

| What the line establishes | Build order | What to reject |
| --- | --- | --- |
| A source says one specific thing | Establish the genuine full page and locator. Magnify the original line in place. Highlight after the eye lands. Keep adjacent qualifications visible. | Retyped facsimile, free-floating quotation, missing date |
| Two claims differ | Fix one baseline and scale. Hold the shared element. Introduce the difference on the disputed verb. | Decorative panels, mismatched scales, identical entrances |
| A journey or boundary changes | Establish two place anchors. Reveal the path by distance. Pause at a verified junction. Encode proposed paths separately. | Unrelated satellite zoom, inferred tracks shown as fact |
| A number changes | Fix units, domain, source and comparison year. Reveal marks using the same value function as their labels. Stop at the exact endpoint. | Changing denominator, racing digits unrelated to marks |
| A mechanism has a sequence | Show inputs and output once. Move one causal link at a time and preserve earlier states as context. | Simultaneous arrows, decorative loops, unexplained icons |
| The answer depends on an obstruction | Consider a [Three.js reconstruction](../documentary-three/SKILL.md) with the sightline and limits. | Fake depth created by stretching a still |

For measured diagrams, counters, routes, orbital traces or editorial type, prefer the [cinema layout](../../../docs/cinema.md). Use Cinema if permitted by the assignment. Set anchors, palette, glyph sizes, focal contrast and an exact before and after state. Define local cue frames, quantities, easing and hold. Use the same parameter for the mark and its number. Use the shared image halftone for interpretive plates only. Inspect the densest frame at small size with python -m studio render PROJECT ID --proof. Legacy layer and route work can use renderer standard.

## Build from the spoken cue

Read your approved brief and [file format](../../../docs/motion.md). Convert absolute cue times to local frames using the assigned first frame. Work in the shot’s frame coordinates. Keep one shared style file per film.

- **Style.** Sample the subject's period and material. Try a document's faded ink, worn cream paper, one editorial accent and a tabular numeral face. Specify type role, measured size, leading, alignment and contrast on the actual plate. Use an editorial display face sparingly and a distinct text face for evidence. Keep color meaning stable across charts. Use shape or a word as a second signal. Reserve the lower caption area. Never stamp the same heading, box and icon grid on every beat.
- **Layout.** Compose the settled frame first. Place the focal object at the previous exit point. Compare the visual weight of the header, evidence and annotations at 25% size. Remove anything more prominent than the claim. Keep source marks readable. Use an asymmetric spread for an original and its annotation, equal columns for two like quantities. Respect the 190–1730 by 108–940 text area throughout motion. Use real source crops and registered layers with pivots. Report missing artwork to Astra.
- **Motion.** Write one track for each moving component. Apply the primary change and secondary timing specified by Astra. For a quiet explanation try 8–12 frames for emphasis, 16–28 for relocation, 3–5 between related starts. Hold at least as long as it takes to read the complete settled label aloud. Let weight and distance set timing. Keep straight comparisons free of bounce. Use linear travel for measured time and smooth easing for a reveal. Repeat the starting pose at the last waiting frame. Every key resets omitted properties. Derive every displayed quantity, position and mask from the current frame. Never invent intermediate observations between discrete data points.
- **Cut** on a shared physical edge, aligned word or resolved movement. Carry a landmark through the medium change. A plain cut works when the subject changes. Keep music and Foley provisional until their screenings.

### Check the rendered shot

Run `python -m studio.motion2d "$P" "$ID"`. Compare the first, densest, settled and exit frames. Play once muted at living-room size, then with the spoken line and subtitles. Can you point to what changed, name the unit and state the limitation before the cut? Check transformed text bounds, halos, one-frame jumps, reading time and agreement with evidence. Independent reviewers watch the encoded master and send a layer ID, time, specific replacement and observable retest to the owner. Leave unseen checks pending.

[Design sources and adaptations](../../../docs/design-sources.md)
