"""What is painted on Helsinki's trams, trains and metro, and the shade where their shapes meet (railcars.py says how the bodies lie in the picture and how to
run this; carpaint.py how paint is worked out)."""
import os

import numpy as np

import carpaint as K
import railcars as C
from carpaint import dirt
from trampaint import noise, ramp, street

OUT = os.path.join(C.HERE, '..', '..', '..', 'public', 'data', 'hel', 'bake', 'railcars.webp')
INK, RUBBER, SEAM = C.INK, C.RUBBER, 0x55555c


# ---------------------------------------------------------------- the low floor tram: green, a yellow line that dips round its nose, a black band of glass, yellow over it
AWIN = {'AH': {1: [(0.55, 1.62), (3.24, 4.70), (4.80, 6.40)], -1: [(0.55, 1.92), (2.04, 3.62), (3.74, 5.32), (5.44, 7.02)]},
        'AM': {1: [(-4.36, -2.66), (-2.54, -0.82), (0.82, 2.54), (2.66, 4.36)], -1: [(-4.36, -2.70), (-2.58, -0.92), (-0.80, 0.80), (0.92, 2.58), (2.70, 4.36)]}}
AJ = {'AH': [1.70, 3.16, 4.75, 6.44, 7.62], 'AM': [-2.6, -0.76, 0.76, 2.6]}


def adip(s):
    """The yellow line's height: level along the side, down under the lamps round the nose, a dip in its middle."""
    if not s.front:
        return np.full_like(s.y, 1.262)
    return 0.985 + 0.275 * ramp(s.x, 0.50, 1.13) - 0.035 * (1 - ramp(s.x, 0.0, 0.42))


def apaint(s):
    y, head = s.y, s.body is C.B_AH
    s.fill(np.ones_like(y), C.GREEN)
    at = adip(s)
    s.fill(s.cov(at - y), INK)
    if not s.front:
        s.seams(AJ[s.body.name])
        for u in ([1.0, 3.6, 4.6] if head else [-4.2, 4.2]):        # (round covers, an orange lamp here and there)
            if s.free(u, 0.1):
                d = np.hypot(s.a - u, y - 0.98) - 0.055
                s.ring(d, 0.012, 0x10492d, 0.8); s.line(np.where(np.abs(s.a - u) < 0.03, y - 0.98, 1.0), 0.012, 0x10492d, 0.7)
        for u in ([1.9, 5.75] if head else [-4.0, -1.0, 1.0, 4.0]):
            if s.free(u, 0.08):
                d = s.rr(u - 0.06, u + 0.06, 1.12, 1.165, 0.02)
                s.fill(s.cov(d - 0.012), INK, 0.8); s.fill(s.cov(d), 0xe08a3a)
        # the plates over its wheels: a dark gap round each, one long one with two lids
        for a, b in ([(3.35, 6.35)] if head else [(-4.05, -0.92), (0.92, 4.05)]):
            d = s.rr(a, b, -0.4, 0.86, 0.09)
            s.ring(d + 0.012, 0.026, 0x0c0d0f, 0.95)
            for q in ((a + b) / 2,):
                s.line(np.where(d < 0, s.a - q, 1.0), 0.012, 0x0c3b24, 0.9)
            for q in (a + 0.18, b - 0.18, (a + b) / 2 - 0.14, (a + b) / 2 + 0.14):
                s.fill(s.cov(np.hypot(s.a - q, y - 0.72) - 0.016), 0x0c3b24, 0.8)
            s.fill(s.cov(d) * s.cov(y - 0.335), 0x101114, 0.92)
        s.door()
    else:
        s.line(y - 0.545, 0.012, 0x0e4429, 0.8)
        for w in (-1, 1):                                 # (the ovals its lamps sit in)
            c = s.rr(w * 0.68 - 0.265, w * 0.68 + 0.265, 1.075, 1.225, 0.074, b=y - 0.05 * (s.x - 0.68))
            s.fill(s.cov(c - 0.014), 0x3b3d42); s.fill(s.cov(c), 0x0c0d0f)
        s.ring(s.rr(-0.20, 0.20, 0.30, 0.47, 0.03) - 0.006, 0.010, 0x0e4429, 0.8)
    s.line(y - at + 0.004, 0.034, C.YELLOW)
    s.line(y - at - 0.020, 0.010, 0x2b2b31, 0.6)
    s.fill(s.cov(y - 0.225), 0x25252a)
    street(s, 0.2, 1.05, 0.9)


