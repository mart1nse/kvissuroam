"""Inside Hämeenlinna Art Museum's two granaries, both open to drive into from their yard (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; their outsides are
taidemuseo.py, whose doorways stand open at the same places.

What is known: the houses' outlines, their two storeys, the glazed lanterns over their middles, that the museum shows Finnish painting and design in both, and that the rooms for people
which Hannu Kiiskilä put into the red one in 1997 have the round shape of the grain bins that stood there.
What is guessed, as no plan or photograph of the inside could be had: everything else. White galleries round an open middle under the lantern, the timber posts and beams a granary of that
width stands on, floors of boards, the desk by the door, the bins' places. Every picture is made up: fields of colour, nobody's work.
u, v: Engel's u to the yard's door (east), v to the south; Lohrmann's u to the south, v to the yard (west).
Run: /tmp/bv/bin/python tools/hel/blender/in_taidemuseo.py [engel|lohrmann]"""
import os
import subprocess
import sys

if len(sys.argv) < 2: sys.exit(max(subprocess.call([sys.executable, __file__, n]) for n in ('engel', 'lohrmann')))
WHICH = sys.argv[1]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

WALL_, FLOOR_, TIMBER, OCHRE, BRK, STEEL_ = 0xf1eee6, 0xb08a62, 0x8d6a4a, 0xd9b56a, 0xa8553c, 0x5b5f66
ART = [((0x2c4a63, 0x4f7f96, 0xd8c9a4, 0xe9b873, 0x8fa5b8), 0x8a6a42), ((0x3c4a34, 0x5f7a4c, 0x8fa872, 0xc6d1c0, 0xa9bfd0), 0xb59a5c), ((0x6d2f2a, 0xb4553c, 0xe2a25a, 0xf0d9a0), 0x2e2a28), ((0x23324a, 0x35557a, 0x7a9cc0, 0xe6e3da), 0xb59a5c),
       ((0x5a4636, 0x94704c, 0xc9a877, 0xe8dcc0, 0xb8c4c6), 0x8a6a42), ((0x304c46, 0x3f7d72, 0x9cc7b0, 0xf2ead0), 0x2e2a28), ((0x50405e, 0x8a6a94, 0xd3a6b0, 0xf1d9c4), 0xb59a5c), ((0xdedacd, 0xcbd5da, 0x9fb6c6, 0x6d8ba3), 0x2e2a28)]
n_ = [0]
def art(k, l, s, w, h, y=None):
    """A picture on a wall with a lamp's light on it, its small label beside it."""
    c, fr = ART[n_[0] % len(ART)]; n_[0] += 1; y = H.floor + 1.62 if y is None else y
    picture(k, l, sheet(s - w / 2, s + w / 2, y - h / 2, y + h / 2), 0.0, c, 0.07, fr); l.block(k, 'lit render', s + w / 2 + 0.24, s + w / 2 + 0.42, 0, 0.02, y - 0.35, y - 0.23, 0xffffff, 'i'); H.lamps.append((*l.p(s, 1.3), y + 1.5, 1.1))
def shape_(k, u, v, kind, col, pl=0.95):
    """A thing on a white plinth: vessels and shapes, no figures."""
    f = H.floor; k.box('lit render', u - 0.32, u + 0.32, v - 0.32, v + 0.32, f, f + pl, 0xf6f4ee, 'b'); y = f + pl
    P = {'vase': [(0.1, y), (0.2, y + 0.16), (0.23, y + 0.34), (0.1, y + 0.56), (0.13, y + 0.66), (0.1, y + 0.66)], 'egg': [(0.05, y), (0.22, y + 0.12), (0.27, y + 0.34), (0.2, y + 0.58), (0.05, y + 0.72)], 'cone': [(0.26, y), (0.24, y + 0.05), (0.03, y + 0.85), (0.0, y + 0.86)],
         'bowl': [(0.1, y), (0.12, y + 0.06), (0.3, y + 0.28), (0.28, y + 0.28), (0.08, y + 0.1)]}[kind]
    k.lathe('lit render', u, v, P, col, 14); post(u, v, 0.34, 0.34, f + 1.4)
