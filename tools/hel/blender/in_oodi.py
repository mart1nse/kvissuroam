"""Inside Oodi, Helsinki's central library (ALA Architects, 2018), its ground floor open to drive through from end to end (27 Dec 2026; in_station.py has Martin's words,
and the second ones: "a realism update to all the insides ... use whatever tools needed to get photos or layouts"): halls.py and naves.py; its outside is oodi.py, the lines both
share oodishape.py.

What is known, by the architects' own floor plan (ALA Architects, on archdaily.com) and photographs: the glass drawn in under the wave round the porch, the double spiral stair of black
steel in it, small white words over its sides, pale steps; the hall of glass for events, the white block beside it with the desk in its recess, the two lifts, the escalators with
yellow handrails, the restaurant along the way in from the north, the cinema's black walls, the two places where the boards come down to the floor; the floor's pale slabs with
darker strips across, the ceiling of spruce slats with its small lamps in threes and black hatches with projectors. The doors to the square, the north and the south one are the plan's.
What is guessed: the door to the street in the east (the plan has a way out there, narrow), a pillar set 1.7 m aside before it; the revolving doors are left out, and what
stands in the cinema's window, on the shelves and at the bar.
u: east, v: south, from the recipe's own middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_oodi.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from naves import *                                                       # noqa: E402
import parts                                                              # noqa: E402
from oodishape import BOARDS_N, BOARDS_S, CLEAR_E, CLEAR_N, CLEAR_S, DOORW, E, END, FL, FOOT_N, FOOT_S, GLASS, HEAD, LUMP_N, LUMP_S, N, PORCH, PR, V0, WEST, ceil as high, glass_u, south, st      # noqa: E402

SPRUCE, SLAB_, INK_, WHITE_, GREEN, DARKER, YELLOW = 0xd9a466, 0xc9c7c1, 0x1d1e21, 0xf0eeea, 0x2f5a55, 0x9c9c9b, 0xf0b81e
S0 = lambda u: st(N - 1, u)                                                               # (the south glass, drawn in under the boards' edge)
se = (E(S0(22)), S0(22)); out = [(BOARDS_N[0][0], V0), (21.0, V0), se, (BOARDS_S[-1][0], S0(BOARDS_S[-1][0])), *BOARDS_S[2:0:-1], *GLASS[::-1], *BOARDS_N[2:0:-1]]
begin('oodi', (-400.0, 9455.0), (-399.0, 9455.0), out, FL, 7.6, HEAD, 20.0, city='hel'); k, near = kit('in'), kit('near'); parts.hold(0.3); H.bright = 0.66; H.open = True
for name, at in WEST.items(): door(name, at, DOORW, 2.6, HEAD)
us = [-12.6 + (E(st(N, 22)) + 12.6) * q / 8 for q in range(9)]; um = (us[6] + us[7]) / 2; door('the south door', (um, S0(um)), 4.2, 2.6, HEAD)
wn = [-11.4 + (E(V0) + 11.4) * q / 8 for q in range(9)]; un = (wn[6] + wn[7]) / 2; door('the north door', (un, V0), 3.9, 2.6, HEAD); door('the door to the street', (E(st(47, 22)), st(47, 22)), 4.2, 2.6, HEAD)
for d in H.doors: sill(d)

# ---------------------------------------------------------------- what stands closed, by the plan
EV, CORE = Polygon([(8.7, -16.7), (E(-16.7), -16.7), (E(2.2), 2.2), (8.7, 2.2)]), Polygon([(13.8, 2.3), (E(2.3), 2.3), (E(23.0), 23.0), (13.8, 23.0)])      # (the glass hall, the white block)
LIFTS, KITCHEN = box(13.8, 25.7, 16.9, 33.9), Polygon([(12.1, -48.6), (E(-48.6), -48.6), (E(-16.7), -16.7), (12.1, -16.7)])
CINEMA = Polygon([(-9.8, V0), (10.8, V0), (10.2, -63.1), (6.5, -42.6), (5.76, -37.8), (3, -36), (-6, -40)])
RAMP = Polygon([(17.7, V0), (E(V0), V0), (E(-48.6), -48.6), (17.7, -48.6)])
floor_ = Polygon(out).difference(unary_union([CORE, LIFTS, KITCHEN, CINEMA, RAMP, FOOT_N, FOOT_S])).buffer(-0.01).buffer(0.01)
rooms = [g for g in getattr(floor_, 'geoms', [floor_]) if g.area > 20]
for g in rooms: hall(Polygon(g.exterior), part='lit concrete', col=SLAB_, ceil=None, size=2.93, cy=14.0)
def strips(bands, y):                                                                     # (the darker strips, cut to the floor; in pieces, so the light on them is the floor's round them)
    for g in bands:
        g = g.intersection(floor_.buffer(-0.05))
        for r in getattr(g, 'geoms', [g]):
            if r.geom_type == 'Polygon' and r.area > 0.05:
                for m in convexes(r): [k.face('lit concrete', [(*p, y) for p in (m[0], m[n], m[n + 1])], DARKER, (0, 0, 1)) for n in range(1, len(m) - 1)]
wide = lambda i: 0.17 if i % 2 else 0.08
strips([box(x * 5.86 - 8, i * 2.93 - wide(i), x * 5.86 - 2.14, i * 2.93 + wide(i)) for i in range(-23, 29) for x in range(6)], FL + 0.006)
strips([box(i * 2.93 + 1 - wide(i), V0 + q * 5.86, i * 2.93 + 1 + wide(i), V0 + q * 5.86 + 5.86) for i in range(-3, 8) for q in range(26)], FL + 0.007)
shine((-6, -24, 23, 70), 7.8, k=0.34, blur=6, at=(8.0, 24.0)); shine((5, V0, 18, -24), 7.4, k=0.34, blur=6, at=(10.5, -52.0))

# ---------------------------------------------------------------- the ceiling: spruce slats, level along the street, high at the glass, down to the floor at its two ends
HOLE = 4.35; hole = Point(PORCH).buffer(HOLE, 12); FOOT = unary_union([FOOT_N, FOOT_S]); under_ = Polygon(out).difference(unary_union([FOOT, hole]))
tone = [0.98, 1.0, 0.99, 1.015, 0.985]
def boards(region, du, dv):
    a0, b0, a1, b1 = region.bounds
    for i in range(math.floor(a0 / du), math.ceil(a1 / du)):
        for j in range(math.floor(b0 / dv), math.ceil(b1 / dv)):
            cell = region.intersection(box(i * du, j * dv, (i + 1) * du, (j + 1) * dv))
            for r in getattr(cell, 'geoms', [cell]):
                if r.geom_type != 'Polygon' or r.area < 0.01: continue
                for m in convexes(r):
                    P = [(p[0], p[1], high(*p)) for p in m]
                    for n in range(1, len(P) - 1): k.face('lit boards', [P[0], P[n], P[n + 1]], dim(SPRUCE, tone[(i * 2 + j) % 5]), (0, 0, -1))
ends_ = unary_union([Polygon(LUMP_N).buffer(8.0), Polygon(LUMP_S).buffer(12.0)]).union(box(-9, -24, 9, 1.6))
boards(under_.intersection(ends_).difference(CINEMA), 1.6, 1.9); boards(under_.difference(ends_).difference(unary_union([CORE.buffer(-0.3), KITCHEN.buffer(-0.3), CINEMA.buffer(-0.3), RAMP.buffer(-0.3)])), 3.2, 3.8)

seen = floor_.buffer(-0.8); n_ = 0
for j in range(-24, 25):                                                                  # (the lamps, three in a dark plate; the light they give is let out lower, a few for many)
    for i in range(-3, 8):
        u, v = i * 2.93 + 1.0 + (1.46 if j % 2 else 0.0), j * 2.93; p = Point(u, v)
        if not seen.contains(p) or hole.buffer(0.5).contains(p): continue
        y = min(high(u - 0.3, v), high(u + 0.3, v)) - 0.02
        if y < FL + 2.6: continue
        k.box('lit render', u - 0.28, u + 0.28, v - 0.1, v + 0.1, y - 0.03, y, INK_, 't'); n_ += 1
        for a in (-0.17, 0.0, 0.17): k.face('lamp', [(u + a - 0.06, v - 0.06, y - 0.035), (u + a + 0.06, v - 0.06, y - 0.035), (u + a + 0.06, v + 0.06, y - 0.035), (u + a - 0.06, v + 0.06, y - 0.035)], 0xfff4e2, (0, 0, -1), True)
        if n_ % 2: H.lamps.append((u, v, min(y - 0.5, FL + 3.0), 1.15))
for u, v in ((6.2, 27.0), (10.4, 38.5), (5.2, 9.0), (4.6, 44.0), (10.8, 50.5), (6.8, -16.0)):       # (black hatches, a projector in each)
    y = high(u, v) - 0.03; k.box('lit render', u - 0.9, u + 0.9, v - 0.55, v + 0.55, y - 0.02, y, 0x0c0c0d, 't'); k.box('lit render', u - 0.5, u + 0.5, v - 0.32, v + 0.32, y - 0.62, y - 0.22, 0x17181a); k.box('lit metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y - 0.22, y, 0x3a3b3e, 'tb')

# ---------------------------------------------------------------- the glass: slim dark posts; no post in a doorway
def glaze(a, b, top, step=2.3, n=None, skip=()):
    l = Line(a, b, n or (1, 0)); m = max(1, round(l.L / step))
    for i in range(m + 1):
        q = l.p(l.L * i / m)
        if any(d['line'].off(*q) ** 2 < 0.2 and abs(d['line'].at(*q) - d['s']) < d['w'] / 2 + 0.25 for d in H.doors): continue
        t = top(*q)
        if t > FL + 0.5: k.box('lit render', q[0] - 0.035, q[0] + 0.035, q[1] - 0.06, q[1] + 0.06, FL, t, INK_, 'tb')
def front(a, b, out_, top):                                                               # (clear glass from near by, the lit hall as a sheet from afar, open at the doors; its posts are the outside's)
    l = Line(a, b, out_); L = l.L; cuts = [0.0]
    for g in sorted((l.at(*d['line'].p(d['s'])), d['w']) for d in H.doors if abs(l.off(*d['line'].p(d['s']))) < 0.4 and 0 < l.at(*d['line'].p(d['s'])) < L): cuts += [g[0] - g[1] / 2 - 0.05, g[0] + g[1] / 2 + 0.05]
    cuts.append(L)
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        m = max(1, round((s1 - s0) / 2.3))
        for i in range(m):
            p, r = s0 + (s1 - s0) * i / m, s0 + (s1 - s0) * (i + 1) / m; z = 0.85 + 0.25 * rnd.random(); rise(l, near, 'clear', p, r, FL, top, 0x5a6f74, 0.02)
            for y0, y1, c0, c1 in ((FL - 1.1, FL + 0.9, 0x6a655d, 0x4a453f), (FL + 0.9, FL + 2.0, 0x4a453f, 0x9a9184), (FL + 2.0, FL + 2.9, 0x9a9184, 0xb08a5a)): l.sheet(kit('far'), 'lit render', p, r, y0, y1, lambda u, v, y, y0=y0, c0=c0, c1=c1: dim(c0 if y < y0 + 0.01 else c1, z), 0.02)
            rise(l, kit('far'), 'lit render', p, r, FL + 2.9, top, dim(0xa87c48, z), 0.02)
for a, b in zip(GLASS, GLASS[1:]): o = ((b[1] - a[1]), -(b[0] - a[0])); front(a, b, o if o[0] < 0 or a[1] < PORCH[1] - 4 else (-o[0], -o[1]), high)
E_ = lambda i: (E(st(i, 22)) + 0.0, st(i, 22)); lo = lambda u: END[0] + (END[1] - END[0]) * (u - us[0]) / (us[8] - us[0]) + 0.2
for i, j in CLEAR_E: front(E_(i), E_(j), (1, 0), lambda u, v: 7.6)
front((CLEAR_N[0], V0), (CLEAR_N[1], V0), (0, -1), lambda u, v: 8.0); front((us[CLEAR_S], S0(us[CLEAR_S])), (us[8], S0(us[8])), (0.38, 0.92), lambda u, v: lo(u))
for d in H.doors:                                                                         # (an open door's frame)
    l = d['line']
    for s in (d['s'] - d['w'] / 2, d['s'] + d['w'] / 2): l.block(k, 'lit render', s - 0.05, s + 0.05, -0.3, -0.02, FL, HEAD, INK_, 'tb')
    l.block(k, 'lit render', d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, -0.3, -0.02, HEAD - 0.05, HEAD + 0.12, INK_)
glaze((E(23.0) - 0.1, 23.0), (se[0] - 0.1, se[1]), lambda u, v: 7.7); glaze((E(-16.7) - 0.1, -16.7), (E(2.2) - 0.1, 2.2), lambda u, v: 7.7)
l = Line((BOARDS_S[-1][0], S0(BOARDS_S[-1][0])), se, (0, -1))      # (over the south doors the boards slope down)
for i in range(8, 14):
    a, b = l.L * i / 14, l.L * (i + 1) / 14; p, q = l.P(a, 0, 0), l.P(b, 0, 0); k.face('lit boards', [(p[0], p[1], min(lo(p[0]), high(*p[:2]) + 0.05)), (q[0], q[1], min(lo(q[0]), high(*q[:2]) + 0.05)), (q[0], q[1], high(*q[:2]) + 0.1), (p[0], p[1], high(*p[:2]) + 0.1)], dim(SPRUCE, 0.94), l.N)
    if not any('south door' in d['name'] and abs(d['line'].at(*p[:2]) - d['s']) < 2.4 for d in H.doors): l.block(k, 'lit render', a - 0.04, a + 0.04, 0, 0.12, FL, lo(p[0]), INK_, 'tb')
for foot, off, y in ((FOOT_N, 1.9, FL + 1.8), (FOOT_S, 2.6, FL + 1.8)):      # (a car stops where the boards are lower than its bonnet)
    e = foot.buffer(off, 4).exterior.simplify(0.15).intersection(floor_.buffer(0.3))
    for g in getattr(e, 'geoms', [e]):
        c = list(g.coords)
        for a, b in zip(c, c[1:]): both(a, b, (1, 0) if abs(a[0] - b[0]) < abs(a[1] - b[1]) else (0, 1), y)

# ---------------------------------------------------------------- walls
def run(pts, look, part, col, y1=8.0, foot=INK_, solid=True):                              # (pts: along a wall, look: a point on the side one sees it from)
    for a, b in zip(pts, pts[1:]):
        l = Line(a, b, (look[0] - (a[0] + b[0]) / 2, look[1] - (a[1] + b[1]) / 2)); inner(k, l, 0, l.L, FL, y1, part, col); l.block(k, 'lit render', 0, l.L, 0, 0.015, FL, FL + 0.1, foot, 'azbi') if foot else None
        if solid: both(l.a, l.b, l.n, 9.0)
    return l
BLACK_ = 0x2b2c30
run([(10.8, V0), (10.2, -63.1), (6.5, -42.6)], (12, -50), 'lit boards', BLACK_); cin = run([(6.5, -42.6), (5.76, -37.8)], (12, -40), 'lit render', BLACK_)      # (the cinema)
run([(12.1, -16.7), (12.1, -42.0)], (8, -30), 'lit render', WHITE_); run([(17.7, V0), (17.7, -48.6), (12.1, -48.6), (12.1, -42.0)], (11, -60), 'lit render', WHITE_)
run([(8.7, -16.7), (12.1, -16.7)], (10, -20), 'lit render', WHITE_, foot=None, solid=False); run([(12.1, -16.7), (E(-16.7), -16.7)], (15, -5), 'lit render', WHITE_)
core = run([(13.8, 23.0), (13.8, 2.3)], (8, 12), 'lit render', WHITE_); run([(13.8, 23.0), (E(23.0), 23.0)], (15, 30), 'lit render', WHITE_); run([(E(2.3), 2.3), (13.8, 2.3)], (15, -5), 'lit render', WHITE_)
lift = run([(13.8, 33.9), (13.8, 25.7)], (8, 30), 'lit render', WHITE_); run([(13.8, 25.7), (16.9, 25.7)], (15, 24), 'lit render', WHITE_); run([(16.9, 33.9), (13.8, 33.9)], (15, 40), 'lit render', WHITE_); run([(16.9, 25.7), (16.9, 33.9)], (20, 30), 'lit render', WHITE_)
run([(17.0, V0), (17.7, V0)], (16, -60), 'lit render', WHITE_, foot=None)

def lifts(l, ss):
    for s in ss: l.block(k, 'lit render', s - 0.95, s + 0.95, 0, 0.05, FL, FL + 2.5, 0x55585d, 'ib'); l.sheet(k, 'lit metal', s - 0.8, s + 0.8, FL, FL + 2.3, 0xc3c6ca, 0.06); l.block(k, 'lit render', s - 0.01, s + 0.01, 0.06, 0.07, FL, FL + 2.3, INK_, 'ib'); l.sheet(k, 'lamp', s + 1.1, s + 1.2, FL + 1.1, FL + 1.3, 0xffcf8a, 0.02, True)
lifts(lift, (lift.at(13.8, 28.1), lift.at(13.8, 31.1))); w = Line((12.1, -16.7), (12.1, -42.0), (-1, 0)); lifts(w, (w.at(12.1, -26.3), w.at(12.1, -29.2)))
s = w.at(12.1, -21.6); w.block(k, 'lit render', s - 1.0, s + 1.0, 0, 0.03, FL, FL + 2.3, 0xe2e0dc, 'ib'); w.block(k, 'lit render', s - 0.01, s + 0.01, 0.03, 0.04, FL, FL + 2.3, 0x8b8b8a, 'ib')      # (the way to the small stair, shut)

# the white block: closed doors, the upper box that stands out over the desk in its recess
s0, s1 = core.at(13.8, 21.2), core.at(13.8, 14.2); s0, s1 = min(s0, s1), max(s0, s1)
core.block(k, 'lit render', s0 - 0.6, s1 + 1.8, 0, 0.9, FL + 2.75, FL + 5.0, WHITE_, 'i'); core.sheet(k, 'lit render', s0, s1, FL + 0.1, FL + 2.75, 0x303238, 0.02); strip(k, core.p(s0 + 0.3, 0.45), core.p(s1 - 0.3, 0.45), FL + 2.72, 0.16, 1.1, 0xfff1dc)
counter(k, core, s0 + 0.2, s1 - 0.2, 0x26282c, 0x3a3c41, 1.5, 2.2, 1.02, 'lit render', solid=True); goods(k, core, s0 + 0.4, s1 - 0.4, 2.215, FL + 0.18, 0.55, 0.5, (0xd9604a, 0xe8b53a, 0xf2efe9, 0x5aa0a8, 0x8a6fb0, 0xf2efe9), False)
for i in range(3): a = s0 + 1.1 + 2.0 * i; core.block(k, 'lit render', a, a + 0.55, 1.75, 1.79, FL + 1.1, FL + 1.48, 0x101114, 'b'); core.sheet(k, 'lamp', a + 0.03, a + 0.52, FL + 1.13, FL + 1.45, 0xcfdcff, 1.745, True)
shelf(k, core, s0 + 0.4, s1 - 0.4, 'books', 0.34, 4); letters(k, core, (s0 + s1) / 2, FL + 3.35, 'KIRJASTO', 0.5, 0x24262a, 0.91, 'lit paint', 0, BOLD)
for v in (4.6, 8.8): s = core.at(13.8, v); core.block(k, 'lit render', s - 1.0, s + 1.0, 0, 0.03, FL, FL + 2.3, 0xe2e0dc, 'ib'); core.block(k, 'lit render', s - 0.01, s + 0.01, 0.03, 0.04, FL, FL + 2.3, 0x8b8b8a, 'ib'); core.block(k, 'lit metal', s + 0.1, s + 0.14, 0.03, 0.09, FL + 0.9, FL + 1.3, 0x9a9da3, 'ib')
s = core.at(13.8, 11.4); core.block(k, 'lit render', s - 1.3, s + 1.3, 0, 0.07, FL + 1.1, FL + 2.7, INK_, 'ib')      # (pictures of what is on, on a screen)
for i in range(3):
    for j in range(2): core.sheet(k, 'lamp', s - 1.2 + 0.82 * i, s - 0.46 + 0.82 * i, FL + 1.18 + 0.76 * j, FL + 1.86 + 0.76 * j, (0xe9c46a, 0x7fb0c9, 0xd77a61, 0xf0ede4, 0x8a9a6b, 0xb9a0cf)[i + 3 * j], 0.08, True)
for i in range(4):                                                                        # (the books' return: slots in the lifts' south wall)
    l = Line((16.9, 33.9), (13.8, 33.9), (0, 1)); a = 0.35 + 0.65 * i; l.block(k, 'lit render', a, a + 0.55, 0, 0.12, FL + 0.7, FL + 1.75, 0x3a3c41, 'i'); l.sheet(k, 'lamp', a + 0.1, a + 0.45, FL + 1.35, FL + 1.6, 0xd8e4ff, 0.13, True)

# ---------------------------------------------------------------- the glass hall for events
ev = [(8.7, -16.7), (8.7, 2.2), (13.8, 2.2)]
for a, b in zip(ev, ev[1:]):
    for w_ in (1, -1):
        l = Line(a, b, (-w_, 0) if a[0] == b[0] else (0, w_))
        if w_ > 0:
            l.sheet(near, 'clear', 0, l.L, FL + 0.1, FL + 3.0, 0x5a6f74); both(l.a, l.b, l.n, 9.0); m = round(l.L / 1.9)
            for i in range(m + 1): s = l.L * i / m; l.block(k, 'lit render', s - 0.025, s + 0.025, -0.06, 0.06, FL, FL + 3.0, INK_, 'tb')
            l.block(k, 'lit render', 0, l.L, -0.06, 0.06, FL, FL + 0.1, INK_, 'b')
        inner(k, l, 0, l.L, FL + 3.0, 8.0, 'lit render', WHITE_, o=0.07); l.block(k, 'lit render', 0, l.L, 0.0, 0.09, FL + 2.94, FL + 3.12, INK_, 'iaz')
l = Line((12.1, -16.7), (E(-16.7), -16.7), (0, 1)); l.block(k, 'lit render', 1.6, 8.0, 0, 0.1, FL + 1.3, FL + 4.4, INK_, 'i'); l.sheet(k, 'lamp', 1.7, 7.9, FL + 1.4, FL + 4.3, lambda u, v, y: mixed(0x2c4a78, 0xe7b27a, (y - FL - 1.4) / 2.9), 0.11, True)
k.box('lit wood', 12.6, E(-15) - 0.4, -16.6, -13.4, FL, FL + 0.32, 0x4a3a2c, 'b')
def seat(u, v): k.box('lit render', u - 0.24, u + 0.24, v - 0.22, v + 0.22, FL + 0.42, FL + 0.48, 0x24262b, 'n'); k.box('lit render', u - 0.24, u + 0.24, v + 0.18, v + 0.24, FL + 0.48, FL + 0.92, 0x24262b, 'b'); k.box('lit metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, FL, FL + 0.42, 0x6c7078, 'tb')
for r in range(9):
    for c in range(14):
        if c not in (6, 7): seat(11.2 + 0.7 * c, -10.9 + 1.25 * r)
for u in (11.5, 15.0, 18.5): strip(k, (u, -14.5), (u, 0.8), 7.3, 0.1, 0.8, 0xfff1dc)

# ---------------------------------------------------------------- the double spiral stair in its porch, black, its steps pale, small words all over its sides
SP, R0, R1 = PORCH, 2.35, 4.05
def helix(a0, turns=0.98, y1=11.6, n=34):
    for i in range(n):
        a, b = a0 + 2 * math.pi * turns * i / n, a0 + 2 * math.pi * turns * (i + 1) / n; y, z = FL + (y1 - FL) * i / n, FL + (y1 - FL) * (i + 1) / n; q = lambda t, r, h: (SP[0] + r * math.cos(t), SP[1] + r * math.sin(t), h); m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0); w = (-o[0], -o[1], 0)
        k.face('lit render', [q(a, R0, z), q(b, R0, z), q(b, R1, z), q(a, R1, z)], 0xd6d2c8, (0, 0, 1)); k.face('lit render', [q(a, R0, y - 0.14), q(b, R0, z - 0.14), q(b, R1, z - 0.14), q(a, R1, y - 0.14)], INK_, (0, 0, -1)); k.face('lit render', [q(a, R0, y), q(a, R1, y), q(a, R1, z), q(a, R0, z)], 0xb9b5ab, (math.sin(a), -math.cos(a), 0))
        k.face('lit metal', [q(a, R0, z + 0.004), q(a + 0.012, R0, z + 0.004), q(a + 0.012, R1, z + 0.004), q(a, R1, z + 0.004)], 0x4b4d52, (0, 0, 1))
        for r, n1 in ((R1, o), (R1 - 0.05, w), (R0, w), (R0 + 0.05, o)): k.face('lit render', [q(a, r, y - 0.3), q(b, r, z - 0.3), q(b, r, z + 1.2), q(a, r, y + 1.2)], INK_ if r > 3 else 0x222428, n1)
        for r in (R1 - 0.09, R0 + 0.09): k.bar('lit wood', q(a, r, y + 0.95), q(b, r, z + 0.95), 0.05, 0.05, 0xc79356, 'az')
        k.face('lit render', [q(a, R1, y + 1.2), q(b, R1, z + 1.2), q(b, R1 - 0.05, z + 1.2), q(a, R1 - 0.05, y + 1.2)], 0x35373c, (0, 0, 1))
        if 3 < i:
            for j in range(3): t0 = a + (b - a) * rnd.random() * 0.5; h = y - 0.1 + 0.36 * j + 0.1 * rnd.random(); k.face('lit render', [q(t0, R1 + 0.012, h), q(t0 + (b - a) * 0.7, R1 + 0.012, h + 0.05), q(t0 + (b - a) * 0.7, R1 + 0.012, h + 0.085), q(t0, R1 + 0.012, h + 0.035)], 0xdad8d2, o)
helix(math.radians(62)); helix(math.radians(62 + 180))
for i in range(8): a = math.pi * (i + 0.5) / 4; post(SP[0] + 3.2 * math.cos(a), SP[1] + 3.2 * math.sin(a), 1.35, 0.95, FL + 5, (-math.sin(a), math.cos(a)))
for i in range(24):                                                                       # (up through the ceiling into the dark floor over it)
    a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24; q = lambda t, r, y: (SP[0] + r * math.cos(t), SP[1] + r * math.sin(t), y); m = (a + b) / 2; y0 = lambda t: high(*q(t, HOLE, 0)[:2])
    k.face('lit render', [q(a, HOLE, y0(a) - 0.05), q(b, HOLE, y0(b) - 0.05), q(b, HOLE, 13.4), q(a, HOLE, 13.4)], INK_, (-math.cos(m), -math.sin(m), 0)); k.face('lamp', [q(a, 0, 13.3), q(b, HOLE, 13.3), q(a, HOLE, 13.3)], 0xcfd2d6, (0, 0, -1), True)
H.lamps += [(*SP, 9.5, 2.2), (*SP, 6.0, 1.6)]

# ---------------------------------------------------------------- the escalators, their handrails yellow; the pillars
for u in (17.9, 19.7):
    escalator(k, (u, 56.0), (u, 42.6), FL, 10.6)
    for e in (-0.6, 0.6):
        up = lambda s: FL + (10.6 - FL) * min(1, max(0, (s - 1.0) / 11.4)); L = 13.4
        for s, t in ((-0.35, 1.0), (1.0, 6.0), (6.0, 12.4)): k.bar('lit paint', (u + e, 56.0 - s, up(s) + 1.03), (u + e, 56.0 - t, up(t) + 1.03), 0.11, 0.09, YELLOW)
        k.box('lit paint', u + e - 0.055, u + e + 0.055, 56.3, 56.41, FL + 0.35, FL + 1.07, YELLOW, 'b')
k.box('lit render', 17.1, 20.5, 43.2, 48.6, 7.5, 7.7, 0x26282c)                          # (the dark opening they go up through)
for u, v in ((16.7, 40.4), (21.6, 40.4), (20.6, 59.8), (21.7, 28.6), (21.7, 47.0)): column(k, u, v, 0.26, WHITE_, y1=7.8)

# ---------------------------------------------------------------- the cinema's front, the restaurant
letters(k, cin, cin.L / 2, FL + 3.1, 'KINO', 0.62, 0xf4f2ee, 0.03, 'lamp', 0, BOLD, True); c2 = Line((10.2, -63.1), (6.5, -42.6), (1, 0.2))
for i, (a, b) in enumerate(((0xe9c46a, 0x8a3b52), (0x7fb0c9, 0x2f3d6a), (0xd9a08a, 0x3f5a4a), (0xcfc6e0, 0x5a3f6a))): s = c2.L - 2.2 - 3.4 * i; c2.block(k, 'lit render', s - 0.78, s + 0.78, 0, 0.07, FL + 0.85, FL + 3.05, 0x55585d, 'i'); c2.sheet(k, 'lamp', s - 0.7, s + 0.7, FL + 0.93, FL + 2.97, lambda u, v, y, a=a, b=b: mixed(b, a, (y - FL - 0.93) / 2.04), 0.075, True)
bar = Line((12.1, -48.4), (12.1, -42.2), (-1, 0)); L = bar.L                              # (the bar, its goods behind it, the boards with the food over it)
counter(k, bar, 0.2, L - 0.2, 0x2a2c30, 0xe8e2d6, 0.55, 1.2, 1.05, 'lit boards', solid=True); goods(k, bar, 0.4, L - 0.4, 0.9, FL + 1.12, 0.3, 0.42, SHELVES['food'][2]); shelf(k, bar, 0.2, L - 0.2, 'food', 0.3, 5)
for i in range(3): bar.block(k, 'lit render', 0.3 + 2.0 * i, 2.1 + 2.0 * i, 0.3, 0.36, FL + 2.75, FL + 3.5, INK_, 'i'); bar.sheet(k, 'lamp', 0.38 + 2.0 * i, 2.02 + 2.0 * i, FL + 2.82, FL + 3.43, 0xf4e4c6, 0.365, True)
letters(k, bar, L / 2, FL + 3.72, 'RAVINTOLA', 0.4, 0x24262a, 0.03, 'lit paint', 0, BOLD)
for s in (1.0, 3.0, 5.0): q = bar.p(s, 0.9); globes(k, *q, FL + 2.5, high(*q), 0.17, 1, power=0.9)
for v in (-62.4, -59.2, -56.0, -52.8): cafe(k, 16.0, v, 0x2b2d31 if v > -58 else 0xb98a55, 4)
for v in (-59.4, -55.6, -51.4): u = 10.2 - 3.7 * (v + 63.1) / 20.5 + 1.0; cafe(k, u, v, 0xb98a55 if v > -58 else 0x2b2d31, 3)
for v in (-61.0, -55.0): globes(k, 15.6, v, FL + 2.5, high(15.6, v), 0.22, 1, power=1.0)
for v in (-65.6, -57.6, -50.0): plant(k, 17.1, v, 1.5, 0.36, WHITE_)

def desk(u, v, w, d, col=0xe6dfd2):                                                       # (a table on four thin legs)
    k.box('lit wood', u - w / 2, u + w / 2, v - d / 2, v + d / 2, FL + 0.7, FL + 0.745, col, 'n')
    for a in (-1, 1):
        for b in (-1, 1): k.box('lit render', u + a * (w / 2 - 0.06) - 0.025, u + a * (w / 2 - 0.06) + 0.025, v + b * (d / 2 - 0.06) - 0.025, v + b * (d / 2 - 0.06) + 0.025, FL, FL + 0.7, INK_, 'tb')

# ---------------------------------------------------------------- on the floor: dark round poufs in heaps, tables to work at, low shelves, chess
def pouf(u, v, r=0.62, h=0.4, col=0x2d2e31): k.lathe('lit render', u, v, [(r * 0.86, FL), (r, FL + h * 0.35), (r, FL + h * 0.7), (r * 0.82, FL + h), (0, FL + h)], col, 11, cap=False); post(u, v, r * 0.8, r * 0.8, FL + 0.7)
for u, v, r, h in ((2.2, 47.2, 0.75, 0.38), (3.8, 48.4, 0.36, 0.5), (1.0, 49.0, 0.62, 0.38), (2.8, 50.4, 0.62, 0.38), (4.6, 50.6, 0.36, 0.5), (0.6, 51.4, 0.75, 0.38), (6.4, 52.6, 0.62, 0.38), (4.0, 53.0, 0.36, 0.5), (7.4, 54.4, 0.75, 0.38), (0.6, -12.6, 0.7, 0.38), (1.7, -14.0, 0.4, 0.5), (0.2, -14.6, 0.6, 0.38), (1.6, -16.4, 0.7, 0.38), (4.6, 19.6, 0.6, 0.38), (4.2, 21.6, 0.36, 0.5)): pouf(u, v, r, h)
for i in range(5):
    u, v = 11.4, 21.6 + 3.0 * i
    if 33 < v: v += 9.0
    desk(u, v, 0.9, 1.9)
    for e in (-1, 1): chair(k, u + e * 0.8, v - 0.45, (0, e), 0x26282c); chair(k, u + e * 0.8, v + 0.45, (0, e), 0x26282c)
    post(u, v, 1.0, 0.6, FL + 1.0, (0, 1))
for a, b in (((9.6, 46.6), (9.6, 50.6)), ((12.6, 48.0), (12.6, 52.0))): gondola(k, a, b, 'books', 3); post(a[0], (a[1] + b[1]) / 2, 0.45, 2.1, FL + 1.6)
for u, v in ((8.0, 57.6), (10.2, 59.4)):                                                  # (chess)
    desk(u, v, 1.0, 1.0, WHITE_); post(u, v, 0.55, 0.55, FL + 1.0)
    for i in range(6):
        for j in range(6):
            if (i + j) % 2: a, b = u - 0.36 + 0.12 * i, v - 0.36 + 0.12 * j; k.face('lit render', [(a, b, FL + 0.752), (a + 0.12, b, FL + 0.752), (a + 0.12, b + 0.12, FL + 0.752), (a, b + 0.12, FL + 0.752)], INK_, (0, 0, 1))
    for e in (-1, 1): chair(k, u + e * 0.95, v, (0, e), GREEN)
for u, v in ((20.9, 26.0), (20.9, 32.0), (12.9, 24.4), (12.9, 34.8)): plant(k, u, v, 1.6, 0.42, WHITE_)
end(power=1.35, sky=(0.62, 0.66, 0.78))
