"""Kumu, the art museum in the limestone bank, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into", then "would you be able to do a realism update to all the insides ... use whatever tools needed to get photos or layouts"), over the kit of
Tartu's halls.

What is real: the Land Board's laser scanned model and air photo (the sickle of a circle of 79.7 m, its straight side to the courtyard, the glazed strip along its
curve, the garden terrace a storey over the court with its long skylights, the way down to the park at the sickle's west tip); the museum's own map of its courtyard
and some thirty-five of its photographs (kumu.ekm.ee: the exhibition halls, the shop, the cafe, the auditorium's foyer; Wikimedia Commons). After them: the limestone
wall along the whole curve and the copper one over against it with the glass roof between, the long ramp up that wall from the park's foyer to the entrance hall, the
white boards out of the wall with a light at each, the two concrete bridges, the foyer's dark polished floor under its mezzanine, the posters and the birch doors of the
auditorium, the shop behind glass, the great hall under the terrace with its slanting skylights, the permanent galleries with oak on the floor and a band of light under
the ceiling, the curved wall of portraits.
What is made up: no plan of its rooms with measures was found, so how far each reaches is; every picture (nobody painted them: tools/tln/blender/kumuart.py); that the
great hall and the permanent galleries can be driven into from the corridor and off the terrace; the doors' width.

  <python with bpy> tools/tln/blender/kumu.py    # public/data/tln/bake/halls/kumu(in).bin, src/world/tln/halls/kumu.json

The wing in a bow across the court, the band of glass over the curve and the courtyard's low walls stay src/world/tln/kumu.js's.
Frame: u metres along the straight side (to the southeast), v metres into the block; heights the map's. Along the curve: r from the circle's middle, t in degrees from
the middle of the sickle, west below 0."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kumuart as pic                                                      # noqa: E402
from insides import *                                                     # noqa: F401,F403,E402

O, YAW, Z = (-2812.95, 3017.5), -0.65263, pic.R
F0, F, C, HEAD = 23.9, 27.55, 33.6, 32.4                                   # (the park's foyer; the court's floor, its hall's ceiling, its doors' tops)
F2, C2, HEAD2 = 34.35, 39.9, 38.4                                          # (the galleries, level with the terrace)
SKY, TOP, GH = 48.2, 49.2, 33.2                                            # (the glass roof over the ramp, the roof, the great hall's ceiling)
CC, RO, RS, RR, RC = -49.7, 79.65, 79.25, 75.4, 73.2                       # (the circle's middle, its wall outside and inside; the ramp's inner edge; the copper wall)
rad = math.radians
arc = lambda u, r=RC: math.sqrt(r * r - u * u) + CC
curve = lambda a, b, r=RC, n=None: [(u, arc(u, r)) for u in np.linspace(a, b, n or max(2, round(abs(b - a) / 2.6) + 1))]
P = lambda r, t: (r * math.sin(rad(t)), CC + r * math.cos(rad(t)))
ang = lambda t0, t1, more=(): [t0, *sorted({q for q in [-43 + 3 * i for i in range(28)] + list(more) if t0 + 0.4 < q < t1 - 0.4}), t1]      # (every ring is cut at the same angles)
pairs = lambda A: list(zip(A, A[1:]))
sect = lambda r0, r1, t0, t1: Polygon([P(r1, t) for t in ang(t0, t1)] + [P(r0, t) for t in reversed(ang(t0, t1))])
th = lambda u, r=RC: math.degrees(math.asin(u / r))
def cap_(u0, u1, v0, r=RC): return Polygon([(u0, v0), (u1, v0), *(P(r, t) for t in reversed(ang(th(u0, r), th(u1, r))))])      # (from a straight line out to the ring)
def bow(r, t0, t1, in_=True, more=()):
    for a, b in pairs(ang(t0, t1, more)): p, q = P(r, a), P(r, b); m = P(1.0, (a + b) / 2); d = (m[0], m[1] - CC); yield a, b, Line(p, q, (-d[0], -d[1]) if in_ else d)

BACK = [(47.0, 14.6), *curve(44.6, -39.0, RO, 33), (-41.2, 18.1)]
OUT = [(-53.7, 0.0), (53.7, 0.0), (50.4, 2.7), (43.0, 8.8), *BACK, (-38.8, 11.9), (-43.2, 8.7), (-48.2, 5.2)]
begin('kumu', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C, HEAD, TOP, city='tln'); H.level = True; own = Polygon(OUT); art('kumu'); parts.hold(0.12)
GLASS, FRAME, CONC, ROOF_ = 0x5f9c92, 0x26443f, 0xcfccc4, 0x9b9d9a
COPPER, BROWN = 0x74a493, 0x8a7a62
s, far = kit('shell'), kit('far')
yard = front(0, 0.0); X = lambda u: yard.at(u, 0.0); west = front(-40.0, 15.0); east = front(45.0, 11.7)
door('yard', (14.0, 0), 6.0, far=1.2, line=yard, g=F + 0.0); door('east', (32.6, 0), 5.6, far=1.2, line=yard, g=F - 0.2)
with level(F2, C2, HEAD2): door('terrace', (-8.0, 0), 6.0, far=1.0, line=yard, g=34.3)
with level(F0, 27.4, 27.2): door('park', (-40.0, 15.0), 4.5, far=4.5, line=west)

# ================================================================ the outside
sp = lambda a, b: sorted((X(a), X(b)))
def copper(l, s0, s1, y0, y1, step=2.6, row=0.62, k=s, part='metal', col=COPPER, o=0.0, skip=lambda s, y: False):
    """Sheets of green copper in courses, a brown one among them here and there."""
    n, m = max(1, round((s1 - s0) / step)), max(1, round((y1 - y0) / row))
    for j in range(m):
        e = 0.5 * (j % 2); A = [s0 + (s1 - s0) * min(1, max(0, (i + e) / n)) for i in range(0 if not e else -1, n + 1)]
        for a, b in pairs(A):
            y = y0 + (y1 - y0) * j / m
            if b - a > 0.05 and not skip((a + b) / 2, y + 0.3): q = rnd.random(); l.sheet(k, part, a, b, y, y0 + (y1 - y0) * (j + 1) / m, dim(mixed(col, BROWN, 0.7) if q > 0.92 else mixed(col, 0x4f7a78, rnd.random() * 0.6), 0.9 + 0.2 * rnd.random()), o)
def tall(l, s0, s1, y0, y1, bay=1.7, row=2.6, bar=0x2c3436):
    """Glass from floor to roof in a dark frame: clear from near, lit from far."""
    n, m = max(1, round((s1 - s0) / bay)), max(1, round((y1 - y0) / row)); l.sheet(kit('near'), 'clear', s0, s1, y0, y1, 0x5a6f74)
    for j in range(m): a, b = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m; l.sheet(far, 'lit render', s0, s1, a, b, dim(mixed(0x8d816f, 0x9fa6b4, j / m), 0.9 + 0.2 * rnd.random())); l.block(s, 'paint', s0, s1, -0.08, 0.08, b - 0.05, b + 0.05, bar, 'az')
    for i in range(n + 1): x = s0 + (s1 - s0) * i / n; l.block(s, 'paint', max(s0, x - 0.05), min(s1, x + 0.05), -0.12, 0.12, y0, y1, bar, 'tb')
glassfront(yard, *sp(5.35, 38.9), C + 0.15, bay=2.2, foot=0.4, bar=FRAME, band=FRAME)
with level(F2, C2, HEAD2): glassfront(yard, *sp(-25.0, 5.0), C2 + 0.1, bay=2.2, foot=0.4, bar=FRAME, band=FRAME)
def panes(a, b, y0, y1): curtain(yard, *sp(a, b), y0, y1, 'greenfoot', 1.75, 1.75, GLASS, base=27.0)
panes(5.0, 38.9, C + 0.15, TOP - 0.1); panes(-25.0, 5.0, C2 + 0.1, TOP - 0.1)
for a, b in ((-25.0, -32.0), (-32.0, -39.0)):
    y = min(land(u, -0.5) for u in np.linspace(a, b, 5)); panes(a, b, y + 0.7, TOP - 0.1); yard.block(s, 'concrete', *sp(a, b), 0, 0.14, y - 1.0, y + 0.7, CONC, 'bi')
for i, u in enumerate(np.linspace(-39.0, 38.9, 14)):                       # (the dark ribs of the bays, the lines of its storeys)
    y = max(land(u, -0.4), F if 5 < u < 40 else 0); d = [q for q in H.doors if q['line'] is yard and abs(X(u) - q['s']) < q['w'] / 2 + 0.2]; y = max([y, *[q['head'] for q in d]]); yard.block(s, 'metal', X(u) - 0.09, X(u) + 0.09, 0.02, 0.34, y, TOP + 0.1, FRAME, 'bi')
for y in (C2 + 0.1, 44.6): yard.block(s, 'metal', *sp(-39.0, 38.9), 0.02, 0.16, y - 0.12, y + 0.12, FRAME, 'i')
letters(s, yard, X(22.8), 34.6, 'KUMU', 2.6, 0xf4f1ea, 0.4, 'paint', 0.22, BOLD)
# (the two tips in copper: at the park two rows of windows by the ground, a pale strip high up)
def tip(l, s0, s1, bands=()):
    y = min(land(*l.p(t, 0.6)) for t in np.linspace(s0, s1, 4)) - 0.9; copper(l, s0, s1, y, TOP - 0.02, skip=lambda a, q: any(p < q < r for p, r in bands))
    for p, r in bands: l.sheet(s, 'curtain greenfoot', s0, s1, p - 0.4, r + 0.4, GLASS, -0.12, uv=lambda a, q: (a / 1.6, (q - 20) / 1.4)); l.block(s, 'metal', s0, s1, -0.12, 0.05, r + 0.2, r + 0.4, FRAME, 'azi')
for l in H.F:
    if l.L < 0.05: continue
    if l is yard: tip(l, *sp(-53.7, -39.0), ((24.6, 26.3), (29.0, 30.2), (44.2, 46.0))); tip(l, *sp(38.9, 53.7), ((44.2, 46.0),)); continue
    if l is west or l is east: continue
    m = l.p(l.L / 2)
    if math.dist(m, (0, CC)) > 78.5:
        y = min(land(*l.p(t, 0.6)) for t in (0.1, l.L / 2, l.L - 0.1)) - 0.9; skin(l, 'drystone', 0, l.L, y, TOP - 0.02, 0xcfc9ba, 0.0, 2.6, [27, 30, 33, 36, 39, 42, 45], 0.06)
        l.block(s, 'concrete', 0, l.L, 0, 0.1, y, y + 1.2, CONC, 'bi')
    else: tip(l, 0, l.L, ((24.6, 26.3), (29.0, 30.2), (44.2, 46.0)) if m[0] < 0 else ((44.2, 46.0),))
with level(F0, 27.4, 27.2): glassfront(west, 0.0, west.L, 27.6, bay=1.7, foot=0.5, bar=0x2c3436, band=0x2c3436)
tall(west, 0.0, west.L, 27.6, 45.2); tall(east, 0.0, east.L, F, 45.2); east.block(s, 'concrete', 0, east.L, -0.1, 0.12, min(land(*east.p(t, 0.6)) for t in (0.3, 3, 6)) - 0.9, F, CONC, 'bi')
for l in (west, east): copper(l, 0, l.L, 45.2, TOP - 0.02, col=0x39443f)
roof(OUT, TOP - 0.05, TOP + 0.3, ROOF_, 0x3f4a46)
V_, T_, _ = glyphs('ENTER HERE', 5.2, BOLD); cu = lambda i: (0.4 + V_[i][0], 9.8 - V_[i][1], TOP + 0.02)      # (what is painted on its roof, to be read from the air)
for t in T_: s.face('paint', [cu(i) for i in t], 0xd9dad6, (0, 0, 1))
for p in ([(27.5, 6.6), (31.6, 6.6), (31.6, 7.6), (27.5, 7.6)], [(30.6, 4.8), (33.4, 7.1), (30.6, 9.4)]): s.face('paint', [(*q, TOP + 0.02) for q in p], 0xd9dad6, (0, 0, 1))
for u, v, w, d, h in ((-21.5, 17.6, 8.0, 3.0, 1.7), (22.6, 18.2, 6.0, 2.4, 1.4), (-4, 13.6, 4.0, 2.2, 1.2), (12, 14.2, 3.0, 2.0, 1.1), (-41, 3.6, 3.0, 2.0, 1.0)): s.box('metal', u - w / 2, u + w / 2, v - d / 2, v + d / 2, TOP, TOP + h, 0xb3b6b5, 'b')

# ---------------------------------------------------------------- the courtyard, and the terrace beside it: a lawn between the great hall's skylights
slab_ = lambda i, j: dim(mixed(0xc9c4ba, 0xd6cfc6, 0.25 * ((i * 7 + j * 5) % 5)), 0.95 + 0.02 * ((i * 3 + j) % 4))
ring_ = Polygon([(69.4 * math.cos(t), CC + 69.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 91)[:-1]])
WU, WN, TN, TW, TE = 5.0, -34.0, -35.5, -28.0, -23.5                       # (the wall between the two, how far north it goes; the terrace's north end, its lawn's foot and head)
level_, tilt = R(WU + 0.3, -26.5, 26.0, 0.36), R(26.0, -26.5, 50.0, 0.36).intersection(ring_); py = lambda u, v: F + 0.0 - 0.0375 * (u - 26.0)
hall(level_, None, ceil=None); hall(tilt, None, ceil=None, plane=py); tiles(s, 'slabs', level_, F, 3.5, slab_, 1); tiles(s, 'slabs', tilt, py, 3.5, slab_, 1)
TY = 34.3; bank = lambda u, v: TY + (u - TE) * 0.42
BARS = [(-29.2, TW, 0.3), (-21.5, TW, 0.3), (-13.7, TW, 0.3), (-5.9, TW, -12.5)]      # (v of its middle, from u to u)
H.decks += [dict(p=[(TE, TN), (WU, TN), (WU, 0.36), (TE, 0.36)], y=TY), dict(p=[(TW, TN), (TE, TN), (TE, 0.36), (TW, 0.36)], y=bank)]
paved = unary_union([R(TE, -3.4, WU, 0.0), R(0.3, TN, WU, 0.0)]); lawn = R(TW, TN, 0.3, -3.4).difference(unary_union([R(a, v - 1.6, b, v + 1.6) for v, a, b in BARS]))
tiles(s, 'slabs', paved, TY, 3.5, slab_, 1); tiles(s, 'lawn', lawn.intersection(R(TE, TN, 9, 9)), TY, 4.0, 0x9fc48d, 1); tiles(s, 'lawn', unary_union([lawn.intersection(R(TW, TN, TE, 9)), R(TW, -3.4, TE, 0.0)]), bank, 4.0, 0x97bd86, 1)
for l in (Line((TW, TN), (TW, 0.0), (-1, 0)),): rise(l, s, 'lawn', 0, l.L, 31.2, bank, 0x8fb57f)
H.dig += [(R(TE - 1.0, TN - 0.6, WU - 0.4, 0.2), 33.7), (R(TW - 0.2, TN - 0.6, TE - 1.0, 0.2), 31.9), (R(2.2, WN + 1.0, 6.2, 0.2), F - 0.35)]
for v, a, b in BARS:
    l = Line((a, v + 1.62), (b, v + 1.62), (0, 1)); e = TE - 0.4           # (over the hall no deeper than the terrace, or they hang from its ceiling)
    for p, q, y in ((a, e, 31.4), (e, b, 34.0)): s.box('concrete', p, q, v - 1.65, v + 1.6, y, TY + 1.5, CONC, 'bn'); l.sheet(s, 'concrete', p - a, q - a, y, TY + 0.25, CONC, -0.02)
    l.sheet(s, 'curtain greenfoot', 0, l.L, TY + 0.25, TY + 1.3, GLASS, -0.02, uv=lambda a, y: (a / 1.6, 0.1 + (y - TY) / 1.4))
    l.block(s, 'concrete', -0.05, l.L + 0.05, -3.35, 0.1, TY + 1.3, TY + 1.5, dim(CONC, 1.05), 'b')
    for q in sides([(a, v - 1.65), (b, v - 1.65), (b, v + 1.7), (a, v + 1.7)]): both(q.a, q.b, q.n, TY + 1.5, 33.9 if a > TE - 1 else 31.0)
w = Line((WU, WN), (WU, -0.02), (1, 0)); w.block(s, 'concrete', 0, w.L, -0.02, 0.3, F - 1.2, TY + 0.45, CONC, 'b'); both(w.p(0), w.p(w.L), w.n, TY + 0.5)
for i in range(1, 8): x = w.L * i / 8; w.block(s, 'concrete', x - 0.03, x + 0.03, 0.29, 0.305, F, TY + 0.4, dim(CONC, 0.8), 'tb')
n = Line((3.4, WN), (WU + 0.3, WN), (0, -1)); n.block(s, 'concrete', 0, n.L, -0.3, 0, F - 1.2, TY + 0.45, CONC, 'b'); both(n.p(0), n.p(n.L), n.n, TY + 0.5)
for u, v in ((9.0, -21.0), (9.0, -12.0), (42.0, -20.0), (47.0, -9.0)):     # (benches of concrete with a wooden top)
    s.box('concrete', u - 1.6, u + 1.6, v - 0.3, v + 0.3, F - 0.6, F + 0.36, CONC, 'b'); s.box('wood', u - 1.62, u + 1.62, v - 0.32, v + 0.32, F + 0.36, F + 0.45, 0xa87c52, ''); post(u, v, 1.62, 0.32, F + 0.9)
def steel(u, v, y, h, col, part='metal', k=s):                             # (a red steel figure in the court, a white one on the terrace)
    Q = [(u - 1.1, v, y), (u + 0.7, v + 0.3, y + h * 0.34), (u - 0.5, v - 0.2, y + h * 0.62), (u + 0.9, v, y + h)]
    for a, b in zip(Q, Q[1:]): k.bar(part, a, b, 0.34, 0.34, col, '')
    k.lathe(part, u, v, [(1.3, y - 0.1), (1.3, y + 0.12)], 0x8d8b87, 16)
steel(40.0, -12.5, py(40, 0), 4.6, 0xc8553f); post(40.0, -12.5, 1.2, 1.2, F + 4); steel(-19.4, -1.7, TY, 3.0, 0xf1efe9); block_at(-19.4, -1.7, 1.2, 1.2, TY + 3, 33.9)
# (the cafe's deck by the park: boards, white parasols, orange chairs)
CY = 23.75; s.box('boards', -62.4, -55.6, -3.4, 3.0, 22.4, CY, 0xa58d72, 'b'); [wall(l.a, l.b, l.n, CY + 0.9) for l in sides([(-62.4, -3.4), (-55.6, -3.4), (-55.6, 3.0), (-62.4, 3.0)])]
for i, (u, v) in enumerate(((-60.9, -1.6), (-60.7, 1.3), (-57.4, -1.7), (-57.2, 1.2))):
    s.box('boards', u - 0.4, u + 0.4, v - 0.4, v + 0.4, CY + 0.7, CY + 0.76, 0xe9e4da, ''); s.box('metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, CY, CY + 0.7, 0x55595c, 'tb')
    for a, b in ((0.85, 0), (-0.85, 0), (0, 0.85), (0, -0.85)): x, y = u + a, v + b; s.box('paint', x - 0.24, x + 0.24, y - 0.24, y + 0.24, CY + 0.4, CY + 0.46, 0xe2663a, ''); s.box('paint', x - 0.24 + (0.42 if a > 0 else 0), x + 0.24 - (0.42 if a < 0 else 0), y - 0.24 + (0.42 if b > 0 else 0), y + 0.24 - (0.42 if b < 0 else 0), CY + 0.46, CY + 0.84, 0xd95b31, 'b')
    if i % 3 == 0: s.lathe('paint', u + 0.6, v + 0.6, [(0.04, CY), (0.04, CY + 2.3)], 0xd9dad6, 6, cap=False); s.lathe('paint', u + 0.6, v + 0.6, [(1.9, CY + 2.25), (1.9, CY + 2.35), (0.05, CY + 2.95)], 0xf4f2ec, 8, cap=False)

# ================================================================ inside: the parts many rooms share
WHITE_, NIGHT, BIRCH, BIRCH2, GREY, DARK_, OAK2 = 0xf1efea, 0x24282b, 0xdcb981, 0xcda56b, 0x59636a, 0x33393d, 0xd0a878
def framed(k, l, x, y, w, h, piece, frame=0x2a2624, o=0.0, edge=0.05, label=True, lit=False):
    """A picture in its frame, its middle at x along the wall, its foot at y, a small white label beside it."""
    l.block(k, 'lit wood', x - w / 2 - edge, x + w / 2 + edge, o, o + 0.05, y - edge, y + h + edge, frame, 'i'); paint(l, x - w / 2, x + w / 2, y, y + h, Z[piece], o + 0.056, k=k, step=2.4, lit=lit)
    if label: l.sheet(k, 'lit render', x + w / 2 + edge + 0.12, x + w / 2 + edge + 0.32, y + 0.05, y + 0.19, 0xf4f2ee, o + 0.012)
def track(k, a, b, y, n=4, power=6.0, aim=(0, 0.6)):
    """A black rail under the ceiling with small lamps on it that look to a wall."""
    k.bar('lit metal', (*a, y), (*b, y), 0.04, 0.05, NIGHT, '')
    for i in range(n):
        t = (i + 0.5) / n; u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k.box('lit metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y - 0.22, y - 0.02, 0xe9e7e2, 't'); k.box('lamp', u - 0.04, u + 0.04, v - 0.04, v + 0.04, y - 0.235, y - 0.22, 0xfff3df, 't'); H.lamps.append((u + aim[0] * 0.4, v + aim[1] * 0.4, y - 0.4, power))
def island(k, u, v, way, long, thick, y0, y1, col, low=None, foot=NIGHT):
    """A wall that stands free in a room: its two long sides, looked at from either."""
    e = (-way[1], way[0]); q = lambda a, b: (u + way[0] * a + e[0] * b, v + way[1] * a + e[1] * b); c = [q(-long / 2, -thick / 2), q(long / 2, -thick / 2), q(long / 2, thick / 2), q(-long / 2, thick / 2)]; Ls = sides(c)
    for l in Ls: l.sheet(k, 'lit render', 0, l.L, y0 + 0.12, y1, col, 0); l.sheet(k, 'lit render', 0, l.L, y0, y0 + 0.12, foot, -0.02)
    k.face('lit render', [(*p, y1) for p in c], col, (0, 0, 1)); block_at(u, v, long / 2, thick / 2, y1, y0 - 0.4 if low is None else low, way); return [l for l in Ls if l.L > thick + 0.2]
def rail2(k, a, b, ya, yb, n_, low=None, solid=True, h=1.0, col=GREY):
    """The museum's railing: grey panels between slim posts, a wooden rail on them."""
    l = Line(a, b, n_); m = max(1, round(l.L / 1.9)); Y = lambda x: ya + (yb - ya) * x / l.L
    for i in range(m):
        x0, x1 = l.L * i / m, l.L * (i + 1) / m
        for o in (0.025, -0.025): k.face('lit render', [l.P(x0 + 0.05, o, Y(x0) + 0.1), l.P(x1 - 0.05, o, Y(x1) + 0.1), l.P(x1 - 0.05, o, Y(x1) + h - 0.08), l.P(x0 + 0.05, o, Y(x0) + h - 0.08)], col, l.N if o > 0 else l.I)
        k.bar('lit metal', l.P(x0, 0, Y(x0) - 0.25), l.P(x0, 0, Y(x0) + h), 0.05, 0.07, 0x3f474c, 'az')
    k.bar('lit wood', l.P(0, 0, ya + h + 0.03), l.P(l.L, 0, yb + h + 0.03), 0.07, 0.07, 0xb0713f, 'az')
    if solid: both(a, b, l.n, max(ya, yb) + 1.15, low)
