"""Alexander Nevsky cathedral on Toompea, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls.

What is measured: the outline, every eave and ridge, the five domes' places and heights (the Land Board's laser scanned model of it, read on a grid by
the metre); the colours, the arched windows in white frames, the gables and the three porches with their doors up granite steps are street photographs'
(they were in the shapes made by hand of 28 Nov 2026 already). What is known of its inside: a cross in a square under five domes, three altars side by
side, each behind its gilded carved icon screen, four icon boxes of the same work, coloured glass in the altar's windows, tiled floors. No plan of it was
found: the four pillars stand where the middle dome needs them, the porches, the narthex and the choir over it are of the outline's own sizes, and what is
in the icons, on the vaults and on the floor is made up. The three doors are where they are, but wider (4.4 m), their steps a ramp under the wheels.

  <python with bpy> tools/tln/blender/nevski.py    # public/data/tln/bake/halls/nevski(in).bin, src/world/tln/halls/nevski.json

Frame: u metres east along the nave from under the middle dome, v metres south, heights the map's own."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
from fronts import Front                                                  # noqa: E402

O, YAW, G, F = (-6044.5, 3113.0), 0.3405, 43.2, 45.4                      # (G: under the lowest ground at its walls; F: its floor)
WALL, TRIM, STONE, ROOF, DOME, GILT, DOOR = 0xe0a58c, 0xf6f1ea, 0x9a6a66, 0x4a4858, 0x27252f, 0xd9b25c, 0x5b3a36
OUT = [(-28.2, -4.2), (-23.4, -4.2), (-23.4, -12.7), (-12.5, -12.7), (-12.5, -13.2), (-6.4, -13.2), (-6.4, -14.0), (-4.2, -14.0), (-4.2, -19.2), (4.2, -19.2), (4.2, -14.0), (6.4, -14.0), (6.4, -13.2), (20.2, -13.2), (20.2, -5.6), (23.2, -5.6), (26.2, -2.4)]
OUT += [(u, -v) for u, v in reversed(OUT)]
begin('nevski', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, 52.0, F + 4.7, 64.0, city='tln'); H.level = True
DW, FAR = 4.4, 8.0
ways = [door('west', (-28.2, 0), DW, far=FAR), door('north', (0, -19.2), DW, far=FAR), door('south', (0, 19.2), DW, far=FAR)]

# ================================================================ outside
s = kit('shell')
def fr(a, b, top, col=WALL, y0=G, seed=1, lit=0.3, plinth=True, foot=0.86):
    """A wall from a to b (a on the left for who looks at it): its granite foot is laid when it is done."""
    f = Front(s, a, b, top, y0, col, proud=0.0, seed=seed, lit=lit, foot=foot); f.pl = plinth; return f
def end(f, rows=(), ends=''):
    if f.pl:
        f.plinth(F + 0.35 - G, STONE, 0.12); x = [0, *getattr(f, 'way', ()), f.L]; [f.string(a, b, F + 0.35, TRIM, 0.2, 0.16) for a, b in zip(x[::2], x[1::2])]
    f.done(rows, ends, cap=False)
def big(f, x, y0=49.0, w=1.45, h=4.7): f.win(x, w, y0, y0 + h, panes=(2, 5), head='round', rise=w / 2, frame=0xcfc6c2, case=0.32, cc=TRIM, cp=0.12, sill=TRIM, depth=0.3, curtain=False)
def small(f, x, y0, w=0.85, h=2.3): f.win(x, w, y0, y0 + h, panes=(1, 3), head='round', rise=w / 2, frame=0xcfc6c2, case=0.22, cc=TRIM, cp=0.09, sill=None, depth=0.22, curtain=False)
def pil(f, x, y0, y1, w=0.8, p=0.2): f.pilaster(x - w / 2, x + w / 2, y0, y1, TRIM, p)
def keel(f, x, r, y, back=0.35, n=9):
    """A kokoshnik: a half round gable that ends in a point, a white band round a field of the wall's own colour."""
    c = lambda q, t: (x - q * math.cos(t), y + q * math.sin(t) * 1.0 + (q * 0.22 * max(0.0, 1 - abs(t - math.pi / 2) / 0.5) ** 1.6)); T = [math.pi * i / n for i in range(n + 1)]
    N, E, W = f.dirs()
    for a, b in zip(T, T[1:]):
        p0, p1, q0, q1 = c(r, a), c(r, b), c(r * 0.8, a), c(r * 0.8, b); m = (a + b) / 2
        f.quad('plaster', [(p0[0], 0.18, p0[1]), (p1[0], 0.18, p1[1]), (q1[0], 0.18, q1[1]), (q0[0], 0.18, q0[1])], TRIM, N)
        f.quad('plaster', [(q0[0], 0.06, q0[1]), (q1[0], 0.06, q1[1]), (x, 0.06, y)], WALL, N)
        f.quad('metal', [(p0[0], 0.24, p0[1]), (p1[0], 0.24, p1[1]), (p1[0], -back, p1[1]), (p0[0], -back, p0[1])], ROOF, (-math.cos(m) * f.d[0], -math.cos(m) * f.d[1], math.sin(m)))
def way_in(f, x, top, w=DW, head=F + 5.0, deep=0.9):
    """The open arch of a door: its reveal, a white portal round it on two pillars, the leaves drawn inside."""
    f.way = (x - w / 2 - 0.5, x + w / 2 + 0.5); o = f.cut(x, w, F - 0.02, head, 'round', w / 2, deep, TRIM, floor=False); f.casing(o, 0.5, TRIM, 0.22); f.casing(o, 0.2, 0xd9c9b8, 0.3)
    for g in (-1, 1): f.pilaster(x + g * (w / 2 + 0.95) - 0.3, x + g * (w / 2 + 0.95) + 0.3, F + 0.35, head + 0.15, TRIM, 0.34); f.lantern(x + g * (w / 2 + 0.95), F + 2.6, o=0.34)
    return o

