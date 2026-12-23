"""The stone wall up Vanemuise beside SEB, in Blender, all 123 m of it (Martin, 23 Dec 2026, with five street views of June 2026:
"just some tweaks to the left hand side barrier coming down vanemuine"; the map's own plain block had stood in for its upper 27 m),
for the page with TOOME_PREVIEW alone (?city=tartu&fin=1), set down by src/world/tartu/landmarks.js.

    /path/to/python-with-bpy tools/tartu/blender/vanemuise.py [--samples 48] [--only wall4]

Measured on the Land Board's low laser flight of 2024 (sheet 473659): its top, level for the upper 40 m, a step of a metre down, 13 m
level, another step, then falling with the street, level again by SEB; its thickness; and the bank behind it. The stones, the thin
flat cap, the cast one of the lower part and the squared granite of its upper end after the street views and street photographs of 2022.

Frame: s metres up the street from SEB's corner, u = LEN / 2 - s, y 0 at world 16, v out to the street, 0 the map's own wall: what a
car meets reaches 0.3 to each side of that line, and the stones stand there. The foot on the street and the ground in the hollow
behind are the game's own (src/world/kontserdimaja.js levels both), the bank over the hollow the real one, as far as the car park.

A unit is a stretch of up to 26 m in four pieces: `wall` (cap, bank, end stones) and `mortar`, drawn from afar too, `stone` (every
stone with its rounded edge, near) and `far` (the same stones as flat faces, past that).
"""
import bisect
import hashlib
import math

import street as S
from street import bar, shade

from landmarks import line, mix, quad

rnd = lambda *a: int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16) / 2 ** 32
PIECES = ('wall', 'mortar', 'stone', 'far')
LEN, Y0, VF = 123.07, 16.0, 0.26
U = lambda s: LEN / 2 - s
FOOT = [12.05, 12.35, 12.68, 13.01, 13.34, 13.66, 13.99, 14.34, 14.66, 14.99, 15.32, 15.66, 16.0, 16.33, 16.66, 16.98, 17.31, 17.62, 17.93, 18.25, 18.53, 18.83, 19.12, 19.42, 19.7, 19.96, 20.26, 20.53, 20.84, 21.1, 21.4, 21.68]     # every 4 m
# its stretches: from, to, the top's heights along it, how thick it is, its cap (thin flags or cast), the stones' sizes (half widths, how many are thrown)
TOPS = [(0.25, 9.2, [(0, 17.3), (10, 17.3)]), (9.2, 18.7, [(9, 16.62), (19, 16.62)]),
        (18.7, 70.6, [(18.7, 17.02), (22, 17.14), (26, 17.38), (30, 17.56), (34, 17.92), (38, 18.12), (42, 18.47), (46, 18.86), (50, 19.13), (54, 19.37), (58, 19.62), (62, 19.98), (66, 20.42), (70.6, 20.8)]),
        (70.6, 83.1, [(70, 21.95), (84, 22.09)]), (83.1, 122.9, [(83, 23.12), (123, 23.14)])]
BACK = [-0.36, -0.36, -0.36, -0.44, -0.58]
CAP = [('cast', 0xa39c8e), ('cast', 0xa39c8e), ('cast', 0x938a7b), ('flag', 0x857d72), ('flag', 0x857d72)]
SIZES = [((0.33, 0.42, 900), (0.22, 0.31, 2600), (0.13, 0.19, 5000)), ((0.33, 0.42, 900), (0.22, 0.31, 2600), (0.13, 0.19, 5000)), ((0.36, 0.5, 2600), (0.24, 0.34, 9000), (0.13, 0.2, 16000)),
         ((0.24, 0.32, 500), (0.17, 0.23, 2600), (0.1, 0.14, 4500)), ((0.3, 0.4, 700), (0.2, 0.28, 5200), (0.11, 0.17, 12000))]
