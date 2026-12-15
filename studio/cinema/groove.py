"""Thirty seconds from a rotating LP to the mechanics of mono playback."""

from math import cos, pi, sin

from .ink import (
    A,
    B,
    H,
    I,
    P,
    W,
    arc,
    back,
    circle,
    done,
    label,
    line,
    m,
    out,
    path,
    rect,
    trs,
    txt,
    wipe,
)


def render(name, t):
    if name == "play":
        a = m(0.16, 1) * (1 - m(3.67, 4.64))
        rect(0, 0, W, H, 0, 1 - m(0, 0.68))
        label("THE SOUND OF", 190, 250, B, a, size=26)
        txt("VINYL", 180, 418, 192, "tall", B, a, 2 + t)
        line(191, 464, 191 + 218 * a, 464, A, 6, a)
        b = m(5.74, 6.65) * (1 - m(8.36, 9.3))
        txt("A diamond tip", 190, 773, 68, "ital", B, b)
        txt("rides the groove.", 190, 848, 60, "reg", B, b)
        wipe(10)
    elif name == "return":
        wipe(0)
        rect(0, 0, W, H, 0, m(4.08, 5))
    else:
        explain(t)


def explain(t):
    if t < 5:
        back()
        label("01    /    PLAYBACK SPEED", 191, 161, I)
        t0 = t - 0.56
        cycle = t0 / 1.8
        x, y = 1465 + 400 * (1 - out(0, 1.3)) - t * 22, 531
        r = 466 + 8 * t
        trs(x, y, 1, cycle * 360)
        circle(0, 0, r, I)
        for i in range(112):
            if i % 23 != 0:
                circle(0, 0, r - i * 2.65 - 12, P, 1.3, 0.52 if i % 3 else 0.36)
        circle(0, 0, 157, A)
        circle(0, 0, 133, P, 2)
        circle(0, 0, 80, I)
        circle(0, 0, 19, P)
        circle(0, 0, 9, I)
        for k in range(29):
            angle = pi * (1.09 + 0.82 * k / 28)
            line(85 * cos(angle), 85 * sin(angle), 129 * cos(angle), 129 * sin(angle), P, 4)
        circle(0, 104, 22, P)
        circle(13, 104, 22, I)
        circle(0, -r + 61, 24, A)
        line(0, -r + 60, 0, -r + 3, A, 9)
        done()
        if t0 > 0:
            arc(x, y, r + 14, r + 14, -90, 360 * (cycle % 1), A, 9)
        k = out(0.34, 1.36)
        txt("33", 174, 529 + (1 - k) * 101, 388, "tall", I, k, -7)
        txt("1", 537, 372, 100, "tall", I, k)
        line(525, 403, 597, 403, I, 6, k)
        txt("3", 536, 501, 100, "tall", I, k)
        txt("rpm", 632, 528, 80, "ital", A, k)
        line(193, 604, 193 + 542 * k, 604, I, 2, k)
        a = out(1.34, 2.1)
        txt("One turn every", 190, 720 + 29 * (1 - a), 59, "reg", I, a)
        txt("1.8 seconds.", 190, 824 + 39 * (1 - a), 93, "ital", A, a)
    else:
        # Top view. Each lateral displacement drives both the stylus and the trace.
        back("ink" if t >= 10 else "paper")
        night = t >= 10
        fg, bg = (P, I) if night else (I, P)
        label("03    /    THE CARTRIDGE" if night else "02    /    MONO GROOVE", 190, 156, fg)
        q = out(10.01 if night else 5.01, 10.87 if night else 5.87)
        txt(
            "Motion becomes" if night else "The groove moves",
            188,
            306 + 40 * (1 - q),
            89,
            "reg",
            fg,
            q,
        )
        txt(
            "an electrical signal." if night else "the stylus sideways.",
            186,
            444 + 40 * (1 - q),
            119,
            "ital",
            A,
            q,
        )

        def wave(x):
            u = (x - 955) / 167 + (t - 5) * 2.04
            return 691 + 76 * sin(u * 2.13) + 21 * sin(5.17 * u + 0.4) + 9 * sin(10.34 * u)

        pts = [(x, wave(x)) for x in range(-28, 1960, 4)]
        for j in range(3 if not night else 1):
            if j == 0:
                path(pts, fg, 164, 0.11 if night else 1)
                path(pts, bg, 136, 0.8 if night else 1)
            else:
                path(pts, fg, 112 if j == 1 else 84, 0.25 if j == 1 else 0.94)
        tip = 955
        if not night:
            # Solve the intersection of the groove and the rigid arm's arc.
            for _ in range(9):
                tip = 1575 - (620**2 - (wave(tip) - 691) ** 2) ** 0.5
        h = wave(tip)
        line(955, 497, 955, 874, fg, 2, 0.6)
        for y in range(501, 877, 23):
            line(937, y, 973, y, fg, 2, 0.38)
        if not night:
            # Short cantilever seen from above. Its free end follows the groove.
            path([(1575, 717), (1575, 665), (tip, h - 13), (tip, h + 13)], fg)
            line(tip, h, 1575, 691, bg, 4, 0.8)
            circle(1575, 691, 47, fg)
            circle(1575, 691, 26, bg)
            circle(1575, 691, 12, fg)
            label("PIVOT", 1575, 511, fg, al=0.5, size=22)
        else:
            limit = round(955 * out(10, 11.1))
            path([(x, wave(x)) for x in range(955 - limit, 956, 2)] + [(955, h)], A, 10)
            for x in range(955, 1930, 16):
                circle(x, wave(x), 3.6, P)
        circle(tip, h, 41, bg)
        circle(tip, h, 33, A)
        circle(tip, h, 10, bg)
        label("MAGNIFIED   /   SCHEMATIC", 191, 929, fg, 0.84, size=21)
        if night:
            label("OUTPUT", 824, 935, P, q)
        else:
            label("STYLUS", 955, 935, fg, al=0.5)
    for k in (0, 5, 10, 15):
        wipe(k)
