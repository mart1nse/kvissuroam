"""The seaplane harbour's hangar from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive
into. try to locate the exact door locations and if possible floor plan etc.", then "would you be able to do a realism update to all the insides"), over the
kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py). Its outside is lennusadam.py's, which has the ways in open; its painted picture lennuart.py's.

After the architects' own plans, section and photographs of the museum (KOKO's, as published; looked at, none of them in the repository) and the museum's page on
getting about in it. From the plans, to about half a metre: the four piers' walls, the gate in the north-east corner, the glass wall's doors to the sea,
the lobby (two doors, the pillars, the desk, the lift, the stairs' block, the cloakrooms), the submarine Lembit, the row of torpedoes and mines beside
her, the five islands of cases, the wreck, the gallery along the east wall and what stands under it, the footbridge's line a floor up with its V legs, the
arched bridge beside its north lane, the biplane over it, the boats on their stands, the cafe with its kitchen in the middle. From the photographs: the
raw domes with their pale streaks, the dark blue polished floor with a chart's depth lines, violet light at the cases' feet, black steel, brown boards.
Made up: the bridge is 4.6 m wide where it is 3 and comes down by a ramp where a stair does; the arch is lower; the doors' widths; what each case shows.

  <python with bpy> tools/tln/blender/lennusadamin.py    # public/data/tln/bake/halls/lennusadam(in).bin, src/world/tln/halls/lennusadam.json

Frame: lennusadam.py's: u metres east, v metres south of the middle dome's middle, heights the map's own."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import lennusadam as LS                                                  # noqa: E402
import lennuart as pic                                                   # noqa: E402

F, UP, W, N0, N1, S0, S1, S2 = 3.4, 8.9, 24.9, -61.4, -54.7, 44.0, 54.6, 61.05        # floors; the walls inside; the hall's south end, the cafe's glass, the front's
HALF, BAYS, DOME, ARCH, POSTS, BEAM = LS.HALF, LS.BAYS, LS.DOME, LS.ARCH, LS.POSTS, LS.BEAM
WG, EG, EH = LS.WEST_GAPS, (LS.EAST_GATE[0] + LS.EAST_GATE[1], LS.EAST_GATE[0] + LS.EAST_GATE[2]), LS.EAST_GATE[3]      # (along v: the glass wall's two doors, the gate)
RAW, RAWD, BLACK, BROWN, VIOLET, PALE = 0x918f8b, 0x6d6b69, 0x24262b, 0x4a3226, 0x9a5cf0, 0xc3beb5
UNDER = 0.4                                                              # (how far the shells one sees from inside are under those seen from outside)
OUT = [(-25.4, -62.0), (25.4, -62.0), (25.4, 61.9), (-25.4, 61.9)]
begin('lennusadam', LS.O, (LS.O[0] + LS.CS, LS.O[1] - LS.SN), OUT, F, 13.0, 12.0, 13.2, city='tln'); H.level = True
H.G = []; k = kit('in'); art('lennusadam'); Z = pic.R; parts.hold(0.12)
raw = LS.conc(RAW, 0.14); rawd = LS.conc(RAWD, 0.1); wet = LS.conc(RAW, 0.14, foot=F)

# ---------------------------------------------------------------- the shells
rs = [5.2, 8.0, 11.0, 13.6, 16.0, 18.2]
def streak(r, a):
    """Where a place on a dome is in the painted piece of its streaks: a quarter of the dome wide, every other quarter turned over."""
    q = a / (math.pi / 2); i = min(3, int(MID[0] / (math.pi / 2))); x = q - i; z = Z['dome']; return ((z[0] + z[2] * (1 - x if i % 2 else x)) / 1024, (z[1] + z[3] * (r - 5.2) / 13) / 1024)
MID = [0.0]
for c in BAYS:
    S = lambda u, v, c=c: DOME(math.hypot(u, v - c)) - UNDER
    ang = [math.radians(11.25 * i) for i in range(33)]; edge = lambda q: HALF / max(abs(math.cos(q)), abs(math.sin(q)))
    for a, b in zip(ang, ang[1:]):
        m = MID[0] = (a + b) / 2; P = lambda r, w: (r * math.cos(w), c + r * math.sin(w), S(r * math.cos(w), c + r * math.sin(w)))
        for r0, r1 in zip(rs, rs[1:]): k.face(PART[0], [P(r0, a), P(r1, a), P(r1, b), P(r0, b)], parts.PAINT, (-math.cos(m) * 0.5, -math.sin(m) * 0.5, -1), uv=[streak(r0, a), streak(r1, a), streak(r1, b), streak(r0, b)])
        for t0, t1 in ((0, 0.5), (0.5, 1)):
            q = lambda w, t: 18.2 + (edge(w) - 18.2) * t; Q = [P(q(a, t0), a), P(q(a, t1), a), P(q(b, t1), b), P(q(b, t0), b)]
            for f in ((0, 1, 2), (0, 2, 3)): k.face('lit concrete', [Q[j] for j in f], raw, (-math.cos(m) * 0.6, -math.sin(m) * 0.6, -1))      # (in three corners each: they are bent, and a bent piece's light is worked out on a flat sheet, behind the shell at one end)
    V = lambda t: ARCH(t) - UNDER
    for g in (-1, 1):
        for a, b in zip(LS.STEPS[::1], LS.STEPS[1:]):
            for x0, x1 in ((HALF, 21.6), (21.6, W)): k.face('lit concrete', [(g * x0, c + a, V(a)), (g * x1, c + a, V(a)), (g * x1, c + b, V(b)), (g * x0, c + b, V(b))], raw, (0, -(a + b) / 40, -1))
    # the lantern: twelve panes with the evening in them, a dark lid with a ring of lamps under it
    p = lambda r, i, y: (r * math.cos(math.pi * (i + 0.5) / 6), c + r * math.sin(math.pi * (i + 0.5) / 6), y)
    for i in range(12):
        n = (-math.cos(math.pi * (i + 1) / 6), -math.sin(math.pi * (i + 1) / 6), 0)
        k.face('lit concrete', [p(5.3, i, 24.2), p(5.3, i + 1, 24.2), p(5.2, i + 1, 25.15), p(5.2, i, 25.15)], RAWD, n); k.face('lamp', [p(5.2, i, 25.15), p(5.2, i + 1, 25.15), p(5.2, i + 1, 26.7), p(5.2, i, 26.7)], mixed(0xe4e6f4, 0xf3e2dc, 0.5 + 0.5 * math.cos(math.pi * i / 6 + 0.6)), n, lit=True)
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
        for y in np.arange(F + 1.2, 11, 2.4): k.box('lamp', g * HALF - 0.87, g * HALF - 0.86, v - 0.3, v + 0.3, y, y + 0.05, 0xb58cf5, lit=True) if y < F + 2 else None

# ---------------------------------------------------------------- the outer walls
def bay(l, s, top, y0, y1=None, col=wet, part='lit concrete', cuts=(4.6, 8.2, BEAM), k=k, o=0.0, gate=None):
    """A stretch of a wall under an arch whose middle is s along it: from y0 up to the arch, in the strips of the vault. gate: a way through it (from, to, head)."""
    for a, b in zip(LS.STEPS, LS.STEPS[1:]):
        if s + a < -0.01 or s + b > l.L + 0.01: continue
        a, b = s + a, s + b; ys = [y0] + [y for y in cuts if y > y0 + 0.1]; hi = lambda t: min(y1, top(t - s)) if y1 else top(t - s)
        if gate and a < gate[1] and b > gate[0]:
            for p, q in ((a, gate[0]), (gate[1], b)): [l.sheet(k, part, p, q, x0, x1, col, o) for x0, x1 in ((y0, cuts[0]), (cuts[0], gate[2]))] if q - p > 0.02 else None
            ys = [gate[2]] + [y for y in cuts if y > gate[2] + 0.1]
        for i, y in enumerate(ys):
            z = ys[i + 1] if i + 1 < len(ys) else None
            if z is None: (k.face(part, [l.P(a, o, y), l.P(b, o, y), l.P(b, o, max(y + 0.01, hi(b))), l.P(a, o, max(y + 0.01, hi(a)))], col, l.N) if max(hi(a), hi(b)) > y + 0.02 else None)
            else: l.sheet(k, part, a, b, y, z, col, o)
def windows(l, s, y0, sky=(0x8f97c4, 0xd09a94)):
    """The panes in an arch over its beam, as the evening stands in them, their steel."""
    top = lambda t: ARCH(t) - UNDER - 0.5
    for a, b in zip(POSTS, POSTS[1:]):
        n = 4
        for i in range(n):
            p, q = a + 0.3 + (b - a - 0.6) * i / n, a + 0.3 + (b - a - 0.6) * (i + 1) / n
            k.face('lamp', [l.P(s + p, 0.05, y0), l.P(s + q, 0.05, y0), l.P(s + q, 0.05, top(q)), l.P(s + p, 0.05, top(p))], lambda u, v, y: mixed(sky[1], sky[0], (y - y0) / 6), l.N, lit=True)
            l.block(k, 'lit metal', s + q - 0.04, s + q + 0.04, 0.05, 0.16, y0, min(top(p), top(q)), BLACK, 'tb')
        for y in np.arange(y0 + 1.25, top(min(abs(a), abs(b))) - 0.3, 1.25): x = [t for t in np.arange(a, b, 0.3) if top(t) > y]; l.block(k, 'lit metal', s + x[0], s + x[-1], 0.05, 0.12, y - 0.04, y + 0.04, BLACK, 'az')
    for t in POSTS: l.block(k, 'lit concrete', s + t - 0.3, s + t + 0.3, 0, 0.35, y0, top(t) + 0.3, RAW, 'tb')
arc = lambda t: ARCH(t) - UNDER
E_, W_ = Line((W, N1), (W, S1), (-1, 0)), Line((-W, N1), (-W, S1), (1, 0)); eg, wg = (EG[0] - N1, EG[1] - N1, EH), [(a - N1, b - N1) for a, b in WG]
for c in BAYS:
    s = c - N1; bay(E_, s, arc, F, gate=eg if c < 0 else None); windows(E_, s, BEAM + 0.3); E_.block(k, 'lit concrete', max(0, s - HALF), min(E_.L, s + HALF), 0, 0.4, BEAM - 0.3, BEAM + 0.3, RAW, 'a')
    for t in POSTS: E_.block(k, 'lit concrete', s + t - 0.28, s + t + 0.28, 0, 0.22, F, BEAM - 0.3, wet, 'b')
    # the west side: the great steel doors from behind; the middle one's glass, its two doors open
    bay(W_, s, arc, 11.75, cuts=(13.4,)); W_.block(k, 'lit concrete', max(0, s - HALF), min(W_.L, s + HALF), 0, 0.4, 11.75, 12.4, RAW, 'a')
    a, b = s - 17.05, s + 17.05
    for p, q in ((max(0, s - HALF), a), (b, min(W_.L, s + HALF))): inner(k, W_, p, q, F, 11.75, 'lit concrete', wet, 2)
    n = 14; w = (b - a) / n; y0 = F if c else LS.WEST_HEAD
    for i in range(n):
        p, q = a + w * i, a + w * (i + 1)
        for u, v in zip(*(lambda Y: (Y, Y[1:]))([y for y in (y0, F + 1.4, F + 2.8, 8.0, 9.9, 11.75) if y >= y0])): W_.sheet(k, 'lit metal', p, q, u, v, dim(0x4a515b, 0.92 + 0.12 * ((i * 5) % 7) / 6), 0.02)
        W_.block(k, 'lit metal', q - 0.09, q + 0.09, 0.02, 0.24, y0, 11.75, 0x34393f, 'tb') if i < n - 1 else None
    for y in (y0 + 0.1, 8.0, 11.5): W_.block(k, 'lit metal', a, b, 0.02, 0.3, y - 0.12, y + 0.12, 0x34393f, 'az')
    if not c:
        for i in range(n + 1):
            p = a + w * i
            if not (i in LS.WEST_WAYS and i - 1 in LS.WEST_WAYS): W_.block(k, 'lit render', p - 0.05, p + 0.05, -0.15, 0.05, F, LS.WEST_HEAD, BLACK, 'tb')
            if i < n and i not in LS.WEST_WAYS: W_.sheet(kit('near'), 'clear', p, p + w, F, LS.WEST_HEAD, 0x5a6f74, -0.1); W_.sheet(k, 'lamp', p, p + w, F, LS.WEST_HEAD, lambda u, v, y: mixed(0xcf958a, 0x8f93c2, (y - F) / 2.9), -0.2, True)
N_ = Line((-HALF, N0), (HALF, N0), (0, 1)); bay(N_, HALF, Vn, 11.75, cuts=(13.4,))
for i in range(14):
    p, q = 1.15 + 2.436 * i, 1.15 + 2.436 * (i + 1)
    for u, v in ((F, F + 1.4), (F + 1.4, F + 2.8), (F + 2.8, 8.0), (8.0, 9.9), (9.9, 11.75)): N_.sheet(k, 'lit metal', p, q, u, v, dim(0x4a515b, 0.92 + 0.12 * ((i * 5) % 7) / 6), 0.02)
    N_.block(k, 'lit metal', q - 0.09, q + 0.09, 0.02, 0.24, F, 11.75, 0x34393f, 'tb') if i < 13 else None
for y in (F + 0.1, 8.0, 11.5): N_.block(k, 'lit metal', 1.15, 35.25, 0.02, 0.3, y - 0.12, y + 0.12, 0x34393f, 'az')
for a, b in ((0, 1.15), (35.25, 36.4)): inner(k, N_, a, b, F, 11.75, 'lit concrete', wet, 2)
for g in (-1, 1):                                                        # the towers' inner sides
    inner(k, Line((g * HALF, N0), (g * HALF, N1), (-g, 0)), 0, N1 - N0, F, 13.4, 'lit concrete', wet, 2.4); inner(k, Line((g * HALF, N1), (g * W, N1), (0, 1)), 0, W - HALF, F, 13.4, 'lit concrete', wet, 2.4)
    both((g * (HALF + 0.1), N0), (g * (HALF + 0.1), N1 - 0.1), (g, 0), 12.6); both((g * (HALF + 0.1), N1 - 0.1), (g * W, N1 - 0.1), (0, 1), 12.6)
    both((g * (HALF + 0.1), S1 + 0.1), (g * (HALF + 0.1), 61.9), (g, 0), 12.6); both((g * (HALF + 0.1), S1 + 0.1), (g * W, S1 + 0.1), (0, 1), 12.6)
    wall((g * (HALF + 0.1), 61.9), (g * 25.4, 61.9), (0, 1), 12.6); wall((g * (HALF + 0.1), -62.0), (g * 25.4, -62.0), (0, -1), 12.6)
both((-HALF, N0 - 0.2), (HALF, N0 - 0.2), (0, 1), 12.6)
def holed(u, n, gaps, v0, v1, head):
    """A long wall a car meets, open at the ways through it under their head."""
    for a, b in gaps: wall((u, v0), (u, a), n, 12.6); wall((u, a), (u, b), n, 12.6, head); v0 = b
    wall((u, v0), (u, v1), n, 12.6)
holed(-25.4, (-1, 0), WG, -62, 61.9, LS.WEST_HEAD); holed(-W - 0.1, (1, 0), WG, N1, S1, LS.WEST_HEAD); holed(25.4, (1, 0), [EG], -62, 61.9, EH); holed(W + 0.1, (-1, 0), [EG], N1, S1, EH)
for a, b in WG:
    for v, o in ((a, 1), (b, -1)): wall((-26.3, v), (-W, v), (0, o), 12.0); W_.block(k, 'lit render', v - N1 - 0.1, v - N1 + 0.1, -1.3, 0.1, F - 0.4, LS.WEST_HEAD, BLACK, 'b')
    k.face('lit metal', [(-26.2, a, LS.WEST_HEAD), (-W, a, LS.WEST_HEAD), (-W, b, LS.WEST_HEAD), (-26.2, b, LS.WEST_HEAD)], 0x34393f, (0, 0, -1))
for v, o in ((EG[0], 1), (EG[1], -1)): wall((W, v), (25.4, v), (0, o), 12.0); E_.block(k, 'lit render', v - N1 - 0.06, v - N1 + 0.06, -0.05, 0.1, F - 0.3, EH, BLACK, 'b')
E_.block(k, 'lit render', eg[0] - 0.06, eg[1] + 0.06, 0, 0.12, EH, EH + 0.16, BLACK, 'i'); both((25.5, EG[0] - 0.07), (27.9, EG[0] - 0.07), (0, 1), EH)       # (its leaf that stands out by the pier)

# ---------------------------------------------------------------- floors: the sea's bed as a chart has it, the ways in, the lobby
ISLES = {                                                                # the raised islands of cases, their outlines by the plan
    'a': [(4, -59.4), (2.2, -57), (-1, -56.2), (-4, -57.6), (-7, -57), (-6.2, -55.2), (-2.4, -54.4), (1.8, -54.8), (4.6, -57)],
    'b': [(-1.8, -44.4), (-6.5, -43.8), (-7.4, -40.6), (-4.6, -38.2), (-3.6, -34), (-5, -29.4), (-6.8, -24), (-9.4, -22.6), (-10.4, -27), (-8.8, -31.6), (-10.2, -36), (-7.8, -37.4), (-9.6, -41.6), (-7.6, -45.6), (-3, -46)],
    'd': [(-4.4, -18.6), (-3.8, -14), (-5.6, -10.4), (-4.2, -6.4), (-6.6, -5), (-8.2, -8.6), (-7.4, -12), (-9.8, -13.4), (-9.2, -17.4)],
    'e': [(-4.3, 1.2), (-5.6, 5.2), (-4.6, 9.4), (-6.8, 15.6), (-9.2, 14.8), (-8, 10.6), (-10.6, 7.4), (-9.6, 2.6), (-7, 0.6)],
    'f': [(-24.4, -50.6), (-21, -49.6), (-19.6, -45), (-20.6, -40.8), (-19.8, -36.6), (-21.4, -31.6), (-24.4, -31)]}
glow = [Polygon(p) for p in ISLES.values()]
def bed(u, v, y):
    """The blue floor's tint: violet where the cases' feet light it, darker under the bridge's lanes' ends and by the walls."""
    d = min(g.distance(Point(u, v)) for g in glow); n = LS.noise(u, v, 7.0, 3)
    return mixed(mixed(0xc9c4e6, 0xffffff, n), 0xf0a8ff, 0.85 * max(0.0, 1 - d / 3.6))
def sea(poly, plane=F, col=bed, borders=()):
    """The floor over a shape of straight sides: the picture's 8 m of sea bed over and over, cut where the light changes."""
    f = flat(plane); u0, v0, u1, v1 = poly.bounds; cut = lambda a, b, i: sorted({round(x, 3) for x in [a, b, *[1.6 * j for j in range(math.ceil(a / 1.6), math.floor(b / 1.6) + 1)], *[p[i] for p in poly.exterior.coords], *[p[i] for h in poly.interiors for p in h.coords]]})
    U, V = cut(u0, u1, 0), cut(v0, v1, 1); r = Z['sea']; q = lambda u, v, mu, mv: ((r[0] + r[2] * min(1, max(0, (u - mu) / 8))) / 1024, (r[1] + r[3] * min(1, max(0, (v - mv) / 8))) / 1024)
    for a, b in zip(U, U[1:]):
        for c, d in zip(V, V[1:]):
            if b - a < 0.01 or d - c < 0.01 or not poly.contains(Point((a + b) / 2, (c + d) / 2)): continue
            mu, mv = math.floor((a + b) / 16) * 8, math.floor((c + d) / 16) * 8; P = [(a, c), (b, c), (b, d), (a, d)]; k.face(PART[0], [(*p, f(*p)) for p in P], col, (0, 0, 1), uv=[q(*p, mu, mv) for p in P])
