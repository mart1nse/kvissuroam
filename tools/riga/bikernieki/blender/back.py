"""What stands behind the track at Biķernieki: sheds, huts, garages, a tractor, a pond's quay, and the houses past the fence that close the view.
Street photographs, the two recordings, the air photo and the laser flight of 2016 are looked at and measured only.

    /path/to/python-with-bpy tools/riga/bikernieki/blender/back.py [names]        -> public/data/riga/bake/bikback.bin

v = 0 the face towards the track, y = 0 the ground, +u the LEFT hand as seen from the track (so on the lap's left a smaller m, on its right a
greater one). Walls go down below the ground: a thing stands at the height of its own origin (SETBACK: the fronts of three stand well behind theirs). <name>far: the same outline, a tenth of the faces.
  waveshed1, waveshed2   the two long open shelters of corrugated fibre cement behind the first left wall, 24.2 and 19.5 m
  posthut                the low grey hut with dark red posts at the pit exit
  garagerow, yardhouse, yardback   the garages' end, the yard's house with its front of field stones, the long low house across that yard
  platformcabin          the grey metal cabin on the deck past the main stand's end; netframe the bare pipe frame over the walk's gate
  bluebox10              the ten-foot container, white paint on its end (blots, no letters); powerpole the leaning concrete pole
  quay     5.0 m         a bay of the pond's concrete edge: its high side looks AWAY from the track, to the water
  redtractor             small, red, a white cab, nobody's name; tyrefield the low mound of old tyres, 16 by 22 m
  tyrerow  5.2 m         a bay of the bare tyre row round the trap: eight stacks, no belt; yardlamp the car park's lamp, 9 m
  tunnelmouth            the concrete portal of a walkers' tunnel under the track; its front looks away from the track, its origin is the path's floor
  redroofhouse           beyond the old road's end: its north gable end is the front
  officehall, whitecube, terracehouse   the graphite hall, the white stair tower with green glass, the parking deck with its pickets: the backdrop of
                         the last chicane. The hall's origin is its nearest corner; the deck's front stands 2 m behind its origin
"""
from bik import *

DARKW, DARKW2, SHEET, SHEET2, PURLIN = 0x5d5049, 0x6d5e54, 0x75787a, 0x606366, 0xd9c79a
SLAB, SLAB2, SHADE, LIP = 0xb7b4ac, 0xa09d95, 0x4a4742, 0xc3c1ba
HUT, HUT2, POSTRED, EDGE, DOORB = 0x758cab, 0x667a98, 0x84404a, 0xd8dcdf, 0x6f5145
LILAC, BRICKP, BRICKP2, FASCIA, FASCIAW, DOORR, SHUT = 0xb0aca6, 0xcbc4ba, 0xb9b1a6, 0x4d5058, 0xe4e2dc, 0x6f514a, 0xa4a8ac
STONE, STONED, PINKD, TANB, RIBROOF = 0xc9b183, 0x97835f, 0xcbaea2, 0xbf9f7f, 0x4f4b4d
PIPE, PIPER, PIPEG = 0x8f928b, 0x8c7666, 0x9db0a0
BOXB, BOXB2, BOXT, SPRAY = 0x3a68ae, 0x315996, 0x86aede, 0xe8edf4
POLE, POLED, TYRE, TYRE2, TYRE3 = 0xbdb7a9, 0x9c9689, 0x34353b, 0x43444a, 0x595a5e
TRED, TWHITE = 0xc04a42, 0xe6e6e2
GRAPH, GRAPH2, GRAPHD, ORANGE, PALEB, GLASSD, GLASSG, MULL = 0x7a7c81, 0x72747a, 0x55585f, 0xb9583d, 0xcfc1b8, 0x3b4a55, 0x79b0a2, 0x9aa1a6
PANELG, WINGL, WHITEP, WHITEJ = 0x6f7a7f, 0xb4bcbf, 0xe9ebec, 0xc9cdd0
ROOFR, ROOFR2, CREAMW = 0xb8604f, 0xa45344, 0xd9d0bf
BINB, BING = 0x3f6fae, 0x4d6f56


# ---------------------------------------------------------------- tools
SETBACK = {'yardback': 11.0, 'tyrefield': 6.0, 'redroofhouse': 18.0}


def done(k, reach=1.2, strength=0.6, rays=22, ground=0.0, back=0.0):
    """Shaded; the dark frames of parts.py's windows as paint (their `metal` goes near black under the trees). back: its front stands so many metres
    behind its origin (the heights the game has beside the lap end 46 m from it: an origin farther off would stand at the track's own height)."""
    for f in k.f:
        if f.part == 'metal': f.part = 'paint'
    k = shaded(k, reach=reach, strength=strength, rays=rays, ground=ground)
    if back:
        for f in k.f: f.p = [(p[0], p[1], p[2] + back) for p in f.p]          # (a Face's corners are u, y, v)
    return k


def quad(k, pts, col, out, part='paint', lit=False): k.face(part, pts, col, out, lit)
def rod(k, a, b, r, col, n=4): k.tube('paint', [a, b], r, col, n)
def spin(i, seed=0): q = math.sin(i * 127.1 + seed * 311.7) * 43758.5453; return q - math.floor(q)


def dirt(col, y0, foot=.82, h=.7, top=None, head=.93, seed=1.0):
    """A wall's colour: dark towards its foot, a little under its top, uneven along it."""
    def c(u, v, y):
        d = foot + (1 - foot) * min(1, max(0, y - y0) / h) ** .6
        if top is not None: d *= head + (1 - head) * min(1, max(0, top - y) / .4)
        return dim(col, d * (1 + .035 * math.sin(u * 1.9 + v * 2.3 + seed) * math.sin(u * .47 - v * .71 + y + seed * 3)))
    return c


def wall(k, a, b, y0, y1, col, out, part='paint', step=0, foot=.82, rows=(), seed=1.0):
    """A plain wall from a to b ((u, v)): cut in lengths and at y .7, so its dirt shows."""
    n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step)) if step else 1; c = dirt(col, max(y0, 0), foot, top=y1, seed=seed)
    P = lambda i, y: (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, y); ys = sorted({y0, y1, *[y for y in rows if y0 < y < y1]})
    for i in range(n):
        for p, q in zip(ys, ys[1:]): quad(k, [P(i, p), P(i + 1, p), P(i + 1, q), P(i, q)], c, (out[0], out[1], 0), part)


def door(s0, s1, y1, col, y0=0.0, depth=.1, **o): return opening(s0, s1, y0, y1, fw=0, panel=1.0, door=col, depth=depth, **o)
def pane(s0, s1, y0, y1, nx=2, ny=1, frame=0x8a8580, glass=GLASSD, depth=.12, fw=.07, **o): return opening(s0, s1, y0, y1, nx=nx, ny=ny, frame=frame, glass=glass, depth=depth, fw=fw, **o)


def leaves(k, P, out, s0, s1, y0, y1, n, col, o=-.08, line=.5):
    """Dark joints of a door's boards: P(s, out, y)."""
    for i in range(1, n):
        s = s0 + (s1 - s0) * i / n; quad(k, [P(s - .012, o, y0), P(s + .012, o, y0), P(s + .012, o, y1), P(s - .012, o, y1)], dim(col, line), (out[0], out[1], 0))


def roofslab(k, u0, u1, v0, v1, y, h, edge, top=0x8b8c8c, under=True, skip='', part='paint'):
    """A flat roof's slab, its edge pale: y its underside, h its thickness."""
    k.box(part, u0, u1, v0, v1, y, y + h, lambda u, v, z: dim(edge, .8 if z < y + h * .5 else 1), skip='bt' + skip); quad(k, [(u0, v0, y + h), (u1, v0, y + h), (u1, v1, y + h), (u0, v1, y + h)], top, UP)
    if under: quad(k, [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], dim(edge, .62), DOWN)


def bar(k, a, b, w, h, col, skip=''): k.bar('paint', a, b, w, h, col, skip)


