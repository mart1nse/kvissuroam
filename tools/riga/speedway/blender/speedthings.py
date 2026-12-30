"""What runs round the speedway and stands in and beside it.          -> public/data/riga/bake/speedwaythings.bin

  the fence, bay by bay (v = 0 its face to the track)
    brd1 .. brd5   2.5 m   the straights': cloth printed dark over planks between posts of concrete, a padded roll along its top, blocks behind
    air1 .. air3   3.0 m   the bends': cushions of air, black, their top edge pale yellow; airend 1 m, the yellow and blue end of one
    airb1, airb2, brdb1, brdb2   the same bays put together badly: from u 0 on (the way the cars come) the next length stands OUT m proud of the one
                   before it, lapped over it and tied, taped or screwed on, and is back in line at its other end. A car that rides the fence catches there
                   (src/cars/snag.js, SNAG_OUT there); which bays they are the game picks
    mgate          3.4 m   a leaf of the low gate of steel mesh
  the start          gate (its inner post with the chequered column), gateout (the one by the fence, with its cabin), tape (12 m), clock, cone
  lights             mast 19 m, its cross-bar with ten lamps
  the field          net tiles (net_<n>, on the measured ground), stage, leds, air walls (blowy, blowr), cloth (flat1, flat2), boxes
  the pits and yard  bike1 .. bike4, tractor, van, feather, stairs, pole1 .. pole3, tent, benches, barrier, boom, cabins
"""
import json

import numpy as np
import shapely

from oval_kit import *
import oval as O
from stands import E_, N, W_, UPW, DN, bounce, flat, level, pipe, q, rnd

SO = (0, 1, 0)
HERE = os.path.dirname(os.path.abspath(__file__))                         # (this folder, not the circuit's)


# ---------------------------------------------------------------- the fence
def board(words, col, ink, seed, far=False):
    k = Kit(seed=seed); a, b = -1.25, 1.25; r = rnd(seed)
    if far:
        level(k, 'paint', a, b, 0, 0, 1.2, dim(col, .8), dim(col, 1.05)); level(k, 'paint', a, b, .16, 0, 1.2, 0x8f8c84, 0x9c988f, SO); flat(k, 'paint', a, b, 0, .16, 1.2, dim(col, 1.2))
        if words: level(k, 'paint', -.8, .8, -.012, .5, .78, mixed(col, ink, .4), mixed(col, ink, .4))
        return shaded(k, reach=.6, strength=.4, rays=12)
    m = 8                                                           # (the cloth hangs in shallow folds)
    f = lambda i: .012 * math.sin(i * 2.4 + seed) if 0 < i < m else 0
    for i in range(m):
        u0, u1 = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
        q(k, 'paint', [(u0, f(i), .04), (u1, f(i + 1), .04), (u1, f(i + 1), 1.1), (u0, f(i), 1.1)], lambda _, __, y: dim(mixed(col, 0x8a7458, .45), 1) if y < .3 else col, N)
    for (v0, y0), (v1, y1) in zip([(0, 1.1), (-.05, 1.16), (0, 1.24), (.08, 1.25), (.12, 1.18)], [(-.05, 1.16), (0, 1.24), (.08, 1.25), (.12, 1.18), (.12, 1.08)]):
        q(k, 'paint', [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], 0x4a4d55, (0, -(y1 - y0), v1 - v0))
    if words: say(k, words, 0, .44, .42, ink, -.024, fit=2.2)
    else:
        for i in range(8):
            for j in range(2):
                if (i + j) % 2 == 0: u = -.8 + i * .2; k.face('paint', [(u, -.022, .45 + j * .2), (u + .2, -.022, .45 + j * .2), (u + .2, -.022, .65 + j * .2), (u, -.022, .65 + j * .2)], ink, N)
    # behind: posts of concrete, planks between, a block to hold it here and there
    k.box('concrete', a, a + .2, .06, .3, -.2, 1.06, CONC); k.box('concrete', a + .2, b, .07, .15, .0, .4, CONC2, skip='bn')
    for y in (.5, .8): k.box('wood', a + .2, b, .07, .12, y, y + .18, OLDWOOD, skip='bn')
    if seed % 2: k.box('concrete', .1, .8, .3, .75, -.1, .42, dim(CONC, .95)); k.bar('paint', (.45, .5, .4), (.45, .14, 1.0), .05, .05, GALV)
    return shaded(k, reach=.6, strength=.5, rays=16)


AIR = [(-.10, 0), (-.20, .25), (-.24, .6), (-.2, .92), (-.13, 1.08), (-.1, 1.2), (0, 1.29), (.15, 1.3), (.27, 1.22), (.3, 1.05), (.32, .5), (.28, 0)]


def cushion(words, col, seed, far=False):
    k = Kit(seed=seed); a, b = -1.5, 1.5; A = AIR if not far else [AIR[i] for i in (0, 2, 4, 6, 8, 11)]
    for (v0, y0), (v1, y1) in zip(A, A[1:]):
        top = min(y0, y1) > 1.04
        c = (lambda _, v, y: mixed(CREAM, 0xd9cf6a, .35)) if top else (lambda _, v, y: mixed(col, 0x8a7458, .5) if y < .1 else col)
        q(k, 'paint', [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], c, (0, -(y1 - y0), v1 - v0))
    if far:
        if words: level(k, 'paint', -1.1, 1.1, -.25, .5, .75, mixed(col, 0xe8e6df, .45), mixed(col, 0xe8e6df, .45))
        return shaded(k, reach=.6, strength=.35, rays=12)
    def face(u, y):
        for (v0, y0), (v1, y1) in zip(AIR, AIR[1:]):
            if y0 <= y <= y1: return (u, v0 + (v1 - v0) * (y - y0) / (y1 - y0) - .014, y)
        return (u, -.25, y)
    if words: say(k, words, 0, .38, .46, 0xe8e6df if seed % 2 else LIME, place=lambda u, y: (u, face(u, y)[1] - .012, y), fit=2.6)
    for u in (a + .02, a + 1.5):                                     # (a seam, and the straps that hold it to the posts)
        for (v0, y0), (v1, y1) in zip(AIR[:6], AIR[1:6]): k.face('paint', [(u, v0 - .006, y0), (u + .05, v0 - .006, y0), (u + .05, v1 - .006, y1), (u, v1 - .006, y1)], dim(col, .7), N)
    k.box('concrete', -.1, .1, .36, .58, -.2, 1.15, CONC); k.box('concrete', a, b, .4, .48, 0, .35, CONC2, skip='bwe')
    for u in (-1.0, .9): k.bar('paint', (u, .3, .9), (u, .5, .1), .05, .02, YELLOW)
    return shaded(k, reach=.7, strength=.45, rays=16)


# ---- the same fence as people really put it together (Martin, 30 Dec 2026: "almost like usual, but with some irregularity due to how the people put them together")
OUT, ORANGE, SILVER = .1, 0xd9763a, 0xa9adae
ease = lambda t: 1 - t * t * (3 - 2 * t)


