"""Build disposable input files for the queue, timing, and media tests."""

from studio.plan import save


def choice(category, technique, cue, at):
    return {
        "category": category,
        "technique": technique,
        "cue": cue,
        "at": at,
        "why": f"Test {technique} at {at} seconds",
        "how": f"Mark the cue for {cue}",
    }


def write_project(root):
    # The tests exercise all three shot types, two chapter boundaries and a score crossfade.
    sections = [
        ("Opening ticket cue, focus change, closing question.", "3D reconstructions"),
        ("Route start, midpoint marker, route end.", "Route animation"),
        ("A ticket records a purchase. Compare another record.", "Evidence comparison"),
    ]
    choices = [
        [
            choice("01", "3D reconstructions", "Opening", 0),
            choice("02", "Rack focus", "focus change", 3.25),
            choice("07", "Unanswered questions", "closing question", 7),
        ],
        [
            choice("10", "Match cut", "Route start", 10),
            choice("04", "Route animation", "midpoint marker", 14),
            choice("08", "Question cards", "route end", 17.6),
        ],
        [
            choice("05", "Evidence comparison", "A ticket records a purchase", 20),
            choice("07", "Gradual revelation", "Compare", 27.5),
            choice("12", "Silence", "another record", 29),
        ],
    ]
    film = {
        "title": "Timing fixture",
        "audience": "Test viewers",
        "target_seconds": 30,
        "fps": 24,
        "illustration_style": "Flat color",
        "sections": [],
    }
    scenes, shots = [], []
    for index, (text, technique) in enumerate(sections):
        start = index * 10
        timing = {"start": start, "end": start + 10}
        section_id = f"S{index + 1:02}"
        shot_id = f"V{index + 1:02}"
        section = {
            **timing,
            "id": section_id,
            "text": text,
            "direction": f"Pause after the first cue in {section_id}",
            "tone": "investigation" if index == 1 else "neutral",
            "intensity": "low",
            "evidence": "Synthetic test input",
        }
        if index in (0, 2):
            section["chapter"] = f"Chapter {section_id}"
        film["sections"].append(section)
        scenes.append(
            {
                **timing,
                "id": shot_id,
                "section": section_id,
                "mode": "3d" if index == 0 else "2d",
                "technique": technique,
                "choices": choices[index],
                "alternative": {"category": "06", "technique": "Landscape", "why": "No cue marker"},
                "disclosure": "Illustrative reconstruction",
                "icons": [],
                "narrative": f"Introduce {section_id}",
                "information": text,
                "emotion": "Curiosity",
                "why": f"Time the {technique} cues",
                "movement": "Move the marker right",
                "incoming": f"Start at {start}",
                "outgoing": f"Hold until {start + 10}",
                "source_plan": "Generated test geometry",
                "acceptance": f"Check {shot_id} at the last frame",
            }
        )
        shots.append(
            {
                "id": shot_id,
                "file": f"shots/{shot_id}.mp4",
                "offset": 0,
                "source": "Test renderer",
                "license": "Original",
                "review": "",
            }
        )
    scenes[0]["spatial"] = {
        "depth_reason": "Test occlusion",
        "geometry": "Unit box",
        "materials": "Matte grey",
        "blocking": "At the origin",
        "lighting": "One point light",
        "camera": "Look down the Z axis",
    }
    scenes[1]["icons"] = [{"subject": "Marker", "purpose": "Track the endpoint"}]
    save(root / "film.json", film)
    save(root / "techniques.json", scenes)
    save(root / "shots.json", shots)
    save(root / "style.json", {"colors": {"paper": "#ffffff", "ink": "#111111"}, "type": {}})
    save(
        root / "shots/V01.scene.json",
        {
            "materials": {"grey": {"color": "#888888"}},
            "objects": [
                {
                    "name": "Box",
                    "shape": "box",
                    "size": [1, 1, 1],
                    "position": [0, 0, 0],
                    "material": "grey",
                }
            ],
        },
    )
    save(
        root / "shots/V01.camera.json",
        {
            "keys": [
                {
                    "frame": 0,
                    "position": [0, 0, 3],
                    "look": [0, 0, 0],
                    "fov": 35,
                    "focus": 3,
                    "aperture": 0.01,
                    "maxblur": 0.006,
                }
            ],
        },
    )
    save(
        root / "shots/V01.lights.json",
        {
            "exposure": 1,
            "lights": [
                {"type": "point", "color": "#ffffff", "intensity": 2, "position": [1, 2, 3]}
            ],
        },
    )
    save(
        root / "shots/V03.frame.json",
        {
            "background": "paper",
            "layers": [{"id": "line", "rule": [200, 5], "color": "ink", "xy": [320, 450]}],
        },
    )
    save(
        root / "shots/V03.motion.json", {"tracks": {"line": [{"frame": 0}, {"frame": 12, "dx": 8}]}}
    )

    source = {"offset": 0, "source": "", "license": "", "review": ""}
    score = {**source, "energy": "low", "instrumentation": "piano"}
    save(
        root / "music.json",
        [
            {
                **score,
                "id": "M01",
                "start": 0,
                "end": 19,
                "file": "audio/question.wav",
                "category": "mystery",
                "why": "Opening cue",
                "search": "felt piano",
            },
            {
                **score,
                "id": "M02",
                "start": 18,
                "end": 29,
                "file": "audio/answer.wav",
                "category": "reflection",
                "why": "Closing cue",
                "search": "ambient piano",
            },
            {"id": "M03", "start": 29, "end": 30, "category": "rest", "why": "Final beat"},
        ],
    )
    save(
        root / "sfx.json",
        [
            {
                **source,
                "id": "F01",
                "start": 2.5,
                "end": 3.25,
                "file": "audio/ticket.wav",
                "music": "M01",
                "category": "paper",
                "why": "Cue the focus change",
                "search": "paper rustle",
            },
        ],
    )
