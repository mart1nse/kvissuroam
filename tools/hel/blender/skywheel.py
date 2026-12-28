"""What turns of the SkyWheel on Katajanokka (28 Dec 2026; Martin: "make it possible to drive on to it and then it will take you for a loop. you can use arrows to
look right left and jump off at any time"): the rims with their spokes, a cabin (27 of them hang there), and in the place of three cabins an open gondola a car stands
on. Its stand, deck and ramps are allas.py's; how it all moves is src/world/hel/skywheel.js, whose figures R, HANG and SLOT are the ones here.
    <Blender python> tools/hel/blender/skywheel.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, Site, Turn, dim, mixed  # noqa: E402

WHITE, SKY, PLANK, IRON, NEON = 0xf1f2f2, 0x58b4dc, 0xb9a88f, 0x3a3c40, 0x7fe8ff
S = Site('skywheel', (0.0, 0.0), 0.0)
M = 30; r = 17.6; R = 17.9; HANG = 2.61; BAY = 4.0; V = 1.6                                  # (slots; the rim; where a cabin's axle sits; the gondola's floor under its axle; the round bay in the rims it swings in; the rims' half distance)
at90 = lambda k: Turn(k, (0, 0), math.radians(90.0))                                          # (as allas.py: u south, v west, so the file is in the map's own axes)

# ---- the rims, round the axle (0, 0, 0): slot 0, the gondola's, at the bottom
k = Kit(0.0); T = at90(k); ring = lambda q, r_, v: (r_ * math.sin(q), v, -r_ * math.cos(q)); bay = lambda a, v: (BAY * math.sin(a), v, -R + BAY * math.cos(a))
def edge(rad):
    """Where a rim of that radius meets the bay: its angle round the axle, and round the gondola's own axle."""
    q = math.acos((rad * rad + R * R - BAY * BAY) / (2 * rad * R)); return q, math.atan2(rad * math.sin(q), R - rad * math.cos(q))
for v in (-V, V):
    for rad, w in ((r, 0.17), (r - 1.5, 0.1)):
        q0, a0 = edge(rad); n = 60; T.tube('paint', [ring(q0 + (2 * math.pi - 2 * q0) * i / n, rad, v) for i in range(n + 1)], w, WHITE, 5)
    a0 = edge(r)[1]; T.tube('paint', [bay(-a0 + 2 * a0 * i / 18, v) for i in range(19)], 0.17, WHITE, 6)
    q0 = edge(r)[0]; T.tube('lamp', [ring(q0 + (2 * math.pi - 2 * q0) * i / 60, r + 0.02, v + math.copysign(0.19, v)) for i in range(61)], 0.045, dim(NEON, 0.8), 3); T.tube('lamp', [bay(-a0 + 2 * a0 * i / 18, v + math.copysign(0.19, v)) for i in range(19)], 0.045, dim(NEON, 0.8), 3)
    for i in range(1, M - 1):
        q = 2 * math.pi * i / M; s = math.pi / M
        if i > 1: T.tube('paint', [ring(q, r - 1.5, v), ring(q + s, r, v)], 0.05, WHITE, 3)
        if i < M - 2 or i == M - 2: T.tube('paint', [ring(q + s, r, v), ring(q + 2 * s, r - 1.5, v)], 0.05, WHITE, 3)
    for i in range(0, M, 2): q = 2 * math.pi * i / M; T.tube('paint', [ring(q + 0.12, 0.9, v * 1.3), ring(q, r - 1.5 if i else R - BAY, v)], 0.07, WHITE, 3)
    for r_ in (6.2, 11.6): T.tube('paint', [ring(2 * math.pi * i / 15, r_, v * 1.1) for i in range(16)], 0.05, WHITE, 3)
    for e in (-1, 1): T.bar('paint', bay(e * 0.6, v), (0, v, -R), 0.13, 0.13, WHITE)          # (two arms to the gondola's axle, wide apart: a car leaves between them)
    T.lathe('paint', 0, v * 1.45, [(0.75, -0.5), (0.75, 0.5)], WHITE, 14)
