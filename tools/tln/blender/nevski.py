"""Alexander Nevsky cathedral on Toompea, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls.

What is measured: the outline, every eave and ridge, the five domes' places and heights (the Land Board's laser scanned model of it, read on a grid by
the metre); the colours, the arched windows in white frames, the gables and the three porches with their doors up granite steps are street photographs'
(they were in the shapes made by hand of 28 Nov 2026 already). What is known of its inside: a cross in a square under five domes, three altars side by
side, each behind its gilded carved icon screen, coloured glass in the altar's windows. What it looks like inside is after 35 photographs (looked at only):
tiles corner to corner, pillars painted in cloth, letters and vines, turquoise vaults, a grey drum, five dark steps to the screen; its pictures are painted by
nevskiart.py. No plan of it was found: the four pillars stand where the middle dome needs them, the porches, the narthex and the choir over it are of the
outline's own sizes. The three doors are where they are, but wider (4.4 m), their steps a ramp under the wheels.

  <python with bpy> tools/tln/blender/nevski.py    # public/data/tln/bake/halls/nevski(in).bin, src/world/tln/halls/nevski.json

Frame: u metres east along the nave from under the middle dome, v metres south, heights the map's own."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
from fronts import Front                                                  # noqa: E402
import nevskiart as pic                                                   # noqa: E402  (its painted picture: icons, vines, tiles)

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

# ================================================================ inside, after 35 photographs of it (2007 to 2019)
# What the church really has: a floor of white, grey and red tiles set corner to corner; four square pillars whose faces are painted as cloth below, a band of
# old Slavonic letters, vines on cream above that run on round the arches, striped columns at their corners; vaults of turquoise; a drum of grey stone paint with
# clear windows; behind five dark steps a carved and gilded screen of icons in two rows, lower ones before the side altars; three coloured windows over it alone.
k = kit('in'); art('nevski'); Z = pic.R; parts.hold(0.1)                  # (its own deep colours in here: wine red, brass, turquoise)
CREAM, PALE, GOLD_, WINE, RED = 0xd9cbb2, 0xb0a9b4, 0xb0822f, 0x662638, 0x8c2c3c
BRASS_ = 0x8a6526                                                          # (a chandelier's own: close under its candles)
TEAL, DEEP, STONE_, DARK_, BAND, PINK = 0x2f7f8e, 0x1d5a74, 0xb7b2c2, 0x45434a, 0xd9bd84, 0xd8b7c2
CLEAR_ = (0xf4f1ea, 0xe9eef4, 0xdfe7f1, 0xf7efe0)
E1, E2, IN, WE, IC = 5.45, 7.35, 12.0, -11.6, 12.2                       # the crossing's half, the pillars' far side, the walls inside, the west wall, the icon screen
SP, CR, PF, PU, AE, AR = 57.4, 57.4 + 5.45, F + 0.75, 10.0, 15.4, 3.95    # the vaults' springing, their crown; the altar's platform, where it begins; the wall behind the altar, half its vault
NAOS, NART = R(WE - 0.02, -IN, IC, IN), R(-22.2, -11.6, -12.9, 11.6)
hall(NAOS, None, None, None, 1.0, cy=57.0, name='naos')
hall(NART, 'lit slabs', lambda i, j: 0xe3ded6 if (i + j) % 2 else 0x9b9089, 0xe9e4ea, 1.0, cy=52.0, csize=1.6, name='narthex')
def floor4(a0, b0, a1, b1, y, m=4.0, step=2.0):
    """The tiled floor: its picture is 4 m of it, over and over."""
    r = Z['floor']; A, B = [sorted({p, q, *[x for x in np.arange(math.floor(p / step) * step, q, step) if x > p]}) for p, q in ((a0, a1), (b0, b1))]
    for u, U in zip(A, A[1:]):
        for v, V in zip(B, B[1:]):
            s0, t0 = math.floor(u / m + 1e-6), math.floor(v / m + 1e-6); q = [(u, v), (U, v), (U, V), (u, V)]
            k.face(PART[0], [(*p, y) for p in q], parts.PAINT, (0, 0, 1), uv=[((r[0] + r[2] * (p[0] / m - s0)) / 1024, (r[1] + r[3] * (p[1] / m - t0)) / 1024) for p in q])
floor4(WE - 0.02, -IN, PU, IN, F)
PORCH = [(R(-28.15, -3.2, -22.2, 3.2), 0), (R(-3.2, -19.15, 3.2, -12.0), 1), (R(-3.2, 12.0, 3.2, 19.15), 1), (R(-12.9, -3.6, WE, 3.6), 0), *[(R(-12.9, min(g * 7.7, g * 11.5), WE, max(g * 7.7, g * 11.5)), 0) for g in (-1, 1)]]
for p, ax in PORCH[:3]:
    hall(p, 'lit slabs', lambda i, j: 0xd9d4cc if (i + j) % 2 else 0x9b9089, 0xe9e4ea, 1.0, cy=51.6, csize=1.4)
    for l in sides(list(p.exterior.coords[:-1])):
        if abs(l.d[ax]) < 0.5: continue
        q = Line(l.a, l.b, l.I[:2]); inner(k, q, 0, q.L, F, 51.6, 'lit render', CREAM, 1.5, (1.3, 3.0)); q.block(k, 'lit render', 0, q.L, 0, 0.05, F, F + 1.9, WINE, 'azbi'); both(l.a, l.b, l.n, 55.0)
        paint(q, 0, q.L, F + 1.9, F + 2.2, Z['border'], 0.06, wm=1.2); paint(q, q.L * 0.62 - 0.6, q.L * 0.62 + 0.6, F + 2.5, F + 4.2, Z['icon'], 0.06); H.lamps.append((*q.p(q.L / 2, 1.6), 50.6, 12))
for p, ax in PORCH[3:]: hall(p, 'lit slabs', lambda i, j: 0xe3ded6 if (i + j) % 2 else 0x9b9089, None, 1.0)
H.ceil = 52.0
# the leaves of the three doors, folded back
for d in ways:
    l = d['line']
    for g in (-1, 1): leaf_open(k, l, d['s'] + g * (DW / 2 + 0.12), 1.9, F, F + 4.6, DOOR)
    x = d['s']; q = Line(l.p(x + 3.2, -0.92), l.p(x - 3.2, -0.92), l.I[:2]); arched(q, F, 51.6, [(1.0, 5.4, F + 2.8, 2.2)], 'lit render', WINE, solid=False)

# ---- narthex: three arches to the church (wine red, the middle one with its oak doors open), windows, a stall with candles
nw = Line((-12.9, -11.6), (-12.9, 11.6), (-1, 0)); ne = Line((WE, -IN), (WE, IN), (1, 0)); ARCHES = [(1.0, 4.2), (8.2, 15.0), (19.0, 22.2)]
arched(nw, F, 52.0, [(a, b, F + (3.4 if b - a > 5 else 2.9), 2.4 if b - a > 5 else 1.6) for a, b in ARCHES], 'lit render', CREAM, th=1.3, foot=(1.9, WINE), solid=False, soffit=WINE)
off = IN - 11.6; arched(ne, F, 52.4, [(a + off, b + off, F + (3.4 if b - a > 5 else 2.9), 2.4 if b - a > 5 else 1.6) for a, b in ARCHES], 'lit render', PALE, foot=(2.4, WINE), solid=False)
x = 0.0
for a, b in [*ARCHES, (nw.L, nw.L)]:                                     # (the wall between: solid but for its three ways)
    if a - x > 0.1:
        post(-12.25, -11.6 + (x + a) / 2, 0.65, (a - x) / 2, 52.0)
        for l, o in ((nw, 0.0), (ne, off)): paint(l, x + (o if x else 0), a + o + (0.4 if a > 23 and o else 0), F + (1.9 if l is nw else 2.4), F + (2.25 if l is nw else 2.8), Z['border'], 0.045, wm=1.4)
    if b > a: both((-12.9, -11.6 + a), (-12.9, -11.6 + b), (-1, 0), 52.0, F + 4.6); both((WE, -11.6 + a), (WE, -11.6 + b), (1, 0), 52.0, F + 4.6)
    x = b
for v, w in ((-3.35, -1), (3.35, 1)):                                    # (the oak doors to the church, folded into the narthex)
    l = Line((-12.95, v), (-14.75, v), (0, -w)); l.block(k, 'lit wood', 0, 1.8, -0.06, 0.06, F, F + 4.3, 0x7a4a30, 'b'); paint(l, 0.1, 1.7, F + 0.15, F + 2.2, Z['door'], 0.075); paint(l, 0.1, 1.7, F + 2.2, F + 4.2, Z['door'], 0.075); both(l.p(0), l.p(1.8), l.n, F + 4.3)
for l in (Line((-22.2, 3.2), (-22.2, 11.6), (1, 0)), Line((-22.2, -11.6), (-22.2, -3.2), (1, 0)), Line((-22.2, 11.6), (-12.9, 11.6), (0, -1)), Line((-22.2, -11.6), (-12.9, -11.6), (0, 1))):
    inner(k, l, 0, l.L, F, 52.0, 'lit render', CREAM, 1.5, (1.9, 3.2)); l.block(k, 'lit render', 0, l.L, 0, 0.05, F, F + 1.9, WINE, 'azbi'); paint(l, 0, l.L, F + 1.9, F + 2.25, Z['border'], 0.045, wm=1.4); both(l.a, l.b, l.n, 53.0)
    for x in np.linspace(0, l.L, 4)[1:-1] if l.L > 8.5 else (2.2, 5.8): stained(k, l, x, 1.2, F + 2.7, F + 6.0, CLEAR_, n=2, power=9)
q = Line((-22.2, -3.2), (-22.2, 3.2), (1, 0)); q.sheet(k, 'lit render', 0, q.L, 51.6, 52.0, CREAM)
for u in (-20.0, -17.5, -15.0): k.box('lit render', u - 0.25, u + 0.25, -11.6, 11.6, 51.6, 52.0, BAND, 't')
chandelier(k, -17.5, 0, 49.9, 0.9, 52.0, 1, power=34, col=BRASS_); [pendant(k, -17.5, v, 49.6, 52.0, 0.4, power=26, shade=GOLD_) for v in (-8, 8)]
stall = Line((-20.8, 11.0), (-15.6, 11.0), (0, -1)); counter(k, stall, 0, 5.2, 0x5d3b2c, 0x7a4a36, 0.4, 1.1); post(-18.2, 10.6, 2.6, 0.5, F + 1.1)
for x in np.arange(0.3, 5.0, 0.22): p = stall.P(x, 0.75, F + 1.05); k.box('lit render', p[0] - 0.05, p[0] + 0.05, p[1] - 0.2, p[1] + 0.2, F + 1.05, F + 1.12 + 0.1 * (int(x * 9) % 3), (0xf3dca0, 0xc98a4c, 0xe9b7a8)[int(x * 7) % 3], 'b')

# ---- the four pillars
fw = 0
for a in (-1, 1):
    for b in (-1, 1):
        c, d, r = a * 6.4, b * 6.4, 0.95
        for y0, y1, w, col in ((F, F + 0.35, r + 0.14, DARK_), (F + 0.35, 52.8, r, CREAM), (52.8, 53.0, r + 0.06, BAND)): k.box('lit render', c - w, c + w, d - w, d + w, y0, y1, col, 'b')
        post(c, d, r + 0.16, r + 0.16, 57.0)
        for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            l = Line((c + n[0] * r - n[1] * r, d + n[1] * r + n[0] * r), (c + n[0] * r + n[1] * r, d + n[1] * r - n[0] * r), n); inn = n in ((-a, 0), (0, -b)); fw += 1
            paint(l, 0.06, 2 * r - 0.06, F + 0.35, F + 3.7, Z['cloth'], 0.03, step=1.2); paint(l, 0, 2 * r, F + 3.7, F + 4.25, bit(Z['words'], 110 * (fw % 4), 0, 110, 40), 0.05)
            for h in (3.66, 4.25): l.block(k, 'lit render', -0.05, 2 * r + 0.05, 0, 0.1, F + h, F + h + 0.07, GOLD_, 'i')
            p = Z['panel']; paint(l, 0.12, 2 * r - 0.12, F + 4.32, SP if inn else 52.8, p if inn else bit(p, 0, 456 - 250, 128, 250), 0.03, step=1.3)
        for g in (-1, 1):
            for h in (-1, 1):                                            # (a column at each corner: wine red below the letters, striped blue, red and white above; those to the middle run on up to the arches)
                u, v = c + g * (r - 0.02), d + h * (r - 0.02); inn = g == -a or h == -b; k.box('lit render', u - 0.09, u + 0.09, v - 0.09, v + 0.09, F + 0.35, F + 3.66, RED, 'bt')
                for n, l in (((g, 0), Line((u + g * 0.09, v - 0.09), (u + g * 0.09, v + 0.09), (g, 0))), ((0, h), Line((u - 0.09, v + h * 0.09), (u + 0.09, v + h * 0.09), (0, h)))): paint(l, 0, 0.18, F + 4.32, SP if inn else 52.8, Z['candy'], 0.0, hm=1.6, step=1.6)
def vine(P, L, w, m=5.7): [lay(lambda x, y, j=j: P(1 - x if j % 2 else x, (j + (y if j < n / 2 else 1 - y)) * 1.0 / n), Z['arch'], w, L / n, step=1.4, out=lambda x, y: (0, 0, -1)) for n in (max(1, round(L / m)),) for j in range(n)]
def ringed(P, n, w, m=5.7, L=None):
    """The painted vine round an arch: P(across, round it 0 to 1) -> where, looking to its middle."""
    N = max(1, round(L / m))
    for j in range(N):
        def G(x, y, j=j): return P(x, (j + y) / N)
        lay(G, Z['arch'], w, L / N, step=1.3, out=lambda x, y, j=j: n((j + y) / N))
for ax in (0, 1):
    W_ = lambda s, t: (s, t) if ax == 0 else (t, s)                      # (s along the arm, t across)
    for g in (-1, 1):
        e = (WE if g < 0 else IC) if ax == 0 else g * IN; a0, a1 = sorted((g * E1, e)); o0, o1 = sorted((g * E2, e))
        for t in (-1, 1):
            for w, n, top in ((E1, -t, SP), (E2, t, 57.0)):
                l = Line(W_(a0, t * w), W_(a1, t * w), W_(0, n)); h = [(o0 - a0, o1 - a0, 53.0, (o1 - o0) / 2)]
                arched(l, 53.0, top, h, 'lit render', PALE, th=0.96 if n == -t else 0.94, solid=False, soffit=BAND); both(l.p(o0 - a0), l.p(o1 - a0), l.n, 60.0, 53.6)
                # (the narrow gold vine round the opening to the side)
                m_, h_ = (o0 + o1) / 2 - a0, (o1 - o0) / 2; A = lambda q, z, l=l, m_=m_, h_=h_: l.P(m_ - (h_ + 0.55 * z) * math.cos(math.pi * q), 0.03, 53.0 + (h_ + 0.55 * z) * math.sin(math.pi * q))
                if top == SP: lay(lambda x, y: A(y, x), Z['arch'], 0.55, 3.6, step=0.9, out=l.N); lay(lambda x, y: A(1 - y, x), Z['arch'], 0.55, 3.6, step=0.9, out=l.N) if False else None
        # the crossing's arch, painted, and past it the turquoise vault
        Q = lambda x, q, ax=ax, g=g: (*W_(g * (E1 + (E2 - E1) * x), -(E1 - 0.03) * math.cos(math.pi * q)), SP + (E1 - 0.03) * math.sin(math.pi * q))
        ringed(Q, lambda q, ax=ax: (*W_(0, math.cos(math.pi * q)), -math.sin(math.pi * q)), E2 - E1, L=math.pi * E1)
        for x in (E1 + 0.05, E2 - 0.05):                                 # (its striped edges)
            for i in range(24): q0, q1 = i / 24, (i + 1) / 24; r_ = E1 - 0.05; k.bar('lit render', (*W_(g * x, -r_ * math.cos(math.pi * q0)), SP + r_ * math.sin(math.pi * q0)), (*W_(g * x, -r_ * math.cos(math.pi * q1)), SP + r_ * math.sin(math.pi * q1)), 0.12, 0.12, (0xb8455a, 0xf4efe6, 0x4f9cc4, 0xf4efe6)[i % 4], 'az')
        barrel(k, W_(g * E2, 0), W_(e, 0), E1, SP, 'lit render', TEAL, step=1.6)
for a in (-1, 1):
    for b in (-1, 1): hall(R(*sorted((a * E2, WE if a < 0 else IC))[:1], min(b * E2, b * IN), *sorted((a * E2, WE if a < 0 else IC))[1:], max(b * E2, b * IN)), None, 0, TEAL, cy=57.0, csize=1.5)

# ---- under the dome: grey corners, the grey drum with its gallery, clear windows, a turquoise sky with gold stars
RI = 4.45
def ring_at(t):
    """Round the square under the dome: how far out the crossing's arches are that way, and how high their backs."""
    c, d = math.cos(t), math.sin(t); m = E1 / max(abs(c), abs(d)); x = m * min(abs(c), abs(d)); return m, SP + math.sqrt(max(0.0, E1 * E1 - x * x))
