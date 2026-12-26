"""What is painted on Tallinn's trams and its train, and the shade where their shapes meet (railcars.py says how the bodies lie in the picture and how to run
this; tools/hel/blender/carpaint.py how paint is worked out)."""
import os

import numpy as np

import carpaint as K
import railcars as C
import tltname
from carpaint import dirt
from trampaint import ramp, street

OUT = os.path.join(C.HERE, '..', '..', '..', 'public', 'data', 'tln', 'bake', 'railcars.webp')
INK, RUBBER, SEAM = C.INK, C.RUBBER, 0x8f9196


# ---------------------------------------------------------------- the livery the red and white ones share
def leans(s):
    """Which way along u the stripes' heads lean on this side, so that they lean the same way wherever one stands beside the tram."""
    return s.o * (-1 if isinstance(s.body, C.Tail) else 1)


def stripes(s, list_, y0, y1, lean):
    """Fields of red from y0 to y1: (from, to) at their foot, None for one that runs on."""
    at = s.a - leans(s) * lean * (s.y - y0) / (y1 - y0)
    m = np.zeros_like(s.y)
    for a, b in list_:
        q = np.ones_like(m)
        if a is not None: q = q * s.cov((a - at) * 0.86)
        if b is not None: q = q * s.cov((at - b) * 0.86)
        m = np.maximum(m, q)
    s.fill(m * s.cov(s.y - y1) * s.cov(y0 - s.y), C.RED)


def dashes(s, y0, y1, pitch, long, a1, a0=-99.0):
    """The row of short red marks along the roof's edge."""
    at = s.a - 0.10 * (s.y - y0) / (y1 - y0)
    d = np.abs(((at + 50.0) % pitch) - pitch / 2) - long / 2
    s.fill(s.cov(d) * s.cov(y0 - s.y) * s.cov(s.y - y1) * s.cov(at - a1) * s.cov(a0 - at), C.RED)


def path(s, pts):
    """How far each dot is from a line through these points."""
    d = np.full_like(s.y, 9.0)
    for (a, b), (c, e) in zip(pts, pts[1:]):
        x, y = c - a, e - b
        t = np.clip(((s.a - a) * x + (s.b - b) * y) / (x * x + y * y), 0, 1)
        d = np.minimum(d, np.hypot(s.a - a - t * x, s.b - b - t * y))
    return d


def tlt(s, u, y, h, lines=1, col=INK):
    """Tallinna Transport on a side or a front, the right way round on either end of a tram."""
    tltname.name(s, u, y, h, col, lines, leans(s) if not s.front else 1 if isinstance(s.body, C.Tail) else -1)


def lids(s, list_, y0, y1, col=0xb9bbc0):
    """Small lids in a low side."""
    for u in list_:
        if s.free(u, 0.12):
            s.ring(s.rr(u - 0.09, u + 0.09, y0, y1, 0.02), 0.009, col, 0.8)


# ---------------------------------------------------------------- the low floor tram with the leaning windscreen
CWIN = {'CH': {1: [(2.22, 3.48), (5.24, 6.10), (6.20, 7.02)], -1: [(0.72, 1.72), (1.84, 2.94), (3.10, 4.30), (4.44, 5.60), (5.74, 7.00)]},
        'CM': {1: [(-4.18, -3.06), (-2.92, -1.92), (-1.78, -0.84), (0.84, 1.78), (1.92, 2.92), (3.06, 4.18)], -1: [(-4.18, -2.98), (-2.82, -1.62), (-1.46, -0.06), (0.10, 1.46), (1.62, 2.82), (2.98, 4.18)]}}


def cfoot(a):
    """How low the cab's dark glass comes down at u."""
    return np.interp(a, [7.2, 7.6, 8.1, 8.7, 9.2, 10.2], [1.17, 1.15, 1.06, 0.93, 0.875, 0.86])


