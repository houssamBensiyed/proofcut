"""Animate layered editorial frames or a measured map route."""

import argparse
import itertools
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .assets import cached, jobs
from .plan import digest, local, locked, read, require, save
from .spotting import checksum

SIZE = (1920, 1080)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def trace(points, progress):
    """Move at a consistent path speed regardless of the density of control points."""
    distances = [math.dist(a, b) for a, b in itertools.pairwise(points)]
    require(distances and min(distances) > 0, "Use two or more distinct route points")
    remaining = sum(distances) * min(1, max(0, progress))
    result = [tuple(points[0])]
    for j, distance in enumerate(distances):
        a, b = points[j : j + 2]
        if remaining <= distance:
            result.append(tuple(round(x + (y - x) * remaining / distance) for x, y in zip(a, b)))
            break
        result.append(tuple(b))
        remaining -= distance
    return result


def route_icon(root, scene, recipe):
    """A registered background is stationary. Only a cutout follows the path."""
    from . import art_direction, workflow

    if workflow.enabled(root):
        names = {
            p["id"]
            for p in art_direction.images(scene)
            if "layer" not in p and "placement" not in p and p["canvas"] == "cutout"
        }
        if not names:
            return None
        wanted = [
            job
            for job in jobs(root, scene["id"])
            if any(b["name"] in names for b in job["bindings"])
        ]
    else:
        wanted = jobs(root, scene["id"])
    require(len(wanted) <= 1, "Author a custom shot for multiple symbols")
    if wanted:
        require(cached(root, wanted[0]), "Resolve the requested icon first")
        require(wanted[0]["file"] != recipe["plate"], "Use a separate icon and map plate")
        return wanted[0]["file"]


def standard_signature(root, scene):
    """Bind native motion to its actual layer, font, plate and renderer inputs."""
    from PIL import __version__ as pillow

    from .assets import layer_index

    sid = scene["id"]
    base = "shots/" + sid
    recipe = read(root, base + ".motion")
    require("standard" in scene.get("renderers", ["standard"]), "Standard outside assignment")
    require(not {"wipe", "wipes"}.intersection(recipe), "Use wipe on layer tracks only")
    require(
        scene.get("renderer", "standard") == recipe.get("renderer", "standard") == "standard",
        "Renderer differs from approved direction",
    )
    files = {base + ".motion.json"}
    bindings = {}
    if "tracks" in recipe:
        frame = read(root, base + ".frame")
        style = read(root, "style")
        files.update([base + ".frame.json", "style.json"])
        if "plate" in frame:
            files.add(frame["plate"])
        names = {layer["art"] for layer in frame["layers"] if "art" in layer}
        if names:
            index = layer_index(root, sid)
            for name in names:
                require(
                    name in index and not index[name]["reference_only"], f"Missing layer {name}"
                )
                bindings[name] = index[name]
                files.add(index[name]["file"])
        for layer in frame["layers"]:
            if "text" in layer:
                files.add(style["type"][layer["type"]]["font"])
    else:
        files.update([recipe["plate"], recipe["font"]])
        icon = route_icon(root, scene, recipe)
        if icon:
            files.add(icon)
    return digest(
        {
            "shot": [sid, scene["start"], scene["end"]],
            "files": {name: checksum(local(root, name)) for name in files},
            "bindings": bindings,
            "runtime": [
                pillow,
                checksum(Path(__file__)),
                checksum(Path(__file__).with_name("layers.py")),
            ],
        }
    )


def render(root, scene_id):
    locked(root, "techniques")
    from .workflow import render_ready

    render_ready(root, scene_id)
    scene = next(
        (s for s in read(root, "techniques") if s["id"] == scene_id and s["mode"] == "2d"), None
    )
    require(scene, "Choose a 2d shot from the approved timeline")
    recipe = read(root, "shots/" + scene_id + ".motion")
    frames = round(scene["end"] * 24) - round(scene["start"] * 24)
    if recipe.get("renderer") == "cinema":
        from .cinema.engine import render as cinema_render

        return cinema_render(root, scene)
    from .three import fresh

    signature = standard_signature(root, scene)
    if fresh(root, scene_id, signature):
        return
    _render_standard(root, scene, recipe, frames)
    require(standard_signature(root, scene) == signature, "Render inputs changed during encoding")
    clip = local(root, f"shots/{scene_id}.mp4")
    save(
        clip.with_suffix(".render.json"),
        {"renderer": "standard", "signature": signature, "frames": frames, "clip": checksum(clip)},
    )


def _render_standard(root, scene, recipe, frames):
    scene_id = scene["id"]
    if "tracks" in recipe:
        from .layers import render_layers

        return render_layers(
            root, scene_id, read(root, "shots/" + scene_id + ".frame"), recipe, frames
        )
    start, end = recipe["reveal"]
    require(0 <= start < end <= (frames - 1) / 24, "Leave time for the route to finish")
    with Image.open(local(root, recipe["plate"])) as im:
        require(
            im.width * 9 == im.height * 16 and im.width >= 1920,
            "Use a 16:9 plate at 1080p or better",
        )
        plate = im.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
    route = recipe["points"]
    require(all(0 <= x < 1920 and 0 <= y < 1080 for x, y in route), "Route outside frame")
    trace(route, 0)
    icon = None
    icon_file = route_icon(root, scene, recipe)
    if icon_file:
        with Image.open(local(root, icon_file)) as im:
            icon = im.convert("RGBA")
            icon.thumbnail((144, 144), Image.Resampling.LANCZOS)
    font = ImageFont.truetype(str(local(root, recipe["font"])), 56)
    labels = recipe["labels"]
    for label in labels:
        x, y = label["xy"]
        left, top, right, bottom = font.getbbox(label["text"])
        require(
            0 <= label["at"] < frames / 24
            and 190 <= x + left
            and x + right <= 1730
            and 108 <= y + top
            and y + bottom <= 944,
            "Keep labels within safe margins",
        )
    target = root / "shots" / (scene_id + ".mp4")
    tmp = target.with_suffix(".partial.mp4")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-r",
        "24",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        str(tmp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        try:
            for frame in range(frames):
                t = frame / 24
                image = plate.copy()
                draw = ImageDraw.Draw(image, "RGBA")
                if t >= start:
                    line = trace(route, ease((t - start) / (end - start)))
                    draw.line(line, fill="#132336", width=13, joint="curve")
                    draw.line(line, fill=recipe.get("accent", "#FFCA58"), width=7, joint="curve")
                    if icon is not None:
                        x, y = line[-1]
                        image.paste(icon, (x - icon.width // 2, y - icon.height // 2), icon)
                for label in labels:
                    u = ease((t - label["at"]) / 0.36)
                    if u:
                        x, y = label["xy"]
                        alpha = round(255 * u)
                        draw.text(
                            (x, y + round(12 * (1 - u))),
                            label["text"],
                            font=font,
                            fill=(255, 255, 248, alpha),
                            stroke_width=4,
                            stroke_fill=(15, 26, 40, alpha),
                        )
                process.stdin.write(image.tobytes())
        finally:
            process.stdin.close()
        require(process.wait() == 0, "Map animation failed")
    tmp.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("shot")
    args = parser.parse_args()
    render(args.project.resolve(), args.shot)
