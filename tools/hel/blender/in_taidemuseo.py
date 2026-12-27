"""Inside Hämeenlinna Art Museum's two granaries, both open to drive into from their yard (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; their outsides are
taidemuseo.py, whose doorways stand open at the same places.

What is known, from the museum's own photographs and pages: the red one (granary, then the art museum's since Hannu Kiiskilä's rebuilding of 1997) has a great hall open in its middle under
white upstands with small skylights, big piers of board-marked concrete with rounded corners round it, over its sides white steel beams with fields of narrow pine slats, grey ducts and
rails of spotlights between them, wide pale floorboards rubbed with white, a black gap at every wall's foot, whitewashed brick with small windows deep in it behind iron shutters, slabs of
dark slate on the ground storey, partitions in one strong colour (orange, yellow, dark red, grey), seats of orange wood with black cushions; its rooms for people have the round shape of
the grain bins that stood there. The yellow one (C. L. Engel, 1838, the museum's since 1952): white walls, pale boards, the same black gap, spotlights.
What is guessed: where each thing stands. The hall with the piers is a storey up in life; it lies at the yard's height here, so a car gets in, with slate by the door. In the yellow one
the posts, the gallery and the open middle under the lantern. Every picture is made up (hmlart.py), nobody's work.
u, v: Engel's u to the yard's door (east), v to the south; Lohrmann's u to the south, v to the yard (west).
Run: /tmp/bv/bin/python tools/hel/blender/in_taidemuseo.py [engel|lohrmann]"""
import os
import subprocess
import sys

if len(sys.argv) < 2: sys.exit(max(subprocess.call([sys.executable, __file__, n]) for n in ('engel', 'lohrmann')))
WHICH = sys.argv[1]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
from hmlart import R as PIC                                                 # noqa: E402

parts.hold(0.3); H.bright = 0.5
WALL_, PLANK, GAP, STEEL_, SHUT, SEAT, SLATE = 0xf1eee6, 0xe0d3bd, 0x1b1b1d, 0x5b5f66, 0x26262a, 0xc4743a, (0x6c6f73, 0x65686d, 0x74777a)
def art(k, l, s, n, h, y=None, dark=False):
    """The picture n of hmlart.py, h high, on a wall: a thin frame, a lamp's light on it, its small label beside it."""
    r = PIC[n]; w = h * r[2] / r[3]; y = H.floor + 1.68 if y is None else y; q = sheet(s - w / 2, s + w / 2, y - h / 2, y + h / 2)
    painted(k, 'hml', r, l, q, 0.045); band(k, l, q, 0.022, 0x2b2a2a if dark else 0xd9c7a4, 0.0, 0.055, 'lit paint', False); l.block(k, 'lit render', s + w / 2 + 0.24, s + w / 2 + 0.4, 0, 0.015, y - 0.35, y - 0.24, 0xffffff, 'i'); H.lamps.append((*l.p(s, 1.5), y + 1.6, 1.0))
def foot(k, l, s0, s1): l.block(k, 'lit render', s0, s1, 0, 0.012, H.floor, H.floor + 0.075, GAP, 'iazb')
def seat(k, u, v, way, n=3):
    """A block of orange wood on edge, a black cushion on it."""
    f = H.floor
    for i in range(n): d = (i - (n - 1) / 2) * 0.62; p, q = u + way[0] * d, v + way[1] * d; a, b = 0.29 * abs(way[0]) + 0.24 * abs(way[1]), 0.29 * abs(way[1]) + 0.24 * abs(way[0]); k.box('lit wood', p - a, p + a, q - b, q + b, f + 0.02, f + 0.4, dim(SEAT, 0.94 + 0.06 * (i % 2)), 'b'); k.box('lit render', p - a - 0.01, p + a + 0.01, q - b - 0.01, q + b + 0.01, f + 0.4, f + 0.48, 0x202024, 'b')
    post(u, v, 0.31 * n, 0.27, f + 0.55, way)