def bowl(t, q, o=0.0): m, y = ring_at(t); r = m * (1 - q) + RI * q - o; return (r * math.cos(t), r * math.sin(t), y + (63.6 - y) * (q ** 0.62))
def bowl_y(t, y, o=0.0): m, y0 = ring_at(t); return bowl(t, max(0.0, min(1.0, (y - y0) / (63.6 - y0))) ** (1 / 0.62), o)
N_ = 32; T_ = [2 * math.pi * i / N_ + math.pi / 4 for i in range(N_ + 1)]
for j, (t0, t1) in enumerate(zip(T_, T_[1:])):
    c = -math.cos((t0 + t1) / 2), -math.sin((t0 + t1) / 2)
    for i, (q0, q1) in enumerate(((0, 0.33), (0.33, 0.67), (0.67, 1))): k.face('lit render', [bowl(t0, q0), bowl(t1, q0), bowl(t1, q1), bowl(t0, q1)], 0x918b9c if j % 8 in (0, 1, 6, 7) else 0xb09aa8, (*c, -0.6))
q_ = lambda t, r, y: (r * math.cos(t), r * math.sin(t), y)
D_ = [math.pi * i / 12 for i in range(25)]
for i, (a, b) in enumerate(zip(D_, D_[1:])):
    n = (-math.cos((a + b) / 2), -math.sin((a + b) / 2), 0)
    for y0, y1, r0, r1, col in ((63.6, 64.0, RI - 0.1, RI - 0.1, BAND), (64.0, 67.0, RI, RI, STONE_), (67.6, 70.6, RI, RI, STONE_), (70.6, 72.2, RI, RI, 0xa49fb2), (72.2, 72.6, RI - 0.55, RI - 0.55, 0x34323a), (72.6, 78.2, RI, RI, 0xdcdae3), (78.2, 78.6, RI - 0.12, RI - 0.12, 0xeeeaf0)): k.face('lit render', [q_(a, r0, y0), q_(b, r0, y0), q_(b, r1, y1), q_(a, r1, y1)], col, n)
    k.face('lit render', [q_(a, RI, 72.2), q_(b, RI, 72.2), q_(b, RI - 0.55, 72.2), q_(a, RI - 0.55, 72.2)], 0x4a4752, (0, 0, -1)); k.bar('lit metal', q_(a, RI - 0.5, 73.5), q_(b, RI - 0.5, 73.5), 0.05, 0.05, 0x3a3840, 'az'); k.bar('lit metal', q_(a, RI - 0.5, 72.6), q_(a, RI - 0.5, 73.5), 0.04, 0.04, 0x3a3840, 'az')
    if i % 2 == 0: l = Line(q_(a, RI - 0.03, 0)[:2], q_(D_[i + 1], RI - 0.03, 0)[:2], n[:2]); stained(k, l, l.L / 2, 0.86, 73.9, 77.7, CLEAR_, n=2, rows=4, bar=0x8b8996)
    lay(lambda x, y, a=a: q_(a + (1 - x) * math.pi / 12, RI - 0.02, 67.0 + 0.6 * y), Z['border'], 1.17, 0.6, step=1.2, out=n)
