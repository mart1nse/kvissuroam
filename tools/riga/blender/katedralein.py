"""The Nativity of Christ Cathedral from inside: in from the boulevard through the bell tower, as its visitors go, up the nave to the great dome, and out by the porch of either
arm to the park. Doors, arms, dome and apse stand where katedrale.py has them (the city's 3D model and its laser scan). What is painted where, the floor, the icon screen, the galleries over
the corner rooms and the lustres are after 28 open photographs taken inside (Wikimedia Commons), drawn anew in art.py: no saint is a copy of a real one. No floor plan was found, so how deep
the corner rooms are is a guess; the doors are 2.6 m wide where the real ones are some 2.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/katedralein.py"""
from inside import *

halls.LAMP = (1.0, 0.95, 0.86)                                              # (the day comes in white there, over blue and grey-green walls)
F0, SP, R = 9.9, 17.7, 6.0; CR, DY = 6.6, 26.0; TURQ, PALE, SAGE, SKYB, ROSE, DARK, LEAF, MARB = 0x9cc4c8, 0xe6dfcc, 0xa9baad, 0x8fbbd8, 0xa85f54, 0x6a5254, 0xdb9c28, 0xeadfd8
NAVE, ARMS, MIDDLE, PASS, TOWER = box(-16.6, -R, 25.1, R), box(-R, -16.5, R, 16.5), box(-12.6, -10.6, 12.6, 10.6), box(25.0, -2.6, 33.3, 2.6), box(33.2, -3.4, 40.1, 3.4)
APSE = Polygon([(-16.5 - 5.9 * math.sin(math.pi * i / 8), -5.9 * math.cos(math.pi * i / 8)) for i in range(9)]); IN = unary_union([NAVE, ARMS, MIDDLE, PASS, TOWER, APSE]).simplify(0.02)
start('katedrale', (1024.8, -267.45), 40.3, list(IN.exterior.coords[:-1]), F0, 47.0, 47.0); k = kit('in')
west = way('west', (40.1, 0), 2.6, 0.65, 1.2, head=3.9, spring=2.6, rise=1.3, col=PALE, g=9.75, seen=0.3)
arms = [way(n, (-0.1, 16.5 * g), 2.6, 0.7, 1.5, head=3.9, spring=2.6, rise=1.3, col=PALE, g=9.85, seen=0.3) for n, g in (('park', 1), ('esplanade', -1))]
S0 = -10.6; CORNERS = [(a, b, box(min(a * 7.4, a * 12.6), min(b * 6.0, b * 10.6), max(a * 7.4, a * 12.6), max(b * 6.0, b * 10.6)).union(box(min(a * 6.0, a * 7.5), min(b * 7.4, b * 10.6), max(a * 6.0, a * 7.5), max(b * 7.4, b * 10.6)))) for a in (-1, 1) for b in (-1, 1)]

# ---------------------------------------------------------------- the floor: small tiles of pale blue-green and rose, a plain blue path to the screen and across the arms, ochre bands with a Greek key beside it
path = unary_union([box(S0 + 2.0, -1.55, 25.1, 1.55), box(-1.65, -16.5, 1.45, 16.5)]); edge = path.buffer(0.42, join_style=2).intersection(unary_union([NAVE, ARMS])).difference(unary_union([path, box(-99, -99, S0 + 2.0, 99)])); hallway = unary_union([PASS, TOWER])
artfloor(k, H.poly.difference(path).difference(edge).difference(hallway), F0, 'tile', 1.32); artfloor(k, path.intersection(H.poly), F0, 'path', 1.32); tiles(k, 'lit slabs', hallway.difference(NAVE), F0, 1.2, cells(1.2, (0xeceae4, 0xdfe0de)), 1)
for a, b in (((S0 + 2.0, 1.55), (-1.65, 1.55)), ((1.45, 1.55), (25.1, 1.55)), ((S0 + 2.0, -1.55), (-1.65, -1.55)), ((1.45, -1.55), (25.1, -1.55))):
    q = 0.42 if a[1] > 0 else -0.42; artstrip(k, 'key', [(*a, F0), (*b, F0)], [(a[0], a[1] + q, F0), (b[0], b[1] + q, F0)], (0, 0, 1))
for u, q in ((-1.65, -0.42), (1.45, 0.42)):
    for g in (1, -1): artstrip(k, 'key', [(u, 1.97 * g, F0), (u, 16.5 * g, F0)], [(u + q, 1.97 * g, F0), (u + q, 16.5 * g, F0)], (0, 0, 1))
artfloor(k, box(14.0, -1.2, 22.4, 1.2), F0 + 0.02, 'carpet', 4.0 / 1.0 * 0.6, turn=True, at=(14.0, -1.2)); artface(k, 'carpet', [(-3.6, 1.4, F0 + 0.02), (-3.6, -1.4, F0 + 0.02), (1.0, -1.4, F0 + 0.02), (1.0, 1.4, F0 + 0.02)], (0, 0, 1), n=(2, 3))

