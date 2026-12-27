"""The seaplane harbour in Blender: the hangar of 1917 with its three concrete domes, and what stands round it (Martin, 22 Dec
2026: "start blender revamp also in tallinn ... go over all the POI points and all what has been created by hand previously").

The domes, the vaults round them, the towers, the great steel doors' slant and the terrace are measured on the Land Board's low
laser flights of 2022 and 2023: each dome is round out to 18.2 m from its middle, 36.4 m from the next, and hangs from there to
the four arches of its square; the vaults behind the arches are the same arc. Openings, posts, the doors' pyramids and what is
glass and what concrete come from street photos and the slanted air photos of May 2024. None of them are in the repo.

  <python with bpy> tools/tln/blender/lennusadam.py            # public/data/tln/bake/lennusadam.bin

Frame: u is metres east of the middle dome's middle, v metres south of it, both in the hangar's own axes (a degree off the
map's), heights the map's own. What a car meets stays the map's block and the solids of src/world/tln/lennusadam.js.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from fronts import Front
from mapdata import ground as map_ground
from parts import Kit, dim, mixed, write

parts.hold(0.6)
T, O = -0.01792, (-6114.577, 1331.524)
SN, CS = math.sin(T), math.cos(T)
CONC, CONCD, CONCL, BLOCK, FELT = 0xb0aa9c, 0x8d887d, 0xbdb8ab, 0xb3ac9b, 0x565860
STEEL, STEELD, STEELL, DARK, BLACK = 0x4b525c, 0x33383f, 0x626a75, 0x24272c, 0x1f2125
GLASS, WARM, WOOD, CAP = 0x3d4a5c, 0xe9b98a, 0xa27a5a, 0x7f8b98
FINE = {'ashlar': 0.62, 'boards': 1.0, 'concrete': 1.4}
PITCH, HALF, EDGE = 36.4, 18.2, 25.3                          # from dome to dome, the domes' squares, the walls' faces
BAYS = (-PITCH, 0.0, PITCH)
POSTS = (-12.15, -6.08, 0.0, 6.08, 12.15)

_g = {}
def gr(u, v):
    k = (round(u), round(v))
    if k not in _g: _g[k] = map_ground(O[0] + SN * k[1] + CS * k[0], O[1] + CS * k[1] - SN * k[0])
    return _g[k]


def noise(u, v, k, seed=0):
    """Smooth, 0 to 1, k metres from one swell to the next."""
    u, v = u / k + seed * 17.3, v / k - seed * 9.1; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def table(Q):
    def f(x):
        x = abs(x)
        for (a, ya), (b, yb) in zip(Q, Q[1:]):
            if x <= b: return ya + (yb - ya) * (x - a) / (b - a)
        return Q[-1][1]
    return f


# the dome's height by the distance from its middle (inside its square), and the arch's and the vaults' by the distance from theirs
DOME = table([(0, 24.95), (5.2, 24.8), (6, 24.53), (7, 24.26), (8, 23.97), (9, 23.65), (10, 23.33), (11, 22.95), (12, 22.54), (13, 22.1), (14, 21.62), (15, 21.09), (16, 20.52),
              (17, 19.95), (18.2, 19.42), (19.3, 18.56), (19.9, 18.12), (20.6, 17.62), (21.4, 17.06), (22.2, 16.44), (23.1, 15.78), (24.1, 15.1), (25.1, 14.35), (25.8, 13.75)])
ARCH = table([(0, 19.11), (1.5, 19.06), (3, 18.9), (4.5, 18.73), (6, 18.43), (7.5, 18.07), (9, 17.64), (10.5, 17.13), (12, 16.54), (13.5, 15.88), (15, 15.14), (16.5, 14.3), (17.6, 13.62), (18.2, 13.4)])
# (Martin, 27 Dec 2026: "make them possible to drive into"; the inside is lennusadamin.py's.) Open: the two real ways in from the street, a bay wide each, their
# glass leaves slid aside; and the middle of the museum's glass under the folded west door, whose foot hangs 1.3 m higher than it does for that
SOUTH_WAYS, SOUTH_HEAD, WEST_WAYS, WEST_HEAD = (2, 3), 7.0, (3, 4, 9, 10), 6.25
WEST_GAPS = [(-17.05 + 34.1 / 14 * i, -17.05 + 34.1 / 14 * (i + 2)) for i in (3, 9)]       # (the glass wall's two doors, along v)
EAST_GATE = (-36.4, -17.4, -12.5, 7.3)                          # the gate to the car park, by the architects' plan: its bay, from, to, its head
STEPS = [HALF * math.tan(math.radians(5.625 * k)) for k in range(-8, 9)]          # (the domes' spokes and the vaults' strips meet)


def felt(u, v, y):
    """Roofing felt in sheets: each length a shade of its own, paler where the water has stood."""
    a = noise(u * 0.7, v * 2.4, 3.1, 1); b = noise(u, v, 11, 2)
    low = max(0.0, min(1.0, (14.2 - y) / 1.0))
    return mixed(dim(FELT, 0.86 + 0.16 * a + 0.16 * b), 0x8a8a8c, 0.35 * low * noise(u, v, 2.3, 3))


def conc(col=CONC, a=0.1, foot=None):
    """Bare concrete cast in boards: pale and dark stretches, rain down it; foot: a height it is darker from down."""
    def f(u, v, y):
        t = u + v
        c = dim(col, 1 - a + 2 * a * (0.55 * noise(t, y * 1.5, 4.6, 6) + 0.45 * noise(t * 2.2, y * 0.35, 1.9, 7)))
        return dim(c, 0.72 + 0.28 * min(1, max(0, y - foot) / 1.3) ** 0.7) if foot is not None else c
    return f


hall, fine = Kit(0.0, seed=5, fine=FINE), Kit(0.0, seed=5, fine=FINE)
f3 = lambda u, v, y: (u, v, y)


# ---------------------------------------------------------------- the roof
def smooth_roof():
    """The domes, the pendentives they hang from, the vaults behind the arches: every corner with the shell's own slope."""
    def quad(P, H):
        pts = [(u, v, H(u, v)) for u, v in P]; e = 0.12; N = []
        for u, v in P:
            a, b = (H(u + e, v) - H(u - e, v)) / (2 * e), (H(u, v + e) - H(u, v - e)) / (2 * e); l = math.sqrt(a * a + b * b + 1); N.append((-a / l, -b / l, 1 / l))
        hall._smooth('concrete', pts, N, [parts.soft(felt(*p)) for p in pts])
    for c in BAYS:
        S = lambda u, v, c=c: DOME(math.hypot(u, v - c))
        ang = [math.radians(5.625 * k) for k in range(64)]
        rs = [5.2, 7, 9, 11, 13, 15, 16.6, 18.2]
        for i in range(64):
            a, b = ang[i], ang[(i + 1) % 64]
            edge = lambda q: HALF / max(abs(math.cos(q)), abs(math.sin(q)))
            for r0, r1 in zip(rs, rs[1:]): quad([(r0 * math.cos(a), c + r0 * math.sin(a)), (r1 * math.cos(a), c + r1 * math.sin(a)), (r1 * math.cos(b), c + r1 * math.sin(b)), (r0 * math.cos(b), c + r0 * math.sin(b))], S)
            for t0, t1 in ((0, 0.5), (0.5, 1)):
                q = lambda w, t: (18.2 + (edge(w) - 18.2) * t); P = [(q(a, t0), a), (q(a, t1), a), (q(b, t1), b), (q(b, t0), b)]
                quad([(r * math.cos(w), c + r * math.sin(w)) for r, w in P], S)
        V = lambda u, v, c=c: ARCH(v - c)
        for sg in (-1, 1):
            for x0, x1 in ((HALF, 21.6), (21.6, 24.8)):
                for s0, s1 in zip(STEPS, STEPS[1:]): quad([(sg * x0, c + s0), (sg * x1, c + s0), (sg * x1, c + s1), (sg * x0, c + s1)], V)
    N = lambda u, v: ARCH(u) - 0.06
    for a, b in ((-61.4, -58), (-58, -54.6)):
        for s0, s1 in zip(STEPS, STEPS[1:]): quad([(s0, a), (s1, a), (s1, b), (s0, b)], N)


