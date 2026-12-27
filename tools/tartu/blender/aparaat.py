"""Aparaaditehas (Kastani 42), the old factory where Tartu's studios, galleries and restaurants are, open to drive through (halls.py): in by the gateway on
Kastani and round the yard, through the house from Riia between the bookshop and the café, into Kolm Tilli and, across the yard, Armastuse saal and the gallery
beside it (Martin, 27 Dec 2026: "Let's do them! Find inside pics too, use whatever resource needed").
Known: the outline, heights and roofs (the Land Board's laser flight), the fronts, windows, signs and what stands in the yard (its slanted air photographs, the
house's own pictures at aparaaditehas.ee), the doors and the gateway (OpenStreetMap), how the rooms look (the pictures of its rooms and restaurant).
Guessed: how long and wide each room is, what stands where in it, that the gallery is right beside Armastuse saal; the doors are wider than they are.
u: along Riia from the Kastani corner; v: from Riia into the block.
Run: /tmp/bv/bin/python tools/tartu/blender/aparaat.py"""
from inside import *
from naves import face, reveal

parts.hold(0.5)
FL, CL, HD, TOP = 25.2, 29.0, 28.4, 29.6
G0, G1 = 50.5, 54.9                                                         # (the gateway on Kastani)
OUT = [(0, 0), (54.6, 0), (54.6, 106.3), (-10.4, 106.3), (-10.4, 94.6), (-1.8, 94.6), (-1.8, G1), (18.1, G1), (18.1, 55.2), (11, 55.2), (11, 84.2), (15, 84.2), (15, 90.7), (11, 90.7), (11, 94.6),
       (40, 94.6), (40, 23.5), (36.5, 23.5), (36.5, 19.5), (18.1, 19.5), (18.1, 43.8), (22.3, 43.8), (22.3, 49.8), (18.1, 49.8), (18.1, G0), (-1.8, G0), (-1.8, 19.5), (0, 19.5)]
begin('aparaat', (1036.8, 3905.1), (1078.3, 3869.6), OUT, FL, CL, HD, 43.2)
RIIA, YARD9, SEW, ENDW = front(30, 0), front(28, 19.5), front(40, 60), front(28, 94.6)
D1 = door('Riia', (37.5, 0), 4.0, 3.4); D9 = door('the yard from Riia', (31.0, 19.5), 4.0, 2.4); D7 = door('Kolm Tilli', (40, 48.9), 4.0, 2.4); D72 = door('Kolm Tilli by the terrace', (40, 62.2), 4.0, 2.4)
D6 = door('Armastuse saal', (17.6, 94.6), 4.0, 2.4); D8 = door('the gallery', (33.2, 94.6), 4.0, 2.4)
OCHRE, GREY, BUFF, WHITE_, CREAM, ORANGE, COAL, ROOFD, METAL, REDR, MAROON = 0xcf9f65, 0xb4b5b1, 0xb5a08a, 0xeceeec, 0xefe5d1, 0xd9a273, 0x34363b, 0x5a5c62, 0xc3ccd6, 0xb8574c, 0x7a3f42
BLUEG, DARKG, SASH, RED = 0x54697d, 0x3c4854, 0xf1efe9, 0xc0433a
s, fine, k = kit('shell'), kit('fine'), kit('in')
B = 24.0                                                                    # (where the outer walls' feet are: under the lowest ground)

# ---------------------------------------------------------------- outside
def sheer(l, y0, y1, part, col, opens=(), holes=(), deep=0.18, frame=SASH, glass=DARKG, bay=0.8, warm=0.2, a=0.0, b=None, vary=0.035):
    """A front with its windows, open at its doors (holes: from, to along it, the head)."""
    x, b = a, l.L if b is None else b; go = lambda c, d, y, z, had: pierced(l, c, d, y, z, had, part, col, deep, frame, glass, warm, bay, vary=vary)
    h = max((h for p, q, h in holes), default=y0)                            # (over the doors it goes on whole)
    go(a, b, h, y1, [w for w in opens if w[2] >= h and w[0] > a and w[1] < b]) if y1 > h else None
    for p, q, h_ in [*sorted(holes), (b, b, 0)] if holes else ():
        if p - x > 0.05: go(x, p, y0, h, [w for w in opens if w[3] < h and w[0] > x + 0.1 and w[1] < p - 0.1])
        x = q
def rowsof(l, c0, c1, n, w, ys):
    """n windows w wide from c0 to c1 along a front, at each (foot, head) of ys."""
    return [(c0 + (c1 - c0) * (i + 0.5) / n - w / 2, c0 + (c1 - c0) * (i + 0.5) / n + w / 2, y, z) for i in range(n) for y, z in ys]
hole = lambda d: (d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['head'])
def cooler(l, x, y, w=0.95): l.block(s, 'metal', x, x + w, 0.02, 0.4, y, y + 0.65, 0xe4e6e6, 'i'); l.sheet(fine, 'paint', x + 0.16, x + 0.68, y + 0.08, y + 0.58, 0x8d9194, 0.41)
F = lambda a, b, n: Line(a, b, n)

# the Riia house: a glazed ground floor, three rows of windows from end to end between grey bands, a brick fin at each end
RIB = [(30.6, 33.1), (35.1, 37.6), (39.6, 42.1)]; x0, x1 = sorted((RIIA.at(0.4, 0), RIIA.at(54.2, 0)))
glassfront(RIIA, x0, x1, 29.9, bay=1.6, foot=0.9, bar=0x2c2e33, band=0x55575b, rail=FL + 2.75)
pierced(RIIA, 0, RIIA.L, 29.9, 43.6, [(x0 + 0.1, x1 - 0.1, a, b) for a, b in RIB], 'concrete', GREY, 0.3, 0xc9cccd, BLUEG, 0.0, 1.6, vary=0.03)
for a, b in RIB: RIIA.block(fine, 'paint', x0 + 0.1, x1 - 0.1, -0.3, -0.24, a + 0.75, a + 0.82, 0xc9cccd, 'iaz'); RIIA.block(s, 'metal', x0, x1, 0, 0.16, a - 0.1, a, 0xd2d3cf, 'i')
for j, (a, b) in enumerate(RIB):                                             # (blinds here and there, a studio's light)
    for i in range(33):
        if rnd.random() < 0.34: q = x0 + 0.1 + (x1 - x0 - 0.2) * i / 33.6; RIIA.sheet(s, 'glass', q + 0.06, q + 1.5, b - (0.6 + 1.7 * rnd.random()), b, rnd.choice((0xd9d7cf, 0xc7ced0, 0xe8cf9f, 0xd9dcc2)), -0.28)