# the body: its low west part, the high square with the arms of the cross as gables, the porches, the apse
def cornice(f, y, h=0.55, p=0.42, a=0.0, b=None): f.cornice(a, f.L if b is None else b, y - h, TRIM, h, p, ends=True); f.dentils(a, f.L if b is None else b, y - h - 0.2, TRIM, 0.2, 0.2, 0.26, 0.12)
for g in (-1, 1):                                                        # g -1 the north side, 1 the south: from the left for who looks at it
    AB = lambda u0, u1, v, g=g: ((u1, v * g), (u0, v * g)) if g < 0 else ((u0, v * g), (u1, v * g)); at = lambda u, f, g=g: (f.a[0] - u) if g < 0 else (u - f.a[0])
    f = fr(*AB(-23.4, -12.5, 12.7), 53.0, seed=3)
    for u in (-21.2, -18.0, -14.8): big(f, at(u, f), 48.0, 1.3, 3.9)
    for u in (-23.0, -19.6, -16.4, -12.9): pil(f, at(u, f), F + 0.55, 52.4)
    cornice(f, 53.0); end(f)
    for u0, u1, us in ((-12.5, -6.4, (-11.0, -8.0)), (6.4, 20.2, (8.1, 11.4, 14.7, 18.0))):
        f = fr(*AB(u0, u1, 13.2), 63.2, seed=5)
        for u in us: big(f, at(u, f))
        for u in us: small(f, at(u, f) - 0.75, 57.6); small(f, at(u, f) + 0.75, 57.6)
        for u in {u0 + 0.4, u1 - 0.4, *((a + b) / 2 for a, b in zip(us, us[1:]))}: pil(f, at(u, f), F + 0.55, 55.6, 0.7); pil(f, at(u, f), 56.6, 62.5, 0.7)
        f.string(0, f.L, 55.7, TRIM, 0.5, 0.24); cornice(f, 63.2); end(f)
        for u in us if len(us) < 3 else (9.7, 16.4): keel(f, at(u, f), 1.45 if len(us) < 3 else 3.0, 63.25)
    # the arm: a gable 68 high, a great round window over three slender ones, the porch before it
    f = fr(*AB(-6.4, 6.4, 14.0), [(0, 64.2), (6.4, 68.0), (12.8, 64.2)], seed=7); m = f.L / 2
    f.cut(m, 6.4, F - 1.0, 51.8, depth=0.3, floor=False)
    for d in (-2.6, 0, 2.6): f.win(m + d, 1.35, 56.4, 61.6 + (0.6 if d == 0 else 0), panes=(2, 5), head='round', rise=0.675, frame=0xcfc6c2, case=0.3, cc=TRIM, cp=0.12, sill=TRIM, depth=0.3, curtain=False, lit=True)
    for x in (0.45, f.L - 0.45): pil(f, x, F + 0.55, 63.6, 0.9, 0.24)
    f.string(0, f.L, 55.4, TRIM, 0.45, 0.24); f.copings(TRIM, 0.45, 0.4, -0.3); end(f, ends='lr')
    f = fr(*AB(-4.2, 4.2, 19.2), [(0, 53.0), (4.2, 56.3), (8.4, 53.0)], seed=9); way_in(f, 4.2, 53)
    for x in (0.4, 8.0): pil(f, x, F + 0.55, 52.8, 0.7, 0.2)
    keel(f, 4.2, 2.3, 51.9, 0.0); f.copings(TRIM, 0.4, 0.35, -0.3); end(f, ends='lr')
    for u, n in ((-4.2, -1), (4.2, 1)):                                  # (the porch's sides)
        a, b = (u, 14.0 * g), (u, 19.2 * g); f = fr(*((a, b) if n * g < 0 else (b, a)), 53.0, seed=11); f.win(f.L / 2, 1.2, 48.4, 51.4, panes=(2, 3), head='round', rise=0.6, frame=0xcfc6c2, case=0.26, cc=TRIM, cp=0.1, sill=TRIM, depth=0.25, curtain=False); cornice(f, 53.0, 0.45, 0.3); end(f)
    # the steps in its outline: the arm's return, the low part's, the side of the apse
    for (u, v0, v1, n, y, y0) in ((-6.4, 13.2, 14.0, -1, 64.2, G), (6.4, 13.2, 14.0, 1, 64.2, G), (-12.5, 0.0, 13.2, -1, 63.2, 52.6)):
        a, b = (u, v0 * g), (u, v1 * g); f = fr(*((a, b) if n * g < 0 else (b, a)), y, y0=y0, plinth=y0 == G, seed=13)
        if y0 > G: [small(f, abs(q - f.a[1] * g), 57.6) for q in (8.2, 9.7, 11.2)]; cornice(f, y)
        end(f)
    a, b = (-23.4, 4.2 * g), (-23.4, 12.7 * g); f = fr(*((a, b) if g > 0 else (b, a)), 53.0, seed=15)
    f = fr(*((b, a) if g < 0 else (a, b)), 53.0, seed=15)
    for q in (6.4, 9.6): big(f, abs(q * g - f.a[1]), 48.0, 1.3, 3.9)
    cornice(f, 53.0); end(f)
    a, b = (20.2, 5.6 * g), (20.2, 13.2 * g); f = fr(*((b, a) if g > 0 else (a, b)), 63.2, seed=17)
    for q in (7.6, 11.0): big(f, abs(q * g - f.a[1])); small(f, abs(q * g - f.a[1]), 57.6)
    pil(f, 0.4 if g > 0 else f.L - 0.4, F + 0.55, 62.5, 0.7); f.string(0, f.L, 55.7, TRIM, 0.5, 0.24); cornice(f, 63.2); end(f)
# west: the porch, the wall it stands before, the high west arm with its three bell arches and a great gable
f = fr((-28.2, -4.2), (-28.2, 4.2), [(0, 53.0), (4.2, 56.3), (8.4, 53.0)], seed=21); way_in(f, 4.2, 53)
for x in (0.4, 8.0): pil(f, x, F + 0.55, 52.8, 0.7, 0.2)
keel(f, 4.2, 2.3, 51.9, 0.0); f.copings(TRIM, 0.4, 0.35, -0.3); end(f, ends='lr')
for v, ab in ((-4.2, ((-23.4, -4.2), (-28.2, -4.2))), (4.2, ((-28.2, 4.2), (-23.4, 4.2)))):
    f = fr(*ab, 53.0, seed=23); f.win(f.L / 2, 1.2, 48.4, 51.4, panes=(2, 3), head='round', rise=0.6, frame=0xcfc6c2, case=0.26, cc=TRIM, cp=0.1, sill=TRIM, depth=0.25, curtain=False); cornice(f, 53.0, 0.45, 0.3); end(f)