def rim(P, N, back, at, lift=0.0, h=0.78, col=CONCL):
    """The concrete edge of an arch: P(t, o, y) a point t along it, o out from the wall's face; back: how far in it goes."""
    n = 28; t = [HALF * -0.985 + 2 * HALF * 0.985 * i / n for i in range(n + 1)]
    for a, b in zip(t, t[1:]):
        ya, yb = ARCH(a) + 0.24 + lift, ARCH(b) + 0.24 + lift; c = conc(dim(col, 0.96 + 0.07 * noise(a, at, 2.7, 8)))
        hall.face('concrete', [P(a, 0, ya - h), P(b, 0, yb - h), P(b, 0, yb), P(a, 0, ya)], c, N)
        hall.face('concrete', [P(a, 0, ya), P(b, 0, yb), P(b, -back, yb), P(a, -back, ya)], dim(col, 0.8), (0, 0, 1))
        hall.face('concrete', [P(a, -back, ya), P(b, -back, yb), P(b, -back, yb - 0.3), P(a, -back, ya - 0.3)], dim(CONCD, 0.8), tuple(-q for q in N))
        hall.face('concrete', [P(a, 0, ya - h), P(b, 0, yb - h), P(b, -0.34, yb - h), P(a, -0.34, ya - h)], dim(col, 0.66), (0, 0, -1))


def lunette(P, N, W, y0, glazed, at):
    """What fills an arch over its beam: posts every 6 m; between them panes in steel, or concrete slabs. W: along it."""
    top = lambda t: ARCH(t) + 0.24 - 0.78
    edges = [-17.0, *POSTS, 17.0]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        glass = glazed and 0 < i < 5; n = 4; ts = [a + (b - a) * k / n for k in range(n + 1)]
        for p, q in zip(ts, ts[1:]):
            yp, yq = max(y0, top(p)), max(y0, top(q))
            if yp <= y0 + 0.01 and yq <= y0 + 0.01: continue
            d = 0.42 if glass else 0.3
            Q = [P(p, -d, y0), P(q, -d, y0)] + ([P(q, -d, yq)] if yq > y0 + 0.01 else []) + ([P(p, -d, yp)] if yp > y0 + 0.01 else [])
            m = 0.5 + 0.5 * noise(at + i * 3.7, p, 1.3, 9)
            hall.face('glass' if glass else 'concrete', Q, (lambda u, v, y, m=m: dim(GLASS, 0.7 + 0.5 * m + 0.05 * (y - y0))) if glass else conc(dim(CONC, 0.95), 0.14), N)
        if glass:                                            # the steel between the panes: a thick one in the middle, thin ones, and rails
            mid = (a + b) / 2; hall_bar(P, N, W, mid - 0.13, mid + 0.13, y0, top(mid), -0.42, -0.12, CONCL)
            for lo, hi in ((a + 0.28, mid - 0.13), (mid + 0.13, b - 0.28)):
                for k in range(1, 4): x = lo + (hi - lo) * k / 4; fine.face('metal', [P(x - 0.03, -0.37, y0), P(x + 0.03, -0.37, y0), P(x + 0.03, -0.37, top(x + 0.03)), P(x - 0.03, -0.37, top(x - 0.03))], BLACK, N)
                y = y0 + 0.62
                while y < max(top(lo), top(hi)) - 0.1:
                    l, h = lo, hi
                    while top(l) < y and l < h: l += 0.05
                    while top(h) < y and h > l: h -= 0.05
                    if h - l > 0.2: fine.face('metal', [P(l, -0.36, y - 0.03), P(h, -0.36, y - 0.03), P(h, -0.36, y + 0.03), P(l, -0.36, y + 0.03)], BLACK, N)
                    y += 0.62
    for t in POSTS: hall_bar(P, N, W, t - 0.28, t + 0.28, y0, top(t) + 0.05, -0.42, -0.02, CONCL)