def shape_(k, u, v, kind, col, pl=0.95):
    """A thing on a white plinth: vessels and shapes, no figures."""
    f = H.floor; k.box('lit render', u - 0.32, u + 0.32, v - 0.32, v + 0.32, f, f + pl, 0x6b6e72, 'b'); y = f + pl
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
    R_ = box(-IN, -IN, IN, IN); VOID = box(-V_, -V_, V_, V_)
    hall(unary_union([R_, box(IN - 0.1, DV - 1.55, h, DV + 1.55)]), part='lit strips', col=PLANK, ceil=None, size=2.5, cy=TOP); shine((-IN, -IN, IN, IN), TOP, k=0.5, blur=5); halls.tiles(k, 'lit render', R_.difference(VOID), H0, 2.0, WALL_, -1); halls.tiles(k, 'lit render', R_.difference(box(-2.6, -2.6, 2.6, 2.6)), TOP, 2.2, WALL_, -1); skylight(k, 0, 0, 2.6, 2.6, TOP, 1.72, 5, 5)
    for i, (p, q, n) in enumerate((((-IN, -IN), (IN, -IN), (0, 1)), ((-IN, IN), (IN, IN), (0, -1)), ((-IN, -IN), (-IN, IN), (1, 0)), ((IN, -IN), (IN, IN), (-1, 0)))):
        l = Line(p, q, n); s = l.at(IN, DV); hole = sheet(s - 1.55, s + 1.55, FL - 1, FL + 2.98) if i == 3 else None; up = [arch(x, 0.78, FL + 5.5, FL + 6.66, 0.39) for x in ((3.0, l.L / 2, l.L - 3.0) if i == 3 else (2.2, 7.2, 12.2, 17.1))]
        f0 = sheet(0, l.L, FL, H0); face(k, 'lit render', l, f0.difference(hole) if hole else f0, 1.8, WALL_ if i != 2 else 0xc23a28); face(k, 'lit render', l, sheet(0, l.L, F1, TOP).difference(unary_union(up)), 2.0, WALL_)
        for w in up: window(k, l, w, 0.45, WALL_, bars=(2, 3), tone=(0x6f86ad, 0x9aa6c4), thick=0.04, glow=0.6)
        for s0, s1 in ((0, s - 1.6), (s + 1.6, l.L)) if hole else ((0, l.L),): foot(k, l, s0, s1); both(l.p(s0), l.p(s1), l.n, H0)
        P = ([(3.6, 'a0', 1.75), (9.65, 'a1', 1.75), (15.7, 'a2', 1.75)], [(2.6, 'a5', 1.2), (6.3, 'a7', 1.6), (9.65, 'a12', 1.5), (13.0, 'a6', 1.6), (16.7, 'a9', 1.2)], [(3.0, 'a8', 1.5), (6.4, 'a4', 1.2), (9.65, 'a11', 2.1), (12.9, 'a10', 1.2), (16.3, 'a3', 1.6)], [(2.4, 'a13', 1.4), (5.7, 'a6', 1.4), (15.2, 'a5', 1.2)])[i]
        for s_, n, g in P: art(k, l, s_, n, g, dark=i in (0, 2))
        for s_, n in ((4.7, ('a9', 'a10', 'a12')[i]), (14.6, ('a13', 'a4', 'a5')[i])) if i < 3 else (): art(k, l, s_, n, 1.1, F1 + 1.55)
        track(k, l.p(1.0, 1.9), l.p(l.L - 1.0, 1.9), H0, 6)
    for e in (-1, 1):                                                          # (beams on posts: two lines each way round the open middle)
        for t in (-1, 1): k.box('lit render', e * V_ - 0.17, e * V_ + 0.17, t * V_ - 0.17, t * V_ + 0.17, FL, TOP, WALL_, 'bt'); post(e * V_, t * V_, 0.2, 0.2, TOP)
        for l in (Line((-IN, e * V_), (IN, e * V_), (0, 1)), Line((e * V_, -IN), (e * V_, IN), (1, 0))): l.block(k, 'lit render', 0, l.L, -0.15, 0.15, H0 - 0.3, H0, WALL_, 't'); l.block(k, 'lit render', 0, l.L, -0.12, 0.12, TOP - 0.28, TOP, WALL_, 't')
        for l in (Line((-V_, e * V_), (V_, e * V_), (0, -e)), Line((e * V_, -V_), (e * V_, V_), (-e, 0))): l.block(k, 'lit render', 0, l.L, 0.0, 0.17, H0 - 0.05, F1 + 0.04, WALL_, 'iaz')
    q = V_ - 0.1; railing(k, [(-q, -q), (q, -q), (q, q), (-q, q), (-q, -q)], F1 + 0.02)
    for t in np.arange(-IN + 1.0, IN, 1.92):                                   # (the joists over the ways round)
        if abs(abs(t) - V_) > 0.4: [k.box('lit render', *(sorted((e * V_, e * IN))), t - 0.07, t + 0.07, H0 - 0.17, H0, WALL_, 't') for e in (-1, 1)]
    l = Line((7.3, 4.6), (9.1, 4.6), (0, 1)); l.block(k, 'lit wood', 0, l.L, -0.35, 0.35, FL, FL + 1.05, 0xe9e2d2, 'b'); l.block(k, 'lit wood', -0.05, l.L + 0.05, -0.4, 0.4, FL + 1.05, FL + 1.1, 0x7a4526); post(8.2, 4.6, 0.95, 0.4, FL + 1.3); w = Line((IN, -IN), (IN, IN), (-1, 0)); board(k, w, w.at(IN, 4.6), FL + 2.35, 'TAIDEMUSEO', 0.2, 0x33363a, 0xf6f2e6, 0.04, 0.3, 0.06)
    for u, v, kd, c in ((-8.5, -8.5, 'vase', 0x3f7d72), (-8.5, 8.5, 'cone', 0xc26a4c), (8.5, -8.5, 'egg', 0xd9b56a), (8.5, 8.5, 'bowl', 0x4f7f96)): shape_(k, u, v, kd, c)
    seat(k, -7.4, 0.9, (0, 1)); seat(k, 2.4, 7.6, (1, 0))
    H.lamps += [(e * 2.4, t * 2.4, FL + 6.9, 3.2) for e in (-1, 1) for t in (-1, 1)]; end(1.35, clear=0.35)
