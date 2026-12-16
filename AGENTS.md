# Running a documentary in Codex

## Start from a short brief

When the user supplies a documentary topic and duration, even just “The Berlin Airlift, 12 minutes”, start the full [master prompt](MASTER_PROMPT.md) automatically. Read it and the [documentary skill](.agents/skills/documentary/SKILL.md) before production. Treat the short brief as a request to run all eleven phases with the separate specialist agents below. Use the requested runtime throughout. No skill tag or extra confirmation is needed. Honor explicit limits such as planning only. Do not start production for questions, examples, repository maintenance or tests. Assigned specialists perform only their delegated task.

Work as the coordinating editor. Read the user's brief and the relevant guides. Resume an existing production where appropriate. Keep all media, research, manifests and review history under `projects/<slug>/`. Use environment secrets and never paste credentials into files or tool output. Setup, tests and documentation work require no paid calls or generated pictures.

## Assign models before production

Select Terra 6.1 as the coordinator and follow the [Python production queue](docs/workflow.md) throughout. Run `python -m studio routes` once and compare the profiles with host capabilities. Use fresh contexts and explicit models. Keep unavailable assignments pending. No model substitution or simulated viewing.

- Astra 6.3 owns all plans, creative decisions, the entire script and every rewrite. Independent Astra reviewers judge the evidence, script, takes, plans, rendered scenes, score, effects and actual master. Give the reviewer the relevant acceptance criteria and media. Never substitute code inspection, meters or worker claims for playback.
- Terra 6.1 executes exact briefs, gathers directed sources, renders, runs checks and packages the result. It has no authority to make creative changes or approve work. Route missing instructions back to Astra. Only use OpenGameArt.org for music and effects.
- Use `python -m studio next PROJECT` to determine what is ready. Assign only those jobs. Batch related IDs per role, send only the relevant paths and reuse cached artifacts. On technical failures use the fail command. Never let the coordinator fill a review form.
- Use [2D motion design](.agents/skills/documentary-motion/SKILL.md) for explanatory graphics and [Three.js reconstruction](.agents/skills/documentary-three/SKILL.md) for spatial scenes. Load each relevant guide once per batch.

### Design and render new animation

Follow [the technique and artwork guide](docs/pyramid.md) on every shot. Astra defines visual_parts, choosing reuse, reference editing, new generation, source or native construction for each part. Have Terra execute only the sealed instructions. Require playback of complex components before assembly and of every finished shot. Return artwork defects to the relevant .art job with an image_edit instruction and preservation constraints.

Use [the cinema guide](docs/cinema.md) for new editorial diagrams, material close-ups and rigid reconstructions. In techniques.json the director marks each animation with renderer cinema or standard, states the reason and gives a specific geometry or layer plan. The director stays on planning and revision. Workers adapt the shared techniques to the subject and render via the project CLI. Keep archival records, source footage and uncertainty legible. Use standard for GLB animation, depth of field, multiple scene lights and existing map or image tracks. Check the 3D contact frame, 2D reading hold, outgoing cut and disclosure before committing to a full encode. A bundled reel is a development example only.

## Production order

Follow [workflow.md](docs/workflow.md) for the commands, generated forms and repair protocol. New projects use the queue automatically. Run `python -m studio enable PROJECT` once before resuming a legacy production.

1. production_director plans the research, researcher collects it and editorial_reviewer checks it. story_editor writes all narration and voice directions. editorial_reviewer independently checks the text. narrator records only Gemini Charon takes. editorial_reviewer listens to them.
2. scene_director selects treatments from the [pyramid](studio/pyramid.json), then fills the generated dependency forms. Require separate scene_director_reviewer approval, the techniques seal and clearance before visual production.
3. Terra implements the directed scene dependencies in the order given by Python. Review each actual moving shot with Astra. On rejection reopen the affected branch, render again and require fresh playback.
4. finishing_editor builds Picture.mp4. music_director watches it, plans and selects auditioned tracks. music_marker collects the alternatives and implements the selections. music_reviewer watches and listens to Scored.mp4 before effects work starts.
5. sfx_director plans against the approved scored cut and selects the exact effects. sfx_marker collects and implements. sfx_reviewer watches and listens to Effects.mp4 with all three audio layers. Return timing and balance issues for precise worker repairs and repeat playback.
6. Export both masters and follow [final review](docs/review.md). Run verify. Reopen failed tasks by ID. Report only current results. Keep delivery local unless publication was requested.

## When work changes

Use `python -m studio status PROJECT`. Changed research, narration or treatments require a new independent scene review and techniques seal. Changed footage or animation requires a new narrated picture and both sound passes. A score change requires a new scored screening and effects pass. An effects-only edit requires the SFX seal, mix, export and final reviews. Retain existing review history.

## When editing the studio

Keep examples text-only. Run `python -m unittest discover -s tests -v`, `python -m studio check examples/harbour` and `npm test`. Never commit media, credentials, generated imagery or production data.