def hall_bar(P, N, W, a, b, y0, y1, o0, o1, col, k=None, part='concrete', caps=''):
    """A post on a wall, a to b along it, o0 to o1 out."""
    k = k or hall; c = conc(col, 0.07) if part == 'concrete' else col; M = tuple(-q for q in W)
    k.face(part, [P(a, o1, y0), P(b, o1, y0), P(b, o1, y1), P(a, o1, y1)], c, N)
    k.face(part, [P(a, o0, y0), P(a, o1, y0), P(a, o1, y1), P(a, o0, y1)], c, M); k.face(part, [P(b, o0, y0), P(b, o1, y0), P(b, o1, y1), P(b, o0, y1)], c, W)
    if 't' in caps: k.face(part, [P(a, o0, y1), P(b, o0, y1), P(b, o1, y1), P(a, o1, y1)], c, (0, 0, 1))
    if 'b' in caps: k.face(part, [P(a, o0, y0), P(b, o0, y0), P(b, o1, y0), P(a, o1, y0)], dim(col, 0.7) if part == 'concrete' else col, (0, 0, -1))


SIDE = {-1: (lambda c: lambda t, o, y: (-EDGE - o, c + t, y)), 1: (lambda c: lambda t, o, y: (EDGE + 0.1 + o, c + t, y))}
END = {-1: lambda t, o, y: (t, -61.95 - o, y), 1: lambda t, o, y: (t, 55.15 + o, y)}

BEAM = 12.3


def east():
    """The side to the car park: bare concrete between pilasters, a rib half way up, the arches' glass over the beam."""
    N, W = (1, 0, 0), (0, 1, 0)
    for c in BAYS:
        P = SIDE[1](c); g = min(gr(29, c + t) for t in (-15, 0, 15))
        col = conc(CONC, 0.13, foot=g)
        gate = EAST_GATE if c == EAST_GATE[0] else None
        for a, b in zip((-17.6, *POSTS), (*POSTS, 17.6)):
            way = gate and a < gate[1] < b
            if way:
                for x0, x1 in ((a, gate[1]), (gate[2], b)): hall.face('concrete', [P(x0, 0, g - 0.5), P(x1, 0, g - 0.5), P(x1, 0, 7.4), P(x0, 0, 7.4)], col, N)
            for x0, x1 in ((a, (a + b) / 2), ((a + b) / 2, b)):
                for y0, y1 in (((7.4, BEAM),) if way else ((g - 0.5, g + 1.3), (g + 1.3, 7.4), (7.4, BEAM))): hall.face('concrete', [P(x0, 0, y0), P(x1, 0, y0), P(x1, 0, y1), P(x0, 0, y1)], col, N)
        for t in POSTS: hall_bar(P, N, W, t - 0.27, t + 0.27, g - 0.5, BEAM, 0, 0.2, CONC)
        hall_bar(P, N, W, -17.6, 17.6, 7.3, 7.58, 0, 0.12, CONC, caps='tb'); [hall_bar(P, N, W, x0, x1, g - 0.5, g + 0.42, 0, 0.13, CONCD, caps='t') for x0, x1 in (((-17.6, gate[1]), (gate[2], 17.6)) if gate else ((-17.6, 17.6),))]
        if gate:                                             # (its deep reveal and its two steel leaves, one folded back on the wall, one stands out by the pier)
            t0, t1, y1 = gate[1:]; hall_bar(P, N, W, t0 - 0.12, t0, g - 0.4, y1, -0.44, 0.09, STEELD, part='metal'); hall_bar(P, N, W, t1, t1 + 0.12, g - 0.4, y1, -0.44, 0.09, STEELD, part='metal')
            hall.face('metal', [P(t0, -0.44, y1), P(t1, -0.44, y1), P(t1, 0.12, y1), P(t0, 0.12, y1)], dim(STEELD, 0.8), (0, 0, -1))
            hall_bar(P, N, W, t1 + 0.12, t1 + 2.5, g + 0.08, y1 - 0.12, 0.22, 0.32, STEEL, part='metal', caps='tb'); [hall_bar(P, N, W, t1 + 0.12, t1 + 2.5, y, y + 0.14, 0.32, 0.38, STEELD, k=fine, part='metal', caps='tb') for y in (g + 0.3, (g + y1) / 2, y1 - 0.4)]
            hall_bar(P, N, W, t0 - 0.12, t0 - 0.02, g + 0.08, y1 - 0.12, 0.1, 2.5, STEEL, part='metal', caps='tb'); hall.face('metal', [P(t0 - 0.12, 2.5, g + 0.08), P(t0 - 0.02, 2.5, g + 0.08), P(t0 - 0.02, 2.5, y1 - 0.12), P(t0 - 0.12, 2.5, y1 - 0.12)], STEELD, N)
        hall_bar(P, N, W, -18, 18, BEAM - 0.28, BEAM + 0.28, -0.42, 0.26, CONCL, caps='tb')
        lunette(P, N, W, BEAM + 0.28, True, c); rim(P, N, 0.62, c)
        for t, w in ((-8.9, 1.2), (3.2, 2.2))[1 if gate else 0:]:               # two steel doors a bay
            hall_bar(P, N, W, t - w / 2 - 0.1, t + w / 2 + 0.1, g, g + 2.45, 0, 0.06, dim(CONCD, 0.9), caps='t'); hall_bar(P, N, W, t - w / 2, t + w / 2, g, g + 2.32, 0.02, 0.09, 0x8e9893, part='metal')
            if w > 2: fine.face('metal', [P(t - 0.02, 0.1, g + 0.05), P(t + 0.02, 0.1, g + 0.05), P(t + 0.02, 0.1, g + 2.28), P(t - 0.02, 0.1, g + 2.28)], DARK, N)
    P = SIDE[1](0)
    for t in (-54.6, -HALF, HALF, 54.6):                     # the piers between the bays, a rain pipe down each
        g = gr(29, t); hall_bar(P, N, W, t - 0.75, t + 0.75, g - 0.5, 13.75, -0.3, 0.3, CONC, caps='t')
        fine.tube('metal', [P(t + 0.05, 0.42, 13.2), P(t + 0.05, 0.42, g + 0.3), P(t + 0.05, 0.62, g + 0.12)], 0.09, BLACK, 7)
        hall_bar(P, N, W, t - 0.2, t + 0.3, 13.0, 13.5, 0.3, 0.62, BLACK, k=fine, part='metal', caps='tb')
        for y in (5.2, 8.0, 10.8): hall_bar(P, N, W, t - 0.1, t + 0.2, y, y + 0.07, 0.3, 0.52, BLACK, k=fine, part='metal')