def aglass(s):
    a, y, head = s.a, s.y, s.body is C.B_AH
    if s.front:
        x = s.x
        post = 0.905 - 0.05 * (y - 1.3)                   # (the windscreen, then a dark post, then the pane that runs on round the corner)
        s.pane(np.maximum(s.rr(-1.4, 1.4, 1.335, 2.70, 0.12), x - post), 0, 0.07)
        s.stripe(y - 1.325, 0.010, 0.22, 0, 0.7)
        s.pane(np.maximum(np.maximum(post + 0.085 - x, 1.43 - y), y - 2.38), 0, 0.05)
        return s.done()
    wins = AWIN[s.body.name][s.o]
    for i, (p, q) in enumerate(wins):
        s.pane(s.rr(p, q, 1.335, 2.355, 0.055), 0, 0.05)
        if (i + (s.o > 0)) % 2 == 0:
            s.flap(p + 0.07, q - 0.07, 2.05, 2.33)
    for u in AJ[s.body.name] if s.o > 0 else [(p[1] + q[0]) / 2 for p, q in zip(wins, wins[1:])]:
        if s.free(u): s.stripe(a - u, 0.012, 0.30)
    if head:                                              # (the cab's window)
        s.pane(np.maximum(np.maximum((7.68 if s.o > 0 else 7.16) - a, 1.43 + 0.10 * (a - 7.3) - y), y - 2.38), 0, 0.05)
    s.stripe(y - 1.285, 0.010, 0.20, 0, 0.6)
    s.on(s.cov(np.maximum(2.392 - y, 0)), 1.0, 1.0)      # (the yellow over the glass begins)
    s.stripe(y - 2.392, 0.012, 0.10, 0, 0.8)
    return s.done()


