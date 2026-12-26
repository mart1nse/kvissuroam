"""The wooden houses at the corner of Kalnciema iela and Melnsila iela (26 Dec 2026; Martin's pick "Wooden Riga: carved timber houses with gardens in Pārdaugava"): the low red house under
its broken roof of orange tiles, white shutters, a dormer and two eyebrow windows; the passage on white columns beside it and the second red house; across the street a villa of yellow
boards with sawn gables and a glazed veranda under a balcony, its garden behind an old slatted fence on a foot of field stones, lilac over it.
After street photographs, sizes off the laser scan (the city's own 3D model has a tree for a tower on the villa). The outlines are the map's own houses (bases 884 and 938), which a car
goes on meeting as it did; the fence stands where the map had one (tools/riga/unfence.py takes that one out), three metres behind the kerb.
Made up: the villa's street side behind its trees, the market tables in the yard, every flower.
    <Blender python> tools/riga/blender/kalnciema.py"""
import random

from meetkit import *
import mathutils
from citypave import Pave
from flowerkit import posy, pot
from squarekit import bench, drape
from tirguskit import near, table
from warekit import Ware, hide, pipes, shutters
import timber
from build import Kit as Loose
from parts import PAINT

RED, TILE, LINEN, STONE, ASHY, YELLOW, BROWN, TIN = 0x8f3c2c, 0xb95a30, 0xeee8dc, 0xb9b0a6, 0xa3988a, 0xdfb35c, 0x8d7460, 0x8d9296
L = Life('kalnciema', (-1718.0, 832.0), 'riga')
S, K = L.S, {'main': L.k, 'mainfine': L.f}
CITY = Pave((-1780, 780, -1640, 900))
floor = lambda x, z: float(M.ground(x, z)) + CITY.up(x, z)


# ---------------------------------------------------------------- the carved parts of the map's own houses (timber.py), set on a front by hand
def carve(F, unit, s, y, col, k=(1.0, 1.0, 1.0), out=0.0):
    """One of timber.py's units on a front at s, its own y 0 at y; k: how many times its width, depth and height; all of it seen from near only."""
    G, W, was = near(F), Loose(), []
    unit(W); N, E, _ = F.dirs(); put = lambda p: (s + p[0] * k[0], out + p[1] * k[1], y + p[2] * k[2])
    way = lambda o: (N[0] * o[1] + E[0] * o[0], N[1] * o[1] + E[1] * o[0], o[2]); tone = lambda c: col if c == PAINT else c
    for kind, part in (('wall', 'paint'), ('metal', 'metal'), ('slats', 'paint')):
        for what, geo, c in ((q[0], q[1:], q[2]) for q in W.parts[kind]):
            if what == 'box':
                a, b, d, e, g, h = geo[0]; p, q = put((a, d, g)), put((b, e, h)); G.box(part, p[0], q[0], p[1], q[1], p[2], q[2], tone(c), '')
            elif what == 'quads':
                for f in geo[0]:
                    P = [put(p) for p in f]; o = way(geo[2] or (0, 1, 0))
                    if len(P) <= 4: G.quad(part, P, tone(c), o); continue
                    for t in mathutils.geometry.tessellate_polygon([[mathutils.Vector(p) for p in P]]): G.quad(part, [P[i] for i in t], tone(c), o)
            else:
                verts, faces, outs = geo[0]
                for f, o in zip(faces, outs): G.quad(part, [put(verts[i]) for i in f], tone(c), way(o))


# ---------------------------------------------------------------- roofs of pantiles
def sheet(t, P, col, up, n=1, part='pantiles', jitter=0.05):
    """A slope: P its corners, the first two along the eave; cut in n strips up it, each a shade of its own."""
    q = lambda a, b, s: tuple(a[i] + (b[i] - a[i]) * s for i in range(3))
    if len(P) == 3: t.face(part, P, col, up); return
    for i in range(n):
        a, b = i / n, (i + 1) / n
        t.face(part, [q(P[0], P[1], a), q(P[0], P[1], b), q(P[3], P[2], b), q(P[3], P[2], a)], dim(col, 1 - jitter + 2 * jitter * ((i * 5 + 2) % 7) / 6), up)


def hipped(t, U, V, e, R, y, col, along='u', n=4):
    """A roof of four slopes over U by V, its eaves e high, its ridge y high from R[0] to R[1] along u (or v)."""
    (u0, u1), (v0, v1) = U, V
    if along == 'u':
        m = (v0 + v1) / 2; a, b = (R[0], m, y), (R[1], m, y)
        sheet(t, [(u0, v0, e), (u1, v0, e), b, a], col, (0, -1, 1), n); sheet(t, [(u0, v1, e), (u1, v1, e), b, a], col, (0, 1, 1), n)
        sheet(t, [(u0, v0, e), (u0, v1, e), a], dim(col, 0.97), (-1, 0, 1)); sheet(t, [(u1, v0, e), (u1, v1, e), b], dim(col, 1.03), (1, 0, 1))
        hips = [((u0, v0, e), a), ((u0, v1, e), a), ((u1, v0, e), b), ((u1, v1, e), b)]
    else:
        m = (u0 + u1) / 2; a, b = (m, R[0], y), (m, R[1], y)
        sheet(t, [(u0, v0, e), (u0, v1, e), b, a], col, (-1, 0, 1), n); sheet(t, [(u1, v0, e), (u1, v1, e), b, a], col, (1, 0, 1), n)
        sheet(t, [(u0, v0, e), (u1, v0, e), a], dim(col, 1.03), (0, -1, 1)); sheet(t, [(u0, v1, e), (u1, v1, e), b], dim(col, 0.97), (0, 1, 1))
        hips = [((u0, v0, e), a), ((u1, v0, e), a), ((u0, v1, e), b), ((u1, v1, e), b)]
    F = t.small()
    for p, q in [*hips, (a, b)]: F.tube('plaster', [(p[0], p[1], p[2] + 0.03), (q[0], q[1], q[2] + 0.03)], 0.11, dim(col, 1.04), 6)          # (the ridge tiles)