DOME_ = [(78.6, RI), (80.4, 4.0), (81.8, 3.0), (82.7, 1.6), (83.0, 0.0)]
def sky_(x, y): j = min(3, int(y * 4)); f_ = y * 4 - j; (h0, r0), (h1, r1) = DOME_[j], DOME_[j + 1]; return r0 + (r1 - r0) * f_, h0 + (h1 - h0) * f_
for s in range(8): lay(lambda x, y, s=s: q_((s + 1 - x) * math.pi / 4, *sky_(x, y)), Z['blue'], 3.6, 5.6, step=1.4, out=lambda x, y, s=s: (-math.cos((s + 0.5) * math.pi / 4), -math.sin((s + 0.5) * math.pi / 4), -0.9))
for t in range(8): a = math.pi * t / 4; H.lamps += [(3.4 * math.cos(a), 3.4 * math.sin(a), 75.5, 18), (3.2 * math.cos(a), 3.2 * math.sin(a), 66.0, 12)]

# ---- the ends of the arms: tall clear windows over the doors north and south, a painting in its frame, the choir over the west way
for g in (-1, 1):
    l = Line((-IN, g * IN), (IC, g * IN), (0, -g)); at = lambda u: u + IN
    arched(l, F, 57.2, [(at(-2.6), at(2.6), F + 3.2, 2.6)], 'lit render', PALE, th=1.95, foot=(2.4, WINE), solid=False, soffit=WINE); lunette(k, l, at(0), E1, 57.2, 'lit render', PALE)
    for a, b in ((-IN, -2.6), (2.6, IC)): paint(l, at(a), at(b), F + 2.4, F + 2.8, Z['border'], 0.045, wm=1.4)
    for u0, u1 in ((-IN, -2.6), (2.6, IC)): both((u0, g * IN), (u1, g * IN), (0, g), 63.0)
    both((-2.6, g * IN), (2.6, g * IN), (0, g), 63.0, F + 4.8)
    for u, w, y0, y1 in ((-3.6, 1.35, 54.4, 58.6), (-1.25, 1.35, 54.4, 59.6), (1.25, 1.35, 54.4, 59.6), (3.6, 1.35, 54.4, 58.6), (-9.5, 1.5, F + 3.4, F + 8.4), (9.7, 1.5, F + 3.4, F + 8.4)): stained(k, l, at(u), w, y0, y1, CLEAR_, power=24, bar=0x9a97a4)
    l.block(k, 'lit wood', at(-2.3), at(2.3), 0, 0.12, 51.7, 53.7, 0x8a6430, 'i'); k.face('lit render', [l.P(at(-2.1), 0.13, 51.9), l.P(at(2.1), 0.13, 51.9), l.P(at(2.1), 0.13, 53.5), l.P(at(-2.1), 0.13, 53.5)], 0x4d4a3f, l.N); [paint_shape(l, at(u), 51.95, 0.75, 1.5, Z[f'saint{i}'], [(0.5, 0.5), (0, 0.1), (1, 0.1), (1, 0.72), (0, 0.72), (0, 0.1)], 0.14) for u, i in ((-1.3, 0), (0.0, 1), (1.3, 2))]
