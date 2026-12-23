"""The TV tower (Tallinna teletorn), its entrance and the garden before it, in Blender (Martin, 22 Dec 2026: "go over all the POI
points and all what has been created by hand previously"). Every height and place is the ones src/world/tln/teletorn.js and
teletornfront.js have (read off the city's model, the air photos and the street photos for them, 28 to 30 Nov 2026), so what a car
meets, the glass that breaks, the lift and the jump are as they were; what is on the podium's roof, the panels, the frames and the
things in the garden are from the slanted air photos of May 2024 and two street panoramas of 2018 (none in the repo).

  <python with bpy> tools/tln/blender/tvtower.py      # public/data/tln/bake/tvtower.bin (the tower), tvgarden.bin (the walk, the garden)

Frame: the map's own axes, x east and z south, from the tower's middle; heights over the ground there. `head` (over 150 m) counts
its heights from 235 m.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from mapdata import ground
from parts import Kit, dim, mixed, write

parts.hold(0.6)
C = (2307.2, -940.2)
G0 = ground(*C)
HEAD = 235.0
R0, R1, SH0, SH1 = 7.4, 5.8, 11.0, 152.0
TAU = 2 * math.pi
rad = math.radians
WHITE, PANEL, CONC, CONC2, DARK, STEEL, FELT = 0xe9e7e0, 0xd9d2c4, 0xb9b6ae, 0xa5a29a, 0x33363d, 0x9aa2aa, 0x787671
GLASS, GLASS2, GLASS3, RED, LATT, DISH, SOFFIT = 0x46586a, 0x5a7186, 0x35434f, 0xc0493a, 0xa8442f, 0xe9e8e3, 0x8a7362
WOOD, GRANITE, FLOOR, LIGHT, BLACK = 0x9a7650, 0xbfc1c3, 0x7a7d82, 0xffe6bb, 0x25272b
K = {n: Kit(0.0, seed=5) for n in ('foot', 'foot_fine', 'head', 'head_fine', 'gate', 'gate_fine', 'yard', 'yard_fine')}
rnd = random.Random(11)


def noise(u, v, k, seed=0):
    u, v = u / k + seed * 17.3, v / k - seed * 9.1; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def on(r, a, y): return (r * math.cos(a), r * math.sin(a), y)
def h(u, v): return ground(C[0] + u, C[1] + v) - G0


# ---------------------------------------------------------------- shapes round the tower
def wall(k, part, r0, r1, a0, a1, y0, y1, col, n, out=1, lit=False, smooth=True):
    """A strip of a round wall from a0 to a1, its foot at radius r0 and its top at r1."""
    l = math.hypot(r1 - r0, y1 - y0) or 1; nr, ny = (y1 - y0) / l * out, (r0 - r1) / l * out
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        pts = [on(r0, a, y0), on(r0, b, y0), on(r1, b, y1), on(r1, a, y1)]
        if smooth and not lit: k._smooth(part, pts, [(nr * math.cos(q), nr * math.sin(q), ny) for q in (a, b, b, a)], [parts.soft(col(*p) if callable(col) else col) for p in pts])
        else: m = (a + b) / 2; k.face(part, pts, col, (nr * math.cos(m), nr * math.sin(m), ny), lit)


def ring(k, part, r0, r1, a0, a1, y, col, n, up=1):
    """A flat ring (or a part of one) at a height."""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        pts = [on(r0, a, y), on(r1, a, y), on(r1, b, y), on(r0, b, y)] if r0 > 1e-3 else [(0, 0, y), on(r1, a, y), on(r1, b, y)]
        k.face(part, pts, col, (0, 0, up))


def block(k, part, r, a, y0, y1, w, d, col, skip=''):
    """A box standing on a round wall: w along it, from r - d to r out; faces in skip left out (i the inner one, b under, t on top)."""
    c, s = math.cos(a), math.sin(a); t = (-s * w / 2, c * w / 2)
    P = lambda q, e, y: (c * q + t[0] * e, s * q + t[1] * e, y)
    i, o = r - d, r
    F = {'o': ([P(o, -1, y0), P(o, 1, y0), P(o, 1, y1), P(o, -1, y1)], (c, s, 0)), 'i': ([P(i, -1, y0), P(i, 1, y0), P(i, 1, y1), P(i, -1, y1)], (-c, -s, 0)),
         'l': ([P(i, -1, y0), P(o, -1, y0), P(o, -1, y1), P(i, -1, y1)], (s, -c, 0)), 'r': ([P(i, 1, y0), P(o, 1, y0), P(o, 1, y1), P(i, 1, y1)], (-s, c, 0)),
         't': ([P(i, -1, y1), P(o, -1, y1), P(o, 1, y1), P(i, 1, y1)], (0, 0, 1)), 'b': ([P(i, -1, y0), P(o, -1, y0), P(o, 1, y0), P(i, 1, y0)], (0, 0, -1))}
    for q, (pts, out) in F.items():
        if q not in skip: k.face(part, pts, col, out)


def rbox(k, part, u, v, yaw, l, w, y0, y1, col, skip='b'):
    """A box turned on the level: l along (cos yaw, sin yaw), w across."""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, y: (u + c * a - s * b, v + s * a + c * b, y); a, b = l / 2, w / 2
    F = {'e': ([P(a, -b, y0), P(a, b, y0), P(a, b, y1), P(a, -b, y1)], (c, s, 0)), 'w': ([P(-a, -b, y0), P(-a, b, y0), P(-a, b, y1), P(-a, -b, y1)], (-c, -s, 0)),
         's': ([P(-a, b, y0), P(a, b, y0), P(a, b, y1), P(-a, b, y1)], (-s, c, 0)), 'n': ([P(-a, -b, y0), P(a, -b, y0), P(a, -b, y1), P(-a, -b, y1)], (s, -c, 0)),
         't': ([P(-a, -b, y1), P(a, -b, y1), P(a, b, y1), P(-a, b, y1)], (0, 0, 1)), 'b': ([P(-a, -b, y0), P(a, -b, y0), P(a, b, y0), P(-a, b, y0)], (0, 0, -1))}
    for q, (pts, out) in F.items():
        if q not in skip: k.face(part, pts, col, out)


def turned(k, part, o, axis, prof, col, n=10, both=False):
    """A round thing about an axis through o: prof [(radius, along the axis)...]."""
    l = math.sqrt(sum(q * q for q in axis)); d = [q / l for q in axis]; s = (-d[1], d[0], 0) if abs(d[2]) < 0.99 else (1, 0, 0)
    q = math.sqrt(sum(e * e for e in s)); s = [e / q for e in s]; t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]
    at = lambda r, e, a: tuple(o[i] + d[i] * e + (s[i] * math.cos(a) + t[i] * math.sin(a)) * r for i in range(3))
    for (r0, e0), (r1, e1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, e1 - e0)
        if l < 1e-6: continue
        nr, ne = (e1 - e0) / l, (r0 - r1) / l
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n
            pts = [at(r0, e0, a), at(r0, e0, b), at(r1, e1, b), at(r1, e1, a)]; nor = [tuple(d[j] * ne + (s[j] * math.cos(q) + t[j] * math.sin(q)) * nr for j in range(3)) for q in (a, b, b, a)]
            if r1 < 1e-4: pts, nor = pts[:3], nor[:3]
            elif r0 < 1e-4: pts, nor = [pts[0], pts[2], pts[3]], [nor[0], nor[2], nor[3]]
            k._smooth(part, pts, nor, [parts.soft(col)] * len(pts))


def dish(k, o, axis, r, col=DISH, n=12, stay=None):
    """A satellite dish looking along `axis`, its shell a shallow bowl."""
    turned(k, 'sheet', o, axis, [(0.0, 0.0), (r * 0.55, r * 0.09), (r, r * 0.3)], col, n)
    l = math.sqrt(sum(q * q for q in axis)); d = [q / l for q in axis]; tip = tuple(o[i] + d[i] * r * 0.85 for i in range(3))
    k.tube('metal', [o, tip], r * 0.035, STEEL, 4); turned(k, 'metal', tip, axis, [(0.0, -0.07 * r), (r * 0.1, -0.07 * r), (r * 0.1, 0.1 * r), (0.0, 0.1 * r)], STEEL, 6)
    if stay: k.tube('metal', [o, stay], max(0.05, r * 0.07), STEEL, 6)


# ---------------------------------------------------------------- the podium
WEST, EAST = rad(216.5), rad(279.5)                     # (where the gateway's walk and the hall's end meet it: nothing is seen between)
GLAZED = [(rad(191), WEST), (EAST, rad(300))]           # the glass each side of the gateway


def podium():
    k, f = K['foot'], K['foot_fine']; r, foot, top = 24.4, -0.7, 3.62
    grime = lambda u, v, y: mixed(dim(WHITE, 0.95 + 0.07 * noise(u * 1.7, v * 1.7 + y * 0.6, 1.3, 2)), 0x9d978a, max(0.0, 0.42 - max(0, y) * 0.55) * 0.6)
    # its windows, in pairs, let into the wall
    holes = []
    for i in range(22):
        a = (i + 0.25) / 22 * TAU
        if any(p - 0.05 < q < z + 0.05 for p, z in [*GLAZED, (WEST, EAST)] for q in (a, a + TAU)): continue
        holes += [(a + s * 0.45 / r - 0.27 / r, a + s * 0.45 / r + 0.27 / r) for s in (-1, 1)]
    holes.sort(); W0, W1 = 1.22, 2.98
    runs, end = [], rad(191)                               # (from the east glass right round to the west glass)
    for p, q in [*[(p, q) for p, q in holes], (end, end)]:
        p, q = (p - TAU if p > end + 0.01 else p), (q - TAU if q > end + 0.01 else q); runs.append((p, q))
    runs.sort(); a = rad(300) - TAU
    for p, q in runs:
        if p > a: wall(k, 'plaster', r, r, a, p, foot, 0.5, grime, max(1, round((p - a) / 0.12))); wall(k, 'plaster', r, r, a, p, 0.5, top, grime, max(1, round((p - a) / 0.12)))
        if q > p:
            wall(k, 'plaster', r, r, p, q, foot, W0, grime, 1); wall(k, 'plaster', r, r, p, q, W1, top, grime, 1)
            b = r - 0.2; m = (p + q) / 2
            k.face('glass', [on(b, p, W0), on(b, q, W0), on(b, q, W1), on(b, p, W1)], rnd.choice((GLASS, GLASS3, GLASS3, 0x4a4f58)), (math.cos(m), math.sin(m), 0))
            for e, o in ((p, 1), (q, -1)): k.face('plaster', [on(b, e, W0), on(r, e, W0), on(r, e, W1), on(b, e, W1)], dim(WHITE, 0.8), (-math.sin(m) * o, math.cos(m) * o, 0))
            k.face('metal', [on(b, p, W0), on(r + 0.05, p, W0), on(r + 0.05, q, W0), on(b, q, W0)], STEEL, (0, 0, 1)); k.face('plaster', [on(b, p, W1), on(r, p, W1), on(r, q, W1), on(b, q, W1)], dim(WHITE, 0.6), (0, 0, -1))
            for e in (p + 0.05 / r, q - 0.05 / r): block(f, 'metal', b + 0.05, e, W0, W1, 0.07, 0.06, DARK, 'ib')
            block(f, 'metal', b + 0.05, m, W0 + 0.02, W0 + 0.1, 0.5, 0.06, DARK, 'ib'); block(f, 'metal', b + 0.05, m, W1 - 0.1, W1 - 0.02, 0.5, 0.06, DARK, 'i'); block(f, 'metal', b + 0.05, m, 2.35, 2.41, 0.5, 0.05, DARK, 'i')
        a = q
    # the joints of its boards, the dark slot of louvres under the balcony on the east side, units and lamps on the wall
    N = 132
    for i in range(N):
        a = rad(300) - TAU + (rad(191) - rad(300) + TAU) * i / N
        if not any(p - 0.012 < a < q + 0.012 for p, q in runs): block(f, 'plaster', r + 0.012, a, 0.12, top, 0.035, 0.03, 0xb9b5ab, 'itb')
    for p, z in ((-58, -14), (172, 187)):
        n = round((z - p) / 2.4); wall(k, 'metal', r + 0.03, r + 0.03, rad(p), rad(z), 3.1, 3.5, DARK, n)
        for i in range(n * 2): block(f, 'metal', r + 0.07, rad(p + (z - p) * (i + 0.5) / (n * 2)), 3.1, 3.5, 0.05, 0.05, 0x5b6068, 'itb')
        for y in (3.07, 3.49): wall(f, 'metal', r + 0.08, r + 0.08, rad(p), rad(z), y, y + 0.05, STEEL, n)
    for d in (-47, -41, -35, -9, 14, 47, 81, 107, 140, 163, 176):
        a = rad(d); y = 1.9 + 0.5 * (d % 3)
        block(k, 'metal', r + 0.42, a, y, y + 0.72, 0.95, 0.36, 0xdcdcd6, ''); block(k, 'metal', r + 0.43, a, y + 0.08, y + 0.64, 0.56, 0.02, 0x8d949b, 'i')
        for e in range(6): block(f, 'metal', r + 0.445, a, y + 0.12 + e * 0.085, y + 0.155 + e * 0.085, 0.5, 0.03, 0x5b6068, 'i')
        block(f, 'metal', r + 0.4, a, y - 0.06, y, 0.9, 0.4, STEEL, '')
        f.tube('metal', [on(r + 0.12, a + 0.024, y + 0.3), on(r + 0.12, a + 0.032, y + 0.1), on(r + 0.05, a + 0.032, foot + 0.6)], 0.03, 0xcfcfca, 4)
    # the glass each side of the gateway: tall panes in pale frames
    for p, z in GLAZED:
        n = 5; b = r - 0.12
        for i in range(n):
            a, q = p + (z - p) * i / n, p + (z - p) * (i + 1) / n; m = (a + q) / 2
            k.face('glass', [on(b, a, foot), on(b, q, foot), on(b, q, top), on(b, a, top)], (GLASS, GLASS2, GLASS3)[i % 3], (math.cos(m), math.sin(m), 0))
            block(k, 'metal', r, a, foot, top, 0.1, 0.16, 0xdcdad3, 'itb')
        block(k, 'metal', r, z, foot, top, 0.1, 0.16, 0xdcdad3, 'itb'); wall(k, 'metal', r - 0.02, r - 0.02, p, z, foot, 0.16, 0xc9c6be, n)
    # the balcony: its panels, the floor, the rail
    a0, a1 = EAST - TAU, WEST; n = 96
    wall(k, 'concrete', 25.0, 25.0, a0, a1, 3.62, 4.62, lambda u, v, y: dim(PANEL, 0.95 + 0.09 * noise(u, v, 1.1, 5) - (0.08 if y < 4 else 0)), n)
    ring(k, 'concrete', r - 0.3, 25.0, a0, a1, 3.62, dim(PANEL, 0.7), 60, -1); ring(k, 'concrete', 23.3, 25.0, 0, TAU, 4.62, 0xb5b1a8, 72)
    for i in range(n + 1): block(f, 'concrete', 25.012, a0 + (a1 - a0) * i / n, 3.64, 4.62, 0.03, 0.03, 0xa39e92, 'itb')
    wall(k, 'metal', 25.03, 25.03, a0, a1, 4.6, 4.66, STEEL, 72); ring(k, 'metal', 24.8, 25.03, a0, a1, 4.66, STEEL, 72)
    for y, t in ((5.68, 0.04), (5.35, 0.014), (5.05, 0.014)): (k if t > 0.02 else f).tube('metal', [on(24.86, a0 + (a1 - a0) * i / 72, y) for i in range(73)], t, 0xcdd3d8, 5 if t > 0.02 else 3)
    for i in range(73): block(f, 'metal', 24.89, a0 + (a1 - a0) * i / 72, 4.6, 5.7, 0.05, 0.05, 0xb9c0c6, 'b')
    # the glazed floor set back over it: panes, mullions, a transom, what is inside
    n = 60; b = 23.38
    for i in range(n):
        a, q = i / n * TAU, (i + 1) / n * TAU; m = (a + q) / 2
        k.face('glass', [on(b, a, 4.62), on(b, q, 4.62), on(b, q, 8.36), on(b, a, 8.36)], dim((GLASS2, GLASS, GLASS2, 0x66798a, GLASS3)[(i * 7) % 5], 0.96 + 0.08 * rnd.random()), (math.cos(m), math.sin(m), 0))
        block(k, 'metal', b + 0.13, a, 4.62, 8.36, 0.1, 0.13, 0xe2e2de, 'itb')
    for y in (4.66, 7.35): wall(f, 'metal', b + 0.08, b + 0.08, 0, TAU, y, y + 0.08, 0xd5d8da, 60)
    for i in range(0, 60, 2): block(k, 'lamp', b + 0.012, (i + 0.5) / 60 * TAU, 7.62, 7.74, 1.2, 0.01, LIGHT, 'itb')
    # the saucer of its roof: slats of dark wood under it, a thin metal edge, felt on top, a kerb round the shaft
    slats = lambda u, v, y: dim(SOFFIT, 0.82 + 0.3 * ((math.atan2(v, u) / TAU * 144) % 1 < 0.5) + 0.1 * noise(u, v, 2, 3))
    for i in range(144):
        a, q = i / 144 * TAU, (i + 1) / 144 * TAU; m = (a + q) / 2; c = dim(SOFFIT, (0.86, 1.08, 0.95)[i % 3])
        k.face('wood', [on(23.3, a, 8.36), on(23.3, q, 8.36), on(26.25, q, 9.2), on(26.25, a, 9.2)], c, (math.cos(m) * 0.3, math.sin(m) * 0.3, -1))
    prof = [(26.25, 9.2), (26.42, 9.26), (26.46, 9.5), (26.34, 10.18), (26.2, 10.3)]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]): wall(k, 'metal', r0, r1, 0, TAU, y0, y1, 0x3a3b41, 96)
    felt = lambda u, v, y: dim(mixed(FELT, 0x94908a, 0.5 * noise(u, v, 5.5, 7)), 0.9 + 0.16 * noise(u * 0.5 + v * 3, v * 0.5 - u * 3, 1.6, 9))
    for r0, y0, r1, y1 in ((26.2, 10.3, 19, 10.4), (19, 10.4, 12.5, 10.46), (12.5, 10.46, 9.3, 10.5)):
        wall(k, 'concrete', r0, r1, 0, TAU, y0, y1, felt, 72)
    for q in range(48): block(f, 'concrete', 26.15, q / 48 * TAU, 10.33, 10.41, 0.09, 6.6, dim(FELT, 0.86), 'ib')
    wall(k, 'concrete', 9.3, 9.3, 0, TAU, 10.4, 11.05, 0xd2cfc6, 36); ring(k, 'concrete', R0 - 0.1, 9.42, 0, TAU, 11.05, 0x6d5f55, 36); wall(k, 'metal', 9.42, 9.42, 0, TAU, 10.93, 11.05, 0x5c4f47, 36)


def plant():
    """What stands on the podium's roof (the slanted photo from the north, May 2024)."""
    k, f = K['foot'], K['foot_fine']; y = 10.42
    def unit(u, v, yaw, n=3, l=2.6, w=1.05):
        for s in (-1, 1): rbox(k, 'metal', u - math.sin(yaw) * s * w * 0.38, v + math.cos(yaw) * s * w * 0.38, yaw, l, 0.08, y, y + 0.3, STEEL)
        rbox(k, 'metal', u, v, yaw, l, w, y + 0.3, y + 1.22, 0xe4e4df, '')
        for i in range(n):
            e = (i - (n - 1) / 2) * l / n; p = (u + math.cos(yaw) * e, v + math.sin(yaw) * e)
            k.lathe('metal', *p, [(0.36, y + 1.22), (0.36, y + 1.27)], 0x3b3e45, 10)
            f.lathe('metal', *p, [(0.12, y + 1.27), (0.12, y + 1.31), (0.02, y + 1.33)], 0xc9c9c4, 6)
            for q in range(4): a = yaw + q * math.pi / 4; f.bar('metal', (p[0] - math.cos(a) * 0.36, p[1] - math.sin(a) * 0.36, y + 1.3), (p[0] + math.cos(a) * 0.36, p[1] + math.sin(a) * 0.36, y + 1.3), 0.015, 0.012, 0xb5b9bd)
        for s in (-1, 1):
            for e in range(8): d = (e - 3.5) * l / 8; f_ = (u + math.cos(yaw) * d - math.sin(yaw) * s * (w / 2 + 0.005), v + math.sin(yaw) * d + math.cos(yaw) * s * (w / 2 + 0.005)); rbox(f, 'metal', *f_, yaw, l / 8 - 0.05, 0.015, y + 0.42, y + 1.1, 0x9ca1a6, 'b')
    ne = [(11.7, -12.4), (9.0, -14.4), (6.5, -15.6), (4.1, -16.3), (1.9, -16.6)]
    sw = [(-9.4, 16.9), (-11.4, 15.5), (-13.1, 14.0), (-14.8, 12.3), (-16.2, 10.6), (-17.4, 7.6), (-17.9, 5.6)]
    for q in ne: unit(*q, math.atan2(q[1], q[0]))
    for q in sw: unit(*q, math.atan2(q[1], q[0]))
    for run in ([(12.6, -10.2), (9.4, -12.4), (6.6, -13.6), (3.8, -14.4), (1.6, -14.8), (0.9, -9.2)], [(-8.3, 14.9), (-11.4, 13.1), (-13.6, 11.0), (-15.0, 8.6), (-15.6, 5.2), (-9.2, 3.0)]):
        for o in (0, 0.22): k.tube('metal', [(a + o * 0.6, b + o, y + 0.35) for a, b in run], 0.07, 0xe2e4e2, 5)
        for a, b in run: f.box('metal', a - 0.05, a + 0.35, b - 0.05, b + 0.3, y, y + 0.32, STEEL)
    # the air ducts east of the shaft: two round pipes out of the kerb to a machine, another machine with a pipe of its own
    for o, r in ((0, 0.42), (1.15, 0.34)):
        P = [(4.4, -8.0 - o, y + 0.75), (11.6 + o * 0.6, -9.4 - o, y + 0.75), (13.0 + o * 0.6, -8.4 - o * 0.6, y + 0.75), (14.2 + o * 0.4, -4.6, y + 0.75), (14.6 + o * 0.3, -2.6, y + 0.9)]
        k.tube('metal', P, r, 0xc3c9ce, 9)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; n = max(1, int(math.dist(a, b) / 1.5)); d = [q - p for p, q in zip(a, b)]
            for j in range(n): t = (j + 0.5) / n; turned(f, 'metal', tuple(p + e * t for p, e in zip(a, d)), d, [(r, -0.04), (r + 0.035, -0.04), (r + 0.035, 0.04), (r, 0.04)], 0xadb4ba, 9)
    k.box('metal', 13.9, 15.9, -2.6, 1.6, y + 0.15, y + 1.95, 0x6b6f76, ''); k.box('metal', 13.8, 16.0, -2.7, 1.7, y + 1.95, y + 2.05, 0x565a61, '')
    k.box('metal', 10.3, 12.2, -2.6, 1.2, y + 0.12, y + 1.75, 0xb5b9be, ''); k.box('metal', 10.2, 12.3, -2.7, 1.3, y + 1.75, y + 1.83, 0x8d9299, '')
    for i in range(9): f.box('metal', 15.9, 15.94, -2.4 + i * 0.44, -2.12 + i * 0.44, y + 0.4, y + 1.7, 0x4b4e55); f.box('metal', 10.5 + i * 0.18, 10.6 + i * 0.18, 1.2, 1.23, y + 0.4, y + 1.5, 0x7b8087)
    k.tube('metal', [(11.2, 1.2, y + 0.9), (11.2, 2.6, y + 0.9), (10.4, 3.6, y + 0.9), (8.8, 4.0, y + 0.6)], 0.4, 0xc3c9ce, 9)
    k.tube('metal', [(-7.9, -5.2, y + 0.5), (-10.0, -4.4, y + 0.7), (-11.3, -3.0, y + 0.9)], 0.36, 0x7d97a8, 9); rbox(k, 'metal', -12.0, -2.0, rad(60), 2.6, 1.3, y + 0.2, y + 1.5, 0x7d97a8, '')
    for u, v, r in ((5.2, -11.2, 0.62), (-2.3, -9.9, 0.42), (-9.7, -7.4, 0.5)):
        k.lathe('metal', u, v, [(r * 0.55, y), (r * 0.55, y + 0.5), (r, y + 0.55), (r * 1.02, y + 0.75), (r * 0.8, y + 1.05), (r * 0.35, y + 1.2), (0, y + 1.24)], DISH, 10)
    for u, v, s in ((12.2, 9.6, 0.9), (-12.4, 0.6, 0.6), (3.8, 14.4, 0.5), (-4.5, -14.2, 0.45), (18.5, 3.5, 0.45), (-3.6, 18.8, 0.5)): k.box('metal', u - s / 2, u + s / 2, v - s / 2, v + s / 2, y, y + 0.45, 0xdfe0dc)
    for u, v, a, r in ((9.8, 6.4, (0.4, 0.75, 0.55), 1.0), (8.4, 9.6, (0.3, 0.8, 0.5), 0.95), (-8.9, 8.6, (-0.5, 0.7, 0.55), 1.05), (-10.4, 5.0, (-0.75, 0.45, 0.5), 1.15)):
        k.tube('metal', [(u, v, y), (u, v, y + 1.35)], 0.07, STEEL, 6); dish(k, (u + a[0] * 0.2, v + a[1] * 0.2, y + 1.45), a, r, 0xdfe4e6, 14, (u, v, y + 1.3))