def eaves(t, U, V, wall, e, col, d=0.2):
    """The board round a roof's foot and its underside back to the walls (wall: how far they stand in)."""
    (u0, u1), (v0, v1) = U, V
    t.box('paint', u0, u1, v0, v1, e - d, e - 0.005, col, 'tb')
    for a, b, c, f in ((u0, u1, v0, v0 + wall), (u0, u1, v1 - wall, v1), (u0, u0 + wall, v0, v1), (u1 - wall, u1, v0, v1)): t.face('paint', [(a, c, e - d), (b, c, e - d), (b, f, e - d), (a, f, e - d)], dim(col, 0.8), (0, 0, -1))


def sixpane(F, s, w, y0, y1, lit=None, case=0.17):
    F.win(s, w, y0, y1, panes=(2, 3), frame=LINEN, fw=0.07, mull=0.1, case=case, cc=0xdcd6ca, cp=0.05, sill=0xdcd6ca, lit=lit, bar=0.035, depth=0.1)


# ---------------------------------------------------------------- the red house under its broken roof
def red():
    t = S.turn(L.k, (-1707.4, 843.15), -36.8, L.f); f = t.small(); U, V = 7.65, 4.6; e, b, r = 12.78, 15.12, 18.5; g = 9.15; o, vb = 0.32, 3.42
    top = lambda s: [(0.0, e - 0.08), (V - vb, b - 0.12), (2 * V - V + vb, b - 0.12), (2 * V, e - 0.08)]
    street = t.front((U, -V), (-U, -V), e - 0.1, g - 0.9, RED, part='boards', proud=0.0, yg=lambda s: g, foot=0.9, seed=3, lit=0.0)
    for i, q in enumerate((0.09, 0.275, 0.475, 0.685, 0.885)):
        s = q * 2 * U; sixpane(street, s, 1.12, g + 1.0, g + 2.6, lit=i in (1, 2, 4))
        G = near(street); sides = {3: (1,), 4: (-1,)}.get(i, (-1, 1))
        for h in sides:                                            # (their shutters, open: a frame and two fields)
            m = s + h * (0.56 + 0.17 + 0.3); G.box('paint', m - 0.29, m + 0.29, 0, 0.05, g + 0.93, g + 2.7, 0xe3ded3, 'b')
            for y in (g + 1.05, g + 1.88): G.box('paint', m - 0.2, m + 0.2, 0.045, 0.056, y, y + 0.7, 0xd3cdc1, 'b')
    near(street).box('concrete', 0, street.L, 0, 0.07, street.y0, g + 0.28, 0x8c7f78, ''); street.done(ends='', cap=False)
    yard = t.front((-U, V), (U, V), e - 0.1, g - 0.9, RED, part='boards', proud=0.0, yg=lambda s: g - 0.2, foot=0.9, seed=4, lit=0.0)
    for i, q in enumerate((0.12, 0.34, 0.72, 0.9)): sixpane(yard, q * 2 * U, 1.05, g + 1.0, g + 2.5, lit=i in (0, 2))
    yard.door(0.53 * 2 * U, 1.15, g - 0.15, g + 2.3, col=0x5f7a70, leaves=2, light=0.24, frame=LINEN, case=0.16, cc=0xdcd6ca, steps=1, hood='flat'); yard.done(ends='', cap=False)
    for x, seed in ((-U, 5), (U, 6)):
        F = t.front((x, V) if x > 0 else (x, -V), (x, -V) if x > 0 else (x, V), top(0), g - 0.9, RED, part='boards', proud=0.0, yg=lambda s: g, foot=0.9, seed=seed, lit=0.0)
        for s in (3.35, 5.85): sixpane(F, s, 0.86, 13.35, 14.72, lit=s < 4 and x > 0, case=0.14)
        if x > 0:
            for s in (2.4, 6.6): sixpane(F, s, 1.05, g + 1.0, g + 2.55, lit=s > 4)
        F.done(ends='', cap=False)
    # its lower roof, steep, and the upper one
    for h in (-1, 1): sheet(t, [(-U - o, h * (V + 0.38), e - 0.06), (U + o, h * (V + 0.38), e - 0.06), (U + o, h * vb, b), (-U - o, h * vb, b)], TILE, (0, h * 2.2, 1.2), 7)
    for h in (-1, 1): t.box('paint', -U - o, U + o, h * (V + 0.38), h * (V - 0.02), e - 0.24, e - 0.07, STONE, 't'); t.box('paint', -U - o, U + o, h * (vb + 0.14), h * (vb - 0.1), b - 0.14, b + 0.06, STONE, '')
    for x in (-1, 1):                                              # (the gables' boards along the lower slope, the roof's edge over the wall)
        for h in (-1, 1):
            p, q = (x * (U + o), h * (V + 0.4), e - 0.12), (x * (U + o), h * (vb + 0.04), b - 0.04); t.bar('paint', p, q, 0.06, 0.24, LINEN)
            t.face('paint', [(x * U, p[1], p[2]), (x * U, q[1], q[2]), (p[0], q[1], q[2]), (p[0], p[1], p[2])], dim(STONE, 0.8), (0, -h, -1))
        t.box('paint', x * (U + o), x * (U - 0.1), -vb, vb, b - 0.14, b + 0.02, STONE, '')
    hipped(t, (-U - o - 0.1, U + o + 0.1), (-vb - 0.12, vb + 0.12), b + 0.03, (-4.6, 4.65), r, dim(TILE, 1.05), 'u', 6)
    # the dormer in the middle of the lower slope
    y0, y1, w = 13.02, 14.7, 0.86; v = -V - 0.02
    D = t.front((w, v), (-w, v), y1, y0, STONE, part='paint', proud=0.0, yg=lambda s: y0, seed=8, lit=0.0); D.win(w, 1.0, y0 + 0.2, y1 - 0.28, panes=(2, 3), frame=LINEN, case=0.13, cc=LINEN, sill=LINEN, lit=True, depth=0.1); D.done(ends='', cap=False)
    slope = (V + 0.38 - vb) / (b - e + 0.06)
    for h in (-1, 1): t.face('paint', [(h * w, v, y0), (h * w, v, y1), (h * w, -vb, y1), (h * w, -vb, b), (h * w, -V - 0.38 + (y0 - e) * slope, y0)][:4], dim(STONE, 0.9), (h, 0, 0))
    t.box('paint', -w - 0.16, w + 0.16, v - 0.2, -vb + 0.1, y1, y1 + 0.1, 0x9b9791, ''); D2 = near(D); D2.cornice(-0.05, 2 * w + 0.05, y1 - 0.16, LINEN, 0.16, 0.12)
    # two eyebrow windows in the upper slope, each street's and yard's
    rise = (r - b - 0.03) / (vb + 0.12); at = lambda y: -(vb + 0.12) + (y - b - 0.03) / rise
    for h in (-1, 1):
        for u in (-3.0, 3.0) if h < 0 else (0.0,):
            y, W, H, n = b + 0.95, 1.25, 0.74, 8; hump = [(u - W + 2 * W * i / n, y + H * math.sin(math.pi * i / n) ** 1.2) for i in range(n + 1)]; vf = at(y) - 0.12
            for (a, ya), (c, yc) in zip(hump, hump[1:]):
                t.face('pantiles', [(a, h * -vf, ya), (c, h * -vf, yc), (c, h * -at(yc), yc), (a, h * -at(ya), ya)], dim(TILE, 0.98), (0.0, 0, 1)); t.face('paint', [(a, h * -vf - h * -0.02, ya - 0.01), (c, h * -vf - h * -0.02, yc - 0.01), (c, h * -vf - h * -0.02, y), (a, h * -vf - h * -0.02, y)], dim(STONE, 0.86), (0, h, 0))
            for i in range(n): f.bar('paint', (hump[i][0], h * -vf + h * 0.02, hump[i][1]), (hump[i + 1][0], h * -vf + h * 0.02, hump[i + 1][1]), 0.05, 0.08, BROWN)
            t.box('lamp', u - 0.4, u + 0.4, h * -vf, h * -vf + h * 0.03, y + 0.06, y + 0.5, 0x8a7352, 'b'); f.box('paint', u - 0.46, u + 0.46, h * -vf + h * 0.02, h * -vf + h * 0.06, y + 0.5, y + 0.57, LINEN, ''); f.box('paint', u - 0.46, u + 0.46, h * -vf + h * 0.02, h * -vf + h * 0.06, y, y + 0.06, LINEN, '')
            for p in (-0.43, 0.0, 0.43): f.box('paint', u + p - 0.03, u + p + 0.03, h * -vf + h * 0.02, h * -vf + h * 0.055, y, y + 0.55, LINEN, '')
    t.box('brick', -0.9, -0.2, -0.45, 0.2, r - 0.6, r + 0.75, 0xa9705a, 'b'); t.box('concrete', -0.98, -0.12, -0.53, 0.28, r + 0.75, r + 0.86, 0x8d857d, '')
    for u in (-U + 0.12, U - 0.12): f.tube('metal', [(u, -V - 0.42, e - 0.2), (u, -V - 0.12, e - 0.55), (u, -V - 0.12, g + 0.1)], 0.055, 0x9b8f86)
    for u, k in ((-6.2, 'daisy'), (6.4, 'coral')): pot(t, u, V + 0.5, g - 0.12, k, 0.2, int(u * 10), k=0.8)


