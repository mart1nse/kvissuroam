"""Riga Cathedral from inside: in by the west door under the tower or by the porch on the square, and through. Its plan is the real one as far as it is written down
(medievalheritage.eu): the tower's room with a chapel on each side of it, a nave of four square bays between two aisles, chapels along both, a transept with a shallow apse
in each arm, the chancel and its round end; ribbed vaults on massive pillars. How it looks is after some thirty open photographs of it (Wikimedia Commons): white walls marked out as
big blocks, brick ribs, grey panels round the pillars' feet, brown benches with cleft ends, the red runner, the blue green organ over its two galleries, the carved pulpit with its stair
and the angel on its roof, family arms on the pillars, small clear panes in coloured borders, the three painted windows over the dark altar, the choir's stalls, the font.
The windows stand where doms.py has them on the fronts. Vault heights, how many benches stand and where each thing is to the metre are by eye. The west door is 3.4 m wide where the real one is some 2.6.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/domsin.py"""
from inside import *

parts.hold(0.4)
F0, VN, VS = 4.9, -4.85, 5.35; PALE, WARM, RIB, MOULD = 0xf6f2e8, 0xf4eee0, 0xa5523c, 0xe6dfd0; BLOCKS = ('blocks', 2.4)
PANEL, PANELD, PEW, TEAL, TEALD, OAKG, RUNNER = 0xa8a08a, 0x8f8872, 0x8f6040, 0x3f7470, 0x2a5050, 0xb48b4e, 0x8f2c38
ring_ = lambda u, v, ru, rv, n, a=90: [(u + ru * math.cos(math.radians(q)), v + rv * math.sin(math.radians(q))) for q in [-a + 2 * a * i / n for i in range(n + 1)]]
IN = [(-5.2, -17.5), (8.6, -17.5), (8.6, -18.2), (62.4, -18.2), (62.4, -14.3), *ring_(63.2, -12.1, 1.1, 2.0, 3, 80), (62.4, -9.9), (62.4, -5.5), (76.0, -5.5), (76.0, -3.7), *ring_(76.6, 0.55, 3.9, 4.0, 7), (76.0, 4.8), (76.0, 6.6), (61.8, 6.6), (61.8, 12.4), *ring_(62.5, 14.2, 1.1, 1.7, 3, 80), (61.8, 16.0), (61.8, 18.4), (47.8, 18.4), (47.8, 21.7), (8.6, 21.7), (8.6, 18.5), (-5.2, 18.5)]
start('doms', (341.5, 268.4), 10.8, IN, F0, 23.0, 17.0)
k = kit('in'); PU = [7.7, 18.1, 28.6, 39.0, 49.5]; DN = [8.6, 18.1, 23.2, 27.4, 32.5, 38.4, 44.0, 49.5]; DS = [8.6, 14.4, 19.0, 23.9, 28.9, 33.9, 38.8, 43.7, 49.5]
print('ground inside', [round(land(u, v), 2) for u, v in ((-4, 0), (20, 0), (40, 0), (60, 0), (72, 0), (14, -15), (30, 18), (14, -23), (-9, 0))])

west = way('west', (-5.2, 0), 3.4, 1.5, 3.0, head=3.3, part='lit slabs', col=STONE, seen=0.3)
north = way('north', (14.6, -18.2), 3.4, 3.4, 3.0, spring=2.2, rise=2.1, part='lit slabs', col=STONE, seen=2.7)
W1 = [(u, -18.2, 2.5, 8.0, 14.2, dict(rise=1.7)) for u in (46.4, 41.5, 35.3, 29.8)] + [(25.1, -18.2, 1.5, 8.4, 13.6, dict(lights=2)), (57.9, -18.2, 1.5, 9.4, 16.9, dict(rise=0.75, lights=2)), (54.9, -18.2, 1.5, 9.4, 16.9, dict(rise=0.75, lights=2)), (-5.2, -12.4, 2.1, 8.9, 14.8, dict(lights=2)), (-5.2, 12.4, 2.5, 9.3, 15.6)]
W1 += [(u, -17.5, 1.7, 9.9, 14.8, dict(lights=2)) for u in (-0.5, 1.8)] + [(u, 18.5, 1.7, 9.9, 14.8, dict(lights=2)) for u in (-0.5, 1.8)] + [(u, 21.7, w, 7.4, 13.7, dict(rise=1.35, lights=n)) for u, w, n in ((16.65, 1.95, 2), (21.6, 2.5, 3), (26.05, 2.5, 3), (31.65, 2.5, 3), (36.05, 2.5, 3), (41.5, 2.5, 3), (45.9, 2.5, 3))]
W1 += [(u, v, 1.5, 12.0, 16.4, dict(rise=0.75, lights=2)) for u in (66.8, 70.3) for v in (-5.5, 6.6)] + [(61.8, 9.8, 1.4, 11.0, 15.8, dict(rise=0.7, lights=2)), (64.3, -12.1, 1.1, 8.6, 11.8, dict(rise=0.55, lights=1)), (63.6, 14.2, 0.95, 8.0, 10.8, dict(rise=0.48, lights=1))]
W1 = [(*w[:5], dict(w[5] if len(w) > 5 else {}, glass='quarry', tone=0.94)) for w in W1]
for l in H.G:                                                               # (the great apse: three painted windows)
    m = l.p(l.L / 2)
    if m[0] > 76.5 and (i := round((math.degrees(math.atan2(m[1] - 0.55, m[0] - 76.6)) + 77.14) / 25.71)) % 2: W1.append((*m, 1.25, 8.6, 13.2, dict(rise=0.62, lights=1, glass=f'pane{i // 2}', case=('lit render', MOULD), tone=1.0)))
top = lambda l: 23.0 if l.p(l.L / 2)[0] > 47 else 20.0 if max(l.p(0)[0], l.p(l.L)[0]) > 50 else 17.2
walls_(k, W1, top, BLOCKS, 0xffffff, base=(0.5, 'lit render', STONE), holes=[((-5.2, 0), west), ((14.6, -18.2), north)])
artfloor(k, H.poly.difference(box(63.0, -9, 99, 9)), F0, 'blocks', 3.4, 0xcdc3b2, lift=1.2); artfloor(k, H.poly.intersection(box(63.0, -9, 99, 9)), F0, 'parquet', 1.9, 0xa8603f)

