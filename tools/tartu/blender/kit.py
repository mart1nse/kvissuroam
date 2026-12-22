"""The pieces Tartu's hand-made places share, made in Blender (Martin, 22 Dec 2026: "review all the elements that have been
created by hand earlier, and use blender to convert these. essentially all of it"): bus shelters, the two
writers of Vallikraavi, the gantry over the lap's line and the LAP START board.

    /path/to/python-with-bpy tools/tartu/blender/kit.py [--samples 48] [--only writers] (one unit: a file in /tmp to look at)

The shapes, the baked contact shade and the file are street.py's own (see its head); this one writes public/data/tartu/
bake/kit.bin. A piece whose colour the game gives (a shelter's frame, a fence's boards) is made in white: what the file
keeps is its shade, and the game multiplies the colour in. Frame: x along the thing, y up from the ground, z across it.
"""
import math

import figures as F
import street as S
from street import bar, loft, pipe, poly, shade, turned

W = 0xffffff                                      # (the game's colour comes in here)
STEEL, RUBBER = 0xb9bdc6, 0x26262b


# ------------------------------------------------------------------ bus shelters (src/world/busstops.js; s along, n across, +n the back)
def plate(k, s, n, to, w=0.065, col=W):
    """A post's foot plate with two bolts."""
    k.box(to, s - w, s + w, n - w, n + w, -0.03, 0.014, col)
    for g in (-1, 1): turned(k, [(0.011, 0.014), (0.011, 0.03), (0.0001, 0.032)], 5, STEEL, s + g * 0.045, n + g * 0.045, to='own')


def post(k, s, n, h, to='frame', w=0.035):
    bar(k, s - w, s + w, n - w, n + w, -0.03, h, W, 0.009, to, along='y')
    plate(k, s, n, to)


