"""Oblate planet, ring occlusion and atmospheric limb for the Cassini reference sequence."""

import numpy as np


def environment(t, H):
    i = t * 24

    def blend(x, y):
        return x * (1 - p) + p * y

    if i < 144:
        k = 0
        p = i / 144
        planet = (blend(0.74, 0.63), 0.025, blend(0.545, 0.77))
        tilt = 0.31 - 0.089 * p
        elev = 0.34 - 0.13 * p
        sun = (-1, 0.55, 0.33)
        flare = 0.0
        spot = (-2, 0)
        spin = 0
    elif i < 312:
        k = 1
        p = (i - 144) / 168
        planet = (blend(3.34, 2.03), blend(-0.64, -1.1), 1.68)
        tilt = -0.45 + 0.23 * p
        elev = 0.31 + 0.12 * p
        sun = (-1, 0.57, 0.28)
        flare = 0.7
        spot = (-1.9, 0.82)
        spin = 1
    elif i < 468:
        k = 2
        p = (i - 312) / 156
        planet = (blend(-0.89, -1.26), blend(0.25, 0.81), 1.56 + 0.42 * p)
        tilt = 0.175 + 0.163 * p
        elev = 0.075 + 0.043 * p
        sun = (0.7, 0.44, 0.61)
        flare = 0.63
        spot = (1.96, 0.8)
        spin = 2
    elif i < 636:
        k = 3
        p = (i - 468) / 168
        planet = (blend(-1.33, -0.55), blend(-4.72, -4.45), 4.83 + 0.51 * p)
        tilt = 0.31 - 0.15 * p
        elev = -0.45
        sun = (-0.63, 0.93, -0.23)
        flare = 0.62 + p * 0.72
        spot = (-1.6 + 1.42 * p, 1.24 - p * 0.66)
        spin = 3
    else:
        k = 4
        p = (i - 636) / 84
        planet = (7, 6, 0.19)
        tilt = 0.35
        elev = 0.34
        sun = (0, 1, 0.3)
        flare = 0.0
        spot = (0, 0)
        spin = 0

    return {
        "direction": [
            (0, 1, 0.6),
            (-0.93, 0.65, 0.63),
            (0.8, 0.34, -0.65),
            (-0.54, 0.92, -0.64),
            (0, 1, 0.1),
        ][k],
        "visible": k in (1, 2, 3),
        "flash": float(np.clip((t - 25.8) / 0.63, 0, 1) ** 2)
        if t < 26.5
        else float(np.exp(-(t - 26.5) * 7.3)),
        "uniforms": {
            "pl": planet,
            "orient": (tilt, elev),
            "sun": sun,
            "phase": 0.11 + t * 0.0015,
            "clock": t,
            "starspin": t * 0.012 + spin,
            "flare": flare,
            "sunxy": spot,
            "screenHeight": H,
        },
    }