def pillar(u, v, h, y1, arm=None, low=2.3, corners=True):
    """A white pillar marked out in blocks, square or a cross, grey panels round its foot, slim shafts in its corners, a moulded string at its head."""
    for hu, hv in (((h, arm), (arm, h)) if arm else ((h, h),)):
        for l in (line((u - hu, v - hv), (u + hu, v - hv), (0, -1)), line((u - hu, v + hv), (u + hu, v + hv), (0, 1)), line((u - hu, v - hv), (u - hu, v + hv), (-1, 0)), line((u + hu, v - hv), (u + hu, v + hv), (1, 0))):
            plate(k, l, box(0, F0 + low, l.L, y1), BLOCKS, 0xffffff); l.block(k, 'lit wood' if low > 1 else 'lit render', -0.08, l.L + 0.08, -0.08, 0.08, F0, F0 + low, PANEL if low > 1 else STONE, 'itb')
            if low > 1:
                l.block(k, 'lit wood', -0.16, l.L + 0.16, -0.08, 0.16, F0 + low - 0.12, F0 + low + 0.04, PANELD, 'i'); n = max(1, round(l.L / 1.1)); [l.sheet(k, 'lit wood', l.L * i / n + 0.14, l.L * (i + 1) / n - 0.14, F0 + 0.35, F0 + low - 0.35, PANELD, 0.09) for i in range(n)]
        k.box('lit render', u - hu - 0.12, u + hu + 0.12, v - hv - 0.12, v + hv + 0.12, y1 - 0.34, y1 - 0.1, MOULD, '')
    if arm and corners: [k.lathe('lit render', u + a * (arm + 0.16), v + b * (arm + 0.16), [(0.19, F0 + low), (0.19, y1 / 2 + 4), (0.19, y1)], PALE, 5, cap=False) for a in (-1, 1) for b in (-1, 1)]
    post(u, v, h + 0.05, h + 0.05, y1)

# the nave's walls on their four arches, a pale frieze over them; the chapels' own arches
for v, n in ((VS, (0, -1)), (VN, (0, 1))):
    l = line((-5.2, v), (49.5, v), n); arcade_(k, l, 1.45, [u + 5.2 for u in PU], 1.0, F0, 10.2, 5.6, 21.9, BLOCKS, 0xffffff, edge=('lit render', MOULD), both_=17.0, y0=10.4)
    for u in PU[1:-1]:                                                      # (a brick shaft on a gilt bracket carries the vault's rib)
        e = -math.copysign(1, v); pillar(u, v - e * 0.72, 1.25, 10.6, 0.68); k.box('lit brick', u - 0.3, u + 0.3, *sorted((v, v + e * 0.3)), 11.6, 15.4, RIB, 'b'); k.lathe('lit paint', u, v + e * 0.12, [(0.05, 10.75), (0.2, 11.0), (0.36, 11.45), (0.4, 11.62)], 0xb8924a, 8, cap=False)
for i, (a, b) in enumerate(zip(PU, PU[1:])): vault(k, a, b, VN, VS, 14.8, 7.0, PALE, RIB, n=5, sides_='we' if i == 0 else 'e')
for u in PU[1:-1]: [k.box('lit render', u - 0.09, u + 0.09, VN + 0.25 + 1.94 * i, VN + 2.19 + 1.94 * i, 15.5, 15.72, PALE, 'lr') for i in range(5)]          # (the white ties across the nave)
for v, D, n in ((-12.4, DN, (0, 1)), (13.0, DS, (0, -1))):
    l = line((-5.2, v), (49.5, v), n); arcade_(k, l, 0.9, [d + 5.2 for d in D], 0.5, F0, 9.4, 3.2, 17.0, BLOCKS, 0xffffff, edge=('lit render', MOULD), y0=9.6)
    for u in D[1:-1]: pillar(u, v + math.copysign(0.45, v), 0.55, 9.7, low=0.9)
    w = (-18.2, -13.3) if v < 0 else (13.9, 21.7)
    for a, b in zip(D, [*D[1:-1], 49.1]): vault(k, a, b, *w, 10.4, 5.4 if v < 0 else 5.6, PALE, RIB, w=0.24, n=3, h=2.45)
for v0, v1 in ((-12.4, VN - 1.45), (VS + 1.45, 13.0)):
    for a, b in zip(PU, PU[1:]): vault(k, a, b, v0, v1, 10.4, 5.8, PALE, RIB, sides_='e' if a > 8 else 'we')
# the tower's room, the organ over the way out of it, a chapel on each side
for e, v0, v1 in ((-1, -6.7, VN), (1, VS, 7.2)):
    [plate(k, line((-5.2, v), (7.0, v), (0, n)), box(0, F0, 12.2, 17.2), BLOCKS, 0xffffff) for v, n in ((v0, -1), (v1, 1))]; post(0.9, (v0 + v1) / 2, 6.1, (v1 - v0) / 2, 17)
    pillar(7.7, (v0 + v1) / 2, 1.0, 14.8)
