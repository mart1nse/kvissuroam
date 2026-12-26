"""Tallinn's trams and its orange train, made whole in Blender as Riga's and Helsinki's were (Martin, 26 Dec 2026: "add trams (tallinn specific) etc to tallinn
aswell?"), by the section, for src/world/lines.js. What is painted on them, and the shade where shapes meet, is one picture for all (railpaint.py).

    <venv python> tools/tln/blender/railcars.py                 (bpy 5.3.1; the picture with its shade, some four minutes, then the shapes)
                                                                writes public/data/tln/bake/railcars.webp and railcars.bin
    ... railcars.py shapes                                      the shapes alone, half a minute
    ... railcars.py paint                                       the picture without the shade, for a look at the paint
    ... railcars.py view <dir> [names]                          in a small studio, to look at

  chead ctail cmid     the low floor tram with the tall leaning windscreen: its end with the joint at u 0, its other end, its middle, joints at +-4.9
  phead ptail pmid     the newer one with the long black band of glass, joints at +-3.1
  khead ktail kmid     the old jointed tram: its halves in a frame of their own (the joint at -+4.6, the folds go with the front one), and the low middle some have, +-3.9
  rhead rtail          one of the old ones as the blue festive tram
  eend emid            the train's end and middle car, u 0 amidships

u along the way with the nose along + u, v to its right, y up from the rails' tops. Three forms each: `fine` 2 near by, 1, and 0 from afar.

How a body is made: tools/hel/blender/carkit.py. The red stripes lean the same way on every side, as in the street, so a tram's other end, which is its front with left
for right, has the stripes' part of the picture for itself (Tail). Shapes and colours after street photographs of 2022 to 2026, for looking at only; no tram's
own name or number, no maker's badge, no advertisement. The city's own Tallinna Transport is on the trams (tltname.py; Martin asked for it), nothing on the train.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'hel', 'blender'))
from carkit import (Body, INK, RUBBER, RUST, T, bellows, beside, bogie, cases, dark, gangway, lamp, lit, place_charts, rim, rows, strip, under, wiper)  # noqa: E402
from trams import Skin, block, on_nose, turned  # noqa: E402
from parts import Kit, dim, hold  # noqa: E402

RED, WHITE = 0xe5482f, 0xeeeeef
BLUE, SLATE = 0x1f6fb5, 0x4b4f56
ORANGE, GRAPHITE = 0xe8632c, 0x4a4f55
SOFT = 0.20                                               # (how much of the game's pastel these take: the red and the orange the city is known by)
# each kind's two colours in the glass charts, as src/world/tln/lines.js has them
LOOKS = {'c': (RED, WHITE), 'p': (RED, WHITE), 'k': (RED, WHITE), 'r': (BLUE, WHITE), 'e': (ORANGE, WHITE)}
WIDE, TALL = 2048, 3584
TRAM, TRAIN = 84, 72                                      # (dots a metre along their sides)


class Tail:
    """The other end of a tram: its front's skin and picture but for its lower sides (and its front, where a name is on it, which would read backwards)."""

    def __init__(self, name, head, own='P'):
        self.__dict__.update(head.__dict__)
        self.name, self.head = name, head
        self.want = {k: q for k, q in head.want.items() if k[0] in own}
        self.c = {}

    chart, at_door, kind, lay = Body.chart, Body.at_door, Body.kind, Body.lay


