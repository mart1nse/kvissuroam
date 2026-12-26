"""The quay between the two big ships at the Old City Harbour's D terminal in Blender (Martin, 25 Dec 2026: "add a tallink and a silja line ship to tallinn port
aswell, blender realism"; the ships are ferries.py): its wall and concrete edge, the mooring towers and ropes, the passengers' gangways on their trestles with
an arm to each door, the lift tower, the lamp masts, the car ramp up to Megastar's bow and the apron before Silja Europa's.

Where each stands and how high it is comes off the Land Board's low laser flight of 2022, the quay's own line is the map's water edge (so nothing gapes
between them), colours and make off the slanted air photos of 2020 and 2022 (none in the repo).

  <python with bpy, shapely, scipy> tools/tln/blender/dquay.py      # public/data/tln/bake/dquay.bin, src/world/tln/ferryplan.json

Frame: the map's own axes, x east and z south, from O; heights the map's own. `main` is what is seen from afar, `fine0` to `fine3` what only shows from near.
The plan is what the game sets down with it: the quay's outline and height, the ships' places, what a car meets, the ramp it can drive up.
"""
import json
import math
import os
import random
import sys

import shapely
from shapely.geometry import LineString, Point, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from ferries import BLACK, DARK, STEEL, WHITE, noise
from parts import Kit, ROOT, dim, mixed, write
from shipskin import Paint, deck

parts.hold(0.45)
O, TOP = (-4366.0, 2121.0), 2.5
CONC, PALE, YELLOW, RED, RUBBER, GLASS, ROOF, ROPE = 0xb9b6ac, 0xd9dcdc, 0xe9bd45, 0xc9483c, 0x24262b, 0x33404b, 0xe3e6e8, 0x5d7fb0
LIT = (0xf2c27e, 0xf6d59c, 0xf3e2b8)
rnd = random.Random(23)
k, F = Kit(0.0, seed=3), [Kit(0.0, seed=10 + i) for i in range(4)]
SOLIDS, PIERS = [], []


def L(x, z): return (x - O[0], z - O[1])
def fine(x, z): return F[min(3, max(0, int((x + 4500) / 65)))]           # (by where it stands, west to east)
def solid(x, z, yaw, hx, hz, top): SOLIDS.append([round(x, 2), round(z, 2), round(yaw, 4), round(hx, 2), round(hz, 2), round(top, 2)])
def yaw_of(d): return math.atan2(-d[1], d[0])


class Laid:
    """Shapes set down with their middle at (x, z), a along d, b to the right of it, in a kit."""
    def __init__(s, kit, x, z, d=(1, 0)): l = math.hypot(*d); s.k, s.o, s.d = kit, L(x, z), (d[0] / l, d[1] / l)
    def at(s, a, b, y): return (s.o[0] + s.d[0] * a - s.d[1] * b, s.o[1] + s.d[1] * a + s.d[0] * b, y)
    def way(s, a, b, y=0): return (s.d[0] * a - s.d[1] * b, s.d[1] * a + s.d[0] * b, y)
    def bar(s, part, p, q, w, h, col, skip=''): s.k.bar(part, s.at(*p), s.at(*q), w, h, col, skip)
    def quad(s, part, P, col, out, lit=False): s.k.face(part, [s.at(*p) for p in P], col, s.way(*out), lit)
    def box(s, part, a0, a1, b0, b1, y0, y1, col, skip='b', lit=False):
        for key, P, out in (('w', [(a0, b0, y0), (a0, b1, y0), (a0, b1, y1), (a0, b0, y1)], (-1, 0)), ('e', [(a1, b0, y0), (a1, b1, y0), (a1, b1, y1), (a1, b0, y1)], (1, 0)),
                            ('n', [(a0, b0, y0), (a1, b0, y0), (a1, b0, y1), (a0, b0, y1)], (0, -1)), ('s', [(a0, b1, y0), (a1, b1, y0), (a1, b1, y1), (a0, b1, y1)], (0, 1)),
                            ('b', [(a0, b0, y0), (a1, b0, y0), (a1, b1, y0), (a0, b1, y0)], (0, 0, -1)), ('t', [(a0, b0, y1), (a1, b0, y1), (a1, b1, y1), (a0, b1, y1)], (0, 0, 1))):
            if key not in skip: s.quad(part, P, col, out, lit)


def grey(c, q=6.0, s=3): return lambda u, v, y: dim(c, 0.86 + 0.2 * noise(u, v, q, s) + 0.06 * noise(u, v, 1.7, 8))


# ---------------------------------------------------------------- the quay's wall, its concrete edge, fenders and towers
WATER = [(-4500, 2177.4), (-4487, 2171.6), (-4461, 2163.5), (-4424.1, 2139.8), (-4256.1, 1959.3), (-4234.5, 1967.7), (-4232.7, 1973.1), (-4328.0, 2173.4), (-4284.1, 2194.7), (-4265.6, 2206.9), (-4263.2, 2203.4), (-4239.8, 2219.7)]
LAND = [(-4246, 2243), (-4250, 2255), (-4391, 2262), (-4413.5, 2196.5), (-4447.5, 2209), (-4463.5, 2187), (-4500, 2200.5)]
QUAY = Polygon([*WATER, *LAND]); STRIP = 5.2
# (the apron before Silja's bow, and the short ramp on its far side)
APRON = Polygon([(-4473.6, 2143.8), (-4458, 2136.2), (-4446, 2128), (-4438.2, 2121.4), (-4425.4, 2134.6), (-4424.1, 2139.8), (-4461, 2163.5), (-4467.6, 2165.4)])