# ---------------------------------------------------------------- the passage on its columns, and the second house
def passage():
    a, b = (-1721.9, 848.2), (-1716.2, 844.0); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); t = S.turn(L.k, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), d, L.f); f = t.small(); h = math.dist(a, b) / 2; g, y = 9.13, 12.5
    t.box('paint', -h - 0.25, h + 0.25, -0.35, 5.2, y, y + 0.32, STONE, ''); sheet(t, [(-h - 0.3, -0.45, y + 0.33), (h + 0.3, -0.45, y + 0.33), (h + 0.3, 5.2, y + 0.85), (-h - 0.3, 5.2, y + 0.85)], TILE, (0, -0.1, 1), 4)
    for u in (-h + 0.35, -1.15, 1.15, h - 0.35): t.column(u, 0.12, g, y, 0.17, LINEN, 'doric', 12)
    drape(S, L.k, [L.xz(t, *p) for p in ((-h, -0.05), (h, -0.05), (h, 2.6), (-h, 2.6))], 0xa39a92, 'flags', 1.6, 0.02, d, a, over=CITY.up)
    hold(0.6); t.face('lamp', [(-h, 2.6, g), (h, 2.6, g), (h, 2.6, y), (-h, 2.6, y)], lambda u, v, q: mixed(0x8a6a48, 0xe0b880, min(1, max(0, (q - g) / 2.6))), (0, -1, 0)); hold(1.0)
    for i in range(7): u = -h + 2 * h * i / 6; f.box('metal', u - 0.045, u + 0.045, 2.5, 2.58, g, y, 0x4a4f55, 'b')
    for q in (g + 0.02, g + 2.2): f.box('metal', -h, h, 2.5, 2.58, q, q + 0.08, 0x4a4f55, '')
    # (a wheel shop's sign, as there was one: a bicycle of tube light, nobody's name on it)
    c, w = 0x9fe6cf, y - 1.25
    for u in (-0.55, 0.55): L.tube(t, [(u + 0.36 * math.cos(q), 0.62, w + 0.36 * math.sin(q)) for q in (2 * math.pi * i / 14 for i in range(15))], c, 0.017)
    for p in ([(-0.55, w), (-0.24, w + 0.5), (0.36, w + 0.46), (0.02, w - 0.02), (-0.55, w)], [(0.02, w - 0.02), (-0.28, w + 0.62), (-0.4, w + 0.62), (-0.14, w + 0.62)], [(0.55, w), (0.32, w + 0.66), (0.5, w + 0.72)]): L.tube(t, [(u, 0.62, q) for u, q in p], c, 0.017)
    x, z = L.xz(t, 0, 0.4); L.pool(x, z, 2.6, 0xffcf94, 0.2)
    for u, k in ((-h + 0.8, 'rose'), (h - 0.85, 'aster')): pot(t, u, 0.2, g + 0.02, k, 0.22, int(u * 10), k=0.85)

    t = S.turn(L.k, (-1720.7, 856.9), -35.6, L.f); f = t.small(); U, V, e, r = 3.9, 7.65, 12.8, 15.72; o = 0.42
    for side, (p, q), at, n in (('n', ((U, -V), (-U, -V)), (1.45, 3.95, 6.4), 1), ('w', ((-U, -V), (-U, V)), (2.2, 5.6, 9.4, 12.9), 2), ('s', ((-U, V), (U, V)), (2.0, 5.8), 3), ('e', ((U, V), (U, -V)), (2.0, 5.2), 4)):
        F = t.front(p, q, e - 0.1, g - 1.0, RED, part='boards', proud=0.0, yg=lambda s: g - 0.05, foot=0.9, seed=10 + n, lit=0.0)
        for i, s in enumerate(at):
            sixpane(F, s, 1.12, g + 0.95, g + 2.62, lit=(i + n) % 3 == 1)
            if side == 'n' and i < 2 or side == 'w':
                for h in (-1, 1) if side == 'w' or i == 0 else (-1,): G = near(F); m = s + h * 1.03; G.box('paint', m - 0.28, m + 0.28, 0, 0.05, g + 0.9, g + 2.7, 0xe3ded3, 'b'); [G.box('paint', m - 0.19, m + 0.19, 0.045, 0.056, y, y + 0.7, 0xd3cdc1, 'b') for y in (g + 1.02, g + 1.86)]
        near(F).box('concrete', 0, F.L, 0, 0.07, F.y0, g + 0.26, 0x8c7f78, ''); F.done(ends='', cap=False)
    eaves(t, (-U - o, U + o), (-V - o, V + o), o, e, STONE); hipped(t, (-U - o, U + o), (-V - o, V + o), e, (-3.85, 3.95), r, TILE, 'v', 4)
    t.box('brick', -0.35, 0.35, 0.2, 0.9, r - 0.4, r + 0.8, 0xa9705a, 'b'); t.box('concrete', -0.43, 0.43, 0.12, 0.98, r + 0.8, r + 0.9, 0x8d857d, '')


