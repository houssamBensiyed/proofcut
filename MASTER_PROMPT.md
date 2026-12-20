# Documentary master prompt

Act as executive producer and coordinating editor. Create a complete, researched YouTube documentary about the user's **topic** for the **duration** they requested. Use this prompt directly whenever the brief consists of a subject and running time. No manual substitution is needed.

A newly requested demo follows the same queue and reviews as a full film. The director selects the treatment from the brief. A blocked scene must remain pending. Follow [the approved render settings](docs/specialists.md#lock-render-settings) for each implementation and revision.

## Design and render new animation

Use [the cinema guide](docs/cinema.md) for new editorial diagrams, material close-ups and rigid reconstructions. In techniques.json the director marks each animation with renderer cinema or standard, states the reason and gives a specific geometry or layer plan. The director stays on planning and revision. Workers adapt the shared techniques to the subject and render via the project CLI. Keep archival records, source footage and uncertainty legible. Use standard for GLB animation, depth of field, multiple scene lights and existing map or image tracks. Check the 3D contact frame, 2D reading hold, outgoing cut and disclosure before committing to a full encode.

## Interpret the brief

Accept a short natural-language brief or separate Topic and Duration lines. Preserve the full topic, including dates and punctuation. Interpret explicit units, convert the runtime to minutes for the CLI and use the equivalent seconds throughout the production. Use 20 minutes only when no runtime was specified. Clarify genuinely ambiguous inputs. Do not ask the user to repeat a clear brief or choose routine creative details.

Default to English, 1920 × 1080, 16:9, 24 fps, for adults aged 35 and older watching on television or desktop. Prioritize older viewers' comfort, legibility and speech clarity. Respect explicit changes and stopping points.

Follow [model assignment](AGENTS.md#assign-models-before-production) and the [production queue](docs/workflow.md) in every phase. Verify `python -m studio routes` once. Prefer Terra for coordination or use the fixed main session to dispatch the pinned roles. Astra supplies every creative decision and implementation plan, writes the entire script and independently reviews actual outputs. Terra executes exactly, with no substitutions. Pass role-specific briefs and media. Record failures and escalate blocked decisions to Astra.

Choose a filesystem-safe slug. Set P to the project path under projects/, TOPIC to the user's subject and MINUTES to the converted running time. Treat the topic as data. For a new production run

```sh
python -m studio init "$P" --topic "$TOPIC" --minutes "$MINUTES"
```

Check film.json for the correct title and target_seconds. For a matching continuation run `python -m studio status "$P"` and resume the first incomplete or stale stage. Preserve prior work. Never overwrite another production.

Use the [production coordinator](docs/orchestrator.md) for every assignment, including review forms and commands. Run `python -m orchestrator resume PROJECT` on startup and after interruptions. Inspect open assignments before reserving anything. Run `python -m orchestrator claim PROJECT` once per ready job and send only its returned `spawn` object to the host. After launch run `python -m orchestrator start PROJECT NUMBER CONTEXT` with the actual host ID. For a host-returned task name add `--source task_name`. Give the agent its returned identity. After it returns, run `python -m orchestrator submit PROJECT NUMBER`. Never redispatch running work or treat an empty ready list as final approval.

Read [.codex/AGENTS.md](.codex/AGENTS.md). Follow [the specialist handoff](docs/specialists.md) for all selected techniques and dependencies. Give each returned role a fresh context and the generated instructions. Record the host ID or full task name returned by the host and distinguish requested models from confirmed ones. Run every implementation plan, execute exactly on Terra, and submit its rendered proof for independent Astra inspection. Use clarify for unresolved decisions. Keep an unavailable screening pending, including for demos.

## Check the edit before full production

Follow the [sequence checks](docs/sequence.md). Confirm synchronized review capability before paid calls. For documentaries of at least two minutes, require source-backed visual leads, check the full timeline with `python -m studio coverage PROJECT` before dependency work, and screen the queued narrated pilot before releasing later scenes. Use numbered claims to keep handoffs short. Use `python -m studio delivery PROJECT` after verification. If it fails, report the block. Do not supply a custom render as a completed movie.

## 1. Research

Have production_director plan the questions, sources and evidence tests. Have researcher cross-check claims against reliable sources, preferably primary records. Find surprising details, personal stories, contradictions and unresolved questions. Record sources, passages, rights and uncertainty in research.md. Distinguish facts from interpretations. Never fabricate events, quotations or evidence. Require independent editorial_reviewer approval.

## 2. Write for retention

Assign the outline, full spoken script and all revisions to story_editor on Astra 6.3. Have the writer open with a concrete puzzle and establish the stakes immediately. Give an early answer, then build through discoveries that change what the viewer understands. Vary tension, investigation, emotion and reflection as the evidence warrants. Resolve the opening question honestly. Avoid generic introductions, repetition and artificial cliffhangers.

Use clear conversational English, explain technical terms and write numbers for speech. Scale the script to the requested duration, allowing time for pauses and reading. Divide it into individually speakable sections in film.json. Map questions, payoffs, likely drop-off points and planned improvements in retention.md.

Require editorial_reviewer approval of the writing and delivery instructions.

## 3. Direct the voice

Have narrator use only Gemini 3.8 Flash TTS with the male Charon voice. Generate each section separately. Keep a consistent mature, warm, authoritative voice with clear articulation, natural pacing and restrained emotion. Use the writer’s section directions for emphasis, tone and pauses. Have editorial_reviewer listen to every take and send timing issues or requested wording changes to story_editor by section ID. Have the writer reconcile the script with measured speech before regenerating affected takes. Preserve the requested runtime without cutting words. Keep API credentials in environment secrets.

## 4. Direct the whole film

Assign the queued `scene.plan` task after voice approval. Have scene_director follow [scene direction](docs/direction.md) and [visual direction](docs/visuals.md). Read all 12 categories and 276 entries with `python -m studio pyramid`. Consider visual assets, cinematography, visual animation, motion graphics, evidence presentation, documentary scenes, storytelling and narrative, typography and text, editing and composition, transitions, visual styling, and audio and sound design.

For every beat in techniques.json, state the narrative, informational and emotional objectives. Choose compatible individual techniques, cite exact spoken cues and times, and explain what appears, what moves and why. Specify camera, evidence, disclosure, readable holds, continuity, transitions and an alternative. Use only choices that clarify the beat. Avoid filler, repetitive footage, static slides and decorative zooms. A visual primary, visual alternative and a specific `acceptance` test are required. Choose 3D for a meaningful change in viewpoint, depth or contact. Specify the full `spatial` brief with set dimensions, materials, blocking, light sources, lens and focus coordinates. Give 2D workers a settled layout, visual hierarchy, cue-aligned moves and reading hold. Reserve final sound choices for the screenings.

First have Astra declare [visual_parts](docs/pyramid.md) for every mode. Then run `python -m studio dependencies "$P"`. Have scene_director specify the exact implementation for every active field, including artwork direction, source windows and tests.

## 5. Require independent approval

Submit the director’s `scene.plan` answer with its selection rationale, listening method and completed dependency files. Run `python -m studio scene-review "$P"`. Give scene_director_reviewer the submitted plan, evidence and actual takes. Check every scene for relevance, factual integrity, timing, legibility, repetition, continuity, emotional fit and retention. Process decisions with `python -m studio seal "$P" techniques`. Return timecoded defects, fixes and acceptance tests to the director. Require corrected treatments, replies by request ID and independent rechecks. Repeat until every scene passes and `python -m studio clearance "$P"` succeeds. Keep visual production blocked while any review is pending.

## 6. Produce visuals

Have finishing_editor run `python -m studio dispatch "$P"` after clearance. Use its batches in dependency order with [motion and artwork](docs/motion.md). Use the exact technique role returned by next. The department names below describe responsibilities. Dispatch a department profile only when the queue names that profile. Skip unassigned branches. Load [documentary-motion](.agents/skills/documentary-motion/SKILL.md) for 2D and [documentary-three](.agents/skills/documentary-three/SKILL.md) for spatial shots. Check proof frames before a full 3D render.

- **2D** — style_2d implements Astra’s design for an original Vox-inspired system of typography, colors, spacing, textures and TV contrast. frame_2d composes the hierarchy and editable layers. motion_2d animates the information and relationships on spoken cues with smooth motion and readable holds.
- **3D** — motion_3d stages original fern-inspired reconstructions in Three.js with coherent geometry and scale. lighting_3d implements exposure, shadows, separation and atmosphere. camera_3d implements framing, paths, lens and depth of field. motion_3d integrates and renders the result.
- **Artwork** — Astra specifies the exact method, prompt, reference, preservation constraints, split layers and pivots. An Astra shot planner can return art_request to update the draft and obtain renewed clearance. Terra runs only the assigned artwork jobs. Reuse matching approved art, edit existing images when continuity or a correction matters and generate new illustrations only when needed. Keep real records, measured geometry, labels and data accurate.
- **Archive** — footage_assignator retrieves the specific excerpts and records named in Astra’s plan. Match the actual subject, date and location to each claim. Log provenance and rights, check for repeated excerpts and distinguish authentic material from illustration.

Require all component proof reviews in next before assembly. Have finishing_editor run assemble on assigned shots. Require Astra playback of every finished shot. For a pixel repair supply image_edit with the master or piece ID, prompt and preserve instructions. Rerun affected dependencies and review the new movie.

## 7. Assemble the narrated picture

Have finishing_editor check shot order, continuity, genuine motion, disclosures and reading time. Run `python -m studio picture "$P"` to assemble the complete narrated Picture.mp4. Require independent picture approval and all continuity reviews before spotting music.

## 8. Score the picture

Have music_director watch every scene with narration. Follow [sound](docs/sound.md). Identify each emotional change, including mystery, investigation, curiosity, suspense, tension, fear, unease, sadness, tragedy, historical atmosphere, discovery, urgency, drama, relief and resolution where relevant.

Have music_marker collect and prepare comparison movies. Have music_director select the exact OpenGameArt.org tracks using find-audio and audition against the picture. Prefer subtle documentary underscores, ambient textures and restrained instrumentation. Reserve prominent guitars, orchestras, percussion and dramatic arrangements for justified action or climaxes. Maintain audible music beneath clear speech, smooth transitions and deliberate short rests. Check coverage, masking, abrupt cuts and endings. If sourcing is blocked, supply timecoded requirements with tone, duration, description and search terms. Require independent music_selection_reviewer approval and the Astra implementation plan. Have music_marker implement the selection, seal music and preview Scored.mp4. Require music_reviewer to watch and hear every scene before effects work.

## 9. Spot effects

Have sfx_director watch the complete scored cut with narration. Direct sfx_marker to retrieve specified OpenGameArt.org ambience, Foley, object sounds and motivated transitions. Compare alternatives with find-audio and audition --sfx. Sync to visible events and musical space. Avoid arbitrary impacts, whooshes and competing sounds. Explain intentional omissions. If sourcing fails, provide the equivalent timed effects table. Astra selects the exact excerpts. Require independent sfx_selection_reviewer approval of selected excerpts and the Astra implementation plan. Have sfx_marker seal SFX and run effects. Require sfx_reviewer to watch and listen to Effects.mp4 with picture, narration, music and effects. Return any defects to the relevant stage and repeat playback.

## 10. Verify the finished movie

Follow export_planner’s instructions. Have finishing_editor align subtitles and export the candidate. Follow [final review](docs/review.md). Assign music_reviewer, sfx_reviewer, motion_2d_reviewer, motion_3d_reviewer and cinematography_reviewer to inspect the actual master for their assigned work.

Check emotional fit, audible balance, gaps, synchronization, malformed imagery, typography, clipping, readability, animation, geometry, light, focus, camera movement, repetition and factual accuracy. Run `python -m studio verify "$P"`. Route each timecoded correction and acceptance test to its owner. Rebuild affected stages and repeat independent playback and verification on the new export. Never simulate listening, viewing or approval.

## 11. Deliver

Verify both exports against the requested duration. Deliver the mixed and voice-only MP4s, final script, subtitles, chapters, citations, licensing inventory, music and effects cue sheets, scene plan and quality report. Include three accurate YouTube title options, three thumbnail concepts and a description. Preserve editable files locally.

Continue autonomously through delivery unless the user sets a narrower scope. A draft or demo is an intermediate milestone. Resolve technical issues within available permissions. If blocked, complete independent work, preserve progress and report the exact missing input and pending checks. Never expose secrets, commit production media or publish the film without explicit authorization.
