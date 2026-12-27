"""Elva 35b on the corner of the little lane, where the green Kia stands (Martin, 27 Dec 2026: "make a revamp of the leva tn house in tartu, where the kia
stands. in blender, as mucch detail as possible. also make the rooms glow (can be looked in)"). Measured on the laser flight and the slanted air
photographs of 2024 and on street photographs of June 2026, none of which are in the repository; the rooms are made up (rooms.py).

    /path/to/python-with-bpy tools/tartu/blender/elva/elva35b.py [--samples 48] [--only maja]

Written in the street's frame of src/world/elva.js: s along Elva to the south-west (the lane's end is the greater s), v across it into the garden,
heights as on the map (Y takes the house's own 0 off). The kit's own frame looks at the front from the street, so its a is -s and its r is -v.
src/world/elva.js has what a car meets.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '..', 'rongu', 'blender')]
import homes                                                        # noqa: E402
from homes import S, At, Face, Ground, beam, casing, chimney, door, lap, marks, mix, plaster, post, quad, rnd, shade, shed, slope, spout, tube, turned, unit, upright, wall, win      # noqa: E402
from landmarks import letters, ring_band      # noqa: E402
from rooms import BRASS, OAK, PINE, WALNUT, Room      # noqa: E402
import terrass                                                      # noqa: E402

S.OUT = os.path.join(S.ROOT, 'public', 'data', 'tartu', 'bake')
homes.PIECES = homes.PIECES + ('pane', 'things')                     # (clear glass before a room; what stands in it)
O, D, N, C, BASE = (238.18, 4755.58), (-0.775, 0.632), (-0.632, -0.775), (229.0, 4745.0), 38.7
Y = lambda h: h - BASE


class Lawn(Ground):
    """The game's own ground in the street's frame, a metre apart (ground.json: world.heightAt, centimetres)."""
    def __init__(g): g.d, g.C, g.t, g.n, g.y0, g.name = json.load(open(os.path.join(HERE, 'ground.json'))), C, (1.0, 0.0), (0.0, 1.0), BASE, 'elva35b'

    def world(g, x, z):
        dx, dz, c = x - O[0], z - O[1], g.d['cm']; i, j = dx * D[0] + dz * D[1] - g.d['s0'], dx * N[0] + dz * N[1] - g.d['v0']
        a, b = max(0, min(len(c[0]) - 2, int(i))), max(0, min(len(c) - 2, int(j))); f, h = min(1, max(0, i - a)), min(1, max(0, j - b))
        return ((c[b][a] * (1 - f) + c[b][a + 1] * f) * (1 - h) + (c[b + 1][a] * (1 - f) + c[b + 1][a + 1] * f) * h) / 100


HOUSE = At(Lawn(), O, (-D[0], -D[1]), BASE)
SIDING, SIDINGO, TRIM, PLINTH, FRAME, CASE = 0xeeebe4, 0xd3cec4, 0xf4f1ea, 0x9b9791, 0x38302f, 0x46362f
SHEET, SHEETO, SOFFIT, BOARD, GUTTER, BRICK, TILE = 0x5f6a68, 0x4b5552, 0x8a6a5a, 0x73554a, 0x5c6066, 0x8c6a5c, 0xa0705f
SKIN, FOOT = lap(SIDING, SIDINGO, 'e35', 0.125, 0.045, 'render', 0.45, under=1.15), plaster(PLINTH, 0x7d7a75, 'e35f', 0.7, 0.2, step=2.0)
CLEAR = lambda i, j: ('pane', 0x9aa6b4, None)
LINE, FRONT, BACK = Y(39.45), 45.26, 45.2                            # (where the boards begin; the roof over the front and the back wall)
roof = lambda v: (46.2 - (14.6 - v) * 0.198 if v < 14.6 else 46.2 - (v - 14.6) * 0.2)      # (its height over the map, v metres in)


def foot(k, f): return min(k.ground(*f.at(f.len * i / 6, 0.15, 0)[:2]) for i in range(7)) - 0.3


def front(p, q):
    """The wall from p to q, each (s, v), left to right as seen from outside."""
    return Face((-p[0], -p[1]), (-q[0], -q[1]))


def walls(k, f, hi, holes=(), lo=None, line=LINE, d=0.0):
    g = foot(k, f); low = [h for h in holes if h[2] < line]
    wall(k, f, -0.02, f.len + 0.02, [(g, line, FOOT)], low, None, d + 0.03); f.quad(k, 'wall', [(-0.02, d + 0.03, line), (f.len + 0.02, d + 0.03, line), (f.len + 0.02, d, line + 0.015), (-0.02, d, line + 0.015)], shade(PLINTH, 1.08), (0, 0, 1))
    wall(k, f, 0, f.len, [(line, hi, SKIN)], [h for h in holes if h[3] > line], lo, d)


def corner(k, f, s, y0, y1, w=0.1): f.block(k, 'wall', s, s + w, 0, 0.032, y0, y1, TRIM, 0.006, flat=True)


def window(k, f, h, us, seed, ys=()):
    """Near-black leaves deep in dark boards, clear glass."""
    win(k, f, h, FRAME, CASE, 0.11, 0.12, us, ys, 0x4a3b34, seed, 0.0, 0.05, 0.06, CLEAR, rev=shade(CASE, 1.1), inner=shade(FRAME, 1.35))


# ------------------------------------------------------------------ the windows, (from, to) in s or v and heights on the map; walls and rooms read the same list
THREE = (0.36, 0.64)
FRONTS = {'up1': (-1.75, 0.3, 42.85, 44.3, THREE), 'up2': (3.15, 4.95, 42.95, 44.35, THREE), 'low': (3.15, 4.95, 40.2, 41.6, THREE)}
BAY = (-2.3, 0.7, 39.78, 41.5)
LANE = {'w1': (14.75, 16.7, 43.05, 44.5, THREE), 'w2': (10.85, 12.75, 43.1, 44.5, THREE), 'w3': (10.85, 12.7, 40.3, 41.7, THREE), 'bal': (20.6, 22.2, 42.75, 44.05, 2)}
BALDOOR = (18.75, 19.6, 41.98, 44.0)
EAST = {'u1': (11.0, 12.4, 43.05, 44.3, 2), 'u2': (15.0, 16.4, 43.05, 44.3, 2), 'd1': (11.0, 12.4, 40.35, 41.6, 2), 'd2': (15.0, 16.4, 40.35, 41.6, 2), 'd3': (17.6, 18.6, 40.6, 41.6, 1)}
BACKS = {'b1': (-5.7, -4.1, 43.0, 44.2, 2), 'b2': (-1.9, -0.9, 43.1, 44.2, 1), 'b3': (-5.7, -4.1, 40.35, 41.6, 2)}
GARDEN = (-2.0, -1.1, 39.42, 41.55)
WING = {'g1': (1.3, 3.9, 42.75, 44.0, THREE), 'g2': (1.2, 2.0, 40.6, 41.5, 1), 'g3': (3.2, 4.0, 40.6, 41.5, 1)}
PORCHWIN = (14.95, 16.25, 40.2, 41.65)
RX = lambda q: (q[0], q[1], Y(q[2]), Y(q[3]))                         # (a room's hole)


def house(k):
    top = lambda f: homes.top(lambda p: Y(roof(-f.at(p, 0, 0)[1])) - 0.12, *([abs(-14.6 - f.p[1])] if min(f.p[1], f.at(f.len, 0, 0)[1]) < -14.6 < max(f.p[1], f.at(f.len, 0, 0)[1]) else ()))
    # along Elva
    f = front((5.5, 9.85), (-7.2, 9.85)); at = lambda q: (5.5 - q[1], 5.5 - q[0], Y(q[2]), Y(q[3])); H = {n: at(q) for n, q in FRONTS.items()}; walls(k, f, Y(45.14), [*H.values(), at((-2.9, 1.15, 39.5, 42.1))])
    for n, h in H.items(): window(k, f, h, FRONTS[n][4], n)
    corner(k, f, 0, LINE, Y(45.12)); corner(k, f, f.len - 0.1, LINE, Y(45.12)); grille(k, f, 8.75, Y(41.54)); f.block(k, 'wall', f.len - 0.3, f.len - 0.12, 0, 0.1, Y(44.75), Y(44.98), 0xe9e6df, 0.012)
    # its end to the north east
    f = front((-7.2, 9.85), (-7.2, 19.6)); at = lambda q: (q[0] - 9.85, q[1] - 9.85, Y(q[2]), Y(q[3])); H = {n: at(q) for n, q in EAST.items()}; walls(k, f, Y(46.2), H.values(), top(f))
    for n, h in H.items(): window(k, f, h, EAST[n][4], n)
    corner(k, f, 0, LINE, Y(45.12)); corner(k, f, f.len - 0.1, LINE, Y(45.06)); grille(k, f, 4.4, Y(45.3), 0.32)
    # the garden side: the house, the wing's flank and its end
    f = front((-7.2, 19.6), (-0.3, 19.6)); at = lambda q: (q[0] + 7.2, q[1] + 7.2, Y(q[2]), Y(q[3])); H = {n: at(q) for n, q in BACKS.items()}; walls(k, f, Y(45.08), [*H.values(), at(GARDEN)])
    for n, h in H.items(): window(k, f, h, BACKS[n][4], n)
    corner(k, f, 0, LINE, Y(45.06)); d = at(GARDEN); door(k, f, d, 0x5a4038, CASE, 0.1, 0.1, 'gd', glass=None, style='panel', handle=1); f.rect(k, 'lit', d[0] + 0.2, d[1] - 0.2, d[2] + 1.15, d[3] - 0.22, -0.05, 0xe9c48f); casing(k, f, (d[0] + 0.2, d[1] - 0.2, d[2] + 1.15, d[3] - 0.22), 0.05, -0.06, -0.03, 0x5a4038)
    surround(k, f, d, 0.3); lantern_hook(k, f, 3.42, Y(41.35))
    lamp(k, f, d[1] + 0.55, Y(41.35))
    f = front((-0.3, 19.6), (-0.3, 23.5)); d = (0.55, 1.4, Y(39.42), Y(41.2)); walls(k, f, Y(45.1), [d], top(f)); corner(k, f, f.len - 0.1, LINE, Y(44.25))
    door(k, f, d, 0x3b3f48, None, 0.1, 0.16, 'fd2', style='plain', handle=1, frame=0x33292a); surround(k, f, d, 0.2)                 # (the low dark door in the wing's flank, the hose beside it)
    for i in range(3): tube(k, [f.at(2.25 + (0.2 - 0.02 * i) * math.cos(a), 0.05 + 0.035 * i, Y(40.75) + (0.2 - 0.02 * i) * math.sin(a)) for a in (math.pi * 2 * j / 14 for j in range(15))], 0.013, (0x3f86a0, 0x4b93ad, 0x3a7c95)[i], 5)
    f.block(k, 'trim', 2.19, 2.31, 0, 0.13, Y(40.9), Y(40.98), 0x35343a, 0.006)
    f = front((-0.3, 23.5), (5.5, 23.5)); at = lambda q: (q[0] + 0.3, q[1] + 0.3, Y(q[2]), Y(q[3])); H = {n: at(q) for n, q in WING.items()}; walls(k, f, Y(roof(23.5)) - 0.12, H.values())
    for n, h in H.items(): window(k, f, h, WING[n][4], n)
    corner(k, f, 0, LINE, Y(44.25)); corner(k, f, f.len - 0.1, LINE, Y(44.25))
    # the gable to the lane; what the porch and the garage stand before has no boards
    f = front((5.5, 23.5), (5.5, 9.85)); at = lambda q: (23.5 - q[1], 23.5 - q[0], Y(q[2]), Y(q[3])); H = {n: at(q) for n, q in LANE.items()}; cellar, bal = at((11.65, 12.2, 39.0, 39.27)), at(BALDOOR)
    walls(k, f, Y(46.2), [*H.values(), cellar, bal, at((14.1, 23.15, 38.0, 41.8))], top(f))
    for n, h in H.items(): window(k, f, h, LANE[n][4], n)
    slit(k, f, cellar); corner(k, f, f.len - 0.1, LINE, Y(45.12)); corner(k, f, 0, LINE, Y(44.25)); grille(k, f, 23.5 - 14.0, Y(45.4), 0.3)
    door(k, f, bal, 0xe9e2d4, CASE, 0.09, 0.1, 'bd', style='plain', handle=1); f.rect(k, 'pane', bal[0] + 0.14, bal[1] - 0.14, bal[2] + 0.7, bal[3] - 0.16, -0.045, 0x9aa6b4); f.rect(k, 'lit', bal[0] + 0.14, bal[1] - 0.14, bal[2] + 0.7, bal[3] - 0.16, -0.048, 0xf0cd9a)
    f.rect(k, 'wall', bal[0] - 0.9, 23.5 - 18.25, Y(42.0), Y(42.02), 0.02, 0xd9cfbd)
    lamp(k, f, 23.5 - 20.1, Y(43.75), 0xf5f1ea)


def surround(k, f, h, w):
    """Near-black brick round a garden door, standing out from the boards, each brick a shade of its own."""
    a, b, y0, y1 = h; DARK = 0x4a3835
    for s0, s1, p, q in ((a - w, a, y0, y1), (b, b + w, y0, y1), (a - w, b + w, y1, y1 + w)):
        f.block(k, 'brick', s0, s1, 0, 0.07, p, q, shade(DARK, 0.62), 0.004, flat=True); n, m = max(1, round((q - p) / 0.068)), max(1, round((s1 - s0) / 0.2)); u = (s1 - s0) / m
        for j in range(n):
            for i in range(m + 1):
                x0, x1 = max(s0, s0 + u * (i - 0.5 * (j % 2))), min(s1, s0 + u * (i + 1 - 0.5 * (j % 2)))
                if x1 - x0 > 0.03: f.rect(k, 'trim', x0 + 0.004, x1 - 0.004, p + (q - p) * j / n + 0.005, p + (q - p) * (j + 1) / n - 0.004, 0.073, shade(DARK, 0.8 + 0.5 * rnd('dbr', i, j, s0)))


def lantern_hook(k, f, s, y):
    """The wrought iron arm beside the window."""
    f.block(k, 'trim', s - 0.02, s + 0.02, 0, 0.012, y - 0.13, y + 0.1, 0x9a7a4c, 0.003); tube(k, [f.at(s, d, y + h) for h, d in ((-0.1, 0.02), (0.02, 0.06), (0.09, 0.14), (0.08, 0.22), (0.03, 0.24), (0.02, 0.2))], 0.008, 0x25242a, 5)


def grille(k, f, p, y, w=0.25):
    f.block(k, 'wall', p - w / 2, p + w / 2, 0, 0.035, y - w / 2, y + w / 2, 0xf6f4ef, 0.008); [f.rect(k, 'trim', p - w / 2 + 0.035, p + w / 2 - 0.035, y - w / 2 + 0.04 + 0.036 * i, y - w / 2 + 0.056 + 0.036 * i, 0.037, 0x8b8a88) for i in range(int((w - 0.06) / 0.036))]


def slit(k, f, h):
    """A cellar window in the plinth, a dim lamp behind it."""
    win(k, f, h, FRAME, None, deep=0.05, us=1, d=0.03, edge=0.035, pane=lambda i, j: ('lit', 0x9a7448, 0xc4935a)); f.block(k, 'wall', h[0] - 0.05, h[1] + 0.05, 0.0, 0.1, h[2] - 0.05, h[2], shade(PLINTH, 1.1), 0.008)


def lamp(k, f, s, y, col=0xe8e2d8):
    """A lantern on the wall, lit."""
    f.block(k, 'trim', s - 0.05, s + 0.05, 0, 0.04, y - 0.06, y + 0.1, col, 0.006); f.block(k, 'trim', s - 0.065, s + 0.065, 0.03, 0.19, y + 0.09, y + 0.11, col, 0.004); f.block(k, 'lit', s - 0.05, s + 0.05, 0.06, 0.17, y - 0.09, y + 0.09, 0xffe2ad, 0.012); f.block(k, 'trim', s - 0.06, s + 0.06, 0.05, 0.18, y - 0.115, y - 0.09, col, 0.004)


def bay(k):
    """The box that stands out to the garden with its wide window, under a lean-to of its own."""
    a, b, v = 1.35, -3.1, 9.3; f = front((a, v), (b, v)); h = (a - BAY[1], a - BAY[0], Y(BAY[2]), Y(BAY[3])); cell = (a - 0.0, a + 1.0, Y(38.74), Y(39.0)); hi = Y(42.3)
    walls(k, f, hi, [h, cell]); window(k, f, h, (0.383, 0.7), 'bay'); slit(k, f, cell); [corner(k, f, s, LINE, hi) for s in (0, f.len - 0.1)]
    for p, q in (((a, 9.85), (a, v)), ((b, v), (b, 9.85))): walls(k, front(p, q), hi)
    P = [(-1.6, -9.0, Y(42.26)), (3.5, -9.0, Y(42.26)), (3.5, -9.85, Y(42.52)), (-1.6, -9.85, Y(42.52))]; shed(k, P, 'folds', 0.05, BOARD, SOFFIT, 'bayr', GUTTER, (1, 1, 0, 1), col=SHEET, old=SHEETO, cols=0.2)
    for p, q in (((-1.55, -9.05), (3.45, -9.05)), ((-1.55, -9.85), (-1.55, -9.05)), ((3.45, -9.05), (3.45, -9.85))): beam(k, 'wood', (*p, Y(42.02)), (*q, Y(42.02)), 0.05, 0.2, BOARD)
    f2 = front((a, 9.05), (b, 9.05)); [f2.block(k, 'trim', 0.2 + 0.62 * i, 0.27 + 0.62 * i, -0.3, 0.03, Y(41.93), Y(42.03), shade(BOARD, 0.85), 0.006) for i in range(8)]


def roofs(k):
    e = lambda v: Y(roof(v)); kw = dict(col=SHEET, old=SHEETO, cols=0.24, amt=0.5, tone=0.06)
    shed(k, [(-6.1, -9.3, e(9.3)), (7.75, -9.3, e(9.3)), (7.75, -14.6, e(14.6)), (-6.1, -14.6, e(14.6))], 'folds', 0.1, BOARD, SOFFIT, 'e35r', GUTTER, (1, 1, 0, 1), **kw)
    shed(k, [(7.75, -20.1, e(20.1)), (0.8, -20.1, e(20.1)), (0.8, -14.6, e(14.6)), (7.75, -14.6, e(14.6))], 'folds', 0.1, BOARD, SOFFIT, 'e35s', GUTTER, (1, 0, 0, 1), **kw)
    shed(k, [(0.8, -24.0, e(24.0)), (-6.1, -24.0, e(24.0)), (-6.1, -14.6, e(14.6)), (0.8, -14.6, e(14.6))], 'folds', 0.1, BOARD, SOFFIT, 'e35t', GUTTER, (1, 1, 0, 0), **kw)
    quad(k, 'wall', [(0.8, -20.1, e(20.1) - 0.2), (0.8, -24.0, e(24.0) - 0.2), (0.8, -24.0, e(24.0) + 0.012), (0.8, -20.1, e(20.1) + 0.012)], BOARD, (1, 0, 0))
    for w in (-1, 1): quad(k, 'wall', [(-6.12, -14.6, e(14.6) + 0.055), (7.77, -14.6, e(14.6) + 0.055), (7.77, -14.6 + 0.2 * w, e(14.6) + 0.01), (-6.12, -14.6 + 0.2 * w, e(14.6) + 0.01)], shade(SHEET, 1.05 if w > 0 else 0.95), (0, w * 0.2, 1))
    for a, v0, v1, w in ((-6.1, 9.3, 14.6, -1), (-6.1, 14.6, 24.0, -1), (7.75, 9.3, 14.6, 1), (7.75, 14.6, 20.1, 1)):                    # (the boards at its gables, a tin strip on them)
        beam(k, 'wood', (a + 0.03 * w, -v0, e(v0) - 0.2), (a + 0.03 * w, -v1, e(v1) - 0.2), 0.04, 0.2, BOARD); beam(k, 'wall', (a - 0.02 * w, -v0, e(v0) + 0.012), (a - 0.02 * w, -v1, e(v1) + 0.012), 0.17, 0.02, shade(SHEET, 0.92))
    n = 26                                                            # (the soffit's boards show their joints)
    for v0, v1, a0, a1 in ((9.32, 9.83, -6.0, 7.7), (19.62, 20.08, 0.85, 7.7), (23.52, 23.98, -6.0, 0.75)):
        for i in range(1, 3): v = v0 + (v1 - v0) * i / 3; quad(k, 'trim', [(a0, -v - 0.008, e(v) - 0.104), (a1, -v - 0.008, e(v) - 0.104), (a1, -v + 0.008, e(v) - 0.104), (a0, -v + 0.008, e(v) - 0.104)], shade(SOFFIT, 0.55), (0, 0, -1))
    # chimneys, the flue, the aerial on its guyed mast
    chimney(k, -2.0, -14.25, 1.15, 0.55, e(14.6) - 0.3, Y(47.05), 0xe6e1d8, 0x5b5a5f, 'render', plate=True); chimney(k, 4.8, -12.3, 0.62, 0.55, e(12.3) - 0.2, Y(46.6), 0xe6e1d8, 0x5b5a5f, 'render', plate=True)
    for s, r in ((-2.0, -14.25), (4.8, -12.3)): w = 1.35 if s < 0 else 0.82; k.box('wall', s - w / 2, s + w / 2, r - 0.38, r + 0.38, e(-r) - 0.1, e(-r) + 0.1, shade(SHEET, 0.85))
    tube(k, [(-5.0, -14.3, e(14.4)), (-5.0, -14.3, Y(47.3))], 0.075, 0xb9bcc0, 10, 'wall'); turned(k, [(0.075, Y(47.3)), (0.16, Y(47.36)), (0.02, Y(47.47))], 10, 0xa9acb2, -5.0, -14.3, to='wall')
    m = (-5.4, -14.9); tube(k, [(*m, e(14.9)), (*m, Y(48.8))], 0.022, 0x9b9ea4, 6, 'wall'); [tube(k, [(*m, Y(47.9)), (m[0] + x, m[1] + z, e(-m[1] - z))], 0.004, 0x8a8d93, 3) for x, z in ((2.6, 2.2), (2.6, -2.4), (-0.5, 3.0))]
    for y, l, c in ((48.7, 0.62, 9), (48.2, 0.9, 5)):
        tube(k, [(m[0] - 0.1, m[1] + l, Y(y)), (m[0] + 0.05, m[1] - l * 0.6, Y(y))], 0.011, 0xb3b6bc, 5)
        for i in range(c): t = i / (c - 1); z = m[1] + l - 1.55 * l * t; w = 0.16 + 0.2 * t; tube(k, [(m[0] - w, z, Y(y)), (m[0] + w, z, Y(y))], 0.006, 0xb3b6bc, 4)
    # rain pipes, their gutters' ends
    for a, r, y1, w, o in ((6.55, -9.235, 45.12, (6.55, -9.79), (0, 1)), (-5.3, -9.235, 45.12, (-5.3, -9.79), (0, 1)), (7.0, -20.165, 45.06, (7.0, -19.66), (0, -1)), (-5.3, -24.065, 44.3, (-5.3, -23.56), (0, -1))): spout(k, a, r, Y(y1), k.ground(a, r) + 0.25, 0x6a6e74, w, o, 0.048)
    for i in range(9): a = -5.5 + 1.55 * i; [quad(k, 'trim', [(a, r - 0.03, y), (a + 0.04, r - 0.03, y), (a + 0.04, r + 0.03, y), (a, r + 0.03, y)], 0x9b9ea4, (0, 0, 1)) for r, y in ((-10.2, e(10.2) + 0.12),)]
    for y in (0.1, 0.22): tube(k, [(-5.8, -10.2, e(10.2) + y), (7.4, -10.2, e(10.2) + y)], 0.014, 0x6d7278, 5)                                                       # (the snow rail over the front)


# ------------------------------------------------------------------ the porch, the garage and the glazed balcony on them
def porch(k):
    f = front((7.6, 23.2), (7.6, 14.0)); at = lambda q: (23.2 - q[1], 23.2 - q[0], Y(q[2]), Y(q[3])); gate, w, arch = at((19.15, 21.8, 38.9, 41.0)), at(PORCHWIN), at((16.9, 17.75, 38.75, 41.475)); hi = Y(41.85)
    g = foot(k, f); wall(k, f, 0, 5.35, [(g, Y(39.0), FOOT), (Y(39.0), hi, SKIN)], [gate, arch]); wall(k, f, 5.35, f.len, [(g, LINE, FOOT), (LINE, hi, SKIN)], [w, arch])
    window(k, f, w, 2, 'pw'); [corner(k, f, s, Y(39.0), hi) for s in (0, f.len - 0.1)]
    herring(k, f, gate)
    # the arch in its brown brick, the wall over it cut to the curve
    c, r0, r1, sp = (arch[0] + arch[1]) / 2, 0.425, 0.575, Y(41.05); n = 12; A = [(c - r0 * math.cos(math.pi * i / n), sp + r0 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for p, q in zip(A, A[1:]): f.quad(k, 'render', [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 0, arch[3]), (p[0], 0, arch[3])], SIDING)
    ring_band(k, f, c, Y(38.8), sp, r0, r1, -0.06, 0.035, BRICK, 'brick', n, inner=True)
    for i in range(34):                                               # (its joints, and each brick a shade of its own)
        y = Y(38.86) + 0.0665 * i
        for a in (c - r1, c + r0): f.rect(k, 'trim', a + 0.004, a + r1 - r0 - 0.004, y + 0.006, y + 0.06, 0.038, shade(BRICK, 0.85 + 0.35 * rnd('br', i, a)))
    for i in range(17):
        t0, t1 = math.pi * (i + 0.07) / 17, math.pi * (i + 0.93) / 17; f.quad(k, 'trim', [(c - r * math.cos(t), 0.038, sp + r * math.sin(t)) for r, t in ((r0 + 0.005, t0), (r1 - 0.005, t0), (r1 - 0.005, t1), (r0 + 0.005, t1))], shade(BRICK, 0.85 + 0.35 * rnd('bra', i)))
    # the recess: boards, a tiled floor, the front door with its lit pane, a pot of flowers on the step
    x0, x1, s0, s1, y = -17.8, -16.85, -7.6, -6.45, Y(39.4); B = 0xd8c7a6
    for P, o in (([(s0, x0, y), (s1, x0, y), (s1, x0, Y(41.7)), (s0, x0, Y(41.7))], (0, 1, 0)), ([(s0, x1, y), (s1, x1, y), (s1, x1, Y(41.7)), (s0, x1, Y(41.7))], (0, -1, 0)), ([(s0, x0, Y(41.7)), (s1, x0, Y(41.7)), (s1, x1, Y(41.7)), (s0, x1, Y(41.7))], (0, 0, -1))): quad(k, 'wood', P, [shade(B, q) for q in (0.9, 0.8, 0.95, 1.05)], o)
    for i in range(1, 9): h = y + 0.25 * i; [quad(k, 'trim', [(s0, x + 0.004 * w_, h), (s1, x + 0.004 * w_, h), (s1, x + 0.004 * w_, h + 0.012), (s0, x + 0.004 * w_, h + 0.012)], shade(B, 0.6), (0, w_, 0)) for x, w_ in ((x0, 1), (x1, -1))]
    for i in range(6):
        for j in range(5): a, b = s0 + (s1 - s0) * i / 6, x0 + (x1 - x0) * j / 5; quad(k, 'trim' if (i + j) % 2 else 'wall', [(a + 0.004, b + 0.004, y), (a + 0.187, b + 0.004, y), (a + 0.187, b + 0.186, y), (a + 0.004, b + 0.186, y)], shade(TILE, 0.9 + 0.2 * rnd('ti', i, j)), (0, 0, 1))
    quad(k, 'wall', [(s0, x0, y - 0.004), (s1, x0, y - 0.004), (s1, x1, y - 0.004), (s0, x1, y - 0.004)], shade(TILE, 0.7), (0, 0, 1))
    d = front((6.45, 17.8), (6.45, 16.85)); door(k, d, (0.04, 0.91, y, Y(41.45)), 0x6d4a3c, 0x5a3b30, 0.05, 0.05, 'fd', style='panel'); d.rect(k, 'lit', 0.27, 0.69, y + 1.1, Y(41.25), 0.012, 0xffd79c); d.rect(k, 'wall', 0, 0.95, Y(41.45), Y(41.7), 0, B)
    for i in (1, 2): d.rect(k, 'trim', 0.27 + 0.14 * i - 0.01, 0.27 + 0.14 * i + 0.01, y + 1.1, Y(41.25), 0.018, 0x6d4a3c)
    k.box('lit', s0 + 0.5, s0 + 0.66, -17.4, -17.24, Y(41.6), Y(41.69), 0xffe2ad)
    for i in range(3): k.box('wall', s0 - 0.31 * (i + 1), s0 + 0.02, -17.95 - 0.02 * i, -16.7 + 0.02 * i, Y(38.4), y - 0.17 * i - 0.004 - (0.02 if i else 0), shade(TILE, 0.97 - 0.04 * i))
    turned(k, [(0.1, y), (0.15, y + 0.24), (0.13, y + 0.24), (0.001, y + 0.2)], 10, 0xb9735a, s0 + 0.18, -17.62, to='trim'); blooms(k, s0 + 0.18, -17.62, y + 0.27, 0.19, (0xe889a8, 0xf3b7c8, 0xd9668f))
    # its flanks and its hipped roof
    f2 = front((7.6, 14.0), (5.5, 14.0)); walls(k, f2, hi); corner(k, f2, 0, LINE, hi); f3 = front((5.5, 23.2), (7.6, 23.2)); wall(k, f3, 0, f3.len, [(foot(k, f3), Y(39.0), FOOT), (Y(39.0), hi, SKIN)], [(0.7, 1.4, Y(40.3), Y(41.0))]); win(k, f3, (0.7, 1.4, Y(40.3), Y(41.0)), FRAME, CASE, 0.08, seed='gw', pane=lambda i, j: ('lit', 0xb98a58, 0xd8a76c), sill=0x4a3b34); corner(k, f3, f3.len - 0.1, Y(39.0), hi)
    e, t, a = Y(41.84), Y(42.47), -8.0; kw = dict(col=0x80645a, old=0x68504a, cols=0.2, amt=0.6)
    slope(k, [(a, -18.02, e), (a, -13.55, e), (-5.5, -15.2, t), (-5.5, -16.4, t)], 'folds', (-0.25, 0, 1), 'ph0', **kw); slope(k, [(a, -13.55, e), (-5.5, -13.55, e), (-5.5, -15.2, t), (-5.5, -15.2, t)], 'folds', (0, 0.38, 1), 'ph1', **kw); slope(k, [(-5.5, -18.02, e), (a, -18.02, e), (-5.5, -16.4, t), (-5.5, -16.4, t)], 'folds', (0, -0.38, 1), 'ph2', **kw)
    for p, q in (((a, -13.55, e), (-5.5, -15.2, t)), ((a, -18.02, e), (-5.5, -16.4, t))): beam(k, 'wall', p, q, 0.13, 0.03, shade(0x80645a, 1.12))
    quad(k, 'wall', [(a, -18.02, e - 0.17), (-5.5, -18.02, e - 0.17), (-5.5, -13.55, e - 0.17), (a, -13.55, e - 0.17)], SOFFIT, (0, 0, -1))
    for p, q in (((a, -18.02), (a, -13.55)), ((a, -13.55), (-5.5, -13.55))): beam(k, 'wood', (*p, e - 0.2), (*q, e - 0.2), 0.045, 0.2, 0x85604f)
    homes.trough(k, (a - 0.065, -18.0, e - 0.03), (a - 0.065, -13.5, e - 0.03), GUTTER); spout(k, a - 0.065, -13.7, e, k.ground(-7.7, -13.9) + 0.25, 0x6a6e74, (-7.66, -13.93), (-1, 0), 0.045)


def herring(k, f, h):
    """The garage's two leaves of slanting boards: the left one's rise to the right, the right one's to the left."""
    a, b, y0, y1 = h; m = (a + b) / 2; homes.T.hollow(k, f, a, b, y0, y1, 0.0, 0.1, 0xd9d4ca); f.rect(k, 'wall', a, b, y0, y1, -0.1, 0x3c2a26); casing(k, f, h, 0.14, 0.0, 0.03, TRIM, foot=False)
    for p, q, w in ((a + 0.02, m - 0.008, 1), (m + 0.008, b - 0.02, -1)):
        l = q - p; n = round((y1 - y0 + l) / 0.115)
        for i in range(n):
            c0 = y0 - l + (y1 - y0 + l) * i / n; c1 = c0 + (y1 - y0 + l) / n - 0.012; P = [(0, c0), (l, c0 + l), (l, c1 + l), (0, c1)]
            for lim, sg in ((y0 + 0.02, 1), (y1 - 0.02, -1)):
                out = []
                for u, v in zip(P, P[1:] + P[:1]):
                    x, z = sg * (u[1] - lim), sg * (v[1] - lim)
                    if x >= 0: out.append(u)
                    if x * z < 0: t = x / (x - z); out.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                P = [u for j, u in enumerate(out) if not j or math.dist(u, out[j - 1]) > 1e-4]
                if len(P) < 3: break
            if len(P) > 2: k.parts['wood'].append(('quads', [[f.at(p + u if w > 0 else q - u, -0.07, y) for u, y in P]], shade(0x7f5043, 0.86 + 0.28 * rnd('hb', i, w)), f.out(0, 1, 0)))
        for s0, s1, u, v in ((p, p + 0.07, y0, y1), (q - 0.07, q, y0, y1), (p, q, y1 - 0.08, y1), (p, q, y0, y0 + 0.09)): f.block(k, 'wood', s0, s1, -0.08, -0.045, u + 0.01, v - 0.01, 0x74483c, 0.005)
        for y in (0.35, 1.7): f.block(k, 'trim', (p if w > 0 else q - 0.42), (p + 0.42 if w > 0 else q), -0.045, -0.03, y0 + y, y0 + y + 0.05, 0x3a3336, 0.004)
    f.block(k, 'trim', m + 0.05, m + 0.09, -0.045, 0.0, y0 + 0.95, y0 + 1.12, 0xa9a6a4, 0.005)