def cushion_bad(n, far=False):
    k = Kit(seed=130 + n); a, b = -1.5, 1.5; A = AIR if not far else [AIR[i] for i in (0, 2, 4, 6, 8, 11)]
    # what the length before it has lost of its air towards the lap (m its top sags, m its face falls in), and how the next one sits: m higher, its own fold
    sag, fall, up = ((.07, .02, .035), (.2, .06, -.02))[n - 1]
    def old(u, v, y): t = max(0, (u + 1.1) / 1.1) ** 1.6; return (u, v + fall * t * (1 if v < 0 else 0), y - sag * t * max(0, y / 1.3) ** 2)
    def new(u, v, y):
        t = min(1, max(0, u / 1.5)); e = ease(t); g = .012 * math.sin(u * 9 + n) * math.sin(math.pi * t)
        return (u, v - (OUT * e + g if v < .2 else 0), y * (1 + up * e / 1.3) + (.015 * e if y < .1 else 0))
    c = lambda seed, top: (lambda _, v, y: mixed(CREAM, 0xd9cf6a, .35) if top else mixed(INK, 0x8a7458, .5) if y < .1 else seed)
    for f, us, tone in ((old, (-1.5, -1.0, -.6, -.3, 0, .1) if not far else (-1.5, -.5, .05), INK), (new, (0, .25, .6, 1.0, 1.5) if not far else (0, .7, 1.5), mixed(INK, 0x5a5f6b, .22))):
        for u0, u1 in zip(us, us[1:]):
            for (v0, y0), (v1, y1) in zip(A, A[1:]):
                if min(y0, y1) < 1.0 and v0 > .2: continue                 # (nobody sees its back)
                q(k, 'paint', [f(u0, v0, y0), f(u1, v0, y0), f(u1, v1, y1), f(u0, v1, y1)], c(tone, min(y0, y1) > 1.04), (0, -(y1 - y0), v1 - v0))
    # its open end: the yellow hem that is worn grey, and the dark of the cushion behind it
    E = [new(0, *p) for p in A]; I = [(0.02, v + .05 if v < .1 else v - .05, y - (.05 if y > 1 else 0)) for _, v, y in E]
    for i in range(len(A) - 1): k.face('paint', [E[i], E[i + 1], I[i + 1], I[i]], (YELLOW, mixed(YELLOW, INK, .35))[i % 2] if n == 1 else mixed(CREAM, 0x8a7458, .3), W_)
    for i in range(1, len(A) - 1): k.face('paint', [I[0], I[i], I[i + 1]], 0x1c1e23, W_)
    if far: return shaded(k, reach=.6, strength=.35, rays=12)
    def on(u, y, off=.012):                                              # (a place on whichever of the two is outermost)
        f = new if u >= 0 else old
        for (v0, y0), (v1, y1) in zip(AIR, AIR[1:]):
            if y0 <= y <= y1: x, v, h = f(u, v0 + (v1 - v0) * (y - y0) / (y1 - y0), y); return (x, v - off, h)
        return (u, -.25, y)
    def strip(pts, w, col, m='paint'):                                   # (a strap or a tape over it, from place to place, w high)
        for (u0, y0), (u1, y1) in zip(pts, pts[1:]):
            p, r = on(u0, y0), on(u1, y1); k.face(m, [p, r, (r[0], r[1], r[2] + w), (p[0], p[1], p[2] + w)], col, N)
    if n == 1:
        strip([(-.62, .74), (-.3, .75), (-.02, .755), (0, .755), (.3, .78), (.7, .8)], .05, ORANGE); strip([(-.5, .34), (-.02, .31), (0, .31), (.42, .27)], .05, ORANGE)
        x, v, y = on(.3, .75); k.box('metal', x - .06, x + .06, v - .035, v, y - .01, y + .08, GALV, skip='s')                       # (the ratchet, its tail left hanging)
        for (u0, y0), (u1, y1) in zip([(.36, .77), (.4, .6), (.37, .42)], [(.4, .6), (.37, .42), (.43, .25)]): p, r = on(u0, y0, .02), on(u1, y1, .035); k.face('paint', [p, r, (r[0] + .045, r[1], r[2]), (p[0] + .045, p[1], p[2])], ORANGE, N)
        for i, (u, y, w) in enumerate(((.62, .42, .3), (.7, .5, .22))): p = [on(u + dx * w, y + dy * .11 + dx * .03, .016 + i * .004) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]; k.face('paint', p, (SILVER, dim(SILVER, .85))[i], N)
    else:
        for u, y, t in ((-.12, .52, .5), (-.08, .22, -.3), (-.1, .84, .12)): strip([(u - .22, y), (u + .1, y + t * .03), (.0, y + t * .05), (.3, y + t * .12)], .1, SILVER)
        for y in (.98, .1):                                              # (rope through the eyes, crosswise)
            for s in (1, -1): strip([(-.2, y + s * .05), (-.01, y + s * .003), (0, y), (.16, y - s * .05)], .02, 0xe0dccb)
        k.box('wood', .04, .62, -.32, -.2, -.06, .08, OLDWOOD, skip='b')       # (a plank that keeps its foot in)
    for u in (a + .02, .95):
        for (v0, y0), (v1, y1) in zip(AIR[:6], AIR[1:6]): p, r, f = (u, v0, y0), (u, v1, y1), new if u > 0 else old; k.face('paint', [(x, v - .006, y) for x, v, y in (f(*p), f(u + .05, *p[1:]), f(u + .05, *r[1:]), f(*r))], dim(INK, .7), N)
    k.box('concrete', -.1, .1, .36, .58, -.2, 1.15, CONC); k.box('concrete', a, b, .4, .48, 0, .35, CONC2, skip='bwe'); k.bar('paint', (-1.0, .3, .9), (-1.0, .5, .1), .05, .02, YELLOW)
    return shaded(k, reach=.7, strength=.45, rays=16)