l = ne; at = lambda v: v + IN                                            # (the west wall: the choir's opening and its balcony)
arched(l, 52.4, 58.4, [(at(-3.6), at(3.6), 55.2, 3.0)], 'lit render', PALE, th=0.6, solid=False, size=1.8, soffit=BAND)
lunette(k, l, at(0), E1, 58.4, 'lit render', PALE, rise=CR - 58.4 + 0.02)
l.block(k, 'lit wood', at(-4.2), at(4.2), 0, 0.9, 52.1, 52.4, 0x5d3b2c, 'i'); l.block(k, 'lit wood', at(-4.2), at(4.2), 0.8, 0.9, 52.4, 53.5, 0x6b452f, 'b')
for x in np.arange(-4.0, 4.05, 0.5): l.block(k, 'lit wood', at(x) - 0.05, at(x) + 0.05, 0.9, 0.98, 52.4, 53.6, 0x8a5c3c, 'b')
box_ = Line((-16.0, -4.0), (-16.0, 4.0), (1, 0)); inner(k, box_, 0, 8, 52.2, 60.0, 'lit render', PALE, 1.6); [k.face('lit render', [(-16.0, g * 4, 52.2), (WE, g * 4, 52.2), (WE, g * 4, 60), (-16, g * 4, 60)], PALE, (0, -g, 0)) for g in (-1, 1)]; k.face('lit render', [(-16, -4, 60), (WE, -4, 60), (WE, 4, 60), (-16, 4, 60)], TEAL, (0, 0, -1)); k.face('lit boards', [(-16, -4, 52.2), (WE, -4, 52.2), (WE, 4, 52.2), (-16, 4, 52.2)], 0xa87f5c, (0, 0, 1))
[stained(k, box_, 4 + d, 1.5, 53.6, 58.6, CLEAR_, power=16) for d in (-2.4, 0, 2.4)]

