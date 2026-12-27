"""Inside Oodi, Helsinki's central library (ALA Architects, 2018), its ground floor open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is oodi.py, whose doors stand open at the same places.

What is known: the long hall without pillars under the spruce wave, which comes down to the ground towards both ends; doors to the square beside the round porch, one at
the south end under the slanting edge of the boards; the black double spiral stair with white steps, its sides full of small words, the pale floor with paler strips (all
three from photographs); escalators, the cinema and a restaurant on this floor. What is guessed: where on the floor the stair, the escalators, the cinema and the
restaurant stand, the closed core along the street, the door to the street in the east.
u: east, v: south, from the recipe's own middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_oodi.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

FL, V0, N, UW, HEAD = 3.9, -69.8, 60, -9.6, 7.1
LOW, END = [(0, 3.4), (0.16, 3.5), (0.42, 8.0), (0.56, 10.6), (0.68, 10.4), (0.78, 7.8), (0.88, 4.1), (1.0, 3.7)], (4.4, 8.2)          # (as in oodi.py)
E = lambda v: 21.0 + (v + 69.8) * (2.4 / 129.0)
south = lambda u: 66.7 + (23.0 - u) * (14.1 / 34.6)
st = lambda i, u: V0 + (south(u) - V0) * i / N
def soft(t, keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: e = (t - a) / (b - a); return p + (q - p) * (e * e * (3 - 2 * e))
    return keys[-1][1]
low = lambda v: soft((v - V0) / (south(UW) - V0), LOW)
SPRUCE, PALE_, INK_, WHITE_, GREEN, STRIPE = 0xe0a96c, 0xc3ccd8, 0x24262a, 0xf1efea, 0x2f5a55, 0xe3eaf4
NW = -36.0                                                                                # (the hall's north end: the cinema behind it)
se, sw = (E(st(N - 1, 22)), st(N - 1, 22)), (UW, st(N - 1, UW))
out = [(-11.5, V0), (21.0, V0), se, sw, (UW, -44.0), (-11.5, -46.0)]
begin('oodi', (-400.0, 9455.0), (-399.0, 9455.0), out, FL, 7.6, HEAD, 20.0, city='hel'); k, near = kit('in'), kit('near')
door('the door to the square', (UW, st(30, UW)), 4.4, 2.6, HEAD); door('the second door to the square', (UW, st(40, UW)), 4.4, 2.6, HEAD); door('the door to the street', (E(st(18, 22)), st(18, 22)), 4.0, 2.6, HEAD)
S0 = lambda u: st(N - 1, u); us = [-12.6 + (E(st(N, 22)) + 12.6) * q / 8 for q in range(9)]; m = (us[5] + us[6]) / 2; door('the south door', (m, S0(m)), 4.2, 2.6, 6.8)
for d in H.doors: sill(d)

# ---------------------------------------------------------------- the floor: pale slabs, paler strips from side to side and along
lobby = Polygon([(UW, NW), (E(NW), NW), se, sw])
hall(lobby, col=lambda i, j: dim(PALE_, 0.97 + 0.02 * ((i * 3 + j) % 3)), ceil=None, size=2.6, cy=14.0)
def line(a, b, w, y):                                                                     # (in pieces, so the light on it is the floor's round it)
    n = max(1, round(math.dist(a, b) / 3.2)); x = abs(a[0] - b[0]) > abs(a[1] - b[1]); d = (0, w) if x else (w, 0)
    for i in range(n): p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n)]; k.face('lit slabs', [(*p, y), (*q, y), (q[0] + d[0], q[1] + d[1], y), (p[0] + d[0], p[1] + d[1], y)], STRIPE, (0, 0, 1))
for v in range(-28, 62, 9): line((UW, v), (E(v), v), 0.5, FL + 0.008)
for u in (-5.0, 4.0, 13.0): line((u, NW), (u, S0(u) - 0.3), 0.5, FL + 0.009)

# ---------------------------------------------------------------- the wave from below: spruce boards from the low edge in the west up to the hall's height
SP = (2.6, -18.0)                                                                         # (the stair's middle)
def high(u, v):
    e = min(1.0, max(0.0, (u - UW) / 17.0)); e = e * e * (3 - 2 * e); w = min(low(v) + 0.2, 10.6); return w + (7.62 - w) * e
nu, nv = 11, 46; U = lambda i: i / nu
def at(i, j): v = NW + (S0(0) - NW) * j / nv; a = UW; b = E(v); u = a + (b - a) * i / nu; vv = NW + (S0(u) + 0.1 - NW) * j / nv; return (u, vv, high(u, vv))
for i in range(nu):
    for j in range(nv):
        P = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]; c = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)
        if math.dist(c, SP) < 3.6: continue
        k.face('lit boards', P, dim(SPRUCE, 0.96 + 0.03 * ((i * 5 + j * 3) % 3)), (0, 0, -1))
for j in range(2, nv, 4):                                                                 # (small lamps in rows between the boards; their light is let out low, so the wave is lit evenly)
    for i in (2, 4, 6, 8, 10):
        u, v, y = at(i, j)
        if math.dist((u, v), SP) > 4.2 and y > FL + 2.8:
            k.box('lamp', u - 0.13, u + 0.13, v - 0.13, v + 0.13, y - 0.06, y - 0.02, 0xfff0d8, 't', True)
            if i in (2, 6, 10): H.lamps.append((u, v, FL + 1.9, 1.5))
for a, b in ((-36, -28.6), (56.5, 77.0)):                                                 # (where the wave is too low to stand under: a long bench of steps along it)
    l = Line((UW + (5.0 if a < 0 else 6.0), a if a > 0 else a), (UW + 2.0, b), (1, 0)) if a < 0 else Line((UW + 1.6, a), (UW + 7.0, min(b, S0(UW + 7.0))), (1, -0.2))
    for i in range(2): l.block(k, 'lit wood', 0, l.L, -0.7 - 0.6 * i, -0.6 * i, FL, FL + 0.42 * (i + 1), dim(SPRUCE, 0.9), 'ib')
    l.sheet(k, 'lit boards', 0, l.L, FL, FL + 4.4, dim(SPRUCE, 0.85), -1.35); both(l.a, l.b, l.n, FL + 2.0)

# ---------------------------------------------------------------- its glass: thin dark posts; over the south doors the boards slope down
l = Line(sw, se, (-(se[1] - sw[1]), se[0] - sw[0])); l = l if l.off(5, 0) > 0 else Line(sw, se, (se[1] - sw[1], -(se[0] - sw[0]))); lo = lambda u: END[0] + (END[1] - END[0]) * (u - us[0]) / (us[8] - us[0]) + 0.2
for i in range(12):
    a, b = l.L * i / 12, l.L * (i + 1) / 12; p, q = l.P(a, 0, 0), l.P(b, 0, 0); k.face('lit boards', [(p[0], p[1], min(lo(p[0]), high(*p[:2]) + 0.05)), (q[0], q[1], min(lo(q[0]), high(*q[:2]) + 0.05)), (q[0], q[1], high(*q[:2]) + 0.1), (p[0], p[1], high(*p[:2]) + 0.1)], dim(SPRUCE, 0.94), l.N)
    if i and not any(abs(d['s'] - math.dist(d['line'].a, p[:2])) < 2.0 for d in H.doors if 'south door' in d['name']): l.block(k, 'lit render', a - 0.05, a + 0.05, 0, 0.14, FL, lo(p[0]), INK_, 'tb')
for i in range(12, 59):
    if i in (18,): continue
    v = st(i, 22); k.box('lit render', E(v) - 0.2, E(v) - 0.06, v - 0.05, v + 0.05, FL, 7.6, INK_, 'tb')
for i in range(14, 58):
    if i in (30, 40) or low(st(i, UW)) < FL + 0.4: continue
    v = st(i, UW); k.box('lit render', UW + 0.04, UW + 0.18, v - 0.05, v + 0.05, FL, low(v) + 0.2, INK_, 'tb')

# ---------------------------------------------------------------- the double spiral stair, black, its steps white, small words all over its sides
def helix(a0, turns=1.15, r0=2.15, r1=3.55, y1=13.4, n=34):
    for i in range(n):
        a, b = a0 + 2 * math.pi * turns * i / n, a0 + 2 * math.pi * turns * (i + 1) / n; y, z = FL + (y1 - FL) * i / n, FL + (y1 - FL) * (i + 1) / n; q = lambda t, r, h: (SP[0] + r * math.cos(t), SP[1] + r * math.sin(t), h); m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0); w = (-o[0], -o[1], 0)
        k.face('lit render', [q(a, r0, z), q(b, r0, z), q(b, r1, z), q(a, r1, z)], WHITE_, (0, 0, 1)); k.face('lit render', [q(a, r0, y - 0.12), q(b, r0, z - 0.12), q(b, r1, z - 0.12), q(a, r1, y - 0.12)], INK_, (0, 0, -1)); k.face('lit render', [q(a, r0, y), q(a, r1, y), q(a, r1, z), q(a, r0, z)], 0xd5d3ce, (math.sin(a), -math.cos(a), 0))
        for r, n_ in ((r1, o), (r1 - 0.05, w), (r0, w), (r0 + 0.05, o)): k.face('lit render', [q(a, r, y - 0.25), q(b, r, z - 0.25), q(b, r, z + 1.15), q(a, r, y + 1.15)], INK_ if r > 3 else 0x2c2f34, n_)
        if i % 2 == 0:
            for j in range(3): t0 = a + (b - a) * rnd.random() * 0.5; h = y + 0.05 + 0.33 * j + 0.1 * rnd.random(); k.face('lit render', [q(t0, r1 + 0.012, h), q(t0 + (b - a) * 0.8, r1 + 0.012, h + 0.05), q(t0 + (b - a) * 0.8, r1 + 0.012, h + 0.085), q(t0, r1 + 0.012, h + 0.035)], 0xdad8d2, o)
helix(0.6); helix(0.6 + math.pi); post(*SP, 3.3, 3.3, FL + 5)
for i in range(18):
    a, b = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18; q = lambda t, r, y: (SP[0] + r * math.cos(t), SP[1] + r * math.sin(t), y); m = (a + b) / 2
    k.face('lit render', [q(a, 3.75, 7.2), q(b, 3.75, 7.2), q(b, 3.75, 14.0), q(a, 3.75, 14.0)], 0x34373c, (-math.cos(m), -math.sin(m), 0)); k.face('lit render', [q(a, 3.75, 7.2), q(b, 3.75, 7.2), q(b, 6.0, 7.2), q(a, 6.0, 7.2)], INK_, (0, 0, -1)); k.face('lamp', [q(a, 0, 13.95), q(b, 3.75, 13.95), q(a, 3.75, 13.95)], 0xdfe3e6, (0, 0, -1), True)
    k.face('lit render', [q(a, 6.0, 7.2), q(b, 6.0, 7.2), q(b, 6.0, 9.4), q(a, 6.0, 9.4)], INK_, (math.cos(m), math.sin(m), 0))
H.lamps.append((*SP, 9.0, 3.0))

# ---------------------------------------------------------------- the north end: the cinema's lit front; the core along the street with lifts, the books' return; escalators
l = Line((UW, NW), (E(NW), NW), (0, 1)); inner(k, l, 0, l.L, FL, 8.0, 'lit boards', dim(SPRUCE, 0.95), 2.4); both(l.a, l.b, l.n, 9.0); s = 17.0
l.block(k, 'lit render', s - 4.6, s + 4.6, 0, 0.5, FL, FL + 3.4, 0x7c1f28, 'ib'); l.sheet(k, 'lamp', s - 1.9, s + 1.9, FL + 0.05, FL + 2.6, lambda u, v, y: mixed(0x5a1016, 0xd8604a, (y - FL) / 2.6), 0.52, True); letters(k, l, s, FL + 2.78, 'KINO', 0.48, 0xffe2b0, 0.53, 'lamp', 0, BOLD, True); H.lamps.append((UW + s, NW + 1.6, FL + 2.4, 1.6))
for a, c, e_ in ((s - 4.0, 0xe9c46a, 0x8a3b52), (s + 2.6, 0x7fb0c9, 0x2f3d6a)): l.sheet(k, 'lamp', a, a + 1.4, FL + 0.7, FL + 2.7, lambda u, v, y, c=c, e_=e_: mixed(e_, c, (y - FL - 0.7) / 2.0), 0.53, True)
C0, C1, CU = 15.5, 41.0, 14.2                                                              # (the core)
l = Line((CU, C0), (CU, C1), (-1, 0)); inner(k, l, 0, l.L, FL, 8.0, 'lit boards', SPRUCE, 2.4)
for v, n_ in ((C0, -1), (C1, 1)): q = Line((CU, v), (E(v), v), (0, n_)); inner(k, q, 0, q.L, FL, 8.0, 'lit boards', dim(SPRUCE, 0.95), 2.4); both(q.a, q.b, q.n, 9)
both(l.a, l.b, l.n, 9.0)
for i, s in enumerate((6.0, 8.4, 10.8)): l.block(k, 'lit render', s - 0.95, s + 0.95, 0, 0.08, FL, FL + 2.5, INK_, 'ib'); l.sheet(k, 'lit metal', s - 0.75, s + 0.75, FL, FL + 2.25, 0xb9bdc2, 0.09); l.block(k, 'lit render', s - 0.01, s + 0.01, 0.09, 0.1, FL, FL + 2.25, INK_, 'ib'); l.sheet(k, 'lamp', s - 0.2, s + 0.2, FL + 2.55, FL + 2.72, 0xffcf8a, 0.05, True)
for i, c in enumerate((0xd9604a, 0xe8b53a, 0x5aa0a8, 0x8a6fb0, 0x6fa86a)): s = 15.0 + 1.9 * i; l.block(k, 'lit render', s - 0.8, s + 0.8, 0, 0.35, FL, FL + 1.9, dim(c, 0.9), 'ib'); l.sheet(k, 'lamp', s - 0.45, s + 0.45, FL + 1.0, FL + 1.45, 0xeef2ff, 0.36, True); letters(k, l, s, FL + 1.58, 'KIRJAT', 0.18, 0xffffff, 0.365, 'lamp', 0, BOLD, True)
for i in range(3): shelf(k, Line((CU + 0.6 + 2.7 * i, C1), (CU + 3.0 + 2.7 * i, C1), (0, 1)), 0, 2.4, 'books', 0.36, 4, back=WHITE_)
for u in (16.8, 18.7): escalator(k, (u, -6.0), (u, 9.0), FL, 9.4)
post(17.8, 2.5, 2.1, 8.2, FL + 3)

# ---------------------------------------------------------------- the desk, chess tables, green seats, the restaurant by the south doors
for i, l in enumerate(bow(3.4, 13.4, 2.6, 0, 360, 14)): l.block(k, 'lit render', -0.03, l.L + 0.03, -0.75, 0, FL, FL + 1.02, WHITE_, 'b'); l.block(k, 'lit wood', -0.03, l.L + 0.03, -0.8, 0.05, FL + 1.02, FL + 1.09, SPRUCE, '')
post(3.4, 13.4, 2.55, 2.55, FL + 1.6); ring(k, 3.4, 13.4, 7.2, 2.4, 0xfff0d8, 20); H.lamps.append((3.4, 13.4, 6.8, 2.2)); k.box('lit render', 3.1, 3.7, 13.1, 13.7, FL, FL + 1.5, INK_, 'b')
for u, v in ((-6.6, 22.6), (-3.6, 24.4), (-6.6, 26.0)):
    table(k, u, v, (0, 1), 1.0, 1.0, WHITE_); post(u, v, 0.55, 0.55, FL + 1.0)
    for i in range(6):
        for j in range(6):
            if (i + j) % 2: a, b = u - 0.36 + 0.12 * i, v - 0.36 + 0.12 * j; k.face('lit render', [(a, b, FL + 0.752), (a + 0.12, b, FL + 0.752), (a + 0.12, b + 0.12, FL + 0.752), (a, b + 0.12, FL + 0.752)], INK_, (0, 0, 1))
    for e in (-1, 1): chair(k, u + e * 0.95, v, (0, e), GREEN)
def tub(u, v): k.lathe('lit render', u, v, [(0.3, FL + 0.05), (0.34, FL + 0.3), (0.52, FL + 0.44), (0.56, FL + 0.8), (0.46, FL + 0.82), (0.42, FL + 0.46), (0, FL + 0.44)], GREEN, 9, cap=False); post(u, v, 0.4, 0.4, FL + 0.9)
for u, v in ((-7.2, -13), (-5.6, -14.6), (-7.4, -16.2), (-6.6, -9.8), (10.6, -14.0), (12.2, -12.6), (10.8, -11.0), (-7.4, 11.4), (-6.0, 12.8)): tub(u, v)
for u, v in ((-6.2, -15.0), (12.4, -15.4), (-7.6, 20.2), (12.6, 12.6), (12.8, 43.4), (5.4, 60.0), (-1.2, 37.0)): plant(k, u, v, 2.2, 0.46, WHITE_)
l = Line((-2.0, 62.6), (2.6, 60.8), (0.36, -0.93)); counter(k, l, 0, l.L, SPRUCE, WHITE_, -0.4, 0.4, 1.05, 'lit boards', solid=True); goods(k, l, 0.2, l.L - 0.2, 0.2, FL + 1.12, 0.3, 0.4, SHELVES['food'][2]); w = l.shifted(-2.2); shelf(k, w, 0, w.L, 'home', 0.4, 4, FL + 0.6); w.sheet(k, 'lamp', 0.3, w.L - 0.3, FL + 2.9, FL + 3.5, 0xffe0b0, 0.05, True); letters(k, w, w.L / 2, FL + 3.02, 'KAHVILA', 0.36, INK_, 0.07, 'paint', 0, BOLD); H.lamps.append((0.6, 59.4, FL + 2.9, 1.8))
for u, v in ((-6.6, 40.5), (-3.4, 41.6), (-6.4, 44.6), (-3.2, 46.0), (-6.0, 49.0), (-2.8, 50.6), (-5.4, 53.4), (-1.0, 54.4)): cafe(k, u, v, GREEN if v % 2 > 1 else 0xc98f4f, 3)
for u, v in ((-6.6, 42.5), (-3.0, 48.4), (-1.6, 52.4)): globes(k, u, v, FL + 2.7, high(u, v), 0.26, 1, power=1.2)
end(power=1.45, sky=(0.52, 0.56, 0.68))