# ---------------------------------------------------------------- the great doors
def leaf(P, N, a, b, lo, hi, cols, rows, col=STEEL, high=0.13, seam=True):
    """A door's leaf from (o, y) lo up to hi: square steel sheets pressed into pyramids, riveted seams between them."""
    (o0, y0), (o1, y1) = lo, hi; l = math.hypot(o1 - o0, y1 - y0); up = ((o1 - o0) / l, (y1 - y0) / l); out = (up[1], -up[0]) if up[1] > 0 else (-up[1], up[0])
    if out[0] < 0 and up[1] > 0.3: out = tuple(-q for q in out)
    R = lambda t, k, h=0.0: P(t, o0 + (o1 - o0) * k + out[0] * h, y0 + (y1 - y0) * k + out[1] * h)
    nn = tuple(N[i] * out[0] for i in (0, 1)) + (out[1],)
    for i in range(cols):
        t0, t1 = a + (b - a) * i / cols, a + (b - a) * (i + 1) / cols
        for j in range(rows):
            k0, k1 = j / rows, (j + 1) / rows; s = 0.93 + 0.13 * ((i * 7 + j * 13) % 11) / 10 + 0.1 * (noise(t0, j * 1.2 + y0, 5.0, 15) - 0.5); m = R((t0 + t1) / 2, (k0 + k1) / 2, high)
            q = [R(t0, k0), R(t1, k0), R(t1, k1), R(t0, k1)]
            for e in range(4): hall.face('metal', [q[e], q[(e + 1) % 4], m], dim(col, s * (0.92, 1.0, 1.1, 1.0)[e]), nn)
    if not seam: return
    for i in range(cols + 1): t = a + (b - a) * i / cols; fine.face('metal', [R(t - 0.022, 0, 0.012), R(t + 0.022, 0, 0.012), R(t + 0.022, 1, 0.012), R(t - 0.022, 1, 0.012)], STEELD, nn)
    for j in range(rows + 1): k = j / rows; e = 0.022 / l; fine.face('metal', [R(a, k - e, 0.012), R(b, k - e, 0.012), R(b, k + e, 0.012), R(a, k + e, 0.012)], STEELD, nn)
    # (a door for people in it)
    for t in (a + (b - a) * 0.27,):
        w = (b - a) / cols
        if y0 < 4.5: 
            for x in (t, t + 2 * w): fine.face('metal', [R(x - 0.03, 0.02, 0.1), R(x + 0.03, 0.02, 0.1), R(x + 0.03, 0.44, 0.1), R(x - 0.03, 0.44, 0.1)], STEELL, nn)
            fine.face('metal', [R(t, 0.43, 0.1), R(t + 2 * w, 0.43, 0.1), R(t + 2 * w, 0.445, 0.1), R(t, 0.445, 0.1)], STEELL, nn)


