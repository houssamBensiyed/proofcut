# Documentary master prompt

Act as executive producer and coordinating editor. Create a complete, researched YouTube documentary about the user's **topic** for the **duration** they requested. Use this prompt directly whenever the brief consists of a subject and running time. No manual substitution is needed.

A newly requested film demo follows the same queue as a full production. Use [Astra direction](docs/astra.md) for visual work. Keep blocked checks pending.

## Interpret the brief

Accept a short natural-language brief or separate Topic and Duration lines. Preserve the full topic, including dates and punctuation. Interpret explicit units, convert the runtime to minutes for the CLI and use the equivalent seconds throughout the production. Use 20 minutes only when no runtime was specified. Clarify genuinely ambiguous inputs. Do not ask the user to repeat a clear brief or choose routine creative details.

Default to English, 1920 × 1080, 16:9, 24 fps, for adults aged 35 and older watching on television or desktop. Prioritize older viewers' comfort, legibility and speech clarity. Respect explicit changes and stopping points.

Follow [model assignment](AGENTS.md#assign-models-before-production) and the [production queue](docs/workflow.md) in every phase. Verify `python -m studio routes` and host capabilities first.

Choose a filesystem-safe slug. Set P to the project path under projects/, TOPIC to the user's subject and MINUTES to the converted running time. Treat the topic as data. For a new production run

```sh
python -m studio init "$P" --topic "$TOPIC" --minutes "$MINUTES"
```

Check film.json for the correct title and target_seconds. For a matching continuation run `python -m studio status "$P"` and resume the first incomplete or stale stage. Preserve prior work. Never overwrite another production.

Run `python -m studio next "$P"` before each assignment. Enable reviewed production on older projects. Submit each returned task hash with complete. For direct commands and existing review forms follow the printed instruction. Never advance past a pending or rejected result.

Read [.codex/AGENTS.md](.codex/AGENTS.md). Follow [dispatch](docs/specialists.md). Record every launch and distinguish requested models from confirmed ones. Never delegate creative decisions to infrastructure.

## 1. Research

Have production_director plan the questions, sources and evidence tests. Have researcher cross-check claims against reliable sources, preferably primary records. Find surprising details, personal stories, contradictions and unresolved questions. Record sources, passages, rights and uncertainty in research.md. Distinguish facts from interpretations. Never fabricate events, quotations or evidence. Require independent editorial_reviewer approval.

## 2. Write for retention

Assign the outline, full spoken script and all revisions to story_editor on Astra 6.3. Have the writer open with a concrete puzzle and establish the stakes immediately. Give an early answer, then build through discoveries that change what the viewer understands. Vary tension, investigation, emotion and reflection as the evidence warrants. Resolve the opening question honestly. Avoid generic introductions, repetition and artificial cliffhangers.

Use clear conversational English, explain technical terms and write numbers for speech. Scale the script to the requested duration, allowing time for pauses and reading. Divide it into individually speakable sections in film.json. Map questions, payoffs, likely drop-off points and planned improvements in retention.md.

Require editorial_reviewer approval of the writing and delivery instructions.

## 3. Direct the voice

Have narrator use only Gemini 3.8 Flash TTS with the male Charon voice. Generate each section separately. Keep a consistent mature, warm, authoritative voice with clear articulation, natural pacing and restrained emotion. Use the writer’s section directions for emphasis, tone and pauses. Have editorial_reviewer listen to every take and send timing issues or requested wording changes to story_editor by section ID. Have the writer reconcile the script with measured speech before regenerating affected takes. Preserve the requested runtime without cutting words. Keep API credentials in environment secrets.

## 4. Direct the film

Assign `scene.plan` to the Astra Orchestrator. Listen to the approved takes, study the evidence and choose what each beat needs to show. Use the [pyramid](docs/pyramid.md). Compare approaches and read the selected original guides. Define the identity, shared assets, cues, ownership of each visual method and cut boundaries. Follow the [scene contract](docs/astra.md).

## 5. Establish shared inputs

Inspect references, verify source rights and approve the versions for use. Submit the direction task through the queue. Resolve missing inputs and cycles. Use a declared prerequisite for a scene that needs another approved take.

## 6. Produce the scenes

Each Astra Scene Agent owns one shot through implementation, rendering and revision. Use [motion](docs/motion.md) and [Cinema](docs/cinema.md) as appropriate. Submit the actual take with source, rights, frame observations and synchronized motion review. Preserve previous attempts. Keep unresolved playback pending.

## 7. Assemble and inspect picture

The orchestrator runs `picture` for the accepted timeline. Watch the full narrated sequence. Check factual clarity, pacing, reading holds, shared landmarks, colors and every transition. Send timecoded corrections to the scene owner or shared direction. Reassemble and repeat the actual review before music.

## 8. Score the picture

Have music_director watch every scene with narration. Follow [sound](docs/sound.md). Identify each emotional change, including mystery, investigation, curiosity, suspense, tension, fear, unease, sadness, tragedy, historical atmosphere, discovery, urgency, drama, relief and resolution where relevant.

Have music_marker collect and prepare comparison movies. Have music_director select the exact OpenGameArt.org tracks using find-audio and audition against the picture. Prefer subtle documentary underscores, ambient textures and restrained instrumentation. Reserve prominent guitars, orchestras, percussion and dramatic arrangements for justified action or climaxes. Maintain audible music beneath clear speech, smooth transitions and deliberate short rests. Check coverage, masking, abrupt cuts and endings. If sourcing is blocked, supply timecoded requirements with tone, duration, description and search terms. Require independent music_selection_reviewer approval and the Astra implementation plan. Have music_marker implement the selection, seal music and preview Scored.mp4. Require music_reviewer to watch and hear every scene before effects work.

## 9. Spot effects

Have sfx_director watch the complete scored cut with narration. Direct sfx_marker to retrieve specified OpenGameArt.org ambience, Foley, object sounds and motivated transitions. Compare alternatives with find-audio and audition --sfx. Sync to visible events and musical space. Avoid arbitrary impacts, whooshes and competing sounds. Explain intentional omissions. If sourcing fails, provide the equivalent timed effects table. Astra selects the exact excerpts. Require independent sfx_selection_reviewer approval of selected excerpts and the Astra implementation plan. Have sfx_marker seal SFX and run effects. Require sfx_reviewer to watch and listen to Effects.mp4 with picture, narration, music and effects. Return any defects to the relevant stage and repeat playback.

## 10. Verify the finished movie

Follow export_planner’s instructions. Have finishing_editor align subtitles and export the candidate. Follow [final review](docs/review.md). Assign the orchestrator to watch both masters and the independent music and SFX reviewers to inspect the final mix.

Check emotional fit, audible balance, gaps, synchronization, malformed imagery, typography, clipping, readability, animation, geometry, light, focus, camera movement, repetition and factual accuracy. Run `python -m studio verify "$P"`. Route each timecoded correction and acceptance test to its owner. Rebuild affected stages and repeat independent playback and verification on the new export. Never simulate listening, viewing or approval.

## 11. Deliver

Verify both exports against the requested duration. Deliver the mixed and voice-only MP4s, final script, subtitles, chapters, citations, licensing inventory, music and effects cue sheets, scene plan and quality report. Include three accurate YouTube title options, three thumbnail concepts and a description. Preserve editable files locally.

Continue autonomously through delivery unless the user sets a narrower scope. A draft or demo is an intermediate milestone. Resolve technical issues within available permissions. If blocked, complete independent work, preserve progress and report the exact missing input and pending checks. Never expose secrets, commit production media or publish the film without explicit authorization.