def blooms(k, s, r, y, w, cols, n=26):
    for i in range(n):
        t, q = 2.4 * i, w * math.sqrt((i + 0.5) / n); p = (s + q * math.cos(t), r + q * math.sin(t), y + 0.12 * (1 - (q / w) ** 2) + 0.05 * rnd('bl', i, s)); c = cols[i % len(cols)] if i % 3 else 0x6f9560; a = 0.045 + 0.02 * rnd(i, r)
        x = (math.cos(t), math.sin(t)); k.parts['trim'].append(('quads', [[(p[0] - x[1] * a, p[1] + x[0] * a, p[2]), (p[0] - x[0] * a, p[1] - x[1] * a, p[2] + a * 0.5), (p[0] + x[1] * a, p[1] - x[0] * a, p[2]), (p[0] + x[0] * a, p[1] + x[1] * a, p[2] - a * 0.6)]], shade(c, 0.9 + 0.25 * rnd(i, s)), (x[0] * 0.4, x[1] * 0.4, 1)))


def balcony(k):
    """The winter garden over the garage: clear panes between brown posts, a black trellis, yellowish sheets over them and as its roof."""
    v0, v1, fl = 18.2, 23.2, Y(42.0); POLY, POST, BAND = 0xfff3cf, 0x7a5a4c, 0x3f3d42
    top_ = lambda v: Y(44.55) - (v - 18.05) * 0.19
    k.box('wall', -7.72, -5.5, -v1 - 0.1, -v0 + 0.1, Y(41.85), fl, BAND)
    for i in range(14): a = -7.6 + 0.15 * i; quad(k, 'wood', [(a, -v1, fl + 0.006), (a + 0.14, -v1, fl + 0.006), (a + 0.14, -v0, fl + 0.006), (a, -v0, fl + 0.006)], shade(0xb08a66, 0.88 + 0.24 * rnd('bf', i)), (0, 0, 1))
    f = front((7.55, v1), (7.55, v0)); rail = Y(43.57); at = lambda p: v1 - p
    for p, w in ((0.05, 0.09), (1.65, 0.06), (at(19.95), 0.09), (f.len - 0.05, 0.09)): q = f.at(p, 0, 0); post(k, 'wood', q[0], q[1], fl, top_(at(p)) - 0.02, w, POST)
    for y, h in ((fl, 0.07), (rail, 0.07)): beam(k, 'wood', f.at(0, 0, y), f.at(f.len, 0, y), 0.07, h, POST)
    beam(k, 'wood', f.at(0, 0, top_(v1) - 0.1), f.at(f.len, 0, top_(v0) - 0.1), 0.07, 0.09, POST)
    f.quad(k, 'pane', [(0.05, 0.0, fl + 0.07), (f.len - 0.05, 0.0, fl + 0.07), (f.len - 0.05, 0.0, rail), (0.05, 0.0, rail)], 0x9aa6b4)
    sheet = lambda g, P, c=POLY: [g.quad(k, 'wall', [(a, d, y) for a, _, y in P], [shade(q, l) for q in (c if isinstance(c, list) else [c] * 4)], (0, o, 0)) for d, o, l in ((0.0, 1, 1), (-0.012, -1, 0.94))]
    sheet(f, [(0.05, 0.0, rail + 0.07), (f.len - 0.05, 0.0, rail + 0.07), (f.len - 0.05, 0.0, top_(v0) - 0.1), (0.05, 0.0, top_(v1) - 0.1)], [POLY, POLY, shade(POLY, 1.06), shade(POLY, 1.06)])
    h = 1.05                                                          # (the diamond trellis inside the panes)
    for w in (1, -1):
        n = round((f.len + h) / 0.2)
        for i in range(n):
            p0 = -h + (f.len + h) * i / n; a, b = max(0.08, p0), min(f.len - 0.08, p0 + h)
            if b - a > 0.05: Q = [(a, fl + 0.12 + (a - p0)), (b, fl + 0.12 + (b - p0))]; Q = Q if w > 0 else [(f.len - s, y) for s, y in Q]; tube(k, [f.at(s, -0.09, y) for s, y in Q], 0.008, 0x3a383e, 4)
    for v, w_, n_ in ((v0, 1, 2), (v1, -1, 2)):                        # (its ends: sheets by the porch, panes to the garden)
        g = front((7.55, v), (5.5, v)) if w_ > 0 else front((5.5, v), (7.55, v)); t = top_(v) - 0.1
        for i in range(3): p = 0.03 + (g.len - 0.06) * i / 2; q = g.at(p, 0, 0); post(k, 'wood', q[0], q[1], fl, t, 0.07, POST)
        beam(k, 'wood', g.at(0, 0, t), g.at(g.len, 0, t), 0.07, 0.09, POST); beam(k, 'wood', g.at(0, 0, fl), g.at(g.len, 0, fl), 0.06, 0.07, POST)
        if w_ > 0: sheet(g, [(0.05, 0, fl + 0.07), (g.len, 0, fl + 0.07), (g.len, 0, t), (0.05, 0, t)], [shade(POLY, 0.92), shade(POLY, 0.92), POLY, POLY])
        else: beam(k, 'wood', g.at(0, 0, fl + 1.0), g.at(g.len, 0, fl + 1.0), 0.06, 0.06, POST); g.quad(k, 'clear', [(0.05, 0, fl + 0.07), (g.len, 0, fl + 0.07), (g.len, 0, fl + 1.0), (0.05, 0, fl + 1.0)], POLY); g.rect(k, 'pane', 0.05, g.len, fl + 1.06, t, 0, 0x9aa6b4)
    P = [(-7.78, -18.05, top_(18.05)), (-5.5, -18.05, top_(18.05)), (-5.5, -23.35, top_(23.35)), (-7.78, -23.35, top_(23.35))]; quad(k, 'clear', P, POLY, (0, -0.19, 1))
    for i in range(7): v = 18.05 + 5.3 * i / 6; beam(k, 'wood', (-7.76, -v, top_(v) - 0.09), (-5.5, -v, top_(v) - 0.09), 0.05, 0.085, POST)
    for p, q in ((P[0], P[1]), (P[2], P[3]), (P[0], P[3])): beam(k, 'wall', (p[0], p[1], p[2] - 0.03), (q[0], q[1], q[2] - 0.03), 0.06, 0.06, BAND)
    # in it: a wicker chair, a little table, pots, planks against the end, a string of bulbs, a climber on the trellis
    s, r = -6.7, -21.3; [k.box('trim', s - 0.28, s + 0.28, r - 0.28, r + 0.28, fl + y, fl + y + h_, 0xb58d63) for y, h_ in ((0.32, 0.1),)]; k.box('trim', s - 0.28, s + 0.28, r - 0.3, r - 0.24, fl + 0.4, fl + 0.95, 0xa98058); [k.box('trim', s + a, s + a + 0.05, r - 0.28, r + 0.28, fl, fl + 0.62, 0xa98058) for a in (-0.3, 0.25)]
    turned(k, [(0.2, fl), (0.03, fl + 0.05), (0.03, fl + 0.55), (0.28, fl + 0.56), (0.28, fl + 0.59), (0.001, fl + 0.59)], 12, 0xd9cfbd, -6.75, -20.6, to='trim'); turned(k, [(0.05, fl + 0.59), (0.05, fl + 0.7), (0.02, fl + 0.74)], 8, 0xffd48a, -6.75, -20.6, to='lit')
    for i in range(6): a = -5.9 - 0.13 * i; beam(k, 'trim', (a, -22.95, fl), (a + 0.05, -23.1, fl + 1.5 + 0.12 * (i % 3)), 0.11, 0.0 + 0.03, shade(0xc4a079, 0.85 + 0.3 * rnd('pl', i)))
    for i, r in enumerate((-18.75, -19.35, -22.4)): turned(k, [(0.11, fl), (0.16, fl + 0.26), (0.13, fl + 0.26), (0.001, fl + 0.22)], 10, (0xb9735a, 0x8a9a9d, 0xd9cfbd)[i], -7.2, r, to='trim'); blooms(k, -7.2, r, fl + 0.32, 0.26, ((0xd9668f, 0xf3b7c8), (0xf0d27a, 0x8fb070), (0x8fb070, 0xa9c47e))[i], 40)
    for i in range(18):
        t = i / 17; v = v0 + 0.15 + (v1 - v0 - 0.3) * t; y = top_(v) - 0.2 - 0.09 * abs(math.sin(math.pi * 4 * t)); turned(k, [(0.008, y - 0.045), (0.026, y - 0.02), (0.008, y + 0.012)], 6, 0xffe0a0, -7.4, -v, to='lit')
        if i: tube(k, [(-7.4, -u, y_ + 0.01) for u, y_ in ((pv, py), (v, y))], 0.004, 0x35333a, 3)
        pv, py = v, y
    for i in range(150):
        p = f.len - 0.15 - 1.5 * rnd('cl', i) ** 1.6; y = fl + 0.05 + (1.55 - 0.75 * (f.len - p) / 1.7) * rnd('cm', i); q = f.at(p, -0.07 - 0.08 * rnd('cn', i), y); a = 0.05 + 0.03 * rnd('co', i); t = 6.28 * rnd('cp', i)
        for o in (1, -1): quad(k, 'trim', [(q[0], q[1] + a * math.cos(t + j * math.pi / 2), q[2] + a * math.sin(t + j * math.pi / 2)) for j in range(4)], mix(0x6b9358, 0x9dbb74, rnd('cq', i)), (-o, 0, 0))