def quay():
    line = [L(*p) for p in WATER]; ring = Polygon([L(*p) for p in QUAY.exterior.coords[:-1]])
    strip = LineString(line).buffer(STRIP, join_style='mitre').intersection(ring); edge = LineString(line).buffer(0.62, join_style='mitre').difference(LineString(line).buffer(0.16, join_style='mitre')).intersection(ring)
    gaps = shapely.union_all([Point(LineString(line).interpolate(a)).buffer(0.9 + 1.3 * noise(a, 0, 7, 2)) for a in range(6, int(LineString(line).length), 11)])      # (the paint is worn off in places)
    slabs = [Paint(p, dim(CONC, 0.8 + 0.3 * rnd.random()), 'concrete') for p in (Point(LineString(line).interpolate(a)).buffer(3.4, 1).intersection(strip) for a in range(9, int(LineString(line).length), 31)) if p.geom_type == 'Polygon']
    tint = lambda u, v, y=None, c=None: dim(c if c is not None else CONC, 0.84 + 0.18 * noise(u, v, 7.0, 2) + 0.08 * noise(u, v, 1.6, 5) - 0.14 * max(0.0, noise(u, v, 3.1, 11) - 0.62) / 0.38)
    deck(k, strip, TOP + 0.02, CONC, [Paint(edge.difference(gaps), YELLOW, 'concrete')], 'concrete', step=6.0, tint=lambda u, v, c: tint(u, v, c=c))
    for a, b in zip(line, line[1:]):
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); out = (d[1], -d[0], 0); n = max(1, round(l / 6))
        for i in range(n):
            p, q = [(a[0] + d[0] * l * t, a[1] + d[1] * l * t) for t in (i / n, (i + 1) / n)]
            for y0, y1 in ((-2.4, 0.35), (0.35, 0.95), (0.95, TOP + 0.02)):
                k.face('concrete', [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], lambda u, v, y: dim(mixed(0x4d5648, CONC, min(1, max(0, (y - 0.2) / 0.9))), 0.7 + 0.25 * noise(u + v, y, 2.5, 4)), out)
    # what a ship leans on: big rubber cones with a steel plate before them, on each berth and round the head
    def fender(x, z, d, big=True):
        o = Laid(k, x, z, d); w, h = (1.25, 2.6) if big else (0.7, 1.6)          # (d: along the quay, the water to its left)
        o.box('paint', -w, w, -0.95, -0.72, TOP - 0.25 - h, TOP - 0.15, 0x39507a, ''); o.box('paint', -w * 0.72, w * 0.72, -0.72, 0.05, TOP - 1.9, TOP - 0.7, RUBBER, 's')
    S, dS, M, dM = SHIPS['silja'][0], SHIPS['silja'][1], SHIPS['megastar'][0], SHIPS['megastar'][1]
    def beside(ship, a, b): (x, z), d = ship; return (x + d[0] * a - d[1] * b, z + d[1] * a + d[0] * b)
    edge_line = LineString(WATER)
    for ship, side, A in (((S, dS), -1, range(-82, 84, 23)), ((M, dM), 1, range(-92, 100, 24))):
        for a in A:
            p = edge_line.interpolate(edge_line.project(Point(*beside(ship, a, side * 17)))); d = ship[1]; d = (-d[0], -d[1]) if side < 0 else d
            fender(p.x, p.y, d)
            # and behind it a block of concrete with a red board, a ship's rope round its post
            q = beside(ship, a + 6.5, side * 18.9); o = Laid(k, *q, d); o.box('concrete', -0.75, 0.75, -0.6, 0.6, TOP, TOP + 1.05, CONC); o.box('paint', -0.75, 0.75, -0.68, -0.6, TOP + 0.45, TOP + 1.65, RED, 's')
            k.lathe('metal', *L(*beside(ship, a + 9.4, side * 18.6)), [(0.34, TOP), (0.3, TOP + 0.12), (0.2, TOP + 0.2), (0.2, TOP + 0.5), (0.34, TOP + 0.62), (0.3, TOP + 0.74)], 0x3a3d42, 8); solid(*q, yaw_of(d), 0.75, 0.68, TOP + 1.65)
    for x, z, d in ((-4256.9, 1960.2, (0.68, -0.73)), (-4252, 1961.0, (0.93, 0.36)), (-4238.6, 1966.2, (0.93, 0.36)), (-4233.6, 1970.6, (0.3, 0.95)), (-4234.6, 1977.4, (-0.43, 0.9)), (-4236.9, 1982.4, (-0.43, 0.9))): fender(x, z, d)
    # the mooring towers: a drum of concrete twice a man's height with a ring of rail round its top
    for x, z in TOWERS:
        o = L(x, z); f = fine(x, z)
        for y0, y1 in ((TOP - 0.3, 3.3), (3.3, 5.9)): k.lathe('concrete', *o, [(1.38, y0), (1.36, y1)], dim(CONC, 1.08 if y0 > 3 else 0.98), 14, False)
        k.lathe('concrete', *o, [(1.36, 5.9), (1.5, 5.96), (1.5, 6.18), (1.2, 6.24)], 0xcfccc2, 14); k.lathe('metal', *o, [(0.42, 6.24), (0.3, 6.36), (0.28, 6.75), (0.46, 6.85), (0.4, 6.98)], 0x33363b, 8)
        R = [(o[0] + 1.42 * math.cos(q), o[1] + 1.42 * math.sin(q)) for q in (math.tau * i / 12 for i in range(13))]
        for y in (6.75, 7.2): [f.bar('metal', (*p, y), (*q, y), 0.05, 0.05, 0x2f3237, 'az') for p, q in list(zip(R, R[1:]))[:-3]]
        for p in R[:-3:2]: f.bar('metal', (*p, 6.2), (*p, 7.2), 0.05, 0.05, 0x2f3237, 'az')
        for i in range(12): f.bar('metal', (o[0] + 1.42, o[1] - 0.22, TOP + 0.3 + 0.3 * i), (o[0] + 1.42, o[1] + 0.22, TOP + 0.3 + 0.3 * i), 0.04, 0.04, 0x2f3237, 'az')
        solid(x, z, 0.4, 1.2, 1.2, 6.2)
    # the ropes: from her fairleads to the towers, sagging
    for ship, a, b, y, (x, z) in ROPES:
        p, q = beside(SHIPS[ship][:2], a, b), (x, z); p, q = L(*p), L(*q); l = math.dist(p, q); n = max(5, round(l / 3.5))
        k.tube('sheet', [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, y + (6.5 - y) * t - 4 * 0.035 * l * t * (1 - t)) for t in (i / n for i in range(n + 1))], 0.05, ROPE, 4)


# ---------------------------------------------------------------- the ships' places: middle, the way the bow points
SHIPS = {'silja': ((-4371.9, 2057.8), (-0.67928, 0.73388)), 'megastar': ((-4265.51, 2080.49), (-0.43087, 0.90241))}
TOWERS = [(-4249, 1977.4), (-4283, 2001), (-4303.2, 2023), (-4319.4, 2040.2), (-4265.4, 2014), (-4323, 2138), (-4344.4, 2130), (-4408.6, 2137), (-4395.6, 2148.4), (-4430, 2152), (-4447.4, 2165)]
ROPES = [('silja', -91.5, -11.5, 9.6, (-4249, 1977.4)), ('silja', -93, -9.5, 9.6, (-4283, 2001)), ('silja', -86, -15.6, 9.8, (-4303.2, 2023)), ('silja', 80, -11.6, 9.9, (-4408.6, 2137)), ('silja', 84.5, -9.4, 9.9, (-4408.6, 2137)), ('silja', 87, -7.2, 9.9, (-4430, 2152)),
         ('megastar', -101, 14.0, 7.0, (-4249, 1977.4)), ('megastar', -98, 15.0, 7.0, (-4265.4, 2014)), ('megastar', 88, 11.4, 9.0, (-4323, 2138)), ('megastar', 94, 8.6, 9.2, (-4323, 2138))]


