# From question to delivery

Read [AGENTS.md](../AGENTS.md) for ownership. Commands below assume a project path stored in the shell variable `P`.

## Delegate economically

Use the [production queue](workflow.md) for all assignments and approvals. Check the host against `python -m studio routes`. The commands below describe individual operations. Follow next for their order.

## 1. Create a production

Set `SLUG` to a new folder name, `TOPIC` to the full subject and `MINUTES` to the requested runtime.

```sh
P="projects/${SLUG:?Set SLUG to the project folder name}"
python -m studio init "$P" --topic "$TOPIC" --minutes "$MINUTES"
```

Keep original research and every media file within the production folder. Preserve the sources behind a claim even if it is later cut. Record the publication, archive identifier or page number, access date and relevant passage. Distinguish documented fact, inference and unresolved accounts. Passage-level citations belong in `research.md` and the section's `evidence` field.

## 2. Write for someone watching across a room

Give the verified research to `story_editor` on Astra 6.3. The writer owns the narrative structure, spoken text, delivery directions and revisions. Send performance notes back to the writer by section ID and preserve unchanged takes.

Start with a concrete observation that produces a question. In the first half minute establish the people, place, stakes and what the viewer will learn. Give a small answer early. Each return to the main question should add a fact that changes the likely answer. State the consequences in ordinary language. Give the ending enough time to distinguish what was proven from what remains uncertain.

Verify every quantity and use the same time period and units. Let the final comparison answer the original question.

- Budget roughly 125–140 words per spoken minute. Time pauses and evidence holds separately. Use the measured performance to set the final length.
- Use short sentences. Introduce a person by their role and repeat the name after a scene change. Write numbers as you want them pronounced.
- In `retention.md`, track time, viewer question, new evidence, answer and the next consequence. Highlight unresolved promises, avoid fabricated cliffhangers and cut recap that adds no information. Retention is proven by audience analytics after publication.
- Check the first minute with sound alone. Then view it muted. The narration should be understandable on its own and the pictures should teach something additional.

## 3. Time the script and generate narration

`film.json` contains `title`, `audience`, `illustration_style`, `target_seconds`, `fps` (24) and ordered `sections`. A 20-minute production is 1,200 seconds or 28,800 frames. Use seconds from the beginning. Adjacent intervals share one boundary and the end is exclusive. Use stable IDs beginning with a letter and containing only letters, digits, underscores or hyphens.

Each section includes `id`, `start`, `end`, `text`, `direction`, `tone`, `intensity` and `evidence`. The first section requires a `chapter` title. Give later chapter openings titles too. Choose intensity from `low`, `moderate`, `action` and `climax` according to documented events. A sad or important fact alone does not justify a dramatic arrangement.

Use at least two separately speakable sections. Each direction should describe the listener's experience and a specific delivery choice, such as “A measured discovery. Pause after the place name and soften the final sentence.” The configured male narrator is Charon, using only `gemini-3.8-flash-tts`. Set `GEMINI_API_KEY` through the environment before requesting audio.

```sh
python -m studio voice "$P" --only S01
python -m studio voice "$P"
```

The second command requests only missing takes. The cache key includes the spoken words, direction, voice and model. To redo a performance, revise that section's direction.

For automatic quota handling, add optional personal secrets named `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` and so on. In Codex Cloud bind each to the environment variable of the same name and allow only `generativelanguage.googleapis.com` for each secret. Apply the settings to the chat before starting the command. Gemini [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) apply per project. Keys from the same Google Cloud project share its limits.

The command starts with `GEMINI_API_KEY`, then uses numbered keys in numeric order, skipping gaps, blanks and duplicate values. On HTTP 429 it retries the same section with the next key and keeps using that key for subsequent sections. Each exhausted key is retired for the rest of the run. Other errors stop the command for diagnosis. If all keys reach quota, rerun the same command after quota resets or a key with available quota is added. Finished WAVs are reused.

Listen for cadence, accents, names and omitted words. Record taken durations in `voice-review.md`. Move section boundaries or rewrite and regenerate an overlong take. The mixer never drops words to fit. A take occupying less than 60% of its slot needs a written `pause_reason` on that section.

## 4. Select techniques, build scenes and assemble picture

Follow [Astra direction](astra.md). After the orchestrator submits `scene.plan`, dispatch independent ready scenes. Each Astra owner authors and inspects its own take. The orchestrator assembles accepted clips via `picture`, then reviews the entire narrated sequence before the music director starts.

## 5. Screen the film twice for sound

Follow [the sound guide](sound.md). The music director watches `Picture.mp4` before selecting tracks. Prepare `music.json`, audition against picture, complete the music viewing form and record sources.

```sh
python -m studio check "$P" --through music
python -m studio briefs "$P" --music-only
python -m studio seal "$P" music
python -m studio preview "$P"
```

Review `out/Scored.mp4` with all music and narration. Only then can the effects director watch every scene, choose effects against the actual score, write `sfx.json` and complete the separate SFX viewing form.

```sh
python -m studio check "$P" --through sfx
python -m studio briefs "$P"
python -m studio seal "$P" sfx
python -m studio effects "$P"
```

`check` validates plans. `seal` records media and decision hashes. The viewing records establish which cut the observations refer to. Actual viewing remains a responsibility of the specialist.

Have Astra watch and listen to Effects.mp4 and submit independent approval before export.

### Existing productions

See [migration](astra.md#reopen-an-older-film). Preserve prior production folders, assets and review records.

## 6. Caption and export a review candidate

```sh
python -m studio status "$P"
python -m studio captions "$P"
python -m studio export "$P"
```

The first caption pass estimates timings by word count and writes `out/Draft.srt`. For release, align a `captions.json` array of `start`, `end` and `text` objects to actual spoken phrases. Preserve script wording. Use up to two lines of 42 characters each. Rerun captions and export for `out/English.srt`. Deliver subtitles alongside the video.

Export verifies the current picture, sound decisions and both viewing records. It keeps the conformed 1920 × 1080 picture at 24 fps, adds chapters, targets −16 LUFS and −2 dBTP with FFmpeg loudnorm, encodes AAC at 48 kHz and fully decodes both masters to check for errors. Measure final encoded loudness separately when a release requires a certified limit.

| Under `out/` | Use |
| --- | --- |
| `Film.mp4` | Full picture, narration, music and effects |
| `Voice-only.mp4` | Same picture with only narration |
| `music.csv`, `sfx.csv`, `shots.csv` | Timings, searches, selections and source checks |
| `score-preview.wav`, `mix.wav`, `narration.wav` | Listening references |
| `mix.json`, `mix-seconds.csv` | Summary and per-second measurements |
| `chapters.txt` | FFmetadata chapter timings |

Watch the actual masters at TV distance. Verify names and subtitles, cuts, disclosures, music continuity, mono playback and the final frame. Log which checks were performed in `delivery.md` along with any missing inputs. A successful encode alone is insufficient for release.

## 7. Inspect the exported result

Follow [independent final review](review.md). Use the current `reviews/<cut>/manifest.json` and the encoded `out/Film.mp4`. Once the reviewers return their forms, run `python -m studio verify "$P"`. Route timecoded corrections from `fixes.csv` to the workers. Repeat the required seals, re-export, and have the independent reviewers check the revision. A successful verdict applies only to the exact reviewed files.