# ------------------------------------------------------------------ the rooms
def ground_rooms(k):
    f0, c0 = Y(39.3), Y(41.86); o4 = (-7.2, 5.5, 9.85, 19.6)
    # the big room along Elva: a bay full of plants, a table under its lamp, the sofa, books to the ceiling
    R = Room(k, -3.0, 5.2, 10.15, 14.3, f0, c0, 0xecd9b4, [(3.3, 12.2, f0 + 1.75, 3.2), (-0.9, 11.9, f0 + 1.9, 3.0), (-2.4, 13.7, f0 + 1.35, 0.8), (4.8, 13.9, f0 + 1.3, 0.8)], holes={'front': [(-2.9, 1.15, f0, Y(41.8)), RX(FRONTS['low'])], 'lane': [RX(LANE['w3'])]}, outer=(-7.2, 5.5, 9.75, 19.6), paper=0.42, dado=0xe6dcc6, seed='r1')
    b = Room(k, -2.9, 1.15, 9.55, 10.15, f0, Y(41.8), 0xf1e6d3, R.lamps, holes={'front': [RX(BAY)]}, outer=(0, 0, 9.3, 0), skip=('back',), planks=False, seed='r1b'); b.curtains('front', RX(BAY), 0xf7f0e3, 0.2, True, 0.1)
    b.bx(-2.35, 0.75, 9.56, 9.82, Y(39.7), Y(39.75), 0xf6f1e8); [b.plant(s, 9.69, Y(39.75), h, p) for s, h, p in ((-1.9, 0.5, 0xc97f5f), (-0.95, 0.34, 0xe6ddcc), (-0.15, 0.62, 0x8a9a9d), (0.45, 0.4, 0xc97f5f))]; b.bx(-2.32, -2.08, 9.57, 9.8, Y(39.75), Y(39.99), 0xe3b84f)
    for h in ('low',): R.curtains('front', RX(FRONTS[h]), 0xf3e8d4, 0.24)
    R.curtains('lane', RX(LANE['w3']), 0xf3e8d4, 0.24); R.pendant(3.3, 12.2, f0 + 1.72, 0xe9b26a, 0.3); R.pendant(-0.9, 11.9, f0 + 1.82, 0xf3e2c0, 0.27)
    R.table(3.3, 12.2, 1.7, 0.95, chairs=3, cloth=0xd8b9a2); R.round(3.3, 12.2, [(0.05, f0 + 0.75), (0.09, f0 + 0.87), (0.05, f0 + 0.98)], 0x7f9aa8); R.plant(3.3, 12.2, f0 + 0.86, 0.3, 0x7f9aa8, 9, 0.05); [R.round(3.3 + a, 12.2 + c, [(0.001, f0 + 0.752), (0.1, f0 + 0.755), (0.12, f0 + 0.77)], 0xfaf6ee, 10) for a in (-0.55, 0.02, 0.6) for c in (-0.3, 0.3)]
    R.sofa('back', -1.9, 2.2, col=0x7f98a0); R.rug(-2.2, 0.6, 11.3, 13.3); R.table(-0.8, 12.35, 1.05, 0.55, 0.42, WALNUT); [R.bx(-1.1 + 0.05 * i, -0.85 + 0.05 * i, 12.25, 12.45, f0 + 0.42 + 0.03 * i, f0 + 0.45 + 0.03 * i, c) for i, c in enumerate((0xb4594f, 0x4f6f8f, 0xe0d5c0))]
    R.stand(-2.6, 13.85, f0, 1.45); R.shelf('back', 0.7, 1.7, 2.35, 7); R.stove('back', 2.75); R.shelf('back', 4.0, 1.1, 2.35, 7)
    R.picture('ne', 11.4, 1.6, 0.9, 0.62, 0); R.picture('ne', 12.7, 1.62, 0.5, 0.66, 3); R.picture('back', -0.8, 1.62, 1.1, 0.7, 1, BRASS); R.picture('front', 2.1, 1.62, 0.7, 0.9, 2); R.picture('lane', 13.4, 1.6, 0.6, 0.8, 3)
    f = R.put('front', 1.45); f(0, 1.4, 0, 0.55, 0, 0.72, 0x4b332c); f(0, 1.4, 0, 0.3, 0.72, 1.22, 0x55392f); f(0.05, 1.35, 0.28, 0.54, 0.72, 0.745, 0xf6f1e8); [f(0.09 + 0.086 * i, 0.13 + 0.086 * i, 0.28, 0.44, 0.745, 0.76, 0x2f2a2c) for i in range(14) if i % 7 not in (2, 6)]; f(0.4, 1.0, 0.3, 0.33, 0.85, 1.1, 0xf4ecda)      # (a piano)
    R.plant(4.75, 10.55, f0, 1.35, 0xe6ddcc, 20, 0.16); R.plant(-2.65, 10.6, f0, 1.1, 0xb9735a, 16, 0.15)
    # the kitchen at the other end
    q = [RX(EAST['d1'])]; R = Room(k, -6.9, -3.2, 10.15, 14.3, f0, c0, 0xe4e6d3, [(-4.9, 12.0, f0 + 1.9, 3.3), (-6.4, 12.2, f0 + 1.45, 0.6)], holes={'ne': q}, floor=0xc9b49a, seed='r2'); R.curtains('ne', q[0], 0xf6efe0, 0.2, valance=0.3)
    R.kitchen('ne', 10.2, 3.6, 0.42, 0.86, col=0xcfdccb, gap=((0.6, 2.4),)); R.pendant(-4.7, 12.1, f0 + 1.7, 0xc9694f, 0.24); R.table(-4.6, 12.1, 1.1, 0.8, chairs=2, cloth=0xb9cdb0); f = R.put('back', -6.6); f(0, 0.62, 0, 0.62, 0.03, 1.85, 0xe9ecee); f(0, 0.62, 0.62, 0.635, 0.68, 0.69, 0xb0b4b8); f(0.04, 0.07, 0.635, 0.67, 0.8, 1.2, 0xc4c8cc); R.shelf('back', -5.6, 0.95, 1.95, 6, 0.24, CREAMY, 0.35); R.picture('back', -4.1, 1.6, 0.45, 0.6, 2); R.plant(-6.75, 11.35, Y(40.34), 0.28, 0xc97f5f, 9, 0.07)
    # the study behind it, looking to the garden
    q, w = [RX(EAST['d2']), RX(EAST['d3'])], [RX(BACKS['b3'])]; R = Room(k, -6.9, -2.6, 14.45, 19.3, f0, c0, 0xc9d3c4, [(-4.6, 16.8, f0 + 1.9, 3.2), (-6.4, 17.1, f0 + 1.2, 0.6)], holes={'ne': q, 'back': w}, dado=0xefe9dc, seed='r3'); [R.curtains('ne', h, 0xefe3cc, 0.26) for h in q]; R.curtains('back', w[0], 0xefe3cc, 0.24)
    R.globe(-4.6, 16.8, 0.2); R.desk('back', -5.6); R.shelf('front', -6.6, 2.2, 2.35, 7); R.shelf('lane', 14.7, 1.9, 2.35, 7); R.sofa('lane', 17.0, 1.7, col=0xb58a6a, cush=(0xe6d9c1, 0x6d8a63)); R.picture('lane', 17.9, 1.62, 1.0, 0.7, 1); R.rug(-5.8, -3.6, 15.4, 18.2, (0x4f6f8f, 0xe3cfa8, 0xb0685c)); R.stand(-2.95, 19.0, f0, 1.4)
    # the hall by the garden door, the stairs going up in it
    R = Room(k, -2.3, 5.2, 14.45, 19.3, f0, c0, 0xefdcc0, [(0.5, 16.8, f0 + 2.0, 2.8), (3.6, 17.0, f0 + 2.0, 2.2)], floor=0xbfa184, planks=False, seed='r4')
    # the wing's end: a pantry with jars, the washing room
    q = [RX(WING['g2'])]; R = Room(k, 0.0, 2.5, 19.6, 23.2, f0, c0, 0xf0e2c8, [(1.3, 21.4, f0 + 2.0, 2.4)], holes={'back': q}, outer=(-0.3, 5.5, 0, 23.5), planks=False, seed='r5'); R.globe(1.3, 21.4, 0.15); R.curtains('back', q[0], 0xf6efe0, 0.2); R.shelf('front', 0.2, 2.1, 2.2, 6, 0.3, PINE, 0.25)
    q = [RX(WING['g3'])]; R = Room(k, 2.65, 5.2, 19.6, 23.2, f0, c0, 0xd3e0e2, [(3.9, 21.4, f0 + 2.0, 2.6)], holes={'back': q}, outer=(-0.3, 5.5, 0, 23.5), planks=False, seed='r6'); R.globe(3.9, 21.4, 0.15); R.curtains('back', q[0], 0xffffff, 0.2, valance=0.25); R.wardrobe('front', 2.9, 1.8, 2.1, 0.5, 0xf6f3ec)
    # the porch's own little room: coats on their hooks, a bench, rubber boots
    q = [RX(PORCHWIN)]; R = Room(k, 5.6, 7.3, 14.2, 16.7, Y(39.4), Y(41.72), 0xecd2a4, [(6.4, 15.4, Y(41.3), 2.0)], holes={'lane': q}, outer=(0, 7.6, 0, 0), planks=False, floor=0xb4745c, seed='r7'); R.globe(6.4, 15.4, 0.14); R.curtains('lane', q[0], 0xf6efe0, 0.18)
    f = R.put('ne', 14.4); f(0, 2.1, 0, 0.03, 1.55, 1.68, WALNUT); f(0, 2.1, 0, 0.24, 1.85, 1.88, WALNUT, under=True)
    for i, c in enumerate((0x4f6f8f, 0xc9694f, 0x6d8a63, 0xe0c27a, 0x55535a)): f(0.12 + 0.4 * i, 0.44 + 0.4 * i, 0.04, 0.2, 0.75, 1.6, c); f(0.2 + 0.4 * i, 0.36 + 0.4 * i, 0.05, 0.22, 1.89, 2.02, shade(c, 1.15))
    f(0, 2.1, 0, 0.35, 0.4, 0.45, OAK, under=True); [f(0.1 + 0.3 * i, 0.2 + 0.3 * i, 0.05, 0.3, 0, 0.32, c) for i, c in enumerate((0x4a6b52, 0x4a6b52, 0xc7a23f, 0x35333a, 0xb4594f, 0xb4594f))]


