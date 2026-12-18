"""Project-authored ink layers for diagrams and 3D overlays. No executable project files."""

import math
import re

import numpy as np
import skia
from PIL import Image

from ..layers import pose, verify_tracks
from ..motion2d import trace
from ..plan import local, number, read, require
from . import ink as g

COLORS = {"paper": g.P, "ink": g.I, "accent": g.A, "cream": g.B, "amber": g.O}
FACES = {"tall", "bold", "black", "ital", "mono", "reg"}
KINDS = {
    "text",
    "counter",
    "route",
    "ellipse",
    "dimension",
    "arc",
    "rule",
    "image",
    "pulse",
    "orbit",
}


def color(value, palette=None):
    require(isinstance(value, str), "Expected a color string")
    if palette and value in palette:
        value = palette[value]
    elif value in COLORS:
        return COLORS[value]
    require(re.fullmatch(r"#[0-9a-fA-F]{6}", value), "Use #RRGGBB or a palette name")
    return int(value[1:], 16)


def image(root, name, screen):
    with Image.open(local(root, name)) as source:
        rgba = np.array(source.convert("RGBA"))
        if screen:
            require(number(screen) and screen >= 2, "Halftone pitch must be at least two pixels")
            shade = g.halftone(np.array(source.convert("L"), dtype="f") / 255, screen)
            rgba[:, :, :3] = [20, 31, 48] + shade[:, :, None] * [224, 203, 160]
    return skia.Image.fromarray(
        rgba,
        colorType=skia.ColorType.kRGBA_8888_ColorType,
        alphaType=skia.AlphaType.kUnpremul_AlphaType,
        copy=True,
    )


def pair(values):
    return isinstance(values, list) and len(values) == 2 and all(number(n) for n in values)


def validated_images(root, spec):
    images = spec.get("images", {})
    for value in images.values():
        require(local(root, value).is_file(), "Missing project artwork")
    if images and (root / "techniques.json").is_file():
        from ..assets import layer_index

        sid = spec.get("art_scene")
        require(
            sid and any(row["id"] == sid for row in read(root, "techniques")),
            "Provide art_scene for registered images",
        )
        index = layer_index(root, sid)
        for key, source in images.items():
            require(
                key in index and not index[key]["reference_only"] and index[key]["file"] == source,
                f"Use the registered, animatable version of {key}",
            )
    return images