WAYS_ = []
for a, b in WG: m = (a + b) / 2; g = land(-27.6, m); print('west way: ground', round(g, 2)); WAYS_.append((R(-27.6, a, -20.5, b), slope((-27.6, m, g + 0.01), (-20.5, m, F), (-20.5, m + 1, F)), -26.3))
m = sum(EG) / 2; g = land(27.6, m); print('east gate: ground', round(g, 2)); WAYS_.append((R(20.4, EG[0], 27.6, EG[1]), slope((27.6, m, g + 0.01), (20.4, m, F), (20.4, m + 1, F)), 25.35))
for p, f, u in WAYS_: hall(p, None, ceil=None, plane=f); sea(p.intersection(R(u, -99, 20.4, 99) if u < 0 else R(20.4, -99, u, 99)), f)
sill = R(-6.1 + 0.02, S2 - 0.4, 6.06, 64.0); gs = min(land(u, 64.0) for u in (-5, 0, 5)); print('south way: ground', round(gs, 2)); SILL = slope((0, S2 - 0.4, F), (0, 64.0, gs + 0.01), (5, S2 - 0.4, F)); hall(sill, None, ceil=None, plane=SILL); tiles(k, 'lit slabs', sill.intersection(R(-9, 0, 9, 61.9)), SILL, 1.8, PALE, 1)
main = unary_union([R(-W, N1, W, S0), R(-HALF, N0, HALF, N1)]).difference(unary_union([p for p, _, _ in WAYS_])); hall(main, None, ceil=None); sea(main)
lobby = unary_union([R(-W, S0, W, S1), R(-HALF + 0.05, S1, HALF - 0.05, S2 - 0.4)]); hall(lobby, 'lit slabs', lambda i, j: PALE if (i + j) % 4 else 0xb7b1a7, 0xdedad2, 1.6, csize=2.4, cy=7.95)
for c in BAYS: H.under.append((R(-HALF, c - HALF, HALF, c + HALF), Round((0, c), (1, 1), [(a, DOME(a) - 1.2) for a in (0, 5, 8, 11, 14, 17, 20, 23, 25.8)])))
H.base = [([(-25.4, -61.9), (25.4, -61.9), (25.4, 61), (-25.4, 61)], F, 13.0)]; H.under, B_ = [], H.under     # (the camera's ceiling: the shells')
H.halls += [dict(poly=p, part=None, col=0, ceil=None, y=y, floor=F, plane=None, size=2, csize=2, way=None, cpart='lit render', zone='a', cam=True) for p, y in B_]
# the chart's depth lines and its figures, painted on the floor
open_ = main.buffer(-0.4).difference(unary_union([g.buffer(0.3) for g in glow]))
def onfloor(text, u, v, h, a, col, y=F + 0.02):
    V, T, _ = glyphs(text, h, BOLD); c, s = math.cos(a), math.sin(a)
    if open_.contains(Point(u, v)): [k.face('lit render', [(u + x * c - z * s, v - (x * s + z * c), y) for x, z in (V[i] for i in t)], col, (0, 0, 1)) for t in T]