# ---------------------------------------------------------------- the walls and their windows
W2 = lambda y0, y1, w=1.05: (w, y0, y1, dict(rise=w / 2, lights=2, plain=True))
WINS = [(u, 16.5 * g, w, y0, y1, dict(rise=w / 2, lights=2, plain=True)) for g in (1, -1) for u, w, y0, y1 in ((-2.05, 1.05, 17.9, 20.7), (-0.1, 1.35, 17.9, 21.9), (1.85, 1.05, 17.9, 20.7))]
WINS += [(u, R * g, *W2(11.75, 14.9)) for g in (1, -1) for u in (19.9, 21.45, 23.0)] + [(12.6 * h, 8.6 * g, *W2(11.6, 13.2, 0.95)) for g in (1, -1) for h in (1, -1)]
WINS += [(12.6 * h, (8.6 + e) * g, *W2(15.0, 16.9, 0.8)) for g in (1, -1) for h in (1, -1) for e in (-0.6, 0.6)] + [((9.3 + e) * h, 10.6 * g, *W2(15.0, 16.9, 0.8)) for g in (1, -1) for h in (1, -1) for e in (-0.6, 0.6)]
WINS += [(25.1, 1.5 * j, 1.0, 20.6, 23.1 if j else 23.5, dict(rise=0.5, lights=2, plain=True)) for j in (-1, 0, 1)] + [(36.7, 3.4 * g, *W2(11.5, 14.0, 1.0)) for g in (1, -1)]
arch_top = lambda w: SP + math.sqrt(max(0.0, R * R - w * w))
def top(l):
    u, v = l.p(l.L / 2); return 14.6 if u > 33.1 else 13.7 if u > 25.2 else SP
walls_(k, [w for w in WINS if not (abs(w[1]) == 16.5 or w[0] == 25.1)], top, 'lit render', TURQ, holes=[((40.1, 0), west), *[((-0.1, 16.5 * g), a) for g, a in zip((1, -1), arms)]], case=('lit paint', LEAF), deep=0.6)
half = Polygon([(R - R * math.cos(math.pi * i / 16), SP + R * math.sin(math.pi * i / 16)) for i in range(17)]); arc = lambda r, i, m=16: (R - r * math.cos(math.pi * i / m), SP + r * math.sin(math.pi * i / m))
def lunette(l, wn):
    """A vault's end: the half round over the springing, its windows, a band of flowers along the arch."""
    hs = unary_union([window(k, l, l.at(w[0], w[1]), w[2], w[3], w[4], pal=i, deep=0.6, case=('lit paint', LEAF), **w[5]) for i, w in enumerate(wn)]); plate(k, l, half.difference(hs), 'lit render', PALE, 1.8)
    A, B = [l.P(*(lambda q: (q[0], 0.03, q[1]))(arc(5.0, i))) for i in range(17)], [l.P(*(lambda q: (q[0], 0.03, q[1]))(arc(5.95, i))) for i in range(17)]; artstrip(k, 'quatre', A if l.r else A[::-1], B if l.r else B[::-1], l.N)
for g in (1, -1): lunette(line((-g * R, 16.5 * g), (g * R, 16.5 * g), (0, -g)), [w for w in WINS if w[1] == 16.5 * g])
l = line((25.1, R), (25.1, -R), (-1, 0)); lunette(l, [w for w in WINS if w[0] == 25.1]); plate(k, l, box(R - 2.6, 13.6, R + 2.6, SP), 'lit render', TURQ)

# what is painted on them: a cream and lilac foot, standing saints with a round one over each, strips of ornament between, a dark moulding under the vault
nth = [0]
def saints(l, at, gaps, w=1.5, rounds=True):
    for s in at: art(f'saint{nth[0] % 6}', k, l, s, F0 + 1.62, w); rounds and art('seraph' if nth[0] % 3 == 2 else f'bust{(nth[0] * 3 + 1) % 4}', k, l, s, F0 + 1.78 + w / 0.375, 1.2); nth[0] += 1
    for s in gaps: ribbon(l, s)
def ribbon(l, s, w=0.46, y0=F0 + 1.62, y1=SP - 0.45, name='panel'):
    """An upright strip of ornament."""
    h = w / cell_(name)[1][4]; n = max(1, round((y1 - y0) / h)); [art(name, k, l, s, y0 + (y1 - y0) * i / n, w, (y1 - y0) / n, 0.025, n=(1, 1)) for i in range(n)]
