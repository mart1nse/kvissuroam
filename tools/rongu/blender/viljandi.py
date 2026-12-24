"""Viljandi mnt in Rõngu, after Martin's street pictures (23 Dec 2026: "detaisl these parts, use of course blender as previously"): the pharmacy in
its brick house with the long board house behind the fire wall, the volunteer fire station, the yellow house on the corner, the instrument museum's
sign by the white fence, SAPA's yard. Measured on the laser flight and the slanted air photos (the fire station is newer than the flight: its size
off the map, its heights off three pictures at once). Set down as centre.py's:

    /path/to/python-with-bpy tools/rongu/blender/viljandi.py [--samples 48] [--only apteek]
"""
import math

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, split, unit             # noqa: E402
from places import box4                                           # noqa: E402
from street import poly                                           # noqa: E402
from centre import EESTI, HEAVY, SANS, flagpole, label, sheets    # noqa: E402
from pilli import clip2, head, lights, plate, reveal, roof        # noqa: E402

WAY = (-0.7976, -0.6032)
G, GP, GS = (Ground('viljandi', c, WAY, 28.0) for c in ((-8475.0, 14207.0), (-8565.0, 14180.0), (-8625.0, 14185.0)))        # (a file each: src/world/rongu/marks.js)
BRICK, BRICKO, EDGE, EDGEO, GREEN, DARK, SHEET, SHEETO = 0xbf8570, 0xa06f5c, 0xc6a382, 0xaa8768, 0x2f6350, 0x3a3940, 0x565b68, 0x4a4d59


def dart(k, f, s, y, w, h, d, col, way):
    """An arrow w long and h high, its middle at s, y: way 1 to the right, -1 to the left."""
    P = lambda a, b: (s + way * a * w, d, y + b * h); n = lambda pts: f.quad(k, 'lit', pts if way > 0 else pts[::-1], col)
    n([P(-0.5, -0.14), P(0.12, -0.14), P(0.12, 0.14), P(-0.5, 0.14)]); poly(k, [f.at(*P(*q)) for q in ((0.05, -0.5), (0.5, 0.0), (0.05, 0.5))], col, f.out(0, 1, 0), 'lit')