def adoor(s, h):
    """A door from step to head: dark leaves to the floor in broad yellow frames."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 0.05)
    n = 2 if h > 0.6 else 1
    s.on(s.cov(np.maximum(2.392 - y, 0)), 1.0, 1.0)
    w = 2 * h / n
    for i in range(n):
        c = -h + w * (i + 0.5)
        e = s.rr(c - w / 2, c + w / 2, 0.265, 2.385, 0.0)
        s.on(s.cov(e), 1.0, 1.0)                          # (the leaf's frame)
        g = s.rr(c - w / 2 + 0.066, c + w / 2 - 0.066, 0.42, 2.31, 0.07)
        s.pane(g, 0.012, 0.04)
        s.on(s.cov(np.abs(a - c) - w / 2 + 0.05) * s.cov(np.abs(y - 1.30) - 0.011), 0.45)
        s.on(s.cov(s.rr(c - 0.075, c + 0.075, 1.50, 1.65, 0.02)), 0.80); s.on(s.cov(s.rr(c - 0.055, c + 0.055, 1.52, 1.63, 0.02)), 0.36)       # (a sticker)
    for i in range(1, n):
        s.stripe(a - (-h + w * i), 0.018, 0.03)
    s.on(s.cov(s.rr(-h, h, 0.0, 0.262)), 0.10); s.on(s.cov(np.abs(y - 0.262) - 0.012), 0.75, 1.0)
    q = np.hypot(a - (0.0 if n > 1 else h - 0.033), y - 1.06)
    s.on(s.cov(q - 0.045), 0.06); s.on(s.cov(q - 0.030), 0.75, 0.5); s.on(s.cov(q - 0.014), 0.95)
    s.stripe(np.abs(a) - h, 0.026, 0.04)
    s.stripe(y - 2.392, 0.014, 0.08)
    return s.done()


def aroof(s):
    y, a, head = s.y, s.a, s.body is C.B_AH
    s.fill(np.ones_like(y), C.YELLOW)
    nose = a > 7.55 if head else np.zeros_like(y, bool)
    s.band(2.70, 2.80, 0xb8babd); s.line(y - 2.70, 0.012, 0x6b5a2a, 0.7)
    for i in range(3):
        s.line(np.where(nose, 1.0, y - 2.725 - 0.025 * i), 0.008, 0x77797d, 0.7)
    s.fill(s.cov(2.80 - y), 0x4a4c51)
    # the fairing along the roof's edge: louvres in lengths
    slats = s.cov(np.abs(((s.b * 1.0) % 0.034) - 0.017) - 0.007)
    s.fill(np.where((y > 2.83) & (y < 3.12), slats, 0), 0x2b2c31, 0.85)
    for u in np.arange(-4.4, 8.0, 1.1):
        s.line(np.where((y > 2.80) & (y < 3.15), a - u, 1.0), 0.03, 0x5c5e64)
    s.fill(s.cov(3.145 - y), 0xb5b8bd)
    for u in np.arange(-4.4, 9.0, 1.1):
        s.line(np.where(y > 3.15, a - u, 1.0), 0.010, 0x6d6f74, 0.7)
    s.line(y - 3.15, 0.012, 0x2b2c31, 0.7)
    if head:                                              # (the silver hood over the driver, and the black under its brow)
        s.fill(s.cov(7.55 - a) * np.where(a < 7.7, s.cov(2.80 - y), 1.0), 0xc3c6ca)
        s.line(np.where(y > 2.80, a - 7.55, 1.0), 0.014, 0x55575c, 0.9)
    dirt(s, 0.95, 2.85)


# ---------------------------------------------------------------- the older one: green to the windows, an ochre cream over them and over the roof's edge
OWIN = {'OH': {1: [(0.42, 1.36), (2.93, 4.18), (4.30, 5.55), (5.67, 6.92)], -1: [(0.42, 1.36)] + [(1.48 + 1.27 * i, 2.63 + 1.27 * i) for i in range(5)] + [(7.83, 8.45)]},
        'OM': {1: [(-2.72, -1.84), (-1.72, -0.86), (0.86, 1.72), (1.84, 2.72)], -1: [(-2.72, -1.70), (-1.58, -0.56), (-0.44, 0.44), (0.56, 1.58), (1.70, 2.72)]}}


def low_sill(s):
    """The older tram's middle: how low its windows' cut lower edges lie at u."""
    return np.where(np.abs(s.a) < 1.78, 1.18, 1.50)


def opaint(s):
    y, head = s.y, s.body is C.B_OH
    s.fill(np.ones_like(y), C.OGREEN)
    if s.front:
        s.fill(s.cov(1.415 - y), C.CREAM)
        s.line(y - 1.415, 0.010, 0x24382c, 0.7)
        s.ring(s.rr(-0.52, 0.52, 0.72, 1.30, 0.05), 0.010, 0x123d2a, 0.75)
        for i in range(5):
            s.line(np.where(s.x < 0.30, y - 0.80 - 0.035 * i, 1.0), 0.014, 0x0f3222, 0.8)
    else:
        if head: s.fill(s.cov(1.415 - y), C.CREAM)
        s.line(y - (1.415 if head else 1.09), 0.010, 0x24382c, 0.6)
        s.seams([1.42, 2.88, 4.24, 5.6, 6.98, 8.5] if head else [-1.78, 1.78, -0.8, 0.8], 0x123d2a, 0.2)
        for u in ([1.6, 4.0, 7.2] if head else [-2.3, 2.3]):
            if s.free(u, 0.24):
                s.ring(s.rr(u - 0.2, u + 0.2, 0.86, 1.18, 0.03), 0.009, 0x123d2a, 0.7)
        s.line(y - 0.76, 0.012, 0x123d2a, 0.55)
        for u in ([1.0, 6.1] if head else [-2.0, 2.0]):
            if s.free(u, 0.1):
                d = s.rr(u - 0.05, u + 0.05, 1.29, 1.34, 0.02) if head else s.rr(u - 0.05, u + 0.05, 0.96, 1.01, 0.02)
                s.fill(s.cov(d - 0.01), INK, 0.8); s.fill(s.cov(d), 0xe08a3a)
        s.door(0.03)
    s.fill(s.cov(y - 0.46), 0x20352a, 0.7)
    street(s, 0.42, 1.3, 1.25)


def oglass(s):
    a, y, head = s.a, s.y, s.body is C.B_OH
    s.on(np.ones_like(y), 1.0, 1.0)
    if s.front:
        s.pane(s.rr(-0.93, 0.93, 1.55, 2.735, 0.14), 0.045, 0.02)
        s.on(s.cov(s.rr(-0.68, 0.68, 2.42, 2.73, 0.03)), 0.05)
        return s.done()
    if head:
        wins = OWIN['OH'][s.o]
        for p, q in wins:
            s.pane(s.rr(p, q, 1.60, 2.44, 0.10), 0.032, 0.02)
            s.on(s.cov(np.abs(y - 2.13) - 0.015) * s.cov(s.rr(p, q, 1.60, 2.44, 0.10)), 0.50)
            s.on(s.cov(np.abs(a - (p + q) / 2) - 0.012) * s.cov(2.13 - y) * s.cov(y - 2.44), 0.50)
        s.pane(np.maximum(s.rr(8.58, 11.0, 1.60, 2.44, 0.10), 1.05 - s.x), 0.032, 0.02)           # (the cab's, to the post beside the screen)
        s.pane(np.maximum(s.x - 0.93, np.maximum(1.55 - y, y - 2.735)) + 99 * (a < 9.0), 0.045, 0.02)
    else:                                                 # (its windows' lower edge is cut slantwise down into the green towards the low door)
        cut = lambda x: 1.60 - 0.44 * np.clip((2.30 - np.abs(x)) / 0.60, 0, 1)
        edge = cut(a) - 0.105
        s.on(s.cov(y - edge), 1.0, 0.5)
        s.on(s.cov(np.abs(y - edge) - 0.010), 0.32)
        for p, q in OWIN['OM'][s.o]:
            d = np.maximum(s.rr(p, q, 1.0, 2.44, 0.10), (cut(a) - y) * 0.86)
            s.pane(d, 0.032, 0.02)
            s.on(s.cov(np.abs(y - 2.13) - 0.015) * s.cov(d), 0.50)
    return s.done()


def odoor(s, h):
    a, y = s.a, s.y
    foot = 0.50 if h < 0.70 else 0.42
    s.on(np.ones_like(y), 1.0, 1.0)
    s.on(s.cov(s.rr(-h + 0.005, h - 0.005, foot, 2.485, 0.05)), 0.10)
    for i in range(4 if h > 0.7 else 4):
        w = 2 * h / 4; c = -h + w * (i + 0.5)
        s.on(s.cov(s.rr(c - w / 2 + 0.008, c + w / 2 - 0.008, foot + 0.03, 2.465, 0.02)), 0.36, 0.5)
        s.pane(s.rr(c - w / 2 + 0.050, c + w / 2 - 0.050, foot + 0.13, 2.41, 0.05), 0.016, 0.02)
        s.on(s.cov(np.abs(a - c) - w / 2 + 0.045) * s.cov(np.abs(y - 1.30) - 0.02), 0.40)
    for i in (1, 2, 3):
        s.stripe(a + h - i * h / 2, 0.014, 0.03)
    s.on(s.cov(y - foot - 0.015), 0.42)
    return s.done()


def oroof(s):
    y, a = s.y, s.a
    s.fill(np.ones_like(y), C.CREAM)
    s.line(y - 2.80, 0.03, 0x8f7a43, 0.45)
    s.fill(ramp(y, 2.90, 2.97), 0x9b968a, 0.95)
    for u in np.arange(-2.4, 9.5, 1.27):
        s.line(np.where(y > 2.83, a - u, 1.0), 0.012, 0x6d6858, 0.5)
    if s.body is C.B_OH:                                  # (its brow over the front stays cream)
        s.fill(s.cov(9.15 - a) * s.cov(y - 3.02), C.CREAM, 0.9)
    dirt(s, 1.3, 2.78)


# ---------------------------------------------------------------- the commuter train: white and purple in stripes by height round a dark band of windows
FWIN = {'FE': [(-9.35, -7.75), (-7.55, -5.85), (-4.15, -2.60, 1), (-2.40, -0.85, 1), (-0.65, 1.10, 1), (3.10, 4.70), (4.90, 6.00)],
        'FM': [(-7.90, -6.50), (-6.30, -4.75), (-3.05, -1.62, 1), (-1.42, 0.0 - 0.10, 1), (0.10, 1.42, 1), (1.62, 3.05, 1), (4.75, 6.30), (6.50, 7.90)]}
FSTRIPE = [(-1.0, 0.92, 0x55585e), (0.92, 1.28, C.WHITE), (1.28, 1.50, C.PURPLE), (1.50, 2.62, C.SLATE), (2.62, 2.86, C.PURPLE), (2.86, 3.14, C.WHITE), (3.14, 3.42, C.PURPLE), (3.42, 5.0, C.WHITE)]
SLATEP = 0.27                                             # (the dark band as the glass charts say it)


def fpaint(s):
    y, a, x = s.y, s.a, s.x
    for y0, y1, col in FSTRIPE:
        s.band(y0, y1, col)
    if s.front:                                           # (the nose: white, a dark bumper, the purple panel between its lamps)
        s.fill(np.ones_like(y), C.WHITE)
        s.fill(s.cov(y - 0.98 - 0.10 * ramp(x, 0.9, 1.4)), 0x3d3f45)
        s.line(y - 0.98 - 0.10 * ramp(x, 0.9, 1.4), 0.012, 0x24252a, 0.8)
        for w in (-1, 1):                                 # (almonds that climb outwards)
            d = s.rr(w * 0.91 - 0.33, w * 0.91 + 0.33, 1.335, 1.575, 0.115, b=y - 0.34 * (x - 0.91))
            s.fill(s.cov(d - 0.02), 0x25262b); s.fill(s.cov(d), 0x15161a)
        p = np.maximum(np.abs(s.v) - 0.50 - 0.16 * (y - 1.2), np.maximum(1.16 - y, y - 1.80))
        s.fill(s.cov(p), C.PURPLE); s.line(p, 0.012, 0x4c1d4f, 0.6)
        s.line(np.where(x < 0.5, y - 1.16, 1.0), 0.010, 0x55575c, 0.8)
        for w in (-1, 1):
            s.fill(s.cov(np.hypot(s.v - w * 0.88, y - 0.80) - 0.13), 0x1c1d21, 0.7)
    else:
        for i in range(12):                               # (ribs in the dark skirt)
            s.line(np.where(y < 0.9, y - 0.42 - 0.045 * i, 1.0), 0.012, 0x34363b, 0.7)
        s.line(y - 0.92, 0.014, 0x25262a, 0.8)
        s.seams([-7.65, -5.75, -4.2, -2.5, -0.75, 1.35, 3.0, 4.8, 6.2] if s.body is C.B_FE else [-6.4, -4.65, -3.1, -1.5, 0.0, 1.5, 3.1, 4.65, 6.4], 0x77797f, 0.0)
        if s.body is C.B_FE:                              # (towards its nose the stripes give way to white)
            m = s.cov(8.15 + 0.5 * (y - 1.0) - a)
            s.fill(m * s.cov(0.92 - y), C.WHITE); s.line(np.where(y > 0.92, a - 8.15 - 0.5 * (y - 1.0), 1.0), 0.010, 0x55575c, 0.5)
        s.door(0.04, 0x2c2d32, 0.018)
    street(s, 0.34, 1.35, 1.1)


def fglass(s):
    a, y, x = s.a, s.y, s.x
    s.on(np.ones_like(y), SLATEP)
    if s.front:                                           # (white posts, a dark screen that widens upwards into the black of the sign)
        s.on(np.ones_like(y), 0.985)
        wide = 0.90 + 0.15 * (y - 1.8)
        d = np.maximum(x - wide, np.maximum(1.80 - y, y - 3.40)) + 0.0
        d = np.maximum(d, -(1.2 - x - 0.0) * 0 + d)
        s.on(s.cov(d), 0.05)
        s.pane(np.maximum(x - wide + 0.07, np.maximum(1.90 - y, y - 3.04)), 0, 0.05)
        s.stripe(np.where(x < 0.9, y - 3.07, 1.0), 0.012, 0.22)
        c = np.maximum(np.maximum(1.215 + 0.02 * y - x, 1.0 - y), y - 5.0)
        side = np.maximum(np.maximum(1.24 - x, 2.0 + 0.6 * (1.45 - x) - y), y - 2.86)      # (the cab's side window's front corner)
        s.on(s.cov(c) * s.cov(y - 1.62), 0.985)
        s.pane(side, 0.03, 0.03)
        return s.done()
    s.on(s.cov(y - 1.50), 1.0, 1.0); s.on(s.cov(2.62 - y), 1.0, 1.0)
    for w in FWIN[s.body.name]:
        p, q, *big = w
        d = s.rr(p, q, 1.58 if big else 1.76, 2.545, 0.15)
        s.pane(d, 0.036, 0.03)
        if big: s.on(s.cov(np.abs(y - 2.24) - 0.012) * s.cov(d), 0.24)
    if s.body is C.B_FE:
        m = s.cov(8.15 + 0.5 * (y - 1.0) - a)
        s.on(m, 0.985)
        lead = 9.35 - 0.95 * (y - 1.9)
        s.pane(np.maximum(np.maximum(6.62 - a, a - 7.35), np.maximum(1.92 - y, y - 2.545)), 0.03, 0.03)
        d = np.maximum(np.maximum(8.40 - a + 0.12 * (y - 1.9), a - lead - 0.4), np.maximum(1.96 + 0.18 * (a - 8.4) - y, y - 2.70))
        s.pane(d, 0.035, 0.03)
        s.stripe(np.where(a > 6.4, a - 7.98 - 0.5 * (y - 1.0), 1.0), 0.010, 0.12)
    return s.done()


def fdoor(s, h):
    """White leaves, two tall dark panes with round corners in each pair."""
    a, y = s.a, s.y
    s.on(np.ones_like(y), 0.97)
    for w in (-1, 1):
        d = s.rr(w * 0.335 - 0.205, w * 0.335 + 0.205, 1.16, 2.60, 0.13)
        s.pane(d, 0.035, 0.03)
        s.on(s.cov(s.rr(w * 0.335 - 0.07, w * 0.335 + 0.07, 0.94, 1.04, 0.02)), 0.75, 1.0)
        s.stripe(np.where(np.abs(a - w * 0.335) < 0.27, y - 0.84, 1.0), 0.010, 0.72)
    s.stripe(a, 0.018, 0.06); s.stripe(np.abs(a) - h, 0.030, 0.05); s.stripe(y - 2.86, 0.03, 0.06)
    q = np.hypot(a - 0.0, y - 1.42)
    s.on(s.cov(np.hypot(np.abs(a) - 0.075, y - 1.34) - 0.040), 0.08); s.on(s.cov(np.hypot(np.abs(a) - 0.075, y - 1.34) - 0.026), 0.62)
    s.on(s.cov(y - 0.66), 0.30); s.on(s.cov(np.abs(y - 0.665) - 0.012), 0.85, 1.0)
    return s.done()


def froof(s):
    y, a = s.y, s.a
    for y0, y1, col in FSTRIPE:
        s.band(y0, y1, col)
    if s.body is C.B_FE:
        s.fill(s.cov(8.15 + 0.5 * (y - 1.0) - a), C.WHITE)
        hood = a > 5.6                                    # (the dark hood over the cab, the black round its sign under it)
        s.fill(s.cov(5.75 + 1.2 * np.clip(3.62 - y, 0, 1) - a) * s.cov(3.40 - y), 0x44474d)
        s.line(np.where(a > 5.8, y - 3.41, 1.0), 0.018, 0x24252a, 0.8)
    s.line(y - 3.42, 0.012, 0x55575c, 0.45)
    s.fill(ramp(y, 3.62, 3.70) * (1 - (s.cov(5.75 - a) if s.body is C.B_FE else 0)), 0xb9bbbf, 0.8)
    for u in np.arange(-9.2, 7.5, 1.6):
        s.line(np.where((y > 3.45) & ((a < 5.6) | (s.body is not C.B_FE)), a - u, 1.0), 0.012, 0x7b7d82, 0.5)
    for i in range(3):
        s.line(np.where((a < 5.6) | (s.body is not C.B_FE), y - 3.74 - 0.05 * i, 1.0), 0.012, 0x7b7d82, 0.5)
    dirt(s, 1.35, 3.40)


# ---------------------------------------------------------------- the metro: red all over, a black mask in front
MWIN = {'ME': [(-10.10, -8.20), (-6.00, -3.85), (-3.55, -1.40), (0.80, 2.95), (3.25, 5.40)], 'MM': [(-10.10, -8.20), (-6.00, -3.72), (-3.38, -1.10), (1.10, 3.38), (3.72, 6.00), (8.20, 10.10)]}


def mask(s):
    """How far each dot of the metro's front lies outside its black mask."""
    return s.rr(-1.215, 1.215, 1.36, 3.035, 0.26)