l = line((8.4, VN), (8.4, VS), (1, 0)); P = pts(l.L / 2, 7.2, F0, 7.4, 2.9, 5); R = box(0, F0, l.L, 22.0).difference(Polygon(P)); plate(k, l, R.intersection(box(-9, 10.4, 99, 99)), BLOCKS, 0xffffff); plate(k, l, R.intersection(box(-9, 0, 99, 10.4)), 'lit wood', 0xa67c4c, 1.6); plate(k, line((7.0, VN), (7.0, VS), (-1, 0)), R.intersection(box(-9, 0, 99, 15)), BLOCKS, 0xffffff); reveal(k, l, P, 0, -1.4, 'lit wood', 0x8d6640); casing(k, l, P, 0.34, 0.1, 'lit wood', 0x7a5434)
for s in (1.0, l.L - 1.0): l.block(k, 'lit wood', s - 0.42, s + 0.42, 0, 0.07, F0 + 0.5, F0 + 2.6, 0x8d6640, 'i'); l.block(k, 'lit wood', s - 0.42, s + 0.42, 0, 0.07, F0 + 2.9, F0 + 5.0, 0x8d6640, 'i'); H.lamps.append((*l.p(s, 0.6), 8.9, 0.8)); k.lathe('lamp', *l.p(s, 0.25), [(0.03, 8.0), (0.14, 8.2), (0.1, 8.45)], 0xffe2a8, 7)
for v in (-4.2, 4.7): post(7.7, v, 0.7, 0.85, 12)
vault(k, -5.2, 7.0, VN, VS, 7.9, 4.6, PALE, RIB, sides_='we')
for v0, v1 in ((-17.5, -6.7), (7.2, 18.5)):
    vault(k, -5.2, 7.0, v0, v1, 10.2, 5.8, PALE, RIB, sides_='we'); l = line((8.6, v0), (8.6, v1), (1, 0)); P = pts(l.L / 2, 7.6, F0, 6.6, 2.9, 5); R = box(0, F0, l.L, 17.2).difference(Polygon(P)); plate(k, l, R, BLOCKS, 0xffffff); plate(k, line((7.0, v0), (7.0, v1), (-1, 0)), R, BLOCKS, 0xffffff); reveal(k, l, P, 0, -1.6, 'lit render', PALE); casing(k, l, P, 0.3, 0.06, 'lit render', MOULD)
    for v in (v0, v1): e = (l.L - 7.6) / 4; post(7.8, v + (e if v == v0 else -e), 0.8, e, 16)