# ---------------------------------------------------------------- the gangways
def mitred(P, w):
    """The corners of a band w wide along the points P, left and right of the way."""
    out = []
    for i, p in enumerate(P):
        D = [((q[0] - o[0]) / math.dist(o[:2], q[:2]), (q[1] - o[1]) / math.dist(o[:2], q[:2])) for o, q in ((P[max(i - 1, 0)], P[max(i, 1)]), (P[min(i, len(P) - 2)], P[min(i + 1, len(P) - 1)]))]
        nx, nz = -(D[0][1] + D[1][1]), D[0][0] + D[1][0]; c = math.hypot(nx, nz); m = min(1.5, 2 / c); nx, nz = nx / c * m, nz / c * m
        out.append(((p[0] - nx * w / 2, p[1] - nz * w / 2), (p[0] + nx * w / 2, p[1] + nz * w / 2)))
    return out


def tunnel(P, w, kind='new', h=3.3, ends=(True, True), truss=True, step=18.0, first=9.0, feet=()):
    """A closed bridge for people along P [(x, z, its floor)...], w wide: glazed from end to end (`new`), or white with a row of small windows (`old`)."""
    P = [(*L(x, z), y) for x, z, y in P]; E = mitred(P, w); run = 0.0
    lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; l = math.dist(a[:2], b[:2]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = max(1, round(l / 3.0)); f = fine((a[0] + b[0]) / 2 + O[0], 0)
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n; y0, y1 = a[2] + (b[2] - a[2]) * t0, a[2] + (b[2] - a[2]) * t1; lit = rnd.random()
            Q = [[lerp(E[i][s], E[i + 1][s], t) for t in (t0, t1)] for s in (0, 1)]; grime = 0.93 + 0.08 * rnd.random()
            for s in (0, 1):
                p, q = Q[s]; out = ((d[1], -d[0], 0), (-d[1], d[0], 0))[s]
                def side(part, h0, h1, col, u0=0.0, u1=1.0, off=0.0, lit=False, kit=k):
                    A, B = lerp(p, q, u0), lerp(p, q, u1); ya, yb = y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1
                    kit.face(part, [(A[0] + out[0] * off, A[1] + out[1] * off, ya + h0), (B[0] + out[0] * off, B[1] + out[1] * off, yb + h0), (B[0] + out[0] * off, B[1] + out[1] * off, yb + h1), (A[0] + out[0] * off, A[1] + out[1] * off, ya + h1)], col, out, lit)
                if kind == 'new':
                    side('paint', -0.5, 0.42, dim(WHITE, grime)); side('paint', 2.5, h, dim(WHITE, grime + 0.02))
                    for u in (0, 1): (lambda on: side('lamp' if on else 'glass', 0.42, 2.5, dim(rnd.choice(LIT), 0.6) if on else dim(GLASS, 0.85 + 0.3 * rnd.random()), u / 2, (u + 1) / 2, 0.0, on))(rnd.random() < 0.2)
                    side('paint', 0.42, 2.5, WHITE, 0.0, 0.035, 0.05); side('paint', 0.42, 2.5, WHITE, 0.48, 0.52, 0.05); side('paint', 1.42, 1.5, WHITE, 0, 1, 0.04)
                else:
                    side('paint', -0.45, h, dim(WHITE, grime))
                    for u in (0.2, 0.7): on = rnd.random() < 0.3; side('lamp' if on else 'glass', 1.25, 1.95, dim(rnd.choice(LIT), 0.7) if on else GLASS, u, u + 0.24, 0.03, on)
                    for u in (0.05, 0.5): side('paint', -0.45, h, 0xd6d9da, u, u + 0.03, 0.05, kit=f)
                if truss:                                                                      # (the girder under it: a chord and its zigzag)
                    z0, z1 = [(e[0] - out[0] * 0.12, e[1] - out[1] * 0.12) for e in (p, q)]; m = lerp(z0, z1, 0.5); ym = (y0 + y1) / 2
                    k.bar('paint', (*z0, y0 - 1.75), (*z1, y1 - 1.75), 0.2, 0.22, PALE, 'az')
                    for e, ye, q in ((z0, y0, 0.08), (z1, y1, -0.08)): c = [e[n] + (m[n] - e[n]) * abs(q) * 2 for n in (0, 1)]; w_ = [m[n] + (m[n] - e[n]) * abs(q) * 2 for n in (0, 1)]; k.face('sheet', [(*e, ye - 0.5), (*c, ye - 0.5), (*w_, ym - 1.75), (*m, ym - 1.75)], PALE, out)      # (flat iron, seen from both sides)
            rh, ov = h + 0.32, 0.2
            C = [[(e[0] + (d[1], -d[0])[0] * ov * (1 - 2 * s), e[1] + (-d[0]) * ov * (1 - 2 * s)) for e in Q[s]] for s in (0, 1)]; R = [lerp(Q[0][e], Q[1][e], 0.5) for e in (0, 1)]
            for s in (0, 1):
                k.face('paint', [(*C[s][0], y0 + h), (*C[s][1], y1 + h), (*R[1], y1 + rh), (*R[0], y0 + rh)], dim(ROOF if kind == 'new' else 0xe6dfdc, 0.93 + 0.09 * rnd.random()), (0, 0, 1))
                k.face('paint', [(*C[s][0], y0 + h), (*C[s][1], y1 + h), (*C[s][1], y1 + h - 0.22), (*C[s][0], y0 + h - 0.22)], WHITE, ((d[1], -d[0], 0), (-d[1], d[0], 0))[s])
                for u in (0.0, 0.34, 0.67):
                    A, B = lerp(C[s][0], C[s][1], u), lerp(R[0], R[1], u); ya = y0 + (y1 - y0) * u; f.bar('paint', (*A, ya + h + 0.03), (*B, ya + rh + 0.03), 0.07, 0.07, dim(ROOF, 0.9), 'az')
            k.face('paint', [(*Q[0][0], y0 - 0.5), (*Q[0][1], y1 - 0.5), (*Q[1][1], y1 - 0.5), (*Q[1][0], y0 - 0.5)], 0x9aa0a4, (0, 0, -1))
        run += l
    for on, e, i, s in ((ends[0], E[0], 0, -1), (ends[1], E[-1], -1, 1)):
        if not on: continue
        y = P[i][2]; o = P[1 if i == 0 else -2]; d = ((P[i][0] - o[0]) / math.dist(P[i][:2], o[:2]), (P[i][1] - o[1]) / math.dist(P[i][:2], o[:2])); mid = lerp(*e, 0.5)
        k.face('paint', [(*e[0], y - 0.5), (*e[1], y - 0.5), (*e[1], y + h), (*e[0], y + h)], WHITE, (*d, 0)); k.face('paint', [(*e[0], y + h), (*e[1], y + h), (*mid, y + h + 0.32)], WHITE, (*d, 0))
        k.face('glass', [(lerp(*e, 0.2)[0] + d[0] * 0.03, lerp(*e, 0.2)[1] + d[1] * 0.03, y + 0.1), (lerp(*e, 0.8)[0] + d[0] * 0.03, lerp(*e, 0.8)[1] + d[1] * 0.03, y + 0.1), (lerp(*e, 0.8)[0] + d[0] * 0.03, lerp(*e, 0.8)[1] + d[1] * 0.03, y + 2.5), (lerp(*e, 0.2)[0] + d[0] * 0.03, lerp(*e, 0.2)[1] + d[1] * 0.03, y + 2.5)], GLASS, (*d, 0))
    # what it stands on, every `step` metres
    line = LineString([p[:2] for p in P]); D = [0.0]
    for p, q in zip(P, P[1:]): D.append(D[-1] + math.dist(p[:2], q[:2]))
    for a in (feet or [first + step * i for i in range(int((D[-1] - first) / step) + 1)]):
        i = max(j for j in range(len(P) - 1) if D[j] <= a + 1e-6); t = (a - D[i]) / (D[i + 1] - D[i]); p, q = P[i], P[i + 1]
        trestle(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - (1.85 if truss else 0.5), (q[0] - p[0], q[1] - p[1]), w)


def trestle(u, v, y, d, w):
    x, z = u + O[0], v + O[1]; o, f = Laid(k, x, z, d), Laid(fine(x, z), x, z, d); b, a = w / 2 - 0.25, 1.25; y0, m = TOP + 0.35, (TOP + 0.35 + y) / 2
    for i in (-1, 1):
        o.box('concrete', -a - 0.5, a + 0.5, i * b - 0.5, i * b + 0.5, TOP - 0.4, y0, CONC)
        for j in (-1, 1): o.bar('paint', (j * a, i * b, y0), (j * a * 0.55, i * b, y), 0.26, 0.26, PALE, 'az')
        o.bar('paint', (-a, i * b, y0 + 0.2), (a * 0.77, i * b, m), 0.13, 0.13, PALE, 'az'); o.bar('paint', (-a * 0.77, i * b, m), (a * 0.55, i * b, y), 0.13, 0.13, PALE, 'az')
        f.bar('paint', (a, i * b, y0 + 0.2), (-a * 0.77, i * b, m), 0.11, 0.11, PALE, 'az'); f.bar('paint', (-a * 0.78, i * b, m), (a * 0.78, i * b, m), 0.14, 0.14, PALE, 'az')
    for j in (-1, 1):
        o.bar('paint', (j * a * 0.55, -b - 0.2, y), (j * a * 0.55, b + 0.2, y), 0.24, 0.3, PALE)
        o.bar('paint', (j * a, -b, y0 + 0.2), (j * a * 0.77, b, m), 0.13, 0.13, PALE, 'az'); o.bar('paint', (j * a * 0.77, -b, m), (j * a * 0.55, b, y), 0.13, 0.13, PALE, 'az')
        f.bar('paint', (j * a, b, y0 + 0.2), (j * a * 0.77, -b, m), 0.11, 0.11, PALE, 'az'); f.bar('paint', (j * a * 0.77, -b, m), (j * a * 0.77, b, m), 0.14, 0.14, PALE, 'az')
    solid(x, z, yaw_of(d), a + 0.4, b + 0.4, y)


def arm(p, q, y, w=4.2, reach=2.2, kind='new', top=2.4):
    """An arm from a gangway at p to the portal at q by the quay's edge, its floor at y, and the bellows from there to her door."""
    tunnel([(*p, y), (*q, y)], w, kind, 3.1, (False, True), False, feet=(1e-3,) if kind == 'none' else (5.0,)); l = math.dist(p, q); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); o, f = Laid(k, *q, d), fine(*q)
    b = w / 2 + 0.75
    for s in (-1, 1):
        o.box('concrete', -1.1, 0.1, s * b - 0.6, s * b + 0.6, TOP - 0.4, TOP + 0.5, CONC); o.bar('paint', (-0.5, s * b, TOP + 0.5), (-0.5, s * b, y + 3.1 + top), 0.42, 0.42, WHITE); o.bar('paint', (-5.6, s * b, TOP + 0.3), (-0.6, s * b, y - 0.6), 0.3, 0.3, WHITE, 'az')
        o.bar('paint', (-0.5, s * b, y + 3.1 + top - 0.3), (-4.6, s * (w / 2 + 0.1), y + 3.2), 0.2, 0.2, WHITE, 'az'); o.box('concrete', -6.2, -5.0, s * b - 0.5, s * b + 0.5, TOP - 0.4, TOP + 0.4, CONC); x, z, _ = o.at(-0.5, s * b, 0); solid(x + O[0], z + O[1], yaw_of(d), 0.6, 0.6, y)
    for h in (y + 3.1 + top - 0.2, y - 0.75): o.bar('paint', (-0.5, -b, h), (-0.5, b, h), 0.36, 0.4, WHITE, 'az')
    for i in range(int(reach / 0.3)): a = 0.15 + 0.3 * i; q_ = 0.08 * (i % 2); o.box('paint', a - 0.15, a + 0.15, -w / 2 + 0.25 + q_, w / 2 - 0.25 - q_, y - 0.2 + q_, y + 2.8 - q_, 0x4a5058 if i % 2 else 0x5b626b, '')