for i in range(2, M - 1): q = 2 * math.pi * i / M; T.bar('paint', ring(q, R, -V), ring(q, R, V), 0.14, 0.14, WHITE, 'az')

# ---- a cabin, round its axle; light in it
c = Kit(0.0); C = at90(c); warm = lambda u, v, y: mixed(0x4a4038, 0xe8bd80, max(0.0, min(1.0, (y + 1.75) / 1.1)))
C.box('paint', -0.85, 0.85, -0.95, 0.95, -2.35, -1.75, WHITE, ''); C.box('paint', -0.87, 0.87, -0.97, 0.97, -2.2, -1.95, SKY, 'tb'); C.box('paint', -0.85, 0.85, -0.95, 0.95, -0.62, -0.32, SKY, '')
C.box('lamp', -0.78, 0.78, -0.88, 0.88, -1.75, -0.62, warm, 'tb')
for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): C.box('paint', a * 0.8 - 0.05, a * 0.8 + 0.05, b * 0.9 - 0.05, b * 0.9 + 0.05, -1.75, -0.62, WHITE, 'tb')
for e in (-1, 1):                                                                             # (the panes' bars, and the backs of the two benches seen through them)
    C.box('paint', -0.025, 0.025, e * 0.9 - 0.03, e * 0.9 + 0.03, -1.75, -0.62, WHITE, 'tb'); C.box('paint', e * 0.8 - 0.03, e * 0.8 + 0.03, -0.025, 0.025, -1.75, -0.62, WHITE, 'tb')
    for d in (-1, 1): C.box('paint', d * 0.42 - 0.3, d * 0.42 + 0.3, e * 0.89 - 0.008, e * 0.89 + 0.008, -1.75, -1.42, IRON, 'b')
for e in (-1, 1): C.bar('paint', (0, e * 0.9, -0.4), (0, e * 0.9, 0.05), 0.12, 0.1, WHITE)

# ---- the gondola, round the middle of its floor: open to both sides, rails at its ends
g = Kit(0.0); G = at90(g); h = at90(g); hl, hw = 3.0, 1.2
for i in range(10): a, b = -hl + 2 * hl * i / 10, -hl + 2 * hl * (i + 1) / 10; G.box('boards', a, b, -hw, hw, -0.14, 0.0, dim(PLANK, 0.9 + 0.07 * (i % 2)), '')
for e in (-1, 1):
    G.box('paint', -hl - 0.04, hl + 0.04, e * hw - 0.05, e * hw + 0.05, -0.2, -0.01, WHITE, ''); G.box('lamp', -hl, hl, e * (hw + 0.055) - 0.012, e * (hw + 0.055) + 0.012, -0.13, -0.08, NEON, '')
    for d in (-1, 1): G.box('paint', e * 2.92 - 0.06, e * 2.92 + 0.06, d * 1.14 - 0.06, d * 1.14 + 0.06, -0.14, 1.95, WHITE, 'b'); G.bar('paint', (e * 2.92, d * 1.14, 1.93), (0, d * 1.28, HANG), 0.1, 0.12, WHITE)
    G.box('paint', e * 2.98 - 0.04, e * 2.98 + 0.04, -1.14, 1.14, 0.12, 0.62, SKY, ''); G.bar('paint', (e * 2.95, -1.14, 0.98), (e * 2.95, 1.14, 0.98), 0.06, 0.06, WHITE); G.bar('paint', (e * 2.92, -1.14, 1.92), (e * 2.92, 1.14, 1.92), 0.09, 0.09, WHITE)
G.bar('paint', (0, -V, HANG), (0, V, HANG), 0.16, 0.16, WHITE)
for q in (c, g): q.shade(0.8, 16, 0.5)
S.save({'rotor': k, 'cabin': c, 'gondola': g}, name='skywheel')
