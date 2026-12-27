"""The Nativity of Christ Cathedral from inside: in from the boulevard through the bell tower, as its visitors go, up the nave to the great dome, and out by the porch of either
arm to the park. Doors, arms, dome and apse stand where katedrale.py has them (the city's 3D model and its laser scan). No floor plan was found, so where the four pillars stand, the
icon screen and all of the painting are guesses after churches of its kind; the doors are 2.6 m wide where the real ones are some 2.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/katedralein.py"""
from inside import *

F0, SP, R = 9.9, 17.7, 6.0; CR, DY = 6.6, 26.0; WALL, OCHRE, BLUE, DEEP, ROSE, SAGE = 0xf1e4cb, 0xe2bd84, 0x9fb8dc, 0x6d86bd, 0xdca59c, 0xb4c3a4
NAVE, ARMS, MIDDLE, PASS, TOWER = box(-16.6, -R, 25.1, R), box(-R, -16.5, R, 16.5), box(-12.6, -10.6, 12.6, 10.6), box(25.0, -2.6, 33.3, 2.6), box(33.2, -3.4, 40.1, 3.4)
APSE = Polygon([(-16.5 - 5.9 * math.sin(math.pi * i / 8), -5.9 * math.cos(math.pi * i / 8)) for i in range(9)]); IN = unary_union([NAVE, ARMS, MIDDLE, PASS, TOWER, APSE]).simplify(0.02)
start('katedrale', (1024.8, -267.45), 40.3, list(IN.exterior.coords[:-1]), F0, 47.0, 47.0); k = kit('in')
west = way('west', (40.1, 0), 2.6, 0.65, 1.2, head=3.9, spring=2.6, rise=1.3, col=WALL, g=9.75, seen=0.3)
arms = [way(n, (-0.1, 16.5 * g), 2.6, 0.7, 1.5, head=3.9, spring=2.6, rise=1.3, col=WALL, g=9.85, seen=0.3) for n, g in (('park', 1), ('esplanade', -1))]

# ---------------------------------------------------------------- the floor: a chequer of pale stone, bands of rose from door to door, a star under the dome
star = Polygon([((5.2 if i % 2 == 0 else 2.6) * math.cos(math.pi * i / 8), (5.2 if i % 2 == 0 else 2.6) * math.sin(math.pi * i / 8)) for i in range(16)]); bands = unary_union([box(-9, -1.5, 40.1, 1.5), box(-1.6, -16.5, 1.4, 16.5)]).difference(star.buffer(0.3))
tiles(k, 'lit slabs', H.poly.difference(bands).difference(star.buffer(0.3)), F0, 1.3, cells(1.3, (0xece2d4, 0xd3c8c8)), 1); tiles(k, 'lit slabs', bands.intersection(H.poly), F0, 1.5, cells(1.5, (0xd9a79c, 0xcf968e)), 1)
tiles(k, 'lit slabs', star, F0, 1.3, cells(1.3, (0x8ea3cf, 0x7f95c6)), 1); tiles(k, 'lit slabs', star.buffer(0.3).difference(star), F0, 1.3, 0xe7c98a, 1)

# ---------------------------------------------------------------- the walls: a dado, painted bands, windows of coloured glass where the outside has them
WINS = [(u, 16.5 * g, w, y0, y1, dict(rise=w / 2, lights=2, power=3.0)) for g in (1, -1) for u, w, y0, y1 in ((-2.05, 1.05, 17.5, 20.7), (-0.1, 1.35, 17.5, 21.9), (1.85, 1.05, 17.5, 20.7))]
WINS += [(u, R * g, 1.05, 11.6, 14.9, dict(rise=0.52, lights=2, power=2.6)) for g in (1, -1) for u in (19.9, 21.45, 23.0)] + [(12.6 * h, 8.6 * g, 0.95, 11.9, 15.0, dict(rise=0.47, lights=2, power=2.0)) for g in (1, -1) for h in (1, -1)]
WINS += [(25.1, 1.5 * j, 1.0, 20.6, 23.1 if j else 23.5, dict(rise=0.5, lights=2, power=2.0)) for j in (-1, 0, 1)] + [(36.7, 3.4 * g, 1.0, 11.5, 14.0, dict(rise=0.5, lights=2, power=1.6)) for g in (1, -1)]
arch_top = lambda w: SP + math.sqrt(max(0.0, R * R - w * w))
def end(l): u, v = l.p(l.L / 2); return abs(abs(v) - 16.5) < 0.1 or (abs(u - 25.1) < 0.2 and abs(v) > 2.5)
def top(l):
    u, v = l.p(l.L / 2)
    if u > 33.1: return 14.6
    if u > 25.2: return 13.7
    if abs(u) < 12.7 and 6.05 < abs(v) < 10.7: return 13.2 if abs(abs(u) - 12.6) < 0.1 or abs(abs(v) - 10.6) < 0.1 else SP
    return SP