# the low floor tram with the leaning windscreen
JC, GC = 4.9, 0.42
CPROF = [(0.2, 1.10), (0.3, 1.135), (0.5, 1.15), (0.8, 1.155), (1.25, 1.155), (2.0, 1.15), (2.6, 1.135), (2.85, 1.12), (3.0, 1.10), (3.15, 1.055), (3.27, 0.96), (3.37, 0.78), (3.43, 0.50), (3.46, 0.0)]
CTIP = [(0.2, 0.14), (0.35, 0.04), (0.6, 0.0), (0.9, 0.02), (1.2, 0.10), (1.6, 0.24), (2.0, 0.40), (2.4, 0.57), (2.75, 0.73), (3.0, 0.85), (3.2, 0.98), (3.35, 1.25), (3.43, 1.8), (3.46, 2.6)]
CDEEP = [(0.2, 0.95), (0.8, 1.02), (2.0, 1.12), (2.8, 1.18), (3.2, 1.45), (3.46, 1.9)]
CHEAD = Skin(GC, 10.2, CPROF, nose=(CTIP, CDEEP, 2.7), lean=(6.5, 9.0))
CMID = Skin(-JC + GC, JC - GC, CPROF)
CROWS = rows([0.3, 0.42, 0.8, 0.9, 1.6, 2.05, 2.7, 2.9, 3.0, 3.1, 3.2, 3.3, 3.36, 3.4], [0.5, 2.0, 3.12, 3.36], [0.2, 0.86, 3.0, 3.27, 3.46])
CD = (0.66, 0.26, 2.50)
B_CH = Body('CH', CHEAD, 1.12, 2.58, CROWS, TRAM, {1: [1.35, 4.35]}, CD, 1.14, 2.76, fppm=150, dppm=120)
B_CM = Body('CM', CMID, 1.12, 2.58, CROWS, TRAM, {1: [0.0]}, CD)
B_CT = Tail('CT', B_CH)

# the newer one: a square black mask framed in white, one long band of glass
JP, GP = 3.1, 0.40
PPROF = [(0.2, 1.09), (0.3, 1.125), (0.5, 1.145), (0.8, 1.155), (1.3, 1.155), (2.0, 1.15), (2.5, 1.14), (2.8, 1.125), (3.0, 1.10), (3.14, 1.05), (3.27, 0.95), (3.37, 0.77), (3.43, 0.5), (3.46, 0.0)]
PTIP = [(0.2, 0.17), (0.4, 0.03), (0.65, 0.0), (1.0, 0.05), (1.5, 0.15), (2.0, 0.28), (2.5, 0.42), (2.9, 0.56), (3.15, 0.70), (3.3, 0.95), (3.42, 1.5), (3.46, 2.3)]
PDEEP = [(0.2, 0.80), (1.0, 0.88), (2.8, 0.95), (3.2, 1.25), (3.46, 1.7)]
PHEAD = Skin(GP, 11.9, PPROF, nose=(PTIP, PDEEP, 3.1), lean=(8.7, 10.9))
PMID = Skin(-JP + GP, JP - GP, PPROF)
PROWS = rows([0.3, 0.42, 0.65, 1.4, 1.8, 2.2, 2.7, 2.9, 3.0, 3.1, 3.2, 3.3, 3.36, 3.4], [0.5, 2.0, 3.12, 3.36], [0.2, 0.74, 2.8, 3.27, 3.46])
PD = (0.66, 0.26, 2.42)
B_PH = Body('PH', PHEAD, 1.0, 2.47, PROWS, TRAM, {1: [1.9, 5.7]}, PD, 0.78, 3.05, fppm=150, dppm=120)
B_PM = Body('PM', PMID, 1.0, 2.47, PROWS, TRAM)
B_PT = Tail('PT', B_PH)

# the old one: steep sides, a big leaning pane in front, wheels to be seen
SK, JK, GK = 4.6, 3.9, 0.30
KPROF = [(0.42, 1.05), (0.55, 1.085), (0.8, 1.10), (1.42, 1.10), (2.0, 1.085), (2.55, 1.062), (2.75, 1.035), (2.88, 0.97), (2.98, 0.84), (3.06, 0.58), (3.1, 0.0)]
KTIP = [(0.42, 0.13), (0.55, 0.04), (0.75, 0.0), (1.0, 0.0), (1.35, 0.06), (2.0, 0.22), (2.6, 0.37), (2.78, 0.43), (2.9, 0.54), (3.0, 0.80), (3.07, 1.3), (3.1, 2.0)]
KDEEP = [(0.42, 1.0), (1.4, 1.02), (2.8, 1.02), (3.1, 1.3)]
KHEAD = Skin(-SK + GK, 4.75, KPROF, nose=(KTIP, KDEEP, 3.3), lean=(2.0, 3.70))
KMID = Skin(-JK + GK, JK - GK, KPROF)
KROWS = rows([0.55, 0.66, 0.98, 1.9, 2.3, 2.69, 2.82, 2.93, 3.03, 3.08], [0.75, 2.0, 2.88, 3.0], [0.42, 2.76, 2.98, 3.1])
KD = (0.62, 0.46, 2.50)
B_KH = Body('KH', KHEAD, 1.38, 2.60, KROWS, TRAM, {1: [-2.70, 1.30]}, KD, 1.34, 2.80, fppm=150, dppm=120)
B_KM = Body('KM', KMID, 1.05, 2.60, KROWS, TRAM, {1: [-0.3]}, (0.64, 0.44, 2.50), dppm=120)
B_KT = Tail('KT', B_KH, 'PF')
KOPEN = [(-1.20, 0.55, 0.72)]                             # (its opening over the wheels)
B_RH = Body('RH', KHEAD, 1.38, 2.60, KROWS, TRAM, {1: [-2.70, 1.30]}, KD, 1.34, 2.80, fppm=150, dppm=120)