else:
    # ------------------------------------------------------------ Lohrmann's: a long nave open to the roof under its three lanterns, a gallery each side, the round bins
    FL, HU, HV, DU = -11.25, 16.25, 9.6, -1.7; CY, LID = FL + 3.95, FL + 7.45; a = math.radians(69.0); O_ = (3151.2, 740.9); IU, IV, A_ = 15.45, 8.8, 4.2; LIME = 0xd3cdc1
    begin('lohrmann', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), [(-HU, -HV), (HU, -HV), (HU, HV), (-HU, HV)], FL, CY, FL + 2.98, -3.0, city='hml'); k = kit('in'); d = door("the yard's door", (DU, HV), 3.1, 1.2, FL + 2.98, g=FL); gate(d, None, 0x7a4526, HV - IV, WALL_, leaves='flat')
    entry = unary_union([box(DU - 2.6, 5.4, DU + 2.6, IV), box(DU - 1.55, IV - 0.1, DU + 1.55, HV)]); hall(box(-IU, -IV, IU, IV).difference(entry), part='lit strips', col=PLANK, ceil=None, size=2.5, cy=LID); hall(entry, part='lit slabs', col=lambda i, j: SLATE[(i * 5 + j * 3) % 3], ceil=None, size=0.9, cy=CY); shine((-IU, -IV, IU, IV), LID, k=0.5, blur=5)
    walls_ = [Line((-IU, IV), (IU, IV), (0, -1)), Line((-IU, -IV), (IU, -IV), (0, 1)), Line((-IU, -IV), (-IU, IV), (1, 0)), Line((IU, -IV), (IU, IV), (-1, 0))]
    for i, l in enumerate(walls_):                                             # (the long walls white and smooth; the ends of old brick under whitewash, its small windows behind iron shutters)
        s = l.at(DU, IV); f0 = sheet(0, l.L, FL, CY)
        if i == 0: f0 = f0.difference(sheet(s - 1.55, s + 1.55, FL - 1, FL + 2.98))
        W4 = [sheet(x - 0.32, x + 0.32, FL + 1.15, FL + 2.35) for x in (2.6, 5.4, l.L - 5.4, l.L - 2.6)] if i > 1 else []; face(k, 'lit brick' if i > 1 else 'lit render', l, f0.difference(unary_union(W4)) if W4 else f0, 1.8, LIME if i > 1 else WALL_)
        for w in W4:
            x0, y0, x1, y1 = w.bounds; reveal(k, l, w, 0.0, 0.42, LIME, 'lit brick'); l.block(k, 'lit metal', x0, x1, -0.42, -0.36, y0, y1, SHUT, 'iaztb'); l.block(k, 'lit wood', x0 - 0.05, x1 + 0.05, -0.36, 0.05, y0 - 0.05, y0 + 0.01, 0xb98a58, 'i')
            for y in (0.2, 0.95): l.block(k, 'lit metal', x0, x1, -0.36, -0.34, y0 + y, y0 + y + 0.05, dim(SHUT, 1.5), 'iaztb')
        for s0, s1 in ((0, s - 1.6), (s + 1.6, l.L)) if i == 0 else ((0, l.L),): foot(k, l, s0, s1); both(l.p(s0), l.p(s1), l.n, CY)
    # the open middle: white upstands to a white lid, three skylights in it; the sides: a white edge beam, steel beams across, slats between them, a duct, the spots' rail
    U3 = [(-7.9, 1.15, 0.95), (0.4, 1.9, 1.2), (8.3, 1.15, 0.95)]; mid = box(-IU, -A_, IU, A_); halls.tiles(k, 'lit render', mid.difference(unary_union([box(u - p, -q, u + p, q) for u, p, q in U3])), LID, 2.4, WALL_, -1); [skylight(k, u, 0, p, q, LID, LID + 1.5, 3 if p > 1.5 else 2, 2) for u, p, q in U3]
    for l in (*[Line((-IU, e * A_), (IU, e * A_), (0, -e)) for e in (-1, 1)], *[Line((e * IU, -A_), (e * IU, A_), (-e, 0)) for e in (-1, 1)]): face(k, 'lit render', l, sheet(0, l.L, CY - 0.06, LID), 2.0, WALL_)
    B_ = [DU + 4.4 * i for i in range(-3, 4)]; edge = [-IU, *B_, IU]
    for e in (-1, 1):
        lo, hi = sorted((e * A_, e * IV)); halls.tiles(k, 'lit concrete', box(-IU, lo, IU, hi), CY, 2.4, 0xb9b4aa, -1); l = Line((-IU, e * A_), (IU, e * A_), (0, -e)); l.block(k, 'lit paint', 0, l.L, -0.5, 0.05, CY - 0.34, CY + 0.02, WALL_, 'az')
        l.block(k, 'lit metal', 0, l.L, -(IV - A_) + 0.12, -(IV - A_) + 0.5, CY - 0.3, CY - 0.02, 0xaeb1b2, 'taz')
        for u in B_: k.box('lit paint', u - 0.08, u + 0.08, *sorted((e * (A_ + 0.5), e * IV)), CY - 0.34, CY - 0.14, WALL_, '')
        for u0, u1 in zip(edge, edge[1:]):
            if u1 - u0 > 1.5: k.box('lit strips', u0 + 0.3, u1 - 0.3, *sorted((e * (A_ + 0.95), e * (IV - 0.95))), CY - 0.2, CY - 0.13, 0xb8743f, 't')
        track(k, (-IU + 0.8, e * (IV - 1.75)), (IU - 0.8, e * (IV - 1.75)), CY - 0.3, 7)
    for e in (-1, 1):                                                          # (the piers: boards' marks in the concrete, corners rounded)
        for u in (-8.6, 2.2, 8.2):
            v = e * (A_ + 0.22); P = list(box(u - 0.5, v - 0.24, u + 0.5, v + 0.24).buffer(0.13, 3).exterior.coords)
            for p, q in zip(P, P[1:]):
                w = math.dist(p, q)
                if w > 0.01: n = ((q[1] - p[1]) / w, -(q[0] - p[0]) / w); n = n if (p[0] - u) * n[0] + (p[1] - v) * n[1] > 0 else (-n[0], -n[1]); [k.face('lit concrete', [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], 0xcbc4b5, (*n, 0)) for y0, y1 in ((FL, FL + 1.8), (FL + 1.8, CY - 0.3))]
            post(u, v, 0.63, 0.37, CY)
    # what hangs there: white, yellow and red by the way in; an orange wall over against it, a yellow and a dark red field before the brick of the ends, two partitions between the piers
    for s_, n, g in ((2.6, 'a7', 1.6), (5.4, 'a5', 1.3), (8.6, 'a12', 1.6), (28.3, 'a6', 1.6)): art(k, walls_[0], s_, n, g)
    for s_, n in ((17.0, 'a0'), (18.9, 'a1'), (25.4, 'a13')): art(k, walls_[0], s_, n, 1.55, dark=True)
    def panel(l, s0, s1, h, col, o=0.16): m = Line(l.p(s0, o), l.p(s1, o), l.n); l.block(k, 'lit render', s0, s1, 0.0, o, FL + 0.07, FL + h, col, 'ib'); foot(k, m, 0, m.L); return m
    m = panel(walls_[1], 6.6, 24.4, 3.3, 0xd2651f)
    for s_, n, g in ((1.4, 'a4', 1.1), (3.6, 'a13', 1.2), (5.6, 'a8', 1.2), (8.6, 'a2', 1.7), (11.5, 'a10', 1.1), (13.7, 'a9', 1.0), (16.2, 'a3', 1.6)): art(k, m, s_, n, g)
    for l, col, n, g in ((walls_[2], 0x5f2f26, 'a7', 1.9), (walls_[3], 0xe0b32c, 'a11', 2.3)): m = panel(l, l.L / 2 - 2.1, l.L / 2 + 2.1, 3.4, col); art(k, m, m.L / 2, n, g, FL + 1.85)
    for u, v, col, n in ((5.2, -A_ - 0.2, 0x4a4e52, ('a6', 'a5')), (-6.2, A_ + 0.2, WALL_, ('a12', 'a8'))):
        k.box('lit render', u - 1.5, u + 1.5, v - 0.15, v + 0.15, FL + 0.07, FL + 2.95, col, 'b'); post(u, v, 1.52, 0.17, FL + 2.95)
        for q, e in zip(n, (-1, 1)): m = Line((u - 1.5, v + e * 0.15), (u + 1.5, v + e * 0.15), (0, e)); foot(k, m, 0, m.L); art(k, m, 1.5, q, 1.5)
    # the bins: round rooms of upright boards with a gap for a door: coats, books, the café's bar
    for u, v, r, open_, word in ((12.0, -5.9, 2.35, 135, 'KAHVILA'), (-12.2, -5.9, 2.35, 45, 'NAULAKKO'), (6.4, 6.75, 1.65, -90, 'KIRJAT')):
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
    seat(k, -13.0, 1.6, (0, 1)); seat(k, 6.0, -6.6, (1, 0)); H.lamps += [(u, 0.0, FL + 6.4, 2.6) for u in (-12.0, -4.0, 4.4, 12.0)]; end(1.35, clear=0.35)