def great_organ(l, s, B0, B1):
    """The great organ of 1884 in its case of 1601: two galleries with painted fronts (B0, B1 their floors), a small organ hung on the upper one, five round towers of pipes under crowns, blue green and gilt."""
    a, b = 0.12, l.L - 0.12; flip = lambda P: P if l.r else P[::-1]
    l.block(k, 'lit boards', a, b, 0, 2.9, B0 - 0.35, B0, 0xa67c4c, 'i'); artband(k, l, a, b, B0 - 0.3, B0 + 1.05, 'gallery', 2.95); l.block(k, 'lit wood', a, b, 2.72, 3.0, B0 + 1.05, B0 + 1.14, TEALD, ''); l.sheet(k, 'lit wood', a, b, B0, B1 - 0.4, 0x4a3426, 0.05)
    for i in range(7): x = a + 0.5 + (b - a - 1.0) * i / 6; l.block(k, 'lit wood', x - 0.09, x + 0.09, 0.05, 2.85, B0 - 0.55, B0 - 0.35, 0x8d6640, 'i'); k.lathe('lit wood', *l.p(x, 2.6), [(0.09, B0 + 1.1), (0.07, B1 - 0.9), (0.14, B1 - 0.6)], TEAL, 6, cap=False)
    m = 10; arc = [(a + (b - a) * i / m, 3.0 + 1.25 * math.sin(math.pi * i / m) ** 0.8) for i in range(m + 1)]; E = lambda y, d=0.0, q=1.0: flip([l.P(x, (o + d) * q, y) for x, o in arc])
    artstrip(k, 'gallery', E(B1), E(B1 + 1.05), l.N); artstrip(k, 'egg', E(B1 - 0.3, -0.15), E(B1, 0.03), (l.n[0], l.n[1], -0.4)); artstrip(k, 'egg', E(B1 + 1.05, 0.05), E(B1 + 1.2, 0.05), l.N)
    for (x0, o0), (x1, o1) in zip(arc, arc[1:]): k.face('lit wood', [l.P(x0, 0, B1 - 0.85), l.P(x1, 0, B1 - 0.85), l.P(x1, o1 - 0.15, B1 - 0.3), l.P(x0, o0 - 0.15, B1 - 0.3)], TEAL, (l.n[0] * 0.4, l.n[1] * 0.4, -1)); k.face('lit wood', [l.P(x0, 0, B1), l.P(x1, 0, B1), l.P(x1, o1, B1), l.P(x0, o0, B1)], 0x4a3426, (0, 0, 1)); k.face('lit wood', [l.P(x0, o0 - 0.12, B1), l.P(x1, o1 - 0.12, B1), l.P(x1, o1 - 0.12, B1 + 1.2), l.P(x0, o0 - 0.12, B1 + 1.2)], TEALD, l.I)
    def case(s, w, y0, H_, o0, o1, fat, tw=1.15, fw=0.85):
        """A case: round towers as high as H_ says (from its foot, left to right), flat fields between them in two rows, crowns over all."""
        n = 2 * len(H_) - 1; W = w / (len(H_) * tw + (len(H_) - 1) * fw); x = s - w / 2; l.block(k, 'lit wood', s - w / 2, s + w / 2, 0.1, o1, y0, y0 + 0.75, TEAL, 'ib'); artband(k, l, s - w / 2, s + w / 2, y0 + 0.08, y0 + 0.66, 'egg', o1 + 0.02)
        for i in range(n):
            t = i % 2 == 0; q = W * (tw if t else fw); c = x + q / 2; hi = H_[i // 2] if t else min(H_[i // 2], H_[i // 2 + 1]) * 0.8; y = y0 + 0.75; rows = [(y, y0 + hi)] if t else [(y, y + (hi - 0.75) * 0.46), (y + (hi - 0.75) * 0.54, y0 + hi)]; l.sheet(k, 'lit wood', x, x + q, y, y0 + hi, 0x2b2a28, o0)
            for r_, (ya, yb) in enumerate(rows):
                m = 7 if t else 5
                for j in range(m):
                    z = (j - (m - 1) / 2) / ((m - 1) / 2); o = o1 - 0.12 + (fat * math.sqrt(max(0, 1 - (z * 0.92) ** 2)) if t else -0.12); r = q / m * 0.45; p = l.p(c + z * q * 0.4, o); tip = ya + (yb - ya) * ((0.84 + 0.13 * (1 - abs(z))) if t else (0.78 + 0.18 * abs(z)))
                    k.lathe('lit metal', *p, [(0.05, ya), (r, ya + 0.35), (r, tip)], 0xc3cbd3, 6, cap=False); l.block(k, 'lit paint', c + z * q * 0.4 - r * 0.7, c + z * q * 0.4 + r * 0.7, o + r * 0.7, o + r + 0.02, ya + 0.36, ya + 0.48, GILT, 'i')
                if not t: l.block(k, 'lit paint', x, x + q, o0, o1 + 0.04, yb - 0.3 if r_ else yb, yb + 0.02 if r_ else ya + (hi - 0.75) * 0.54, 0xc79a40, 'i'); artband(k, l, x, x + q, (yb - 0.32) if r_ else yb - 0.06, yb + 0.22 if r_ else yb + (hi - 0.75) * 0.1, 'stucco', o1 + 0.07, col=0xe2a94a)
            for z in (x, x + q): l.block(k, 'lit wood', z - 0.07, z + 0.07, o0, o1 + (0.1 if t else 0), y, y0 + hi + 0.05, TEAL, 'ib'); l.sheet(k, 'lit paint', z - 0.025, z + 0.025, y + 0.1, y0 + hi, GILT, o1 + (0.11 if t else 0.01))
            if t:                                                           # (a tower's round foot and head, its crown)
                P_ = lambda r, y_: flip([l.P(c + r * math.cos(math.pi * (1 - g / 6)), o1 - 0.1 + fat * r / (q / 2) * math.sin(math.pi * g / 6), y_) for g in range(7)]); Nf = lambda c_: (c_[0] - l.P(c, o1 - 0.1, 0)[0], c_[1] - l.P(c, o1 - 0.1, 0)[1], 0.1); R = q / 2 + 0.1; Y = y0 + hi
                artstrip(k, 'egg', P_(R, y - 0.12), P_(R, y + 0.12), Nf); artstrip(k, 'stucco', P_(R, Y - 0.42), P_(R, Y - 0.02), Nf, col=0xe2a94a); artstrip(k, 'egg', P_(R + 0.12, Y - 0.02), P_(R + 0.12, Y + 0.2), Nf); top_ = P_(R + 0.12, Y + 0.2); [k.face('lit wood', [l.P(c, o1 - 0.1, Y + 0.2), u_, v_], TEAL, (0, 0, 1)) for u_, v_ in zip(top_, top_[1:])]; low_ = P_(R, y - 0.12); [k.face('lit wood', [l.P(c, o1 - 0.1, y - 0.6), u_, v_], TEAL, (l.n[0], l.n[1], -1)) for u_, v_ in zip(low_, low_[1:])]
                e = min(1.0, q / 1.3); k.lathe('lit wood', *l.p(c, o1), [(R * 0.7, Y + 0.2), (R * 0.72, Y + 0.45 * e), (R * 0.3, Y + 0.85 * e), (R * 0.22, Y + 1.0 * e)], TEAL, 8, cap=False); k.lathe('lit paint', *l.p(c, o1), [(R * 0.34, Y + 1.0 * e), (R * 0.12, Y + 1.12 * e), (R * 0.26, Y + 1.32 * e), (0.02, Y + 1.8 * e)], GILT, 7, cap=False)
            x += q
    case(s, 9.2, B1 + 0.5, (3.7, 5.3, 6.6, 5.3, 3.7), 0.6, 1.5, 0.75); case(s, 3.5, B1 + 0.55, (2.0, 3.0, 2.0), 3.7, 4.35, 0.42)
    for x in (1.2, 3.4, 6.8, 9.0): H.lamps.append((*l.p(x, 5.4), B1 + 2.4, 1.0))
great_organ(line((8.4, VN), (8.4, VS), (1, 0)), 5.1, 10.75, 13.1)

# the crossing, the two arms of the transept, the chancel and its round end
for u in (49.5, 62.7):
    for v, e in ((VN - 0.72, -1), (VS + 0.72, 1)): pillar(u, v, 1.35, 14.8, 0.75)
vault(k, 49.5, 62.7, VN, VS, 14.6, 7.4, PALE, RIB, n=5, sides_='we')
for v0, v1, s in ((-18.2, VN - 1.45, 's'), (VS + 1.45, 18.4, 'n')): vault(k, 49.5, 62.4 if v0 < 0 else 61.8, v0, v1, 12.6, 6.8, PALE, RIB, sides_='wens')
for v0, v1, w, n in ((-18.2, VN - 1.45, (49.5, 1), 1), (VS + 1.45, 18.4, (49.5, 1), 1)):      # (from the aisles and chapels into the arms: two arches in one wall)
    l = line((49.9, v0), (49.9, v1), (1, 0)); mid = (-12.85 if v0 < 0 else 13.45) - v0; P = [pts(mid / 2, min(4.6, mid - 0.9), F0, 9.2, 3.0, 4), pts((mid + l.L) / 2, min(5.0, l.L - mid - 1.2), F0, 9.8, 3.6, 4)]
    R = box(0, F0, l.L, 20.0).difference(unary_union([Polygon(p) for p in P])); plate(k, l, R, BLOCKS, 0xffffff); plate(k, line((49.1, v0), (49.1, v1), (-1, 0)), R.intersection(box(-9, 0, 99, 17)), BLOCKS, 0xffffff)
    e = [0, *[q[i][0] for q in P for i in (0, -1)], l.L]; [post(49.5, v0 + (a + b) / 2, 0.42, (b - a) / 2, 16) for a, b in zip(e[::2], e[1::2]) if b - a > 0.05]; [(reveal(k, l, p, 0, -0.8, 'lit render', PALE), casing(k, l, p, 0.28, 0.06, 'lit render', MOULD)) for p in P]
for u, v, s, r, P in ((62.4, -12.1, 12.3, 1.7, [(62.4, -9.9), (63.4, -10.1), (64.2, -11.2), (64.2, -13.0), (63.4, -14.1), (62.4, -14.3)]), (61.8, 14.2, 11.2, 1.5, [(61.8, 12.4), (62.7, 12.5), (63.5, 13.4), (63.5, 15.0), (62.7, 15.9), (61.8, 16.0)])):      # (a small apse in either arm's east wall, under a half dome of its own)
    a, b = P[0][1], P[-1][1]; fan(k, P, (u, v), s, r, PALE, PALE, w=0.1, boss=False); l = line((u, a), (u, b), (-1, 0)); A = [(l.at(u, v + (b - a) / 2 * i / 5), s + arc_(abs(i) / 5, r, 4.0)) for i in range(-5, 6)]
    plate(k, l, Polygon([*A, (A[-1][0], 20.0), (A[0][0], 20.0)]), BLOCKS, 0xffffff); casing(k, l, A if A[0][0] < A[-1][0] else A[::-1], 0.24, 0.06, 'lit render', MOULD)
for v, n, h, u in ((VN, 1, 5.95, 62.4), (VS, -1, 5.8, 61.8)): over(k, line((49.5, v), (62.7, v), (0, n)), 6.6, 12.6, 6.8, h, 22.2, PALE); w = v - 1.45 * n; l = line((49.5, w), (62.7, w), (0, n)); between(k, l, (-0.1, l.L + 0.1, 12.6, 7.1, h), tuple(sorted((l.at(49.5, w), l.at(u, w)))) + (12.6, 6.8, h), 'lit render', PALE)
over(k, line((62.7, VN), (62.7, VS), (-1, 0)), 6.05, 11.6, 6.6, 6.05, 22.2, PALE)
l = line((62.7, VN), (62.7, VS), (-1, 0)); C_ = lambda r, x, y: l.P(5.1 + (x if l.r else -x) * r, 0.05, 20.0 + y * r)       # (the round window high over the chancel's arch)
m = len(k.f); artdisc(k, 'round', lambda x, y: C_(1.0, x, y), l.N, 20); GLOW += [(f, [(1.0,) * 3 for p in f.p]) for f in k.f[m:]]
for i in range(20): a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20; k.face('lit brick', [C_(1.0, math.cos(a), math.sin(a)), C_(1.3, math.cos(a), math.sin(a)), C_(1.3, math.cos(b), math.sin(b)), C_(1.0, math.cos(b), math.sin(b))], RIB, l.N)
vault(k, 62.7, 76.0, -5.5, 6.6, 11.6, 6.6, PALE, RIB, n=5, sides_='we')
A = ring_(76.6, 0.55, 3.9, 4.0, 7); fan(k, A, (76.2, 0.55), 13.4, 2.6, PALE, PALE, w=0.12)
l = line((76.0, -5.5), (76.0, 6.6), (-1, 0)); P = pts(6.05, 7.6, F0, 12.4, 3.8, 6); plate(k, l, box(0, F0, l.L, 18.4).difference(Polygon(P)), BLOCKS, 0xffffff, 2.0, 0.04); casing(k, l, P, 0.4, 0.12, 'lit render', MOULD); casing(k, l, P, 0.2, 0.2, 'lit render', PALE)
E = [(6.05 + 4.0 * q / 5, 13.3 + arc_(abs(q) / 5, 2.6, 4.0)) for q in range(-5, 6)]; plate(k, line((76.12, -5.5), (76.12, 6.6), (-1, 0)), Polygon([*E, (10.05, 17.0), (2.05, 17.0)]).intersection(Polygon(P).buffer(0.3)), 'lit render', PALE)      # (over the half dome's open end, up to the arch before it)
for q in range(10): e = [(76.3 + 0.08 * abs(j - 5), E[j][0] - 5.5, E[j][1]) for j in (q, q + 1)]; k.face('lit render', [(76.12, e[0][1], e[0][2]), (76.12, e[1][1], e[1][2]), (e[1][0], e[1][1], e[1][2] + 0.15), (e[0][0], e[0][1], e[0][2] + 0.15)], PALE, (0, 0, -1.0))      # (and from that wall's foot back to the dome's edge, or one looks up between them)

# what stands in it: benches of brown wood, each end two boards with a slot between them, on both sides of the red runner
def bench_(u, v0, v1):
    k.box('lit wood', u - 0.3, u - 0.24, v0, v1, F0 + 0.12, F0 + 0.98, PEW, 'b'); k.box('lit wood', u - 0.2, u + 0.22, v0, v1, F0 + 0.42, F0 + 0.47, dim(PEW, 1.12), 'b')
    for v in (v0, v1 - 0.07):
        for a, b in ((-0.36, -0.12), (0.04, 0.28)): k.box('lit wood', u + a, u + b, v, v + 0.07, F0, F0 + 1.16, dim(PEW, 1.35), 'b')
        k.box('lit wood', u - 0.12, u + 0.04, v, v + 0.07, F0 + 0.5, F0 + 0.72, dim(PEW, 1.2), '')
def benches(a, b, v0, v1): n = round((b - a) / 0.98); [bench_(a + (b - a) * i / n, v0, v1) for i in range(n + 1)]; post((a + b) / 2, (v0 + v1) / 2, (b - a) / 2 + 0.38, (v1 - v0) / 2 + 0.05, F0 + 1.2)
for a, b in ((20.4, 26.4), (30.8, 37.0), (41.2, 46.8)): benches(a, b, -4.3, -1.75); benches(a, b, 2.25, 4.8)
tiles(k, 'lit render', box(12.5, -0.95, 63.0, 1.45), F0 + 0.02, 1.6, lambda i, j: dim(RUNNER, 0.94 + 0.12 * rnd.random()), 1)

# the altar on its round steps under the painted windows, a low screen beside it, stalls along the choir, a founder's tomb in white stone
AU, AV = 75.0, 0.55
for i in range(3): r = 2.9 - 0.5 * i; k.lathe('lit render', AU, AV, [(r, F0 + 0.17 * i), (r, F0 + 0.17 * (i + 1))], dim(RUNNER, 0.8), 22, cap=False); k.lathe('lit render', AU, AV, [(r, F0 + 0.17 * (i + 1)), (r - 0.52 if i < 2 else 0.02, F0 + 0.17 * (i + 1) + 0.001)], RUNNER, 22, cap=False)
Y = F0 + 0.51; l = line((AU, AV - 2.6), (AU, AV + 2.6), (-1, 0)); c = 2.6; l.block(k, 'lit wood', c - 1.35, c + 1.35, 0.1, 0.95, Y, Y + 1.02, 0x3f2a20, 'b'); l.block(k, 'lit paint', c - 1.45, c + 1.45, 0.05, 1.02, Y + 1.02, Y + 1.1, 0xf6f1e6, ''); l.block(k, 'lit paint', c - 1.4, c + 1.4, 0.95, 1.0, Y + 0.78, Y + 1.03, 0x2f7a6a, 'i'); [l.block(k, 'lit paint', c + x - 0.05, c + x + 0.05, 0.95, 0.98, Y + 0.1, Y + 0.7, GILT, 'i') for x in (-1.1, -0.45, 0.45, 1.1)]
G_ = [(0, 0), (1, 0), (1, 0.5), (0.923, 0.62), (0.846, 0.5), (0.788, 0.5), (0.788, 0.62), (0.673, 0.77), (0.5, 0.98), (0.327, 0.77), (0.212, 0.62), (0.212, 0.5), (0.154, 0.5), (0.077, 0.62), (0, 0.5)]; W_ = 2.7
for t in convexes(Polygon(G_)):
    for e in range(1, len(t) - 1): z = [t[0], t[e], t[e + 1]]; at_ = {l.P(c + (x - 0.5) * W_ * (1 if l.r else -1), -0.1, Y + 0.6 + y * W_): (x, y) for x, y in z}; artpoly(k, 'retable', list(at_), lambda p: at_[tuple(p)], l.N)
l.block(k, 'lit wood', c - 1.35, c + 1.35, -0.3, -0.11, Y, Y + 0.6 + W_ * 0.5, 0x3f2a20, 'b'); post(AU, AV, 2.9, 2.9, F0 + 1.6)
for x in (-1.15, -0.8, 0.8, 1.15): candle(k, *l.p(c + x, 0.4), Y + 1.1, 0.5)
k.box('lit paint', AU - 0.45, AU - 0.4, AV - 0.05, AV + 0.05, Y + 1.1, Y + 2.1, GILT, 'b'); k.box('lit paint', AU - 0.45, AU - 0.4, AV - 0.32, AV + 0.32, Y + 1.65, Y + 1.75, GILT, '')
for v in (-1, 1):                                                           # (flowers on iron stands, brackets with lamps)
    k.lathe('lit metal', AU - 1.9, AV + v * 3.3, [(0.3, F0), (0.05, F0 + 0.1), (0.05, F0 + 1.0), (0.24, F0 + 1.15), (0.2, F0 + 1.3)], 0x2b2b2e, 7, cap=False); k.lathe('lit render', AU - 1.9, AV + v * 3.3, [(0.1, F0 + 1.3), (0.42, F0 + 1.55), (0.36, F0 + 1.85), (0.05, F0 + 2.0)], 0xf3f0e4, 7, cap=False)
for v, n, u1 in ((-5.5, 1, 74.6), (6.6, -1, 73.4)):                                           # (the choir's stalls: a high panelled back with a carved crest, a row of seats)
    l = line((64.9, v), (u1, v), (0, n)); l.block(k, 'lit wood', 0, l.L, 0, 0.16, F0, F0 + 2.75, 0x4a3022, 'ib'); m = round(l.L / 0.86); artband(k, l, 0, l.L, F0 + 2.55, F0 + 3.0, 'carve', 0.3); l.block(k, 'lit wood', 0, l.L, 0, 0.29, F0 + 2.55, F0 + 3.02, 0x3f2a20, 'io'); l.block(k, 'lit wood', 0, l.L, 0.16, 0.72, F0 + 0.4, F0 + 0.52, 0x6b4630, 'i'); l.block(k, 'lit wood', 0, l.L, 0.95, 1.08, F0, F0 + 0.95, 0x4a3022, 'b')
    for i in range(m + 1): x = l.L * i / m; l.block(k, 'lit wood', x - 0.05, x + 0.05, 0.16, 0.8, F0, F0 + 1.05, 0x5a3a28, 'ib'); i < m and l.sheet(k, 'lit wood', x + 0.13, x + l.L / m - 0.13, F0 + 1.2, F0 + 2.4, 0x6b4630, 0.17)
    post(*l.p(l.L / 2, 0.55), l.L / 2, 0.55, F0 + 2.8)
l = line((62.7, -5.5), (76.0, -5.5), (0, 1)); s = 4.6; P = pts(s, 2.4, F0 + 3.1, F0 + 4.6, 1.5); l.sheet(k, 'lit render', s - 1.2, s + 1.2, F0 + 3.1, F0 + 5.2, 0xcfc6b8, 0.04); casing(k, l, P, 0.3, 0.25, 'lit render', 0xe9e4d8); plate(k, l, Polygon([(s - 1.6, F0 + 5.6), (s + 1.6, F0 + 5.6), (s, F0 + 8.2)]).difference(Polygon(P).buffer(0.2)), 'lit render', 0xe9e4d8, 1.5, 0.2)
for x in (-1.5, 1.5): l.block(k, 'lit render', s + x - 0.16, s + x + 0.16, 0, 0.32, F0 + 3.1, F0 + 6.6, 0xe9e4d8, 'i'); k.lathe('lit render', *l.p(s + x, 0.16), [(0.22, F0 + 6.6), (0.02, F0 + 7.6)], 0xe9e4d8, 4, cap=False)

# the pulpit of 1641 on the north pillar nearest the crossing: apostles in niches, a stair with the same, a roof of two rounds with an angel blowing a trumpet
def pulpit(u, v, e):
    """e: which way the nave lies (v); its stair comes down along the arcade behind it to the east."""
    n = 8; O = lambda r, y, a0=0, a1=n: [(u + r * math.cos(math.pi * 2 * (i + 0.5) / n), v + e * r * math.sin(math.pi * 2 * (i + 0.5) / n), y) for i in (range(a0, a1 + 1) if e > 0 else range(a1, a0 - 1, -1))]; Nf = lambda c: (c[0] - u, c[1] - v, 0); f = F0 + 2.1
    rnd_ = lambda name, r0, y0, r1, y1, **q: artstrip(k, name, O(r0, y0), O(r1, y1), Nf, **{'step': 9.0, **q})
    rnd_('niches', 1.25, f, 1.25, f + 1.6, width=1.9); rnd_('egg', 1.36, f + 1.6, 1.36, f + 1.76); rnd_('egg', 1.36, f - 0.16, 1.36, f); T = O(1.36, f + 1.76); [k.face('lit wood', [(u, v, f + 0.9), a, b], 0x6a4f2c, (0, 0, 1)) for a, b in zip(T, T[1:])]
    k.lathe('lit wood', u, v, [(0.1, f - 1.5), (0.3, f - 1.35), (0.18, f - 1.15), (0.7, f - 0.75), (1.0, f - 0.45), (1.42, f - 0.16)], OAKG, 8, cap=False); [k.lathe('lit paint', *p[:2], [(0.02, f - 0.75), (0.14, f - 0.5), (0.05, f - 0.16)], GILT, 5, cap=False) for p in O(1.25, 0)[:-1]]
    g = F0 + 5.7; rnd_('carve', 1.95, g, 1.95, g + 0.46, col=0xe0b070); rnd_('egg', 2.06, g + 0.46, 2.06, g + 0.6); D = O(1.95, g); [k.face('lit wood', [(u, v, g + 0.12), a, b], 0x8a6a3c, (0, 0, -1)) for a, b in zip(D, D[1:])]; T = O(2.06, g + 0.6); [k.face('lit wood', [(u, v, g + 0.9), a, b], OAKG, (0, 0, 1)) for a, b in zip(T, T[1:])]; k.lathe('lamp', u, v, [(0.3, g + 0.02), (0.05, g - 0.12)], 0xffe6b8, 8); H.lamps.append((u, v + e * 0.4, g - 0.5, 1.2))
    [k.lathe('lit paint', *p[:2], [(0.02, g - 0.34), (0.1, g - 0.16), (0.04, g)], GILT, 5, cap=False) for p in O(1.8, 0)[:-1]]; rnd_('niches', 1.0, g + 0.7, 1.0, g + 1.75, width=1.55); rnd_('egg', 1.12, g + 1.75, 1.12, g + 1.9); k.lathe('lit wood', u, v, [(1.12, g + 1.9), (0.86, g + 2.0), (0.74, g + 2.5), (0.36, g + 2.95), (0.3, g + 3.1), (0.42, g + 3.2)], OAKG, 8)
    y = g + 3.2; k.lathe('lit paint', u, v, [(0.3, y), (0.2, y + 0.5), (0.24, y + 0.85), (0.1, y + 1.02), (0.15, y + 1.15), (0.13, y + 1.32), (0.02, y + 1.4)], 0xc79a50, 7, cap=False); k.bar('lit paint', (u + 0.15, v, y + 0.85), (u - 0.55, v + e * 0.2, y + 1.3), 0.05, 0.05, GILT)
    for s in (-1, 1): k.face('lit paint', [(u + 0.05, v + s * 0.1, y + 0.55), (u + 0.35, v + s * 0.75, y + 0.9), (u + 0.3, v + s * 0.62, y + 1.45), (u + 0.05, v + s * 0.12, y + 0.95)], 0xb8904a, (-1, 0, 0.2)); k.face('lit paint', [(u + 0.05, v + s * 0.1, y + 0.55), (u + 0.35, v + s * 0.75, y + 0.9), (u + 0.3, v + s * 0.62, y + 1.45), (u + 0.05, v + s * 0.12, y + 0.95)], 0xb8904a, (1, 0, -0.2))
    w = line((u - 0.8, v - e * 1.0), (u + 0.8, v - e * 1.0), (0, e)); w.block(k, 'lit wood', 0, 1.6, -0.1, 0.05, f + 1.6, g, 0x6a4f2c, 'ib'); [w.block(k, 'lit paint', x, x + 0.14, 0.05, 0.12, f + 1.6, g, GILT, 'i') for x in (0.0, 1.46)]
    A, B, w = u + 1.5, u + 6.4, v - e * 1.35; N = 11                      # (the stair)
    for i in range(N): a = B - (B - A) * i / N; k.box('lit wood', a - (B - A) / N, a, *sorted((w - 0.5, w + 0.5)), F0 + (f - F0) * i / N, F0 + (f - F0) * (i + 1) / N, 0x7a5a34, '')
    k.box('lit wood', u + 0.4, A, *sorted((w - 0.5, v)), f - 0.2, f, 0x7a5a34, '')
    for s in (-1, 1):
        q = w + s * 0.55; L_ = [(A, q, f), (B, q, F0 + 0.1)]; U_ = [(x, q, y + 1.15) for x, q, y in L_]; L_, U_ = (L_, U_) if s > 0 else (L_[::-1], U_[::-1]); artstrip(k, 'niches', [(x, y_, z - 0.05) for x, y_, z in L_], U_, (0, s, 0), width=1.7); artstrip(k, 'niches', [(x, y_ - s * 0.1, z - 0.05) for x, y_, z in L_][::-1], [(x, y_ - s * 0.1, z) for x, y_, z in U_][::-1], (0, -s, 0), width=1.7); k.bar('lit wood', (A, q - s * 0.05, f + 1.2), (B, q - s * 0.05, F0 + 1.3), 0.2, 0.1, OAKG)
        k.face('lit wood', [(A, q, f), (B, q, F0 + 0.1), (B, q, F0), (A, q, f - 1.1)], 0x6a4f2c, (0, s, 0)); k.box('lit wood', B - 0.1, B + 0.12, q - 0.12, q + 0.12, F0, F0 + 1.5, OAKG, 'b')
    post(u, v, 1.3, 1.2, F0 + 4); post((A + B) / 2 - 0.4, w, (B - A) / 2 + 0.5, 0.65, F0 + 2.5)
pulpit(39.0, VN + 1.15, 1)
k.lathe('lit slabs', 50.4, 3.2, [(0.3, F0 + 0.72), (0.52, F0 + 0.82), (0.66, F0 + 1.2), (0.68, F0 + 1.36), (0.56, F0 + 1.36), (0.45, F0 + 1.1), (0.02, F0 + 1.05)], 0xb9ab98, 14, cap=False); k.lathe('lit metal', 50.4, 3.2, [(0.7, F0 + 1.0), (0.7, F0 + 1.07)], 0x2b2b2e, 14, cap=False); post(50.4, 3.2, 0.7, 0.7, F0 + 1.4)      # (the font: a granite bowl on an iron stand)
for a in (0.8, 2.4, 3.9, 5.5): c_, s_ = math.cos(a), math.sin(a); R_ = [(0.72, 1.05), (0.5, 0.6), (0.44, 0.3), (0.62, 0.08), (0.78, 0.14), (0.72, 0.28)]; [k.bar('lit metal', (50.4 + p[0] * c_, 3.2 + p[0] * s_, F0 + p[1]), (50.4 + q[0] * c_, 3.2 + q[0] * s_, F0 + q[1]), 0.05, 0.05, 0x2b2b2e) for p, q in zip(R_, R_[1:])]

# lamps: gilt branches in the aisles, small ones on the pillars; the nave is lit from its walls
def lustre(u, v, y, r, up, power, n=8):
    k.lathe('lit paint', u, v, [(0.03, y - 0.55), (0.16, y - 0.4), (0.06, y - 0.2), (0.26, y + 0.05), (0.08, y + 0.35), (0.14, y + 0.75), (0.03, y + 1.1)], 0xa8803c, 8, cap=False); k.bar('lit metal', (u, v, y + 1.1), (u, v, up), 0.03, 0.03, 0x3a3630)
    for i in range(n):
        c_, s_ = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n); R_ = [(0.14, y), (r * 0.6, y - 0.26), (r, y + 0.08)]; [k.bar('lit paint', (u + p[0] * c_, v + p[0] * s_, p[1]), (u + q[0] * c_, v + q[0] * s_, q[1]), 0.05, 0.06, 0xa8803c) for p, q in zip(R_, R_[1:])]
        k.lathe('lamp', u + r * c_, v + r * s_, [(0.05, y + 0.1), (0.055, y + 0.32), (0.015, y + 0.5)], 0xffe6b0, 4, cap=False)
    H.lamps.extend((u + r * math.cos(a), v + r * math.sin(a), y + 0.2, power / 3) for a in (0.8, 2.9, 5.0))
