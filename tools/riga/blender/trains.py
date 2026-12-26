"""Riga's two trains, made whole again in Blender as its trams were (trams.py; Martin, 26 Dec 2026: "trams could use perhaps some more detail and blendered look? with
shades etc", then "can all the trams etc be revamped in finland aswell?" and "add trams (tallinn specific) etc to tallinn aswell?"). lines.py takes the shapes from
here and writes them with the trams; what is painted on them, and the shade where they meet, is one picture for both (trainpaint.py).

    <venv python> tools/riga/blender/trains.py                  (bpy 5.3.1; the picture with its shade, some two minutes: public/data/riga/bake/trains.webp)
    ... trains.py paint to <file>                               the picture without the shade, for a look at the paint
    ... trains.py view <dir> [plain] [names]                    in a small studio, to look at

  vend vmid    the graphite and yellow train of 2023: its end with the tall black windscreen, its middle with the bow on its roof; low between its doors
  eend emid    the older one, blue and yellow under a brown roof, two windows and one round lamp in its flat front

u along the way with the nose along + u, u 0 amidships, v to its right, y up from the rails' tops. Three forms each: `fine` 2 near by, 1, and 0 from afar. How a body
is made: tools/hel/blender/carkit.py. Shapes and colours after street photographs of 2023 to 2026, for looking at only; no operator's name, number or mark, no
maker's badge.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'hel', 'blender'))
from carkit import Body, INK, T, bogie, cases, dark, gangway, lamp, lit, place_charts, rows, strip, under, wiper  # noqa: E402
from trams import Chart, Skin, block, on_nose, turned  # noqa: E402
from parts import Kit, dim, hold  # noqa: E402

YELLOW, SLATE = 0xf2bb1c, 0x414a51
STRAW, NAVY, CREAM, SCARLET, BROWN = 0xefc136, 0x2f3b78, 0xe9e6df, 0xd9402f, 0x67534c
SOFT = 0.20                                               # (how much of the game's pastel these take, as the trams)
# each kind's two colours in the glass charts, as src/world/riga/lines.js has them
LOOKS = {'v': (YELLOW, SLATE), 'o': (STRAW, NAVY)}
WIDE, TALL = 2048, 1536
NEW, OLD = 72, 72                                         # (dots a metre along their sides)

# the train of 2023
VPROF = [(0.42, 1.30), (0.60, 1.365), (0.90, 1.40), (1.30, 1.42), (2.40, 1.42), (3.00, 1.405), (3.30, 1.375), (3.55, 1.29), (3.76, 1.13), (3.92, 0.88), (4.01, 0.50), (4.05, 0.0)]
VTIP = [(0.42, 0.50), (0.55, 0.22), (0.75, 0.05), (0.95, 0.0), (1.15, 0.07), (1.50, 0.16), (2.00, 0.34), (2.50, 0.58), (3.00, 0.88), (3.35, 1.16), (3.60, 1.45), (3.80, 1.95), (3.95, 2.6), (4.05, 3.1)]
VDEEP = [(0.42, 1.00), (1.00, 1.10), (2.00, 1.25), (3.00, 1.35), (3.60, 1.50), (4.05, 1.7)]   # (no higher up may a nose begin behind its `lean`'s first figure, or the roof folds over there)
VEND = Skin(-13.72, 14.1, VPROF, nose=(VTIP, VDEEP, 2.7), lean=(9.2, 12.75))
VMID = Skin(-12.62, 12.62, VPROF)
VROWS = rows([0.50, 0.68, 1.10, 1.70, 2.05, 2.20, 2.70, 3.15, 3.42, 3.66, 3.84, 3.97], [0.80, 2.00, 2.60, 3.30, 3.55, 3.76], [0.42, 1.10, 2.40, 3.42, 3.92, 4.05])
VD = (0.70, 0.56, 2.86)                                   # (a door: half its width, its foot, its head)
VDOORS, VMDOORS = (-1.2, 7.9), (-4.6, 4.6)
B_VE = Body('VE', VEND, 1.42, 3.04, VROWS, NEW, {o: list(VDOORS) for o in (1, -1)}, VD, 1.22, 3.44, one=True, turn=42.0, fppm=130, dppm=120)
B_VM = Body('VM', VMID, 1.42, 3.04, VROWS, NEW, {o: list(VMDOORS) for o in (1, -1)}, VD, one=True, dppm=120)
VOPEN = [(-13.95, -10.55, 0.94), (9.42, 12.50, 0.90)]     # (its skirt's openings over the wheels)
VMOPEN = [(-12.9, -9.45, 0.94), (9.45, 12.9, 0.94)]
# the older one
OPROF = [(0.86, 1.65), (0.95, 1.685), (1.20, 1.71), (1.70, 1.72), (3.00, 1.72), (3.25, 1.70), (3.50, 1.62), (3.75, 1.43), (3.95, 1.13), (4.08, 0.77), (4.15, 0.40), (4.18, 0.0)]
OTIP = [(0.86, 0.14), (1.10, 0.05), (1.45, 0.0), (1.90, 0.02), (2.10, 0.10), (2.60, 0.28), (3.00, 0.45), (3.25, 0.56), (3.50, 0.68), (3.75, 0.92), (3.95, 1.22), (4.10, 1.55), (4.18, 1.75)]
ODEEP = [(0.86, 0.42), (1.45, 0.45), (3.00, 0.55), (3.60, 0.78), (3.95, 0.80), (4.18, 0.62)]
OEND = Skin(-9.78, 9.8, OPROF, nose=(OTIP, ODEEP, 3.4), lean=(7.4, 9.0))
OMID = Skin(-9.78, 9.78, OPROF)
OROWS = rows([0.95, 1.12, 1.45, 1.66, 2.05, 2.40, 2.75, 3.25, 3.48, 3.70, 3.90, 4.05, 4.14], [1.20, 2.10, 2.60, 3.38, 3.60, 3.85], [0.86, 1.20, 2.40, 3.40, 3.85, 4.18])
OD = (0.68, 0.90, 3.08)
B_OE = Body('OE', OEND, 1.86, 3.11, OROWS, OLD, {o: [-7.6, 5.4] for o in (1, -1)}, OD, 2.00, 3.16, one=True, turn=40.0, fppm=130, dppm=120)
B_OM = Body('OM', OMID, 1.86, 3.11, OROWS, OLD, {o: [-7.6, 7.6] for o in (1, -1)}, OD, one=True, dppm=120)
BODIES = [B_VE, B_VM, B_OE, B_OM]

USED = place_charts(BODIES, WIDE, TALL)
SPOTS = {'paint': (WIDE - 24, TALL - 24), 'glass': (WIDE - 56, TALL - 24)}
SPOT = {k: (x / WIDE, y / TALL) for k, (x, y) in SPOTS.items()}


def begin(seed):
    """A new shape, its places in this picture (the trams' has another height)."""
    Chart.wide, Chart.tall = WIDE, TALL
    hold(SOFT)
    return Kit(0.0, seed)


def steps(k, doors, w, y):
    """The step that stands out under each door."""
    for d in doors:
        for o in (-1, 1):
            block(k, 'matt', d - 0.72, d + 0.72, *sorted((o * (w - 0.10), o * (w + 0.055))), y, y + 0.055, 0x5d5f63, 0.012, 1, skip_under=False)


def handrails(k, s, us, y0, y1):
    """The rails beside a driver's door."""
    for u in us:
        for o in (-1, 1):
            w = float(s.W((y0 + y1) / 2))
            k.tube('matt', [(u, o * (w - 0.01), y0), (u, o * (w + 0.05), y0 + 0.04), (u, o * (w + 0.05), y1 - 0.04), (u, o * (w - 0.01), y1)], 0.014, 0x9a9b9e, 6)


# ---------------------------------------------------------------- the train of 2023
HOUSING, COOLER = 0x35383d, 0x8a8d91


def vroof(k, list_, fine):
    """The housings on its roof: long dark ones with their sides drawn in, a pale cooler here and there."""
    for a, b, w, y, col in list_:
        if fine > 1:
            block(k, 'matt', a, b, -w, w, 3.86, y, col, 0.045, 2, (0.34, 0.24))
            n = max(2, round((b - a - 0.9) / 0.5))
            for i in range(n):
                u = a + 0.45 + (b - a - 0.9) * (i + 0.5) / n
                k.box('matt', u - 0.17, u + 0.17, -w + 0.42, w - 0.42, y - 0.005, y + 0.022, dim(col, 0.72), 'b')
        else:
            k.box('matt', a + 0.17, b - 0.17, -w + 0.12, w - 0.12, 3.86, y, col, 'b')


def vend(fine):
    k = begin(561)
    s = VEND
    B_VE.lay(k, fine, VOPEN)
    under(k, s, s.a, 12.6, 1.22, 0.46)
    gangway(k, s.a, -1, fine, VPROF, 0.47, 0.38)
    vroof(k, [(-13.0, -10.1, 1.0, 4.46, HOUSING), (-9.6, -7.9, 0.94, 4.36, COOLER), (-7.4, -3.4, 1.0, 4.48, HOUSING), (-2.6, 0.4, 0.98, 4.40, HOUSING), (1.2, 5.6, 1.0, 4.48, HOUSING), (6.2, 7.6, 0.92, 4.34, COOLER), (8.2, 10.6, 0.96, 4.40, HOUSING)], fine)
    for c in (-12.2, 10.95):
        bogie(k, c, 1.15, 0.42, 0.80, fine, (1.10, 0.44, 0x45464b))
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, s.a, -10.4, 1.22, 0.36, 1.0); dark(k, 9.3, 12.6, 1.22, 0.36, 1.0)
    n = 12 if fine > 1 else 7
    for o in (-1, 1):                                     # (its lamps in their dark slanted corners; a small one over the windscreen)
        lamp(k, s, o * 0.93, 1.30, 0.070, 'lamp', 0x26272b, n, 0.006, 0.02)
        lamp(k, s, o * 1.05, 1.47, 0.060, 'lamp', 0x26272b, n, 0.006, 0.02)
        strip(k, 'red', s, o * 1.165 - 0.045, o * 1.165 + 0.045, 1.60, 1.74, 0x8e2f33, 0.014)
    lamp(k, s, 0.0, 3.56, 0.05, 'lamp', 0x26272b, n, 0.004, 0.016)
    strip(k, 'sign', s, -0.60, 0.60, 3.12, 3.34, 0x111114, 0.012 if fine > 1 else 0.03, 6 if fine > 1 else 3)
    # the dark bumper that stands out under the nose, its coupling, the plough
    plan = [(12.55, 1.36), (13.15, 1.27), (13.65, 1.02), (13.98, 0.62), (14.10, 0.0)]
    plan += [(u, -v) for u, v in reversed(plan[:-1])]
    for (u0, v0), (u1, v1) in zip(plan, plan[1:]):
        n_ = (v0 - v1, u1 - u0)
        k.face('matt', [(u0, v0, 0.52), (u1, v1, 0.52), (u1, v1, 0.98), (u0, v0, 0.98)], 0x303338, (*n_, 0.0))
        k.face('matt', [(u0, v0, 0.98), (u1, v1, 0.98), (u1 - 0.18, v1 * 0.9, 1.03), (u0 - 0.18, v0 * 0.9, 1.03)], 0x3b3e44, (*(0.15 * e for e in n_), 1.0))
        k.face('matt', [(u0 - 0.12, v0 * 0.94, 0.17), (u1 - 0.12, v1 * 0.94, 0.17), (u1, v1, 0.52), (u0, v0, 0.52)], 0x24252a, (*n_, -0.2))
    if fine > 1:
        block(k, 'matt', 13.4, 14.36, -0.20, 0.20, 0.62, 0.94, 0x2a2b30, 0.05, 2, skip_under=False)
        turned(k, 'matt', (14.36, 0.0, 0.78), (1, 0, 0), [(0.15, -0.02), (0.15, 0.04), (0.05, 0.12), (0.0, 0.13)], 0x55565b, 12)
        wiper(k, s, (0.0, 1.38), (-0.36, 1.95), ((-0.48, 1.62), (-0.28, 2.34)))
        for o in (-1, 1):                                 # (the cameras that stand for mirrors; the horns on its brow)
            k.tube('matt', [(12.05, o * 1.36, 3.16), (12.12, o * 1.50, 3.20), (12.20, o * 1.53, 3.12)], 0.028, INK, 7)
            turned(k, 'matt', (11.35, o * 0.32, 4.16), (1, 0, 0), [(0.035, -0.22), (0.035, 0.0), (0.09, 0.12), (0.0, 0.10)], 0x55565b, 10)
        steps(k, VDOORS, float(s.W(0.55)), 0.47)
    else:
        k.box('matt', 13.4, 14.36, -0.20, 0.20, 0.62, 0.94, 0x2a2b30, '')
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


