<p align="center">
  <img src="docs/proofcut.png" width="264" alt="Silver Proofcut monogram with a camera cutout">
</p>

<h1 align="center">Proofcut</h1>

<p align="center"><strong>A documentary studio for Codex that connects every cut to its sources.</strong></p>

<p align="center">
  <a href="#start-a-film">Start a film</a> ·
  <a href="#installation">Install</a> ·
  <a href="#voice-and-artwork">Configure services</a> ·
  <a href="docs/production.md">Production guide</a>
</p>

Give Codex a subject and a running time. Proofcut takes the film through research, writing, narration, shot design, editing, sound and independent review. You get a **1080p film at 24 fps**, a second cut with narration alone, English subtitles, chapters and a record of the sources behind the film.

The **proof** starts with a passage in a source and continues through the review of the finished **cut**. Each assignment records its inputs, who did the work and how the result was checked. If a camera move needs changing, the queue reopens the camera work, the render and the affected reviews. The approved set and lighting can stay in place.

## Start a film

Open this repository in Codex after [installation](#installation). Give it the topic and duration in plain language. Include any required sources, audience, language or limits in the same message. A short brief starts the full [production workflow](MASTER_PROMPT.md). To stop after research or planning, say so in the brief.

Codex keeps the film under `projects/<slug>/`. To resume, give Codex that folder and describe what should change. Keep a backup of the folder. Git ignores productions and their review history.

### Resume a production

Open **Studio.html** in the project folder to see active assignments, past attempts, reviews and approved scene techniques. **STATUS.md** gives a plain-text handover. Inspect progress with `python -m orchestrator resume projects/ice`. Restart the scheduler with `python -m orchestrator run projects/ice` using your project folder. Surviving workers keep their assignments. See [the coordinator guide](docs/orchestrator.md) for dispatch, spending limits and backups.

The director plans the entire film first. Independent approval of that plan unlocks the selected pyramid teams. Each component then passes through planning, execution and review.

### How the queue works

| Stage | What the team checks |
| --- | --- |
| Research and script | Which sources support each claim, where accounts disagree and what remains uncertain |
| Narration | How each recorded section sounds and whether the words fit the timeline |
| Picture | Which spoken cue motivates each shot, what appears on screen and how the cut plays with narration |
| Sound | How the score fits the narrated picture, then how effects fit the scored cut |
| Delivery | Synchronized playback of the exported film, timecoded corrections and a new review after changes |

Python launches each specialist via the local Codex CLI. It tracks process activity, validates outputs and retries recoverable failures. The Studio overview refreshes during production. The host needs access to **Astra 6.3** for creative decisions, writing and independent review, and **Terra 6.1** for execution. Use an authenticated CLI with access to the assigned models. Work that needs an unavailable model or synchronized playback stays pending.

The [technique catalog](docs/technique-coverage.md) covers 276 techniques in 63 groups. The [queue](docs/workflow.md) calls only the teams a scene needs. Each team has a planner, a worker and a separate reviewer.

For films of two minutes or longer, [check the proposed edit](docs/sequence.md) before making the artwork. The queue measures how much time each technique gets and requires an independent screening of the narrated opening before work continues on later shots. The [scene player](docs/sequence.md#playback-and-delivery) lets you jump from a technique to its cue in the movie.

## Installation

Run from the repository root on Linux or macOS with Python 3.11+, Node.js 20+, npm, FFmpeg with libx264 and AAC, and ffprobe.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
npm ci
```

The [cinema renderer](docs/cinema.md) uses the fonts installed by npm. Its 3D path requires Linux, fontconfig and EGL with OpenGL 3.3. Mesa software rendering works. The [standard Three.js renderer](docs/motion.md#threejs-production) uses Chromium with WebGL2. Set `CHROMIUM_PATH` if the browser is outside your system path.

### Start monitored work

Install and sign in to the Codex CLI on this machine. Create the project once. Set any [limits](docs/orchestrator.md#costs-and-recovery) before running. Production can incur charges.

```sh
P=projects/ice
python -m studio init "$P" --topic "Ice at sea" --minutes 12
python -m orchestrator run "$P" --once
python -m orchestrator resume "$P"
```

Omit `--once` to continue through the queue. Python requires a live CLI process, an observed thread and a successful turn before it validates a submission. A manually supplied ID cannot start an assignment. See [interruption handling](docs/orchestrator.md#interruptions-and-revisions) for timeouts, retries and older projects.

### Check the installation offline

```sh
python -m pip check
python -m studio.specialists --check
python -m unittest discover -s tests -v
npm test
```

Tests create temporary project files. No provider keys are needed. Run `python -m studio routes` to inspect model assignments and `python -m studio --help` to see all commands. The [specialist guide](docs/specialists.md#check-codex-dispatch) covers the monitor tests.

## Voice and artwork

Store keys in your environment’s secret manager and make them available to the running process. Keep their values out of prompts, project files and Git.

| Service | Configuration |
| --- | --- |
| Narration | `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey). The `voice` command sends each section and its delivery direction to `gemini-3.8-flash-tts` using the Charon voice. |
| Additional Gemini keys | Add `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` and further numbered secrets as needed. The recorder tries distinct keys in numeric order after the primary key. |
| Artwork | Use the GPT Image tool in Codex. The optional `artwork --generate` command uses `OPENAI_API_KEY` and sends the approved prompts and any reference PNGs. Plain `artwork` lists pending work locally. |
| Music and effects | `find-audio` sends search terms and category to [OpenGameArt](https://opengameart.org/). Record the source and license for each selected track or effect. |

On **HTTP 429**, narration retries the same section with the next key and skips exhausted keys for the rest of that run. Keys belonging to one Google Cloud project share its quota. If every key reaches quota, [resume recording](docs/production.md#3-time-the-script-and-generate-narration) after a reset or after adding a key with available quota. Completed takes are reused.

## Inspect a production

For an existing project, set `P` to its folder. `status` shows stale work and `next` prepares the next handoff for Codex.

```sh
python -m studio status "$P"
python -m studio next "$P"
```

For manual setup, follow [Create a production](docs/production.md#1-create-a-production). New projects use the queue automatically. For older projects, read the [migration steps](docs/workflow.md) before enabling the queue.

After export, look in the project’s `out/` directory.

| File | Contents |
| --- | --- |
| `Film.mp4` | Picture, narration, music and effects |
| `Voice-only.mp4` | Same edit with narration alone |
| `English.srt` and `chapters.txt` | Aligned subtitles and chapter timings |
| `shots.csv`, `music.csv` and `sfx.csv` | Shot and cue records with source information |
| `review-status.json` | Review status for the current cut |

Run `python -m studio verify "$P"` after the [independent screenings](docs/review.md). The verdict applies to the files reviewed. Delivery stays local unless you request publication.

## Check for missed delegations

Run `python -m studio audit "$P"` at any point. It compares all ready work with the launches the coordinator recorded, including assignments omitted from a shot batch. Inspect `in_progress` and `check` alongside the detailed audit file. A ready job may be waiting for a free slot. A successful audit alone cannot establish delivery.

The project keeps a timestamped history in `workflow/delegations.jsonl` and the latest queue snapshot in `workflow/delegation-audit.json`. See [how to investigate a gap](docs/workflow.md#delegation-audit).

## Production guides

- [Coordinator instructions](AGENTS.md) and [specialist handoffs](docs/specialists.md)
- [Scene direction](docs/direction.md), [visual choices](docs/visuals.md) and [technique dependencies](docs/pyramid.md)
- [Artwork and motion](docs/motion.md), [cinema rendering](docs/cinema.md) and [sound](docs/sound.md)
- [Production and export](docs/production.md) and [final review](docs/review.md)

Proofcut draws on [Moh4696’s cinematic skill](https://github.com/Moh4696/cinematic-skill). The [design notes](docs/design-sources.md) credit the visual workflows. The project’s [Codex skills](.agents/skills) ship with the source.

## License

Proofcut is licensed under the [MIT License](LICENSE). See the [design notes](docs/design-sources.md) for third-party credits and license notices.