GRANITE = (0xa8957e, 0x9a8871, 0x8f8271, 0xb3a28a, 0x94897c, 0x867d72, 0xa08975, 0xaa9b85, 0x8a7864, 0x7d756c, 0xb5a491, 0x978a79, 0x9e806c, 0x79706a)
SQUARED = (0xb49e8c, 0xa8907e, 0xbcaa97, 0x918a81, 0xb09786)
MORTAR, DAMP = 0x877a69, 0x5f5549
# the ground behind it, every 4 m, at so many metres back from the line
BEHIND = (0.8, 1.4, 2.0, 3.0, 4.0, 5.0, 5.7)
BANK = [(17.1, 17.1, 17.1, 17.1, 17.1, 17.0, 16.6), (17.1, 17.15, 17.2, 17.2, 17.2, 17.1, 17.1), (17.1, 17.11, 17.3, 17.75, 18.27, 18.7, 18.65), (16.6, 16.8, 17.15, 17.52, 18.22, 18.75, 18.75), (16.6, 16.92, 17.17, 17.65, 18.25, 18.65, 18.7),
        (17.1, 17.3, 17.47, 17.81, 18.48, 18.75, 18.8), (17.35, 17.6, 17.72, 18.02, 18.78, 19.05, 19.05), (17.55, 17.76, 17.84, 18.31, 18.95, 19.05, 19.05), (17.8, 18.0, 18.12, 18.54, 19.0, 19.1, 19.05), (18.05, 18.25, 18.36, 18.86, 19.2, 19.3, 19.25),
        (18.3, 18.49, 18.7, 19.1, 19.67, 19.8, 19.85), (18.65, 18.95, 19.19, 19.55, 20.2, 20.6, 20.6), (19.0, 19.15, 19.31, 19.73, 20.25, 20.6, 20.5), (19.25, 19.45, 19.59, 19.88, 20.3, 20.75, 20.8), (19.45, 19.66, 19.94, 20.29, 20.67, 20.94, 20.95), (19.8, 20.04, 20.43, 20.91, 21.12, 21.33, 21.35),
        (20.2, 20.48, 20.66, 21.03, 21.2, 21.4, 21.35), (20.6, 20.9, 21.1, 21.35, 21.5, 21.62, 21.6), (21.65, 21.67, 21.75, 21.79, 21.81, 21.86, 21.82), (21.72, 21.74, 21.75, 21.79, 21.85, 21.87, 21.86), (21.82, 21.85, 21.86, 21.93, 21.99, 22.05, 21.95), (21.82, 21.86, 21.94, 22.0, 22.1, 22.18, 22.18),
        (22.05, 22.08, 22.14, 22.22, 22.25, 22.29, 22.25), (22.2, 22.23, 22.28, 22.34, 22.33, 22.33, 22.26), (22.3, 22.32, 22.36, 22.4, 22.4, 22.38, 22.38)]
HOLLOW = [(0.8, 0.0), (1.4, 0.03), (2.0, 0.12), (3.0, 0.85), (4.0, 1.85), (5.0, 2.55), (5.7, 2.62)]             # (what the game's ground does there at s 100, over its foot at the wall)
GRASS = (0x66704a, 0x5c6542, 0x726c4e, 0x6b5f49)

foot = lambda s: line([(4.0 * i, y - Y0) for i, y in enumerate(FOOT)], s)
at_of = lambda s: next((i for i, t in enumerate(TOPS) if s < t[1]), len(TOPS) - 1)
top = lambda s, i=None: line([(a, y - Y0) for a, y in TOPS[at_of(s) if i is None else i][2]], s)
lean = lambda s, y: 0.045 * max(0.0, y - foot(s)) * min(1.0, max(0.0, (22 - s) / 6))              # (its end by SEB leans back)
CT = {'cast': 0.24, 'flag': 0.08}                                                                  # a cap's thickness
END = 122.9 - 0.62                                                                                 # (the squared stones of the upper end begin about here)
W = 1.18                                                                                           # a stone's width to its height