f = fr((-16.5, -6.5), (-16.5, 6.5), [(0, 64.2), (6.5, 68.0), (13, 64.2)], y0=52.6, plinth=False, seed=25)
for d in (-3.2, 0, 3.2): f.win(6.5 + d, 1.9, 56.0, 61.4 + (0.7 if d == 0 else 0), panes=(2, 5), head='round', rise=0.95, frame=0xcfc6c2, case=0.35, cc=TRIM, cp=0.14, sill=TRIM, depth=0.4, curtain=False, lit=True)
for x in (0.45, 12.55): pil(f, x, 53.6, 63.6, 0.9, 0.24)
f.copings(TRIM, 0.45, 0.4, -0.3); end(f, ends='lr')
for v, ab in ((-6.5, ((-12.5, -6.5), (-16.5, -6.5))), (6.5, ((-16.5, 6.5), (-12.5, 6.5)))): f = fr(*ab, 64.2, y0=52.6, plinth=False, seed=27); small(f, 1.2, 57.6); small(f, 2.8, 57.6); cornice(f, 64.2); end(f)
# east: the high gable and the apse of three sides under it
f = fr((20.2, 5.6), (20.2, -5.6), [(0, 64.6), (5.6, 68.0), (11.2, 64.6)], y0=52.4, plinth=False, seed=29)
for d in (-2.6, 0, 2.6): f.win(5.6 + d, 1.35, 56.6, 61.4 + (0.6 if d == 0 else 0), panes=(2, 5), head='round', rise=0.675, frame=0xcfc6c2, case=0.3, cc=TRIM, cp=0.12, sill=TRIM, depth=0.3, curtain=False, lit=True)
f.copings(TRIM, 0.45, 0.4, -0.3); end(f, ends='lr')
AP = [(20.2, 5.6), (23.2, 5.6), (26.2, 2.4), (26.2, -2.4), (23.2, -5.6), (20.2, -5.6)]
for i, (a, b) in enumerate(zip(AP, AP[1:])):
    f = fr(a, b, 53.2, seed=31 + i)
    if i in (1, 2, 3): big(f, f.L / 2, 47.6, 1.3, 4.0)
    for x in (0.3, f.L - 0.3): pil(f, x, F + 0.55, 52.6, 0.5, 0.16)
    cornice(f, 53.2); end(f)

# the roofs: a car that lands on them stands on the same planes
def plane(p, col=ROOF, part='metal', drive=True, over=0.0):
    a, b, c = (np.array(q) for q in p[:3]); n = np.cross(b - a, c - a); n = n if n[2] > 0 else -n; P_ = [tuple(q) for q in p]
    s.face(part, P_, col, tuple(n)); g = lambda u, v: float(a[2] - (n[0] * (u - a[0]) + n[1] * (v - a[1])) / n[2])
    if drive: H.roofs.append(dict(p=[q[:2] for q in P_], y=g))
def gable(axis, c0, c1, half, ye, yr, over=0.45):
    """Two slopes along an axis (0 u, 1 v) from c0 to c1."""
    for g in (-1, 1): q = [(c0, g * (half + over), ye - over * (yr - ye) / half), (c1, g * (half + over), ye - over * (yr - ye) / half), (c1, 0, yr), (c0, 0, yr)]; plane([(a, b, y) if axis == 0 else (b, a, y) for a, b, y in q])
for g in (-1, 1): gable(1, *sorted((g * 14.0, g * 6.8)), 6.4, 64.2, 68.0); gable(1, *sorted((g * 19.4, g * 14.0)), 4.2, 53.0, 56.3, 0.3)
gable(0, -16.6, -6.8, 6.5, 64.2, 68.0); gable(0, 6.8, 20.4, 5.8, 64.6, 68.0); gable(0, -28.4, -23.2, 4.2, 53.0, 56.3, 0.3)
for g in (-1, 1):
    for u0, u1, hi in ((-12.6, -6.4, 65.4), (6.4, 20.3, 65.4)): plane([(u0, g * 13.5, 63.2), (u1, g * 13.5, 63.2), (u1, g * 5.6, hi), (u0, g * 5.6, hi)])
    plane([(-23.7, g * 13.0, 53.0), (-12.5, g * 13.0, 53.0), (-12.5, g * 4.0, 55.0), (-23.7, g * 4.0, 55.0)])
plane([(-23.7, -4.0, 55.0), (-12.5, -4.0, 55.0), (-12.5, 4.0, 55.0), (-23.7, 4.0, 55.0)])
for a, b in zip(AP, AP[1:]): c = (20.2, 0, 55.6); plane([(*a, 53.2), (*b, 53.2), c])

# ---- drums, onions, crosses
ONION = [(5.3, 0), (6.05, 1.1), (6.45, 2.4), (6.3, 3.7), (5.5, 5.1), (4.2, 6.4), (2.9, 7.5), (1.7, 8.6), (0.9, 9.6), (0.42, 10.5), (0.3, 11.2)]
def cross(u, v, y, z):
    s.lathe('lamp', u, v, [(0.05, y - 0.1), (0.42 * z, y + 0.35 * z), (0.05, y + 0.8 * z)], GILT, 8)
    s.box('lamp', u - 0.09 * z, u + 0.09 * z, v - 0.09 * z, v + 0.09 * z, y + 0.6 * z, y + 4.6 * z, GILT, 'b')
    for h, w in ((3.4, 1.0), (4.0, 0.55)): s.box('lamp', u - 0.08 * z, u + 0.08 * z, v - w * z, v + w * z, y + h * z, y + (h + 0.18) * z, GILT, '')
    s.bar('lamp', (u, v - 0.65 * z, y + 2.1 * z), (u, v + 0.65 * z, y + 1.6 * z), 0.16 * z, 0.16 * z, GILT)
def drum(u, v, r, y0, y1, n, w, h, z, base=None):
    """A drum of n sides with a slender window in each, a ring of small gables at its foot, an onion z times the middle one, its cross."""
    P_ = [(u + r * math.cos(math.pi * (2 * i + 1) / n), v + r * math.sin(math.pi * (2 * i + 1) / n)) for i in range(n)]
    for i in range(n):
        f = fr(P_[(i + 1) % n], P_[i], y1, TRIM, y0=y0, plinth=False, seed=41 + i, foot=0.95)
        o = f.cut(f.L / 2, w, y0 + (y1 - y0) * 0.2, y0 + (y1 - y0) * 0.2 + h, 'round', w / 2, 0.25); f.glaze(o, 0.25, lit=n > 8, curtain=False)
        f.box('plaster', -0.12, 0.12, -0.05, 0.14, y0, y1 - 0.4, TRIM, 'b'); f.string(0, f.L, y1 - 0.75 * z - 0.1, TRIM, 0.3 * z + 0.06, 0.18 * z + 0.05); f.string(0, f.L, y1 - 0.3 * z - 0.1, TRIM, 0.34 * z + 0.08, 0.36 * z + 0.05); end(f)
    s.lathe('metal', u, v, [(r * 1.08, y1 - 0.05), *((a * z * 0.9, y1 + b * z * 0.9) for a, b in ONION)], DOME, 20 if n > 8 else 14, cap=False); cross(u, v, y1 + 11.1 * z * 0.9, max(0.62, z * 0.95))
