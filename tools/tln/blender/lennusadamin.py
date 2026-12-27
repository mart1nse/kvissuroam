"""The seaplane harbour's hangar from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive
into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py).
Its outside is lennusadam.py's, which has the ways in open.

What is known of it (the museum's own page on getting about in it, meremuuseum.ee; lennusadam.py's measured shells): one is let in from the south front by two
doors some 5 m apart, the cash desk is in the middle of the lobby, the shop along the outer wall to the left, the lift and the stairs to the right with
the cloakroom in the corner; the ground floor is "under water" with the wreck, the mines, the torpedoes; a footbridge goes through the hall a floor
up, "on the water", from the cafe, which has a terrace; the submarine Lembit (59.5 m), a yellow submarine, a Short 184 on wires, a pool for model ships.
The domes, the vaults, the lanterns, the piers and the doors stand where they do. Made up: the bridge's line and its way down, where in the hall each
thing stands, the walls of the lobby, how high the two ways in are, and the west door's middle, which is open further than its real two panes.

  <python with bpy> tools/tln/blender/lennusadamin.py    # public/data/tln/bake/halls/lennusadam(in).bin, src/world/tln/halls/lennusadam.json

Frame: lennusadam.py's: u metres east, v metres south of the middle dome's middle, heights the map's own."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import lennusadam as LS                                                  # noqa: E402

F, UP, W, N0, N1, S0, S1, S2 = 3.4, 8.9, 24.9, -61.4, -54.7, 44.0, 54.6, 61.05        # floors; the walls inside; the hall's south end, the cafe's glass, the front's
HALF, BAYS, DOME, ARCH, POSTS, BEAM = LS.HALF, LS.BAYS, LS.DOME, LS.ARCH, LS.POSTS, LS.BEAM
RAW, RAWD, SEA, SEA2, TEAL, NIGHT = 0xcdc4b6, 0xa79f93, 0x66798a, 0x5b6d7f, 0x8fc3cc, 0x35465c
UNDER = 0.4                                                              # (how far the shells one sees from inside are under those seen from outside)
OUT = [(-25.4, -62.0), (25.4, -62.0), (25.4, 61.9), (-25.4, 61.9)]
begin('lennusadam', LS.O, (LS.O[0] + LS.CS, LS.O[1] - LS.SN), OUT, F, 13.0, 12.0, 13.2, city='tln'); H.level = True
H.G = []; k = kit('in')
raw = LS.conc(RAW, 0.1); rawd = LS.conc(RAWD, 0.1); wet = LS.conc(RAW, 0.12, foot=F)

# ---------------------------------------------------------------- the shells
rs = [5.2, 8.0, 11.0, 13.6, 16.0, 18.2]
for c in BAYS:
    S = lambda u, v, c=c: DOME(math.hypot(u, v - c)) - UNDER
    ang = [math.radians(11.25 * i) for i in range(33)]; edge = lambda q: HALF / max(abs(math.cos(q)), abs(math.sin(q)))
    for a, b in zip(ang, ang[1:]):
        m = (a + b) / 2; P = lambda r, w: (r * math.cos(w), c + r * math.sin(w), S(r * math.cos(w), c + r * math.sin(w)))
        for r0, r1 in zip(rs, rs[1:]): k.face('lit concrete', [P(r0, a), P(r1, a), P(r1, b), P(r0, b)], raw, (-math.cos(m) * 0.5, -math.sin(m) * 0.5, -1))
        for t0, t1 in ((0, 0.5), (0.5, 1)):
            q = lambda w, t: 18.2 + (edge(w) - 18.2) * t; Q = [P(q(a, t0), a), P(q(a, t1), a), P(q(b, t1), b), P(q(b, t0), b)]
            k.face('lit concrete', Q if t0 or edge(a) > 18.21 and edge(b) > 18.21 else ([Q[1], Q[2], Q[3]] if edge(a) > edge(b) else [Q[0], Q[1], Q[2]]) if max(edge(a), edge(b)) > 18.21 else Q, raw, (-math.cos(m) * 0.6, -math.sin(m) * 0.6, -1))
    V = lambda t: ARCH(t) - UNDER
    for g in (-1, 1):
        for a, b in zip(LS.STEPS[::1], LS.STEPS[1:]):
            for x0, x1 in ((HALF, 21.6), (21.6, W)): k.face('lit concrete', [(g * x0, c + a, V(a)), (g * x1, c + a, V(a)), (g * x1, c + b, V(b)), (g * x0, c + b, V(b))], raw, (0, -(a + b) / 40, -1))
    # the lantern: twelve panes with the evening in them, a dark lid with a ring of lamps under it
    p = lambda r, i, y: (r * math.cos(math.pi * (i + 0.5) / 6), c + r * math.sin(math.pi * (i + 0.5) / 6), y)
    for i in range(12):
        n = (-math.cos(math.pi * (i + 1) / 6), -math.sin(math.pi * (i + 1) / 6), 0)
        k.face('lit concrete', [p(5.3, i, 24.2), p(5.3, i + 1, 24.2), p(5.2, i + 1, 25.15), p(5.2, i, 25.15)], RAWD, n); k.face('lamp', [p(5.2, i, 25.15), p(5.2, i + 1, 25.15), p(5.2, i + 1, 26.7), p(5.2, i, 26.7)], mixed(0xc9cfee, 0xf3cfc4, 0.5 + 0.5 * math.cos(math.pi * i / 6 + 0.6)), n, lit=True)
        k.bar('lit metal', p(5.12, i, 25.1), p(5.12, i, 26.7), 0.16, 0.16, STEEL, 'az'); k.face('lit metal', [p(5.2, i, 26.7), p(5.2, i + 1, 26.7), (0, c, 27.6)], 0x4d5561, (0, 0, -1))
        H.lamps.append((*p(4.4, i, 0)[:2], 24.6, 26))
    for i in range(16):                                                  # (a spotlight a pier's width apart, round the dome's foot)
        a = math.pi * (i + 0.5) / 8; u, v = 16.6 * math.cos(a), c + 16.6 * math.sin(a); y = S(u, v) - 0.7; k.lathe('lit metal', u, v, [(0.13, y - 0.3), (0.13, y + 0.1), (0.03, y + 0.15), (0.03, y + 0.75)], STEEL, 7); k.face('lamp', [(u - 0.1, v - 0.1, y - 0.31), (u + 0.1, v - 0.1, y - 0.31), (u + 0.1, v + 0.1, y - 0.31), (u - 0.1, v + 0.1, y - 0.31)], 0xfff0d4, (0, 0, -1), lit=True); H.lamps.append((u, v, y - 0.4, 24))
Vn = lambda t: ARCH(t) - 0.06 - UNDER
for a, b in zip(LS.STEPS, LS.STEPS[1:]):
    for x0, x1 in ((N0, -58), (-58, -54.6)): k.face('lit concrete', [(a, x0, Vn(a)), (b, x0, Vn(b)), (b, x1, Vn(b)), (a, x1, Vn(a))], raw, (-(a + b) / 40, 0, -1))
# the arches the domes hang between, the eight piers under them, the walls from pier to outer wall
def arch(P, top, half=HALF, deep=0.75, w=0.5, n=14):
    """A rib along an arch: P(t, o, y); top(t) its back."""
    t = [half * (-1 + 2 * i / n) for i in range(n + 1)]
    for a, b in zip(t, t[1:]):
        ya, yb = top(a) + 0.1, top(b) + 0.1
        for o in (-w, w): m = P(0, o, 0); z = P(0, 0, 0); k.face('lit concrete', [P(a, o, ya - deep), P(b, o, yb - deep), P(b, o, yb), P(a, o, ya)], raw, (m[0] - z[0], m[1] - z[1], 0))
        k.face('lit concrete', [P(a, -w, ya - deep), P(b, -w, yb - deep), P(b, w, yb - deep), P(a, w, ya - deep)], rawd, (0, 0, -1))
for v in (-54.6, -HALF, HALF, 54.6): arch(lambda t, o, y, v=v: (t, v + o * (1 if abs(v) < 50 else 0.7), y), lambda t: DOME(math.hypot(t, HALF)) - UNDER)
for g in (-1, 1):
    for c in BAYS: arch(lambda t, o, y, g=g, c=c: (g * HALF + o, c + t, y), lambda t: min(ARCH(t), DOME(math.hypot(HALF, t))) - UNDER)
    for v in (-HALF, HALF):
        k.box('lit concrete', g * HALF - 0.85, g * HALF + 0.85, v - 0.85, v + 0.85, F, 13.3, wet, 'bt'); k.box('lit concrete', g * HALF - 1.05, g * HALF + 1.05, v - 1.05, v + 1.05, F, F + 0.9, rawd, 'b'); post(g * HALF, v, 1.0, 1.0, 12.0)
        a, b = sorted((g * (HALF + 0.85), g * W)); m = a if g > 0 else b; e = b if g > 0 else a
        for o in (-0.35, 0.35): k.face('lit concrete', [(m, v + o, 9.4), (e, v + o, 7.4), (e, v + o, 13.3), (m, v + o, 13.3)], raw, (0, o, 0))
        k.face('lit concrete', [(m, v - 0.35, 9.4), (m, v + 0.35, 9.4), (e, v + 0.35, 7.4), (e, v - 0.35, 7.4)], rawd, (0, 0, -1))
        for y in np.arange(F + 1.2, 11, 2.4): k.box('lamp', g * HALF - 0.87, g * HALF - 0.86, v - 0.3, v + 0.3, y, y + 0.05, 0xbfe9ee, lit=True) if y < F + 2 else None

# ---------------------------------------------------------------- the outer walls
def bay(l, s, top, y0, y1=None, col=wet, part='lit concrete', cuts=(4.6, 8.2, BEAM), k=k, o=0.0):
    """A stretch of a wall under an arch whose middle is s along it: from y0 up to the arch, in the strips of the vault."""
    for a, b in zip(LS.STEPS, LS.STEPS[1:]):
        if s + a < -0.01 or s + b > l.L + 0.01: continue
        ys = [y0] + [y for y in cuts if y > y0 + 0.1]; hi = lambda t: min(y1, top(t)) if y1 else top(t)
        for i, y in enumerate(ys):
            z = ys[i + 1] if i + 1 < len(ys) else None
            if z is None: (k.face(part, [l.P(s + a, o, y), l.P(s + b, o, y), l.P(s + b, o, max(y + 0.01, hi(b))), l.P(s + a, o, max(y + 0.01, hi(a)))], col, l.N) if max(hi(a), hi(b)) > y + 0.02 else None)
            else: k.face(part, [l.P(s + a, o, y), l.P(s + b, o, y), l.P(s + b, o, z), l.P(s + a, o, z)], col, l.N)
def windows(l, s, y0, sky=(0xc7cdee, 0xf0c9c2)):
    """The panes in an arch over its beam, as the evening stands in them, their steel."""
    top = lambda t: ARCH(t) - UNDER - 0.5
    for a, b in zip(POSTS, POSTS[1:]):
        n = 4
        for i in range(n):
            p, q = a + 0.3 + (b - a - 0.6) * i / n, a + 0.3 + (b - a - 0.6) * (i + 1) / n
            k.face('lamp', [l.P(s + p, 0.05, y0), l.P(s + q, 0.05, y0), l.P(s + q, 0.05, top(q)), l.P(s + p, 0.05, top(p))], lambda u, v, y: mixed(sky[1], sky[0], (y - y0) / 6), l.N, lit=True)
            l.block(k, 'lit metal', s + q - 0.04, s + q + 0.04, 0.05, 0.16, y0, min(top(p), top(q)), STEEL, 'tb')
        for y in np.arange(y0 + 1.25, top(min(abs(a), abs(b))) - 0.3, 1.25): x = [t for t in np.arange(a, b, 0.3) if top(t) > y]; l.block(k, 'lit metal', s + x[0], s + x[-1], 0.05, 0.12, y - 0.04, y + 0.04, STEEL, 'az')
    for t in POSTS: l.block(k, 'lit concrete', s + t - 0.3, s + t + 0.3, 0, 0.35, y0, top(t) + 0.3, RAW, 'tb')
arc = lambda t: ARCH(t) - UNDER
E_, W_ = Line((W, N1), (W, S1), (-1, 0)), Line((-W, N1), (-W, S1), (1, 0))
for c in BAYS:
    s = c - N1; bay(E_, s, arc, F); windows(E_, s, BEAM + 0.3); E_.block(k, 'lit concrete', max(0, s - HALF), min(E_.L, s + HALF), 0, 0.4, BEAM - 0.3, BEAM + 0.3, RAW, 'a')
    for t in POSTS: E_.block(k, 'lit concrete', s + t - 0.28, s + t + 0.28, 0, 0.22, F, BEAM - 0.3, wet, 'b')
    # the west side: the great steel doors from behind; the middle one's glass, open in its middle
    bay(W_, s, arc, 11.75, cuts=(13.4,)); W_.block(k, 'lit concrete', max(0, s - HALF), min(W_.L, s + HALF), 0, 0.4, 11.75, 12.4, RAW, 'a')
    a, b = s - 17.05, s + 17.05
    for p, q in ((max(0, s - HALF), a), (b, min(W_.L, s + HALF))): inner(k, W_, p, q, F, 11.75, 'lit concrete', wet, 2)
    n = 14; w = (b - a) / n; y0 = F if c else LS.WEST_HEAD
    for i in range(n):
        p, q = a + w * i, a + w * (i + 1)
        for u, v in zip(*(lambda Y: (Y, Y[1:]))([y for y in (y0, F + 1.4, F + 2.8, 8.0, 9.9, 11.75) if y >= y0])): W_.sheet(k, 'lit metal', p, q, u, v, dim(0x59626e, 0.92 + 0.12 * ((i * 5) % 7) / 6), 0.02)
        W_.block(k, 'lit metal', q - 0.09, q + 0.09, 0.02, 0.24, y0, 11.75, 0x454d58, 'tb') if i < n - 1 else None
    for y in (y0 + 0.1, 8.0, 11.5): W_.block(k, 'lit metal', a, b, 0.02, 0.3, y - 0.12, y + 0.12, 0x454d58, 'az')
    if not c:
        for i in range(n + 1):
            p = a + w * i
            if i <= LS.WEST_WAYS[0] or i > LS.WEST_WAYS[-1]: W_.block(k, 'lit render', p - 0.05, p + 0.05, -0.15, 0.05, F, LS.WEST_HEAD, STEEL, 'tb')
            if i < n and i not in LS.WEST_WAYS: W_.sheet(kit('near'), 'clear', p, p + w, F, LS.WEST_HEAD, 0x5a6f74, -0.1); W_.sheet(k, 'lamp', p, p + w, F, LS.WEST_HEAD, lambda u, v, y: mixed(0xe9b7a8, 0xb7b9dc, (y - F) / 2.9), -0.2, True)
we = [BAYS[1] - 17.05 + 34.1 / 14 * i for i in (LS.WEST_WAYS[0], LS.WEST_WAYS[-1] + 1)]
N_ = Line((-HALF, N0), (HALF, N0), (0, 1)); bay(N_, HALF, Vn, 11.75, cuts=(13.4,))
for i in range(14):
    p, q = 1.15 + 2.436 * i, 1.15 + 2.436 * (i + 1)
    for u, v in ((F, F + 1.4), (F + 1.4, F + 2.8), (F + 2.8, 8.0), (8.0, 9.9), (9.9, 11.75)): N_.sheet(k, 'lit metal', p, q, u, v, dim(0x59626e, 0.92 + 0.12 * ((i * 5) % 7) / 6), 0.02)
    N_.block(k, 'lit metal', q - 0.09, q + 0.09, 0.02, 0.24, F, 11.75, 0x454d58, 'tb') if i < 13 else None
for y in (F + 0.1, 8.0, 11.5): N_.block(k, 'lit metal', 1.15, 35.25, 0.02, 0.3, y - 0.12, y + 0.12, 0x454d58, 'az')
for a, b in ((0, 1.15), (35.25, 36.4)): inner(k, N_, a, b, F, 11.75, 'lit concrete', wet, 2)
for g in (-1, 1):                                                        # the towers' inner sides
    inner(k, Line((g * HALF, N0), (g * HALF, N1), (-g, 0)), 0, N1 - N0, F, 13.4, 'lit concrete', wet, 2.4); inner(k, Line((g * HALF, N1), (g * W, N1), (0, 1)), 0, W - HALF, F, 13.4, 'lit concrete', wet, 2.4)
    both((g * (HALF + 0.1), N0), (g * (HALF + 0.1), N1 - 0.1), (g, 0), 12.6); both((g * (HALF + 0.1), N1 - 0.1), (g * W, N1 - 0.1), (0, 1), 12.6)
    both((g * (HALF + 0.1), S1 + 0.1), (g * (HALF + 0.1), 61.9), (g, 0), 12.6); both((g * (HALF + 0.1), S1 + 0.1), (g * W, S1 + 0.1), (0, 1), 12.6)
    wall((g * (HALF + 0.1), 61.9), (g * 25.4, 61.9), (0, 1), 12.6); wall((g * (HALF + 0.1), -62.0), (g * 25.4, -62.0), (0, -1), 12.6)
wall((W + 0.1, N1), (W + 0.1, S1), (-1, 0), 12.6); wall((25.4, -62), (25.4, 61.9), (1, 0), 12.6); both((-HALF, N0 - 0.2), (HALF, N0 - 0.2), (0, 1), 12.6)
wall((-25.4, -62), (-25.4, we[0]), (-1, 0), 12.6); wall((-25.4, we[1]), (-25.4, 61.9), (-1, 0), 12.6); wall((-25.4, we[0]), (-25.4, we[1]), (-1, 0), 12.6, LS.WEST_HEAD)
wall((-W - 0.1, N1), (-W - 0.1, we[0]), (1, 0), 12.6); wall((-W - 0.1, we[1]), (-W - 0.1, S1), (1, 0), 12.6); wall((-W - 0.1, we[0]), (-W - 0.1, we[1]), (1, 0), 12.6, LS.WEST_HEAD)
for v, o in ((we[0], 1), (we[1], -1)): wall((-26.3, v), (-W, v), (0, o), 12.0); W_.block(k, 'lit render', v - N1 - 0.1, v - N1 + 0.1, -1.3, 0.1, F - 0.4, LS.WEST_HEAD, STEEL, 'b')
k.face('lit metal', [(-26.2, we[0], LS.WEST_HEAD), (-W, we[0], LS.WEST_HEAD), (-W, we[1], LS.WEST_HEAD), (-26.2, we[1], LS.WEST_HEAD)], 0x454d58, (0, 0, -1))

# ---------------------------------------------------------------- floors: the bed of the sea, the way in from the west, the lobby
bed = lambda i, j: dim(mixed(SEA, SEA2, 0.5 + 0.5 * math.sin(i * 0.7) * math.cos(j * 0.45)), 0.95 + 0.08 * LS.noise(i, j, 2.1, 4))
way = R(-27.6, we[0], -20.5, we[1]); gw = land(-27.6, 0); print('west way: ground', round(gw, 2)); WAY = slope((-27.6, 0, gw + 0.01), (-20.5, 0, F), (-20.5, 5, F)); hall(way, None, ceil=None, plane=WAY); tiles(k, 'lit slabs', way.intersection(R(-26.3, -9, 0, 9)), WAY, 1.8, bed, 1)
sill = R(-6.1 + 0.02, S2 - 0.4, 6.06, 64.0); gs = min(land(u, 64.0) for u in (-5, 0, 5)); print('south way: ground', round(gs, 2)); SILL = slope((0, S2 - 0.4, F), (0, 64.0, gs + 0.01), (5, S2 - 0.4, F)); hall(sill, None, ceil=None, plane=SILL); tiles(k, 'lit slabs', sill.intersection(R(-9, 0, 9, 61.9)), SILL, 1.8, 0xb9b3aa, 1)
main = unary_union([R(-W, N1, W, S0), R(-HALF, N0, HALF, N1)]).difference(way); hall(main, 'lit render', bed, None, 1.8)
lobby = unary_union([R(-W, S0, W, S1), R(-HALF + 0.05, S1, HALF - 0.05, S2 - 0.4)]); hall(lobby, 'lit slabs', lambda i, j: 0xb9b3aa if (i + j) % 4 else 0xaea79c, 0xe6dfd4, 1.6, csize=2.4, cy=7.95)
for c in BAYS: H.under.append((R(-HALF, c - HALF, HALF, c + HALF), Round((0, c), (1, 1), [(a, DOME(a) - 1.2) for a in (0, 5, 8, 11, 14, 17, 20, 23, 25.8)])))
H.base = [([(-25.4, -61.9), (25.4, -61.9), (25.4, 61), (-25.4, 61)], F, 13.0)]; H.under, B_ = [], H.under     # (the camera's ceiling: the shells')
H.halls += [dict(poly=p, part=None, col=0, ceil=None, y=y, floor=F, plane=None, size=2, csize=2, way=None, cpart='lit render', zone='a', cam=True) for p, y in B_]

# ---------------------------------------------------------------- the lobby
l = Line((-HALF + 0.05, S2 - 0.4), (HALF - 0.05, S2 - 0.4), (0, -1)); WAYS = [(POSTS[i - 1] + 0.27, POSTS[i] - 0.27) for i in LS.SOUTH_WAYS]; cuts_ = sorted((l.at(*sorted(w)[::1][:1], 0) if False else min(l.at(a, 0), l.at(b, 0)), max(l.at(a, 0), l.at(b, 0))) for a, b in WAYS for w in ((a, b),)); x = 0.0
for a, b in [*cuts_, (l.L, l.L)]:
    n = max(1, round((a - x) / 1.52))
    for i in range(n):
        if a - x < 0.6: continue
        p, q = x + (a - x) * i / n, x + (a - x) * (i + 1) / n; l.sheet(kit('near'), 'clear', p, q, F, 7.95, 0x5a6f74, -0.1); l.sheet(k, 'lamp', p, q, F + 0.1, 7.95, lambda u, v, y: mixed(0xefc0ac, 0xb7bbe0, (y - F) / 4.6), -0.2, True); l.block(k, 'lit render', q - 0.05, q + 0.05, -0.12, 0.04, F, 7.95, STEEL, 'tb')
    if a - x > 0.1: both(l.p(x, -0.6), l.p(a, -0.6), l.n, 12.6)
    if b > a: both(l.p(a, -0.6), l.p(b, -0.6), l.n, 12.6, LS.SOUTH_HEAD); inner(k, l, a, b, LS.SOUTH_HEAD, 7.95, 'lit render', 0x6b7480, 2)
    x = b
for t in POSTS: k.box('lit concrete', t - 0.27, t + 0.27, S2 - 0.75, S2 + 0.05, F, 7.95, wet, 'tb'); post(t, S2 - 0.2, 0.27, 0.6, 12.0)
for g in (-1, 1):
    m = Line((g * (HALF - 0.05), S1), (g * (HALF - 0.05), S2 - 0.4), (-g, 0)); inner(k, m, 0, m.L, F, 7.95, 'lit ashlar' if False else 'lit concrete', wet, 2)
with level(F, 7.95, 7.4):
    Shop([(-9.4, S1 - 0.2), (-9.4, S0 + 0.25), (-24.8, S0 + 0.25), (-24.8, S1 - 0.2)], 'toys', 'MUUSEUMIPOOD', 0x2f4a66, looks=('shop', 'plain', 'wall', 'shop'), size=0.6)
    Shop([(12.6, S0 + 0.25), (12.6, S1 - 0.2), (24.8, S1 - 0.2), (24.8, S0 + 0.25)], 'lockers', 'GARDEROOB', 0x5d8792, looks=('shop', 'shop', 'wall', 'plain'), size=0.6)
    spots(k, R(-9, S0, 9, S1), 2.4, 3.4, 0.16, 7.95); spots(k, R(-18, S1, 18, 60.6), 2.6, 3.4, 0.16, 7.95)
# the lift and the stairs, a tower of glass and concrete through the floor
k.box('lit concrete', 9.2, 12.4, S0 + 1.2, S0 + 4.6, F, UP + 3.0, wet, 'b'); post(10.8, S0 + 2.9, 1.6, 1.7, UP + 3.4)
for y in (F, UP): k.box('lit metal', 9.14, 9.2, S0 + 1.9, S0 + 3.9, y, y + 2.3, 0xb9c0c8, 'be'); k.box('lamp', 9.1, 9.14, S0 + 1.8, S0 + 4.0, y + 2.45, y + 2.6, TEAL, lit=True)
for i in range(16): k.box('lit slabs', 9.3, 12.3, S0 + 5.0 + i * 0.3, S0 + 5.3 + i * 0.3, F, F + 0.17 * (i + 1), 0xb9b3aa, 'b')
post(10.8, S0 + 7.4, 1.55, 2.5, F + 2.4)
# the cash desk
k.box('lit boards', -1.45, 1.45, 48.6, 53.2, F, F + 1.02, 0x54697c, 'b'); k.box('lit render', -1.55, 1.55, 48.5, 53.3, F + 1.02, F + 1.08, 0xf1ede6, ''); post(0, 50.9, 1.5, 2.35, F + 1.3)
for v in (49.4, 50.9, 52.4): k.box('lit render', -1.1, -0.75, v - 0.25, v + 0.25, F + 1.08, F + 1.5, STEEL, 'b'); k.box('lit render', 0.75, 1.1, v - 0.25, v + 0.25, F + 1.08, F + 1.5, STEEL, 'b')
for y, o in ((53.32, 1), (48.48, -1)): k.box('lit paint', -1.6, 1.6, y - 0.05, y + 0.05, 6.2, 7.0, 0x2f4a66); letters(k, Line((-1.6, y + o * 0.06), (1.6, y + o * 0.06), (0, o)), 1.6, 6.38, 'KASSA', 0.42, 0xfff0d0, 0.02, 'lamp', 0, BOLD, True)
for u in (-1.5, 1.5): k.bar('lit render', (u, 53.32, 7.0), (u, 53.32, 7.95), 0.04, 0.04, STEEL, 'az'); k.bar('lit render', (u, 48.48, 7.0), (u, 48.48, 7.95), 0.04, 0.04, STEEL, 'az')
for u, v in ((-15.6, 58.6), (-11.4, 58.6), (11.6, 58.6), (15.6, 58.6)): bench(k, u, v, (1, 0), 2.6, 0x8d6540); post(u, v, 1.3, 0.35, F + 0.8)
for u in (-17.2, 17.2): plant(k, u, 59.6, 1.9, 0.5)
# glass between the lobby and the hall, two ways through
g_ = Line((-W, S0), (W, S0), (0, -1)); GAP = [tuple(sorted((g_.at(a, 0), g_.at(b, 0)))) for a, b in ((-9.0, -1.5), (1.5, 9.0))]
for a, b in ((GAP[0][1], GAP[1][0]),) if GAP[0][1] < GAP[1][0] else ((GAP[1][1], GAP[0][0]),): g_.sheet(kit('near'), 'clear', a, b, F, 7.4, 0x5a6f74); both(g_.p(a), g_.p(b), g_.n, 7.9); [g_.block(k, 'lit render', q - 0.05, q + 0.05, -0.08, 0.08, F, 7.5, STEEL, 'tb') for q in (a, b)]
inner(k, g_, 0, g_.L, 7.4, UP, 'lit render', 0x3f5468, 2.2)
for a, b, t in (GAP[0] + ('LEMBIT 1936',), GAP[1] + ('MERE PÕHI',)): letters(k, g_, (a + b) / 2, 7.75, t, 0.62, 0xd9f4ff, 0.05, 'lamp', 0, BOLD, True)
for a, b in ((0, 12.5), (g_.L - 15.6, g_.L)): inner(k, g_, a, b, F, 7.4, 'lit render', lambda u, v, y: mixed(0x2f4a66, 0x6fa9b8, (y - F) / 4), 2.2); both(g_.p(a), g_.p(b), g_.n, 7.9)

# ---------------------------------------------------------------- a floor up: the cafe over the lobby, the footbridge, its way down
B0, B1, DOWN, END = -6.5, -1.5, -10.0, -45.0                             # the bridge from u to u; where it begins to go down, where it is down
deck([(-W, S0), (W, S0), (W, S1), (-W, S1)], UP, 0.5, 'lit boards', 0xb08a63, 0xe6dfd4)
deck(R(B0, DOWN, B1, S0).exterior.coords[:-1], UP, 0.42, 'lit boards', 0x9a7a5a, 0x8f959b); RAMP = slope((0, DOWN, UP), (0, END, F), (5, DOWN, UP)); deck(R(B0, END, B1, DOWN).exterior.coords[:-1], RAMP, 0.42, 'lit boards', 0x9a7a5a, 0x8f959b)
both_ = [((B0, S0), (B0, DOWN)), ((B1, S0), (B1, DOWN))]
for u, o in ((B0, -1), (B1, 1)):
    railing(Line((u, S0), (u, DOWN), (o, 0)), UP, k, inset_=0.0); shut = -24.0
    railing(Line((u, DOWN), (u, shut), (o, 0)), RAMP, k, inset_=0.0); r_ = Line((u, shut), (u, END + 1.0), (o, 0)); railing(r_, RAMP, k, solid=False, inset_=0.0)
    n = 11
    for i in range(n):                                                   # (its low end is closed: a side of steel down to the floor)
        a, b = r_.L * i / n, r_.L * (i + 1) / n; ya, yb = RAMP(*r_.p(a)), RAMP(*r_.p(b)); k.face('lit render', [r_.P(a, 0, F), r_.P(b, 0, F), r_.P(b, 0, yb), r_.P(a, 0, ya)], lambda u, v, y: mixed(0x35506b, 0x5f9aa8, (y - F) / 3.4), r_.N); both(r_.p(a), r_.p(b), r_.n, max(ya, yb) + 1.1)
        r_.block(k, 'lamp', a + 0.1, b - 0.1, 0.0, 0.03, F + 0.12, F + 0.2, TEAL, 'i', True)
for y in (0,): k.face('lit render', [(B0, shut, F), (B1, shut, F), (B1, shut, RAMP(0, shut) - 0.4), (B0, shut, RAMP(0, shut) - 0.4)], 0x4b7485, (0, 1, 0)); both((B0, shut), (B1, shut), (0, 1), RAMP(0, shut) - 0.7)
for v in (36.0, 26.0, 16.0, 6.0, -4.0, -13.0):
    k.lathe('lit metal', -4.0, v, [(0.3, F), (0.16, F + 0.5), (0.16, 7.6), (0.5, min(8.4, RAMP(0, v) - 0.45 if v < DOWN else 8.4))], 0x454d58, 10, cap=False); post(-4.0, v, 0.28, 0.28, 8.2); k.box('lit metal', B0 + 0.3, B1 - 0.3, v - 0.15, v + 0.15, 8.2, 8.46, 0x454d58)
for u in (B0 + 0.25, B1 - 0.25):
    for v in np.arange(-11, 43, 3.0): k.box('lamp', u - 0.05, u + 0.05, v - 1.2, v + 1.2, 8.44, 8.47, TEAL, lit=True); H.lamps.append((u, v, 8.2, 3.0))
for a, b in ((-W, B0), (B1, W)): railing(Line((a, S0), (b, S0), (0, -1)), UP, k, inset_=0.05)
c_ = Line((-W, S1), (W, S1), (0, -1)); bay(c_, W, lambda t: ARCH(abs(t)) - UNDER if abs(t) < HALF else 13.0, BEAM, cuts=(BEAM + 0.3,)); windows(c_, W, BEAM + 0.3)
both(c_.a, c_.b, c_.n, 12.6, 8.6)
for a, b in ((0, W - HALF), (W + HALF, 2 * W)): inner(k, c_, a, b, UP, 13.3, 'lit concrete', wet, 2.2)
for i in range(15): p, q = W - HALF + 36.4 * i / 15, W - HALF + 36.4 * (i + 1) / 15; c_.sheet(k, 'lamp', p, q, UP + 0.1, 11.7, lambda u, v, y: mixed(0xefc0ac, 0xb7bbe0, (y - UP) / 3), 0.0, True); c_.block(k, 'lit render', q - 0.06, q + 0.06, 0, 0.12, UP, 11.8, STEEL, 'tb')
c_.block(k, 'lit concrete', 0, c_.L, 0, 0.3, 11.7, BEAM + 0.3, RAW, 'a'); c_.block(k, 'lit render', W - HALF, W + HALF, 0, 0.1, UP, UP + 0.12, STEEL, 'az')
wall((W + 0.1, S0), (W + 0.1, S1), (-1, 0), 12.6); wall((-W - 0.1, S0), (-W - 0.1, S1), (1, 0), 12.6)
with level(UP, 12.0, 11.5):                                              # (the cafe's bar and tables; the middle is free to drive over)
    q = Line((23.6, S0 + 0.8), (23.6, S1 - 0.6), (-1, 0)); counter(k, q, 0.4, 8.6, 0x54697c, 0xf1ede6, 1.6, 2.3, 1.08); goods(k, q, 0.6, 8.4, 2.0, UP + 1.14, 0.3, 0.45, SHELVES['food'][2]); block_at(22.6, 49.0, 1.4, 4.6, UP + 1.4, UP - 0.4)
    for i in range(4): q.sheet(k, 'lamp', 0.8 + i * 2.0, 2.6 + i * 2.0, UP + 1.6, UP + 2.6, mixed(0xe0a98c, 0xfff0d8, 0.35 + 0.2 * i), 0.05, True)
    q.block(k, 'lit boards', 0, q.L, -1.1, 0, UP, UP + 3.2, 0x8d6540, 'b')
    for u in (-22.4, -18.8, -15.2): [(cafe(k, u, v, SEATS[int(abs(u + v)) % 6], 3, False), block_at(u, v, 0.8, 0.8, UP + 1.0, UP - 0.4)) for v in (46.4, 52.2)]
    for u in (13.6, 17.2): cafe(k, u, 52.4, SEATS[int(u) % 6], 3, False); block_at(u, 52.4, 0.8, 0.8, UP + 1.0, UP - 0.4)
    for u in (-20, -13, -6, 1, 8, 15, 21): pendant(k, u, 49.4, 12.1, 13.4 if abs(u) > 17 else 15.5, 0.5, 0xfff0d6, 20, 0x35506b)

# ---------------------------------------------------------------- what stands in the hall
# Lembit, the submarine of 1936, on her blocks beside the bridge: 59.5 m
LU, L0, L1 = 5.2, -39.0, 20.5; KEEL, DECK = F + 0.75, 8.75
def hull(t):
    """Half her width, her keel and her deck at t from the bow (0) to the stern (1)."""
    a = min(1, t / 0.22) if t < 0.5 else min(1, (1 - t) / 0.3); w = 3.15 * math.sin(a * math.pi / 2) ** 0.75; return w, KEEL + (1.6 * (1 - a) ** 2 if t < 0.5 else 2.6 * (1 - a) ** 1.6), DECK + (0.75 * (1 - a) if t < 0.5 else -0.7 * (1 - a))
S = []
for i in range(33):
    t = i / 32; w, lo, hi = hull(max(0.004, min(0.996, t))); v = L0 + (L1 - L0) * t; m = (lo + hi) / 2; w = max(0.08, w); d = min(w, 1.0)
    S.append([(LU + d, v, hi), (LU + d + (w - d) * 0.35, v, hi - 0.7), (LU + w, v, m + 0.5), (LU + w * 0.96, v, m - 0.5), (LU + w * 0.62, v, lo + 0.45), (LU + w * 0.18, v, lo), (LU - w * 0.18, v, lo), (LU - w * 0.62, v, lo + 0.45), (LU - w * 0.96, v, m - 0.5), (LU - w, v, m + 0.5), (LU - d - (w - d) * 0.35, v, hi - 0.7), (LU - d, v, hi)])
steel = lambda i, j: dim(0x59646c if i in (0, 1, 9, 10, 11) else 0x4d575f if i in (2, 8) else 0x8d4f48 if i in (3, 4, 5, 6, 7) else 0x59646c, 0.94 + 0.1 * ((j * 7) % 5) / 4); loft(k, 'lit metal', S, steel)
for v in np.arange(L0 + 5, L1 - 3, 5.2): k.box('lit boards', LU - 1.6, LU + 1.6, v - 0.3, v + 0.3, F, KEEL + 0.5, 0x7a5a40, 'b')
for a, b, w, y1, y2 in ((-14.6, -5.6, 1.15, DECK, DECK + 2.7), (-12.6, -8.0, 0.95, DECK + 2.7, DECK + 3.7)):                                                    # (her tower)
    Q = [(LU + w * math.cos(q) * (1.0), (a + b) / 2 + (b - a) / 2 * math.sin(q)) for q in np.arange(0, 6.28, math.pi / 7)]
    for l in sides(Q): inner(k, l, 0, l.L, y1, y2, 'lit metal', 0x626d75, 3, ())
    k.face('lit metal', [(*p, y2) for p in Q[:8]], 0x4d575f, (0, 0, 1)); k.face('lit metal', [(*p, y2) for p in [*Q[7:], Q[0]]], 0x4d575f, (0, 0, 1))
for v, h in ((-10.6, 5.6), (-9.6, 4.4), (-11.8, 3.4)): k.lathe('lit metal', LU, v, [(0.13, DECK + 3.6), (0.1, DECK + 3.7 + h)], 0x8f989e, 7)
k.lathe('lit metal', LU, -20.4, [(0.8, DECK), (0.7, DECK + 0.8), (0.0, DECK + 1.1)], 0x59646c, 10); k.tube('lit metal', [(LU, -20.4, DECK + 0.9), (LU, -23.4, DECK + 1.35)], 0.09, 0x59646c, 7)      # (her gun)
k.bar('lit metal', (LU, L0 + 1.0, DECK + 0.9), (LU, -12.4, DECK + 3.7), 0.04, 0.04, STEEL, 'az'); k.bar('lit metal', (LU, L1 - 2.0, DECK - 0.1), (LU, -7.6, DECK + 3.7), 0.04, 0.04, STEEL, 'az')
for g in (-1, 1):
    for v in np.arange(L0 + 6, L1 - 6, 2.2): k.bar('lit metal', (LU + g * 0.95, v, DECK), (LU + g * 0.95, v, DECK + 0.9), 0.03, 0.03, 0x8f989e, 'az')
    k.bar('lit metal', (LU + g * 0.95, L0 + 6, DECK + 0.9), (LU + g * 0.95, L1 - 6, DECK + 0.9), 0.03, 0.03, 0x8f989e, 'az')
    letters(k, Line((LU + g * 1.17, -14.6), (LU + g * 1.17, -5.6), (g, 0)), 4.5, DECK + 1.1, 'LEMBIT', 0.8, 0xf1ede6, 0.03, 'lamp', 0, BOLD, True)
for a, b, w in ((L0 + 0.4, L0 + 8, 1.6), (L0 + 8, L1 - 11, 2.9), (L1 - 11, L1 - 0.4, 1.7)): post(LU, (a + b) / 2, w, (b - a) / 2, DECK + 0.3)
k.box('lit boards', B1, LU - 1.0, -4.6, -3.2, UP - 0.12, UP, 0x9a7a5a); [k.bar('lit metal', (B1, v, UP + 1.0), (LU - 1.0, v, UP + 1.0), 0.05, 0.05, STEEL, 'az') for v in (-4.6, -3.2)]      # (the gangway to her hatch)
for i in range(3): q = LU + (i - 1) * 1.2; k.lathe('lit metal', LU + (0.55 if i % 2 else -0.55), L1 - 0.7, [(0.05, F + 2.2), (0.62, F + 2.22), (0.62, F + 2.3), (0.05, F + 2.32)], 0xb08d4a, 10) if i < 2 else None
# the Short 184 on its wires over the west side: a biplane on floats, of linen and wood
AU, AV, AY = -12.6, -2.0, 13.2; LINEN, SPRUCE = 0xdccba2, 0x9a7350
wing = lambda u0, u1, v0, v1, y, t=0.14: (k.box('lit render', u0, u1, v0, v1, y, y + t, LINEN), k.box('lit wood', u0, u1, v0 - 0.05, v0 + 0.05, y, y + t + 0.02, SPRUCE))
wing(AU - 9.6, AU + 9.6, AV - 3.0, AV - 1.1, AY + 1.7); wing(AU - 9.0, AU + 9.0, AV - 2.7, AV - 0.8, AY - 0.3)
for g in (-1, 1):
    for q in (1.0, 3.8, 6.4, 8.6):
        for v in (-2.6, -1.3): k.bar('lit wood', (AU + g * q, AV + v, AY - 0.2), (AU + g * q, AV + v, AY + 1.75), 0.07, 0.07, SPRUCE, 'az')
        k.bar('lit metal', (AU + g * q, AV - 2, AY - 0.2), (AU + g * min(8.6, q + 2.6), AV - 2, AY + 1.7), 0.025, 0.025, STEEL, 'az')
    loft(k, 'lit wood', [[(AU + g * 1.5 + a * w, AV + v, AY - 2.6 + b * h + z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, w, h, z in ((-5.6, 0.1, 0.1, 0.35), (-4.6, 0.42, 0.3, 0.05), (-0.6, 0.45, 0.32, 0), (0.7, 0.3, 0.14, 0.12))], 0xc9b083)
    for v in (-3.6, -1.0): k.bar('lit wood', (AU + g * 1.5, AV + v, AY - 2.4), (AU + g * 0.5, AV + v, AY - 0.3), 0.07, 0.07, SPRUCE, 'az')
loft(k, 'lit render', [[(AU + a * w, AV + v, AY + 0.45 + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, w, h in ((-5.0, 0.4, 0.45), (-3.6, 0.52, 0.62), (0.6, 0.5, 0.6), (4.6, 0.3, 0.4), (7.0, 0.1, 0.2))], lambda i, j: LINEN if j else 0x6d6a66)
k.box('lit render', AU - 2.4, AU + 2.4, AV + 6.0, AV + 7.3, AY + 0.55, AY + 0.65, LINEN); k.box('lit render', AU - 0.05, AU + 0.05, AV + 6.2, AV + 7.7, AY + 0.4, AY + 2.1, LINEN); k.box('lit wood', AU - 1.6, AU + 1.6, AV - 5.18, AV - 5.08, AY + 0.4, AY + 0.62, 0x7a4f35)
for x, v in ((-6, -2), (6, -2), (0, 5.5)): k.bar('lit metal', (AU + x, AV + v, AY + (1.8 if v < 0 else 0.8)), (AU + x * 0.7, AV + v, DOME(math.hypot(AU + x * 0.7, AV + v)) - UNDER), 0.025, 0.025, STEEL, 'az')
for g in (-1, 1): letters(k, Line((AU + g * 0.53, AV - 1.0), (AU + g * 0.4, AV + 4.0), (g, 0)), 2.6, AY + 0.15, '184', 0.6, 0x35506b, 0.05, 'paint', 0, BOLD, False)
# the wreck of Maasilinn on a bed of sand under low light: ribs and planks of the 1550s
MU, MV = -21.0, 23.5
hall_ = R(MU - 3.3, MV - 9.0, MU + 3.3, MV + 9.0); tiles(k, 'lit render', hall_, F + 0.16, 1.5, lambda i, j: dim(0xc9b394, 0.94 + 0.08 * ((i * 3 + j) % 4) / 3), 1)
for l in sides(list(hall_.exterior.coords[:-1])): l.block(k, 'lit render', 0, l.L, -0.12, 0.12, F, F + 0.45, 0x35506b, 'b'); l.sheet(k, 'lamp', 0.1, l.L - 0.1, F + 0.32, F + 0.38, TEAL, 0.14, True)
post(MU, MV, 3.3, 9.0, F + 1.1)
for i in range(17):
    t = (i - 8) / 8.5; w = 2.5 * (1 - abs(t) ** 2.4); v = MV + t * 7.9; P = [(MU + 0.5 + w * math.sin(a), v, F + 0.4 + 1.75 * (1 - math.cos(a)) * (0.9 + 0.35 * abs(t))) for a in np.linspace(-1.45, 0.75 + 0.15 * math.sin(i * 2), 7)]
    for p, q in zip(P, P[1:]): k.bar('lit wood', p, q, 0.17, 0.2, dim(0x6b4f3a, 0.9 + 0.2 * rnd.random()), 'az')
for a in (-1.3, -1.02, -0.75, -0.48, -0.2, 0.05, 0.3):
    for i in range(8): t0, t1 = -1 + i * 0.25, -1 + (i + 1) * 0.25; f = lambda t: (MU + 0.5 + 2.55 * (1 - abs(t * 0.94) ** 2.4) * math.sin(a), MV + t * 7.6, F + 0.36 + 1.75 * (1 - math.cos(a)) * (0.9 + 0.35 * abs(t))); k.bar('lit wood', f(t0), f(t1), 0.3, 0.07, dim(0x7a5a40, 0.85 + 0.25 * rnd.random()), 'az') if rnd.random() < 0.85 else None
# mines on their stands along the east side, torpedoes in racks, a yellow submarine, buoys, a naval gun
def mine(u, v, r=0.55, col=0x454a50):
    k.lathe('lit metal', u, v, [(0.62, F), (0.62, F + 0.25), (0.2, F + 0.3), (0.2, F + 0.75)], 0x6b4a42, 10); ball(k, u, v, F + 0.7 + r, r, col, 12, 7, 'lit metal'); post(u, v, 0.6, 0.6, F + 2)
    for a, e in ((0.3, 0.5), (1.9, 0.6), (3.4, 0.45), (5.0, 0.55), (1.0, 1.1), (4.2, 1.15)): d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); k.bar('lit metal', (u + d[0] * r, v + d[1] * r, F + 0.7 + r + d[2] * r), (u + d[0] * (r + 0.2), v + d[1] * (r + 0.2), F + 0.7 + r + d[2] * (r + 0.2)), 0.07, 0.07, 0x9a8a5c, '')
for i, v in enumerate((-14.6, -12.4, -10.2, -8.0, 8.4, 10.6, 12.8)): mine(23.2 - 0.5 * (i % 2), v, 0.5 + 0.08 * (i % 3), (0x454a50, 0x6d3f3a, 0x4d5a52)[i % 3])
def torpedo(u, v, y, l=7.0, r=0.27, col=0x8f989e): loft(k, 'lit metal', [[(u + r * q * math.cos(a), v + t * l, y + r * q * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 4)] for t, q in ((-0.5, 0.1), (-0.48, 0.6), (-0.44, 1), (0.3, 1), (0.46, 0.4), (0.5, 0.12))], lambda i, j: col if j > 1 else 0xb9704a); k.box('lit metal', u - 0.03, u + 0.03, v + l * 0.4, v + l * 0.49, y - 0.4, y + 0.4, 0xb08d4a); k.box('lit metal', u - 0.4, u + 0.4, v + l * 0.4, v + l * 0.49, y - 0.03, y + 0.03, 0xb08d4a)
for u, y in ((22.2, F + 0.75), (23.4, F + 0.75), (22.8, F + 1.6)): torpedo(u, -1.0 + 1.2, y)
for v in (-1.8, 2.0): k.box('lit boards', 21.7, 23.9, v - 0.12, v + 0.12, F, F + 0.45, 0x7a5a40, 'b')
post(22.8, 0.2, 1.3, 3.7, F + 2.0)
Y = [[(22.2 + 1.15 * q * math.cos(a), -30 + t * 6.4, F + 1.75 + 1.05 * q * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 5)] for t, q in ((-0.5, 0.25), (-0.44, 0.7), (-0.3, 1), (0.2, 1), (0.4, 0.6), (0.5, 0.15))]; loft(k, 'lit paint', Y, 0xe8bf3a)
k.lathe('lit paint', 22.2, -30.6, [(0.6, F + 2.6), (0.6, F + 3.4), (0.0, F + 3.6)], 0xe8bf3a, 12); k.lathe('lit metal', 22.2, -30.6, [(0.06, F + 3.5), (0.05, F + 4.4)], STEEL, 6)
for g in (-1, 1):
    for t in (-31.6, -30, -28.4): L_ = Line((22.2 + g * 1.17, t - 0.4), (22.2 + g * 1.17, t + 0.4), (g, 0)); k.face('lamp', [L_.P(0.4 + 0.24 * math.cos(a), 0.0, F + 1.9 + 0.24 * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 4)], 0xbfe9ee, L_.N, lit=True)
for t in (-32, -28): k.box('lit boards', 21.2, 23.2, t - 0.2, t + 0.2, F, F + 0.85, 0x7a5a40, 'b')
post(22.2, -30, 1.3, 3.3, F + 2.8)
for u, v, c1, h in ((-22.0, -31.0, 0xb8463a, 4.6), (-22.6, -27.0, 0x4f8f6a, 4.2), (-21.6, -39.5, 0xe0b84e, 4.8), (22.4, 33.0, 0xb8463a, 4.4)):
    k.lathe('lit paint', u, v, [(1.0, F + 0.3), (1.05, F + 1.3), (0.5, F + 1.6), (0.2, F + h - 0.9), (0.0, F + h - 0.8)], c1, 12); k.box('lit render', u - 0.2, u + 0.2, v - 0.2, v + 0.2, F + h - 0.8, F + h - 0.3, 0xf1ede6); k.box('lamp', u - 0.12, u + 0.12, v - 0.12, v + 0.12, F + h - 0.3, F + h, 0xffe2a8, lit=True); k.lathe('lit boards', u, v, [(1.2, F), (1.2, F + 0.3)], 0x7a5a40, 12); post(u, v, 1.0, 1.0, F + 2.4)
def gun(u, v, a):
    d = (math.cos(a), math.sin(a)); k.lathe('lit metal', u, v, [(1.0, F), (0.95, F + 0.3), (0.5, F + 0.7), (0.45, F + 1.3), (0.0, F + 1.3)], 0x59646c, 14); k.bar('lit metal', (u - d[0] * 1.3, v - d[1] * 1.3, F + 1.45), (u + d[0] * 0.7, v + d[1] * 0.7, F + 1.7), 0.42, 0.42, 0x626d75); k.tube('lit metal', [(u + d[0] * 0.6, v + d[1] * 0.6, F + 1.68), (u + d[0] * 3.8, v + d[1] * 3.8, F + 2.1)], 0.13, 0x59646c, 8); post(u, v, 1.1, 1.1, F + 2.2); post(u + d[0] * 2.3, v + d[1] * 2.3, 1.6, 0.25, F + 2.2, d)
gun(-22.2, -47.0, 0.95); gun(21.9, -46.5, 2.2); gun(-21.8, 11.2, -0.9)
# a pool for the model ships
PO = R(0.9, 24.6, 8.3, 34.4)
for l in sides(list(PO.exterior.coords[:-1])): l.block(k, 'lit render', -0.3, l.L + 0.3, 0, 0.3, F, F + 0.72, 0x35506b, 'b'); l.sheet(k, 'lamp', 0, l.L, F + 0.1, F + 0.18, TEAL, 0.31, True); Line(l.a, l.b, l.I[:2]).sheet(k, 'lit render', 0, l.L, F + 0.2, F + 0.72, 0x9ad3da)
tiles(k, 'lit render', PO, F + 0.3, 2.0, 0x8fc9d2, 1); k.face('pool', [(*p, F + 0.55) for p in PO.exterior.coords[:-1]], 0xffffff, (0, 0, 1), uv=[(p[0] / 4, p[1] / 4) for p in PO.exterior.coords[:-1]]); post(4.6, 29.5, 4.0, 5.2, F + 1.0)
for u, v, a, c1 in ((2.6, 27.0, 0.4, 0xb8463a), (5.8, 28.6, 2.2, 0x2f4a66), (3.8, 31.8, 4.0, 0xf1ede6), (6.6, 32.6, 5.2, 0xe0b84e)):
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda x, y, z: (u + d[0] * x + n[0] * y, v + d[1] * x + n[1] * y, F + 0.55 + z); loft(k, 'lit paint', [[q(x, -w, 0.22), q(x, w, 0.22), q(x, w * 0.6, -0.05), q(x, -w * 0.6, -0.05)] for x, w in ((-0.6, 0.12), (-0.3, 0.17), (0.3, 0.16), (0.65, 0.02))], c1); k.bar('lit wood', q(0, 0, 0.2), q(0, 0, 1.3), 0.03, 0.03, 0x7a5a40, 'az')
    for g in (1, -1): k.face('lit render', [q(-0.05, 0, 1.25), q(-0.05, 0, 0.35), q(-0.6, 0.08, 0.35)], 0xf6f2ea, (n[0] * g, n[1] * g, 0)); k.face('lit render', [q(0.05, 0, 1.15), q(0.05, 0, 0.35), q(0.5, 0.05, 0.35)], 0xf6f2ea, (n[0] * g, n[1] * g, 0))
# tanks with the sea's own light, cases with models; small sailing boats and an ice yacht on wires
for (a, b, o) in (((-W + 0.05, 34.4), (-W + 0.05, 43.4), 1), ((W - 0.05, -52.0), (W - 0.05, -40.0), -1), ((W - 0.05, 15.6 + 4), (W - 0.05, 30.6), -1)):
    l = Line(a, b, (o, 0)); l.block(k, 'lit render', 0, l.L, 0, 1.1, F, F + 0.7, 0x35506b, 'b'); l.block(k, 'lit render', 0, l.L, 0, 1.1, F + 2.9, F + 3.2, 0x35506b, ''); n = max(2, round(l.L / 3.0)); both(l.p(0, 1.1), l.p(l.L, 1.1), l.n, F + 3.2)
    for s in (0, l.L): both(l.p(s), l.p(s, 1.1), l.d, F + 3.2)
    for i in range(n):
        p, q = l.L * i / n, l.L * (i + 1) / n; l.sheet(k, 'lamp', p, q, F + 0.7, F + 2.9, lambda u, v, y: mixed(0x2f6f8f, 0x8fd9e0, (y - F - 0.7) / 2.2), 0.35, True); l.block(k, 'lit render', q - 0.06, q + 0.06, 0.3, 1.1, F + 0.7, F + 2.9, STEEL, 'tb'); H.lamps.append((*l.p((p + q) / 2, 1.6), F + 2.0, 1.6))
        for j in range(5): s, y = p + 0.3 + (q - p - 0.6) * rnd.random(), F + 1.0 + 1.6 * rnd.random(); z = 0.16 + 0.12 * rnd.random(); l_ = lambda x, h: l.P(s + x, 0.5 + 0.1 * j, y + h); k.face('lit render', [l_(-z, 0), l_(0, -z * 0.45), l_(z, 0), l_(0, z * 0.45)], (0xf0c08c, 0xd9d6e2, 0xe58f7a)[j % 3], l.N); k.face('lit render', [l_(z * 0.8, 0), l_(z * 1.5, -z * 0.4), l_(z * 1.5, z * 0.4)], (0xf0c08c, 0xd9d6e2, 0xe58f7a)[j % 3], l.N)
    l.block(k, 'lit render', l.L - 0.06, l.L, 0, 1.1, F + 0.7, F + 2.9, STEEL, 'tb'); l.block(k, 'lit render', 0, 0.06, 0, 1.1, F + 0.7, F + 2.9, STEEL, 'tb')
def boat(u, v, y, a, l=4.6, col=0xf1ede6, sail=True):
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda x, o, z: (u + d[0] * x + n[0] * o, v + d[1] * x + n[1] * o, y + z)
    loft(k, 'lit wood', [[q(x * l, -w, 0.45 + z), q(x * l, w, 0.45 + z), q(x * l, w * 0.75, 0.05 + z * 0.6), q(x * l, 0, -0.08 + z), q(x * l, -w * 0.75, 0.05 + z * 0.6)] for x, w, z in ((-0.5, 0.5, 0.05), (-0.2, 0.78, 0), (0.15, 0.7, 0.02), (0.38, 0.34, 0.12), (0.5, 0.03, 0.25))], col); k.bar('lit wood', q(0.5, 0, 0.3), q(0.4, 0, l * 1.05), 0.07, 0.07, 0x9a7350, 'az')
    if sail: [k.face('lit render', [q(0.35, 0, l * 1.0), q(0.4, 0, 0.8), q(-l * 0.48, 0.25, 0.8)], 0xf6efe0, (n[0] * g, n[1] * g, 0)) for g in (1, -1)]
    for x in (-0.3, 0.3): p = q(x * l, 0, 0.45); k.bar('lit metal', p, (p[0], p[1], min(DOME(math.hypot(p[0], p[1] - min(BAYS, key=lambda c: abs(c - p[1])))), 24) - UNDER if abs(p[0]) < HALF else 13), 0.02, 0.02, STEEL, 'az')
boat(12.6, -14.0, 10.2, 1.9, 5.0, 0x5d8792); boat(13.4, 9.5, 11.0, 1.2, 4.4, 0xf1ede6); boat(12.0, 33.5, 10.6, 2.3, 4.6, 0xb8704a); boat(-13.5, -33.0, 10.8, 1.3, 5.2, 0xc9a25e); boat(-14.0, 27.0, 11.2, 1.8, 4.2, 0xe0b84e); boat(10.5, -46.0, 10.6, 0.5, 4.8, 0x8d4f48)
# lines of the sea's light along the foot of the walls, lamps over the lanes
for l in (E_, W_): [l.block(k, 'lamp', s, s + 2.2, 0.24, 0.3, F + 0.06, F + 0.14, TEAL, 'i', True) for s in np.arange(1, l.L - 11, 3.0) if not (l is W_ and we[0] - 2.4 < s + N1 < we[1])]
for u in (-13.5, 13.5):
    for v in np.arange(-50, 42, 11.5): H.lamps.append((u, v, 9.2, 13)); k.lathe('lit metal', u, v, [(0.32, 9.3), (0.24, 9.6), (0.05, 9.75)], STEEL, 9); k.face('lamp', [(u + 0.27 * math.cos(t), v + 0.27 * math.sin(t), 9.32) for t in np.arange(0, 6.2, math.pi / 3)], 0xfff0d4, (0, 0, -1), lit=True); k.bar('lit metal', (u, v, 9.7), (u, v, DOME(math.hypot(u, v - min(BAYS, key=lambda c: abs(c - v)))) - UNDER), 0.025, 0.025, STEEL, 'az')

# from afar: a lit sheet in each way in, till the hall itself is there
far = kit('far')
for a, b in WAYS: Line((a, 60.9), (b, 60.9), (0, 1)).sheet(far, 'lamp', 0, abs(b - a), F - 0.1, LS.SOUTH_HEAD, lambda u, v, y: dim(mixed(LS.WARM, 0x4d3742, 0.35 if y < 5 else 0.55), 0.8), 0, True)
Line((-25.7, we[0]), (-25.7, we[1]), (-1, 0)).sheet(far, 'lamp', 0, we[1] - we[0], F - 0.5, LS.WEST_HEAD, lambda u, v, y: dim(mixed(LS.WARM, 0x4a3a44, 0.62 if y < 3.5 else 0.42), 0.8), 0, True)

# ---------------------------------------------------------------- the roofs a car can land on: the shells themselves
for c in BAYS:
    H.roofs.append(dict(p=[(-HALF, c - HALF), (HALF, c - HALF), (HALF, c + HALF), (-HALF, c + HALF)], y=Round((0, c), (1, 1), [(0, 27.9), (5.9, 27.0), (5.95, 24.6), (8, 23.97), (11, 22.95), (14, 21.62), (17, 19.95), (18.2, 19.42), (19.9, 18.12), (22.2, 16.44), (25.8, 13.75)])))
    for g in (-1, 1): a, b = sorted((g * HALF, g * 25.3)); H.roofs.append(dict(p=[(a, c - HALF), (b, c - HALF), (b, c + HALF), (a, c + HALF)], y=Round((0, c), (0, 1), [(t, ARCH(t)) for t in (0, 3, 6, 9, 12, 15, 18.2)])))
H.roofs.append(dict(p=[(-HALF, -61.9), (HALF, -61.9), (HALF, -54.6), (-HALF, -54.6)], y=Round((0, 0), (1, 0), [(t, ARCH(t) - 0.06) for t in (0, 3, 6, 9, 12, 15, 18.2)])))
for g in (-1, 1):
    for v0, v1 in ((-61.95, -54.75), (55.05, 61.85)): a, b = sorted((g * 18.1, g * 25.3)); H.roofs.append(dict(p=[(a, v0), (b, v0), (b, v1), (a, v1)], y=13.15))
H.roofs += [dict(p=[(-HALF, 54.6), (HALF, 54.6), (HALF, 58.55), (-HALF, 58.55)], y=8.98), dict(p=[(-HALF, 58.55), (HALF, 58.55), (HALF, 61.6), (-HALF, 61.6)], y=8.42)]
H.hide = Polygon(OUT).buffer(0.5, join_style=2)
H.dig = [(Polygon([(-25.2, -61.8), (25.2, -61.8), (25.2, 61.6), (-25.2, 61.6)]), F - 0.25)]
if __name__ == '__main__': finish(ground=3.0, zones={'a': (0, 0, 12, 68)}, free=unary_union([Polygon(OUT).buffer(0.4, join_style=2), R(-27.6, we[0] + 0.3, -20, we[1] - 0.3)]))