# ---------------------------------------------------------------- the villa
def villa():
    g = 9.72; w = Ware(S, K, (-1736.5, 813.5), -37.0, (-10.4, 8.3), (-4.4, 6.9), (16.15, 16.15), 1.25, 19.35, YELLOW, TIN, part='boards', over=0.85, verge=0.9, seed=2, trim=LINEN, gy=g)
    t, f = w.t, w.t.small(); mid, half, pk = 0.2, 3.1, 19.1; lo, hi = (g + 1.25, g + 3.2), (g + 4.4, g + 6.0)
    for side in 'snwe':
        F = w.front(side, gables=[(mid, half, pk)] if side == 's' else [], lit=0.0); span = F.L
        if side == 's': at = [w.s('s', u) for u in (-8.6, -5.6, 6.1)]
        elif side == 'n': at = [span * q for q in (0.1, 0.3, 0.52, 0.72, 0.9)]
        else: at = [span * q for q in (0.2, 0.5, 0.8)]
        for i, s in enumerate(at):
            for j, (a, b) in enumerate((lo, hi)):
                F.win(s, 1.02, a, b, panes=(2, 3), frame=LINEN, fw=0.06, mull=0.09, case=0.0, sill=None, lit=(i * 2 + j + len(side) + ord(side)) % 3 == 0, bar=0.03, depth=0.09)
                if side != 'n': carve(F, timber.curled if j == 0 else timber.sunburst, s, a, LINEN, (1.0, 1.0, (b - a) / timber.H0))
                else: F.box('paint', s - 0.65, s + 0.65, 0, 0.05, b, b + 0.14, LINEN, ''); F.box('paint', s - 0.62, s + 0.62, 0, 0.09, a - 0.09, a, LINEN, '')
        if side in 'we': F.win(w.s(side, w.vr), 0.8, 17.0, 18.1, panes=(2, 2), frame=LINEN, case=0.13, cc=LINEN, sill=LINEN, lit=side == 'w', depth=0.09)
        F.box('paint', 0, F.L, 0, 0.06, g + 3.72, g + 3.94, LINEN, ''); near(F).box('paint', 0, F.L, 0, 0.09, g + 3.94, g + 3.99, dim(LINEN, 0.95), '')      # (the band between the floors)
        near(F).box('rubble', 0, F.L, 0, 0.06, F.y0, g + 0.5, 0xa79f98, '')
        for s in (0.09, F.L - 0.09): F.box('paint', s - 0.09, s + 0.09, 0, 0.05, g + 0.5, F.topat(s) - 0.02, LINEN, '')
        if side == 's':
            c = w.s('s', mid)
            d = F.door(c, 1.5, g + 3.95, g + 6.15, col=LINEN, kind='glass', leaves=2, light=0.22, case=0.14, cc=LINEN, depth=0.1); carve(F, timber.sunburst, c, g + 4.62, LINEN, (1.75, 1.0, 1.0))
            F.win(c, 0.7, 17.05, 17.8, panes=(2, 2), frame=LINEN, case=0.12, cc=LINEN, sill=LINEN, lit=True, depth=0.08)
        w.close(F)
    w.roof(s=[(mid, half, pk)], brackets=2.05, soffit=BROWN)
    w.chimney(-5.4, 0.6, 1.3, 0.8, 0.7, 0xb98470); w.chimney(4.6, 0.9, 1.3, 0.8, 0.7, 0xb98470)
    # sawn boards along every gable's slopes, what fills their heads, lace under the eaves between
    def gable(T, half, rise, y):                                   # T: u along the gable from its middle, v out of it; y the roof's edge at its ridge
        n = max(2, round(math.hypot(half, rise) / 1.2)); a = math.atan2(rise, half); F = T.front((-half, 0), (half, 0), y, y - 1, LINEN, seed=1); G = near(F)
        for h in (-1, 1):
            for i in range(n):
                p, q = [(h * half * k / n, y - rise * k / n) for k in (i, i + 1)]; m = 6
                for j in range(m):
                    u0, u1 = p[0] + (q[0] - p[0]) * j / m, p[0] + (q[0] - p[0]) * (j + 1) / m; y0, y1 = p[1] + (q[1] - p[1]) * j / m, p[1] + (q[1] - p[1]) * (j + 1) / m; drop = 0.2 + (0.13 if j % 2 else 0.05); e = 0.2 + (0.05 if j % 2 else 0.13)
                    T.face('paint', [(u0, 0.05, y0), (u1, 0.05, y1), (u1, 0.05, y1 - drop), (u0, 0.05, y0 - e)], LINEN, (0, 1, 0)); T.face('paint', [(u0, 0.0, y0), (u1, 0.0, y1), (u1, 0.0, y1 - drop), (u0, 0.0, y0 - e)], dim(LINEN, 0.8), (0, -1, 0))
                    T.small().lathe('paint', u1, 0.03, [(0.0, y1 - drop - 0.07), (0.035, y1 - drop - 0.02)], LINEN, 5, cap=False)
        carve(F, timber.peak, half, y - 0.02, LINEN, (1.15 * half / rise * 0.8 * 1.0, 1.0, 1.15), 0.03)
    for u, d, a in ((8.3 + 0.9, -90, 1), (-10.4 - 0.9, 90, -1)): gable(t.turn((u, w.vr), d), (6.9 + 4.4) / 2 + 0.8, (19.35 - 16.15) * 1.0, 19.35)
    gable(t.turn((mid, 6.9 + 0.86), 0), half + 0.4, (pk - 16.15), pk)
    for a, b in ((-11.3, mid - half - 0.5), (mid + half + 0.5, 9.2)):
        F = t.front((a, 6.9 + 0.86), (b, 6.9 + 0.86), 16.2, 15.2, LINEN, seed=1); n = round((b - a) / 1.2)
        for i in range(n): carve(F, timber.lace, (b - a) * (i + 0.5) / n, 16.12, LINEN, ((b - a) / n / 1.2, 1.0, 1.15))
    # the glazed veranda before the middle, a balcony on it under a carved roof
    v0, v1, h, fl = 6.9, 9.3, 2.65, g + 0.55; T = t.turn((mid, 0)); q = T.small()
    for a, b, seed in (((-h, v1), (h, v1), 1), ((-h, v0), (-h, v1), 2), ((h, v1), (h, v0), 3)):
        F = T.front(a, b, g + 3.75, g - 0.8, YELLOW, part='boards', proud=0.0, yg=lambda s: g, foot=0.92, seed=20 + seed, lit=0.0); n = 4 if seed == 1 else 2; m = F.L / n
        for i in range(n):
            s = m * (i + 0.5); door = seed == 1 and i == 1
            if door: F.door(s, m - 0.22, fl, fl + 2.95, col=0x6f8a78, leaves=2, light=0.24, frame=LINEN, case=0.0, depth=0.08); continue
            o = F.cut(s, m - 0.2, fl + 0.85, fl + 2.95, depth=0.07); F.glaze(o, 0.07, None, True, False, y1=fl + 2.42); G = near(F); a0, a1 = o['s0'], o['s1']; n2 = 5
            for j in range(n2): F.pane(o, a0 + (a1 - a0) * j / n2, a0 + (a1 - a0) * (j + 1) / n2, fl + 2.42, fl + 2.95, 0.07, (0xd89a58, 0xc9685c, 0x9db36c, 0x7fa9b8, 0xe0b66a)[(j + i) % 5], 'lamp', True)
            G.bars(o, 0.07, 0.02, LINEN, [(a0 + (a1 - a0) * j / n2, 0.035) for j in range(1, n2)], [(fl + 0.85 + 0.52 * j, 0.035) for j in (1, 2)] + [(fl + 2.42, 0.06)], 0.06)
        near(F).box('rubble', 0, F.L, 0, 0.07, F.y0, g + 0.42, 0xa79f98, ''); F.box('paint', 0, F.L, 0, 0.1, g + 3.55, g + 3.78, LINEN, '')
        for i in range(n + 1): s = min(F.L - 0.08, max(0.08, m * i)); F.box('paint', s - 0.08, s + 0.08, 0, 0.06, g + 0.42, g + 3.55, LINEN, '')
        F.done(ends='', cap=False)
    y = g + 3.78; T.box('wood', -h - 0.12, h + 0.12, v0, v1 + 0.12, y, y + 0.12, 0x9b8873, ''); y += 0.12
    for i in range(4): T.box('stone', -1.95, -0.7, v1 + 0.34 * i, v1 + 0.34 * (i + 1), g - 0.4, fl - 0.14 * (i + 1) + 0.13, 0xb9b0a6, 'b')         # (its steps)
    def rail(a, b):
        l = math.dist(a, b); n = round(l / 0.24); p = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        for z, e in ((0.1, 0.07), (0.92, 0.09)): T.bar('paint', (*a, y + z), (*b, y + z), e, e, LINEN)
        F = T.front(a, b, y + 1, y, LINEN, seed=1) if (b[0] - a[0]) > 0.1 or b[1] > a[1] else T.front(a, b, y + 1, y, LINEN, seed=1); G = near(F)
        for i in range(n):                                         # (its boards sawn to a baluster's outline)
            s = l * (i + 0.5) / n; P = [(0.1, 0.13), (0.055, 0.3), (0.1, 0.5), (0.055, 0.7), (0.1, 0.9)]
            for (w0, y0), (w1, y1) in zip(P, P[1:]): [G.quad('paint', [(s - w0, o, y + y0), (s + w0, o, y + y0), (s + w1, o, y + y1), (s - w1, o, y + y1)], LINEN, tuple(o_ * c for c in G.dirs()[0])) for o, o_ in ((0.02, 1), (-0.02, -1))]
    E = (-h + 0.02, h - 0.02); rail((E[0], v1), (E[1], v1)); rail((E[0], v0), (E[0], v1)); rail((E[1], v1), (E[1], v0))
    for u in (*E, -0.85, 0.85):
        T.box('paint', u - 0.075, u + 0.075, v1 - 0.075, v1 + 0.075, y, y + 1.0, LINEN, 'b'); q.lathe('paint', u, v1, [(0.05, y + 1.0), (0.085, y + 1.08), (0.05, y + 1.16), (0.07, y + 1.5), (0.05, y + 1.95), (0.085, y + 2.02), (0.06, y + 2.1)], LINEN, 8)
        T.box('paint', u - 0.05, u + 0.05, v1 - 0.05, v1 + 0.05, y + 1.0, y + 2.3, LINEN, 'b')
    for u in E: T.box('paint', u - 0.05, u + 0.05, v0, v0 + 0.1, y, y + 2.3, LINEN, 'b')
    e, p = y + 2.3, y + 3.35; T.box('paint', -h - 0.05, h + 0.05, v1 - 0.06, v1 + 0.06, e - 0.14, e, LINEN, '')                 # (the balcony's own roof, low, its gable carved)
    for a in (-1, 1):
        T.face('paint', [(a * (h + 0.4), v0, e - 0.1), (a * (h + 0.4), v1 + 0.45, e - 0.1), (0, v1 + 0.45, p), (0, v0, p)], TIN, (a * 0.4, 0, 1)); T.face('wood', [(a * (h + 0.4), v0, e - 0.16), (a * (h + 0.4), v1 + 0.45, e - 0.16), (0, v1 + 0.45, p - 0.06), (0, v0, p - 0.06)], BROWN, (-a * 0.4, 0, -1))
        for u, v in ((a * (h - 0.05), v1), (a * 0.85, v1)):        # (sawn arches between its posts)
            for i in range(5):
                r0, r1 = math.pi / 2 * i / 5, math.pi / 2 * (i + 1) / 5; s = -a if abs(u) > 1 else a; c = lambda r: (u + s * (0.6 * (1 - math.cos(r))), v, e - 0.14 - 0.55 * (1 - math.sin(r)))
                p0, p1 = c(r0), c(r1); q.face('paint', [p0, p1, (p1[0], v, e - 0.14), (p0[0], v, e - 0.14)], LINEN, (0, 1, 0)); q.face('paint', [p0, p1, (p1[0], v - 0.03, e - 0.14), (p0[0], v - 0.03, e - 0.14)], dim(LINEN, 0.85), (0, -1, 0))
    gable(T.turn((0, v1 + 0.46), 0), h + 0.4, p - e + 0.1, p)
    for u, k in ((-1.7, 'coral'), (0.0, 'daisy'), (1.7, 'rose')): pot(T, u, v1 - 0.32, y, k, 0.17, int(u * 10) + 3, k=0.85)
    x, z = L.xz(T, -1.3, v1 + 0.8); L.pool(x, z, 2.8, 0xffcf94, 0.2)
    # the low wing at its end
    less = (g + 0.95, g + 2.3)
    u0, u1, v0, v1 = -14.4, -10.4, -3.7, 6.6; F = t.front((u0, v1), (u1, v1), [(0, 12.9), (4.0, 13.7)], g - 0.7, YELLOW, part='boards', proud=0.0, yg=lambda s: g, foot=0.92, seed=31, lit=0.0)
    F.win(2.0, 1.02, *less, panes=(2, 3), frame=LINEN, sill=None, lit=True, depth=0.09); carve(F, timber.sunburst, 2.0, less[0], LINEN, (1, 1, (less[1] - less[0]) / timber.H0)); near(F).box('rubble', 0, F.L, 0, 0.06, F.y0, g + 0.5, 0xa79f98, ''); F.done(ends='', cap=False)
    F = t.front((u0, v0), (u0, v1), 12.9, g - 0.7, YELLOW, part='boards', proud=0.0, yg=lambda s: g, foot=0.92, seed=32, lit=0.0)
    for i, s in enumerate((1.7, 5.1, 8.5)): F.win(s, 1.02, *less, panes=(2, 3), frame=LINEN, sill=None, lit=i == 1, depth=0.09); carve(F, timber.sunburst, s, less[0], LINEN, (1, 1, (less[1] - less[0]) / timber.H0))
    near(F).box('rubble', 0, F.L, 0, 0.06, F.y0, g + 0.5, 0xa79f98, ''); F.done(ends='', cap=False)
    t.face('boards', [(u0, v0, g - 0.7), (u1, v0, g - 0.7), (u1, v0, 13.7), (u0, v0, 12.9)], dim(YELLOW, 0.95), (0, -1, 0))
    t.face('paint', [(u0 - 0.4, v0 - 0.3, 12.9), (u0 - 0.4, v1 + 0.4, 12.9), (u1, v1 + 0.4, 13.8), (u1, v0 - 0.3, 13.8)], dim(TIN, 1.05), (-0.25, 0, 1)); t.box('paint', u0 - 0.42, u0 - 0.38, v0 - 0.3, v1 + 0.4, 12.7, 12.92, LINEN, '')
    t.face('paint', [(u0 - 0.4, v1 + 0.4, 12.72), (u1, v1 + 0.4, 13.62), (u1, v1 + 0.4, 13.8), (u0 - 0.4, v1 + 0.4, 12.9)], LINEN, (0, 1, 0))