# ---------------------------------------------------------------- the two shelters
def waves(L, posts, seed, far=False, board=PURLIN):
    """L metres of roof 6.2 deep, its eaves 2.4 m up at the front, 2.72 at the back."""
    k = Kit(seed=seed); D = 6.2; Y = lambda v: 2.4 + .32 * (v + .3) / (D + .3); a, b = -L / 2, L / 2; pitch = .23; n = round(L / pitch / 2) * 2; X = lambda i: a + L * i / n
    tone = lambda i: .9 + .16 * spin(i // 5, seed)                                    # (a sheet is five waves wide)
    if far:
        quad(k, [(a, -.3, Y(-.3) - .03), (b, -.3, Y(-.3) - .03), (b, -.3, Y(-.3) + .04), (a, -.3, Y(-.3) + .04)], SHEET2, FRONT)
        quad(k, [(a, -.3, Y(-.3) + .04), (b, -.3, Y(-.3) + .04), (b, D, Y(D)), (a, D, Y(D))], SHEET, UP); quad(k, [(a, -.3, Y(-.3) - .03), (b, -.3, Y(-.3) - .03), (b, D, Y(D) - .05), (a, D, Y(D) - .05)], SHADE, DOWN)
        quad(k, [(a, .0, 2.2), (b, .0, 2.2), (b, .0, 2.35), (a, .0, 2.35)], board, FRONT)
        for u in posts: k.box('paint', u - .06, u + .06, 0, .12, -.1, 2.2, DARKW, skip='bts')
        quad(k, [(a, D - .1, -.1), (b, D - .1, -.1), (b, D - .1, 1.35), (a, D - .1, 1.35)], SLAB2, FRONT)
        return done(k, rays=16)
    # the sheets' front edge: a row of waves with a thickness of its own, the underside of each lying in the shade
    for i in range(n):
        z0, z1 = (.085 if i % 2 else -.03), (-.03 if i % 2 else .085); y = Y(-.3); t = tone(i); x0, x1 = X(i), X(i + 1); up = (0, -.2, 1)
        jag = .03 * (spin(i // 5, seed + 4) - .5); v0 = -.3 + jag
        quad(k, [(x0, v0, y + z0 - .02), (x1, v0, y + z1 - .02), (x1, v0, y + z1 + .016), (x0, v0, y + z0 + .016)], lambda u, v, q, y=y, t=t: dim(LIP, t * (.95 if q > y + .02 else .55)), FRONT)
        quad(k, [(x0, v0, y + z0 - .02), (x1, v0, y + z1 - .02), (x1, .75, Y(.75) + z1 - .02), (x0, .75, Y(.75) + z0 - .02)], dim(SHADE, t * (1.05 if z0 > z1 else .8)), DOWN)
    for j in range(max(1, round(L / 2))):                                             # (their tops, only the sky sees them)
        x0, x1 = a + L * j / round(L / 2), a + L * (j + 1) / round(L / 2); quad(k, [(x0, -.3, Y(-.3) + .07), (x1, -.3, Y(-.3) + .07), (x1, D, Y(D) + .06), (x0, D, Y(D) + .06)], dim(mixed(SHEET, MOSS2, .25 * spin(j, seed + 1)), .9 + .15 * spin(j, seed)), UP, 'concrete')
    quad(k, [(a, .75, Y(.75)), (b, .75, Y(.75)), (b, D, Y(D)), (a, D, Y(D))], SHADE, DOWN)
    k.box('paint', a, b, -.02, .06, 2.19, 2.345, lambda u, v, y: dim(board, .86 + .18 * spin(int(u * 1.3 + 40), seed)), skip='bs'); k.box('paint', a, b, 5.9, 6.0, 2.45, 2.6, DARKW2, skip='bst')
    k.box('paint', a, b, 2.95, 3.05, 2.36, 2.48, DARKW2, skip='bt')
    for i, u in enumerate(posts):
        c = DARKW if i % 3 else DARKW2; lean = .05 * (spin(i, seed) - .5)
        k.bar('paint', (u, .05, -.4), (u + lean, .05, 2.2), .11, .11, lambda p, q, y, c=c: dim(c, .75 if y < .3 else 1), 'az'); k.bar('paint', (u, 5.9, -.4), (u, 5.9, 2.5), .11, .11, DARKW2, 'az')
        k.bar('paint', (u, .0, 2.3), (u, 5.95, 2.56), .06, .14, DARKW2, 'az')
        for s in (-1, 1):                                                              # the slanted struts, one side pale and newer
            if a < u + s * .95 < b: k.bar('paint', (u, .05, 1.35), (u + s * .95, .05, 2.2), .07, .07, WOOD if (i + s) % 4 == 1 else DARKW, 'az')
        if i % 2 == 0: k.bar('paint', (u, .2, .5), (u, 2.3, 2.38), .07, .07, OLDWOOD, 'az')
    # a level rail from post to post, and the slabs of the old speedway fence that close the back
    for p, q in zip(posts, posts[1:]):
        if spin(int(p * 3), seed) > .3: k.bar('paint', (p, .05, .95 + .06 * spin(int(p), seed)), (q, .05, .95 + .06 * spin(int(q), seed)), .05, .1, OLDWOOD, 'az')
    m = round(L / 2.42)
    for i in range(m):
        x0, x1 = a + L * i / m, a + L * (i + 1) / m; t = .9 + .16 * spin(i, seed + 9); k.box('concrete', x0 + .07, x1 - .07, 6.02, 6.08, -.5, 1.35 - .05 * spin(i, seed + 2), lambda u, v, y, t=t: dim(SLAB, t * (.74 if y < .1 else 1)), skip='bsew')
        k.box('concrete', x0 - .07, x0 + .07, 5.98, 6.1, -.5, 1.5, SLAB2, skip='bs')
    return done(k)


def rowposts(L, n): return [-L / 2 + .15 + (L - .3) * i / n for i in range(n + 1)]
GREYB = 0xa59d90                                                               # (the first one's board has gone grey, the second's is still yellow)
def waveshed1(): return waves(24.2, rowposts(24.2, 9), 3, board=GREYB)
def waveshed1far(): return waves(24.2, rowposts(24.2, 9), 3, True, GREYB)
def waveshed2(): return waves(19.5, rowposts(19.5, 7), 8)
def waveshed2far(): return waves(19.5, rowposts(19.5, 7), 8, True)


# ---------------------------------------------------------------- the hut at the pit exit: 5.8 along, 6.7 deep; its corner -u stands towards the start
def posthut(far=False):
    k = Kit(seed=5); U, D, H = 2.9, 6.7, 2.42
    if far:
        for a, b, o, c in (((-U, 0), (U, 0), (0, -1), dim(HUT, .74)), ((-U, 0), (-U, D), (-1, 0), dim(HUT, .86)), ((U, 0), (U, D), (1, 0), HUT2), ((-U, D), (U, D), (0, 1), HUT2)): wall(k, a, b, -.4, H, c, o, rows=(.5, 1.7) if c != HUT2 else ())
        roofslab(k, -U - .42, U + .42, -.42, D + .3, H, .15, EDGE, skip='s')
        for u in (-2.9, -.95, .95, 2.9): quad(k, [(u - .14, -.05, -.2), (u + .14, -.05, -.2), (u + .14, -.05, H), (u - .14, -.05, H)], dim(POSTRED, .76), FRONT)
        for v in (.1, 2.2, 4.4, 6.5): quad(k, [(-U - .05, v - .14, -.2), (-U - .05, v + .14, -.2), (-U - .05, v + .14, H), (-U - .05, v - .14, H)], dim(POSTRED, .8), (-1, 0, 0))
        return done(k, rays=16, strength=.2)
    facade(k, (-U, 0), (U, 0), (0, -1), -.5, H, [], HUT, yg=0, foot=.66, rows=(.35, 1.2))
    facade(k, (-U, 0), (-U, D), (-1, 0), -.5, H, [door(5.05, 5.75, 2.02, DOORB), pane(.72, 1.0, 1.25, 1.85, 1, 1, 0xd7dadb, 0x9fb3bb, .05, .04)], HUT, yg=0, foot=.66)
    facade(k, (U, 0), (U, D), (1, 0), -.5, H, [], HUT2, yg=0, foot=.66); facade(k, (-U, D), (U, D), (0, 1), -.5, H, [], HUT2, yg=0, foot=.66)
    # posts flat on the wall, a dark strip between two panels beside each; a board along the wall's head and a tarred foot
    red = lambda u, v, y: dim(POSTRED, .62 if y < .15 else .9 + .12 * math.sin(y * 3 + u))
    for u in (-2.78, -.95, .95, 2.78): k.box('paint', u - .14, u + .14, -.06, 0, -.3, H, red, skip='bts'); quad(k, [(u + .15, -.012, 0), (u + .21, -.012, 0), (u + .21, -.012, H), (u + .15, -.012, H)], 0xb8c4d2, FRONT)
    for v in (.14, 2.3, 4.45, 6.56): k.box('paint', -U - .06, -U, v - .14, v + .14, -.3, H, red, skip='bte')
    k.box('paint', -U - .03, U + .03, -.03, 0, -.3, .16, 0x4c4a4c, skip='bs'); k.box('paint', -U - .03, -U, -.03, D, -.3, .16, 0x4c4a4c, skip='be')
    k.box('paint', -U, U, -.035, 0, H - .17, H, 0x6b444e, skip='bts'); k.box('paint', -U - .035, -U, 0, D, H - .17, H, 0x6b444e, skip='bte')
    for u, y, w, h, c in ((-2.0, 1.62, .26, .34, 0xdedccf), (.3, 1.7, .22, .3, 0xe0d29a), (1.9, 1.62, .24, .32, 0xdedccf)): k.box('paint', u - w / 2, u + w / 2, -.025, 0, y - h / 2, y + h / 2, c, skip='bs')
    for u in (-2.0, 1.9): quad(k, [(u - .07, -.03, 1.55), (u + .07, -.03, 1.55), (u + .07, -.03, 1.66), (u - .07, -.03, 1.66)], 0x4e5a68, FRONT)
    for v, c in ((3.4, 0xdedccf), (1.5, 0xc7504a)): quad(k, [(-U - .02, v - .13, 1.5), (-U - .02, v + .13, 1.5), (-U - .02, v + .13, 1.84), (-U - .02, v - .13, 1.84)], c, (-1, 0, 0))
    quad(k, [(-U - .015, 4.75, .2), (-U - .015, 4.97, .2), (-U - .015, 4.97, H - .2), (-U - .015, 4.75, H - .2)], 0xc3ccd4, (-1, 0, 0))
    roofslab(k, -U - .45, U + .45, -.45, D + .3, H, .15, EDGE); k.box('paint', -U - .2, U + .2, -.2, D, H + .15, H + .2, 0x77787a, skip='b')
    k.box('concrete', -U - .5, U + .5, -.7, 0, -.4, .05, CONC2, skip='bs')
    rod(k, (2.2, -.05, .1), (2.2, -.05, H), .035, 0x8f979e, 5); bar(k, (-1.3, -.02, 2.05), (-1.3, -.2, 2.12), .05, .05, STEEL); k.box('paint', -1.4, -1.2, -.34, -.18, 2.02, 2.16, 0xc9ccd0)
    return done(k)


# ---------------------------------------------------------------- the garages: their end to the track, their doors on the side of -u (greater m)
def garagerow(far=False):
    k = Kit(seed=11); A, B, D, H = 3.05, -3.2, 20.9, 2.95
    P = lambda s, o, y: (B - o, s, y)                                                  # (along the doors' side: s from the track end)
    if far:
        quad(k, [(B, 0, -.5), (A, 0, -.5), (A, 0, H), (B, 0, H)], dirt(BRICKP, 0), FRONT); quad(k, [(B, 0, -.5), (B, D, -.5), (B, D, H - .3), (B, 0, H - .3)], dirt(LILAC, 0), (-1, 0, 0))
        quad(k, [(A, 0, -.5), (A, D, -.5), (A, D, H), (A, 0, H)], dirt(LILAC, 0), (1, 0, 0)); quad(k, [(B - .02, 0, H - .3), (B - .02, D, H - .3), (B - .02, D, H), (B - .02, 0, H)], FASCIA, (-1, 0, 0))
        for s0, s1 in ((1.4, 2.3), (2.8, 3.7), (5.2, 8), (9, 10.6), (13.4, 14.9), (18, 19.8)): quad(k, [P(s0, .02, 0), P(s1, .02, 0), P(s1, .02, 2.1), P(s0, .02, 2.1)], DOORR, (-1, 0, 0))
        for s0, s1 in ((11.2, 12.8), (15.7, 17.4)): quad(k, [P(s0, .02, .8), P(s1, .02, .8), P(s1, .02, 2.2), P(s0, .02, 2.2)], GLASSD, (-1, 0, 0), 'glass')
        roofslab(k, B - .25, A + .3, -.35, D + .2, H, .16, FASCIAW, skip='s', under=False)
        for s0, s1 in ((2.2, 3.6), (5.2, 6.4)): quad(k, [(A + .02, s0, 1.1), (A + .02, s1, 1.1), (A + .02, s1, 2.1), (A + .02, s0, 2.1)], GLASSD, (1, 0, 0), 'glass')
        quad(k, [(A, 7.9, -.5), (A + 6, 7.9, -.5), (A + 6, 7.9, 2.2), (A, 7.9, 2.5)], LILAC, FRONT); quad(k, [(A + 6, 7.9, -.5), (A + 6, 15.8, -.5), (A + 6, 15.8, 2.2), (A + 6, 7.9, 2.2)], LILAC, (1, 0, 0))
        quad(k, [(A, 7.6, 2.55), (A + 6.3, 7.6, 2.25), (A + 6.3, 16, 2.25), (A, 16, 2.55)], 0x7e7f83, UP)
        return done(k, rays=16)
    # the end: pale bricks in three fields between flat piers, two boarded panels
    facade(k, (B, 0), (A, 0), (0, -1), -.6, H, [], BRICKP, 'brick', yg=0, foot=.72)
    for u, w in ((B + .16, .32), (B + 2.2, .26), (A - 1.75, .26), (A - .16, .32)): k.box('brick', u - w / 2, u + w / 2, -.06, 0, -.5, H, dirt(BRICKP2, 0), skip='bts')
    for u0, u1, t in ((B + .45, B + 1.98, 1.0), (A - 1.5, A - .42, .94)): k.box('paint', u0, u1, -.035, 0, .12, H - .28, lambda u, v, y, t=t: dim(0xd2c2b4, t * (.84 if y < .5 else 1)), skip='bs'); leaves(k, lambda s, o, y: (s, -o, y), (0, -1), u0, u1, .12, H - .28, 6, 0xd2c2b4, .04, .78)
    ops = [door(1.4, 2.3, 2.0, DOORR), door(2.8, 3.7, 2.0, DOORR), door(5.2, 8.0, 2.3, dim(DOORR, .82), depth=.22), door(9.0, 10.6, 2.12, DOORR), pane(11.2, 12.8, .85, 2.2, 2, 1, 0x5e4a44, 0x82765c),
           door(13.4, 14.9, 2.12, dim(DOORR, .92)), pane(15.7, 17.4, .85, 2.2, 3, 1, 0x5e4a44), door(18.0, 19.8, 2.12, DOORR)]
    facade(k, (B, 0), (B, D), (-1, 0), -.6, H, ops, LILAC, yg=0, foot=.7)
    for s0, s1, y1, n, d in ((1.4, 2.3, 2, 5, .1), (2.8, 3.7, 2, 5, .1), (5.2, 8.0, 2.3, 2, .22), (9, 10.6, 2.12, 2, .1), (13.4, 14.9, 2.12, 2, .1), (18, 19.8, 2.12, 2, .1)): leaves(k, P, (-1, 0), s0, s1, .02, y1, n, DOORR, -d + .03, .5)
    k.box('paint', B - .06, B, -.05, D, H - .34, H, lambda u, v, y: dim(FASCIA, 1.25 if y > H - .1 else 1), skip='bte')
    facade(k, (A, 0), (A, 7.9), (1, 0), -.6, H, [pane(2.2, 3.6, 1.1, 2.1, 2, 1, 0x77706b), pane(5.2, 6.4, 1.1, 2.1, 2, 1, 0x77706b)], LILAC, yg=0, foot=.7); wall(k, (A, 15.8), (A, D), -.6, H, LILAC, (1, 0), 'plaster', 3, rows=(.7,))
    wall(k, (B, D), (A, D), -.6, H, dim(LILAC, .95), (0, 1), 'plaster')
    roofslab(k, B - .28, A + .32, -.4, D + .2, H, .15, FASCIAW, 0x7f8082); k.box('paint', B - .28, A + .32, -.4, -.3, H + .15, H + .21, 0xf0eeea, skip='b')
    # the lower house joined to it on the coming driver's side, its grey roof falling away from the garages
    a, b, v0, v1 = A, A + 6, 7.9, 15.8
    facade(k, (a, v0), (b, v0), (0, -1), -.6, 2.2, [door(1.0, 1.95, 1.98, 0x7b6a5e), pane(3.2, 4.6, .95, 1.8, 2, 1, 0x8a847e)], 0x9d9a9e, yg=0, foot=.7); facade(k, (b, v0), (b, v1), (1, 0), -.6, 2.2, [pane(2.6, 4.2, .95, 1.8, 2, 1, 0x8a847e)], 0xa3a09f, yg=0, foot=.7)
    quad(k, [(a, v0, 2.2), (b, v0, 2.2), (a, v0, 2.52)], 0x9d9a9e, FRONT, 'plaster'); quad(k, [(a, v0 - .25, 2.6), (b + .3, v0 - .25, 2.27), (b + .3, v1 + .2, 2.27), (a, v1 + .2, 2.6)], 0x83858a, (.05, 0, 1)); quad(k, [(a, v0 - .25, 2.5), (b + .3, v0 - .25, 2.17), (b + .3, v0 - .25, 2.27), (a, v0 - .25, 2.6)], FASCIAW, FRONT)
    quad(k, [(b + .3, v0 - .25, 2.17), (b + .3, v1 + .2, 2.17), (b + .3, v1 + .2, 2.27), (b + .3, v0 - .25, 2.27)], FASCIAW, (1, 0, 0)); quad(k, [(a, v0 - .25, 2.5), (b + .3, v0 - .25, 2.17), (b + .3, v0, 2.17), (a, v0, 2.5)], dim(FASCIAW, .6), DOWN)
    rod(k, (B - .1, D - .6, .1), (B - .1, D - .6, H), .05, 0x8f9296, 5); rod(k, (A + .1, .7, .1), (A + .1, .7, H), .05, 0x8f9296, 5); k.box('paint', B - .16, B, 4.2, 4.65, 1.2, 1.75, 0xa8adb0, skip='be')
    return done(k)


# ---------------------------------------------------------------- the yard's house: origin at m 3542 on its front (q -28.2); +6.5 the corner towards the coming cars
def fieldstones(k, P, s0, s1, y0, y1, out, seed, size=.36):
    """A wall of split field stones, each its own colour, joints darker and lower: rows of uneven stones cut from one another."""
    rnd = random.Random(seed); y = y0; quad(k, [P(s0, 0, y0), P(s1, 0, y0), P(s1, 0, y1), P(s0, 0, y1)], dirt(0xa8926a, 0, .72), out)
    while y < y1 - .05:
        h = min(y1 - y, size * rnd.uniform(.75, 1.2)); s = s0
        if y1 - y - h < .12: h = y1 - y
        while s < s1 - .04:
            w = min(s1 - s, size * rnd.uniform(.8, 1.9))
            if s1 - s - w < .15: w = s1 - s
            g = .006; j = [rnd.uniform(0, .034) for _ in range(8)]; t = rnd.random(); c = mixed(STONE, 0xb9a68e if t < .3 else 0xa8a19a if t < .45 else 0xd6bd87, .75) if t < .75 else STONE; c = dim(c, rnd.uniform(.86, 1.08) * (.8 if y < .3 else 1)); o = rnd.uniform(.02, .045)
            quad(k, [P(s + g + j[0], o, y + g + j[1]), P(s + w - g - j[2], o, y + g + j[3]), P(s + w - g - j[4], o, y + h - g - j[5]), P(s + g + j[6], o, y + h - g - j[7])], c, out, 'stone'); s += w
        y += h


def yardhouse(far=False):
    k = Kit(seed=13); A, B, D, H = 6.5, -6.4, 23.8, 2.85; S0, S1 = -6.0, -1.62; Q = lambda s, o, y: (A + o, s, y)      # (Q: the face to the coming cars, s from the near corner back)
    hang = lambda y: (y - H) * 0
    if far:
        quad(k, [(S1, 0, -.5), (A, 0, -.5), (A, 0, H), (S1, 0, H)], dirt(BRICKP, 0), FRONT); quad(k, [(S0, -.03, -.5), (S1, -.03, -.5), (S1, -.03, 2.75), (S0, -.03, 2.75)], dirt(0xb8a68a, 0), FRONT); quad(k, [(S1, -.05, 0), (S1 + 1, -.05, 0), (S1 + 1, -.05, 2.2), (S1, -.05, 2.2)], PINKD, FRONT)
        quad(k, [(A, 0, -.5), (A, 4.8, -.5), (A, 4.8, H), (A, 0, H)], dirt(TANB, 0), (1, 0, 0)); quad(k, [(A, 4.8, -.5), (A, D, -.5), (A, D, H), (A, 4.8, H)], dirt(BRICKP, 0), (1, 0, 0)); quad(k, [(B, 0, -.5), (B, D, -.5), (B, D, H), (B, 0, H)], dirt(BRICKP2, 0), (-1, 0, 0))
        for s0, s1, y, c in ((4.8, 7.6, 2.3, 0x8b7768), (8.8, 10.8, 2.35, SHUT), (14.6, 16.8, 2.1, 0x7d8286)): quad(k, [Q(s0, .02, 0), Q(s1, .02, 0), Q(s1, .02, y), Q(s0, .02, y)], c, (1, 0, 0))
        k.box('paint', -1.4, A + .5, -.55, -.5, H - .12, H + .3, FASCIAW, skip='bs'); k.box('paint', S0 - .9, S1, -.6, .1, 2.75, 2.95, FASCIAW, skip='')
        quad(k, [(A + .5, -.5, H + .2), (A + .5, D, H + .2), (0, D, H - .05), (0, -.5, H - .05)], RIBROOF, UP); quad(k, [(0, -.5, H - .05), (0, D, H - .05), (B - .3, D, H + .2), (B - .3, -.5, H + .2)], RIBROOF, UP); quad(k, [(A + .5, -.5, H - .02), (A + .5, D, H - .02), (A + .5, D, H + .2), (A + .5, -.5, H + .2)], 0x9a9a9c, (1, 0, 0))
        return done(k, rays=16)
    # the front: white brick, a pale door, then the stones
    facade(k, (S1 + 1.02, 0), (A, 0), (0, -1), -.6, H, [], BRICKP, 'brick', yg=0, foot=.7); k.box('paint', S1, S1 + 1.02, -.05, 0, -.3, H, 0x6a5a52, skip='bts'); k.box('paint', S1 + .07, S1 + .95, -.075, -.05, 0, 2.3, lambda u, v, y: dim(PINKD, .78 if y < .2 else 1), skip='bs')
    leaves(k, lambda s, o, y: (s, -o, y), (0, -1), S1 + .07, S1 + .95, .05, 2.25, 3, PINKD, .08, .72); k.box('paint', S1 + .15, S1 + .22, -.12, -.075, .95, 1.12, 0x4b4b50, skip='s')
    fieldstones(k, lambda s, o, y: (s, -o, y), S0, S1, -.45, 2.75, FRONT, 4); fieldstones(k, lambda s, o, y: (S0 - o, s, y), 0, 3.0, -.45, 2.75, (-1, 0, 0), 9, .5)
    wall(k, (S0, 3), (B, D), -.6, H, BRICKP2, (-1, 0), 'brick', 5, rows=(.7,))
    # the side to the coming cars: tan bricks at the corner, white ones, a wooden double door, a shutter, a grille
    ops = [door(4.8, 7.6, 2.35, 0x8b7768, depth=.12), door(8.8, 10.8, 2.4, SHUT, depth=.14), pane(14.6, 16.8, .55, 2.15, 7, 1, 0x6d7276, 0x8b9399, .1, .05), door(18.6, 19.6, 2.1, DOORB)]
    facade(k, (A, 0), (A, 3.6), (1, 0), -.6, H, [], TANB, 'brick', yg=0, foot=.74); shift = lambda o: dict(o, s0=o['s0'] - 3.6, s1=o['s1'] - 3.6)
    facade(k, (A, 3.6), (A, D), (1, 0), -.6, H, [shift(o) for o in ops], BRICKP, 'brick', yg=0, foot=.72)
    leaves(k, Q, (1, 0), 4.8, 7.6, .02, 2.33, 14, 0x8b7768, -.095, .8); quad(k, [Q(6.18, -.08, .02), Q(6.22, -.08, .02), Q(6.22, -.08, 2.33), Q(6.18, -.08, 2.33)], 0x413a36, (1, 0, 0))
    for a, b in ((4.85, 6.15), (6.25, 7.55)): k.bar('paint', Q(a, -.07, .15), Q(b, -.07, 2.2), .05, .09, 0xa28c78, 'az')
    k.box('paint', A, A + .05, 4.65, 7.75, 2.35, 2.47, 0x5e4d43, skip='bw')
    for i in range(12): y = .1 + i * .19; quad(k, [Q(8.8, -.11, y), Q(10.8, -.11, y), Q(10.8, -.11, y + .03), Q(8.8, -.11, y + .03)], dim(SHUT, .72), (1, 0, 0))
    rod(k, Q(12.3, .1, .75), Q(12.3, .1, H - .05), .05, 0xb3b6b8, 6); rod(k, Q(12.3, .1, -.1), Q(12.3, .1, .4), .055, 0xb94a45, 6); rod(k, Q(12.3, .1, .4), Q(12.3, .1, .75), .055, WHITEW, 6)
    rod(k, Q(2.4, .1, -.1), Q(2.4, .1, .35), .055, 0xb94a45, 6); rod(k, Q(2.4, .1, .35), Q(2.4, .1, .7), .055, WHITEW, 6)
    # the roofs: two low ribbed ones falling to a gutter between them, a deep white board along the front; the stones have a slab of their own
    ov = .55
    for u0, y0, u1, y1 in ((A + ov, H + .22, 0, H - .06), (0, H - .06, B - .35, H + .22)):
        for i in range(8): p, q = u0 + (u1 - u0) * i / 8, u0 + (u1 - u0) * (i + 1) / 8; a, b = y0 + (y1 - y0) * i / 8, y0 + (y1 - y0) * (i + 1) / 8; quad(k, [(p, -.5, a), (q, -.5, b), (q, D + .2, b), (p, D + .2, a)], dim(RIBROOF, .9 + .16 * (i % 2)), UP)
    n = 30
    for i in range(n):                                                                # (the eaves over the side, ribs end on)
        s0, s1 = -.5 + (D + .7) * i / n, -.5 + (D + .7) * (i + 1) / n; quad(k, [(A + ov, s0, H + .08), (A + ov, s1, H + .08), (A + ov, s1, H + .22), (A + ov, s0, H + .22)], dim(0xa9abae, .84 if i % 2 else 1), (1, 0, 0))
    quad(k, [(A, -.5, H - .02), (A + ov, -.5, H + .08), (A + ov, D + .2, H + .08), (A, D + .2, H - .02)], 0x6d6966, DOWN)
    k.box('paint', S1 + .15, A + ov, -.56, -.48, H - .16, H + .3, lambda u, v, y: dim(FASCIAW, .8 + .2 * min(1, (y - H + .16) / .3) - .05 * spin(int(u * 2 + 30), 2)), skip='s'); quad(k, [(S1 + .15, -.5, H - .16), (A + ov, -.5, H - .16), (A + ov, 0, H - .02), (S1 + .15, 0, H - .02)], 0x8f8a82, DOWN)
    roofslab(k, S0 - .95, S1 + .12, -.62, 3.4, 2.75, .2, FASCIAW, 0x8d8c88); k.box('paint', S0 - .8, S0 - .68, -.45, -.33, -.4, 2.75, 0x54483f, skip='bt')
    return done(k)


def yardback(far=False):
    """The long low house across the yard, m 3500 to 3535, 27 m behind the garages' end; its front to the track."""
    k = Kit(seed=17); L, D, H = 17.5, 7.0, 2.95
    if far:
        quad(k, [(-L, 0, -.6), (L, 0, -.6), (L, 0, H), (-L, 0, H)], dirt(LILAC, 0), FRONT); roofslab(k, -L - .3, L + .3, -.35, D, H, .18, 0xc9c7c1, 0x77787b, False, 's'); quad(k, [(L, 0, -.6), (L, D, -.6), (L, D, H), (L, 0, H)], LILAC, (1, 0, 0)); quad(k, [(-L, 0, -.6), (-L, D, -.6), (-L, D, H), (-L, 0, H)], LILAC, (-1, 0, 0))
        for i in range(7):
            a = -L + 1.2 + i * 5; w = i % 3 == 0; quad(k, [(a, -.02, .95 if w else 0), (a + (2.4 if w else 2.6), -.02, .95 if w else 0), (a + (2.4 if w else 2.6), -.02, 2.15 if w else 2.3), (a, -.02, 2.15 if w else 2.3)], GLASSD if w else (DOORR, 0x7d766f, 0x5f6a63)[i % 3], FRONT, 'glass' if w else 'paint')
            a += 3.2; w = not i % 2; quad(k, [(a, -.02, 1.2 if w else 0), (a + .9, -.02, 1.2 if w else 0), (a + .9, -.02, 2.1), (a, -.02, 2.1)], GLASSD if w else 0x6b5a50, FRONT, 'glass' if w else 'paint')
        return done(k, rays=16, back=SETBACK['yardback'])
    ops = []
    for i in range(7): s = 1.2 + i * 5; ops.append(pane(s, s + 2.4, .95, 2.15, 3, 1, 0x77706b) if i % 3 == 0 else door(s, s + 2.6, 2.3, (DOORR, 0x7d766f, 0x5f6a63)[i % 3], depth=.16)); ops.append(door(s + 3.3, s + 4.1, 2.05, 0x6b5a50) if i % 2 else pane(s + 3.2, s + 4.1, 1.2, 2.1, 1, 1, 0x77706b))
    facade(k, (-L, 0), (L, 0), (0, -1), -.6, H, ops, LILAC, yg=0, foot=.7)
    for i in range(7):
        if i % 3: s = -L + 1.2 + i * 5; leaves(k, lambda q, o, y: (q, -o, y), (0, -1), s, s + 2.6, .02, 2.28, 2, DOORR, -.13, .45)
    wall(k, (L, 0), (L, D), -.6, H, LILAC, (1, 0), 'plaster', 3.5, rows=(.7,)); wall(k, (-L, 0), (-L, D), -.6, H, LILAC, (-1, 0), 'plaster', 3.5, rows=(.7,)); wall(k, (-L, D), (L, D), -.6, H, dim(LILAC, .95), (0, 1), 'plaster')
    roofslab(k, -L - .3, L + .3, -.4, D + .3, H, .18, 0xc9c7c1, 0x77787b)
    return done(k, back=SETBACK['yardback'])


# ---------------------------------------------------------------- the grey cabin on its deck past the main stand's end (the stand is at +u, a smaller m)
def platformcabin(far=False):
    k = Kit(seed=19); Y, T = 1.92, .3; A, B = .5, -1.7                                # (the deck's underside and thickness; its two ends: +u meets the stand's own walk)
    if far:
        k.box('concrete', B, A, .1, 1.7, Y, Y + T, CONC, skip=''); k.box('concrete', B + .05, B + 1.3, .2, 1.6, -.5, Y, CONC2, skip='bt'); k.box('paint', B + .1, B + 1.7, .45, 1.5, Y + T, Y + T + 1.02, 0x949ba1, skip='b'); k.box('paint', B + .1, B + 1.8, .36, 1.55, Y + T + 1.02, Y + T + 1.08, 0xb9bfc3, skip='b'); k.box('paint', B - .66, B - .06, .32, .74, 0, 1.36, 0xc8cbca, skip='b')
        for y in (.52, 1.02): bar(k, (A, .16, Y + T + y), (B + 1.8, .16, Y + T + y), .045, .045, 0x5b5855)
        bar(k, (A - .05, .16, Y + T), (A - .05, .16, Y + T + 1.02), .045, .045, 0x5b5855)
        return done(k, rays=16)
    deck = lambda u, v, y: dim(mixed(CONC, 0xa38f78, .3), .74 if y < Y + .06 else .9 + .1 * math.sin(u * 3))
    k.box('concrete', B, A, .1, 1.7, Y, Y + T, deck, skip=''); k.box('concrete', B - .06, A, .02, .1, Y + .1, Y + T + .03, CONC2, skip='bs')
    for i in range(3): u = B + .3 + i * .7; quad(k, [(u, .015, Y + .1), (u + .05, .015, Y + .1), (u + .03, .015, Y + T), (u, .015, Y + T)], 0x756b60, FRONT)
    # the pier: courses of cast blocks under a cap that stands out
    for j in range(5):
        y0, y1 = (-.5 if j == 0 else j * .36), (j + 1) * .36
        for i in range(3):
            w = [(-.02, .3, .82, 1.25), (0, .52, 1.0, 1.25)][j % 2]; a, b = B + .05 + w[i], B + .05 + w[i + 1]; t = .86 + .2 * spin(i + j * 3, 5); k.box('concrete', a + .008, b - .008, .2, 1.6, y0, y1 - .015, lambda u, v, y, t=t: dim(CONC, t * (.78 if y < .1 else 1)), skip='bt' + ('' if i == 0 else 'w') + ('' if i == 2 else 'e'))
    k.box('concrete', B - .02, B + 1.38, .13, 1.67, 1.8, Y, CONC2, skip='')
    # rails of dark pipe with a middle one; a ladder of steps goes up behind
    R = 0x5b5855; top = Y + T
    for u in (A - .05,): rod(k, (u, .16, top), (u, .16, top + 1.02), .022, R)
    for y in (.52, 1.02): rod(k, (A - .02, .16, top + y), (B + 1.85, .16, top + y), .022, R)
    for u in (A - .05, B + .08): rod(k, (u, 1.62, top), (u, 1.62, top + 1.02), .022, R)
    for y in (.52, 1.02): rod(k, (A, 1.62, top + y), (B + .08, 1.62, top + y), .022, R)
    rod(k, (B + .08, .16, top), (B + .08, .16, top + 1.02), .022, R); rod(k, (B + .08, .16, top + 1.02), (B + .08, 1.62, top + 1.02), .022, R)
    # the cabin: a ribbed metal box with a frame, vents, a lid that stands out
    a, b, c, d = B + .16, B + 1.74, .42, 1.5; h = 1.02
    k.box('paint', a, b, c, d, top + .05, top + h, lambda u, v, y: dim(0x9ea5aa, .84 if y < top + .2 else 1), skip='bt')
    for i in range(13): u = a + .06 + i * (b - a - .12) / 12; quad(k, [(u, c - .012, top + .1), (u + .035, c - .012, top + .1), (u + .035, c - .012, top + h - .06), (u, c - .012, top + h - .06)], 0x81888e, FRONT)
    for i in range(7): v = c + .08 + i * .15; quad(k, [(a - .012, v, top + .1), (a - .012, v + .035, top + .1), (a - .012, v + .035, top + h - .06), (a - .012, v, top + h - .06)], 0x81888e, (-1, 0, 0))
    k.box('paint', a - .05, b + .05, c - .06, d + .05, top + h, top + h + .06, 0xb9bfc3); k.box('paint', a + .5, a + .95, c - .03, c, top + .35, top + .8, 0x6b7076, skip='bs'); k.box('paint', a - .02, b + .02, c - .02, d, top, top + .05, 0x5a5c60, skip='b')
    # the white cupboard at the ground beside the pier, its pipes and hoses, an old hose off to the garages
    a, b = B - .66, B - .06; k.box('paint', a, b, .32, .74, .08, 1.36, lambda u, v, y: dim(0xd3d6d5, .8 if y < .3 else 1), skip='b'); k.box('concrete', a - .06, b + .04, .28, .8, -.4, .08, CONC2, skip='b'); quad(k, [((a + b) / 2 - .008, .312, .14), ((a + b) / 2 + .008, .312, .14), ((a + b) / 2 + .008, .312, 1.3), ((a + b) / 2 - .008, .312, 1.3)], 0x6d7070, FRONT)
    quad(k, [(a + .06, .31, 1.0), (a + .2, .31, 1.0), (a + .2, .31, 1.14), (a + .06, .31, 1.14)], 0xe0b545, FRONT); k.box('paint', b - .12, b - .07, .28, .32, .66, .8, 0x3f4144, skip='s')
    for i, r in enumerate((.022, .03)): u = B - .02 - i * .05; k.tube('paint', [(u, .5, .1), (u, .5, 1.5), (B + .02, .48, 2.1), (B + .16, .5, top + .3)], r, 0x3c3d42, 5)
    k.tube('paint', [(B + .1, 1.2, top + .25), (B - 1.6, 1.4, 1.95), (B - 4.6, 1.75, 1.7), (B - 8.2, 2.15, 1.64), (B - 11.8, 2.5, 1.76), (B - 14.4, 2.8, 2.02)], .028, 0xb9b3a4, 4)      # (an old hose, on to the corner of the garages' roof)
    return done(k)


# ---------------------------------------------------------------- the bare frame over the walk's gate, 7.6 m of pipes
def netframe(far=False):
    k = Kit(seed=23); H = 4.2; X = (3.8, 1.55, -.9, -3.8)
    if far:
        for i, u in enumerate(X):
            t = (.06, -.04, .09, -.1)[i]; bar(k, (u, 0, -.2), (u, 0, 1.4), .075, .075, 0x79675a, 'az'); bar(k, (u, 0, 1.4), (u + t, 0, H), .07, .07, (PIPEG, PIPE, PIPER, PIPEG)[i], 'az')
        for y, c in ((H - .06, PIPE), (3.15, PIPEG), (1.95, PIPER)): bar(k, (3.88, 0, y), (-3.9, 0, y), .05, .05, c, 'az')
        return done(k, rays=10)
    for i, u in enumerate(X):
        lean = (.06, -.04, .09, -.1)[i]; c = (PIPEG, PIPE, PIPER, PIPEG)[i]
        k.tube('paint', [(u, 0, -.3), (u, 0, 1.4)], .042, 0x79675a, 6); k.tube('paint', [(u, 0, 1.4), (u + lean, 0, H)], .038, c, 6)
        if i in (0, 3): k.tube('paint', [(u - .13, .05, -.3), (u - .13 + lean, .05, H - .1)], .034, PIPER, 6)
        for y in (1.95, 3.15): k.box('paint', u - .06 + lean * y / H, u + .06 + lean * y / H, -.055, .055, y - .035, y + .035, 0x6a5a50, skip='')
        k.lathe('paint', u + lean, 0, [(.05, H), (.05, H + .03)], RUST2, 6)
    for y, a, b, c in ((H - .06, .0, -.03, PIPE), (3.15, .02, -.05, PIPEG), (1.95, -.02, .02, PIPER)):
        k.tube('paint', [(3.88, 0, y + a), (1.5, 0, y - .015), (-.9, 0, y), (-3.95, 0, y + b)], .026, c, 5)
    k.tube('paint', [(-.88, .02, 1.95), (-3.8, .02, 3.12)], .016, PIPER, 4); k.tube('paint', [(1.55, .02, 3.15), (3.8, .02, 1.97)], .016, PIPER, 4)
    k.tube('paint', [(1.55, -.03, H), (1.2, -.03, H - .5), (1.45, -.03, H - 1.0)], .008, 0x4c4c50, 3)
    return done(k, rays=16, reach=.4)


# ---------------------------------------------------------------- the ten-foot container; the coming driver sees its end at +u
# (the container's end as the recordings have it: one ragged field of white over four fifths of it, s from the driver's left, its foot and its top at each;
# a paler blue haze at its upper left; thin dark strokes over the white, curved, nothing to read)
FIELD = [(.27, .62, 1.55), (.42, .3, 1.98), (.6, .22, 1.86), (.78, .24, 2.12), (.98, .2, 2.2), (1.12, .26, 2.06), (1.3, .2, 2.22), (1.52, .22, 2.16), (1.7, .3, 2.27), (1.88, .24, 2.1), (2.06, .34, 2.18), (2.22, .5, 1.9), (2.31, .8, 1.5)]
STROKES = [[(.5, .7), (.62, 1.1), (.56, 1.45), (.8, 1.62)], [(.9, .4), (.86, .85), (1.1, 1.05), (1.02, 1.4)], [(.95, 1.75), (1.2, 1.66), (1.36, 1.84)], [(1.24, 1.5), (1.44, 1.22), (1.34, .9), (1.58, .66)], [(1.62, 1.95), (1.8, 1.62), (1.7, 1.3), (1.92, 1.12)],
           [(1.96, .5), (2.08, .9), (1.98, 1.2)], [(1.5, .42), (1.74, .5), (1.8, .8)], [(2.0, 1.5), (2.14, 1.7), (2.04, 1.96)]]


def bluebox10(far=False):
    k = Kit(seed=29); U, D, H = 1.5, 2.44, 2.59; E = lambda s, o, y: (U + o, D - s, y)      # (E: the end at +u, s from the driver's left)
    if far:
        k.box('paint', -U, U, 0, D, .05, H, dim(BOXB, 1.02), skip='bts'); quad(k, [(-U, 0, H), (U, 0, H), (U, D, H), (-U, D, H)], dim(BOXB, .8), UP); quad(k, [(-U, -.01, H - .13), (U, -.01, H - .13), (U, -.01, H), (-U, -.01, H)], BOXT, FRONT)
        G = FIELD[::max(1, len(FIELD) // 6)] + (FIELD[-1:] if (len(FIELD) - 1) % max(1, len(FIELD) // 6) else FIELD[:0])
        for (s0, a0, b0), (s1, a1, b1) in zip(G, G[1:]): quad(k, [E(s0, .01, a0), E(s1, .01, a1), E(s1, .01, b1), E(s0, .01, b0)], 0xccd5e2, (1, 0, 0), lit=True)
        quad(k, [(-1.5, -.012, .05), (-1.42, -.012, .05), (-1.42, -.012, H), (-1.5, -.012, H)], 0x7c3b3c, FRONT); quad(k, [(-.35, -.01, 1.5), (.2, -.01, 1.5), (.2, -.01, 2.05), (-.35, -.01, 2.05)], 0x3e4a5c, FRONT); quad(k, [(-U, D, .05), (U, D, .05), (U, D, H), (-U, D, H)], BOXB2, BACK)
        return done(k, rays=16)
    worn = lambda c: lambda u, v, y: dim(mixed(c, RUST, .35 if y < .22 else .0), (.78 if y < .3 else 1) * (1 + .04 * math.sin(u * 5 + v * 4 + y)))
    def ribs(P, L, out, n, y0, y1, c, d=.036, gap=None):
        """Trapezoid sheet: P(s, out, y)."""
        w = L / n
        for i in range(n):
            s = i * w; A = [(s, 0), (s + w * .32, 0), (s + w * .5, -d), (s + w * .82, -d), (s + w, 0)]
            for (p, a), (q, b) in zip(A, A[1:]): t = 1 if a == b == 0 else .9 if a == b else .8 if b < a else 1.06; quad(k, [P(p, a, y0), P(q, b, y0), P(q, b, y1), P(p, a, y1)], worn(dim(c, t)), (out[0], out[1], 0))
    F = lambda s, o, y: (U - .1 - s, -o, y)
    ribs(F, 2 * U - .2, (0, -1), 10, .2, H - .13, BOXB); ribs(lambda s, o, y: (-U + .1 + s, D + o, y), 2 * U - .2, (0, 1), 10, .2, H - .13, BOXB2)
    ribs(lambda s, o, y: (-U - o, .1 + s, y), D - .2, (-1, 0), 8, .2, H - .13, BOXB2); quad(k, [E(.1, 0, .2), E(D - .1, 0, .2), E(D - .1, 0, H - .13), E(.1, 0, H - .13)], worn(BOXB), (1, 0, 0))
    for u in (-1, 1):
        for v in (0, D): k.box('paint', u * U - (.1 if u > 0 else 0), u * U + (.1 if u < 0 else 0), v - (.1 if v else 0), v + (0 if v else .1), .04, H, worn(BOXB2), skip='b')
    for y0, y1, c in ((.06, .2, BOXB2), (H - .13, H, BOXT)):
        k.box('paint', -U, U, -.012, .05, y0, y1, worn(c), skip='b'); k.box('paint', -U, U, D - .05, D + .012, y0, y1, worn(c), skip='bt'); k.box('paint', U - .05, U + .012, 0, D, y0, y1, worn(c), skip='bt'); k.box('paint', -U - .012, -U + .05, 0, D, y0, y1, worn(c), skip='bt')
    quad(k, [(-U, 0, H - .01), (U, 0, H - .01), (U, D, H - .01), (-U, D, H - .01)], dim(BOXB, .8), UP)
    for (s0, a0, b0), (s1, a1, b1) in zip(FIELD, FIELD[1:]):
        tone = lambda u, v, y: mixed(0xc9d5e6, SPRAY, min(1, max(0, .35 + (D - v) * .5 + .3 * math.sin(v * 5 + y * 4)))) if y > a0 + .3 else 0xc3cfe0
        m0, m1 = (a0 + b0) / 2, (a1 + b1) / 2; quad(k, [E(s0, .012, a0), E(s1, .012, a1), E(s1, .012, m1), E(s0, .012, m0)], tone, (1, 0, 0), lit=True); quad(k, [E(s0, .012, m0), E(s1, .012, m1), E(s1, .012, b1), E(s0, .012, b0)], tone, (1, 0, 0), lit=True)
    for p in ([(.12, 1.62), (.36, 1.7), (.62, 2.02), (.5, 2.3), (.16, 2.36)], [(.14, .9), (.3, .8), (.3, 1.4), (.16, 1.5)], [(1.0, 2.24), (1.34, 2.26), (1.62, 2.34), (1.2, 2.38)]):          # (the haze of the can round it)
        for j in range(1, len(p) - 1): quad(k, [E(x, .008, y) for x, y in (p[0], p[j], p[j + 1])], 0x8fa9d2, (1, 0, 0), lit=True)
    for i, l in enumerate(STROKES):
        for j, (p, q) in enumerate(zip(l, l[1:])): d = Vector((q[1] - p[1], p[0] - q[0])).normalized() * (.026 if (i + j) % 3 else .016); quad(k, [E(p[0] - d[0], .022, p[1] - d[1]), E(q[0] - d[0], .022, q[1] - d[1]), E(q[0] + d[0], .022, q[1] + d[1]), E(p[0] + d[0], .022, p[1] + d[1])], 0x33496f if i % 2 else 0x4f6c9c, (1, 0, 0), lit=True)
    for s in (.62, 1.82): k.bar('paint', E(s, .045, .2), E(s, .045, H - .15), .026, .026, 0x9fb2cf, 'az')
    quad(k, [E(1.215, .026, .2), E(1.235, .026, .2), E(1.235, .026, H - .13), E(1.215, .026, H - .13)], 0x2b3f63, (1, 0, 0))
    k.box('paint', -.33, .22, -.03, 0, 1.5, 2.05, 0x3e4a5c, skip='bs')
    for i in range(5): quad(k, [(-.3, -.034, 1.55 + i * .1), (.19, -.034, 1.55 + i * .1), (.19, -.034, 1.59 + i * .1), (-.3, -.034, 1.59 + i * .1)], 0x6d7c92, FRONT)
    # a worn pale patch under the vent, thin streaks of it, no edge anywhere
    for u, w, y0, y1, c in ((-.42, .1, .95, 1.72, 0x6f8cc0), (-.56, .13, .8, 1.86, 0x92a9d0), (-.72, .15, .72, 1.8, 0xb3c3dc), (-.89, .13, .84, 1.7, 0x9db2d4), (-1.03, .1, .98, 1.55, 0x7f99c8)):
        k._smooth('paint', [(u - w / 2, -.008, y0), (u + w / 2, -.008, y0 + .06), (u + w / 2, -.008, y1 - .05), (u - w / 2, -.008, y1)], [Vector(FRONT)] * 4, [soft(BOXB), soft(BOXB), soft(c), soft(c)])
    k.box('paint', -U - .02, -U + .07, -.03, 0, .05, H - .02, 0x7c3b3c, skip='bs')
    for u in (-U + .3, U - .3): k.box('concrete', u - .2, u + .2, .1, D - .1, -.35, .06, CONC2, skip='b')
    return done(k)


# ---------------------------------------------------------------- the pole in the wood
def powerpole(far=False):
    k = Kit(seed=31); H, lx, lv = 9.3, .62, .1; at = lambda y: (lx * y / H, lv * y / H); R = lambda y: .155 - .065 * y / H
    if far: k.tube('concrete', [(*at(-.3), -.3), (*at(H), H)], .12, POLE, 4)
    else:
        ys = [-.4, 1.2, 3.2, 5.2, 7.2, H]; n = 8
        for y0, y1 in zip(ys, ys[1:]):
            a, b = at(y0), at(y1)
            for i in range(n):
                p, q = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; t = .92 + .1 * spin(i, 3); o = math.cos((p + q) / 2), math.sin((p + q) / 2)
                quad(k, [(a[0] + R(y0) * math.cos(p), a[1] + R(y0) * math.sin(p), y0), (a[0] + R(y0) * math.cos(q), a[1] + R(y0) * math.sin(q), y0), (b[0] + R(y1) * math.cos(q), b[1] + R(y1) * math.sin(q), y1), (b[0] + R(y1) * math.cos(p), b[1] + R(y1) * math.sin(p), y1)],
                     lambda u, v, y, t=t: dim(mixed(POLE, MOSS2, max(0, .35 - y * .15)), t), (*o, 0), 'concrete')
        k.lathe('concrete', *at(H), [(R(H), H), (.02, H + .05)], POLED, n)
        for y in (6.38, 6.62): k.lathe('paint', *at(y), [(R(y) + .012, y), (R(y) + .012, y + .06)], RUST2, n)
        k.lathe('concrete', 0, 0, [(.34, -.3), (.3, .06), (.18, .1)], CONC2, 8)
    y = 6.55; c = at(y)
    for s in (-1, 1):                                                                 # two pairs of slats fall away outwards from the band; a glass insulator at each end
        for v in ((-.1,) if far else (-.1, .1)): bar(k, (c[0], c[1] + v, y + .05), (c[0] + s * 1.12, c[1] + v, y - .3 - (.12 if s > 0 else 0)), .05, .06, 0xb5a793 if not far else POLE, 'a')
        if far: continue
        e = (c[0] + s * 1.04, c[1], y - .26 - (.12 if s > 0 else 0)); k.lathe('paint', e[0], e[1], [(.02, e[2]), (.02, e[2] + .1), (.055, e[2] + .1), (.05, e[2] + .2), (.02, e[2] + .24)], 0x7da08f, 6)
        rod(k, (c[0], c[1], y - .55), (c[0] + s * .6, c[1], y - .17), .014, RUST, 4); k.bar('paint', (e[0], e[1] - .12, e[2]), (e[0], e[1] + .12, e[2]), .05, .02, RUST2, 'az')
    return done(k, rays=16, reach=.6)


# ---------------------------------------------------------------- the pond's edge: a bay of 5 m; the side to the track lies in the ground, the other falls to the water
def quay(far=False):
    k = Kit(seed=37); a, b = -2.5, 2.5; T, W = .05, .46; wet = lambda u, v, y: dim(mixed(CONC, MOSS2, max(0, min(.7, (-.25 - y) * 1.1))), .62 + .38 * min(1, max(0, (y + 1.15) / .8)) if y < -.3 else .97 + .05 * math.sin(u * 2.51327 + y * 3))
    if far:
        quad(k, [(a, 0, T), (b, 0, T), (b, W, T), (a, W, T)], CONC, UP); quad(k, [(a, W, -1.1), (b, W, -1.1), (b, W, T), (a, W, T)], wet, BACK); quad(k, [(a, 0, -.35), (b, 0, -.35), (b, 0, T), (a, 0, T)], CONC2, FRONT); return done(k, rays=10, ground=-1.1)
    top = lambda u, v, y: dim(mixed(CONC, MOSS, .28 if v < .1 else .1 + .1 * math.sin(u * 3.77)), 1.02 if v > .3 else .92)
    N = 5
    for i in range(N):                                                                # the coping's stones, a metre each, one chipped; under them the wall's one face in two casts
        x0, x1 = a + i + .008, a + i + .992; dy = .012 * (spin(i, 7) - .5) if 0 < i < N - 1 else 0; t = T + dy; chip = i == 3
        for v0, v1 in ((0, .1), (.1, W - .03)): quad(k, [(x0, v0, t), (x1, v0, t), (x1, v1, t), (x0, v1, t)], top, UP, 'concrete')
        quad(k, [(x0, W - .03, t), (x1, W - .03, t), (x1, W, t - .03), (x0, W, t - .03)], dim(CONC, 1.08), (0, 1, 1), 'concrete')
        if chip:
            m = x0 + .55; quad(k, [(x0, W, t - .2), (m, W, t - .2), (m, W, t - .03), (x0, W, t - .03)], CONC, BACK, 'concrete'); quad(k, [(m, W, t - .2), (x1, W, t - .2), (x1, W, t - .14), (m, W, t - .03)], CONC, BACK, 'concrete'); quad(k, [(m, W, t - .03), (x1, W, t - .14), (x1, W - .1, t - .03)], 0xcfcabd, (0, 1, 1), 'concrete')
        else: quad(k, [(x0, W, t - .2), (x1, W, t - .2), (x1, W, t - .03), (x0, W, t - .03)], CONC, BACK, 'concrete')
        quad(k, [(x0, 0, -.35), (x1, 0, -.35), (x1, 0, t), (x0, 0, t)], lambda u, v, y: dim(CONC2, .7 if y < -.1 else .95), FRONT, 'concrete'); quad(k, [(x1, .01, t - .012), (x1 + .016, .01, t - .012), (x1 + .016, W - .02, t - .012), (x1, W - .02, t - .012)], 0x6f6b62, UP)
    quad(k, [(a, W - .05, T - .2), (b, W - .05, T - .2), (b, W, T - .2), (a, W, T - .2)], 0x7f7b72, DOWN)
    for i in range(4):
        x0, x1 = a + i * 1.25, a + (i + 1) * 1.25
        for y0, y1 in ((-1.3, -.62), (-.62, -.3), (-.3, T - .2)): quad(k, [(x0, W - .05, y0), (x1, W - .05, y0), (x1, W - .05, y1), (x0, W - .05, y1)], wet, BACK, 'concrete')
    for u, w in ((-1.9, .1), (-.4, .16), (.9, .08), (2.1, .13)): quad(k, [(u - w, W - .044, -1.0), (u + w * .6, W - .044, -1.0), (u + w * .3, W - .044, T - .24), (u - w * .5, W - .044, T - .24)], dim(CONC2, .78), BACK)
    for u in (0, ): quad(k, [(u - .012, W - .04, -1.2), (u + .012, W - .04, -1.2), (u + .012, W - .04, T - .2), (u - .012, W - .04, T - .2)], 0x5e5a52, BACK)
    return done(k, rays=20, reach=.8, ground=-1.25)


# ---------------------------------------------------------------- the little tractor: its bonnet to +u
def wheel(k, u, v, r, w, rim, n=14, side=-1, hub=.55):
    """A wheel standing at (u, v), its axle along v; side: which face is seen (-1 the front, 1 the back, 0 both)."""
    A = [2 * math.pi * i / n for i in range(n)]; P = lambda a, q, o: (u + q * math.cos(a), v + o, r + q * math.sin(a)); W = w / 2
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]; m = (a + b) / 2 if i < n - 1 else (a + b + 2 * math.pi) / 2; out = (math.cos(m), 0, math.sin(m))
        quad(k, [P(a, r, -W), P(b, r, -W), P(b, r, W), P(a, r, W)], TYRE if i % 2 else TYRE2, out)
        for s in ((side,) if side else (-1, 1)):
            f = (0, s, 0); quad(k, [P(a, r, s * W), P(b, r, s * W), P(b, r * .86, s * (W + .015)), P(a, r * .86, s * (W + .015))], TYRE2, f); quad(k, [P(a, r * .86, s * (W + .015)), P(b, r * .86, s * (W + .015)), P(b, r * hub, s * W), P(a, r * hub, s * W)], TYRE, f)
            quad(k, [P(a, r * hub, s * W), P(b, r * hub, s * W), P(b, r * .22, s * W * .55), P(a, r * .22, s * W * .55)], rim if i % 7 else dim(rim, .8), f)
    for s in ((side,) if side else (-1, 1)):
        c = [P(A[i], r * .22, s * W * .55) for i in range(0, n, 2)]
        for i in range(1, len(c) - 1): quad(k, [c[0], c[i], c[i + 1]], dim(rim, .7), (0, s, 0))


def redtractor(far=False):
    k = Kit(seed=41); V = .98                                                         # (the middle of its width)
    if far:
        k.box('paint', .35, 1.82, V - .31, V + .31, .78, 1.36, TRED, skip='bw'); k.box('paint', -1.3, .34, V - .56, V + .56, .95, 1.36, TRED, skip='bt'); k.box('glass', -1.3, .34, V - .56, V + .56, 1.36, 2.4, 0x8fa6ae, skip='bt')
        k.box('paint', -1.46, .54, V - .68, V + .68, 2.45, 2.58, TWHITE, skip='b'); k.box('paint', -1.46, .54, V - .68, V + .68, 2.38, 2.45, TRED, skip='bt'); k.box('paint', -1.3, 1.6, V - .2, V + .2, .5, .95, 0x4c4d52, skip='tbew'); k.box('paint', -1.6, -.3, V - .93, V - .56, 1.42, 1.48, TRED, skip='bn')
        for u, r, w in ((-.95, .7, .17), (1.35, .42, .1)):
            for v in (V - .74, V + .74):
                P = lambda i, q, o: (u + r * q * math.cos(i * math.pi / 4 + .39), v + o, r + r * q * math.sin(i * math.pi / 4 + .39))
                for i in range(1, 7): quad(k, [P(0, 1, -w), P(i, 1, -w), P(i + 1, 1, -w)], TYRE, FRONT)
                if v < V:
                    for i in range(1, 4): quad(k, [P(0, .54, -w - .01), P(i * 1.6, .54, -w - .01), P((i + 1) * 1.6, .54, -w - .01)][:3], TWHITE, FRONT)
                for i in range(-1, 4 if r > .5 else 3): quad(k, [P(i, 1, -w), P(i + 1, 1, -w), P(i + 1, 1, w), P(i, 1, w)], TYRE2, (math.cos((i + .5) * math.pi / 4 + .39), 0, math.sin((i + .5) * math.pi / 4 + .39)))
        return done(k, rays=16)
    for v, s in ((V - .74, -1), (V + .74, 0)): wheel(k, -.95, v, .7, .34, TWHITE, 14, s); wheel(k, 1.35, v, .42, .2, TWHITE, 12, s, .58)      # (the far ones are seen from within, under its belly)
    # its belly, axles, engine and steps
    k.box('paint', -1.3, 1.6, V - .2, V + .2, .5, .95, 0x4c4d52, skip='t'); k.box('paint', .5, 1.15, V - .28, V + .28, .7, 1.0, 0x5c5d61, skip='bt'); bar(k, (1.35, V - .7, .44), (1.35, V + .7, .44), .12, .12, 0x4c4d52, 'az'); bar(k, (-.95, V - .66, .72), (-.95, V + .66, .72), .22, .22, 0x4c4d52, 'az')
    red = lambda u, v, y: dim(TRED, .8 if y < 1.0 else 1.0 + .03 * math.sin(u * 9))
    # the bonnet: a long box with rounded shoulders, a grille of dark slits and two lamps before it
    for u0, u1, h0, h1 in ((.35, 1.35, 1.42, 1.38), (1.35, 1.82, 1.38, 1.3)):
        for s in (-1, 1): quad(k, [(u0, V + s * .32, .95), (u1, V + s * .32, .95), (u1, V + s * .32, h1 - .12), (u0, V + s * .32, h0 - .12)], red, (0, s, 0)); quad(k, [(u0, V + s * .32, h0 - .12), (u1, V + s * .32, h1 - .12), (u1, V + s * .2, h1), (u0, V + s * .2, h0)], dim(TRED, 1.08), (0, s, 1))
        quad(k, [(u0, V - .2, h0), (u1, V - .2, h1), (u1, V + .2, h1), (u0, V + .2, h0)], dim(TRED, 1.12), UP)
    quad(k, [(1.82, V - .32, .72), (1.82, V + .32, .72), (1.82, V + .32, 1.18), (1.82, V - .32, 1.18)], 0x3b3b40, (1, 0, 0)); quad(k, [(1.82, V - .32, 1.18), (1.82, V + .32, 1.18), (1.82, V + .2, 1.3), (1.82, V - .2, 1.3)], TRED, (1, 0, 0))
    for i in range(5): quad(k, [(1.828, V - .28, .78 + i * .08), (1.828, V + .28, .78 + i * .08), (1.828, V + .28, .81 + i * .08), (1.828, V - .28, .81 + i * .08)], 0x8d8f93, (1, 0, 0))
    for s in (-1, 1): k.box('paint', 1.62, 1.84, V + s * .43 - .09, V + s * .43 + .09, .98, 1.16, 0xd8d5c4, skip='b'); quad(k, [(.6, V + s * .325, 1.02), (1.25, V + s * .325, 1.02), (1.25, V + s * .325, 1.16), (.6, V + s * .325, 1.16)], 0x43363a, (0, s, 0))
    k.tube('paint', [(1.05, V - .1, 1.36), (1.05, V - .1, 2.05), (1.0, V - .1, 2.2)], .035, 0x5b5a5c, 6); k.box('paint', 1.7, 1.95, V - .3, V + .3, .45, .7, 0x55565a)
    # the wings over the hind wheels, the cab: pale posts with glass between, a red band, a white roof that stands out
    for s in (-1, 1):
        A = [(-1.72, .95), (-1.45, 1.35), (-.95, 1.5), (-.42, 1.35), (-.2, .95)]
        for (a, y0), (b, y1) in zip(A, A[1:]): quad(k, [(a, V + s * .55, y0), (b, V + s * .55, y1), (b, V + s * .95, y1), (a, V + s * .95, y0)], TRED, (0, 0, 1)); quad(k, [(a, V + s * .95, y0 - .08), (b, V + s * .95, y1 - .08), (b, V + s * .95, y1), (a, V + s * .95, y0)], dim(TRED, .85), (0, s, 0))
    a, b, c, d, y0, y1 = -1.3, .34, V - .56, V + .56, .98, 2.38
    k.box('paint', a, b, c, d, y0, 1.36, red, skip='bt')
    for u in (a, b): 
        for v in (c, d): k.box('paint', u - .035, u + .035, v - .035, v + .035, 1.36, y1, TWHITE, skip='bt')
    for v, s in ((c, -1), (d, 1)): quad(k, [(a, v, 1.36), (b, v, 1.36), (b, v, y1), (a, v, y1)], 0x8fa6ae, (0, s, 0), 'glass'); k.box('paint', -.42, -.36, v - .02, v + .02, 1.36, y1, TWHITE, skip='bt')
    quad(k, [(b, c, 1.36), (b, d, 1.36), (b, d, y1), (b, c, y1)], 0x8fa6ae, (1, 0, 0), 'glass'); quad(k, [(a, c, 1.36), (a, d, 1.36), (a, d, y1), (a, c, y1)], 0x8fa6ae, (-1, 0, 0), 'glass')
    k.box('paint', a - .16, b + .2, c - .12, d + .12, y1, y1 + .07, TRED, skip='t'); k.box('paint', a - .14, b + .18, c - .1, d + .1, y1 + .07, y1 + .2, TWHITE, skip='b'); k.lathe('paint', -.2, V, [(.06, y1 + .2), (.06, y1 + .3), (.03, y1 + .33)], 0xdb8a3b, 7)
    k.box('paint', -.3, .15, c - .16, c, .42, .48, 0x55565a, skip=''); bar(k, (-.3, c - .08, .45), (-.1, c, 1.0), .03, .03, 0x55565a, 'az'); bar(k, (-1.3, V, .55), (-1.95, V, .5), .1, .08, 0x55565a, 'a')
    for s in (-.3, .3): bar(k, (-1.3, V + s, .6), (-1.9, V + s * 1.2, .42), .05, .07, 0x55565a, 'a')
    return done(k, reach=.7)


# ---------------------------------------------------------------- the field of old tyres: near edge v 0, 22 m deep, leaning to -u as it goes back
def mound(u, v):
    """How high the heap lies at (u, v)."""
    c = -.23 * v; w = 7.4 * math.sin(math.pi * min(1, max(0, (v + 2.5) / 26.5))) ** .5; e = 1 - ((u - c) / max(w, .1)) ** 2; f = 1 - ((v - 11) / 11.4) ** 2
    if e <= 0 or f <= 0: return 0.0
    return min(1, 2.2 * e) * min(1, 1.9 * f) * (.75 + .035 * v + .28 * math.sin(u * 1.1 + v * .6) * math.sin(v * .9 - u * .5))


def heap(k, n, rings, col, sink):
    """The heap's own skin, a fan of n corners from its middle out to its foot: what one sees between the tyres."""
    c = (-.23 * 11, 11.0); R = []
    for i in range(n):
        q = 2 * math.pi * i / n + .2; d = (math.cos(q), math.sin(q)); lo, hi = 0.0, 16.0
        for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if mound(c[0] + d[0] * m, c[1] + d[1] * m) > .05 else (lo, m)
        lo *= .94 + .12 * spin(i, 3); R.append([(c[0] + d[0] * lo * t, c[1] + d[1] * lo * t, -.06 if t == 1 else mound(c[0] + d[0] * lo * t, c[1] + d[1] * lo * t) - sink) for t in rings])
    M = (*c, mound(*c) - sink)
    for i in range(n):
        A, B = R[i], R[(i + 1) % n]; quad(k, [M, A[0], B[0]], col, UP)
        for t in range(len(rings) - 1): quad(k, [A[t], A[t + 1], B[t + 1]], col, UP); quad(k, [A[t], B[t + 1], B[t]], col, UP)


def tyrefield(far=False):
    k = Kit(seed=43); rnd = random.Random(12); hole = 0x26262b
    speck = lambda u, v, y: mixed(0x38383e, 0x5e5e64, .5 + .5 * math.sin(u * 7.1 + v * 3.7) * math.sin(v * 5.3 - u * 2.9))
    if far:                                                                            # (the skin, and thirty tyres on the slope to the track and along the crest)
        heap(k, 10, (.66, 1), lambda u, v, y: mixed(speck(u, v, y), 0x5c5c61, .6), .06)
        for i in range(30):
            v = (1.0, 3.2, 6.6)[i % 3] + spin(i, 1) * 1.4; u = -.23 * v + (i - 14.5) * (.32, .42, .47)[i % 3] + spin(i, 2) * .5; r = .5 + .16 * spin(i, 4); h = mound(u, v)
            if h > .08: quad(k, [(u + r * math.cos(q), v + r * .8 * math.sin(q), h + .1 + .2 * math.sin(q)) for q in (.5 + math.pi / 3 * j for j in range(6))], (0x55565b, 0x626365, 0x48494e, 0x6b6967)[i % 4], (0, -.4, 1))
        return done(k, rays=10, back=SETBACK['tyrefield'])
    heap(k, 14, (.5, .84, 1), speck, .1)
    # each tyre: six wedges from its pale rim down into its dark middle, and two pieces of the tread one sees; shoulder to shoulder on the slope to the track, thinner behind the crest
    n, laid, spots = 6, 0, []
    while laid < 141:
        v = (9.0 * rnd.random() if laid < 112 else rnd.uniform(9, 20)) + .2; u = -.23 * v + rnd.uniform(-7.4, 7.4); h = mound(u, v); big = rnd.random() < .4; r = rnd.uniform(.44, .54) if big else rnd.uniform(.32, .38)
        if h < .1 or any((u - a) ** 2 + (v - b) ** 2 < (r + c) ** 2 * .42 for a, b, c in spots): continue
        spots.append((u, v, r)); w = r * rnd.uniform(.5, .68); t = rnd.random()
        ax = Vector((rnd.gauss(0, .3), rnd.gauss(-.25, .28), 1)).normalized() if t < .84 else Vector((rnd.gauss(0, .5), -1, rnd.uniform(.1, .7))).normalized()
        e = ax.orthogonal().normalized(); f = ax.cross(e); C = Vector((u, v, h - .12 + rnd.uniform(0, .22) + r * .7 * (1 - ax[2]))); T = ax * w; c = dim(rnd.choice((0x505156, 0x5a5b5f, 0x66676a, 0x6b6a69, 0x716e69)), rnd.uniform(.88, 1.08))
        if laid % 47 == 7: c = 0xb4b1a9                                                 # (a few with old white paint on)
        R = [C + e * (r * math.cos(2 * math.pi * i / n)) + f * (r * math.sin(2 * math.pi * i / n)) for i in range(n)]; m = C + T * .7
        for i in range(n): p, q = R[i], R[(i + 1) % n]; k.face('paint', [tuple(m), tuple(p + T), tuple(q + T)], lambda a, b, y, c=c, m=m: hole if abs(a - m[0]) + abs(b - m[1]) + abs(y - m[2]) < .02 else dim(c, 1.06), tuple(ax))
        for i in sorted(range(n), key=lambda i: ((R[i] + R[(i + 1) % n]) / 2 - C)[1])[:2]: p, q = R[i], R[(i + 1) % n]; quad(k, [tuple(p), tuple(q), tuple(q + T), tuple(p + T)], dim(c, .88), tuple((p + q) / 2 - C))
        laid += 1
    return done(k, rays=14, reach=.6, strength=.45, back=SETBACK['tyrefield'])


# ---------------------------------------------------------------- a bay of the bare tyre row: eight stacks shoulder to shoulder, no belt; v 0 the front of the rounds
def tyrerow(far=False):
    k = Kit(seed=67); L, n = 5.2, 8; p = L / n; rnd = random.Random(31); r = .322; V = r + .02
    if far:
        for i in range(n):
            u = -L / 2 + p * (i + .5); h = .96 + .1 * spin(i, 5); A = [math.pi * (1 + q / 3) for q in range(4)]
            for a, b in zip(A, A[1:]): quad(k, [(u + r * math.cos(a), V + r * math.sin(a), -.1), (u + r * math.cos(b), V + r * math.sin(b), -.1), (u + r * math.cos(b), V + r * math.sin(b), h), (u + r * math.cos(a), V + r * math.sin(a), h)], dim(0x4e4f54, .9 + .2 * spin(i, 6)), (math.cos((a + b) / 2), math.sin((a + b) / 2), 0))
            quad(k, [(u - r, V, h), (u - r * .5, V - r * .87, h), (u + r * .5, V - r * .87, h), (u + r, V, h)], 0x66666a, UP); quad(k, [(u - r, V, h), (u + r, V, h), (u + r * .6, V + r * .8, h), (u - r * .6, V + r * .8, h)], 0x4a4b50, UP)
        return done(k, rays=10)
    N = 10; st = 2 * math.pi / N; g = lambda a: (math.cos(a), math.sin(a))
    for i in range(n):
        u = -L / 2 + p * (i + .5); y = -.03; m = 5 if spin(i, 9) > .25 else 4; lu = lv = 0
        quad(k, [(u - .25, V + .05, 0), (u + .25, V + .05, 0), (u + .25, V + .05, .85), (u - .25, V + .05, .85)], 0x1d1d21, FRONT)
        for j in range(m):
            h = (.2 if m == 5 else .245) * rnd.uniform(.94, 1.07); lu, lv = rnd.uniform(-.022, .022), rnd.uniform(-.025, .02); R = r * rnd.uniform(.96, 1.02); a0 = rnd.random() * st; c = rnd.choice((TYRE, 0x3f4046, 0x505056, 0x4a4a4c)); dust = mixed(c, 0x8a857b, .5); top = j == m - 1; full = range(N) if top else range(5, 10)
            for q in full:
                a, b = a0 + q * st - st / 2 * (not top), a0 + (q + 1) * st - st / 2 * (not top); (ca, sa), (cb, sb) = g(a), g(b); P = lambda x, s, w, t: (u + lu + R * w * x, V + lv + R * w * s, y + h * t); o = ((ca + cb) / 2, (sa + sb) / 2)
                if not top or o[1] < .3: quad(k, [P(ca, sa, .97, .06), P(cb, sb, .97, .06), P(cb, sb, 1, .72), P(ca, sa, 1, .72)], lambda x, v, z, c=c, d=dust, z0=y + h * .4: c if z < z0 else mixed(c, d, .35), (*o, .05))
                quad(k, [P(ca, sa, 1, .72), P(cb, sb, 1, .72), P(cb, sb, .84, 1), P(ca, sa, .84, 1)], dust, (*o, .8))
                if top: quad(k, [P(ca, sa, .84, 1), P(cb, sb, .84, 1), P(cb, sb, .55, .93), P(ca, sa, .55, .93)], mixed(c, dust, .6), UP); quad(k, [P(ca, sa, .56, .9), P(cb, sb, .56, .9), P(0, 0, 0, .9)], 0x202024, UP)
            if top and i == 6: quad(k, [(u + lu + R * math.cos(t) * w, V + lv + R * math.sin(t) * w, y + h * (1.012 if w < .9 else .82) + .004) for t, w in ((4.5, .84), (4.9, .84), (4.9, 1.0), (4.5, 1.0))], 0xd9d8d2, (0, -1, 1))
            y += h
    return done(k, rays=14, reach=.4, ground=0)


# ---------------------------------------------------------------- the car park's lamps: a thin dark pole of 9 m, two flat heads side by side
def yardlamp(far=False):
    k = Kit(seed=71); H = 8.95; c = 0x5d6168
    if far: k.tube('paint', [(0, 0, -.3), (0, 0, H)], .06, c, 3); quad(k, [(-.95, -.02, H - .02), (.95, -.02, H - .02), (.95, .02, H + .16), (-.95, .02, H + .16)], 0x4a4d53, FRONT); return done(k, rays=8)
    k.tube('paint', [(0, 0, -.4), (0, 0, 3.4)], .075, c, 7); k.tube('paint', [(0, 0, 3.4), (0, 0, H)], .052, c, 6); k.lathe('concrete', 0, 0, [(.24, -.2), (.24, .08), (.1, .12)], CONC2, 8); k.box('paint', -.05, .05, -.09, -.06, .7, 1.05, dim(c, 1.25), skip='s')
    bar(k, (-.42, 0, H - .02), (.42, 0, H - .02), .07, .07, c, 'az')
    for s in (-1, 1):                                                                 # (each head a flat wedge, thick at the pole, its face to the ground)
        a, b = s * .3, s * 1.0; q0, q1 = H - .1, H + .06; P = [(a, -.24, q0 + .0), (b, -.24, q1), (b, .24, q1), (a, .24, q0)]; U_ = [(x, v, y + (.17 if x == a else .05)) for x, v, y in P]
        quad(k, P, 0xcfd2d0, DOWN); quad(k, U_, 0x55595f, UP)
        for i, o in ((0, FRONT), (1, (s, 0, 0)), (2, BACK), (3, (-s, 0, 0))): j = (i + 1) % 4; quad(k, [P[i], P[j], U_[j], U_[i]], 0x4a4d53, o)
    return done(k, rays=10, reach=.5)


# ---------------------------------------------------------------- where a walkers' tunnel under the track comes out: its front (v = 0) looks AWAY from the track, y = 0 the path's floor
def tunnelmouth(far=False, H=2.95, W=4.6, O=1.6, Y=2.35):
    k = Kit(seed=83); damp = lambda u, v, y: dim(mixed(CONC, MOSS2, .34 * max(0, 1 - y / .9)), .86 + .14 * min(1, max(0, y) / .7) + .04 * math.sin(u * 2.1 + y * 1.7)); d = 0x24222a
    F_ = lambda u0, u1, y0, y1, col, v=0.0: quad(k, [(u0, v, y0), (u1, v, y0), (u1, v, y1), (u0, v, y1)], col, BACK, 'paint' if far else 'concrete')
    F_(-W, -O, -.5, H, damp); F_(O, W, -.5, H, damp); F_(-O, O, Y, H, damp)
    quad(k, [(-W, -4.0, H - .06), (W, -4.0, H - .06), (W, 0, H - .06), (-W, 0, H - .06)], CONC2, UP)                       # (the tunnel's roof under the shoulder)
    quad(k, [(-O, -.2, -.1), (O, -.2, -.1), (O, -.2, Y), (-O, -.2, Y)], lambda u, v, y: mixed(0x37343f, 0x15141b, min(1, max(0, y) / 1.2)), BACK)      # (the dark of the tunnel: right behind the portal, for the ground's 2 m grid climbs up to the track there)
    for s in (-1, 1): quad(k, [(s * O, 0, -.1), (s * O, -.2, -.1), (s * O, -.2, Y), (s * O, 0, Y)], lambda u, v, y: mixed(CONC2, d, min(1, -v / .2)), (-s, 0, 0))
    quad(k, [(-O, 0, Y), (O, 0, Y), (O, -.2, Y), (-O, -.2, Y)], d, DOWN)
    for s in (-1, 1):                                                                 # (a wing each side, splayed, going down with the bank)
        a, b = (s * (O + .55), 0), (s * (O + 2.1), 4.4); n = (-s * .943, .332, 0); t = lambda f: H - (H - .55) * f; m = 1 if far else 4
        for i in range(m):
            f0, f1 = i / m, (i + 1) / m; p, q = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (f0, f1)]
            quad(k, [(*p, -.5), (*q, -.5), (*q, t(f1)), (*p, t(f0))], damp, n, 'paint' if far else 'concrete')
            quad(k, [(*p, t(f0)), (*q, t(f1)), (q[0] + s * .28, q[1] - .1, t(f1)), (p[0] + s * .28, p[1] - .1, t(f0))], dim(CONC, 1.08), UP)
        quad(k, [(*b, -.5), (b[0] + s * .28, b[1] - .1, -.5), (b[0] + s * .28, b[1] - .1, t(1)), (*b, t(1))], CONC, BACK)
    if not far:
        k.box('concrete', -W, W, -.24, .07, H - .02, H + .2, dim(CONC, 1.06), skip='b')
        # (painted all over by whoever walks here: soft shapes with a darker edge, no word and no name)
        for i, (u, y, r, c) in enumerate(((-2.4, 1.2, .72, 0x8fb8d8), (-3.3, 1.9, .55, 0xe2a3bd), (-2.0, 2.2, .4, 0xf0d9a0), (2.3, 1.3, .7, 0xc7a6dc), (3.2, 1.7, .62, 0x9fd0b8), (2.4, 2.25, .42, 0xefb9a0), (-.7, 2.66, .22, 0xe2a3bd), (.5, 2.66, .24, 0x8fb8d8))):
            for g, o, e in ((1.0, .012, .55), (.86, .018, 1.0)):
                q = [(u + (math.copysign(O - 1.6, u) if abs(u) > 1.5 else 0) + r * g * math.cos(a) * (1.15 + .22 * math.sin(3 * a + i)), o, y * H / 2.95 + r * g * math.sin(a) * (.8 + .16 * math.cos(4 * a + i * 2))) for a in [j * math.pi / 6 for j in range(12)]]
                for j in range(1, 11): k.face('paint', [q[0], q[j], q[j + 1]], dim(c, e), BACK)
    return done(k, reach=1.6, rays=14, ground=-.4)


def tunnelwide(far=False): return tunnelmouth(far, H=2.45, W=5.4, O=2.2, Y=1.95)          # (by the main stand: lower and wider)


# ---------------------------------------------------------------- the house with the red roof: its north end 7 m wide, 15.4 m long; its wing towards the street at +u
def redroofhouse(far=False):
    k = Kit(seed=47); U, D, H, R = 3.15, 14.9, 2.75, 4.55; o = .38; tile = 'paint' if far else 'pantiles'
    red = lambda t: (lambda u, v, y: dim(mixed(ROOFR, 0x8a5a4c, .25 + .2 * math.sin(v * .9 + u * 1.3)), t)); E = H - .1; hip = 4.2
    # the roof: a gable to the track, a hip at the street's far end, a small gable over the wing
    a, b = (0, -.35, R), (0, D - hip, R)
    for s, t in ((-1, .93), (1, 1.05)): quad(k, [(s * (U + o), -.35, E), (s * (U + o), D + o, E), b, a], red(t), (s * .5, 0, 1), tile)
    quad(k, [(-U - o, D + o, E), (U + o, D + o, E), b], red(.9), (0, .5, 1), tile)
    if far:
        k.box('paint', -U, U, 0, D, -.6, H, dirt(CREAMW, 0), skip='bt'); quad(k, [(-U, 0, H), (U, 0, H), (0, 0, R - .1)], 0xa58e77, FRONT); quad(k, [(U + 2.2, 2.8, H), (U + 2.2, 6.4, H), (U + 2.2, 4.6, 3.85)], CREAMW, (1, 0, 0))
        k.box('paint', U, U + 2.2, 2.8, 6.4, -.6, H, dirt(CREAMW, 0), skip='btw'); 
        for v0, v1, t in ((2.5, 4.6, 1), (4.6, 6.7, .94)): quad(k, [(U + 2.5, v0 if t == 1 else v1, E), (U + .2 if t == 1 else U + .2, v0 if t == 1 else v1, E), (1.2, 4.6, 3.9), (U + 2.5, 4.6, 3.9)], red(t * .8), (0, -1 if t == 1 else 1, 1.2), tile)
        for u in (-1.55, 1.55): quad(k, [(u - .52, -.02, .95), (u + .52, -.02, .95), (u + .52, -.02, 2.15), (u - .52, -.02, 2.15)], GLASSD, FRONT, 'glass')
        for v, o, l in ((1.5, 0, .5), (8.2, 0, .5), (10.8, 0, .5), (4.6, 2.2, .6)): quad(k, [(U + o + .02, v - l, .95), (U + o + .02, v + l, .95), (U + o + .02, v + l, 2.15), (U + o + .02, v - l, 2.15)], GLASSD, (1, 0, 0), 'glass')
        quad(k, [(U + .02, 12.7, 0), (U + .02, 13.7, 0), (U + .02, 13.7, 2.1), (U + .02, 12.7, 2.1)], 0x6f5a4c, (1, 0, 0))
        k.box('brick', -.85, -.35, 7, 7.5, 3.9, 5.2, 0xa56a58, skip='b')
        return done(k, rays=16, back=SETBACK['redroofhouse'])
    facade(k, (-U, 0), (U, 0), (0, -1), -.7, H, [pane(1.0, 2.2, .95, 2.15, 2, 1, WHITEW, sill=0xb9b6ae), pane(4.1, 5.3, .95, 2.15, 2, 1, WHITEW, sill=0xb9b6ae)], CREAMW, yg=0, foot=.76)
    g = E + (R - E) * o / (U + o) - .03
    for s in (-1, 1): quad(k, [(0, 0, H), (s * U, 0, H), (s * U, 0, g), (0, 0, R - .03)], lambda u, v, y: dim(0xb39a80, 1 - .1 * (y - H)), FRONT, 'boards')
    k.box('paint', -.32, .32, -.03, 0, H + .45, H + .95, WHITEW, skip='bs'); quad(k, [(-.25, -.04, H + .52), (.25, -.04, H + .52), (.25, -.04, H + .88), (-.25, -.04, H + .88)], GLASSD, FRONT, 'glass')
    for s in (-1, 1): k.bar('paint', (s * (U + o), -.36, E - .02), (0, -.36, R - .02), .05, .18, 0xd8d3c8, 'az'); quad(k, [(s * (U + o), -.35, E - .03), (0, -.35, R - .03), (0, .02, R - .03), (s * (U + o), .02, E - .03)], 0x8a7460, (-s * .5, 0, -1))
    ops = [pane(.9, 2.1, .95, 2.15, 2, 1, WHITEW), pane(7.6, 8.8, .95, 2.15, 2, 1, WHITEW), pane(10.2, 11.4, .95, 2.15, 2, 1, WHITEW), door(12.7, 13.7, 2.1, 0x6f5a4c)]
    facade(k, (U, 0), (U, D), (1, 0), -.7, H, ops, CREAMW, yg=0, foot=.76); facade(k, (-U, 0), (-U, D), (-1, 0), -.7, H, [pane(2, 3.2, .95, 2.15, 2, 1, WHITEW), pane(6.4, 7.6, .95, 2.15, 2, 1, WHITEW), pane(10.8, 12, .95, 2.15, 2, 1, WHITEW)], CREAMW, yg=0, foot=.76)
    wall(k, (-U, D), (U, D), -.7, H, CREAMW, (0, 1), 'plaster', rows=(.7,))
    x = U + 2.2; m = 4.6; facade(k, (x, 2.8), (x, 6.4), (1, 0), -.7, H, [pane(1.1, 2.5, .8, 2.15, 2, 1, WHITEW)], CREAMW, yg=0, foot=.76); wall(k, (U, 2.8), (x, 2.8), -.7, H, CREAMW, (0, -1), 'plaster', rows=(.7,)); wall(k, (U, 6.4), (x, 6.4), -.7, H, dim(CREAMW, .95), (0, 1), 'plaster', rows=(.7,))
    quad(k, [(x, 2.8, H), (x, 6.4, H), (x, m, 3.85)], CREAMW, (1, 0, 0), 'plaster'); tip = (U + o - (U + o) * (3.95 - E) / (R - E), m, 3.95)
    for s, t in ((-1, 1.06), (1, .92)): quad(k, [(x + .3, m + s * 2.1, E), (U + o, m + s * 2.1, E), tip, (x + .3, m, 3.95)], red(t), (0, s, 1.2), tile); k.bar('paint', (x + .31, m + s * 2.1, E - .02), (x + .31, m, 3.93), .05, .16, 0xd8d3c8, 'az'); quad(k, [(x + .3, m + s * 2.1, E - .04), (U, m + s * 2.1, E - .04), (U, m, 3.91), (x + .3, m, 3.91)], 0x8a7460, (0, -s * .5, -1))
    for s in (-1, 1): k.box('paint', s * (U + o) - .05, s * (U + o) + .05, -.35, D + o, E - .12, E - .02, 0xa7a49d, skip='t'); quad(k, [(s * U, 0, H), (s * (U + o), -.35, E - .06), (s * (U + o), D + o, E - .06), (s * U, D, H)], 0x8a7460, DOWN)
    k.box('brick', -.85, -.35, 7, 7.5, 3.8, 5.25, 0xa56a58, skip='b'); k.box('paint', -.9, -.3, 6.95, 7.55, 5.25, 5.33, 0x9a9489, skip='b'); k.bar('pantiles', a, b, .22, .1, dim(ROOFR, 1.1))
    return done(k, back=SETBACK['redroofhouse'])


# ---------------------------------------------------------------- the graphite hall. r runs to the RIGHT from its near corner (u = -r), v away
def officehall(far=False):
    k = Kit(seed=53); L, D = 35.4, 37.0; X = lambda r: -r; W, S = (1, 0, 0), FRONT      # (W: the end the coming driver sees, it looks to +u)
    Y0, Y1, Y2, Y3, OUT = 3.3, 8.2, 9.75, 16.3, 1.6
    def clad(P, n, y0, y1, out, col, seed, l=8.0):
        """The hall's ribbed sheet, P(share along, y): the boards' picture stood on its end (a rib each 0.28 m), each stretch a touch lighter or darker; near, thin pale joints."""
        for i in range(n):
            a, b = i / n, (i + 1) / n; c = dim(col, .985 + .03 * spin(i, seed)); f = lambda u, v, y, c=c: dim(c, 1.03 if y > (y0 + y1) / 2 else .95)
            k.face('boards', [P(a, y0), P(b, y0), P(b, y1), P(a, y1)], f, out, uv=[(y0 / 2, l * a / 2), (y0 / 2, l * b / 2), (y1 / 2, l * b / 2), (y1 / 2, l * a / 2)])
        if not far:
            N = Vector(out) * .02; up = lambda p: tuple(Vector(p) + N)
            for t in (.335, .667): w = .035 / l; quad(k, [up(P(t - w, y0)), up(P(t + w, y0)), up(P(t + w, y1)), up(P(t - w, y1))], 0xb9bcbf, out)
            quad(k, [up(P(0, y1 - .16)), up(P(1, y1 - .16)), up(P(1, y1)), up(P(0, y1))], dim(col, 1.18), out)
    ns, nw = (1, 1) if far else (12, 12)
    front = lambda o, r0=0: (lambda t, y: (X(r0 + (L - r0) * t), -o, y)); side = lambda o: (lambda t, y: (X(-o), -o + (D + o) * t, y))
    clad(front(0), ns, Y2, Y3, S, GRAPH, 1, L); clad(side(0), nw, Y2, Y3, W, GRAPH, 2, D); clad(front(OUT, -OUT), ns, Y0, Y1, S, GRAPH2, 3, L); clad(side(OUT), nw, Y0, Y1, W, GRAPH2, 4, D)
    clad(lambda t, y: (X(L), D * t, y), 1 if far else 8, 11.3, Y3, (-1, 0, 0), GRAPH2, 5); quad(k, [(X(0), 0, Y3), (X(L), 0, Y3), (X(L), D, Y3), (X(0), D, Y3)], 0x5b5d62, UP)
    # the belt of leaning windows between the two skins
    g = lambda t, q: (X(-OUT * (1 - q) + (L + OUT * (1 - q)) * t), -OUT * (1 - q), Y1 + (Y2 - Y1) * q); h = lambda t, q: (X(-OUT * (1 - q)), -OUT * (1 - q) + (D + OUT * (1 - q)) * t, Y1 + (Y2 - Y1) * q)
    for f, n, out in ((g, 30, (0, -1, 1)), (h, 31, (1, 0, 1))):
        quad(k, [f(0, 0), f(1, 0), f(1, 1), f(0, 1)], 0x45545f, out, 'glass')
        if far: continue
        N = Vector(out).normalized() * .05; up = lambda p: tuple(Vector(p) + N)
        for i in range(n + 1): t = min(1 - .0028, max(.0, i / n - .0014)); quad(k, [up(f(t, 0)), up(f(t + .0028, 0)), up(f(t + .0028, 1)), up(f(t, 1))], MULL, out)
        quad(k, [up(f(0, .0)), up(f(1, .0)), up(f(1, .09)), up(f(0, .09))], MULL, out); quad(k, [up(f(0, .93)), up(f(1, .93)), up(f(1, 1)), up(f(0, 1))], MULL, out)
    quad(k, [(X(-OUT), -OUT, Y0), (X(L), -OUT, Y0), (X(L), .3, Y0), (X(-OUT), .3, Y0)], 0x4b4c50, DOWN); quad(k, [(X(-OUT), -OUT, Y0), (X(.3), -OUT, Y0), (X(.3), D, Y0), (X(-OUT), D, Y0)], 0x4b4c50, DOWN)
    quad(k, [(X(L), -OUT, Y0), (X(L), 0, Y0), (X(L), 0, Y2), (X(L), -OUT, Y1)], GRAPH2, (-1, 0, 0))
    # the ground floor stands back under it: pale blocks to the track, orange-red to the car park
    if far:
        quad(k, [(X(0), .1, -.8), (X(L), .1, -.8), (X(L), .1, Y0), (X(0), .1, Y0)], PALEB, S); quad(k, [(X(.1), 0, -.8), (X(.1), D, -.8), (X(.1), D, Y0), (X(.1), 0, Y0)], ORANGE, W)
        for r0, r1 in ((20, 23), (26, 30)): quad(k, [(X(r0), .08, 0), (X(r1), .08, 0), (X(r1), .08, 2.6), (X(r0), .08, 2.6)], 0x4a4c50, S)
        for v0, v1 in ((3.4, 6.2), (8.4, 11.2)): quad(k, [(X(.08), v0, 1.7), (X(.08), v1, 1.7), (X(.08), v1, 2.7), (X(.08), v0, 2.7)], 0xb9d0cc, W)
    else:
        ops = [pane(3.0, 4.6, 1.5, 2.5, 2, 1, 0xd8dad8, 0x8fb0b4), opening(8.8, 11.2, 0, 2.5, 4, 2, frame=WHITEW, glass=0x86a5ab, depth=.15, fw=.09), pane(14.2, 15.8, 1.5, 2.5, 2, 1, 0xd8dad8, 0x6d8790), door(19.8, 23, 2.75, 0x595c62, depth=.3), door(26, 30.4, 2.75, 0x474a50, depth=.4)]
        facade(k, (X(0), .1), (X(L), .1), (0, -1), -.8, Y0, ops, PALEB, 'concrete', yg=0, foot=.8)
        facade(k, (X(.1), 0), (X(.1), D), (1, 0), -.8, Y0, [pane(3.4, 6.2, 1.7, 2.75, 3, 1, 0xd9dedc, GLASSG), pane(8.4, 11.2, 1.7, 2.75, 3, 1, 0xd9dedc, GLASSG), door(15.2, 16.6, 2.3, 0x5a6064), pane(24, 27.6, 1.0, 2.75, 4, 1, 0xd9dedc, GLASSG)], ORANGE, 'brick', yg=0, foot=.78)
        for i in range(6):                                                            # the bins along it
            v = 5.6 + i * 1.45; c = BING if i > 2 else BINB; k.box('paint', X(-1.4), X(-.35), v, v + 1.22, .12, 1.12, lambda u, q, y, c=c: dim(c, .78 if y < .4 else 1), skip='bt'); k.box('paint', X(-1.46), X(-.32), v - .04, v + 1.26, 1.12, 1.24, dim(c, 1.15), skip='b')
    # behind: the orange tower set askew, the dark offices past it
    p, q, w = (-9.5, 37.5), (-1.2, 30.0), (-5.5, 41.0); T = lambda s, y, o=0: (X(p[0] + (q[0] - p[0]) * s - .67 * o), p[1] + (q[1] - p[1]) * s - .74 * o, y); N = (.67, -.74, 0); top = 16.6
    n = 1 if far else 5
    for j in range(n):
        y0, y1 = (-.6 if j == 0 else top * j / n), top * (j + 1) / n; t = 1 - .03 * (j % 2)
        quad(k, [T(0, y0), T(.77, y0), T(.77, y1), T(0, y1)], dim(ORANGE, 1.04 * t), N); quad(k, [T(.77, y0), T(1, y0), T(1, y1), T(.77, y1)], dim(GRAPHD, 1.1 * t), N)
    quad(k, [(X(p[0]), p[1], -.6), (X(w[0]), w[1], -.6), (X(w[0]), w[1], top), (X(p[0]), p[1], top)], dim(ORANGE, .88), (.65, .75, 0)); quad(k, [T(0, top), T(1, top), (X(2.8), 33.5, top), (X(w[0]), w[1], top)], 0x5b5d62, UP)
    if not far:
        quad(k, [T(.53, 14.0, .03), T(.65, 14.0, .03), T(.65, 14.7, .03), T(.53, 14.7, .03)], 0x3f4247, N); quad(k, [T(.4, 0, .03), T(.412, 0, .03), T(.412, top, .03), T(.4, top, .03)], dim(ORANGE, .72), N)
        for s, h_ in ((.2, 1.6), (.36, 2.2), (.44, 2.0)): c = T(s, top, -.8); k.bar('paint', c, (c[0], c[1], top + h_), .05, .05, STEEL, 'a')
    a, b, c = (-9.0, 86.0), (-2.0, 61.0), (16.0, 61.0)
    for (e, f, o) in ((a, b, (.96, -.27, 0)), (b, c, S)):
        l = math.hypot(f[0] - e[0], f[1] - e[1]); G = lambda s, y, z=0: (X(e[0] + (f[0] - e[0]) * s) + o[0] * z, e[1] + (f[1] - e[1]) * s + o[1] * z, y)
        quad(k, [G(0, -.6), G(1, -.6), G(1, 16.6), G(0, 16.6)], 0x565a61, o)
        for j in range(4): quad(k, [G(.04, 1.6 + j * 3.9, .05), G(.96, 1.6 + j * 3.9, .05), G(.96, 3.5 + j * 3.9, .05), G(.04, 3.5 + j * 3.9, .05)], 0x3a5353 if j % 2 else 0x41585c, o, 'glass')
    quad(k, [(X(a[0]), a[1], 16.6), (X(b[0]), b[1], 16.6), (X(c[0]), c[1], 16.6), (X(16), 86, 16.6)], 0x565a61, UP)
    # the wing on the deck: grey-green panels in a grid, two rows of dark windows, some with thick white frames
    a, b = (L, 0.0), (50.0, -14.0); l = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); O = (.69, -.72, 0); G = lambda s, y, z=0: (X(a[0] + d[0] * s) + O[0] * z, a[1] + d[1] * s + O[1] * z, y)
    rows = [(4.0, 4.75, PANELG), (4.75, 6.25, 'glass'), (6.25, 7.95, PANELG), (7.95, 9.5, 'glass'), (9.5, 11.3, PANELG)]
    E = lambda s, y, z=0: (X(50.0 + z), -14 + 22 * s, y)
    if far:
        quad(k, [G(0, 3.6), G(l, 3.6), G(l, 11.3), G(0, 11.3)], PANELG, O); quad(k, [E(0, 3.6), E(1, 3.6), E(1, 11.3), E(0, 11.3)], dim(PANELG, .9), (-1, 0, 0))
        for y0, y1 in ((4.75, 6.25), (7.95, 9.5)): quad(k, [G(.6, y0, .04), G(l - .3, y0, .04), G(l - .3, y1, .04), G(.6, y1, .04)], 0x2f4644, O, 'glass'); quad(k, [E(.03, y0, .04), E(.97, y0, .04), E(.97, y1, .04), E(.03, y1, .04)], 0x2f4644, (-1, 0, 0), 'glass')
        for s in (6.5, 12.3, 16.6): quad(k, [G(s, 7.95, .1), G(s + 1.4, 7.95, .1), G(s + 1.4, 9.5, .1), G(s, 9.5, .1)], 0xb9c2c4, O)
    else:
        n = 14; cw = l / n; j = .035
        for i in range(n):
            for y0, y1, c in rows:
                s0, s1 = i * cw + j, (i + 1) * cw - j; gl = c == 'glass'; low = gl and y0 < 5
                col = (GLASSG if i < 2 else 0x31443f) if low else (0x2d3f3c if (i * 5) % 7 else 0x46605a) if gl else dim(c, .95 + .08 * spin(i, int(y0)))
                quad(k, [G(s0, y0 + j), G(s1, y0 + j), G(s1, y1 - j), G(s0, y1 - j)], col, O, 'glass' if gl else 'paint')
            quad(k, [G(i * cw - j, 4.0, .015), G(i * cw + j, 4.0, .015), G(i * cw + j, 11.3, .015), G(i * cw - j, 11.3, .015)], WINGL, O)
        for y in (4.75, 6.25, 7.95, 9.5): quad(k, [G(0, y - j, .012), G(l, y - j, .012), G(l, y + j, .012), G(0, y + j, .012)], dim(WINGL, .92), O)
        quad(k, [G(0, 11.3, .06), G(l + .06, 11.3, .06), G(l + .06, 11.42, .06), G(0, 11.42, .06)], 0xa6adb0, O); quad(k, [G(0, 3.2), G(l, 3.2), G(l, 4.0), G(0, 4.0)], PANELG, O)
        for i, y0, y1 in ((4, 7.9, 9.55), (8, 7.9, 9.55), (11, 7.9, 9.55), (4, 4.7, 6.3), (11, 4.7, 6.3)):      # the white frames stand out a hand's breadth
            s0, s1 = i * cw + .02, (i + 1) * cw - .02; f = .15; z = .16
            for p0, p1, y2, y3 in ((s0, s0 + f, y0, y1), (s1 - f, s1, y0, y1), (s0, s1, y0, y0 + f), (s0, s1, y1 - f, y1)): quad(k, [G(p0, y2, z), G(p1, y2, z), G(p1, y3, z), G(p0, y3, z)], 0xeff1f1, O)
            for s in (s0, s1): quad(k, [G(s, y0), G(s, y0, z), G(s, y1, z), G(s, y1)], 0xd6d9da, (-d[0], d[1], 0) if s == s1 else (d[0], -d[1], 0))
        for i in range(12):
            s0, s1 = i / 12 + .003, (i + 1) / 12 - .003
            for y0, y1, c in [(3.2, 4.75, PANELG)] + rows[1:]: quad(k, [E(s0, y0 + j), E(s1, y0 + j), E(s1, y1 - j), E(s0, y1 - j)], 0x34494a if c == 'glass' else dim(c, .9 + .08 * spin(i, int(y0) + 3)), (-1, 0, 0), 'glass' if c == 'glass' else 'paint')
            quad(k, [E(i / 12 - .003, 3.2, .012), E(i / 12 + .003, 3.2, .012), E(i / 12 + .003, 11.3, .012), E(i / 12 - .003, 11.3, .012)], WINGL, (-1, 0, 0))
    quad(k, [(X(L), 0, 11.3), (X(50), -14, 11.3), (X(50), 8, 11.3), (X(L), 8, 11.3)], 0x5b5d62, UP)
    return done(k, reach=3.0, strength=.5, rays=10 if far else 14)


def whitecube(far=False):
    """The white stair tower before the hall: its narrow side to the track (6.1 m), its long one (13.2 m, at +u) to the coming driver."""
    k = Kit(seed=59); U, D, H = 3.05, 13.2, 15.3; W = (1, 0, 0); F = lambda s, y, o=0: (U - s, -o, y); G = lambda s, y, o=0: (U + o, D - s, y)      # (both: s from the driver's left)
    def strip(P, L, s0, s1, y0, y1, nx, ny, out, louvre):
        """The white face with a tall window cut in it."""
        cuts = [(0, s0), (s0, s1), (s1, L)]; J = [-.8, 2.6, 5.6, 8.6, 11.6, 13.6, H]
        for a, b in cuts:
            for p, q in zip(J, J[1:]):
                if a == s0:
                    for c, e in ((p, min(q, y0)), (max(p, y1), q)):
                        if e - c > .02: quad(k, [P(a, c), P(b, c), P(b, e), P(a, e)], lambda u, v, y: dim(WHITEP, .84 if y < .3 else 1), out)
                else:
                    m = 1 if far else max(1, round((b - a) / 3))
                    for i in range(m): t = .975 + .035 * spin(i + int(p * 3), int(L)); quad(k, [P(a + (b - a) * i / m, p), P(a + (b - a) * (i + 1) / m, p), P(a + (b - a) * (i + 1) / m, q), P(a + (b - a) * i / m, q)], lambda u, v, y, t=t: dim(WHITEP, t * (.84 if y < .3 else 1)), out)
            if not far:
                for y in J[1:-1]:
                    if a != s0 or y > y1: quad(k, [P(a, y - .02, .008), P(b, y - .02, .008), P(b, y + .02, .008), P(a, y + .02, .008)], WHITEJ, out)
        d = 0 if far else .22; quad(k, [P(s0, y0, -d), P(s1, y0, -d), P(s1, y1, -d), P(s0, y1, -d)], lambda u, v, y: mixed(0x4f8d80, 0x9fcdc2, min(1, max(0, y / 13))), out, 'glass')
        if not far:
            s_ = Vector(P(1, 0)) - Vector(P(0, 0))
            for s, o in ((s0, s_), (s1, -s_)): quad(k, [P(s, y0), P(s, y0, -d), P(s, y1, -d), P(s, y1)], 0xc7d0d0, tuple(o))
            quad(k, [P(s0, y1), P(s1, y1), P(s1, y1, -d), P(s0, y1, -d)], 0xaab4b4, DOWN)
            for i in range(nx + 1): s = s0 + (s1 - s0) * i / nx; k.bar('paint', P(s, y0, -d + .05), P(s, y1, -d + .05), .07, .1, 0xb9cfc9, 'az')
            for i in range(ny + 1): y = y0 + (y1 - y0) * i / ny; k.bar('paint', P(s0, y, -d + .05), P(s1, y, -d + .05), .1, .07, 0xb9cfc9, 'az')
            for i in range(1, ny, 2):
                e = i % nx; a, b = s0 + (s1 - s0) * e / nx, s0 + (s1 - s0) * (e + 1) / nx; quad(k, [P(a, y0 + (y1 - y0) * i / ny, -d + .02), P(b, y0 + (y1 - y0) * i / ny, -d + .02), P(b, y0 + (y1 - y0) * (i + 1) / ny, -d + .02), P(a, y0 + (y1 - y0) * (i + 1) / ny, -d + .02)], 0xa3d0c3, out, 'glass')
        if louvre:
            a, b = louvre; quad(k, [P(s0, a, .02), P(s1, a, .02), P(s1, b, .02), P(s0, b, .02)], 0xc3c8ca, out)
            if not far:
                for i in range(10): y = a + (b - a) * (i + .3) / 10; quad(k, [P(s0 + .05, y, .03), P(s1 - .05, y, .03), P(s1 - .05, y + .07, .03), P(s0 + .05, y + .07, .03)], 0x9aa1a5, out)
    strip(F, 2 * U, 1.35, 4.75, .1, 10.7, 4, 9, FRONT, (11.1, 13.1)); strip(G, D, 2.0, 4.5, .1, 9.9, 3, 9, W, None)
    quad(k, [(-U, 0, -.8), (-U, D, -.8), (-U, D, H), (-U, 0, H)], dim(WHITEP, .9), (-1, 0, 0)); quad(k, [(-U, D, -.8), (U, D, -.8), (U, D, H), (-U, D, H)], dim(WHITEP, .92), BACK); quad(k, [(-U, 0, H), (U, 0, H), (U, D, H), (-U, D, H)], 0xa3a6a8, UP)
    # its crown: a dark gap, then a pale screen of upright slats leaning out a little
    y0, y1, e = H + .16, H + 1.25, .1
    for a, b, o in (((-U, 0), (U, 0), FRONT), ((U, 0), (U, D), W), ((-U, 0), (-U, D), (-1, 0, 0)), ((-U, D), (U, D), BACK)):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); n = 1 if far else round(l / .42); P = lambda i, z, y: (a[0] + (b[0] - a[0]) * i / n + o[0] * z, a[1] + (b[1] - a[1]) * i / n + o[1] * z, y)
        quad(k, [P(0, -.1, H), P(n, -.1, H), P(n, -.1, y0 + .1), P(0, -.1, y0 + .1)], 0x5f656a, o)
        for i in range(n): quad(k, [P(i, .02, y0), P(i + 1, .02, y0), P(i + 1, e, y1), P(i, e, y1)], dim(0xdfe2e3, 1 if i % 2 else .945), o)
        quad(k, [P(0, .02, y0), P(n, .02, y0), P(n, e, y1), P(0, e, y1)], 0xa9adb0, (-o[0], -o[1], 0))
    if not far: k.box('concrete', -U - .4, U + 1.6, -1.6, 0, -.6, .06, CONC2, skip='b')
    return done(k, reach=1.6, strength=.5, rays=10 if far else 16)


def terracehouse(far=False):
    """The parking deck's wall, 52.6 m long, its face 2 m behind the origin (the ground rises steeply under the deck's edge): gates, pickets, a strip of the
    deck, three closed parasols before the hall's wing at +u (a smaller m)."""
    k = Kit(seed=61); A, B, V, Y = 26.3, -26.3, 2.0, 4.0; P = lambda s, o, y: (A - s, V - o, y)      # (s from the driver's left end)
    gates = [(3.6, 'dark'), (9.0, 'shut'), (14.2, 'dark'), (19.4, 'shut'), (24.6, 'dark'), (29.8, 'shut'), (35.0, 'shut'), (43.2, 'dark'), (48.0, 'shut')]; w, h = 3.3, 2.65; L = A - B
    c1, c2, slab = 0xc9c5be, 0xb5b0a8, 0xdad7d0
    if far:
        quad(k, [P(0, 0, -.8), P(L, 0, -.8), P(L, 0, Y), P(0, 0, Y)], dirt(c1, 0), FRONT); k.box('paint', B, A, V - .12, V + 1.2, Y, Y + .5, slab, skip='bs'); quad(k, [(B, V, Y + .5), (A, V, Y + .5), (A, V + 5, Y + .52), (B, V + 5, Y + .52)], slab, UP)
        for s, t in gates: quad(k, [P(s, .03, 0), P(s + w, .03, 0), P(s + w, .03, h), P(s, .03, h)], 0x5a5a5c if t == 'dark' else 0xa29b90, FRONT)
        quad(k, [(A, V - .3, Y + .1), (B, V - .3, Y + .1), (B, V - .42, Y + 1.6), (A, V - .42, Y + 1.6)], lambda u, v, y: 0xaaa4ad if y < Y + .5 else 0xbeb9c1, FRONT)      # (from there its pickets are finer than a pixel: half them, half what is behind)
        for u, h_ in ((3.0, 9.6), (-9.5, 9.2), (-21.0, 9.4)): k.tube('paint', [(u, 6.6, Y + .5), (u, 6.6, h_)], .045, 0x8d9094, 3)
        for u, v in ((19.5, 5.2), (14.6, 5.0), (9.4, 5.2)): k.lathe('paint', u, v, [(.16, Y + 1.05), (.02, Y + 2.75)], 0xd9cdbd, 4)
        quad(k, [(A, V, -.8), (A, V + 5, -.8), (A, V + 5, Y), (A, V, Y)], c2, (1, 0, 0)); quad(k, [(B, V, -.8), (B, V - 7, -.8), (B, V, Y)], c2, (1, 0, 0))
        return done(k, rays=12)
    ops = [door(s, s + w, h, 0x4b4b4e if t == 'dark' else 0xa8a095, depth=.45 if t == 'dark' else .16) for s, t in gates] + [pane(40.2, 41.3, 1.7, 2.6, 1, 1, 0x86796f, 0x6b6660)]
    facade(k, (A, V), (B, V), (0, -1), -.8, Y, ops, c1, 'concrete', yg=0, foot=.8)
    for s, t in gates:
        if t == 'dark':                                                               # an iron grille before a dark bay, else a door of level boards
            for i in range(9): q = s + .15 + i * (w - .3) / 8; quad(k, [P(q - .02, -.12, 0), P(q + .02, -.12, 0), P(q + .02, -.12, h), P(q - .02, -.12, h)], 0x8b8a88, FRONT)
            quad(k, [P(s, -.13, h * .55), P(s + w, -.13, h * .55), P(s + w, -.13, h * .55 + .06), P(s, -.13, h * .55 + .06)], 0x8b8a88, FRONT)
        else:
            for i in range(1, 5): y = h * i / 5; quad(k, [P(s, -.12, y - .015), P(s + w, -.12, y - .015), P(s + w, -.12, y + .015), P(s, -.12, y + .015)], 0x7d766c, FRONT)
        k.box('concrete', A - s - w - .12, A - s + .12, V - .06, V, h, h + .22, c2, skip='s'); 
    # the slab's pale edge, then pickets hung on its face, leaning out a little, uneven at the top by nothing: 1.55 m high
    k.box('concrete', B, A, V - .12, V + 1.2, Y, Y + .5, lambda u, v, y: dim(0x9a929c, .9 + .1 * min(1, (y - Y) / .3) - .05 * spin(int(u * .9 + 60), 4)), skip='bst'); quad(k, [(B, V, Y + .5), (A, V, Y + .5), (A, V + 5, Y + .52), (B, V + 5, Y + .52)], slab, UP); quad(k, [(B, V - .12, Y), (A, V - .12, Y), (A, V, Y), (B, V, Y)], 0x8e887d, DOWN)
    n = round(L / .21); z0, z1, y0, y1 = V - .28, V - .42, Y + .08, Y + 1.65
    for i in range(n): u = B + .06 + i * (L - .12) / (n - 1); c = 0xe2dfe4 if i % 3 else 0xcfcad4; quad(k, [(u - .052, z0, y0), (u + .052, z0, y0), (u + .052, z1, y1), (u - .052, z1, y1)], c, FRONT)
    for y, z in ((Y + .3, z0 + .02), (Y + 1.3, z1 + .06)): quad(k, [(B, z, y), (A, z, y), (A, z, y + .06), (B, z, y + .06)], 0x99979c, FRONT)
    for i in range(18): u = B + .3 + i * (L - .6) / 17; k.box('paint', u - .04, u + .04, z0 + .01, V - .12, Y + .2, Y + .36, 0x86848a, skip='bs')
    for i in range(6): u = B + 4.4 + i * 8.76; rod(k, (u, V - .1, .1), (u, V - .1, Y), .05, 0xb3aea4, 5)
    wall(k, (A, V), (A, V + 5), -.8, Y, c2, (1, 0), 'concrete'); quad(k, [(B, V, -.8), (B, V - 7, -.8), (B, V, Y)], c2, (1, 0, 0), 'concrete'); quad(k, [(B, V, Y), (B, V - 7, -.8), (B - .25, V - 7, -.8), (B - .25, V, Y)], slab, (0, -.6, 1), 'concrete')
    for u, h_ in ((3.0, 9.6), (-9.5, 9.2), (-21.0, 9.4)):                               # (the deck's own thin lamps, one arm each)
        k.tube('paint', [(u, 6.6, Y + .5), (u, 6.6, h_ - .1), (u - .9, 6.6, h_)], .045, 0x8d9094, 3)
    for u, v in ((19.5, 5.2), (14.6, 5.0), (9.4, 5.2)):
        k.lathe('paint', u, v, [(.03, Y + .5), (.03, Y + 1.0), (.17, Y + 1.05), (.13, Y + 2.2), (.03, Y + 2.75)], 0xd9cdbd, 6)
    return done(k, reach=1.4, rays=16)


def lesser(fn): return lambda: fn(True)


NEARFAR = (posthut, garagerow, yardhouse, yardback, platformcabin, netframe, bluebox10, powerpole, quay, redtractor, tyrefield, tyrerow, yardlamp, tunnelmouth, tunnelwide, redroofhouse, officehall, whitecube, terracehouse)
MAKERS = {f.__name__: f for f in (waveshed1, waveshed1far, waveshed2, waveshed2far)}
for f in NEARFAR: MAKERS[f.__name__] = f; MAKERS[f.__name__ + 'far'] = lesser(f)
bake('back', MAKERS)
