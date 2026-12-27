"""The speedway's stands: eight of concrete round the start's side, each as long as the laser has it (oval.py), and the one of steel and planks
that is put up on the sand for the big evenings.          -> public/data/riga/bake/speedwaystands.bin

    st1 .. st8      from the north round to the south: blue shells on concrete steps, a dark fascia, a grey roof that falls backwards, red pillars
                    and doors on the ground floor behind
    temp            15 m of the steel one, tempf the same with the flag's cloth over its rows, temps the open end
"""
from oval_kit import *
import oval as O
import stands as S
from stands import E_, N, W_, UPW, DN, STONE, STONE2, STONE3, bounce, climb, concrete, flat, frame, level, pipe, q, rails, rnd, roof, rooffar, side, slabfar, stair, tall, pierfar

BLUES = (0x4f9ccc, 0x4590c0, 0x5aa6d4, 0x3f86b4); RED1 = 0xb04a42
SIGNS = [None, 'signs', 'BIKERNIEKU TRASE', 'signs', 'RIGA', 'signs', 'BIKERNIEKU TRASE', 'SPEEDWAY']


def shells(k, t, a, b, seed, chequer=False):
    r = rnd(seed); n = max(1, round((b - a) / .5)); L = (b - a) / n; H = L * .45
    for row in range(t.n):
        v, y = t.v(row), t.y(row)
        for i in range(n):
            u = a + (i + .5) * L; c = dim(BLUES[r.randrange(4)], r.uniform(.94, 1.06))
            if chequer and row > 5: c = 0xe6e4de if (i // 2 + row) % 2 else 0x43454d
            d = dim(c, .78)
            q(k, 'paint', [(u - H, v + .3, y + .1), (u + H, v + .3, y + .1), (u + H * .8, v + .37, y + .47), (u - H * .8, v + .37, y + .47)], lambda _, __, h, y=y: d if h < y + .2 else c, N)
            q(k, 'paint', [(u - H, v - .06, y + .02), (u + H, v - .06, y + .02), (u + H, v + .1, y + .14), (u - H, v + .1, y + .14)], d, (0, -.5, 1))


def fascia(k, R, a, b, sign, far=False):
    """The printed board along the roof's edge."""
    y0, y1, v = R.f, R.y0 + .02, R.v0 + .03; w = b - a; white = sign and sign.startswith('BIK')
    c = 0xe9e7e1 if white else 0x33363e
    level(k, 'paint', a, b, v, y0, y1, dim(c, .9), c); flat(k, 'paint', a, b, v, v + .12, y0, dim(c, .6), None, DN)
    level(k, 'paint', a, b, v + .12, y0, y1, 0x6b6e70, 0x7b7e80, (0, 1, 0))
    k.box('paint', a, b, v - .03, v + .1, y1 - .05, y1 + .05, 0xdedcd6, skip='')
    if far: return
    if sign == 'signs' or sign is None:
        n = 5 if sign else 2
        for i in range(n): pic(k, (BIKE, CARP, CUP, FLAG, HELM)[(i + round(w)) % 5], a + w * (i + .5) / n, y0 + .16, .86, 0xe6e4de, v - .012)
        for i in range(n - 1): k.face('paint', [(a + w * (i + 1) / n + d, v - .012, y) for d, y in ((.05, y0 + .2), (-.05, y0 + .2), (-.25, y1 - .2), (-.15, y1 - .2))], LIME, N)
    else:
        say(k, sign, (a + b) / 2, y0 + .3, .62, 0x33363e if white else 0xecebe5, v - .012, wide=1.15, fit=w * .7)
        for e in (a + 1.5, b - 1.5):
            for i in range(4):
                for j in range(3):
                    if (i + j) % 2 == 0: s = .24; u = e + (i - 2) * s; y = y0 + .24 + j * s; k.face('paint', [(u, v - .012, y), (u + s, v - .012, y), (u + s, v - .012, y + s), (u, v - .012, y + s)], 0x33363e if white else 0xecebe5, N)


def big(i, far=False):
    _, _, _, l = O.stand(i); a, b = -l / 2, l / 2; k = Kit(seed=200 + i); t, R = tall(1.5); r = rnd(200 + i)
    if i in (2, 3): R.y0 += .8; R.y1 += .8; R.f += .7                                              # (the two by the start line are the tall ones)
    n = max(2, round(l / 6)); posts = [a + .2 + (l - .4) * j / n for j in range(n + 1)]
    ways = [0.0] if l < 18 else [a + l * .3, a + l * .7]; blocks, u = [], a + .25
    for w in ways: blocks.append((u, w - .65)); u = w + .65
    blocks.append((u, b - .25))
    if far:
        slabfar(k, t, a, b)
        for p, z in blocks:
            for row in range(t.n):
                v, y = t.v(row), t.y(row); c = BLUES[row % 4]
                if i > 5 and row > 5: c = 0x92939a
                q(k, 'paint', [(p, v, y + .02), (z, v, y + .02), (z, v + .36, y + .44), (p, v + .36, y + .44)], lambda _, w, __: c if w > v + .1 else dim(c, .8), N)
        rooffar(k, R, a, b, t.top, None, 0x858b8e, 0x8f9698, 0xa3abb0); fascia(k, R, a, b, SIGNS[i], True)
        for u in posts: level(k, 'paint', u - .09, u + .09, R.post, t.y(7), R.at(R.post), 0x84898b, 0x8e9395); pierfar(k, t, u, True)
        for u in posts: k.box('paint', u - .2, u + .2, t.back - .55, t.back - .15, -.4, t.top - .8, RED1)
        level(k, 'paint', a, b, t.back - .5, .1, 2.6, dim(RED1, .7), dim(RED1, .82), (0, 1, 0)); level(k, 'plaster', a, b, t.back - .12, 2.6, t.top, 0xb5b1a6, 0xc0bcb0, (0, 1, 0))
        for u, o in ((a, W_), (b, E_)): side(k, t, u, o)
        return shaded(k, reach=1.6, strength=.5, rays=16)
    concrete(k, t, a, b, 210 + i); [side(k, t, u, o) for u, o in ((a, W_), (b, E_))]
    for p, z in blocks: shells(k, t, p, z, 220 + i, i > 5)
    for w in ways: stair(k, t, w - .5, w + .5, 230 + i)
    for u in posts: frame(k, t, min(max(u, a + .21), b - .21), tall=True, seed=240 + i)
    roof(k, R, a, b, posts, 250 + i, face=0x3a3d44, steel=0x6c7274, foot=t.y(7), wallfoot=t.top, banner=True, wall=0x8b9193)
    for u in posts: k.box('paint', u - .08, u + .08, R.post - .08, R.post + .08, t.y(8), R.at(R.post) - .1, 0x7d8385)
    fascia(k, R, a, b, SIGNS[i])
    # the walk's front: pipes with a net of bars, boards of cloth on some of them
    rails(k, a, b, .06, t.hs, 0xb9bdbb, hs=(.35, .7, 1.05), each=2.0)
    for j in range(round(l / 4)):
        if r.random() < .55: u = a + 2 + j * 4; k.face('paint', [(u - 1.4, .03, t.hs + .15), (u + 1.4, .03, t.hs + .15), (u + 1.4, .03, t.hs + 1.0), (u - 1.4, .03, t.hs + 1.0)], (INK2, 0xd6d3ca, 0x5f8fae)[r.randrange(3)], N)
    for u in (a + .06, b - .06): climb(k, t, u, 0xb9bdbb, 0, 12)
    level(k, 'plaster', a, b, 3.6, -.3, t.under(3.6), 0x77716a, 0x5d5853)                              # (the ground floor's wall in the dark under the steps)
    # behind and under: red pillars, a red front with doors and hatches, plaster over it
    v = t.back - .5; ops = []
    for j in range(n): s = l * (j + .5) / n; ops += [opening(s - 1.6, s - .6, .05, 2.15, frame=0x7a3a36, sill=None, panel=1.0, door=0x7f3530, depth=.1)] if j % 2 else [opening(s - 1.3, s + 1.3, 1.05, 2.15, 2, frame=0xd8d5cc, sill=0xb9b6ad, glass=0x55646e, depth=.1)]
    facade(k, (b, v), (a, v), (0, 1), -.3, 2.7, ops, RED1, part='plaster')
    k.box('concrete', a, b, v - .1, v + .55, 2.7, 2.95, STONE2, skip='we')
    level(k, 'plaster', a, b, t.back - .1, 2.95, R.y1 - 1.6, 0xb9b5aa, 0xc6c2b6, (0, 1, 0))
    for u in posts: k.box('plaster', min(max(u, a + .2), b - .2) - .2, min(max(u, a + .2), b - .2) + .2, t.back - .45, t.back - .02, -.4, 2.7, dim(RED1, 1.08))
    for u in posts[1:-1:2]: pipe(k, (u + .5, t.back + .02, -.2), (u + .5, t.back + .02, R.y1 - .2), .05, 0xa9adab)
    k.box('paint', posts[1] - .55, posts[1] + .55, t.back + .02, t.back + .1, 3.1, 4.1, 0xe6e4de, skip='n'); k.face('paint', [(posts[1] + d, t.back + .11, y) for d, y in ((-.12, 3.25), (.12, 3.25), (.12, 3.95), (-.12, 3.95))], 0xb04a42, (0, 1, 0))
    return shaded(k, reach=1.8, strength=.55, rays=20)


# ---------------------------------------------------------------- the one put up for the evening
PLANK, NAVY = 0xd8c68e, (0x3c5478, 0x43608a, 0x374c6e)
ROWS, RUN, UP_, BASE = 14, .76, .36, 1.3


def temp(flag=False, end=0, far=False):
    k = Kit(seed=300 + flag + end); r = rnd(300 + flag); a, b = -7.5, 7.5; steel = 0xa4acb0
    yy = lambda j: BASE + UP_ * j; vv = lambda j: 1.1 + RUN * j; back = vv(ROWS)
    if end:                                                        # (the open end, at u = 0: a stair of pipes and the braces of its scaffold)
        for j in range(0, ROWS + 1, 2): pipe(k, (0, vv(j), 0), (0, vv(j), yy(j)), .035, steel)
        for j in range(0, ROWS - 1, 2): pipe(k, (0, vv(j), .1), (0, vv(j + 2), yy(j + 2) - .1), .025, dim(steel, .9))
        pipe(k, (0, 0, BASE + 1), (0, back, yy(ROWS) + 1.1), .035, steel); pipe(k, (0, 0, BASE + .5), (0, back, yy(ROWS) + .6), .03, steel)
        for j in range(0, ROWS + 1, 3): pipe(k, (0, vv(j), yy(j)), (0, vv(j), yy(j) + 1.05), .03, steel)
        return shaded(k, reach=1.0, strength=.4, rays=16)
    ways = [(-.6, .6)]; blocks = [(a, -.6), (.6, b)]
    level(k, 'paint', a, b, 0, .1, BASE, 0x2d3138, 0x3a3e46)                                         # (its foot is closed with dark cloth)
    if not far: say(k, 'FULL GAS' if flag else 'NO BRAKES', 3.8, .4, .55, LIME); say(k, 'SPEEDWAY RIGA', -3.8, .4, .55, 0xe8e6df)
    flat(k, 'metal', a, b, 0, 1.1, BASE, 0xaab0b3)
    for j in range(ROWS):
        v, y = vv(j), yy(j)
        for p, z in blocks:
            level(k, 'metal', p, z, v, y - UP_ + .02 if j else y - .02, y, 0x7f878b, 0x969da0); flat(k, 'metal', p, z, v, v + RUN, y, 0xb2b8ba, 0x8d9497)
            if flag and p > 0 or flag and z < 0: continue
            if far: q(k, 'paint', [(p, v + .1, y + .02), (z, v + .1, y + .02), (z, v + .44, y + .44), (p, v + .44, y + .44)], lambda _, w, __: NAVY[j % 3] if w > v + .2 else dim(NAVY[1], .75), N); continue
            n = round((z - p) / .5)
            for i in range(n):
                u = p + (i + .5) * (z - p) / n; c = dim(NAVY[r.randrange(3)], r.uniform(.95, 1.08)); H = .22
                q(k, 'paint', [(u - H, v + .36, y + .12), (u + H, v + .36, y + .12), (u + H * .85, v + .43, y + .48), (u - H * .85, v + .43, y + .48)], c, N)
                q(k, 'paint', [(u - H, v + .02, y + .12), (u + H, v + .02, y + .12), (u + H, v + .36, y + .14), (u - H, v + .36, y + .14)], dim(c, .85), UPW)
        for p, z in ways:                                             # (the stair between: two steps a row with yellow plank edges)
            if far: q(k, 'metal', [(p, v, y - UP_), (z, v, y - UP_), (z, v + RUN, y), (p, v + RUN, y)], 0x9aa1a4, (0, -1, 1)); continue
            for h in (0, 1): w = v + h * RUN / 2; e = y - UP_ / 2 * (1 - h); level(k, 'metal', p, z, w, e - UP_ / 2, e, 0x6f777b, 0x858c90); flat(k, 'metal', p, z, w, w + RUN / 2, e, 0xa9afb1)
        if not far:
            for p in (-.68, .6): k.box('wood', p, p + .08, v, v + RUN, y - .02, y + .1, PLANK)
    if flag:                                                          # (the long cloth in three bands, lying over the rows)
        A, Z = a + .1, b - .1; col = (0x9c3a4c, 0xf0ece4, 0x9c3a4c); cut = (1.0, 5.6, 7.4, 12.2)
        for c, j0, j1 in zip(col, cut, cut[1:]):
            m = 6
            for i in range(m):
                e0, e1 = j0 + (j1 - j0) * i / m, j0 + (j1 - j0) * (i + 1) / m; w = lambda e, u: (u, 1.1 + RUN * e + .2, BASE + UP_ * e + .56 + .05 * math.sin(e * 3.1 + u * .8))
                for g in range(6): u0, u1 = A + (Z - A) * g / 6, A + (Z - A) * (g + 1) / 6; k.face('paint', [w(e0, u0), w(e0, u1), w(e1, u1), w(e1, u0)], dim(c, .95 + .07 * math.sin(g * 2.1 + e0 * 5)), (0, -.4, 1))
    top = yy(ROWS - 1); level(k, 'metal', a, b, back, top - .4, top, 0x8b9296, 0x9aa1a4, (0, 1, 0))
    for h in (.5, 1.05): pipe(k, (a, back, top + h), (b, back, top + h), .03, steel, n=3 if far else 4)
    if not far:
        rails(k, a, b, .05, BASE, steel, hs=(.5, 1.05), each=2.5)
        for i in range(7):
            u = a + .1 + (b - a - .2) * i / 6; pipe(k, (u, back, 0), (u, back, top + 1.05), .035, steel); pipe(k, (u, back - 3, 0), (u, back - 3, top - 1.5), .03, dim(steel, .85), n=3)
            if i < 6: pipe(k, (u, back + .02, .2), (u + (b - a) / 6, back + .02, top - .4), .025, dim(steel, .9), n=3); pipe(k, (u, back, top * .5), (u + (b - a) / 6, back, top * .5), .025, dim(steel, .9), n=3)
    else:
        for i in range(4): u = a + .2 + (b - a - .4) * i / 3; k.box('paint', u - .06, u + .06, back - .1, back, 0, top + 1, steel)
    return shaded(k, reach=1.4, strength=.5, rays=16)


bake('stands', {**{f'st{i + 1}{s}': (lambda i=i, s=s: big(i, bool(s))) for i in range(8) for s in ('', 'far')},
                'temp': temp, 'tempfar': lambda: temp(far=True), 'tempf': lambda: temp(True), 'tempffar': lambda: temp(True, far=True), 'temps': lambda: temp(end=1)})