def gangways():
    # to Silja Europa: from the terminal's corner straight out along the quay, white with small windows; her arm; the stairs at its end
    tunnel([(-4474, 2180.2, 9.0), (-4413.5, 2156, 8.7), (-4382, 2121, 8.7), (-4323.6, 2059.6, 8.8)], 4.3, 'old', 3.2, (True, True), True, 19.5, 12)
    arm((-4362.4, 2100.4), (-4374.4, 2087.4), 9.2, 4.0, 1.4, 'old')
    steps(-4322.4, 2057.8, (0.69, -0.72), 8.8)
    # to Megastar: up from the terminal, round the lift tower, out over the quay with three arms and one, the long gallery beside it a floor higher
    tunnel([(-4465, 2185.2, 9.7), (-4440, 2175.6, 9.9), (-4374, 2150, 13.2), (-4354, 2142.6, 14.0)], 4.6, 'new', 3.3, (True, False), True, 20, 8)
    tunnel([(-4354, 2142.6, 14.0), (-4346, 2139.4, 15.8), (-4331.6, 2133.6, 17.2)], 7.2, 'new', 3.4, (True, False), True, feet=(3.5, 17))
    tunnel([(-4331.6, 2133.6, 17.2), (-4317.6, 2099.6, 17.2)], 5.4, 'new', 3.4, (False, True), True, feet=(3, 20, 34))
    tunnel([(-4318.8, 2101.4, 13.2), (-4282.4, 2023.4, 13.2)], 4.8, 'new', 3.3, (True, True), True, 20.5, 14)
    tunnel([(-4320.2, 2087.6, 13.3), (-4283.4, 2008.2, 17.0)], 4.8, 'new', 3.3, (True, True), True, 22, 12)
    tunnel([(-4371.2, 2120.4, 8.9), (-4345.4, 2086.4, 11.4), (-4320.4, 2097.4, 13.2)], 4.0, 'new', 3.2, (True, True), True, feet=(9, 27, 43.5, 56))
    for p, q, y in (((-4282.6, 2024.4), (-4266.6, 2032.0), 13.6), ((-4295.0, 2053.6), (-4279.8, 2061.0), 13.6), ((-4302.8, 2070.4), (-4287.2, 2077.8), 13.6), ((-4321.0, 2107.6), (-4305.4, 2115.2), 17.0)): arm(p, q, y, 4.4, 2.6)
    # the lift tower, white, a slit of glass up it
    o = Laid(k, -4329.4, 2102.8, (0.9, 0.43)); o.box('paint', -4.2, 3.2, -2.9, 2.9, TOP - 0.4, 21.6, lambda u, v, y: dim(WHITE, 0.9 + 0.1 * noise(u + v, y, 3, 3))); o.box('paint', -4.4, 3.4, -3.1, 3.1, 21.6, 22.0, PALE)
    for i in range(5):
        y = 4.2 + 3.45 * i
        for s in (-1, 1): on = (i + s) % 3 == 0; o.quad('lamp' if on else 'glass', [(-1.2, s * 2.93, y), (1.0, s * 2.93, y), (1.0, s * 2.93, y + 1.5), (-1.2, s * 2.93, y + 1.5)], dim(LIT[1], 0.75) if on else GLASS, (0, s), on)
        o.quad('glass', [(-4.23, -0.8, y), (-4.23, 0.8, y), (-4.23, 0.8, y + 1.5), (-4.23, -0.8, y + 1.5)], GLASS, (-1, 0))
        for y1 in (y - 0.6,): fine(-4329, 0).face('paint', [o.at(-4.22, -2.9, y1), o.at(-4.22, 2.9, y1), o.at(-4.22, 2.9, y1 + 0.06), o.at(-4.22, -2.9, y1 + 0.06)], 0xc2c7ca, o.way(-1, 0))
    solid(-4329.8, 2102.6, yaw_of((0.9, 0.43)), 3.8, 3.0, 21.6)
    # the stair tower at the far end: an open frame with its flights
    tower_stairs(-4272.6, 2007.0, (-0.43, 0.9), 2.4, 2.9, 17.2)


