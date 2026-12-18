# From question to delivery

Read [AGENTS.md](../AGENTS.md) for ownership. Commands below assume a project path stored in the shell variable `P`.

## Delegate economically

Use the [production queue](workflow.md) for all assignments and approvals. Select Terra 6.1 in Codex and run routes once. Astra 6.3 owns all plans, writing, selections and independent playback reviews. Terra implements only the approved instructions. The commands below describe individual production operations. Follow next for their order.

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

The scene director works from the actual narration and evidence before either sound marker. Follow [scene direction and review](direction.md) and [visual direction](visuals.md) to write `techniques.json`. Cover the film in consecutive scenes and split them at section boundaries.

```sh
python -m studio pyramid
python -m studio check "$P" --through techniques
# Astra declares visual_parts on every row as described in docs/pyramid.md.
python -m studio dependencies "$P"
# Astra fills the generated plans and the scene.plan answer.
# Use the scene.plan task hash returned by next.
python -m studio complete "$P" "$SCENE_PLAN_TASK"
python -m studio next "$P"
# When the queue requests independent scene review, run
python -m studio scene-review "$P"
```

Give the printed folder to `scene_director_reviewer` for an independent decision on every scene. After the reviewer completes `review.json`, process the decisions.

```sh
python -m studio seal "$P" techniques
python -m studio clearance "$P"
python -m studio dispatch "$P"
```

If the seal fails, stop visual production. Send `corrections.csv` to `scene_director`, complete the returned `scene.plan` assignment, run `scene-review` and have the reviewer check all fixes and scene decisions. Resolve pending checks in the current form. Repeat until clearance succeeds.

Dispatch prints one batch per applicable visual role. Send the paths in `briefs` to the indicated model at the stated effort. Each scene job at `workflow/tasks/<task>/job.json` includes only that scene, its spoken section, the exact frame count and local cue frames in choice order. The director owns the build instructions. The execution agent owns the files. In 3D, stage the set first, then have camera and lighting work from it, then give the integration task to the role named by the queue. For a repair, `python -m studio dispatch "$P" --shot V01` narrows the batch. Send only the affected tasks, then repeat the necessary downstream checks.

Follow [the motion guide](motion.md). Use separate people or agents for 2D style, composition and animation. The Three.js scene artist hands off to lighting and camera specialists and integrates their work. The footage specialist prepares sourced footage and evidence. Only Astra directs generated or edited artwork. Workers return missing decisions with `clarify`. The editor gathers `shots/ID.json` into `shots.json` in technique order.

Every clip record needs `id`, project-relative `file`, `offset` in seconds, `source`, `license` and `review`. Document composite ingredients too. Each clip must supply at least `round(end * 24) - round(start * 24)` frames after its offset. Source audio is removed. Plan any essential synchronous sound in the later effects pass.

```sh
python -m studio picture "$P"
```

The command verifies required artwork, clip order and media length, then assembles the actual moving shots and voice as `out/Picture.mp4`. It creates the music specialist's per-scene form. The later exports copy this same video stream.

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

Run `python -m studio enable "$P"` once for legacy projects. Follow next from the start and reuse verified files.

For projects created with the earlier sound-first workflow, retain the script, voice takes, licensed sources and usable finished shots. For each old treatment, replace free-form technique names with exact catalog entries, add objectives, source and continuity notes, timed choices, a visual alternative, an acceptance test and a spatial brief for each 3D shot following the [scene contract](direction.md). Submit the migrated plan for independent scene review and a fresh seal before rebuilding picture. Reassess the existing music against the narrated movie, seal it and run preview. Reassess effects against the scored movie. Re-render 3D shots with the current runner for a render record. Reuse only OpenGameArt cues with current source records and an audition comparison. Replace other cues before sealing. Old approvals cannot substitute for the two new screenings. The earlier `icons` command and technique-level `icons` list remain supported for compatibility. Use shot-level artwork for new props and parts.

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

### Repeatedly mispronounced words

The story editor can add a `pronunciations` object to an individual section
before script review. For example, `"pronunciations": {"Quay": "Kee"}`
sends the phonetic reading for each exact, case-sensitive whole word to TTS.
Use alphabetic words and separate syllables with hyphens as needed. Keep
the correct spelling in `text` for captions and the transcript. A changed
reading invalidates that take. Listen again to verify the provider's result.
