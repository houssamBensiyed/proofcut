"""Deterministic surface maps and print plates, generated once per design revision."""

from math import sqrt
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
from scipy.ndimage import map_coordinates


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


def surfaces(dest, planet):
    rng = np.random.default_rng(82)

    def n(h, w):
        return rng.standard_normal((h, w), dtype=np.float32)

    foil = sum(gf(n(512, 512), j, mode="wrap") * j for j in [0.5, 1, 3, 6, 12])
    np.clip(128 + foil * 58, 0, 255).astype("u1").tofile(dest / "foil.raw")

    if not planet:
        return
    H, W = 1024, 2048

    def noise(h, w):
        return map_coordinates(
            n(h, w),
            np.meshgrid(np.arange(H) * h / H, np.arange(W) * w / W, indexing="ij"),
            mode="grid-wrap",
            order=1,
        )

    y, x = np.mgrid[0:H, 0:W].astype("f")
    (y / H - 0.5) * 2
    fac = noise(8, 20) * 2 + noise(16, 34) * 0.85 + noise(56, 90) * 0.4 + noise(130, 260) * 0.18
    i = y + fac * 0.63

    def bands(f):
        line = n(H, 1)[:, 0]
        line = gf(line, f)
        line /= line.std()
        return np.interp(i, np.arange(H), line).astype("f")

    clouds = (
        bands(1.7) * 0.017
        + bands(0.42) * 0.013
        + bands(5.3) * 0.05
        + bands(17) * 0.063
        + noise(100, 38) * 0.02
        + noise(200, 78) * 0.012
        + noise(400, 256) * 0.013
    )
    pal = np.array(
        [
            [0.0, 238, 202, 146],
            [0.075, 242, 218, 172],
            [0.081, 212, 171, 116],
            [0.11, 224, 182, 129],
            [0.165, 196, 147, 100],
            [0.195, 205, 162, 107],
            [0.215, 237, 209, 165],
            [0.248, 211, 171, 122],
            [0.26, 187, 147, 98],
            [0.32, 190, 157, 122],
            [0.381, 172, 143, 114],
            [0.4, 198, 178, 143],
            [0.43, 218, 200, 174],
            [0.47, 188, 166, 127],
            [0.498, 154, 134, 104],
            [0.546, 190, 165, 124],
            [0.60, 161, 133, 101],
            [0.615, 157, 133, 105],
            [0.66, 162, 147, 122],
            [0.72, 128, 130, 119],
            [0.755, 125, 126, 116],
            [0.83, 114, 119, 112],
            [0.88, 95, 100, 93],
            [0.93, 106, 108, 99],
            [0.951, 70, 78, 79],
            [1, 70, 89, 89],
        ]
    )
    col = np.stack([np.interp(np.abs(i / H - 0.5) * 2, pal[:, 0], c) for c in pal[:, 1:].T], 2)
    np.clip(col * (1 + clouds[:, :, None]), 0, 255).astype("u1").tofile(dest / "sat.raw")
    R = 8192
    r = np.linspace(1, 2.4, R)
    a = np.interp(
        r,
        [
            1,
            1.10,
            1.11,
            1.23,
            1.238,
            1.4,
            1.46,
            1.52,
            1.525,
            1.65,
            1.72,
            1.75,
            1.85,
            1.93,
            1.948,
            1.951,
            1.99,
            2.01,
            2.02,
            2.026,
            2.11,
            2.18,
            2.20,
            2.21,
            2.214,
            2.24,
            2.262,
            2.266,
            2.27,
            2.278,
            2.35,
            2.36,
            2.4,
        ],
        [
            0,
            0,
            0.03,
            0.09,
            0.19,
            0.26,
            0.19,
            0.24,
            0.68,
            0.85,
            0.92,
            0.87,
            0.94,
            0.87,
            1,
            0.04,
            0.08,
            0.145,
            0.18,
            0.57,
            0.67,
            0.65,
            0.62,
            0.07,
            0.64,
            0.74,
            0.68,
            0.25,
            0.6,
            0,
            0,
            0,
            0,
        ],
    )

    def rn(f):
        u = gf(n(R, 1)[:, 0], f)
        return u / u.std()

    a *= 1 + rn(3) * 0.089 + rn(20) * 0.056 + rn(85) * 0.065 + rn(1) * 0.12
    for rad in [
        1.205,
        1.258,
        1.35,
        1.38,
        1.401,
        1.465,
        1.54,
        1.65,
        1.75,
        1.975,
        1.98,
        1.988,
        1.998,
        2.012,
        2.174,
        2.32,
        2.33,
    ]:
        a[np.abs(r - rad) < 0.0015] += 0.13
    a[np.abs(r - 2.326) < 0.0019] = 0.34
    np.clip(a * 240, 0, 255).astype("u1").tofile(dest / "rings.raw")
    stars = np.zeros((1536, 3072), "f")
    for i in range(5500):
        x = rng.integers(5, 3065)
        y = rng.integers(5, 1530)
        s = rng.random() ** 4
        l, m = np.mgrid[-4:5, -4:5]
        stars[y - 4 : y + 5, x - 4 : x + 5] += (0.08 + 0.83 * s) * (
            np.exp(-1.4 * (l * l + m * m) / (0.48 + s)) + 0.09 * np.exp(-0.17 * (l * l + m * m))
        )
    np.clip(stars * 255, 0, 255).astype("u1").tofile(dest / "stars.raw")