def layout(root, spec, count, spatial=False):
    palette = spec.get("palette", {})
    require(isinstance(palette, dict), "Supply a palette map")
    for value in palette.values():
        require(
            isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value),
            "Supply #RRGGBB palette values",
        )
    layers = spec.get("layers", [])
    tracks = spec.get("tracks", {})
    if not spatial or tracks:
        verify_tracks(layers, tracks, count)
    images = validated_images(root, spec)
    plate = spec.get("paper", "paper")
    require(plate in {"paper", "ink"}, "Choose paper or ink")
    cache = {}
    for layer in layers:
        k = layer["kind"]
        require(k in KINDS and pair(layer["xy"]), "Unknown ink layer or invalid anchor")
        color(layer.get("color", "ink"), palette)
        if k in ("text", "ellipse"):
            require(
                all(key.get("wipe", 1) == 1 for key in tracks.get(layer["id"], [])),
                f"Unsupported wipe on Cinema {k}. Use an opacity track or a masked layer.",
            )
        if k == "image":
            require("color" not in layer, "Image tint is unsupported")
        require("wipe" not in layer, "Put wipe on track keys")

        if k in {"text", "counter"}:
            require(
                layer.get("face", "mono") in FACES and 1 <= layer["size"] <= 900,
                "Check font and size",
            )
            if k == "counter":
                require(pair(layer["range"]), "Give the two endpoints")
            else:
                require(isinstance(layer["text"], str) and layer["text"].strip(), "Empty label")
        if k in {"ellipse", "arc", "orbit", "image", "rule"}:
            require(pair(layer["size"]) and min(layer["size"]) > 0, "Use positive dimensions")
        if k == "image":
            require(layer["source"] in images, "Declare the registered plate in images")
        if k == "dimension":
            require(layer["length"] > 0, "Dimension length must be positive")
        if k == "route":
            points = layer["points"]
            require(len(points) >= 2 and all(pair(p) for p in points), "Supply a path")
            trace(points, 1)
    for cut in spec.get("wipes", []):
        require(cut.keys() <= {"frame", "duration", "color"}, "Unsupported wipe property")
        color(cut.get("color", "accent"), palette)
        require(0 <= cut["frame"] < count and cut.get("duration", 18) > 0, "Invalid wipe")

    def draw(t):
        frame = round(t * 24)
        if not spatial:
            g.back(plate)
        for item in layers:
            state = pose(tracks.get(item["id"]), frame)
            a, u = state["opacity"], state["wipe"]
            if a <= 0:
                continue
            x, y = item["xy"]
            g.trs(x + state["dx"], y + state["dy"], state["scale"], state["angle"])
            k = item["kind"]
            c = color(item.get("color", "ink"), palette)
            w = item.get("stroke", 3)
            if k in {"text", "counter"}:
                if k == "counter":
                    start, end = item["range"]
                    v = start + (end - start) * u
                    label = f"{v:,.{item.get('digits', 0)}f}" + item.get("suffix", "")
                else:
                    label = item["text"]
                size = item["size"]
                face = item.get("face", "mono")
                align = item.get("align", 0)
                tracking = item.get("tracking", 0)
                font = g.font(face, size)
                width = font.measureText(label) + tracking * (len(label) - 1)
                area = g.c.getTotalMatrix().mapRect(
                    g.R(-align * width, -size * 0.82, width, size * 1.05)
                )
                require(
                    area.left() >= 190
                    and area.right() <= 1730
                    and area.top() >= 108
                    and area.bottom() <= 940,
                    f"Move {item['id']} into title safe at frame {frame}",
                )
                g.txt(label, 0, 0, size, face, c, a, tracking, align)
            elif k == "route":
                pts = trace(item["points"], u)
                g.path(pts, c, w, a)
                if item.get("marker"):
                    g.circle(*pts[-1], item["marker"], c, 0, a)
            elif k == "dimension":
                h = item["length"] * 0.5 * u
                for sign in (-1, 1):
                    pole = sign * h
                    g.line(pole, -24, pole, 24, c, w, a)
                    g.path(
                        [
                            (pole, 0),
                            (pole - sign * min(25, h), -10),
                            (pole - sign * min(25, h), 10),
                        ],
                        c,
                        0,
                        a,
                    )
                g.line(-h, 0, h, 0, c, w, a)
            elif k == "pulse":
                r = item.get("radius", 9)
                g.circle(0, 0, r, c, 0, a)
                g.circle(0, 0, r * (1 + 4 * u), c, w, a * (1 - u))
            else:
                width, height = item["size"]
                if k == "image":
                    name = item["source"]
                    key = (name, item.get("halftone", 0))
                    if key not in cache:
                        cache[key] = image(root, images[name], key[1])
                    g.c.clipRect(g.R(0, 0, width * u, height))
                    g.c.drawImageRect(
                        cache[key],
                        g.R(0, 0, width, height),
                        skia.SamplingOptions(skia.FilterMode.kLinear),
                        g.paint(0, a),
                    )
                elif k == "rule":
                    g.rect(0, 0, width * u, height, c, a)
                elif k == "ellipse":
                    g.oval(0, 0, width / 2, height / 2, c, w, a)
                else:
                    start = item.get("start", -90)
                    sweep = item.get("sweep", 360) * u
                    g.arc(0, 0, width / 2, height / 2, start, sweep, c, w, a)
                    if k == "orbit":
                        angle = math.radians(start + sweep)
                        g.circle(
                            width / 2 * math.cos(angle),
                            height / 2 * math.sin(angle),
                            item.get("marker", 10),
                            c,
                            0,
                            a,
                        )
            g.done()
        for cut in spec.get("wipes", []):
            g.wipe(
                cut["frame"] / 24,
                cut.get("duration", 18) / 24,
                color(cut.get("color", "accent"), palette),
            )

    return draw