def track(k, a, b, y, n):
    """A rail of small lamps under a ceiling."""
    k.bar('lit metal', (*a, y - 0.05), (*b, y - 0.05), 0.05, 0.05, 0x2e2f33)
    for i in range(n): t = (i + 0.5) / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); k.lathe('lamp', *p, [(0.0, y - 0.24), (0.06, y - 0.23), (0.05, y - 0.1)], 0xfff1d4, 7, cap=False); H.lamps.append((*p, y - 0.3, 1.0))
def railing(k, pts, y, h=1.0):
    """The gallery's edge: white boards of its floor, thin steel bars."""
    for a, b in zip(pts, pts[1:]):
        l = Line(a, b, (0, 1) if abs(a[1] - b[1]) < 0.01 else (1, 0)); k.bar('lit metal', (*a, y + h), (*b, y + h), 0.07, 0.05, STEEL_); k.bar('lit metal', (*a, y + 0.12), (*b, y + 0.12), 0.03, 0.03, STEEL_)
        for i in range(1, round(l.L / 0.24)): p = l.p(0.24 * i); k.bar('lit metal', (*p, y + 0.12), (*p, y + h), 0.018, 0.018, STEEL_, 'az')
def skylight(k, u, v, hu, hv, y0, y1, nu, nv, col=WALL_):
    """The shaft up to a lantern, its panes on four sides, its white lid."""
    for a, b, n in (((u - hu, v - hv), (u + hu, v - hv), (0, 1)), ((u - hu, v + hv), (u + hu, v + hv), (0, -1)), ((u - hu, v - hv), (u - hu, v + hv), (1, 0)), ((u + hu, v - hv), (u + hu, v + hv), (-1, 0))):
        l = Line(a, b, n); m = nu if a[1] == b[1] else nv; w = l.L / m; P = [sheet(w * j + 0.07, w * (j + 1) - 0.07, y1 - 1.15, y1 - 0.12) for j in range(m)]
        face(k, 'lit render', l, sheet(0, l.L, y0, y1).difference(unary_union(P)), 1.6, col); [window(k, l, p, 0.12, WHITE, bars=(1, 1), tone=(0x8fa8c8, 0xc6d4e2), thick=0.04, glow=1.0) for p in P]
    k.face('lit render', [(u - hu, v - hv, y1), (u + hu, v - hv, y1), (u + hu, v + hv, y1), (u - hu, v + hv, y1)], col, (0, 0, -1)); H.lamps.append((u, v, y1 - 0.8, 7.0))