# ---- the altar behind the screen: the vault steps in twice, painted, then pink; a dark turquoise niche with three saints in glass
c = Line((IC, -E1), (IC, E1), (-1, 0)); B1 = 4.55
for g in (-1, 1): c.sheet(k, 'lit render', *sorted((E1 + g * E1, E1 + g * B1)), 53.0, SP, CREAM)
for i in range(16):
    a, b = math.pi * i / 16, math.pi * (i + 1) / 16; k.face('lit render', [c.P(E1 - r * math.cos(t), 0, SP + r * math.sin(t)) for r, t in ((B1, a), (B1, b), (E1, b), (E1, a))], CREAM, c.N)
    k.face('lit render', [(IC + 1.3, -r * math.cos(t), SP + r * math.sin(t)) for r, t in ((AR, a), (AR, b), (B1, b), (B1, a))], CREAM, c.N)
ringed(lambda x, q: (IC + 1.3 * x, -B1 * math.cos(math.pi * q), SP + B1 * math.sin(math.pi * q)), lambda q: (0, math.cos(math.pi * q), -math.sin(math.pi * q)), 1.3, m=3.9, L=math.pi * B1)
barrel(k, (IC + 1.3, 0), (IC + 1.9, 0), AR, SP, 'lit render', PINK, step=1); barrel(k, (IC + 1.9, 0), (AE, 0), AR - 0.04, SP, 'lit render', DEEP, step=1.5)
for g in (-1, 1):
    for a, b, w, col in ((IC, IC + 1.3, B1, BAND), (IC + 1.3, IC + 1.9, AR, PINK), (IC + 1.9, AE, AR - 0.04, DEEP)): l = Line((a, g * w), (b, g * w), (0, -g)); l.sheet(k, 'lit render', 0, l.L, 53.0, SP, col)
    q = Line((IC + 1.3, min(g * AR, g * B1)), (IC + 1.3, max(g * AR, g * B1)), (-1, 0)); q.sheet(k, 'lit render', 0, q.L, 53.0, SP, CREAM)
ae = Line((AE, -AR), (AE, AR), (-1, 0)); inner(k, ae, 0, ae.L, 53.0, SP, 'lit render', DEEP, 1.6); lunette(k, ae, AR, AR, SP, 'lit render', DEEP)
for d, i, up in ((-2.1, 0, 0.0), (0, 1, 0.45), (2.1, 2, 0.0)):
    s = AR + d; y0, y1 = 56.1 + up, 59.7 + up; A = [(s - 0.62 * math.cos(math.pi * j / 8), y1 - 0.5 + 0.62 * math.sin(math.pi * j / 8)) for j in range(9)]
    for a, b in zip([(s - 0.62, y0 - 0.15), *A], [*A, (s + 0.62, y0 - 0.15)]): k.bar('lit render', ae.P(a[0], 0.05, a[1]), ae.P(b[0], 0.05, b[1]), 0.16, 0.12, BAND, 'az')
    r = 0.42 / 0.9; paint_shape(ae, s, y0, 0.9, y1 - y0, Z[f'saint{i}'], [(0.5, 0.5), (0, 0), (1, 0), (1, 0.87), *[(0.5 + 0.5 * math.cos(math.pi * j / 6), 0.87 + 0.125 * math.sin(math.pi * j / 6)) for j in range(1, 6)], (0, 0.87), (0, 0)], 0.07, lit=True); H.lamps.append((AE - 1.0, d, 58 + up, 9))
k.bar('lamp', ae.P(AR, 0.08, 60.4), ae.P(AR, 0.08, 61.2), 0.07, 0.07, GOLD_); k.bar('lamp', ae.P(AR - 0.25, 0.08, 60.9), ae.P(AR + 0.25, 0.08, 60.9), 0.07, 0.07, GOLD_)