def foot_(l, a, b, y=F0): artband(k, l, a, b, y, y + 1.55, 'dado', 0.02)
def moulding(l, a=0.0, b=None, y=SP): b = l.L if b is None else b; l.block(k, 'lit paint', a, b, 0, 0.14, y - 0.32, y - 0.06, DARK, 'ia'); l.block(k, 'lit paint', a, b, 0, 0.2, y - 0.06, y + 0.04, LEAF, 'iaz')
for g in (1, -1):
    l = line((12.6, R * g), (25.1, R * g), (0, -g)); at = lambda u: l.at(u, R * g); foot_(l, 0, l.L); moulding(l); saints(l, [at(u) for u in (14.1, 16.1, 18.1)], [at(u) for u in (13.1, 15.1, 17.1, 24.4)])
    for u in (19.9, 21.45, 23.0): art('seraph', k, l, at(u), F0 + 5.75, 1.15)
    for h in (1, -1):
        l = line((R * h, 10.6 * g), (R * h, 16.5 * g), (-h, 0)); at = lambda v: l.at(R * h, v * g); foot_(l, 0, l.L); moulding(l); saints(l, [at(v) for v in (11.65, 13.55, 15.45)], [at(v) for v in (12.6, 14.5)])
    l = line((-g * R, 16.5 * g), (g * R, 16.5 * g), (0, -g)); at = lambda u: l.at(u, 16.5 * g); moulding(l); [foot_(l, *sorted((at(a), at(b)))) for a, b in ((-R, -1.75), (1.55, R))]; saints(l, [at(u) for u in (-5.1, -3.0, 2.8, 4.9)], [at(-4.05), at(3.85)]); art(f'feast{(g + 1) // 2}', k, l, at(-0.1), F0 + 4.45, 3.4, frame=('lit paint', LEAF, 0.14, 0.05))
    l = line((25.1, g * 2.6), (25.1, g * R), (-1, 0)); foot_(l, 0, l.L); moulding(l); saints(l, [l.L / 2], [0.35, l.L - 0.35])
l = line((25.1, 2.6), (25.1, -2.6), (-1, 0)); moulding(l); artarch(k, l, [(2.6 - 2.45 * math.cos(math.pi * i / 10), 13.0 + 2.6 * math.sin(math.pi * i / 10)) for i in range(11)], 0.55, 0.03, 'quatre')

# ---------------------------------------------------------------- the vaults: grey-green, ochre ribs with crosses in rings, a great blue round in the middle of each
def barrel(a0, a1, axis, y0=SP, r=R, col=SAGE, n=14, size=2.2, ribs=(), rib='soffit', w=1.3):
    """A round vault from a0 to a1 along an axis ('u' or 'v'); ribs: where a painted one begins."""
    at = lambda s, i, q=r: (lambda c, h: (s, c, h) if axis == 'u' else (c, s, h))(q * math.cos(math.pi * i / n), y0 + q * math.sin(math.pi * i / n)); lo, hi = min(a0, a1), max(a0, a1); m = max(1, round((hi - lo) / size))
    look = lambda c: (lambda e: (0, -e[0], -e[1]) if axis == 'u' else (-e[0], 0, -e[1]))(((c[1] if axis == 'u' else c[0]), max(0.2, c[2] - y0)))
    for j in range(m):
        s0, s1 = lo + (hi - lo) * j / m, lo + (hi - lo) * (j + 1) / m
        for i in range(n): k.face('lit render', [at(s0, i), at(s0, i + 1), at(s1, i + 1), at(s1, i)], dim(col, 1.02 if (i + j) % 2 else 0.99), look(lerp(at(s0, i), at(s0, i + 1), 0.5))); WEBS.append(k.f[-1])
    for s in ribs: artstrip(k, rib, [at(s, i, r - 0.03) for i in range(n + 1)], [at(s + w, i, r - 0.03) for i in range(n + 1)], look)
def rosette(c, axis, r, y0=SP, q=R, name='round', m=6, turn=0):
    """A round picture up in a vault's crown."""
    h = lambda w: y0 + math.sqrt(max(0, q * q - w * w)) - 0.05; artdisc(k, name, (lambda x, y: (c + r * y, r * x, h(r * x))) if axis == 'u' else (lambda x, y: (r * x, c + r * y, h(r * x))), (0, 0, -1), m * 3, m // 2)
barrel(CR, 25.1, 'u', ribs=(CR, 15.2, 23.8)); barrel(-16.6, -CR, 'u', ribs=(-CR - 1.3, -13.0)); barrel(CR, 16.5, 'v', ribs=(CR, 15.2)); barrel(-16.5, -CR, 'v', ribs=(-CR - 1.3, -16.5)); rosette(11.6, 'u', 2.6); rosette(20.2, 'u', 2.6); rosette(11.6, 'v', 2.6); rosette(-11.6, 'v', 2.6)
barrel(25.0, 33.3, 'u', 13.0, 2.6, 0xf0ece2, 10, ribs=(25.2, 28.8, 32.2), rib='quatre', w=0.7); rosette(27.6, 'u', 0.62, 13.0, 2.6, 'seraph', 2); rosette(30.9, 'u', 0.62, 13.0, 2.6, 'seraph', 2)
tiles(k, 'lit render', TOWER, lambda u, v: 14.5 + 1.2 * max(0, 1 - ((u - 36.7) / 3.5) ** 2) * max(0, 1 - (v / 3.4) ** 2), 1.2, 0xf0ece2, -1)
for g in (1, -1):                                                          # (the way in: blue-green walls, a saint in each bay, flowers over the doors)
    l = line((25.1, 2.6 * g), (33.2, 2.6 * g), (0, -g)); foot_(l, 0, l.L); artband(k, l, 0, l.L, 12.55, 13.05, 'quatre', 0.03); [art(f'icon{(i * 2 + (g > 0)) % 4}', k, l, l.L * (i + 0.5) / 3, F0 + 1.75, 0.62, frame=('lit paint', LEAF, 0.08, 0.05)) for i in range(3)]
    l = line((33.2, 3.4 * g), (40.1, 3.4 * g), (0, -g)); foot_(l, 0, l.L); artband(k, l, 0, l.L, 14.05, 14.6, 'quatre', 0.03); [art(f'saint{(i * 2 + (g > 0)) % 6}', k, l, l.at(u, 0), F0 + 1.62, 1.2, 2.9) for i, u in enumerate((34.4, 39.0))]
l = line((33.24, -3.4), (33.24, 3.4), (1, 0)); plate(k, l, box(0.8, 13.0, 6.0, 15.9).difference(Polygon([(3.4 - 2.6 * math.cos(math.pi * i / 10), 13.0 + 2.6 * math.sin(math.pi * i / 10)) for i in range(11)])), 'lit render', TURQ)
plate(k, line((33.27, 3.4), (33.27, -3.4), (-1, 0)), Polygon([(3.4 - 2.62 * math.cos(math.pi * i / 10), 13.0 + 2.62 * math.sin(math.pi * i / 10)) for i in range(11)]).intersection(box(0, 14.35, 9, 20)), 'lit render', TURQ)      # (over the porch's own ceiling, which begins lower than the arch ends)
l = line((40.1, -3.4), (40.1, 3.4), (-1, 0)); art('christ', k, l, 3.4, F0 + 3.95 - 0.02, 0.62, frame=('lit paint', LEAF, 0.06, 0.04))
for i in range(8):                                                         # (the conch, on the apse's own eight sides: Mary with raised hands on blue-green, stars and two winged heads beside her)
    for j in range(6):
        P = lambda a, b: (-16.5 - 5.9 * math.cos(b) * math.sin(a), -5.9 * math.cos(b) * math.cos(a), SP + 5.9 * math.sin(b)); a0, a1, b0, b1 = math.pi * i / 8, math.pi * (i + 1) / 8, math.pi / 2 * j / 6, math.pi / 2 * (j + 1) / 6
        F = [P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)]; artpoly(k, 'mary', F if j < 5 else F[:3], lambda p: (0.5 + p[1] / 8.6, (p[2] - SP - 0.1) / 5.9), (math.sin((a0 + a1) / 2) * math.cos(b0), math.cos((a0 + a1) / 2) * math.cos(b0), -math.sin(b0) - 0.1), lift=1.2)