# ---------------------------------------------------------------- the villa's fence, its gate, its garden
def fence(P, seed=1, wide=2.9):
    """An old slatted fence along points (x, z): square posts with caps, two rails, a close band of slats above and open ones below, on a foot of field stones."""
    q = random.Random(seed)
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); n = max(1, round(l / wide)); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); T = L.T(*a, d); F = T.small(); w = l / n; Y = [floor(*L.xz(T, w * i, 0)) for i in range(n + 1)]
        for i in range(n + 1):
            u, y, c = w * i, Y[i], dim(ASHY, q.uniform(0.92, 1.06)); T.box('wood', u - 0.1, u + 0.1, -0.1, 0.1, y - 0.3, y + 1.78, c, 'bt'); T.box('wood', u - 0.15, u + 0.15, -0.15, 0.15, y + 1.78, y + 1.86, dim(c, 1.1), ''); F.lathe('wood', u, 0, [(0.13, y + 1.86), (0.09, y + 1.94), (0.0, y + 1.97)], dim(c, 1.08), 4)
        for i in range(n):
            u0, u1, y0, y1 = w * i + 0.1, w * (i + 1) - 0.1, Y[i], Y[i + 1]; at = lambda u: y0 + (y1 - y0) * (u - u0) / (u1 - u0); m = max(2, round((u1 - u0) / 1.5))
            for j in range(m):
                e0, e1 = u0 - 0.1 + (u1 - u0 + 0.2) * j / m, u0 - 0.1 + (u1 - u0 + 0.2) * (j + 1) / m; k = min(at(e0), at(e1)); T.box('drystone', e0, e1, -0.17, 0.17, k - 0.4, k + 0.3 + 0.02 * ((i + j) % 3), dim(0xb9b0a8, q.uniform(0.93, 1.06)), 'b')
            for h, e in ((0.42, 0.09), (1.32, 0.08), (1.6, 0.09)): T.bar('wood', (u0, 0, y0 + h), (u1, 0, y1 + h), 0.07, e, dim(ASHY, 0.96))
            k = round((u1 - u0) / 0.125)
            for j in range(k):
                u = u0 + (u1 - u0) * (j + 0.5) / k; y = at(u); c = dim(ASHY, q.uniform(0.86, 1.14)); F.box('wood', u - 0.032, u + 0.032, 0.035, 0.06, y + 0.36, y + 1.62, c, 'bt')
            for j in range(k):                                     # (the upper band's in between)
                u = u0 + (u1 - u0) * j / k + 0.0; y = at(u); F.box('wood', u - 0.022, u + 0.022, -0.05, -0.03, y + 1.3, y + 1.62, dim(ASHY, 0.9), 'btwe')
        S.wall(a, b, top=max(Y) + 1.7, both=True)