def door(P, N, W, a, b, g, open_=False):
    """One of the hangar's doors: a header with its boxes, two leaves that lean out from the wall; open_: folded up, a canopy
    over the glass wall behind it."""
    cols = round((b - a) / 1.16); M = tuple(-q for q in W)
    hall_bar(P, N, W, a - 0.35, b + 0.35, 11.75, 13.25, -0.1, 1.05, STEELD, part='metal', caps='tb')
    for t in (a - 0.6, b + 0.6): hall_bar(P, N, W, t - 0.42, t + 0.42, 12.95, 14.0, 0.1, 1.5, STEELD, part='metal', caps='tb'); hall_bar(P, N, W, t - 0.35, t + 0.35, g - 0.3, 12.95, -0.1, 0.62, STEELD, part='metal')
    for t in ((a + b) / 2,): hall_bar(P, N, W, t - 0.3, t + 0.3, 13.25, 13.6, 0.3, 0.9, STEELD, part='metal', caps='t')
    def cheek(Q, side): hall.face('metal', Q, dim(STEELD, 1.05), M if side < 0 else W)
    if not open_:
        up, lo = ((2.3, 8.0), (0.95, 11.75)), ((1.8, g + 0.06), (0.5, 8.1))
        leaf(P, N, a, b, *up, cols, 3); leaf(P, N, a, b, *lo, cols, 4)
        hall.face('metal', [P(a, 0.4, 8.0), P(b, 0.4, 8.0), P(b, 2.3, 8.0), P(a, 2.3, 8.0)], dim(STEELD, 0.7), (0, 0, -1))
        hall_bar(P, N, W, a, b, 7.82, 8.0, 2.12, 2.34, STEELD, part='metal', caps='b')
        for t, sd in ((a, -1), (b, 1)):
            cheek([P(t, 0, 8.0), P(t, 2.3, 8.0), P(t, 0.95, 11.75), P(t, 0, 11.75)], sd); cheek([P(t, 0, g), P(t, 1.8, g), P(t, 0.5, 8.0), P(t, 0, 8.0)], sd)
        hall_bar(P, N, W, a, b, g - 0.3, g + 0.1, 0, 1.92, STEELD, part='metal', caps='t')
        return
    fold, foot, top = (3.75, 8.75), (0.9, WEST_HEAD + 0.1), (0.95, 11.75)
    leaf(P, N, a, b, fold, top, cols, 3)
    hall_bar(P, N, W, a, b, fold[1] - 0.12, fold[1] + 0.1, fold[0] - 0.05, fold[0] + 0.14, STEELD, part='metal', caps='tb')
    nn = (N[0] * 0.75, N[1] * 0.75, -0.6)
    for i in range(cols):                                    # the lower leaf, seen from under: ribbed sheets
        x0, x1 = a + (b - a) * i / cols, a + (b - a) * (i + 1) / cols; s = 0.9 + 0.16 * ((i * 5) % 7) / 6
        for j in range(4):
            k = lambda q: (fold[0] + (foot[0] - fold[0]) * q, fold[1] + (foot[1] - fold[1]) * q); (p0, h0), (p1, h1) = k(j / 4), k((j + 1) / 4)
            hall.face('metal', [P(x0, p0, h0), P(x1, p0, h0), P(x1, p1, h1), P(x0, p1, h1)], dim(STEELL, s * (1.05 + 0.02 * j)), nn)
        fine.face('metal', [P(x0 - 0.04, fold[0] - 0.06, fold[1] - 0.1), P(x0 + 0.04, fold[0] - 0.06, fold[1] - 0.1), P(x0 + 0.04, foot[0] - 0.01, foot[1] - 0.02), P(x0 - 0.04, foot[0] - 0.01, foot[1] - 0.02)], STEELD, nn)
    for t, sd in ((a, -1), (b, 1)): cheek([P(t, 0, foot[1]), P(t, *foot), P(t, *fold), P(t, *top), P(t, 0, 11.75)], sd)
    hall_bar(P, N, W, a, b, WEST_HEAD - 0.04, WEST_HEAD + 0.18, 0.1, 1.0, STEELD, part='metal', caps='tb')
    # the glass wall under it, the museum's light behind it
    n = 14; w = (b - a) / n
    for i in range(n):
        x0, x1 = a + w * i, a + w * (i + 1); way = i in WEST_WAYS; lit = 0.62 + 0.3 * noise(i * 1.7, 3, 1.4, 17)
        if not way:
            hall.face('lamp', [P(x0, 0.32, g), P(x1, 0.32, g), P(x1, 0.32, 4.4), P(x0, 0.32, 4.4)], lambda u, v, y, q=lit: dim(mixed(WARM, 0x4a3a44, 0.62 if y < 3.5 else 0.42), q), N, True)
            hall.face('lamp', [P(x0, 0.32, 4.4), P(x1, 0.32, 4.4), P(x1, 0.32, WEST_HEAD), P(x0, 0.32, WEST_HEAD)], lambda u, v, y, q=lit: dim(mixed(WARM, 0x5a4450, 0.42 if y < 4.5 else 0.2), q), N, True)
        if i - 1 not in WEST_WAYS or not way: hall_bar(P, N, W, x0 - 0.05, x0 + 0.05, g, WEST_HEAD, 0.32, 0.5, BLACK, part='metal')
    for i in range(n + 1):                                   # (its sill, and the open leaves' frames beside the way)
        if i < n and i not in WEST_WAYS: hall_bar(P, N, W, a + w * i, a + w * (i + 1), g - 0.3, g + 0.1, 0.2, 0.5, BLACK, part='metal', caps='t')
    for e0, e1 in WEST_GAPS:
        hall_bar(P, N, W, e0, e1, WEST_HEAD - 0.16, WEST_HEAD, 0.3, 0.52, BLACK, part='metal', caps='b')
        for x in (e0 - 2.2, e1 + 0.1): hall_bar(P, N, W, x, x + 0.08, g, g + 2.5, 0.5, 0.6, BLACK, k=fine, part='metal'); hall_bar(P, N, W, x + 2.02, x + 2.1, g, g + 2.5, 0.5, 0.6, BLACK, k=fine, part='metal'); hall_bar(P, N, W, x, x + 2.1, g + 2.42, g + 2.5, 0.5, 0.6, BLACK, k=fine, part='metal')


def west():
    N, W = (-1, 0, 0), (0, 1, 0)
    for i, c in enumerate(BAYS):
        P = SIDE[-1](c); g = min(gr(-28, c + t) for t in (-15, 0, 15))
        door(P, N, W, -17.05, 17.05, g, i == 1)
        lunette(P, N, W, 12.0, False, c + 7); rim(P, N, 0.62, c + 7)


def north():
    N, W = (0, -1, 0), (1, 0, 0); P = END[-1]; g = min(gr(t, -65) for t in (-15, 0, 15))
    door(P, N, W, -17.0, 17.0, g)
    lunette(P, N, W, 12.0, False, 90); rim(P, N, 0.62, 90, lift=-0.06)