def plates(dest, planet):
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

    if not planet:
        return

    def bake(name, value, alpha):
        a = np.empty((*value.shape, 4), np.uint8)
        w = value.clip(0, 1)
        for i, (c, b) in enumerate(zip([20, 31, 48], [244, 234, 208])):
            a[:, :, i] = (c + (b - c) * w).clip(0, 255)
        a[:, :, 3] = alpha * 255
        Image.fromarray(a).save(dest / (name + ".png"))

    N = 1600
    y, x = np.mgrid[:N, :N].astype("f") * 2 / N - 1
    z = np.sqrt(np.maximum(0, 1 - x * x - y * y))
    q = 2 * np.pi / 9 * N / 2
    screen = 0.25 * (np.cos(q * (0.866 * x + 0.5 * y)) + np.cos(q * (0.866 * y - 0.5 * x))) + 0.5

    def printshade(l):
        dots = np.clip((l - screen) * 3.3 + 0.5, 0, 1)
        return 0.45 * l + 0.55 * dots + rng.normal(scale=0.023, size=l.shape)

    v = y + 0.175 * z + 0.009 * noise(N, N, 102) + 0.002 * noise(N, N, 19)
    lines = (
        0.05 * np.cos(v * 22)
        + 0.023 * np.cos(v * 111)
        + 0.038 * np.sin(v * 51)
        + 0.014 * np.sin(v * 292)
        + 0.008 * np.sin(v * 533)
    )
    bands = 0.11 * np.tanh(np.sin(v * 23) * 4) + lines
    light = np.clip(-0.74 * x - 0.38 * y + 0.42 * z, 0, 1)
    l = 0.07 + 0.73 * light**0.6 + bands * (0.27 + light**0.33 * 0.73) + np.exp(-z * 13) * 0.3
    bake("globe", printshade(l), z > 0)
    # Impact craters for the moon

    u = (
        noise(N, N, 84) * 0.009
        + noise(N, N, 30) * 0.006
        + noise(N, N, 8) * 0.004
        + noise(N, N, 3) * 0.002
    )
    for i in range(3200):
        a, b = rng.uniform(-1, 1, 2)
        r = 0.014 * rng.pareto(2.8) + 0.004
        if i == 0:
            a, b, r = -0.345, -0.362, 0.281
        if a * a + b * b > 0.999 or r > 0.32:
            continue
        x0, y0 = int(N * (1 + a) / 2), int(N * (1 + b) / 2)
        dx = int(N * 0.8 * r) + 4
        s = np.s_[max(y0 - dx, 0) : y0 + dx, max(x0 - dx, 0) : x0 + dx]
        d = np.sqrt((x[s] - a) ** 2 + (y[s] - b) ** 2 + (z[s] - sqrt(1 - a * a - b * b)) ** 2) / r
        profile = (
            np.exp(-(((d - 1) / 0.135) ** 2)) * 0.08
            - np.maximum(0, 1 - d**2) * 0.32
            + np.exp(-((d / 0.25) ** 2)) * 0.16
        )
        u[s] += profile * r
    dy, dx = np.gradient(gf(u, 0.91))
    p = -dx * 540 + x
    q = -dy * 540 + y
    l = (p * (-0.78) + q * (-0.4) + z * 0.34) / np.sqrt(p * p + q * q + z * z + 0.0001)
    bake("moon", printshade(0.07 + 0.92 * np.maximum(l, 0) ** 0.73 + 0.1 * np.exp(-z * 8)), z > 0)
