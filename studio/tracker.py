"""Offline player showing only techniques selected in the project timeline."""

import argparse
import json
from html import escape
from importlib.resources import files
from pathlib import Path
from urllib.parse import quote

from . import recipes
from .plan import film, local, number, read, require, rows
from .spotting import checksum


def timeline(scenes, labels=None):
    labels = labels or {}
    result = []
    for i, s in enumerate(scenes, 1):
        row = labels.get(s["id"], {})
        cues = sorted(s["choices"], key=lambda c: c["at"])
        require(cues, "Missing technique cue")
        require(
            all(number(c["at"]) and s["start"] <= c["at"] < s["end"] for c in cues),
            "Cue outside scene",
        )
        host, _ = recipes.layers(s)
        moments = row.get("moments", [])
        previous = s["start"] - 1
        for m in moments:
            t = m["start"]
            require(
                number(t)
                and s["start"] <= t < s["end"]
                and t > previous
                and isinstance(m["label"], str)
                and m["label"].strip(),
                "Invalid screen cue",
            )
            previous = t
        require(not moments or moments[0]["start"] == s["start"], "Missing opening label")
        result.append(
            {
                "id": s["id"],
                "start": s["start"],
                "end": s["end"],
                "name": row.get("title") or s.get("screen_title") or f"Scene {i}",
                "primary": host[1],
                "moments": moments,
                "cues": [
                    {"at": c["at"], "cue": c["cue"], "technique": c["technique"]} for c in cues
                ],
            }
        )
    return result


def build(root, movie="Film.mp4", *, labels=None, records=None):
    """Allow inspection of an unfinished cut without writing any approval or launch."""
    require(Path(movie).name == movie and movie.lower().endswith(".mp4"), "Use an MP4 in out/")
    clip = local(root, "out/" + movie)
    require(clip.is_file(), "Movie missing")
    story = film(root)
    scenes = read(root, "techniques")
    rows(scenes, story["target_seconds"], contiguous=True, frame_grid=True)
    labels = labels or {}
    if labels:
        require(labels["sha256"] == checksum(clip), "Screen labels belong to a different movie")
        require(set(labels["scenes"]) == {s["id"] for s in scenes}, "Check scene labels")
    if records:
        require(
            Path(records).name == records
            and records.endswith(".html")
            and local(root, "out/" + records).is_file(),
            "Use a local HTML record",
        )
    poster = "Poster.jpg" if local(root, "out/Poster.jpg").is_file() else ""
    template = files("studio").joinpath("tracker.html").read_text(encoding="utf8")
    data = json.dumps(
        {
            "title": story["title"],
            "poster": poster,
            "records": quote(records, safe="") if records else "",
            "scenes": timeline(scenes, labels.get("scenes")),
        },
        ensure_ascii=False,
        allow_nan=False,
    ).replace("<", "\\u003c")
    page = local(root, "out/Tracker.html")
    page.write_text(
        template.replace("@@VIDEO@@", escape(quote(movie, safe=""))).replace("@@DATA@@", data),
        encoding="utf8",
    )
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--movie", default="Film.mp4")
    parser.add_argument("--records")
    parser.add_argument("--labels", type=Path, help="Optional movie-bound scene names and markers")
    args = parser.parse_args()
    extra = json.loads(args.labels.read_text(encoding="utf8")) if args.labels else None
    print(build(args.project, args.movie, labels=extra, records=args.records))