def mpaint(s):
    y, a = s.y, s.a
    s.fill(np.ones_like(y), C.RED)
    if s.front:
        d = mask(s)
        s.fill(s.cov(d), 0x101114); s.line(d + 0.006, 0.012, 0x7c2212, 0.5)
        s.line(np.where(s.x < 1.2, y - 1.22, 1.0), 0.012, 0x7c2212, 0.75)
        s.ring(s.rr(-0.62, 0.62, 0.94, 1.16, 0.03), 0.010, 0x7c2212, 0.7)
    else:
        tail = 9.96 + 0.5 * (y - 1.0) if s.body is C.B_ME else 99.0         # (the dark foot ends before its nose)
        s.fill(s.cov(y - 1.06) * s.cov(a - tail), 0x3c3e44)
        s.line(np.where(a < tail, y - 1.06, 1.0), 0.014, 0x7c2212, 0.7)
        s.line(y - 1.70, 0.012, 0x9b2c17, 0.7)
        s.seams([-9.0, -4.9, -2.45, 1.85, 4.35, 7.75, 9.0] if s.body is C.B_ME else [-9.0, -4.8, -2.2, 2.2, 4.8, 9.0], 0x8b2714, 0.2)
        s.door(0.04, 0x25262a, 0.02)
    s.fill(s.cov(y - 0.90), 0x25262a)
    street(s, 0.86, 1.7, 0.9)