C8 = [(7.0, -3.4), (7.0, 3.4), (3.4, 7.0), (-3.4, 7.0), (-7.0, 3.4), (-7.0, -3.4), (-3.4, -7.0), (3.4, -7.0)]
for a, b in zip(C8, C8[1:] + C8[:1]):                                    # (the middle drum's eight-sided foot, a gable on each side)
    f = fr(b, a, 71.4, y0=64.4, plinth=False, seed=61); f.string(0, f.L, 69.2, TRIM, 0.4, 0.2); f.done((), '', cap=False); keel(f, f.L / 2, min(3.1, f.L / 2 - 0.05), 69.7, 1.6)
s.lathe('metal', 0, 0, [(7.3, 71.3), (5.0, 72.7)], ROOF, 16, cap=False)
drum(0, 0, 5.0, 72.4, 79.6, 12, 1.25, 4.6, 1.0)
for u in (-9.3, 9.3):
    for v in (-9.2, 9.2): s.lathe('metal', u, v, [(3.4, 64.0), (3.2, 65.4), (2.35, 65.9)], ROOF, 12, cap=False); drum(u, v, 2.3, 65.6, 72.2, 8, 0.8, 3.4, 0.5)
H.roofs += [dict(p=C8, y=71.5), dict(p=[(5.4 * math.cos(math.pi * i / 6), 5.4 * math.sin(math.pi * i / 6)) for i in range(12)], y=84.0)]
# the steps: pink granite between two low walls, felt as a slope
for d in ways:
    l, w = d['line'], DW / 2 + 0.1; y = lambda t, d=d: F + (d['g'] - F) * t / FAR; n = 14; m = d['s']
    for i in range(n):
        a, b = FAR * i / n, FAR * (i + 1) / n
        s.face('stone', [l.P(m - w, a, y(a)), l.P(m + w, a, y(a)), l.P(m + w, b - 0.09, y(b - 0.09)), l.P(m - w, b - 0.09, y(b - 0.09))], dim(0xb59a94, 0.95 + 0.08 * (i % 2)), (0, 0, 1)); s.face('stone', [l.P(m - w, b - 0.09, y(b - 0.09)), l.P(m + w, b - 0.09, y(b - 0.09)), l.P(m + w, b, y(b)), l.P(m - w, b, y(b))], 0x8f6f6b, (0, 0, 1))
    for g in (-1, 1):
        a, b = sorted((m + g * w, m + g * (w + 0.7)))
        for o0, o1, h in ((0.0, 3.0, 0.95), (3.0, 5.6, 0.6)): Y = max(y(o0) - 0.0, y(o1)) + h - 0.35; l.block(s, 'stone', a, b, o0, o1, G - 0.4, Y, STONE, 'b'); l.block(s, 'stone', a - 0.06, b + 0.06, o0 - 0.0, o1 + 0.06, Y, Y + 0.12, 0xb08a86, 'b'); post(*l.p((a + b) / 2, (o0 + o1) / 2), 0.35, (o1 - o0) / 2, Y + 0.12, l.d)