# ---------------------------------------------------------------- the shaft's round windows, the head and the mast
def shaft():
    k, f = K['foot'], K['foot_fine']; rat = lambda y: R0 + (R1 - R0) * (y - SH0) / (SH1 - SH0)
    for q in range(4):
        for off in (-0.11, 0.11):
            a = q / 4 * TAU + math.pi / 4 + off; y = 13.0
            while y < SH1 - 4:
                r = rat(y); d = (math.cos(a), math.sin(a), 0); kk = k if y < 145 else K['head']; yy = y
                turned(f if y < 145 else K['head_fine'], 'metal', (d[0] * (r - 0.03), d[1] * (r - 0.03), yy), d, [(0.6, 0.0), (0.57, 0.13), (0.45, 0.13), (0.43, 0.03)], 0x8f8a83, 8)
                p = [(d[0] * (r + 0.01) - d[1] * 0.43 * math.cos(t), d[1] * (r + 0.01) + d[0] * 0.43 * math.cos(t), yy + 0.43 * math.sin(t)) for t in (TAU * i / 8 for i in range(8))]
                kk.face('glass', [p[0], p[1], p[2], p[3]], 0x2a333e, d); kk.face('glass', [p[0], p[3], p[4], p[7]], 0x2a333e, d); kk.face('glass', [p[4], p[5], p[6], p[7]], 0x2a333e, d)
                if y < 60: f.tube('rust', [(d[0] * (r + 0.02), d[1] * (r + 0.02), yy - 0.6), (d[0] * (r + 0.03), d[1] * (r + 0.03), yy - 0.95)], 0.035, 0x9c6b4c, 4)
                y += 3.3 if y < 60 else 6.6