def mglass(s):
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0, 1.0)
    if s.front:
        d = mask(s)
        s.on(s.cov(d), 0.05)
        s.pane(s.rr(-1.10, 1.10, 1.80, 2.56, 0.06), 0, 0.06)
        s.pane(s.rr(0.14, 1.10, 2.50, 2.93, 0.10), 0, 0.06)
        s.stripe(d + 0.006, 0.012, 0.35, 1.0, 0.6)
        return s.done()
    for i, (p, q) in enumerate(MWIN[s.body.name]):
        d = s.rr(p, q, 1.93, 2.86, 0.13)
        s.pane(d, 0.045, 0.03)
        s.on(s.cov(np.abs(y - 2.58) - 0.013) * s.cov(d), 0.10)
    if s.body is C.B_ME:                                  # (the cab: its narrow window behind the mirrors' ears)
        s.pane(s.rr(8.95, 9.42, 1.95, 2.86, 0.10), 0.04, 0.03)
    return s.done()


def mdoor(s, h):
    a, y = s.a, s.y
    s.on(np.ones_like(y), 1.0, 1.0)
    for w in (-1, 1):
        s.pane(s.rr(w * 0.335 - 0.215, w * 0.335 + 0.215, 1.56, 2.80, 0.12), 0.04, 0.03)
        s.stripe(np.where(np.abs(a - w * 0.335) < 0.26, y - 1.40, 1.0), 0.010, 0.72, 1.0)
    s.stripe(a, 0.022, 0.05); s.stripe(np.abs(a) - h, 0.036, 0.05); s.stripe(y - 2.96, 0.05, 0.05)
    q = np.hypot(np.abs(a) - 0.07, y - 1.50)
    s.on(s.cov(q - 0.036), 0.08); s.on(s.cov(q - 0.024), 0.80)
    s.on(s.cov(y - 1.05), 0.28); s.on(s.cov(np.abs(y - 1.055) - 0.010), 0.85, 0.0)
    return s.done()