CREAMY = 0xf1e9da


def upper_rooms(k):
    f0, c0 = Y(42.12), Y(44.72)
    # the corner bedroom over the living room
    q, w = [RX(FRONTS['up2'])], [RX(LANE['w2'])]; R = Room(k, 1.2, 5.2, 10.15, 13.65, f0, c0, 0xe8c6b0, [(3.1, 11.8, f0 + 2.0, 3.2), (1.6, 13.2, f0 + 1.2, 0.7)], holes={'front': q, 'lane': w}, paper=0.3, seed='u1'); [R.curtains(n, h, 0xf6ecda, 0.24) for n, h in (('front', q[0]), ('lane', w[0]))]
    R.pendant(3.1, 11.8, f0 + 1.85, 0xf0dcb8, 0.27); R.wardrobe('ne', 10.3, 1.9, 2.15); R.bed('back', 2.6, 1.6, 2.0, OAK, 0xb06d62); R.stand(2.35, 13.4, f0 + 0.5, 0.32, 0.13); R.picture('back', 3.4, 1.65, 1.1, 0.65, 0); R.picture('back', 4.8, 1.6, 0.4, 0.55, 3); R.plant(4.9, 10.45, f0, 1.3, 0xc97f5f, 18, 0.15); R.shelf('back', 1.3, 0.85, 1.9, 6)
    # the child's room behind it, the one with the lane's other window
    w = [RX(LANE['w1'])]; R = Room(k, 1.2, 5.2, 13.8, 17.6, f0, c0, 0xb9d0dc, [(3.2, 15.6, f0 + 1.95, 3.2), (4.8, 17.3, f0 + 1.2, 0.6)], holes={'lane': w}, dado=0xf0ede4, seed='u2'); R.curtains('lane', w[0], 0xf0cf8a, 0.24); R.globe(3.2, 15.6, 0.22)
    R.shelf('front', 3.6, 1.4, 2.1, 6, col=0xf4efe4, full=0.75); R.bed('ne', 14.1, 0.95, 1.9, PINE, 0xe0b04f, 0x6f9ab4); R.wardrobe('ne', 15.6, 1.5, 2.1, 0.5, 0xf6f3ec); R.desk('back', 3.7); [R.picture('back', 2.0 + 0.62 * i, 1.65 + 0.12 * (i % 2), 0.42, 0.52, i + 1, 0xf4efe4) for i in range(3)]; R.picture('front', 2.6, 1.6, 0.9, 0.6, 2, 0xf4efe4)
    for i, c in enumerate((0xd9668f, 0xe0b04f, 0x6d9a83, 0x7f9ac0, 0xd9668f, 0xe0b04f, 0x6d9a83)): a = 14.6 + 0.32 * i; R.quad('things', [(4.95, a, c0 - 0.24), (4.95, a + 0.26, c0 - 0.24), (4.95, a + 0.13, c0 - 0.5)], c, (1, 0, 0)); R.quad('things', [(4.95, a, c0 - 0.24), (4.95, a + 0.26, c0 - 0.24), (4.95, a + 0.13, c0 - 0.5)], c, (-1, 0, 0))      # (flags on a string)
    # over the bay: the upstairs sitting room, its television on
    q = [RX(FRONTS['up1'])]; R = Room(k, -2.9, 1.05, 10.15, 13.9, f0, c0, 0xd9dcc0, [(-0.8, 12.0, f0 + 1.95, 3.1), (-2.5, 13.4, f0 + 1.35, 0.9)], holes={'front': q}, seed='u3'); R.curtains('front', q[0], 0xf4ead6, 0.24); R.pendant(-0.8, 12.0, f0 + 1.85, 0xd99a5a, 0.28); R.shelf('back', -1.2, 1.9, 2.3, 7); R.screen('ne', 11.4); R.sofa('lane', 10.5, 1.9, col=0xb8806a, cush=(0xe6d9c1, 0x7f9aa8)); R.stand(-2.5, 13.5, f0, 1.45); R.picture('back', -2.0, 1.65, 0.75, 0.55, 1); R.picture('lane', 13.1, 1.6, 0.6, 0.75, 0)
    # the end room over the kitchen
    q = [RX(EAST['u1'])]; R = Room(k, -6.9, -3.05, 10.15, 13.9, f0, c0, 0xe9d5a8, [(-5.0, 12.0, f0 + 2.0, 3.1)], holes={'ne': q}, paper=0.36, seed='u4'); R.curtains('ne', q[0], 0xf6efe0, 0.26); R.globe(-5.0, 12.0, 0.2); R.bed('lane', 11.0, 1.5, 2.0, WALNUT, 0x6f8fa0); R.wardrobe('back', -6.6, 1.9, 2.15, 0.55, 0xe0c9a4); R.picture('lane', 11.75, 1.65, 1.0, 0.6, 1); R.picture('front', -5.0, 1.6, 0.6, 0.8, 2)
    # a workroom at the garden, a sewing table by its window
    q, w = [RX(EAST['u2'])], [RX(BACKS['b1'])]; R = Room(k, -6.9, -2.6, 14.05, 19.3, f0, c0, 0xdcc3cc, [(-4.7, 16.7, f0 + 2.0, 3.3), (-5.6, 18.9, f0 + 1.2, 0.5)], holes={'ne': q, 'back': w}, seed='u5'); [R.curtains(n, h, 0xf6efe0, 0.24) for n, h in (('ne', q[0]), ('back', w[0]))]; R.pendant(-4.7, 16.7, f0 + 1.85, 0xf0dcb8, 0.27); R.desk('back', -5.6, 1.3, OAK); R.shelf('front', -6.5, 2.0, 2.25, 7, full=0.7); R.wardrobe('lane', 15.0, 2.3, 2.15); R.picture('lane', 18.2, 1.65, 0.8, 0.6, 0); R.plant(-6.6, 18.9, f0, 1.2, 0xe6ddcc, 16, 0.14)
    # the landing
    w = [RX(BACKS['b2'])]; R = Room(k, -2.45, 1.05, 14.05, 19.3, f0, c0, 0xf0dfc2, [(-0.8, 16.8, f0 + 2.0, 2.6)], holes={'back': w}, planks=False, seed='u6'); R.curtains('back', w[0], 0xf6efe0, 0.24); R.globe(-0.8, 16.8, 0.17); R.shelf('lane', 15.6, 1.6, 2.1, 6); R.picture('front', -0.9, 1.6, 0.9, 0.7, 1)
    # the wing's room under the low roof, its door onto the glazed balcony
    q, w = [RX(WING['g1'])], [RX(LANE['bal'])]; R = Room(k, 0.0, 5.2, 17.75, 23.2, f0, Y(44.15), 0xe0d2b0, [(2.6, 20.6, f0 + 1.75, 3.4), (0.4, 22.8, f0 + 1.3, 0.8)], holes={'back': q, 'lane': w}, outer=(-0.3, 5.5, 0, 23.5), seed='u7'); [R.curtains(n, h, 0xf3e8d4, 0.2) for n, h in (('back', q[0]), ('lane', w[0]))]; R.pendant(2.6, 20.6, f0 + 1.6, 0xe9b26a, 0.28); R.shelf('front', 0.4, 2.2, 1.95, 6); R.shelf('front', 2.75, 2.2, 1.95, 6); R.sofa('ne', 19.4, 2.1, col=0x8a9a78); R.stand(0.4, 22.8, f0, 1.4); R.table(3.4, 21.9, 1.3, 0.8, chairs=2); R.picture('ne', 20.4, 1.55, 1.1, 0.6, 0)