def head():
    k, f = K['head'], K['head_fine']; o = HEAD
    r = R1 + 0.25
    wall(k, 'glass', r, r, 0, TAU, SH1, SH1 + 8, GLASS3, 24, smooth=False)
    for i in range(24): block(k, 'concrete', r + 0.35, i / 24 * TAU, SH1 - 0.3, SH1 + 8, 0.34, 0.36, CONC, 'ib')
    for y in (SH1 - 0.3, SH1 + 2.6, SH1 + 5.3): wall(k, 'concrete', r + 0.16, r + 0.16, 0, TAU, y, y + 0.3, CONC, 24)
    # the collar: dark plates, white ribs fanning out, thicker towards the deck
    N = 32; r0, r1, y0, y1 = R1 + 0.3, 18.5, SH1 + 8, SH1 + 16.3
    for i in range(N * 2):
        a, q = i / (N * 2) * TAU, (i + 1) / (N * 2) * TAU; m = (a + q) / 2; c = dim(0x454952, (0.94, 1.08)[i % 2])
        k.face('metal', [on(r0, a, y0), on(r0, q, y0), on(r1, q, y1), on(r1, a, y1)], c, (math.cos(m) * 0.6, math.sin(m) * 0.6, -1))
    for i in range(N):
        a = (i + 0.5) / N * TAU; c, s = math.cos(a), math.sin(a)
        for w0, w1, d0, d1 in ((0.3, 0.42, 0.35, 0.75),):
            P = lambda r, y, e, w, d: (c * (r + d * 0.55) - s * e * w, s * (r + d * 0.55) + c * e * w, y - d * 0.84)
            A = [P(r0, y0, e, w0, d) for e, d in ((-1, 0), (1, 0), (1, d0), (-1, d0))]; B = [P(r1 - 0.2, y1, e, w1, d) for e, d in ((-1, 0), (1, 0), (1, d1), (-1, d1))]
            k.face('concrete', [A[2], A[3], B[3], B[2]], 0xeceae4, (c * 0.5, s * 0.5, -1)); k.face('concrete', [A[1], A[2], B[2], B[1]], 0xd9d7d0, (-s, c, 0)); k.face('concrete', [A[0], A[3], B[3], B[0]], 0xd9d7d0, (s, -c, 0)); k.face('concrete', B, 0xeceae4, (c, s, 0))
    # the deck: its edge, the ribbon of windows, the terrace's edge in panels, the floor
    D = 168.3
    prof = [(18.4, D), (19.85, D + 0.1), (20.0, D + 0.35), (20.0, D + 0.95), (19.7, D + 1.0)]
    for (a0, b0), (a1, b1) in zip(prof, prof[1:]): wall(k, 'concrete', a0, a1, 0, TAU, b0, b1, WHITE, 48)
    for i in range(48):
        a, q = i / 48 * TAU, (i + 1) / 48 * TAU; m = (a + q) / 2; c = rnd.choice((GLASS, GLASS3, GLASS2))
        k.face('glass', [on(19.45, a, D + 0.95), on(19.45, q, D + 0.95), on(19.62, q, D + 3.3), on(19.62, a, D + 3.3)], c, (math.cos(m), math.sin(m), 0))
        block(k, 'metal', 19.74, a, D + 0.95, D + 3.4, 0.2, 0.24, 0xecebe6, 'itb')
        if i % 3 == 0: block(k, 'lamp', 19.6, m, D + 2.85, D + 2.98, 1.3, 0.01, LIGHT, 'itb')
    E = 171.5
    prof = [(19.6, E + 0.05), (21.4, E), (21.66, E + 0.12), (21.66, E + 1.0), (21.5, E + 1.06)]
    for (a0, b0), (a1, b1) in zip(prof, prof[1:]): wall(k, 'concrete', a0, a1, 0, TAU, b0, b1, WHITE, 60)
    for i in range(60): block(f, 'concrete', 21.675, i / 60 * TAU, E + 0.12, E + 1.0, 0.04, 0.03, 0xb7b4ab, 'itb')
    slab = lambda u, v, y: dim(0xc8c2b5, 0.92 + 0.14 * noise(u, v, 2.4, 8))
    ring(k, 'concrete', 12.4, 17, 0, TAU, 172.7, slab, 48); ring(k, 'concrete', 17, 21.6, 0, TAU, 172.7, slab, 48); wall(k, 'concrete', 21.6, 21.6, 0, TAU, 172.4, 172.7, WHITE, 48)
    # the storey over it: dark inside behind the leaning glass (teletornfront.js), a band of white panels, its roof
    wall(k, 'metal', 12.4, 12.4, 0, TAU, 172.7, 176, 0x39414b, 40)
    for i in range(0, 20): block(f, 'plaster', 12.44, (i + 0.5) / 20 * TAU, 172.8, 175.4, 1.7, 0.05, (0x6d5a4a, 0x59636f, 0x7a6a58, 0x4b5561)[i % 4], 'ib')
    wall(k, 'metal', 13.5, 13.5, 0, TAU, 175.9, 177.7, WHITE, 40); ring(k, 'metal', 12.3, 13.5, 0, TAU, 175.9, dim(WHITE, 0.6), 40, -1)
    for i in range(40): block(f, 'metal', 13.52, i / 40 * TAU, 175.95, 177.7, 0.05, 0.04, 0xa9a69e, 'itb')
    wall(k, 'metal', 13.72, 13.72, 0, TAU, 177.7, 178.2, dim(WHITE, 0.94), 40); ring(k, 'concrete', 0, 13.72, 0, TAU, 178.2, 0x8e8c88, 40)
    # the red lattice, the core in it, floors, the dishes
    k.lathe('metal', 0, 0, [(5, 178.2), (5, 189.7)], DISH, 20)
    for i in range(10): block(f, 'metal', 5.03, (i + 0.5) / 10 * TAU, 178.4, 180.5, 0.95, 0.06, (0xc9c8c3, 0x9ea4ab)[i % 2], 'ib')
    for i in range(12):
        a = i / 12 * TAU; block(k, 'metal', 8.42, a, 178.2, 189.8, 0.42, 0.42, LATT, 'bt')
        m, L = (i + 0.5) / 12 * TAU, 8.2; b = (i + 1) / 12 * TAU
        for y in (180.6, 184.2): k.bar('metal', on(L, a, y), on(L, b, y + 3.6), 0.16, 0.16, LATT, 'az'); k.bar('metal', on(L, b, y), on(L, a, y + 3.6), 0.16, 0.16, LATT, 'az')
    for y in (180.6, 184.2, 187.8): wall(k, 'metal', 8.5, 8.5, 0, TAU, y - 0.2, y + 0.2, RED, 24); ring(k, 'metal', 8.0, 8.5, 0, TAU, y + 0.2, RED, 24); ring(k, 'metal', 8.0, 8.5, 0, TAU, y - 0.2, dim(RED, 0.7), 24, -1)
    for y in (184.3, 187.9): ring(k, 'metal', 5, 8.0, 0, TAU, y, 0x8d9299, 24); ring(k, 'metal', 5, 8.0, 0, TAU, y - 0.06, 0x6b7077, 24, -1)
    wall(k, 'metal', 9, 9, 0, TAU, 189.65, 190.15, LATT, 24); ring(k, 'metal', 0, 9, 0, TAU, 190.15, 0x9a5a48, 24); ring(k, 'metal', 5, 9, 0, TAU, 189.65, dim(LATT, 0.7), 24, -1)
    for i in range(7):
        a = i / 7 * TAU + 0.4; y = 181.5 + (i % 3) * 2.8; dish(k, on(8.75, a, y), (math.cos(a), math.sin(a), 0.06), 1.35 if i % 2 else 1.1, DISH, 14, on(8.2, a, y))
    # the mast: three steps, seven bands of red and white, a collar and a ladder at each step
    B0, B1 = 190.2, 313.0; band = lambda y: WHITE if int((y - B0) / (B1 - B0) * 7) % 2 else RED
    cuts = sorted({B0, 232.0, 276.0, B1, *[B0 + (B1 - B0) * i / 7 for i in range(1, 7)]})
    rm = lambda y, q: (2.4 - 0.3 * (y - 190.2) / 41.8) if q < 232 else (1.6 - 0.3 * (y - 232) / 44) if q < 276 else (0.75 - 0.3 * (y - 276) / 37)
    for a, b in zip(cuts, cuts[1:]):
        n = max(1, round((b - a) / 9)); m = (a + b) / 2
        for j in range(n): p, q = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; k.lathe('metal', 0, 0, [(rm(p, m), p), (rm(q, m), q)], band(m), 14, False)
    for y, r in ((190.2, 2.75), (232, 2.2), (276, 1.35)): k.lathe('metal', 0, 0, [(r, y - 0.35), (r + 0.06, y - 0.2), (r + 0.06, y + 0.25), (r * 0.72, y + 0.5)], RED, 14, False)
    for y in range(194, 312, 6): r = rm(y, y); f.lathe('metal', 0, 0, [(r, y), (r + 0.1, y + 0.03), (r + 0.1, y + 0.15), (r, y + 0.18)], dim(band(y), 0.88), 14, False)
    for y0_, y1_ in ((190.6, 231.5), (232.5, 275.5), (276.5, 312)):
        for e in (-0.22, 0.22): f.tube('metal', [(rm(y0_, y0_) + 0.16, e, y0_), (rm(y1_, y0_) + 0.16, e, y1_)], 0.03, STEEL, 4)
    k.lathe('lamp', 0, 0, [(0.0, 313.0), (0.4, 313.2), (0.55, 313.6), (0.4, 314.0), (0.0, 314.2)], 0xff6a55, 8)