# ---------------------------------------------------------------- the four pillars, the corner rooms and the galleries over them on marble columns
def marble_(u, v, y0, y1, r=0.13):
    """A column of pale marble, a gilt head and foot."""
    k.lathe('lit paint', u, v, [(r * 1.5, y0), (r * 1.5, y0 + 0.1), (r * 1.15, y0 + 0.18)], LEAF, 8, cap=False); k.lathe('lit render', u, v, [(r * 1.08, y0 + 0.18), (r, (y0 + y1) / 2), (r * 0.92, y1 - 0.34)], MARB, 8, cap=False); k.lathe('lit paint', u, v, [(r * 0.95, y1 - 0.36), (r * 1.35, y1 - 0.24), (r * 1.2, y1 - 0.18), (r * 1.8, y1 - 0.04), (r * 1.8, y1)], LEAF, 8, cap=False)
def rail(l, a, b, y, col=0x3a383e, n=None):
    """A railing of thin black iron with white candles on it."""
    l.block(k, 'lit paint', a, b, -0.05, 0.02, y + 0.78, y + 0.83, col, 'iaz'); l.block(k, 'lit paint', a, b, -0.04, 0.01, y + 0.08, y + 0.11, col, 'iaz'); n = n or max(2, round((b - a) / 0.3))
    for i in range(n + 1): s = a + (b - a) * i / n; k.bar('lit paint', l.P(s, -0.015, y), l.P(s, -0.015, y + 0.8), 0.025, 0.025, col); i % 2 or k.lathe('lamp', *l.p(s, -0.015), [(0.03, y + 0.84), (0.035, y + 1.1), (0.01, y + 1.24)], 0xfff0c8, 4, cap=False)