# ------------------------------------------------------------------ the white fence, its gates, the letter box, the signs
PALE, CAP = 0xefece6, 0xd9d6d0
ELVA = [(-10.6, 4.55), (9.0, 4.55), (10.1, 5.0), (10.75, 5.75), (11.05, 7.0), (11.05, 12.0), (10.95, 14.4), (10.77, 17.32)]
AFTER = [(10.68, 22.75), (10.6, 27.0), (10.4, 30.0), (10.1, 34.0)]
HEIGHTS = [(-10.6, 39.15), (-8.5, 39.21), (-5.5, 39.33), (-2.5, 39.43), (0.5, 39.54), (2, 39.64), (5, 39.71), (6.5, 39.83), (9.2, 39.95), (11, 40.02), (13, 40.05), (16, 40.05), (20, 40.05), (30, 40.1), (45, 40.15)]


def run(path, pitch=2.3):
    """Posts along a path: (s, v) each, a panel between two."""
    out = [path[0]]
    for a, b in zip(path, path[1:]): n = max(1, round(math.dist(a, b) / pitch)); out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def height(d):
    for (a, p), (b, q) in zip(HEIGHTS, HEIGHTS[1:]):
        if d <= b: return p + (q - p) * max(0, d - a) / (b - a)
    return HEIGHTS[-1][1]