# ---------------------------------------------------------------- the gateway: the walk up to the balcony, the halls beside and under it
ZN, ZS, YN, YS = -1050, -958, 24.72, 28.9
XE, XR, XL, GH, POD, ROOF_END = 2292.4, 2299, 2311, 3.3, 24.9, 26.6
xw = lambda z: 2270.5 + (z - ZN) * 17 / (ZS - ZN)
deck = lambda z: YN + (YS - YN) * max(0, min(1, (z - ZN) / (ZS - ZN))) - G0
end = lambda x, r: C[1] - math.sqrt(max(0, r * r - (x - C[0]) ** 2))
def roof(x, z, g):
    top = deck(z) + GH
    if x <= XR: return top - 0.15 * (x - XE) / (XR - XE)
    return top - 0.15 + (g - (top - 0.15)) * max(0, min(1, (x - XR) / (XL - XR)))
def hh(x, z): return ground(x, z) - G0
def M(x, z, y): return (x - C[0], z - C[1], y)          # (a place on the map)


def words(k, text, u, v, y, size, col, wide):
    """Flat letters on a wall that faces north, read from the north: `wide` metres at most."""
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.resolution_u = 2; c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True); ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    me = ob.to_mesh(); me.calc_loop_triangles(); w = max(p.co.x for p in me.vertices) - min(p.co.x for p in me.vertices); q = min(1.0, wide / w)
    for t in me.loop_triangles: k.face('metal', [(u - me.vertices[i].co.x * q, v, y + me.vertices[i].co.y) for i in t.vertices], col, (0, -1, 0))
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(c)


def beam(k, part, a, b, w, t, col, skip=''): k.bar(part, M(*a), M(*b), w, t, col, skip)


