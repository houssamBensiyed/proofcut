from functools import lru_cache

import numpy as np
import skia as sk

from studio.motion2d import ease

R = sk.Rect.MakeXYWH
W, H = 1920, 1080
P = 0xF3ECDA
I = 0x141F30
A = 0xEA4827
M = 0x6D7277
B = 0xF8F5EA
O = 0xFFB678


def rgba(col, alpha=1):
    return (int(max(0, min(1, alpha)) * 255) << 24) | col


def paint(col, a=1, w=0):
    p = sk.Paint(Color=rgba(col, a), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
    return p


def path(coords, col, w=0, a=1):
    p = sk.Path()
    p.moveTo(*coords[0])
    for v in coords[1:]:
        p.lineTo(*v)
    if not w:
        p.close()
    c.drawPath(p, paint(col, a, w))


def line(x, y, X, Y, col=I, w=2, a=1):
    c.drawLine(x, y, X, Y, paint(col, a, w))


def circle(x, y, r, col=I, w=0, a=1):
    c.drawCircle(x, y, r, paint(col, a, w))


def rect(x, y, w, h, col=I, a=1):
    c.drawRect(R(x, y, w, h), paint(col, a))


def oval(x, y, rx, ry, col, w, a=1):
    c.drawOval(R(x - rx, y - ry, 2 * rx, 2 * ry), paint(col, a, w))


def arc(x, y, rx, ry, start, sweep, col, w, a=1):
    c.drawArc(R(x - rx, y - ry, 2 * rx, 2 * ry), start, sweep, False, paint(col, a, w))


def trs(x, y, z=1, ang=0):
    c.save()
    c.translate(x, y)
    c.scale(z, z)
    c.rotate(ang)


def done():
    c.restore()


def m(a, b):
    return ease((t - a) / (b - a))


def clamp(n):
    return min(1, max(0, n))


def out(a, b):
    return 1 - (1 - clamp((t - a) / (b - a))) ** 4


def smooth(a, b, X, Y):
    return X + (Y - X) * m(a, b)


@lru_cache(None)
def face(f):
    return sk.Typeface.MakeFromFile(str(assets / (f + ".ttf")))


@lru_cache(500)
def font(f, z):
    q = sk.Font(face(f), z)
    q.setSubpixel(True)
    q.setHinting(sk.FontHinting.kNone)
    return q


def txt(s, x, y, z, f="mono", col=I, a=1, track=0, al=0):
    if a <= 0:
        return
    fo = font(f, z)
    p = paint(col, a)
    if track:
        widths = [fo.measureText(h) for h in s]
        x -= al * (sum(widths) + track * (len(s) - 1))
        for ch, wd in zip(s, widths):
            c.drawString(ch, x, y, fo, p)
            x += wd + track
    else:
        c.drawString(s, x - al * fo.measureText(s), y, fo, p)


@lru_cache(None)
def bitmap(name):
    return sk.Image.open(str(assets / (name + ".png")))


def stamp(name, x, y, w, h, a=1):
    c.drawImageRect(
        bitmap(name), R(x, y, w, h), sk.SamplingOptions(sk.FilterMode.kLinear), paint(0, a)
    )


def back(n="paper"):
    c.drawImage(bitmap(n), 0, 0)


def pulse(x, y, r, start, col=A):
    q = ((t - start) * 0.84) % 1
    circle(x, y, r, col)
    circle(x, y, r * (1 + 4 * q), col, 3, (1 - q))
    circle(x, y, r * 1.72, col, 2, 0.8)


def label(s, x, y, color=I, a=1, al=0, size=24):
    txt(s, x, y, size, "mono", color, a, 2.2, al)


def plus(x, y, col=I):
    line(x - 10, y, x + 10, y, col, 2, 0.6)
    line(x, y - 10, x, y + 10, col, 2, 0.6)


def wipe(at, duration=0.8, col=A):
    if abs(t - at) < duration / 2:
        x = -2960 + 5220 * m(at - duration / 2, at + duration / 2)
        path([(x + 320, 0), (x + 2630, 0), (x + 2310, 1080), (x, 1080)], col)


def start(directory):
    global assets, surface, c
    face.cache_clear()
    font.cache_clear()
    bitmap.cache_clear()
    assets = directory
    surface = sk.Surface(W, H)
    c = surface.getCanvas()


def frame(index, pixels, draw, disclosure):
    global t
    t = index / 24
    c.clear(0xFF10141B)
    if pixels is not None:
        c.drawImage(sk.Image.fromarray(pixels, colorType=sk.ColorType.kRGBA_8888_ColorType), 0, 0)
    c.save()
    draw(t)
    c.restore()
    if disclosure:
        length = font("mono", 24).measureText(disclosure)
        if length > 1540:
            raise ValueError("Shorten the reconstruction disclosure")
        rect(175, 96, length + 30, 44, 0x080C10, 0.82)
        txt(disclosure, 190, 127, 24, "mono", B)
    return (
        surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType).tobytes()
    )


def halftone(values, pitch=9, angle=30):
    # Sample a rotated screen once at artwork resolution before compositing.
    y, x = np.indices(values.shape, dtype="f")
    a = np.deg2rad(angle)
    u, v = np.cos(a), np.sin(a)
    q = 2 * np.pi / pitch
    screen = 0.25 * (np.cos(q * (u * x + v * y)) + np.cos(q * (u * y - v * x))) + 0.5
    return 0.45 * values + 0.55 * np.clip((values - screen) * 3.3 + 0.5, 0, 1)