def shelter(k, L=4.6, D=1.55, H=2.45, back=None, front=None, over=(0.175, 0.175, 0.2, 0.15), advert=True, board=True, ends=(False, True), bench=(0.08, 0.55), table=True):
    """Square posts on foot plates, glass held in rails and clamps, a flat roof in an edge tray over cross beams with a
    strip of light, a deep front board for the stop's name, a slatted bench on brackets, a lit cabinet for the advert at the
    end the buses come from. What a car meets and where the panes and pictures hang is busstops.js's own, unchanged."""
    back = back or [-L / 2, -L / 6, L / 6, L / 2]
    front = front or [-L / 2, L / 2]
    for s in back: post(k, s, D / 2, H - 0.02)
    for s in front: post(k, s, -D / 2, H - 0.02)
    # the back's rails: the glass stands in the lower one and under the upper one
    for a, b in zip(back, back[1:]):
        for y0, y1, w in ((0.09, 0.15, 0.03), (H - 0.105, H - 0.055, 0.025)):
            bar(k, a + 0.035, b - 0.035, D / 2 - w, D / 2 + w, y0, y1, W, 0.007, 'frame')
        for y in (0.62, 1.55):                              # a glass clamp each side of the post
            for s in (a + 0.05, b - 0.05):
                k.box('own', s - 0.018, s + 0.018, D / 2 - 0.02, D / 2 + 0.02, y, y + 0.045, STEEL)
    for g, on in zip((-1, 1), ends):
        s = g * L / 2
        bar(k, s - 0.025, s + 0.025, -D / 2 + 0.035, D / 2 - 0.035, H - 0.105, H - 0.055, W, 0.007, 'frame', along='v')
        if on:
            bar(k, s - 0.03, s + 0.03, -D / 2 + 0.035, D / 2 - 0.035, 0.09, 0.15, W, 0.007, 'frame', along='v')
            for y in (0.62, 1.55):
                for n in (-D / 2 + 0.05, D / 2 - 0.05): k.box('own', s - 0.02, s + 0.02, n - 0.018, n + 0.018, y, y + 0.045, STEEL)
    # the roof: a tray with a lip, its sheet a little lower with standing seams, cross beams under it
    os_, _, of, ob = over
    s0, s1, n0, n1 = -L / 2 - os_, L / 2 + os_, -D / 2 - of + 0.03, D / 2 + ob + 0.025
    y0, y1 = H, H + 0.1
    for a, b, c, d, ax in ((s0, s1, n0, n0 + 0.05, 'u'), (s0, s1, n1 - 0.05, n1, 'u')):
        bar(k, a, b, c, d, y0 - 0.02, y1 + 0.012, W, 0.012, 'roof', along='u')
    for a, b in ((s0, s0 + 0.05), (s1 - 0.05, s1)):
        bar(k, a, b, n0 + 0.05, n1 - 0.05, y0 - 0.02, y1 + 0.012, W, 0.012, 'roof', along='v')
    k.poly('roof', [[(s0 + 0.05, n0 + 0.05, y1 - 0.02), (s1 - 0.05, n0 + 0.05, y1 - 0.02), (s1 - 0.05, n1 - 0.05, y1 - 0.02), (s0 + 0.05, n1 - 0.05, y1 - 0.02)]], shade(W, 0.93), (0, 0, 1))
    n = round((s1 - s0) / 0.55)
    for i in range(1, n):
        s = s0 + (s1 - s0) * i / n
        k.box('roof', s - 0.012, s + 0.012, n0 + 0.05, n1 - 0.05, y1 - 0.021, y1 + 0.008, W)
    k.poly('roof', [[(s0 + 0.05, n0 + 0.05, y0 + 0.02), (s1 - 0.05, n0 + 0.05, y0 + 0.02), (s1 - 0.05, n1 - 0.05, y0 + 0.02), (s0 + 0.05, n1 - 0.05, y0 + 0.02)]], shade(W, 1.0), (0, 0, -1))
    for s in back:                                          # a beam over each pair of posts, tapering to the front
        q = lambda n, t: [(s - 0.022, n, y0 + 0.02 - t), (s + 0.022, n, y0 + 0.02 - t), (s + 0.022, n, y0 + 0.02), (s - 0.022, n, y0 + 0.02)]
        A, B = q(n1 - 0.05, 0.1), q(n0 + 0.05, 0.055)
        for (i, j), o in (((0, 1), (0, 0, -1)), ((1, 2), (1, 0, 0)), ((3, 0), (-1, 0, 0))): k.poly('frame', [[A[i], A[j], B[j], B[i]]], W, o)
    k.box('own', -L * 0.3, L * 0.3, 0.02, 0.1, y0 - 0.015, y0 + 0.02, 0xd9dbe2)          # the light under the roof
    k.box('own', -L * 0.3 + 0.03, L * 0.3 - 0.03, 0.032, 0.088, y0 - 0.02, y0 - 0.015, 0xfff6e2)
    # the front board with a thin frame round it (busstops.js hangs the stop's name 5 mm before it)
    f = -D / 2 - of
    if board:
        k.box('board', s0, s1, f, f + 0.05, H - 0.185, H + 0.105, W)
        for a, b in ((H - 0.2, H - 0.183), (H + 0.103, H + 0.12)): k.box('frame', s0 - 0.012, s1 + 0.012, f - 0.012, f + 0.062, a, b, W)
        for s in (s0 - 0.012, s1 - 0.006): k.box('frame', s, s + 0.018, f - 0.012, f + 0.062, H - 0.2, H + 0.12, W)
    # a gutter along the back and the pipe down its last post
    if board:
        bar(k, s0, s1, n1, n1 + 0.055, H - 0.02, H + 0.04, W, 0.014, 'frame')
        pipe(k, [(L / 2 - 0.09, n1 + 0.028, H - 0.01), (L / 2 - 0.09, n1 + 0.028, H - 0.12), (L / 2 - 0.09, D / 2 + 0.06, H - 0.24), (L / 2 - 0.09, D / 2 + 0.06, 0.06), (L / 2 - 0.09, D / 2 + 0.11, 0.02)], 0.02, 6, W, 'frame')
    if advert:
        # the advert's cabinet: a body with a rim round each face, feet, a hinge line and two locks
        s, hn, a, b = -L / 2, D * 0.46, 0.1, H - 0.15
        k.box('frame', s - 0.079, s + 0.079, -hn, hn, a, b, W)
        for g in (-1, 1):
            x0, x1 = sorted((s + g * 0.079, s + g * 0.104))
            pn, p0, p1 = D * 0.4, 0.325, 2.075
            for u0, u1, v0, v1 in ((-hn, hn, a, p0), (-hn, hn, p1, b), (-hn, -pn, p0, p1), (pn, hn, p0, p1)): k.box('frame', x0, x1, u0, u1, v0, v1, W)
            for y in (p0 - 0.05, p1 + 0.03): k.box('own', *sorted((s + g * 0.104, s + g * 0.108)), hn - 0.09, hn - 0.05, y, y + 0.02, STEEL)
        for n in (-hn + 0.12, hn - 0.12): k.box('frame', s - 0.05, s + 0.05, n - 0.06, n + 0.06, -0.03, a, shade(W, 0.8))
        k.box('frame', s - 0.095, s + 0.095, -hn - 0.012, hn + 0.012, b, b + 0.025, W)
    if table:
        c, n = L / 2 - 0.55, D / 2 - 0.035
        k.box('own', c - 0.25, c + 0.25, n - 0.012, n + 0.015, 1.11, 1.79, 0xd8dce2)
        for u0, u1, v0, v1 in ((c - 0.25, c + 0.25, 1.11, 1.135), (c - 0.25, c + 0.25, 1.765, 1.79), (c - 0.25, c - 0.225, 1.135, 1.765), (c + 0.225, c + 0.25, 1.135, 1.765)):
            k.box('own', u0, u1, n - 0.028, n - 0.012, v0, v1, 0x9fa4ad)
    if bench:
        c, hl = L * bench[0], L * bench[1] / 2
        for i, n in enumerate((D / 2 - 0.45, D / 2 - 0.345, D / 2 - 0.24, D / 2 - 0.135)):
            bar(k, c - hl, c + hl, n - 0.045, n + 0.045, 0.445, 0.485, shade(W, (1, 0.93, 0.97, 0.9)[i]), 0.01, 'bench')
        for i, y in enumerate((0.6, 0.73)): bar(k, c - hl, c + hl, D / 2 - 0.115, D / 2 - 0.08, y, y + 0.105, shade(W, (0.95, 1)[i]), 0.01, 'bench')
        for s in (c - hl * 0.82, c + hl * 0.82):
            S.strip(k, [(D / 2 - 0.5, 0.425), (D / 2 - 0.1, 0.425)], 0.035, s - 0.025, s + 0.025, W, 'legs')
            S.strip(k, [(D / 2 - 0.3, 0.42), (D / 2 - 0.3, -0.02)], 0.06, s - 0.025, s + 0.025, W, 'legs')
            S.strip(k, [(D / 2 - 0.12, 0.42), (D / 2 - 0.065, 0.55), (D / 2 - 0.06, 0.84)], 0.03, s - 0.025, s + 0.025, W, 'legs')
            k.box('legs', s - 0.05, s + 0.05, D / 2 - 0.38, D / 2 - 0.22, -0.03, 0.012, W)