for a, b, room in CORNERS:
    u, v = a * (CR + 0.15), b * (CR + 0.15); pier(k, u, v, 0.75, F0, SP, 'lit render', TURQ, base=0xc9b8c4, cap=LEAF)
    for dx, dy in ((-a, 0), (0, -b)):                                       # (on each side that looks to the dome: an icon in a gilt case with a gable, strips of ornament over it)
        l = line((u + dx * 0.76 + dy * 0.75, v + dy * 0.76 - dx * 0.75), (u + dx * 0.76 - dy * 0.75, v + dy * 0.76 + dx * 0.75), (dx, dy)); art('dado', k, l, 0.75, F0 + 0.92, 1.5, 0.9, 0.14); ribbon(l, 0.75, 0.9, F0 + 4.95, SP - 0.55)
        art(f'icon{nth[0] % 4}', k, l, 0.75, F0 + 2.05, 1.12, 1.95, 0.2, frame=('lit paint', LEAF, 0.1, 0.06)); nth[0] += 1; l.block(k, 'lit paint', 0.05, 1.45, 0, 0.32, F0 + 1.84, F0 + 1.95, LEAF, 'iazb'); [k.lathe('lit paint', *l.p(s, 0.26), [(0.05, F0 + 1.95), (0.07, F0 + 2.1), (0.045, F0 + 3.0), (0.07, F0 + 4.0), (0.09, F0 + 4.12)], LEAF, 6, cap=False) for s in (0.1, 1.4)]
        k.face('lit paint', [l.P(0.0, 0.3, F0 + 4.12), l.P(1.5, 0.3, F0 + 4.12), l.P(0.75, 0.3, F0 + 4.72)], LEAF, l.N); [l.block(k, 'lit paint', 0.75 - p, 0.75 + p, 0.27, 0.32, F0 + y0, F0 + y1, 0xf0d68a, 'i') for p, y0, y1 in ((0.03, 4.68, 5.02), (0.1, 4.86, 4.91))]
    swept(k, room, 12.9, 0.9, SKYB, size=1.3); tiles(k, 'lit render', room, 17.6, 1.5, 0x6f8fc0, -1); tiles(k, 'lit boards', room, 14.15, 1.6, 0xb59a84, 1)
    for p, q, N, m in (((a * 7.5, b * R), (a * 12.6, b * R), (0, -b), 3), ((a * R, b * 7.5), (a * R, b * 10.6), (-a, 0), 2)):
        l = line(p, q, N); A = pts(l.L / 2, l.L - 0.2, F0, 11.6, 1.45, 8); W = (l.L - 0.5) / m; E = [0.25 + W * i for i in range(m + 1)]; up = unary_union([box(0.25, 14.3, l.L - 0.25, 16.05), *[Polygon(pts((e + f) / 2, W - 0.16, 16.0, 16.1, W / 2 - 0.08, 6)) for e, f in zip(E, E[1:])]])
        plate(k, l, box(0, F0, l.L, SP).difference(Polygon(A)).difference(up), 'lit render', TURQ, 1.8); reveal(k, l, A, 0, -0.5, 'lit render', PALE); artarch(k, l, A[1:-1], 0.42, 0.03, 'quatre'); moulding(l); moulding(l, y=14.3)
        for e, f in zip(E, E[1:]): P_ = pts((e + f) / 2, W - 0.16, 16.05, 16.1, W / 2 - 0.08, 6); reveal(k, l, P_[1:-1], 0, -0.4, 'lit render', PALE); casing(k, l, P_[1:-1], 0.1, 0.04, 'lit paint', LEAF)
        for e in E: marble_(*l.p(min(l.L - 0.17, max(0.17, e)), -0.2), 14.3, 16.08)
        for s in (0.05, l.L - 0.05): marble_(*l.p(s, 0.1), F0, 11.65, 0.16)
        rail(l, 0.25, l.L - 0.25, 14.28); [art(f'bust{(i + m) % 4}', k, l, s, 13.12, 0.78, o=0.035) for i, s in enumerate((0.52, l.L - 0.52))]
    H.lamps.append((a * 9.6, b * 8.4, 16.4, 4.0))

# ---------------------------------------------------------------- the dome: four evangelists in the corners, the hymn round its foot, a lilac band, twelve windows with an angel between each two, Christ in the crown
n = 32; cir = lambda r, i, y: (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), y); inn = lambda c: (-c[0], -c[1], -0.4)
def foot(i):
    a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); q = CR / max(abs(c), abs(s)); u, v = c * q, s * q; w = min(abs(u), abs(v)); return (u, v, arch_top(w) if w < R else SP)
RING = [(foot(i), cir(6.5, i, DY)) for i in range(n + 1)]; part_ = lambda i, t: lerp(*RING[i % n], t); dist = [math.dist(*RING[i % n]) for i in range(n + 1)]
for i in range(n):
    N = inn(lerp(cir(1, i, 0), cir(1, i + 1, 0), 0.5)); [k.face('lit render', [part_(i, j / 4), part_(i + 1, j / 4), part_(i + 1, (j + 1) / 4), part_(i, (j + 1) / 4)], dim(SAGE, 1.02), N) for j in range(4)]
rng = lambda f: [f(i) for i in range(n + 1)]                            # (from left to right for somebody inside)
near = lambda p, d=0.04: (p[0] * (1 - d / 6), p[1] * (1 - d / 6), p[2] - d * 0.3)
for q in range(4):
    I = [(4 + 8 * q + j) for j in range(9)]; artstrip(k, 'quatre', [near(part_(i, 0.02)) for i in I], [near(part_(i, min(0.9, 0.85 / dist[i % n]))) for i in I], inn)
    a = math.pi / 4 + math.pi / 2 * q; c, s = math.cos(a), math.sin(a); m = near(part_(4 + 8 * q, 0.68), 0.12); p1, p0 = part_(4 + 8 * q, 1.0), part_(4 + 8 * q, 0.4); d = tuple((x - y) / math.dist(p0, p1) for x, y in zip(p1, p0)); t = (s, -c, 0); r = 1.45
    P_ = lambda x, y: tuple(m[z] - t[z] * x * r + d[z] * y * r for z in range(3)); artdisc(k, f'bust{q}', P_, (-c, -s, -0.6))
    for x, y in ((-1.32, 0.95), (1.32, 0.95), (0, -1.32)): z = P_(x, y); k.lathe('lit paint', z[0], z[1], [(0.2, z[2] - 0.08), (0.2, z[2] + 0.04)], ROSE, 8)