def gate(a, b, col=BROWN):
    """A wooden gate between two carved posts, closed, a small roof over it and a lamp."""
    l = math.dist(a, b); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); T = L.T(*a, d); F = T.small(); y = floor(*L.xz(T, l / 2, 0))
    for u in (0.0, l): T.box('wood', u - 0.13, u + 0.13, -0.13, 0.13, y - 0.3, y + 2.6, col, 'b'); F.lathe('wood', u, 0.0, [(0.16, y + 1.2), (0.19, y + 1.26), (0.16, y + 1.32)], dim(col, 1.15), 8, cap=False)
    T.box('boards', 0.13, l - 0.13, -0.03, 0.03, y + 0.12, y + 1.62, dim(ASHY, 1.05), '')
    for h in (0.25, 0.85, 1.45): F.box('wood', 0.13, l - 0.13, 0.03, 0.06, y + h, y + h + 0.1, dim(ASHY, 0.85), '')
    F.box('wood', l / 2 - 0.02, l / 2 + 0.02, 0.03, 0.055, y + 0.12, y + 1.62, dim(ASHY, 0.7), '')
    G = T.front((0, 0.0), (l, 0.0), y + 3, y, ASHY, seed=1); carve(G, timber.lace, l / 2, y + 2.42, LINEN, ((l - 0.26) / 1.2, 1.0, 1.3))
    for s in (-1, 1): T.face('paint', [(-0.4, s * 0.55, y + 2.55), (l + 0.4, s * 0.55, y + 2.55), (l + 0.4, 0, y + 2.95), (-0.4, 0, y + 2.95)], TIN, (0, s * 0.6, 1)); T.face('wood', [(-0.4, s * 0.55, y + 2.5), (l + 0.4, s * 0.55, y + 2.5), (l + 0.4, 0, y + 2.9), (-0.4, 0, y + 2.9)], col, (0, -s * 0.6, -1))
    F.box('metal', l / 2 - 0.02, l / 2 + 0.02, -0.02, 0.02, y + 2.2, y + 2.6, 0x33363a, ''); hold(0.3); T.lathe('lamp', l / 2, 0, [(0.05, y + 1.93), (0.11, y + 2.0), (0.1, y + 2.18), (0.03, y + 2.24)], 0xffdca6, 8); hold(1.0);
    x, z = L.xz(T, l / 2, -0.4); L.pool(x, z, 2.2, 0xffcf94, 0.22); S.wall(a, b, top=y + 2.4, both=True)