# the train
EPROF = [(0.34, 1.55), (0.5, 1.64), (0.8, 1.69), (1.3, 1.70), (2.4, 1.70), (2.9, 1.69), (3.2, 1.67), (3.5, 1.61), (3.74, 1.49), (3.92, 1.28), (4.06, 0.95), (4.14, 0.5), (4.16, 0.0)]
ETIP = [(0.34, 0.95), (0.55, 0.58), (0.9, 0.20), (1.15, 0.03), (1.35, 0.0), (1.6, 0.08), (2.0, 0.33), (2.5, 0.80), (2.9, 1.24), (3.3, 1.80), (3.6, 2.36), (3.85, 3.0), (4.05, 3.8), (4.16, 5.0)]
EDEEP = [(0.34, 1.3), (1.35, 1.55), (2.4, 1.7), (3.2, 1.85), (4.16, 2.1)]
EEND = Skin(-9.72, 10.1, EPROF, nose=(ETIP, EDEEP, 2.35), lean=(3.0, 8.3))
EMID = Skin(-8.22, 8.22, EPROF)
EROWS = rows([0.42, 0.62, 1.2, 1.7, 1.95, 2.2, 2.5, 3.0, 3.35, 3.62, 3.84, 4.0, 4.11], [0.8, 2.1, 2.7, 3.2, 3.5, 3.92], [0.34, 1.1, 2.4, 3.74, 4.06, 4.16])
ED = (0.68, 0.56, 2.72)
B_EE = Body('EE', EEND, 1.0, 2.80, EROWS, TRAIN, {o: [-3.5] for o in (1, -1)}, ED, 1.50, 3.45, one=True, turn=42.0, fppm=130, dppm=120)
B_EM = Body('EM', EMID, 1.0, 2.80, EROWS, TRAIN, {o: [0.0] for o in (1, -1)}, ED, one=True, dppm=120)
EOPEN = [(-11.0, -8.0, 0.76), (2.35, 5.45, 0.80)]
EMOPEN = [(-9.0, -6.55, 0.76), (6.55, 9.0, 0.76)]
B_RT = Tail('RT', B_RH, 'PF')
BODIES = [B_CH, B_CT, B_CM, B_PH, B_PT, B_PM, B_KH, B_KT, B_KM, B_RH, B_RT, B_EE, B_EM]


USED = place_charts(BODIES, WIDE, TALL)
for b in (B_CT, B_PT, B_KT, B_RT):
    b.c = {**b.head.c, **b.c}
SPOTS = {'paint': (WIDE - 24, TALL - 24), 'glass': (WIDE - 56, TALL - 24)}
SPOT = {k: (x / WIDE, y / TALL) for k, (x, y) in SPOTS.items()}


# ---------------------------------------------------------------- the low floor trams
def wheels(k, us, fine):
    """The wheels that show under a low floor tram's covers."""
    for a in us:
        for o in (-1, 1):
            turned(k, 'matt', (a, o * 0.80, 0.3), (0, o, 0), [(0.3, -0.05), (0.3, 0.08), (0.0, 0.08)], RUST, 12 if fine > 1 else 7)


def pods(k, s, u, y, col=WHITE):
    """The round camera pods over the first windows."""
    for o in (-1, 1):
        turned(k, 'paint', (u, o * (float(s.W(y)) - 0.01), y), (0, o, 0), [(0.12, 0.0), (0.118, 0.03), (0.10, 0.07), (0.05, 0.10), (0.0, 0.105)], col, 14)


def steps(k, s, list_, h, col):
    """A lip in colour under each door."""
    for d in list_:
        block(k, 'paint', d - h - 0.05, d + h + 0.05, 1.02, float(s.W(0.27)) + 0.055, 0.215, 0.262, col, 0.012, 1, skip_under=False)