def disc(k, f, s, y, r, d, col, n=16, to='lit'): poly(k, [f.at(s + r * math.cos(2 * math.pi * i / n), d, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, f.out(0, 1, 0), to)


# ================================================================== the pharmacy, Viljandi mnt 2a
AP = At(G, (-8482.9, 14223.5), (-0.8183, -0.5748), 28.62)
HB = lambda s: 7.33 - 0.655 * abs(s - 5.65)                        # (its roof across the gable)
HL = lambda r: 7.95 - 0.89 * abs(r + 4.6)                          # (the board house's)


def surround(k, f, h, seed, foot, w=0.3, crown=0.42, key=True):
    """Yellow bricks round an opening: long and short blocks at its sides, a flat arch of bricks on edge over it."""
    a, b, y0, y1 = h; n = max(3, round((y1 - foot) / 0.3)); t = (y1 - foot) / n; c = lambda *x: shade(mix(EDGE, EDGEO, 0.75 * rnd(seed, *x)), 0.94 + 0.1 * rnd(seed, 'q', *x))
    for i in range(n):
        for j, e in ((0, a), (1, b)):
            g = w * (1.35 if i % 2 else 1.0); f.block(k, 'brick', *((e - g, e) if j == 0 else (e, e + g)), 0, 0.035, foot + t * i + 0.008, foot + t * (i + 1) - 0.008, c(i, j), 0.006, flat=True)
    m = 9; L, R0 = a - w * 0.9, b + w * 0.9
    for i in range(m):
        p, q = i / m, (i + 1) / m; lo = lambda x: a + (b - a) * x; hi = lambda x: L + (R0 - L) * x; tp = crown * (1.22 if key and i == m // 2 else 1.0)
        P = [(lo(p) + 0.006, 0.045, y1), (lo(q) - 0.006, 0.045, y1), (hi(q) - 0.006, 0.045, y1 + tp), (hi(p) + 0.006, 0.045, y1 + tp)]; f.quad(k, 'brick', P, c('t', i))
        f.quad(k, 'brick', [(P[3][0], 0, P[3][2]), (P[2][0], 0, P[2][2]), P[2], P[3]], shade(EDGE, 1.05), (0, 0, 1))
        for s, u, x in ((P[0], P[3], -1), (P[1], P[2], 1)): f.quad(k, 'brick', [(s[0], 0, s[2]), s, u, (u[0], 0, u[2])], shade(EDGEO, 0.85), (x, 0, 0))


def corner(k, f, a, b, y0, y1, seed):
    """A corner of yellow bricks, courses long and short by turns (its free edge at a)."""
    n = round((y1 - y0) / 0.31); t = (y1 - y0) / n
    for i in range(n): e = b if i % 2 else a + (b - a) * 0.66; f.block(k, 'brick', min(a, e), max(a, e), 0, 0.03, y0 + t * i + 0.008, y0 + t * (i + 1) - 0.008, shade(mix(EDGE, EDGEO, 0.7 * rnd(seed, i)), 0.95 + 0.08 * rnd(seed, i, 1)), 0.005, flat=True)


def tee(k, f, h, seed, frame=GREEN, deep=0.17, blind=True):
    """A window with one pane over two, a white blind behind the lower ones, a dark sill."""
    a, b, y0, y1 = h; r = 0.69; m = (a + b) / 2; sk = T.sky(seed)
    win(k, f, h, frame, None, deep=deep, us=1, ys=(r,), seed=seed, rev=shade(BRICK, 0.8), edge=0.085, bar=0.08, pane=lambda i, j: ('glass', 0xc7cdd0, 0xd8dad9) if j == 0 and blind else sk(i, j))
    T.bar_on(k, f, m - 0.035, m + 0.035, y0, y0 + (y1 - y0) * r, -deep, -deep + 0.05, frame); f.block(k, 'wall', a - 0.08, b + 0.08, -0.05, 0.09, y0 - 0.06, y0, 0x4b4a50, 0.01)


def skylight(k, s, r, slope, w=0.78, h=1.18, y=None):
    """A roof window: s, r its middle, slope how much the roof climbs a metre of s."""
    l = math.hypot(1, slope); u, n = (1 / l, 0, slope / l), (-slope / l, 0, 1 / l); y = HB(s) if y is None else y
    P = lambda i, j, e: (s + u[0] * i + n[0] * e, r + j, y + u[2] * i + n[2] * e); c = [(-h / 2, -w / 2), (h / 2, -w / 2), (h / 2, w / 2), (-h / 2, w / 2)]
    quad(k, 'wall', [P(i, j, 0.09) for i, j in c], 0x3f3e45, n); quad(k, 'glass', [P(i * 0.86, j * 0.84, 0.1) for i, j in c], [0x8ea3b8, 0x7c92aa, 0x8297ad, 0x98abbe], n)
    for a, b in zip(c, c[1:] + c[:1]): quad(k, 'trim', [P(*a, 0), P(*b, 0), P(*b, 0.09), P(*a, 0.09)], 0x33323a, tuple(u[i] * (a[0] + b[0]) + (a[1] + b[1] if i == 1 else 0) for i in range(3)))


def apteek(k):
    f, right, back, left = box4(1.0, 10.6, -11.8, 0.3); F = lambda a, b, y0, y1: (a - 1, b - 1, y0, y1); lay = plaster(BRICK, BRICKO, 'ap', 0.8, 0.5, 'brick', 1.2)
    W1, D, W2, A = F(2.2, 3.5, 0.57, 2.94), F(5.25, 6.7, 0.0, 2.55), F(8.1, 9.55, 0.57, 2.94), F(5.2, 6.1, 4.05, 5.62)
    lo = AP.ground(3, 0.4) - 0.3; tp = top(lambda s: HB(s + 1) - 0.14, 4.65); wall(k, f, 0, 9.6, [(lo, 1.4, lay), (1.4, 3.1, lay), (3.1, 7.3, lay)], [W1, D, W2, A], tp)
    f.block(k, 'wall', 0, 9.6, 0, 0.03, lo, 0.16, 0x8f857f, 0.01)
    for i, h in enumerate((W1, W2)): tee(k, f, h, ('apw', i)); surround(k, f, h, ('aps', i), 0.62)
    surround(k, f, D, 'apd', 0.16, 0.32, 0.44, key=False); corner(k, f, 0.0, 0.58, 0.16, 4.0, 'apc'); corner(k, f, 9.6, 9.05, 0.16, 3.9, 'apc2')
    # the attic's arched light between its yellow bricks
    c, half, sp, rise = 4.65, 0.45, 5.14, 0.48; reveal(k, f, c, 4.05, half, sp, rise, 0.04, -0.17, EDGE)
    lights(k, f, c, 4.05, half, sp, rise, -0.17, (-1, 0, 1), [4.05, 4.6, 5.14], GREEN, 'apa', bar=0.04, edge=0.06); f.block(k, 'wall', c - 0.55, c + 0.55, -0.05, 0.1, 3.99, 4.05, 0x4b4a50, 0.01)
    plate(k, f, [[(c - 0.76, 4.05, sp), (c - half, 4.05, sp)], [(c + half, 4.05, sp), (c + 0.76, 4.05, sp)], *head(c, half, sp, rise, [(0.0, 0.3, 5.94, 5.9), (0.3, half + 0.1, 5.9, 5.66), (half + 0.1, 0.76, 5.66, sp + 0.12)])], 0, 0.04, EDGE, 'brick')
    for i in range(7):                                                                    # (the joints between its bricks)
        a = math.pi * (0.06 + 0.88 * i / 6); p, q = (c + half * math.cos(a), sp + rise * math.sin(a)), (c + 0.74 * math.cos(a), sp + 0.76 * math.sin(a)); w = 0.008; nx, ny = -math.sin(a) * w, math.cos(a) * w
        f.quad(k, 'trim', [(p[0] - nx, 0.043, p[1] - ny), (p[0] + nx, 0.043, p[1] + ny), (q[0] + nx, 0.043, q[1] + ny), (q[0] - nx, 0.043, q[1] - ny)], shade(EDGEO, 0.7))
    # its door: two shutter leaves of green planks folded out, the glazed one behind them, its lamp, notices, letter box, bin
    door(k, f, D, GREEN, None, deep=0.24, seed='apdoor', leaves=2, style='plain', glass=(0.14, 0.86, 0.42, 0.93), to='wall', frame=shade(BRICK, 0.8)); f.block(k, 'stone', D[0] - 0.1, D[1] + 0.1, 0, 0.55, lo, 0.02, 0x9f9791, 0.01)
    for a, b, w in ((4.86, 5.25, -1), (6.7, 7.12, 1)):
        p, q = ((a, 0.3 + 0.62), (b, 0.32)) if w < 0 else ((a, 0.32), (b, 0.3 + 0.62))
        for g, o in ((Face(p, q), 0), (Face(q, p), 1)):
            upright(GREEN, shade(GREEN, 0.85), ('leaf', a, o), 0.12, 0.12, 'board', 0.5)(k, g, 0, g.len, 0.05, 2.5, [], None, 0.02)
            for y in (0.35, 1.25, 2.15): g.block(k, 'board', 0.02, g.len - 0.02, 0.02, 0.045, y, y + 0.11, shade(GREEN, 1.08), 0.004)
    f.block(k, 'trim', 4.9, 5.06, 0, 0.16, 2.66, 2.7, 0x2f2e34); k.box('lit', 5.92, 6.04, 0.42, 0.52, 2.62, 2.72, 0xffe9c4)
    f.block(k, 'lit', 4.02, 5.1, 0.03, 0.12, 3.18, 3.64, 0xeeeeec, 0.008); f.block(k, 'lit', 5.1, 6.0, 0.03, 0.12, 3.18, 3.64, 0x67ad4e, 0.008)
    label(k, f, 'BENU', 4.1, 3.31, 0.2, 0x2b4a96, 0.121, 0.006, HEAVY, 0.62); label(k, f, 'Apteek', 5.17, 3.31, 0.2, 0xf4f4f2, 0.121, 0.006, SANS, 0.74)
    for a, b, y0, y1 in ((4.8, 5.02, 3.38, 3.45), (4.875, 4.945, 3.305, 3.525)): f.rect(k, 'lit', a, b, y0, y1, 0.124, 0x3f9a46)
    f.block(k, 'wall', 6.42, 6.78, 0.0, 0.16, 0.6, 1.02, 0x355f4c, 0.012); f.block(k, 'trim', 6.45, 6.75, 0.16, 0.165, 0.9, 0.93, 0x1f3a30, 0.0); f.block(k, 'wall', 6.2, 6.38, 0, 0.08, 3.22, 3.42, 0xdedcd8, 0.01)
    for s, y, w, h, col in ((0.42, 1.98, 0.42, 0.2, 0xd9c7c4), (0.42, 1.62, 0.42, 0.26, 0x4f9a73), (3.72, 1.72, 0.22, 0.3, 0xe6e4df)): f.block(k, 'wall', s - w / 2, s + w / 2, 0.03, 0.045, y - h / 2, y + h / 2, col, 0.003); [f.rect(k, 'trim', s - w * 0.38, s + w * 0.3, y - h * 0.3 + h * 0.22 * i, y - h * 0.3 + h * 0.22 * i + 0.02, 0.047, shade(col, 0.6)) for i in range(3)]
    g0 = AP.ground(4.35, 0.8); k.box('wall', 4.06, 4.62, 0.5, 1.06, g0 + 0.07, g0 + 0.95, 0x3f6a52); k.box('wall', 4.03, 4.65, 0.47, 1.12, g0 + 0.95, g0 + 1.03, 0x36594a); k.box('trim', 4.08, 4.6, 1.06, 1.09, g0 + 0.6, g0 + 0.72, 0xd8d8d4)
    # its sides and the back, yellow at the corners; the narrow window to the yard, the meter's cabinet
    g = AP.ground(0.4, -6) - 0.35; H = [(4.4, 5.05, 0.9, 2.9)]; wall(k, left, 0, 12.1, [(g, 1.6, lay), (1.6, 4.14, lay)], H); surround(k, left, H[0], 'apn', 0.95, 0.24, 0.34); win(k, left, H[0], GREEN, None, deep=0.16, us=1, ys=(0.3, 0.68), seed='apn', rev=shade(BRICK, 0.8), sill=0x4b4a50)
    corner(k, left, 12.1, 11.5, 0.16, 4.0, 'apc3'); corner(k, left, 0, 0.6, 0.0, 4.0, 'apc4'); left.block(k, 'wall', 0, 12.1, 0, 0.03, g, 0.1, 0x8f857f, 0.01)
    left.block(k, 'wall', 10.3, 10.85, 0.02, 0.28, 0.1, 1.25, 0xb9babb, 0.01); left.block(k, 'trim', 10.55, 10.62, 0.02, 0.09, g, 0.1, 0xd9b548, 0.004); left.block(k, 'trim', 10.9, 10.96, 0.02, 0.08, 0.2, 1.7, 0xd9b548, 0.004)
    gb = min(AP.ground(s, -13) for s in (1, 6, 10)) - 0.4; B = [(1.2, 2.4, 0.7, 2.1), (4.3, 5.3, 0.2, 2.3), (7.1, 8.3, 0.7, 2.1), (4.2, 5.6, 3.2, 5.2)]
    wall(k, back, 0, 9.6, [(gb, 1.6, lay), (1.6, 3.6, lay), (3.6, 7.3, lay)], B, top(lambda s: HB(10.6 - s) - 0.14, 4.95)); [win(k, back, h, GREEN, None, deep=0.14, us=2, ys=(0.7,), seed=('apb', i), rev=shade(BRICK, 0.8), sill=0x4b4a50) for i, h in enumerate(B) if i in (0, 2)]
    door(k, back, B[1], GREEN, None, deep=0.14, seed='apbd', style='plain', glass=(0.18, 0.82, 0.4, 0.9)); win(k, back, B[3], GREEN, None, deep=0.14, us=2, ys=(0.4,), seed='apbt', rev=shade(BRICK, 0.8)); corner(k, back, 9.6, 9.0, 0.0, 3.9, 'apc5'); corner(k, back, 0, 0.6, 0.0, 3.9, 'apc6')
    wall(k, right, 9.6, 12.1, [(gb, 4.1, lay)], [])
    # the terrace over the yard on its posts, a stair winding up to it
    k.box('wall', 3.0, 9.0, -14.4, -11.8, 2.62, 2.8, 0xb9b4ae); [k.box('wall', s - 0.07, s + 0.07, -14.3, -14.16, AP.ground(s, -14.2) - 0.3, 2.62, 0x5c6a62) for s in (3.2, 6.0, 8.8)]
    glassrail(k, [(9.0, -11.85), (9.0, -14.35), (3.0, -14.35)], 2.8, 1.02, 0x4d5a54, 0x9db0ac, 1.2); g1 = AP.ground(2.2, -13.1); m = 14
    tube(k, [(2.2, -13.1, g1), (2.2, -13.1, 3.85)], 0.06, 0x4d5a54, 7)
    for i in range(m):
        a = 0.25 - 2 * math.pi * 0.86 * (m - 1 - i) / m; y = g1 + (2.8 - g1) * (i + 1) / m; e = 0.24; P = [(2.2 + r * math.cos(a + w), -13.1 + r * math.sin(a + w), y) for r, w in ((0.06, 0), (0.95, -e), (0.95, e))]; quad(k, 'wall', P, 0x6a7770, (0, 0, 1)); quad(k, 'wall', [(p[0], p[1], p[2] - 0.04) for p in P], 0x4a544e, (0, 0, -1))
        b = a + e; tube(k, [(2.2 + 0.93 * math.cos(b), -13.1 + 0.93 * math.sin(b), y), (2.2 + 0.93 * math.cos(b), -13.1 + 0.93 * math.sin(b), y + 1.0)], 0.014, 0x4d5a54, 4)
    tube(k, [(2.2 + 0.93 * math.cos(0.49 - 2 * math.pi * 0.86 * (m - 1 - i) / m), -13.1 + 0.93 * math.sin(0.49 - 2 * math.pi * 0.86 * (m - 1 - i) / m), g1 + (2.8 - g1) * (i + 1) / m + 1.0) for i in range(m)], 0.022, 0x4d5a54, 5)
    # the roof of dark sheet with standing seams, and the piece that runs up to the board house's fire wall
    sh = dict(col=SHEET, old=SHEETO, row=99.0, wide=0.56, step=0.0, tone=0.05, amt=0.5, waves=0.56, wave=0.036, flat=0.012); y0 = HB(0.6)
    roof(k, [(0.6, 0.7, y0), (0.6, -12.1, y0), (5.65, -12.1, 7.33), (5.65, 0.7, 7.33)], seed='ar1', **sh); roof(k, [(5.65, 0.7, 7.33), (5.65, -4.6, 7.33), (10.35, 0.5, 4.25), (10.35, 0.7, 4.25)], seed='ar2', **sh)
    roof(k, [(5.65, -4.6, 7.33), (5.65, -12.1, 7.33), (10.35, -12.1, 4.25), (10.35, -10.0, 4.25)], seed='ar3', **sh); roof(k, [(5.65, -4.6, 7.33), (10.35, 0.5, 4.25), (10.35, -4.6, 7.9)], seed='ar4', **sh); roof(k, [(5.65, -4.6, 7.33), (10.35, -4.6, 7.9), (10.35, -10.0, 4.25)], seed='ar5', **sh)
    tube(k, [(5.65, 0.7, 7.35), (5.65, -12.1, 7.35)], 0.075, SHEET, 6); tube(k, [(5.65, -4.6, 7.35), (10.35, -4.6, 7.92)], 0.07, SHEET, 6)
    for a, b in (((5.65, -4.6, 7.34), (10.35, 0.5, 4.27)), ((5.65, -4.6, 7.34), (10.35, -10.0, 4.27))): beam(k, 'trim', a, b, 0.16, 0.015, 0x474b57, ends=False)
    for r, w, wa in ((0.7, 1, 0.3), (-12.1, -1, -11.8)):                                # (its dark verges)
        for a, b in ((0.6, 5.65), (5.65, 10.6)):
            quad(k, 'wall', [(a, r, HB(a) - 0.4), (b, r, HB(b) - 0.4), (b, r, HB(b) + 0.03), (a, r, HB(a) + 0.03)], DARK, (0, w, 0)); quad(k, 'wall', [(a, r, HB(a) - 0.38), (b, r, HB(b) - 0.38), (b, wa, HB(b) - 0.38), (a, wa, HB(a) - 0.38)], 0x2f2e34, (0, 0, -1)); quad(k, 'wall', [(a, r - 0.05 * w, HB(a) + 0.04), (b, r - 0.05 * w, HB(b) + 0.04), (b, r, HB(b) + 0.03), (a, r, HB(a) + 0.03)], shade(DARK, 1.2), (0, 0, 1))
    quad(k, 'wall', [(0.6, 0.7, y0 - 0.16), (0.6, -12.1, y0 - 0.16), (0.6, -12.1, y0), (0.6, 0.7, y0)], DARK, (-1, 0, 0)); quad(k, 'wall', [(0.6, 0.7, y0 - 0.15), (0.6, -12.1, y0 - 0.15), (1.0, -12.1, y0 - 0.15), (1.0, 0.7, y0 - 0.15)], 0x2f2e34, (0, 0, -1))
    trough(k, (0.54, 0.68, y0 - 0.03), (0.54, -12.08, y0 - 0.03), DARK, 0.075); spout(k, 0.54, -0.25, y0 - 0.03, AP.ground(0.8, -0.2), DARK, (0.93, -0.25), (-1, 0), 0.05); spout(k, 0.54, -11.5, y0 - 0.03, AP.ground(0.8, -11.5), DARK, (0.93, -11.5), (-1, 0), 0.05); spout(k, 10.3, 0.75, 4.2, AP.ground(10.3, 0.6), DARK, (10.42, 0.38), (0, 1), 0.05)
    tube(k, [(1.45, 0.3, HB(1.45) + 0.16), (1.45, -11.7, HB(1.45) + 0.16)], 0.022, 0x3f434e, 5); [k.box('trim', 1.43, 1.47, r - 0.02, r + 0.02, HB(1.45), HB(1.45) + 0.16, 0x3f434e) for r in (0.0, -1.6, -3.2, -4.8, -6.4, -8.0, -9.6, -11.2)]
    for r in (-3.0, -6.0, -9.0): skylight(k, 2.45, r, 0.655)
    chimney(k, 5.05, -5.6, 0.95, 0.58, 6.5, 8.35, 0xb56a55, 0x9b6a5b); k.box('trim', 7.7, 7.76, -7.6, -7.54, 5.5, 6.6, 0xa8a4a2)
    # the fire wall between the two houses, sheeted on top and towards the street
    U = lambda r: HL(r) + 0.65; e = Face((10.35, -10.0), (10.35, 0.52)); q = lambda r: r + 10.0
    e.quad(k, 'wood', [(0, 0, 3.0), (q(-4.6), 0, 3.0), (q(-4.6), 0, U(-4.6)), (0, 0, U(-10.0))], 0xdad8d3); e.quad(k, 'wall', [(q(-4.6), 0, 3.0), (e.len, 0, 3.0), (e.len, 0, U(0.52)), (q(-4.6), 0, U(-4.6))], 0x62666f)
    win(k, e, (2.7, 3.5, 5.95, 6.75), WHITE, WHITE, 0.08, 0.05, 1, seed='fw'); o = Face((10.95, 0.52), (10.95, -10.0))
    for r0, r1 in ((-10.0, -4.6), (-4.6, 0.52)):
        quad(k, 'wall', [(10.3, r0, U(r0) + 0.02), (11.0, r0, U(r0) + 0.02), (11.0, r1, U(r1) + 0.02), (10.3, r1, U(r1) + 0.02)], 0x6d717b, (0, 0, 1)); o.quad(k, 'wall', [(0.52 - r0, 0, HL(r0) - 0.1), (0.52 - r1, 0, HL(r1) - 0.1), (0.52 - r1, 0, U(r1) + 0.02), (0.52 - r0, 0, U(r0) + 0.02)], 0x62666f)
        for s, w in ((10.3, -1), (11.0, 1)): quad(k, 'trim', [(s, r0, U(r0) - 0.13), (s, r1, U(r1) - 0.13), (s, r1, U(r1) + 0.02), (s, r0, U(r0) + 0.02)], 0x565a64, (w, 0, 0))
    for r, w in ((0.52, 1), (-10.0, -1)): quad(k, 'wall', [(10.35, r, 3.0), (10.95, r, 3.0), (10.95, r, U(r)), (10.35, r, U(r))], 0x62666f, (0, w, 0))


BOARDS, BOARDSO, CASE = 0xd3dacf, 0xacb4a5, 0xb9cdb4


def puitmaja(k):
    """Viljandi mnt 2: a long low house of worn lap boards, its sheet roof hipped at the far end."""
    f, right, back, _ = box4(10.95, 31.5, -9.5, 0.3); X = lambda a, b, y0, y1: (a - 10.95, b - 10.95, y0, y1); lay = lap(BOARDS, BOARDSO, 'pm', 0.185, 0.13, amt=1.0)
    W = [X(a, b, 0.5, 2.2) for a, b in ((13.6, 14.7), (18.3, 19.25), (23.5, 24.5), (26.15, 27.1), (28.6, 29.55))]; D = X(21.1, 21.8, 0.0, 1.98); gl = [AP.ground(s, 0.5) for s in (11, 16, 21, 26, 31.4)]; lo = min(gl) - 0.35
    wall(k, f, 0, f.len, [(0.12, 3.22, lay)], [*W, D]); fieldfoot(k, f, 0, f.len, lo, 0.12, 'pf')
    for i, h in enumerate(W):
        m = (h[0] + h[1]) / 2; win(k, f, h, WHITE, CASE, 0.13, 0.07, 1, (0.64,), seed=('pw', i), bar=0.06, edge=0.075); T.bar_on(k, f, m - 0.025, m + 0.025, h[2], h[2] + 1.7 * 0.64, -0.07, -0.02, WHITE)
        f.block(k, 'wall', h[0] - 0.2, h[1] + 0.2, 0, 0.09, h[3] + 0.13, h[3] + 0.19, CASE, 0.01); f.block(k, 'wall', h[0] - 0.18, h[1] + 0.18, 0, 0.1, h[2] - 0.14, h[2] - 0.08, CASE, 0.01)
    door(k, f, D, 0x7a5a47, CASE, 0.12, 0.08, 'pd', style='planks'); f.block(k, 'stone', D[0] - 0.2, D[1] + 0.2, 0, 0.7, lo, -0.02, 0xa09891, 0.02); f.block(k, 'wood', 0, 0.16, 0, 0.03, 0.12, 3.1, CASE, 0.004); f.block(k, 'wood', f.len - 0.16, f.len, 0, 0.03, 0.12, 3.1, CASE, 0.004)
    # the hipped end with its attic window, the back in white boards, a lean-to
    white = lap(0xe3e1dc, 0xc4c1ba, 'pb', 0.185, 0.08); E = [(2.2, 3.2, 0.5, 2.1), (6.2, 7.2, 0.5, 2.1), (4.45, 5.35, 3.7, 4.9)]; g = AP.ground(31.8, -5) - 0.4
    wall(k, right, 0, 9.8, [(0.12, 3.22, white), (3.22, 5.72, white)], E, top(lambda s: min(5.66, HL(0.3 - s) - 0.13), 2.27, 7.53)); [win(k, right, h, WHITE, 0xefece6, 0.1, 0.07, 2, (0.66,) if i < 2 else (), seed=('pe', i)) for i, h in enumerate(E)]; fieldfoot(k, right, 0, 9.8, g, 0.12, 'pg')
    B = [(s, s + 1.0, 0.45, 2.05) for s in (6.6, 9.6, 12.6, 15.4, 18.0)]; gb = min(AP.ground(s, -10) for s in (11, 18, 25, 31)) - 0.4; wall(k, back, 0, back.len, [(-0.1, 3.0, white)], B); fieldfoot(k, back, 0, back.len, gb, -0.1, 'pk')
    for i, h in enumerate(B): win(k, back, h, WHITE, 0xefece6, 0.1, 0.07, 2, (0.66,), seed=('pbk', i))
    lf, lr, lb, ll = box4(26.4, 31.9, -12.7, -9.5); y = lambda r: 3.0 - 0.8 * (-10 - r) / 2.7; gl_ = min(AP.ground(s, -12.9) for s in (26, 32)) - 0.3
    wall(k, lb, 0, 5.5, [(gl_, 2.1, white)], [(2.2, 3.1, -0.9, 1.1)]); door(k, lb, (2.2, 3.1, -0.9, 1.1), 0x8d8479, WHITE, 0.09, 0.06, 'pll'); [wall(k, w, 0, w.len, [(gl_, 2.95, white)], [], top((lambda s: y(-9.5 - s) - 0.1) if i else (lambda s: y(-12.7 + s) - 0.1))) for i, w in ((1, lr), (0, ll))]
    shed(k, [(32.05, -13.0, y(-13.0)), (26.2, -13.0, y(-13.0)), (26.2, -9.45, y(-9.45)), (32.05, -9.45, y(-9.45))], 'folds', 0.1, 0xd9d6d0, seed='pls', col=SHEET, old=SHEETO)
    # the roof: ribbed sheet, a half hip at the far end
    sh = dict(col=0x5f6571, old=0x505460, row=99.0, wide=1.1, step=0.0, tone=0.05, amt=0.6, waves=0.23, wave=0.03, flat=0.03); a, z = 10.98, 31.95; Y = 5.75; r1, r2 = -4.6 + (7.95 - Y) / 0.89, -4.6 - (7.95 - Y) / 0.89; t = 30.4
    roof(k, [(a, 0.75, HL(0.75)), (z, 0.75, HL(0.75)), (z, r1, Y), (t, -4.6, 7.95), (a, -4.6, 7.95)], seed='pr1', **sh); roof(k, [(z, -10.0, HL(-10.0)), (a, -10.0, HL(-10.0)), (a, -4.6, 7.95), (t, -4.6, 7.95), (z, r2, Y)], seed='pr2', **sh); roof(k, [(z, r1, Y), (z, r2, Y), (t, -4.6, 7.95)], seed='pr3', **sh)
    tube(k, [(a, -4.6, 7.97), (t, -4.6, 7.97)], 0.08, 0x5f6571, 6); [tube(k, [(t, -4.6, 7.97), (z, r, Y + 0.02)], 0.07, 0x5f6571, 6) for r in (r1, r2)]
    for r, w, wa in ((0.75, 1, 0.3), (-10.0, -1, -9.5)): quad(k, 'wall', [(a, r, HL(r) - 0.17), (z, r, HL(r) - 0.17), (z, r, HL(r)), (a, r, HL(r))], 0x9ea59a, (0, w, 0)); quad(k, 'wall', [(a, r, HL(r) - 0.12), (z, r, HL(r) - 0.12), (z, wa, HL(wa) - 0.13), (a, wa, HL(wa) - 0.13)], 0x8d8c86, (0, 0, -1)); trough(k, (a + 0.02, r + 0.07 * w, HL(r) - 0.03), (z, r + 0.07 * w, HL(r) - 0.03), 0x4a4c54, 0.07)
    for p, q in ((0.75, r1), (-10.0, r2)): quad(k, 'wall', [(z, p, HL(p) - 0.2), (z, q, Y - 0.2), (z, q, Y + 0.01), (z, p, HL(p) + 0.01)], 0xd5d6cf, (1, 0, 0)); quad(k, 'wall', [(z, p, HL(p) - 0.13), (z, q, Y - 0.13), (31.5, q, Y - 0.13), (31.5, p, HL(p) - 0.13)], 0x8d8c86, (0, 0, -1))
    quad(k, 'wall', [(z, r1, Y - 0.16), (z, r2, Y - 0.16), (z, r2, Y), (z, r1, Y)], 0xd5d6cf, (1, 0, 0)); quad(k, 'wall', [(z, r1, Y - 0.12), (z, r2, Y - 0.12), (31.5, r2, Y - 0.12), (31.5, r1, Y - 0.12)], 0x8d8c86, (0, 0, -1)); trough(k, (z + 0.06, r1, Y - 0.03), (z + 0.06, r2, Y - 0.03), 0x4a4c54, 0.065)
    spout(k, 31.4, 0.82, HL(0.75) - 0.03, AP.ground(31.4, 0.5), 0x5a5d64, (31.42, 0.37), (0, 1)); [chimney(k, s, -5.5, 0.75, 0.55, 6.4, 8.45, 0xc4a994, 0xa79b92) for s in (19.0, 29.2)]


def fieldfoot(k, f, s0, s1, y0, y1, seed): T.plain(k, f, s0, s1, y0, y1, 0.03, 0xa79f98, [], 'stone', 0.08, seed, 2.0); f.quad(k, 'wall', [(s0, 0, y1), (s1, 0, y1), (s1, 0.03, y1), (s0, 0.03, y1)], 0xb3aca4, (0, 0, 1))


# the pavement before them: a kerb to the highway, red block paving at the pharmacy's door and side, a strip of grass along the boards (drawn; the wheels feel it by marks.js)
WALK = [(-1.6, 0.3), (-1.6, 5.2), (-0.9, 6.2), (4.0, 7.0), (7.6, 7.2), (11.9, 7.6), (14.9, 7.9), (18.9, 8.1), (24.0, 8.2), (29.0, 8.0), (33.0, 7.4), (35.0, 6.4), (35.0, 4.9), (31.6, 4.6), (10.7, 4.6), (10.7, 0.3)]


def konnitee(k):
    L = 0.1; gd = AP.ground; F = [(s, r) for s, r in WALK[2:12]]; inner = lambda s: 0.3 if s < 10.7 else 4.6
    xs = sorted({*(p[0] for p in F), *[-0.9 + 1.45 * i for i in range(25)], 10.7}); xs = [x for x in xs if -0.9 <= x <= 35.0]
    def edge(s):
        for (a, p), (b, q) in zip(F, F[1:]):
            if a <= s <= b: return p + (q - p) * (s - a) / (b - a)
        return F[-1][1] if s > F[-1][0] else F[0][1]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        if b - a < 0.02: continue
        m = (a + b) / 2; lo = 2.9 if m < 10.7 else 4.6
        for j, (u, v) in enumerate(((0.0, 0.5), (0.5, 1.0))):
            P = [(x, lo + (edge(x) - 0.16 - lo) * t) for x, t in ((a, u), (b, u), (b, v), (a, v))]; quad(k, 'wall', [(*p, gd(*p) + L) for p in P], shade(0xa9a5a4, 0.97 + 0.05 * rnd('kt', i, j)), (0, 0, 1))
        for p, q in ((a, b),):                                                             # (kerb stones, a shadow at their foot)
            A, B = (p, edge(p)), (q, edge(q)); ia, ib = (p, edge(p) - 0.16), (q, edge(q) - 0.16); c = shade(0xb4aea6, 0.95 + 0.08 * rnd('kk', i))
            quad(k, 'wall', [(*ia, gd(*ia) + L), (*ib, gd(*ib) + L), (*B, gd(*B) + L), (*A, gd(*A) + L)], c, (0, 0, 1)); quad(k, 'wall', [(*A, gd(*A) - 0.12), (*B, gd(*B) - 0.12), (*B, gd(*B) + L), (*A, gd(*A) + L)], shade(c, 0.88), (0, 1, 0))
    red = lambda pts, s: slab(k, pts, gd, 0xa97a6c, L + 0.004, 'stone', 0.14, s, 0.62)
    red([(1.0, 2.9), (10.65, 2.9), (10.65, 0.3), (1.0, 0.3)], 'rp1'); red([(-1.6, 2.9), (1.0, 2.9), (1.0, -5.8), (-1.6, -5.8)], 'rp2'); red([(-1.6, -5.8), (1.0, -5.8), (1.0, -12.2), (-1.6, -12.2)], 'rp3')
    p = (1.35, 5.6); g = gd(*p); post(k, 'trim', *p, g, g + 3.05, 0.06, 0xb4b7ba)              # (the blue sign for those on foot and on bicycles)
    for f in (Face((p[0] - 0.3, p[1] + 0.05), (p[0] + 0.3, p[1] + 0.05)), Face((p[0] + 0.3, p[1] - 0.05), (p[0] - 0.3, p[1] - 0.05))): disc(k, f, 0.3, g + 2.72, 0.31, 0.0, 0xe9e9e6, 20); disc(k, f, 0.3, g + 2.72, 0.285, 0.003, 0x2f63ac, 20); f.rect(k, 'lit', 0.29, 0.31, g + 2.46, g + 2.98, 0.006, 0xf0f0ee); [f.rect(k, 'lit', *x, 0.006, 0xf0f0ee) for x in ((0.14, 0.2, g + 2.6, g + 2.82), (0.15, 0.19, g + 2.84, g + 2.88), (0.37, 0.52, g + 2.64, g + 2.67), (0.38, 0.41, g + 2.6, g + 2.72), (0.48, 0.51, g + 2.6, g + 2.72))]


# ================================================================== the volunteer fire station, Viljandi mnt 2b (s along its yard side towards the street)
PD = At(GP, (-8569.99, 14198.92), (0.6032, -0.7976), 26.76)
PANEL, PANELD, FRAME, REDB, FOOT = 0xc4c8cc, 0x565a61, 0x3a4142, 0xab5a50, 0xc3beb7


def bays(k, f, a, b, y0, y1, n, seed, ys=(0.256, 0.72)):
    """A wall of glass in dark frames."""
    win(k, f, (a, b, y0, y1), FRAME, None, deep=0.1, us=n, ys=ys, seed=seed, bar=0.07, edge=0.09, inner=None)
    for i in range(n + 1): s = a + (b - a) * i / n; f.block(k, 'wall', s - 0.035, s + 0.035, -0.06, 0.03, y0, y1, FRAME, 0.0)


def paaste(k):
    side, street, west, rear = box4(0, 32, -20.06, 0); gr = PD.ground; EAVE, TOP = 6.4, 7.45; low = lambda f, n=9: min(gr(*f.at(f.len * i / (n - 1), 0.3, 0)[:2]) for i in range(n)) - 0.35
    pan = lambda sd, w=6.2: slabs(PANEL, w, 1.08, sd, 0.03, 0.014, 0.8, old=0xc4c6ca); glas = lambda a, b, y0, y1: (a, b, y0, y1)
    # the yard's side: four doors for the engines on concrete feet, the glazed hall towards the street
    DR = [(0.2, 4.7), (6.9, 10.9), (13.1, 17.0), (19.25, 23.2)]; DW = (30.05, 31.0, 0.06, 2.32); H = []
    for i, (a, b) in enumerate(DR):
        y = gr((a + b) / 2, 0.4) - 0.02; h = (a, b, y, 4.3); H.append(h); g = -0.2; T.hollow(k, side, *h, 0, 0.2, FRAME); n = 5; side.rect(k, 'wall', *h, g, 0x2c3132)
        for j in range(n):
            p, q = y + (4.3 - y) * j / n + 0.02, y + (4.3 - y) * (j + 1) / n - 0.02
            for m in range(4):
                u, v = a + 0.1 + (b - a - 0.2) * m / 4, a + 0.1 + (b - a - 0.2) * (m + 1) / 4; kind, lo_, hi = T.sky(('fd', i))(m, j)
                if j == 0: side.rect(k, 'wall', u + 0.02, v - 0.02, p, q, g + 0.03, shade(0x48504f, 0.97 + 0.06 * rnd(i, m))); continue
                side.quad(k, kind, [(u + 0.05, g + 0.012, p + 0.06), (v - 0.05, g + 0.012, p + 0.06), (v - 0.05, g + 0.012, q - 0.06), (u + 0.05, g + 0.012, q - 0.06)], lo_); casing(k, side, (u + 0.05, v - 0.05, p + 0.06, q - 0.06), 0.05, g + 0.01, g + 0.045, 0x4a5251)
        casing(k, side, h, 0.16, 0, 0.05, FRAME, False)
    GL = (24.1, 31.8, 1.05, 5.35); wall(k, side, 0, 32, [(1.05, 5.35, pan('fs'))], [*H, GL]); wall(k, side, 0, 32, [(low(side), 1.05, plaster(FOOT, 0xa9a49d, 'ff', 0.7, 0.4))], [*H, DW])
    side.quad(k, 'wall', [(23.3, 0, 1.05), (32, 0, 1.05), (32, 0.06, 1.05), (23.3, 0.06, 1.05)], 0x8e8d8b, (0, 0, 1))
    n = 8; bays(k, side, 24.1, 30.0, *GL[2:], 6, 'fg1'); bays(k, side, 30.0, 31.8, 2.4, 5.35, 2, 'fg2', ys=(0.6,)); side.rect(k, 'wall', 31.0, 31.8, 1.05, 2.4, -0.08, FRAME); win(k, side, (31.02, 31.8, 1.05, 2.42), FRAME, None, deep=0.09, us=1, seed='fg3'); side.rect(k, 'wall', 30.0, 30.05, 1.05, 2.42, 0.0, FRAME)
    door(k, side, DW, 0x3f4647, None, deep=0.09, seed='fgd', style='plain', glass=(0.14, 0.86, 0.1, 0.94), to='wall', frame=FRAME); side.block(k, 'wall', 29.8, 31.3, 0, 1.3, low(side), 0.03, 0xb3aea8, 0.01)
    for s in (5.8, 12.0, 18.1, 24.0): side.block(k, 'wall', s - 0.11, s + 0.11, 0, 0.045, 0.95, EAVE - 0.9, PANELD, 0.004)
    # the street's side: glass, then grey panels with the door; its parapet with the name
    ST = lambda a, b, y0, y1: (a, b, y0, y1); D2, W2 = ST(11.1, 12.1, 0.0, 2.3), ST(18.0, 19.0, 1.35, 2.3); GS = ST(0.45, 9.45, 1.05, 5.35)
    wall(k, street, 0, 20.06, [(1.05, 5.35, pan('ft', 4.6))], [GS, D2, W2]); wall(k, street, 9.5, 20.06, [(5.35, EAVE, pan('ft2', 4.6))], []); wall(k, street, 0, 20.06, [(low(street), 1.05, plaster(FOOT, 0xa9a49d, 'fu', 0.7, 0.4))], [D2]); bays(k, street, *GS, 8, 'fgs')
    door(k, street, D2, 0x3a4042, FRAME, 0.1, 0.1, 'fsd', style='plain', glass=(0.18, 0.82, 0.3, 0.92), to='wall'); street.block(k, 'wall', 10.8, 12.4, 0, 1.2, low(street), -0.02, 0xb3aea8, 0.01); win(k, street, W2, FRAME, FRAME, 0.05, 0.08, 1, seed='fsw'); p = street.at(10.75, 0.1, 0); k.box('lit', p[0] - 0.02, p[0] + 0.1, p[1] - 0.09, p[1] + 0.09, 2.5, 2.68, 0xfff0d2)
    for s in (0.13, 9.5, 14.4, 19.9): street.block(k, 'wall', s - 0.12, s + 0.12, 0, 0.045, 0.95 if s != 9.5 else 1.05, EAVE, PANELD, 0.004)
    street.block(k, 'wall', 0, 9.5, 0, 0.05, 5.4, EAVE, REDB, 0.006); sheets(k, street, -0.05, 20.11, EAVE, TOP, PANELD, 'fpar', 4.0, 0.06); street.block(k, 'wall', -0.08, 20.14, -0.3, 0.1, TOP, TOP + 0.07, 0x484c53, 0.01)
    street.quad(k, 'wall', [(-0.05, 0.0, EAVE), (20.11, 0.0, EAVE), (20.11, 0.06, EAVE), (-0.05, 0.06, EAVE)], 0x3e4147, (0, 0, -1)); b = Face((31.72, -20.11), (31.72, 0.05)); sheets(k, b, 0, b.len, EAVE - 0.1, TOP, 0x6b6f76, 'fpb', 4.0)
    for r, w in ((0.05, 1), (-20.11, -1)): quad(k, 'wall', [(31.72, r, EAVE), (32.06, r, EAVE), (32.06, r, TOP), (31.72, r, TOP)], PANELD, (0, w, 0))
    disc(k, street, 1.15, 6.92, 0.42, 0.075, 0xd9b44e, 24); disc(k, street, 1.15, 6.92, 0.34, 0.08, 0x3a5f9c, 24); poly(k, [street.at(1.15 + 0.24 * math.cos(a), 0.085, 6.92 + 0.24 * math.sin(a)) for a in (math.pi * (0.5 + 2 * i / 3) for i in range(3))], 0xe9e7e2, street.out(0, 1, 0), 'lit')
    label(k, street, 'RÕNGU VABATAHTLIK PÄÄSTE', 1.9, 6.74, 0.37, 0xe9e8e6, 0.09, 0.05, HEAVY, 7.5)
    side.block(k, 'wall', 0, 32, 0, 0.05, 5.4, EAVE, REDB, 0.006); label(k, side, 'RÕNGU VABATAHTLIK PÄÄSTE', 9.4, 5.74, 0.36, 0xeae8e5, 0.07, 0.04, HEAVY, 7.2); label(k, side, '112', 17.2, 5.74, 0.36, 0xeae8e5, 0.07, 0.04, HEAVY)
    disc(k, side, 16.88, 5.92, 0.16, 0.055, 0xeae8e5, 12); disc(k, side, 16.94, 5.95, 0.12, 0.058, REDB, 12)
    # towards SAPA: the high band of windows under the red, one low one, a steel door
    HI = [(6.6 + 3.2 * i, 9.6 + 3.2 * i, 4.05, 5.2) for i in range(6)]; LW, SD = (13.5, 16.5, 1.15, 2.05), (20.9, 21.9, -0.4, 1.75)
    wall(k, west, 0, 32, [(1.05, 5.35, pan('fw'))], [*HI, LW, SD]); wall(k, west, 0, 32, [(low(west), 1.05, plaster(FOOT, 0xa9a49d, 'fv', 0.7, 0.4))], [SD]); west.block(k, 'wall', 0, 32, 0, 0.05, 5.4, EAVE, REDB, 0.006)
    for i, h in enumerate(HI): win(k, west, h, FRAME, None, deep=0.08, us=3, seed=('fh', i), edge=0.07)
    win(k, west, LW, FRAME, None, deep=0.08, us=3, seed='flw'); door(k, west, SD, 0xaeb1b5, FRAME, 0.07, 0.07, 'fwd', style='plain', to='wall')
    for s in (0.13, 6.4, 12.8, 19.2, 25.6, 31.87): west.block(k, 'wall', s - 0.1, s + 0.1, 0, 0.04, 0.95, 5.4, PANELD, 0.004)
    wall(k, rear, 0, 20.06, [(1.05, 5.35, pan('fr', 5.0)), (5.35, EAVE, pan('fr2', 5.0))], []); wall(k, rear, 0, 20.06, [(low(rear), 1.05, plaster(FOOT, 0xa9a49d, 'fz', 0.7, 0.4))], []); sheets(k, rear, -0.05, 20.11, EAVE, TOP - 0.05, PANELD, 'fpr', 4.0, 0.06); rear.block(k, 'wall', -0.08, 20.14, -0.3, 0.1, TOP - 0.05, TOP + 0.02, 0x484c53, 0.01); b = Face((0.28, 0.05), (0.28, -20.11)); sheets(k, b, 0, b.len, EAVE - 0.1, TOP - 0.05, 0x6b6f76, 'fpq', 4.0)
    for r, w in ((0.05, 1), (-20.11, -1)): quad(k, 'wall', [(-0.06, r, EAVE), (0.28, r, EAVE), (0.28, r, TOP - 0.05), (-0.06, r, TOP - 0.05)], PANELD, (0, w, 0))
    # its flat roof of felt, a fall to each side, gutters, two vents
    for r, w in ((0.1, 1), (-20.16, -1)): slope(k, [(32 if w < 0 else 0, r, EAVE + 0.05), (0 if w < 0 else 32, r, EAVE + 0.05), (0 if w < 0 else 32, -10.03, 6.85), (32 if w < 0 else 0, -10.03, 6.85)], 'felt', (0, 0.05 * w, 1), ('frf', w), col=0x70727a, amt=0.4); quad(k, 'wall', [(0, r, EAVE - 0.08), (32, r, EAVE - 0.08), (32, r, EAVE + 0.06), (0, r, EAVE + 0.06)], 0x45494f, (0, w, 0)); trough(k, (0.1, r + 0.08 * w, EAVE), (31.9, r + 0.08 * w, EAVE), 0x4a4e55, 0.08)
    for s, r in ((9.0, -6.0), (21.0, -13.0)): k.box('wall', s - 0.4, s + 0.4, r - 0.4, r + 0.4, 6.5, 7.35, 0xaeb0b4); k.box('wall', s - 0.5, s + 0.5, r - 0.5, r + 0.5, 7.35, 7.42, 0x8f9196)
    for a, b in ((0.0, 8.0), (8.0, 16.0), (16.0, 23.9)): slab(k, [(a, 2.2), (b, 2.2), (b, 0.02), (a, 0.02)], gr, 0xb4afa9, 0.02, seed=('fsl', a), w=2.6)


PS = At(GP, (-8550.7, 14173.4), (-0.7976, -0.6032), 26.76)


def post_flag(k):
    """The timber pole at its corner with its stay, the flag on it at six metres."""
    g = PS.ground(-9.18, 10.08); turned(k, [(0.15, g - 0.4), (0.13, g + 4), (0.1, g + 8.9)], 9, 0x8d7a6b, -9.18, 10.08, to='wood'); a = ((-8539.21 + 8550.7) * PS.t[0] + (14172.25 - 14173.4) * PS.t[1], (-8539.21 + 8550.7) * PS.n[0] + (14172.25 - 14173.4) * PS.n[1])
    tube(k, [(*a, PS.ground(*a) - 0.3), (-9.18, 10.0, g + 7.4)], 0.115, 0x867465, 8, 'wood'); beam(k, 'wood', (-9.18 - 0.85, 10.08, g + 8.3), (-9.18 + 0.85, 10.08, g + 8.3), 0.1, 0.12, 0x7d6b5d); [turned(k, [(0.04, g + 8.42), (0.05, g + 8.5), (0.02, g + 8.6)], 7, 0xd8d4cc, -9.18 + s, 10.08, to='trim') for s in (-0.75, 0.75)]
    p = (-9.18, 10.08); q = (-8.2, 10.6); tube(k, [(*p, g + 5.2), (*q, g + 6.4)], 0.018, 0xd8d8d6, 5); n = 6
    for i in range(n):
        for j, c in enumerate(EESTI):
            P = lambda a, b: (q[0] + 1.35 * a / n, q[1] + 0.12 * math.sin(a * 1.2) * a / n, g + 6.35 - 0.86 * b / 3 - 0.28 * (a / n) ** 1.5 - 0.25 * (1 - a / n) * b / 3)
            for o in (1, -1): quad(k, 'trim', [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)], shade(c, 0.94 + 0.12 * math.cos(i * 1.2)), (0, o, 0))
    a, b = -12.2, 2.8; g = PS.ground(a, b); k.box('wall', a - 0.42, a + 0.42, b - 0.16, b + 0.16, g - 0.1, g + 1.12, 0xc9cbca); k.box('wall', a - 0.45, a + 0.45, b - 0.19, b + 0.19, g + 1.12, g + 1.17, 0xb0b2b2); k.box('wall', a - 0.95, a - 0.45, b - 0.14, b + 0.14, g - 0.1, g + 0.66, 0x55665f)


# ================================================================== the yellow house on the corner, Viljandi mnt 1
YE = At(G, (-8441.7, 14199.4), (13.5, -1.9), 29.25)
YELL, YELLO, REDS, REDSO = 0xdfd2a6, 0xc4b58a, 0xad5a55, 0x914b48


def kollane(k):
    f, right, back, left = box4(0, 13.6, -11.15, 0); lay = lap(YELL, YELLO, 'ko', 0.17, 0.09, amt=0.8); M = lambda r: 8.8 - abs(r + 5.55); C = lambda s: 8.7 - 0.8 * abs(s - 6.4); lo = min(YE.ground(s, r) for s, r in ((0, 0.3), (13.6, 0.3), (0, -11), (13.6, -11))) - 0.4
    A = [(0.75, 2.25, 1.0, 2.25), (4.35, 5.35, 1.0, 2.35), (7.5, 8.5, 1.0, 2.35), (11.3, 12.3, 1.0, 2.35)]; U = [(4.6, 5.35, 4.05, 5.3), (7.45, 8.2, 4.05, 5.3)]; two = dict(us=2, ys=(0.68,))
    wall(k, f, 0, 13.6, [(0.35, 3.14, lay)], A); wall(k, f, 2.9, 9.9, [(3.14, 8.6, lay)], U, top(lambda s: C(s) - 0.12, 6.4)); [win(k, f, h, WHITE, WHITE, 0.11, 0.07, seed=('kf', i), **two) for i, h in enumerate(A + U)]
    E = [(2.2, 3.3, 1.0, 2.35), (7.5, 8.6, 1.0, 2.35), (4.95, 6.15, 4.75, 5.95)]; g = top(lambda s: M(-s) - 0.12, 5.55); wall(k, right, 0, 11.15, [(0.35, 3.14, lay), (3.14, 8.7, lay)], E, g); wall(k, left, 0, 11.15, [(0.35, 3.14, lay), (3.14, 8.7, lay)], E, top(lambda s: M(s - 11.15) - 0.12, 5.6))
    for w, x in ((right, 'e'), (left, 'w')): [win(k, w, h, WHITE, WHITE, 0.11, 0.07, seed=('k', x, i), pane=(lambda a, b: ('wall', 0xe4e2dd, 0xeceae5)) if x == 'e' and i == 0 else None, **two) for i, h in enumerate(E)]
    B = [(1.2, 2.3, 1.0, 2.35), (11.4, 12.4, 1.0, 2.35)]; wall(k, back, 0, 13.6, [(0.35, 3.14, lay)], B); wall(k, back, 3.7, 10.7, [(3.14, 8.6, lay)], [], top(lambda s: C(13.6 - s) - 0.12, 7.2)); [win(k, back, h, WHITE, WHITE, 0.11, 0.07, seed=('kb', i), **two) for i, h in enumerate(B)]
    for w in (f, right, back, left):
        T.plain(k, w, 0, w.len, lo, 0.35, 0.03, 0xa39c96, [], 'wall', 0.06, 'kfoot', 2.0); w.quad(k, 'wall', [(0, 0, 0.35), (w.len, 0, 0.35), (w.len, 0.03, 0.35), (0, 0.03, 0.35)], 0xb5afa8, (0, 0, 1)); [w.block(k, 'wood', a, a + 0.13, 0, 0.032, 0.35, 3.1, WHITE, 0.004) for a in (0, w.len - 0.13)]
    [f.block(k, 'wood', a, a + 0.12, 0, 0.032, 3.14, 5.7, WHITE, 0.004) for a in (2.9, 9.78)]
    # the cheeks of the cross roof over the main one
    for s, w in ((2.9, -1), (9.9, 1)):
        for r0, r1 in ((0, -2.6), (-11.15, -8.55)): quad(k, 'wood', [(s, r0, M(r0)), (s, r1, M(r1)), (s, r1, C(s) - 0.1), (s, r0, C(s) - 0.1)] if abs(M(r1) - C(s) + 0.1) > 0.05 else [(s, r0, M(r0)), (s, r1, M(r1)), (s, r0, C(s) - 0.1)], shade(YELL, 0.96), (w, 0, 0))
    sh = dict(col=REDS, old=REDSO, row=99.0, wide=1.2, step=0.0, tone=0.05, amt=0.5, waves=0.24, wave=0.028, flat=0.035); a, z = -0.32, 13.92; v = lambda s: C(s)                      # (where the cross roof cuts the main one: r = y - 3.25 back from the front)
    F, K = (0.42, M(0.42)), (-11.52, M(-11.52)); q = 2.55; yq = C(q); rq = 8.8 - yq - 5.55; rb = -5.55 - (8.8 - yq)
    for p, e, w in ((a, q, 1), (z, 12.8 - q, -1)):                                          # (each half of the main roof beside the cross one)
        for (r, ye), rv, t, o in ((F, rq, -5.45, 'kr'), (K, rb, -5.65, 'ks')): roof(k, [(p, r, ye), (e, r, ye), (e, -5.55, 8.8), (p, -5.55, 8.8)], seed=(o, w), **sh); roof(k, [(e, rv, yq), (6.4, t, 8.7), (6.4, -5.55, 8.8), (e, -5.55, 8.8)], seed=(o, w, 1), **sh)
        roof(k, [(6.4, 0.42, 8.7), (e, 0.42, yq), (e, rq, yq), (6.4, -5.45, 8.7)], seed=('kt', w), **sh); roof(k, [(6.4, -11.52, 8.7), (e, -11.52, yq), (e, rb, yq), (6.4, -5.65, 8.7)], seed=('ku', w), **sh)
        for r, ye, y1, o in ((F[0], F[1], None, 1), (K[0], K[1], None, -1)):
            quad(k, 'wall', [(p, r, ye - 0.17), (e, r, ye - 0.17), (e, r, ye), (p, r, ye)], WHITE, (0, o, 0)); quad(k, 'wall', [(p, r, ye - 0.14), (e, r, ye - 0.14), (e, 0 if o > 0 else -11.15, ye - 0.14), (p, 0 if o > 0 else -11.15, ye - 0.14)], shade(WHITE, 0.85), (0, 0, -1)); trough(k, (min(p, e), r + 0.07 * o, ye - 0.03), (max(p, e), r + 0.07 * o, ye - 0.03), 0xd9d6d0, 0.065)
            quad(k, 'wall', [(e, r, yq - 0.2), (6.4, r, 8.5), (6.4, r, 8.72), (e, r, yq + 0.02)], WHITE, (0, o, 0)); quad(k, 'wall', [(e, r, yq - 0.14), (6.4, r, 8.56), (6.4, 0 if o > 0 else -11.15, 8.56), (e, 0 if o > 0 else -11.15, yq - 0.14)], shade(WHITE, 0.85), (0, 0, -1))
            r_ = rq if o > 0 else rb; quad(k, 'wall', [(e, r, yq - 0.17), (e, r_, yq - 0.17), (e, r_, yq), (e, r, yq)], WHITE, (-w, 0, 0)); quad(k, 'wall', [(p, r, ye - 0.2), (p, -5.55, 8.6), (p, -5.55, 8.82), (p, r, ye + 0.02)], WHITE, (-w, 0, 0)); quad(k, 'wall', [(p, r, ye - 0.14), (p, -5.55, 8.66), (p + 0.32 * w, -5.55, 8.66), (p + 0.32 * w, r, ye - 0.14)], shade(WHITE, 0.85), (0, 0, -1))
            quad(k, 'wall', [(e, r, yq - 0.14), (e, r_, yq - 0.14), (e + 0.35 * w, r_, yq - 0.14), (e + 0.35 * w, r, yq - 0.14)], shade(WHITE, 0.85), (0, 0, -1))
    tube(k, [(a, -5.55, 8.82), (z, -5.55, 8.82)], 0.075, REDS, 6); tube(k, [(6.4, 0.42, 8.72), (6.4, -11.52, 8.72)], 0.075, REDS, 6); [chimney(k, s, -5.7, 0.62, 0.5, 7.6, 9.55, 0xd6cabb, 0xb3a79c, 'wall') for s in (4.5, 9.4)]
    # the lean-to behind with the way in
    lf, lr, lb, ll = box4(3.4, 8.2, -14.2, -11.15); y = lambda r: 5.8 + (r + 11.1) * 0.2625; sd = (1.1, 2.05, 0.35, 2.4); wall(k, lb, 0, 4.8, [(0.35, 4.95, lay)], [(1.6, 3.2, 1.2, 2.4)]); win(k, lb, (1.6, 3.2, 1.2, 2.4), WHITE, WHITE, 0.11, 0.07, 3, seed='kl')
    wall(k, lr, 0, 3.05, [(0.35, 5.6, lay)], [sd], top(lambda s: y(-11.15 - s) - 0.1)); wall(k, ll, 0, 3.05, [(0.35, 5.6, lay)], [], top(lambda s: y(-14.2 + s) - 0.1)); door(k, lr, sd, 0x7d6a5a, WHITE, 0.1, 0.07, 'kd', style='panel', glass=(0.25, 0.75, 0.55, 0.9)); [T.plain(k, w, 0, w.len, lo, 0.35, 0.03, 0xa39c96, [], 'wall', 0.06, 'kfl', 2.0) for w in (lr, lb, ll)]; lr.block(k, 'stone', 0.8, 2.35, 0, 1.1, lo, 0.25, 0xaca49d, 0.02)
    shed(k, [(8.55, -14.65, y(-14.65)), (3.05, -14.65, y(-14.65)), (3.05, -11.1, 5.8), (8.55, -11.1, 5.8)], 'folds', 0.12, WHITE, seed='klr', col=REDS, old=REDSO, cols=0.24)
    spout(k, 13.75, 0.49, F[1] - 0.03, YE.ground(13.7, 0.3), 0xd9d6d0, (13.52, 0.07), (0, 1)); spout(k, -0.15, 0.49, F[1] - 0.03, YE.ground(0, 0.3), 0xd9d6d0, (0.08, 0.07), (0, 1))


# ================================================================== the museum's sign by the fence
MU = At(G, (-8464.05, 14202.75), (0.5, -0.866), 29.2)


def muuseum(k):
    g = min(MU.ground(s, 0) for s in (0.2, 1.55)); W, H, y = 1.78, 0.36, g + 1.92
    for s in (0.22, 1.56): post(k, 'trim', s, -0.05, MU.ground(s, -0.05) - 0.3, y + H, 0.06, 0xa9acaf)
    f, b = Face((0, 0), (W, 0)), Face((W, -0.02), (0, -0.02)); b.rect(k, 'wall', 0, W, y, y + H, 0, 0xa2a4a7)
    f.block(k, 'lit', 0, W, -0.02, 0, y, y + H, 0xe6e3dd, 0.0); f.rect(k, 'lit', 0.02, W - 0.02, y + 0.02, y + H - 0.02, 0.003, 0x6b4a3c); dart(k, f, 0.24, y + H / 2, 0.34, 0.24, 0.007, 0xeeebe6, -1)
    c, r = 0.56, 0.05
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                                       # (the looped square of a sight)
        n = 10; o = (c + i * 0.066, y + H / 2 + j * 0.066); P = [(o[0] + r * math.cos(2 * math.pi * t / n), o[1] + r * math.sin(2 * math.pi * t / n)) for t in range(n)]; Q = [(o[0] + r * 0.6 * math.cos(2 * math.pi * t / n), o[1] + r * 0.6 * math.sin(2 * math.pi * t / n)) for t in range(n)]
        for t in range(n):
            m = (t + 0.5) / n * 2 * math.pi
            if math.cos(m) * i < -0.2 and math.sin(m) * j < -0.2: continue
            u = (t + 1) % n; f.quad(k, 'lit', [(*P[t][:1], 0.007, P[t][1]), (P[u][0], 0.007, P[u][1]), (Q[u][0], 0.007, Q[u][1]), (Q[t][0], 0.007, Q[t][1])], 0xeeebe6)
    for w in (-1, 1): f.rect(k, 'lit', c - 0.07, c + 0.07, y + H / 2 + w * 0.026 - 0.01, y + H / 2 + w * 0.026 + 0.01, 0.007, 0xeeebe6); f.rect(k, 'lit', c + w * 0.026 - 0.01, c + w * 0.026 + 0.01, y + H / 2 - 0.07, y + H / 2 + 0.07, 0.007, 0xeeebe6)
    label(k, f, 'Pillimuuseum', 0.72, y + 0.115, 0.13, 0xf0eee9, 0.003, 0.006, SANS, 0.98)


# ================================================================== SAPA's yard
RS, BL = 0xc23a36, 0x2d57b0
SG = At(GS, (-8587.75, 14150.45), (0.67, -0.742), 26.0)
def logo(k, f, s, y, h, d, w=None):
    """A red bullet cut by white lines, the name after it."""
    n = h * 1.55; P = [(s, y + h * 0.42), (s + n * 0.55, y + h * 0.95), (s + n, y + h * 0.95), (s + n, y + h * 0.05), (s + n * 0.55, y + h * 0.05)]; f.quad(k, 'lit', [(a, d, b) for a, b in (P[4], P[3], P[2], P[1])], RS); poly(k, [f.at(a, d, b) for a, b in (P[0], P[4], P[1])], RS, f.out(0, 1, 0), 'lit')
    for i, t in enumerate((0.34, 0.56)): f.quad(k, 'lit', [(s + n * (0.35 + 0.05 * i), d + 0.004, y + h * t), (s + n, d + 0.004, y + h * (t + 0.06)), (s + n, d + 0.004, y + h * (t + 0.13)), (s + n * (0.35 + 0.05 * i), d + 0.004, y + h * (t + 0.05))], 0xf1f0ee)
    label(k, f, 'SAPA', s + n * 1.12, y + h * 0.08, h * 0.8, RS, d, 0.012, HEAVY, h * 2.35, rim=shade(RS, 0.7))


def silt(k):
    g = min(SG.ground(s, 0) for s in (0.4, 2.0)); k.box('wall', 0.55, 1.85, -0.17, 0.17, g - 0.3, g + 1.6, 0xeceae7); k.box('wall', 0, 2.4, -0.2, 0.2, g + 1.5, g + 3.15, 0xf0efec); k.box('trim', -0.02, 2.42, -0.21, 0.21, g + 3.15, g + 3.19, 0xb9bbbd); k.box('trim', -0.02, 2.42, -0.21, 0.21, g + 1.46, g + 1.5, 0xb9bbbd)
    for f in (Face((0, 0.2), (2.4, 0.2)), Face((2.4, -0.2), (0, -0.2))): logo(k, f, 0.2, g + 2.12, 0.5, 0.004); f.rect(k, 'lit', 1.05, 2.05, g + 1.96, g + 2.0, 0.004, 0x9d9a98)
    for f in (Face((0.55, 0.17), (1.85, 0.17)), Face((1.85, -0.17), (0.55, -0.17))): f.rect(k, 'lit', 0.45, 0.85, g + 0.86, g + 1.02, 0.004, 0xf7f6f3); dart(k, f, 0.65, g + 0.94, 0.3, 0.13, 0.006, RS, 1 if f.at(1, 0, 0)[0] > f.at(0, 0, 0)[0] else -1)


FL = At(GS, (-8625.6, 14180.8), (0.785, 0.62), 24.4)
def lipud(k):
    """Three flags at the gate, the roof over the bicycles, and a strip of grass's edge."""
    for i, c in enumerate(((0xeceae7, 0x3f6fb5, 0xeceae7), EESTI, (0x3f6fb5, 0xeceae7, 0x3f6fb5))): flagpole(k, -4.05 + 4.05 * i, 0, FL.ground(-4.05 + 4.05 * i, 0), 11.3, c, ('sf', i), 1, 2.3, 1.35, 0.8)
    a, b, r0, r1 = -4.35, 2.95, 2.95, 5.45; g = FL.ground(-0.7, 4.2)                          # (r towards the car park)
    f = lambda s, r: g + 2.45 + 0.09 * (r - r0)
    shed(k, [(a, r1, f(a, r1)), (b, r1, f(b, r1)), (b, r0, f(b, r0)), (a, r0, f(a, r0))], 'folds', 0.09, 0xc9ccd0, seed='sr', col=0xdfe2e6, old=0xc7cace)
    for s in (a + 0.15, (a + b) / 2, b - 0.15):
        for r in (r0 + 0.15, r1 - 0.15): post(k, 'wall', s, r, FL.ground(s, r) - 0.2, f(s, r) - 0.08, 0.08, 0xa9adb2)
    e = Face((b - 0.15, r0 + 0.15), (a + 0.15, r0 + 0.15)); [e.quad(k, 'clear', [(p + 0.05, 0, g + 0.25), (p + 1.7, 0, g + 0.25), (p + 1.7, 0, g + 2.1), (p + 0.05, 0, g + 2.1)], [0x8794a0, 0x8794a0, 0xb0bcc6, 0xb0bcc6]) for p in (0.0, 1.75, 3.5, 5.25)]
    for i in range(6): s = a + 0.8 + 1.1 * i; tube(k, [(s, r0 + 0.5, g), (s, r0 + 0.5, g + 0.75), (s, r0 + 1.4, g + 0.75), (s, r0 + 1.4, g)], 0.022, 0x8a8e94, 5)


VH = At(GS, (-8645.6, 14174.7), (3.1, -3.5), 24.2)
def valve(k):
    """The guard's hut by the lane, its boom lifted, a red post, the turnstile's cage."""
    fs = box4(0, 4.6, -4.4, 0); pan = slabs(0xd3dde3, 1.15, 3.0, 'vh', 0.04, 0.012, 0.78); g = min(VH.ground(s, r) for s in (0, 4.6) for r in (0, -4.4)) - 0.3
    H = [[(0.5, 2.3, 1.0, 2.1), (2.9, 3.8, 0.12, 2.15)], [(0.7, 2.2, 1.0, 2.1)], [(1.4, 2.9, 1.1, 2.1)], [(0.9, 2.6, 1.0, 2.1)]]
    for i, w in enumerate(fs):
        wall(k, w, 0, w.len, [(g, 3.0, pan)], H[i], top((lambda s: 2.62, lambda s: 2.62 + 0.075 * s, lambda s: 2.95, lambda s: 2.95 - 0.075 * s)[i]))
        for j, h in enumerate(H[i]): door(k, w, h, 0xe6e6e4, 0x3a62ac, 0.07, 0.06, 'vd', style='plain', glass=(0.2, 0.8, 0.45, 0.9)) if h[2] < 0.5 else win(k, w, h, WHITE, 0x3a62ac, 0.07, 0.07, 2, seed=('vw', i, j))
    shed(k, [(-0.35, 0.45, 2.66), (4.95, 0.45, 2.66), (4.95, -4.75, 3.05), (-0.35, -4.75, 3.05)], 'felt', 0.16, 0x4c4f56, seed='vr', col=0x62656d); k.box('wall', 1.6, 2.4, 0.1, 0.5, 2.05, 2.1, 0x3a62ac)
    s, r = 6.2, 1.0; y = VH.ground(s, r); k.box('wall', s - 0.18, s + 0.18, r - 0.15, r + 0.15, y - 0.1, y + 1.05, 0xc9473f); a = math.radians(74); n = 9                       # (the boom)
    for i in range(n): p, q = [(s, r + 0.2 + 4.6 * t / n * math.cos(a), y + 0.95 + 4.6 * t / n * math.sin(a)) for t in (i, i + 1)]; tube(k, [p, q], 0.045, 0xc9473f if i % 2 else 0xf0efec, 6, 'wall')
    k.box('wall', 5.2, 5.5, 0.6, 0.9, y - 0.1, y + 0.9, 0xc9473f); [post(k, 'wall', 7.6 + 0.0, -0.4 - 0.9 * i, VH.ground(7.6, -0.4 - 0.9 * i) - 0.2, y + 2.1, 0.07, 0x9da1a6) for i in range(4)]
    for i in range(3):
        for j in range(6): beam(k, 'trim', (7.6, -0.4 - 0.9 * i, y + 0.3 + 0.33 * j), (7.6, -1.3 - 0.9 * i, y + 0.3 + 0.33 * j), 0.02, 0.02, 0xb0b4b9, ends=False)


def piles(name, O, t, n, m, high, seed, skip=()):
    """A block of stacked pallets, n by m, each stack as high as it happens to be."""
    at = At(GS, O, t, GS.world(*O)); wide = 1.27 * n

    def fn(k):
        cols = (0xc9a878, 0xb99768, 0xd2b487, 0xa98b66, 0xbfa58a, 0x8d9096); P = 1.27; L = {}
        for i in range(n):
            for j in range(m):
                if (i, j) in skip: continue
                L[i, j] = max(3, round((high - 0.6 * rnd(seed, i // 2, j) - 0.25 * rnd(seed, i, j, 1)) / 0.15))
        for (i, j), l in L.items():
            s, r = P * i, -P * (j + 1); g = at.ground(s + 0.6, r + 0.6); top_ = g + 0.15 * l; c = cols[int(rnd(seed, i // 3, j // 2) * 5.99)] if rnd(seed, i, j, 2) > 0.2 else cols[1]
            for a in range(4): b = 0.31 * a; quad(k, 'wood', [(s + 0.01, r + b + 0.02, top_), (s + 1.21, r + b + 0.02, top_), (s + 1.21, r + b + 0.26, top_), (s + 0.01, r + b + 0.26, top_)], shade(c, 0.95 + 0.12 * rnd(seed, i, j, a)), (0, 0, 1))
            quad(k, 'wall', [(s, r, top_ - 0.03), (s + 1.22, r, top_ - 0.03), (s + 1.22, r + 1.22, top_ - 0.03), (s, r + 1.22, top_ - 0.03)], shade(c, 0.45), (0, 0, 1))
            for w, (di, dj) in zip(box4(s, s + 1.22, r, r + 1.22), ((0, -1), (1, 0), (0, 1), (-1, 0))):
                o = L.get((i + di, j + dj), 0)
                if o >= l: continue
                w.rect(k, 'wall', 0, 1.22, g + 0.15 * max(0, o - 1) - (0.2 if not o else 0), top_ - 0.02, -0.05, shade(c, 0.34))
                for h in range(o, l):
                    y = g + 0.15 * h; w.rect(k, 'wood', 0, 1.22, y + 0.105, y + 0.165, 0, shade(c, 0.92 + 0.14 * rnd(seed, i, j, h)))
                for b in (0.0, 0.55, 1.1): w.rect(k, 'wood', b, b + 0.12, g + 0.15 * o, top_ - 0.03, -0.01, shade(c, 0.78))
    return unit(name, at, fn, (wide / 2, -1.27 * m / 2, 1.2), (-1.5, wide + 1.5, -1.27 * m - 1.5, 1.5))


H1, H2, H3 = At(GS, (-8584.7, 14217.5), (-23.7, 1.8), 24.9), At(GS, (-8620.6, 14224.8), (-20.3, 1.6), 24.7), At(GS, (-8648.2, 14227.3), (-28.4, 2.2), 24.55)


def gates(at, things):
    def fn(k):
        L = 30; f = Face((0, 0), (L, 0))
        for kind, a, b, h, col in things:
            g = at.ground((a + b) / 2, 0.8)
            if kind == 'gate':
                f.block(k, 'wall', a - 0.12, b + 0.12, 0.02, 0.1, g - 0.2, g + h + 0.14, 0x8d9197, 0.01); n = round(h / 0.6)
                for i in range(n): f.block(k, 'wall', a, b, 0.1, 0.125, g + h * i / n + 0.01, g + h * (i + 1) / n - 0.01, shade(col, 0.97 + 0.05 * (i % 2)), 0.006)
            elif kind == 'win': win(k, f, (a, b, g + h - 1.1, g + h), 0x54585f, 0x54585f, 0.06, 0.02, 3, seed=('gw', a), d=0.1); f.rect(k, 'wall', a - 0.06, b + 0.06, g + h - 1.16, g + h + 0.06, 0.06, 0x54585f)
            elif kind == 'board': f.block(k, 'lit', a, b, 0.06, 0.12, g + h, g + h + (b - a) * 1.15, 0xeceae7, 0.01); disc(k, f, (a + b) / 2, g + h + (b - a) * 0.72, (b - a) * 0.27, 0.125, col, 18); f.rect(k, 'lit', a + 0.3, b - 0.3, g + h + 0.35, g + h + 0.6, 0.125, col)
            elif kind == 'name': logo(k, f, a, g + h, (b - a) / 4.1, 0.12)
    return fn


SAPA = [unit('silt', SG, silt, (1.2, 0, 1.6), (-1, 4, -2, 2)), unit('lipud', FL, lipud, (-0.5, 2.5, 5.5), (-6, 6, -2, 7)), unit('valve', VH, valve, (3.5, -1.0, 1.8), (-2, 10, -6, 7)),
        unit('h1', H1, gates(H1, [('gate', 1.2, 4.6, 3.9, BL), ('gate', 6.6, 12.4, 4.4, BL), ('board', 17.6, 19.6, 2.9, 0x4a86c4), ('win', 20.6, 22.9, 4.6, 0)]), (12, 0, 2.5), (-1, 25, -1, 3)), unit('h2', H2, gates(H2, [('win', 1.6, 5.0, 4.0, 0), ('gate', 12.6, 16.2, 4.0, BL)]), (9, 0, 2.5), (-1, 21, -1, 3)), unit('h3', H3, gates(H3, [('name', 11.6, 16.8, 8.6, RS)]), (14.2, 0, 9), (8, 20, -1, 3)),
        piles('virn1', (-8637.4, 14185.3), (0.72, 0.69), 8, 4, 2.6, 'v1', {(0, 0), (7, 3), (0, 3)}), piles('virn2', (-8634.0, 14200.0), (0.03, 1.0), 9, 11, 3.0, 'v2', {(0, 10), (8, 0), (8, 1)}), piles('virn3', (-8645.6, 14199.4), (0.03, 1.0), 9, 7, 2.9, 'v3', {(8, 6), (8, 5), (0, 6)})]

VILJANDI = [unit('apteek', AP, apteek, (5.6, -6.0, 3.6), (-1.5, 12.5, -15.5, 2)), *split('puitmaja', AP, puitmaja, (10.0, 21.5, 34.0), (-13.5, 1.2), 3.4, low=-2.2), *split('konnitee', AP, konnitee, (-2.0, 16.0, 36.0), (-12.5, 8.5), 0.3),
            unit('kollane', YE, kollane, (6.8, -6.5, 4.5), (-2, 16, -16, 2)), unit('muuseum', MU, muuseum, (0.9, 0, 1.4), (-1, 3, -2, 2))]
PAASTE = [*split('paaste', PD, paaste, (-1.0, 12.05, 34.0), (-20.5, 2.6), 3.4, low=-1.6), unit('post', PS, post_flag, (-9.5, 7.5, 4.0), (-14, -7, 1, 12))]

FILES = {'viljandi': VILJANDI, 'paaste': PAASTE, 'sapa': SAPA}

if __name__ == '__main__':
    for name, units in FILES.items(): S.main(units, f'lm-{name}')