def pale_post(k, p, top_, w=0.13):
    g = k.ground(-p[0], -p[1]); post(k, 'wood', -p[0], -p[1], g - 0.3, top_ + 0.07, w, PALE); k.box('trim', -p[0] - w / 2 - 0.02, -p[0] + w / 2 + 0.02, -p[1] - w / 2 - 0.02, -p[1] + w / 2 + 0.02, top_ + 0.07, top_ + 0.095, CAP)


def panel(k, a, b, y1, seed, board=0.095, gap=0.032, cap=True, foot_=0.07, frame=False, edge=(0.065, 0.065)):
    """Upright boards with gaps on two rails between the posts a and b, a level cap on them, its foot as the ground goes. The street sees the boards' face, which begins at b on its left. Three of the boards are pieces of their own ('lose0' ...), which come off when a car goes through it."""
    f = front(b, a); g0, g1 = k.ground(-b[0], -b[1]), k.ground(-a[0], -a[1]); n = max(1, round((f.len - sum(edge)) / (board + gap))); w = (f.len - sum(edge)) / n; L = lambda s: g0 + (g1 - g0) * s / f.len
    lose = {min(n - 1, int(n * (j + 0.2 + 0.6 * rnd(seed, 'l', j)) / 3)): f'lose{j}' for j in range(3)}
    for i in range(n):
        B, T = (lose[i],) * 2 if i in lose else ('board', 'trim'); p = edge[0] + w * i + gap / 2; q = p + w - gap; y0 = L((p + q) / 2) + foot_ - 0.02 * rnd(seed, i); c = shade(PALE, 0.94 + 0.09 * rnd(seed, i, 1)); t = y1 - (0.0 if cap else 0.01)
        f.quad(k, B, [(p, 0.02, y0), (q, 0.02, y0), (q, 0.02, t), (p, 0.02, t)], [shade(c, 0.86), shade(c, 0.86), c, c]); f.quad(k, B, [(p, 0.0, y0), (q, 0.0, y0), (q, 0.0, t), (p, 0.0, t)], shade(c, 0.88), (0, -1, 0))
        for s, o in ((p, -1), (q, 1)): f.quad(k, T, [(s, 0, y0), (s, 0.02, y0), (s, 0.02, t), (s, 0, t)], shade(c, 0.8), (o, 0, 0))
    for y in (y1 - 0.22, None): beam(k, 'wood', f.at(edge[0] - 0.005, -0.025, y if y else g0 + 0.24), f.at(f.len - edge[1] + 0.005, -0.025, y if y else g1 + 0.24), 0.045, 0.09, shade(PALE, 0.93), ends=False)
    if cap: beam(k, 'wood', f.at(edge[0] / 2, 0.005, y1), f.at(f.len - edge[1] / 2, 0.005, y1), 0.15, 0.032, CAP)
    if frame: [f.block(k, 'trim', s0, s1, 0.02, 0.035, L(s0) + 0.1, y1 - 0.02, shade(PALE, 0.96), 0.004) for s0, s1 in ((0.07, 0.15), (f.len - 0.15, f.len - 0.07))]
    return f


