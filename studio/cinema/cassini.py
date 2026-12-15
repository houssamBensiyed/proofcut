"""Original Cassini animation and titles, timed to the two reference cuts."""

from math import cos, pi, sin

from ..layers import pose
from . import ink
from .ink import (
    A,
    B,
    H,
    I,
    O,
    P,
    W,
    arc,
    back,
    circle,
    clamp,
    done,
    label,
    line,
    m,
    out,
    oval,
    paint,
    path,
    pulse,
    rect,
    sk,
    stamp,
    trs,
    txt,
    wipe,
)


def render(name, seconds):
    global t
    t = seconds
    if name == "cassini3":
        draw3()
    else:
        draw2()


def globe(x, y, r, tilt, thick=0.265, dark=False):
    trs(x, y, r / 410, tilt)
    for half in [False, True]:
        if half:
            stamp("globe", -410, -370, 820, 740)
        for idx in range(96):
            rad = 456 + idx * 5.05
            alpha = 0.98
            if idx in [4, 13, 31, 32, 61, 62, 63, 64, 65, 66, 85, 91, 92, 93]:
                continue
            if idx < 25:
                alpha = 0.56
            if idx > 87:
                alpha = 0.77
            w = 1.6 if idx < 24 else 3.6 + 0.8 * sin(idx * 42)
            arc(0, 0, rad, rad * thick, 0 if half else 180, 180, P if dark else I, w, alpha)
            if half and not dark:
                arc(0, 0, rad, rad * thick, 63, 54, P, 1.12, 0.85)
    done()


def tinyship(x, y, ang, z=1, fg=I, bg=P):
    trs(x, y, z, ang)
    line(-80, 7, 143, 7, fg, 3)
    line(-7, -5, 130, 7, fg, 2)
    for j in range(4):
        rect(-25, 1 + j * 11, 50, 9, fg)
    rect(-16, 46, 32, 7, fg)
    for i in [-1, 1]:
        rect(29 * i - 5, 16, 10, 32, fg)
        rect(28 * i - 6, 44, 12, 6, fg)
        line(8 * i, 44, 41 * i, 78, fg, 2)
        line(45 * i, -21, 0, -52, fg, 2)
    p = sk.Path()
    p.moveTo(-56, -26)
    p.cubicTo(-28, 8, 28, 8, 56, -26)
    p.cubicTo(45, -15, -45, -15, -56, -26)
    ink.c.drawPath(p, paint(fg))
    oval(0, -26, 55, 5, fg, 2)
    line(0, -53, 0, -18, fg, 3)
    rect(-6, -55, 12, 8, fg)
    rect(-14, -5, 28, 12, fg)
    rect(135, 2, 14, 10, fg)
    rect(-84, 1, 14, 12, fg)
    done()


def head(n, s, color=I):
    rect(105, 89, 17, 17, A)
    label("CASSINI", 143, 106, color, 1, 0, 25)
    line(291, 96, 356, 96, color, 2, 0.7)
    label("0" + str(n) + "   " + s, 383, 106, color, 1, 0, 25)


def title():
    back()
    k = m(3.65, 4.75)
    tr = pose(
        [
            {"frame": 0, "dx": 125, "dy": -28, "scale": 0.83, "angle": -23},
            {"frame": 97, "dx": 0, "dy": 0, "scale": 1, "angle": -16},
        ],
        round(t * 24),
    )
    trs(
        1580 + tr["dx"] - 750 * k,
        501 + tr["dy"] + 76 * k,
        tr["scale"] + 1.6 * k,
        tr["angle"] + 16 * k,
    )
    globe(0, 0, 409, 0, 0.282)
    q = m(1.8, 2.23)
    if q:
        circle(-433, 0, 43 * q, A, 5)
        circle(-433, 0, 7 * q, A)
        circle(-433, 0, 49 + 20 * ((t * 1.1) % 1), A, 2, (1 - ((t * 1.1) % 1)) * q)
    done()
    trs(-740 * k, 0)
    head(1, "SATURN")
    u = out(0.0, 0.92)
    txt("THE", 94, 414 + (1 - u) * 96, 187, "tall", I, u, 2)
    v = out(0.16, 1.06)
    txt("GAP", 83, 754 + (1 - v) * 92, 457, "tall", I, v, -6)
    line(108, 827, 108 + 386 * u, 827, A, 6)
    label("A PASSAGE THROUGH", 109, 894, I, v, size=29)
    label("SATURN’S RINGS", 109, 939, I, v, size=29)
    done()