def chead(fine, body=B_CH):
    hold(SOFT)
    k = Kit(0.0, 521)
    s = CHEAD
    body.lay(k, fine)
    under(k, s, GC + 0.1, 9.0, 1.0)
    cases(k, [(0.9, 3.3, 0.62, 3.60, 0x5c5f65), (3.8, 6.2, 0.58, 3.57, 0x6d7076)], 3.38, fine)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    rim(k, GC, -1, CPROF, 0.14, fine)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        for v, r in ((0.50, 0.050), (0.64, 0.050)):       # (two lamps low in the black mask each side)
            lamp(k, s, o * v, 0.98 + 0.03 * (v - 0.5), r, 'lamp', 0x55575d, n, 0.0, 0.014)
        lit(k, 'red', lambda: strip(k, 'red', s, o * 0.38 - 0.045, o * 0.38 + 0.045, 0.955, 1.005, 0x8e2f33, 0.012))
    strip(k, 'sign', s, -0.50, 0.50, 2.44, 2.67, 0x111114, 0.014 if fine > 1 else 0.03, 8 if fine > 1 else 4)
    w = float(s.W(2.3)) + 0.006                           # (the line's number on its side, high in the window by the first door)
    k.face('sign', [(2.36, w, 2.20), (3.34, w, 2.20), (3.34, w, 2.44), (2.36, w, 2.44)], 0x111114, (0, 1, 0), lit=True)
    wheels(k, (5.35, 6.95), fine)
    if fine > 1:
        wiper(k, s, (0.05, 1.22), (-0.42, 1.80), ((-0.60, 1.42), (-0.34, 2.25)))
        pods(k, s, 6.78, 2.86)
        steps(k, s, (1.35, 4.35), 0.66, RED)
        for u in (0.8, 5.1):
            for o in (-1, 1):
                block(k, 'paint', u - 0.05, u + 0.05, *sorted((o * 1.13, o * 1.168)), 1.045, 1.085, 0xe08a3a, 0.01, 1)
        # its bumper's lower lip
        m = 14
        A = [('n', 14 + 76 * i / m) for i in range(m + 1)]
        for o in (-1, 1):
            for a, b in zip(A, A[1:]):
                q = [tuple(np.array(s.point(c, y, o)) + np.array(s.normal(c, 0.3, o)) * 0.03) for c, y in ((a, 0.20), (b, 0.20), (b, 0.27), (a, 0.27))]
                k.face('matt', q, INK, s.normal((a[0], (a[1] + b[1]) / 2), 0.4, o))
                k.face('matt', [q[3], q[2], tuple(s.point(b, 0.27, o)), tuple(s.point(a, 0.27, o))], INK, (0, 0, 1))
    k.shade(1.0, 24 if fine > 1 else 12, 0.75, others=[beside(CPROF)])
    return k


def cmid(fine):
    hold(SOFT)
    k = Kit(0.0, 522)
    B_CM.lay(k, fine)
    under(k, CMID, -JC + GC, JC - GC, 1.0)
    cases(k, [(-0.6, 1.4, 0.62, 3.60, 0x5c5f65), (2.0, 4.1, 0.58, 3.57, 0x6d7076)], 3.38, fine)
    T.halfbow(k, -2.4, 3.42, 5.5, -1, fine)
    for c in (-JC, JC):
        bellows(k, c, GC, CPROF, fine, 0.045, 0.13, 0x9c988a, 0x46453f, 9)
        k.box('folds', c - GC, c + GC, -0.92, 0.92, 0.34, 0.40, INK, 't')
    if fine:
        for s in (-1, 1):
            rim(k, s * (JC - GC), s, CPROF, 0.14, fine)
        wheels(k, (-4.0, -2.4, 2.4, 4.0), fine)
    if fine > 1:
        steps(k, CMID, (0.0,), 0.66, RED)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