def cpaint(s):
    a, y, head = s.a, s.y, s.body.name != 'CM'
    s.fill(np.ones_like(y), C.WHITE)
    if s.front:
        x = s.x
        s.fill(s.cov(0.86 - y), INK)
        d = s.rr(-0.70, 0.70, 0.30, 0.845, 0.03)
        s.fill(s.cov(d), C.RED); s.line(d, 0.010, 0x7d2a1e, 0.45)
        s.line(np.where(x < 0.7, y - 0.56, 1.0), 0.010, 0x8a2f20, 0.6)
        s.line(y - 0.862, 0.012, 0x77797e, 0.5)
        street(s, 0.2, 0.9, 0.8)
        return
    if head:                                              # (the field behind the corner has a round front edge)
        way = leans(s)
        stripes(s, [(6.15, None), (3.30 if way > 0 else 3.62, 3.99) if s.o > 0 else (3.0, 4.15), (None, 0.72) if s.o > 0 else (0.75, 1.45)] + ([(4.95, 5.12)] if s.o > 0 else []), 0.2, 0.98, 0.52)
        t = np.clip((y - 0.2) / 0.78, 0, 1)
        s.fill(s.cov(8.32 - 0.62 * t ** 1.7 - (0.16 if way < 0 else 0.0) - a), C.WHITE)
        s.fill(s.cov(cfoot(a) - y) * s.cov(7.22 - a), INK)
        s.line(np.where(a > 7.2, y - cfoot(a) + 0.006, 1.0), 0.010, 0x77797e, 0.45)
    else:
        stripes(s, [(-3.0, -2.1), (1.4, 2.3) if s.o > 0 else (0.6, 1.5), (4.2, None)], 0.2, 0.98, 0.52)
    if head: tlt(s, 2.65 if s.o > 0 else 2.22 + 0.27 * leans(s), 0.60, 0.31, 2)
    elif s.o < 0: tlt(s, -0.95, 0.60, 0.33)
    else: tlt(s, -1.27, 0.60, 0.26, 2)
    s.line(y - 1.055, 0.010, SEAM, 0.45)
    s.seams([2.12, 3.60, 5.14, 7.12, 8.9] if head else [-2.0, -0.8, 0.8, 2.0], 0x9a9ca1, 0.0)
    # the covers over its wheels: a dark gap round each, a notch at its head
    for p, q in ([(5.18, 7.10)] if head else [(-4.18, -2.22), (2.22, 4.18)]):
        d = s.rr(p, q, -0.4, 0.70, 0.03)
        s.ring(d + 0.016, 0.034, 0x141518, 0.95)
        s.fill(s.cov(s.rr((p + q) / 2 - 0.16, (p + q) / 2 + 0.16, 0.675, 0.74, 0.01)), 0x141518, 0.95)
        s.fill(s.cov(d) * s.cov(y - 0.235), 0x2b2c30, 0.9)
        s.ring(s.rr((p + q) / 2 + 0.42, (p + q) / 2 + 0.66, 0.36, 0.56, 0.02), 0.008, 0x9a9ca1, 0.7)
    lids(s, [2.6, 5.0] if head else [-0.9, 1.1], 0.84, 0.98)
    s.door(0.01)
    s.fill(s.cov(y - 0.225), 0x2b2c30)
    street(s, 0.2, 0.95, 0.9)


def cglass(s):
    a, y, head = s.a, s.y, s.body.name != 'CM'
    s.on(np.ones_like(y), 1.0)
    x = s.x
    if s.front:
        s.on(s.cov(y - 1.20 - 0.03 * (x / 0.8) ** 2), 0.05)
        s.pane(np.maximum(s.rr(-0.845, 0.845, 1.17, 2.74, 0.07), 1.19 - y), 0.02, 0.05)
        s.on(s.cov(s.rr(-0.56, 0.56, 2.41, 2.70, 0.03)), 0.05)
        return s.done()
    for i, (p, q) in enumerate(CWIN['CH' if head else 'CM'][s.o]):
        d = s.rr(p, q, 1.20, 2.47, 0.03)
        s.pane(d, 0.024, 0.05)
        if head and s.o > 0 and i == 0: s.on(s.cov(s.rr(p + 0.03, q - 0.03, 2.14, 2.45, 0.02)), 0.05)
        elif i % 2 == 0: s.flap(p + 0.06, q - 0.06, 2.12, 2.42, pale=0.22)
    if head:                                              # (the cab's dark glass runs forward to the white post beside the windscreen, its head rising)
        m = s.cov(7.22 - a) * s.cov(0.965 - x)
        s.on(m, 0.05)
        top = 2.50 + 0.14 * np.clip((a - 7.2) / 1.2, 0, 1)
        s.pane(np.maximum(np.maximum(7.34 - a, 1.03 - x), np.maximum(1.30 - y, y - top + 0.10)), 0, 0.06)
        s.on(s.cov(np.abs(a - 8.02) - 0.022) * m, 0.05)
    return s.done()