def cells(back=False):
    """The stones of one face as rounded cells fitted into one another: (stretch, s, y, half width, corners round it). Thrown big ones
    first, each where it has room; then each one's edge is the line half way to its neighbour, by their sizes, less the mortar's width."""
    many, grid = [], {}; under = lambda s, i: top(s, i) - CT[CAP[i][0]] - 0.02
    near = lambda s, y: (p for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in grid.get((int(s // 1.2) + dx, int(y // 1.0) + dy), ()))
    for q in range(3):
        for i, (a, b, _) in enumerate(TOPS):
            if back and i != 4: continue
            a, b = (88.0, b - 0.1) if back else (a, END if i == 4 else b); r0, r1, n = SIZES[i][q]
            for j in range(n if not back else n // 2):
                s, h, r = a + (b - a) * rnd('vs', i, back, q, j), rnd('vy', i, back, q, j), r0 + (r1 - r0) * rnd('vr', i, back, q, j)
                lo, hi = foot(s) - 0.06, under(s, i) - r * 0.55
                y = lo + r * 0.3 + (hi - lo - r * 0.3) * h
                if hi <= lo or (i in (0, 4) and (s < a + r * 0.6 or s > b - r * 0.6)): continue
                if any(((s - p[1]) / W) ** 2 + (y - p[2]) ** 2 < ((r + p[3]) * 0.8) ** 2 for p in near(s, y)): continue
                many.append((i, s, y, r)); grid.setdefault((int(s // 1.2), int(y // 1.0)), []).append((i, s, y, r))
    out = []
    for i, s, y, r in many:
        # (as found: longer than high mostly, a little askew, no two alike)
        n, turn, long, skew = (8 if r > 0.24 else 7 if r > 0.17 else 6), 6.283 * rnd('t', s), 0.86 + 0.6 * rnd('w', s), 0.5 * (rnd('sk', s) - 0.5)
        ring = []
        for j in range(n):
            a, q = turn + 6.2832 * (j + 0.6 * (rnd('j', s, j) - 0.5)) / n, r * (1.14 + 0.28 * rnd('q', s, j)); x, h = math.cos(a) * q * long ** 0.5 * 1.04, math.sin(a) * q / long ** 0.5 * 1.08
            ring.append((x, h + x * skew))
        gap = 0.007 + 0.009 * rnd('g', s)
        for p in near(s, y):
            ex, ey = (p[1] - s) / W, p[2] - y; L = math.hypot(ex, ey)
            if 0 < L < 1.5 * (r + p[3]): ring = clip(ring, ex / L, ey / L, (L * L + r * r - p[3] * p[3]) / (2 * L) - gap)
        ring = clip(ring, 0, 1, under(s, i) - y); ring = clip(ring, 0, -1, y - foot(s) + 0.14)
        a, b, _ = TOPS[i]                                                                          # (where it stands over the next stretch's top it ends at the step)
        if i == 0 or y + r > top(a - 0.01, i - 1) - 0.1: ring = clip(ring, -1, 0, (s - a - 0.03) / W)
        if i == 4 or y + r > top(b + 0.01, i + 1) - 0.1: ring = clip(ring, 1, 0, ((END + 0.04 if i == 4 and not back else b - 0.03) - s) / W)
        ring = thin(ring, 0.035 + 0.1 * r)
        if len(ring) < 3: continue
        if r > 0.2: ring = thin([((1 - f) * a[0] + f * b[0], (1 - f) * a[1] + f * b[1]) for j, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])) for f in (0.13 + 0.1 * rnd('c0', s, j), 0.87 - 0.1 * rnd('c1', s, j))], 0.03 + 0.2 * r)       # (its corners worn off)
        out.append((i, s, y, r, ring))
    return out


def clip(ring, nx, ny, d):
    """What of a convex outline lies within d along (nx, ny)."""
    out = []
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        p, q = ax * nx + ay * ny - d, bx * nx + by * ny - d
        if p <= 0: out.append((ax, ay))
        if (p < 0) != (q < 0) and p != q: t = p / (p - q); out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out


def thin(ring, d):
    """Corners closer than d brought together."""
    out = []
    for p in ring:
        if out and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < d: out[-1] = ((p[0] + out[-1][0]) / 2, (p[1] + out[-1][1]) / 2)
        else: out.append(p)
    while len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < d: out.pop()
    return out


def stone(k, cell, back=False):
    i, s, y, r, ring = cell; n = len(ring); side = -1 if back else 1
    v0 = BACK[i] + 0.02 if back else VF - 0.02
    P = lambda a, b, d, f=1.0: (U(s + a * W * f), v0 + side * d - (0 if back else lean(s, y + b * f)), y + b * f)
    col = shade(GRANITE[int(len(GRANITE) * rnd('c', s))], 0.87 + 0.26 * rnd('k', s))
    low = max(0.0, 1 - (y - foot(s)) / 0.5); col = mix(col, DAMP, 0.35 * low)                      # (darker by the pavement)
    d = min(0.095, 0.055 + 0.12 * r * (0.5 + rnd('d', s)))
    if r > (0.17 if back else 0.135): k.parts['far'].append(('quads', [[P(a, b, 0.045) for a, b in ring]], mix(col, MORTAR, 0.12), (0, side, 0)))
    if back or r < 0.2:                                                                           # (a small one: a low point)
        k.parts['stone'].append(('smooth', ([P(a, b, 0.0) for a, b in ring] + [P(0, 0, d)], [(j, (j + 1) % n, n) for j in range(n)], [(0, side, 0)] * n), col)); return
    tilt = [0.03 * (rnd('e', s) - 0.5) * a / r + 0.03 * (rnd('f', s) - 0.5) * b / r for a, b in ring]
    V = [P(a, b, 0.0) for a, b in ring] + [P(a, b, d + t, 0.76) for (a, b), t in zip(ring, tilt)]
    F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    O = [(-(ring[j][0] + ring[(j + 1) % n][0]) * 3, 0.8 * side, (ring[j][1] + ring[(j + 1) % n][1]) * 3) for j in range(n)]
    for j in range(1, n - 1): F.append((n, n + j, n + j + 1)); O.append((0, side, 0))
    k.parts['stone'].append(('smooth', (V, F, O), col))


def mortar(k, i, a, b):
    """The wall's own body between a and b: its face to the street, its back where that shows."""
    n = max(1, round((b - a) / 1.3)); ss = [a + (b - a) * j / n for j in range(n + 1)]; ct = CT[CAP[i][0]]
    for c, d in zip(ss, ss[1:]):
        lev = lambda s: [foot(s) - 0.4, foot(s) + 0.02, foot(s) + 0.5, top(s, i) - ct + 0.01]
        for j, ((p, r), (q, t)) in enumerate(zip(zip(lev(c), lev(c)[1:]), zip(lev(d), lev(d)[1:]))):
            m = shade(MORTAR, 0.93 + 0.14 * rnd('m', round(c, 1), j)); lo, hi = (DAMP, DAMP) if j == 0 else (DAMP, m) if j == 1 else (m, m)
            quad(k, 'mortar', [(U(c), VF - lean(c, p), p), (U(d), VF - lean(d, q), q), (U(d), VF - lean(d, t), t), (U(c), VF - lean(c, r), r)], [lo, lo, hi, hi], (0, 1, 0))
            if c > 86: quad(k, 'mortar', [(U(c), BACK[i], p), (U(d), BACK[i], q), (U(d), BACK[i], t), (U(c), BACK[i], r)], [lo, lo, hi, hi], (0, -1, 0))


def cap(k, i, a, b):
    kind, col = CAP[i]; ct = CT[kind]; s = a
    while s < b - 0.05:
        e = min(b, s + (1.9 + 0.5 * rnd('cl', s) if kind == 'cast' else 0.75 + 0.6 * rnd('cl', s))); e = b if b - e < 0.35 else e
        c = shade(col, 0.9 + 0.2 * rnd('cap', s)); v1 = VF + (0.045 if kind == 'cast' else 0.05 + 0.03 * rnd('co', s)); v0 = BACK[i] - 0.03; g = 0.004; m = 0.5 * lean(s, top(s, i)) * 2
        A, B = top(s + g, i), top(e - g, i); t = 0 if kind == 'cast' else 0.012 * (rnd('ch', s) - 0.5)
        P = lambda w, v, y: (U(w), v - m, y)
        for to, out, pts, f in (('wall', (0, 1, 0), [(s + g, v1, A - ct), (e - g, v1, B - ct), (e - g, v1, B - 0.02 + t), (s + g, v1, A - 0.02 + t)], 1.0), ('wall', (0, 1, 1), [(s + g, v1, A - 0.02 + t), (e - g, v1, B - 0.02 + t), (e - g, v1 - 0.025, B + t), (s + g, v1 - 0.025, A + t)], 1.06),
                                ('wall', (0, 0, 1), [(s + g, v1 - 0.025, A + t), (e - g, v1 - 0.025, B + t), (e - g, v0, B + t), (s + g, v0, A + t)], 1.05), ('mortar', (0, 0, -1), [(s + g, v1, A - ct), (e - g, v1, B - ct), (e - g, VF - 0.03, B - ct - 0.03), (s + g, VF - 0.03, A - ct - 0.03)], 0.86),
                                ('wall', (0, -1, 0), [(s + g, v0, A - ct), (e - g, v0, B - ct), (e - g, v0, B + t), (s + g, v0, A + t)], 0.95)):
            quad(k, to, [P(*p) for p in pts], shade(c, f), out)
        for pts, out in (([(s, VF, A - ct - 0.02), (e, VF, B - ct - 0.02), (e, VF, B - 0.02), (s, VF, A - 0.02)], (0, 1, 0)), ([(s, VF, A - 0.02), (e, VF, B - 0.02), (e, v0 + 0.03, B - 0.02), (s, v0 + 0.03, A - 0.02)], (0, 0, 1))): quad(k, 'mortar', [P(*p) for p in pts], MORTAR, out)      # (the bed under its joints)
        s = e
    for s, way in ((a, 1), (b, -1)):                                                               # its two ends
        y = top(s, i); quad(k, 'wall', [(U(s), BACK[i] - 0.03, y - ct), (U(s), VF + 0.05, y - ct), (U(s), VF + 0.05, y), (U(s), BACK[i] - 0.03, y)], shade(col, 0.95), (way, 0, 0))


def step(k, s, i, j, way):
    """Where stretch i stands over j at s: its end is squared stones, way 1 looking down the street."""
    lo, hi = top(s, j) - 0.02, top(s, i) - CT[CAP[i][0]]; v0, v1 = BACK[i], VF; n = max(1, round((hi - lo) / 0.45)); y = lo
    for r in range(n):
        e = lo + (hi - lo) * (r + 1) / n; m = v0 + (v1 - v0) * (0.4 + 0.22 * (r % 2))
        for p, q in ((v0, m), (m, v1)): block(k, s - 0.05 * way, s + 0.3 * way, p + 0.008, q + (0.05 if q == v1 else -0.008), y + 0.01, e - 0.01, ('st', s, r, p))
        y = e


def block(k, s0, s1, v0, v1, y0, y1, seed):
    c = shade(SQUARED[int(len(SQUARED) * rnd('bc', seed))], 0.9 + 0.18 * rnd('bk', seed)); a, b = sorted((U(s0), U(s1)))
    bar(k, a, b, v0, v1, y0, y1, c, 0.028, 'wall')


def upper_end(k):
    """The end by the car park: squared granite, three courses, the corner stones long and short by turns."""
    e, y1 = 122.9, top(122.8, 4) - CT['flag']; y0 = foot(122.8) - 0.1; H = [0.0, 0.36, 0.68, 1.0]; v0, v1 = BACK[4], VF
    for r in range(3):
        a, b = y0 + (y1 - y0) * H[r] + 0.012, y0 + (y1 - y0) * H[r + 1] - 0.012; long, deep = (0.62, 0.36, 0.52)[r], (0.42, 0.5, 0.3)[r]
        block(k, e - long, e + 0.05, v1 - deep, v1 + 0.05, a, b, ('ue', r)); block(k, e - (0.3, 0.55, 0.4)[r], e + 0.045, v0 - 0.04, v1 - deep - 0.02, a, b, ('uf', r)) if r != 2 else [block(k, e - 0.4, e + 0.04 + 0.01 * q, p0, p1, a, b, ('ug', q)) for q, (p0, p1) in enumerate(((v0 - 0.04, v0 + 0.24), (v0 + 0.26, v1 - deep - 0.02)))]
        if long < 0.6: block(k, e - 0.66 - 0.1 * r, e - long - 0.02, v1 - 0.3, v1 + 0.035, a, b, ('uh', r))
    quad(k, 'mortar', [(U(e), v0, y0 - 0.3), (U(e), v1, y0 - 0.3), (U(e), v1, y1), (U(e), v0, y1)], MORTAR, (-1, 0, 0))


def bank(k, a, b):
    """The ground behind it, over the hollow the game has there; past 96 m it runs out into that hollow."""
    b = min(b, 103.0)
    if a >= b: return
    n = max(1, round((b - a) / 2.0)); ss = [a + (b - a) * j / n for j in range(n + 1)]
    def P(s, j):
        t = min(24.0, s / 4.0); q = min(23, int(t)); f = t - q; y = BANK[q][j] * (1 - f) + BANK[q + 1][j] * f if abs(q * 4 + 4 - 70.6) > 4 or not 68 <= s < 72 else BANK[17 if s < 70.6 else 18][j]
        i = at_of(s + 0.01); y = min(y, TOPS[i][2][0][1] + 9 if j else top(s + 0.01, i) + Y0 - 0.1)
        if j and j < 6: y += 0.09 * (rnd('b', round(s, 1), j) - 0.5)
        if s > 96: w = (s - 96) / 7.0; w = w * w * (3 - 2 * w); y = y * (1 - w) + (foot(s) + Y0 + HOLLOW[j][1] - 0.12) * w
        return (U(s), -BEHIND[j] if j else BACK[i] + 0.02, y - Y0)
    for c, d in zip(ss, ss[1:]):
        for j in range(6):
            pts = [(c, j), (d, j), (d, j + 1), (c, j + 1)]
            quad(k, 'wall', [P(*p) for p in pts], [shade(mix(GRASS[int(4 * rnd('gr', round(s, 1), q))], GRASS[0], 0.35), 0.9 + 0.2 * rnd('gk', round(s, 1), q)) for s, q in pts], (0, 0, 1))


STONES = {}
CUTS = [0.25, 20.0, 45.0, 70.6, 97.0, 122.9]


def stretch(k, n):
    s0, s1 = CUTS[n], CUTS[n + 1]; mid = (s0 + s1) / 2
    k.at = (U(mid), (foot(s0) + top(s1 - 0.01)) / 2, -2.0); k.low = -9.0
    ss = [s0 + (s1 - s0) * j / 8 for j in range(9)]
    k.floor = [[(U(a), VF - 0.3, foot(a)), (U(b), VF - 0.3, foot(b)), (U(b), 5, foot(b)), (U(a), 5, foot(a))] for a, b in zip(ss, ss[1:])] + [[(U(a), -2.2, foot(a)), (U(b), -2.2, foot(b)), (U(b), BACK[at_of(a)] + 0.2, foot(b)), (U(a), BACK[at_of(a)] + 0.2, foot(a))] for a, b in zip(ss, ss[1:]) if a > 96]
    for i, (a, b, _) in enumerate(TOPS):
        p, q = max(a, s0), min(b, s1)
        if q - p < 0.1: continue
        mortar(k, i, p, q); cap(k, i, p, q)
    for back in (False, True):
        if back not in STONES: STONES[back] = cells(back)
        for c in STONES[back]:
            if s0 <= c[1] < s1: stone(k, c, back)
    for s, i, j, way in ((9.2, 0, 1, -1), (18.7, 2, 1, 1), (70.6, 3, 2, 1), (83.1, 4, 3, 1)):
        if s0 <= s < s1 and top(s, i) - top(s, j) > 0.3: step(k, s, i, j, way)
    bank(k, s0, s1)
    if n == 0: quad(k, 'mortar', [(U(0.25), BACK[0], foot(0.25) - 0.3), (U(0.25), VF, foot(0.25) - 0.3), (U(0.25), VF - lean(0.25, 1.3), 1.0), (U(0.25), BACK[0], 1.0)], MORTAR, (1, 0, 0))
    if n == 4: upper_end(k)


if __name__ == '__main__': S.main([(f'wall{n}', [f'wall{n}'], lambda k, n=n: stretch(k, n), PIECES) for n in range(5)], 'lm-vanemuise')