def border(a, b, w, seed, kinds, off=0.75, step=0.52):
    """A bed of tall garden flowers along a line, two rows deep, to its left hand side by `off`."""
    q = random.Random(seed); l = math.dist(a, b); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); T = L.T(*a, d); hold(0.75)
    for i in range(int(l / step)):
        for j in range(2):
            u, v = step * (i + 0.5) + q.uniform(-0.12, 0.12), off + w * (j + 0.3) / 2 + q.uniform(-0.1, 0.1); x, z = L.xz(T, u, v)
            if q.random() < 0.12: continue
            sprigs(L.f, (*S.uv((x, z)), floor(x, z) + 0.2), (0.3, 0.3, 0.26), 12, (0x7d9d6b, 0x8fae76, 0x6b8a5c), 0.17, seed * 50 + i * 2 + j)
            posy(T, u, v, floor(x, z) + 0.28 + 0.12 * j, kinds[(i // 3 + j) % len(kinds)], 0.27, 8, seed * 70 + i * 2 + j, high=0.5, size=1.15, body=False, k=0.75, leaves=2)
    hold(1.0)


def garden():
    LANE = [(-1771.5, 797.6), (-1762.3, 815.1)], [(-1760.9, 817.8), (-1749.75, 839.25)]; STREET = [(-1748.4, 841.3), (-1747.5, 842.1), (-1745.0, 841.5), (-1733.2, 832.13)], [(-1731.05, 830.42), (-1715.8, 818.3), (-1730.4, 800.4)]
    for i, P in enumerate((*LANE, *STREET)): fence(P, i + 1)
    gate(LANE[0][1], LANE[1][0]); gate(LANE[1][1], STREET[0][0]); gate(STREET[0][-1], STREET[1][0])
    border((-1745.2, 840.6), (-1734.2, 831.9), 1.0, 1, ('lilac', 'peony', 'blush', 'daisy'), off=-1.75); border((-1730.0, 828.6), (-1717.6, 818.7), 1.0, 2, ('peony', 'aster', 'daisy', 'rose'), off=-1.7)
    border((-1760.0, 817.4), (-1750.4, 836.1), 1.0, 3, ('daisy', 'lilac', 'corn', 'blush'), off=-1.7)
    # a gravel path from the street's gate to the veranda's steps
    v = S.turn(L.k, (-1736.5, 813.5), -37.0, L.f); foot = L.xz(v, -1.1, 10.4); m = ((STREET[0][-1][0] + STREET[1][0][0]) / 2, (STREET[0][-1][1] + STREET[1][0][1]) / 2)
    drape(S, L.k, [(m[0] - 0.8, m[1] - 0.5), (m[0] + 0.7, m[1] - 1.5), L.xz(v, 0.0, 10.0), L.xz(v, 0.4, 9.4), L.xz(v, -2.6, 9.4), L.xz(v, -2.3, 10.4)], 0xcbbca4, 'grit', 1.8, 0.03, over=CITY.up)
    for x, z, d in ((*L.xz(v, 5.6, 10.6), 150), (*L.xz(v, -7.0, 11.0), 120)): bench(S, L.k, L.f, x, z, floor(x, z), d, 1.7)


# ---------------------------------------------------------------- the yard behind the red house: field stones, tables of a market, chestnuts
def yard():
    G = [(-1703.4, 834.0), (-1692.6, 826.6), (-1689.2, 832.6), (-1692.0, 841.2), (-1685.4, 851.6), (-1690.0, 857.4), (-1699.6, 858.6), (-1709.8, 853.2), (-1710.6, 851.9), (-1698.1, 842.4)]
    drape(S, L.k, G, 0xa89f98, 'cobbles', 2.2, 0.03, -36.8, G[0], over=CITY.up)
    for i, (x, z, d, kind) in enumerate(((-1693.6, 846.6, 52, True), (-1691.6, 850.4, 60, False), (-1700.2, 853.6, 150, True))):
        T = L.T(x, z, d); y = floor(x, z); F = T.small(); table(T, 0, 0, 2.6, 1.0, y, 40 + i, flowers=kind); c, e = (0xe9a99a, 0xa9cfc4, 0xe9d3a0)[i], LINEN
        for u in (-1.45, 1.45):
            for v in (-0.85, 0.85): T.box('wood', u - 0.04, u + 0.04, v - 0.04, v + 0.04, y - 0.1, y + (2.3 if v < 0 else 2.65), 0xb99a74, 'b')
        for j in range(8):
            a, b = -1.6 + 3.2 * j / 8, -1.6 + 3.2 * (j + 1) / 8; T.face('sheet', [(a, -1.2, y + 2.22), (b, -1.2, y + 2.22), (b, 1.0, y + 2.72), (a, 1.0, y + 2.72)], c if j % 2 else e, (0, -0.25, 1)); T.face('sheet', [(a, -1.2, y + 2.22), (b, -1.2, y + 2.22), (b, -1.2, y + 2.0), (a, -1.2, y + 2.0)], c if j % 2 else e, (0, -1, 0))
        F.box('wood', -1.45, 1.45, -0.02, 0.02, y + 2.25, y + 2.3, 0xb99a74, ''); hold(0.3); F.lathe('lamp', 0, -0.2, [(0.0, y + 2.0), (0.1, y + 2.06), (0.06, y + 2.18)], 0xffdca6, 7); hold(1.0); L.pool(x, z, 2.5, 0xffcf94, 0.2); L.solid(T, -1.4, 1.4, -0.6, 0.6, y + 1.4)
    for x, z, d in ((-1696.6, 838.4, 144), (-1705.2, 852.4, -36)): bench(S, L.k, L.f, x, z, floor(x, z), d, 1.8)


if __name__ == '__main__':
    red(); passage(); villa(); garden(); yard()
    hide(S, (-1709.0, 842.0), (-1720.7, 856.9), (-1737.0, 814.0))
    S.clear((-1718.6, 843.6), (-1704.0, 832.8), (-1696.6, 842.2), (-1711.0, 853.4)); S.clear((-1730.4, 852.4), (-1717.6, 843.4), (-1710.8, 860.8), (-1719.6, 867.4))
    S.clear((-1754.0, 819.0), (-1743.5, 830.6), (-1722.0, 814.4), (-1734.6, 800.6))
    L.done()