def gap():
    back()
    h = t - 4.12
    X = 628 - 235 * out(4.1, 5.95) - 8 * h
    Y = 1292 + 210 * out(4.1, 5.95) + 10 * h
    trs(X, 530, 1, -5 + 4 * m(4.25, 6.8))
    stamp("globe", -4180, -2050, 4180, 4100)
    for j in range(1, 5):
        oval(-2090, 0, 2090 + j * 11, 2050 + j * 11, I, 1.25, 0.52 / j)
    done()
    for i in range(82):
        if 24 <= i <= 26 or i in [9, 14, 46, 59, 74]:
            continue
        arc(
            Y + 2550 + i * 2,
            540,
            2550 - 5.6 * i,
            2620 - 4 * i,
            160,
            40,
            I,
            (2.8 if i < 18 else 5.5) + 0.75 * sin(i * 31),
            0.53 if i < 18 else 0.96,
        )
    # Dimension endpoints
    p = out(4.74, 6.12)
    y = 598
    for x, sign in [(X, 1), (Y, -1)]:
        line(x, 536, x, y + 60, A, 4, p)
        line(x, y, x + sign * p * ((Y - X) * 0.5 + 3), y, A, 5, p)
        trs(x, y, p)
        path([(0, 0), (42, 17), (42, -17)], A)
        done()
    a = m(5.1, 5.7)
    label("CLOUD TOPS", X + 62, 680, I, a)
    label("INNER RING EDGE", Y - 53, 680, I, a, 1)
    q = out(5.59, 8.46)
    val = int(q * 240 / 1) * 10
    if q > 0.998:
        val = 2400
    b = a * (1 - m(9.05, 9.8))
    txt(f"{val:,}", 1100, 508 + 44 * (1 - a) - 55 * (1 - b), 228, "tall", I, b, -3, 1)
    txt("km", 1140, 506 - 55 * (1 - b), 96, "ital", A, b)
    label("APPROXIMATE WIDTH", 960, 247 - 55 * (1 - b), I, b, 0.5, 26)

    # Passing point and curved trajectory
    def xat(y):
        return 927 + 0.00025 * (y - 530) ** 2

    a1 = m(7.65, 8.56)
    y1 = 1190 - (t - 7.81) * 337
    for y2 in range(-50, 1125, 23):
        line(
            xat(y2),
            y2,
            xat(y2 + 10),
            y2 + 10,
            A,
            3,
            (a1 * 0.48 if y2 < y1 else a1 * 0.92) * (1 - b if y2 < 544 else 1),
        )
    if 7.63 < t < 11.65:
        circle(xat(y1), y1, 18, P)
        pulse(xat(y1), y1, 10, 7.63)

    if 7.63 < t < 11.65:
        label("CASSINI", xat(y1) + 72, y1 + 10, A, a1 * m(9.37, 9.72), 0, 28)


def orbits():
    back("ink")
    head(2, "GRAND FINALE", P)
    # Draw rings edge on, and the highly inclined set of passes.
    tr = pose(
        [
            {"frame": 264, "dx": 104, "scale": 1.45, "angle": -9},
            {"frame": 323, "dx": 0, "scale": 1, "angle": 0},
            {"frame": 498, "dx": -55, "scale": 1.07, "angle": 6},
        ],
        round(t * 24),
    )
    trs(1306 + tr["dx"], 541, tr["scale"], tr["angle"])
    for rad in [
        259,
        264,
        266,
        271,
        276,
        280,
        284,
        289,
        293,
        298,
        302,
        306,
        310,
        315,
        320,
        324,
        328,
        332,
        336,
        340,
        344,
        347,
        351,
        365,
        370,
        374,
        378,
        382,
        387,
        391,
        394,
        399,
        409,
        422,
        448,
    ]:
        oval(0, 0, rad, rad * 0.058, P, 1.3, 0.78)
    circle(0, 0, 210, P, 1, 0.28)
    for i in range(90):
        a = i * pi / 45
        line(
            465 * cos(a),
            465 * sin(a),
            (478 if i % 5 == 0 else 470) * cos(a),
            (478 if i % 5 == 0 else 470) * sin(a),
            P,
            1.6,
            0.39,
        )
    stamp("globe", -191, -174, 382, 348)
    oval(0, 0, 191, 174, P, 1.4, 0.75)
    for rad in range(272, 401, 6):
        arc(0, 0, rad, rad * 0.058, 54, 72, P, 1.65, 0.85)
    prog = 1 + 21 * m(14.68, 19.02)
    n = min(22, int(prog))

    def orbit(j):
        return -14 + j * 1.39

    for j in range(n - 1):
        trs(0, 0, 1, orbit(j))
        oval(0, 0, 221, 422, P, 1.85, 0.60)
        done()
    for j in range(n - 1, n):
        trs(0, 0, 1, orbit(j))
        spin = 45 + (t - 11) * 91
        arc(0, 0, 221, 422, 45, min(360, spin - 45), A, 4)
        angle = spin * pi / 180
        x, y = 221 * cos(angle), 422 * sin(angle)
        pulse(x, y, 11, 11.17)
        done()
    done()
    a = out(11.35, 12.3)
    label("APR — SEP 2017", 109, 350, P, a, size=32)
    txt(f"{n:02d}", 89, 684 + 67 * (1 - a), 418, "tall", P, a, -3)
    txt("DIVE" if n == 1 else "DIVES", 108, 815, 135, "tall", A, a, 2)
    line(111, 886, 110 + 351 * a, 886, P, 2, 0.65)
    label("THROUGH THE GAP", 110, 945, P, a, size=28)
    label("SCHEMATIC", 1809, 997, P, 0.64, 1, 21)