def board_bad(n, far=False):
    k = Kit(seed=140 + n); a, b = -1.25, 1.25; r = rnd(140 + n); m = 6 if not far else 2
    # up to the lap its cloth and roll as ever; from there on a sheet of plywood (1) or the next one's cloth over loose boards (2), its near end forward
    lean, top = ((.03, 1.22), (-.02, 1.1))[n - 1]
    f = lambda u: .012 * math.sin(u * 7.5 + n) if a < u < 0 and not far else 0
    g = lambda u, y: -OUT * ease(min(1, u / 1.25)) - lean * (y - .6) * ease(min(1, u / 1.25)) - (0.006 if y < 2 else 0)
    us = [a + (0.06 - a) * i / m for i in range(m + 1)]; ws = [b * i / m for i in range(m + 1)]
    dirt = lambda col: (lambda _, __, y: mixed(col, 0x8a7458, .45) if y < .3 else col)
    for u0, u1 in zip(us, us[1:]): q(k, 'paint', [(u0, f(u0), .04), (u1, f(u1), .04), (u1, f(u1), 1.1), (u0, f(u0), 1.1)], dirt(INK), N)
    ply = 0xb08a5c
    for u0, u1 in zip(ws, ws[1:]):
        if n == 1: q(k, 'wood', [(u0, g(u0, .06), .06), (u1, g(u1, .06), .06), (u1, g(u1, top), top), (u0, g(u0, top), top)], lambda _, __, y: mixed(ply, 0x6d5a44, .4) if y < .3 else ply, N); k.face('wood', [(u0, g(u0, top), top), (u1, g(u1, top), top), (u1, g(u1, top) + .02, top), (u0, g(u0, top) + .02, top)], 0xc9a876, UPW)
        else: q(k, 'paint', [(u0, g(u0, .02), .02), (u1, g(u1, .04), .04), (u1, g(u1, top), top), (u0, g(u0, top - .03), top - .03 if u0 == 0 else top)], dirt(NAVY_), N)
    # the end that catches: the sheet's edge, or three boards' ends in a row, and what is dark behind
    if n == 1:
        k.face('wood', [(0, g(0, .06), .06), (0, g(0, .06) + .022, .06), (0, g(0, top) + .022, top), (0, g(0, top), top)], 0xd8bd8e, W_)
        k.face('paint', [(.004, g(0, .06) + .02, .06), (.004, .06, .06), (.004, .06, top - .1), (.004, g(0, top) + .02, top)], 0x1c1e23, W_)
    else:
        for y in (.08, .42, .78): k.face('wood', [(0, g(0, y), y), (0, .05, y), (0, .05, y + .24), (0, g(0, y + .24), y + .24)], dim(0xb89a70, 1 - y * .1), W_)
        k.face('paint', [(.004, g(0, .02), .02), (.004, .05, .02), (.004, .05, top), (.004, g(0, top), top)], 0x1c1e23, W_)
    ROLL = [(0, 1.1), (-.05, 1.16), (0, 1.24), (.08, 1.25), (.12, 1.18), (.12, 1.08)] if not far else [(0, 1.1), (0, 1.24), (.12, 1.18)]
    for u0, u1, dv, dy, c in ((a, -.02, 0, 0, 0x4a4d55), (.03, b, 1, (.03, -.02)[n - 1], 0x565a63)):      # (the roll on top: two lengths that do not meet)
        h = lambda u, v, y: (u, v - (dv * OUT * .7 * ease(min(1, max(0, u) / 1.25)) if dv else 0), y + dy * (ease(min(1, max(0, u) / 1.25)) if dv else 0))
        for x0, x1 in ((u0, (u0 + u1) / 2), ((u0 + u1) / 2, u1)):
            for (v0, y0), (v1, y1) in zip(ROLL, ROLL[1:]): q(k, 'paint', [h(x0, v0, y0), h(x1, v0, y0), h(x1, v1, y1), h(x0, v1, y1)], c, (0, -(y1 - y0), v1 - v0))
        for e, o in ((u0, W_), (u1, E_)): k.face('paint', [h(e, *p) for p in ROLL], 0x2b2d33, o)
    k.box('concrete', a, a + .2, .06, .3, -.2, 1.06, CONC)
    if far: return shaded(k, reach=.6, strength=.4, rays=12)
    if n == 1:
        for u, y in ((.06, .2), (.07, .62), (.05, 1.08), (.62, .16), (.6, 1.06), (1.18, .2), (1.19, .64), (1.17, 1.05)): v = g(u, y); k.box('metal', u - .016, u + .016, v - .008, v, y - .016, y + .016, 0x6d7078, skip='s')
        for i in range(5): u = .25 + i * .17; k.face('paint', [(u, g(u, .5) - .004, .5 + i * .015), (u + .1, g(u + .1, .5) - .004, .5 + i * .015), (u + .16, g(u + .16, .7) - .006, .7 + i * .015), (u + .06, g(u + .06, .7) - .006, .7 + i * .015)], (LIME, 0xe8e6df)[i % 2], N)     # (a stripe or two of what it was painted with)
    else:
        for y, w in ((.3, .45), (.72, .5)): k.box('wood', -.2, w, g(0, y) - .022, g(0, y) - .002, y, y + .1, (0xb89a70, 0xa5835a)[y > .5], skip=''); k.box('metal', .06, .09, g(0, y) - .032, g(0, y) - .022, y + .035, y + .065, 0x6d7078, skip='s')      # (battens nailed over it)
        for y in (.95, .5): k.bar('metal', (-.14, -.01, y), (.02, g(0, y) - .008, y + .02), .012, .012, 0x8d9498)
    k.box('concrete', a + .2, b, .07, .15, .0, .4, CONC2, skip='bn')
    for y in (.5, .8): k.box('wood', a + .2, b, .07, .12, y, y + .18, OLDWOOD, skip='bn')
    return shaded(k, reach=.6, strength=.5, rays=16)


def airend():
    k = Kit(seed=9); a, b = -.5, .5
    for j, (p, z) in enumerate(zip(AIR, AIR[1:])): q(k, 'paint', [(a, *p), (b, *p), (b, *z), (a, *z)], YELLOW if j % 4 < 2 else BLUE, (0, -(z[1] - p[1]), z[0] - p[0]))
    for u, o in ((a, W_), (b, E_)):
        for i in range(1, len(AIR) - 1): k.face('paint', [(u, *AIR[0]), (u, *AIR[i]), (u, *AIR[i + 1])], BLUE, o)
    return shaded(k, reach=.6, strength=.35, rays=12)


def meshgate():
    k = Kit(seed=11); a, b = -1.7, 1.7
    for y in (.1, .62, 1.15): pipe(k, (a, 0, y), (b, 0, y), .03, GALV, n=5)
    for u in (a, 0, b): pipe(k, (u, 0, 0), (u, 0, 1.18), .035, GALV, n=5)
    n = 24
    for i in range(1, n): pipe(k, (a + 3.4 * i / n, 0, .1), (a + 3.4 * i / n, 0, 1.15), .008, 0xb9bec2, n=3)
    k.box('concrete', a - .3, a - .06, -.12, .12, -.2, 1.25, CONC)
    return shaded(k, reach=.4, strength=.3, rays=12)


# ---------------------------------------------------------------- the start
def gate(out=False):
    """A post that the tapes run up. Inner: a column in black and yellow checks beside it; outer: the starter's cabin on the walk behind the fence."""
    k = Kit(seed=21); k.box('metal', -.09, .09, -.09, .09, 0, 3.75, 0xb9bec2, skip='b'); k.box('metal', .09, .13, -.03, .03, .6, 3.7, 0x6d7478, skip='b')
    for y in (.5, 3.7): k.box('metal', -.13, .15, -.13, .13, y - .05, y + .05, 0x7d8488, skip='')
    k.bar('metal', (-.05, 0, 1.6), (-1.0, 0, 0), .05, .05, 0x8d9498); k.box('concrete', -.35, .35, -.3, .3, -.2, .12, CONC2)
    if out:
        k.box('wood', -2.1, -.7, .6, 1.8, .5, 2.6, 0xb99a68, skip='b'); k.box('paint', -2.2, -.6, .5, 1.95, 2.6, 2.7, 0x565b60, skip='')      # (-u is away from the shale: behind the fence)
        q(k, 'glass', [(-.68, .7, 1.5), (-.68, 1.7, 1.5), (-.68, 1.7, 2.3), (-.68, .7, 2.3)], 0x55646e, E_); level(k, 'glass', -1.95, -.85, .58, 1.5, 2.3, 0x55646e, 0x55646e)
        for u in (-2.0, -.8):
            for v in (.7, 1.7): k.box('wood', u - .05, u + .05, v - .05, v + .05, -.2, .5, OLDWOOD, skip='b')
    else:
        s = .15
        for o, f in ((N, lambda u, y: (u, -.75, y)), (SO, lambda u, y: (u, -.15, y))):
            for i in range(4):
                for j in range(13): u, y = -.3 + i * s, .1 + j * s; k.face('paint', [f(u, y), f(u + s, y), f(u + s, y + s), f(u, y + s)], YELLOW if (i + j) % 2 else INK, o)
        for o, u in ((W_, -.3), (E_, .3)):
            for i in range(4):
                for j in range(13): v, y = -.75 + i * s, .1 + j * s; k.face('paint', [(u, v, y), (u, v + s, y), (u, v + s, y + s), (u, v, y + s)], YELLOW if (i + j) % 2 == 0 else INK, o)
        k.box('paint', -.34, .34, -.79, -.11, 2.05, 2.45, INK, skip=''); say(k, 'START', 0, 2.17, .2, LIME, -.805, fit=.56)
    return shaded(k, reach=.7, strength=.4, rays=16)


def tape():
    """The two tapes with their ties, from post to post along u; its foot is where the lower one hangs."""
    k = Kit(seed=22); a, b = -6.0, 6.0
    for y in (0, .34):
        for o in (N, SO): level(k, 'paint', a, b, 0, y, y + .035, 0xf4f2ec, 0xffffff, o)
        flat(k, 'paint', a, b, -.012, .012, y + .035, 0xffffff)
    for i in range(1, 6): u = a + 2 * i; [level(k, 'paint', u - .02, u + .02, .003 * (1 if o is SO else -1), .035, .34, 0xf4f2ec, 0xf4f2ec, o) for o in (N, SO)]
    return k