def shelter_lai(k):
    """Lai's by the delta (src/race/jakobilai.js): glass at both ends, no advert."""
    shelter(k, L=4.2, D=1.45, advert=False, ends=(True, True), over=(0.175, 0.175, 0.18, 0.15), bench=(0.0, 0.6), table=False)


def shelter_kroon(k):
    """Kroonuaia's green one: three posts a side, a wide flat roof, glass on the back and part of one end."""
    shelter(k, L=4.0, D=1.4, H=2.37, back=[-2, 0, 2], front=[-2, 0, 2], advert=False, board=False, ends=(True, True), over=(0.25, 0.25, 0.28, 0.225), bench=(0.0, 0.65), table=False)


# ------------------------------------------------------------------ the two writers on Vallikraavi (src/race/valli.js; u along the bench, v towards the oncoming cars)
def writers(k):
    """Wilde and Vilde (Tiiu Kirsipuu, 1999), life size, at the ends of a long granite bench on three granite steps, each
    turned to the other over the free place between them; behind them a cast iron lamp. The steps and where all of it
    stands are the game's first shapes'."""
    G = (0x9b8f8c, 0xa39794, 0x958986, 0x9e9290)
    n = 0
    for y0, y1, hu, v0, v1, cuts in ((-0.35, 0.16, 2.1, -1.2, 1.8, 4), (0.16, 0.32, 1.8, -1.1, 1.3, 3), (0.32, 0.48, 1.5, -1.0, 0.8, 3)):
        w = 2 * hu / cuts                                   # slabs with open joints, their edges eased
        for i in range(cuts):
            bar(k, -hu + i * w + 0.004, -hu + (i + 1) * w - 0.004, v0, v1, y0, y1, G[n % 4], 0.016, 'stone'); n += 1
    for g in (-1, 1): bar(k, g * 0.92 - 0.14, g * 0.92 + 0.14, -0.52, -0.1, 0.475, 0.8, G[1], 0.012, 'stone', along='y')
    bar(k, -1.4, 1.4, -0.6, -0.04, 0.8, 0.92, G[0], 0.02, 'stone')
    for who, g in ((F.wilde, -1), (F.vilde, 1)):
        F.cast(k, 'bronze', who(), 2600, F.seated(-g * 0.62, g * 0.82, -0.36, 0.92))
    C = 0x2e2b31
    turned(k, [(0.11, 0.47), (0.11, 0.53), (0.085, 0.57), (0.08, 0.78), (0.06, 0.84), (0.066, 0.87), (0.05, 0.91), (0.04, 1.6), (0.048, 1.63), (0.04, 1.66), (0.03, 2.72), (0.05, 2.76), (0.09, 2.8)], 10, C, 0, -1.0, to='bronze')
    for a in range(4):                                      # the lamp: four panes in a light frame, a little roof and its finial
        c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
        P = lambda r, t, y: (r * c - t * s, -1.0 + r * s + t * c, y)
        k.poly('bronze', [[P(0.082, -0.082, 2.8), P(0.082, 0.082, 2.8), P(0.125, 0.125, 3.08), P(0.125, -0.125, 3.08)]], 0xf3dcae, (c, s, 0))
        k.poly('bronze', [[P(0.155, -0.155, 3.08), P(0.155, 0.155, 3.08), P(0.03, 0.03, 3.2), P(0.03, -0.03, 3.2)]], C, (c, s, 0.8))
        pipe(k, [P(0.085, 0.085, 2.8), P(0.128, 0.128, 3.08)], 0.01, 4, C, 'bronze')
        pipe(k, [P(0.128, -0.128, 3.08), P(0.128, 0.128, 3.08)], 0.013, 4, C, 'bronze')
    turned(k, [(0.03, 3.19), (0.014, 3.22), (0.026, 3.25), (0.0001, 3.31)], 8, C, 0, -1.0, to='bronze')