def ring_(name, r0, y0, r1, y1, **q): artstrip(k, name, rng(lambda i: cir(r0, i, y0)), rng(lambda i: cir(r1, i, y1)), inn, **q)
def gold(r0, y0, r1, y1, c=LEAF):
    for i in range(n): k.face('lit paint', [cir(r0, i, y0), cir(r0, i + 1, y0), cir(r1, i + 1, y1), cir(r1, i, y1)], c, inn(cir(1, i + 0.5, 0)))
n_ = len(k.f); hill = lambda q, m, r=R: Polygon([(q - r * math.cos(math.pi * i / m), SP + r * math.sin(math.pi * i / m)) for i in range(m + 1)])
for h in (1, -1):                                                          # (an arm's vault ends in straight edges of its own: from the arm, what shows over the corners' lower ones; and round the conch, a hand smaller)
    for l in (line((CR * h, -CR), (CR * h, CR), (h, 0)), line((-CR, CR * h), (CR, CR * h), (0, h))): e = [(0, SP), *[(CR + g * part_(i, 0)[1], part_(i, 0)[2]) for i, g in ((3, -1), (2, -1), (1, -1), (0, 1), (1, 1), (2, 1), (3, 1))], (2 * CR, SP)]; plate(k, l, hill(CR, 28, R + 0.02).difference(Polygon([*e, (2 * CR, SP - 1), (0, SP - 1)])), 'lit render', SAGE)
plate(k, line((-16.49, -R), (-16.49, R), (1, 0)), unary_union([hill(R, 28, R + 0.02).difference(hill(R, 12, 5.88)), box(-0.05, SP - 0.15, 0.13, SP + 0.25), box(2 * R - 0.13, SP - 0.15, 2 * R + 0.05, SP + 0.25)]), 'lit render', SAGE); WEBS.extend(k.f[n_:])
for h in (1, -1):                                                          # (and from under the dome, what shows between an arm's vault and the corners' edges)
    for l in (line((CR * h, -CR), (CR * h, CR), (-h, 0)), line((-CR, CR * h), (CR, CR * h), (0, -h))): plate(k, l, Polygon([(0, SP), *[(CR + g * part_(i, 0)[1], part_(i, 0)[2]) for i, g in ((3, -1), (2, -1), (1, -1), (0, 1), (1, 1), (2, 1), (3, 1))], (2 * CR, SP)]).difference(hill(CR, 14, R - 0.004)), 'lit render', SAGE)
gold(6.5, DY, 6.3, DY + 0.18); ring_('words', 6.42, DY + 0.18, 6.42, 27.15); gold(6.42, 27.15, 6.3, 27.4, ROSE); ring_('lilac', 6.45, 27.4, 6.45, 29.5); gold(6.45, 29.5, 6.1, 29.9)
for i in range(24): a = 2 * math.pi * i / 24; k.lathe('lamp', 6.12 * math.cos(a), 6.12 * math.sin(a), [(0.05, 29.92), (0.09, 30.02), (0.02, 30.16)], 0xfff0c8, 5)
for i in range(12):                                                        # (a flat side a window)
    a0, a1 = 2 * math.pi * (i - 0.5) / 12, 2 * math.pi * (i + 0.5) / 12; p, q = (6.45 * math.cos(a0), 6.45 * math.sin(a0)), (6.45 * math.cos(a1), 6.45 * math.sin(a1)); a = 2 * math.pi * i / 12; l = line(p, q, (-math.cos(a), -math.sin(a))); h = window(k, l, l.L / 2, 1.2, 30.7, 34.0, 0.6, 0.5, 2, i, case=('lit paint', LEAF), plain=True)
    plate(k, l, box(0, 29.9, l.L, 37.0).difference(h), 'lit render', SKYB, 1.8); artband(k, l, 0, l.L, 35.6, 36.7, 'quatre', 0.03); w = 0.76
    for s0, s1, c0, c1 in (((l.L - w, l.L, 0, 0.5), (0, w, 0.5, 1)) if l.r else ((0, w, 0, 0.5), (l.L - w, l.L, 0.5, 1))): x, y = (s0, s1) if l.r else (s1, s0); artface(k, 'angel', [l.P(x, 0.03, 30.45), l.P(y, 0.03, 30.45), l.P(y, 0.03, 34.25), l.P(x, 0.03, 34.25)], l.N, cut=(c0, 0, c1, 1), n=(1, 2))
gold(6.5, 36.9, 6.1, 37.2); ring_('soffit', 6.1, 37.2, 6.1, 39.5); ring_('quatre', 6.1, 39.5, 6.1, 40.6); gold(6.1, 40.6, 5.9, 40.9)
for i in range(n):
    N = (*inn(cir(1, i + 0.5, 0))[:2],); q = lambda i, b: cir(5.95 * math.cos(b), i, 40.9 + 5.8 * math.sin(b))
    for j in range(7):
        b0, b1 = math.pi / 2 * j / 7, math.pi / 2 * (j + 1) / 7; F = [q(i, b0), q(i + 1, b0), q(i + 1, b1), q(i, b1)]
        if j < 4: k.face('lit paint' if i % 4 == 0 else 'lit render', F, LEAF if i % 4 == 0 else dim(SKYB, 1.03 if (i + j) % 2 else 0.97), (*N, -0.4 - 0.2 * j))
        else: artpoly(k, 'christ', F if j < 6 else F[:3], lambda p: (0.5 - p[1] / 7.8, 0.5 - p[0] / 7.8), (*N, -2), lift=1.2)