# ---- the altar's platform: five dark steps that come forward in the middle, straight ones before the side altars, a cream balustrade, a red runner
RAILS = [(-IN, -10.75), (-8.45, -3.95), (3.95, 8.45), (10.75, IN)]
def riser(poly, y0, y1, col=DARK_):
    tiles(k, 'lit stone', poly, y1, 1.6, mixed(col, 0xffffff, 0.16), 1)
    for s in sides(list(poly.exterior.coords[:-1])):
        if s.n[0] < 0.5 and s.L > 0.02: s.sheet(k, 'lit stone', 0, s.L, y0, y1, col)
for lv in range(5):
    t, w = 0.36 * (4 - lv), 3.95 + 0.3 * (4 - lv); P_ = [(PU - t - 0.95 * (1 - (v / w) ** 2), v) for v in np.linspace(-w, w, 13)]; y = F + 0.15 * (lv + 1); riser(Polygon([*P_, (PU + 0.01, w), (PU + 0.01, -w)]), y - 0.15, y)
    for g in (-1, 1): riser(R(PU - 0.3 * (4 - lv) - 0.02, g * 9.6 - 1.15, PU, g * 9.6 + 1.15), y - 0.15, y) if lv < 4 else None
    a = PU - t - 0.95; b = a + 0.36 if lv < 4 else IC - 0.1; k.face('lit render', [(a - 0.012, -0.75, y - 0.15), (a - 0.012, 0.75, y - 0.15), (a - 0.012, 0.75, y + 0.012), (a - 0.012, -0.75, y + 0.012)], 0x8d2436, (-1, 0, 0)); k.face('lit render', [(a - 0.012, -0.75, y + 0.012), (b, -0.75, y + 0.012), (b, 0.75, y + 0.012), (a - 0.012, 0.75, y + 0.012)], 0x8d2436, (0, 0, 1))
floor4(PU, -IN, IC, IN, PF); pl = Line((PU, -IN), (PU, IN), (-1, 0)); inner(k, pl, 0, pl.L, F, PF, 'lit stone', DARK_, 1.8, ())
for a, b in RAILS:
    l = Line((PU + 0.12, a), (PU + 0.12, b), (-1, 0)); l.block(k, 'lit render', 0, l.L, -0.14, 0.0, PF, PF + 0.98, 0xeee4d0, 'b'); paint(l, 0.05, l.L - 0.05, PF + 0.08, PF + 0.94, Z['rail'], 0.02, wm=1.25); l.block(k, 'lit render', -0.04, l.L + 0.04, -0.19, 0.06, PF + 0.98, PF + 1.06, 0xf6efe0, 'b')
    for s in np.linspace(0, l.L, max(2, round(l.L / 1.6) + 1)): l.block(k, 'lit render', s - 0.09, s + 0.09, -0.18, 0.05, PF, PF + 1.06, 0xe9dcc2, 'b')
post((PU + IC) / 2, 0, (IC - PU) / 2 + 0.1, IN, F + 1.9)
for i in range(4): post(PU - 0.36 * i - 0.55, 0, 0.36, 3.95 + 0.3 * i - (0.7, 1.2, 1.8, 2.4)[i] * 0.55, F + 1.1)
for g in (-1, 1): post(PU - 0.6, g * 9.6, 0.62, 1.15, F + 1.1)

# ---- the screens of icons, painted, with their cornices and crests standing out
def cornices(l, a, b, y0, h, H_, rows):
    for r0, r1, o in rows: l.block(k, 'lit wood', a, b, 0, o, y0 + h * (H_ - r1) / H_, y0 + h * (H_ - r0) / H_, 0xe0b252, 'i')
def points(l, a, b, y, h, r, n):
    """The crest: a row of pointed flowers cut out one by one."""
    for i in range(n): paint_shape(l, a + (b - a) * (i + 0.5) / n if l.r else b - (b - a) * (i + 0.5) / n, y, (b - a) / n, h, bit(r, r[2] * i / n, 0, r[2] / n, r[3]), [(0.5, 0.35), (0, 0), (1, 0), (1, 0.42), (0.72, 0.62), (0.5, 1), (0.28, 0.62), (0, 0.42), (0, 0)], 0.05, back=(0x7a5424, 0.1))
SH = 8.67; m_ = SH / 560; r = Z['screen']; c.block(k, 'lit wood', 0, c.L, -0.3, 0.0, PF, PF + 492 * m_, 0x9a7434, 'i'); both(c.p(0), c.p(c.L), c.n, 60.0)
paint(c, 0, c.L, PF, PF + 492 * m_, bit(r, 0, 68, 704, 492), 0.02, step=1.1); points(c, 0, c.L, PF + 492 * m_, 68 * m_, bit(r, 0, 0, 704, 68), 17); cornices(c, 0, c.L, PF, SH, 560, ((66, 82, 0.34), (212, 222, 0.16), (252, 262, 0.2)))
u_ = lambda x: c.L * x / 704 if c.r else c.L * (1 - x / 704)
for x0, x1 in ((292, 302), (400, 410)): c.block(k, 'lit wood', *sorted((u_(x0), u_(x1))), 0, 0.14, PF, PF + 3.5, 0xe0b252, 'b')
for x in (92, 188, 508, 606): [c.block(k, 'lit wood', u_(x) - 0.06, u_(x) + 0.06, 0, 0.12, PF + a, PF + b, 0xd9a848, 'b') for a, b in ((1.05, 4.2), (5.4, 7.3))]
for g in (-1, 1):
    a, b = sorted((g * E2, g * IN)); l = Line((IC, a), (IC, b), (-1, 0)); inner(k, l, 0, l.L, PF, 57.2, 'lit render', PALE, 1.6, (2.9, 5.2)); both(l.a, l.b, l.n, 60.0); r = Z['side']; w, h = l.L, 3.95; m_ = h / 264
    paint(l, 0, w, PF, PF + (264 - 40) * m_, bit(r, 0, 40, 312, 224), 0.06, step=1.1); cornices(l, 0, w, PF, h, 264, ((38, 44, 0.2), (66, 74, 0.16)))
    paint_shape(l, w * 155 / 312 if l.r else w * (1 - 155 / 312), PF + (264 - 66) * m_, w * 148 / 312, 66 * m_, bit(r, 81, 0, 148, 66), [(0.5, 0.3), (0, 0), (1, 0), (0.97, 0.3), (0.84, 0.56), (0.62, 0.78), (0.5, 1), (0.38, 0.78), (0.16, 0.56), (0.03, 0.3), (0, 0)], 0.1, back=(0x7a5424, 0.12))
    for d in (-1.05, 1.05): stained(k, l, w / 2 + d, 1.0, 51.6, 56.2, CLEAR_, n=2, power=14, bar=0x9a97a4)
    H.lamps += [(IC - 1.5, g * 9.6, F + 3.6, 16), (IC - 2.4, g * 9.4, F + 6.4, 10)]