if WHICH == 'engel':
    # ------------------------------------------------------------ Engel's: one hall round four times three posts, the middle open up to the lantern
    FL, h, DV = -10.6, 10.4, -0.35; H0, F1, TOP = FL + 3.55, FL + 3.9, FL + 7.75; a = math.radians(-20.0); O_ = (3078.8, 768.9); IN, V_ = 9.65, 4.3
    begin('engel', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), [(-h, -h), (h, -h), (h, h), (-h, h)], FL, H0, FL + 2.98, -1.95, city='hml'); k = kit('in'); d = door("the yard's door", (h, DV), 3.1, 1.6, FL + 2.98, g=FL); gate(d, None, 0x7a4526, h - IN, WALL_, leaves='flat')
    plank = lambda i, j: (0xb48d64, 0xa88259, 0xbc966c, 0xb08a60)[(i * 5 + j * 3) % 4]; R_ = box(-IN, -IN, IN, IN); VOID = box(-V_, -V_, V_, V_)
    hall(unary_union([R_, box(IN - 0.1, DV - 1.55, h, DV + 1.55)]), part='lit boards', col=plank, ceil=None, size=1.25, cy=TOP); halls.tiles(k, 'lit boards', R_.difference(VOID), H0, 2.0, 0xe9e2d2, -1); halls.tiles(k, 'lit render', R_.difference(box(-2.6, -2.6, 2.6, 2.6)), TOP, 2.2, WALL_, -1); skylight(k, 0, 0, 2.6, 2.6, TOP, 1.72, 5, 5)
    for i, (p, q, n) in enumerate((((-IN, -IN), (IN, -IN), (0, 1)), ((-IN, IN), (IN, IN), (0, -1)), ((-IN, -IN), (-IN, IN), (1, 0)), ((IN, -IN), (IN, IN), (-1, 0)))):
        l = Line(p, q, n); s = l.at(IN, DV); hole = sheet(s - 1.55, s + 1.55, FL - 1, FL + 2.98) if i == 3 else None; up = [arch(x, 0.78, FL + 5.5, FL + 6.66, 0.39) for x in ((3.0, l.L / 2, l.L - 3.0) if i == 3 else (2.2, 7.2, 12.2, 17.1))]
        f0 = sheet(0, l.L, FL, H0); face(k, 'lit render', l, f0.difference(hole) if hole else f0, 1.8, WALL_ if i != 2 else 0x5d6f7a); face(k, 'lit render', l, sheet(0, l.L, F1, TOP).difference(unary_union(up)), 2.0, WALL_)
        for w in up: window(k, l, w, 0.45, WALL_, bars=(2, 3), tone=(0x6f86ad, 0x9aa6c4), thick=0.04, glow=0.6)
        for s0, s1 in ((0, s - 1.6), (s + 1.6, l.L)) if hole else ((0, l.L),): l.block(k, 'lit wood', s0, s1, 0, 0.03, FL, FL + 0.16, 0xd9d2c4, 'iaz'); both(l.p(s0), l.p(s1), l.n, H0)
        P = [(2.4, 1.7, 1.25), (6.0, 1.3, 1.6), (9.65, 2.3, 1.55), (13.4, 1.3, 1.6), (16.9, 1.7, 1.25)] if i < 3 else [(2.6, 1.5, 1.2), (5.7, 1.1, 1.4), (15.2, 1.7, 1.3)]
        if i == 2: P = [(3.2, 2.6, 1.8), (9.65, 3.4, 2.1), (16.1, 2.6, 1.8)]
        for s_, w, g in P: art(k, l, s_, w, g)
        for s_ in (4.7, 14.6): art(k, l, s_, 1.3, 1.1, F1 + 1.5) if i < 3 else None
        track(k, l.p(1.0, 1.9), l.p(l.L - 1.0, 1.9), H0, 6)
    for e in (-1, 1):                                                          # (beams on posts: two lines each way round the open middle)
        for t in (-1, 1): k.box('lit wood', e * V_ - 0.17, e * V_ + 0.17, t * V_ - 0.17, t * V_ + 0.17, FL, TOP, TIMBER, 'bt'); post(e * V_, t * V_, 0.2, 0.2, TOP)
        for l in (Line((-IN, e * V_), (IN, e * V_), (0, 1)), Line((e * V_, -IN), (e * V_, IN), (1, 0))): l.block(k, 'lit wood', 0, l.L, -0.15, 0.15, H0 - 0.3, H0, TIMBER, 't'); l.block(k, 'lit wood', 0, l.L, -0.12, 0.12, TOP - 0.28, TOP, TIMBER, 't')
        for l in (Line((-V_, e * V_), (V_, e * V_), (0, -e)), Line((e * V_, -V_), (e * V_, V_), (-e, 0))): l.block(k, 'lit render', 0, l.L, 0.0, 0.16, H0, F1 + 0.04, WALL_, 'iaz')
    q = V_ - 0.1; railing(k, [(-q, -q), (q, -q), (q, q), (-q, q), (-q, -q)], F1 + 0.02)
    for t in np.arange(-IN + 1.0, IN, 1.92):                                   # (the joists over the ways round)
        if abs(abs(t) - V_) > 0.4: [k.box('lit wood', *(sorted((e * V_, e * IN))), t - 0.07, t + 0.07, H0 - 0.17, H0, dim(TIMBER, 1.12), 't') for e in (-1, 1)]
    l = Line((7.3, 4.6), (9.1, 4.6), (0, 1)); l.block(k, 'lit wood', 0, l.L, -0.35, 0.35, FL, FL + 1.05, 0xe9e2d2, 'b'); l.block(k, 'lit wood', -0.05, l.L + 0.05, -0.4, 0.4, FL + 1.05, FL + 1.1, 0x7a4526); post(8.2, 4.6, 0.95, 0.4, FL + 1.3); w = Line((IN, -IN), (IN, IN), (-1, 0)); board(k, w, w.at(IN, 4.6), FL + 2.35, 'TAIDEMUSEO', 0.2, 0x5d6f7a, 0xf6f2e6, 0.04, 0.3, 0.06)
    for u, v, kd, c in ((-8.5, -8.5, 'vase', 0x3f7d72), (-8.5, 8.5, 'cone', 0xc26a4c), (8.5, -8.5, 'egg', 0xd9b56a), (8.5, 8.5, 'bowl', 0x4f7f96)): shape_(k, u, v, kd, c)
    bench(k, -8.3, 0.0, (0, 1), 2.4, 0xa07a52); bench(k, 0.0, -8.4, (1, 0), 2.2, 0xa07a52); bench(k, 0.0, 8.4, (1, 0), 2.2, 0xa07a52)
    H.lamps += [(e * 2.4, t * 2.4, FL + 6.9, 3.2) for e in (-1, 1) for t in (-1, 1)]; end(1.35, clear=0.35)