for i in range(6): a = math.pi * i / 3; H.lamps.append((5.4 * math.cos(a), 5.4 * math.sin(a), 28.4, 3.2)); H.lamps.append((4.6 * math.cos(a), 4.6 * math.sin(a), 38.6, 3.0))

# ---------------------------------------------------------------- the icon screen before the apse: seven fields of cream and gold, three rows, three tall icons over the middle
ic = line((S0, R), (S0, -R), (1, 0)); FW = 2 * R / 7; y_ = lambda y: F0 + 0.24 + y; CREAMY = 0xf0e6cf
plate(k, ic, box(0, F0, 2 * R, y_(7.7)), 'lit render', CREAMY, 0.9); [ic.block(k, 'lit paint', 0, 2 * R, 0, o, y_(a), y_(b), LEAF, 'iaz') for a, b, o in ((1.0, 1.1, 0.2), (3.98, 4.14, 0.3), (5.12, 5.24, 0.2), (7.4, 7.7, 0.34))]
artband(k, ic, 0, 2 * R, y_(0.1), y_(0.95), 'gilt', 0.03); H.lamps += [(-14.5, v, F0 + 10.5, 7.0) for v in (-3, 0, 3)] + [(S0 + 2.6, v, F0 + 4.2, 3.0) for v in (-4, 0, 4)]
fr = ('lit paint', LEAF, 0.07, 0.05)
def arched(l, name, s, y, w, h, o=0.03, crest=0.0):
    """An icon with a round head, in a gilt band; crest: how high its gilt crown and cross stand over it."""
    A = pts(s, w, y, y + h - w / 2, w / 2, 7); at = lambda p: ((l.at(p[0], p[1]) - s) / w * (1 if l.r else -1) + 0.5, (p[2] - y) / h); c = l.P(s, o, y + h * 0.45)
    for a, b in zip(A, A[1:] + A[:1]): artpoly(k, name, [c, l.P(a[0], o, a[1]), l.P(b[0], o, b[1])], at, l.N)
    casing(k, l, A, 0.1, o + 0.06, 'lit paint', LEAF)
    if crest: k.face('lit paint', [l.P(s - w * 0.42, o + 0.03, y + h + 0.04), l.P(s + w * 0.42, o + 0.03, y + h + 0.04), l.P(s, o + 0.03, y + h + crest * 0.55)], LEAF, l.N); [l.block(k, 'lit paint', s - p, s + p, o, o + 0.05, y + h + a * crest, y + h + b * crest, 0xf0d68a, 'i') for p, a, b in ((0.035, 0.5, 1.0), (0.13, 0.78, 0.84), (0.08, 0.9, 0.94))]
for i in range(7):
    s = FW * (i + 0.5); j = abs(i - 3)
    if j == 0: art('gates', k, ic, s, y_(0.02), 1.42, 2.3, 0.08); casing(k, ic, pts(s, 1.44, y_(0), y_(2.3), 0.72, 7), 0.1, 0.16, 'lit paint', LEAF); art('feast2', k, ic, s, y_(3.12), 1.24, 0.8, 0.06, fr)
    elif j == 2: art('angel', k, ic, s, y_(0.1), 1.0, 2.7, 0.06, fr); art('seraph', k, ic, s, y_(3.05), 0.78, o=0.05)
    else: arched(ic, f'icon{(i * 3) % 4}', s, y_(1.25), 1.28, 2.55, 0.05)
    art(f'feast{i % 3}', k, ic, s, y_(4.24), 1.22, 0.78, 0.05, fr); arched(ic, 'christ' if j == 0 else f'icon{4 + i % 2}', s, y_(5.38), 1.3, 1.9, 0.05)
for i in range(8):
    for y0, y1 in ((1.1, 3.98), (5.24, 7.4)): k.lathe('lit paint', *ic.p(min(2 * R - 0.12, max(0.12, FW * i)), 0.1), [(0.13, y_(y0)), (0.1, y_(y0 + 0.15)), (0.075, y_(y0 + (y1 - y0) * 0.45)), (0.09, y_(y1 - 0.3)), (0.14, y_(y1 - 0.05))], LEAF, 7, cap=False)