def phead(fine, body=B_PH):
    hold(SOFT)
    k = Kit(0.0, 531)
    s = PHEAD
    body.lay(k, fine)
    under(k, s, GP + 0.1, 10.8, 1.0)
    cases(k, [(0.8, 2.6, 0.64, 3.62, 0xa9adb2), (3.0, 5.4, 0.60, 3.66, 0x93979d), (5.8, 8.4, 0.62, 3.60, 0xa9adb2)], 3.38, fine)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    rim(k, GP, -1, PPROF, 0.14, fine)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        for v, y, r in ((0.60, 1.10, 0.058), (0.44, 1.085, 0.046)):
            lamp(k, s, o * v, y, r, 'lamp', 0x3a3b40, n, 0.0, 0.014)
        lit(k, 'lamp', lambda: strip(k, 'lamp', s, o * 0.70 - 0.05, o * 0.70 + 0.05, 0.90, 0.925, 0xf6f1e2, 0.012))
        lit(k, 'red', lambda: strip(k, 'red', s, o * 0.44 - 0.09, o * 0.44 + 0.09, 0.895, 0.93, 0x8e2f33, 0.012))
    strip(k, 'sign', s, -0.58, 0.58, 2.66, 2.92, 0x111114, 0.014 if fine > 1 else 0.03, 8 if fine > 1 else 4)
    w = float(s.W(2.2)) + 0.006
    k.face('sign', [(6.60, w, 2.10), (7.60, w, 2.10), (7.60, w, 2.35), (6.60, w, 2.35)], 0x111114, (0, 1, 0), lit=True)
    wheels(k, (7.4, 9.0), fine)
    if fine > 1:
        wiper(k, s, (-0.05, 1.32), (0.40, 1.90), ((0.60, 1.55), (0.26, 2.30)))
        pods(k, s, 9.75, 2.72, INK)
        steps(k, s, (1.9, 5.7), 0.66, 0x3a3b40)
        for u in (3.8, 7.0, 9.9):
            for o in (-1, 1):
                block(k, 'paint', u - 0.045, u + 0.045, *sorted((o * 1.13, o * 1.168)), 0.86, 0.90, 0xe08a3a, 0.01, 1)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75, others=[beside(PPROF)])
    return k


def pmid(fine):
    hold(SOFT)
    k = Kit(0.0, 532)
    B_PM.lay(k, fine)
    under(k, PMID, -JP + GP, JP - GP, 1.0)
    cases(k, [(0.4, 2.5, 0.62, 3.62, 0xa9adb2)], 3.38, fine)
    T.halfbow(k, -1.1, 3.42, 5.5, -1, fine)
    for c in (-JP, JP):
        bellows(k, c, GP, PPROF, fine, 0.045, 0.13, 0xa3a6aa, 0x55575b, 9)
        k.box('folds', c - GP, c + GP, -0.92, 0.92, 0.34, 0.40, INK, 't')
    if fine:
        for s in (-1, 1):
            rim(k, s * (JP - GP), s, PPROF, 0.14, fine)
        wheels(k, (-0.8, 0.8), fine)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the old one, red and white, and the blue festive one