def steps(x, z, d, y):
    """An open stair from a gangway's end down to the quay: two flights and a landing."""
    o, f = Laid(k, x, z, d), Laid(fine(x, z), x, z, d); m = (y + TOP) / 2; run = (y - m) * 1.35
    o.box('paint', 0, 1.6, -2.1, 2.1, y - 0.16, y, PALE, ''); o.box('paint', 1.6 + run, 3.2 + run, -2.1, 2.1, m - 0.16, m, PALE, '')
    for a0, y0, a1, y1, b in ((1.6, y, 1.6 + run, m, -1.05), (1.6 + run, m, 1.6, TOP, 1.05)):
        for s in (-0.95, 0.95):
            o.bar('paint', (a0, b + s, y0 - 0.12), (a1, b + s, y1 - 0.12), 0.08, 0.3, PALE, 'az'); f.bar('metal', (a0, b + s, y0 + 1.05), (a1, b + s, y1 + 1.05), 0.05, 0.05, WHITE, 'az')
            for i in range(5): t = i / 4; f.bar('metal', (a0 + (a1 - a0) * t, b + s, y0 + (y1 - y0) * t), (a0 + (a1 - a0) * t, b + s, y0 + (y1 - y0) * t + 1.05), 0.04, 0.04, WHITE, 'az')
        for i in range(16): t = (i + 0.5) / 16; a, yy = a0 + (a1 - a0) * t, y0 + (y1 - y0) * t; o.quad('sheet', [(a - 0.15, b - 0.93, yy), (a + 0.15, b - 0.93, yy), (a + 0.15, b + 0.93, yy), (a - 0.15, b + 0.93, yy)], 0x9ba2a7, (0, 0, 1))
    for a, h in ((0.1, y), (1.5, y), (1.7 + run, m), (3.1 + run, m)):
        for s in (-1.95, 1.95): o.bar('paint', (a, s, TOP - 0.2), (a, s, h - 0.16), 0.16, 0.16, PALE, 'az'); f.bar('metal', (a, s, h), (a, s, h + 1.05), 0.05, 0.05, WHITE, 'az')
    for h, A in ((m, ((1.7 + run, -1.95), (3.1 + run, -1.95), (3.1 + run, 1.95), (1.7 + run, 1.95))), (y, ((0.1, -1.95), (1.5, -1.95), (1.5, 0)))): [f.bar('metal', (*p, h + q), (*r, h + q), 0.05, 0.05, WHITE, 'az') for p, r in zip(A, A[1:]) for q in (0.55, 1.05)]
    c = o.at((3.2 + run) / 2, 0, 0); solid(c[0] + O[0], c[1] + O[1], yaw_of(d), (3.2 + run) / 2, 2.1, y)


def tower_stairs(x, z, d, a, b, top):
    o, f = Laid(k, x, z, d), Laid(fine(x, z), x, z, d); n = max(2, round((top - TOP) / 2.9)); h = (top - TOP) / n
    for i in (-1, 1):
        for j in (-1, 1): o.bar('paint', (i * a, j * b, TOP - 0.2), (i * a, j * b, top + 1.1), 0.2, 0.2, PALE)
    for i in range(1, n + 1):
        y = TOP + h * i; s = 1 if i % 2 else -1; q = b - 0.75
        o.box('paint', -a, a, s * b - (1.5 if s > 0 else 0), s * b + (0 if s > 0 else 1.5), y - 0.12, y, 0xb9bfc3, '')
        for e in (-1, 1): o.bar('paint', (e * a, -b, y - 0.06), (e * a, b, y - 0.06), 0.16, 0.2, PALE, 'az'); o.bar('paint', (e * a, -s * b, y - h), (e * a, s * b, y), 0.1, 0.1, PALE, 'az'); f.bar('metal', (e * a, -b, y + 1.05), (e * a, b, y + 1.05), 0.05, 0.05, WHITE, 'az')
        w = 0.55 * s; o.quad('sheet', [(w - 0.7, -s * q, y - h), (w + 0.7, -s * q, y - h), (w + 0.7, s * q, y - 0.05), (w - 0.7, s * q, y - 0.05)], 0x9ba2a7, (0, 0, 1))
        for e in (-0.72, 0.72): f.bar('metal', (w + e, -s * q, y - h + 1), (w + e, s * q, y + 0.95), 0.05, 0.05, WHITE, 'az')
    solid(x, z, yaw_of(d), a + 0.1, b + 0.1, top)