def cdoor(s, h):
    """Two leaves of dark glass, their meeting edges red, a thin pale frame round them."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0)
    d = s.rr(-h + 0.012, h - 0.012, 0.262, 2.49, 0.02)
    s.on(s.cov(d), 0.05)
    for w in (-1, 1):
        c = w * h / 2
        g = s.rr(c - h / 2 + 0.060, c + h / 2 - (0.115), 0.36, 2.42, 0.03, a=c + (a - c) * w)
        s.pane(g, 0, 0.05)
        s.on(s.cov(np.abs(a - w * 0.055) - 0.040) * s.cov(d), 1.0, 1.0)
        s.on(s.cov(np.abs(y - 0.98) - 0.022) * s.cov(np.abs(a - c - w * 0.05) - h / 2 + 0.10), 0.06)
        s.on(s.cov(s.rr(c + w * 0.02 - 0.05, c + w * 0.02 + 0.05, 1.56, 1.70, 0.02)), 0.72, 0.5)
    s.stripe(a, 0.020, 0.03)
    q = np.hypot(a - 0.055, y - 1.18)
    s.on(s.cov(q - 0.042), 0.05); s.on(s.cov(q - 0.028), 0.85)
    s.on(s.cov(np.abs(d + 0.010) - 0.008), 0.62)
    return s.done()


def croof(s):
    y, a, head = s.y, s.a, s.body.name != 'CM'
    s.fill(np.ones_like(y), C.WHITE)
    if head:
        top = 2.50 + 0.14 * np.clip((a - 7.2) / 1.2, 0, 1)
        s.fill(s.cov(7.22 - a) * s.cov(0.965 - s.x) * s.cov(y - top - 0.03), INK)
    flat = a < 7.6 if head else np.ones_like(y, bool)
    for h in (2.70, 2.975):
        s.line(np.where(flat, y - h, 1.0), 0.012, 0x73757a, 0.7)
    if head:
        s.line(np.where(y > 2.66, a - 7.6, 1.0), 0.012, 0x73757a, 0.7)
    dashes(s, 3.03, 3.20, 0.52, 0.27, 7.2 if head else 4.40, 0.60 if head else -4.40)
    for u in np.arange(-4.0, 7.4, 1.32):
        s.line(np.where(flat & (y > 2.70), a - u, 1.0), 0.009, 0x8a8c91, 0.5)
    s.fill(ramp(y, 3.27, 3.33) * (s.cov(a - 7.9) if head else 1), 0x9b9da2, 0.85)
    dirt(s, 0.85, 2.95)


# ---------------------------------------------------------------- the newer one: a black mask framed in white, a long black band of glass
def ppaint(s):
    a, y, head = s.a, s.y, s.body.name != 'PM'
    s.fill(np.ones_like(y), C.WHITE)
    if s.front:
        d = s.rr(-0.86, 0.86, 0.26, 0.755, 0.05)
        s.fill(s.cov(d), C.RED); s.line(d, 0.010, 0x7d2a1e, 0.4)
        s.ring(s.rr(-0.16, 0.16, 0.36, 0.55, 0.03), 0.010, 0x8a2f20, 0.8)
        s.fill(s.cov(0.765 - y) * s.cov(s.x - 0.86), INK)
        s.fill(s.cov(y - 0.235), 0x2b2c30)
        street(s, 0.2, 0.8, 0.8)
        return
    top = 0.76
    if head:
        stripes(s, [(8.55, 10.0), (7.35, 8.3), (4.0, 4.75)] + ([(2.2, 3.0)] if s.o < 0 else []) + [(None, 0.95) if s.o > 0 else (0.4, 1.1)], 0.2, top, 0.42)
        cover = [(6.86, 0.2), (7.22, 0.60), (7.62, 0.60), (7.70, 0.54), (8.70, 0.54), (8.78, 0.60), (9.18, 0.60), (9.56, 0.2)]
    else:
        stripes(s, [(-2.6, -1.75), (-0.55, 0.5), (1.6, 2.5)], 0.2, top, 0.42)
        cover = [(-1.42, 0.2), (-1.06, 0.60), (-0.62, 0.60), (-0.54, 0.54), (0.54, 0.54), (0.62, 0.60), (1.06, 0.60), (1.42, 0.2)]
    if head: tlt(s, *((3.18 + 0.06 * leans(s), 0.48, 0.28, 2) if s.o > 0 else (5.87 + 0.07 * leans(s), 0.48, 0.27)))
    p = path(s, cover)
    s.fill(s.cov(p - 0.022), 0x141518, 0.95)
    s.seams([3.7, 7.1, 9.75, 10.6] if head else [-1.8, 1.8], 0x9a9ca1, 0.0)
    s.line(y - 0.845, 0.009, SEAM, 0.45)
    lids(s, [0.8, 4.5, 10.2] if head else [2.2], 0.86, 0.96)
    s.door(0.01)
    s.fill(s.cov(y - 0.225), 0x2b2c30)
    street(s, 0.2, 0.95, 0.9)


def pglass(s):
    a, y, x, head = s.a, s.y, s.x, s.body.name != 'PM'
    s.on(np.ones_like(y), 1.0)
    if s.front:
        d = s.rr(-0.86, 0.86, -0.5, 3.02, 0.16)
        s.on(s.cov(d), 0.05)
        s.pane(s.rr(-0.80, 0.80, 1.28, 2.62, 0.10), 0, 0.07)
        s.stripe(np.where(x < 0.8, y - 1.245, 1.0), 0.010, 0.24)
        for w in (-1, 1):                                 # (what its lamps sit in)
            s.on(s.cov(np.abs(s.rr(w * 0.54 - 0.21, w * 0.54 + 0.21, 1.01, 1.18, 0.07)) - 0.006), 0.30)
        return s.done()
    end = np.maximum(1.035 - x, -9.0) if head else np.maximum(np.abs(a) - 2.62, -9.0)
    k = 0.10                                              # (the band's front end is rounded)
    ex, ey = end + k, np.abs(y - 1.735) - 0.715 + k
    d = np.where((a > 9.0) | (not head), np.hypot(np.maximum(ex, 0), np.maximum(ey, 0)) + np.minimum(np.maximum(ex, ey), 0) - k, np.abs(y - 1.735) - 0.715)
    if head: d = np.maximum(d, 0.52 - a)
    s.on(s.cov(d), 0.05)
    us = [0.52, 1.24, 2.56, 3.80, 5.04, 6.36, 7.75, 9.10, 9.95] if head else [-2.62, -1.31, 0.0, 1.31, 2.62]
    for p, q in zip(us, us[1:]):
        if s.o > 0 and head and not s.free((p + q) / 2, 0.02): continue
        s.pane(s.rr(p + 0.035, q - 0.035, 1.12, 2.37, 0.05), 0, 0.05)
        if (q - p) > 1.0 and int(round(q * 3)) % 2: s.flap(p + 0.09, q - 0.09, 2.03, 2.32, pale=0.17)
        s.stripe(np.where(d < 0, a - q, 1.0), 0.010, 0.20)
    if head:
        s.pane(np.maximum(np.maximum(10.05 - a, 1.09 - x), np.maximum(1.16 - y, y - 2.34)), 0, 0.05)
    return s.done()


def pdoor(s, h):
    """Leaves of black glass down to the step."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0)
    d = s.rr(-h + 0.006, h - 0.006, 0.262, 2.45, 0.02)
    s.on(s.cov(d), 0.05)
    for w in (-1, 1):
        c = w * h / 2
        s.pane(s.rr(c - h / 2 + 0.055, c + h / 2 - 0.055, 0.38, 2.37, 0.05), 0, 0.05)
        s.on(s.cov(np.abs(np.abs(a - c) - h / 2 + 0.020) - 0.006) * s.cov(d), 0.26)
        s.on(s.cov(s.rr(c - 0.06, c + 0.06, 1.52, 1.66, 0.02)), 0.72, 0.5)
    s.stripe(a, 0.022, 0.42)
    q = np.hypot(np.abs(a) - 0.07, y - 1.16)
    s.on(s.cov(q - 0.034), 0.80, 1.0)
    return s.done()