def fence():
    """The walk down Elva and round into the lane as far as the gates, a panel with the post it begins at each: (a, b, fn)."""
    P = run(ELVA); d = -10.6; out = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        y = Y(height(d + math.dist(a, b) / 2)); y0 = Y(height(d - 1.1)) if i else y; d += math.dist(a, b)
        def fn(k, i=i, a=a, b=b, y=y, y0=y0):
            pale_post(k, a, max(y, y0)); f = panel(k, a, b, y, ('fe', i))
            if a[0] < 7.6 <= b[0]: f.block(k, 'trim', f.len / 2 - 0.29, f.len / 2 + 0.29, 0.022, 0.034, y - 0.27, y - 0.1, 0xf7f6f2, 0.004); plate(k, f, 'Elva 35', f.len / 2, y - 0.23, 0.095, 0.4, 0x3c4a6e, 0.036)      # (the street's sign)
            if abs(b[1] - 17.32) < 0.01: oval(k, f, 0.28, Y(39.72)); letter_box(k, y)
        out.append((a, b, fn))
    return out


def oval(k, f, s, y):
    """The house's sign: an oval of dark wood, its name in white."""
    n = 20; R = lambda q, d: [(s + q * 0.18 * math.cos(2 * math.pi * i / n), d, y + q * 0.135 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    A, B = R(1, 0.055), R(1.0, 0.02); homes.S.poly(k, [f.at(*p) for p in A], 0x4b332c, f.out(0, 1, 0), 'wall'); [f.quad(k, 'wall', [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]], 0x3f2b26, (math.cos(2 * math.pi * i / n), 0, math.sin(2 * math.pi * i / n))) for i in range(n)]
    A, B = R(0.94, 0.057), R(0.88, 0.057); [f.quad(k, 'trim', [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]], 0xf1ede4) for i in range(n)]
    plate(k, f, 'ELVA', s, y + 0.025, 0.075, 0.2); plate(k, f, '35', s - 0.02, y - 0.085, 0.105, 0.12); plate(k, f, 'B', s + 0.075, y - 0.045, 0.055, 0.035)


def plate(k, f, text, s, y, size, width, col=0xf6f3ec, d=0.058):
    """Letters painted on a wall of any direction, their middle at s."""
    q = homes.S.Kit(); q.parts = {'trim': []}; letters(q, text, 0, 0, 0, size, col, 0.004, to='trim', width=width, middle=True)
    for kind, faces, c, o in q.parts['trim']: k.parts['trim'].append(('quads', [[f.at(s + u, d, y + h) for u, h, v in P] for P in ([(p[0], p[2], p[1]) for p in F] for F in faces)], c, f.out(0, 1, 0)))


def letter_box(k, y):
    b = (10.62, 16.75); k.box('wall', -b[0] + 0.06, -b[0] + 0.24, -b[1] - 0.2, -b[1] + 0.2, y - 0.42, y - 0.02, 0x3a383e); k.box('trim', -b[0] + 0.05, -b[0] + 0.25, -b[1] - 0.21, -b[1] + 0.21, y - 0.02, y + 0.005, 0x4a484e)      # (behind the fence)


