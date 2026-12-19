# Check the film before scaling production

Use the queue for production. The coordinator can inspect a work in progress, but only the current delivery manifest identifies reviewed masters.

## Before spending on narration or artwork

Check that the assigned reviewers can actually play a moving clip and hear its soundtrack together. If the environment only exposes individual images and audio snippets, stop before paid production and report the limitation. A browser player lets a human review a file. Its existence cannot certify an agent's perception.

For queued documentaries of 120 seconds or more, each new script section needs a visual lead before script submission. For example, after verifying a page in the research ledger, the writer might include this object in a section.

```json
{
  "visual_lead": {
    "subject": "The two entries in the Canadian progress report",
    "reference": "Stacey, p. 511",
    "action": "Follow the dates of the lake model, then isolate the passage about laboratory work."
  }
}
```

Copy a real locator from research.md. The check confirms the locator is present and that sections do not repeat an identical action. The script reviewer checks the passage, whether the action can actually be shown, and whether the account deserves that emphasis. An earlier script and its voice takes can remain cached during a visual replan.

## Before filling the implementation trees

Start with the strongest available source for each turn in the story. A photograph of a lake can establish place. An extract from a report can show what the investigators actually claimed. A disclosed physical reconstruction can explain scale when a source supplies the dimensions. A diagram is useful when its geometry or a measurement is itself the evidence. Repeating a label, a camera move on a card or a symbolic silhouette rarely shows the event.

Choose primary shots and real insert layers in techniques.json. Give each shot a short, human-readable `screen_title` for playback. Keep research IDs, filenames and directions in the underlying source and build fields. Cut at changes in time, place, discovery or action. A narration section may contain several shots.

Run `python -m studio coverage PROJECT` as soon as the timeline is drafted. It reports runtime by primary technique, mode, the longest continuous graphics run, and cue times. It counts each shot once. Adding an effect, an unused technique or a small photo to a graphic leaves its primary runtime unchanged.

The following defaults are editorial safeguards for queued films of at least two minutes. They are adjustable in studio/coverage.py.

- Return a proposal if 2D graphics lead at least 80% of screen time. This includes category 04 and other 2D motion, type or layout routes. Only when the user explicitly requests that format, pass their exact preference to `init --visual-constraint`. The report still flags concentration for review.
- Flag a continuous graphics run of at least 90 seconds, four or more shots with at least 80% of runtime in a single repeated duration, or one named cue in every shot. These are review prompts. Preserve intentional long takes and motivated repetition.
- The independent director reviewer must fill `sequence.evidence`, `sequence.repetition` and `sequence.transition` in review.json. Cite real shot IDs in each distinct answer. Identify what a viewer learns from the evidence, examine the most repetitive stretch and compare both sides of a cut. Return weak direction through the affected scene rows with a fix and retest. Counting techniques cannot establish creative quality.

## Review an opening in motion

After direction approval, the queue releases the opening through the first whole shot ending at or after 30 seconds, including at least two shots. The window can be longer to preserve a cut. Only after these shots pass their own reviews will the queue request `python -m studio pilot PROJECT`. The finishing editor combines the registered clips, approved narration and any directed speech into out/Pilot.mp4. Inspect that file in sync. Open out/Pilot.mp4 in a player with audio enabled.

The independent pilot reviewer must report timecoded observations, visible evidence, a meaningful change and how the edit relates to the spoken words. Reject an interchangeable sequence of cards even if it matches the plan. Route treatment problems to scene.plan. Technical faults can return to the named render or clip task. A changed source or pilot invalidates its review. Pending or rejected playback leaves the rest of the production queue blocked.

## Keep the job record small

Run `python -m studio next PROJECT --compact`. It prints counts and retains the complete, current list in workflow/next.json. Read the matching spawn objects locally. Record each launch in the delegation log. Give a specialist only its inputs, corrections and relevant recipe. Reuse current receipts. A catalog is a reference index, not a list of agents to launch. Do not flood the conversation with full handoff files. This option reduces repeated prompt content. It cannot meter model usage or set a billing cap.

## Playback and delivery

`python -m studio.tracker PROJECT --movie Film.mp4` builds out/Tracker.html beside the selected movie. The player shows primary treatments actually selected in the plan and links each choice to its recorded spoken cue. The optional `--records Records.html` links to a separate local production report. To document visible moments, pass `--labels FILE` with the movie's SHA-256 in `sha256` and a `scenes` object keyed by every shot ID. Each entry contains a readable `title` and optionally sorted `moments` with absolute `start` seconds and a `label`, starting at the shot boundary. This file documents a specific edit. The player makes no approval decision.

After all reviews, run `python -m studio verify PROJECT` and `python -m studio delivery PROJECT`. The latter checks the current export, verdict and delegation audit and reports the two master paths and fingerprints. If blocked, report the specific pending check. Do not package an independent encode, a proof or a pilot as the finished film. Keep release checks for rights, factual accuracy and captions separate.