def proof(s):
    y, a, head = s.y, s.a, s.body.name != 'PM'
    s.fill(np.ones_like(y), C.WHITE)
    s.line(np.where((a < 10.3) | (not head), y - 2.90, 1.0), 0.011, 0x73757a, 0.6)
    dashes(s, 3.02, 3.20, 0.50, 0.26, 9.9 if head else 2.55, 0.55 if head else -2.55)
    for u in np.arange(-2.6, 10.5, 1.31):
        s.line(np.where(y > 2.52, a - u, 1.0), 0.009, 0x8a8c91, 0.45)
    s.fill(ramp(y, 3.27, 3.33) * (s.cov(a - 9.6) if head else 1), 0xa3a5aa, 0.85)
    dirt(s, 0.75, 2.95)


# ---------------------------------------------------------------- the old one, red and white, and the blue festive one
KWIN = {1: [(-3.95, -3.44), (-1.96, -0.88), (-0.74, 0.56), (2.12, 2.96)], -1: [(-3.98, -2.86), (-2.70, -1.42), (-1.26, 0.02), (0.18, 1.46), (1.62, 2.50), (2.62, 3.04)]}
KMWIN = {1: [(-3.40, -2.30), (-2.16, -1.08), (0.50, 1.80), (1.94, 3.40)], -1: [(-3.40, -2.12), (-1.98, -0.74), (-0.60, 0.62), (0.76, 2.00), (2.14, 3.40)]}
SILL, HEAD = 1.45, 2.52


def kpaint(s):
    a, y, mid = s.a, s.y, s.body.name == 'KM'
    s.fill(np.ones_like(y), C.WHITE)
    if s.front:
        s.band(0.2, 1.05, C.RED)
        s.line(y - 1.05, 0.010, 0x8a2f20, 0.4)
        s.line(np.where(s.x < 0.8, y - 0.70, 1.0), 0.010, 0x8a2f20, 0.6)
        tlt(s, 0.0, 1.19, 0.18)
        street(s, 0.42, 0.95, 1.1)
        return
    if mid:
        stripes(s, [(None, -2.7), (-1.9, -1.10), (0.42, 1.0) if s.o > 0 else (0.0, 0.9), (2.2, 3.1)], 0.3, 0.92, 0.42)
        s.line(y - 0.98, 0.009, SEAM, 0.4)
    else:
        stripes(s, [(2.20 if s.o > 0 else 2.55, None), (-0.55 if s.o > 0 else -1.05, 0.62 if s.o > 0 else 1.0), (-2.02, -1.10) if s.o > 0 else (-1.9, -1.4), (None, -3.75)], 0.3, 1.05, 0.40)
        s.line(y - 0.76, 0.010, SEAM, 0.4)
        if s.o < 0:                                       # (louvres behind the cab)
            for p in (1.28, 1.72, 2.16):
                for i in range(6):
                    s.line(np.where(np.abs(a - p) < 0.17, y - 1.02 - 0.038 * i, 1.0), 0.016, 0x6d6f74, 0.85)
        for u in ([-3.1, 0.3] if s.o < 0 else [-1.85]):
            q = np.hypot(a - u, y - 1.22)
            s.fill(s.cov(q - 0.040), 0x55575c, 0.9); s.fill(s.cov(q - 0.026), 0xd9c36a)
        tlt(s, -0.72 if s.o > 0 else -1.4, 1.215, 0.235)
    s.seams([-3.3, -1.3, 0.1, 2.05] if not mid else [-2.2, 0.45, 1.9], 0x9a9ca1, 0.0)
    s.door(0.02)
    s.fill(s.cov(y - 0.445), 0x3a3b40, 0.7)
    street(s, 0.42, 1.15, 1.2)


