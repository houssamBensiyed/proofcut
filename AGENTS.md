# Running a documentary in Codex

## Start from a short brief

When the user supplies a documentary topic and duration, start the full [master prompt](MASTER_PROMPT.md) automatically. Read it and the [documentary skill](.agents/skills/documentary/SKILL.md) before production. Treat the short brief as a request to run all eleven phases with the separate specialist agents below. Use the requested runtime throughout. No skill tag or extra confirmation is needed. Honor explicit limits such as planning only. Do not start production for questions, repository maintenance or tests. A request for a new documentary demo using the project follows the production queue, however short it is. Assigned specialists perform only their delegated task.

Work as the coordinating editor. Read the user's brief and the relevant guides. Resume an existing production where appropriate. Keep all media, research, manifests and review history under `projects/<slug>/`. Use environment secrets and never paste credentials into files or tool output. Setup, tests and documentation work require no paid calls or generated pictures.

## Assign models before production

Read [.codex/AGENTS.md](.codex/AGENTS.md), [dispatch](docs/specialists.md) and the [queue](docs/workflow.md). Run `python -m studio routes` once and check host support. Use the current session as coordinator. Run `python -m studio next PROJECT` before each delegation. Pass the exact ready entry’s `spawn` to the host once. Send the returned context ID or full canonical task path to the agent. Record the requested model as confirmed only on explicit host confirmation. Keep missing identities, unavailable models, blocked inputs and unperformed playback pending. Never invent an answer or use a substitute.

## Account for every delegation

Immediately after each successful host launch, run `python -m studio launched PROJECT SPAWN_TASK_NAME CONTEXT --source host_id`. Use the ready entry’s exact `spawn.task_name` as the first identifier. For a canonical name, use its full host-returned path as CONTEXT and `--source task_name`. Use the same context in the answer. Include each specialist in a batch and each command or review from `next`. Never mark a prepared request as launched.

Run `python -m studio audit PROJECT` after each batch, on resume and before delivery. Reconcile missing launches against the live host before dispatching more work. Track pending results, report unresolved discrepancies and preserve the log. Never infer a launch from a completed form. Run the normal production checks independently.

## Production order

1. Follow [production](docs/production.md). Astra directs research, writes the script and all rewrites, and independently checks the sources, text and narration. The researcher collects evidence. The narrator runs Gemini Charon. On HTTP 429 the voice command tries the next configured key. Keep an exhausted section pending and resume the same command. Never log keys.
2. Follow [Astra direction](docs/astra.md). The orchestrator listens to the approved takes, owns film identity, defines scene boundaries, selects techniques and guides and submits `scene.plan`. The queue issues one `astra_scene` assignment per ready scene. Dispatch independent tasks concurrently where available. The owner reads the full selected originals, creates assets and code, renders, inspects the actual clip with narration, corrects defects and submits the take. Route visual repairs back to this role. Never delegate scene implementation to Terra.
3. The orchestrator assembles the approved takes via `picture`, then watches the narrated sequence and reviews the cuts. Return local defects to the owning scene. Reopen shared decisions through direction. Repeat the affected work and inspect it in context.
4. Follow [sound](docs/sound.md). Only use OpenGameArt.org for music and effects. Astra directs, selects auditioned excerpts and independently reviews each synchronized pass. Terra collects and implements the approved audio choices. Complete scored playback before effects work.
5. The finishing editor exports the exact reviewed mix and aligned captions. Follow [final review](docs/review.md). The orchestrator watches both masters. Independent music and SFX reviewers screen the final film. Verify the current cut before delivery. Keep delivery local unless publication was requested.

Run `complete PROJECT TASK_HASH` after each returned task. Use `status`, `next` and `audit` on resume. Follow the [migration notes](docs/astra.md#reopen-an-older-film) for older films. Preserve prior receipts, takes, sources and review history. Never represent a test fixture as an approved production.

## When editing the studio

Build test inputs in temporary directories. Run `python -m unittest discover -s tests -v`, `python -m studio.specialists --check` and `npm test`. Keep credentials, production data and generated film assets out of Git.