def vmid(fine):
    k = begin(562)
    s = VMID
    B_VM.lay(k, fine, VMOPEN)
    under(k, s, s.a, s.b, 1.22, 0.46)
    for w in (-1, 1):
        gangway(k, w * s.b, w, fine, VPROF, 0.47, 0.38)
    vroof(k, [(-12.0, -8.6, 1.0, 4.48, HOUSING), (-8.0, -6.4, 0.94, 4.36, COOLER), (-5.8, -3.4, 0.96, 4.42, HOUSING), (1.2, 5.0, 1.0, 4.48, HOUSING), (5.6, 7.0, 0.92, 4.34, COOLER), (7.6, 11.8, 1.0, 4.46, HOUSING)], fine)
    T.halfbow(k, -1.6, 4.02, 5.5, 1, fine)
    for c in (-11.1, 11.1):
        bogie(k, c, 1.15, 0.42, 0.80, fine, (1.10, 0.44, 0x45464b))
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    dark(k, s.a, -9.3, 1.22, 0.36, 1.0); dark(k, 9.3, s.b, 1.22, 0.36, 1.0)
    if fine > 1:
        steps(k, VMDOORS, float(s.W(0.55)), 0.47)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


# ---------------------------------------------------------------- the older one
def ounder(k, s, fine, list_):
    """What hangs under it between its wheels, its bogies, the vents along its roof."""
    under(k, s, s.a, 9.0, 1.6, 0.90)
    for c in (-6.65, 6.65):
        bogie(k, c, 1.25, 0.47, 0.80, fine, (1.10, 0.50, 0x4c4643))
    for a, b, v, y in list_:
        for o in (-1, 1):
            block(k, 'matt', a, b, *sorted((o * 0.5, o * v)), y, 0.90, 0x4a4648, 0.03, 1, skip_under=False) if fine > 1 else k.box('matt', a, b, *sorted((o * 0.5, o * v)), y, 0.90, 0x4a4648, 't')
    if not fine: return
    for u in (-7.0, -4.2, -1.4, 1.4, 4.2):
        for o in (-1, 1):
            q = sorted((o * 0.50, o * 0.92))
            block(k, 'matt', u - 0.42, u + 0.42, *q, 3.90, 4.24, dim(BROWN, 0.82), 0.05, 2 if fine > 1 else 1, (0.10, 0.05))