walls_(k, [w for w in WINS if not (abs(w[1]) == 16.5 or w[0] == 25.1)], top, 'lit render', WALL, base=(1.7, 'lit paint', 0xb98f86), holes=[((40.1, 0), west), *[((-0.1, 16.5 * g), a) for g, a in zip((1, -1), arms)]], case=('lit paint', GILT), deep=0.6)
# (the arms' ends over the springing: the vault's own half round, with the windows in it)
for g in (1, -1):
    l = line((-g * R, 16.5 * g), (g * R, 16.5 * g), (0, -g)); wall_ = Polygon([(R - R * math.cos(math.pi * i / 16), SP + R * math.sin(math.pi * i / 16)) for i in range(17)]); wn = [w for w in WINS if w[1] == 16.5 * g]
    holes = unary_union([window(k, l, l.at(w[0], w[1]), w[2], w[3], w[4], pal=i, deep=0.6, case=('lit paint', GILT), **w[5]) for i, w in enumerate(wn)]); plate(k, l, wall_.difference(holes), 'lit render', 0xecd9b4, 1.8)
l = line((25.1, R), (25.1, -R), (-1, 0)); hs = unary_union([window(k, l, l.at(w[0], w[1]), w[2], w[3], w[4], pal=i, deep=0.6, case=('lit paint', GILT), **w[5]) for i, w in enumerate([w for w in WINS if w[0] == 25.1])])
plate(k, l, Polygon([(R - R * math.cos(math.pi * i / 16), SP + R * math.sin(math.pi * i / 16)) for i in range(17)]).difference(hs), 'lit render', 0xecd9b4, 1.8); plate(k, l, box(R - 2.6, 13.6, R + 2.6, SP), 'lit render', WALL)

# ---------------------------------------------------------------- the vaults
def barrel(a0, a1, axis, y0=SP, r=R, col=BLUE, n=12, size=2.0):
    """A round vault from a0 to a1 along an axis ('u' or 'v'), with a gilt band every few metres."""
    m = max(1, round(abs(a1 - a0) / size)); at = lambda s, i: (lambda c, h: (s, c, h) if axis == 'u' else (c, s, h))(r * math.cos(math.pi * i / n), y0 + r * math.sin(math.pi * i / n))
    for j in range(m):
        s0, s1 = a0 + (a1 - a0) * j / m, a0 + (a1 - a0) * (j + 1) / m
        for i in range(n): c = math.cos(math.pi * (i + 0.5) / n); N = (0, -c, -abs(math.sin(math.pi * (i + 0.5) / n))) if axis == 'u' else (-c, 0, -abs(math.sin(math.pi * (i + 0.5) / n))); k.face('lit render', [at(s0, i), at(s0, i + 1), at(s1, i + 1), at(s1, i)], OCHRE if i in (0, n - 1) else ROSE if i in (1, n - 2) else dim(col, 1.04 if (i + j) % 2 else 0.97), N)
        if j and j % 2 == 0:
            for i in range(n): p, q = at(s0, i), at(s0, i + 1); k.bar('lit paint', p, q, 0.22, 0.12, GILT)
barrel(CR, 25.1, 'u'); barrel(-CR, -16.6, 'u'); barrel(CR, 16.5, 'v'); barrel(-CR, -16.5, 'v'); barrel(25.0, 33.3, 'u', 13.0, 2.6, WALL, 8)
tiles(k, 'lit render', TOWER, lambda u, v: 14.5 + 1.2 * max(0, 1 - ((u - 36.7) / 3.5) ** 2) * max(0, 1 - (v / 3.4) ** 2), 1.2, BLUE, -1)
for i in range(9):                                                         # (the apse's half dome, gold)
    for j in range(5):
        P = lambda a, b: (-16.5 - 5.9 * math.cos(b) * math.sin(a), -5.9 * math.cos(b) * math.cos(a), SP + 5.9 * math.sin(b)); a0, a1, b0, b1 = math.pi * i / 9, math.pi * (i + 1) / 9, math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5
        F = [P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)]; k.face('lit paint', F if j < 4 else F[:3], dim(0xe6c06c, 1.05 if (i + j) % 2 else 0.95), (math.sin((a0 + a1) / 2) * math.cos(b0), math.cos((a0 + a1) / 2) * math.cos(b0), -math.sin(b0) - 0.1))