def kglass(s):
    a, y, x, name = s.a, s.y, s.x, s.body.name
    blue, mid = name == 'RH', name == 'KM'
    s.on(np.ones_like(y), 1.0, 0.0)
    foot = 1.14 if mid else SILL
    r = 0.05 if blue or mid else 0.13
    if s.front:
        s.pane(s.rr(-0.86, 0.86, 1.41, 2.74, 0.11), 0.038, 0.03)
        s.on(s.cov(s.rr(-0.56, 0.56, 2.43, 2.73, 0.02)), 0.05)
        return s.done()
    for i, (p, q) in enumerate((KMWIN if mid else KWIN)[s.o]):
        d = s.rr(p, q, foot, HEAD, r)
        s.pane(d, 0.036, 0.02)
        s.on(s.cov(np.abs(y - 2.20) - 0.014) * s.cov(d), 0.55)
        if not mid and s.o > 0 and i == 1: s.on(s.cov(s.rr(p + 0.05, q - 0.05, 2.22, 2.48, 0.02)), 0.05)
    if not mid:                                           # (the cab's window: to the post beside the screen)
        s.pane(np.maximum(s.rr(3.14, 5.5, foot, HEAD, r), 0.945 - x), 0.036, 0.02)
        s.on(s.cov(np.abs(y - 1.92) - 0.012) * s.cov(np.maximum(s.rr(3.14, 5.5, foot, HEAD, r), 0.945 - x)), 0.45)
        s.pane(np.maximum(x - 0.86, np.maximum(1.41 - y, y - 2.74)) + 99 * (a < 3.6), 0.038, 0.02)
    return s.done()


def kdoor(s, h):
    """Four narrow leaves, a tall pane over a tall pane in each; the low middle's two broad ones."""
    a, y, blue, mid = s.a, s.y, s.body.name == 'RH', s.body.name == 'KM'
    s.on(np.ones_like(y), 1.0, 0.0)
    n = 2 if mid else 4
    f = 0.44 if mid else 0.46
    s.on(s.cov(s.rr(-h + 0.004, h - 0.004, f, 2.49, 0.03)), 0.10)
    for i in range(n):
        w = 2 * h / n; c = -h + w * (i + 0.5)
        leaf = s.cov(s.rr(c - w / 2 + 0.008, c + w / 2 - 0.008, f + 0.02, 2.475, 0.02))
        s.on(leaf, 0.98, 0.0)
        if blue: s.on(leaf * s.cov(y - 1.36), 1.0, 1.0)
        for b0, b1 in ((f + 0.17, 1.30), (1.44, 2.38)):
            s.pane(s.rr(c - w / 2 + 0.062, c + w / 2 - 0.062, b0, b1, 0.06), 0.020, 0.02)
    for i in range(1, n):
        s.stripe(a + h - i * 2 * h / n, 0.016, 0.03)
    s.on(s.cov(y - f - 0.012), 0.42)
    return s.done()


def kroof(s):
    y, a, mid = s.y, s.a, s.body.name == 'KM'
    s.fill(np.ones_like(y), C.WHITE)
    s.line(y - 2.66, 0.012, SEAM, 0.5)
    dashes(s, 2.72, 2.81, 0.50, 0.27, 2.9 if not mid else 3.5, -4.2 if not mid else -3.5)
    s.fill(ramp(y, 2.90, 2.96) * (s.cov(a - 3.4) if not mid else 1), 0xa3a5aa, 0.85)
    for u in np.arange(-3.9, 4.0, 1.28):
        s.line(np.where(y > 2.84, a - u, 1.0), 0.011, 0x7d7f84, 0.5)
    dirt(s, 1.15, 2.76)


def badge(s, a0, a1, b0, b1, cut=0.085):
    """A thin white frame whose corners are cut out round."""
    d = s.rr(a0, a1, b0, b1)
    for u in (a0, a1):
        for v in (b0, b1):
            d = np.maximum(d, cut - np.hypot(s.a - u, s.b - v))
    s.fill(s.cov(np.abs(d) - 0.010), C.WHITE)