def eend(fine):
    k = begin(563)
    s = OEND
    B_OE.lay(k, fine)
    gangway(k, s.a, -1, fine, OPROF, 1.0, 0.27)
    ounder(k, s, fine, [(-4.6, -2.0, 1.42, 0.40), (-1.4, 1.6, 1.36, 0.34), (2.2, 4.4, 1.42, 0.44)])
    # the round lamp on its brow in its casing
    c, n = (9.8 - 0.80, 0.0, 3.56), 16 if fine > 1 else 8
    turned(k, 'paint' if fine else 'matt', c, (1, 0, 0), [(0.25, -0.70), (0.25, 0.10), (0.225, 0.14), (0.19, 0.12)], STRAW, n)
    lit(k, 'lamp', lambda: turned(k, 'lamp', c, (1, 0, 0), [(0.19, 0.10), (0.12, 0.05), (0.0, 0.03)], 0xf6f1e2, n))
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    for o in (-1, 1):
        lamp(k, s, o * 0.92, 1.46, 0.105, 'lamp', 0xb9bac0, n, 0.012, 0.03)
        lamp(k, s, o * 0.64, 1.46, 0.072, 'red', 0xb9bac0, n, 0.012, 0.03)
    # the plough with its pale ribs, the coupling
    for i in range(5 if fine > 1 else 1):
        y0, y1 = (0.30 + 0.112 * i, 0.30 + 0.112 * i + 0.075) if fine > 1 else (0.30, 0.86)
        block(k, 'matt', 9.05, 9.62 + 0.05 * i, -1.22, 1.22, y0, y1, SCARLET if i % 2 == 0 else CREAM, 0.016, 1, skip_under=False)
    if fine > 1:
        k.box('matt', 9.0, 9.52, -1.14, 1.14, 0.32, 0.88, 0x3a2f30, 'b')
        block(k, 'matt', 9.3, 10.0, -0.14, 0.14, 0.90, 1.14, 0x3a3634, 0.03, 1, skip_under=False)
        block(k, 'matt', 9.92, 10.16, -0.21, 0.21, 0.86, 1.18, 0x4a4541, 0.05, 2, skip_under=False)
        for o in (-1, 1):
            wiper(k, s, (o * 0.50, 3.06), (o * 0.42, 2.70), ((o * 0.30, 2.42), (o * 0.54, 2.92)))
            k.tube('matt', [(9.45, o * 1.18, 1.98), (9.72, o * 1.12, 1.99), (9.83, o * 0.72, 1.99)], 0.016, 0xc9cacd, 6)
        handrails(k, s, (6.40, 7.30), 1.10, 2.10)
        steps(k, (-7.6, 5.4), 1.66, 0.80)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


def emid(fine):
    k = begin(564)
    s = OMID
    B_OM.lay(k, fine)
    for w in (-1, 1):
        gangway(k, w * s.b, w, fine, OPROF, 1.0, 0.27)
    ounder(k, s, fine, [(-4.6, -2.4, 1.42, 0.38), (-1.8, 1.9, 1.38, 0.34), (2.5, 4.6, 1.42, 0.42)])
    T.halfbow(k, -5.6, 4.14, 5.5, 1, fine)
    if not fine:
        k.shade(1.0, 12, 0.7)
        return k
    if fine > 1:
        steps(k, (-7.6, 7.6), 1.66, 0.80)
    k.shade(1.2, 24 if fine > 1 else 12, 0.75)
    return k


if __name__ == '__main__':
    sys.modules['trains'] = sys.modules['__main__']
    print('the picture is taken to', USED, 'of', TALL, flush=True)
    import trainpaint
    trainpaint.main(sys.argv[1:])