for u in (12.9, 23.4, 33.8, 44.2):
    for v in (-9.4, 9.9): lustre(u, v, 9.6, 0.85, 16, 6)
chandelier(k, 1.0, 0.25, 9.0, 0.9, 12.3, 7, 8)
for v in (-12, 12): lustre(56, v, 11.0, 0.95, 19, 6)
def sconce(l, s, y):
    l.block(k, 'lit paint', s - 0.03, s + 0.03, 0, 0.34, y, y + 0.05, 0xa8803c, ''); l.block(k, 'lit paint', s - 0.24, s + 0.24, 0.3, 0.35, y, y + 0.05, 0xa8803c, ''); [k.lathe('lamp', *l.p(s + x, 0.33), [(0.05, y + 0.05), (0.09, y + 0.22), (0.07, y + 0.32)], 0xffe6b8, 6) for x in (-0.22, 0.22)]; H.lamps.append((*l.p(s, 0.9), y + 0.2, 1.3))
for u in PU[1:]:
    for v, n in ((VN + 0.53, 1), (VS - 0.53, -1)):
        l = line((u - 0.68, v), (u + 0.68, v), (0, n))
        if (u, n) != (39.0, 1): sconce(l, 0.68, F0 + 3.0)
for u in (13.0, 23.4, 33.8, 44.2, 56.1): H.lamps += [(u, 0.25, 17.0, 4.5), (u, 0.25, 11.5, 2.5)]                       # (the evening that comes down the nave, off its white walls)
H.lamps += [(69.5, 0.55, 12.0, 5.0), (72.0, 0.55, 8.2, 2.0)]
for v in (-5.42, 6.52): l = line((66, v), (76, v), (0, 1 if v < 0 else -1)); sconce(l, 9.2, F0 + 3.6)

