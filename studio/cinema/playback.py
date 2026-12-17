"""Draw a signal path using a registered record label and a shared shot clock."""

from math import sin

import skia as sk

from . import ink as g

I, A, M, P = 0x172128, 0xC53A2E, 0x53616A, 0xF4EAD8


def ease(a, b, f):
    x = max(0.0, min(1.0, (f - a) / (b - a)))
    return x * x * (3 - 2 * x)


def renderer(path):
    # Keep a single decoded image per shot. An edit can replace the same filename.
    image = sk.Image.open(str(path))
    return lambda t: render(image, t)


def wave(x0, x1, y, phase, width, alpha=1):
    if x1 <= x0:
        return
    pts = [(x, y + 8 * sin((x - x0) * 0.09 - phase)) for x in range(int(x0), int(x1) + 1, 3)]
    if len(pts) > 1:
        g.path(pts, A, width, alpha)


def render(image, t):
    f = t * 24
    g.back("paper")
    q = ease(12, 39, f)
    # Shrink sooner to keep the rotating disc clear of the headline.
    x, y, r = 1600 - 1240 * q, 631 - 41 * q, 466 - 316 * ease(8, 30, f)
    scale = r / 466
    g.trs(x, y, scale, t * 200)
    g.circle(0, 0, 466, I)
    for j in range(46):
        g.circle(0, 0, 455 - j * 6, P, 1.2, 0.32 if j % 3 else 0.55)
    g.circle(0, 0, 162, A)
    g.c.save()
    clip = sk.Path()
    clip.addCircle(0, 0, 157)
    g.c.clipPath(clip, sk.ClipOp.kIntersect, True)
    g.c.drawImageRect(
        image,
        sk.Rect.MakeXYWH(-157, -157, 314, 314),
        sk.SamplingOptions(sk.FilterMode.kLinear),
        g.paint(0),
    )
    g.c.restore()
    g.circle(0, 0, 157, P, 2)
    g.done()
    g.circle(x, y, 13 * scale, P)
    g.circle(x, y, 6 * scale, I)

    a = ease(30, 55, f)
    if a:
        g.path([(502, 590), (555, 575), (606, 575), (634, 590), (606, 605), (555, 605)], I, 0, a)
        g.line(634, 590, 703, 590, I, 5, a)
        g.path([(703, 548), (833, 548), (858, 569), (858, 611), (833, 632), (703, 632)], I, 3, a)
        for k in range(6):
            g.line(718 + k * 19, 557, 718 + k * 19, 623, M, 1.5, a)
        g.line(710, 557, 825, 557, M, 2, a)
        g.circle(633, 590, 9, A, 0, a)
        pulse = 0.4 + 0.6 * (0.5 + 0.5 * sin(t * 8))
        for dx in (-18, 0, 18):
            g.line(620 + dx, 558, 616 + dx, 546, A, 3, a * pulse)
            g.line(620 + dx, 622, 616 + dx, 634, A, 3, a * pulse)
        for label, xpos in [("Stylus", 565), ("Pickup", 780)]:
            g.line(xpos, 660, xpos, 680, M, 2, a)
            g.txt(label, xpos, 807, 43, "reg", I, a, al=0.5)
    b = ease(120, 148, f)
    if b:
        wave(858, 858 + 205 * b, 590, t * 8, 3, b)
    amp = ease(148, 180, f)
    if amp:
        g.rect(1063, 530, 210, 120, I, amp)
        g.rect(1069, 536, 198, 108, P, amp)
        for k in range(7):
            g.line(1080, 549 + k * 13, 1140, 549 + k * 13, M, 2, amp)
        for xx in (1175, 1214, 1253):
            g.circle(xx, 590, 12, I, 2, amp)
            g.line(xx, 590, xx + 5, 582, A, 2, amp)
        g.line(1168, 660, 1168, 680, M, 2, amp)
        g.txt("Amplifier", 1168, 807, 43, "reg", I, amp, al=0.5)
        wave(1273, 1360, 590, t * 8, 3 + 5 * ease(160, 180, f), amp)
    speaker = ease(240, 258, f)
    if speaker:
        wave(1360, 1418, 590, t * 8, 8, speaker)
        g.path(
            [(1418, 565), (1458, 565), (1512, 522), (1512, 658), (1458, 615), (1418, 615)],
            I,
            3,
            speaker,
        )
        g.rect(1425, 572, 27, 36, I, speaker)
        for k in range(5):
            g.line(1460, 570 + k * 10, 1494, 544 + k * 10, M, 1.5, speaker)
        offset = 5 * sin((t - 258 / 24) * 7) * ease(258, 270, f)
        g.arc(1495 + offset, 590, 23, 62, -75, 150, A, 4, speaker)
        g.line(1485, 690, 1485, 710, M, 2, speaker)
        g.txt("Loudspeaker", 1485, 807, 43, "reg", I, speaker, al=0.5)
        if f >= 258:
            for k in range(3):
                p = ((f - 258) / 48 + k / 3) % 1
                g.arc(1510, 590, 35 + 180 * p, 60 + 75 * p, -48, 96, A, 4, (1 - p) * speaker)
    inset = ease(70, 80, f) * (1 - ease(109, 119, f))
    if inset:
        g.circle(1430, 590, 120, I, 2, inset)
        for rr in (105, 95, 85):
            g.arc(1430, 590, rr, rr, 140, 260, M, 1, inset * 0.6)
        g.path(
            [(1350, 580), (1395, 580), (1420, 610), (1445, 565), (1470, 601), (1510, 601)],
            A,
            4,
            inset,
        )
        g.txt("STYLUS MOTION", 1430, 765, 30, "mono", I, inset, al=0.5)

    # Clear hierarchy sits above the diagram, with brief vertical crossfades.
    g.label("SIGNAL PATH", 190, 150, A, size=26)
    g.label("ILLUSTRATION", 1730, 150, I, al=1, size=26)
    for j in range(11):
        g.line(1720 if j % 5 == 0 else 1725, 190 + j * 17, 1730, 190 + j * 17, I, 1, 0.45)
    for start, end, first, last in [
        (0, 120, "The stylus ", "vibrates."),
        (120, 240, "A tiny ", "electrical signal."),
        (240, 360, "The speaker ", "moves air."),
    ]:
        alpha = (1 if start == 0 else ease(start, start + 10, f)) * (
            1 if end == 360 else 1 - ease(end - 10, end, f)
        )
        if alpha:
            dy = 16 * (1 - alpha)
            font = g.font("reg", 103)
            g.txt(first, 190, 315 + dy, 103, "reg", I, alpha)
            g.txt(last, 190 + font.measureText(first), 315 + dy, 103, "ital", A, alpha)
    g.wipe(0)
    g.wipe(359 / 24)
