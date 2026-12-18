# Verifying the Astra workflow

This report covers the scene ownership change based on `f0ee0637`. Use `git rev-parse HEAD` to record the exact checkout when reproducing it. Test productions use scripted answers, generated speech and fictional sources. No real production has received playback approval from these tests.

## Reproduce the checks

Use an editable [installation](../README.md#installation). The sample requires Chromium with WebGL2, FFmpeg with the flite filter and the five pinned trees. Set `CHROMIUM_PATH` when Chromium is outside `/usr/bin/chromium`. Use a fresh output directory for each run.

```sh
python -m unittest discover -s tests -v
npm test
python -m studio.specialists --check
python -m studio.codex --probe-all --jobs 4
python -m studio library fetch
python -m studio library check
python -m studio library coverage > /tmp/proofcut-coverage.jsonl
P="$(mktemp -d)/vault"
PYTHONPATH=. python tests/astra_sequence.py "$P"
ffprobe -v error -show_streams "$P/out/Picture.mp4"
python -m studio next "$P"
```

The starting revision passed 132 Python tests and five Node tests. Its profile check passed. On the scene ownership branch, 139 Python tests and all five Node tests passed with Python 3.12.14, Node 24.22.3, FFmpeg 7.1.5 and Chromium 156 on Linux. The current suite exercises the new ownership contract, while retaining tests for the research, script, narration, sound, export and host reporting paths. The [profile test](../tests/test_specialists.py) catches a reintroduced role, and the [queue tests](../tests/test_queue.py) exercise stale receipts, model mismatches, missing launches, scoped returns and approval gates in place of the retired per-technique handoffs.

The offline CLI probe accepted 17 explicit requests, 12 for Astra and five for Terra. It made zero model calls. Real dispatch, identity confirmation, the quality of a model’s creative choices and synchronized human or agent viewing remain unverified.

## Inspect the fixture

The [sequence script](../tests/astra_sequence.py) uses [original Three.js code](../tests/fixtures/vault.mjs). It renders a deliberately dim room, returns it for correction and processes four ready shots with two render workers. The narrated H.264/AAC picture is 192 frames at 1920 × 1080 and 24 fps. The queue stops at `picture.review`. The rendered picture had SHA-256 `35a3abfe9060be29379cf47f255a47220b745a7a15d6ef86bf8b2a1bff867da8` in this environment. Encoder, font and browser differences can change this hash.

| Time | Scene and intended result | What to inspect |
| --- | --- | --- |
| 0–2 s | A cart approaches the gate from the left. A leader tracks the door. | Compare the jamb and floor in both takes. The repaired frame must preserve the camera and geometry. |
| 2–4 s | The fictional register identifies gate 07. | Compare the still with `log.png` and verify the time, direction and source label. |
| 4–6 s | An orthographic plan shows the crossing. | Check the route endpoint against the cart and the gate against the room. East stays right. |
| 6–8 s | The room returns and the cart reaches the mark. | Check the stop line, wheel, door and movement at the cut. |

See `identity.json`, `techniques.json`, `visual-lock.json`, `shots.json` and `workflow/tasks/<task>/job.json` inside the output directory. Each take has a manifest, clip, PNG samples and narrated `review.mp4` under `workflow/tasks/<task>/takes/<take>/`. The script prints the take IDs. Preserve these artifacts locally. The script's fixture answers and synthetic agent IDs are unsuitable for a real production.

## Scenario results

| Scenario | Observed behavior and limits |
| --- | --- |
| 1. Vault reconstruction | The sample uses the common room coordinates from the 046 treatment and a 041-style projected leader. The 050 trace was considered and left out. Sampled frames exposed an occluding wall and crowded labels during development. The revised blocking lowers the near wall and separates the leader and title. No live stylistic assessment was performed. |
| 2. Financial collapse | [Cinema test](../tests/test_cinema.py) drives a bar and counter from the same series, 100% to 20%. Decoded frames 15 and 23 hold the endpoint. K32 governs the scale. K15's reverse loop is excluded. This isolated chart has no spoken financial claim. |
| 3. Orthographic map | A07 retrieves K04 and K05. The test uses shared geometry and a projected route. Direct seek to frame 24 matched sequential rendering. The plan is fictional and has no geographic accuracy claim. |
| 4. Clean hold | S02 accepts an empty selection and preserves the source aspect with padding. Tests cover the register and a 4∶3 source. Authentic archive provenance still requires a real source review. |
| 5. Procedural Three.js | The fixture constructs meshes, pivots and lights without an imported model, React or an external render service. No loader playbook was supplied. |
| 6. Assemble four shots | Two concurrent renders feed a single narrated cut with three boundaries and one clock. Inspection of the first and last frames of all four shots showed a stable gate number, left-to-right travel and the final cart over the stop line. The repeating subject is a cart. Human character continuity and real-time listening remain open. |
| 7. Reject weak lighting | The original and corrected takes survive. The mean luma of a central crop of decoded frame 24 changed from 58.33 to 92.07 on the test machine. The test checks a change above five units. A separate test rejects unchanged pixels. Brightness alone cannot establish lighting quality. |
| 8. Shared semantic color | A changed token reissues consuming assignments, leaving unrelated hashes stable. Cinema separately verifies green and red on the encoded frames. A full recolored sequence still needs a visual recheck. |
| 9. Conflicting external workflow | The examples retain 24 fps, the production voice stem and a separate mix. Original guide code is never executed by the library. A live owner’s handling of conflicting instructions remains unverified. |
| 10. Prompt scope | Serialized jobs measured 991 bytes for direction, 7,500 for the first room, 3,373 for the register and 6,373 for the map. The selected originals were 57,861, zero and 54,699 bytes for those three owners. These are file sizes. Actual model reads, token usage and attention remain unmeasured. |

## Earlier failure reports

The observations below describe checks on the new path. Passing the starting suite alone could not establish whether a previous production exhibited these defects.

| Concern | Smallest current check | Remaining judgment |
| --- | --- | --- |
| Late style routing | Inspect the room job before its first render. It contains scopes, exclusions, hashes and originals. | A dedicated low-poly treatment comparison is outstanding. |
| Insert identity drift | Compare `set.json`, route tokens and the two room assignments. | Character and font recurrence in a real insert are untested. |
| Ignored Cinema inputs | `test_decoded_palette_motion_and_chart_endpoint` samples color channels and the bar edge. | Only the tested layout and properties are covered. |
| Stale secondary components | Edit an input in `test_ready_graph_independent_and_scoped` or the recipe in `test_native_cinema_owns_the_registered_pixels`. The dependent work reopens. | Custom code must declare every additional input. |
| Vacuous plan | `test_timing_and_capability_errors_are_early` rejects a placeholder reason. | Assessing a fluent but meaningless brief stays with Astra. |
| Narration offsets and overlap | Positive overruns and negative offsets block direction. A recorded overlap requires explicit direction. Its local samples match the full mix. | Check intelligibility with real speech. |
| Stale artwork or repair | Reject the shared door reference, alter a palette token, or change an owner correction in the queue tests. The affected assignment changes. | A newly generated artwork edit needs inspection. |
| Proof substituted for screening | Missing playback fields block scene and master decisions even with files present. | Software cannot attest to actual listening or viewing. |
| Silent wipe failure | Tests reject unsupported Cinema text wipes, nested 3D wipes and inter-clip wipes. The measured chart exercises a supported wipe. | Custom renderer behavior needs its own checks. |

## Catalog coverage

Both a fresh download and an offline check verified 1,063 pinned files. All 42 technical and 12 style candidates have a scoped editorial rationale based on the relevant guide sections. A reviewed link describes applicability. It does not certify a rendered combination. Of 13,072 pairs, 70 are reviewed including four exclusions, 563 are proposed and 12,439 remain unreviewed. The [catalog tests](../tests/test_catalog_routing.py) check the inventory, distinct originals, bidirectional lookup, candidate counts, cache corruption and missing references.

Brand intake and broad direction belong with the film identity. Presenter inserts, reference matching, Remotion, loops, model comparisons, publication promotions, repository walkthroughs and 3D title treatments each require their actual use case. A vertical export guide only applies to a separately commissioned vertical edition. Use `library list` to find project and delivery resources outside technique shortlists. Check underlying assets and rights separately.