# the families' arms high on the pillars, carved memorials in the chapels
for i, (u, v, n) in enumerate(((18.1, VN + 0.53, 1), (28.6, VS - 0.53, -1), (28.6, VN + 0.53, 1), (39.0, VS - 0.53, -1), (18.1, VS - 0.53, -1), (49.5, VS - 0.63, -1))): l = line((u - 1, v), (u + 1, v), (0, n)); cartouche(k, l, 1.0, 8.45, 1.25, i)
for i, (u, v, n) in enumerate(((18.1, VN - 1.97, -1), (28.6, VS + 1.97, 1), (39.0, VN - 1.97, -1), (39.0, VS + 1.97, 1))): l = line((u - 1, v), (u + 1, v), (0, n)); cartouche(k, l, 1.0, 7.6, 1.25, i + 2)
def memorial(l, s, y, w, i):
    """A picture between two columns under a gable, all carved, on the chapel's wall."""
    h = art('epitaph', k, l, s, y, w * 0.62, None, 0.2); l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, 0.19, y - 0.1, y + h + 0.1, 0x3f2a20, 'i'); artband(k, l, s - w * 0.56, s + w * 0.56, y + h + 0.1, y + h + 0.5, 'carve', 0.36); l.block(k, 'lit wood', s - w * 0.56, s + w * 0.56, 0, 0.35, y + h + 0.1, y + h + 0.5, 0x3f2a20, 'i'); artband(k, l, s - w * 0.5, s + w * 0.5, y - 0.5, y - 0.1, 'carve', 0.26); l.block(k, 'lit wood', s - w * 0.5, s + w * 0.5, 0, 0.25, y - 0.5, y - 0.1, 0x3f2a20, 'i')
    for e in (-0.41, 0.41): k.lathe('lit paint', *l.p(s + w * e, 0.28), [(0.12, y - 0.1), (0.08, y + 0.05), (0.07, y + h - 0.05), (0.13, y + h + 0.1)], 0xc79a50, 7, cap=False)
    cartouche(k, l, s, y + h + 0.5, w * 0.6, i, w * 0.75)
for i, (u, v, w) in enumerate(((20.6, -18.2, 1.8), (32.5, -18.2, 1.5), (38.4, -18.2, 1.5), (44.0, -18.2, 1.5), (19.1, 21.7, 1.5), (28.9, 21.7, 1.6), (38.8, 21.7, 1.6), (51.6, -18.2, 1.5), (56.0, 18.4, 2.0))): l = front(u, v); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); memorial(r, r.at(u, v), F0 + 2.6, w, i)
halls.LAMP = (1.0, 0.92, 0.80); H.bright = 0.45
for b, y, w, at in (((62.4, -5.5, 80.6, 6.6), 18.0, 0.45, None), ((7.0, VN, 62.4, VS), 21.8, 0.35, (34.0, 0.3)), ((7.0, -18.2, 62.4, VN), 16.0, 0.3, (34.0, -11.0)), ((7.0, VS, 62.4, 18.4), 16.0, 0.3, (34.0, 11.5)), ((-5.2, -18.2, 7.0, 18.4), 12.5, 0.3, (1.0, 0.3))): shine(b, y, k=w, blur=8, at=at)       # (worn stone; the choir's boards)
done(power=1.5)