def mroof(s):
    y, a = s.y, s.a
    s.fill(np.ones_like(y), C.RED)
    s.line(y - 3.02, 0.020, 0x8b2714, 0.6)
    plain = (a < 9.2) | (s.body is C.B_MM)
    for i in range(12):
        s.line(np.where(plain & (y > 3.2), y - 3.24 - 0.04 * i, 1.0), 0.014, 0x9b2c17, 0.55)
    if s.body is C.B_ME:
        s.line(np.where(y > 3.05, a - 9.2, 1.0), 0.012, 0x8b2714, 0.7)
    dirt(s, 1.05, 3.05, 0x5d4a44)


KINDS = {'A': (apaint, aglass, adoor, aroof), 'O': (opaint, oglass, odoor, oroof), 'F': (fpaint, fglass, fdoor, froof), 'M': (mpaint, mglass, mdoor, mroof)}


# ---------------------------------------------------------------- together
def sets():
    """What stands beside what while the shade is worked out."""
    return [[(C.ahead(2), C.JA), (C.amid(2), 0.0)], [(C.ohead(2), C.JO), (C.omid(2), 0.0)], [(C.fend(2), 0.0)], [(C.fmid(2), 0.0)], [(C.mend(2), 0.0)], [(C.mmid(2), 0.0)]]