def copper_in(l, y0, y1, k, holes=(), step=1.95, row=0.9):
    """The copper wall inside: courses with a dark seam under each."""
    copper(l, 0, l.L, y0, y1, step, row, k, 'lit panels', 0x6f8f86, skip=lambda x, y: any(a < y < b for a, b in holes)); m = max(1, round((y1 - y0) / row))
    for j in range(m):
        y = y0 + (y1 - y0) * j / m
        if not any(a + 0.1 < y < b - 0.1 for a, b in holes): l.sheet(k, 'lit metal', 0, l.L, y, y + 0.035, 0x2a3836, 0.02)

with zone('a'):
    k = kit('in')
    # ---- the park's foyer, the way on under the entrance hall, the ramp
    foy = unary_union([cap_(-38.3, -16.0, 3.0), sect(RC - 0.02, RS, -33.0, -22.0).intersection(own), sect(RC - 0.02, RR, -22.0, 2.0), Polygon([(-38.4, 12.6), (-38.2, 12.6), P(74, -31), P(74, -32.1), (-39.0, 12.24)]).intersection(own)]).buffer(0.03, join_style=2).buffer(-0.03, join_style=2)
    ry = lambda t: F0 + (F - F0) * (t + 22.0) / 30.0
    with level(F0, 27.1, 27.0): hall(foy, 'lit terrazzo', 0x5d6367, None, 1.6)
    for t0, t1 in pairs(ang(-22.0, 8.0)):
        m = (t0 + t1) / 2; c, d = P(77.3, m), (math.cos(rad(m)), -math.sin(rad(m))); g = (ry(t1) - ry(t0)) / (2 * 77.3 * math.sin(rad((t1 - t0) / 2)))
        hall(sect(RR, RS, t0, t1), 'lit concrete', 0xb3b0a7, None, 1.6, plane=lambda u, v, c=c, d=d, g=g, y=ry(m): y + g * ((u - c[0]) * d[0] + (v - c[1]) * d[1]))
        l = Line(P(RR, t0), P(RR, t1), (-P(1, m)[0], CC - P(1, m)[1])); rise(l, k, 'lit render', 0, l.L, F0, lambda u, v, t0=t0, t1=t1, l=l: ry(t0 + (t1 - t0) * l.at(u, v) / l.L), DARK_)
        rail2(k, l.a, l.b, ry(t0), ry(t1), l.n)
    # ---- the entrance hall and its corridor
    lob = unary_union([cap_(3.0, 38.3, 0.35), sect(RC - 0.02, RS, 8.0, 36.1).intersection(own), sect(RC - 0.02, RR, 2.0, 8.0), R(-16.0, 0.35, 3.05, 8.5)]).buffer(0.03, join_style=2).buffer(-0.03, join_style=2)
    H.base = [(list(lob.exterior.coords[:-1]), F, C)]; tiles(k, 'lit terrazzo', lob, F, 1.8, 0xc3c2b7, 1)
    for d in H.doors[:2]: u = d['line'].p(d['s'])[0]; q = R(u - d['w'] / 2, -0.05, u + d['w'] / 2, 0.35); hall(q, 'lit terrazzo', 0xb9b8ad, None)
    block = cap_(-16.0, 3.0, 8.5)
    under_ = cap_(-38.3, 38.3, 0.35).difference(block); tiles(k, 'lit render', under_, C, 2.6, WHITE_, -1)
    H.under += [(R(-38.0, 3.0, -16.0, 9.6), 26.95), (R(-38.3, 0.35, 3.0, 9.6), C - 0.15), (cap_(3.0, 38.3, 0.35), C - 0.15), (sect(RC, RS, -31.5, 36.1), SKY - 0.25), (cap_(-38.3, -16.0, 9.6), C - 0.15)]
    spots(k, R(-16.0, 0.35, 3.0, 8.5), 3.6, 5.5, y=C); spots(k, cap_(3.6, 27.0, 0.35), 4.0, 6.5, y=C); spots(k, R(27.8, 0.6, 38.0, 7.8), 3.6, 5.0, y=C); spots(k, R(-37.6, 0.8, -16.2, 11.6), 4.0, 4.5, y=C)
    # ---- the limestone along the whole curve, in courses; white boards out of it, a light on each
    top_ = lambda t: F0 if t < -21.5 else min(F, ry(t)); ROWS = [F0 + 2.43 * i for i in range(11)]
    for j, (t0, t1, l) in enumerate(bow(RS, -31.2, 36.05)):
        y0 = top_(t0) - 0.05; ys = [y0, *[y for y in ROWS if y0 + 0.4 < y < SKY - 0.4], SKY]
        for i, (a, b) in enumerate(pairs(ys)): l.sheet(k, 'lit drystone', 0, l.L, a, b, dim(mixed(0xc9c4b6, 0xb3ada0, ((i * 5 + j * 3) % 7) / 7), 0.97 + 0.03 * ((i + j) % 2)), 0)
        both(l.a, l.b, l.n, SKY)
        if j in (6, 11, 15): l.sheet(k, 'lit metal', 0.5, l.L - 0.3, y0 + 1.9, y0 + 2.5, 0x15181a, 0.05)
    for t in np.arange(-28.0, 35.0, 3.0):
        y = top_(t) + 3.6; a, b = P(RS, t), P(77.2, t); l = Line(a, b, (math.cos(rad(t)), -math.sin(rad(t)))); l.block(k, 'lit render', 0.0, l.L, -0.2, 0.2, y, y + 0.26, 0xf4f2ec, 'a'); l.sheet(k, 'lamp', 0.05, 0.5, y + 0.28, y + 0.32, 0xfff0d2, 0); H.lamps.append((*P(78.85, t), y + 0.55, 6.5)); H.lamps.append((*P(78.7, t), y - 0.3, 3.0))
    # ---- the copper wall over against it, from the entrance hall's ceiling up; the galleries' long opening in it; a line of light under the glass
    HOLE = (F2 + 1.05, 37.4)
    for t0, t1, l in bow(RC, -31.55, 36.3, False, (-12.0, -8.0)):
        o_ = -12.01 < t0 and t1 < -7.99; copper_in(l, C, 45.6, k, (HOLE,) if o_ else ()); l.block(k, 'lit metal', 0, l.L, -0.05, 0.28, 45.6, 46.1, 0x1d2324, 'az'); l.sheet(k, 'lamp', 0, l.L, 46.12, 46.22, 0xffdf9a, 0.12); l.sheet(k, 'lit render', 0, l.L, 46.1, SKY, 0xe9e6de, 0.0)
        both(l.a, l.b, l.n, SKY, C + 0.2)
    for t0, t1, l in bow(RC, th(38.3), 36.3, False): copper_in(l, F, C, k); both(l.a, l.b, l.n, C + 0.4)
    # ---- the glass roof between the two
    for i, (t0, t1) in enumerate(pairs(ang(-31.3, 36.1))):
        for j, (r0, r1) in enumerate(((RC, 76.2), (76.2, RS))): k.face('lamp', [(*P(r0, t0), SKY + 0.3), (*P(r0, t1), SKY + 0.3), (*P(r1, t1), SKY + 0.3), (*P(r1, t0), SKY + 0.3)], mixed(0xa9b8e6, 0xf0c6cf, 0.5 + 0.5 * math.sin(i * 0.45 + j)), (0, 0, -1), lit=True); k.bar('lit metal', (*P(r0, t0), SKY + 0.2), (*P(r0, t1), SKY + 0.2), 0.08, 0.14, 0x2b3436, 'az')
        k.bar('lit metal', (*P(RC, t0), SKY + 0.1), (*P(RS, t0), SKY + 0.1), 0.12, 0.42, 0x2b3436, 'az')
    # ---- two bridges of concrete across, over the ramp's head
    for t0, t1, y0, y1 in ((8.2, 10.4, 33.2, 34.35), (10.6, 12.6, 37.7, 38.85)):
        q = sect(RC, RS, t0, t1); tiles(k, 'lit concrete', q, y0, 4.0, 0xc4bfb4, -1); tiles(k, 'lit concrete', q, y1, 4.0, 0xb5b1a7, 1)
        for t, g in ((t0, -1), (t1, 1)): l = Line(P(RC, t), P(RS, t), (g * math.cos(rad(t)), -g * math.sin(rad(t)))); l.sheet(k, 'lit concrete', 0, l.L, y0, y1, 0xcac5ba); l.sheet(k, 'lit metal', 0, l.L, y1 - 0.1, y1, NIGHT, 0.02)
        [k.face('lamp', [(p[0] + 0.12 * a, p[1] + 0.12 * b, y0 - 0.015) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0xfff3df, (0, 0, -1), lit=True) or H.lamps.append((*p, y0 - 0.2, 3.5)) for p in (P(75, (t0 + t1) / 2), P(77.6, (t0 + t1) / 2))]
    # ---- the edge of the entrance hall over the way below: its sign, looked at as one comes up
    l = Line(P(RC, 2.0), P(RR, 2.0), (-1, 0)); l.sheet(k, 'lit render', 0, l.L, F - 0.5, F + 1.05, 0xe6e4de); paint(l, 0.05, l.L - 0.05, F + 0.12, F + 0.9, Z['sign'], 0.012, k=k); q = Line(l.a, l.b, (1, 0)); q.sheet(k, 'lit render', 0, l.L, F, F + 1.05, 0xe6e4de, 0.06); both(l.a, l.b, l.n, F + 1.15)
    k.bar('lit wood', l.P(0, -0.03, F + 1.08), l.P(l.L, -0.03, F + 1.08), 0.09, 0.07, 0xb0713f, 'az'); l.sheet(k, 'lit render', 0, l.L, F0, F - 0.5, 0x23272a, -0.9); l.sheet(k, 'lit boards', 0.5, 1.5, F0, F0 + 2.2, 0x4a5257, -0.86)
    for t0, t1, q in bow(RR, 2.0, 8.0, False): rail2(k, q.a, q.b, F, F, q.n)
    for r in (73.5, 75.1): p = P(r, -12.4); k.lathe('lit metal', *p, [(0.16, F0), (0.16, F0 + 0.03), (0.025, F0 + 0.05), (0.025, F0 + 1.0), (0.05, F0 + 1.04)], 0xb9bdbf, 8)
    a, b = P(73.5, -12.4), P(75.1, -12.4); [k.bar('lit render', (a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4, F0 + 0.95 - 0.28 * math.sin(math.pi * i / 4)), (a[0] + (b[0] - a[0]) * (i + 1) / 4, a[1] + (b[1] - a[1]) * (i + 1) / 4, F0 + 0.95 - 0.28 * math.sin(math.pi * (i + 1) / 4)), 0.035, 0.035, 0x7a2430, 'az') for i in range(4)]; both(P(RC, -12.4), P(RR, -12.4), (-1, 0), F0 + 1.3)
    # ---- the copper block between them: the foyer's end, the corridor's birch, the desk's wall
    for t0, t1, l in bow(RC, -12.62, 2.35, False): copper_in(l, F0, C, k); both(l.a, l.b, l.n, C)
    l = Line((-16.0, 3.0), (-16.0, arc(-16.0)), (-1, 0)); copper_in(Line(l.p(0), l.p(6.6), l.n), F0, 27.1, k); copper_in(Line(l.p(6.6), l.p(l.L), l.n), F0, C, k); copper_in(Line((-16.0, 8.5), (-16.0, 9.6), (-1, 0)), F, C, k, step=1.2); both(l.p(0), l.p(l.L), l.n, 27.2); both((-16.0, 8.5), l.p(l.L), l.n, C)
    l = Line((-16.0, 8.5), (3.0, 8.5), (0, -1)); both(l.a, l.b, l.n, C)
    for i in range(7):
        for j in range(5): l.sheet(k, 'lit boards', l.L * i / 7 + 0.015, l.L * (i + 1) / 7 - 0.015, F + (C - F) * j / 5 + 0.012, F + (C - F) * (j + 1) / 5 - 0.012, dim(BIRCH, 0.94 + 0.08 * ((i * 3 + j * 5) % 4) / 3), 0.0)
    l = Line((3.0, 8.5), (3.0, arc(3.0)), (1, 0)); copper_in(l, F, C, k); both(l.a, l.b, l.n, C)
    for x in (11.2, 13.6): l.block(k, 'lit metal', x - 0.95, x + 0.95, 0.03, 0.12, F, F + 2.55, 0xc2c6c8, 'bi'); l.sheet(k, 'lit metal', x - 0.8, x + 0.8, F, F + 2.4, 0x8d9396, 0.125); l.sheet(k, 'lit metal', x - 0.012, x + 0.012, F, F + 2.4, 0x2b2f31, 0.13)
    q = Line((5.2, 9.6), (5.2, 17.0), (1, 0)); counter(k, q, 0, q.L, 0xe7e4dc, 0x3a4044, h=1.06); q.sheet(k, 'lamp', 0.3, q.L - 0.3, F + 0.1, F + 0.16, 0xffe9c4, 0.36, True); post(5.1, 13.3, 0.45, 3.75, F + 1.2)
    letters(k, l, 4.8, F + 3.5, 'Info  ·  Kassa  ·  Tickets', 0.4, 0xf4f1ea, 0.06, 'lamp', 0, BOLD, True); [k.box('lit metal', 5.05, 5.12, v - 0.28, v + 0.28, F + 1.15, F + 1.5, 0x1d2022, '') for v in (11.4, 13.4, 15.4)]
    for i, p in enumerate(('print0', 'print1', 'print2', 'print3')): framed(k, Line((-16.0, 8.5), (3.0, 8.5), (0, -1)), 3.0 + 4.2 * i, F + 1.2, 1.5, 1.5, p, 0xf4f2ec, 0.03)
    # ---- the glass to the court, dark round columns along the curve, the seats by them
    g = Line((3.0, 0.35), (38.3, 0.35), (0, 1)); gx = lambda u: g.at(u, 0.35); gaps = [(gx(d['line'].p(d['s'])[0]) - d['w'] / 2, gx(d['line'].p(d['s'])[0]) + d['w'] / 2) for d in H.doors[:2]]
    inner(k, g, 0, gx(5.4), F, C, 'lit render', WHITE_); glassy(k, (5.4, 0.35), (38.3, 0.35), (0, 1), F + 0.3, HEAD, C, gaps=[(a - 2.4, b - 2.4) for a, b in gaps], step=2.2, col=0xdedcd4); [g.sheet(k, 'lit render', a, b, HEAD, C, 0xdedcd4) for a, b in gaps]
    for t in (9.6, 19.0): u, v = P(RC - 0.35, t); column(k, u, v, 0.34, 0x48545b, 'lit render', F, C)
    q = Line((25.6, 9.4), (25.6, 13.4), (-1, 0)); q.block(k, 'lit render', 0.0, 4.0, 0.0, 0.7, F + 0.2, F + 0.44, NIGHT, ''); q.block(k, 'lit render', 0.0, 4.0, -0.04, 0.14, F + 0.44, F + 0.84, NIGHT, 'b'); q.block(k, 'lit wood', -0.06, 0.0, -0.05, 0.72, F, F + 0.62, BIRCH, 'b'); q.block(k, 'lit wood', 4.0, 4.06, -0.05, 0.72, F, F + 0.62, BIRCH, 'b'); post(25.3, 11.4, 0.4, 2.05, F + 0.9)
    # ---- the shop behind glass: birch shelves and tables, a white wall with its name, laths beside it
    SV, SU, SE = 8.0, 27.5, 38.3; bk = arc(SE)
    fr = Line((SU, SV), (SE, SV), (0, -1)); fr.block(k, 'lit render', 0.0, 4.0, -0.12, 0.0, F, F + 3.0, WHITE_, 'bi'); paint(fr, 1.7, 3.5, F + 1.45, F + 2.76, Z['shop'], 0.012, k=k); fr.block(k, 'lit render', 0.0, fr.L, -0.14, 0.02, F + 3.0, F + 3.14, 0x20292e, 'i')
    kit('near').face('clear', [fr.P(0, -0.05, F + 3.14), fr.P(fr.L, -0.05, F + 3.14), fr.P(fr.L, -0.05, C), fr.P(0, -0.05, C)], 0x5a6f74, fr.N); kit('near').face('clear', [fr.P(4.0, -0.05, F), fr.P(6.6, -0.05, F), fr.P(6.6, -0.05, F + 3), fr.P(4.0, -0.05, F + 3)], 0x5a6f74, fr.N); both(fr.a, fr.b, fr.n, C)
    for i in range(24): fr.block(k, 'lit wood', 6.6, fr.L, 0.0, 0.05, F + 0.05 + 0.123 * i, F + 0.05 + 0.123 * i + 0.07, 0xc79a62, 'azi')
    fr.sheet(k, 'lit render', 6.6, fr.L, F, F + 3.0, 0x33291f, -0.02); [fr.block(k, 'lit metal', x - 0.04, x + 0.04, -0.12, 0.03, F, C, 0x20292e, 'tb') for x in (4.0, 6.6)]
    si = Line((SU, SV), (SU, arc(SU)), (-1, 0)); kit('near').face('clear', [si.P(0, -0.05, F), si.P(si.L, -0.05, F), si.P(si.L, -0.05, C), si.P(0, -0.05, C)], 0x5a6f74, si.N); [si.block(k, 'lit metal', x - 0.04, x + 0.04, -0.1, 0.02, F, C, 0x20292e, 'tb') for x in np.linspace(0.04, si.L - 0.04, 6)]; both(si.a, si.b, si.n, C)
    for t0, t1, q in bow(RC, th(SU), th(SE)): kit('near').face('clear', [q.P(0, 0, F), q.P(q.L, 0, F), q.P(q.L, 0, C), q.P(0, 0, C)], 0x5a6f74, q.I); q.block(k, 'lit metal', 0, 0.08, -0.06, 0.06, F, C, 0x20292e, 'tb'); both(q.a, q.b, q.n, C)
    b_ = Line((SE, SV), (SE, bk), (-1, 0)); shelf(k, b_, 0.15, b_.L - 0.1, 'books', 0.42, 5); si2 = Line((30.0, SV + 0.02), (37.6, SV + 0.02), (0, 1)); shelf(k, si2, 4.2, 7.4, 'books', 0.4, 5)
    for u, v in ((30.0, 11.4), (33.4, 11.4), (31.6, 14.0)):
        k.box('lit wood', u - 0.9, u + 0.9, v - 0.45, v + 0.45, F, F + 0.86, BIRCH, 'b'); [k.box('lit render', u - 0.75 + 0.36 * i, u - 0.5 + 0.36 * i, v - 0.3, v + 0.02, F + 0.86, F + 0.9 + 0.05 * ((i * 3) % 4), (0xc9483a, 0x2f5f8f, 0xe9b23a, 0x3d3f42, 0xf2efe8)[i % 5], 'b') for i in range(5)]
    spots(k, cap_(SU + 0.3, SE - 0.2, SV + 0.2), 2.6, 4.5, y=C)
    e = Line((SE, 0.35), (SE, SV), (-1, 0)); inner(k, e, 0, e.L, F, C, 'lit render', WHITE_); both(e.a, e.b, e.n, C); framed(k, e, 3.8, F + 1.1, 2.9, 3.86, 'big2', 0x1d1f21, 0.0, 0.04)
    # ---- the mezzanine over the foyer, level with the corridor: its white room, the steel edge, the railing; dark columns through both
    mz = R(-38.0, 0.35, -16.0, 9.6); H.decks.append(dict(p=list(mz.exterior.coords[:-1]), y=F)); tiles(k, 'lit boards', mz, F, 2.2, 0xb99a72, 1); tiles(k, 'lit render', R(-38.3, 3.0, -16.0, 9.6), 27.1, 3.0, 0xe4e1d8, -1); spots(k, R(-38.0, 3.2, -16.2, 9.5), 3.2, 3.4, y=27.1)
    l = Line((-38.3, 9.6), (-16.0, 9.6), (0, 1)); l.block(k, 'lit metal', 0, l.L, -0.12, 0.06, 26.98, F + 0.04, 0x46525a, 'azi'); rail2(k, l.a, l.b, F, F, l.n, low=F - 0.4)
    for u in (-34.0, -28.4, -22.8): column(k, u, 10.0, 0.27, 0x4f5b63, 'lit render', F0, C)
    l = Line((-38.3, 0.35), (3.0, 0.35), (0, 1)); x = lambda u: l.at(u, 0.35); inner(k, l, 0, x(-14.0), F, C, 'lit render', WHITE_); inner(k, l, x(-8.0), x(-4.0), F, C, 'lit render', WHITE_); inner(k, l, x(2.0), l.L, F, C, 'lit render', WHITE_); GHD = 31.2
    [inner(k, l, x(a), x(b), GHD, C, 'lit render', WHITE_) for a, b in ((-14.0, -8.0), (-4.0, 2.0))]; both((-38.3, 0.35), (-14.0, 0.35), (0, 1), C, F - 0.4)
    for i, (u, p, w_, h_) in enumerate(((-34.6, 'wide1', 4.2, 2.1), (-28.4, 'big1', 2.1, 2.8), (-22.8, 'big3', 2.1, 2.8), (-17.6, 'wide0', 3.6, 1.8))): framed(k, l, x(u), F + 1.15, w_, h_, p, 0xe9e6df, 0.0, 0.04)
    q = Line((-38.3, 0.35), (-38.3, 12.68), (1, 0)); inner(k, q, 0, 9.25, F, C, 'lit render', WHITE_); inner(k, q, 9.25, q.L, 27.1, C, 'lit render', WHITE_); both(q.a, q.b, q.n, C, F - 0.4)
    for u in (-31.4, -20.2): bench(k, u, 1.0, (1, 0), 2.4, BIRCH); block_at(u, 1.0, 1.2, 0.3, F + 0.9, F - 0.4)
    # ---- the foyer: its beige wall with posters, black benches with birch ends, the auditorium's doors, the cafe behind glass
    w = Line((-38.3, 3.0), (-16.0, 3.0), (0, 1)); x = lambda u: w.at(u, 3.0); both(w.a, w.b, w.n, 27.1)
    inner(k, w, 0, x(-21.6), F0, 27.1, 'lit render', 0xc9c1ad); inner(k, w, x(-18.0), w.L, F0, 27.1, 'lit render', 0xc9c1ad); w.sheet(k, 'lit render', x(-21.6), x(-18.0), F0 + 2.6, 27.1, 0xc9c1ad)
    for g_ in (0, 1):
        a = x(-21.6) + 1.8 * g_
        for j in range(2): w.sheet(k, 'lit boards', a + 0.03, a + 1.77, F0 + 1.3 * j + 0.01, F0 + 1.3 * (j + 1) - 0.01, dim(BIRCH2, 1 - 0.04 * j), -0.06)
        w.block(k, 'lit metal', a + (1.55 if not g_ else 0.12), a + (1.66 if not g_ else 0.23), -0.05, 0.02, F0 + 0.95, F0 + 1.25, 0xc9cdcf, 'i')
    letters(k, w, x(-19.8), F0 + 2.68, 'Auditoorium', 0.27, 0x3b3a36, 0.02, 'lit render', 0, BOLD)
    for i, (u, p) in enumerate(((-36.6, 'post0'), (-35.5, 'post1'), (-34.4, 'post2'), (-30.4, 'post3'), (-29.3, 'post4'), (-28.2, 'post1'), (-25.0, 'post2'), (-23.9, 'post0'))): framed(k, w, x(u), F0 + 1.25, 0.94, 1.34, p, 0x35383a, 0.0, 0.02, False)
    for u in (-33.0, -26.4): w.block(k, 'lit render', x(u) - 1.4, x(u) + 1.2, 0.35, 0.85, F0 + 0.18, F0 + 0.46, NIGHT, ''); w.block(k, 'lit wood', x(u) + 1.2, x(u) + 1.7, 0.33, 0.87, F0, F0 + 0.46, BIRCH, 'b'); w.block(k, 'lit render', x(u) - 1.3, x(u) - 1.2, 0.4, 0.8, F0, F0 + 0.18, NIGHT, 'tb'); post(u + 0.1, 3.6, 1.6, 0.3, F0 + 0.8)
    cafe_ = max(getattr(own.buffer(-0.4, join_style=2).intersection(R(-50.5, 0.35, -38.32, 13.0)), 'geoms', [own.buffer(-0.4, join_style=2).intersection(R(-50.5, 0.35, -38.32, 13.0))]), key=lambda q: q.area)
    with level(F0, 27.0, 26.8):
        hall(cafe_, 'lit terrazzo', 0x4d5458, WHITE_, 1.6); q = Line((-38.3, 3.0), (-38.3, 12.68), (1, 0)); glassy(k, q.a, q.b, (1, 0), F0 + 0.12, 26.8, 27.1, step=2.4, col=0x39434a); both(q.a, q.b, q.n, 27.2)
        for l in sides(list(cafe_.exterior.coords[:-1])):
            m = l.p(l.L / 2)
            if m[0] > -38.6: continue
            i_ = Line(l.a, l.b, l.I[:2]); lo, hi = (24.8, 26.3); inner(k, i_, 0, i_.L, F0, lo, 'lit render', WHITE_); inner(k, i_, 0, i_.L, hi, 27.0, 'lit render', WHITE_); i_.sheet(k, 'lamp', 0, i_.L, lo, hi, mixed(0xa9b8e6, 0xf0c6cf, 0.6), -0.06, True); [i_.block(k, 'lit metal', z - 0.05, z + 0.05, -0.06, 0.02, lo, hi, 0x39434a, 'tb') for z in np.linspace(0.05, i_.L - 0.05, max(2, round(i_.L / 2.2)))]
        for u, v in ((-40.4, 4.0), (-41.0, 7.4), (-44.0, 3.0), (-44.4, 5.6)): cafe(k, u, v, 0x25282b, 4, False)
        for u, v in ((-40.4, 4.4), (-41.6, 7.8), (-44.4, 4.2)): k.lathe('lamp', u, v, [(0.42, 26.72), (0.42, 26.95)], 0xffe2b4, 6); H.lamps.append((u, v, 26.5, 9))
        counter(k, Line((-46.4, 1.0), (-40.0, 1.0), (0, 1)), 0, 6.4, 0x4a565d, 0xd9d5cc, h=1.08)
    l = Line((-38.3, 12.68), (-38.95, 12.27), (0.5, 0.85)); copper_in(l, F0, C, k); both(l.a, l.b, l.n, C)
    shine((-38.3, 3.0, -16.0, 25.0), SKY - 6, F0, 0.95, 3, (-27.0, 12.0)); shine((3.0, 0.35, 38.3, 29.0), C, F, 0.7, 4, (15.0, 9.0)); H.lamps += [(*P(76.0, t), 30.0, 5.0) for t in (-29, -24)]

# ================================================================ the great hall under the terrace
with zone('b'):
    k = kit('in'); GR = R(TE, -31.5, 3.0, -0.35)
    with level(F, GH, 31.2): hall(GR, 'lit polished', 0x8c948c, WHITE_, 1.8, cpart='lit render')
    for a, b in ((-14.0, -8.0), (-4.0, 2.0)):                              # (the two ways in, through a wall 0.7 thick)
        hall(R(a, -0.36, b, 0.36), 'lit polished', 0x8c948c, WHITE_, cy=31.2)
        for u, g_ in ((a, 1), (b, -1)): Line((u, -0.35), (u, 0.35), (g_, 0)).sheet(k, 'lit render', 0, 0.7, F, 31.2, WHITE_)
    l = Line((TE, -0.35), (3.0, -0.35), (0, -1)); x = lambda u: l.at(u, -0.35); [inner(k, l, x(a), x(b), y0, GH, 'lit render', c_) for a, b, y0, c_ in ((TE, -14.0, F, 0xe58b3a), (-14.0, -8.0, 31.2, WHITE_), (-8.0, -4.0, F, WHITE_), (-4.0, 2.0, 31.2, WHITE_), (2.0, 3.0, F, WHITE_))]
    for a, b, o, c_ in (((TE, -31.5), (3.0, -31.5), (0, 1), WHITE_), ((3.0, -31.5), (3.0, -0.35), (-1, 0), WHITE_), ((TE, -31.5), (TE, -0.35), (1, 0), 0x57b34a)):
        q = Line(a, b, o); inner(k, q, 0, q.L, F, GH, 'lit render', c_); both(a, b, o, 33.7)
        if o == (0, 1): [framed(k, q, e_, F + 0.75, 3.1, 4.1, p, 0x1b1c1e, 0.0, 0.03) for e_, p in ((4.4, 'big0'), (10.6, 'big3'), (16.6, 'big1'), (22.4, 'big2'))]
        elif o[0] < 0: [framed(k, q, e_, F + 0.9, w_, h_, p, 0x1b1c1e, 0.0, 0.03) for e_, p, w_, h_ in ((5.2, 'wide0', 5.2, 2.6), (13.6, 'big2', 3.0, 4.0), (20.6, 'wide1', 5.2, 2.6), (27.4, 'big0', 3.0, 4.0))]
        else: [framed(k, q, e_, F + 0.75, 3.1, 4.1, p, 0x1b1c1e, 0.0, 0.03) for e_, p in ((6.0, 'big1'), (14.6, 'big2'), (24.0, 'big3'))]
    framed(k, l, x(-6.0), F + 1.2, 2.3, 3.0, 'big0', 0x1b1c1e, 0.0, 0.03); framed(k, l, x(-18.8), F + 1.0, 5.2, 2.6, 'wide1', 0x1b1c1e, 0.0, 0.03)
    for u, v, way, col, ps in ((-17.0, -12.0, (0, 1), 0xe9e6df, ('big3', 'big2')), (-6.0, -12.0, (0, 1), 0xe58b3a, ('big1', 'big0')), (-14.0, -22.5, (1, 0), 0x3a6fb0, ('big2', 'big1'))):
        for q, p in zip(island(k, u, v, way, 7.0, 0.36, F, 32.3, col, F - 1), ps): framed(k, q, q.L / 2, F + 0.35, 3.1, 4.1, p, 0x1b1c1e, 0.0, 0.03)
    for v, a, b in BARS:                                                   # (the skylights: a slanting white side, the glass upright over against it)
        a, b = max(a, -22.9), min(b, -0.3); H.holes.append(R(a, v - 1.5, b, v + 1.4)); l = Line((a, v - 1.5), (b, v - 1.5), (0, 1)); n = max(1, round((b - a) / 8))
        for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k.face('lit render', [(p, v - 1.5, GH), (q, v - 1.5, GH), (q, v + 1.4, 35.65), (p, v + 1.4, 35.65)], WHITE_, (0, 0.64, -0.77)); k.face('lamp', [(p, v + 1.4, GH + 0.02), (q, v + 1.4, GH + 0.02), (q, v + 1.4, 35.6), (p, v + 1.4, 35.6)], 0xc6d6ee, (0, -1, 0), lit=True)
        for e_, g_ in ((a, 1), (b, -1)): k.face('lit render', [(e_, v - 1.5, GH), (e_, v + 1.4, GH), (e_, v + 1.4, 35.65)], WHITE_, (g_, 0, 0))
        for i in range(1, 2 * n): p = a + (b - a) * i / (2 * n); k.box('lit metal', p - 0.03, p + 0.03, v + 1.33, v + 1.39, GH, 35.6, 0xd9d6cf, 'tb')
        H.lamps += [(u, v + 0.6, GH + 0.6, 12) for u in np.arange(a + 2, b, 4)]
    for v in (-26.0, -17.6, -9.8, -2.6): track(k, (-22.0, v), (1.8, v), GH - 0.06, 7, 6.0, (0, 0.8 if v < -5 else 0))
    for u, v, c_ in ((-20.0, -26.5, (0x37a7a2, 0xe05a3a, 0xf0c13a)), (-1.4, -27.0, (0xe05a8a, 0x3a5fb0, 0xf2efe8))):
        for j in range(3): k.box('lit render', u - 0.45, u + 0.45, v - 0.45, v + 0.45, F + 0.16 * j, F + 0.16 * (j + 1), c_[j], 'bt' if j < 2 else 'b')
        post(u, v, 0.45, 0.45, F + 0.8)
    shine((TE, -31.5, 3.0, -0.35), GH, F, 0.9, 3, (-10.0, -17.0))

# ================================================================ the permanent galleries, level with the terrace
with zone('c'):
    k = kit('in'); LO = F2 - 0.4; RG = 72.85
    gal = own.buffer(-0.35, join_style=2).intersection(cap_(-46.4, 22.0, 0.35, RG)); ring2 = sect(71.9, 72.3, -36.0, 17.0).intersection(gal.buffer(-0.3)); H.decks.append(dict(p=list(gal.exterior.coords[:-1]), y=F2)); H.dig.append((gal.buffer(0.3).simplify(0.1), F2 - 0.6)); H.under.append((gal, C2 - 0.12))
    tiles(k, 'lit parquet', gal.difference(ring2), F2, 1.7, OAK2, 1); tiles(k, 'lit metal', ring2, F2, 3.0, 0x2c2f31, 1); tiles(k, 'lit render', gal, C2, 2.6, WHITE_, -1)
    d = H.doors[2]; q_ = R(-11.0, -0.05, -5.0, 0.35); H.decks.append(dict(p=list(q_.exterior.coords[:-1]), y=F2)); tiles(k, 'lit parquet', q_, F2, 1.7, OAK2, 1)
    def white(l, x0, x1, col=WHITE_, band=True, solid=True):
        y = 37.7 if band else C2; l.sheet(k, 'lit render', x0, x1, F2 + 0.1, y, col, 0); l.sheet(k, 'lit render', x0, x1, F2, F2 + 0.1, NIGHT, -0.02)
        if band: l.sheet(k, 'lamp', x0, x1, y, C2, 0xcfdfe6, 0.0, True); [l.block(k, 'lit render', z - 0.03, z + 0.03, 0, 0.04, y, C2, 0xe9ecec, 'tbi') for z in np.linspace(x0, x1, max(2, round((x1 - x0) / 1.9) + 1))]; l.block(k, 'lit render', x0, x1, 0, 0.05, y - 0.05, y + 0.03, 0xe9ecec, 'azi')
        if solid: both(l.p(x0), l.p(x1), l.n, C2, LO)
    for t0, t1, l in bow(RG, max(-39.0, th(-44.3, RG)), th(22.0, RG), True, (-12.0, -8.0)):
        if -12.01 < t0 and t1 < -7.99:                                      # (the long opening over the ramp)
            l.sheet(k, 'lit render', 0, l.L, F2, HOLE[0], WHITE_); l.sheet(k, 'lit render', 0, l.L, HOLE[1], C2, WHITE_); [k.face('lit render', [l.P(0, 0, y), l.P(l.L, 0, y), l.P(l.L, -0.36, y), l.P(0, -0.36, y)], WHITE_, (0, 0, g_)) for y, g_ in ((HOLE[0], 1), (HOLE[1], -1))]; both(l.a, l.b, l.n, C2, LO)
        else: white(l, 0, l.L)
    for t, g_ in ((-12.0, 1), (-8.0, -1)): a, b = P(RG, t), P(RC, t); Line(a, b, (g_, 0)).sheet(k, 'lit render', 0, math.dist(a, b), HOLE[0], HOLE[1], WHITE_)
    l = Line((-46.4, 0.35), (22.0, 0.35), (0, 1)); x = lambda u: l.at(u, 0.35); white(l, 0, x(-25.0)); white(l, x(4.0), l.L)
    with level(F2, C2, HEAD2): glassy(k, (-25.0, 0.35), (4.0, 0.35), (0, 1), F2 + 0.3, HEAD2 + 0.9, C2, gaps=[(14.0, 20.0)], step=2.2, col=WHITE_); l.sheet(k, 'lit render', x(-11.0), x(-5.0), HEAD2, C2, WHITE_)
    both((-25.0, 0.35), (-11.0, 0.35), (0, 1), C2, LO); both((-5.0, 0.35), (4.0, 0.35), (0, 1), C2, LO)
    white(Line((22.0, 0.35), (22.0, arc(22.0, RG)), (-1, 0)), 0, arc(22.0, RG) - 0.35, band=False)
    e = Line((22.0, 0.35), (22.0, arc(22.0, RG)), (-1, 0)); [framed(k, e, z, F2 + 1.2, w_, h_, p, f_) for z, p, w_, h_, f_ in ((3.0, 'land1', 2.0, 1.4, 0xb08a48), (6.6, 'still0', 1.1, 1.42, 0xb08a48), (10.0, 'land4', 2.4, 1.68, 0x8a6a3a), (14.0, 'still1', 1.15, 1.42, 0xb08a48), (17.0, 'land2', 2.0, 1.4, 0x8a6a3a))]
    # ---- what hangs along the curve
    hung_ = [('land0', 1.5, 1.05), ('face3', 0.72, 0.92), ('land3', 1.7, 1.2), ('still0', 0.9, 1.16), ('land5', 1.5, 1.05), ('face7', 0.72, 0.92), ('land2', 1.9, 1.33), ('still1', 0.95, 1.16), ('land1', 1.4, 0.98), ('face9', 0.8, 1.03), ('land4', 1.6, 1.12), ('print2', 0.8, 0.8)]
    for i, (t0, t1, q) in enumerate(bow(RG, -37.0, 16.0)):
        if -13.1 < t0 < -7.0 or q.L < 2.5: continue
        p, w_, h_ = hung_[(i * 5) % 12]; framed(k, q, q.L * 0.36, F2 + 1.55 - h_ / 2 + 0.05, w_, h_, p, (0x2a2624, 0x9a7638, 0x4a3a2c)[i % 3])
    # ---- the dark blue wall in the middle, pictures close together on both its sides
    BLUE, GREEN, GREEN2 = 0x2f434e, 0x3f4a3a, 0x8d9468
    for q, S_ in zip(island(k, -7.0, 11.0, (1, 0), 10.0, 0.5, F2, 38.7, BLUE), (('land3', 'face1', 'face4', 'still1', 'land0'), ('face6', 'land5', 'face8', 'land2', 'face2'))):
        for i, p in enumerate(S_): big_ = p.startswith('land'); framed(k, q, 1.2 + 1.9 * i, F2 + 1.0, 1.35 if big_ else 0.9, 0.95 if big_ else 1.16, p, (0xb08a48, 0x2a2624)[i % 2]); i % 2 and framed(k, q, 1.2 + 1.9 * i, F2 + 2.45, 0.85, 0.85, f'print{i // 2 + (0 if S_[0] == "land3" else 2)}', 0x9a7638)
    # ---- the green room's walls round a closed middle, great landscapes in gold on them
    c = [(-31.0, 6.4), (-18.4, 6.4), (-18.4, 11.0), (-31.0, 11.0)]
    for i, q in enumerate(sides(c)):
        q.sheet(k, 'lit render', 0, q.L, F2 + 0.12, 38.7, GREEN, 0); q.sheet(k, 'lit render', 0, q.L, F2, F2 + 0.12, NIGHT, -0.02)
        if q.L > 6: [framed(k, q, z, F2 + 1.0, w_, h_, p, 0xb48c46, 0.0, 0.1) for z, p, w_, h_ in (((2.2, 'land1', 2.9, 2.03), (5.3, 'face0', 1.0, 1.29), (7.2, 'face5', 1.0, 1.29), (10.4, 'land4', 2.9, 2.03)) if i % 4 < 2 else ((1.6, 'face10', 1.0, 1.29), (4.6, 'land5', 3.0, 2.1), (8.0, 'land2', 2.4, 1.68), (11.0, 'face3', 1.0, 1.29)))]
        else: framed(k, q, q.L / 2, F2 + 0.95, 2.6, 1.82, 'land0', 0xb48c46, 0.0, 0.1)
    k.face('lit render', [(*p, 38.7) for p in c], GREEN, (0, 0, 1)); block_at(-24.7, 8.7, 6.3, 2.3, 38.7, LO)
    # ---- the wall of portraits: a green bow between two white edges
    pc, pr, A = (4.6, 11.6), 3.3, np.linspace(-62, 62, 9); pp = lambda r, t: (pc[0] + r * math.cos(rad(t)), pc[1] + r * math.sin(rad(t))); rows_ = 0
    for i, (a, b) in enumerate(pairs(list(A))):
        q = Line(pp(pr, a), pp(pr, b), (-math.cos(rad((a + b) / 2)), -math.sin(rad((a + b) / 2)))); q.sheet(k, 'lit render', 0, q.L, F2, 38.5, GREEN2, 0); w = Line(pp(pr + 0.35, a), pp(pr + 0.35, b), (math.cos(rad((a + b) / 2)), math.sin(rad((a + b) / 2)))); w.sheet(k, 'lit render', 0, w.L, F2, 38.5, WHITE_, 0); both(q.a, q.b, q.n, 38.5, LO); both(w.a, w.b, w.n, 38.5, LO); k.face('lit render', [(*q.a, 38.5), (*q.b, 38.5), (*w.b, 38.5), (*w.a, 38.5)], WHITE_, (0, 0, 1))
        for j in range(4): z = 0.42 + 0.06 * ((i * 3 + j * 5) % 3); framed(k, q, q.L / 2 + 0.05 * ((i + j) % 3 - 1), F2 + 0.7 + 0.76 * j, z, z * 1.29, f'face{(i * 4 + j * 7) % 11}', (0xb08a48, 0x2a2320, 0x8a6632)[(i + j) % 3], 0.0, 0.05, False)
    for t in (-62, 62): a, b = pp(pr - 0.02, t), pp(pr + 0.37, t); g_ = 1 if t > 0 else -1; Line(a, b, (-math.sin(rad(t)) * g_, math.cos(rad(t)) * g_)).sheet(k, 'lit render', 0, math.dist(a, b), F2, 38.5, 0xf7f5f0, 0.0); wall(a, b, (-math.sin(rad(t)) * g_, math.cos(rad(t)) * g_), 38.5, LO)
    # ---- a grey wall further on, heads and small figures on plinths before it
    for q, S_ in zip(island(k, 14.4, 11.0, (0, 1), 8.0, 0.5, F2, 38.7, 0x565c60), (('land2', 'face4', 'print0', 'land0'), ('face8', 'land3', 'still0', 'print3'))):
        for i, p in enumerate(S_): big_ = p.startswith('land'); framed(k, q, 1.1 + 1.95 * i, F2 + 1.05, 1.35 if big_ else 0.9, 0.95 if big_ else 0.9 if p.startswith('print') else 1.16, p, (0xb08a48, 0x2a2624)[i % 2])
    def head_(u, v, y, h, col, i):                                         # (a head on nobody's likeness)
        r = 0.9 + 0.16 * math.sin(i * 2.3); k.lathe('lit render', u, v, [(0.24 * h, y), (0.26 * h, y + 0.12 * h), (0.1 * h, y + 0.27 * h), (0.085 * h, y + 0.33 * h), (0.13 * r * h, y + 0.42 * h), (0.14 * r * h, y + 0.52 * h), (0.09 * h, y + 0.64 * h), (0.01, y + 0.67 * h)], col, 10, cap=False)
    for i, (u, v, h, c_, what) in enumerate(((17.8, 4.4, 1.05, 0xf1efea, 0x26282a), (17.8, 6.4, 1.2, 0xf1efea, 0xd8c4a0), (17.8, 8.4, 0.95, 0xf1efea, 0xf0ede6), (17.8, 14.0, 1.15, 0x4a565e, 0x6b4a34), (-14.6, 1.3, 1.1, 0x4a5a4a, 0xe9e5dc), (-37.9, 1.4, 1.1, 0x3b4248, 0x8a4a36), (-37.9, 8.4, 1.2, 0x3b4248, 0xe9e5dc))):
        k.box('lit render', u - 0.36, u + 0.36, v - 0.36, v + 0.36, F2, F2 + h, c_, 'b'); head_(u, v, F2 + h, 0.95, what, i) if i % 3 != 1 else [k.box('lit wood', u - 0.2 + 0.03 * j, u + 0.2 - 0.05 * j, v - 0.18, v + 0.18, F2 + h + 0.26 * j, F2 + h + 0.26 * (j + 1), dim(what, 1 - 0.08 * (j % 2)), 'b') for j in range(4)]; block_at(u, v, 0.4, 0.4, F2 + 2.0, LO)
    for u, v, way in ((0.2, 8.6, (1, 0)), (-14.2, 18.4, (0, 1))):         # (cases with a glass top: papers in them)
        q = Line((u - way[0] * 1.9, v - way[1] * 1.9), (u + way[0] * 1.9, v + way[1] * 1.9), (-way[1], way[0])); q.block(k, 'lit render', 0, q.L, -0.45, 0.45, F2, F2 + 0.86, 0x3b4a50, 'b'); kit('near').face('clear', [q.P(0, -0.45, F2 + 0.98), q.P(q.L, -0.45, F2 + 0.98), q.P(q.L, 0.45, F2 + 0.98), q.P(0, 0.45, F2 + 0.98)], 0x5a6f74, (0, 0, 1)); block_at(u, v, 1.95, 0.5, F2 + 1.2, LO, way)
        for i in range(7): a = 0.25 + 0.5 * i; k.face('lit render', [q.P(a, -0.25 + 0.05 * (i % 3), F2 + 0.872), q.P(a + 0.34, -0.25 + 0.05 * (i % 2), F2 + 0.872), q.P(a + 0.34, 0.18, F2 + 0.872), q.P(a, 0.2, F2 + 0.872)], (0xf0ece0, 0xe3d8c0, 0xd9dfe0)[i % 3], (0, 0, 1))
    # ---- the dark room behind curtains at the west end: a film on its wall
    cu_ = Line((-39.0, 0.35), (-39.0, arc(-39.0, RG)), (1, 0)); m = 30
    for i in range(m):
        a, b = cu_.L * i / m, cu_.L * (i + 1) / m
        if 4.2 < (a + b) / 2 < 7.4: continue
        o0, o1 = (0.0, 0.14) if i % 2 else (0.14, 0.0); k.face('lit render', [cu_.P(a, o0, F2 + 0.05), cu_.P(b, o1, F2 + 0.05), cu_.P(b, o1, 39.2), cu_.P(a, o0, 39.2)], (0x1d1f24, 0x25282e)[i % 2], cu_.N)
    cu_.sheet(k, 'lit render', 0, cu_.L, 39.2, C2, WHITE_, 0.0); both(cu_.a, cu_.b, cu_.n, C2, LO); fw = Line((-44.6, 0.9), (-44.6, 7.4), (1, 0)); fw.sheet(k, 'lit render', 0, fw.L, F2, C2, 0x1b1d21); paint(fw, 0.7, 5.9, F2 + 0.9, F2 + 3.8, Z['film'], 0.03, k=k, lit=True); H.lamps.append((-42.5, 4.0, 37.5, 2.5))
    k.lathe('lit render', -41.6, 4.2, [(1.0, F2), (1.0, F2 + 0.42)], 0x23262b, 18)
    for a, b, n_, aim in (((-37.6, 2.6), (-26.0, 2.6), 5, (0, 1)), ((-33.4, 13.2), (-20.0, 15.6), 5, (0, 0)), ((-14.6, 8.6), (0.0, 8.6), 5, (0, 1)), ((-14.6, 14.4), (0.4, 15.4), 5, (0, 0)), ((-15.0, 19.6), (1.0, 20.4), 4, (0, 1)), ((5.0, 5.4), (20.0, 5.4), 5, (0, 0)), ((9.6, 9.0), (9.6, 17.0), 3, (0, 0)), ((18.6, 6.0), (18.6, 16.0), 4, (1, 0)), ((-34.4, 4.0), (-34.4, 11.4), 3, (0, 0)), ((2.6, 11.0), (5.4, 11.4), 2, (0.6, 0))): track(k, a, b, C2 - 0.1, n_, 5.0, aim)
    shine((-39.0, 0.35, 22.0, 23.2), C2, F2, 0.35, 7, (-10.0, 5.0))

# ---------------------------------------------------------------- the walls of the straight side by hand, for it has floors at two heights behind it and before it
H.G = [l for l in H.G if l is not yard]; B2 = HEAD2 + 0.12
for a, b, top, low in ((-53.7, -14.0, TOP, None), (-14.0, -8.0, TOP, B2), (-14.0, -11.0, B2, 33.9), (-8.0, -5.0, 33.9, None), (-8.0, -5.0, TOP, B2), (-5.0, -4.0, TOP, None), (-4.0, 2.0, TOP, 33.9), (2.0, 11.0, TOP, None), (11.0, 17.0, TOP, HEAD + 0.12), (17.0, 29.8, TOP, None), (29.8, 35.4, TOP, HEAD + 0.12), (35.4, 53.7, TOP, None)):
    both((a, 0.0), (b, 0.0), (0, 1), top, low)
for a, b, top, low in ((TE, -14.0, 33.7, None), (-8.0, -4.0, 33.7, None), (2.0, 3.0, 33.7, None)): both((a, -0.35), (b, -0.35), (0, -1), top, low); both((max(a, -16.0), 0.35), (b, 0.35), (0, 1), top, low)

# ---------------------------------------------------------------- hidden of the map: the block; and what the survey has standing in the court
H.hide = unary_union([own.buffer(1.2, join_style=2), R(-1.2, WN, 50.0, 0.5).intersection(ring_), R(TW - 0.3, TN, 6, 0.5)])
if __name__ == '__main__': finish(ground=28.0, power=1.0, zones={'a': (0, 13, 35, 50), 'b': (-10, -16, 30, 24), 'c': (-12, 9, 37, 40)}, free=unary_union([own.buffer(1.2, join_style=2), R(TW - 0.2, TN, WU + 0.4, 0.5)]))