for v in (-3.8, -1.3, 1.3, 3.8): H.lamps += [(IC - 1.7, v, F + 3.2, 13), (IC - 1.5, v, F + 7.6, 12)]
for g in (-1, 1):                                                        # (the wall between the great screen and a side altar, painted as the pillars are)
    a, b = sorted((g * E1, g * E2)); l = Line((IC, a), (IC, b), (-1, 0)); inner(k, l, 0, l.L, PF, 57.2, 'lit render', PALE, 1.6); both(l.a, l.b, l.n, 60.0)
    paint(l, 0.1, l.L - 0.1, PF + 0.2, F + 3.7, Z['cloth'], 0.03, step=1.2); paint(l, 0, l.L, F + 3.7, F + 4.25, bit(Z['words'], 110, 0, 110, 40), 0.05); paint(l, 0.2, l.L - 0.2, F + 4.32, 56.2, Z['panel'], 0.03, step=1.3)
c.block(k, 'lit wood', E1 - 0.05, E1 + 0.05, 0.02, 0.1, 54.7, 56.0, 0xf2cd6e, 'b'); c.block(k, 'lit wood', E1 - 0.36, E1 + 0.36, 0.02, 0.1, 55.45, 55.56, 0xf2cd6e, '')

# ---- the icon houses, the dark cases, two church banners, candle stands, the lectern, the carpet, the chandeliers
def stand(l, s, name, w, h, base, d=0.55, col=0x9a7434, seen=None):
    """A tall case before a wall: its picture cut to its own outline (seen: the outline's corners in shares), a plain body behind."""
    f = [(0.5, 0.45), (0.03, 0), (0.97, 0), (0.97, 0.3), *seen, (0.03, 0.3), (0.03, 0)]; paint_shape(l, s, F, w, h, Z[name], f, d, back=(col, d - 0.05)); l.block(k, 'lit wood', s - w * 0.44, s + w * 0.44, 0.02, d - 0.03, F, F + h * 0.62, col, 'bi'); l.block(k, 'lit wood', s - w * 0.49, s + w * 0.49, 0.02, d + 0.1, F, F + h * base, dim(col, 1.05), 'b'); post(*l.p(s, d / 2), w / 2, d / 2 + 0.08, F + h * 0.8, l.d)
KI = [(0.97, 0.61), (0.99, 0.64), (0.95, 0.78), (0.72, 0.88), (0.55, 0.93), (0.54, 1.0), (0.46, 1.0), (0.45, 0.93), (0.28, 0.88), (0.05, 0.78), (0.01, 0.64), (0.03, 0.61)]
CA = [(0.97, 0.76), (0.95, 0.82), (0.78, 0.94), (0.5, 1.0), (0.22, 0.94), (0.05, 0.82), (0.03, 0.76)]
for a in (-1, 1):
    for b in (-1, 1): l = Line((a * E1, b * (E1 + 0.05)), (a * E1, b * (E2 - 0.05)), (-a, 0)); stand(l, l.L / 2, 'kiosk' if a > 0 else 'case', 1.5, 3.3 if a > 0 else 3.0, 0.29 if a > 0 else 0.2, 0.5, 0xa9a594 if a > 0 else 0x3a2420, KI if a > 0 else CA)
for g in (-1, 1):
    l = Line((-E2 + 0.1, g * E1), (-E1 - 0.1, g * E1), (0, -g)); paint(l, 0.35, 1.35, F + 1.5, F + 2.9, Z['icon'], 0.09); l.block(k, 'lit wood', 0.3, 1.4, 0, 0.08, F + 1.45, F + 2.95, 0x6b4a24, 'i')
    for u, w in ((-9.6, 1.5), (9.0 - 1.6, 0)):
        if w: l = Line((u - 1.1, g * IN), (u + 1.1, g * IN), (0, -g)); stand(l, 1.1, 'case', 1.6, 3.2, 0.2, 0.6, 0x3a2420, CA)
    l = Line((WE, g * 5.6 - 0.9), (WE, g * 5.6 + 0.9), (1, 0)); paint(l, 0.4, 1.4, F + 1.4, F + 2.9, Z['icon'], 0.09)
    u, v = 9.2, g * 4.75; k.bar('lit wood', (u, v, F), (u, v, F + 3.0), 0.06, 0.06, 0x8a6430); l = Line((u - 0.06, v - 0.42), (u - 0.06, v + 0.42), (-1, 0)); paint_shape(l, 0.42, F + 1.35, 0.72, 1.6, Z['banner'], [(0.5, 0.5), (0, 0.24), (0.5, 0.02), (1, 0.24), (1, 1), (0, 1), (0, 0.24)], 0.0); paint_shape(Line((u + 0.0, v - 0.42), (u + 0.0, v + 0.42), (1, 0)), 0.42, F + 1.35, 0.72, 1.6, Z['banner'], [(0.5, 0.5), (0, 0.24), (0.5, 0.02), (1, 0.24), (1, 1), (0, 1), (0, 0.24)], 0.02); k.bar('lit metal', (u, v, F + 3.0), (u, v, F + 3.35), 0.04, 0.12, GOLD_)