def rpaint(s):
    a, y = s.a, s.y
    s.fill(np.ones_like(y), C.BLUE)
    s.fill(s.cov(1.345 - y), C.WHITE)
    s.fill(s.cov(y - 0.70), C.SLATE)
    s.line(y - 0.715, 0.030, C.WHITE)
    if s.front:
        badge(s, -0.50, 0.50, 0.80, 1.27)
        tlt(s, 0.0, 1.035, 0.36, 0, C.WHITE)
    else:
        for p, q in ([(-1.90, 0.52), (2.14, 3.0), (-4.18, -3.46)] if s.o > 0 else [(-4.12, -2.92), (-2.70, -0.10), (2.05, 3.0)]):
            badge(s, p, q, 0.82, 1.26)
        tlt(s, -0.69 if s.o > 0 else -1.4, 1.04, 0.27, 1, C.WHITE)
        if s.o < 0:
            for p in (0.36, 0.82, 1.28):
                for i in range(6):
                    s.line(np.where(np.abs(a - p) < 0.17, y - 0.92 - 0.038 * i, 1.0), 0.016, 0x123f68, 0.85)
        s.door(0.02)
    street(s, 0.42, 1.1, 1.1)


def rroof(s):
    y, a = s.y, s.a
    s.fill(np.ones_like(y), C.WHITE)
    s.fill(s.cov(2.735 - y), C.SLATE)
    s.line(y - 2.725, 0.014, 0x2b2c30, 0.6)
    for u in np.arange(-3.9, 4.0, 1.28):
        s.line(np.where(y > 2.76, a - u, 1.0), 0.011, 0x33363b, 0.6)
    dirt(s, 0.75, 2.85, 0x8b8478)


# ---------------------------------------------------------------- the train: orange, a dark band of windows, white strokes round its doors
EWIN = {'EE': [(-9.15, -7.95), (-7.65, -6.35), (-6.05, -4.75), (-2.15, -0.85), (-0.25, 1.05), (1.55, 2.95, 1.62, 2.50)],
        'EM': [(-7.75, -6.55), (-6.25, -4.95), (-4.65, -3.35), (-3.05, -1.35), (1.35, 2.75), (3.15, 4.45), (4.85, 6.15), (6.55, 7.75)]}
BAND = 0.255                                              # (the dark band as the glass charts say it)


def bent(s, pts, n=24):
    """How far each dot is from a smooth curve through these places, and how far along it (0 to 1) the nearest is."""
    from scipy.interpolate import PchipInterpolator
    P = np.array(pts, float); t = np.linspace(0, 1, len(P))
    f = [PchipInterpolator(t, P[:, i])(np.linspace(0, 1, n)) for i in (0, 1)]
    d, at = np.full_like(s.y, 9.0), np.zeros_like(s.y)
    for i in range(n - 1):
        a, b, x, y = f[0][i], f[1][i], f[0][i + 1] - f[0][i], f[1][i + 1] - f[1][i]
        q = np.clip(((s.a - a) * x + (s.y - b) * y) / (x * x + y * y), 0, 1)
        e = np.hypot(s.a - a - q * x, s.y - b - q * y)
        at = np.where(e < d, (i + q) / (n - 1), at); d = np.minimum(d, e)
    return d, at


def strokes(s):
    """The white strokes: [how far outside each a dot lies]. Two broad ones fall away forward from the door's foot, a thin one rises behind it, one loops over it."""
    end = s.body is C.B_EE
    o = -3.5 if end else 0.0
    out = []
    for p, q, w in ((( o + 0.72, 1.40), (o + 3.35, 0.30), 0.105), ((o + 2.05, 1.18), (o + 4.75, 0.28), 0.115)):
        d, t = bent(s, [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.02), q], 6)
        out.append(d - w * (0.55 + 0.6 * t))
    d, t = bent(s, [(o - 0.74, 2.30), (o - 1.7, 2.62), (o - 3.0, 2.80), (o - 4.8, 2.79)])
    out.append(d - 0.052 * (1 - t) ** 0.6)
    d, t = bent(s, [(o - 0.72, 2.56), (o - 1.15, 2.78), (o - 1.22, 3.02), (o - 0.6, 3.30), (o + 1.0, 3.52), (o + 3.4, 3.62)])
    out.append(d - 0.075 * (1 - t) ** 0.5)
    return out


def nose(s):
    """The white line round the nose: it widens behind the cab and turns back on itself over the wheels."""
    d, t = bent(s, [(10.4, 1.17), (8.6, 1.15), (6.4, 1.13), (4.0, 1.10), (2.55, 0.98)])
    return d - (0.045 + 0.075 * ramp(t, 0.55, 0.9)) * (1 - ramp(t, 0.94, 1.0) * 0.6)


def lower(s):
    """The windows' dark band: round at its front end; how far each dot is outside it."""
    end = s.body is C.B_EE
    y0, y1 = 1.03, 2.60
    if not end: return np.maximum(y0 - s.y, s.y - y1)
    r = (y1 - y0) / 2
    a = np.maximum(s.a - 3.15, 0) / 1.35
    return np.hypot(a, (s.y - y0 - r)) - r


