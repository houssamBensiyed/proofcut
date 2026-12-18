# Dispatch a queue assignment

Run `python -m studio next "$P"` and dispatch only ready entries. A scene's owner stays responsible for all its visual methods, even for mixed media. See [Astra direction](astra.md). Research, voice, music, effects and export retain their own assignments. Every Terra support task needs its direct plan receipt and original evidence for each requested field.

## Record the dispatch

After a successful launch, send the specialist the identity returned by the host and any explicit model confirmation. A host that returns only a task name provides enough information to proceed. No user override is needed.

In `answer.json`, scene reviews and final reviews, keep the assigned role and add both source fields inside `agent`. For example, if the host returns only `/root/production_director_0123456789ab` after accepting a request for Astra, the specialist records

```json
{
  "agent": {
    "role": "production_director",
    "context": "/root/production_director_0123456789ab",
    "context_source": "task_name",
    "model": "gpt-6.3-astra",
    "model_source": "requested"
  }
}
```

- Prefer the host’s `agent_id` and set `context_source` to `host_id`. Otherwise copy the name returned by `spawn_agent` or listed by `list_agents` and set `context_source` to `task_name`. Keep the entire canonical path when supplied, including parents such as `/root/editor/researcher_a1b2c3d4e5f6`. Never infer an identity from the proposed request label or construct a path.
- Record the explicitly requested model. Set `model_source` to `requested` unless the host explicitly confirms the running model, in which case use `confirmed`. Model availability and a successful launch alone do not confirm it.
- Leave the assignment pending on a failed launch, a missing identity, a reported model or role mismatch, or missing required playback. Never reuse a context across roles.

The queue validates the role and model, checks the returned task name against the current assignment on submission and keeps the source fields in the receipt. Existing three-field records remain readable as declarations without confirmation. Local Python cannot authenticate a remote model or establish that someone watched a movie.

## Check Codex dispatch

From an editable checkout with a Codex CLI that provides `debug prompt-input`, run either command.

```sh
python -m studio.codex --probe astra_scene
python -m studio.codex --probe-all --jobs 4
```

The check first inspects the host's `spawn_agent` tool without injecting a role. The name count describes only names visible in that tool schema. A count of zero is possible even when explicit dispatch works. For each selected role the check compares the TOML, route and generated instructions, checks the request fields against the host signature, then passes the handoff through the CLI's prompt builder. Only aggregate counts are printed. The 17 active profiles should produce 12 Astra and five Terra requests. The probe makes zero model calls. Model access, actual execution and playback still need live confirmation.

For a live run, use a Codex host with the requested models and a shared checkout.

1. Run `python -m studio next "$P"`. Give the host's `spawn_agent` tool the exact `spawn` object for one ready entry. The fresh agent reads its own profile instructions and job from disk. This works without a native role selector. After clearance, `dispatch` also groups the same requests in `spawns`, parallel to `briefs`. Dispatch each job once.
2. [Record the dispatch](#record-the-dispatch). On resume, compare an existing answer with the original dispatch or the host’s agent list. Submit a matching, complete answer once. If the host still lists the same specialist for an unfinished assignment, send it the refreshed handoff and its returned identity. For a worker retry, use the new launch from `next`.
3. The specialist writes its assigned files and fills the existing form. Keep an empty `checks` object empty. Record item observations under `items`. The coordinator runs `complete` with the current task hash, then repeats `next`. A command without a task hash uses its own form and command.
4. On technical failure use `fail` and read the current instructions. Keep visual work with its Astra role.

## Lock render settings

Register the actual rendered scene with [take](astra.md#build-and-inspect-a-take). Keep the declared inputs and command with the clip. Recheck all dependent media after a revision.

## Maintain the catalog

Edit the two visual profiles in `.codex/agents` and keep the role list in `studio/routing.py` synchronized. Use `python -m studio.specialists --write` to refresh the human-readable index. The checker rejects unexpected profiles, missing guides in the manifest, changed notices and inconsistent counts. Run `python -m studio library check` to verify downloaded files.