# ---------------------------------------------------------------- the lamp masts, the car ramp and Silja's apron
def lamp_mast(x, z, top=33.0):
    o, f = Laid(k, x, z, (0.7, 0.7)), Laid(fine(x, z), x, z, (0.7, 0.7)); w = lambda y: 0.85 - 0.5 * (y - TOP) / (top - TOP); n = 14; Y = [TOP + 0.5 + (top - TOP - 0.5) * i / n for i in range(n + 1)]
    o.box('concrete', -1.3, 1.3, -1.3, 1.3, TOP - 0.4, TOP + 0.5, CONC); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i, j in C: o.bar('paint', (i * w(Y[0]), j * w(Y[0]), Y[0]), (i * w(top), j * w(top), top), 0.14, 0.14, PALE, 'az')
    for r, (y0, y1) in enumerate(zip(Y, Y[1:])):
        for (a, b), (c, d) in zip(C, C[1:] + C[:1]):
            p, q = ((a, b), (c, d)) if r % 2 else ((c, d), (a, b)); o.bar('paint', (p[0] * w(y0), p[1] * w(y0), y0), (q[0] * w(y1), q[1] * w(y1), y1), 0.07, 0.07, PALE, 'az')
    o.box('paint', -1.7, 1.7, -1.7, 1.7, top, top + 0.12, 0xaeb4b8, '')
    for i, j in C: f.bar('metal', (i * 1.65, j * 1.65, top), (i * 1.65, j * 1.65, top + 1.1), 0.05, 0.05, PALE, 'az')
    for (a, b), (c, d) in zip(C, C[1:] + C[:1]): f.bar('metal', (a * 1.65, b * 1.65, top + 1.1), (c * 1.65, d * 1.65, top + 1.1), 0.05, 0.05, PALE, 'az')
    for i in range(8):
        q = math.tau * i / 8; e = Laid(k, x, z, (math.cos(q), math.sin(q))); e.bar('paint', (1.2, 0, top + 0.5), (2.1, 0, top + 0.75), 0.08, 0.08, PALE, 'az'); e.box('paint', 1.95, 2.35, -0.36, 0.36, top + 0.55, top + 1.1, 0x4c5259, '')
        e.quad('lamp', [(2.37, -0.32, top + 0.58), (2.37, 0.32, top + 0.58), (2.37, 0.32, top + 1.06), (2.37, -0.32, top + 1.06)], 0xfbe9c4, (1, 0, -0.5), True)
    solid(x, z, 0.785, 1.3, 1.3, top)


# the ramp's middle line: from its foot on the yard, bending, up to her bow (x, z, its roadway's height)
RAMP = [(-4323.6, 2283.0, 2.35), (-4324.4, 2272.0, 3.7), (-4325.6, 2261.0, 5.1), (-4327.4, 2250.0, 6.5), (-4328.4, 2239.0, 7.9), (-4328.3, 2228.0, 9.2), (-4327.2, 2217.5, 10.3), (-4324.9, 2207.5, 10.9), (-4321.4, 2198.0, 11.1), (-4317.4, 2188.6, 11.1), (-4313.2, 2179.2, 11.0)]
HW = 3.9


