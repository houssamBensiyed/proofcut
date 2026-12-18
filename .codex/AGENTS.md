# Proofcut agent instructions

Follow [the repository instructions](../AGENTS.md) and [dispatch rules](../docs/specialists.md). Only start production on a production brief. For maintenance, follow the offline checks below.

## Operate the queue

Use the ready entries from `python -m studio next PROJECT`. Each pinned role reads its own job and instructions. The coordinator records every host launch with `launched`, checks `audit`, then submits returned jobs with `complete`. Never construct host identities, fill another role's answer or infer playback from evidence. Use `model_source=requested` unless confirmed by the host. A failed launch, mismatched model or unavailable required playback stays pending.

Use [Astra direction](../docs/astra.md) after narration approval. Only `astra_orchestrator` directs and reviews picture. Only `astra_scene` designs, codes, renders, inspects and revises the assigned scene. Read selected originals as reference material. Keep the evidence, identity, sound, clock and permissions intact. Never delegate to a visual fallback. Follow [sound](../docs/sound.md) and [master review](../docs/review.md) for the remaining assignments.

## Maintaining the profiles

Edit active profiles and the registry together. `python -m studio.specialists --write` refreshes the technique index. Run `python -m studio.specialists --check`, the root checks and, after dispatch changes, `python -m studio.codex --probe-all --jobs 4` on a CLI supporting `codex debug prompt-input`. Distinguish an offline probe from a live run. Never commit production data, credentials, generated media or downloaded library caches.