# ------------------------------------------------------------------ the lap's own steel (src/race/decor.js): the gantry over the line, the LAP START board
ALU, GALV, INK, BACK = 0xc3c6d0, 0x9a9eaa, 0x443a5a, 0x7d7890


def truss(k, a0, a1, h, bay, axis, c=(0.0, 0.0), to='steel', r=0.026, thin=0.0125, wide=None):
    """A square stage truss from a0 to a1 along y or u: four tubes, a ladder and a zigzag on each face, a coupling plate at
    each end. h and wide: half its depth (v) and half its width (u of a tower, y of a beam); c: its middle."""
    w = wide or h
    P = (lambda a, p, q: (c[0] + p, c[1] + q, a)) if axis == 'y' else (lambda a, p, q: (a, c[1] + q, c[0] + p))
    n = max(1, round((a1 - a0) / bay))
    at = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    for p in (-w, w):
        for q in (-h, h): pipe(k, [P(a0, p, q), P((a0 + a1) / 2, p, q), P(a1, p, q)], r, 6, ALU, to)
    for f in range(4):                                       # (a face's two tubes: where along it they stand)
        A, B = (((-w, -h), (w, -h)), ((w, -h), (w, h)), ((w, h), (-w, h)), ((-w, h), (-w, -h)))[f]
        for i in range(n):
            s, e = (A, B) if (i + f) % 2 else (B, A)
            pipe(k, [P(at[i], *s), P(at[i + 1], *e)], thin, 4, ALU, to)
            if i: pipe(k, [P(at[i], *A), P(at[i], *B)], thin, 4, ALU, to)


