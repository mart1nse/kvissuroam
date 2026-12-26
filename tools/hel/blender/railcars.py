"""Helsinki's trams, commuter trains and metro, made whole in Blender as Riga's trams were (Martin, 26 Dec 2026: "can all the trams etc be revamped in finland
aswell?"), by the section, for src/world/lines.js. What is painted on them, and the shade where shapes meet, is one picture for all (railpaint.py).

    <venv python> tools/hel/blender/railcars.py                 (bpy 5.3.1; the picture with its shade, some three minutes, then the shapes)
                                                                writes public/data/hel/bake/railcars.webp and railcars.bin
    ... railcars.py shapes                                      the shapes alone, half a minute
    ... railcars.py paint                                       the picture without the shade, for a look at the paint
    ... railcars.py view <dir> [names]                          in a small studio, to look at

  ahead atail amid     the low floor tram: its end with the joint at u 0, the same with its left for its right (it stands the other way round), its middle, joints at +-4.9
  ohead otail omid     the older jointed tram with the low middle, its joints at +-3.1
  fend fmid            the commuter train's end and middle car, u 0 amidships
  mend mmid            the metro's

u along the way with the nose along + u, v to its right, y up from the rails' tops. Three forms each: `fine` 2 near by, 1, and 0 from afar.

How a body is made: carkit.py. The liveries' two colours in what is glass (LOOKS) are told by the vehicle (`looks` in src/world/hel/lines.js, the same). Shapes and colours after street photographs of 2022 to 2026, for looking at only;
no operator's name, number or mark, no maker's badge, no advertisement.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
from carkit import (Body, INK, RUBBER, RUST, T, bellows, beside, bogie, cases, dark, frames, gangway, keel, lamp, lit, place_charts, rim, ring_of, rows, shut, strip,  # noqa: E402
                    under, wiper)
from trams import Skin, block, on_nose, turned  # noqa: E402
from parts import Kit, dim, hold  # noqa: E402

GREEN, YELLOW, SILVER = 0x1d7848, 0xf3bd1c, 0xc9ccd0
OGREEN, CREAM = 0x1f6446, 0xe2bf66
PURPLE, WHITE, SLATE = 0x7d2f80, 0xf1f1f3, 0x43484f
RED = 0xdb3c1c
SOFT = 0.22                                               # (how much of the game's pastel these take: greens, a purple and a red the city is known by)
# each kind's two colours in the glass charts, as lines.js has them
LOOKS = {'a': (YELLOW, GREEN), 'o': (CREAM, OGREEN), 'f': (PURPLE, PURPLE), 'm': (RED, RED)}
WIDE, TALL = 2048, 3200


# the low floor tram
JA, GA = 4.9, 0.40
APROF = [(0.2, 1.15), (0.3, 1.18), (0.5, 1.197), (0.8, 1.2), (1.25, 1.2), (2.0, 1.197), (2.42, 1.19), (2.70, 1.178), (2.80, 1.165), (3.0, 1.135), (3.14, 1.085), (3.26, 0.98), (3.36, 0.80), (3.42, 0.52), (3.44, 0.0)]
ATIP = [(0.2, 0.16), (0.32, 0.06), (0.55, 0.0), (0.78, 0.0), (0.84, 0.045), (1.0, 0.05), (1.4, 0.09), (2.0, 0.19), (2.5, 0.31), (2.74, 0.36), (2.80, 0.27), (2.95, 0.24), (3.08, 0.33), (3.2, 0.55), (3.32, 1.0), (3.40, 1.7), (3.44, 2.6)]
ADEEP = [(0.2, 1.0), (0.8, 1.12), (2.0, 1.2), (2.8, 1.3), (3.2, 1.6), (3.44, 2.1)]
AHEAD = Skin(GA, 8.9, APROF, nose=(ATIP, ADEEP, 2.9), lean=(5.6, 7.62))
AMID = Skin(-JA + GA, JA - GA, APROF)
AROWS = rows([0.3, 0.42, 0.78, 0.84, 0.62, 1.7, 2.05, 2.62, 2.9, 3.0, 3.08, 3.2, 3.26, 3.32, 3.38, 3.42], [0.5, 2.0, 3.14, 3.36], [0.2, 0.8, 3.0, 3.26, 3.44])
AD, AS = (0.70, 0.26, 2.42), (0.53, 0.26, 2.42)           # (its double door and the single one by the driver: half its width, its step, its head)
B_AH = Body('AH', AHEAD, 1.27, 2.42, AROWS, 100, {1: [2.42, 7.03]}, AD, 1.30, 2.76, kinds={(1, 7.03): AS})
B_AM = Body('AM', AMID, 1.27, 2.42, AROWS, 100, {1: [0.0]}, AD)

# the older one: steep sides, a big square pane in front, the wheels to be seen under it
JO, GO = 3.1, 0.30
OPROF = [(0.42, 1.10), (0.52, 1.135), (0.75, 1.15), (1.42, 1.15), (2.0, 1.135), (2.56, 1.112), (2.78, 1.09), (2.92, 1.03), (3.03, 0.90), (3.11, 0.64), (3.15, 0.0)]
OTIP = [(0.42, 0.10), (0.55, 0.02), (0.8, 0.0), (1.42, 0.03), (1.9, 0.11), (2.4, 0.22), (2.76, 0.31), (2.9, 0.40), (3.02, 0.62), (3.1, 1.1), (3.15, 2.0)]
ODEEP = [(0.42, 1.25), (1.4, 1.35), (2.8, 1.35), (3.15, 1.5)]
OHEAD = Skin(GO, 10.2, OPROF, nose=(OTIP, ODEEP, 3.1), lean=(5.0, 8.75))
OMID = Skin(-JO + GO, JO - GO, OPROF)
OROWS = rows([0.52, 0.62, 1.1, 1.9, 2.3, 2.68, 2.86, 2.98, 3.08, 3.13], [0.72, 2.0, 2.92, 3.05], [0.42, 2.82, 3.03, 3.15])
OD = (0.66, 0.50, 2.50)
B_OH = Body('OH', OHEAD, 1.43, 2.82, OROWS, 100, {1: [2.15, 7.75]}, OD, 1.43, 2.82, fppm=170)
B_OM = Body('OM', OMID, 1.10, 2.56, OROWS, 100, {1: [0.0]}, (0.72, 0.42, 2.50))
OOPEN = [(GO - 0.4, 1.25, 0.70), (5.05, 6.95, 0.70)]      # (its openings over the wheels)
OMOPEN = [(-JO, -JO + 1.25, 0.70), (JO - 1.25, JO, 0.70)]

# the commuter train
FPROF = [(0.34, 1.47), (0.5, 1.55), (0.8, 1.595), (1.3, 1.6), (2.4, 1.6), (2.86, 1.592), (3.15, 1.575), (3.42, 1.52), (3.62, 1.41), (3.78, 1.22), (3.90, 0.92), (3.97, 0.5), (3.99, 0.0)]
FTIP = [(0.34, 0.95), (0.55, 0.62), (0.9, 0.26), (1.2, 0.06), (1.45, 0.0), (1.7, 0.08), (2.0, 0.36), (2.4, 0.90), (2.8, 1.48), (3.1, 1.95), (3.35, 2.38), (3.6, 2.92), (3.8, 3.55), (3.93, 4.3), (3.99, 5.2)]
FDEEP = [(0.34, 1.2), (1.45, 1.4), (2.4, 1.55), (3.2, 1.7), (3.99, 2.0)]
FEND = Skin(-9.72, 10.1, FPROF, nose=(FTIP, FDEEP, 2.45), lean=(3.2, 8.35))
FMID = Skin(-8.22, 8.22, FPROF)
FROWS = rows([0.42, 0.62, 1.2, 1.7, 1.95, 2.2, 2.5, 2.98, 3.25, 3.52, 3.72, 3.84, 3.95], [0.8, 2.1, 2.7, 3.15, 3.42, 3.78], [0.34, 1.0, 2.4, 3.6, 3.90, 3.99])
FD = (0.68, 0.62, 2.86)
B_FE = Body('FE', FEND, 1.46, 2.86, FROWS, 80, {o: [-5.0, 2.1] for o in (1, -1)}, FD, 1.72, 3.36, one=True, turn=42.0, fppm=150, dppm=130)
B_FM = Body('FM', FMID, 1.46, 2.86, FROWS, 80, {o: [-3.9, 3.9] for o in (1, -1)}, FD, one=True, dppm=130)
FOPEN = [(-11.0, -8.0, 0.74), (4.55, 7.55, 0.74)]
FMOPEN = [(-9.0, -6.55, 0.74), (6.55, 9.0, 0.74)]

# the metro
MPROF = [(0.86, 1.52), (0.95, 1.565), (1.15, 1.59), (1.6, 1.6), (2.4, 1.595), (2.96, 1.575), (3.16, 1.53), (3.34, 1.41), (3.48, 1.18), (3.57, 0.82), (3.62, 0.4), (3.63, 0.0)]
MTIP = [(0.86, 0.10), (0.96, 0.02), (1.1, 0.0), (1.4, 0.02), (1.9, 0.09), (2.4, 0.19), (2.9, 0.32), (3.1, 0.41), (3.3, 0.62), (3.45, 0.98), (3.56, 1.6), (3.63, 2.6)]
MDEEP = [(0.86, 0.85), (1.4, 0.95), (2.9, 1.0), (3.63, 1.4)]
MEND = Skin(-10.72, 11.05, MPROF, nose=(MTIP, MDEEP, 3.0), lean=(7.8, 9.85))
MMID = Skin(-10.72, 10.72, MPROF)
MROWS = rows([0.95, 1.3, 2.2, 2.6, 3.08, 3.25, 3.42, 3.53, 3.6], [1.15, 2.4, 3.16, 3.48], [0.86, 3.34, 3.63])
MD = (0.68, 1.02, 2.96)
B_ME = Body('ME', MEND, 1.86, 2.96, MROWS, 80, {o: [-7.1, -0.3, 6.5] for o in (1, -1)}, MD, 1.80, 3.08, one=True, fppm=150, dppm=130)
B_MM = Body('MM', MMID, 1.86, 2.96, MROWS, 80, {o: [-7.1, 0.0, 7.1] for o in (1, -1)}, MD, one=True, dppm=130)
BODIES = [B_AH, B_AM, B_OH, B_OM, B_FE, B_FM, B_ME, B_MM]


USED = place_charts(BODIES, WIDE, TALL)
SPOTS = {'paint': (WIDE - 24, TALL - 24), 'glass': (WIDE - 56, TALL - 24)}
SPOT = {k: (x / WIDE, y / TALL) for k, (x, y) in SPOTS.items()}
CHARTS = {f'{b.name}.{key}': c for b in BODIES for key, c in b.c.items()}


# ---------------------------------------------------------------- the low floor tram
def ahead(fine):
    hold(SOFT)
    k = Kit(0.0, 421)
    B_AH.lay(k, fine)
    s = AHEAD
    under(k, s, GA + 0.1, 7.9, 1.05)
    cases(k, [(0.8, 3.0, 0.66, 3.56, 0xa9adb2), (6.0, 6.9, 0.5, 3.52, 0x9b9fa5)], 3.36, fine)
    T.halfbow(k, 4.5, 3.40, 5.5, 1, fine)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    rim(k, GA, -1, APROF, 0.14, fine)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        for i, v in enumerate((0.52, 0.68, 0.84)):        # (three lamps in an oval glass each side)
            lamp(k, s, o * v, 1.14 + 0.012 * i, (0.052, 0.062, 0.052)[i], 'lamp', 0xb9bdc3, n, 0.0, 0.014)
        lit(k, 'red', lambda: strip(k, 'red', s, o * 0.80, o * 0.93, 1.355, 1.40, 0x8e2f33, 0.012))
    strip(k, 'red', s, -0.16, 0.16, 2.80, 2.825, 0x8e2f33, 0.01, 2)
    strip(k, 'sign', s, -0.60, 0.60, 2.44, 2.70, 0x111114, 0.014 if fine > 1 else 0.03, 8 if fine > 1 else 4)
    # the line's number on its side, high in the window behind the first door
    w = float(s.W(2.2)) + 0.006
    k.face('sign', [(5.10, w, 2.07), (6.10, w, 2.07), (6.10, w, 2.32), (5.10, w, 2.32)], 0x111114, (0, 1, 0), lit=True)
    # the bumper: a dark band that stands a little out of the green, and the lip under it
    for y0, y1, out, col in ((0.56, 0.77, 0.035, 0x4a4c51), (0.20, 0.27, 0.03, INK)):
        m = 14 if fine > 1 else 6
        A = [('n', 14 + 76 * i / m) for i in range(m + 1)]
        for o in (-1, 1):
            for a, b in zip(A, A[1:]):
                q = [(np.array(s.point(c, y, o)) + np.array(s.normal(c, (y0 + y1) / 2, o)) * out * min(1.0, (c[1] - 14) / 14 + 0.05), y) for c, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
                N = s.normal(((a[0]), (a[1] + b[1]) / 2), 0.66, o)
                p = [tuple(e) for e, _ in q]
                k.face('matt', p, col, N)
                for j, up in ((3, 1), (0, -1)):           # (its upper and lower edge back to the skin)
                    c0, c1, y = a, b, (y1 if up > 0 else y0)
                    k.face('matt', [p[j], p[2 if up > 0 else 1], tuple(s.point(c1, y, o)), tuple(s.point(c0, y, o))], col, (0, 0, up))
    if fine > 1:
        turned(k, 'paint', on_nose(s, 0.0, 1.03, 0.004)[0], on_nose(s, 0.0, 1.03)[1], [(0.062, 0.0), (0.058, 0.018), (0.03, 0.026), (0.0, 0.027)], 0xd9dbde, 14)
        wiper(k, s, (0.70, 1.36), (0.80, 1.9), ((0.78, 1.45), (0.74, 2.35)))
        for o in (-1, 1):                                 # (the yellow eyes beside the cab that look back along its sides)
            block(k, 'paint', 7.66, 7.86, *sorted((o * 1.19, o * 1.36)), 2.46, 2.60, YELLOW, 0.035, 2, skip_under=False)
            turned(k, 'matt', (7.66, o * 1.29, 2.53), (-1, 0, 0), [(0.05, 0.0), (0.045, 0.012), (0.0, 0.016)], INK, 8)
        for u in (0.9, 6.35):
            for o in (-1, 1):
                block(k, 'paint', u - 0.05, u + 0.05, *sorted((o * 1.185, o * 1.21)), 2.62, 2.66, 0xe08a3a, 0.01, 1)
        for d, h in ((2.42, 0.70), (7.03, 0.53)):         # (its doors' frames stand out of the side by a finger)
            frames(k, s, d, h, YELLOW)
    # its wheels behind their covers
    for a in (4.0, 5.7):
        for o in (-1, 1):
            turned(k, 'matt', (a, o * 0.86, 0.3), (0, o, 0), [(0.3, -0.05), (0.3, 0.08), (0.0, 0.08)], RUST, 12 if fine > 1 else 7)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75, others=[beside(APROF)])
    return k


def amid(fine):
    hold(SOFT)
    k = Kit(0.0, 422)
    B_AM.lay(k, fine)
    under(k, AMID, -JA + GA, JA - GA, 1.05)
    cases(k, [(-3.9, -1.2, 0.66, 3.56, 0xa9adb2), (1.0, 3.9, 0.66, 3.55, 0xb2b6bb)], 3.36, fine)
    for c in (-JA, JA):
        bellows(k, c, GA, APROF, fine, 0.045, 0.13, 0xb4b6b9, 0x5a5b5f, 9)
        k.box('folds', c - GA, c + GA, -0.95, 0.95, 0.36, 0.42, INK, 't')
    if fine:
        for s in (-1, 1):
            rim(k, s * (JA - GA), s, APROF, 0.14, fine)
        for c in (-2.45, 2.45):
            for a in (c - 0.85, c + 0.85):
                for o in (-1, 1):
                    turned(k, 'matt', (a, o * 0.86, 0.3), (0, o, 0), [(0.3, -0.05), (0.3, 0.08), (0.0, 0.08)], RUST, 12 if fine > 1 else 7)
    if fine > 1:
        frames(k, AMID, 0.0, 0.70, YELLOW)
        for u in (-4.2, 4.2):
            for o in (-1, 1):
                block(k, 'paint', u - 0.05, u + 0.05, *sorted((o * 1.185, o * 1.21)), 2.62, 2.66, 0xe08a3a, 0.01, 1)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the older jointed tram
def ohead(fine):
    hold(SOFT)
    k = Kit(0.0, 431)
    s = OHEAD
    B_OH.lay(k, fine, OOPEN)
    under(k, s, GO, 9.0, 1.0)
    # the long dark cases along its roof, a rail along each side of them
    cases(k, [(0.7, 3.3, 0.74, 3.40, 0x55565b), (3.5, 5.6, 0.74, 3.36, 0x4c4d52), (6.9, 8.3, 0.6, 3.30, 0x606166)], 3.02, fine, 0.3)
    T.halfbow(k, 6.25, 3.14, 5.5, -1, fine)
    bogie(k, 6.0, 0.9, 0.33, 0.56, fine, (0.92, 0.36, 0x55504b))
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, 5.0, 7.0, 0.99, 0.42, 0.8); dark(k, GO, 1.3, 0.99, 0.42, 0.8)
    rim(k, GO, -1, OPROF, 0.16, fine)
    for a, b, y in ((1.5, 2.9, 0.22), (3.1, 4.7, 0.2), (7.4, 8.6, 0.24)):         # (the cases between its wheels)
        for o in (-1, 1):
            if fine > 1:
                block(k, 'matt', a, b, *sorted((o * 0.7, o * 1.03)), y, 0.46, 0x77787c, 0.025, 1)
            else:
                k.box('matt', a, b, *sorted((o * 0.7, o * 1.03)), y, 0.46, 0x77787c, 't')
    n = 4
    for o in (-1, 1):
        v = o * 0.86
        # its square headlamp, and at the tail the tall stack of red ones: both are there, each lit by the way it stands
        strip(k, 'matt', s, v - 0.165, v + 0.165, 0.86, 1.11, 0x24272a, 0.008, 3)
        strip(k, 'paint', s, v - 0.135, v + 0.135, 0.89, 1.08, 0xc9ccd0, 0.014, 2)
        strip(k, 'lamp', s, v - 0.105, v + 0.105, 0.915, 1.055, 0xf6f1e2, 0.022, 2)
        strip(k, 'red', s, o * 1.06 - 0.03, o * 1.06 + 0.03, 0.78, 0.95, 0x8e2f33, 0.018, 1)
        strip(k, 'paint', s, o * 1.06 - 0.03, o * 1.06 + 0.03, 0.97, 1.05, 0xd98c3c, 0.018, 1)
    strip(k, 'red', s, -0.12, 0.12, 2.885, 2.93, 0x8e2f33, 0.02, 1)
    strip(k, 'sign', s, -0.62, 0.62, 2.45, 2.70, 0x111114, 0.012 if fine > 1 else 0.03, 6 if fine > 1 else 3)
    w = float(s.W(2.2)) + 0.006
    k.face('sign', [(4.42, w, 2.16), (5.42, w, 2.16), (5.42, w, 2.41), (4.42, w, 2.41)], 0x111114, (0, 1, 0), lit=True)
    # the black bumper across its end, the coupling under a grey cloth
    m = 10 if fine > 1 else 5
    A = [('n', 24 + 66 * i / m) for i in range(m + 1)]
    for o in (-1, 1):
        for a, b in zip(A, A[1:]):
            q = [tuple(np.array(s.point(c, y, o)) + np.array(s.normal(c, 0.7, o)) * 0.07) for c, y in ((a, 0.52), (b, 0.52), (b, 0.66), (a, 0.66))]
            k.face('matt', q, INK, s.normal((a[0], (a[1] + b[1]) / 2), 0.7, o))
            for y, j, up in ((0.66, (3, 2), 1), (0.52, (0, 1), -1)):
                k.face('matt', [q[j[0]], q[j[1]], tuple(s.point(b, y, o)), tuple(s.point(a, y, o))], INK, (0, 0, up))
    if fine > 1:
        block(k, 'matt', 9.7, 10.42, -0.13, 0.13, 0.36, 0.56, 0x8c8c88, 0.06, 3, skip_under=False)
        wiper(k, s, (0.28, 1.47), (-0.22, 1.72), ((-0.75, 1.66), (0.30, 1.78)))
        for o in (-1, 1):                                 # (its mirrors on bent arms)
            k.tube('matt', [(9.25, o * 1.02, 2.62), (9.45, o * 1.30, 2.62), (9.45, o * 1.34, 2.45)], 0.016, INK, 6)
            block(k, 'matt', 9.41, 9.49, *sorted((o * 1.24, o * 1.42)), 2.05, 2.42, INK, 0.03, 2, skip_under=False)
        for d in (2.15, 7.75):
            frames(k, s, d, 0.66, CREAM, 0.52, 2.48, 0.035, 0.01)
        for o in (-1, 1):                                 # (the gutter along its roof's edge)
            k.tube('paint', [(GO + 0.05, o * 1.098, 2.80), (4.8, o * 1.098, 2.80), (8.6, o * 1.09, 2.80)], 0.016, dim(CREAM, 0.86), 6)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75, others=[beside(OPROF)])
    return k


def omid(fine):
    hold(SOFT)
    k = Kit(0.0, 432)
    B_OM.lay(k, fine, OMOPEN)
    under(k, OMID, -JO + GO, JO - GO, 1.0, 0.40)
    cases(k, [(-2.2, -0.1, 0.74, 3.42, 0x55565b), (0.2, 2.2, 0.74, 3.36, 0x4c4d52)], 3.02, fine, 0.3)
    for c in (-JO, JO):
        bellows(k, c, GO, OPROF, fine, 0.10, 0.17, 0x55524d, 0x2c2a29, 5)
        for f, q in ((c, 'truck'),):                      # (the wheels under a joint turn half way with the next section)
            b = Kit(0.0, 7); bogie(b, c, 0.9, 0.33, 0.56, fine, (0.92, 0.36, 0x55504b))
            for e in b.f: e.part = 'truckmatt'
            k.f += b.f
    if fine:
        for s in (-1, 1):
            rim(k, s * (JO - GO), s, OPROF, 0.16, fine)
            dark(k, *sorted((s * JO, s * (JO - 1.3))), 0.99, 0.42, 0.8)
    if fine > 1:
        frames(k, OMID, 0.0, 0.72, CREAM, 0.44, 2.48, 0.035, 0.01)
        for o in (-1, 1):
            k.tube('paint', [(-JO + GO + 0.05, o * 1.098, 2.80), (JO - GO - 0.05, o * 1.098, 2.80)], 0.016, dim(CREAM, 0.86), 6)
    k.shade(1.0, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the commuter train
def fend(fine):
    hold(SOFT)
    k = Kit(0.0, 441)
    s = FEND
    B_FE.lay(k, fine, FOPEN)
    under(k, s, s.a, 8.2, 1.4, 0.40)
    gangway(k, s.a, -1, fine, FPROF, 0.42, 0.40)
    cases(k, [(-9.0, -6.2, 0.95, 4.28, 0xb9bcc1), (-5.6, -3.0, 0.95, 4.24, 0x9fa3a9), (-1.4, 1.6, 0.95, 4.28, 0xb9bcc1), (2.2, 4.2, 0.9, 4.2, 0x8d9197)], 3.86, fine)
    bogie(k, 6.05, 1.25, 0.41, 0.76, fine, (1.12, 0.44, 0x4a4a4e))
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, 4.4, 7.7, 1.36, 0.36, 0.9); dark(k, s.a, -7.9, 1.36, 0.36, 0.9)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        lamp(k, s, o * 0.80, 1.42, 0.082, 'lamp', 0x8b8e94, n, 0.006, 0.02)
        lamp(k, s, o * 1.02, 1.49, 0.070, 'lamp', 0x8b8e94, n, 0.006, 0.02)
        lamp(k, s, o * 0.32, 3.50, 0.060, 'lamp', 0x8b8e94, n, 0.004, 0.016)
        # its buffers
        p = (9.80, o * 0.88, 0.98)
        turned(k, 'matt', p, (1, 0, 0), [(0.10, -0.25), (0.10, 0.18), (0.21, 0.20), (0.22, 0.24), (0.19, 0.27), (0.0, 0.29)], 0x35363b, 14 if fine > 1 else 8)
    strip(k, 'sign', s, -0.70, 0.70, 3.11, 3.32, 0x111114, 0.012 if fine > 1 else 0.03, 6 if fine > 1 else 3)
    w = float(s.W(2.5)) + 0.006
    for o in (-1, 1):
        k.face('sign', [(0.05, o * w, 2.30), (1.05, o * w, 2.30), (1.05, o * w, 2.55), (0.05, o * w, 2.55)], 0x111114, (0, o, 0), lit=True)
    # its coupling, the plough under its nose
    block(k, 'matt', 9.2, 10.55, -0.15, 0.15, 0.80, 1.04, 0x2a2b30, 0.04, 2, skip_under=False) if fine > 1 else k.box('matt', 9.2, 10.5, -0.15, 0.15, 0.80, 1.04, 0x2a2b30, '')
    if fine > 1:
        block(k, 'matt', 10.45, 10.72, -0.21, 0.21, 0.74, 1.10, 0x3c3d42, 0.05, 2, skip_under=False)
        turned(k, 'matt', (10.72, 0.07, 0.92), (1, 0, 0), [(0.09, 0.0), (0.05, 0.07), (0.0, 0.09)], 0x6d6e72, 10)
    plan = [(7.9, 1.42), (8.7, 1.30), (9.3, 0.95), (9.62, 0.45)]
    plan += [(u, -v) for u, v in reversed(plan)]
    for (u0, v0), (u1, v1) in zip(plan, plan[1:]):
        k.face('matt', [(u0 - 0.1, v0 * 0.95, 0.14), (u1 - 0.1, v1 * 0.95, 0.14), (u1, v1, 0.42), (u0, v0, 0.42)], 0x3c3d42, (v0 - v1, u1 - u0, -0.2))
    if fine > 1:
        wiper(k, s, (0.0, 2.08), (-0.34, 2.45), ((-0.42, 2.12), (-0.26, 2.86)))
        for o in (-1, 1):                                 # (its mirrors on bent arms by the cab)
            k.tube('paint', [(7.05, o * 1.50, 2.95), (7.45, o * 1.78, 2.98), (7.5, o * 1.84, 2.82)], 0.03, WHITE, 7)
            block(k, 'paint', 7.40, 7.60, *sorted((o * 1.75, o * 1.93)), 2.42, 2.82, WHITE, 0.05, 3, skip_under=False)
            for d in (-5.0, 2.1):                         # (a step under each door)
                block(k, 'matt', d - 0.72, d + 0.72, *sorted((o * 1.5, o * 1.68)), 0.53, 0.59, 0x5b5d62, 0.012, 1, skip_under=False)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75, others=[])
    return k


def fmid(fine):
    hold(SOFT)
    k = Kit(0.0, 442)
    s = FMID
    B_FM.lay(k, fine, FMOPEN)
    under(k, s, s.a, s.b, 1.4, 0.40)
    for w in (-1, 1):
        gangway(k, w * s.b, w, fine, FPROF, 0.42, 0.40)
    cases(k, [(-7.4, -4.9, 0.95, 4.28, 0xb9bcc1), (-1.4, 2.0, 0.95, 4.26, 0xa7abb1), (3.0, 7.3, 0.95, 4.28, 0xb9bcc1)], 3.86, fine)
    T.halfbow(k, -3.2, 3.96, 6.05, 1, fine)
    bogie(k, -8.6, 1.25, 0.41, 0.76, fine, (1.12, 0.44, 0x4a4a4e))        # (one under each joint, shared by two cars: each has the one before it)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, s.a, -6.4, 1.36, 0.36, 0.9); dark(k, 6.4, s.b, 1.36, 0.36, 0.9)
    if fine > 1:
        for o in (-1, 1):
            for d in (-3.9, 3.9):
                block(k, 'matt', d - 0.72, d + 0.72, *sorted((o * 1.5, o * 1.68)), 0.53, 0.59, 0x5b5d62, 0.012, 1, skip_under=False)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the metro
def mend(fine):
    hold(SOFT)
    k = Kit(0.0, 451)
    s = MEND
    B_ME.lay(k, fine)
    under(k, s, s.a, 10.2, 1.45, 0.87)
    gangway(k, s.a, -1, fine, MPROF, 0.88, 0.40)
    for c in (-7.7, 7.2):
        bogie(k, c, 1.05, 0.42, 0.76, fine, (1.10, 0.46, 0x45464a))
    if not fine:
        k.box('matt', -5.6, 5.0, -1.3, 1.3, 0.34, 0.88, 0x3a3b3f, 't')
        k.shade(1.0, 12, 0.7)
        return k
    keel(k, [(-5.7, -3.4, 1.36, 0.36, 0x55575c), (-3.0, 0.2, 1.36, 0.32, 0x4a4c51), (0.7, 2.6, 1.36, 0.40, 0x5d5f64), (3.0, 5.1, 1.36, 0.34, 0x4a4c51)], fine)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):
        lamp(k, s, o * 1.03, 1.50, 0.062, 'lamp', 0x3a3b40, n, 0.004, 0.016)
        lamp(k, s, o * 0.86, 1.47, 0.048, 'lamp', 0x3a3b40, n, 0.004, 0.016)
        strip(k, 'red', s, o * 1.15 - 0.04, o * 1.15 + 0.04, 1.52, 1.60, 0x8e2f33, 0.014)
    m = 6 if fine > 1 else 3
    strip(k, 'sign', s, -1.0, 0.06, 2.60, 2.86, 0x111114, 0.012 if fine > 1 else 0.03, m)
    if fine > 1:
        wiper(k, s, (0.18, 1.86), (0.62, 2.12), ((0.12, 2.02), (1.04, 2.24)))
        for o in (-1, 1):                                 # (the red ears beside its cab, the driver's mirrors in them)
            block(k, 'paint', 9.92, 10.16, *sorted((o * 1.50, o * 1.79)), 1.98, 2.62, RED, 0.07, 3, skip_under=False)
            k.face('screen', [(9.915, o * 1.56, 2.06), (9.915, o * 1.75, 2.06), (9.915, o * 1.75, 2.54), (9.915, o * 1.56, 2.54)], 0x15161a, (-1, 0, 0), lit=True)
        # what hangs under its nose: the coupling, cables, the steps' dark corners
        block(k, 'matt', 9.8, 11.25, -0.13, 0.13, 0.56, 0.80, 0x35363a, 0.035, 2, skip_under=False)
        block(k, 'matt', 11.05, 11.42, -0.23, 0.23, 0.50, 0.88, 0x6f7074, 0.05, 2, skip_under=False)
        turned(k, 'matt', (11.42, 0.08, 0.70), (1, 0, 0), [(0.10, 0.0), (0.05, 0.08), (0.0, 0.10)], 0x8d8e92, 10)
        for o in (-1, 1):
            k.tube('matt', [(10.3, o * 0.42, 0.86), (10.7, o * 0.44, 0.52), (11.1, o * 0.30, 0.60)], 0.026, INK, 6)
            block(k, 'matt', 9.1, 9.95, *sorted((o * 1.0, o * 1.45)), 0.50, 0.88, 0x3a3b3f, 0.04, 1, skip_under=False)
    else:
        k.box('matt', 9.8, 11.4, -0.18, 0.18, 0.54, 0.86, 0x4a4b4f, '')
    ribs(k, s.a, 9.0, fine)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


def ribs(k, a, b, fine):
    """Low red covers and ribs along a metro car's roof."""
    if fine < 2:
        return
    for c in (-8.0, -3.6, 0.6, 4.6):
        block(k, 'paint', c - 1.0, c + 1.0, -0.62, 0.62, 3.58, 3.70, dim(RED, 0.86), 0.04, 2, (0.12, 0.10))
        for i in range(5):
            u = c - 0.72 + 0.36 * i
            k.box('matt', u - 0.1, u + 0.1, -0.44, 0.44, 3.695, 3.712, dim(RED, 0.55), 'b')