def candles(u, v, big=False):
    """A tall brass candlestick; big: one thick candle, else a tray of small ones."""
    h = 1.25 if big else 0.98; k.lathe('lit metal', u, v, [(0.26, F), (0.2, F + 0.12), (0.07, F + 0.2), (0.1, F + 0.42), (0.05, F + 0.5), (0.05, F + h - 0.2), (0.14, F + h - 0.1), *(((0.16, F + h),) if big else ((0.42, F + h), (0.42, F + h + 0.06)))], 0xd9a848, 10); post(u, v, 0.26, 0.26, F + 1.2)
    if big: k.lathe('lit render', u, v, [(0.075, F + h), (0.075, F + h + 0.62), (0.0, F + h + 0.64)], 0xf3ead6, 8, cap=False); k.lathe('lamp', u, v, [(0.02, F + h + 0.64), (0.035, F + h + 0.72), (0.0, F + h + 0.84)], 0xffd58a, 6); H.lamps.append((u, v, F + h + 1.0, 4.0)); return
    for i in range(9): t = i * 0.7; r = 0.32 if i < 8 else 0; p = (u + r * math.cos(t), v + r * math.sin(t)); y = F + 1.04; k.box('lit render', p[0] - 0.018, p[0] + 0.018, p[1] - 0.018, p[1] + 0.018, y, y + 0.22, 0xf3e6c4, 'b'); k.box('lamp', p[0] - 0.02, p[0] + 0.02, p[1] - 0.02, p[1] + 0.02, y + 0.22, y + 0.3, 0xffd58a, 'b')
    H.lamps.append((u, v, F + 1.6, 3.0))
for g in (-1, 1): candles(6.6, g * 1.35, True); candles(7.9, g * 4.4); candles(-7.4, g * 8.4); candles(8.1, g * 8.0)
k.box('lit wood', 6.35, 6.85, -0.36, 0.36, F, F + 1.02, 0x4a2c22, 'b'); l = Line((6.33, -0.32), (6.33, 0.32), (-1, 0)); paint(l, 0, 0.64, F + 0.1, F + 0.95, bit(Z['door'], 8, 6, 74, 70), 0.0); k.face('lit render', [(6.28, -0.42, F + 1.02), (6.28, 0.42, F + 1.02), (6.92, 0.42, F + 1.16), (6.92, -0.42, F + 1.16)], 0xd9b04a, (-0.2, 0, 1)); k.face('lit render', [(6.28, -0.42, F + 0.82), (6.28, 0.42, F + 0.82), (6.28, 0.42, F + 1.02), (6.28, -0.42, F + 1.02)], 0xe3bd5c, (-1, 0, 0)); post(6.6, 0, 0.3, 0.4, F + 1.15)
lay(lambda x, y: (-3.0 + 6.0 * y, (x - 0.5) * 8.2, F + 0.014), Z['carpet'], 8.2, 6.0, step=1.4, out=(0, 0, 1))
chandelier(k, 0, 0, F + 6.2, 2.1, 72.0, 3, power=130, n=20, col=BRASS_)
for a in (-1, 1):
    for b in (-1, 1): chandelier(k, a * 9.4, b * 9.6, F + 5.2, 0.85, 57.0, 2, power=26, n=10, col=BRASS_)
chandelier(k, 10.6, 0, F + 8.2, 0.75, 62.6, 2, power=20, n=10, col=BRASS_)
for u, v in ((0, 9), (0, -9), (-8.6, 0), (8.8, 0)): H.lamps += [(u, v, F + 5.0, 24), (u, v, SP + 1.0, 26)]
for u, v in ((3.4, 3.4), (-3.4, 3.4), (3.4, -3.4), (-3.4, -3.4)): H.lamps += [(u, v, SP + 0.6, 24), (u, v, F + 3.0, 10)]
H.lamps += [(13.6, 0, SP + 0.5, 9), (-14, 0, 57, 12)]
for u, v in ((0, 0), (0, 9.5), (0, -9.5), (-9.5, 0), (9.0, 0)): lamp_at(u, v, 57.5, 22)           # (the vaults' own light, what comes in high up by the windows)
shine((-23, -E1, IC, E1), 56.0, F, 0.5, 5)
H.bright = 1.08

# from afar: a lit sheet in each open door
far = kit('far')
for d in ways: l = d['line']; o = 0.95; A = [(d['s'] - 2.2 * math.cos(math.pi * i / 8), F + 2.8 + 2.2 * math.sin(math.pi * i / 8)) for i in range(9)]; l.sheet(far, 'lamp', d['s'] - 2.2, d['s'] + 2.2, F, F + 2.8, lambda u, v, y: dim(0xf0c08a, 0.45 if y < F + 1 else 0.62), -o, True); [far.face('lamp', [l.P(a, -o, F + 2.8), l.P(b, -o, F + 2.8), l.P(b, -o, yb), l.P(a, -o, ya)], dim(0xf0c08a, 0.62), l.N, True) for (a, ya), (b, yb) in zip(A, A[1:])]
H.halls += [dict(poly=p, part=None, col=0, ceil=None, y=y, floor=F, plane=None, size=2, csize=2, way=None, cpart='lit render', zone='a', cam=True) for p, y in ((R(-E1, -E1, E1, E1), 63.0), (R(-IN, -E1, IC, E1), 61.0), (R(-E1, -IN, E1, IN), 61.0))]
H.hide = Polygon(OUT).buffer(0.5, join_style=2)
if __name__ == '__main__': finish(ground=44.0, power=0.22, zones={'a': (0, 0, 58, 38)}, free=Polygon(OUT).buffer(0.4, join_style=2))