# the four pillars, the low arches between them and the walls, the rooms in the corners
for a in (-1, 1):
    for b in (-1, 1):
        u, v = a * (CR + 0.15), b * (CR + 0.15); pier(k, u, v, 0.75, F0, SP, 'lit render', WALL, base=0xb98f86, cap=GILT)
        for dx, dy in ((-a, 0), (0, -b)):                                   # (a painted panel on each side that looks to the dome)
            l = line((u + dx * 0.76 + dy * 0.75, v + dy * 0.76 - dx * 0.75), (u + dx * 0.76 - dy * 0.75, v + dy * 0.76 + dx * 0.75), (dx, dy))
            for i, c in enumerate((DEEP, ROSE, SAGE)): l.block(k, 'lit paint', 0.16, 1.34, 0, 0.03, F0 + 1.4 + 1.95 * i, F0 + 3.1 + 1.95 * i, GILT, 'i'); l.block(k, 'lit paint', 0.26, 1.24, 0.03, 0.05, F0 + 1.5 + 1.95 * i, F0 + 3.0 + 1.95 * i, c, 'i')
        room = box(min(a * 7.4, a * 12.6), min(b * 6.0, b * 10.6), max(a * 7.4, a * 12.6), max(b * 6.0, b * 10.6)).union(box(min(a * 6.0, a * 7.5), min(b * 7.4, b * 10.6), max(a * 6.0, a * 7.5), max(b * 7.4, b * 10.6))); swept(k, room, 12.9, 1.1, BLUE, size=1.1)
        for p, q, N, s0 in (((a * 7.5, b * R), (a * 12.6, b * R), (0, -b), 2.55), ((a * R, b * 7.5), (a * R, b * 10.6), (-a, 0), 1.55)):
            l = line(p, q, N); A = pts(l.L / 2, l.L - 0.2, F0, 11.6, 1.5, 6); plate(k, l, box(0, F0, l.L, SP).difference(Polygon(A)), 'lit render', WALL, 1.8); reveal(k, l, A, 0, -0.5, 'lit render', OCHRE); casing(k, l, [z for z in A if z[1] > 11.5], 0.22, 0.05, 'lit paint', GILT)

# ---------------------------------------------------------------- the dome: its four corners, the drum with twelve windows, the gilt ribs on blue
n = 32; cir = lambda r, i, y: (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), y)
def foot(i):
    a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); q = CR / max(abs(c), abs(s)); u, v = c * q, s * q; w = min(abs(u), abs(v)); return (u, v, arch_top(w) if w < R else SP)
for i in range(n):
    p0, p1, a = foot(i), foot(i + 1), 2 * math.pi * (i + 0.5) / n; N = (-math.cos(a), -math.sin(a)); m = 4
    for j in range(m):
        q = lambda p, c, t: tuple(p[z] + (c[z] - p[z]) * t for z in range(3)); c0, c1 = cir(6.5, i, DY), cir(6.5, i + 1, DY); k.face('lit render', [q(p0, c0, j / m), q(p1, c1, j / m), q(p1, c1, (j + 1) / m), q(p0, c0, (j + 1) / m)], dim(DEEP if i % 8 in (3, 4) else ROSE, 1.0 + 0.04 * j), (*N, -0.5))
    for r, y0, y1, c in ((6.5, DY, DY + 0.5, GILT), (6.5, DY + 0.5, 28.2, OCHRE), (6.5, 28.2, 30.0, WALL)): k.face('lit paint' if c == GILT else 'lit render', [cir(r, i, y0), cir(r, i + 1, y0), cir(r, i + 1, y1), cir(r, i, y1)], c, (*N, 0))
for i in range(12):                                                        # (a flat side a window)
    a0, a1 = 2 * math.pi * (i - 0.5) / 12, 2 * math.pi * (i + 0.5) / 12; p, q = (6.45 * math.cos(a0), 6.45 * math.sin(a0)), (6.45 * math.cos(a1), 6.45 * math.sin(a1)); a = 2 * math.pi * i / 12; l = line(p, q, (-math.cos(a), -math.sin(a))); h = window(k, l, l.L / 2, 1.25, 30.7, 34.0, 0.62, 0.5, 2, i, case=('lit paint', GILT), plain=i % 2 == 0, power=3.5)
    plate(k, l, box(0, 29.9, l.L, 37.0).difference(h), 'lit render', 0xeadbbf if i % 2 else 0xe6d0c4, 1.8)
