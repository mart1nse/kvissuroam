"""The long barn at Ringraja tee 21 with its yards (2 Jan 2027): concrete blocks below, dark upright boards above, 70 m of dark profiled steel. Its shape is the Land Board's 3D house and
2024 laser flight; doors, hatch, buttresses, vents, the pen of old rails, the strutted pole and the heap of blocks are after Martin's four street pictures of June 2023 and the straight
photo. Guessed: the west side, where a small door and two hatches are set.    python ringrajabarn.py (bpy 5.3.1, 3 s)"""
import numpy as np

from eastkit import G, East, Site, dim, mixed

S = Site('ringrajabarn', (8970, 4060), 0.0); E = East(S); rr = np.random.RandomState(3)
BOARD, BLOCK, ROOF = 0x57473f, 0xd2c8b4, 0x4b4745
R, w = E.home(1042, 8970.9, 4071.3, wall=BLOCK, part='ashlar', roof=(ROOF, 'seam'), gable=(BOARD, 'upright', 2.35), plinth=None, eaves=.7, verge=.45, gut=None, fascia=0x4f443e, W={
    2: 'g7.4-12@0-4.5/5b4a45 v9.6-10.4@6.9-7.7 b2.7-3.5@.5-1.7/3c3634 b13.2-14.2@.5-1.7/3c3634', 0: 'b8-11.6@0-3.5/56443d v9.4-10.2@7-7.6',
    3: 'b20-21@.1-2/5b4c42 w34-35.2@1-1.7 w48-49.2@1-1.7', 1: 'w12-13.2@1-1.7 w30-31.2@1-1.7 w52-53.2@1-1.7'})
k, f = E.k, E.f
T = E.of(w[2]); g = G(*E.xz(w[2], 9.7, .5)); F = T.small()                                     # the south door: its steel frame, the wicket in it, the plate beside it
for s0, s1, y0, y1 in ((7.15, 7.4, 0, 4.75), (12, 12.25, 0, 4.75), (7.4, 12, 4.5, 4.75)): T.box('metal', s0, s1, 0, .06, g + y0, g + y1, 0x8d8a84, 'n')
for s0, s1, y0, y1 in ((9.5, 9.57, .1, 2.1), (10.33, 10.4, .1, 2.1), (9.5, 10.4, 2.1, 2.17)): T.box('paint', s0, s1, -.1, -.05, g + y0, g + y1, 0xeae7e0, 'n')
F.box('metal', 12.7, 13.2, .02, .04, g + 2.9, g + 3.25, 0xf0eee8, 'n'); F.tube('metal', [(10.25, -.06, g + 1.0), (10.25, 0, g + 1.0), (10.15, 0, g + 1.0)], .012, 0x3a3a3b, 4)
S.ground('pavers', *[E.xz(w[2], s, o) for s, o in ((6.6, 0), (12.8, 0), (13, 3.6), (6.3, 3.6))])
T = E.of(w[0]); g = G(*E.xz(w[0], 9.8, .5))                                                    # the north door between its two stacks of blocks
for s0 in (6.8, 11.75):
    for i in range(6): a = .04 * rr.rand(); T.box('concrete', s0 + a, s0 + 1.05 + a, 0, .75 + a, g - .2 + .55 * i, g + .33 + .55 * i, dim(BLOCK, .9 + .12 * rr.rand()), '')
for s in (8.06, 9.8): T.box('wood', s - .05, s + .05, -.1, 0, g, g + 3.5, dim(BOARD, .8), 'n')
for y in (.5, 2.9): T.box('wood', 8.1, 11.5, -.1, -.04, g + y, g + y + .14, dim(BOARD, .8), 'n')
for j, n in ((1, 14), (3, 14)):                                                                # buttresses down the long sides
    T = E.of(w[j])
    for i in range(1, n):
        s = w[j]['L'] * i / n; q = G(*E.xz(w[j], s, .4)); T.face('concrete', [(s - .2, 0, q + 1.7), (s + .2, 0, q + 1.7), (s + .2, .55, q + .1), (s - .2, .55, q + .1)], dim(BLOCK, .93), (0, 1.6, .5))
        for u in (-1, 1): T.face('concrete', [(s + .2 * u, 0, q - .2), (s + .2 * u, .55, q - .2), (s + .2 * u, .55, q + .1), (s + .2 * u, 0, q + 1.7)], dim(BLOCK, .86), (u, 0, 0))
        T.face('concrete', [(s - .2, .55, q - .2), (s + .2, .55, q - .2), (s + .2, .55, q + .1), (s - .2, .55, q + .1)], BLOCK, (0, 1, 0))
