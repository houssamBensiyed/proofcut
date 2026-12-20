# Running a production

The project folder remembers every assignment, attempt and decision. Open **Studio.html** in that folder to inspect the current work. Select a job to follow its prerequisites and see the evidence and corrections. **STATUS.md** is a readable handover. Both are generated views. Reload after the next coordinator command.

## Who decides what happens next

ProofCut validates the files and dependencies through the existing production queue. Python stores launches, revisions, outputs, limits and open provider requests in SQLite. Codex launches the agents that Python selects. A new conversation can recover the production using the project folder alone.

1. Research, script and recorded narration each pass their own review.
2. One scene director listens to the approved narration and directs **the entire film**. The director chooses scenes, timed pyramid techniques, layers, artwork and production requirements. Generating the dependency forms is planning work. It releases no scene builders.
3. A different agent reviews the full plan and each proposed scene. Returned changes go back to the director. The finishing editor processes the review. Only current approval unlocks the selected teams.
4. Each required component gets its own plan, build and independent inspection. An integrated review checks the actual result in the shot. Branches depend on the approved treatment. A prop does not automatically become a job.
5. For longer films the [opening review](sequence.md) holds the later shots. Picture, music, effects and final playback follow. The delivery command checks the current approved exports.

## Coordinator loop

Run from an installed checkout on Linux or macOS with a local project directory. Keep the complete directory together.

```sh
P=projects/ice
python -m studio init "$P" --topic "Ice at sea" --minutes 12
python -m orchestrator resume "$P"
python -m orchestrator claim "$P"
```

A claim reserves one ready assignment and returns its number and one host request. To choose a particular ready number, use `claim "$P" 7`. Pass the returned `spawn` object unchanged to the host's agent tool. Record the actual launch immediately. Use the assignment number from the claim. The following example assumes the host returned an ID in HOST_ID and the claim returned 7.

```sh
python -m orchestrator start "$P" 7 "$HOST_ID"
```

If the host provides only a full task name, use `start "$P" 7 "$FULL_TASK_PATH" --source task_name`. Never infer it from the launch request. Each launch needs its own context. Confirm the start before the worker runs an operation that requires an active assignment. The host alone can attest to model identity. Python records the model as requested.

The agent reads its own numbered folder in orchestration/jobs, fills answer.json and produces only the assigned files. Python attaches the launch identity and approved plan during submission. An external command or review uses its own output file and the actual host identity on any external review form. It still gets a number. After the agent returns, submit that number.

```sh
python -m orchestrator submit "$P" 7
python -m orchestrator audit "$P"
```

Repeat claim, launch, start and submit until delivery. Claim multiple independent jobs individually up to the configured parallel limit. Only a claim returns a dispatch request. The ready list is a short preview. An empty ready list with running work means wait for the assigned agent. Never recreate a running assignment after context loss. Check its host status and numbered folder. Submit the existing output once it is complete. A failed validation keeps the same assignment open.

## Interruptions and revisions

- Use `resume` after interruptions. It rechecks current work, picks up validated submissions and retains in-flight reservations. Compare the open numbers with the actual host. Use `release "$P" 7 "reason"` only after checking that the agent will no longer write and another launch is safe. A released assignment stays in history.
- For a missing worker decision use `clarify "$P" 7 "question"`. For a technical failure use `fail "$P" 7 "cause and remedy tried"`. After two worker failures the queue calls for a recovery plan. Creative revisions go through the assigned review. Earlier approved work remains reusable when its inputs still match.
- The project keeps earlier submitted files under the numbered output folders. A prior production can be imported by running `resume` on a queued project. Use `python -m studio enable "$P"` once for an older project without a queue. Import preserves known history. It cannot reconstruct lost media, missing launches or independent screenings.
- A provider request is recorded before sending narration or generating art. An interrupted request remains open. Check the provider and local file before resolving it with `resolve "$P" 3 saved "evidence"`, `declined` or `retry-authorized`. Use the **request number**, which can differ from the assignment number. Resolution records the finding. It never sends a request.

## Costs and recovery

```sh
python -m orchestrator limits "$P" --parallel 3 --launches 120 --paid 20
python -m orchestrator usage "$P" 7 2400
python -m orchestrator delivery "$P"
```

Limits are optional. The default is three simultaneous reservations or launches. Other limits default to unlimited. Use -1 to remove an optional limit. The usage example records a host-reported total of 2,400 tokens for assignment 7. Repeating the command replaces that total. The optional token limit checks reported totals before the next launch. It cannot meter an agent in progress. A paid operation is one narration section or image request, including quota fallback. External tools and host billing are outside this count.

Each state change commits locally. The project keeps a recent database checkpoint and a readable event history. Run backups while idle. A checkpoint on the same disk cannot recover a lost machine.

```sh
python -m orchestrator backup "$P" ../ice.zip
python -m orchestrator restore projects/ice-restored ../ice.zip
```

Restore uses a new directory. If the local database is damaged, stop other writers and run `python -m orchestrator recover "$P"` to recover the last saved checkpoint. Damaged files remain in a separate folder. Check the board against the host before resuming. Keep API keys outside the project. Archives include private production files and omit hidden files, key files, symlinks, nested ZIPs and local dependency folders. Save a copy somewhere durable before retiring a workspace.
