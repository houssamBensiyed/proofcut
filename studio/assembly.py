"""Frame-accurate composition of approved inserts. All rectangles use the delivery canvas."""

import subprocess

from . import recipes
from .plan import digest, local, number, read, require, save
from .spotting import checksum


def count(scene):
    return round(24 * scene["end"]) - round(24 * scene["start"])


def check_box(scene, p):
    require(
        isinstance(p, dict) and set(p) == {"first_frame", "end_frame", "box", "z", "opacity"},
        "Specify every placement field",
    )
    start, end = p["first_frame"], p["end_frame"]
    require(
        type(start) is int and type(end) is int and 0 <= start < end <= count(scene),
        "Placement outside the shot",
    )
    require(
        type(p["z"]) is int and p["z"] > 0 and number(p["opacity"]) and 0 < p["opacity"] <= 1,
        "Use positive layer order and opacity up to 1",
    )
    box = p["box"]
    require(
        isinstance(box, list) and len(box) == 4 and all(type(n) is int and n >= 0 for n in box),
        "Specify [x,y,width,height] in pixels",
    )
    x, y, w, h = box
    require(
        w > 0 and h > 0 and x + w <= 1920 and y + h <= 1080, "Layer outside the 1920 by 1080 frame"
    )


def validate_placements(scene, plan):
    order = set()
    for p in [
        *plan.get("assembly", {}).values(),
        *(v["placement"] for v in scene.get("visual_parts", []) if "placement" in v),
    ]:
        check_box(scene, p)
        require(p["z"] not in order, "Give each overlay a distinct z order")
        order.add(p["z"])


def layers(scene, plan):
    result = []
    for key in recipes.layers(scene)[1]:
        token = recipes.token(scene, key)
        p = plan["assembly"][recipes.label(key)]
        result.append({**p, "key": key, "id": token, "file": "shots/" + token + ".mp4"})
    return result


def combined(scene):
    return bool(
        recipes.layers(scene)[1] or any("placement" in v for v in scene.get("visual_parts", []))
    )


def shot_file(scene):
    return "shots/" + scene["id"] + (".assembled" if combined(scene) else "") + ".mp4"


def virtual(scene, layer):
    """The cinema renderer uses a separate recipe namespace for each animated insert."""
    route = recipes.BOOK[layer["key"]]["route"]
    require(route in ("spatial", "motion"), "Choose an animated insert")
    return {
        "id": layer["id"],
        "mode": "3d" if route == "spatial" else "2d",
        "renderer": "cinema",
        "start": 0,
        "end": (layer["end_frame"] - layer["first_frame"]) / 24,
        "disclosure": scene.get("disclosure", ""),
        "owner": scene["id"],
        "technique": layer["key"][1],
    }


def inputs(root, scene, plan):
    sid = scene["id"]
    layers_in = [{**item, "still": False} for item in layers(scene, plan)]
    for part in scene["visual_parts"]:
        if "placement" in part:
            from .assets import layer_index

            layers_in.append(
                {
                    **part["placement"],
                    "file": layer_index(root, sid)[part["id"]]["file"],
                    "still": True,
                }
            )
    base = f"shots/{sid}.mp4"
    ordered = sorted(layers_in, key=lambda p: p["z"])
    sources = {f: checksum(local(root, f)) for f in [base, *(p["file"] for p in ordered)]}
    return base, ordered, digest([sources, ordered, count(scene)])


def verify(root, scene, plan):
    movie = local(root, shot_file(scene))
    _, _, signature = inputs(root, scene, plan)
    require(
        read(root, "shots/" + scene["id"] + ".assembly")
        == {"inputs": signature, "movie": checksum(movie)},
        "Stale assembly. Composite the current approved inputs again.",
    )


def assemble(root, sid):
    from .workflow import Run, playable

    run = Run(root)
    run.run("visuals")
    job = next((j for j in run.ready if j.get("name") == sid + ".assemble"), None)
    require(job, "Assembly must wait for current component approvals. Run next PROJECT.")
    scene = job["inputs"]["scene"]
    plan = job["inputs"]["plan"]
    base, overlays, signature = inputs(root, scene, plan)
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-filter_complex_threads",
        "1",
        "-i",
        str(local(root, base)),
    ]
    graph = [
        "[0:v]setpts=PTS-STARTPTS,fps=24,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1[v0]"
    ]
    for i, p in enumerate(overlays, 1):
        start, end = p["first_frame"], p["end_frame"]
        x, y, w, h = p["box"]
        if p["still"]:
            args.extend(["-loop", "1", "-framerate", "24", "-t", str((end - start) / 24)])
        args.extend(["-i", str(local(root, p["file"]))])
        graph.append(
            f"[{i}:v]fps=24,scale={w}:{h}:force_original_aspect_ratio=decrease,format=rgba,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black@0,colorchannelmixer=aa={p['opacity']},setpts=PTS-STARTPTS+{start}/(24*TB)[p{i}]"
        )
        graph.append(
            f"[v{i - 1}][p{i}]overlay={x}:{y}:eof_action=pass:repeatlast=0:enable='between(n,{start},{end - 1})'[v{i}]"
        )
    movie = local(root, shot_file(scene))
    temp = movie.with_suffix(".partial.mp4")
    args.extend(
        [
            "-filter_complex",
            ";".join(graph),
            "-map",
            f"[v{len(overlays)}]",
            "-an",
            "-frames:v",
            str(count(scene)),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            str(temp),
        ]
    )
    subprocess.run(args, check=True)
    playable(temp, audio=False, frames=count(scene))
    require(inputs(root, scene, plan)[2] == signature, "Assembly inputs changed while rendering")
    temp.replace(movie)
    save(root / f"shots/{sid}.assembly.json", {"inputs": signature, "movie": checksum(movie)})