rl = np.random.default_rng(7)
for i, (cu, cv, r, col, t) in enumerate(((-8, -49, 5.5, 0xd9dce6, '14'), (13.6, -30, 6.5, 0xe0c455, '32'), (-15, -14, 7, 0xd9dce6, '27'), (-15.5, 11, 5, 0xe0c455, '9'), (12, 28, 8, 0xd9dce6, '18'), (-4, 30, 9, 0xe0c455, '32'), (19.4, -51, 4.5, 0xd9dce6, '7'), (14, 4, 7.5, 0xd9dce6, '21'), (-14, 38, 6, 0xd9dce6, '11'))):
    w = [(rl.uniform(0.05, 0.22) / j, rl.uniform(0, 6.28), j) for j in (2, 3, 5)]
    for z in (1.0, 0.72, 0.4)[:3 if r > 6 else 2]:
        q = lambda a, o: (lambda x: (cu + (x + o) * math.cos(a), cv + 1.5 * (x + o) * math.sin(a), F + 0.015))(r * z * (1 + sum(m * math.sin(j * a + p) for m, p, j in w))); n = round(9 * r * z)
        for j in range(n):
            if col == 0xe0c455 and z < 1 and j % 3 == 2: continue       # (the inner ones broken)
            a, b = 6.2832 * j / n, 6.2832 * (j + 1) / n; Q = [q(a, -0.05), q(b, -0.05), q(b, 0.05), q(a, 0.05)]
            if all(open_.contains(Point(p[0], p[1])) for p in Q): k.face('lit render', Q, col, (0, 0, 1))
        a = 1.1 + i * 0.7 + z; p = q(a, -1.0); onfloor(t if z == 1 else str(int(t) + round(9 * z)), p[0], p[1], 0.9 if z == 1 else 0.55, a, col)

# ---------------------------------------------------------------- the lobby
C0 = 7.95
def solid_room(u0, v0, u1, v1, top=C0, part='lit concrete', col=raw, size=2.0, way=True):
    """A block of rooms one goes round: its outer sides, a dark foot, what a car meets."""
    for l in sides([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]): inner(k, l, 0, l.L, F, top, part, col, size); l.block(k, 'lit render', 0, l.L, 0, 0.03, F, F + 0.14, BLACK, 'azbi')
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, top)
l = Line((-HALF + 0.05, S2 - 0.4), (HALF - 0.05, S2 - 0.4), (0, -1)); WAYS = [(POSTS[i - 1] + 0.27, POSTS[i] - 0.27) for i in LS.SOUTH_WAYS]; x = 0.0
for a, b in [*sorted(tuple(sorted((l.at(a, 0), l.at(b, 0)))) for a, b in WAYS), (l.L, l.L)]:
    n = max(1, round((a - x) / 1.52))
    for i in range(n):
        if a - x < 0.6: continue
        p, q = x + (a - x) * i / n, x + (a - x) * (i + 1) / n; l.sheet(kit('near'), 'clear', p, q, F, C0, 0x5a6f74, -0.1); l.sheet(k, 'lamp', p, q, F + 0.1, C0, lambda u, v, y: mixed(0xdba698, 0x979cc9, (y - F) / 4.6), -0.2, True); l.block(k, 'lit render', q - 0.05, q + 0.05, -0.12, 0.04, F, C0, BLACK, 'tb')
    if a - x > 0.1: both(l.p(x, -0.6), l.p(a, -0.6), l.n, 12.6)
    if b > a: both(l.p(a, -0.6), l.p(b, -0.6), l.n, 12.6, LS.SOUTH_HEAD); inner(k, l, a, b, LS.SOUTH_HEAD, C0, 'lit render', 0x4d545d, 2)
    x = b
for t in POSTS: k.box('lit concrete', t - 0.27, t + 0.27, S2 - 0.75, S2 + 0.05, F, C0, wet, 'tb'); post(t, S2 - 0.2, 0.27, 0.6, 12.0)
for g in (-1, 1): m = Line((g * (HALF - 0.05), S1), (g * (HALF - 0.05), S2 - 0.4), (-g, 0)); inner(k, m, 0, m.L, F, C0, 'lit concrete', wet, 2)
for u in (12.2, 6.1, 0.1, -6.0, -12.0): k.box('lit concrete', u - 0.3, u + 0.3, 54.0, 54.6, F, C0, wet, 'tb'); post(u, 54.3, 0.32, 0.32, C0)
solid_room(-23.2, 44.05, -6.0, 51.4); solid_room(13.5, 44.05, W - 0.02, 51.5); solid_room(3.8, 47.9, 6.8, 51.4, UP + 3.3, 'lit render', 0x33373d)       # (the cloakrooms, the stairs, the lift up to the cafe)
h_ = Line((-W, S0), (W, S0), (0, -1)); inner(k, h_, 0, 1.75, F, C0, 'lit concrete', raw, 2); both((-W, S0), (-23.2, S0), (0, -1), C0); inner(k, h_, 0, h_.L, C0 - 0.4, UP, 'lit render', 0x2c2f34, 2.2)
w_ = Line((-23.2, 51.42), (-6.0, 51.42), (0, 1)); e_ = Line((13.5, 51.52), (W, 51.52), (0, 1)); f_ = Line((3.8, 51.42), (6.8, 51.42), (0, 1)); b_ = Line((3.8, 47.88), (6.8, 47.88), (0, -1))
for m, S in ((w_, (3.2, 5.0, 8.6, 10.4, 14.6)), (e_, (1.6, 5.4))):        # (doors in them, a lit sign over each)
    for s in S: m.block(k, 'lit wood', s - 0.55, s + 0.55, 0, 0.05, F, F + 2.2, 0x3b2a22, 'bi'); m.block(k, 'lamp', s - 0.3, s + 0.3, 0, 0.06, F + 2.35, F + 2.6, 0xd9f0f4, 'bi', True)
for y in (F, UP):
    for m in (f_, b_): m.block(k, 'lit metal', 0.7, 2.3, 0, 0.05, y, y + 2.3, 0xaab0b6, 'bi'); m.block(k, 'lit metal', 1.48, 1.52, 0.05, 0.06, y, y + 2.3, BLACK, 'bi')
letters(k, w_, 11.0, F + 3.0, 'GARDEROOB', 0.42, PALE, 0.04, 'lamp', 0, BOLD, True); letters(k, e_, 7.2, F + 3.0, 'TREPP', 0.42, PALE, 0.04, 'lamp', 0, BOLD, True)
with level(F, C0, 7.4): spots(k, R(-18, S1 + 0.6, 18, 60.4), 2.6, 3.0, 0.14, C0); spots(k, R(-5.6, S0, 13.2, S1 - 0.8), 2.6, 3.0, 0.14, C0)
# the desk, an L of dark boards with a pale top, the word over it
k.box('lit boards', -1.0, 3.2, 47.9, 49.1, F, F + 1.02, BROWN, 'b'); k.box('lit boards', -1.0, 0.1, 49.1, 51.0, F, F + 1.02, BROWN, 'b'); [k.box('lit render', *q, F + 1.02, F + 1.08, 0xd9d5cd, '') for q in ((-1.1, 3.3, 47.8, 49.2), (-1.1, 0.2, 49.2, 51.1))]; post(1.1, 49.45, 2.15, 1.6, F + 1.3)
for u, v in ((-0.4, 50.4), (0.8, 48.3), (2.4, 48.3)): k.box('lit render', u - 0.25, u + 0.25, v - 0.04, v + 0.04, F + 1.12, F + 1.5, BLACK, 'b')
for g, v in ((1, 51.08), (-1, 47.84)): letters(k, Line((-1.1, v), (3.3, v), (0, g)), 2.2, 6.1, 'KASSA', 0.5, 0xffe2b4, 0.03, 'lamp', 0, BOLD, True)
for u in (0.2, 2.0): [k.bar('lit render', (u, v, 6.6), (u, v, C0), 0.03, 0.03, BLACK, 'az') for v in (51.08, 47.84)]
# the shop's tables on the left with its shelves on the wall, the coats on their rails on the right
G_ = (0x3b6ea8, 0xd9d6cc, 0xc7523f, 0xe0b84e, 0x5d8f8a, 0x2b3a55, 0xf0ece2)
for u, v in ((-9.0, 56.0), (-12.4, 56.0), (-15.6, 56.4), (-9.0, 59.2), (-12.4, 59.4)):
    k.box('lit boards', u - 1.1, u + 1.1, v - 0.55, v + 0.55, F + 0.74, F + 0.82, 0xa27a55, ''); [k.box('lit metal', u + a * 1.0 - 0.04, u + a * 1.0 + 0.04, v + b * 0.45 - 0.04, v + b * 0.45 + 0.04, F, F + 0.74, BLACK, 'tb') for a in (-1, 1) for b in (-1, 1)]; post(u, v, 1.12, 0.57, F + 1.1)
    for g in (-1, 1): goods(k, Line((u - 1, v), (u + 1, v), (0, g)), 0.05, 1.95, 0.42, F + 0.82, 0.34, 0.3, G_)