for i in range(n):
    a = 2 * math.pi * (i + 0.5) / n; N = (-math.cos(a), -math.sin(a)); [k.face(pt, [cir(r0, i, y0), cir(r0, i + 1, y0), cir(r1, i + 1, y1), cir(r1, i, y1)], c, (*N, -0.4)) for r0, y0, r1, y1, c, pt in ((6.5, 36.9, 6.1, 37.2, GILT, 'lit paint'), (6.1, 37.2, 6.1, 40.6, BLUE, 'lit render'), (6.1, 40.6, 5.9, 40.9, GILT, 'lit paint'))]
    for j in range(6):
        b0, b1 = math.pi / 2 * j / 6, math.pi / 2 * (j + 1) / 6; F = [cir(5.95 * math.cos(b0), i, 40.9 + 5.8 * math.sin(b0)), cir(5.95 * math.cos(b0), i + 1, 40.9 + 5.8 * math.sin(b0)), cir(5.95 * math.cos(b1), i + 1, 40.9 + 5.8 * math.sin(b1)), cir(5.95 * math.cos(b1), i, 40.9 + 5.8 * math.sin(b1))]; c = 0xe9c677 if j == 5 else GILT if i % 4 == 0 else dim(DEEP, 1.05 if (i + j) % 2 else 0.95); k.face('lit render' if c not in (GILT, 0xe9c677) else 'lit paint', F if j < 5 else F[:3], c, (*N, -1 if j > 2 else -0.4))
for i in range(6): a = math.pi * i / 3; H.lamps.append((5.6 * math.cos(a), 5.6 * math.sin(a), 29.0, 6.0)); H.lamps.append((4.8 * math.cos(a), 4.8 * math.sin(a), 39.0, 4.0))

# ---------------------------------------------------------------- the icon screen before the apse, lustres, candle stands
S0 = -10.6; ic = line((S0, R), (S0, -R), (1, 0)); COLS = (DEEP, 0xb5525a, 0x5f8f7f, 0x8a6bab, 0xc98a4a)
ic.block(k, 'lit wood', 0, 2 * R, -0.5, 0, F0, F0 + 8.6, 0xe7d3a4, 'i'); [ic.block(k, 'lit paint', 0, 2 * R, 0, 0.16, F0 + y, F0 + y + 0.22, GILT, 'i') for y in (0.0, 1.1, 4.1, 6.2, 8.3)]
def icon(s, y, w, h, c, l=ic):
    """A painted panel on a wall, in a gilt frame: a pale halo over a cloak."""
    l.block(k, 'lit paint', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.1, y - 0.12, y + h + 0.12, GILT, 'i'); l.block(k, 'lit render', s - w / 2, s + w / 2, 0.1, 0.12, y, y + h, 0xf0d596, 'i'); r = w * 0.2; cy = y + h * 0.74
    k.face('lit paint', [l.P(s - w * 0.36, 0.13, y), l.P(s + w * 0.36, 0.13, y), l.P(s + w * 0.17, 0.13, y + h * 0.62), l.P(s - w * 0.17, 0.13, y + h * 0.62)], c, l.N)
    for q, z, o in ((r, 0xfff0c4, 0), (r * 0.5, 0xc99a78, 0.01)):
        for i in range(8): a, b = i * math.pi / 4, (i + 1) * math.pi / 4; k.face('lit paint', [l.P(s, 0.14 + o, cy), l.P(s + q * math.cos(a), 0.14 + o, cy + q * math.sin(a)), l.P(s + q * math.cos(b), 0.14 + o, cy + q * math.sin(b))], z, l.N)