def upper(s):
    """The thin dark band under the roof, which widens and comes down to the cab's windows."""
    if s.body is not C.B_EE: return np.maximum(3.04 - s.y, s.y - 3.24)
    t = np.clip((s.a - 2.2) / 3.4, 0, 1); t = t * t * (3 - 2 * t)
    foot = 3.04 - 1.30 * t
    front = s.a - (9.05 - 1.30 * np.clip((s.y - 1.74) / 1.4, 0, 1) ** 1.25)
    return np.maximum(np.maximum(foot - s.y, s.y - 3.24), front * 0.8)


def epaint(s):
    a, y, x = s.a, s.y, s.x
    s.fill(np.ones_like(y), C.ORANGE)
    if s.front:
        s.fill(s.cov(1.335 - y - 0.06 * (x / 1.2) ** 2) * s.cov(x - 1.34), 0x17181c)
        s.line(np.abs(y - 1.17) - 0.045, 0.012, C.WHITE); s.fill(s.cov(np.abs(y - 1.17) - 0.048), C.WHITE)
        d = s.rr(-0.52, 0.52, 0.2, 1.10, 0.04)
        s.fill(s.cov(d), 0x1d1e22)
        s.fill(s.cov(y - 0.42), 0x2b2c30)
        street(s, 0.34, 1.0, 0.9)
        return
    s.fill(s.cov(lower(s)), C.GRAPHITE)
    for d in strokes(s): s.fill(s.cov(d), C.WHITE)
    if s.body is C.B_EE: s.fill(s.cov(nose(s)), C.WHITE)
    s.seams([-8.9, -6.2, -1.9, 1.3, 6.35] if s.body is C.B_EE else [-6.4, -3.2, 3.0, 6.4], 0x8f3d1c, 0.0)
    s.fill(s.cov(y - 0.44), 0x33353a)
    s.door(0.04, 0x2c2d32, 0.018)
    street(s, 0.34, 1.3, 1.1)


def eglass(s):
    a, y, x, end = s.a, s.y, s.x, s.body is C.B_EE
    s.on(np.ones_like(y), 1.0, 1.0)
    if s.front:                                           # (the black windscreen: broad at its foot, its shoulders drawn in upwards)
        w = 1.34 - 0.30 * np.clip((y - 1.5) / 1.95, 0, 1) ** 1.3
        s.on(s.cov(x - w), 0.05)
        s.pane(np.maximum(x - w + 0.08, np.maximum(1.78 - y, y - 3.05)), 0, 0.06)
        s.stripe(np.where(x < w, y - 1.76, 1.0), 0.010, 0.2)
        return s.done()
    s.on(s.cov(lower(s)), BAND)
    s.on(s.cov(upper(s)), BAND)
    for q in EWIN[s.body.name]:
        p0, p1, y0, y1 = q if len(q) > 2 else (*q, 1.16, 2.36)
        d = s.rr(p0, p1, y0, y1, 0.07)
        s.pane(d, 0.034, 0.03)
        if len(q) == 2: s.on(s.cov(np.abs(y - 2.06) - 0.011) * s.cov(d), 0.22)
    for d in strokes(s): s.on(s.cov(d), 0.985)
    if end:
        s.on(s.cov(nose(s)), 0.985)
        s.on(s.cov(np.abs(s.rr(6.42, 7.02, 1.2, 2.86, 0.06)) - 0.008), 0.12)
        s.pane(s.rr(6.55, 6.90, 1.86, 2.66, 0.08), 0.03, 0.03)          # (the driver's door's window, then the cab's, cut slantwise by the nose)
        s.pane(np.maximum(np.maximum(7.20 - a, a - (8.86 - 1.0 * np.clip((y - 1.84) / 0.9, 0, 1) ** 1.2)), np.maximum(1.86 - y, y - 2.68)), 0.03, 0.03)
    return s.done()