m = Line((-HALF + 0.05, S1 + 0.3), (-HALF + 0.05, 60.0), (1, 0)); m.block(k, 'lit boards', 0, m.L, 0, 0.45, F, F + 0.4, BROWN, 'bi'); both(m.p(0, 0.5), m.p(m.L, 0.5), m.n, F + 2.6)
for i in range(4): m.block(k, 'lit boards', 0, m.L, 0, 0.42, F + 0.4 + i * 0.6, F + 0.45 + i * 0.6, 0xa27a55, 'i'); goods(k, m, 0.1, m.L - 0.1, 0.36, F + 0.45 + i * 0.6, 0.4, 0.3, G_)
for v in (55.8, 57.2, 58.6):
    for u in (13.0, 17.2): k.box('lit metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, F, F + 1.75, 0xaab0b6, 'b')
    k.bar('lit metal', (13.0, v, F + 1.7), (17.2, v, F + 1.7), 0.05, 0.05, 0xaab0b6, 'az'); post(15.1, v, 2.2, 0.3, F + 1.8); u = 13.3
    while u < 17.0: c = rnd.choice((0x2b2e35, 0x5a4a3c, 0x7a3b36, 0x3d4d63, 0x6d6a5e, 0xa8763f)); k.box('lit render', u - 0.05, u + 0.09, v - 0.24, v + 0.24, F + 0.7 + 0.2 * rnd.random(), F + 1.6, c, ''); u += 0.24 + 0.4 * rnd.random()
for u, v in ((9.6, 59.4), (14.6, 53.0)): bench(k, u, v, (1, 0), 2.6, BROWN); post(u, v, 1.3, 0.35, F + 0.8)

# ---------------------------------------------------------------- a floor up: the cafe, the footbridge through the hall, its arch, its way down
steel = lambda P0, P1, w=0.1: k.bar('lit metal', P0, P1, w, w, BLACK, 'az')
deck([(-W, S0), (W, S0), (W, S1), (-W, S1)], UP, 0.5, 'lit slabs', 0xb3ada2, 0xc9c5bd)
AX, BX = np.array((-13.6, -51.6)), np.array((13.9, -44.1)); HL = float(np.linalg.norm(BX - AX)); HD = (BX - AX) / HL; HN = np.array((-HD[1], HD[0])); hp = lambda s, o=0.0: tuple(AX + HD * s + HN * o)      # (the arch's own line)
LINE = [(9.8, S0), (-14.0, 6.0), (-14.3, -47.0), (13.2, -39.5), (13.8, 3.0)]; WIDE = 2.3; RAMP = slope((0, 3, UP), (0, 35, F), (5, 3, UP)); S_FLAT = 3.2
walk = unary_union([LineString([(10.7, S0 + 1.44), *LINE[1:]]).buffer(WIDE, cap_style=2, join_style=2), LineString([LINE[2], hp(0)]).buffer(3.6, quad_segs=2).difference(Polygon([hp(S_FLAT, -4), hp(S_FLAT + 3, -4), hp(S_FLAT + 3, 2.6), hp(S_FLAT, 2.6)])), LineString([LINE[3], (14.2, -44.4)]).buffer(3.6, quad_segs=2).intersection(R(0, -99, 17.4, 99)),
                    Polygon([hp(-0.4, -2.1), hp(S_FLAT, -2.1), hp(S_FLAT, 2.1), hp(-0.4, 2.1)]), Polygon([hp(HL - S_FLAT, -2.1), hp(HL + 0.4, -2.1), hp(HL + 0.4, 2.1), hp(HL - S_FLAT, 2.1)])]).difference(R(-W, S0, W, 60)).simplify(0.05)
walk = Polygon(orient(walk).exterior.coords[:-1]); P = [tuple(p) for p in walk.exterior.coords[:-1]]; print('bridge', round(walk.area), 'm2,', len(P), 'corners')
def wires(l, f, gaps=()):
    """The bridge's railing: a round rail on slim posts, wires under it; it stops a car on the bridge."""
    f = flat(f); n = max(1, round(l.L / 2.4)); Q = lambda s, d: (*l.p(s, -0.05), f(*l.p(s)) + d)
    for j in range(n):
        a, b = l.L * j / n, l.L * (j + 1) / n
        for t in (0.38, 0.72): k.bar('lit metal', Q(a, t), Q(b, t), 0.025, 0.025, 0x5a5f66, 'azb')
        k.bar('lit metal', Q(a, 1.08), Q(b, 1.08), 0.07, 0.06, 0x6a5040, 'az'); k.bar('lit metal', Q(a, 0), Q(a, 1.05), 0.05, 0.05, BLACK, 'az'); y0, y1 = sorted((f(*l.p(a)), f(*l.p(b)))); both(l.p(a), l.p(b), l.n, y1 + 1.15, y0 - 0.5)
def lattice(l, f, deep=0.95, o=-0.12, step=1.9):
    """A deck's black edge girder: its lower chord, the slanted bars between."""
    f = flat(f); n = max(1, round(l.L / step)); Q = lambda s, d: (*l.p(s, o), f(*l.p(s)) + d)
    for j in range(n): a, b = l.L * j / n, l.L * (j + 1) / n; steel(Q(a, -0.42 - deep), Q(b, -0.42 - deep), 0.11); steel(Q(a, -0.42 if j % 2 else -0.42 - deep), Q(b, -0.42 - deep if j % 2 else -0.42), 0.07)
deck(P, UP, 0.4, 'lit boards', BROWN, 0x565a62, BLACK, way=lambda a, b: (a, b))
shut_ = [(LineString([(0, S0), (20, S0)]), 0.3), (LineString([(13.8 - 2.4, 3.0), (13.8 + 2.4, 3.0)]), 0.3), (LineString([hp(S_FLAT, -2.2), hp(S_FLAT, 2.2)]), 0.3), (LineString([hp(HL - S_FLAT, -2.2), hp(HL - S_FLAT, 2.2)]), 0.3)]
for l in sides(P):
    m = Point(*l.p(l.L / 2)); a, b = Point(*l.a), Point(*l.b)
    if any(g.distance(m) < d and g.distance(a) < 0.6 and g.distance(b) < 0.6 for g, d in shut_): continue
    lattice(l, UP) if l.L > 3 else None; wires(l, UP)
RISE, NS = 2.0, 8; top_ = lambda s: UP + RISE * (0.5 - 0.5 * math.cos(2 * math.pi * (s - S_FLAT) / (HL - 2 * S_FLAT)))
for i in range(NS):                                                      # the arched bridge: eight flights of it
    a, b = (S_FLAT + (HL - 2 * S_FLAT) * (i + j) / NS for j in (0, 1)); f = slope((*hp(a), top_(a)), (*hp(b), top_(b)), (*hp(a, 1), top_(a))); Q = [hp(a, -2.1), hp(b, -2.1), hp(b, 2.1), hp(a, 2.1)]; deck(Q, f, 0.35, 'lit boards', BROWN, 0x565a62, BLACK)
    for o in (-2.1, 2.1): l = Line(hp(a, o), hp(b, o), tuple(HN * o)); wires(l, f); lattice(l, f, 0.8, step=1.5)
    for o in (-2.0, 2.0): m = hp((a + b) / 2, o); k.lathe('lamp', *m, [(0.07, f(*m) + 0.1), (0.07, f(*m) + 0.2), (0, f(*m) + 0.22)], 0xffc68a, 6)
R0, R1 = 13.8 - WIDE, 13.8 + WIDE; deck(R(R0, 3, R1, 35).exterior.coords[:-1], RAMP, 0.4, 'lit boards', BROWN, 0x565a62, BLACK); SHUT = 18.8
for u, o in ((R0, -1), (R1, 1)):
    l = Line((u, 3.0), (u, SHUT), (o, 0)); wires(l, RAMP); lattice(l, RAMP, 0.7); r_ = Line((u, SHUT), (u, 34.4), (o, 0)); n = 7
    for i in range(n):                                                   # (its low end is closed: black sheet down to the floor)
        a, b = r_.L * i / n, r_.L * (i + 1) / n; ya, yb = RAMP(*r_.p(a)), RAMP(*r_.p(b)); k.face('lit render', [r_.P(a, 0, F), r_.P(b, 0, F), r_.P(b, 0, yb), r_.P(a, 0, ya)], 0x2e3136, r_.N); both(r_.p(a), r_.p(b), r_.n, max(ya, yb) + 1.1)
        for d in (0.38, 0.72, 1.08): k.bar('lit metal', (*r_.p(a, -0.05), ya + d), (*r_.p(b, -0.05), yb + d), *((0.07, 0.06, 0x6a5040) if d > 1 else (0.025, 0.025, 0x5a5f66)), 'az')
        k.bar('lit metal', (*r_.p(a, -0.05), ya), (*r_.p(a, -0.05), ya + 1.05), 0.05, 0.05, BLACK, 'az')
k.face('lit render', [(R0, SHUT, F), (R1, SHUT, F), (R1, SHUT, RAMP(0, SHUT) - 0.4), (R0, SHUT, RAMP(0, SHUT) - 0.4)], 0x2e3136, (0, -1, 0)); both((R0, SHUT), (R1, SHUT), (0, -1), RAMP(0, SHUT) - 0.7)
for u, v, a in ((12.9, -38.0, 1.4), (12.2, -17.6, 1.57), (13.8, 11.0, 1.57), (3.2, 33.4, 1.0), (-13.75, 1.2, 1.57), (-14.4, -24.0, 1.57), (-13.5, -48.2, 0.6)):       # its legs: four slanted tubes out of one foot
    y = (UP if v < 3 or u < 11 else RAMP(u, v)) - 1.3; c, s = math.cos(a), math.sin(a); k.lathe('lit metal', u, v, [(0.5, F), (0.5, F + 0.12), (0.22, F + 0.3), (0, F + 0.32)], BLACK, 8, cap=False); post(u, v, 0.4, 0.4, 7.4)
    for x, z in ((-2.7, -1.6), (-2.7, 1.6), (2.7, -1.6), (2.7, 1.6)): p = (u + x * c - z * s, v + x * s + z * c, y); k.bar('lit metal', (u + 0.12 * x * c, v + 0.12 * x * s, F + 0.2), p, 0.17, 0.17, BLACK, 'az')
    for g in (-1, 1): steel((u + g * 2.7 * c - 1.6 * s, v + g * 2.7 * s + 1.6 * c, y), (u + g * 2.7 * c + 1.6 * s, v + g * 2.7 * s - 1.6 * c, y), 0.12)
for a, b in zip(LINE, LINE[1:]):                                         # lamps along its underside and small ones on its deck
    m = Line(a, b, (0, 1) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else (1, 0))
    for s in np.arange(3, m.L - 1, 6.0): u, v = m.p(s); k.lathe('lamp', u, v, [(0.12, UP - 0.62), (0.12, UP - 0.5), (0.0, UP - 0.48)], 0xe6d9ff, 6, cap=False); k.face('lamp', [(u - 0.1, v - 0.1, UP - 0.63), (u + 0.1, v - 0.1, UP - 0.63), (u + 0.1, v + 0.1, UP - 0.63), (u - 0.1, v + 0.1, UP - 0.63)], 0xe6d9ff, (0, 0, -1), True); H.lamps.append((u, v, UP - 0.9, 5)); H.lamps.append((u, v, UP + 2.4, 3))
# the cafe: its glass to the terrace, its kitchen in the middle, tables along both sides
for a, b in ((-W, 7.1), (12.5, W)): railing(Line((a, S0), (b, S0), (0, -1)), UP, k, inset_=0.05)
c_ = Line((-W, S1), (W, S1), (0, -1)); bay(c_, W, lambda t: ARCH(abs(t)) - UNDER if abs(t) < HALF else 13.0, BEAM, cuts=(BEAM + 0.3,)); windows(c_, W, BEAM + 0.3); both(c_.a, c_.b, c_.n, 12.6, 8.6)
for a, b in ((0, W - HALF), (W + HALF, 2 * W)): inner(k, c_, a, b, UP, 13.3, 'lit concrete', wet, 2.2)
for i in range(15): p, q = W - HALF + 36.4 * i / 15, W - HALF + 36.4 * (i + 1) / 15; c_.sheet(k, 'lamp', p, q, UP + 0.1, 11.7, lambda u, v, y: mixed(0xdba698, 0x979cc9, (y - UP) / 3), 0.0, True); c_.block(k, 'lit render', q - 0.06, q + 0.06, 0, 0.12, UP, 11.8, BLACK, 'tb')
c_.block(k, 'lit concrete', 0, c_.L, 0, 0.3, 11.7, BEAM + 0.3, RAW, 'a'); c_.block(k, 'lit render', W - HALF, W + HALF, 0, 0.1, UP, UP + 0.12, BLACK, 'az')
wall((W + 0.1, S0), (W + 0.1, S1), (-1, 0), 12.6); wall((-W - 0.1, S0), (-W - 0.1, S1), (1, 0), 12.6)
KU = (-7.4, 3.6)                                                         # (the kitchen, a dark box with a counter to the hall; the lift beside it goes through the floor)
for l in sides([(KU[0], 48.6), (KU[1], 48.6), (KU[1], 52.0), (KU[0], 52.0)]): inner(k, l, 0, l.L, UP, UP + 3.0, 'lit boards', BROWN, 2, ())
k.face('lit render', [(KU[0], 48.6, UP + 3), (KU[1], 48.6, UP + 3), (KU[1], 52, UP + 3), (KU[0], 52, UP + 3)], 0x35383d, (0, 0, 1)); block_at((KU[0] + KU[1]) / 2, 50.3, (KU[1] - KU[0]) / 2, 1.7, UP + 3.1, UP - 0.4); block_at(5.3, 49.65, 1.5, 1.75, UP + 3.3, UP - 0.4)
k.face('lit render', [(3.8, 47.9, UP + 3.3), (6.8, 47.9, UP + 3.3), (6.8, 51.4, UP + 3.3), (3.8, 51.4, UP + 3.3)], 0x33373d, (0, 0, 1))
q = Line((KU[0] + 0.2, 48.58), (KU[1] - 0.2, 48.58), (0, -1)); q.sheet(k, 'lamp', 0.8, q.L - 0.8, UP + 1.15, UP + 2.4, lambda u, v, y: mixed(0xffd9a0, 0xe7a06a, abs(y - UP - 1.7)), 0.04, True); goods(k, q, 1.0, q.L - 1.0, 0.3, UP + 1.1, 0.42, 0.24, SHELVES['food'][2]); q.block(k, 'lit boards', 0.4, q.L - 0.4, 0, 0.6, UP, UP + 1.05, 0x8d6540, 'bi'); q.block(k, 'lit render', 0.3, q.L - 0.3, 0, 0.68, UP + 1.05, UP + 1.1, 0xd9d5cd, 'i')
block_at((KU[0] + KU[1]) / 2, 48.3, q.L / 2, 0.35, UP + 1.3, UP - 0.4)
letters(k, q, q.L / 2, UP + 2.52, 'KOHVIK', 0.36, 0xffe2b4, 0.05, 'lamp', 0, BOLD, True)
def table(u, v, w=0.75):
    """One of the cafe's tables: honey wood, a small lamp that glows, bentwood seats with a black cushion."""
    y = UP; k.box('lit wood', u - w, u + w, v - 0.42, v + 0.42, y + 0.72, y + 0.77, 0xc98f52, ''); k.box('lit metal', u - 0.04, u + 0.04, v - 0.04, v + 0.04, y, y + 0.72, BLACK, 'tb'); k.box('lit metal', u - 0.3, u + 0.3, v - 0.25, v + 0.25, y, y + 0.03, BLACK, 'b'); k.box('lamp', u - 0.09, u + 0.09, v - 0.09, v + 0.09, y + 0.93, y + 1.13, 0xffe0ae, 'b', True); k.box('lit wood', u - 0.02, u + 0.02, v - 0.02, v + 0.02, y + 0.77, y + 0.93, 0xc98f52, 'tb'); H.lamps.append((u, v, y + 1.5, 1.1))
    for a in (-0.4, 0.4):
        for g in (-1, 1): l = Line((u + a - 0.22, v + g * 0.72), (u + a + 0.22, v + g * 0.72), (0, g)); l.block(k, 'lit render', 0, 0.44, -0.2, 0.2, y + 0.42, y + 0.48, BLACK, 'b'); l.block(k, 'lit wood', -0.02, 0.46, 0.2, 0.24, y + 0.55, y + 0.86, 0xb87c44, 'b'); l.block(k, 'lit metal', 0.19, 0.25, -0.03, 0.03, y, y + 0.42, 0x8d9299, 'tbaz')
    block_at(u, v, w + 0.05, 0.95, y + 1.0, y - 0.4)
for u in (-23.6, -21.2, -18.8, -16.4, -14.0, -11.6): table(u, 45.3)
for u in (-16.6, -14.0, -11.4, -8.8, -6.2, -3.6, -1.0, 1.6, 4.2, 15.2, 17.8, 20.4, 23.0): table(u, 53.45)
for u in (15.2, 17.8, 20.4, 23.0): table(u, 45.3)
for u in (-21, -14, 10.4, 17, 22.5): pendant(k, u, 49.6, 12.1, 13.4 if abs(u) > 17 else 15.5, 0.5, 0xffe6c0, 12, BLACK)

# ---------------------------------------------------------------- Lembit, the submarine of 1936, on her blocks: 59.5 m, her bow to the north
LU, L0, L1, KEEL, DECK = 6.1, -32.4, 27.1, F + 0.8, 8.75
SHARE = [(0, 0.2), (0.15, 0.66), (0.35, 0.94), (0.55, 1.0), (0.75, 0.93), (0.9, 0.7), (1, 0.42)]
share = lambda b: next(y0 + (y1 - y0) * (b - x0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(SHARE, SHARE[1:]) if b <= x1 + 1e-9)
def hull(t):
    """Half her width, her keel and her deck at t from the bow (0) to the stern (1): a tall blunt stem, a drawn-out stern."""
    w = 3.45 * (0.05 + 0.95 * math.sin(min(1, t / 0.3) * math.pi / 2) ** 0.85 if t < 0.5 else math.sin(min(1, (1 - t) / 0.42) * math.pi / 2) ** 0.8 + 0.02); return w, KEEL + (0.0 if t < 0.72 else 2.9 * ((t - 0.72) / 0.28) ** 1.7), DECK + (0.95 * (1 - t / 0.22) ** 1.5 if t < 0.22 else 0) - (0.9 * ((t - 0.75) / 0.25) ** 1.5 if t > 0.75 else 0)
for g in (-1, 1):
    def side(a, b, g=g): w, lo, hi = hull(a); s = share(min(1, b)); return (LU + g * w * (s if a > 0.06 else s * 0.5 + 0.5), L0 + (L1 - L0) * a - (0.5 * (1 - b) if a < 0.01 else 0), lo + (hi - lo) * b)
    lay(side, Z['hull'], 59.5, 6.0, step=1.9, out=lambda a, b, g=g: (g * 1.0, -1.2 if a < 0.12 else 0.5 if a > 0.85 else 0, -0.8 if b < 0.3 else 0.45 if b > 0.7 else 0))
T_ = [i / 26 for i in range(27)]
for a, b in zip(T_, T_[1:]):
    (wa, la, ha), (wb, lb, hb) = hull(a), hull(b); va, vb = (L0 + (L1 - L0) * t for t in (a, b)); wa, wb = wa * SHARE[-1][1], wb * SHARE[-1][1]; k.face('lit metal', [(LU - wa, va, ha), (LU + wa, va, ha), (LU + wb, vb, hb), (LU - wb, vb, hb)], dim(0x7d8287, 0.95 + 0.08 * (round(a * 26) % 3) / 2), (0, 0, 1)); k.face('lit metal', [(LU - wa * 0.48, va, la), (LU + wa * 0.48, va, la), (LU + wb * 0.48, vb, lb), (LU - wb * 0.48, vb, lb)], 0x2b2a2c, (0, 0, -1))
for v in np.arange(L0 + 5, L1 - 9, 5.2): k.box('lit boards', LU - 1.5, LU + 1.5, v - 0.3, v + 0.3, F, KEEL + 0.7, 0x4d3a2c, 'b')
for a, b, w, y1, y2 in ((-7.6, 1.6, 1.2, DECK, DECK + 2.6), (-5.8, -0.8, 0.95, DECK + 2.6, DECK + 3.6)):       # her tower
    Q = [(LU + w * math.cos(q), (a + b) / 2 + (b - a) / 2 * math.sin(q)) for q in np.arange(0, 6.28, math.pi / 7)]
    for l in sides(Q): inner(k, l, 0, l.L, y1, y2, 'lit metal', 0xa3a7aa, 3, ())
    k.face('lit metal', [(*p, y2) for p in Q[:8]], 0x7d8287, (0, 0, 1)); k.face('lit metal', [(*p, y2) for p in [*Q[7:], Q[0]]], 0x7d8287, (0, 0, 1))
for v, h in ((-3.6, 4.9), (-2.6, 3.8), (-4.8, 3.0)): k.lathe('lit metal', LU, v, [(0.13, DECK + 3.5), (0.1, DECK + 3.6 + h)], 0x9da1a4, 7)
k.lathe('lit metal', LU, -13.4, [(0.8, DECK), (0.7, DECK + 0.8), (0.0, DECK + 1.1)], 0x8d9195, 10); k.tube('lit metal', [(LU, -13.4, DECK + 0.9), (LU, -16.6, DECK + 1.35)], 0.09, 0x8d9195, 7)      # (her gun)
k.bar('lit metal', (LU, L0 + 0.8, DECK + 1.6), (LU, -5.4, DECK + 3.6), 0.04, 0.04, STEEL, 'az'); k.bar('lit metal', (LU, L1 - 2.0, DECK - 0.1), (LU, -0.6, DECK + 3.6), 0.04, 0.04, STEEL, 'az')
for g in (-1, 1):
    for v in np.arange(L0 + 6, L1 - 7, 2.6): k.bar('lit metal', (LU + g * 1.05, v, DECK), (LU + g * 1.05, v, DECK + 0.9), 0.03, 0.03, 0x9da1a4, 'az')
    k.bar('lit metal', (LU + g * 1.05, L0 + 6, DECK + 0.9), (LU + g * 1.05, L1 - 7, DECK + 0.9), 0.03, 0.03, 0x9da1a4, 'az')
    letters(k, Line((LU + g * 1.21, -7.6), (LU + g * 1.21, 1.6), (g, 0)), 4.6, DECK + 1.1, 'LEMBIT', 0.7, 0x2b2d31, 0.03, 'lit render', 0, BOLD, False)
    k.lathe('lit metal', LU + g * 0.7, L1 - 1.4, [(0.05, F + 3.0), (0.62, F + 3.02), (0.62, F + 3.1), (0.05, F + 3.12)], 0x9a7a45, 10)
for a, b, w in ((L0 - 0.3, L0 + 6, 1.7), (L0 + 6, L0 + 12, 2.8), (L0 + 12, L1 - 15, 3.3), (L1 - 15, L1 - 7, 2.6), (L1 - 7, L1, 1.3)): post(LU, (a + b) / 2, w, (b - a) / 2, DECK + 0.2)
for v in (-8.6, 1.9): k.box('lit boards', LU + 1.3, 11.8, v - 0.55, v + 0.55, UP - 0.1, UP - 0.02, BROWN); [k.bar('lit metal', (LU + 1.3, v + g * 0.55, UP + 1.0), (11.8, v + g * 0.55, UP + 1.0), 0.05, 0.05, BLACK, 'az') for g in (-1, 1)]       # (the gangways to her hatches)

# ---------------------------------------------------------------- the row beside her: torpedoes, mines, a long one cut open; the boxed engine
def mine(u, v, r=0.55, col=0x3a3f46, y=F, base=0x33363b, stop=True):
    k.lathe('lit metal', u, v, [(0.62, y), (0.62, y + 0.25), (0.2, y + 0.3), (0.2, y + 0.75)], base, 8); ball(k, u, v, y + 0.7 + r, r, col, 10, 6, 'lit metal'); post(u, v, 0.6, 0.6, F + 2) if stop else None
    for a, e in ((0.3, 0.5), (1.9, 0.6), (3.4, 0.45), (5.0, 0.55), (1.0, 1.1), (4.2, 1.15)): d = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); k.bar('lit metal', (u + d[0] * r, v + d[1] * r, y + 0.7 + r + d[2] * r), (u + d[0] * (r + 0.2), v + d[1] * (r + 0.2), y + 0.7 + r + d[2] * (r + 0.2)), 0.07, 0.07, 0x9a8a5c, '')
def torpedo(u, v, y, l=7.0, r=0.27, col=0x8f989e, nose=0xb9704a): loft(k, 'lit metal', [[(u + r * q * math.cos(a), v + t * l, y + r * q * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 4)] for t, q in ((-0.5, 0.1), (-0.48, 0.6), (-0.44, 1), (0.3, 1), (0.46, 0.4), (0.5, 0.12))], lambda i, j: col if j > 1 else nose); k.box('lit metal', u - 0.03, u + 0.03, v + l * 0.4, v + l * 0.49, y - 0.4, y + 0.4, 0x9a7a45); k.box('lit metal', u - 0.4, u + 0.4, v + l * 0.4, v + l * 0.49, y - 0.03, y + 0.03, 0x9a7a45)
stand = lambda u, v, w=0.5, y=F, h=0.55: k.box('lit metal', u - w, u + w, v - 0.08, v + 0.08, y, y + h, BLACK, 'b')
RU = 1.2
for v in (-34.4, -31.2, 0.6 + 6, 9.0, 11.6): mine(RU, v, 0.5, (0x3a3f46, 0x6d3f3a, 0x4b5048)[int(abs(v)) % 3])
torpedo(RU, -25.0, F + 0.95, 4.4, 0.42, 0xb3482f, 0xd9d6cc); [stand(RU, v) for v in (-26.2, -23.9)]; post(RU, -25.0, 0.6, 2.3, F + 1.7)
torpedo(RU, -8.6, F + 0.95, 18.5, 0.36, 0x9da1a4, 0xb3482f); [stand(RU, v) for v in np.arange(-16.8, 0.5, 2.9)]; post(RU, -8.6, 0.5, 9.4, F + 1.7)
for v in np.arange(-17, 0, 2.4): k.lathe('lamp', RU + 1.0, v, [(0.09, F + 0.02), (0.09, F + 0.05), (0, F + 0.06)], VIOLET, 6)
k.box('lit metal', -0.5, 3.0, 15.4, 23.0, F, F + 0.3, 0x2b2e33, 'b'); post(1.25, 19.2, 1.75, 3.8, F + 2.0)       # (an engine on its bed)
k.box('lit metal', 0.4, 2.1, 16.2, 22.2, F + 0.3, F + 1.25, 0x59636a, 'b')
for i in range(6): v = 16.8 + i * 0.95; k.box('lit metal', 0.65, 1.85, v - 0.36, v + 0.36, F + 1.25, F + 1.8, 0x6d7a80, 'b'); k.lathe('lit metal', 1.25, v, [(0.12, F + 1.8), (0.12, F + 2.05), (0, F + 2.07)], 0x9a7a45, 7)
k.lathe('lit metal', 1.25, 22.7, [(0.6, F + 0.35), (0.6, F + 0.9), (0, F + 0.92)], 0x6d3f3a, 12)

# ---------------------------------------------------------------- the islands: raised black shapes, violet light at their feet, lit cases, mines, sea marks as high as a house
IH = F + 0.35
for n_, p in ISLES.items():
    g = Polygon(p); tiles(k, 'lit render', g, IH, 1.6, lambda i, j: dim(0x33353c, 0.92 + 0.14 * ((i * 3 + j) % 4) / 3), 1)
    for l in sides(p): l.sheet(k, 'lit render', 0, l.L, F + 0.16, IH, 0x25272c, 0.0); l.sheet(k, 'lamp', 0, l.L, F + 0.02, F + 0.16, VIOLET, -0.02, True); wall(l.a, l.b, l.n, F + 1.3)
def case(u, v, a, w=1.0, h=1.9, n=0, y=IH):
    """A thin standing case: a lit picture on both its faces, a black frame."""
    c, s = math.cos(a), math.sin(a); l = Line((u - c * w / 2, v - s * w / 2), (u + c * w / 2, v + s * w / 2), (-s, c)); l.block(k, 'lit render', 0, w, -0.12, 0.12, y, y + h, 0x1f2126, 'b')
    for m in (l, Line(l.a, l.b, l.I[:2])): paint(m, 0.07, w - 0.07, y + 0.5, y + h - 0.1, Z[f'show{n % 4}'], 0.13, step=9, lit=True)
    H.lamps.append((u - s * 0.9, v + c * 0.9, y + 1.2, 0.8)); H.lamps.append((u + s * 0.9, v - c * 0.9, y + 1.2, 0.8))
def desk(u, v, a, w=1.4, d=0.7, y=IH):
    """A low case under glass: a dark box, a lit top."""
    T = Turn(k, (u, v), a); T.box('lit render', -w / 2, w / 2, -d / 2, d / 2, y, y + 0.85, 0x24262b, 'bt'); T.face('lamp', [(-w / 2 + 0.05, -d / 2 + 0.05, y + 0.86), (w / 2 - 0.05, -d / 2 + 0.05, y + 0.86), (w / 2 - 0.05, d / 2 - 0.05, y + 0.86), (-w / 2 + 0.05, d / 2 - 0.05, y + 0.86)], 0xb9a8e8, (0, 0, 1), True)
    for i in range(3): x = (i - 1) * w * 0.3; T.box('lit wood', x - 0.12, x + 0.12, -0.1, 0.1, y + 0.87, y + 0.98, (0x9a7a45, 0x6d4a35, 0xc9c4b8)[i], 'b')
for i, (u, v, a) in enumerate(((2.4, -58.0, 0.3), (-1.2, -55.4, 1.2), (-5.2, -56.2, 2.0), (-4.4, -45.0, 0.2), (-8.0, -44.0, 1.3), (-5.6, -40.6, 2.4), (-9.0, -34.4, 0.8), (-5.0, -32.6, 1.7), (-8.4, -28.0, 0.1), (-7.4, -25.0, 2.8), (-5.2, -16.4, 0.5), (-8.0, -14.8, 1.9), (-5.4, -8.0, 1.2), (-6.0, 3.4, 0.4), (-8.6, 4.8, 1.6), (-5.6, 10.4, 2.6), (-7.6, 14.2, 0.2), (-22.6, -48.6, 1.4), (-21.2, -42.6, 0.4), (-23.0, -38.0, 1.8), (-21.4, -34.4, 0.9))):
    (case if i % 3 else desk)(u, v, a, *(() if i % 3 == 0 else (1.0 + 0.3 * (i % 2), 1.8 + 0.25 * (i % 4), i)))
for u, v, r, c_1 in ((-2.6, -55.6, 0.45, 0xc7622f), (-6.4, -42.0, 0.55, 0x3a3f46), (-6.2, -36.4, 0.5, 0xc7622f), (-7.0, -31.0, 0.6, 0x3a3f46), (-5.0, -28.2, 0.45, 0x4b5048), (-6.6, -17.4, 0.5, 0xc7622f), (-6.8, -10.0, 0.55, 0x3a3f46), (-7.4, 2.2, 0.5, 0x3a3f46), (-6.6, 8.0, 0.5, 0xc7622f), (-22.4, -45.6, 0.55, 0x3a3f46)): mine(u, v, r, c_1, IH, stop=False)
def mark(u, v, kind, h=6.0, y=IH):
    """A buoy or a spar as tall as a house: a cone of steel on its float, its top mark."""
    c0, c1 = {'orange': (0xd0562a, 0xd0562a), 'green': (0x3f8f55, 0x3f8f55), 'yellow': (0xdcae35, 0x24262b), 'red': (0xb93a30, 0xdad6cd), 'white': (0xdad6cd, 0xb93a30)}[kind]
    R_ = [(0.35, 0), (0.62, 0.12), (0.66, 0.34), (0.44, 0.44), (0.4, 0.6), (0.34, 0.78), (0.2, 0.94), (0.0, 0.96)]
    for i, ((r0, a), (r1, b)) in enumerate(zip(R_, R_[1:])): k.lathe('lit paint', u, v, [(r0, y + a * h), (r1, y + b * h)], c0 if i in (0, 1, 2, 5) else c1, 10, cap=i == len(R_) - 2)
    k.bar('lit metal', (u, v, y + 0.95 * h), (u, v, y + h + 0.7), 0.05, 0.05, BLACK, 'az'); ball(k, u, v, y + h + 0.8, 0.2, c0, 8, 5, 'lit paint'); H.lamps.append((u + 0.9, v + 0.9, y + 2.0, 3.0))
for u, v, n, h in ((-3.6, -57.0, 'red', 5.6), (-4.0, -42.4, 'orange', 6.8), (-6.2, -38.8, 'green', 6.2), (-7.8, -33.0, 'yellow', 6.6), (-6.0, -26.4, 'red', 5.4), (-5.4, -12.4, 'green', 5.2), (-6.6, 12.2, 'orange', 6.0), (-7.8, 7.0, 'white', 5.6)): mark(u, v, n, h)
for u, v, a, t in ((-6.8, -47.6, 0.2, 'A'), (-20.0, -53.0, 1.2, 'B')): k.box('lit render', u - 0.1, u + 0.1, v - 0.5, v + 0.5, F, F + 2.0, 0x24262b, 'b'); post(u, v, 0.25, 0.55, F + 2.0)

# ---------------------------------------------------------------- the wreck of Maasilinn, ribs and planks of the 1550s on a black bed
MU, MV = -18.6, 30.5; Q = [(MU + 3.1 * math.sin(a) * (1 - 0.0 * a), MV + 8.2 * math.cos(a)) for a in np.arange(0, 6.2, math.pi / 7)]; Q = [(MU + (abs(u - MU) ** 1.0) * math.copysign(1, u - MU), v) for u, v in Q]
tiles(k, 'lit render', Polygon(Q), F + 0.3, 1.5, lambda i, j: dim(0x4c4640, 0.92 + 0.14 * ((i * 3 + j) % 4) / 3), 1); post(MU, MV, 2.4, 6.0, F + 1.1)
for l in sides(Q): l.sheet(k, 'lit render', 0, l.L, F + 0.12, F + 0.3, 0x25272c); l.sheet(k, 'lamp', 0, l.L, F + 0.02, F + 0.12, 0xffb46a, -0.02, True); wall(l.a, l.b, l.n, F + 1.1)
bow = lambda t: 2.5 * (1 - abs(t) ** 2.2); shell = lambda t, a: (MU + bow(t) * math.sin(a), MV + t * 7.6, F + 0.5 + 1.9 * (1 - math.cos(a)) * (0.85 + 0.6 * abs(t)))
for g, a1 in ((-1, 1.35), (1, 0.8)):
    f = lambda a, b, g=g, a1=a1: shell(-0.97 + 1.94 * a, g * (0.08 + (a1 - 0.08) * b))
    for s in (1, -1): lay(lambda a, b: f(a, b), Z['wreck'], 7.5, 2.6, step=1.2, out=lambda a, b, s=s, g=g: (-g * s * (0.3 + b), 0, s * (1 - 0.6 * b)), a=(0, 0.5)); lay(lambda a, b: f(a, b), bit(Z['wreck'], 0, 0, 240, 120), 7.5, 2.6, step=1.2, out=lambda a, b, s=s, g=g: (-g * s * (0.3 + b), 0, s * (1 - 0.6 * b)), a=(0.5, 1))
for i in range(19):                                                      # (her ribs stand out over the planks, some broken short)
    t = -0.92 + 1.84 * i / 18; e = 1.55 - 0.5 * rnd.random(); A = np.linspace(-e, 0.95 + 0.3 * rnd.random() * (i % 3), 8); p_ = [shell(t, a) for a in A]
    for p, q in zip(p_, p_[1:]): k.bar('lit wood', (p[0] * 0.97 + MU * 0.03, p[1], p[2] + 0.1), (q[0] * 0.97 + MU * 0.03, q[1], q[2] + 0.1), 0.15, 0.17, dim(0x5d4332, 0.85 + 0.3 * rnd.random()), 'az')
k.bar('lit wood', (MU, MV - 7.6, F + 0.75), (MU, MV + 7.6, F + 0.75), 0.3, 0.3, 0x523a2b, ''); [H.lamps.append((MU + g * 2.7, MV + v, F + 3.4, 13)) for g in (-1, 1) for v in (-5, 0, 5)]

# ---------------------------------------------------------------- the gallery along the east wall, what stands on it and under it
MZ = [(-48.7, -19.4), (-17.2, 17.2), (19.2, 36.4)]; X0, X1 = 17.7, 24.5
for a, b in MZ:
    tiles(k, 'lit boards', R(X0, a, X1, b), UP, 1.7, 0x5a4334, 1); tiles(k, 'lit render', R(X0, a, X1, b), UP - 0.4, 2.4, 0x35383d, -1); l = Line((X0, a), (X0, b), (-1, 0)); l.block(k, 'lit metal', 0, l.L, 0, 0.12, UP - 0.62, UP + 0.05, BLACK, 'i'); [Line((X0, v), (X1, v), (0, o)).block(k, 'lit metal', 0, X1 - X0, 0, 0.1, UP - 0.62, UP + 0.05, BLACK, 'i') for v, o in ((a, -1), (b, 1))]
    n = round(l.L / 2.4)
    for j in range(n):
        p, q = l.L * j / n, l.L * (j + 1) / n; k.bar('lit metal', l.P(p, 0.02, UP + 1.08), l.P(q, 0.02, UP + 1.08), 0.07, 0.06, 0x6a5040, 'az'); k.bar('lit metal', l.P(p, 0.02, UP), l.P(p, 0.02, UP + 1.05), 0.05, 0.05, BLACK, 'az'); [k.bar('lit metal', l.P(p, 0.02, UP + d), l.P(q, 0.02, UP + d), 0.025, 0.025, 0x5a5f66, 'azb') for d in (0.38, 0.72)]
    both((X0, a), (X0, b), (-1, 0), UP + 1.2, 7.9); m = max(2, round((b - a) / 6.6))
    for j in range(m + 1): v = a + 0.3 + (b - a - 0.6) * j / m; k.box('lit metal', 17.8, 18.06, v - 0.13, v + 0.13, F, UP - 0.4, BLACK, 'tb'); post(17.93, v, 0.16, 0.16, UP - 0.5)
    for v in np.arange(a + 3, b - 1, 6.0): k.box('lamp', 20.8, 21.6, v - 0.08, v + 0.08, UP - 0.45, UP - 0.41, 0xe6d9ff, lit=True); H.lamps.append((21.2, v, UP - 0.9, 5)); H.lamps.append((21.2, v, UP + 2.6, 4))
def gun(u, v, a, y=UP, s=1.0):
    T = Turn(k, (u, v), a); k.lathe('lit metal', u, v, [(1.0 * s, y), (0.95 * s, y + 0.3 * s), (0.5 * s, y + 0.7 * s), (0.45 * s, y + 1.3 * s), (0.0, y + 1.3 * s)], 0x5d656b, 12); T.bar('lit metal', (-1.3 * s, 0, y + 1.45 * s), (0.7 * s, 0, y + 1.7 * s), 0.42 * s, 0.42 * s, 0x6d757b); T.tube('lit metal', [(0.6 * s, 0, y + 1.68 * s), (3.9 * s, 0, y + 2.1 * s)], 0.12 * s, 0x5d656b, 7); T.box('lit metal', 0.5 * s, 0.58 * s, -0.9 * s, 0.9 * s, y + 0.8 * s, y + 2.5 * s, 0x6d757b, '')
def rangefinder(u, v): k.lathe('lit metal', u, v, [(0.7, UP), (0.5, UP + 0.4), (0.3, UP + 1.5), (0.6, UP + 1.7), (0.6, UP + 2.3), (0, UP + 2.5)], 0x5d656b, 10); k.tube('lit metal', [(u - 0.3, v - 1.9, UP + 2.0), (u - 0.3, v + 1.9, UP + 2.0)], 0.2, 0x5d656b, 8)
for u, v, a, s in ((21, -45.0, 2.5, 1.2), (21, -38.6, 3.1, 1.0), (21.2, -24.0, 3.5, 0.8), (21, -13.6, 2.8, 1.0), (21, -2.4, 3.1, 1.25), (21, 9.6, 3.4, 0.9), (21.2, 23.0, 3.0, 1.1), (21, 32.0, 2.6, 0.9)): gun(u, v, a, UP, s)
for v in (-31.4, -19.9 - 8, 3.8, 14.2, 27.6): rangefinder(21.4, v)
for i in range(10): u, v = 19.4 + 1.1 * (i % 5), -8.6 + 1.1 * (i // 5); k.lathe('lit metal', u, v, [(0.28, UP), (0.28, UP + 0.7), (0.0, UP + 0.95)], 0x4b5048, 8)
# under it, along the outer wall: a yellow submarine of a few metres, torpedoes in a rack, mines, cases; its south half is a way to drive along
Y = [[(22.6 + 1.1 * q * math.cos(a), -34 + t * 6.4, F + 1.75 + 1.0 * q * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 5)] for t, q in ((-0.5, 0.25), (-0.44, 0.7), (-0.3, 1), (0.2, 1), (0.4, 0.6), (0.5, 0.15))]; loft(k, 'lit paint', Y, 0xe0ab25)
k.lathe('lit paint', 22.6, -34.6, [(0.55, F + 2.6), (0.55, F + 3.3), (0.0, F + 3.5)], 0xe0ab25, 10); post(22.6, -34, 1.3, 3.3, F + 2.8); [k.box('lit metal', 21.7, 23.5, t - 0.15, t + 0.15, F, F + 0.85, BLACK, 'b') for t in (-36, -32)]
for t in (-35.6, -34, -32.4): L_ = Line((21.48, t - 0.4), (21.48, t + 0.4), (-1, 0)); k.face('lamp', [L_.P(0.4 + 0.24 * math.cos(a), 0.0, F + 1.9 + 0.24 * math.sin(a)) for a in np.arange(0, 6.2, math.pi / 4)], 0xbfe9ee, L_.N, lit=True)
for u, y in ((22.3, F + 0.75), (23.5, F + 0.75), (22.9, F + 1.6)): torpedo(u, -11.6, y)
for v in (-14.2, -9.8): k.box('lit metal', 21.8, 24.0, v - 0.1, v + 0.1, F, F + 0.45, BLACK, 'b'); k.box('lit metal', 22.4, 23.4, v - 0.06, v + 0.06, F + 1.05, F + 1.3, BLACK, 'b')
post(22.9, -11.6, 1.3, 3.7, F + 2.0)
for i, v in enumerate((-46.4, -44.0, -41.6, -26.6, -24.2, -4.4, -2.0, 0.4, 2.8)): mine(23.2 - 0.6 * (i % 2), v, 0.5 + 0.08 * (i % 3), (0x3a3f46, 0x6d3f3a, 0xc7622f)[i % 3])
for i, v in enumerate((-47.6, -39.4, -29.6, -22.0, -6.4, 5.4, 7.6)): case(21.6, v, 0.15 * (i % 3), 1.6, 2.1, i, F); post(21.6, v, 0.85, 0.25, F + 2.2)
for l, v0, v1 in ((E_, -46, 40), (W_, -28, -11.5), (W_, 11.5, 42), (E_, 41, 43.5)): [l.block(k, 'lamp', s, s + 2.2, 0.24, 0.28, F + 0.06, F + 0.12, VIOLET, 'i', True) for s in np.arange(v0 - N1, v1 - N1, 3.6)]

# ---------------------------------------------------------------- in the air: sailing boats on black stands at the bridge's height, the biplane on its wires, propellers in the lanterns
def boat(u, v, a, l=4.6, col=0xd9d6cc, sail=0xe9e4d8, y=UP - 1.0, stop=True):
    T = Turn(k, (u, v), a); zs = lambda z: y + z
    loft(T, 'lit wood', [[(x * l, -w, zs(0.55 + z)), (x * l, w, zs(0.55 + z)), (x * l, w * 0.75, zs(0.1 + z * 0.6)), (x * l, 0, zs(-0.08 + z)), (x * l, -w * 0.75, zs(0.1 + z * 0.6))] for x, w, z in ((-0.5, 0.6, 0.05), (-0.2, 0.9, 0), (0.15, 0.8, 0.02), (0.38, 0.4, 0.12), (0.5, 0.03, 0.25))], col)
    T.bar('lit wood', (0.08 * l, 0, zs(0.4)), (0.08 * l, 0, zs(1.25 * l)), 0.08, 0.08, 0xb8874f, 'az'); T.bar('lit wood', (0.06 * l, 0, zs(1.0)), (-0.48 * l, 0.12, zs(1.0)), 0.06, 0.06, 0xb8874f, 'az')
    if sail:
        for g in (1, -1): T.face('lit render', [(0.06 * l, 0, zs(1.22 * l)), (0.06 * l, 0, zs(1.05)), (-0.47 * l, 0.12, zs(1.05))], sail, (0, g, 0)); T.face('lit render', [(0.1 * l, 0, zs(1.0 * l)), (0.1 * l, 0, zs(0.9)), (0.49 * l, -0.06, zs(0.85))], sail, (0, g, 0))
    for x in (-0.28, 0.24):
        for g in (-1, 1): T.bar('lit metal', (x * l * 1.2, g * 0.75, F), (x * l, g * 0.3, zs(0.08)), 0.08, 0.08, BLACK, 'az')
        T.bar('lit metal', (x * l * 1.12, -0.6, F + 1.8), (x * l * 1.12, 0.6, F + 1.8), 0.06, 0.06, BLACK, 'az'); post(*T.P(x * l * 1.2, 0), 0.25, 0.9, y, (T.c, T.s)) if stop else None
for u, v, a, l, c_1, s in ((-19.6, -27.4, 1.5, 6.4, 0x7a3b30, 0xe9e4d8), (-20.2, -18.6, 1.65, 5.0, 0xd9d6cc, 0xe9e4d8), (-20.0, -1.4, 1.5, 5.6, 0x33465f, 0xe9e4d8), (-20.0, 13.4, 1.6, 6.2, 0xc98f52, 0xd98f45), (-19.8, 41.2, 1.5, 4.6, 0xd9d6cc, 0xe9e4d8),
                           (-10.8, -48.4 + 27.6, 1.5, 4.2, 0xc98f52, 0xe9e4d8), (-11.0, -12.4, 1.55, 4.4, 0xd9d6cc, 0xe9e4d8), (-9.4, 20.6, 1.9, 5.2, 0x35604f, 0xe9e4d8), (-9.6, 31.6, 1.4, 4.4, 0xb93a30, 0xe9e4d8)): boat(u, v, a, l, c_1, s)
# the Short 184, a biplane on floats of linen and wood, over the arched bridge
AY = 15.4; T = Turn(k, (6.6, -39.6), math.radians(40)); LINEN, SPRUCE = 0xcdb27a, 0x9a7350
def wing(x, v0, v1, y, th=0.14):
    for g in (-1, 1):
        for s in (1, -1): lay(lambda a, b, g=g: (g * x * a, v0 + (v1 - v0) * b, y + 0.02 * a * x + (th if s > 0 else 0)), Z['wing'], x, v1 - v0, T, 2.4, out=(0, 0, s))
    for v, o in ((v0, -1), (v1, 1)): T.face('lit wood', [(-x, v, y), (x, v, y), (x, v, y + th), (-x, v, y + th)], SPRUCE, (0, o, 0))
wing(9.6, -3.0, -1.1, AY + 1.7); wing(9.0, -2.7, -0.8, AY - 0.3)
for g in (-1, 1):
    for q in (1.0, 3.8, 6.4, 8.6):
        for v in (-2.6, -1.3): T.bar('lit wood', (g * q, v, AY - 0.2), (g * q, v, AY + 1.8), 0.07, 0.07, SPRUCE, 'az')
        T.bar('lit metal', (g * q, -2, AY - 0.2), (g * min(8.6, q + 2.6), -2, AY + 1.7), 0.025, 0.025, STEEL, 'az')
    loft(T, 'lit wood', [[(g * 1.5 + a * w, v, AY - 2.6 + b * h + z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, w, h, z in ((-5.6, 0.1, 0.1, 0.35), (-4.6, 0.42, 0.3, 0.05), (-0.6, 0.45, 0.32, 0), (0.7, 0.3, 0.14, 0.12))], 0xb98f55)
    for v in (-3.6, -1.0): T.bar('lit wood', (g * 1.5, v, AY - 2.4), (g * 0.5, v, AY - 0.3), 0.07, 0.07, SPRUCE, 'az')
loft(T, 'lit render', [[(a * w, v, AY + 0.45 + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, w, h in ((-5.0, 0.4, 0.45), (-3.6, 0.52, 0.62), (0.6, 0.5, 0.6), (4.6, 0.3, 0.4), (7.0, 0.1, 0.2))], lambda i, j: LINEN if j else 0x4d4a47)
T.box('lit render', -2.4, 2.4, 6.0, 7.3, AY + 0.55, AY + 0.65, LINEN); T.box('lit render', -0.05, 0.05, 6.2, 7.7, AY + 0.4, AY + 2.1, LINEN); T.box('lit wood', -1.6, 1.6, -5.18, -5.08, AY + 0.4, AY + 0.62, 0x5a3b28)
for x, v in ((-6, -2), (6, -2), (0, 5.5)): p = T.P(x, v); q = T.P(x * 0.7, v); k.bar('lit metal', (*p, AY + (1.8 if v < 0 else 0.8)), (*q, DOME(math.hypot(q[0], q[1] - BAYS[0])) - UNDER), 0.025, 0.025, STEEL, 'az')
for i, c in enumerate(BAYS):                                             # a ship's propeller under each lantern
    for j in range(4):
        a = i * 0.4 + j * math.pi / 2; T = Turn(k, (0, c), a)
        for s in (1, -1): T.face('lit metal', [(0.3, -0.22, 23.05), (2.6, -0.42, 23.0), (3.0, 0.05, 23.15), (2.5, 0.4, 23.3), (0.3, 0.2, 23.3)][:4], 0xb9bdc0, (0, -0.3 * s, s)); T.face('lit metal', [(0.3, -0.22, 23.05), (2.5, 0.4, 23.3), (0.3, 0.2, 23.3)], 0xb9bdc0, (0, -0.3 * s, s))
    k.lathe('lit metal', 0, c, [(0.0, 22.85), (0.34, 22.95), (0.34, 23.45), (0.1, 23.6)], 0xb9bdc0, 10, cap=False); k.bar('lit metal', (0, c, 23.5), (0, c, 27.4), 0.05, 0.05, STEEL, 'az')
# lamps up on the piers that throw their light at the shells, over the lanes a little of it
for g in (-1, 1):
    for v in (-HALF, HALF, -54.0, 54.0):
        for d in (-1.5, 1.5): u, w_ = g * (HALF - 0.95), v + d * (1 if abs(v) < 50 else 0) - (0 if abs(v) < 50 else math.copysign(1.4, v)); k.box('lit metal', u - 0.2, u + 0.2, w_ - 0.25, w_ + 0.25, 12.0, 12.4, BLACK); k.box('lamp', u - g * 0.24 - 0.02, u - g * 0.24 + 0.02, w_ - 0.2, w_ + 0.2, 12.05, 12.35, 0xfff3e0, lit=True); H.lamps.append((u - g * 1.4, w_, 12.6, 46))

# from afar: a lit sheet in each way in, till the hall itself is there
far = kit('far')
for a, b in WAYS: Line((a, 60.9), (b, 60.9), (0, 1)).sheet(far, 'lamp', 0, abs(b - a), F - 0.1, LS.SOUTH_HEAD, lambda u, v, y: dim(mixed(LS.WARM, 0x4d3742, 0.35 if y < 5 else 0.55), 0.7), 0, True)
for a, b in WG: Line((-25.7, a), (-25.7, b), (-1, 0)).sheet(far, 'lamp', 0, b - a, F - 0.5, LS.WEST_HEAD, lambda u, v, y: mixed(0x4a4168, 0x2b2c3c, 0.3 if y < 3.6 else 0.7), 0, True)
Line((25.0, EG[0]), (25.0, EG[1]), (1, 0)).sheet(far, 'lamp', 0, EG[1] - EG[0], F - 0.5, EH, lambda u, v, y: mixed(0x4a4168, 0x2b2c3c, 0.3 if y < 3.6 else 0.7), 0, True)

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
# (the sea floor is a lacquered one, and mirrors the boats and the lamps a little; a dome each, so what it shows stands about where it is)
for v0, v1, at in ((-54.6, -17.0, (9.0, -36.0)), (-19.0, 19.0, (9.0, 0.0)), (17.0, 44.1, (4.0, 33.0))): shine((-24.9, v0, 24.9, v1), 15.5, F, 1.3, 6, at)
shine((-24.9, 44.0, 24.9, 60.7), UP - 0.95, F, 0.55, 5, (4.0, 51.5)); shine((-24.9, 38.0, 24.9, 60.7), 13.0, UP, 0.45, 6, (16.0, 46.0))
if __name__ == '__main__': finish(ground=3.0, zones={'a': (0, 0, 12, 68)}, free=unary_union([Polygon(OUT).buffer(0.4, join_style=2), *(R(-27.6, a + 0.3, -20, b - 0.3) for a, b in WG), R(20, EG[0] + 0.3, 27.6, EG[1] - 0.3)]), power=0.85)