for i, h in ((2, 1.9), (3, 2.5), (4, 1.9)): s = FW * (i + 0.5); ic.block(k, 'lit render', s - FW / 2, s + FW / 2, -0.3, 0, y_(7.7), y_(7.95 + h * 0.6), CREAMY, 'iazt'); arched(ic, f'icon{i - 2}' if i != 3 else 'mary', s, y_(7.85), 1.24, h, 0.04, 1.0)
for i in (0, 1, 5, 6): s = FW * (i + 0.5); k.face('lit paint', [ic.P(s - 0.75, 0.05, y_(7.7)), ic.P(s + 0.75, 0.05, y_(7.7)), ic.P(s, 0.05, y_(8.35))], LEAF, ic.N); art('seraph', k, ic, s, y_(7.72), 0.42, o=0.07)
wall((S0 + 0.1, -R), (S0 + 0.1, R), (1, 0), F0 + 8)
for i in range(2): k.box('lit render', S0, S0 + 1.9 - 0.4 * i, -R, R, F0 + 0.12 * i, F0 + 0.12 * (i + 1), 0x9c3b42, 'b')
wall((S0 + 1.95, -R), (S0 + 1.95, R), (1, 0), F0 + 1.2); br = line((S0 + 1.85, R), (S0 + 1.85, -R), (1, 0))
for a, b in ((0, 4.6), (7.4, 12.0)):                                       # (the brass lattice before it, open in the middle)
    for y in (0.24, 0.95): br.block(k, 'lit paint', a, b, -0.04, 0.04, F0 + y, F0 + y + 0.06, LEAF, 'z')
    m = round((b - a) / 0.42); [k.bar('lit paint', br.P(a + (b - a) * (i + p) / m, 0, F0 + 0.28), br.P(a + (b - a) * (i + 1 - p) / m, 0, F0 + 0.97), 0.022, 0.022, LEAF) for i in range(m) for p in (0, 1)]; [k.lathe('lit paint', *br.p(s, 0), [(0.05, F0 + 0.12), (0.05, F0 + 1.05), (0.09, F0 + 1.12), (0.02, F0 + 1.22)], LEAF, 6, cap=False) for s in (a + 0.05, (a + b) / 2, b - 0.05)]
for v in (-5.2, -2.6, 2.6, 5.2): candle(k, S0 + 1.25, v, F0 + 0.24, 1.35)

# ---------------------------------------------------------------- lustres of many rings, lecterns with yellow cloths, stands of candles
def lustre(u, v, y, r, up, rings=5, power=20.0, n=20):
    """A gilt lustre: ring over ring, smaller as they rise, candles on each."""
    for i in range(rings): t = i / rings; chandelier(k, u, v, y + r * 1.15 * t, r * (1 - 0.82 * t), up if i == rings - 1 else y + r * 1.15 * t + 1.0, power / rings, max(6, round(n * (1 - 0.7 * t))))
    k.lathe('lit paint', u, v, [(0.02, y - r * 0.62), (0.2, y - r * 0.5), (0.1, y - r * 0.4), (r * 0.17, y - r * 0.24), (r * 0.2, y - r * 0.1), (0.12, y + 0.1)], LEAF, 12, cap=False); [k.bar('lit paint', (u, v, y - r * 0.25), (u + r * math.cos(a), v + r * math.sin(a), y), 0.05, 0.05, LEAF) for a in [math.pi * i / 4 for i in range(8)]]
lustre(0, 0, 14.9, 2.7, 40.0, 6, 17.0, 26); lustre(13.4, 0, 14.8, 1.5, SP + R, 4, 8.0, 14); lustre(20.6, 0, 14.8, 1.1, SP + R, 3, 7.0, 10); lustre(-8.4, 0, 16.4, 0.9, SP + R, 3, 6.0, 10)
for v in (-11.6, 11.6): lustre(0, v, 14.8, 1.1, SP + R, 3, 7.0, 10)
for u, v, y in ((29.2, 0, 13.9), (36.7, 0, 13.7)): chandelier(k, u, v, y, 0.5, y + 1.5, 2.6, 6)
for a in (-1, 1):
    for b in (-1, 1):                                                       # (in each corner room a lectern with an icon under a yellow cloth, a stand of candles beside it)
        u, v = a * 11.2, b * 9.4; k.box('lit wood', u - 0.42, u + 0.42, v - 0.3, v + 0.3, F0, F0 + 1.05, WOODD, 'b'); k.face('lit paint', [(u - 0.5, v - b * 0.36, F0 + 1.02), (u + 0.5, v - b * 0.36, F0 + 1.02), (u + 0.5, v + b * 0.34, F0 + 1.3), (u - 0.5, v + b * 0.34, F0 + 1.3)], 0xe6c25a, (0, -b, 2)); k.box('lit paint', u - 0.5, u + 0.5, v - b * 0.36 - 0.012, v - b * 0.36 + 0.012, F0 + 0.35, F0 + 1.02, 0xe6c25a, '')
        l = line((u - 1.2, b * 10.56), (u + 1.2, b * 10.56), (0, -b)); foot_(line((a * 7.0, b * 10.6), (a * 12.6, b * 10.6), (0, -b)), 0, 5.6); art(f'icon{(a + 2 * b + 3) % 4}', k, l, 1.2, F0 + 1.7, 0.8, frame=('lit wood', WOODD, 0.12, 0.08)); post(u, v, 0.55, 0.45, F0 + 2); candle(k, u - a * 1.2, v, F0, 1.3); H.lamps.append((u - a * 1.5, v - b, F0 + 2.6, 3.0))
H.bright = 0.5
shine((-12.6, -16.5, 12.6, 16.5), 26.0, k=0.55, blur=5); shine((12.6, -10.6, 25.1, 10.6), SP + R, k=0.55, blur=5); shine((25.0, -3.4, 40.1, 3.4), 14.0, k=0.55, blur=5)       # (glazed tiles)
done(power=1.15)