# ================================================================ inside
k = kit('in')
CREAM, LILAC, SKY, ROSE, GOLD_, WINE, TEAL = 0xf0e4d6, 0xc9bfe0, 0x8fa3d6, 0xe7b7ab, 0xd3a548, 0x8d3f4d, 0x5f9ea0
GLASS_ = (0xf3c9a0, 0xe9a7b5, 0xb79fe0, 0x8fb7e6, 0xf6dfae, 0xd58fb0)
E1, E2, IN, WE, IC, EE = 5.45, 7.35, 12.0, -11.6, 12.2, 19.4             # the crossing's half, the pillars' far side, the walls inside, the west wall, the icon screen, the altar's end
SP, CR = 57.4, 57.4 + 5.45                                               # the vaults' springing, their crown
tile = lambda i, j: (0xe9ded2, 0xd9b9ae, 0xc6b6cf)[(0 if (i + j) % 2 else 1 if (i // 2 + j // 2) % 3 else 2)]
NAOS, NART = R(WE - 0.02, -IN, IC, IN), R(-22.2, -11.6, -12.9, 11.6)
hall(NAOS, 'lit slabs', tile, None, 1.0, cy=57.0, name='naos')
hall(NART, 'lit slabs', lambda i, j: 0xd9cdc4 if (i + j) % 2 else 0xb9a3a8, 0xe6dcea, 1.1, cy=52.0, csize=1.6, name='narthex')
PORCH = [(R(-28.15, -3.2, -22.2, 3.2), 0), (R(-3.2, -19.15, 3.2, -12.0), 1), (R(-3.2, 12.0, 3.2, 19.15), 1), (R(-12.9, -3.6, WE, 3.6), 0), *[(R(-12.9, min(g * 7.7, g * 11.5), WE, max(g * 7.7, g * 11.5)), 0) for g in (-1, 1)]]
for p, ax in PORCH[:3]:
    hall(p, 'lit slabs', lambda i, j: 0xcfc2bc if (i + j) % 2 else 0xb39a9c, 0xe6dcea, 1.1, cy=51.6, csize=1.4)
    a = p.bounds
    for l in sides(list(p.exterior.coords[:-1])):
        if abs(l.d[ax]) < 0.5: continue
        q = Line(l.a, l.b, l.I[:2]); inner(k, q, 0, q.L, F, 51.6, 'lit render', CREAM, 1.5, (1.3, 3.0)); q.block(k, 'lit render', 0, q.L, 0, 0.05, F, F + 1.2, WINE, 'azbi'); both(l.a, l.b, l.n, 55.0)
        picture(k, q, q.L * 0.62, F + 1.9, 1.0, 1.5, (0x3d5b8c, 0xd9a35a, 0x8d3f4d)); H.lamps.append((*q.p(q.L / 2, 1.6), 50.6, 12))
for p, ax in PORCH[3:]: hall(p, 'lit slabs', 0xb9a3a8, None, 1.1)
H.ceil = 52.0
# the leaves of the three doors, folded back
for d in ways:
    l = d['line']
    for g in (-1, 1): leaf_open(k, l, d['s'] + g * (DW / 2 + 0.12), 1.9, F, F + 4.6, DOOR)
    x = d['s']; q = Line(l.p(x + 3.2, -0.92), l.p(x - 3.2, -0.92), l.I[:2]); arched(q, F, 51.6, [(1.0, 5.4, F + 2.8, 2.2)], 'lit render', CREAM, solid=False)

def star(k, p, r, col=0xf4e2a8): u, v, y = p; k.box('lamp', u - r, u + r, v - r, v + r, y - 0.03, y, col, 'tuvz')
# ---- narthex: three arches to the church, windows, a stall with candles, the stair up to the choir
nw = Line((-12.9, -11.6), (-12.9, 11.6), (-1, 0)); ne = Line((WE, -IN), (WE, IN), (1, 0)); ARCHES = [(1.0, 4.2), (8.2, 15.0), (19.0, 22.2)]
arched(nw, F, 52.0, [(a, b, F + (3.4 if b - a > 5 else 2.9), 2.4 if b - a > 5 else 1.6) for a, b in ARCHES], 'lit render', CREAM, th=1.3, foot=(1.2, WINE), solid=False)
off = IN - 11.6; arched(ne, F, 52.4, [(a + off, b + off, F + (3.4 if b - a > 5 else 2.9), 2.4 if b - a > 5 else 1.6) for a, b in ARCHES], 'lit render', CREAM, foot=(1.2, WINE), solid=False)
x = 0.0
for a, b in [*ARCHES, (nw.L, nw.L)]:                                     # (the wall between: solid but for its three ways)
    if a - x > 0.1: post(-12.25, -11.6 + (x + a) / 2, 0.65, (a - x) / 2, 52.0)
    if b > a: both((-12.9, -11.6 + a), (-12.9, -11.6 + b), (-1, 0), 52.0, F + 4.6); both((WE, -11.6 + a), (WE, -11.6 + b), (1, 0), 52.0, F + 4.6)
    x = b
for l in (Line((-22.2, 3.2), (-22.2, 11.6), (1, 0)), Line((-22.2, -11.6), (-22.2, -3.2), (1, 0)), Line((-22.2, 11.6), (-12.9, 11.6), (0, -1)), Line((-22.2, -11.6), (-12.9, -11.6), (0, 1))):
    inner(k, l, 0, l.L, F, 52.0, 'lit render', CREAM, 1.5, (1.3, 3.2)); l.block(k, 'lit render', 0, l.L, 0, 0.05, F, F + 1.2, WINE, 'azbi'); both(l.a, l.b, l.n, 53.0)
    for x in np.linspace(0, l.L, 4)[1:-1] if l.L > 8.5 else (2.2, 5.8): stained(k, l, x, 1.2, F + 2.7, F + 6.0, GLASS_, n=2, power=9)
q = Line((-22.2, -3.2), (-22.2, 3.2), (1, 0)); q.sheet(k, 'lit render', 0, q.L, 51.6, 52.0, CREAM)
for u in (-20.0, -17.5, -15.0): k.box('lit render', u - 0.25, u + 0.25, -11.6, 11.6, 51.6, 52.0, ROSE, 't')
chandelier(k, -17.5, 0, 49.9, 0.9, 52.0, 1, power=34); [pendant(k, -17.5, v, 49.6, 52.0, 0.4, power=26, shade=GOLD_) for v in (-8, 8)]
stall = Line((-20.8, 11.0), (-15.6, 11.0), (0, -1)); counter(k, stall, 0, 5.2, 0x7a4a36, WHITE, 0.4, 1.1); post(-18.2, 10.6, 2.6, 0.5, F + 1.1)
for x in np.arange(0.3, 5.0, 0.22): p = stall.P(x, 0.75, F + 1.05); k.box('lit render', p[0] - 0.05, p[0] + 0.05, p[1] - 0.2, p[1] + 0.2, F + 1.05, F + 1.12 + 0.1 * (int(x * 9) % 3), (0xf3dca0, 0xc98a4c, 0xe9b7a8)[int(x * 7) % 3], 'b')

# ---- the four pillars, the walls between arms and corners, the vaults, the pendentives
for a in (-1, 1):
    for b in (-1, 1):
        c, d, r = a * 6.4, b * 6.4, 0.95
        for y0, y1, w, col in ((F, F + 0.5, r + 0.12, 0x6d4f58), (F + 0.5, F + 2.6, r, WINE), (F + 2.6, F + 2.8, r + 0.06, GOLD_), (F + 2.8, 50.6, r, CREAM), (50.6, 52.8, r, CREAM), (52.8, 53.2, r + 0.1, GOLD_)): k.box('lit render', c - w, c + w, d - w, d + w, y0, y1, col, 'b' if y1 > F + 1 else 'b')
        post(c, d, r + 0.05, r + 0.05, 57.0)
        for n in ((-a, 0), (0, -b)):                                     # (an icon on each side that looks to the middle)
            l = Line((c + n[0] * r - n[1] * r, d + n[1] * r + n[0] * r), (c + n[0] * r + n[1] * r, d + n[1] * r - n[0] * r), n); H.icons = getattr(H, 'icons', []) + [(l, l.L / 2, F + 3.2, 1.25, 2.3)]
for ax in (0, 1):
    W_ = lambda s, t: (s, t) if ax == 0 else (t, s)                      # (s along the arm, t across)
    for g in (-1, 1):
        e = (WE if g < 0 else IC) if ax == 0 else g * IN; a0, a1 = sorted((g * E1, e)); o0, o1 = sorted((g * E2, e))
        for t in (-1, 1):
            for w, n, top in ((E1, -t, SP), (E2, t, 57.0)):
                l = Line(W_(a0, t * w), W_(a1, t * w), W_(0, n)); h = [(o0 - a0, o1 - a0, 53.0, (o1 - o0) / 2)]
                arched(l, 53.0, top, h, 'lit render', CREAM if n == -t else 0xe9ddd6, th=0.96 if n == -t else 0.94, solid=False, soffit=ROSE); both(l.p(o0 - a0), l.p(o1 - a0), l.n, 60.0, 53.6)
                l.block(k, 'lit render', 0, l.L, 0, 0.14, top - 0.42, top, GOLD_, 'i') if n == -t else None
        b1 = e if ax == 1 or g < 0 else EE
        barrel(k, W_(g * (E1 - 0.14), 0), W_(b1, 0), E1, SP, 'lit render', lambda j, i: GOLD_ if j % 4 == 0 and i in (3, 8) else SKY if 2 <= i <= 9 else LILAC, step=1.6)
for a in (-1, 1):
    for b in (-1, 1): hall(R(*sorted((a * E2, WE if a < 0 else IC))[:1], min(b * E2, b * IN), *sorted((a * E2, WE if a < 0 else IC))[1:], max(b * E2, b * IN)), None, 0, SKY, cy=57.0, csize=1.5)
RI = 4.45                                                                # the drum inside
def ring_at(t):
    """Round the square under the dome: how far out the crossing's arches are that way, and how high their backs."""
    c, d = math.cos(t), math.sin(t); m = E1 / max(abs(c), abs(d)); x = m * min(abs(c), abs(d)); return m, SP + math.sqrt(max(0.0, E1 * E1 - x * x))
N_ = 24; T_ = [2 * math.pi * i / N_ + math.pi / 4 for i in range(N_ + 1)]
for t0, t1 in zip(T_, T_[1:]):
    P0, P1 = [], []
    for t, L_ in ((t0, P0), (t1, P1)):
        m, y = ring_at(t); L_ += [(m * math.cos(t) * (1 - q) + RI * math.cos(t) * q, m * math.sin(t) * (1 - q) + RI * math.sin(t) * q, y + (63.6 - y) * (q ** 0.62)) for q in (0, 0.33, 0.67, 1)]
    c = -math.cos((t0 + t1) / 2), -math.sin((t0 + t1) / 2)
    for i in range(3): k.face('lit render', [P0[i], P1[i], P1[i + 1], P0[i + 1]], (0xd9a7a0, ROSE, 0xe9c9a8)[i], (*c, -0.6))
q_ = lambda t, r, y: (r * math.cos(t), r * math.sin(t), y)
D_ = [math.pi * i / 12 for i in range(25)]
for i, (a, b) in enumerate(zip(D_, D_[1:])):
    n = (-math.cos((a + b) / 2), -math.sin((a + b) / 2), 0)
    for y0, y1, r0, r1, col in ((63.6, 64.4, RI, RI, GOLD_), (64.4, 67.6, RI, RI, SKY), (67.6, 70.8, RI, RI, SKY), (70.8, 72.6, RI, RI, CREAM), (72.6, 73.0, RI - 0.12, RI - 0.12, GOLD_), (73.0, 78.2, RI, RI, LILAC), (78.2, 78.6, RI - 0.12, RI - 0.12, GOLD_)): k.face('lit render', [q_(a, r0, y0), q_(b, r0, y0), q_(b, r1, y1), q_(a, r1, y1)], col, n)
    for (h0, r0), (h1, r1) in zip([(78.6, RI), (80.4, 4.0), (81.8, 3.0), (82.7, 1.6), (83.0, 0.0)], [(80.4, 4.0), (81.8, 3.0), (82.7, 1.6), (83.0, 0.0)]): k.face('lit render', [q_(a, r0, h0), q_(b, r0, h0), q_(b, r1, h1), q_(a, r1, h1)][: 4 if r1 else 3], 0x6f86cf if (i // 2 + int(h0)) % 2 else SKY, (n[0], n[1], -0.9))
    if i % 2 == 0: l = Line(q_(a, RI - 0.03, 0)[:2], q_(D_[i + 1], RI - 0.03, 0)[:2], n[:2]); stained(k, l, l.L / 2, 0.86, 73.9, 77.7, GLASS_, n=2, rows=4)
for t in range(8): a = math.pi * t / 4; H.lamps += [(3.6 * math.cos(a), 3.6 * math.sin(a), 75.5, 16), (3.4 * math.cos(a), 3.4 * math.sin(a), 66.0, 12)]

# ---- the ends of the arms: windows over the doors north and south, the choir over the west way, the altar's end
for g in (-1, 1):
    l = Line((-IN, g * IN), (IC, g * IN), (0, -g)); at = lambda u: u + IN
    arched(l, F, 57.2, [(at(-2.6), at(2.6), F + 3.2, 2.6)], 'lit render', CREAM, th=1.95, foot=(1.2, WINE), solid=False); lunette(k, l, at(0), E1 + 0.12, 57.2, 'lit render', LILAC)
    for u0, u1 in ((-IN, -2.6), (2.6, IC)): both((u0, g * IN), (u1, g * IN), (0, g), 63.0)
    both((-2.6, g * IN), (2.6, g * IN), (0, g), 63.0, F + 4.8)
    for u, w, y0, y1 in ((-2.4, 1.5, 53.6, 58.6), (0, 1.7, 53.6, 60.4), (2.4, 1.5, 53.6, 58.6), (-9.5, 1.5, F + 3.4, F + 8.4), (9.7, 1.5, F + 3.4, F + 8.4)): stained(k, l, at(u), w, y0, y1, GLASS_, power=26)
    l.block(k, 'lit render', at(-E1), at(E1), 0, 0.12, 52.5, 52.9, GOLD_, 'i')
l = ne; at = lambda v: v + IN                                            # (the west wall: the choir's opening, its balcony, icons at its sides)
arched(l, 52.4, 58.4, [(at(-3.6), at(3.6), 55.2, 3.0)], 'lit render', CREAM, th=0.6, solid=False, size=1.8)
lunette(k, l, at(0), E1 + 0.12, 58.4, 'lit render', LILAC, rise=CR - 58.4 + 0.02)
l.block(k, 'lit wood', at(-4.2), at(4.2), 0, 0.9, 52.1, 52.4, 0x6b4a34, 'i'); l.block(k, 'lit wood', at(-4.2), at(4.2), 0.8, 0.9, 52.4, 53.5, 0x7a5a40, 'b')
for x in np.arange(-4.0, 4.05, 0.5): l.block(k, 'lit wood', at(x) - 0.05, at(x) + 0.05, 0.9, 0.98, 52.4, 53.6, GOLD_, 'b')
box_ = Line((-16.0, -4.0), (-16.0, 4.0), (1, 0)); inner(k, box_, 0, 8, 52.2, 60.0, 'lit render', ROSE, 1.6); [k.face('lit render', [(-16.0, g * 4, 52.2), (WE, g * 4, 52.2), (WE, g * 4, 60), (-16, g * 4, 60)], ROSE, (0, -g, 0)) for g in (-1, 1)]; k.face('lit render', [(-16, -4, 60), (WE, -4, 60), (WE, 4, 60), (-16, 4, 60)], LILAC, (0, 0, -1)); k.face('lit boards', [(-16, -4, 52.2), (WE, -4, 52.2), (WE, 4, 52.2), (-16, 4, 52.2)], 0xa87f5c, (0, 0, 1))
[stained(k, box_, 4 + d, 1.5, 53.6, 58.6, GLASS_, power=16) for d in (-2.4, 0, 2.4)]
ae = Line((EE, -E1), (EE, E1), (-1, 0)); ae.sheet(k, 'lit render', 0, ae.L, 53.0, SP, 0xe3c48a); lunette(k, ae, E1, E1 + 0.12, SP, 'lit render', 0xe9cf9a)
[stained(k, ae, E1 + d, 1.5, 54.6, 60.0 + (1.2 if d == 0 else 0), GLASS_, power=24) for d in (-2.6, 0, 2.6)]
for g in (-1, 1): l = Line((IC, g * E1), (EE, g * E1), (0, -g)); l.sheet(k, 'lit render', 0, l.L, 53.0, SP, CREAM)

# ---- icons: a saint is a halo, a head and a robe on gold
ROBE = (0x7d2f45, 0x2f4d86, 0x3d6b5a, 0x8a5a2f, 0x5d3f7d, 0x9c3b34, 0x35608f)
def icon(l, x, y, w, h, i=0, arch=True, frame=GOLD_):
    """An icon in its gilded frame on a wall, x its middle, y its foot."""
    l.block(k, 'lit wood', x - w / 2 - 0.1, x + w / 2 + 0.1, 0, 0.1, y - 0.1, y + h + 0.1, frame, 'i'); P_ = lambda a, b: l.P(x + a * w, 0.115, y + b * h); q = lambda a, b: l.P(x + a * w, 0.125, y + b * h); z = lambda a, b: l.P(x + a * w, 0.135, y + b * h)
    k.face('lit render', [P_(-0.5, 0), P_(0.5, 0), P_(0.5, 1), P_(-0.5, 1)], 0xe6bd62, l.N); c = ROBE[i % 7]; r = 0.2 * w
    k.face('lit render', [q(-0.34, 0.02), q(0.34, 0.02), q(0.3, 0.5), q(0.12, 0.64), q(-0.12, 0.64), q(-0.3, 0.5)], c, l.N); k.face('lit render', [z(-0.1, 0.04), z(0.13, 0.04), z(0.07, 0.6), z(-0.05, 0.6)], mixed(c, 0xe9cfa0, 0.45), l.N)
    hy = 0.76; R_ = lambda rr, o: [l.P(x + rr * math.cos(t), o, y + hy * h + rr * math.sin(t)) for t in np.arange(0, 6.28, math.pi / 4)]
    k.face('lit render', R_(r * 1.25, 0.12), 0xfbe7a4, l.N); k.face('lit render', R_(r * 0.72, 0.137), 0x9a6a4c, l.N)
for i, (l, *a) in enumerate(H.icons): icon(l, *a, i)
# the icon screen: a carved gilded wall of three tiers, the royal doors in its middle, a screen before each side altar
def screen(l, w0, w1, top, tiers, doors_, seed=0):
    m = (w0 + w1) / 2; l.block(k, 'lit wood', w0, w1, -0.3, 0.0, F, top, 0xa9803a, 'ib'); both(l.p(w0), l.p(w1), l.n, top)
    for y0, y1, n in tiers:
        step = (w1 - w0) / n
        for j in range(n + 1): x = w0 + step * j; x = min(w1 - 0.11, max(w0 + 0.11, x)); l.block(k, 'lit wood', x - 0.11, x + 0.11, 0, 0.22, y0, y1, GOLD_, 'bi'); l.block(k, 'lit wood', x - 0.17, x + 0.17, 0, 0.28, y1 - 0.3, y1 - 0.05, 0xe9c063, 'i')
        l.block(k, 'lit wood', w0, w1, 0, 0.34, y1 - 0.05, y1 + 0.2, 0xe9c063, 'i')
        for j in range(n):
            x = w0 + step * (j + 0.5)
            if y0 < F + 1 and doors_ and abs(x - m) < step * 0.6:        # the royal doors: two leaves of openwork, light behind them
                l.sheet(k, 'lamp', x - step / 2 + 0.2, x + step / 2 - 0.2, F + 0.1, y1 - 0.5, 0xc9574f, 0.02, True)
                for a in (-1, 1):
                    for r in range(5): l.block(k, 'lit wood', *sorted((x + a * 0.03, x + a * (step / 2 - 0.18))), 0.04, 0.12, F + 0.15 + r * 0.72, F + 0.3 + r * 0.72, 0xe9c063, 'i')
                    for t in (0.03, step / 4, step / 2 - 0.2): l.block(k, 'lit wood', *sorted((x + a * t, x + a * (t + 0.1))), 0.04, 0.13, F + 0.1, y1 - 0.5, 0xe9c063, 'i')
            else: icon(l, x, y0 + 0.35, step - 0.62, y1 - y0 - 0.95, seed + j)
    seed += 1
c = Line((IC, -E1), (IC, E1), (-1, 0)); screen(c, 0, c.L, 53.6, ((F, F + 3.9, 7), (F + 4.1, F + 6.4, 9), (F + 6.6, F + 8.0, 11)), True)
x = c.L / 2; c.block(k, 'lit wood', x - 1.7, x + 1.7, -0.2, 0.1, 53.6, 54.5, GOLD_, 'b'); c.block(k, 'lit wood', x - 0.09, x + 0.09, -0.1, 0.0, 54.5, 57.2, 0xf2cd6e, 'b'); c.block(k, 'lit wood', x - 0.7, x + 0.7, -0.1, 0.0, 56.1, 56.3, 0xf2cd6e, ''); c.block(k, 'lit wood', x - 0.4, x + 0.4, -0.1, 0.0, 56.6, 56.75, 0xf2cd6e, '')
for g in (-1, 1):
    a, b = sorted((g * E1, g * IN)); l = Line((IC, a), (IC, b), (-1, 0)); inner(k, l, 0, l.L, F + 6.0, 57.2, 'lit render', CREAM, 1.6); w = (0.0, l.L); screen(l, *w, F + 6.4, ((F, F + 3.9, 5), (F + 4.1, F + 6.0, 6)), True, 3 + g)
    H.lamps += [(IC - 1.6, g * 9.4, F + 3.4, 16), (IC - 2.2, g * 9.4, F + 6.4, 14)]
for v in (-3.6, 0, 3.6): H.lamps += [(IC - 2.0, v, F + 3.0, 14), (IC - 1.8, v, F + 7.2, 14)]
# four icon boxes, candle stands, the runner, the chandelier
for u, v, w in ((-9.6, -11.3, (0, 1)), (-9.6, 11.3, (0, -1)), (9.7, -11.3, (0, 1)), (9.7, 11.3, (0, -1))):
    l = Line((u - 1.1, v), (u + 1.1, v), w); l.block(k, 'lit wood', 0, 2.2, -0.5, 0.3, F, F + 0.9, 0x8a6430, 'b'); l.block(k, 'lit wood', 0.1, 2.1, -0.5, 0.2, F + 0.9, F + 3.0, GOLD_, 'b'); l.block(k, 'lit wood', -0.05, 2.25, -0.5, 0.35, F + 3.0, F + 3.25, 0xe9c063, ''); icon(l.shifted(0.2), 1.1, F + 1.1, 1.3, 1.7, int(u + v)); post(u, v - w[1] * 0.1, 1.1, 0.45, F + 3.0)
def candles(u, v):
    k.lathe('lit metal', u, v, [(0.3, F), (0.06, F + 0.1), (0.05, F + 0.9), (0.42, F + 0.98), (0.42, F + 1.04)], GOLD_, 10); post(u, v, 0.28, 0.28, F + 1.1)
    for i in range(9): t = i * 0.7; r = 0.32 if i < 8 else 0; p = (u + r * math.cos(t), v + r * math.sin(t)); y = F + 1.04; k.box('lit render', p[0] - 0.018, p[0] + 0.018, p[1] - 0.018, p[1] + 0.018, y, y + 0.22, 0xf3e6c4, 'b'); k.box('lamp', p[0] - 0.02, p[0] + 0.02, p[1] - 0.02, p[1] + 0.02, y + 0.22, y + 0.3, 0xffd58a, 'b')
    H.lamps.append((u, v, F + 1.6, 3.0))
for g in (-1, 1): candles(10.9, g * 1.9); candles(10.9, g * 4.2); candles(7.9, g * 7.9); candles(-7.9, g * 7.9); candles(10.6, g * 8.4)
for a in np.arange(-22.0, 11.0, 1.5): k.face('lit render', [(a, -1.15, F + 0.012), (a + 1.5, -1.15, F + 0.012), (a + 1.5, 1.15, F + 0.012), (a, 1.15, F + 0.012)], 0x9c3f4a, (0, 0, 1)); [k.face('lit render', [(a, g * 1.0 - 0.06, F + 0.016), (a + 1.5, g * 1.0 - 0.06, F + 0.016), (a + 1.5, g * 1.0 + 0.06, F + 0.016), (a, g * 1.0 + 0.06, F + 0.016)], 0xe3bd6a, (0, 0, 1)) for g in (-1, 1)]
for i in range(24):                                                      # (a star laid in the floor under the dome)
    a, b = math.pi * i / 12, math.pi * (i + 1) / 12; r0, r1 = (4.2, 3.2) if i % 2 == 0 else (3.2, 4.2); [k.face('lit render', [(0, 0, F + 0.008), (r0 * z * math.cos(a), r0 * z * math.sin(a), F + 0.008 + (0.001 if z < 1 else 0)), (r1 * z * math.cos(b), r1 * z * math.sin(b), F + 0.008 + (0.001 if z < 1 else 0))], c_, (0, 0, 1)) for z, c_ in ((1.0, 0xb7a0c4), (0.55, 0xe3bd6a if i % 4 < 2 else 0x8d3f4d))]
chandelier(k, 0, 0, F + 6.2, 2.1, 72.0, 3, power=150, n=20)
for a in (-1, 1):
    for b in (-1, 1): chandelier(k, a * 9.6, b * 9.6, F + 5.6, 0.75, 57.0, 1, power=24, n=8)
for u, v in ((0, 9), (0, -9), (-8.6, 0), (8.8, 0)): H.lamps += [(u, v, F + 5.0, 26), (u, v, SP + 1.0, 26)]
for u, v in ((3.4, 3.4), (-3.4, 3.4), (3.4, -3.4), (-3.4, -3.4)): H.lamps += [(u, v, SP + 0.6, 22), (u, v, F + 3.0, 10)]
H.lamps += [(16.5, 0, SP + 1, 30), (-14, 0, 57, 12)]

# from afar: a lit sheet in each open door
far = kit('far')
for d in ways: l = d['line']; o = 0.95; A = [(d['s'] - 2.2 * math.cos(math.pi * i / 8), F + 2.8 + 2.2 * math.sin(math.pi * i / 8)) for i in range(9)]; l.sheet(far, 'lamp', d['s'] - 2.2, d['s'] + 2.2, F, F + 2.8, lambda u, v, y: dim(0xf0c08a, 0.45 if y < F + 1 else 0.62), -o, True); [far.face('lamp', [l.P(a, -o, F + 2.8), l.P(b, -o, F + 2.8), l.P(b, -o, yb), l.P(a, -o, ya)], dim(0xf0c08a, 0.62), l.N, True) for (a, ya), (b, yb) in zip(A, A[1:])]
H.halls += [dict(poly=p, part=None, col=0, ceil=None, y=y, floor=F, plane=None, size=2, csize=2, way=None, cpart='lit render', zone='a', cam=True) for p, y in ((R(-E1, -E1, E1, E1), 63.0), (R(-IN, -E1, IC, E1), 61.0), (R(-E1, -IN, E1, IN), 61.0))]
H.hide = Polygon(OUT).buffer(0.5, join_style=2)
if __name__ == '__main__': finish(ground=44.0, power=0.33, zones={'a': (0, 0, 58, 38)}, free=Polygon(OUT).buffer(0.4, join_style=2))