def khead(fine, body=B_KH, folds=True, blue=False):
    """folds: with the bellows behind it. blue: the festive one (round lamps, a number's box on its roof, no cooler)."""
    hold(SOFT)
    k = Kit(0.0, 541 + blue)
    s = KHEAD
    body.lay(k, fine, KOPEN)
    under(k, s, s.a, 3.6, 0.95)
    top = 0x3d4046 if blue else 0x606369
    cases(k, [(-3.7, -1.6, 0.66, 3.36, top), (-1.2, -0.2, 0.60, 3.26, dim(top, 0.9))], 2.98, fine, 0.3)
    if not blue:
        block(k, 'paint', 2.35, 3.45, -0.66, 0.66, 2.98, 3.30, 0xdedfe1, 0.07, 3, (0.10, 0.08)) if fine > 1 else k.box('paint', 2.4, 3.4, -0.62, 0.62, 2.98, 3.28, 0xdedfe1, 'b')
        if fine > 1:
            for i in range(7):                            # (its slats)
                k.box('matt', 2.60 + 0.10 * i, 2.65 + 0.10 * i, -0.42, 0.42, 3.295, 3.312, 0x9a9da2, 'b')
    T.halfbow(k, 0.75, 3.10, 5.5, -1, fine)
    bogie(k, -0.32, 0.9, 0.33, 0.56, fine, (0.90, 0.36, 0x55504b))
    if folds:
        bellows(k, -SK, GK, KPROF, fine, 0.06, 0.13, 0x5b5b5e, 0x2a2a2d, 6)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, -1.3, 0.68, 0.96, 0.42, 0.84)
    rim(k, s.a, -1, KPROF, 0.15, fine)
    for a, b, y in ((-3.9, -3.4, 0.24), (1.95, 3.3, 0.24)):          # (cases that hang between its wheels)
        for o in (-1, 1):
            if fine > 1:
                block(k, 'matt', a, b, *sorted((o * 0.62, o * 0.98)), y, 0.46, 0x5f5f63, 0.025, 1)
            else:
                k.box('matt', a, b, *sorted((o * 0.62, o * 0.98)), y, 0.46, 0x5f5f63, 't')
    n = 14 if fine > 1 else 8
    for o in (-1, 1):
        if blue:
            lamp(k, s, o * 0.76, 0.99, 0.085, 'lamp', 0xd6d8dc, n, 0.0, 0.03)
            lamp(k, s, o * 0.96, 0.86, 0.040, 'red', 0xd6d8dc, n, 0.0, 0.02)
        else:
            lamp(k, s, o * 0.50, 0.98, 0.060, 'lamp', 0xc9ccd0, n, 0.0, 0.022)
            lamp(k, s, o * 0.68, 0.98, 0.045, 'red', 0x3a3b40, n, 0.0, 0.018)
            lamp(k, s, o * 0.84, 0.98, 0.038, 'paint', 0x3a3b40, n, 0.0, 0.018)
    if blue:
        lamp(k, s, 0.0, 1.05, 0.100, 'lamp', 0xd6d8dc, n, 0.0, 0.035)
        block(k, 'matt', 3.35, 3.62, -0.30, 0.30, 3.00, 3.42, 0x24262b, 0.03, 2, skip_under=False) if fine > 1 else k.box('matt', 3.35, 3.62, -0.30, 0.30, 3.00, 3.42, 0x24262b, '')
        k.face('sign', [(3.627, 0.48, 3.10), (3.627, -0.48, 3.10), (3.627, -0.48, 3.34), (3.627, 0.48, 3.34)], 0x111114, (1, 0, 0), lit=True)
    strip(k, 'red', s, -0.10, 0.10, 2.845, 2.885, 0x8e2f33, 0.02, 1)
    strip(k, 'sign', s, -0.52, 0.52, 2.46, 2.70, 0x111114, 0.012 if fine > 1 else 0.03, 6 if fine > 1 else 3)
    w = float(s.W(2.3)) + 0.006
    k.face('sign', [(-1.86, w, 2.24), (-0.98, w, 2.24), (-0.98, w, 2.46), (-1.86, w, 2.46)], 0x111114, (0, 1, 0), lit=True)
    if fine > 1:
        # the bumper: a thin black lip under the red, the coupling before it
        A = [('n', 24 + 66 * i / 10) for i in range(11)]
        for o in (-1, 1):
            for a, b in zip(A, A[1:]):
                q = [tuple(np.array(s.point(c, y, o)) + np.array(s.normal(c, 0.6, o)) * 0.05) for c, y in ((a, 0.52), (b, 0.52), (b, 0.62), (a, 0.62))]
                k.face('matt', q, INK, s.normal((a[0], (a[1] + b[1]) / 2), 0.7, o))
                for y, j, up in ((0.62, (3, 2), 1), (0.52, (0, 1), -1)):
                    k.face('matt', [q[j[0]], q[j[1]], tuple(s.point(b, y, o)), tuple(s.point(a, y, o))], INK, (0, 0, up))
        block(k, 'matt', 4.3, 5.02, -0.07, 0.07, 0.38, 0.50, 0x2c2c30, 0.02, 2, skip_under=False)
        block(k, 'matt', 4.92, 5.10, -0.13, 0.13, 0.33, 0.55, 0x3a3a3e, 0.03, 2, skip_under=False)
        wiper(k, s, (0.12, 1.40), (0.50, 1.98), ((0.30, 1.62), (0.66, 2.36)))
        wiper(k, s, (-0.60, 1.40), (-0.30, 1.98), ((-0.46, 1.60), (-0.12, 2.36)))
        for o in (-1, 1):                                 # (its square mirrors on bent arms)
            k.tube('matt', [(3.95, o * 0.92, 2.74), (4.30, o * 1.16, 2.80), (4.34, o * 1.22, 2.62)], 0.016, INK, 6)
            block(k, 'matt', 4.30, 4.38, *sorted((o * 1.12, o * 1.32)), 2.16, 2.56, INK, 0.03, 2, skip_under=False)
            k.tube('paint', [(s.a + 0.05, o * 1.045, 2.70), (1.2, o * 1.045, 2.70), (2.9, o * 1.04, 2.70)], 0.014, 0x9a9da2 if not blue else WHITE, 6)       # (the gutter along its roof's edge)
        for u in (-2.9, 0.2, 2.1):
            for o in (-1, 1):
                if o < 0 or abs(u - 2.1) < 0.01:
                    block(k, 'paint', u - 0.045, u + 0.045, *sorted((o * 1.08, o * 1.118)), 1.12, 1.16, 0xe08a3a, 0.01, 1)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