def gantry(k):
    """The truss over the start line: two towers beside the road, a beam of the same truss that carries the two banners,
    corner blocks, six small lamps on arms over each banner. u across the road, v along it; the road's middle is 0. The
    towers' feet are a piece of their own, each set on its own ground."""
    H, Y0, Y1, D = 7.8, 4.64, 6.56, 0.17                      # (the posts' middle and the banner's lower and upper edge: decor.js)
    for g in (-1, 1):
        truss(k, -0.35, Y1, D, 0.46, 'y', (g * H, 0.0))
        for y in (Y0, Y1):                                    # a corner block's plates, bolted
            for v in (-1, 1): k.box('steel', g * H - D - 0.05, g * H + D + 0.05, *sorted((v * (D + 0.026), v * (D + 0.036))), y - 0.13, y + 0.13, GALV)
        turned(k, [(0.05, Y1 + 0.02), (0.05, Y1 + 0.05), (0.02, Y1 + 0.06), (0.012, Y1 + 0.75), (0.0001, Y1 + 0.76)], 6, GALV, g * H, 0, to='steel')
    truss(k, -H + D, H - D, D, 0.62, 'u', ((Y0 + Y1) / 2, 0.0), wide=(Y1 - Y0) / 2)
    for v in (-1, 1):                                         # the banner's hem bars, and lamps on arms over it
        for y in (Y0 - 0.02, Y1 + 0.02): k.box('steel', -H + D, H - D, *sorted((v * 0.2, v * 0.226)), y - 0.018, y + 0.018, INK)
        for i in range(6):
            u = -H + 2 * H * (i + 0.5) / 6
            pipe(k, [(u, v * 0.17, Y1), (u, v * 0.3, Y1 + 0.2), (u, v * 0.72, Y1 + 0.24)], 0.014, 5, GALV, 'steel')
            S.bar(k, u - 0.13, u + 0.13, *sorted((v * 0.66, v * 0.8)), Y1 + 0.15, Y1 + 0.24, INK, 0.012, 'steel')
            k.box('light', u - 0.11, u + 0.11, *sorted((v * 0.675, v * 0.785)), Y1 + 0.142, Y1 + 0.152, 0xffffff)


def gantryfoot(k):
    """One tower's foot, its own ground at 0: a steel plate, two outriggers along the road with screw feet, struts."""
    k.box('steel', -0.3, 0.3, -0.3, 0.3, -0.3, 0.03, GALV)
    for u in (-0.2, 0.2):
        S.bar(k, u - 0.04, u + 0.04, -0.75, 0.75, 0.03, 0.11, GALV, 0.01, 'steel', along='v')
        for v in (-0.7, 0.7):
            turned(k, [(0.075, -0.2), (0.075, 0.015), (0.02, 0.03), (0.02, 0.17), (0.0001, 0.18)], 7, INK, u, v, to='steel')
    for v in (-1, 1):
        for u in (-0.17, 0.17): pipe(k, [(u, v * 0.62, 0.1), (u, v * 0.18, 0.95)], 0.016, 5, ALU, 'steel')