def edoor(s, h):
    """White leaves, a tall dark pane with round corners in each."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0, 1.0)
    s.on(s.cov(s.rr(-h, h, 0.4, 2.70, 0.02)), 0.97)
    for w in (-1, 1):
        s.pane(s.rr(w * 0.335 - 0.17, w * 0.335 + 0.17, 1.02, 2.46, 0.12), 0.035, 0.03)
    s.stripe(a, 0.018, 0.06); s.stripe(np.abs(a) - h, 0.030, 0.05); s.stripe(y - 2.70, 0.026, 0.06)
    q = np.hypot(np.abs(a) - 0.075, y - 1.34)
    s.on(s.cov(q - 0.040), 0.08); s.on(s.cov(q - 0.026), 0.62)
    s.on(s.cov(y - 0.60), 0.30); s.on(s.cov(np.abs(y - 0.605) - 0.012), 0.85, 1.0)
    return s.done()


def eroof(s):
    y, a, end = s.y, s.a, s.body is C.B_EE
    s.fill(np.ones_like(y), C.ORANGE)
    s.fill(s.cov(upper(s)), C.GRAPHITE)
    for d in strokes(s): s.fill(s.cov(d), C.WHITE)
    s.line(y - 3.47, 0.012, 0x8f3d1c, 0.6)
    hood = s.cov(3.66 - y - (0.0 if not end else 0.28 * ramp(a, 4.6, 6.4)))       # (the dark roof comes lower as the hood over the windscreen)
    s.fill(hood, 0x4d5157)
    s.line(np.where(hood > 0.5, y - 3.90, 1.0), 0.012, 0x2b2c30, 0.6)
    for u in np.arange(-9.2, 6.6, 1.6):
        s.line(np.where(y > 3.68, a - u, 1.0), 0.012, 0x2b2c30, 0.5)
    dirt(s, 1.0, 3.60, 0x8b8478)


KINDS = {'C': (cpaint, cglass, cdoor, croof), 'P': (ppaint, pglass, pdoor, proof), 'K': (kpaint, kglass, kdoor, kroof), 'R': (rpaint, kglass, kdoor, rroof), 'E': (epaint, eglass, edoor, eroof)}


# ---------------------------------------------------------------- together
def sets():
    """What stands beside what while the shade is worked out."""
    return [[(C.chead(2), C.JC), (C.cmid(2), 0.0)], [(C.ctail(2), 0.0)], [(C.phead(2), C.JP), (C.pmid(2), 0.0)], [(C.ptail(2), 0.0)], [(C.khead(2), 0.0)], [(C.ktail(2), 0.0)], [(C.kmid(2), 0.0)],
            [(C.rhead(2), 0.0)], [(C.rtail(2), 0.0)], [(C.eend(2), 0.0)], [(C.emid(2), 0.0)]]


VIEWS = {'c': {'c': ((23.8, 5.2, 1.8), (13.7, 0.3, 1.7), 40), 'cside': ((6.5, 14, 1.9), (6.5, 0, 1.75), 26), 'croof': ((19, 8, 6.5), (10, 0, 2.6), 34), 'cnose': ((19.5, 2.4, 1.7), (14.7, 0.2, 1.75), 32), 'cleft': ((21, -8, 2.0), (10, 0, 1.7), 34), 'ctail': ((-22, 7, 2.0), (-11, 0, 1.7), 34)},
         'p': {'p': ((23.6, 5.2, 1.8), (13.6, 0.3, 1.7), 40), 'pside': ((7.5, 14, 1.9), (7.5, 0, 1.75), 26), 'proof': ((19, 8, 6.5), (10, 0, 2.6), 34), 'pnose': ((19.3, 2.4, 1.7), (14.5, 0.2, 1.75), 32), 'pleft': ((21, -8, 2.0), (10, 0, 1.7), 34)},
         'k': {'k': ((21.6, 5.0, 1.8), (12.0, 0.3, 1.6), 40), 'kside': ((8, 13, 1.9), (8, 0, 1.65), 26), 'kroof': ((17, 8, 6.5), (8, 0, 2.4), 34), 'knose': ((17.8, 2.4, 1.7), (13.0, 0.1, 1.6), 32), 'kleft': ((19, -8, 2.0), (9, 0, 1.6), 34), 'kmid': ((3, 12, 1.9), (-3, 0, 1.6), 26)},
         'r': {'r': ((18.0, 5.0, 1.8), (8.0, 0.3, 1.6), 40), 'rside': ((4, 13, 1.9), (4, 0, 1.65), 28), 'rleft': ((15, -8, 2.0), (5, 0, 1.6), 34)},
         'e': {'e': ((17.5, 5.5, 2.0), (8.2, 0.4, 2.0), 40), 'eside': ((1, 14, 2.1), (1, 0, 2.1), 24), 'eroof': ((14, 9, 7.5), (4, 0, 2.9), 34), 'enose': ((15.5, 3.0, 2.1), (9.4, 0.1, 2.0), 32), 'emid': ((-10, 9, 2.4), (-20, 0, 2.1), 26)}}


def cars(q, g):
    """What stands in the studio of a kind."""
    S, J = C.SK, C.JK
    return {'c': lambda: [(C.chead(2), C.JC, 0, 1, g), (C.cmid(2), 0, 0, 1, g), (C.ctail(2), -C.JC, 0, -1, g)],
            'p': lambda: [(C.phead(2), C.JP, 0, 1, g), (C.pmid(2), 0, 0, 1, g), (C.ptail(2), -C.JP, 0, -1, g)],
            'k': lambda: [(C.khead(2), J + S, 0, 1, g), (C.kmid(2), 0, 0, 1, g), (C.ktail(2), -J - S, 0, -1, g)],
            'r': lambda: [(C.rhead(2), S, 0, 1, g), (C.rtail(2), -S, 0, -1, g)],
            'e': lambda: [(C.eend(2), 0, 0, 1, g), (C.emid(2), -18.74, 0, 1, g)]}[q]()


def main(args):
    K.main(args, C, KINDS, OUT, sets, VIEWS, cars)