# ---------------------------------------------------------------- the four towers
def tower(u0, u1, v0, v1, faces, seed):
    """A corner tower: blocks between concrete posts, two windows over each other to the end it looks out of, merlons and a
    rail round its flat roof. faces: which sides show ('n', 's': an end with windows; 'w', 'e': a blind side)."""
    A = {'n': ((u1, v0), (u0, v0)), 's': ((u0, v1), (u1, v1)), 'w': ((u0, v0), (u0, v1)), 'e': ((u1, v1), (u1, v0))}
    for s, (a, b) in A.items():
        if s not in faces: continue
        g = min(gr(a[0] + (b[0] - a[0]) * t + (0, 2)[s == 'e'] - (0, 2)[s == 'w'], a[1] + (b[1] - a[1]) * t + (0, 2)[s == 's'] - (0, 2)[s == 'n']) for t in (0.1, 0.5, 0.9))
        f = Front(hall, a, b, 12.55, g - 0.4, BLOCK, 'ashlar', proud=0.0, yg=lambda q, g=g: g, foot=0.76, seed=seed); L = f.L; f.fine = fine
        if s in 'ns':
            for y in (4.25, 9.1):
                o = f.cut(L / 2, 3.1, y, y + 1.78, None, 0, 0.24, reveal=CONC); f.pane(o, o['s0'], o['s1'], y, y + 1.78, 0.24, lambda u, v, h: dim(GLASS, 0.7 + 0.25 * (h - y)))
                f.bars(o, 0.24, 0.17, STEELD, [(L / 2, 0.09)], [], 0.07, 'metal')
                for i in (1, 2, 4, 5): x = o['s0'] + 3.1 * i / 6; fine.face('metal', [f.P(x - 0.025, -0.19, y), f.P(x + 0.025, -0.19, y), f.P(x + 0.025, -0.19, y + 1.78), f.P(x - 0.025, -0.19, y + 1.78)], STEELD, f.dirs()[0])
                for i in (1, 2): h = y + 1.78 * i / 3; fine.face('metal', [f.P(o['s0'], -0.19, h - 0.025), f.P(o['s1'], -0.19, h - 0.025), f.P(o['s1'], -0.19, h + 0.025), f.P(o['s0'], -0.19, h + 0.025)], STEELD, f.dirs()[0])
                f.box('concrete', o['s0'] - 0.15, o['s1'] + 0.15, 0, 0.1, y - 0.18, y, conc(CONCL, 0.06), 'b')
        f.done(ends='', cap=False)
        for x0, x1 in ((0, 0.95), (L - 0.75, L)): f.box('concrete', x0, x1, 0, 0.16, g - 0.4, 12.55, conc(CONCL, 0.08, foot=g), 'bt')
        f.box('concrete', 0.95, L - 0.75, 0, 0.11, 7.3, 7.92, conc(CONCL, 0.08), '')
        f.box('concrete', 0.95, L - 0.75, 0, 0.09, g - 0.4, g + 0.5, conc(CONCD, 0.08), 'b')
        f.box('concrete', -0.1, L + 0.1, 0, 0.26, 12.1, 12.72, conc(CONCL, 0.08), '')
        for i in range(6): x = 1.5 + (L - 3) * i / 5; f.box('concrete', x - 0.11, x + 0.11, 0, 0.2, 11.8, 12.1, CONC, 't')
        # merlons, and a thin rail through them
        n = 4
        for i in range(n): x = 1.75 + (L - 3.4) * i / (n - 1); f.box('concrete', x - 0.2, x + 0.2, -0.32, 0.06, 12.72, 13.95, conc(CONC, 0.08), 'b')
        fine.tube('metal', [f.P(0.5, -0.12, 13.9), f.P(L - 0.5, -0.12, 13.9)], 0.03, STEELD, 5); fine.tube('metal', [f.P(0.5, -0.12, 13.4), f.P(L - 0.5, -0.12, 13.4)], 0.02, STEELD, 4)
        f.box('concrete', 0, L, -0.4, 0.0, 12.72, 13.2, conc(CONC), 'b')
    # its roof, the taller posts at the corners
    hall.face('concrete', [(u0, v0, 13.15), (u1, v0, 13.15), (u1, v1, 13.15), (u0, v1, 13.15)], felt, (0, 0, 1))
    for u, su in ((u0, -1), (u1, 1)):
        for v, sv in ((v0, -1), (v1, 1)):
            if ('w' if su < 0 else 'e') not in faces and sv != (-1 if 'n' in faces else 1): continue
            x0, x1 = sorted((u + su * 0.2, u - su * 0.95)); z0, z1 = sorted((v + sv * 0.2, v - sv * 0.95))
            hall.box('concrete', x0, x1, z0, z1, 12.5, 14.25, conc(CONCL, 0.08)); hall.box('concrete', x0 - 0.08, x1 + 0.08, z0 - 0.08, z1 + 0.08, 14.25, 14.42, CONCL, '')


# ---------------------------------------------------------------- the lanterns on the domes
def lantern(c, turn):
    """Twelve sides of windows, a cap of sheet metal, and over it the little aeroplane that turns with the wind."""
    n = 12; pt = lambda r, k, y: (r * math.cos(2 * math.pi * (k + 0.5) / n), c + r * math.sin(2 * math.pi * (k + 0.5) / n), y)
    for k in range(n):
        q = 2 * math.pi * (k + 1) / n; N = (math.cos(q), math.sin(q), 0); W = (-N[1], N[0], 0)
        hall.face('concrete', [pt(5.62, k, 24.3), pt(5.62, k + 1, 24.3), pt(5.55, k + 1, 25.15), pt(5.55, k, 25.15)], dim(STEELD, 1.1), N)
        hall.face('glass', [pt(5.4, k, 25.1), pt(5.4, k + 1, 25.1), pt(5.4, k + 1, 26.75), pt(5.4, k, 26.75)], lambda u, v, y: dim(GLASS, 0.9 + 0.2 * (y - 25)), N)
        hall.bar('metal', pt(5.47, k, 25.1), pt(5.47, k, 26.8), 0.24, 0.24, STEELD, 'az')
        A, B = pt(5.44, k, 0), pt(5.44, k + 1, 0); L = lambda t, y: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, y)
        for t in (0.25, 0.5, 0.75): fine.face('metal', [L(t - 0.012, 25.15), L(t + 0.012, 25.15), L(t + 0.012, 26.75), L(t - 0.012, 26.75)], DARK, N)
        for y in (25.62, 26.18): fine.face('metal', [L(0.03, y - 0.025), L(0.97, y - 0.025), L(0.97, y + 0.025), L(0.03, y + 0.025)], DARK, N)
        hall.face('metal', [pt(5.95, k, 26.78), pt(5.95, k + 1, 26.78), pt(5.95, k + 1, 26.98), pt(5.95, k, 26.98)], STEELD, N)
        hall.face('metal', [pt(5.95, k, 26.78), pt(5.95, k + 1, 26.78), pt(5.4, k + 1, 26.78), pt(5.4, k, 26.78)], DARK, (0, 0, -1))
        for h in (0, 1):                                     # (two sheets a side, a standing seam between them)
            m = lambda r, j, y: tuple((pt(r, k, y)[i] * (2 - j) + pt(r, k + 1, y)[i] * j) / 2 for i in range(3))
            hall.face('metal', [m(5.95, h, 26.98), m(5.95, h + 1, 26.98), m(0.3, h + 1, 28.2), m(0.3, h, 28.2)], dim(CAP, 0.93 + 0.1 * ((k * 2 + h) % 3) / 2), (N[0] * 0.2, N[1] * 0.2, 1))
            fine.bar('metal', tuple(x + d for x, d in zip(m(5.95, h, 26.98), (0, 0, 0.02))), tuple(x + d for x, d in zip(m(0.4, h, 28.2), (0, 0, 0.02))), 0.04, 0.07, dim(CAP, 0.85), 'z')
    hall.lathe('metal', 0, c, [(0.42, 28.1), (0.34, 28.5), (0.08, 28.75), (0.055, 30.4)], STEELD, 8)
    # the vane
    a = turn; F, S = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); X = lambda f, s, y: (F[0] * f + S[0] * s, c + F[1] * f + S[1] * s, y); k = hall
    body = [(-1.35, 30.62, 0.05), (-0.5, 30.6, 0.14), (0.45, 30.58, 0.2), (0.95, 30.58, 0.17)]
    k.tube('metal', [X(f, 0, y) for f, y, _ in body], 0.13, 0x3c4048, 7)
    k.lathe('metal', X(0.98, 0, 0)[0], X(0.98, 0, 0)[1], [(0.02, 30.4), (0.2, 30.5), (0.2, 30.68), (0.02, 30.78)], 0x3c4048, 7)
    for y in (30.86,): 
        for s0, s1 in ((-1.55, 0), (0, 1.55)):
            for out, h in ((1, 0.03), (-1, 0)): k.face('metal', [X(0.1, s0, y + h + 0.05 * abs(s0)), X(0.72, s0, y + h + 0.05 * abs(s0)), X(0.72, s1, y + h + 0.05 * abs(s1)), X(0.1, s1, y + h + 0.05 * abs(s1))], 0x8d7a5e, (0, 0, out))
    for out in (1, -1): k.face('metal', [X(-1.45, -0.42, 30.64 + 0.01 * out), X(-1.05, -0.42, 30.64 + 0.01 * out), X(-1.05, 0.42, 30.64 + 0.01 * out), X(-1.45, 0.42, 30.64 + 0.01 * out)], 0x3c4048, (0, 0, out))
    for out in (1, -1): k.face('metal', [X(-1.45, 0.01 * out, 30.6), X(-1.05, 0.01 * out, 30.6), X(-1.2, 0.01 * out, 31.05), X(-1.45, 0.01 * out, 31.05)], 0x3c4048, (S[0] * out, S[1] * out, 0))