def mmid(fine):
    hold(SOFT)
    k = Kit(0.0, 452)
    s = MMID
    B_MM.lay(k, fine)
    under(k, s, s.a, s.b, 1.45, 0.87)
    for w in (-1, 1):
        gangway(k, w * s.b, w, fine, MPROF, 0.88, 0.40)
    for c in (-7.7, 7.7):
        bogie(k, c, 1.05, 0.42, 0.76, fine, (1.10, 0.46, 0x45464a))
    if not fine:
        k.box('matt', -5.6, 5.6, -1.3, 1.3, 0.34, 0.88, 0x3a3b3f, 't')
        k.shade(1.0, 12, 0.7)
        return k
    keel(k, [(-5.7, -2.7, 1.36, 0.34, 0x4a4c51), (-2.2, 0.6, 1.36, 0.38, 0x5d5f64), (1.0, 2.9, 1.36, 0.32, 0x4a4c51), (3.4, 5.6, 1.36, 0.36, 0x55575c)], fine)
    ribs(k, s.a, s.b, fine)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


def kits():
    out = {}
    for fine, q in ((2, ''), (1, 'mid'), (0, 'far')):
        for head, tail, f in (('ahead', 'atail', ahead), ('ohead', 'otail', ohead)):
            k = f(fine); out[head + q] = k; out[tail + q] = T.mirrored(k)
        for name, f in (('amid', amid), ('omid', omid), ('fend', fend), ('fmid', fmid), ('mend', mend), ('mmid', mmid)):
            out[name + q] = f(fine)
    return out


def shapes():
    K = kits()
    for name, k in K.items():
        T.plainuv(k, SPOT); k.atlas = True
    T.R.parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'hel', 'bake')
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
