"""Deterministic surface maps and print plates, generated once per design revision."""

from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image
from scipy.ndimage import gaussian_filter as gf


def fonts(dest):
    base = Path(__file__).resolve().parents[2]
    for family, weight, style, name in [
        ("barlow-condensed", 600, "normal", "tall"),
        ("ibm-plex-mono", 500, "normal", "mono"),
        ("inter", 500, "normal", "reg"),
        ("inter", 700, "normal", "bold"),
        ("bodoni-moda", 600, "italic", "ital"),
        ("archivo", 900, "normal", "black"),
    ]:
        face = TTFont(
            base / f"node_modules/@fontsource/{family}/files/{family}-latin-{weight}-{style}.woff2"
        )
        face.flavor = None
        face.save(dest / (name + ".ttf"))


def surfaces(dest):
    rng = np.random.default_rng(82)

    def n(h, w):
        return rng.standard_normal((h, w), dtype=np.float32)

    foil = sum(gf(n(512, 512), j, mode="wrap") * j for j in [0.5, 1, 3, 6, 12])
    np.clip(128 + foil * 58, 0, 255).astype("u1").tofile(dest / "foil.raw")


def plates(dest):
    rng = np.random.default_rng(30)

    def noise(w, h, s):
        arr = rng.normal(size=(h // s, w // s)).astype("f")
        return np.asarray(Image.fromarray(arr).resize((w, h), Image.Resampling.BICUBIC))

    paper = (
        rng.normal(scale=1.65, size=(1080, 1920))
        + noise(1920, 1080, 3) * 0.85
        + noise(1920, 1080, 171) * 1.6
    )
    for name, pigment in [("paper", [243, 236, 218]), ("ink", [20, 31, 48])]:
        Image.fromarray(
            (np.asarray(pigment) + paper[:, :, None]).clip(0, 255).astype("uint8")
        ).save(dest / (name + ".png"))
