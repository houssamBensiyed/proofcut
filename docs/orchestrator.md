# Running a production

The project folder remembers every assignment, attempt and decision. Open **Studio.html** in that folder to inspect the current work. Select a job to follow its prerequisites and see the evidence and corrections. **STATUS.md** is a readable handover. Both are generated views. The Overview reloads every five seconds during a run. Use `resume` to refresh the snapshot from another terminal.

## Who decides what happens next

ProofCut validates the files and dependencies through the existing production queue. Python stores launches, revisions, outputs, limits and open provider requests in SQLite. Python owns each local Codex process and observes its event stream. A new conversation can recover the production using the project folder alone.

1. Research, script and recorded narration each pass their own review.
2. One scene director listens to the approved narration and directs **the entire film**. The director chooses scenes, timed pyramid techniques, layers, artwork and production requirements. Generating the dependency forms is planning work. It releases no scene builders.
3. A different agent reviews the full plan and each proposed scene. Returned changes go back to the director. The finishing editor processes the review. Only current approval unlocks the selected teams.
4. Each required component gets its own plan, build and independent inspection. An integrated review checks the actual result in the shot. Branches depend on the approved treatment. A prop does not automatically become a job.
5. For longer films the [opening review](sequence.md) holds the later shots. Picture, music, effects and final playback follow. The delivery command checks the current approved exports.

## Coordinator loop

Run from an editable checkout on Linux or macOS with a local filesystem, the authenticated Codex CLI on PATH and access to the pinned models. Use a trusted checkout and project. The worker runs with the workspace-write sandbox. Your CLI configuration must allow the tools your production needs, including any required playback and provider access. Check these capabilities before spending money.

```sh
P=projects/ice
python -m studio init "$P" --topic "Ice at sea" --minutes 12
python -m orchestrator run "$P" --idle-timeout 900 --retries 1
```

Run `init` only for a new project. The foreground scheduler dispatches independent work up to the configured parallel limit. Use `run "$P" --once` to process a single assignment including its retries, or to reconcile work already in flight without starting unrelated jobs. Run `resume "$P"` in another terminal to inspect progress without launching agents. `audit "$P"` exits nonzero for unresolved checks and provider requests. Require `delivery "$P"` for final acceptance.

Each reservation gets a separate monitor and a fresh `codex exec --json` process. The monitor captures the PID, binds the first thread ID from its private pipe and writes `orchestration/jobs/NUMBER/identity.json`. An ordinary worker fills its numbered answer and outputs. An external reviewer copies the identity into the assigned review form. Only a completed turn, a zero exit and the existing file, dependency and review checks can advance a job. Manual `claim`, `start` and `studio launched` no longer authorize a launch.

The board and CLI show the attempt, process, heartbeat, last activity, completed CLI items, changed tracked files and exit code. Time values in the JSON are Unix seconds. The monitor samples the numbered answer and declared outputs. An item can be a command or message, and a changed file may be incomplete. Neither measures percent complete. No prompts, event bodies or command output are copied into the progress table. The model field remains a request. This is local process supervision inside a trusted workspace. It cannot authenticate a malicious writer with access to the database or prove that a reviewer perceived a movie.

## Interruptions and revisions

- A monitor checks the child and writes a heartbeat roughly every three seconds. The default inactivity timeout is 900 seconds between lifecycle events, tool activity or tracked file changes. Messages alone cannot keep a job alive. Increase it for long silent renders. On timeout the monitor stops its own process group. The scheduler never kills by a stored PID.
- Restart with the same `run` command after a scheduler interruption. Monitors run in separate sessions and hold inherited per-assignment locks. A restart collects clean exits and retries failed processes or rejected submissions in fresh numbered folders. The default is one automatic retry. Set `--retries 0` to disable retries or choose up to five. Preserve the whole project between runs.
- An old heartbeat, a foreign host or an orphan process group means `unknown`. An active pre-upgrade job is `unverified`. A missing monitor with no remaining writer is `interrupted`. An `exited` worker still needs validation. Check `blocked` jobs for exhausted attempts, changed dependencies or previous media requests. Never start another copy when a writer might survive.
- After checking the local host and any prior side effects, use `python -m orchestrator release "$P" 7 "reason"` for a stopped assignment that is safe to reissue, then run the scheduler. A changed external review or command requires reconciliation of the original files before continuing. Prior submitted work and earlier attempts remain in the project.
- For a missing worker decision use `clarify "$P" 7 "question"`. For a technical failure use `fail "$P" 7 "cause and remedy tried"`. After two worker failures the queue calls for a recovery plan. Creative revisions go through the assigned review. Earlier approved work remains reusable when its inputs still match.
- The project keeps earlier submitted files under the numbered output folders. A prior production can be imported by running `resume` on a queued project. Use `python -m studio enable "$P"` once for an older project without a queue. Import preserves known history. It cannot reconstruct lost media, missing launches or independent screenings.
- A provider request is recorded before sending narration or generating art. An interrupted request remains open. Check the provider and local file before resolving it with `resolve "$P" 3 saved "evidence"`, `declined` or `retry-authorized`. Use the **request number**, which can differ from the assignment number. Resolution records the finding. It never sends a request.

## Costs and recovery

```sh
python -m orchestrator limits "$P" --parallel 3 --launches 120 --paid 20
python -m orchestrator delivery "$P"
```

Limits are optional. The default is three simultaneous reservations or launches. Other limits default to unlimited. Use -1 to remove an optional limit. The monitor records input and output tokens from completed CLI turns when provided. Cached input and reasoning counts are already included. Manual usage entries apply only to legacy jobs. The optional token limit checks reported totals before the next launch. It cannot meter an agent in progress. A paid operation is one narration section or image request, including quota fallback. External tools and host billing are outside this count.

Each state change commits locally. The project keeps a recent database checkpoint and a readable event history. Run backups while idle. A checkpoint on the same disk cannot recover a lost machine.

```sh
python -m orchestrator backup "$P" ../ice.zip
python -m orchestrator restore projects/ice-restored ../ice.zip
```

Restore uses a new directory. If the local database is damaged, stop other writers and run `python -m orchestrator recover "$P"` to recover the last saved checkpoint. Damaged files remain in a separate folder. Check the board against the host before resuming. Keep API keys outside the project. Archives include private production files and omit hidden files, key files, symlinks, nested ZIPs and local dependency folders. Save a copy somewhere durable before retiring a workspace.