SEG = {'1': 'bc', '2': 'abged', '3': 'abgcd', '0': 'abcdef', '5': 'afgcd'}


def clock():
    """The two minutes' clock."""
    k = Kit(seed=23); k.box('paint', -1.1, 1.1, 0, .22, 1.0, 1.95, INK, skip='')
    for u in (-.8, .8): k.box('metal', u - .04, u + .04, .06, .14, 0, 1.0, STEEL, skip='b'); k.box('metal', u - .05, u + .05, -.3, .5, 0, .06, STEEL, skip='b')
    w, h, t = .34, .62, .07
    P = {'a': (0, h - t, w, h), 'g': (0, h / 2 - t / 2, w, h / 2 + t / 2), 'd': (0, 0, w, t), 'b': (w - t, h / 2, w, h), 'c': (w - t, 0, w, h / 2), 'f': (0, h / 2, t, h), 'e': (0, 0, t, h / 2)}
    for c, x in (('2', -.62), ('0', .02), ('0', .5)):
        for s in SEG[c]: x0, y0, x1, y1 = P[s]; k.face('lamp', [(-(x + x0) - .1, -.01, 1.17 + y0), (-(x + x1) - .1, -.01, 1.17 + y0), (-(x + x1) - .1, -.01, 1.17 + y1), (-(x + x0) - .1, -.01, 1.17 + y1)], 0xff6a52, N, lit=True)
    return shaded(k, reach=.5, strength=.3, rays=12)


def cone():
    k = Kit(seed=24); k.box('paint', -.17, .17, -.17, .17, 0, .03, 0xd2603f, skip='b'); k.lathe('paint', 0, 0, [(.13, .03), (.095, .2)], 0xe0693f, 8, False); k.lathe('paint', 0, 0, [(.095, .2), (.066, .34)], 0xf0ece4, 8, False); k.lathe('paint', 0, 0, [(.066, .34), (.025, .52)], 0xe0693f, 8)
    return k


# ---------------------------------------------------------------- the lights
def mast(far=False):
    k = Kit(seed=31); H, w = 19.0, .34; c = 0xb4babd
    k.box('concrete', -.75, .75, -.75, .75, -.3, .35, CONC2)
    if far:
        for a, b in (((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))):
            for p in (a, b): pass
        for u, v in ((-w, -w), (w, -w), (w, w), (-w, w)): pipe(k, (u, v, .3), (u, v, H), .05, c, n=3)
        for j in range(7): y = 1 + j * 2.6; k.bar('paint', (-w, -w, y), (w, -w, y + 1.3), .05, .05, c); k.bar('paint', (w, w, y), (-w, w, y + 1.3), .05, .05, c)
    else:
        for u, v in ((-w, -w), (w, -w), (w, w), (-w, w)): pipe(k, (u, v, .3), (u, v, H), .045, c, n=4)
        n = 22
        for j in range(n):
            y, z = .5 + (H - .7) * j / n, .5 + (H - .7) * (j + 1) / n; s = 1 if j % 2 else -1
            for a, b in (((-w * s, -w), (w * s, -w)), ((w * s, w), (-w * s, w)), ((w, -w * s), (w, w * s)), ((-w, w * s), (-w, -w * s))): pipe(k, (*a, y), (*b, z), .02, dim(c, .92), n=3)
        for i in range(30): y = 1.2 + i * .58; k.box('paint', -.2, .2, w + .02, w + .05, y, y + .03, dim(c, .8), skip='b')
    k.box('paint', -4.2, 4.2, -.12, .12, H - .1, H + .12, c, skip=''); k.box('paint', -4.2, 4.2, -.5, -.36, H - .35, H - .22, c, skip='')
    if not far:
        for i in range(12): u = -4 + i * .73; k.bar('paint', (u, -.42, H - .28), (u + .36, 0, H), .04, .04, dim(c, .9))
        flat(k, 'metal', -1.2, 1.2, -.5, .9, H + .14, 0x8d9498); [pipe(k, (u, .85, H), (u, .85, H + 1.1), .02, c, n=3) for u in (-1.2, 0, 1.2)]; pipe(k, (-1.2, .85, H + 1.1), (1.2, .85, H + 1.1), .02, c, n=3)
    for i in range(10):
        u = -3.9 + i * .867; y = H - .25; k.box('paint', u - .27, u + .27, -.86, -.5, y - .28, y + .28, 0x5b6166, skip='n')
        k.face('lamp', [(u - .24, -.9, y - .26), (u + .24, -.9, y - .26), (u + .24, -.8, y + .26), (u - .24, -.8, y + .26)], 0xfff3d8, (0, -1, -.2), lit=True)
    return k if far else shaded(k, reach=.5, strength=.3, rays=10)


# ---------------------------------------------------------------- the field
NETS = {}
AX = np.array([.413, .9107]); AX /= np.hypot(*AX); AY = np.array([-AX[1], AX[0]]); MID = np.array([8033.0, -1517.0])