# ---------------------------------------------------------------- the town end: the café on its terrace, glass under it
def south():
    N, W = (0, 1, 0), (1, 0, 0); P = END[1]; g = min(gr(t, 65) for t in (-15, 0, 15))
    lunette(P, N, W, BEAM - 0.05, True, 140); rim(P, N, 0.9, 140, col=CONCL)
    hall_bar(P, N, W, -17.6, 17.6, 11.85, BEAM - 0.05, -0.5, 0.12, CONCL, caps='tb')
    edges = [-17.6, *POSTS, 17.6]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):       # the café behind the posts, its lamps lit
        for j in range(4):
            x0, x1 = a + (b - a) * j / 4, a + (b - a) * (j + 1) / 4; q = 0.7 + 0.3 * noise(i * 3 + j, 5, 1.2, 21)
            hall.face('lamp', [P(x0, -0.5, 8.9), P(x1, -0.5, 8.9), P(x1, -0.5, 11.85), P(x0, -0.5, 11.85)], lambda u, v, y, q=q: dim(mixed(WARM, 0x4d3742, 0.66 if y < 10 else 0.3), q), N, True)
            hall_bar(P, N, W, x0 - 0.04, x0 + 0.04, 8.9, 11.85, -0.5, -0.38, BLACK, k=fine, part='metal')
        hall_bar(P, N, W, a, b, 11.1, 11.2, -0.5, -0.4, BLACK, k=fine, part='metal')
    for t in POSTS: hall_bar(P, N, W, t - 0.3, t + 0.3, 8.6, 11.85, -0.5, 0.02, CONCL)
    # the two decks, the step between them with its boxes of plants
    D = lambda v0, v1, y: hall.face('boards', [(-17.9, v0, y), (17.9, v0, y), (17.9, v1, y), (-17.9, v1, y)], lambda u, v, h: dim(WOOD, 0.85 + 0.2 * noise(u, v * 3, 2.1, 22)), (0, 0, 1), uv=[(-17.9, v0), (17.9, v0), (17.9, v1), (-17.9, v1)])
    D(54.7, 58.55, 8.98); D(58.55, 61.0, 8.42)
    hall.face('boards', [(-17.9, 58.55, 8.42), (17.9, 58.55, 8.42), (17.9, 58.55, 8.98), (-17.9, 58.55, 8.98)], dim(WOOD, 0.7), N)
    r = random.Random(4)
    for a, b in ((-17.6, -11), (-7, 7.2), (11, 17.6)):
        hall.box('boards', a, b, 58.6, 59.05, 8.42, 9.1, dim(WOOD, 0.8), 'b')
        for i in range(round((b - a) / 0.42)):
            u = a + 0.25 + i * 0.42 + r.uniform(-0.08, 0.08); h = r.uniform(0.16, 0.4); c = r.choice((0x6f8f5c, 0x7d9a62, 0x5f7f58, 0x8aa066))
            for q in range(5): w = r.uniform(0, 6.28); x, z = math.cos(w) * 0.17, math.sin(w) * 0.14; fine.face('sheet', [(u, 58.82, 9.08), (u + x - z * 0.4, 58.82 + z + x * 0.4, 9.08 + h * 0.6), (u + x * 1.3, 58.82 + z * 1.3, 9.08 + h), (u + x + z * 0.4, 58.82 + z - x * 0.4, 9.08 + h * 0.6)], dim(c, r.uniform(0.8, 1.15)), (0, 0, 1))
            if r.random() < 0.3: fine.box('sheet', u - 0.05, u + 0.05, 58.78, 58.88, 9.08 + h, 9.16 + h, r.choice((0xe9a9c0, 0xf0d489, 0xd6b0e6)))
    for i in range(3): hall.box('boards', -11, -7, 58.6 + i * 0.3, 58.9 + i * 0.3, 8.42, 8.86 - i * 0.14, dim(WOOD, 0.9), 'b')
    # tables and benches, the tall heaters under their round hats
    for u in (-15, -11.8, -5.2, -2, 1.2, 4.4, 8.6, 12, 15.2):
        for v, y in ((59.9, 8.42),):
            x = u + r.uniform(-0.3, 0.3); c = dim(0xc4965f, r.uniform(0.9, 1.08))
            fine.box('wood', x - 0.75, x + 0.75, v - 0.35, v + 0.35, y + 0.7, y + 0.76, c, '')
            for e in (-1, 1): fine.box('wood', x - 0.75, x + 0.75, v + e * 0.62 - 0.13, v + e * 0.62 + 0.13, y + 0.42, y + 0.47, c, ''); fine.box('wood', x + e * 0.6 - 0.04, x + e * 0.6 + 0.04, v - 0.6, v + 0.6, y, y + 0.7, dim(c, 0.8), 'bt')
    for t in POSTS:
        for e in (-0.75, 0.75):
            u, v = t + e, 56.0; fine.lathe('metal', u, v, [(0.24, 8.98), (0.24, 9.5), (0.05, 9.6), (0.05, 10.75), (0.11, 10.8), (0.13, 11.1)], CAP, 8, False); fine.lathe('metal', u, v, [(0.46, 11.12), (0.4, 11.2), (0.05, 11.32)], 0xb9c0c8, 10, False)
    # its edge: three dark bands, a rail, and the glass wall to the street under them
    F = lambda t, o, y: (t, 61.0 + o, y)
    for y0, y1, o in ((7.7, 7.98, 0.95), (7.98, 8.24, 0.72), (8.24, 8.52, 0.46)): hall_bar(F, N, W, -17.9, 17.9, y0, y1, -0.1, o, dim(STEELD, 1.05), part='metal', caps='tb')
    fine.tube('metal', [F(-17.9, 0.05, 9.45), F(17.9, 0.05, 9.45)], 0.045, DARK, 6); fine.tube('metal', [F(-17.9, 0.05, 8.98), F(17.9, 0.05, 8.98)], 0.02, DARK, 4)
    for i in range(19): t = -17.85 + 35.7 * i / 18; fine.bar('metal', F(t, 0.05, 8.5), F(t, 0.05, 9.45), 0.05, 0.05, DARK, 'az')
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a, b = max(a, -17.9), min(b, 17.9); tone = (0x74b3b4, 0x6aa9ae, 0x3a4a62, 0x35445a, 0x3e4f68, 0x3a4a62)[i]
        for j in range(4):
            x0, x1 = a + (b - a) * j / 4, a + (b - a) * (j + 1) / 4; q = 0.86 + 0.24 * noise(i * 5 + j, 2, 1.3, 23)
            low = SOUTH_HEAD if i in SOUTH_WAYS else g
            hall.face('glass', [F(x0, 0.3, low), F(x1, 0.3, low), F(x1, 0.3, 7.7), F(x0, 0.3, 7.7)], lambda u, v, y, q=q: dim(tone, q * (0.8 if y < g + 1 else 1.1)), N)
            hall_bar(F, N, W, x0 - 0.045, x0 + 0.045, low, 7.7, 0.3, 0.42, BLACK, part='metal')
            if i < 2:                                        # (slats behind the first two)
                for s in range(7): y = g + 0.6 + s * 0.58; fine.face('metal', [F(x0 + 0.1, 0.315, y), F(x1 - 0.1, 0.315, y), F(x1 - 0.1, 0.315, y + 0.13), F(x0 + 0.1, 0.315, y + 0.13)], 0xd5e6e2, N)
        hall_bar(F, N, W, a, b, *((SOUTH_HEAD - 0.12, SOUTH_HEAD + 0.04) if i in SOUTH_WAYS else (g + 2.5, g + 2.6)), 0.3, 0.46 if i in SOUTH_WAYS else 0.42, BLACK, k=hall if i in SOUTH_WAYS else fine, part='metal', caps='b')
    for t in POSTS: hall_bar(F, N, W, t - 0.27, t + 0.27, g - 0.4, 7.75, -0.1, 0.72, CONCL)
    for e in (-1, 1):                                        # the towers' inner sides, down to the decks
        hall.face('ashlar', [(e * 18.05, 55.1, 8.3), (e * 18.05, 61.8, 8.3), (e * 18.05, 61.8, 13.15), (e * 18.05, 55.1, 13.15)], lambda u, v, y: dim(BLOCK, 0.88 + 0.14 * noise(v, y, 3, 25)), (-e, 0, 0))
        hall.face('ashlar', [(e * 18.05, 60.9, g - 0.4), (e * 18.05, 61.8, g - 0.4), (e * 18.05, 61.8, 8.3), (e * 18.05, 60.9, 8.3)], BLOCK, (-e, 0, 0))


smooth_roof()
east(); west(); north(); south()
for e in (-1, 1):
    u0, u1 = sorted((e * 18.1, e * 25.3)); side = 'w' if e < 0 else 'e'
    tower(u0, u1, -61.95, -54.75, 'n' + side, 3 + e); tower(u0, u1, 55.05, 61.85, 's' + side, 7 + e)
for c, a in zip(BAYS, (0.35, 0.55, 0.42)): lantern(c, a)
# the little hoods over the roof's drains
for c in BAYS:
    for u, v in ((-21.5, -9), (21.8, 9)):
        y = ARCH(v); hall.box('metal', u - 0.35, u + 0.35, c + v - 0.35, c + v + 0.35, y - 0.3, y + 0.62, dim(FELT, 0.9), 'b')

if __name__ == '__main__':
    for k in (hall, fine):
        for f in k.f: f.part = 'concrete' if f.part == 'plaster' else f.part
    print(len(hall.f), len(fine.f))
    hall.shade(2.0, 36, 0.75); fine.shade(0.4, 14, 0.5, others=[hall])
    write('lennusadam', {'hall': hall, 'hall_fine': fine})