def lapboard(k):
    """The LAP START board at the first corner: two steel columns with their foot plates and gussets, rails and a cross of
    ties behind the board, its back a ribbed sheet in a frame, a walkway with a rail under it, lamps on arms over it. u along
    the board, v towards the cars coming in; the board's picture hangs at v 0 (src/race/decor.js)."""
    W2, L, B = 6.0, 4.6, 12 * 432 / 1024                      # half the board, its clearance, its height
    T = L + B
    for g in (-1, 1):
        u = g * W2 * 0.72
        for a, b, c, d in ((-0.15, 0.15, -0.5, -0.475), (-0.15, 0.15, -0.225, -0.2), (-0.012, 0.012, -0.475, -0.225)): k.box('steel', u + a, u + b, c, d, -0.5, T - 0.15, INK)      # a rolled H column
        k.box('steel', u - 0.32, u + 0.32, -0.67, -0.03, -0.4, 0.035, GALV)
        for i in (-1, 1):
            for j in (-1, 1): turned(k, [(0.03, 0.035), (0.03, 0.075), (0.0001, 0.08)], 6, GALV, u + i * 0.25, -0.35 + j * 0.25, to='steel')
            k.poly('steel', [[(u + i * 0.02, -0.5, 0.45), (u + i * 0.02, -0.5, 0.035), (u + i * 0.02, -0.65, 0.035)]], INK, (i, 0, 0))
            k.poly('steel', [[(u + i * 0.02, -0.2, 0.45), (u + i * 0.02, -0.2, 0.035), (u + i * 0.02, -0.05, 0.035)]], INK, (i, 0, 0))
    for y in (L + 0.35, L + B / 2, T - 0.35): S.bar(k, -W2, W2, -0.2, -0.12, y - 0.06, y + 0.06, INK, 0.012, 'steel')       # rails the sheet hangs on
    x = W2 * 0.72
    for g in (-1, 1): pipe(k, [(g * x, -0.35, 0.6), (-g * x, -0.35, L - 0.1)], 0.02, 5, GALV, 'steel')      # ties under it
    S.bar(k, -x, x, -0.41, -0.29, L - 0.22, L - 0.06, INK, 0.012, 'steel')
    k.box('steel', -W2, W2, -0.115, -0.04, L, T, BACK)        # the board's body and its ribs behind
    for i in range(25):
        u = -W2 + 0.12 + i * (2 * W2 - 0.24) / 24
        k.box('steel', u - 0.03, u + 0.03, -0.135, -0.115, L + 0.05, T - 0.05, shade(BACK, 1.12))
    for y0, y1 in ((L - 0.16, L), (T, T + 0.16)): S.bar(k, -W2 - 0.16, W2 + 0.16, -0.17, 0.05, y0, y1, INK, 0.025, 'steel')
    for g in (-1, 1): S.bar(k, *sorted((g * W2, g * (W2 + 0.16))), -0.17, 0.05, L, T, INK, 0.025, 'steel', along='y')
    # the walkway: a grating on brackets, a rail before it
    for i in range(6): k.box('steel', -W2, W2, 0.1 + i * 0.1, 0.13 + i * 0.1, L - 0.42, L - 0.385, GALV)
    for i in range(9):
        u = -W2 + 0.1 + i * (2 * W2 - 0.2) / 8
        k.box('steel', u - 0.025, u + 0.025, -0.3, 0.64, L - 0.47, L - 0.42, INK)
        pipe(k, [(u, 0.62, L - 0.45), (u, 0.62, L + 0.42)], 0.015, 5, GALV, 'steel')
    for y in (L + 0.02, L + 0.42): pipe(k, [(-W2 + 0.1, 0.62, y), (0, 0.62, y), (W2 - 0.1, 0.62, y)], 0.017, 5, GALV, 'steel')
    for i in range(5):                                        # lamps over it
        u = -W2 + 2 * W2 * (i + 0.5) / 5
        pipe(k, [(u, -0.05, T + 0.1), (u, 0.25, T + 0.42), (u, 1.05, T + 0.46)], 0.02, 5, GALV, 'steel')
        S.bar(k, u - 0.22, u + 0.22, 0.95, 1.2, T + 0.34, T + 0.46, INK, 0.02, 'steel')
        k.box('light', u - 0.19, u + 0.19, 0.975, 1.175, T + 0.33, T + 0.342, 0xffffff)


SHELTER = ('frame', 'roof', 'board', 'own', 'bench', 'legs')
UNITS = [('shelter', ['shelter'], shelter, SHELTER), ('shelterlai', ['shelterlai'], shelter_lai, SHELTER), ('shelterkroon', ['shelterkroon'], shelter_kroon, SHELTER),
         ('writers', ['writers'], writers, ('stone', 'bronze')),
         ('gantry', ['gantry'], gantry, ('steel', 'light')), ('gantryfoot', ['gantryfoot'], gantryfoot, ('steel',)), ('lapboard', ['lapboard'], lapboard, ('steel', 'light'))]

if __name__ == '__main__':
    S.main(UNITS, 'kit')