def kmid(fine):
    hold(SOFT)
    k = Kit(0.0, 543)
    B_KM.lay(k, fine)
    under(k, KMID, -JK + GK, JK - GK, 0.95)
    cases(k, [(-2.8, -0.6, 0.62, 3.34, 0x606369), (0.2, 2.6, 0.62, 3.30, 0x6d7076)], 2.98, fine, 0.3)
    bellows(k, -JK, GK, KPROF, fine, 0.06, 0.13, 0x5b5b5e, 0x2a2a2d, 6)
    if fine:
        for s in (-1, 1):
            rim(k, s * (JK - GK), s, KPROF, 0.15, fine)
        for a, b in ((-3.1, -1.4), (1.0, 3.1)):
            k.box('matt', a, b, -0.86, 0.86, 0.22, 0.44, 0x3c3c41, 't')
    if fine > 1:
        for o in (-1, 1):
            k.tube('paint', [(-JK + GK + 0.05, o * 1.045, 2.70), (JK - GK - 0.05, o * 1.045, 2.70)], 0.014, 0x9a9da2, 6)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the train
def eend(fine):
    hold(SOFT)
    k = Kit(0.0, 551)
    s = EEND
    B_EE.lay(k, fine, EOPEN)
    under(k, s, s.a, 8.2, 1.5, 0.40)
    gangway(k, s.a, -1, fine, EPROF, 0.42, 0.40)
    cases(k, [(-9.0, -6.4, 0.98, 4.44, 0x55595f), (-5.8, -2.6, 0.98, 4.40, 0x63676d), (-1.8, 1.6, 0.98, 4.46, 0x55595f), (2.0, 4.4, 0.92, 4.38, 0x4a4e54)], 4.02, fine)
    bogie(k, 3.9, 1.25, 0.42, 0.80, fine, (1.18, 0.44, 0x4a4a4e))
    bogie(k, -10.1, 1.25, 0.42, 0.80, fine, (1.18, 0.44, 0x4a4a4e), share=1)        # (the half of the one under the joint that goes with this car)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, 2.2, 5.6, 1.46, 0.36, 0.95); dark(k, s.a, -7.9, 1.46, 0.36, 0.9)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        lamp(k, s, o * 0.98, 1.60, 0.075, 'lamp', 0x26272b, n, 0.006, 0.02)
        lamp(k, s, o * 1.16, 1.63, 0.062, 'lamp', 0x26272b, n, 0.006, 0.02)
        strip(k, 'red', s, o * 1.33 - 0.05, o * 1.33 + 0.05, 1.62, 1.70, 0x8e2f33, 0.014)
        # its buffers in their dark square boxes
        if fine > 1:
            block(k, 'matt', 9.55, 10.02, *sorted((o * 0.66, o * 1.10)), 0.72, 1.12, 0x2c2d32, 0.05, 2, skip_under=False)
        turned(k, 'matt', (9.90, o * 0.88, 0.93), (1, 0, 0), [(0.10, -0.25), (0.10, 0.18), (0.19, 0.20), (0.20, 0.24), (0.17, 0.27), (0.0, 0.29)], 0x35363b, 14 if fine > 1 else 8)
    lamp(k, s, 0.0, 3.62, 0.055, 'lamp', 0x26272b, n, 0.004, 0.016)
    strip(k, 'sign', s, -0.66, 0.66, 3.14, 3.38, 0x111114, 0.012 if fine > 1 else 0.03, 6 if fine > 1 else 3)
    w = float(s.W(2.5)) + 0.006
    for o in (-1, 1):
        k.face('sign', [(-0.10, o * w, 2.34), (0.90, o * w, 2.34), (0.90, o * w, 2.58), (-0.10, o * w, 2.58)], 0x111114, (0, o, 0), lit=True)
    # its coupling in the dark between the buffers, the plough under its nose
    block(k, 'matt', 9.2, 10.50, -0.16, 0.16, 0.74, 1.0, 0x2a2b30, 0.04, 2, skip_under=False) if fine > 1 else k.box('matt', 9.2, 10.45, -0.16, 0.16, 0.74, 1.0, 0x2a2b30, '')
    plan = [(7.9, 1.50), (8.7, 1.38), (9.3, 1.0), (9.62, 0.45)]
    plan += [(u, -v) for u, v in reversed(plan)]
    for (u0, v0), (u1, v1) in zip(plan, plan[1:]):
        k.face('matt', [(u0 - 0.1, v0 * 0.95, 0.14), (u1 - 0.1, v1 * 0.95, 0.14), (u1, v1, 0.42), (u0, v0, 0.42)], 0x2f3035, (v0 - v1, u1 - u0, -0.2))
    if fine > 1:
        wiper(k, s, (0.0, 1.72), (-0.34, 2.15), ((-0.44, 1.86), (-0.26, 2.52)))
        for o in (-1, 1):                                 # (its mirrors on bent arms by the cab, a step under each door)
            k.tube('paint', [(7.35, o * 1.56, 2.72), (7.72, o * 1.80, 2.74), (7.78, o * 1.86, 2.60)], 0.026, WHITE, 7)
            block(k, 'matt', 7.70, 7.86, *sorted((o * 1.78, o * 1.94)), 2.24, 2.60, INK, 0.04, 2, skip_under=False)
            block(k, 'matt', -3.5 - 0.72, -3.5 + 0.72, *sorted((o * 1.58, o * 1.77)), 0.48, 0.54, 0x5b5d62, 0.012, 1, skip_under=False)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75, others=[])
    return k