p, q = [E.xz(w[j], 9.9) for j in (0, 2)]; L = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** .5; T = S.turn(k, p, np.degrees(np.arctan2(q[1] - p[1], q[0] - p[0])), f)
y = max(R.Y(a, *c) for a in R.P for c in a[2].exterior.coords) + .06; T.tube('metal', [(-.4, 0, y), (L + .4, 0, y)], .16, dim(ROOF, 1.05), 5)
for u in (6, 20, 34, 48, 62): T.box('metal', u - .45, u + .45, -.35, .35, y - .3, y + .55, dim(ROOF, .9), 'b'); T.box('metal', u - .55, u + .55, -.48, .48, y + .55, y + .62, ROOF, '')
for u in (13, 27, 41, 55):                                                                     # raised lights along the ridge
    for v in (-1, 1): T.face('milk', [(u - 2.6, v * 1.5, y - .9), (u + 2.6, v * 1.5, y - .9), (u + 2.6, 0, y + .28), (u - 2.6, 0, y + .28)], 0xdfe2de, (0, v, 1.2))
    for v in (-2.6, 2.6): T.face('metal', [(u + v, -1.5, y - .9), (u + v, 1.5, y - .9), (u + v, 0, y + .28)], dim(ROOF, 1.1), (v, 0, 0))

S.ground('gravel', (8958, 4107), (8990, 4108), (8984, 4127), (8976, 4130), (8962, 4124), (8955, 4115)); S.ground('gravel', (8966, 4036), (8984, 4036), (8996, 4024), (8996, 4012), (8984, 4016), (8970, 4022), (8962, 4031))
T, g = E.put(8984.5, 4109.5); T.tube('wood', [(0, 0, g - .3), (0, 0, g + 9)], .13, 0x85796b, 7); T.tube('wood', [(.1, .1, g + 7.6), (2.6, 3.6, g - .2)], .11, 0x8f8272, 6); S.post(8984.5, 4109.5, .16, g + 9); S.post(8987.1, 4113.1, .14, g + 3)
T.box('wood', -.9, .9, -.05, .05, g + 8.5, g + 8.62, 0x7a6e60, ''); T.box('metal', -.28, .28, -.34, -.12, g + 1.1, g + 1.9, 0xeceae4, '')
for u in (-.8, 0, .8): T.small().lathe('metal', u, 0, [(.05, g + 8.62), (.05, g + 8.78), (.01, g + 8.82)], 0x9a948a, 6)
for i in range(26):                                                                            # the heap of blocks
    a, b = rr.normal(0, 1.5), rr.normal(0, 1.1); x, z = 8958.5 + a, 4028.5 + b; T, g = E.put(x, z, rr.rand() * 180); h = max(0, 1.25 - .5 * (a * a + b * b) ** .5) * rr.rand(); T.box('concrete', -.5, .5, -.25, .25, g + h - .1, g + h + .42, mixed(BLOCK, 0x9a8f80, rr.rand() * .6), 'b')
S.post(8958.5, 4028.5, 2.1, G(8958.5, 4028.5) + 1)
X = [(8960, 3986.5), (8971.5, 3986), (8972, 3997.5), (8960.5, 3998)]                            # the pen of old grey rails
for (ax, az), (bx, bz) in zip(X, X[1:] + X[:1]):
    for i in range(4):
        t0, t1 = i / 4, (i + 1) / 4; a, b = (ax + (bx - ax) * t0, az + (bz - az) * t0), (ax + (bx - ax) * t1, az + (bz - az) * t1); ga, gb = G(*a), G(*b); T = S.turn(k, a, np.degrees(np.arctan2(bz - az, bx - ax)), f); l = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
        T.tube('wood', [(0, 0, ga - .2), (0, 0, ga + 1.3)], .075, 0x8f887d, 6)
        for y in (.45, .8, 1.15): m = y + .09 * (rr.rand() - .6); T.tube('wood', [(-.15, .09, ga + y), (l / 2, .09, (ga + gb) / 2 + m), (l + .15, .09, gb + y)], .05, mixed(0x9a9287, 0x7f776c, rr.rand()), 5)
    S.wall(a := (ax, az), (bx, bz), top=G(ax, az) + 1.2, low=G(ax, az) - 1, half=.1, both=True)
T, g = E.put(8966, 3996.5); T.small().box('metal', -.2, .2, -.16, .16, g + .6, g + 1.1, 0xb4574c, ''); T.small().box('wood', -.05, .05, -.05, .05, g, g + .6, 0x7c7468, 'b')

S.clear((8956, 4033), (8986, 4033), (8986, 4110), (8956, 4110))
S.plant(8965, 4120.5, 6.5, 4.6, 7)
for x, z, h, c, t in ((8985, 4099, 4.2, 2.6, 3), (8985.6, 4094, 3.4, 2.4, 1), (8987, 4066, 3.6, 2.8, 3), (8986.5, 4060, 3.0, 2.4, 1), (8986.8, 4050, 3.8, 2.6, 3), (8958, 4052, 4.5, 3, 3), (8957, 4070, 4, 2.8, 1), (8956.5, 4088, 4.4, 3, 3), (8964, 3990, 4.5, 3.4, 3), (8968, 3993, 3.6, 3, 1)): S.plant(x, z, h, c, t)
E.save()