def ground():
    """How high the drawn ground lies at a place, from the squares as ground.py left them (y 0 is the game's own 0)."""
    import gzip
    import importlib.util
    s = importlib.util.spec_from_file_location('oval_ground', os.path.join(HERE, '..', 'ground.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); G = m.G; T = {}
    for n in O.SQUARES: r = gzip.open(os.path.join(ROOT, 'public', 'data', 'riga', 'sec', f'{n}.kvs')).read(); T[n] = np.frombuffer(r, '<u2', G.HN * G.HN, 32).reshape(G.HN, G.HN) * G.Q + G.OFF
    def h(x, z):
        i, j = int((x - G.G0) // G.S), int((z - G.G0) // G.S); a = T[f'{i}_{j}']; u, v = (x - G.G0 - i * G.S) / 2, (z - G.G0 - j * G.S) / 2; c, e = int(u), int(v); u -= c; v -= e
        return float((a[e, c] * (1 - u) + a[e, c + 1] * u) * (1 - v) + (a[e + 1, c] * (1 - u) + a[e + 1, c + 1] * u) * v)
    return h


def nets():
    """The green net that is pegged down over the field: tiles of 24 m in the oval's own way, laid on the measured ground, darker and lighter
    lengths in checks, bags of sand along its seams and its edge. Returns {name: Kit}; NETS keeps where each stands."""
    h = ground(); r = rnd(41); out = {}; S, C = 24.0, 2.0
    # (a net's edge: about 2 m inside the white line, 4 at the bends' heads, not cut with a ruler)
    ring = O.INNER.buffer(-2.0); p = np.array(ring.exterior.segmentize(1.5).coords)[:-1]; c = p.mean(0); s = np.arange(len(p))
    end = np.abs((p - MID) @ AX) / 62
    p = p + (c - p) / np.hypot(*(c - p).T)[:, None] * (.35 * np.sin(s * .37) + .25 * np.sin(s * 1.13 + 1) + 1.8 * np.clip(end - .6, 0, 1) / .4)[:, None]
    ring = shapely.Polygon(p).buffer(0); shapely.prepare(ring)
    world = lambda a, b: MID + AX * a + AY * b
    holes = [shapely.Point(8014, -1553).buffer(3.4), shapely.Point(8053, -1475).buffer(3.2)]
    area = ring.difference(shapely.unary_union(holes))
    light, dark = 0x2f8a4e, 0x287a45
    wave = lambda a, b: .035 + .02 * math.sin(a * 1.7 + b * .6) * math.sin(b * 1.3 - a * .4) + .012 * math.sin(a * .7 + 2)
    for ia in range(-3, 3):
        for ib in range(-2, 2):
            a0, b0 = ia * S, ib * S; o = world(a0 + S / 2, b0 + S / 2); y0 = 6.5
            k = Kit(seed=42)
            for i in range(int(S / C)):
                for j in range(int(S / C)):
                    a, b = a0 + i * C, b0 + j * C; cell = shapely.Polygon([world(a, b), world(a + C, b), world(a + C, b + C), world(a, b + C)])
                    g = cell.intersection(area) if not area.contains(cell) else cell
                    col = mixed(light, dark, 1.0 if (math.floor(a / 6) + math.floor(b / 4)) % 2 else 0.0); col = dim(col, r.uniform(.96, 1.04))
                    for m in getattr(g, 'geoms', [g]):
                        if m.geom_type != 'Polygon' or m.area < .02: continue
                        for t in ([m] if m is cell or len(m.exterior.coords) == 5 else shapely.constrained_delaunay_triangles(m).geoms if hasattr(shapely, 'constrained_delaunay_triangles') else [t for t in shapely.delaunay_triangles(m).geoms if m.contains(t.representative_point())]):
                            pts = []
                            for x, z in list(t.exterior.coords)[:-1]:
                                d = (np.array([x, z]) - MID); lift = wave(d @ AX, d @ AY) if area.exterior.distance(shapely.Point(x, z)) > .3 else .02
                                pts.append((x - o[0], z - o[1], h(x, z) - y0 + lift))
                            k.face('paint', pts, col, UPW)
            for f in k.f: f.smooth = [(0, 1, 0)] * len(f.p)
            # its seams: a pale cord every 4 m, bags along it
            for j in range(0, int(S), 4):
                b = b0 + j
                for i in range(int(S / 4)):
                    a = a0 + i * 4; P, Q = world(a, b), world(a + 4, b)
                    if area.contains(shapely.LineString([P, Q])): e = AY * .03; k.face('paint', [(*(w - o), h(*w) - y0 + .062) for w in (P - e, Q - e, Q + e, P + e)], 0xa9c9a0, UPW)
                    if r.random() < .5:
                        w = world(a + r.uniform(0, 4), b + r.uniform(-.2, .2))
                        if area.contains(shapely.Point(w)): bag(k, w - o, h(*w) - y0 + .03, r)
            t = shapely.box(-1, -1, 1, 1); L = area.exterior
            for s_ in np.arange(0, L.length, 2.6):
                w = np.array(L.interpolate(s_ + r.uniform(-.8, .8)).coords[0]); d = w - MID
                if a0 <= d @ AX < a0 + S and b0 <= d @ AY < b0 + S: w = w + (c - w) / np.hypot(*(c - w)) * .3; bag(k, w - o, h(*w) - y0 + .02, r)
            if len(k.f) > 1: n = f'net_{ia + 3}{ib + 2}'; NETS[n] = [round(float(o[0]), 2), round(float(o[1]), 2), y0]; out[n] = k
    json.dump(NETS, open(os.path.join(HERE, '..', 'nets.json'), 'w'))
    return out


def bag(k, at, y, r):
    a = r.uniform(0, 3.1); c, s = math.cos(a), math.sin(a); w, d, H = .3, .15, .11; g = dim(0x5a9a78, r.uniform(.9, 1.15))
    P = [(at[0] + u * c - v * s, at[1] + u * s + v * c, y) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]; T = [(at[0] + u * c, at[1] + u * s, y + H) for u in (-w * .55, w * .55)]
    k.face('paint', [P[0], P[1], T[1], T[0]], g, (s, -c, .6)); k.face('paint', [P[2], P[3], T[0], T[1]], dim(g, .85), (-s, c, .6)); k.face('paint', [P[1], P[2], T[1]], dim(g, .9), (c, s, .5)); k.face('paint', [P[3], P[0], T[0]], dim(g, .9), (-c, -s, .5))


def stage(far=False):
    """The low stage in the middle: two decks one on the other, long pointed ends with ramps, printed skirts."""
    k = Kit(seed=51)
    def deck(P, y0, y1, words, col):
        n = len(P); m = [(sum(p[0] for p in P) / n, sum(p[1] for p in P) / n)]
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; k.face('paint', [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], lambda _, __, y: dim(col, .8) if y < y1 - .05 else col, (b[1] - a[1], a[0] - b[0], 0)); k.face('paint', [(*a, y1), (*b, y1), (*m[0], y1)], 0x6a6d72, UPW)
        if far: return
        for w, u, v, o in words: say(k, w, u, y0 + .1, y1 - y0 - .2, LIME if v < 0 else 0xe8e6df, v - .012 if o is N else v + .012, out=o, place=None if o is N else (lambda a, b, u=u, v=v: (2 * u - a, v + .012, b)))
    deck([(-12, 0), (-9, -3.6), (9, -3.6), (12, 0), (9, 3.6), (-9, 3.6)], 0, .5, [('BIKERNIEKI', 4.5, -3.6, N), ('SPEEDWAY', -4.5, -3.6, N), ('BIKERNIEKI', 4.5, 3.6, SO), ('SPEEDWAY', -4.5, 3.6, SO)], INK)
    deck([(-7, 0), (-5, -2.2), (5, -2.2), (7, 0), (5, 2.2), (-5, 2.2)], .5, 1.1, [('HEAT 12', 2.6, -2.2, N), ('RIGA', -2.6, -2.2, N), ('HEAT 12', 2.6, 2.2, SO), ('RIGA', -2.6, 2.2, SO)], 0x3a3f49)
    for s in (-1, 1): k.face('metal', [(s * 9.6, -1.3, .53), (s * 9.6, 1.3, .53), (s * 7, 1.3, .53), (s * 7, -1.3, .53)], 0x8d9498, UPW); k.face('metal', [(s * 14.6, -1.2, .02), (s * 14.6, 1.2, .02), (s * 11.2, .9, .53), (s * 11.2, -.9, .53)], 0x9aa1a5, UPW)
    return shaded(k, reach=.8, strength=.4, rays=12)


def leds(far=False):
    """Six lamps in a row, 12 m of them, each on its little foot with its cable."""
    k = Kit(seed=52)
    for i in range(6):
        u = -5 + 2 * i; k.box('paint', u - .3, u + .3, -.12, .12, .05, .3, INK, skip='bnt'); k.face('lamp', [(u - .28, -.13, .07), (u + .28, -.13, .07), (u + .28, -.09, .29), (u - .28, -.09, .29)], 0xdcf25a, N, lit=True); k.face('lamp', [(u - .27, -.09, .3), (u + .27, -.09, .3), (u + .27, .09, .3), (u - .27, .09, .3)], 0xcfe650, UPW, lit=True)
        # (its lit top lies IN the box's, with a rim round it: laid 2 mm over a whole dark top the two flickered; Martin, 30 Dec 2026)
        for a, b, v0, v1 in ((-.3, .3, .09, .12), (-.3, .3, -.12, -.09), (-.3, -.27, -.09, .09), (.27, .3, -.09, .09)): flat(k, 'paint', u + a, u + b, v0, v1, .3, INK)
    if not far: flat(k, 'paint', -6, 6, .16, .2, .06, 0x33363c)
    return k


def blow(col, ink, word_, seed):
    """An air-blown wall of 8 m: fat, round at its edges."""
    k = Kit(seed=seed); a, b = -4.0, 4.0; P = [(-.3, 0), (-.42, .2), (-.42, 1.0), (-.28, 1.24), (.28, 1.24), (.42, 1.0), (.42, .2), (.3, 0)]
    for p, z in zip(P, P[1:]): q(k, 'paint', [(a, *p), (b, *p), (b, *z), (a, *z)], lambda _, __, y: dim(col, .84) if y < .3 else col, (0, -(z[1] - p[1]), z[0] - p[0]))
    for u, o in ((a, W_), (b, E_)):
        for i in range(1, len(P) - 1): k.face('paint', [(u, *P[0]), (u, *P[i]), (u, *P[i + 1])], dim(col, .9), o)
    for u in (-2.6, 0, 2.6): say(k, word_, u, .36, .48, ink, -.434, fit=2.1); say(k, word_, u, .36, .48, ink, out=SO, place=lambda a, b, u=u: (2 * u - a, .434, b), fit=2.1)
    k.box('paint', 4.1, 4.6, -.2, .2, 0, .35, INK, skip='b')
    return shaded(k, reach=.6, strength=.35, rays=12)


def cloth(kind):
    """A big printed cloth lying on the net."""
    k = Kit(seed=61); a, b, v0, v1, y = -4.5, 4.5, -2.6, 2.6, .075
    if kind == 1:
        flat(k, 'paint', a, b, v0, v1, y, 0xb8505a); T, w = outline('RIGA'); s = 2.4
        for t in T: k.face('paint', [((x - w / 2) * s * 1.1, -(-1.2 + c * s), y + .03) for x, c in t], 0xf0ece4, UPW)
    else:
        flat(k, 'paint', a, b, v0, v1, y, 0x3a3d45)
        for i in range(5):
            u = -3.4 + i * 1.5; k.face('paint', [(u, v0 + .3, y + .03), (u + .8, v0 + .3, y + .03), (u + 1.6, v1 - .3, y + .03), (u + .8, v1 - .3, y + .03)], LIME, UPW)
    return k


def boxes():
    k = Kit(seed=62)
    for u, w, h in ((-1.3, .7, 1.05), (-.5, .7, .7), (.4, .9, .55), (1.35, .6, .9)): k.box('paint', u - w / 2, u + w / 2, -.35, .35, 0, h, INK, skip='b'); k.face('paint', [(u - w * .38, -.38, .1), (u + w * .38, -.38, .1), (u + w * .38, -.38, h - .1), (u - w * .38, -.38, h - .1)], 0x4d525b, N)
    return shaded(k, reach=.5, strength=.4, rays=10)


# ---------------------------------------------------------------- the pits and the yard
def bike(col, seed, far=False):
    """A speedway bike on its stand: no brakes, one gear, the engine lying forward, a high seat at the back, spokes, the chain's guard."""
    k = Kit(seed=seed); steel, dark = 0xb9bec2, 0x34363c
    def wheel(u, r, t, n):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = lambda q_, R, v: (u + R * math.cos(q_), v, r + R * math.sin(q_))
            k.face('paint', [p(a, r, -t), p(b, r, -t), p(b, r, t), p(a, r, t)], dim(dark, 1.1 if i % 2 else .85), (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
            for s in (-1, 1): k.face('paint', [p(a, r, s * t), p(b, r, s * t), p(b, r - .07, s * t * .7), p(a, r - .07, s * t * .7)], dark, (0, s, 0)); k.face('paint', [p(a, r - .07, s * t * .7), p(b, r - .07, s * t * .7), p(b, r - .09, s * t * .7), p(a, r - .09, s * t * .7)], steel, (0, s, 0))
        if not far:
            for i in range(9): a = 2 * math.pi * i / 9; pipe(k, (u, .03, r), (u + (r - .08) * math.cos(a), 0, r + (r - .08) * math.sin(a)), .006, steel, n=3)
    wheel(.66, .36, .03, 10 if far else 18); wheel(-.66, .34, .045, 10 if far else 18)
    tb = lambda P, r, c: k.tube('paint', P, r, c, 3 if far else 6)
    for s in (-1, 1): tb([(.66, s * .07, .36), (.38, s * .08, .98)], .02, steel); tb([(-.66, s * .1, .36), (-.12, s * .07, .33), (.18, s * .05, .4)], .018, steel); tb([(-.66, s * .1, .36), (-.22, s * .06, .72)], .015, steel)
    tb([(.36, 0, .92), (-.2, 0, .72)], .024, steel); tb([(.36, 0, .85), (.2, 0, .38), (-.12, 0, .3)], .022, steel)
    tb([(.34, -.42, 1.1), (.4, -.2, 1.06), (.42, 0, 1.0), (.4, .2, 1.06), (.34, .42, 1.1)], .014, dark)
    k.bar('paint', (.12, 0, .38), (-.02, 0, .62), .16, .16, 0x9aa0a4); k.box('paint', -.22, .16, -.1, .1, .22, .42, 0x868c90)
    tb([(.1, -.09, .56), (.2, -.14, .35), (-.3, -.16, .3), (-.62, -.16, .4)], .035, 0x9a8f86)
    k.bar('paint', (.3, 0, .93), (-.06, 0, .84), .16, .13, col); k.bar('paint', (-.1, 0, .82), (-.36, 0, .88), .15, .05, dark); k.bar('paint', (-.36, 0, .86), (-.92, 0, .74), .13, .03, col)
    for s in (-1, 1): k.face('paint', [(-.3, s * .11, .84), (-.9, s * .09, .72), (-.78, s * .11, .5), (-.42, s * .12, .54)], col, (0, s, 0)); k.face('paint', [(.42, s * .02, .8), (.62, s * .02, .72), (.5, s * .02, 1.12), (.4, s * .02, 1.1)], col, (0, s, 0))
    k.bar('paint', (-.66, 0, .36), (-.66, .0, .02), .2, .03, steel); k.box('paint', -.8, -.52, -.16, .16, 0, .03, steel, skip='b')
    return shaded(k, reach=.4, strength=.35, rays=12)


def tractor(far=False):
    """The one that grooms the shale between heats, its harrow behind."""
    k = Kit(seed=71); g, y = 0x5f8f55, 0xe0c257; n = 10 if far else 18
    def wheel(u, v, r, w):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = lambda q_, R, s: (u + R * math.cos(q_), v + s * w / 2, r + R * math.sin(q_))
            k.face('paint', [p(a, r, -1), p(b, r, -1), p(b, r, 1), p(a, r, 1)], RUBBER if i % 2 else 0x2c2d32, (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
            for s in (-1, 1): k.face('paint', [p(a, r, s), p(b, r, s), p(b, r * .58, s), p(a, r * .58, s)], RUBBER, (0, s, 0)); k.face('paint', [p(a, r * .58, s * .9), p(b, r * .58, s * .9), (u, v + s * w * .3, r)], y, (0, s, 0))
    for s in (-1, 1): wheel(-.9, s * .85, .85, .48); wheel(1.35, s * .8, .5, .34)
    k.box('paint', -.2, 2.05, -.38, .38, .75, 1.55, g, skip=''); k.box('paint', 2.05, 2.1, -.3, .3, .85, 1.45, 0x33363c, skip=''); k.box('paint', -1.35, .3, -.45, .45, .6, 1.1, 0x4a4d52, skip='')
    k.box('paint', -1.45, .1, -.72, .72, 2.55, 2.68, g, skip='')
    for u in (-1.4, .0):
        for v in (-.66, .66): k.bar('paint', (u, v, 1.1), (u, v, 2.56), .07, .07, 0x3a3d42)
    for s in (-1, 1): q(k, 'glass', [(-1.36, s * .66, 1.2), (-.04, s * .66, 1.2), (-.04, s * .66, 2.5), (-1.36, s * .66, 2.5)], 0x55646e, (0, s, 0)); k.box('paint', -1.75, -.1, s * .85 - .28, s * .85 + .28, 1.68, 1.78, g, skip='')
    for u, o in ((.0, E_), (-1.4, W_)): q(k, 'glass', [(u, -.62, 1.55), (u, .62, 1.55), (u, .62, 2.5), (u, -.62, 2.5)], 0x55646e, o)
    pipe(k, (1.2, .3, 1.5), (1.2, .3, 2.3), .04, 0x3a3d42)
    k.bar('paint', (-1.4, 0, .5), (-2.5, 0, .45), .1, .1, STEEL)
    for u in (-2.4, -3.0, -3.6): k.box('paint', u - .05, u + .05, -1.5, 1.5, .25, .35, 0xb4603f, skip='')
    for v in (-1.4, 0, 1.4): k.box('paint', -3.65, -2.35, v - .04, v + .04, .35, .42, 0xb4603f, skip='b')
    if not far:
        for u in (-2.4, -3.0, -3.6):
            for i in range(9): v = -1.4 + i * .35; k.bar('paint', (u, v, .27), (u - .06, v, .0), .025, .025, STEEL)
    return shaded(k, reach=.8, strength=.4, rays=12)


def van(far=False):
    """The yellow doctor's van that stands ready."""
    k = Kit(seed=72); y, d, w = 0xe8c94c, 0x3a3d42, .98; P = [(-2.9, .45), (-2.9, 2.5), (1.2, 2.5), (1.95, 1.62), (2.75, 1.35), (2.85, .45)]
    for (u0, y0), (u1, y1) in zip(P, P[1:]): k.face('paint', [(u0, -w, y0), (u1, -w, y1), (u1, w, y1), (u0, w, y0)], y if (u0, y0) != (1.2, 2.5) else 0x55646e, (-(y1 - y0) * -1, 0, u1 - u0) if u1 > u0 else (1 if u0 > 0 else -1, 0, 0))
    for s in (-1, 1):
        for i in range(1, len(P) - 1): k.face('paint', [(P[0][0], s * w, P[0][1]), (P[i][0], s * w, P[i][1]), (P[i + 1][0], s * w, P[i + 1][1])], lambda _, __, h: dim(y, .85) if h < .6 else y, (0, s, 0))
        e = s * (w + .022); k.face('glass', [(.35, e, 1.6), (1.8, e, 1.6), (1.15, e, 2.35), (.35, e, 2.35)], 0x55646e, (0, s, 0)); k.face('paint', [(-2.9, e, 1.05), (2.6, e, 1.05), (2.6, e, 1.3), (-2.9, e, 1.3)], 0xc2504a, (0, s, 0))
        c = (-1.6, 1.95)
        for a, b in ((.38, .13), (.13, .38)): k.face('paint', [(c[0] - a, e, c[1] - b), (c[0] + a, e, c[1] - b), (c[0] + a, e, c[1] + b), (c[0] - a, e, c[1] + b)], 0xc2504a, (0, s, 0))
        for u in (-1.75, 1.75):
            n = 8 if far else 14
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; k.face('paint', [(u, s * (w + .03), .36), (u + .36 * math.cos(a), s * (w + .03), .36 + .36 * math.sin(a)), (u + .36 * math.cos(b), s * (w + .03), .36 + .36 * math.sin(b))], RUBBER, (0, s, 0)); k.face('paint', [(u, s * (w + .04), .36), (u + .2 * math.cos(a), s * (w + .04), .36 + .2 * math.sin(a)), (u + .2 * math.cos(b), s * (w + .04), .36 + .2 * math.sin(b))], 0xa9aeb2, (0, s, 0))
                k.face('paint', [(u + .36 * math.cos(a), s * (w + .03), .36 + .36 * math.sin(a)), (u + .36 * math.cos(b), s * (w + .03), .36 + .36 * math.sin(b)), (u + .36 * math.cos(b), s * (w - .22), .36 + .36 * math.sin(b)), (u + .36 * math.cos(a), s * (w - .22), .36 + .36 * math.sin(a))], RUBBER, (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
    k.box('paint', -2.8, 2.75, -w + .1, w - .1, .3, .46, d, skip=''); k.box('paint', .3, .9, -.7, .7, 2.5, 2.68, 0x5f8fd0, skip='b')
    k.face('glass', [(-2.925, -.8, 1.6), (-2.925, .8, 1.6), (-2.925, .8, 2.3), (-2.925, -.8, 2.3)], 0x55646e, W_)
    return shaded(k, reach=.8, strength=.35, rays=12)


def feather(col):
    k = Kit(seed=73); pipe(k, (0, 0, 0), (0, 0, 2.6), .025, 0xdddddd); k.tube('paint', [(0, 0, 2.6), (-.03, 0, 3.4), (-.2, 0, 3.9), (-.5, 0, 4.1)], .02, 0xdddddd, 4); E = [(0, .7), (-.75, .95), (-.85, 2.0), (-.8, 3.2), (-.62, 3.95), (-.45, 4.1), (-.2, 3.88), (-.02, 3.4), (0, 2.6)]
    for s in (-1, 1):
        for i in range(1, len(E) - 1): k.face('paint', [(u, s * .012, y) for u, y in (E[0], E[i], E[i + 1])], lambda u, _, y: dim(col, .9 + .1 * math.sin(y * 2.2 + u * 3)), (0, s, 0))
    k.box('metal', -.3, .3, -.3, .3, 0, .06, STEEL, skip='b')
    return k


def flagpole(cols):
    k = Kit(seed=74); k.lathe('paint', 0, 0, [(.07, 0), (.04, 9)], 0xe4e2dc, 6); n = 6; w, h = 1.9, 1.15; f = lambda i: (-i * w / n * .86, .16 * math.sin(i * 1.25), -.05 * i)
    for i in range(n):
        for j, c in enumerate(cols):
            y0, y1 = 8.7 - h * (j + 1) / len(cols), 8.7 - h * j / len(cols); (a, p, e), (b, z, g) = f(i), f(i + 1)
            for s in (-1, 1): k.face('paint', [(a, p + s * .006, y0 + e), (b, z + s * .006, y0 + g), (b, z + s * .006, y1 + g), (a, p + s * .006, y1 + e)], dim(c, .93 + .09 * math.cos(i * 1.25)), (0, s, 0))
    return k


def stairs():
    """The steel stair with a landing where the camera stands."""
    k = Kit(seed=75); c = 0x9aa1a5
    for u in (-.9, .9):
        for v in (-.9, .9): pipe(k, (u, v, 0), (u, v, 5.0), .045, c)
    for y in (.1, 2.0, 3.95):
        for a, b in (((-.9, -.9), (.9, -.9)), ((.9, -.9), (.9, .9)), ((.9, .9), (-.9, .9)), ((-.9, .9), (-.9, -.9))): pipe(k, (*a, y), (*b, y), .035, c, n=3)
    for y in (4.4, 4.9): [pipe(k, (*a, y), (*b, y), .03, YELLOW, n=3) for a, b in (((-.9, -.9), (.9, -.9)), ((.9, -.9), (.9, .9)), ((-.9, .9), (-.9, -.9)))]
    k.box('metal', -.95, .95, -.95, .95, 3.92, 4.0, 0x8d9498, skip='')
    for i in range(15): t = i / 15; k.box('metal', -.35, .35, 3.9 - 2.9 * t - .13, 3.9 - 2.9 * t + .13, 4 * t + .2, 4 * t + .24, 0x8d9498, skip='')
    for u in (-.38, .38): k.bar('paint', (u, 4.05, .1), (u, .95, 3.95), .05, .2, c); k.bar('paint', (u, 4.05, 1.1), (u, .95, 4.95), .035, .035, YELLOW)
    k.box('paint', -.88, .88, -.93, -.9, .3, 3.7, 0x4a4e56, skip='')
    return shaded(k, reach=.8, strength=.35, rays=12)


def tent(far=False):
    k = Kit(seed=76); w, h, H = 3.0, 2.4, 4.6; c = 0xeeeae2
    for u in (-w, w):
        for v in (-w, w): k.box('paint', u - .05, u + .05, v - .05, v + .05, 0, h, 0xc9cccd, skip='b')
    n = 4; f = lambda t: (w * (1 - t), h + .3 + (H - h - .3) * (t ** .8 * .55 + t * .45))
    for o, m in ((N, lambda a, b, y: (a, -b, y)), (SO, lambda a, b, y: (a, b, y)), (W_, lambda a, b, y: (-b, a, y)), (E_, lambda a, b, y: (b, a, y))):
        k.face('paint', [m(-w, w, h), m(w, w, h), m(w, w, h + .3), m(-w, w, h + .3)], c, o)
        for i in range(n): (a, y0), (b, y1) = f(i / n), f((i + 1) / n); k.face('paint', [m(-a, a, y0), m(a, a, y0), m(b, b, y1), m(-b, b, y1)], dim(c, 1 - .03 * i), (o[0], o[1], 1))
    for v, o in ((w - .06, N), (w + .0, SO)): level(k, 'paint', -w, w, v, 0, h, dim(c, .82), dim(c, .95), o)
    pipe(k, (0, 0, H - .1), (0, 0, H + .4), .03, 0xc9cccd)
    return shaded(k, reach=2, strength=.35, rays=12)


def benches(far=False):
    """Tables and benches of orange boards, 11 m of them one after another."""
    k = Kit(seed=77); r = rnd(77)
    for i in range(5):
        a, b = -5.5 + i * 2.25, -5.5 + i * 2.25 + 2.05; c = dim(0xd98f55, r.uniform(.92, 1.06))
        for v, w, y in ((-.68, .13, .46), (0, .36, .76), (.68, .13, .46)): k.box('paint' if far else 'wood', a, b, v - w, v + w, y - .035, y, c, skip='b')
        if not far:
            for u in (a + .2, b - .2): k.bar('paint', (u, -.72, .42), (u, .72, .42), .04, .04, 0x6e7377); k.bar('paint', (u, -.5, 0), (u, -.1, .72), .04, .04, 0x6e7377); k.bar('paint', (u, .5, 0), (u, .1, .72), .04, .04, 0x6e7377)
    return shaded(k, reach=.5, strength=.4, rays=10)


def barrier(far=False):
    """2 m of plastic barriers, one red, one white."""
    k = Kit(seed=78)
    for a, c in ((-1.0, 0xc8544c), (0.0, 0xece9e2)):
        P = [(-.24, 0), (-.24, .22), (-.1, .42), (-.08, .8), (.08, .8), (.1, .42), (.24, .22), (.24, 0)]
        for p, z in zip(P, P[1:]): q(k, 'paint', [(a + .02, *p), (a + .98, *p), (a + .98, *z), (a + .02, *z)], lambda _, __, y: dim(c, .82) if y < .15 else c, (0, -(z[1] - p[1]), z[0] - p[0]))
        if far: continue
        for u, o in ((a + .02, W_), (a + .98, E_)):
            for i in range(1, len(P) - 1): k.face('paint', [(u, *P[0]), (u, *P[i]), (u, *P[i + 1])], dim(c, .8), o)
    return shaded(k, reach=.4, strength=.35, rays=10)


def boom():
    """The yellow pole across the walk."""
    k = Kit(seed=79); pipe(k, (-1.9, 0, .95), (1.9, 0, .95), .045, YELLOW, n=6)
    for u in (-1.8, 1.8): k.box('paint', u - .05, u + .05, -.05, .05, 0, 1.05, YELLOW, skip='b'); k.box('concrete', u - .2, u + .2, -.2, .2, -.1, .1, CONC2)
    return shaded(k, reach=.4, strength=.3, rays=10)


def cabins(far=False):
    """The grey cabinets and a post box of the start's side."""
    k = Kit(seed=80)
    for u, w, h in ((-.75, .8, 1.35), (.15, .8, 1.15), (.95, .6, .8)): k.box('paint', u - w / 2, u + w / 2, 0, .5, .08, h, 0xb7bab8, skip='b'); k.box('paint', u - w / 2 - .03, u + w / 2 + .03, -.04, .53, h, h + .04, 0x9da1a0, skip='')
    k.box('concrete', -1.25, 1.35, -.05, .55, -.1, .08, CONC2)
    return shaded(k, reach=.4, strength=.35, rays=10)


NAVY_, REDB = 0x33404f, 0xa84a4c
BOARDS = [('BIKERNIEKI', INK, LIME), ('SPEEDWAY', INK, 0xe8e6df), ('RIGA', NAVY_, 0xe8e6df), ('LINNARING', INK, LIME), (None, INK, 0xe8e6df)]
AIRS = ['FULL GAS', 'NO BRAKES', 'TURN LEFT']
M = {}
for i, (w, c, ink) in enumerate(BOARDS): M[f'brd{i + 1}'] = lambda w=w, c=c, ink=ink, i=i: board(w, c, ink, 100 + i); M[f'brd{i + 1}far'] = lambda w=w, c=c, ink=ink, i=i: board(w, c, ink, 100 + i, True)
for i, w in enumerate(AIRS): M[f'air{i + 1}'] = lambda w=w, i=i: cushion(w, INK, 110 + i); M[f'air{i + 1}far'] = lambda w=w, i=i: cushion(w, INK, 110 + i, True)
for i in (1, 2):
    for w in ('', 'far'): M[f'airb{i}{w}'] = lambda i=i, w=w: cushion_bad(i, bool(w)); M[f'brdb{i}{w}'] = lambda i=i, w=w: board_bad(i, bool(w))
M |= {'airend': airend, 'mgate': meshgate, 'gate': gate, 'gateout': lambda: gate(True), 'tape': tape, 'clock': clock, 'cone': cone, 'mast': mast, 'mastfar': lambda: mast(True), 'stage': stage, 'stagefar': lambda: stage(True), 'leds': leds, 'ledsfar': lambda: leds(True),
      'blowy': lambda: blow(0xe2bd4a, 0x2f323a, 'SLIDE', 63), 'blowr': lambda: blow(0xc2525a, 0xf0ece4, 'RIGA', 64), 'flat1': lambda: cloth(1), 'flat2': lambda: cloth(2), 'boxes': boxes}
for i, c in enumerate((0xc4484a, 0x4f74b8, 0xeceae4, 0xe2c23f)): M[f'bike{i + 1}'] = lambda c=c, i=i: bike(c, 120 + i); M[f'bike{i + 1}far'] = lambda c=c, i=i: bike(c, 120 + i, True)
M |= {'tractor': tractor, 'tractorfar': lambda: tractor(True), 'van': van, 'vanfar': lambda: van(True), 'feather': lambda: feather(0xc8503f), 'stairs': stairs, 'pole1': lambda: flagpole((0x9c3a4c, 0xf0ece4, 0x9c3a4c)), 'pole2': lambda: flagpole((0xf0ece4, 0xc6d25a)), 'pole3': lambda: flagpole((0x4f6fae, 0xe2c23f)),
      'tent': tent, 'tentfar': lambda: tent(True), 'benches': benches, 'benchesfar': lambda: benches(True), 'barrier': barrier, 'barrierfar': lambda: barrier(True), 'boom': boom, 'cabins': cabins}
if not ONLY or any(a.startswith('net') for a in ONLY): M |= {n: (lambda k=k: k) for n, k in nets().items()}
bake('things', M)