def emid(fine):
    hold(SOFT)
    k = Kit(0.0, 552)
    s = EMID
    B_EM.lay(k, fine, EMOPEN)
    under(k, s, s.a, s.b, 1.5, 0.40)
    for w in (-1, 1):
        gangway(k, w * s.b, w, fine, EPROF, 0.42, 0.40)
    cases(k, [(-7.4, -4.9, 0.98, 4.44, 0x55595f), (-1.4, 2.0, 0.98, 4.42, 0x63676d), (3.0, 7.3, 0.98, 4.44, 0x55595f)], 4.02, fine)
    T.halfbow(k, -3.2, 4.12, 6.05, 1, fine)
    for w in (-1, 1):
        bogie(k, w * 8.6, 1.25, 0.42, 0.80, fine, (1.18, 0.44, 0x4a4a4e), share=-w)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, s.a, -6.4, 1.46, 0.36, 0.9); dark(k, 6.4, s.b, 1.46, 0.36, 0.9)
    if fine > 1:
        for o in (-1, 1):
            block(k, 'matt', -0.72, 0.72, *sorted((o * 1.58, o * 1.77)), 0.48, 0.54, 0x5b5d62, 0.012, 1, skip_under=False)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- together
def ctail(fine): return T.mirrored(chead(fine, B_CT))
def ptail(fine): return T.mirrored(phead(fine, B_PT))
def ktail(fine): return T.mirrored(khead(fine, B_KT, folds=False))
def rhead(fine): return khead(fine, B_RH, blue=True)
def rtail(fine): return T.mirrored(khead(fine, B_RT, folds=False, blue=True))


def kits():
    each = (chead, ctail, cmid, phead, ptail, pmid, khead, ktail, kmid, rhead, rtail, eend, emid)
    return {f.__name__ + q: f(fine) for fine, q in ((2, ''), (1, 'mid'), (0, 'far')) for f in each}


def shapes():
    K = kits()
    for name, k in K.items():
        T.plainuv(k, SPOT); k.atlas = True
    T.R.parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'tln', 'bake')
    T.R.parts.write('railcars', K)


if __name__ == '__main__':
    sys.modules['railcars'] = sys.modules['__main__']
    print('the picture is taken to', USED, 'of', TALL, flush=True)
    import railpaint
    a = sys.argv[1:]
    if 'shapes' not in a:
        railpaint.main(a)
    if not a or 'shapes' in a:
        shapes()