def gateway():
    k, f = K['gate'], K['gate_fine']; N, U = 23, 5
    # ---- the walk in granite slabs, its light edges, the row of roof lights up its middle
    top = lambda x, z: max(deck(z), hh(x, z) + 0.03)
    cols = []
    for i in range(U + 1):
        u = i / U; xs = xw(ZS) + u * (XE - xw(ZS)); ze = end(xs, POD); cols.append([(xw(z) + u * (XE - xw(z)), z) for z in (ZN + (ze - ZN) * j / N for j in range(N + 1))])
    stone = lambda u, v, y: dim(GRANITE, 0.93 + 0.12 * noise(u, v, 3.2, 6) - 0.05 * noise(u * 2, v * 0.4, 1.7, 4))
    for i in range(U):
        for j in range(N):
            q = [cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]]; k.face('slabs', [M(x, z, top(x, z)) for x, z in q], stone, (0, 0, 1))
    W = cols[0]
    for j in range(N):
        (x0, z0), (x1, z1) = W[j], W[j + 1]; e = cols[U][j], cols[U][j + 1]
        beam(k, 'concrete', (x0 + 0.13, z0, deck(z0) + 0.04), (x1 + 0.13, z1, deck(z1) + 0.04), 0.3, 0.17, 0xe1ddd2, 'az')
        beam(k, 'concrete', (e[0][0] - 0.2, e[0][1], top(*e[0]) + 0.01), (e[1][0] - 0.2, e[1][1], top(*e[1]) + 0.01), 0.24, 0.05, 0xdad6cc, 'az')
    beam(k, 'concrete', (xw(ZN), ZN + 0.12, top(xw(ZN), ZN) + 0.012), (XE, ZN + 0.12, top(XE, ZN) + 0.012), 0.26, 0.05, 0xe1ddd2, '')
    z = -1046.5
    while z < -968:
        x = (xw(z) + XE) / 2 - 0.4; y = top(x, z); k.lathe('metal', x - C[0], z - C[1], [(0.23, y), (0.22, y + 0.03)], 0x8d9299, 10); f.lathe('glass', x - C[0], z - C[1], [(0.2, y + 0.03), (0.15, y + 0.09), (0.0, y + 0.12)], GLASS3, 10); z += 3.1
    # ---- its west side: the panels under the edge, the tall panes, the hall behind them with its round lamps
    for j in range(N):
        (x0, z0), (x1, z1) = W[j], W[j + 1]; y0, y1 = deck(z0), deck(z1); g0, g1 = hh(x0 - 0.2, z0), hh(x1 - 0.2, z1); f0, f1 = max(g0, y0 - 0.8), max(g1, y1 - 0.8)
        l = math.hypot(x1 - x0, z1 - z0); ex, ez = (x1 - x0) / l, (z1 - z0) / l; nx, nz = ez, -ex; out = (-nx, -nz, 0)       # (n: into the hall)
        k.face('concrete', [M(x0, z0, y0 + 0.02), M(x0, z0, f0 - 0.05), M(x1, z1, f1 - 0.05), M(x1, z1, y1 + 0.02)], lambda u, v, y: dim(PANEL, 0.94 + 0.1 * noise(u, v + y, 1.0, 5)), out)
        n = max(1, round(l / 1.15))
        for i in range(n):
            t = i / n; a, b = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; ya, yb = y0 + (y1 - y0) * t, f0 + (f1 - f0) * t
            if ya - yb > 0.25: beam(f, 'concrete', (a - nx * 0.004, b - nz * 0.004, yb - 0.04), (a - nx * 0.004, b - nz * 0.004, ya), 0.03, 0.02, 0xa39e92, 'az')
        H0, H1 = f0 - g0, f1 - g1
        if max(H0, H1) < 0.5: continue
        # (a strip of pebbles along its foot)
        k.face('grit', [M(x0 - nx * 0.75, z0 - nz * 0.75, hh(x0 - nx * 0.75, z0 - nz * 0.75) + 0.03), M(x0 + nx * 0.1, z0 + nz * 0.1, g0 + 0.03), M(x1 + nx * 0.1, z1 + nz * 0.1, g1 + 0.03), M(x1 - nx * 0.75, z1 - nz * 0.75, hh(x1 - nx * 0.75, z1 - nz * 0.75) + 0.03)], 0xc9c4b8, (0, 0, 1))
        k.face('concrete', [M(x0, z0, f0 - 0.05), M(x1, z1, f1 - 0.05), M(x1 + nx * 0.3, z1 + nz * 0.3, f1 - 0.05), M(x0 + nx * 0.3, z0 + nz * 0.3, f0 - 0.05)], dim(PANEL, 0.7), (0, 0, -1))
        bays = max(1, round(l / 1.5))
        for i in range(bays):
            t, q = i / bays, (i + 1) / bays; xa, za, xb, zb = (x0 + ex * l * t + nx * 0.15, z0 + ez * l * t + nz * 0.15, x0 + ex * l * q + nx * 0.15, z0 + ez * l * q + nz * 0.15)
            fa, fb, ga, gb = f0 + (f1 - f0) * t, f0 + (f1 - f0) * q, g0 + (g1 - g0) * t, g0 + (g1 - g0) * q
            beam(k, 'metal', (xa, za, ga), (xa, za, fa), 0.08, 0.15, 0xe6e4de, 'az')
            ia, ib = (xa + nx * 5, za + nz * 5), (xb + nx * 5, zb + nz * 5)
            k.face('concrete', [M(xa, za, ga + 0.02), M(xb, zb, gb + 0.02), M(*ib, gb + 0.02), M(*ia, ga + 0.02)], 0x8f8a84, (0, 0, 1))
            c = (0xb9b1a5, 0xd8c9a8, 0xa9a39a, 0x8fa3ad)[(i + j) % 4]
            k.face('plaster', [M(*ia, fa), M(*ia, ga), M(*ib, gb), M(*ib, fb)], c, out)
            k.face('plaster', [M(xa, za, fa), M(*ia, fa), M(*ib, fb), M(xb, zb, fb)], 0x6e6a66, (0, 0, -1))
            if fa - ga > 2.2 and (i + j) % 2 == 0:
                for d in (1.5, 3.4):
                    p = M(xa + nx * d, za + nz * d, fa - 0.5 - 0.25 * ((i + j) % 4 == 0)); f.tube('metal', [p, (p[0], p[1], fa)], 0.012, DARK, 3); r = 0.19; f.lathe('lamp', p[0], p[1], [(0, p[2] - r), (r * 0.75, p[2] - r * 0.6), (r, p[2]), (r * 0.75, p[2] + r * 0.6), (0, p[2] + r)], 0xfff0cf, 8)
                q_ = M(xa + nx * 3.2, za + nz * 3.2, 0); f.box('wood', q_[0] - 0.45, q_[0] + 0.45, q_[1] - 0.45, q_[1] + 0.45, ga + 0.7, ga + 0.75, 0x8a6a4c, ''); f.lathe('metal', q_[0], q_[1], [(0.05, ga), (0.05, ga + 0.7)], DARK, 5)
                for s in (-1, 1): f.box('wood', q_[0] + s * 0.78 - 0.2, q_[0] + s * 0.78 + 0.2, q_[1] - 0.2, q_[1] + 0.2, ga + 0.42, ga + 0.47, 0x4f6f7a, ''); f.box('wood', q_[0] + s * 0.98 - 0.02, q_[0] + s * 0.98 + 0.02, q_[1] - 0.2, q_[1] + 0.2, ga + 0.47, ga + 0.86, 0x4f6f7a, '')
        for d, y0_, y1_ in ((0.15, f0 - 0.02, f1 - 0.02), (0.15, g0 + 0.06, g1 + 0.06)): beam(k, 'metal', (x0 + nx * d, z0 + nz * d, y0_), (x1 + nx * d, z1 + nz * d, y1_), 0.16, 0.1, 0xe6e4de, 'az')
    # ---- the long glass wall on its east side: a steel post pair and a fin at each joint, the beams of the glass roof, the hall
    R = 26; row = lambda x: [ZN + (end(x, ROOF_END) - ZN) * j / R for j in range(R + 1)]; zr, zb = row(XE), row(XR)
    PAN = (0x5fa7a0, 0xd8b98a, 0x6c9ac4, 0xb8605a)
    for j in range(R + 1):
        z0, b0 = zr[j], zb[j]; d0, r0, rb = deck(z0), roof(XE, z0, 0), roof(XR, b0, 0)
        for s in (-0.075, 0.075): beam(k, 'metal', (XE - 0.02, z0 + s, d0), (XE - 0.02, z0 + s, r0 - 0.6), 0.05, 0.1, 0xb4bcc2, 'az')
        beam(k, 'metal', (XE + 0.2, z0, d0), (XE + 0.2, z0, r0 - 0.62), 0.02, 0.3, 0xcfd8dc, 'az'); beam(k, 'metal', (XE - 0.02, z0, r0 - 0.62), (XE + 0.6, z0, r0 + 0.01), 0.1, 0.1, 0xb4bcc2, '')
        beam(k, 'metal', (XE + 0.55, z0, r0 - 0.12), (XR, b0, rb - 0.12), 0.07, 0.24, 0xdde2e4, '')
        if j == R: break
        z1, b1 = zr[j + 1], zb[j + 1]; d1, r1, rc = deck(z1), roof(XE, z1, 0), roof(XR, b1, 0); g0, g1, h0, h1 = hh(XE + 1, z0), hh(XE + 1, z1), hh(XR, b0), hh(XR, b1)
        k.face('concrete', [M(XE - 0.02, z0, d0), M(XE - 0.02, z1, d1), M(XE - 0.02, z1, g1), M(XE - 0.02, z0, g0)], CONC2, (1, 0, 0))
        k.face('boards', [M(XR, b0, rb), M(XR, b0, h0), M(XR, b1, h1), M(XR, b1, rc)], 0x9a8b78, (-1, 0, 0))
        for a, b in (((XE - 0.03, z0, d0 + 0.07), (XE - 0.03, z1, d1 + 0.07)), ((XE - 0.02, z0, r0 - 0.62), (XE - 0.02, z1, r1 - 0.62)), ((XE + 0.6, z0, r0 + 0.02), (XE + 0.6, z1, r1 + 0.02))): beam(k, 'metal', a, b, 0.1, 0.1, 0xc9d0d4, 'az')
        beam(k, 'concrete', (XR + 0.12, b0, rb + 0.06), (XR + 0.12, b1, rc + 0.06), 0.3, 0.16, 0xe3e0d8, 'az')
        beam(f, 'metal', (XE + 0.09, z0, d0 + 1.05), (XE + 0.09, z1, d1 + 1.05), 0.04, 0.05, 0x8d959c, 'az')          # (a rail inside the glass)
        # the exhibition along the back wall: framed panels, posters, a shelf with old television sets, a strip of light
        zm, hy, w = (b0 + b1) / 2, max(h0, h1), abs(b1 - b0)
        if j % 2 == 0:
            c = PAN[(j // 2) % 4]; p = M(XR, zm, hy)
            k.box('metal', p[0] - 0.1, p[0], p[1] - w * 0.37, p[1] + w * 0.37, hy + 0.55, hy + 2.45, c, 'eb')
            for e in range(3): y = hy + 0.8 + e * 0.52; f.box('metal', p[0] - 0.12, p[0] - 0.1, p[1] - w * 0.3, p[1] + w * (0.05 + 0.1 * (e % 2)), y, y + 0.36, (0xf0e8d8, 0x3c4654, 0xe8d2a8)[(e + j) % 3], 'eb')
        else:
            p = M(XR, zm, hy); k.box('wood', p[0] - 0.34, p[0], p[1] - w * 0.36, p[1] + w * 0.36, hy + 0.62, hy + 0.7, 0x9a7650, 'e')
            for e in range(4):
                v = p[1] - w * 0.27 + e * w * 0.18; f.box('wood', p[0] - 0.33, p[0] - 0.02, v - 0.2, v + 0.2, hy + 0.7, hy + 1.04, (0x7a4f36, 0x5c5f66, 0x8d6b4a, 0x4a3b32)[(e + j) % 4], 'eb'); f.box('glass', p[0] - 0.345, p[0] - 0.33, v - 0.15, v + 0.09, hy + 0.76, hy + 0.99, 0x5f7f86, 'eb')
            k.box('plaster', p[0] - 0.03, p[0], p[1] - w * 0.36, p[1] + w * 0.36, hy + 1.35, hy + 2.3, (0xe9dfc9, 0x86a6b4, 0xd99a7c)[(j // 2) % 3], 'eb')
        f.box('lamp', M(XR, zm, 0)[0] - 0.14, M(XR, zm, 0)[0] - 0.08, zm - C[1] - w * 0.4, zm - C[1] + w * 0.4, min(rb, rc) - 0.32, min(rb, rc) - 0.27, LIGHT, 'e')
    # its floor, cut on the ground's own even 2 m lines so that nothing of it stands through
    zl = [ZN, *[z for z in range(ZN + 2, int(max(zr[R], zb[R])) + 1, 2)], max(zr[R], zb[R])]
    for z0, z1 in zip(zl, zl[1:]):
        for x0, x1 in ((XE, 2294), (2294, 2296), (2296, 2298), (2298, XR)):
            q = [(x, min(z, end(x, ROOF_END))) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; k.face('floor', [M(x, z, hh(x, z) + 0.05) for x, z in q], lambda u, v, y: dim(FLOOR, 0.92 + 0.16 * noise(u, v, 2.2, 3)), (0, 0, 1))
    # ---- the hall's ends: by the podium, and on the plaza with its wall, the roof slab reaching out over it, the mural, the sign
    LX = [XE, XR, XR + 3.2, XR + 6, XR + 9, XL]
    for a, b in zip(LX, LX[1:]):
        za, zc = end(a, ROOF_END), end(b, ROOF_END); ya = roof(a, za, hh(a, za)); yb = roof(b, zc, hh(b, zc)); o = (0.2, 1, 0)
        for s in (1, -1): k.face('concrete', [M(a, za + 0.02 * s, ya), M(b, zc + 0.02 * s, yb), M(b, zc + 0.02 * s, hh(b, zc) - 0.1), M(a, za + 0.02 * s, (deck(za) if a == XE else hh(a, za)) - 0.1)], CONC, (o[0] * s, s, 0))
    form = lambda u, v, y: dim(CONC, 0.92 + 0.14 * noise(u, y * 2, 1.5, 3) - 0.06 * ((y * 1.6) % 1 < 0.12))
    for i in range(10):
        a, b = XE + (XL - XE) * i / 10, XE + (XL - XE) * (i + 1) / 10; z = ZN - 0.3; ya, yb = roof(a, ZN, hh(a, ZN)) + 0.12, roof(b, ZN, hh(b, ZN)) + 0.12
        k.face('concrete', [M(a, z, ya), M(b, z, yb), M(b, z, hh(b, z) - 0.1), M(a, z, hh(a, z) - 0.1)], form, (0, -1, 0)); k.face('concrete', [M(a, z, ya), M(b, z, yb), M(b, ZN + 0.05, yb), M(a, ZN + 0.05, ya)], dim(CONC, 1.08), (0, 0, 1))
        for y in range(4): f.lathe('metal', a - C[0] + 0.45, z - C[1] - 0.004, [(0.03, hh(a, z) + 0.5 + y * 0.8), (0.03, hh(a, z) + 0.56 + y * 0.8)], 0x6f6b64, 6) if hh(a, z) + 0.6 + y * 0.8 < yb - 0.1 else None
    y = roof(XE, ZN, 0) + 0.1; u0, u1, v0, v1 = XE - 2.5 - C[0], XR + 1 - C[0], ZN - 4.5 - C[1], ZN - 0.3 - C[1]
    k.box('concrete', u0, u1, v0, v1, y - 0.2, y + 0.2, 0xd3d0c7, 'b')
    for i in range(20): a = u0 + (u1 - u0) * i / 20; k.box('wood', a + 0.02, a + (u1 - u0) / 20 - 0.02, v0 + 0.1, v1, y - 0.26, y - 0.2, (0x8a6a50, 0x957457, 0x7d6048)[i % 3], 't')
    for i in range(4): f.lathe('lamp', u0 + 1.4 + i * 2.2, v0 + 2.1, [(0.13, y - 0.275), (0.0, y - 0.28)], LIGHT, 8, False)
    g = hh(2296, ZN - 0.4); z = ZN - 0.3 - C[1]
    for i in range(24):                                         # (the mural: tall stripes in the exhibition's colours, darker towards the ground)
        a = XE - C[0] + 0.25 + i * 0.4; c = (0x5fa7a0, 0xd9bf93, 0x6c9ac4, 0xe5cfa6, 0x86b7b0, 0xc98f74)[(i * 5) % 6]; t = g + 1.7 + 0.8 * noise(i, 3, 2.7, 4)
        k.face('plaster', [(a, z - 0.03, g + 0.1), (a + 0.4, z - 0.03, g + 0.1), (a + 0.4, z - 0.03, t), (a, z - 0.03, t)], lambda u, v, y, c=c: dim(c, 0.8 + 0.1 * (y - g)), (0, -1, 0))
    a = XE - C[0] + 0.3; k.box('metal', a, a + 6.2, z - 0.14, z - 0.02, g + 2.55, g + 3.2, 0xf1efe9, 's')
    words(k, 'TALLINNA TELETORN', a + 3.1, z - 0.145, g + 2.71, 0.4, 0x36506e, 5.7)
    # ---- round tubs with wooden lids at the walk's foot, and round planters among them
    for i in range(7):
        x, z = 2276.5 + i * 2.2, ZN + 2.6 + (i % 2) * 0.8; y = deck(z); u, v = x - C[0], z - C[1]
        k.lathe('concrete', u, v, [(0.3, y), (0.41, y + 0.1), (0.44, y + 0.28), (0.41, y + 0.4)], 0xdedcd4, 14); k.lathe('wood', u, v, [(0.45, y + 0.4), (0.46, y + 0.43), (0.45, y + 0.47)], 0x9a7a5c, 14)
        for q in range(5): f.box('wood', u - 0.4, u + 0.4, v - 0.35 + q * 0.17, v - 0.335 + q * 0.17, y + 0.47, y + 0.474, 0x5f4a38, 'b')
    for x, z in ((2278.4, -1051.9), (2283.4, -1052.3), (2288.0, -1051.7)):
        y = hh(x, z); u, v = x - C[0], z - C[1]; k.lathe('concrete', u, v, [(0.2, y), (0.36, y + 0.14), (0.4, y + 0.24), (0.42, y + 0.34), (0.4, y + 0.44), (0.34, y + 0.53), (0.24, y + 0.6), (0.2, y + 0.56)], 0xe6e4dc, 22, False); k.lathe('concrete', u, v, [(0.21, y + 0.55), (0.0, y + 0.56)], 0x5d5046, 10, False)


# ---------------------------------------------------------------- the garden: playground, café, flags, what stands on the plaza
def drape(k, x, z, r0, r1, col, lift, n=28):
    """A round mat lying on the ground, from r0 out to r1."""
    m = max(1, math.ceil((r1 - r0) / 1.2)); P = lambda r, a: (x + r * math.cos(a), z + r * math.sin(a))
    for i in range(m):
        a, b = r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m
        for j in range(n):
            p, q = TAU * j / n, TAU * (j + 1) / n; pts = [P(a, p), P(b, p), P(b, q), P(a, q)] if a > 1e-3 else [(x, z), P(b, p), P(b, q)]
            k.face('floor', [M(*e, hh(*e) + lift) for e in pts], col, (0, 0, 1))
    if lift > 0.035:
        for j in range(n): p, q = P(r1, TAU * j / n), P(r1, TAU * (j + 1) / n); k.face('floor', [M(*p, hh(*p) - 0.02), M(*q, hh(*q) - 0.02), M(*q, hh(*q) + lift), M(*p, hh(*p) + lift)], dim(0xc9c5bb, 0.85), (p[0] - x, p[1] - z, 0))


def path(k, pts, w, col, lift):
    """A strip lying on the ground along points on the map, its corners mitred."""
    P = []
    for a, b in zip(pts, pts[1:]): n = max(1, round(math.dist(a, b) / 1.5)); P += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    P.append(pts[-1]); E = []
    for i, p in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; l = math.dist(a, b); nx, nz = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2; E.append(((p[0] + nx, p[1] + nz), (p[0] - nx, p[1] - nz)))
    for (a, b), (c, d) in zip(E, E[1:]): k.face('floor', [M(*q, hh(*q) + lift) for q in (a, b, d, c)], col, (0, 0, 1))


def van(k, f, x, z, L, W, H, col, band):
    """The RAF ambulance: a rounded box on four wheels, its nose to the west."""
    y = hh(x, z); u, v = x - C[0], z - C[1]; prof = [(-L / 2, 0.45), (-L / 2 - 0.04, 0.95), (-L / 2 + 0.12, 1.25), (-L / 2 + 0.62, H), (-L / 2 + 0.95, H + 0.12), (L / 2 - 0.3, H + 0.12), (L / 2 - 0.02, H - 0.1), (L / 2, 0.45)]
    for s in (-1, 1):
        w = lambda t: W / 2 - (0.1 if t > 1.3 else 0) - (0.12 if t > H else 0)
        for (a, p), (b, q) in zip(prof, prof[1:]):
            pass
        side = [(-L / 2, 0.45, L / 2, 0.95), (-L / 2, 0.95, L / 2, 1.25)]
        for a, p, b, q in side: k.face('metal', [(u + a, v + s * W / 2, y + p), (u + b, v + s * W / 2, y + p), (u + b, v + s * W / 2, y + q), (u + a, v + s * W / 2, y + q)], band if p > 0.9 else col, (0, s, 0))
        k.face('metal', [(u - L / 2 + 0.12, v + s * W / 2, y + 1.25), (u + L / 2 - 0.02, v + s * W / 2, y + 1.25), (u + L / 2 - 0.02, v + s * (W / 2 - 0.1), y + H), (u - L / 2 + 0.62, v + s * (W / 2 - 0.1), y + H)], col, (0, s, 0.1))
        k.face('metal', [(u - L / 2 + 0.62, v + s * (W / 2 - 0.1), y + H), (u + L / 2 - 0.02, v + s * (W / 2 - 0.1), y + H), (u + L / 2 - 0.3, v + s * (W / 2 - 0.26), y + H + 0.12), (u - L / 2 + 0.95, v + s * (W / 2 - 0.26), y + H + 0.12)], col, (0, s * 0.4, 1))
        for a, b in ((-L / 2 + 0.72, -L / 2 + 1.35), (-L / 2 + 1.5, -L / 2 + 2.5), (-L / 2 + 2.65, L / 2 - 1.3), (L / 2 - 1.15, L / 2 - 0.3)):
            e = lambda t: s * (W / 2 - 0.1 * (t - 1.25) / (H - 1.25) + 0.012); k.face('glass', [(u + a, v + e(1.36), y + 1.36), (u + b, v + e(1.36), y + 1.36), (u + b, v + e(H - 0.12), y + H - 0.12), (u + a + (0.12 if a < -1.5 else 0), v + e(H - 0.12), y + H - 0.12)], 0x46586a, (0, s, 0))
        for a in (-1.5, 1.5): turned(k, 'metal', (u + a, v + s * (W / 2 - 0.2), y + 0.36), (0, s, 0), [(0.0, 0.0), (0.36, 0.0), (0.36, 0.2), (0.22, 0.215), (0.2, 0.2), (0.0, 0.22)], 0x2c2d31, 14); turned(f, 'metal', (u + a, v + s * (W / 2 + 0.005), y + 0.36), (0, s, 0), [(0.2, 0.0), (0.13, 0.03), (0.0, 0.035)], 0xd6d8da, 12)
        f.box('metal', u - L / 2 - 0.05, u - L / 2 + 0.03, v + s * 0.68 - 0.13, v + s * 0.68 + 0.13, y + 0.72, y + 0.94, 0xf3efdc, 'e'); f.box('metal', u + L / 2, u + L / 2 + 0.03, v + s * 0.8 - 0.07, v + s * 0.8 + 0.07, y + 0.85, y + 1.2, 0xb8463a, 'w')
        f.box('metal', u - 0.2, u + 0.35, v + s * (W / 2 + 0.01), v + s * (W / 2 + 0.02), y + 0.6, y + 0.75, 0xc0493a); f.box('metal', u, u + 0.15, v + s * (W / 2 + 0.01), v + s * (W / 2 + 0.02), y + 0.48, y + 0.87, 0xc0493a)
    nose = [((0.45, -L / 2), (0.95, -L / 2), col), ((0.95, -L / 2), (1.25, -L / 2 + 0.12), band)]
    for (p, a), (q, b), c in nose: k.face('metal', [(u + a, v - W / 2, y + p), (u + a, v + W / 2, y + p), (u + b, v + W / 2, y + q), (u + b, v - W / 2, y + q)], c, (-1, 0, 0.1))
    k.face('metal', [(u - L / 2 + 0.12, v - W / 2, y + 1.25), (u - L / 2 + 0.12, v + W / 2, y + 1.25), (u - L / 2 + 0.62, v + W / 2 - 0.1, y + H), (u - L / 2 + 0.62, v - W / 2 + 0.1, y + H)], col, (-1, 0, 0.6))
    k.face('glass', [(u - L / 2 + 0.16, v - W / 2 + 0.12, y + 1.34), (u - L / 2 + 0.16, v + W / 2 - 0.12, y + 1.34), (u - L / 2 + 0.55, v + W / 2 - 0.2, y + H - 0.08), (u - L / 2 + 0.55, v - W / 2 + 0.2, y + H - 0.08)], 0x46586a, (-1, 0, 0.6))
    k.face('metal', [(u - L / 2 + 0.62, v - W / 2 + 0.1, y + H), (u - L / 2 + 0.62, v + W / 2 - 0.1, y + H), (u - L / 2 + 0.95, v + W / 2 - 0.26, y + H + 0.12), (u - L / 2 + 0.95, v - W / 2 + 0.26, y + H + 0.12)], col, (-0.4, 0, 1))
    k.face('metal', [(u - L / 2 + 0.95, v - W / 2 + 0.26, y + H + 0.12), (u - L / 2 + 0.95, v + W / 2 - 0.26, y + H + 0.12), (u + L / 2 - 0.3, v + W / 2 - 0.26, y + H + 0.12), (u + L / 2 - 0.3, v - W / 2 + 0.26, y + H + 0.12)], dim(col, 1.03), (0, 0, 1))
    k.face('metal', [(u + L / 2, v - W / 2, y + 0.45), (u + L / 2, v + W / 2, y + 0.45), (u + L / 2 - 0.02, v + W / 2 - 0.1, y + H), (u + L / 2 - 0.02, v - W / 2 + 0.1, y + H)], col, (1, 0, 0)); k.box('metal', u - L / 2 + 0.1, u + L / 2 - 0.1, v - W / 2 + 0.05, v + W / 2 - 0.05, y + 0.3, y + 0.46, DARK, '')
    for e in (-L / 2 - 0.08, L / 2 + 0.02): k.box('metal', u + e, u + e + 0.08, v - W / 2 + 0.05, v + W / 2 - 0.05, y + 0.4, y + 0.55, 0xb9bec3, '')
    k.lathe('lamp', u - L / 2 + 1.3, v, [(0.12, y + H + 0.12), (0.11, y + H + 0.3), (0.0, y + H + 0.36)], 0x5a8fe0, 10)


def plaza():
    k, f = K['yard'], K['yard_fine']
    # the kiosk: pale blue boards, a counter under a striped awning, posters behind glass
    x, z = 2291, -1053.6; y = hh(x, z); u, v = x - C[0], z - C[1]
    k.box('boards', u - 1.5, u + 1.5, v - 1, v + 1, y, y + 2.3, 0xa9b7bf, 'bt'); k.box('metal', u - 1.68, u + 1.68, v - 1.2, v + 1.15, y + 2.3, y + 2.44, 0x7f8f97, ''); k.box('metal', u - 1.5, u + 1.5, v - 1.02, v + 1.02, y, y + 0.16, 0x5d676d, 'bt')
    for i in range(10): a = u - 1.6 + i * 0.32; k.face('sheet', [(a, v - 1.0, y + 2.28), (a + 0.32, v - 1.0, y + 2.28), (a + 0.32, v - 1.75, y + 1.98), (a, v - 1.75, y + 1.98)], 0xc65a4c if i % 2 else 0xf1efe9, (0, -0.4, 1)); k.face('sheet', [(a, v - 1.75, y + 1.98), (a + 0.32, v - 1.75, y + 1.98), (a + 0.32, v - 1.75, y + 1.82), (a, v - 1.75, y + 1.82)], 0xc65a4c if i % 2 else 0xf1efe9, (0, -1, 0))
    k.box('wood', u - 1.4, u + 1.4, v - 1.32, v - 1.0, y + 0.98, y + 1.04, 0x9a7650, ''); k.face('glass', [(u - 1.3, v - 1.012, y + 1.1), (u + 1.3, v - 1.012, y + 1.1), (u + 1.3, v - 1.012, y + 1.92), (u - 1.3, v - 1.012, y + 1.92)], GLASS, (0, -1, 0))
    for i in range(5): f.box('metal', u - 1.32 + i * 0.65, u - 1.27 + i * 0.65, v - 1.05, v - 1.0, y + 1.06, y + 1.95, 0xe2e4e2, 's')
    for i, c in enumerate((0xe0c14a, 0x35363b, 0xd3685a, 0x5b80b8)): f.box('plaster', u - 1.2 + i * 0.65, u - 0.75 + i * 0.65, v - 1.03, v - 1.015, y + 0.28, y + 0.88, c, 's')
    # the yellow milk (kvass) tanker on two wheels
    x, z = 2297.2, -1054.2; y = hh(x, z); u, v = x - C[0], z - C[1]
    turned(k, 'metal', (u - 1.45, v, y + 1.25), (1, 0, 0), [(0, 0.0), (0.45, 0.03), (0.7, 0.14), (0.76, 0.3), (0.76, 2.6), (0.7, 2.76), (0.45, 2.87), (0, 2.9)], 0xe6be4e, 18)
    for e in (0.55, 1.45, 2.35): turned(f, 'metal', (u - 1.45, v, y + 1.25), (1, 0, 0), [(0.76, e - 0.04), (0.785, e - 0.04), (0.785, e + 0.04), (0.76, e + 0.04)], 0xd3a83a, 18)
    k.box('metal', u - 1.5, u + 1.5, v - 0.42, v + 0.42, y + 0.42, y + 0.55, DARK, ''); k.bar('metal', (u - 1.5, v, y + 0.48), (u - 2.6, v, y + 0.42), 0.09, 0.09, DARK); k.tube('metal', [(u - 2.3, v, y + 0.45), (u - 2.3, v, y)], 0.04, STEEL, 5)
    k.lathe('metal', u + 0.1, v, [(0.3, y + 1.95), (0.3, y + 2.12), (0.34, y + 2.14), (0.1, y + 2.2)], 0xc65a4c, 12); k.box('metal', u + 1.42, u + 1.62, v - 0.2, v + 0.2, y + 0.85, y + 1.25, 0xdfe2e4, '')
    for s in (-1, 1): turned(k, 'metal', (u + 0.3, v + s * 0.66, y + 0.4), (0, s, 0), [(0, 0), (0.4, 0.0), (0.4, 0.2), (0.24, 0.21), (0.22, 0.17), (0, 0.19)], 0x2c2d31, 14); k.box('metal', u - 0.2, u + 0.8, v + s * 0.64 - 0.13, v + s * 0.64 + 0.13, y + 0.84, y + 0.88, 0xd3a83a, '')
    words(f, 'KALI', u, v - 0.775, y + 1.1, 0.5, 0xb8463a, 1.7)
    van(k, f, 2303.6, -1054.4, 4.9, 1.95, 1.98, 0xf3f2ee, 0xc65a4c)


def play():
    k, f = K['yard'], K['yard_fine']
    for x, z, r, c in ((2257, -1017, 3.0, 0x9aa7b0), (2251, -997, 4.3, 0x7f99b5), (2270, -967, 5.8, 0xb0aca2)): drape(k, x, z, 0, r, lambda u, v, y, c=c: dim(c, 0.92 + 0.14 * noise(u, v, 1.4, 5)), 0.04)
    drape(k, 2239, -993, 3.4, 4.3, 0xd2ad88, 0.04); drape(k, 2239, -993, 0, 3.4, 0x4f555c, 0.04); drape(k, 2273, -985, 1.6, 2.4, 0x474c54, 0.04); drape(k, 2273, -985, 0, 1.6, 0x92bedd, 0.04); drape(k, 2273, -985, 0.7, 0.95, 0xe8eef2, 0.055)
    path(k, [(2255.5, -1014), (2242, -996.5)], 1.8, 0x565b62, 0.045); path(k, [(2254.9, -1013.2), (2242.6, -997.3)], 0.12, 0xe8dfa0, 0.06)
    path(k, [(2274.5, -1016), (2275.0, -1002.5), (2275.5, -989)], 4.2, lambda u, v, y: dim(0x7f9fca, 0.93 + 0.14 * noise(u, v, 1.6, 2)), 0.045)
    for z, w in ((-1009.2, 0.9), (-1000.8, 1.3), (-992, 0.8)): drape(k, 2275 + (0.9 if w > 1 else -1.1), z, 0, w, 0xa9cfe2, 0.055, 18)
    for z in (-1012, -1006.5, -995): drape(k, 2275, z, 1.12, 1.34, 0xe3e4e0, 0.07, 20); drape(k, 2275, z, 0, 1.12, 0x33383f, 0.06, 20)
    # the rope tower: four leaning posts, nets between them, a green lid of leaves
    x, z = 2257, -1017; y = hh(x, z); u, v = x - C[0], z - C[1]; T, rb, rt = 4.0, 1.25, 0.42; P = lambda i, t: (u + (rb + (rt - rb) * t) * math.cos(i * TAU / 4 + 0.6), v + (rb + (rt - rb) * t) * math.sin(i * TAU / 4 + 0.6), y + T * t)
    for i in range(4):
        k.tube('metal', [P(i, 0), P(i, 1)], 0.06, 0x8f979e, 7); f.lathe('metal', P(i, 0)[0], P(i, 0)[1], [(0.13, y), (0.12, y + 0.06)], STEEL, 8)
        for j in range(1, 11): t = j / 11; (k if j % 3 == 0 else f).tube('metal', [P(i, t), P(i + 1, t)], 0.018, 0x5e7f66, 3)
        for j in range(1, 5): s = j / 5; a, b, c, d = P(i, 0.06), P(i + 1, 0.06), P(i + 1, 0.95), P(i, 0.95); f.tube('metal', [tuple(p + (q - p) * s for p, q in zip(a, b)), tuple(p + (q - p) * s for p, q in zip(d, c))], 0.018, 0x5e7f66, 3)
    for i in range(8):
        a, b = i / 8 * TAU, (i + 1) / 8 * TAU; m = (a + b) / 2; R = 1.15; p = lambda r, q, h_: (u + r * math.cos(q), v + r * math.sin(q), y + h_)
        k.face('sheet', [p(0, 0, 4.55), p(0.62, a, 4.36), p(R, m, 4.02), p(0.62, b, 4.36)], (0x8fbf7d, 0x7db36e)[i % 2], (math.cos(m) * 0.4, math.sin(m) * 0.4, 1))
    # the climbing dome of black steel and rope
    x, z = 2251, -997; y = hh(x, z); u, v = x - C[0], z - C[1]; R = 2.6; Q = lambda i, t: (u + R * math.cos(t) * math.cos(i), v + R * math.cos(t) * math.sin(i), y + R * math.sin(t))
    for i in range(10): a = i / 10 * TAU; k.tube('metal', [Q(a, rad(t)) for t in (0, 18, 36, 54, 72)], 0.045, 0x3b4048, 6)
    for t in (20, 40, 58, 72): (k if t != 40 else f).tube('metal', [Q(i / 20 * TAU, rad(t)) for i in range(21)], 0.03 if t < 72 else 0.05, 0x3b4048 if t == 72 else 0xb98a5a, 4)
    for i in range(10):
        for t0, t1, s in ((0, 20, 1), (20, 40, -1), (40, 58, 1)): a = i / 10 * TAU; b = a + TAU / 10; p, q = (a, b) if s > 0 else (b, a); f.tube('metal', [Q(p, rad(t0)), Q(q, rad(t1))], 0.016, 0xb98a5a, 3)
    # the roundabout, the springing things, the swing's hoops by the walk
    x, z = 2239, -993; y = hh(x, z); u, v = x - C[0], z - C[1]
    k.lathe('metal', u, v, [(1.3, y + 0.3), (1.34, y + 0.34), (1.34, y + 0.4), (1.3, y + 0.43)], 0xc65a4c, 20); k.lathe('metal', u, v, [(0.09, y), (0.09, y + 1.05)], STEEL, 8); k.lathe('metal', u, v, [(0.3, y + 0.92), (0.33, y + 0.96), (0.3, y + 1.0)], 0xe6be4e, 14)
    for i in range(5): a = i / 5 * TAU; f.tube('metal', [(u + 1.15 * math.cos(a), v + 1.15 * math.sin(a), y + 0.43), (u + 1.1 * math.cos(a), v + 1.1 * math.sin(a), y + 1.0), (u + 0.5 * math.cos(a), v + 0.5 * math.sin(a), y + 1.02), (u + 0.09 * math.cos(a), v + 0.09 * math.sin(a), y + 1.0)], 0.025, 0xdfe2e4, 5); f.box('wood', u + 0.75 * math.cos(a) - 0.16, u + 0.75 * math.cos(a) + 0.16, v + 0.75 * math.sin(a) - 0.16, v + 0.75 * math.sin(a) + 0.16, y + 0.68, y + 0.72, 0x9a7650, '')
    for a in (0.35, -0.35):
        x, z = 2275, -1001; y = hh(x, z); u, v = x - C[0], z - C[1]; P_ = [(u + 2.4 * math.cos(t) * math.sin(a), v + 2.4 * math.cos(t) * math.cos(a), y + 2.4 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))]; k.tube('metal', P_, 0.06, 0xb9c4cc, 7)
    y = hh(2275, -1001)
    for s in (-0.55, 0.55): f.tube('metal', [(2275 - C[0], -1001 - C[1] + s * 0.7, y + 2.35), (2275 - C[0], -1001 - C[1] + s, y + 0.55)], 0.014, DARK, 3)
    turned(k, 'metal', (2275 - C[0], -1001 - C[1], y + 0.5), (0, 0, 1), [(0.0, 0.0), (0.45, 0.02), (0.6, 0.1), (0.45, 0.14), (0.0, 0.08)], 0xe6be4e, 14)
    for x, z, c in ((2273.4, -1010, 0xe8c25a), (2276.6, -1004, 0xd9796a), (2273.2, -998, 0x6fb0a6), (2276.8, -992.5, 0xe8c25a), (2273.6, -990.5, 0x8d7fc0)):
        y = hh(x, z); u, v = x - C[0], z - C[1]; k.lathe('metal', u, v, [(0.09, y), (0.12, y + 0.06), (0.08, y + 0.12), (0.12, y + 0.18), (0.08, y + 0.24)], STEEL, 8); k.lathe('metal', u, v, [(0.0, y + 0.2), (0.24, y + 0.28), (0.33, y + 0.5), (0.24, y + 0.72), (0.0, y + 0.8)], c, 12); f.tube('metal', [(u - 0.2, v, y + 0.78), (u - 0.18, v, y + 0.95), (u + 0.18, v, y + 0.95), (u + 0.2, v, y + 0.78)], 0.02, 0xdfe2e4, 5)


def cafe():
    import bmesh
    k, f = K['yard'], K['yard_fine']; x, z = 2279, -962; y = hh(x, z); u, v = x - C[0], z - C[1]; R = 4.3
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=R)
    for e in bm.faces:
        p = [q.co for q in e.verts]; c = sum(q.z for q in p) / 3
        if c < 0.05: continue
        t = [(u + q.x, v + q.y, y + max(0, q.z)) for q in p]; n = (sum(q.x for q in p), sum(q.y for q in p), sum(q.z for q in p) + 0.01)
        if c > 2.0: k.face('metal', t, dim((0xe9ecee, 0xdfe5ea, 0xf1f1ee, 0xd3dbe2)[int(noise(t[0][0], t[0][1], 1.1, 3) * 3.99)], 1.0), n)
        else: k.face('glass', t, (0x9fb2bf, 0x8ca2b2, 0xb1bfc8)[int(noise(t[0][0] * 1.7, t[0][2] * 3, 0.8, 4) * 2.99)], n)
    for e in bm.edges:
        a, b = (q.co for q in e.verts)
        if min(a.z, b.z) < -0.05: continue
        g = 1.012; (k if max(a.z, b.z) < 2.4 else f).tube('metal', [(u + a.x * g, v + a.y * g, y + max(0.02, a.z * g)), (u + b.x * g, v + b.y * g, y + max(0.02, b.z * g))], 0.035, 0xf3f3f0, 4)
    bm.free()
    # its porch towards the plaza of tables; tables, chairs, two parasols
    for i in range(9):
        a, b = math.pi * i / 9, math.pi * (i + 1) / 9; p = lambda q, r, e: (u - 3.9 - e, v + 0.8 + r * math.cos(q), y + 1.15 * r * math.sin(q) * 1.4)
        k.face('sheet', [p(a, 1.25, 0), p(b, 1.25, 0), p(b, 1.25, 1.7), p(a, 1.25, 1.7)], 0xe9ecee, (0, math.cos((a + b) / 2), math.sin((a + b) / 2))); k.face('metal', [p(a, 1.25, 1.7), p(b, 1.25, 1.7), p(b, 1.12, 1.7), p(a, 1.12, 1.7)], 0xf3f3f0, (-1, 0, 0))
    def table(a, b, yaw, chairs=4):
        q = hh(a, b); s, t = a - C[0], b - C[1]; k.lathe('metal', s, t, [(0.42, q + 0.72), (0.43, q + 0.74), (0.42, q + 0.76)], 0x4a4d54, 12); k.lathe('metal', s, t, [(0.22, q), (0.05, q + 0.05), (0.04, q + 0.72)], DARK, 6, False)
        for i in range(chairs):
            e = yaw + i * TAU / chairs; cu, cv = s + 0.78 * math.cos(e), t + 0.78 * math.sin(e); rbox(k, 'wood', cu, cv, e, 0.4, 0.42, q + 0.43, q + 0.47, 0xb98a5a, ''); rbox(k, 'wood', cu + 0.19 * math.cos(e), cv + 0.19 * math.sin(e), e, 0.03, 0.42, q + 0.6, q + 0.86, 0xb98a5a, '')
            for m, n in ((-1, -1), (-1, 1), (1, -1), (1, 1)): a_, b_ = 0.17 * m, 0.18 * n; f.tube('metal', [(cu + a_ * math.cos(e) - b_ * math.sin(e), cv + a_ * math.sin(e) + b_ * math.cos(e), q), (cu + a_ * math.cos(e) - b_ * math.sin(e), cv + a_ * math.sin(e) + b_ * math.cos(e), q + (0.86 if m > 0 else 0.43))], 0.014, DARK, 3)
    for i in range(5): a = math.pi * (1 + i * 0.045); table(C[0] + math.cos(a) * 29.5, C[1] + math.sin(a) * 29.5, a + math.pi / 2, 2)
    for a, b, e in ((2268.2, -969.4, 0.3), (2271.4, -970.6, 1.0), (2272.6, -966.2, 0.6), (2267.2, -965.4, 1.3), (2270.3, -963.4, 0.2)): table(a, b, e)
    for a, b in ((2268.2, -969.4), (2272.6, -966.2)):
        q = hh(a, b); s, t = a - C[0], b - C[1]; k.lathe('wood', s, t, [(0.03, q), (0.03, q + 2.75)], 0x9a7650, 6)
        for i in range(8): m, n = i / 8 * TAU, (i + 1) / 8 * TAU; k.face('sheet', [(s, t, q + 2.7), (s + 1.5 * math.cos(m), t + 1.5 * math.sin(m), q + 2.2), (s + 1.5 * math.cos(n), t + 1.5 * math.sin(n), q + 2.2)], (0xf0e6cf, 0xe7dabd)[i % 2], (math.cos((m + n) / 2) * 0.3, math.sin((m + n) / 2) * 0.3, 1))
    # the three flags by the podium, their cloth in a light wind
    for (x, z), bands in zip(((2283.3, -955.7), (2281.4, -952.2), (2280.0, -948.5)), ((0x3f8fd8, 0x26282d, 0xf4f4f4), (0xf4f4f4, 0x4f7fc0, 0xf4f4f4), (0x5fae74, 0xf4f4f4, 0x5fae74))):
        q = hh(x, z); u, v = x - C[0], z - C[1]; k.lathe('metal', u, v, [(0.16, q), (0.16, q + 0.1), (0.085, q + 0.12), (0.045, q + 9.0), (0.07, q + 9.04), (0.0, q + 9.14)], 0xe6e8ea, 8)
        N = 7; W, H = 1.75, 1.12; dx, dz = -math.cos(0.5), math.sin(0.5); wave = lambda t: 0.13 * math.sin(t * 5.2 + x) * t ** 0.7
        P = lambda t, h_: (u + dx * (0.05 + W * t) - dz * wave(t), v + dz * (0.05 + W * t) + dx * wave(t), q + 8.75 - h_ * H - 0.12 * t * t)
        for i in range(N):
            for j, c in enumerate(bands): a, b = i / N, (i + 1) / N; k.face('sheet', [P(a, j / 3), P(b, j / 3), P(b, (j + 1) / 3), P(a, (j + 1) / 3)], dim(c, 0.94 + 0.1 * math.sin(a * 5.2 + x)), (-dz, dx, 0.05))


for step in (podium, plant, shaft, head, gateway, plaza, play, cafe): step(); print(step.__name__, flush=True)
K['foot'].shade(ground=None); K['foot_fine'].shade(others=[K['foot']], rays=24); K['head'].shade(); K['head_fine'].shade(others=[K['head']], rays=24)
K['gate'].shade(others=[K['foot']]); K['gate_fine'].shade(others=[K['gate']], rays=24); K['yard'].shade(ground=0.0); K['yard_fine'].shade(others=[K['yard']], rays=24)
for n in ('head', 'head_fine'):
    for q in K[n].f: q.p = [(a, b - HEAD, c) for a, b, c in q.p]
write('tvtower', {n: K[n] for n in ('foot', 'foot_fine', 'head', 'head_fine')})
write('tvgarden', {n: K[n] for n in ('gate', 'gate_fine', 'yard', 'yard_fine')})
