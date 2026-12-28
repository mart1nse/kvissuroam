"""The town hall's two ways in as they are in life: a door of 1.75 m to the square, a window like its neighbours to the yard. They stand in the wide openings of
raekoda.py until a car comes near, then dissolve into those openings' white cases (src/world/closedfront.js).

    /tmp/bv/bin/python tools/tartu/blender/raekodafront.py      (after raekoda.py; some seconds)

`shut0`, `open0`: what stands at the first door of raekodahallplan.json while it is shut and once it is open; `shut1`, `open1` the second's. All of it is one
part, so that a door is one drawing.
"""
import math

import raekoda as R
from raekoda import B9, AXES, D, E, FR, L, O, R0, R1, RED, RV, S, WH, Y, Kit, casing

W, TOP, OUT = 1.5, E + 4.0, 1.9            # the opening's half width and head; how far to a side the red courses give way to its case

BARE = []


def frame(a, b):
    k = Kit(S.y0); t = S.turn(k, (1402.65, 2873.9), -117.06, k); return k, t, t.front(a, b, Y['top'] - 0.6, 4.6, WH)


def fill(F, s, half, y0, foot=None):
    """The wall that is there in life between the opening and what stands in its middle, flush with the wall round it, and its courses."""
    N = F.dirs()[0]
    for a, b, lo, hi in ((s - W, s - half, y0, TOP), (s + half, s + W, y0, TOP), *([(s - half, s + half, y0, foot)] if foot else [])): F.quad('plaster', [(a, 0, lo), (b, 0, lo), (b, 0, hi), (a, 0, hi)], RED, N); BARE.append(F.k.f[-1])
    ys = [Y['plinth'] + 0.02 + i * (Y['belt'] - Y['plinth']) / 6 for i in range(7)]
    for a, b in ((s - OUT, s - half - 0.4), (s + half + 0.4, s + OUT)):
        for lo, hi in zip(ys, ys[1:]): F.box('plaster', a, b, 0, 0.045, max(y0, lo + 0.03), hi - 0.03, RED, '')


# ---------------------------------------------------------------- the door to the square
FRONT, BACK = ((R0, RV), (R1, RV)), ((L, -D), (0, -D)); kits = {}
k, t, F = frame(*FRONT); s = AXES[4] - R0; y0 = E + 1.12
fill(F, s, 0.875, y0)
F.door(s, 1.75, y0, TOP, col=0xe9e2da, leaves=2, light=0.27, frame=WH, depth=0.4, case=0.42, cc=WH, cp=0.14)
y = Y['gt'] - 0.62                                                  # (the carved light over it)
for i in range(7): a = math.pi * (i + 0.5) / 7; t.bar('paint', (18.2, RV - 0.33, y), (18.2 + 0.72 * math.cos(a), RV - 0.33, y + 0.5 * math.sin(a)), 0.03, 0.03, WH)
kits['shut0'] = k
k, t, F = frame(*FRONT); casing(F, s, y0); kits['open0'] = k

# ---------------------------------------------------------------- the window to the yard
k, t, F = frame(*BACK); s = B9[3]; y0 = 6.45; a, b, g = s - 0.6, s + 0.6, 0.36
fill(F, s, 0.6, y0, Y['gs'])
F.win(s, 1.2, Y['gs'], TOP, panes=(2, 3), frame=FR, fw=0.08, mull=0.1, trans=0.66, depth=0.22, sill=WH, bar=0.035)
for x0, x1 in ((a - g, a - 0.02), (b + 0.02, b + g)):
    F.box('plaster', x0, x1, 0, 0.11, E + 0.5, Y['gt'] + 0.02, WH, 'b')
    for j in range(3): c = x0 + (x1 - x0) * (j + 0.5) / 3; F.box('plaster', c - 0.035, c + 0.035, 0.11, 0.135, Y['gs'] + 0.1, Y['gt'] - 0.12, WH, 'b')
F.box('plaster', a - 0.02, b + 0.02, 0, 0.07, E + 0.5, Y['gs'] - 0.03, WH, 'b'); F.box('plaster', a - g - 0.03, b + g + 0.03, 0, 0.16, Y['gt'], Y['gt'] + 0.3, WH, ''); F.box('plaster', a - g - 0.09, b + g + 0.09, 0, 0.24, Y['gt'] + 0.3, Y['belt'] - 0.02, WH, '')
kits['shut1'] = k
k, t, F = frame(*BACK); casing(F, s, y0); kits['open1'] = k

bare_ = {id(f) for f in BARE}
for k in kits.values():
    # (the bare wall by itself: with the courses before it its few corners all come out dark, and that shows between them)
    bare = Kit(S.y0); bare.f = [f for f in k.f if id(f) in bare_]; k.f = [f for f in k.f if not id(f) in bare_]
    if bare.f: bare.shade(1.8, 20, 0.62, others=[R.k, R.f])
    k.shade(1.8, 20, 0.62, others=[R.k, R.f, bare]); k.f += bare.f
    for f in k.f: f.part = 'plaster'
S.save(kits, 'raekodafront')