for i, s in enumerate((1.0, 2.35, 4.1, 7.9, 9.65, 11.0)): icon(s, F0 + 1.45, 0.95, 2.3, COLS[i % 5]) if i not in (1, 4) else None
for i in range(9): icon(0.9 + 1.275 * i, F0 + 4.5, 0.82, 1.45, COLS[(i * 2 + 1) % 5]); icon(0.9 + 1.275 * i, F0 + 6.55, 0.75, 1.5, COLS[(i * 3) % 5])
for g in (1, -1):                                                          # (painted saints up the bare walls of the nave and the arms, a gilt line over them)
    l = line((12.7, R * g), (25.1, R * g), (0, -g)); [icon(l.at(u, R * g), F0 + 2.6, 1.7, 4.0, COLS[(i + (g > 0)) % 5], l) for i, u in enumerate((14.2, 17.0))]; l.block(k, 'lit paint', 0, l.L, 0, 0.12, SP - 0.35, SP - 0.05, GILT, 'i')
    for h in (1, -1): l = line((R * h, 10.7 * g), (R * h, 16.5 * g), (-h, 0)); [icon(l.at(R * h, v * g), F0 + 2.6, 1.5, 3.8, COLS[(i + h + 3) % 5], l) for i, v in enumerate((12.2, 14.9))]; l.block(k, 'lit paint', 0, l.L, 0, 0.12, SP - 0.35, SP - 0.05, GILT, 'i')
for v in (-3, 0, 3): H.lamps.append((-14.5, v, F0 + 10.5, 7.0))
for s, w, h in ((6.0, 1.7, 3.3), (2.45, 1.0, 2.7), (9.55, 1.0, 2.7)):       # (the royal doors and the deacons' ones)
    A = pts(s, w, F0, F0 + h - w / 2, w / 2, 6); [k.face('lit paint', [ic.P(A[0][0] + w / 2, 0.17, F0 + h / 2), ic.P(a[0], 0.17, a[1]), ic.P(b[0], 0.17, b[1])], 0xd9ad55, ic.N) for a, b in zip(A, A[1:] + A[:1])]; casing(k, ic.shifted(0.17), A, 0.16, 0.06, 'lit paint', dim(GILT, 1.1)); ic.block(k, 'lit paint', s - 0.03, s + 0.03, 0.17, 0.24, F0, F0 + h - 0.2, WOODD, 'i')
for i in range(5): s = 6 + (i - 2) * 1.5; h = 1.7 - 0.45 * abs(i - 2); k.face('lit paint', [ic.P(s - 0.75, 0.05, F0 + 8.5), ic.P(s + 0.75, 0.05, F0 + 8.5), ic.P(s, 0.05, F0 + 8.5 + h)], GILT, ic.N)
for a, b in (((-0.06, 0.06), (8.6, 11.5)), ((-0.45, 0.45), (10.7, 10.85))): ic.block(k, 'lit paint', 6 + a[0], 6 + a[1], 0.05, 0.12, F0 + b[0], F0 + b[1], GILT, 'i')
wall((S0 + 0.1, -R), (S0 + 0.1, R), (1, 0), F0 + 8)
for i in range(2): k.box('lit slabs', S0, S0 + 1.9 - 0.4 * i, -R, R, F0 + 0.12 * i, F0 + 0.12 * (i + 1), 0xe6d6c4, 'b')
wall((S0 + 1.95, -R), (S0 + 1.95, R), (1, 0), F0 + 1.2)
for v in (-3.4, 3.4): candle(k, S0 + 1.2, v, F0 + 0.24, 1.7)
chandelier(k, 0, 0, 15.4, 2.6, 40.0, 24, 20); chandelier(k, 0, 0, 16.8, 1.6, 40.0, 8, 12); chandelier(k, 0, 0, 18.0, 0.8, 40.0, 4, 8)
for u, v in ((12.6, 0), (20.6, 0), (0, 11.6), (0, -11.6)): chandelier(k, u, v, 14.6, 1.0, SP + R, 6, 8)
for u, v, y in ((29.2, 0, 13.9), (36.7, 0, 13.7)): chandelier(k, u, v, y, 0.5, y + 1.5, 2.4, 5)
for a in (-1, 1):
    for b in (-1, 1):                                                       # (an icon on its stand in each corner room, lights before it)
        u, v = a * 11.2, b * 9.4; k.box('lit wood', u - 0.5, u + 0.5, v - 0.4, v + 0.4, F0, F0 + 1.1, WOODD, 'b'); k.box('lit paint', u - 0.42, u + 0.42, v - b * 0.05 - 0.04, v - b * 0.05 + 0.04, F0 + 1.1, F0 + 2.3, GILT, 'b'); k.box('lit render', u - 0.34, u + 0.34, v - b * 0.1 - 0.02, v - b * 0.1 + 0.02, F0 + 1.18, F0 + 2.2, COLS[(a + 2 * b) % 5], ''); post(u, v, 0.55, 0.45, F0 + 2); candle(k, u - a * 1.2, v, F0, 1.4); H.lamps.append((u - a * 1.5, v - b, F0 + 2.6, 2.5))
done(power=1.6)