else:
    # ------------------------------------------------------------ Lohrmann's: a long nave open to the roof under its three lanterns, a gallery each side, the round bins
    FL, HU, HV, DU = -11.25, 16.25, 9.6, -1.7; H0, F1, TOP, RY = FL + 3.6, FL + 3.95, FL + 7.6, 0.75; a = math.radians(69.0); O_ = (3151.2, 740.9); IU, IV, A_ = 15.45, 8.8, 4.2
    begin('lohrmann', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), [(-HU, -HV), (HU, -HV), (HU, HV), (-HU, HV)], FL, H0, FL + 2.98, -3.0, city='hml'); k = kit('in'); d = door("the yard's door", (DU, HV), 3.1, 1.2, FL + 2.98, g=FL); gate(d, None, 0x7a4526, HV - IV, 0xc9b9a4, leaves='flat')
    grey = lambda i, j: (0xb9b4aa, 0xb1aca2, 0xbfbab0)[(i * 5 + j * 3) % 3]; hall(unary_union([box(-IU, -IV, IU, IV), box(DU - 1.55, IV - 0.1, DU + 1.55, HV)]), part='lit slabs', col=grey, ceil=None, size=1.5, cy=TOP)
    for e in (-1, 1): halls.tiles(k, 'lit boards', box(-IU, min(e * A_, e * IV), IU, max(e * A_, e * IV)), H0, 2.0, 0xe9e2d2, -1); halls.tiles(k, 'lit render', box(-IU, min(e * A_, e * IV), IU, max(e * A_, e * IV)), TOP, 2.4, WALL_, -1)
    walls_ = [Line((-IU, IV), (IU, IV), (0, -1)), Line((-IU, -IV), (IU, -IV), (0, 1)), Line((-IU, -IV), (-IU, IV), (1, 0)), Line((IU, -IV), (IU, IV), (-1, 0))]
    for i, l in enumerate(walls_):
        s = l.at(DU, IV); hole = sheet(s - 1.55, s + 1.55, FL - 1, FL + 2.98) if i == 0 else None; n = 8 if i < 2 else 4; g = 3.7 if n == 8 else 4.4; X = [l.L / 2 + (j - (n - 1) / 2) * g for j in range(n)]; up = [sheet(x - 0.31, x + 0.31, FL + 5.1, FL + 6.4) for x in X]
        f0 = sheet(0, l.L, FL, H0); face(k, 'lit brick' if i > 1 else 'lit render', l, f0.difference(hole) if hole else f0, 1.8, BRK if i > 1 else WALL_); T_ = sheet(0, l.L, F1, TOP)
        if i > 1: T_ = unary_union([T_, Polygon([(l.L / 2 - A_, TOP - 0.01), (l.L / 2 + A_, TOP - 0.01), (l.L / 2 + 1.7, RY), (l.L / 2 - 1.7, RY)]), sheet(l.L / 2 - A_, l.L / 2 + A_, H0 - 0.01, F1 + 0.01)])
        face(k, 'lit brick' if i > 1 else 'lit render', l, T_.difference(unary_union(up)), 2.0, BRK if i > 1 else WALL_)
        for w in up: window(k, l, w, 0.4, WALL_, bars=(2, 4), tone=(0x6f86ad, 0x9aa6c4), thick=0.04, glow=0.6)
        for s0, s1 in ((0, s - 1.6), (s + 1.6, l.L)) if hole else ((0, l.L),): l.block(k, 'lit wood', s0, s1, 0, 0.03, FL, FL + 0.16, 0xd9d2c4, 'iaz'); both(l.p(s0), l.p(s1), l.n, H0)
    for j, (s_, w, g) in enumerate(((2.2, 1.9, 1.3), (5.2, 1.2, 1.5), (8.4, 2.2, 1.5), (19.0, 1.5, 1.2), (22.0, 2.0, 1.5), (25.6, 1.2, 1.5), (28.8, 1.9, 1.3))): art(k, walls_[0], s_, w, g)
    for s_, w, g in ((2.2, 1.6, 1.3), (5.6, 2.4, 1.6), (9.2, 1.2, 1.5), (12.4, 1.8, 1.4), (22.0, 1.8, 1.4), (25.3, 1.2, 1.5), (28.6, 2.2, 1.5)): art(k, walls_[1], s_, w, g)
    for l in walls_[2:]: art(k, l, l.L / 2, 3.6, 2.2, FL + 1.75); art(k, l, 2.3, 1.5, 1.2); art(k, l, l.L - 2.3, 1.5, 1.2)
    for e in (-1, 1): track(k, (-IU + 1, e * (IV - 1.8)), (IU - 1, e * (IV - 1.8)), H0, 9)
    U_ = [DU + 2.2 + 4.4 * i for i in range(-3, 4)]                             # (the posts: two rows of seven, the door's way between two of them)
    for e in (-1, 1):
        for u in U_: k.box('lit wood', u - 0.16, u + 0.16, e * A_ - 0.16, e * A_ + 0.16, FL, TOP, TIMBER, 'bt'); post(u, e * A_, 0.19, 0.19, TOP)
        for u in U_: k.box('lit wood', u - 0.11, u + 0.11, min(e * A_, e * IV), max(e * A_, e * IV), H0 - 0.26, H0, dim(TIMBER, 1.08), 't')
        l = Line((-IU, e * A_), (IU, e * A_), (0, -e)); l.block(k, 'lit wood', 0, l.L, -0.13, 0.13, H0 - 0.3, H0, TIMBER, 't'); l.block(k, 'lit render', 0, l.L, -0.1, 0.18, H0, F1 + 0.04, WALL_, 'iaz'); l.block(k, 'lit wood', 0, l.L, -0.15, 0.15, TOP - 0.3, TOP, TIMBER, 't'); railing(k, [(-IU, e * A_), (IU, e * A_)], F1 + 0.02)
    # the roof over the nave: two slopes of boards up to a flat strip, open at the three lanterns, a truss at each pair of posts
    L3 = [(-7.9, 1.25, 1.25, 1.62), (0.2, 2.3, 1.7, 2.02), (8.2, 1.25, 1.25, 1.62)]; flat_ = box(-IU, -1.7, IU, 1.7).difference(unary_union([box(u - hu, -hv, u + hu, hv) for u, hu, hv, _ in L3])); halls.tiles(k, 'lit boards', flat_, RY, 1.7, 0xe4dac6, -1)
    for e in (-1, 1):
        for i in range(14): u0, u1 = -IU + 2 * IU * i / 14, -IU + 2 * IU * (i + 1) / 14; k.face('lit boards', [(u0, e * A_, TOP), (u1, e * A_, TOP), (u1, e * 1.7, RY), (u0, e * 1.7, RY)], dim(0xe4dac6, 0.96 + 0.04 * (i % 2)), (0, -e * 0.95, -0.6))
        for u in U_: k.bar('lit wood', (u, e * A_, TOP - 0.1), (u, e * 1.7, RY - 0.1), 0.16, 0.2, TIMBER, 'az')
    for u in U_: k.bar('lit wood', (u, -A_, TOP - 0.15), (u, A_, TOP - 0.15), 0.16, 0.24, TIMBER, 'az')
    for u, hu, hv, y in L3: skylight(k, u, 0, hu, hv, RY, y, 4 if hu > 2 else 3, 3)
    # the bins: round rooms of upright boards with a gap for a door: coats, books, the café's bar
    for u, v, r, open_, word in ((12.0, -5.9, 2.35, 135, 'KAHVILA'), (-12.2, -5.9, 2.35, 45, 'NAULAKKO'), (6.4, 6.55, 1.75, -90, 'KIRJAT')):
        N_ = 26
        for i in range(N_):
            t = 2 * math.pi * i / N_; off_ = abs((math.degrees(t) - open_ + 180) % 360 - 180)
            if off_ < 26: continue
            c, s = math.cos(t), math.sin(t); w = math.pi * r / N_ * 0.94; P = lambda o, q: (u + c * o - s * q, v + s * o + c * q); y1 = FL + 2.75
            for o, g in ((r, 1), (r - 0.07, -1)): k.face('lit wood', [(*P(o, -w), FL), (*P(o, w), FL), (*P(o, w), y1), (*P(o, -w), y1)], dim(0xb98a58, 0.93 + 0.1 * ((i * 7) % 5) / 4), (c * g, s * g, 0))
            k.face('lit wood', [(*P(r, -w), y1), (*P(r, w), y1), (*P(r - 0.07, w), y1), (*P(r - 0.07, -w), y1)], 0x8a6238, (0, 0, 1)); wall(P(r, -w * 1.1), P(r, w * 1.1), (c, s), y1)
        for y in (FL + 0.3, FL + 1.35, FL + 2.4):
            for i in range(N_):
                t0, t1 = 2 * math.pi * i / N_, 2 * math.pi * (i + 1) / N_
                if abs((math.degrees(t0) - open_ + 180) % 360 - 180) < 26 or abs((math.degrees(t1) - open_ + 180) % 360 - 180) < 26: continue
                k.bar('lit metal', (u + math.cos(t0) * (r + 0.02), v + math.sin(t0) * (r + 0.02), y), (u + math.cos(t1) * (r + 0.02), v + math.sin(t1) * (r + 0.02), y), 0.03, 0.07, 0x4a4c50, 'az')
        t = math.radians(open_); c, s = math.cos(t), math.sin(t); l = Line((u + c * (r + 0.05) - s * 1.2, v + s * (r + 0.05) + c * 1.2), (u + c * (r + 0.05) + s * 1.2, v + s * (r + 0.05) - c * 1.2), (c, s)); board(k, l, l.L / 2, FL + 2.3, word, 0.2, 0x3d4650, 0xf3e6c4, 0.03, 0.22, 0.06); H.lamps.append((u, v, FL + 2.5, 2.6)); wall(l.p(0), l.p(l.L), (c, s), FL + 2.7)
        k.lathe('lamp', u, v, [(0.0, FL + 2.5), (0.2, FL + 2.56), (0.05, FL + 2.8)], 0xffe2b0, 9, cap=False); k.lathe('lit wood', u - c * 0.6, v - s * 0.6, [(0.75, FL), (0.75, FL + 1.02), (0.82, FL + 1.04), (0.82, FL + 1.1), (0.0, FL + 1.1)], 0xe9e2d2, 14)
    for u, v in ((12.9, -1.9), (10.0, -2.6)): cafe(k, u, v, 0x5d6f7a, 3)
    for u, v, kd, c in ((-9.6, 6.6, 'vase', 0x3f7d72), (-5.6, -6.7, 'egg', 0xc26a4c), (11.4, 6.7, 'cone', 0xd9b56a), (3.2, -6.7, 'bowl', 0x4f7f96), (-14.2, 0.0, 'vase', 0x8a6a94)): shape_(k, u, v, kd, c)
    bench(k, -9.6, -2.9, (1, 0), 2.4, 0xa07a52); H.lamps += [(u, 0.0, FL + 5.4, 3.0) for u in (-12.5, -4.2, 4.2, 12.5)]; end(1.35, clear=0.35)