def gates():
    """The little gate, and the car gate in two halves, which breaks in the middle."""
    a, g0, g1, e = (10.77, 17.32), (10.755, 18.61), (10.68, 22.75), 0.07; y = Y(40.02); c0, c1 = (g0[0] + e, g0[1] + 0.07), (g1[0] + e, g1[1] + 0.3); m = ((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2)
    def little(k):                                                       # (hinges on the corner's side)
        pale_post(k, a, y); f = panel(k, (a[0], a[1] + 0.03), (g0[0], g0[1] - 0.03), y, 'pg', 0.095, 0.02, True, 0.09, True)
        p = 0.18; f.block(k, 'trim', p - 0.025, p + 0.025, 0.02, 0.035, y - 0.62, y - 0.36, 0x55535a, 0.004); f.block(k, 'trim', p - 0.02, p + 0.12, 0.06, 0.08, y - 0.46, y - 0.435, 0x8b8a90, 0.004); f.block(k, 'trim', p - 0.012, p + 0.012, 0.03, 0.07, y - 0.46, y - 0.435, 0x8b8a90, 0.003)
        for h in (y - 0.25, y - 0.85): f.block(k, 'trim', f.len - 0.42, f.len - 0.05, 0.02, 0.03, h, h + 0.04, 0x6d6b70, 0.003)
    def near(k): pale_post(k, g0, y, 0.12); panel(k, c0, m, y, 'cg', 0.12, 0.012, True, 0.1, True, (0.0, 0.065))
    def far(k): panel(k, m, c1, y, 'ch', 0.12, 0.012, True, 0.1, True, (0.065, 0.0)); pale_post(k, g1, y, 0.14)
    return [(a, g0, little), (g0, m, near), (m, g1, far)]


def gate_rail(k):
    """The iron the car gate slides along, in the ground."""
    a, b = (10.825, 18.68), (10.75, 23.05); beam(k, 'wall', (-a[0], -a[1], k.ground(-a[0], -a[1]) - 0.02), (-b[0], -b[1], k.ground(-b[0], -b[1]) - 0.02), 0.06, 0.05, 0x7b7a7e)


def lane_panels():
    P = run(AFTER); out = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        def fn(k, i=i, a=a, b=b): y = Y(height(24 + i * 2.3)); panel(k, a, b, y, ('fl', i)); pale_post(k, b, y)
        out.append((a, b, fn))
    return out


def whole(k, fn):
    """A panel as the game wants it: its boards, what is nailed to them in one piece, the loose ones."""
    fn(k); k.parts['wood'] += k.parts['trim'] + k.parts['wall']; k.parts['trim'], k.parts['wall'] = [], []


def fence_units():
    out = []
    for i, (a, b, fn) in enumerate(fence() + gates() + lane_panels()):
        m = (-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2)
        name, ends, make, _ = unit(f'p{i}', HOUSE, lambda k, fn=fn: whole(k, fn), (*m, 1.0), (m[0] - 2, m[0] + 2, m[1] - 2, m[1] + 2), kinds=tuple(round(q, 3) for q in (*a, *b)))
        out.append((name, ends, make, ('wood', 'board', 'trim', 'wall', 'lose0', 'lose1', 'lose2')))
    return out


def sheds(k):
    # the slatted sheds by the lane at the garden's end
    for v0, v1, s0, s1, seed in ((28.0, 30.4, 7.6, 10.0, 'sa'), (31.0, 33.6, 7.1, 9.7, 'sb')):
        a0, a1, r0, r1 = -s1, -s0, -v1, -v0; g = min(k.ground(a, r) for a in (a0, a1) for r in (r0, r1)); t = g + 2.05
        for a in (a0, (a0 + a1) / 2, a1):
            for r in (r0, r1): post(k, 'wood', a, r, g - 0.2, t, 0.1, PALE)
        for F in marks.box4(a0, a1, r0, r1):
            for i in range(11): y = g + 0.15 + 0.17 * i; F.quad(k, 'wood', [(0, 0.03, y), (F.len, 0.03, y), (F.len, 0.03, y + 0.12), (0, 0.03, y + 0.12)], shade(PALE, 0.9 + 0.14 * rnd(seed, i))); F.quad(k, 'wood', [(0, 0.01, y), (F.len, 0.01, y), (F.len, 0.01, y + 0.12), (0, 0.01, y + 0.12)], shade(PALE, 0.7), (0, -1, 0))
        shed(k, [(a0 - 0.25, r1 + 0.2, t + 0.05), (a0 - 0.25, r0 - 0.2, t + 0.05), (a1 + 0.2, r0 - 0.2, t + 0.45), (a1 + 0.2, r1 + 0.2, t + 0.45)][::-1], 'eternit', 0.07, CAP, seed=seed, col=0x8b8784, old=0x6d6b66)
        for i in range(24): c = (a0 + 0.35 + 0.23 * (i % 8), g + 0.1 + 0.19 * (i // 8)); k.box('trim', c[0], c[0] + 0.2, r0 + 0.3, r0 + 0.7, c[1], c[1] + 0.17, shade(0xb98f6c, 0.8 + 0.4 * rnd(seed, i, 'w')))


# ------------------------------------------------------------------ the garden
def garden(k):
    g = k.ground
    # the children's house on stilts with its ladder, the swings hung beside it
    a, r = -3.4, -28.2; b = g(a, r); fl = b + 1.25; w, d = 1.0, 0.85; RED = 0xc2564a
    for x in (-w, w):
        for z in (-d, d): post(k, 'wood', a + x, r + z, b - 0.2, fl + 1.35, 0.1, PALE)
    for i in range(12): x = a - w - 0.05 + (2 * w + 0.1) * i / 12; k.box('wood', x, x + 0.165, r - d - 0.05, r + d + 0.65, fl - 0.05, fl, shade(0xb08a66, 0.88 + 0.24 * rnd('ph', i)))
    F = marks.box4(a - w, a + w, r - d, r + d); kid = upright(PALE, SIDINGO, 'kid', 0.12, 0.08)
    H = [(0.65, 1.3, fl, fl + 1.05)], [(0.5, 1.15, fl + 0.45, fl + 0.95)], [], [(0.5, 1.15, fl + 0.45, fl + 0.95)]
    for f, h in zip(F, H):
        wall(k, f, 0, f.len, [(fl, fl + 1.35, kid)], h); f.quad(k, 'board', [(0, -0.03, fl), (f.len, -0.03, fl), (f.len, -0.03, fl + 1.35), (0, -0.03, fl + 1.35)], 0xd9d4ca, (0, -1, 0)); [casing(k, f, q, 0.05, 0, 0.02, BOARD, foot=q[2] > fl + 0.1) for q in h]
    homes.gable(k, a - w, a + w, r - d, r + d, fl + 1.35, fl + 1.35, r, fl + 1.95, 'folds', over=0.18, eave=0.2, thick=0.04, trim=BOARD, verge=0.09, col=0x80645a, old=0x68504a, cols=0.2)
    for s in (0, 1): f = F[1 if s else 3]; f.quad(k, 'board', [(0, 0, fl + 1.33), (f.len, 0, fl + 1.33), (f.len / 2, 0, fl + 1.9)], PALE)
    y1 = r + d + 0.62
    for x in (a - w, a + w): post(k, 'wood', x, y1, b - 0.2, fl + 0.62, 0.08, PALE); beam(k, 'wood', (x, r + d, fl + 0.55), (x, y1, fl + 0.55), 0.06, 0.05, PALE)
    beam(k, 'wood', (a - 0.35, y1, fl + 0.55), (a + w, y1, fl + 0.55), 0.06, 0.05, PALE); [k.box('trim', a - 0.35 + 0.15 * i, a - 0.29 + 0.15 * i, y1 - 0.015, y1 + 0.015, fl, fl + 0.56, PALE) for i in range(10)]
    for x in (a - 0.92, a - 0.46): beam(k, 'wood', (x, y1 + 0.55, b), (x, y1 + 0.02, fl), 0.05, 0.08, 0xb08a66)
    for i in range(5): t = (i + 0.7) / 5.4; k.box('trim', a - 0.92, a - 0.46, y1 + 0.55 - 0.53 * t - 0.05, y1 + 0.55 - 0.53 * t + 0.05, b + 1.25 * t, b + 1.25 * t + 0.035, 0xb08a66)
    x0, x1, t = a + w, a + w + 2.6, b + 2.25; beam(k, 'wood', (x0, r, t), (x1, r, t), 0.1, 0.1, PALE); [tube(k, [(x1 - 0.05, r + z, b - 0.1), (x1 - 0.05, r, t + 0.05)], 0.045, PALE, 7, 'wood') for z in (-0.8, 0.8)]
    for c in (x0 + 0.75, x0 + 1.75):
        [tube(k, [(c + q, r, t), (c + q, r, b + 0.55)], 0.008, 0x8b8a90, 4) for q in (-0.2, 0.2)]; k.box('wall', c - 0.23, c + 0.23, r - 0.1, r + 0.1, b + 0.5, b + 0.55, RED)
    # sandbox, raised beds, a wood pile by the garage
    a, r = 2.2, -29.8; b = g(a, r); quad(k, 'wall', [(a - 0.8, r - 0.8, b + 0.12), (a + 0.8, r - 0.8, b + 0.12), (a + 0.8, r + 0.8, b + 0.12), (a - 0.8, r + 0.8, b + 0.12)], 0xdcc79c, (0, 0, 1)); [beam(k, 'wood', (a + p[0], r + p[1], b - 0.05), (a + q[0], r + q[1], b - 0.05), 0.14, 0.27, 0xb08a66) for p, q in (((-0.85, -0.85), (0.85, -0.85)), ((0.85, -0.85), (0.85, 0.85)), ((0.85, 0.85), (-0.85, 0.85)), ((-0.85, 0.85), (-0.85, -0.85)))]
    for c, s, z in ((RED, 0.3, 0.2), (0x5f9ab4, -0.35, -0.1), (0xe0b04f, 0.05, -0.45)): turned(k, [(0.07, b + 0.12), (0.1, b + 0.28), (0.001, b + 0.27)], 8, c, a + s, r + z, to='trim')
    for i, r in enumerate((-25.6, -27.2)): a = 4.6; b = g(a, r); k.box('wood', a - 1.1, a + 1.1, r - 0.45, r + 0.45, b - 0.1, b + 0.42, 0xa67f5f); k.box('wall', a - 1.04, a + 1.04, r - 0.39, r + 0.39, b + 0.3, b + 0.425, 0x5d4a40); [blooms(k, a - 0.8 + 0.4 * j, r, b + 0.45, 0.24, ((0x8fb070, 0xa9c47e), (0xe0b04f, 0x8fb070), (0xc2564a, 0x8fb070))[(i + j) % 3], 30) for j in range(5)]
    a, r = -6.3, -24.2; b = g(a, r); [k.box('trim', a - 0.8 + 0.18 * i, a - 0.63 + 0.18 * i, r - 0.3, r + 0.3, b + 0.17 * j, b + 0.16 + 0.17 * j, shade(0xb98f6c, 0.78 + 0.45 * rnd('wp', i, j))) for i in range(9) for j in range(4) if j < 3 or 1 < i < 7]


def bench(k):
    """The brown bench at the house's end."""
    g = k.ground; a, r = 7.55, -12.6; b = g(a, r); BR = 0x80645a; [k.box('wood', a - 0.2 + 0.14 * i, a - 0.08 + 0.14 * i, r - 0.85, r + 0.85, b + 0.43, b + 0.47, BR) for i in range(3)]; [k.box('wood', a - 0.27, a - 0.23, r - 0.85, r + 0.85, b + 0.58 + 0.15 * i, b + 0.7 + 0.15 * i, BR) for i in range(3)]; [k.box('wood', a - 0.27, a + 0.2, r + z - 0.03, r + z + 0.03, b, b + 0.43, shade(BR, 0.85)) for z in (-0.7, 0.7)]; [k.box('wood', a - 0.3, a - 0.24, r + z - 0.03, r + z + 0.03, b, b + 1.0, shade(BR, 0.85)) for z in (-0.7, 0.7)]


def flag(k):
    """The flagpole in the front garden, the flag up."""
    a, r = -7.4, -6.6; b = k.ground(a, r); t = b + 8.2; turned(k, [(0.16, b - 0.1), (0.16, b + 0.08), (0.055, b + 0.1), (0.03, t)], 9, 0xf1efea, a, r, to='wall'); turned(k, [(0.02, t), (0.06, t + 0.04), (0.06, t + 0.08), (0.001, t + 0.12)], 9, 0xd2b069, a, r, to='wall'); tube(k, [(a + 0.05, r, b + 1.2), (a + 0.045, r, t - 0.05)], 0.004, 0xd9d6d0, 3)
    n, w, h = 14, 1.65, 1.05
    for j, c in enumerate((0x4f86c6, 0x35333a, 0xf4f1ec)):
        for i in range(n):
            P = lambda u, y: (a + 0.06 + w * u * 0.93, r + 0.13 * math.sin(7.5 * u) * u ** 0.6, t - 0.15 - h * y - 0.16 * u * u); q = [P(i / n, (j + 1) / 3), P((i + 1) / n, (j + 1) / 3), P((i + 1) / n, j / 3), P(i / n, j / 3)]; s = math.cos(7.5 * (i + 0.5) / n)
            for o in (1, -1): quad(k, 'wall', q, shade(c, 1 + 0.12 * s * o), (-0.6 * s * o, o, 0))


def paving(k):
    """Grey pavers before the gates and from them to the garage and the steps, laid as the ground lies."""
    g = k.ground
    for s0, s1, v0, v1 in ((8.0, 9.3, 16.2, 22.6), (9.3, 10.55, 16.2, 22.6), (10.95, 12.0, 17.2, 22.9), (7.64, 8.0, 18.6, 22.3)):
        n, m = max(1, round((s1 - s0) / 0.4)), max(1, round((v1 - v0) / 0.4))
        for i in range(n):
            for j in range(m):
                a, b, c, d = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, v0 + (v1 - v0) * j / m, v0 + (v1 - v0) * (j + 1) / m; e = 0.008
                quad(k, 'stone', [(-x, -z, g(-x, -z) + 0.035) for x, z in ((a + e, c + e), (b - e, c + e), (b - e, d - e), (a + e, d - e))], shade(0xaaa5a2, 0.9 + 0.17 * rnd('pv', i, j, s0)), (0, 0, 1))
        for x0, x1, z0, z1 in ((s0, s1, v0, v0), (s1, s1, v0, v1), (s1, s0, v1, v1), (s0, s0, v1, v0)):
            for i in range(4): p, q = [(x0 + (x1 - x0) * t / 4, z0 + (z1 - z0) * t / 4) for t in (i, i + 1)]; quad(k, 'stone', [(-p[0], -p[1], g(-p[0], -p[1]) - 0.1), (-q[0], -q[1], g(-q[0], -q[1]) - 0.1), (-q[0], -q[1], g(-q[0], -q[1]) + 0.035), (-p[0], -p[1], g(-p[0], -p[1]) + 0.035)], 0x8f8b88, (-(x0 + x1 - s0 - s1), -(z0 + z1 - v0 - v1), 0))
        for j in range(m):                                              # (the bed under them, seen in the joints)
            c, d = v0 + (v1 - v0) * j / m, v0 + (v1 - v0) * (j + 1) / m
            quad(k, 'stone', [(-x, -z, g(-x, -z) + 0.022) for x, z in ((s0, c), (s1, c), (s1, d), (s0, d))], 0x7d7976, (0, 0, 1))


def together(*fns):
    def fn(k): [f(k) for f in fns]
    return fn


MID, SIZE = (0.9, -16.0, 3.6), (-9, 9, -26, -8)
UNITS = [unit('maja', HOUSE, together(house, bay), MID, SIZE), unit('katus', HOUSE, roofs, (0.9, -16.0, 6.5), SIZE), unit('esik', HOUSE, together(porch, balcony), (-6.6, -18.6, 2.5), (-10, -4, -25, -12)),
         unit('all', HOUSE, ground_rooms, (0.0, -16.0, 1.9), SIZE), unit('peal', HOUSE, upper_rooms, (0.0, -16.0, 4.7), SIZE),
         unit('pink', HOUSE, bench, (7.4, -12.6, 0.6), (4, 11, -16, -9)), unit('aed2', HOUSE, together(gate_rail, flag, paving), (-10.4, -13.6, 2.6), (-13, -7, -24, -4)), unit('aed3', HOUSE, together(sheds, garden), (-1.6, -26.4, 1.2), (-13, 10, -36, -11)), *terrass.UNITS(HOUSE)]

if __name__ == '__main__':
    S.main(UNITS, 'lm-elva35b')
    S.main(fence_units(), 'elva35bfence')                               # (a file of its own, a unit a panel: src/world/blenderfence.js lets a car go through them)