VIEWS = {'a': {'a': ((22.5, 5.2, 1.8), (12.4, 0.3, 1.7), 40), 'aside': ((6.5, 13, 1.9), (6.5, 0, 1.75), 26), 'aroof': ((17, 8, 6.5), (8, 0, 2.6), 34), 'anose': ((18.2, 2.4, 1.7), (13.4, 0.2, 1.75), 32), 'aleft': ((20, -8, 2.0), (9, 0, 1.7), 34), 'atail': ((-19.0, 4.5, 1.8), (-12, 0.2, 1.7), 38)},
         'o': {'o': ((21, 5.0, 1.8), (11.6, 0.3, 1.6), 40), 'oside': ((6, 13, 1.9), (6, 0, 1.65), 26), 'oroof': ((17, 8, 6.5), (8, 0, 2.4), 34), 'onose': ((17.6, 2.4, 1.7), (13.1, 0.1, 1.6), 32), 'oleft': ((18, -8, 2.0), (8, 0, 1.6), 34)},
         'f': {'f': ((17.5, 5.5, 2.0), (8.2, 0.4, 2.0), 40), 'fside': ((1, 14, 2.1), (1, 0, 2.1), 24), 'froof': ((14, 9, 7.5), (4, 0, 2.9), 34), 'fnose': ((15.5, 3.0, 2.1), (9.4, 0.1, 2.0), 32), 'fmid': ((-10, 9, 2.4), (-20, 0, 2.1), 26)},
         'm': {'m': ((18.6, 5.2, 2.0), (9.4, 0.4, 2.0), 40), 'mside': ((1, 14, 2.1), (1, 0, 2.1), 24), 'mroof': ((14, 9, 7.5), (4, 0, 2.9), 34), 'mnose': ((16.2, 2.8, 2.1), (10.4, 0.1, 1.9), 32), 'mmid': ((-10, 9, 2.4), (-20, 0, 2.1), 26)}}


def cars(q, g):
    """What stands in the studio of a kind."""
    flip = C.T.mirrored
    return {'a': lambda: [(C.ahead(2), C.JA, 0, 1, g), (C.amid(2), 0, 0, 1, g), (flip(C.ahead(2)), -C.JA, 0, -1, g)],
            'o': lambda: [(C.ohead(2), C.JO, 0, 1, g), (C.omid(2), 0, 0, 1, g), (flip(C.ohead(2)), -C.JO, 0, -1, g)],
            'f': lambda: [(C.fend(2), 0, 0, 1, g), (C.fmid(2), -18.74, 0, 1, g)], 'm': lambda: [(C.mend(2), 0, 0, 1, g), (C.mmid(2), -22.24, 0, 1, g)]}[q]()


def main(args):
    K.main(args, C, KINDS, OUT, sets, VIEWS, cars)