def weight():
    back()
    # Close pass of Cassini, with an inward gravitational pull.
    head(3, "GRAVITY")
    Q = m(23.92, 25.47)
    xx = 2880 + 920 * Q
    yy = 515 - 26 * (t - 20)
    for i in range(119):
        if i in [4, 17, 20, 64, 65, 66, 67, 68, 69, 106, 107]:
            continue
        r = 825 + 6.42 * i
        arc(xx, yy, r, 0.94 * r, 95, 160, I, 1.8 if i < 18 or i > 103 else 5.22, 0.92)
    trs(-800 * Q, 0)
    a = out(20.57, 21.72)
    txt("Weighing", 102, 420 + 50 * (1 - a), 108, "ital", A, a)
    txt("THE", 100, 620 + 70 * (1 - a), 208, "tall", I, a)
    txt("RINGS", 96, 801 + 80 * (1 - a), 233, "tall", I, a)
    done()
    # Spacecraft accelerates toward rings
    p = clamp((t - 20.36) / 4.55)

    def xx0(y):
        return 895 + 0.00018 * (1050 - y) ** 2 + Q * 490

    for y in range(-100, 1180, 29):
        line(xx0(y), y, xx0(y + 16), y + 16, A, 3.5, 0.88)
    y = 1030 - p * 1100
    x = xx0(y)
    tinyship(x, y, 8 + p * 24, 1.2)
    for i in range(3):
        prog = (t * 1.28 + i / 3) % 1
        u = x + 115 + prog * 139
        v = y + 85
        path([(u - 16, v - 18), (u, v), (u - 16, v + 18)], A, 5, 1 - prog * 0.85)


def mass():
    back()
    head(3, "GRAVITY")
    a = out(24.65, 26.2)
    x = 1350 + 650 * (1 - a) - 7 * (t - 25)
    y = 503
    r = 313 + 6 * (t - 25)
    circle(x, y, r + 33, I, 2, 0.45)
    for i in range(100):
        theta = i * pi / 50 - pi / 2
        r1 = r + 47
        r2 = r1 + (21 if i % 5 == 0 else 10)
        line(
            x + r1 * cos(theta),
            y + r1 * sin(theta),
            x + r2 * cos(theta),
            y + r2 * sin(theta),
            I,
            2,
            0.7,
        )
    stamp("moon", x - r, y - r, r * 2, r * 2)
    label("MIMAS", x, 963, I, a, 0.5, 32)
    v = out(25.48, 28.14)
    arc(x, y, r + 33, r + 33, -90, v * 147.6, A, 15)
    circle(
        x + (r + 33) * sin(v * 147.6 * pi / 180), y - (r + 33) * cos(v * 147.6 * pi / 180), 12, A
    )
    label("COMBINED MASS OF THE RINGS", 108, 324, I, a, 0, 29)
    line(110, 361, 110 + 545 * a, 361, I, 2, 0.7)
    u = out(24.91, 25.85)
    txt(f"{round(41 * v):02d}", 93, 723 + 78 * (1 - u), 461, "tall", I, u, -10)
    txt("%", 531, 717, 218, "tall", A, u)
    txt("of the mass of Mimas", 107, 837, 66, "ital", I, a)
    label("APPROXIMATE VALUE", 110, 960, I, 0.75 * a, size=22)


def draw2():
    if t < 4.44:
        title()
    elif t < 11:
        gap()
    elif t < 20.48:
        orbits()
    elif t < 24.76:
        weight()
    else:
        mass()
    for k in [4.44, 11, 20.48, 24.76]:
        wipe(k)
    if t > 29.33:
        rect(0, 0, W, H, 0, m(29.33, 30))


def draw3():
    if t < 6:
        a = m(0.16, 1.32) * (1 - m(3.27, 4.57))
        z = 15 + t * 1.4
        x = 121 - 5 * t
        txt("CASSINI", x, 533, 111, "reg", B, a, z)
        line(x + 6, 596, x + 6 + 77 * a, 596, O, 3, a)
        txt("THE GRAND FINALE", x + 114, 605, 27, "mono", O, a, 4.8)
        rect(0, 0, W, H, 0, 1 - m(0, 0.83))
    if t > 26.5:
        a = m(26.68, 27.42) * (1 - m(29.37, 30))
        txt("Signal lost.", 960, 541 - 4 * (t - 27), 108, "ital", B, a, 0, 0.5)
        txt("15 SEP 2017    /    11:55 UTC", 960, 648, 27, "mono", O, a, 3.25, 0.5)
        rect(0, 0, W, H, 0, m(29.4, 30))