def ramp():
    import numpy as np
    from shipskin import curve
    C = curve([p[:2] for p in RAMP], 2.6); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; at = [float(s[int(np.argmin(np.hypot(C[:, 0] - x, C[:, 1] - z)))]) for x, z, _ in RAMP]
    n = round(s[-1] / 3.0); t = np.linspace(0, s[-1], n + 1); X, Z, Y = np.interp(t, s, C[:, 0]), np.interp(t, s, C[:, 1]), np.interp(t, at, [p[2] for p in RAMP]); Y[1:-1] = (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4
    P = [(*L(x, z), y) for x, z, y in zip(X, Z, Y)]; E, W = mitred(P, 2 * HW), mitred(P, 2 * HW + 0.5)
    for i in range(n):
        y0, y1 = P[i][2], P[i + 1][2]; d = (P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); wear = dim(0x6f7378, 0.92 + 0.12 * rnd.random())
        for a, b, c in ((0.0, 0.46, wear), (0.46, 0.54, 0x7b7f83), (0.54, 1.0, wear)):
            lp = lambda e, q: (e[0][0] + (e[1][0] - e[0][0]) * q, e[0][1] + (e[1][1] - e[0][1]) * q); k.face('concrete', [(*lp(E[i], a), y0), (*lp(E[i + 1], a), y1), (*lp(E[i + 1], b), y1), (*lp(E[i], b), y0)], c, (0, 0, 1))
        if i % 2 == 0: k.face('paint', [(*lp(E[i], 0.492), y0 + 0.015), (*lp(E[i + 1], 0.492), y1 + 0.015), (*lp(E[i + 1], 0.508), y1 + 0.015), (*lp(E[i], 0.508), y0 + 0.015)], WHITE, (0, 0, 1))
        k.face('paint', [(*W[i][0], y0 - 0.9), (*W[i + 1][0], y1 - 0.9), (*W[i + 1][1], y1 - 0.9), (*W[i][1], y0 - 0.9)], 0x7d858b, (0, 0, -1))
        for q in (0, 1):
            o = ((d[1], -d[0], 0), (-d[1], d[0], 0))[q]; foot = max(TOP - 0.6, y0 - 0.9), max(TOP - 0.6, y1 - 0.9)
            k.face('paint', [(*W[i][q], foot[0]), (*W[i + 1][q], foot[1]), (*W[i + 1][q], y1 + 0.28), (*W[i][q], y0 + 0.28)], dim(0xc9ced1, 0.92 + 0.1 * rnd.random()), o); k.face('paint', [(*W[i][q], y0 + 0.28), (*W[i + 1][q], y1 + 0.28), (*E[i + 1][q], y1 + 0.28), (*E[i][q], y0 + 0.28)], PALE, (0, 0, 1))
            k.face('paint', [(*E[i][q], y0), (*E[i + 1][q], y1), (*E[i + 1][q], y1 + 0.28), (*E[i][q], y0 + 0.28)], PALE, (-o[0], -o[1], 0)); m, m1 = [tuple((a + b) / 2 for a, b in zip(W[j][q], E[j][q])) for j in (i, i + 1)]
            for h, th in ((0.72, 0.14), (1.12, 0.14)): k.bar('paint', (*m, y0 + h), (*m1, y1 + h), 0.07, th, WHITE, 'az')
            k.bar('paint', (*m, y0 + 0.2), (*m, y0 + 1.16), 0.1, 0.1, WHITE, 'az')
            if P[i][2] < 6 and i < 14: k.face('concrete', [(*W[i][q], TOP - 0.6), (*W[i + 1][q], TOP - 0.6), (*W[i + 1][q], max(TOP - 0.6, y1 - 0.9)), (*W[i][q], max(TOP - 0.6, y0 - 0.9))], CONC, o)
    # its piers, and the portal that lifts its last piece to a ship's height: two white towers of lattice and a beam over the road
    for i in range(n):
        if P[i][2] > 6.6 and i % 6 == 2 and i < n - 7:
            d = (P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); o = Laid(k, P[i][0] + O[0], P[i][1] + O[1], d)
            for q in (-1, 1): o.box('concrete', -0.5, 0.5, q * 2.6 - 0.5, q * 2.6 + 0.5, TOP - 0.4, P[i][2] - 0.9, CONC)
            PIERS.append([round(q, 3) for q in (P[i][0] + O[0], P[i][1] + O[1], *o.d, 3.1, P[i][2] - 0.9)])
    o = Laid(k, -4322.7, 2201.4, (0.385, -0.923)); f = Laid(fine(-4322, 0), -4322.7, 2201.4, (0.385, -0.923))
    for q in (-1, 1):
        o.box('concrete', -2.6, 2.6, q * 8.6 - 3.4, q * 8.6 + 3.4, TOP - 0.4, TOP + 3.1, lambda u, v, y: dim(CONC, 0.9 + 0.2 * noise(u + v, y, 3, 2)))
        for a in (-2.0, 2.0):
            for b in (5.7, 11.4): o.bar('paint', (a, q * b, TOP + 3.1), (a * 0.7, q * (b if b < 6 else 9.4), 16.2), 0.42, 0.42, WHITE, 'az')
            for (b0, y0), (b1, y1) in (((5.7, 6), (10.7, 9.5)), ((10.7, 9.5), (5.7, 12.6)), ((5.7, 12.6), (9.5, 16))): o.bar('paint', (a * (1 - 0.3 * (y0 - 5.6) / 10.6), q * b0, y0), (a * (1 - 0.3 * (y1 - 5.6) / 10.6), q * b1, y1), 0.2, 0.2, WHITE, 'az')
        for b, y in ((5.7, 9), (5.7, 12.6), (10.6, 9.4), (9.6, 13), (5.7, 16.2), (9.4, 16.2)): e = 2.0 * (1 - 0.3 * (y - 5.6) / 10.6); o.bar('paint', (-e, q * b, y), (e, q * b, y), 0.24, 0.24, WHITE, 'az')
        for b, y0, y1 in ((5.7, 6, 9), (5.7, 9, 12.6), (5.7, 12.6, 16.2)): f.bar('paint', (-2.0 * (1 - 0.3 * (y0 - 5.6) / 10.6), q * b, y0), (2.0 * (1 - 0.3 * (y1 - 5.6) / 10.6), q * b, y1), 0.12, 0.12, WHITE, 'az')
        o.box('paint', -1.8, 1.8, q * 7.5 - 2.4, q * 7.5 + 2.4, 16.2, 16.5, PALE, ''); x, z, _ = o.at(0, q * 8.6, 0); solid(x + O[0], z + O[1], yaw_of((0.385, -0.923)), 2.6, 3.4, 16)
        o.bar('metal', (0, q * 4.7, 11.2), (0, q * 5.6, 16.2), 0.16, 0.16, 0x4a5058, 'az')
    for a in (-1.4, 1.4): o.bar('paint', (a, -9.4, 16.4), (a, 9.4, 16.4), 0.42, 0.62, WHITE)
    # the gate at its end, shut, and her door's lip on it
    e, d = P[-1], (P[-1][0] - P[-2][0], P[-1][1] - P[-2][1]); g = Laid(k, e[0] + O[0], e[1] + O[1], d); y = e[2]
    g.box('paint', -0.4, 0.0, -HW, HW, y - 0.9, y, YELLOW, ''); [g.box('paint', -1.0, -0.8, -HW + 0.78 * i, -HW + 0.78 * (i + 1), y + 0.75, y + 1.0, RED if i % 2 else WHITE, '') for i in range(10)]
    for q in (-1, 1): g.box('paint', -1.15, -0.65, q * (HW - 0.2) - 0.25, q * (HW - 0.2) + 0.25, y, y + 1.3, YELLOW); g.box('lamp', -1.0, -0.8, q * (HW - 0.2) - 0.1, q * (HW - 0.2) + 0.1, y + 1.3, y + 1.5, 0xf0523c, '', True)
    return [[round(float(q), 3) for q in p] for p in zip(X, Z, Y)]


def apron():
    A = Polygon([L(*p) for p in APRON.exterior.coords[:-1]]); d = (-4437.2 + 4473.6, 2120 - 2143.8)
    deck(k, A, TOP, CONC, [], 'concrete', step=5.0, tint=lambda u, v, c: dim(c, 0.8 + 0.2 * noise(u, v, 5.0, 6) + 0.1 * noise(u, v, 1.5, 9) - 0.2 * max(0.0, noise(u, v, 4.0, 14) - 0.55)))
    R = [L(*p) for p in APRON.exterior.coords]; mid = L(-4447, 2145)
    for a, b in zip(R[:5], R[1:6]):
        o = (-(b[1] - a[1]), b[0] - a[0], 0); o = o if o[0] * (a[0] - mid[0]) + o[1] * (a[1] - mid[1]) > 0 else (-o[0], -o[1], 0)
        for y0, y1 in ((-2.4, 0.4), (0.4, TOP)): k.face('concrete', [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], lambda u, v, y: dim(mixed(0x4d5648, CONC, min(1, max(0, (y - 0.2) / 0.9))), 0.75 + 0.2 * noise(u + v, y, 2.5, 4)), o)
        k.bar('concrete', (*a, TOP + 0.12), (*b, TOP + 0.12), 0.5, 0.26, 0xcfccc2)
    # the ramp of its own for a ship lying the other way: steel, sloping up to the west
    o = Laid(k, -4477.2, 2158.2, (-0.93, -0.37)); [o.quad('metal', [(-8, b, TOP), (8, b, 4.3), (8, b + 3, 4.3), (-8, b + 3, TOP)], dim(0x8b96a0, 0.94 + 0.1 * rnd.random()), (0, 0, 1)) for b in (-9, -6, -3, 0, 3, 6)]
    for s in (-9, 9): o.quad('paint', [(-8, s, -0.6), (8, s, -0.6), (8, s, 4.3), (-8, s, TOP)], 0x5d6872, (0, s)); [fine(-4477, 0).bar('metal', o.at(-8 + 16 * i / 6, s, TOP + 1.8 * i / 6), o.at(-8 + 16 * i / 6, s, TOP + 1.8 * i / 6 + 1.1), 0.06, 0.06, WHITE, 'az') for i in range(7)]; k.bar('paint', o.at(-8, s, TOP + 1.1), o.at(8, s, 5.4), 0.07, 0.07, WHITE, 'az')
    o.quad('paint', [(8, -9, -0.6), (8, 9, -0.6), (8, 9, 4.3), (8, -9, 4.3)], 0x5d6872, (1, 0)); o.box('paint', 7.6, 8.05, -9, 9, 4.1, 4.36, YELLOW, '')
    solid(-4477.2, 2158.2, yaw_of((-0.93, -0.37)), 8, 9, 5)


# ---------------------------------------------------------------- what waits on the quay: trailers without a tractor, a container or two
def trailer(x, z, d, col, band=None):
    o, f = Laid(k, x, z, d), Laid(fine(x, z), x, z, d); y = TOP + 0.05
    o.box('paint', -6.8, 6.8, -1.27, 1.27, y + 1.15, y + 4.0, lambda u, v, h: dim(col, 0.9 + 0.12 * noise(u + v, h, 2.0, 5)), ''); o.box('paint', -6.75, 6.75, -0.5, 0.5, y + 0.95, y + 1.15, DARK, 't')
    if band: [o.quad('paint', [(-6.8, s * 1.285, y + 2.2), (6.8, s * 1.285, y + 2.2), (6.8, s * 1.285, y + 2.75), (-6.8, s * 1.285, y + 2.75)], band, (0, s)) for s in (-1, 1)]
    for a in (-5.0, -3.7, -2.4):
        for s in (-1, 1): p = o.at(a, s * 0.95, y + 0.5); q = o.at(a, s * 1.25, y + 0.5); k.tube('paint', [p, q], 0.5, BLACK, 10); e = o.at(a, s * 1.252, y + 0.5); R = [(e[0] + o.d[0] * 0.5 * math.cos(w), e[1] + o.d[1] * 0.5 * math.cos(w), e[2] + 0.5 * math.sin(w)) for w in (math.tau * i / 10 for i in range(10))]; [k.face('paint', [R[0], R[i], R[i + 1]], 0x33363b, o.way(0, s)) for i in range(1, 9)]
    for s in (-0.8, 0.8): o.bar('paint', (4.2, s, y), (4.2, s, y + 1.1), 0.14, 0.14, DARK, 'az')
    for s in (-1, 1): f.quad('paint', [(-6.81, s * 0.6 - 0.55, y + 1.3), (-6.81, s * 0.6 + 0.55, y + 1.3), (-6.81, s * 0.6 + 0.55, y + 3.85), (-6.81, s * 0.6 - 0.55, y + 3.85)], dim(col, 0.84), (-1, 0)); f.box('lamp', -6.84, -6.8, s * 1.0 - 0.14, s * 1.0 + 0.14, y + 0.98, y + 1.1, 0xc8362c, '', True)
    solid(x, z, yaw_of(d), 6.8, 1.27, y + 4.0)


def container(x, z, d, col, l=6.1):
    o = Laid(k, x, z, d); f = Laid(fine(x, z), x, z, d); o.box('paint', -l / 2, l / 2, -1.22, 1.22, TOP + 0.1, TOP + 2.7, lambda u, v, h: dim(col, 0.88 + 0.14 * noise(u + v, h, 1.5, 5)))
    for i in range(int(l / 0.4)): a = -l / 2 + 0.2 + 0.4 * i; [f.bar('paint', (a, s * 1.24, TOP + 0.3), (a, s * 1.24, TOP + 2.5), 0.12, 0.05, dim(col, 0.94), 'az') for s in (-1, 1)]
    solid(x, z, yaw_of(d), l / 2, 1.22, TOP + 2.7)


def yard():
    way = (0.6, -0.8)                                                      # (off the laser and the photos: a row of them by the gangway, some by themselves)
    for i, (col, band) in enumerate(((0xe9ebea, None), (0xe5b63c, None), (0xe5b63c, None), (0xe9ebea, 0x3a62a8), (0x3a62a8, None), (0xe9ebea, None))): trailer(-4377.5 + 3.3 * 0.8 * i, 2174.2 + 3.3 * 0.6 * i, way, col, band)
    trailer(-4383.6, 2211.0, (0.17, -0.985), 0xe9ebea, 0x3f8a5c); trailer(-4352.2, 2231, (0.86, -0.5), 0xe9ebea); trailer(-4283.6, 2208.4, (0.5, -0.866), 0xdfe2e3, 0xc9483c)
    container(-4256.8, 1991.4, (0.4, -0.916), 0x3b6ca8); container(-4248.5, 1969.5, (0.93, 0.36), 0x2f5b98); container(-4333, 2150.4, (0.93, 0.36), 0x4f9a63, 5.0)


def main():
    quay(); gangways(); lamp_mast(-4295.2, 2027); lamp_mast(-4374, 2124.2); road = ramp(); apron(); yard()
    low = [f for f in k.f if max(p[1] for p in f.p) > TOP - 0.5]; keep = k.f; k.f = low; k.shade(1.7, 16, 0.6, ground=TOP); k.f = keep
    for f in k.f:
        if f.part == 'metal' and abs(f.n[1]) < 0.75: f.part = 'paint'
    for q in F:
        for f in q.f: f.part = 'paint' if f.part == 'metal' else f.part
    write('dquay', {'main': k, **{f'fine{i}': q for i, q in enumerate(F) if q.f}})
    plan = {'o': O, 'top': TOP, 'strip': STRIP, 'water': WATER, 'land': LAND, 'apron': [list(p) for p in APRON.exterior.coords[:-1]],
            'ships': {n: [*m, round(yaw_of(d), 5)] for n, (m, d) in SHIPS.items()}, 'ramp': {'hw': HW, 'pts': road}, 'solids': SOLIDS, 'piers': PIERS}
    json.dump(plan, open(os.path.join(ROOT, 'src/world/tln/ferryplan.json'), 'w'), separators=(',', ':')); print(len(SOLIDS), 'solids,', len(road), 'points of the ramp')


main()