for u in (0.0, 54.6): q = RIIA.at(u, 0); RIIA.block(s, 'brick', max(-0.3, q - 0.35), min(RIIA.L + 0.3, q + 0.35), -0.2, 0.9, B, 43.7, 0xc98f58, 'b')
c = D1['s']; RUST = 0x9c5233                                                # (the rust red portal and the round sign over it)
for a, b in ((c - 2.65, c - 2.0), (c + 2.0, c + 2.65)): RIIA.block(s, 'metal', a, b, 0, 1.1, 24.3, 29.5, RUST, 'ib')
RIIA.block(s, 'metal', c - 2.65, c + 2.65, 0, 1.1, 28.45, 30.3, RUST, 'i'); letters(s, RIIA, c, 29.05, 'APARAADITEHAS', 0.46, 0xfff3df, 1.13, 'lamp', 0, BOLD, True)
def disk(l, x, y, r, o, col, part='paint', n=20): s.face(part, [l.P(x + r * math.cos(2 * math.pi * i / n), o, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, l.N)
RIIA.block(s, 'metal', c - 0.05, c + 0.05, 0.3, 0.42, 30.3, 30.6, COAL); disk(RIIA, c, 31.3, 0.8, 0.45, 0xf6f5f0); RIIA.sheet(s, 'paint', c - 0.55, c + 0.55, 31.25, 31.35, COAL, 0.47); RIIA.sheet(s, 'paint', c - 0.05, c + 0.05, 30.75, 31.85, COAL, 0.47)
for u, t in ((49.0, 'PUHVET'), (22.0, 'BIBLIOTEEK'), (14.5, 'BIIT ME'), (6.0, 'STUUDIOD')): letters(s, RIIA, RIIA.at(u, 0), 29.15, t, 0.42, 0xf6efe0, 0.1, 'lamp', 0, BOLD, True)
# its end to Kastani: ochre brick with the black plates of words, the stair behind red frames
K = front(0, 10); X = lambda v: K.at(0, v)
stairs = [(X(16.0) - 1.9, X(16.0) + 1.9, y, y + 3.0) for y in (26.4, 30.7, 35.0, 39.3)]
sheer(K, B, 43.6, 'brick', OCHRE, [*stairs, (X(2.3) - 0.6, X(2.3) + 0.6, 25.2, 27.4)], deep=0.25, frame=RED, glass=0x55655f, bay=1.3, warm=0.1)
for a, b, y, z in stairs: K.block(s, 'paint', a - 0.14, b + 0.14, -0.05, 0.1, z, z + 1.2, RED, 'i'); [K.block(s, 'paint', q, q + 0.14, -0.05, 0.1, y - 0.1, z, RED, 'i') for q in (a - 0.14, b)]
K.block(s, 'brick', X(18.7) - 0.3, X(18.7) + 0.3, 0, 0.8, B, 43.7, 0xc98f58, 'ib'); K.block(s, 'concrete', X(2.3) - 1.1, X(2.3) + 1.1, 0, 1.3, 24.4, 25.15, 0x9a9890, 'ib')
for i in range(6): cooler(K, X(4.4) + (1 if X(5) > X(4) else -1) * i * 1.25, 31.6)
w = 1 if K.r else -1                                                        # (the plates: words across, words down)
def plate_(x, y, wid, high): K.block(s, 'paint', x - wid / 2, x + wid / 2, 0.02, 0.14, y, y + high, 0x1f2024, 'i')
for dx, y, t in ((-3.0, 39.9, 'ATELJEED'), (0.6, 40.2, 'RESTORANID'), (-0.2, 38.9, 'APARAADITEHAS'), (3.1, 38.4, 'KAUPLUSED'), (0.3, 37.6, 'TÖÖKOJAD'), (0.2, 36.3, 'GALERII')):
    x = X(8.6) + w * dx; plate_(x, y, width(t, 0.42) + 0.5, 0.8); letters(s, K, x, y + 0.19, t, 0.42, 0xfaf8f2, 0.16, 'lamp', 0, BOLD, True)
for dx, y, t in ((-1.7, 40.9, 'KINO'), (3.2, 39.6, 'BAAR'), (-3.1, 36.6, 'DISAIN'), (2.1, 35.2, 'KUNST'), (3.6, 35.4, 'POOD')):
    x = X(8.6) + w * dx; h = 0.46 * len(t); plate_(x, y, 0.62, h + 0.2); [letters(s, K, x, y + h - 0.46 * (i + 1) + 0.18, q, 0.33, 0xfaf8f2, 0.16, 'lamp', 0, BOLD, True) for i, q in enumerate(t)]
# its back: buff brick, the same long windows; the end away from Kastani is brick without any
YB = F((0, 19.5), (36.5, 19.5), (0, 1)); q = lambda a, b, y, z: (min(YB.at(a, 0), YB.at(b, 0)), max(YB.at(a, 0), YB.at(b, 0)), y, z)
for a, b, y in ((0.0, 5.7, 38.5), (5.7, 18.1, 42.4)): pierced(YB, a, b, y, 43.6, [], 'brick', BUFF)
sheer(YB, B, 43.6, 'brick', BUFF, [q(18.9, 35.9, a, b) for a, b in RIB] + [q(20.0, 22.4, 26.6, 28.2), q(23.6, 26.0, 26.6, 28.2)], [(YB.at(D9['line'].p(D9['s'])[0], 0) - 2, YB.at(D9['line'].p(D9['s'])[0], 0) + 2, HD)], a=18.1, frame=0x2e3239, glass=BLUEG, bay=1.6, warm=0.0); portal(D9, MAROON)
E_ = F((54.6, 0), (54.6, 19.8), (1, 0)); sheer(E_, 23.6, 43.6, 'brick', 0xc0925f, [(12.6, 14.0, y, y + 1.6) for y in (30.8, 35.2, 39.6)])
roof([(0, 0), (54.6, 0), (54.6, 19.5), (0, 19.5)], 43.2, 43.6, ROOFD, 0x7d7f83, s)
s.box('concrete', 6.3, 54.6, 7.6, 12.1, 43.2, 45.7, 0xd5d3cc, 'bt'); roof([(6.3, 7.6), (54.6, 7.6), (54.6, 12.1), (6.3, 12.1)], 45.7, 45.8, ROOFD, 0x7d7f83, s); storey([(6.3, 7.6), (54.6, 7.6), (54.6, 12.1), (6.3, 12.1)], 43.2)
s.box('concrete', 2.0, 5.8, 8.8, 13.4, 43.2, 45.2, 0xbfae98, 'b'); storey([(2.0, 8.8), (5.8, 8.8), (5.8, 13.4), (2.0, 13.4)], 43.2); H.roofs.append(dict(p=[(2.0, 8.8), (5.8, 8.8), (5.8, 13.4), (2.0, 13.4)], y=45.2)); s.box('concrete', 47.6, 52.6, 14.0, 17.6, 43.2, 43.24, 0x24262b, 'b')
l = F((6.3, 7.6), (54.6, 7.6), (0, -1))
for x in (3.0, 4.2, 10.4, 11.6, 12.8, 17.0, 18.6, 24.8, 29.4, 30.6, 36.0, 42.2, 43.4): cooler(l, x, 44.2)
s.lathe('metal', 19.0, 9.8, [(0.34, 45.7), (0.34, 46.6), (0.55, 46.7), (0.55, 47.1), (0.0, 47.4)], 0xd5d8da, 10)
ST = [(36.5, 19.5), (45.7, 19.5), (45.7, 23.5), (36.5, 23.5)]                # (the stair tower in the corner of the yard)
for l in sides(ST): n = l.n; y = {(0, -1): 43.2, (1, 0): 29.3}.get((round(n[0]), round(n[1])), B if n[0] < -0.5 else 37.2); sheer(l, y if n[1] < 0.5 else B, 46.4, 'plaster', CREAM, [(1.0, 2.6, q_, q_ + 1.7) for q_ in (33.0, 37.4, 41.8) if q_ > y] if l.L < 5 or n[1] > 0.5 else [])
roof(ST, 46.0, 46.4, ROOFD, 0x7d7f83, s); storey(ST, 43.2)

# the Kastani wing: white, two rows of small windows, a black glazed ground floor; the taller house behind it, both over the gateway
W = F((-1.8, 19.5), (-1.8, 55.2), (-1, 0)); V = lambda v: v - 19.5
sheer(W, B, 38.7, 'plaster', WHITE_, rowsof(W, 1.0, V(46.4), 13, 1.35, [(32.0, 32.95), (35.6, 36.55)]) + rowsof(W, 0.4, V(46.8), 12, 2.0, [(25.3, 28.7)]), b=V(47.0), frame=COAL, glass=DARKG, bay=0.7, warm=0.12)
skin(W, 'paint', 0, V(47.0), 28.7, 29.7, COAL, 0.03); skin(W, 'paint', 0, V(47.0), 24.0, 25.3, COAL, 0.03)
for i in range(13): c0 = 1.0 + (V(46.4) - 1.0) * i / 12.0; W.block(s, 'paint', c0 - 0.16, c0 + 0.16, 0, 0.05, 25.3, 28.7, COAL, 'i')
for y in (30.7, 33.7, 37.3): W.sheet(s, 'paint', 0, V(47.0), y, y + 0.62, 0xb9cbdd, 0.02)
for a, b, y, z in ((V(35.2), V(35.5), 26.4, 28.5), (V(36.6), V(36.9), 26.4, 28.5), (V(35.5), V(36.6), 27.3, 27.6)): W.block(s, 'lamp', a, b, 0.05, 0.16, y, z, 0xffffff, 'i', lit=True)
sheer(W, B, 38.7, 'brick', OCHRE, holes=[(V(G0), V(G1), TOP)], a=V(47.0)); W.block(s, 'metal', -0.1, W.L, -0.1, 0.28, 38.5, 38.95, COAL, '')
for v in (47.6, 48.6, 49.6): W.block(s, 'metal', V(v), V(v) + 0.06, 0.1, 0.3, 30.4, 33.4, COAL)
board(s, W, V((G0 + G1) / 2), 29.75, 'APARAADITEHAS', 0.36, 0x1f2024, 0xfff3df, 0.02, 0.3, 0.12)
l = F((-1.8, 19.5), (0, 19.5), (0, -1)); skin(l, 'brick', 0, l.L, B, 38.7, 0xc98f58)
WING, TALL = [(-1.8, 19.5), (5.7, 19.5), (5.7, 55.2), (-1.8, 55.2)], [(5.7, 19.5), (18.1, 19.5), (18.1, 55.2), (5.7, 55.2)]
roof(WING, 38.4, 38.7, ROOFD, COAL, s); q = F((5.7, 19.5), (5.7, 55.2), (-1, 0)); sheer(q, 38.4, 42.6, 'plaster', 0xe5e1d8, rowsof(q, 1, 34, 11, 1.4, [(39.4, 40.4)])); roof(TALL, 42.3, 42.6, ROOFD, 0x7d7f83, s); storey(TALL, 38.4); tiles(s, 'metal', box(6.0, 19.8, 17.8, 38.9), 42.33, 6, METAL, 1)
for u in np.arange(6.6, 17.8, 1.2): fine.box('metal', u - 0.02, u + 0.02, 19.8, 38.9, 42.33, 42.38, dim(METAL, 0.85), 'b')
s.box('plaster', 12.9, 18.1, 19.7, 26.0, 42.3, 47.0, 0xe9e6de, 'bt'); s.box('metal', 12.7, 18.3, 19.5, 26.2, 47.0, 47.15, METAL); T_ = [(12.9, 19.7), (18.1, 19.7), (18.1, 26), (12.9, 26)]; H.roofs.append(dict(p=T_, y=47.15)); storey(T_, 42.3)
Q = F((18.1, 19.5), (18.1, 55.2), (1, 0)); q = lambda a, b, y, z: (V(a), V(b), y, z)
RB2 = [(30.4, 32.7), (34.6, 36.9), (38.7, 41.0)]
sheer(Q, B, 42.6, 'brick', BUFF, [q(20.4, 43.0, a, b) for a, b in RB2] + [q(26.0, 28.4, 26.5, 28.1), q(36.4, 38.8, 26.5, 28.1)], [(V(G0), V(G1), TOP)], frame=0x2e3239, glass=BLUEG, bay=1.55, warm=0.0)
for v in (22.0, 33.0, 41.0): Q.block(s, 'paint', V(v) - 0.95, V(v) + 0.95, 0, 0.06, 24.9, 27.5, MAROON, 'i'); Q.block(s, 'metal', V(v) - 1.1, V(v) + 1.1, 0, 0.9, 27.8, 27.9, 0x8d9092, 'i')
for v, y in ((24.4, 29.0), (25.8, 29.0), (29.4, 29.1), (31.0, 29.1), (34.8, 29.0), (39.4, 29.1), (28.0, 33.3), (36.4, 33.4), (40.2, 37.6)): cooler(Q, V(v), y)
Q.block(s, 'metal', V(43.3), V(43.42), 0.05, 0.17, 25.0, 42.4, 0xaeb4b8)
l = F((-1.8, 55.2), (18.1, 55.2), (0, 1)); skin(l, 'plaster', 0, 7.5, 37, 38.7, OCHRE); skin(l, 'plaster', 7.5, 12.8, 36, 42.6, 0xe5e1d8); skin(l, 'plaster', 12.8, l.L, B, 42.6, 0xe5e1d8)
l = F((11, 55.2), (18.1, 55.2), (0, 1)); GATE = box(-1.8, G0, 18.1, G1)
tiles(s, 'concrete', GATE, TOP, 2.2, 0xcfc8bb, -1); H.under.append((GATE, TOP))
for v, g in ((G0, 1), (G1, -1)):                                            # (the gateway's sides: posters, a low lit line)
    l = F((-1.8, v), (18.1, v), (0, g)); skin(l, 'plaster', 0, l.L, B, TOP, 0xc9b190, vary=0.05); skin(l, 'paint', 0, l.L, B, 26.1, COAL, 0.02)
    for i in range(7): a = 1.6 + i * 2.6; w_ = 0.9 + 0.5 * rnd.random(); l.block(s, 'paint', a, a + w_, 0, 0.04, 26.6, 26.6 + 1.5, rnd.choice((0xe9c46a, 0x7fb5b5, 0xd98a7a, 0xf0ece2, 0x8f86b8)), 'i'); l.sheet(fine, 'paint', a + 0.12, a + w_ - 0.12, 26.8, 27.4, rnd.choice((0x34363b, 0xf6f2e8)), 0.045)
for u in (1.5, 6.5, 11.5, 16.0): s.box('lamp', u - 0.6, u + 0.6, 52.6, 52.8, TOP - 0.08, TOP - 0.02, 0xfff1d8, 't')

# the mural tower: brick, the painted side to the yard
MT = [(18.1, 43.8), (22.3, 43.8), (22.3, 49.8), (18.1, 49.8)]
for l in sides(MT):
    if l.n[0] < -0.5: continue
    if l.n[0] < 0.5: skin(l, 'brick', 0, l.L, B, 41.6, 0xa9684a if l.n[1] < 0 else 0xb07a58, step=2.2, vary=0.06); continue
    TE, OR, YE, DK = 0x5fa39b, 0xc9694a, 0xd9b062, 0x2f3a40                   # (bands that swim up it, a thin dark line between each two)
    edge_ = lambda i, a: B - 1.6 + 2.1 * i + 1.5 * math.sin(0.9 * a + 0.75 * i) + 0.55 * math.sin(2.1 * a - i); N_ = 26
    for i, c in enumerate((TE, OR, YE, 0x86bdb2, OR, TE, YE, OR, TE, YE)):
        for j in range(N_):
            a, b = l.L * j / N_, l.L * (j + 1) / N_
            for z0, z1, c_ in ((0.0, 0.13, DK), (0.13, 0.55, c), (0.55, 1.0, dim(c, 1.14))):
                q = [min(41.55, max(B, lerp((edge_(i, x),), (edge_(i + 1, x),), z)[0])) for x, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
                if max(q) - min(q) > 0.02 and (q[3] > q[0] or q[2] > q[1]): s.face('plaster', [l.P(x, 0, y) for x, y in zip((a, b, b, a), q)], c_, l.N)
    for a, y, r_ in ((1.6, 28.6, 0.75), (4.3, 32.8, 0.9), (2.0, 37.2, 0.8)):
        for f, c, o_ in ((1.0, DK, 0.012), (0.85, 0xf0e4c8, 0.02), (0.5, TE, 0.028), (0.24, DK, 0.036)): s.face('plaster', [l.P(a + r_ * f * math.cos(2 * math.pi * i / 18), o_, y + r_ * f * math.sin(2 * math.pi * i / 18)) for i in range(18)], c, l.N)
roof(MT, 41.4, 41.7, ROOFD, 0x9a6a50, s, 0.2)

# the red roofed house: cream to Kastani, ochre to the yard over a black ground floor
RW, RE = F((-1.8, 55.2), (-1.8, 94.6), (-1, 0)), F((11, 55.2), (11, 94.6), (1, 0)); EA, RI = 37.2, 42.1
sheer(RW, B, EA, 'plaster', CREAM, rowsof(RW, 1.2, 38.4, 12, 1.5, [(28.2, 29.9), (31.3, 33.0), (34.3, 36.0)]) + rowsof(RW, 1.2, 38.4, 12, 1.1, [(25.5, 26.1)]), bay=0.75, frame=SASH)
RW.block(s, 'paint', 0, RW.L, 0, 0.1, 27.1, 27.35, RED, 'i'); skin(RW, 'concrete', 0, RW.L, B, 25.4, 0x9d978d, 0.04)
for a, b in ((0.4, 6.2), (34.6, 38.8)): RW.block(s, 'metal', a, b, 0, 2.2, 27.6, 27.8, COAL); RW.block(s, 'metal', a, b, 2.1, 2.2, 26.2, 27.6, COAL, 'tb'); [RW.block(s, 'metal', x, x + 0.12, 2.05, 2.18, 24.8, 26.2, COAL) for x in (a, b - 0.12)]
YW = [(30.2, 31.9), (33.2, 34.9), (35.7, 36.5)]
sheer(RE, B, EA, 'plaster', ORANGE, [w for w in rowsof(RE, 0.8, 38.6, 13, 1.5, YW) if w[1] < 28.6 or w[0] > 35.8] + [w for w in rowsof(RE, 0.8, 38.6, 13, 1.7, [(25.9, 28.2)]) if w[1] < 28.6 or w[0] > 35.8], bay=0.75, frame=SASH, warm=0.35)
for a, b in ((0, 29.0), (35.5, 39.4)):
    for q0, q1 in ((B, 25.9), (28.2, 29.3)): skin(RE, 'paint', a, b, q0, q1, 0x2a2b2f, 0.02)
    n = 13
    for i in range(n + 1): m = 0.8 + 37.8 * i / n; RE.block(s, 'paint', max(a, m - 0.55), min(b, m + 0.55), 0, 0.02, 25.9, 28.2, 0x2a2b2f, 'i') if a < m < b else None
for x, t in ((4.0, 'TRÜKIMUUSEUM'), (12.5, 'STUUDIO'), (20.0, 'KERAAMIKA'), (26.0, 'PUUTÖÖ')): letters(s, RE, x, 28.5, t, 0.46, 0xf6f2e8, 0.05, 'paint')
SQ = [(11, 84.2), (15, 84.2), (15, 90.7), (11, 90.7)]
for l in sides(SQ):
    if l.n[0] > -0.5: sheer(l, B, 40.0, 'plaster', dim(ORANGE, 0.97), [(l.L / 2 - 0.7, l.L / 2 + 0.7, y, y + 1.6) for y in (30.0, 33.6, 37.0)]); skin(l, 'paint', 0, l.L, B, 29.3, 0x2a2b2f, 0.02)
roof(SQ, 39.8, 40.0, REDR, 0xa04c42, s, 0.2)
def slab(P, y, col, n, part='metal'): s.face(part, [(*p, y(*p)) for p in P], col, n); H.roofs.append(dict(p=P, y=y))
o, m = 0.45, 4.6; ya, yb = slope((-1.8 - o, 0, EA), (-1.8 - o, 1, EA), (m, 0, RI)), slope((11 + o, 0, EA), (11 + o, 1, EA), (m, 0, RI))
slab([(-1.8 - o, 55.0), (m, 55.0), (m, 94.8), (-1.8 - o, 94.8)], ya, REDR, (-0.6, 0, 1)); slab([(m, 55.0), (11 + o, 55.0), (11 + o, 94.8), (m, 94.8)], yb, dim(REDR, 0.9), (0.6, 0, 1))
for v in np.arange(56, 94.6, 1.35): fine.bar('metal', (-1.8 - o, v, EA + 0.02), (m, v, RI + 0.02), 0.04, 0.05, dim(REDR, 0.86), 'azb'); fine.bar('metal', (11 + o, v, EA + 0.02), (m, v, RI + 0.02), 0.04, 0.05, dim(REDR, 0.8), 'azb')
for v, g in ((55.0, -1), (94.8, 1)): s.face('plaster', [(-1.8, v, EA - 1.5), (11, v, EA - 1.5), (11, v, EA + 0.2), (m, v, RI - 0.05), (-1.8, v, EA + 0.2)], CREAM, (0, g, 0))
for u, g in ((-1.8 - o, -1), (11 + o, 1)): l = F((u, 55.0), (u, 94.8), (g, 0)); l.block(s, 'metal', 0, l.L, -0.5, 0.06, EA - 0.16, EA + 0.02, dim(REDR, 0.75), '')
for v in (60, 71, 83): s.box('brick', m - 0.45, m + 0.45, v, v + 1.1, RI - 0.5, RI + 1.1, 0xa8644c, 'b')

# the end wing: grey hipped roof, cream walls, ochre to the yard; then the flat house in the far corner
A0, A1, N0, N1 = -10.4, 35.2, 94.6, 106.3; EE, ER = 35.9, 39.8; mv = (N0 + N1) / 2; o = 0.4
sheer(F((A0, N1), (A1, N1), (0, 1)), B, EE, 'plaster', CREAM, rowsof(None, 1, 44.6, 14, 1.2, [(26.4, 27.7), (29.8, 31.2), (33.2, 34.6)])); sheer(F((A0, N0), (A0, N1), (-1, 0)), B, EE, 'plaster', CREAM, rowsof(None, 1, 10.7, 3, 1.2, [(26.4, 27.7), (29.8, 31.2), (33.2, 34.6)]))
sheer(F((A0, N0), (-1.8, N0), (0, -1)), B, EE, 'plaster', CREAM, rowsof(None, 0.5, 8, 2, 1.2, [(26.4, 27.7), (29.8, 31.2), (33.2, 34.6)]))
YE_ = F((11, N0), (40, N0), (0, -1)); ye = lambda d: d['line'].p(d['s'])[0] - 11; GW = [(5.5 + 4.1, 12.4), (13.4, 16.2), (25.2, 27.8), (1.2, 4.0)]
black = [(9.4, 11.6, 25.9, 28.2), (12.8, 15.0, 25.9, 28.2), (16.4, 18.6, 25.9, 28.2), (25.4, 27.8, 25.9, 28.2)]
sheer(YE_, B, 29.4, 'paint', 0x2a2b2f, black, [(ye(d) - 2, ye(d) + 2, HD) for d in (D6, D8)], frame=COAL, glass=DARKG, bay=1.1, warm=1.0, b=29.0)
sheer(YE_, 29.4, EE, 'plaster', ORANGE, rowsof(None, 0.6, 24.0, 9, 1.4, [(30.2, 31.9), (33.0, 34.6)]), b=24.2, bay=0.7); sheer(YE_, 29.4, 38.8, 'plaster', dim(ORANGE, 1.05), rowsof(None, 24.4, 29.0, 2, 1.4, [(30.2, 31.9), (33.6, 35.2)]), a=24.2, bay=0.7)
portal(D6, COAL); portal(D8, COAL); l = D6['line']; board(s, l, D6['s'], 28.75, 'ARMASTUSE SAAL', 0.36, 0x1a1b1e, 0xfaf6ee, 0.24, 0.3, 0.08); board(s, D8['line'], D8['s'], 28.75, 'GALERII', 0.4, 0x1a1b1e, 0xfaf6ee, 0.24, 0.3, 0.08)
def heart(kk, l, x, y, z, o_, col, part='paint', lit=False):                  # (the house's heart)
    P_ = [(16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) for a in (2 * math.pi * i / 28 for i in range(28))]
    for (a, b), (c, d) in zip(P_, P_[1:] + P_[:1]): kk.face(part, [l.P(x, o_, y + z * 0.5)] + [l.P(x + p_ * z / 30, o_, y + z * 0.5 + q / 30 * z) for p_, q in ((a, b), (c, d))], col, l.N, lit)

hy = lambda p, q_, r: slope(p, q_, r); H0, H1 = (A0 + 6.2, mv), (A1, mv)
P0, P1, P2, P3 = (A0 - o, N0 - o), (A1, N0 - o), (A1, N1 + o), (A0 - o, N1 + o); GREYR = 0x83868b
slab([P0, P1, H1, H0], slope((*P0, EE), (*P1, EE), (*H1, ER)), GREYR, (0, -0.6, 1), 'concrete'); slab([P3, P2, H1, H0], slope((*P3, EE), (*P2, EE), (*H1, ER)), dim(GREYR, 0.92), (0, 0.6, 1), 'concrete'); slab([P0, H0, P3], slope((*P0, EE), (*P3, EE), (*H0, ER)), GREYR, (-0.6, 0, 1), 'concrete')
for a, b in ((P0, H0), (P3, H0), (H0, H1)): s.bar('metal', (*a, EE if a in (P0, P3) else ER), (*b, ER), 0.3, 0.12, 0xb9bdc0)
for l in (F(P0, P1, (0, -1)), F(P3, P2, (0, 1)), F(P0, P3, (-1, 0))): l.block(s, 'metal', 0, l.L, -0.42, 0.05, EE - 0.18, EE + 0.02, 0x74777b, '')
for u in (-2, 9, 21, 30): s.box('brick', u, u + 1.0, mv - 0.4, mv + 0.4, ER - 0.5, ER + 1.2, 0xa8644c, 'b')
FC = [(A1, N0), (54.6, N0), (54.6, N1), (A1, N1)]; WR = [(26.2, 27.6), (30.0, 31.7), (34.0, 35.7)]
sheer(F((A1, N1), (54.6, N1), (0, 1)), 23.6, 38.8, 'plaster', CREAM, rowsof(None, 0.6, 18.8, 6, 1.5, WR)); skin(F((A1, N0), (A1, N1), (-1, 0)), 'plaster', 0, 11.7, 35.5, 38.8, CREAM); roof(FC, 38.4, 38.8, ROOFD, 0x7d7f83, s); storey(FC, 37)

# the wing across the yard: cream over a black ground floor of cafés, lower houses behind it
S0, S1 = [(40, 23.5), (49.6, 23.5), (49.6, 58), (40, 58)], [(40, 58), (54.6, 58), (54.6, N0), (40, N0)]
l = F((40, 23.5), (40, 94.6), (-1, 0)); hs = [(l.at(40, d['line'].p(d['s'])[1]) - 2, l.at(40, d['line'].p(d['s'])[1]) + 2, HD) for d in (D7, D72)]
CAFE = [w for w in rowsof(None, 1.0, 70.4, 21, 2.0, [(25.9, 28.2)]) if all(w[1] < a - 0.2 or w[0] > b + 0.2 for a, b, h in hs)]
sheer(l, B, 29.4, 'paint', 0x2a2b2f, CAFE, hs, frame=COAL, glass=DARKG, bay=1.0, warm=0.9); portal(D7, COAL); portal(D72, COAL); SQW = [(30.3, 31.8), (33.6, 35.1)]
sheer(l, 29.4, 37.5, 'plaster', CREAM, rowsof(None, 0.6, 34.4, 11, 1.25, SQW), b=34.5, glass=0x39424c, bay=0.65); sheer(l, 29.4, 38.8, 'plaster', dim(CREAM, 0.97), rowsof(None, 34.8, 70.6, 11, 1.35, SQW), a=34.5, glass=0x39424c, bay=0.7)
for v, t in ((28.5, 'MYITALY'), (36.0, 'SAFRAN'), (43.0, 'MUHU PAGARID'), (55.6, 'KOLM TILLI'), (71.5, 'APARAAT'), (84.0, 'KOHVIK')): letters(s, l, l.at(40, v), 28.6, t, 0.5, 0xf8f3e8, 0.05, 'lamp' if t == 'KOLM TILLI' else 'paint', 0, BOLD, t == 'KOLM TILLI')
for v in np.arange(26, 94, 6.8):                                            # (a lamp over each few windows)
    x = l.at(40, v); l.block(s, 'metal', x - 0.04, x + 0.04, 0, 0.5, 29.32, 29.38, COAL, 'i'); l.block(s, 'lamp', x - 0.12, x + 0.12, 0.38, 0.62, 29.14, 29.32, 0xffe6b8, 'i')
roof(S0, 37.2, 37.5, ROOFD, 0x7d7f83, s); roof(S1, 38.5, 38.8, ROOFD, 0x7d7f83, s)
l = F((49.6, 23.5), (49.6, 58), (1, 0)); sheer(l, 29.0, 37.5, 'plaster', CREAM, rowsof(None, 0.8, 33.8, 10, 1.3, SQW)); skin(F((45.7, 23.5), (49.6, 23.5), (0, -1)), 'plaster', 0, 3.9, 29, 37.5, CREAM); skin(F((49.6, 58), (54.6, 58), (0, -1)), 'plaster', 0, 5, 29, 38.8, CREAM); storey(S0, 29.6); storey(S1, 37.2)
LOWH = [(45.7, 19.8), (54.6, 19.8), (54.6, 58), (49.6, 58), (49.6, 23.5), (45.7, 23.5)]; roof(LOWH, 29.6, 29.8, ROOFD, 0x7d7f83, s, 0.25)
l = F((54.6, 19.8), (54.6, 58), (1, 0)); sheer(l, 23.4, 29.8, 'plaster', 0xcfc9bd, rowsof(None, 1, 37, 8, 1.6, [(26.6, 27.6)])); [l.block(s, 'paint', a, a + 2.6, 0, 0.06, 24.2, 27.0, 0x6d747a, 'i') for a in (6.2, 20.4, 30.0)]
sheer(F((54.6, 58), (54.6, N1), (1, 0)), 23.4, 38.8, 'plaster', CREAM, rowsof(None, 1, 47, 12, 1.4, WR))
for q in ((40.2, 57, 43.8, 62, 41.3), (41.7, 25.6, 47.9, 29.2, 40.4), (46.0, 64, 51.0, 68, 40.6)):
    P = [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]; s.box('plaster', q[0], q[2], q[1], q[3], 37.2, q[4], CREAM, 'b'); s.box('metal', q[0] - 0.1, q[2] + 0.1, q[1] - 0.1, q[3] + 0.1, q[4], q[4] + 0.12, METAL if q[4] < 41 else ROOFD); H.roofs.append(dict(p=P, y=q[4] + 0.1)); storey(P, 37.4)

# ---------------------------------------------------------------- the yard: a glass house, a stage, tables, planters, strings of bulbs, the skips by the mural
RING = Polygon([(-1.8, -0.4), (55, -0.4), (55, 106.7), (-10.8, 106.7), (-10.8, 94), (-2.2, 94), (-2.2, 19), (-0.4, 19)]); H.hide = RING
gy = lambda u, v: land(u, v) + 0.02
def crate(u, v, w, d, h, col, y=None, part='wood'): y = gy(u, v) if y is None else y; s.box(part, u - w / 2, u + w / 2, v - d / 2, v + d / 2, y - 0.2, y + h, col, 'b'); post(u, v, w / 2, d / 2, y + max(h, 1.0))
def green(u, v, w=1.5, d=0.6, col=0x8d6f52):
    y = gy(u, v); crate(u, v, w, d, 0.55, col)
    for q in np.arange(-w / 2 + 0.25, w / 2, 0.45): tuft(u + q, v, y + 0.45, 0.75)
def tuft(u, v, f, h, n=8):
    for i in range(n):
        a, r, z, w = i * 2.4 + rnd.random(), h * (0.34 + 0.3 * rnd.random()), h * (0.6 + 0.45 * rnd.random()), 0.07; c_, s_ = math.cos(a), math.sin(a); col = rnd.choice((0x6f8f5a, 0x86a266, 0x5f7f56, 0xb98aa0 if rnd.random() < 0.3 else 0x7a9a5e))
        for up in (1, -1): s.face('concrete', [(u - s_ * w, v + c_ * w, f), (u + s_ * w, v - c_ * w, f), (u + c_ * r + s_ * 0.02, v + s_ * r - c_ * 0.02, f + z), (u + c_ * r - s_ * 0.02, v + s_ * r + c_ * 0.02, f + z)], col, (c_ * 0.01, s_ * 0.01, up))
GU, GV = 23.0, 25.6; W2, D2 = 2.0, 3.2; y = gy(GU, GV) + 0.25                # (the glass house: white laths, a pitched roof)
crate(GU, GV, 4.3, 6.7, 0.28, 0xb9855a); post(GU, GV, W2, D2, y + 3.8); WL = 0xf6f5f1
for g in (-1, 1):
    l = F((GU + g * W2, GV - D2), (GU + g * W2, GV + D2), (g, 0))
    for i in range(9): x = l.L * i / 8; s.bar('wood', l.P(x, 0, y), l.P(x, 0, y + 2.3), 0.07, 0.07, WL, 'az'); s.bar('wood', l.P(x, 0, y + 2.3), (GU, l.p(x)[1], y + 3.9), 0.07, 0.07, WL, 'az')
    for z in (0.05, 1.1, 2.3): l.block(s, 'wood', 0, l.L, -0.04, 0.04, y + z - 0.04, y + z + 0.04, WL, 'az')
    l.sheet(s, 'glass', 0, l.L, y, y + 2.3, 0xaebfc0, -0.05); s.face('glass', [l.P(0, -0.05, y + 2.3), l.P(l.L, -0.05, y + 2.3), (GU, GV + D2, y + 3.86), (GU, GV - D2, y + 3.86)], 0xc6d2d4, (g * 0.8, 0, 1))
    m_ = F((GU - W2, GV + g * D2), (GU + W2, GV + g * D2), (0, g)); s.face('glass', [m_.P(0, -0.05, y), m_.P(4, -0.05, y), m_.P(4, -0.05, y + 2.3), m_.P(2, -0.05, y + 3.86), m_.P(0, -0.05, y + 2.3)], 0xe6cfa0, m_.N)
    for x in (0, 1.0, 2.0, 3.0, 4.0): s.bar('wood', m_.P(x, 0, y), m_.P(x, 0, y + 3.9 - 0.8 * abs(x - 2)), 0.07, 0.07, WL, 'az')
    m_.block(s, 'wood', 0, 4, -0.04, 0.04, y + 2.26, y + 2.34, WL, 'az')
SKG = 0x3f8f63                                                              # (the green covered skips)
for u, v in ((19.6, 30.6), (19.6, 32.8), (19.6, 35.0)): y = gy(u, v); crate(u, v, 2.4, 1.7, 1.25, 0x3a4a44, part='metal'); s.box('metal', u - 1.25, u + 1.25, v - 0.9, v + 0.9, y + 1.25, y + 1.42, SKG)
SU, SV = 25.2, 89.8; y = gy(SU, SV)                                         # (the stage before the end wing, under its cloth)
s.box('wood', SU - 3.4, SU + 3.4, SV - 2.2, SV + 2.2, y - 0.2, y + 0.55, 0x9c7a58, 'b'); post(SU, SV, 3.4, 2.2, y + 1.2)
for a in (-3.2, 3.2):
    for b in (-2.0, 2.0): s.bar('metal', (SU + a, SV + b, y + 0.5), (SU + a, SV + b, y + 4.2), 0.12, 0.12, 0x2d2f34)
s.face('paint', [(SU - 3.5, SV - 2.3, y + 4.1), (SU + 3.5, SV - 2.3, y + 4.1), (SU + 3.5, SV + 2.3, y + 4.9), (SU - 3.5, SV + 2.3, y + 4.9)], 0x3a3d44, (0, -0.1, 1)); s.face('paint', [(SU - 3.5, SV - 2.3, y + 4.08), (SU + 3.5, SV - 2.3, y + 4.08), (SU + 3.5, SV + 2.3, y + 4.88), (SU - 3.5, SV + 2.3, y + 4.88)], 0x8a86b8, (0, 0, -1)); s.face('paint', [(SU - 3.2, SV + 2.0, y + 0.5), (SU + 3.2, SV + 2.0, y + 0.5), (SU + 3.2, SV + 2.0, y + 4.7), (SU - 3.2, SV + 2.0, y + 4.7)], 0x6f69a6, (0, -1, 0))
heart(s, F((SU - 3.2, SV + 1.98), (SU + 3.2, SV + 1.98), (0, -1)), 3.2, y + 1.7, 1.5, 0.02, 0xfaf6ee)
for a in (-2.6, 2.6): s.box('paint', SU + a - 0.35, SU + a + 0.35, SV - 1.9, SV - 1.4, y + 0.55, y + 1.9, 0x24262b, 'b')
def set_(u, v, col=0xf4f3ef, shade=None):                                    # (a table and its chairs, white; a parasol)
    y = gy(u, v); s.lathe('paint', u, v, [(0.45, y + 0.7), (0.46, y + 0.74), (0.0, y + 0.75)], col, 9, cap=False); s.lathe('metal', u, v, [(0.22, y), (0.04, y + 0.05), (0.04, y + 0.7)], 0xb9bcbf, 5, cap=False); post(u, v, 0.45, 0.45, y + 1.0); t = rnd.random() * 6
    for i in range(3):
        a = t + i * 2.09; p, q_ = u + 0.85 * math.cos(a), v + 0.85 * math.sin(a); l = F((p + 0.21 * math.sin(a), q_ - 0.21 * math.cos(a)), (p - 0.21 * math.sin(a), q_ + 0.21 * math.cos(a)), (math.cos(a), math.sin(a)))
        l.block(s, 'paint', 0, l.L, -0.2, 0.2, y + 0.42, y + 0.46, col, 'b'); l.block(s, 'paint', 0, l.L, 0.18, 0.21, y + 0.46, y + 0.86, col, 'b')
        for x in (0.02, l.L - 0.05): l.block(fine, 'metal', x, x + 0.03, -0.18, 0.18, y, y + 0.42, 0xb9bcbf, 'tb')
    if shade:
        s.bar('metal', (u, v, y + 0.7), (u, v, y + 2.9), 0.06, 0.06, 0xe9e6df, 'az'); R = 1.5
        for i in range(8):
            a, b = math.pi * i / 4, math.pi * (i + 1) / 4; p, q_ = (u + R * math.cos(a), v + R * math.sin(a)), (u + R * math.cos(b), v + R * math.sin(b)); s.face('paint', [(*p, y + 2.4), (*q_, y + 2.4), (u, v, y + 2.95)], dim(shade, 0.94 + 0.1 * (i % 2)), (math.cos(a), math.sin(a), 2)); s.face('paint', [(*p, y + 2.39), (*q_, y + 2.39), (u, v, y + 2.94)], dim(shade, 0.8), (0, 0, -1))
SAND = 0xe4d5b5
for v, sh in ((27.0, SAND), (30.4, None), (33.8, SAND), (37.6, None), (41.0, SAND), (54.4, None), (57.0, SAND), (67.4, None), (70.4, SAND), (73.6, None), (76.8, SAND), (80.2, None), (83.6, SAND)): set_(37.6, v, shade=sh)
for u, v in ((14.2, 61.0), (14.2, 65.0), (14.2, 69.4), (14.4, 74.0), (14.2, 78.4)): set_(u, v, 0xe9e2d4, SAND if v in (65.0, 74.0) else None)
for u, v in ((38.4, 25.0), (38.4, 45.4), (38.4, 52.6), (38.4, 65.2), (38.4, 86.6), (13.2, 57.2), (13.2, 81.6), (24.0, 41.8), (20.4, 56.6), (30.0, 92.9), (21.6, 92.9), (27.0, 21.2), (35.2, 25.2)): green(u, v)
yard = lambda v: gy(28, v)
for v in np.arange(30, 84, 4.2): s.face('concrete', [(27.4, v, gy(27.4, v) + 0.015), (30.6, v, gy(30.6, v) + 0.015), (30.6, v + 0.75, gy(30.6, v + 0.75) + 0.015), (27.4, v + 0.75, gy(27.4, v + 0.75) + 0.015)], 0xd8cdc2 if round(v * 10) % 3 else 0xc9cdcd, (0, 0, 1))
def bulbs(p, q_, y0, y1, sag=1.3):
    n = max(6, round(math.dist(p, q_) / 0.9)); Z = [lerp((*p, y0), (*q_, y1), i / n) for i in range(n + 1)]; Z = [(a, b, c_ - sag * 4 * (i / n) * (1 - i / n)) for i, (a, b, c_) in enumerate(Z)]
    for a, b in zip(Z, Z[1:]): s.bar('paint', a, b, 0.025, 0.025, 0x2b2c30, 'az')
    for a in Z[1:-1]: s.lathe('lamp', a[0], a[1], [(0.0, a[2] - 0.2), (0.065, a[2] - 0.12), (0.0, a[2] - 0.02)], 0xffe3ae, 5, cap=False)
for a, b in (((18.2, 24.0), (39.9, 31.0)), ((39.9, 31.0), (22.4, 45.0)), ((22.4, 47.0), (39.9, 53.0)), ((11.1, 58.0), (39.9, 53.0)), ((11.1, 58.0), (39.9, 66.0)), ((11.1, 72.0), (39.9, 66.0)), ((11.1, 72.0), (39.9, 80.0)), ((15.1, 86.0), (39.9, 80.0))): bulbs(a, b, 31.6, 31.4)

# ---------------------------------------------------------------- inside
def shut(l, a=0.0, b=None, gaps=(), top=None):
    """What a car meets of an inner wall, open at its gaps (from, to)."""
    x, b = a, l.L if b is None else b
    for p, q_ in [*sorted(gaps), (b, b)]:
        if p - x > 0.05: both(l.p(x), l.p(p), l.n, top or 29.4)
        x = q_
def room(l, y1, part, col, gaps=(), panes=(), size=1.7, foot=None, sash=COAL, a=0.0, b=None, y0=None):
    """A wall of a room: its doors (from, to, head), its windows (from, to, foot, head)."""
    b = l.L if b is None else b; y0 = FL if y0 is None else y0; got = [rect(p, q_, FL - 1, h) for p, q_, h in gaps] + [pane(k, l, (p + q_) / 2, q_ - p, u_, z_, 0, None, 0.3, 'lit render', WHITE, 3, 1.2, (0xdfe7f6), 1.6, sash) for p, q_, u_, z_ in panes]
    plate(k, l, rect(a, b, y0, y1).difference(unary_union(got)) if got else rect(a, b, y0, y1), part, col, size); shut(l, a, b, [(p, q_) for p, q_, h in gaps])
    if foot is not None:
        x = a
        for p, q_ in [*sorted((p, q_) for p, q_, h in gaps), (b, b)]:
            if p - x > 0.1: l.block(k, 'lit render', x, p, 0, 0.04, FL, FL + 0.12, foot, 'iazb')
            x = q_
def neck(l, d, col, part='lit render', deep=0.35):
    """The wall's own depth at an open door."""
    x = l.at(*d['line'].p(d['s'])); edge(k, l, head(x, d['w'], FL - 0.05, HD, 0, None), -deep, 0, part, col); return (x - d['w'] / 2, x + d['w'] / 2, HD)
def lampshade(u, v, y, r, col, power=5.0, top=None, bulb=0xffe8c0):
    """A big dark tin shade on its wire."""
    top = top or H.ceil; k.bar('lit metal', (u, v, y + 0.4), (u, v, top), 0.02, 0.02, COAL, 'az'); k.lathe('lit metal', u, v, [(r, y), (r * 0.8, y + r * 0.45), (r * 0.25, y + r * 0.72), (0.05, y + r)], col, 14); k.lathe('lamp', u, v, [(0, y + 0.02), (r * 0.72, y + 0.05), (r * 0.72, y + 0.12)], bulb, 12); H.lamps.append((u, v, y - 0.1, power))
def frame_(l, x, y, w, h, cols, o=0.05, rim=0x24262b):
    """A picture: broad fields of paint in a thin frame."""
    l.block(k, 'lit render', x - w / 2 - 0.05, x + w / 2 + 0.05, 0, o, y - 0.05, y + h + 0.05, rim, 'i'); n, m_ = max(2, round(w / 0.4)), max(2, round(h / 0.4)); q_ = rnd.random() * 9
    for i in range(n):
        for j in range(m_): t = (math.sin(i * 0.9 + q_) + math.sin(j * 1.1 - q_ * 2 + i * 0.5)) * 0.25 + 0.5; c_ = cols[min(len(cols) - 1, int(t * len(cols)))]; l.sheet(k, 'lit render', x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n, y + h * j / m_, y + h * (j + 1) / m_, dim(c_, 0.92 + 0.16 * rnd.random()), o + 0.01)
PAINTS = [(0x3b6f8c, 0xe8b7a0, 0xf3e9d8, 0xd1604f), (0xeef0ee, 0x8b9a94, 0x3f5a52), (0xf0a8b8, 0xe9d36a, 0x5b7fb5, 0xf4f0e6), (0x26282d, 0xd8d2c4, 0x9a8c78), (0xd98f52, 0x7fa9a3, 0xf2e6cf), (0x8c6fa8, 0xf2c7d3, 0x48506e)]

# ---- between Riia and the yard: the way through, the bookshop to one side, the café to the other
RA, RB_, RC, RD, Y0, Y1 = 11.0, 27.4, 42.6, 54.2, 0.1, 19.15                 # (its cross walls)
FLOORB = lambda i, j: (0x6d7f8c, 0x687a87)[(i + j) % 2]; CONC = lambda i, j: (0x97938c, 0x928e87)[(i + j) % 2]
shop, way_, caf = box(RA, Y0, RB_, Y1), box(RB_, Y0, RC, Y1), box(RC, Y0, RD, Y1)
hall(box(RA, 0, RD, Y0), 'lit slabs', 0x8d8f90, None); hall(shop, 'lit concrete', FLOORB, 0xeceae4, size=1.4); hall(way_, 'lit concrete', CONC, 0xe9e6df, size=1.4); hall(caf, 'lit strips', lambda i, j: (0x9a7650, 0x92704b)[(i + j) % 2], 0xe9e6df, size=1.1)
BK = [F((RA, Y1), (RB_, Y1), (0, -1)), F((RB_, Y1), (RC, Y1), (0, -1)), F((RC, Y1), (RD, Y1), (0, -1))]; dg = neck(BK[1], D9, 0xeceae4)
room(BK[0], CL, 'lit render', 0xf1efe9, foot=COAL); room(BK[1], CL, 'lit oldbrick', 0xf4e6de, [dg], foot=None); room(BK[2], CL, 'lit render', 0x47606a, foot=COAL)
room(F((RA, Y0), (RA, Y1), (1, 0)), CL, 'lit render', 0xf1efe9, foot=COAL); room(F((RD, Y0), (RD, Y1), (-1, 0)), CL, 'lit oldbrick', 0xf4e6de)
GP = [(1.4, 6.6), (11.2, 16.6)]                                              # (two openings in each cross wall, their frames red steel)
REDS = 0xc22f33
for u in (RB_, RC):
    for g in (-1, 1): room(F((u + g * 0.11, Y0), (u + g * 0.11, Y1), (g, 0)), CL, 'lit render', 0xf4f2ec, [(a, b, 28.5) for a, b in GP], foot=COAL)
    for a, b in GP:
        for q_ in (a, b): k.box('lit metal', u - 0.16, u + 0.16, Y0 + q_ - 0.1, Y0 + q_ + 0.1, FL, 28.5, REDS, 'b'); 
        k.box('lit metal', u - 0.16, u + 0.16, Y0 + a - 0.1, Y0 + b + 0.1, 28.42, 28.66, REDS)
        l = F((u, Y0), (u, Y1), (1, 0)); jambs(l, a, b, -0.16, 0.16, 29.4)
for u in (17.0, 22.2, 33.0, 47.4):                                            # (the factory's own beams over it all, painted red)
    k.box('lit metal', u - 0.11, u + 0.11, Y0, Y1, CL - 0.34, CL, REDS, 't')
for u, v in ((17.0, 9.6), (22.2, 9.6), (47.4, 9.6)): k.box('lit metal', u - 0.12, u + 0.12, v - 0.12, v + 0.12, FL, CL - 0.34, REDS, 'tb'); post(u, v, 0.16, 0.16, CL)
for v in (3.0, 7.4, 11.8, 16.2):
    strip(k, (RA + 1.2, v), (RB_ - 1.2, v), CL - 0.36, 0.1, 1.5); strip(k, (RB_ + 1.6, v), (RC - 1.6, v), CL - 0.03, 0.12, 1.6)
for u, v in ((45.0, 4.0), (49.8, 4.0), (45.0, 9.6), (50.0, 9.6), (45.0, 15.4), (50.0, 15.4)): lampshade(u, v, 27.7, 0.42, 0x3f5a52, 5.5)
# the way: posters on the brick, benches, the plan of the house on the wall
l = BK[1]
for u, c_ in ((40.6, 0), (38.0, 2)): frame_(l, l.at(u, 0), 26.4, 1.2, 1.7, PAINTS[c_])
for u in (28.9,): frame_(l, l.at(u - 0.2, 0) , 26.4, 0.9, 1.4, PAINTS[4])
for g, u in ((1, RB_ + 0.11), (-1, RC - 0.11)):
    l = F((u, Y0), (u, Y1), (g, 0)); bench(k, *l.p(8.9, 0.42), (0, 1), 2.6, 0xc99b6a); letters(k, l, 8.9, 27.9, 'BIBLIOTEEK' if g > 0 else 'PUHVET', 0.42, COAL, 0.03, 'lit render'); [frame_(l, 8.9 + (i - 1) * 1.05, 26.55, 0.8, 1.1, PAINTS[(i + (g > 0) * 3) % 6]) for i in range(3)]
for u, v in ((28.2, 7.6), (28.2, 18.3), (41.8, 0.9 + 6.8), (41.8, 18.3)): plant(k, u, v, 1.4)
# the bookshop: shelves right round, low tables, the records in the corner, a green sofa
shelf(k, F((RA, Y0), (RA, Y1), (1, 0)), 1.6, 17.8, 'books', 0.42, 6, back=0xe9dcc4); shelf(k, BK[0], 0.8, 15.6, 'books', 0.42, 6, back=0xe9dcc4)
l = F((RB_ - 0.11, Y0), (RB_ - 0.11, Y1), (-1, 0)); shelf(k, l, 7.0, 10.8, 'books', 0.38, 5, back=0xe9dcc4)
for a, b in (((15.2, 14.6), (21.2, 14.6)),): gondola(k, a, b, 'books', 3); post((a[0] + b[0]) / 2, a[1], (b[0] - a[0]) / 2, 0.45, FL + 1.6)
for u, v in ((14.2, 9.6), (19.6, 9.6)): stack(k, u, v, (1, 0), 2.2, 1.0, 'books'); post(u, v, 1.1, 0.5, FL + 1.0)
sofa(k, 13.6, 2.0, (-1, 0), 2.0, 0x5f7a3c); sofa(k, 16.4, 2.0, (-1, 0), 0.95, 0xa8764a); table(k, 15.0, 3.3, (1, 0), 0.9, 0.5, 0xf0ece4, 0.42); board(k, BK[0], BK[0].at(19.0, 0), 28.1, 'RAAMATUD  ·  VINÜÜL', 0.3, COAL, 0xfff3df, 0.02, 0.3, 0.06, 'lit render')
# the café: a counter along the end wall, a green tiled band, tables by the window
l = F((RD, Y0), (RD, Y1), (-1, 0)); l.sheet(k, 'lit pavers', 8.0, 17.4, FL + 1.0, FL + 2.0, 0x3f6a55, 0.03); shelf(k, l, 8.4, 17.0, 'home', 0.3, 2, FL + 1.9, 0.42, 0xc99b6a, ends=False)
q_ = F((RD, Y0 + 7.8), (RD, Y0 + 17.4), (-1, 0)); counter(k, q_, 0.2, 9.4, 0xc99b6a, 0x3b3d42, 1.5, 2.2, 1.05, 'lit boards'); post(*q_.p(4.8, 1.1), 4.7, 1.15, FL + 1.4, q_.d); letters(k, l, 12.7, 28.0, 'PUHVET', 0.44, 0xffe2b0, 0.05, 'lamp', 0, BOLD, True)
for x in (0.8, 3.4): q_.block(k, 'lit render', x, x + 0.8, 1.6, 2.1, FL + 1.11, FL + 1.55, 0xd9dcdc if x < 1 else 0xe9c9a0, 'b')
for u, v in ((51.6, 2.4), (52.2, 5.4), (48.8, 2.0), (49.4, 17.4), (52.2, 17.6 + 0.2), (44.2, 1.9)): cafe(k, u, v, 0x3b3d42, 3)

# ---- Kolm Tilli: white ribs and patterned tiles at the bar, brick, dark steel, long sofas, a red refrigerator
with zone('b'):
    k = kit('in')
    KU0, KU1, KV0, KV1 = 40.35, 54.2, 44.0, 66.4; PINK = 0xf0ddd4
    kt = box(KU0, KV0, KU1, KV1); hall(box(40, KV0, KU0, KV1), 'lit wood', 0x9a7650, None); hall(kt, 'lit strips', lambda i, j: (0x86643f, 0x7e5d3a, 0x826140)[(i * 2 + j) % 3], 0xe6ded5, size=1.0)
    L4 = [F((KU0, KV0), (KU0, KV1), (1, 0)), F((KU1, KV0), (KU1, KV1), (-1, 0)), F((KU0, KV0), (KU1, KV0), (0, 1)), F((KU0, KV1), (KU1, KV1), (0, -1))]
    gl = [neck(L4[0], d, 0xe0cec4, 'lit oldbrick') for d in (D7, D72)]; wins = [(a, b, 25.95, 28.2) for a, b in ((8.0, 10.2), (11.6, 13.8), (0.5, 2.3))]
    room(L4[0], CL, 'lit oldbrick', 0xf0ded4, gl, wins); room(L4[1], CL, 'lit render', PINK); room(L4[2], CL, 'lit oldbrick', 0xf0ded4); room(L4[3], CL, 'lit render', PINK, foot=COAL)
    bar_ = F((KU1, 51.0), (KU1, 60.4), (-1, 0))
    for i in range(47): a = bar_.L * i / 47; bar_.block(k, 'lit render', a, a + 0.13, 0, 0.05, FL + 1.0, CL - 0.9, 0xf4f2ee, 'ib'); 
    bar_.sheet(k, 'lit render', 0, bar_.L, FL, CL - 0.9, 0xe2dfda, 0.012); strip(k, bar_.p(0.2, 0.3), bar_.p(bar_.L - 0.2, 0.3), CL - 0.95, 0.08, 1.6, 0xeaf6ff)
    counter(k, bar_, 0.3, 9.1, 0xe7e3da, 0x3a3430, 1.9, 2.6, 1.1, 'lit render'); post(*bar_.p(4.7, 1.35), 4.45, 1.4, FL + 1.5, bar_.d)
    for i in range(22):                                                          # (its patterned tiles: a dark star in each)
        for j in range(3):
            a, z = 0.3 + 8.8 * (i + 0.5) / 22, FL + 0.18 + 0.36 * j; P_ = [bar_.P(a + r_ * math.cos(t * math.pi / 4), 2.62, z + r_ * math.sin(t * math.pi / 4)) for t in range(8) for r_ in ((0.17 if t % 2 == 0 else 0.07),)]
            for t in range(0, 8, 2): k.face('lit render', [bar_.P(a, 2.62, z), P_[t - 1], P_[t], P_[t + 1]], 0x4a4f58 if (i + j) % 2 else 0x7a7470, bar_.N)
    for y in (1.35, 1.8): bar_.block(k, 'lit wood', 0.6, 8.8, 0.05, 0.32, FL + y, FL + y + 0.04, 0x5a4030, 'i')
    for y in (1.39, 1.84):
        for x in np.arange(0.7, 8.7, 0.17):
            if rnd.random() < 0.85: c_ = rnd.choice((0x3f5a3c, 0x7a4a2c, 0xd9c9a0, 0x8fb0b8, 0x51302a, 0xe6e2d6, 0xb0703c)); k.lathe('lit render', *bar_.p(x, 0.19), [(0.045, FL + y), (0.045, FL + y + 0.2), (0.016, FL + y + 0.27), (0.016, FL + y + 0.34)], c_, 5, cap=False)
    letters(k, bar_, 4.7, CL - 0.72, 'KOLM TILLI', 0.42, 0xeafcff, 0.06, 'lamp', 0, BOLD, True); H.lamps.append((*bar_.p(4.7, 0.6), CL - 0.8, 3.0))
    k.box('lit paint', KU1 - 0.95, KU1 - 0.1, 60.7, 61.6, FL, FL + 2.05, 0xc0262c, 'b'); k.box('lamp', KU1 - 0.97, KU1 - 0.95, 60.8, 61.5, FL + 0.4, FL + 1.6, 0xeaf4ff, 'e'); H.lamps.append((KU1 - 1.4, 61.1, FL + 1.2, 0.8)); post(KU1 - 0.5, 61.15, 0.48, 0.48, FL + 2.1)
    def basket(u, v, y, r=0.5):                                                  # (a lamp of woven cane)
        k.bar('lit metal', (u, v, y + r * 1.2), (u, v, H.ceil), 0.02, 0.02, COAL, 'az'); R = [(0.3, 0.0), (0.85, 0.2), (1.0, 0.5), (0.8, 0.9), (0.35, 1.2)]
        for i in range(14):
            a = 2 * math.pi * i / 14
            for (p, z), (q2, z2) in zip(R, R[1:]): k.bar('lit wood', (u + r * p * math.cos(a), v + r * p * math.sin(a), y + r * z), (u + r * q2 * math.cos(a + 0.12), v + r * q2 * math.sin(a + 0.12), y + r * z2), 0.03, 0.03, 0xb98a5a, 'az')
        k.lathe('lamp', u, v, [(0, y + 0.2), (0.1, y + 0.3), (0, y + 0.42)], 0xffd9a0, 8); H.lamps.append((u, v, y - 0.05, 4.5))
    for u, v in ((50.4, 53.0), (50.4, 55.7), (50.4, 58.4), (44.0, 46.4), (43.8, 64.6), (49.2, 64.4)): basket(u, v, 27.55)
    for v in (50.2, 53.4, 56.6, 59.8): k.bar('lit metal', (46.0, v, 27.9), (46.0, v, CL), 0.02, 0.02, COAL, 'az'); k.lathe('lamp', 46.0, v, [(0, 27.62), (0.07, 27.72), (0.03, 27.88)], 0xffdca6, 7); H.lamps.append((46.0, v, 27.6, 3.4))
    # the stair to the rooms above in the corner, behind its dark rail
    for i in range(12): k.box('lit wood', 47.0 + i * 0.3, 47.3 + i * 0.3, KV0, KV0 + 1.5, FL + 0.19 * max(0, i - 1), FL + 0.19 * (i + 1), 0x6d4f38, 'b')
    k.bar('lit metal', (47.0, KV0 + 1.55, FL + 1.0), (50.6, KV0 + 1.55, FL + 3.3), 0.07, 0.06, 0x24262b); post(48.8, KV0 + 0.8, 1.85, 0.85, 29.0)
    for i in range(19): u = 47.05 + i * 0.196; z = FL + 0.19 * (1 + (u - 47) / 0.3); k.bar('lit metal', (u, KV0 + 1.55, z - 0.1), (u, KV0 + 1.55, z + 0.86), 0.025, 0.025, 0x24262b, 'az')
    def feast(u, v, col, w=1.6):                                                # (a table for six with plates and glasses, a long sofa behind it)
        table(k, u, v, (1, 0), w, 0.8, 0x8a6242); post(u, v, w / 2, 0.5, FL + 1.0)
        for a in np.arange(-w / 2 + 0.3, w / 2, 0.52):
            for g in (-1, 1): k.lathe('lit render', u + a, v + g * 0.24, [(0.12, FL + 0.745), (0.13, FL + 0.76), (0, FL + 0.757)], 0x3a3d42 if g > 0 else 0xf4f1ea, 8, cap=False); k.lathe('lit render', u + a + 0.17, v + g * 0.12, [(0.035, FL + 0.745), (0.008, FL + 0.76), (0.008, FL + 0.84), (0.04, FL + 0.88), (0.035, FL + 0.97)], 0xe4eaec, 6, cap=False)
            chair(k, u + a, v + (0.72 if col is None else -0.72) , (1, 0) if col is None else (-1, 0), 0x2c2e33)
        if col is not None: sofa(k, u, v + 0.95, (1, 0), w + 0.4, col)
    feast(43.6, 65.0 - 0.1, 0x8d8a84); feast(46.6, 65.0 - 0.1, 0x8d8a84); feast(49.8, 65.0 - 0.1, 0x6d7a62)
    for x in np.arange(0.9, 9.0, 0.95): a, b = bar_.p(x, 3.05); k.lathe('lit wood', a, b, [(0.17, FL + 0.74), (0.18, FL + 0.79), (0, FL + 0.8)], 0x7a4f33, 9, cap=False); k.lathe('lit metal', a, b, [(0.16, FL), (0.03, FL + 0.03), (0.03, FL + 0.74)], 0x24262b, 6, cap=False)
    post(*bar_.p(4.7, 3.05), 4.2, 0.2, FL + 1.0, bar_.d)
    for v in (52.0, 55.6, 59.2): cafe(k, 48.9, v, 0x2c2e33, 4)
    for u, v in ((52.6, 46.4), (52.6, 48.8), (41.7, 45.3)): cafe(k, u, v, 0x2c2e33, 3)
    for u, v in ((53.4, 63.0), (41.0, 55.2)): plant(k, u, v, 1.6)
    l = L4[1]; [frame_(l, l.at(KU1, v), 26.6, 1.1, 1.3, PAINTS[c_]) for v, c_ in ((46.0, 4), (48.2, 1), (63.4, 5))]
    for v in (45.6, 57.2): leaves(k, 40.8, v, 28.2, 0.8)

# ---- Armastuse saal: the bare old factory, paint flaking off its pillars and beams, big tin lamps, armchairs, green, blue and pink light
with zone('c'):
    k = kit('in')
    AU0, AU1, GU1, AV0, AV1 = 11.35, 28.2, 39.6, 94.95, 105.95
    FLAKE = [0x8d897d, 0xc9c0ae, 0x77776f, 0xb3a690, 0x94a096, 0x9c8a76]; BASE = 0xaaa292
    def flake(face_, a, y, r_):
        """A place where the paint has come off, ragged, in it an older coat."""
        c, h_, q = rnd.choice(FLAKE), rnd.random() * 6, [0.62 + 0.5 * rnd.random() for _ in range(11)]
        for f, o_, d in ((1.0, 0.012, c), (0.55, 0.02, rnd.choice(FLAKE))): face_([(a + r_ * f * q[i] * 1.25 * math.cos(h_ + 2 * math.pi * i / 11), y + r_ * f * q[i] * math.sin(h_ + 2 * math.pi * i / 11)) for i in range(11)], o_, d)
    WOODB = lambda i, j: ((0x846440, 0x7a5c3a, 0x8b6b46)[(i * 7 + j * 3) % 3])
    hall(box(AU0, 94.6, GU1, AV0), 'lit slabs', 0x77746c, None); hall(box(AU0, AV0, AU1, AV1), 'lit strips', WOODB, None, size=0.8); tiles(k, 'lit render', box(AU0, AV0, AU1, AV1), CL, 1.4, 0x8b8579, -1)
    for _ in range(46): flake(lambda P_, o_, c: k.face('lit render', [(a, b, CL - o_) for a, b in P_], dim(c, 0.85), (0, 0, -1)), AU0 + 1 + 14.8 * rnd.random(), AV0 + 1 + 9 * rnd.random(), 0.25 + 0.5 * rnd.random())
    q0 = [F((AU0, AV0), (AU1, AV0), (0, 1)), F((AU0, AV1), (AU1, AV1), (0, -1)), F((AU0, AV0), (AU0, AV1), (1, 0)), F((AU1 - 0.11, AV0), (AU1 - 0.11, AV1), (-1, 0))]
    def raw(l, gaps=(), panes=()):
        got = [rect(p, q_, FL - 1, h) for p, q_, h in gaps] + [pane(k, l, (p + q_) / 2, q_ - p, y, z, 0, None, 0.35, 'lit render', 0x6f665a, 2, 1.1, (0x2f3a52), 0.5, 0x2a2622) for p, q_, y, z in panes]; w_ = rect(0, l.L, FL, CL).difference(unary_union(got)) if got else rect(0, l.L, FL, CL)
        plate(k, l, w_, 'lit render', BASE, 1.2)
        for _ in range(int(l.L * 2.6)):
            a, y, r_ = 0.5 + (l.L - 1) * rnd.random(), FL + 0.4 + 2.9 * rnd.random(), 0.16 + 0.42 * rnd.random() ** 1.5
            if w_.buffer(-r_ * 1.45).contains(Point(a, y)): flake(lambda P_, o_, c: k.face('lit render', [l.P(p, o_, q_) for p, q_ in P_], c, l.N), a, y, r_)
        shut(l, 0, l.L, [(p, q_) for p, q_, h in gaps])
    OP = (1.0, 6.6)                                                             # (the opening to the gallery)
    raw(q0[0], [neck(q0[0], D6, 0x8f8b80)], [(9.2, 11.2, 25.95, 28.2), (12.6, 14.6, 25.95, 28.2)]); raw(q0[1], (), [(a, a + 1.5, 26.2, 28.3) for a in (1.6, 5.6, 9.6, 13.6)]); raw(q0[2]); raw(q0[3], [(*OP, 28.5)])
    for u in (16.6, 22.4):
        for v in (100.9,):
            k.box('lit render', u - 0.3, u + 0.3, v - 0.3, v + 0.3, FL, CL - 0.4, BASE, 'tb')
            for l in sides([(u - 0.3, v - 0.3), (u + 0.3, v - 0.3), (u + 0.3, v + 0.3), (u - 0.3, v + 0.3)]):
                for y in (FL + 0.6, FL + 1.3, FL + 2.0, FL + 2.7): flake(lambda P_, o_, c: k.face('lit render', [l.P(min(0.6, max(0, p)), o_ * 0.6, q_) for p, q_ in P_], c, l.N), 0.1 + 0.4 * rnd.random(), y + 0.3 * rnd.random(), 0.14 + 0.22 * rnd.random())
            post(u, v, 0.33, 0.33, CL)
        k.box('lit render', u - 0.24, u + 0.24, AV0, AV1, CL - 0.42, CL, 0x8f897c, 'tns')
    k.box('lit render', AU0, AU1, 100.68, 101.12, CL - 0.5, CL, 0x8b8579, 'tew')
    for u in (14.2, 19.5, 25.2): lampshade(u, 97.6, 27.75, 0.55, 0x2d3032, 7.5, bulb=0xffe0b0); lampshade(u, 103.4, 27.75, 0.45, 0x2d3032, 3.6, bulb=0xffe0b0)
    def glowline(l, a, b, y, col, tint, o=0.06):                                  # (a coloured tube at a wall's foot, and the wall it colours)
        l.block(k, 'lamp', a, b, o, o + 0.08, y, y + 0.08, col, 'i', lit=True); n = max(1, round((b - a) / 0.32))
        for i in range(n):
            for j in range(5): k.face('lit render', [l.P(a + (b - a) * p, 0.02, y + z) for p, z in ((i / n, 0.45 * j), ((i + 1) / n, 0.45 * j), ((i + 1) / n, 0.45 * (j + 1)), (i / n, 0.45 * (j + 1)))], mixed(tint, BASE, min(1, j / 4.4 + 0.75 * abs(2 * (i + 0.5) / n - 1) ** 2)), l.N, True)
    glowline(q0[2], 5.4, 10.6, FL + 0.25, 0x9affc4, 0x4fae83); glowline(q0[1], 7.4, 9.3, FL + 0.25, 0x8fc4ff, 0x4d78b8); glowline(q0[1], 11.4, 13.3, FL + 0.25, 0xff9fd8, 0xb0588f); glowline(q0[3], 7.4, 10.7, FL + 0.25, 0xff9fd8, 0xb0588f)
    k.lathe('lit metal', 24.8, 100.9, [(0.0, 27.6), (0.18, 27.65), (0.26, 27.86), (0.18, 28.07), (0.0, 28.12)], 0xe6ecf2, 12); k.bar('lit metal', (24.8, 100.9, 28.1), (24.8, 100.9, CL - 0.4), 0.02, 0.02, COAL, 'az')
    ARM = (0x8a7a4a, 0xb4503a, 0x3f7f86, 0x7d5a78, 0x9a6a3c, 0x57703f)
    for i, (u, v, w_) in enumerate(((12.9, 103.0, (0, 1)), (12.9, 104.6, (0, 1)), (15.2, 103.2, (0, -1)), (18.9, 104.9, (1, 0)), (20.4, 104.9, (1, 0)), (19.0, 102.9, (-1, 0)), (24.4, 104.9, (1, 0)), (26.0, 104.9, (1, 0)))): sofa(k, u, v, w_, 0.95, ARM[i % 6])
    for u, v in ((14.0, 103.9), (19.8, 103.9), (25.2, 103.6)): k.lathe('lit wood', u, v, [(0.42, FL + 0.45), (0.42, FL + 0.5), (0, FL + 0.5)], 0x6a4a32, 10, cap=False); k.lathe('lit wood', u, v, [(0.05, FL), (0.05, FL + 0.45)], 0x4a3424, 5, cap=False); k.lathe('lamp', u, v, [(0, FL + 0.5), (0.05, FL + 0.52), (0, FL + 0.62)], 0xffc980, 6); H.lamps.append((u, v, FL + 0.75, 0.9)); post(u, v, 0.45, 0.45, FL + 1)
    table(k, 22.4, 104.6, (1, 0), 1.7, 0.6, 0x2c2e33, 0.95); post(22.4, 104.6, 0.9, 0.4, FL + 1.3); [k.lathe('lit render', 22.4 + a, 104.6, [(0.2, FL + 0.95), (0.2, FL + 0.99), (0, FL + 0.99)], 0x1c1d20, 12, cap=False) for a in (-0.5, 0.5)]
    for u, v in ((12.2, 101.2), (27.3, 105.2), (17.0, 105.3)): plant(k, u, v, 1.8)
    heart(k, q0[2], 3.0, FL + 1.2, 1.3, 0.04, 0xf2efe6, 'lit render')
    # ---- the gallery: white walls, a grey floor, pictures, one hung close on black mesh
    hall(box(AU1, AV0, GU1, AV1), 'lit concrete', lambda i, j: (0xa09e98, 0x9b9993)[(i + j) % 2], 0xf2f1ed, size=1.3)
    q1 = [F((AU1, AV0), (GU1, AV0), (0, 1)), F((AU1, AV1), (GU1, AV1), (0, -1)), F((AU1 + 0.11, AV0), (AU1 + 0.11, AV1), (1, 0)), F((GU1, AV0), (GU1, AV1), (-1, 0))]
    room(q1[0], CL, 'lit render', 0xf6f5f1, [neck(q1[0], D8, 0xf0efeb)], [(8.6, 10.4, 25.95, 28.2)]); room(q1[1], CL, 'lit render', 0xf6f5f1); room(q1[2], CL, 'lit render', 0xf6f5f1, [(*OP, 28.5)]); room(q1[3], CL, 'lit render', 0xf6f5f1)
    jambs(F((AU1, AV0), (AU1, AV1), (1, 0)), *OP, -0.11, 0.11, 29.4); k.box('lit metal', AU1 - 0.13, AU1 + 0.13, AV0 + OP[0] - 0.08, AV0 + OP[1] + 0.08, 28.45, 28.65, COAL)
    for y in OP: k.box('lit metal', AU1 - 0.13, AU1 + 0.13, AV0 + y - 0.07, AV0 + y + 0.07, FL, 28.5, COAL, 'b')
    l = q1[1]
    for x in np.arange(0.5, 5.0, 0.3): l.block(k, 'lit metal', x, x + 0.03, 0.08, 0.11, FL + 0.3, 28.6, 0x24262b, 'tb')
    for y in np.arange(FL + 0.3, 28.6, 0.3): l.block(k, 'lit metal', 0.5, 4.85, 0.08, 0.11, y, y + 0.03, 0x24262b, 'az')
    for i, (x, y, w_, h_) in enumerate(((1.1, 25.9, 0.8, 1.0), (2.2, 25.7, 0.9, 1.2), (3.4, 25.8, 1.0, 0.8), (4.4, 25.9, 0.6, 1.1), (1.2, 27.1, 0.9, 0.7), (2.5, 27.15, 1.1, 1.0), (3.9, 26.9, 0.9, 1.2))): frame_(l, x, y, w_, h_, PAINTS[i % 6], 0.15, 0xf4f1ea if i % 2 else 0x24262b)
    for i, x in enumerate((6.6, 9.4)): frame_(l, x, 26.0, 1.7, 1.9, PAINTS[(i * 2) % 6], 0.05, 0xe9e2d2)
    for i, v in enumerate((2.0, 5.2, 8.4)): frame_(q1[3], v, 25.9, 2.0, 1.8, PAINTS[(i + 1) % 6], 0.05, 0xe9e2d2)
    frame_(q1[2], 8.8, 26.0, 1.8, 1.7, PAINTS[5], 0.05, 0xe9e2d2)
    for u, v in ((36.6, 100.9), (31.4, 103.7)): k.box('lit render', u - 0.35, u + 0.35, v - 0.35, v + 0.35, FL, FL + 0.95, 0xfafaf7, 'b'); post(u, v, 0.4, 0.4, FL + 1.6)
    k.lathe('lit render', 36.6, 100.9, [(0.1, FL + 0.95), (0.26, FL + 1.2), (0.12, FL + 1.45), (0.2, FL + 1.6), (0, FL + 1.7)], 0xc9694a, 10); k.lathe('lit render', 31.4, 103.7, [(0.18, FL + 0.95), (0.3, FL + 1.15), (0.08, FL + 1.5), (0, FL + 1.52)], 0x5f8f96, 10)
    for v in (96.4, 104.6): strip(k, (AU1 + 1.0, v), (GU1 - 1.0, v), CL - 0.03, 0.08, 1.5)
    strip(k, (38.2, AV0 + 1.6), (38.2, AV1 - 1.6), CL - 0.03, 0.08, 1.5)

H.base = [(list(shop.union(way_).union(caf).exterior.coords)[:-1], FL, CL), (list(kt.exterior.coords)[:-1], FL, CL), (list(box(AU0, AV0, GU1, AV1).exterior.coords)[:-1], FL, CL)]; H.banked = True
finish(ground=24.9, power=1.25, free=RING, zones={'a': (32, 9.5, 27, 27), 'b': (47, 55, 27, 16), 'c': (25.5, 100.4, 27, 18)})
