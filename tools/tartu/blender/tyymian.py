"""Tüümian, the house of the DUO lofts on Lai, in Blender (Martin, 23 Dec 2026: "a pic of tüümian is added. i think the next house got
teh tüümian look?"), for the page with TOOME_PREVIEW alone (?city=tartu&fin=1), set down by src/world/tartu/landmarks.js. The map
has it as the eastern half of the block at the corner of Lai and the way to the yards; its painted front stood on the house after it.

    /path/to/python-with-bpy tools/tartu/blender/tyymian.py [--samples 48] [--only front]

Measured: walls, parapet, the bands' heights and the stair tower from the Land Board's low laser flight of 2024 (sheet 474659), the
windows' rhythm and the yard's side from its slanted air photos of 2023 and 2024, the ground floor and the open corner after
Martin's street views of June 2026 and a street photograph.

Frame: u along Lai from the side street, y 0 at world 3.6 (the pavement at the corner), v out to the street, 0 the map's own wall. The
three upper floors stand 0.7 m out over it, 4.2 m up; nothing under that stands out by more than a hand.
"""
import street as S
from street import bar, pipe, shade, turned

from landmarks import PIECES, Face, hollow, letters, mould, panes_on, plain, quad, rnd, sky

LIME, DARK, BLACK, FRAME, PANEL, PLINTH, ROOF, CAP = 0xc9c7c8, 0x55535c, 0x26262c, 0x3a3e49, 0x343c4d, 0x8f8d92, 0x807d86, 0x4a4b54
U0, U1, VF, VB = -20.35, 19.3, 0.72, -18.95                       # the upper floors' walls
WE, WG = -19.35, 0.0                                              # the ground floor's: the map's own lines, which a car meets
G, TOP, DECK = 4.2, 19.1, 18.8                                    # the bands' foot, the parapet's top, the roof
ROWS = ((6.2, 8.45), (10.5, 12.6), (14.6, 16.8))                  # the three bands of windows
CU, CV = -9.9, -5.0                                               # how far the open corner goes: along Lai, along the side street
WARM = (0xb98f78, 0xffdfba)
FLOOR = [[(-34, 14, -0.1), (-34, -30, 0.1), (-19, -30, 0.1), (-19, 14, -0.1)], [(-20, -1, -0.05), (24, -1, 0.35), (24, 14, 0.5), (-20, 14, 0.05)]]


def band(k, f, s0, s1, y0, y1, seed, first=0.45, lit=0.1, ends=(True, True)):
    """A row of windows, three lights and a dark panel by turns, deep in the render. ends: whether it ends there or goes on in the next unit."""
    d, bay, light = -0.13, 3.03, 0.73
    us, kind, s = [s0], [], s0 + first
    if first > 0.05: us.append(s); kind.append(None)
    while s < s1 - 0.4:
        for i in range(3):
            if s + light > s1 - 0.05: break
            s += light; us.append(s); kind.append(1)
        if s + 0.3 < s1: s = min(s1, s + bay - 3 * light); us.append(s); kind.append(None)
        else: break
    us[-1] = s1
    glass = sky(seed, lit, WARM, tone=0x55648a)
    def pane(i, j): return glass(i, j) if kind[i] else ('glass', shade(PANEL, 0.92 + 0.16 * rnd(seed, i)), shade(PANEL, 1.35))
    c = shade(LIME, 0.96)
    for x, o, on in ((s0, 1, ends[0]), (s1, -1, ends[1])):
        if on: f.quad(k, 'wall', [(x, 0, y0), (x, d, y0), (x, d, y1), (x, 0, y1)], c, (o, 0, 0))
    for y, o, q in ((y1, -1, 0.9), (y0, 1, 0.94)): f.quad(k, 'wall', [(s0, 0, y), (s1, 0, y), (s1, d, y), (s0, d, y)], shade(c, q), (0, 0, o))
    panes_on(k, f, us, [y0, y1], d, FRAME, pane, w=0.075, t=0.06, edge=0.08)
    f.block(k, 'wall', s0, s1, -0.03, 0.035, y0 - 0.035, y0, CAP, 0.006)


def render(k, f, holes, seed, y0=G, tone=0.025): plain(k, f, 0, f.len, y0, TOP, 0, LIME, holes, tone=tone, seed=seed, more=(y0 + 0.25, TOP - 0.3), step=3.4)


CUT = 0.48 + 6 * 3.03                                             # (metres from the corner where the long front is parted: a unit reaches 16 m from its middle)


def ty_bands(k, half):
    """Along Lai: the three bands of windows in their pale render, half of them."""
    a, b = (0.0, CUT) if half == 0 else (CUT, U1 - U0); k.at, k.low, k.floor = ((a + b) / 2 + U0, 9.0, 0.0), -1.4, FLOOR
    f = Face((U0, VF), (U1, VF)); s0, s1 = (0.13, CUT) if half == 0 else (CUT, f.len - 0.35)
    H = [(s0, s1, c, d) for c, d in ROWS]
    plain(k, f, a, b, G, TOP, 0, LIME, H, tone=0.025, seed='tf', more=(G + 0.25, TOP - 0.3), step=3.4)
    for i, h in enumerate(H):
        band(k, f, *h, ('tf', half, i), 0.0 if half else 0.35, (0.05, 0.1, 0.14)[i], (half == 0, half == 1))
        if half == 0: f.rect(k, 'wall', 0, 0.13, h[2], h[3], 0.003, FRAME)             # (at the corner the dark glass runs on round it)
    f.quad(k, 'wall', [(a, 0, G), (b, 0, G), (b, -VF - 0.02, G), (a, -VF - 0.02, G)], shade(LIME, 0.72), (0, 0, -1))


def ty_ground(k):
    """The dark ground floor under them, with its shop windows and the way in."""
    k.at, k.low, k.floor = (4.7, 2.0, 0.0), -1.4, FLOOR
    s = lambda u: u - U0
    # the ground floor, dark render from the open corner on
    g = Face((CU, WG), (U1, WG)); t = lambda q: q - s(CU)          # (q: metres from the house's corner)
    way = (t(17.9), t(23.3), 0.02, 3.55); narrow = (t(15.2), t(16.9), 0.42, 3.15)
    W = [narrow, (t(23.9), t(26.4), 0.4, 3.15), (t(30.1), t(32.5), 0.85, 3.05), (t(35.4), t(37.8), 0.85, 3.05)]
    plain(k, g, 0, g.len, -1.4, G, 0, DARK, [way, *W], tone=0.05, seed='tg', more=(0.3, 3.7), step=3.2)
    for i, h in enumerate(W):
        hollow(k, g, *h, 0.0, 0.16, shade(DARK, 0.9), sill=BLACK); n = 1 if i in (0,) else 2
        lit = rnd('tw', i) < 0.8
        on = (lambda a, b, i=i: ('lit', shade(0x51423f, 0.8 + 0.3 * rnd('tw', i, a)), shade(0xdcae86, 0.7 + 0.25 * rnd('tw', i, a)))) if lit else sky(('tw', i), 0.0, tone=0x3e4860)
        us = [h[0] + (h[1] - h[0]) * j / n for j in range(n + 1)]
        panes_on(k, g, us, [h[2], h[3]] if i < 2 else [h[2], h[2] + 0.75, h[3]], -0.16, BLACK, on, w=0.06, t=0.05, edge=0.07)
    # the way in: a sheet of grey metal over glass doors, set back
    a, b, y0, y1 = way; hollow(k, g, a, b, y0, y1, 0.0, 0.62, shade(DARK, 0.86), sill=0x8a868c)
    g.block(k, 'wall', a + 0.02, b - 0.02, -0.62, -0.12, 2.5, y1 - 0.02, 0x8d8f99, 0.02)
    us = [a, a + 1.25, a + 2.2, a + 3.15, a + 4.1, b]
    panes_on(k, g, us, [y0, 2.5], -0.6, BLACK, lambda i, j: ('lit', shade(0x5a4640, 0.85 + 0.2 * rnd('td', i)), shade(0xe6b98e, 0.8 + 0.15 * rnd('td', i))) if i in (1, 2, 4) else ('glass', 0x3c465c, 0x66749c), w=0.09, t=0.06, edge=0.1)
    for x in (a + 2.08, a + 2.32): pipe(k, [g.at(x, -0.54, 0.85), g.at(x, -0.48, 0.9), g.at(x, -0.48, 1.6), g.at(x, -0.54, 1.65)], 0.014, 5, 0xb9bcc4, 'wall')
    for x in (a + 0.7, (a + b) / 2, b - 0.7): g.quad(k, 'lit', [(x - 0.09, -0.3, 2.495), (x + 0.09, -0.3, 2.495), (x + 0.09, -0.12, 2.495), (x - 0.09, -0.12, 2.495)], 0xffe6c0, (0, 0, -1))
    # lamps under the soffit, a cable box, the wall's foot
    for i in range(6): x = CU + 2.2 + i * 4.9; k.parts['lit'].append(('quads', [[(x - 0.09, 0.45, G - 0.006), (x + 0.09, 0.45, G - 0.006), (x + 0.09, 0.27, G - 0.006), (x - 0.09, 0.27, G - 0.006)]], 0xffe6c0, (0, 0, -1)))
    g.block(k, 'wall', t(28.0), t(28.6), 0, 0.09, 0.8, 1.7, shade(DARK, 1.12), 0.01)
    mould(k, [(CU, WG), (CU + way[0], WG)], [(0.03, -1.4), (0.03, 0.26), (0.0, 0.28)], BLACK); mould(k, [(CU + way[1], WG), (U1, WG)], [(0.03, -1.4), (0.03, 0.34), (0.0, 0.36)], BLACK)


def ty_corner(k):
    """The open corner: the upper floors on black columns, glass walls set back under them, steps up from the pavement."""
    k.at, k.low, k.floor = (-17.0, 3.0, -2.0), -1.4, FLOOR
    IN, IS, P = WG - 1.75, WE + 1.9, 0.62                          # the glass walls' lines, the floor's height
    # the floor of it, with steps down to Lai by the corner
    a, b = WE + 0.55, WE + 3.35
    def slab(u0, u1, v0, v1, y, faces):
        k.parts['wall'].append(('quads', [[(u0, v1, y), (u1, v1, y), (u1, v0, y), (u0, v0, y)]], 0xa6a3a6, (0, 0, 1)))
        for q in faces:
            p = {'v': [(u0, v1), (u1, v1)], '-u': [(u0, v0), (u0, v1)], 'u': [(u1, v1), (u1, v0)]}[q]
            Face(*p).rect(k, 'wall', 0, abs(p[1][0] - p[0][0]) + abs(p[1][1] - p[0][1]), -1.4, y, 0, PLINTH)
    slab(WE, a, CV, WG, P, ('v', '-u')); slab(b, CU, IN, WG, P, ('v',)); slab(a, b, IN, WG - 1.05, P, ('v',))
    for i in range(3): slab(a, b, WG - 1.05, WG - 0.35 * i, P * (3 - i) / 4 if i else P * 0.75, ('v',))
    for u, o in ((a, 1), (b, -1)): quad(k, 'wall', [(u, WG - 1.05, -0.2), (u, WG, -0.2), (u, WG, P), (u, WG - 1.05, P)], PLINTH, (o, 0, 0))
    k.parts['wall'].append(('quads', [[(a, IN, P), (b, IN, P), (b, IN + 0.02, P), (a, IN + 0.02, P)]], 0xa6a3a6, (0, 0, 1)))
    # the ceiling, dark, with lamps in it, and the beam over the columns
    k.parts['wall'].append(('quads', [[(U0, VF, G), (CU, VF, G), (CU, IN, G), (U0, IN, G)]], 0x48464e, (0, 0, -1))); k.parts['wall'].append(('quads', [[(U0, IN, G), (IS, IN, G), (IS, CV, G), (U0, CV, G)]], 0x48464e, (0, 0, -1)))
    for u, v in ((-18.5, -0.8), (-16.4, -0.8), (-14.2, -0.8), (-12.0, -0.8), (-18.5, -3.2)): k.parts['lit'].append(('quads', [[(u - 0.1, v + 0.1, G - 0.006), (u + 0.1, v + 0.1, G - 0.006), (u + 0.1, v - 0.1, G - 0.006), (u - 0.1, v - 0.1, G - 0.006)]], 0xffe6c0, (0, 0, -1)))
    n, w = Face((WE - 0.1, VF - 0.62), (CU, VF - 0.62)), Face((WE - 0.1, CV), (WE - 0.1, VF - 0.62))
    for f in (n, w): f.block(k, 'wall', 0, f.len, -0.3, 0.0, G - 0.72, G + 0.01, BLACK, 0.01); f.quad(k, 'wall', [(0, 0, G - 0.72), (f.len, 0, G - 0.72), (f.len, -0.3, G - 0.72), (0, -0.3, G - 0.72)], BLACK, (0, 0, -1)); f.quad(k, 'wall', [(0, -0.3, G - 0.72), (f.len, -0.3, G - 0.72), (f.len, -0.3, G), (0, -0.3, G)], BLACK, (0, -1, 0))
    for u, v in ((WE + 0.12, -0.13), (WE + 3.65, -0.13), (WE + 7.0, -0.13), (WE + 0.12, CV + 0.25)):
        q = [(u - 0.2, v + 0.2), (u + 0.2, v + 0.2), (u + 0.2, v - 0.2), (u - 0.2, v - 0.2)]
        mould(k, q, [(0.0, -0.3), (0.0, G - 0.7)], BLACK, True, step=1.6)
    # glass from the floor to the beam, a door in each wall; what is behind it lit
    warm = lambda seed: lambda i, j: ('lit', shade(0x5c4a46, 0.8 + 0.3 * rnd(seed, i)), shade(0xe9bd92, 0.72 + 0.24 * rnd(seed, i))) if rnd(seed, i, 7) < 0.62 else ('glass', 0x3d475e, 0x6d7ba3)
    f = Face((IS, IN), (CU, IN)); panes_on(k, f, [f.len * i / 6 for i in range(7)], [P, 2.95, G], 0.0, BLACK, warm('tn'), w=0.08, t=0.07, edge=0.1)
    f = Face((IS, CV), (IS, IN)); panes_on(k, f, [f.len * i / 3 for i in range(4)], [P, 2.95, G], 0.0, BLACK, warm('ts'), w=0.08, t=0.07, edge=0.1)
    quad(k, 'wall', [(CU, IN, 0.0), (CU, WG, 0.0), (CU, WG, G), (CU, IN, G)], DARK, (-1, 0, 0)); quad(k, 'wall', [(IS, CV, 0.0), (WE, CV, 0.0), (WE, CV, G), (IS, CV, G)], DARK, (0, 1, 0))
    # black railings: along the floor's edge, down the steps
    def rail(q, posts):
        for h, r in ((0.98, 0.022), (0.55, 0.012), (0.2, 0.012)): pipe(k, [(u, v, y + h) for u, v, y in q], r, 5, BLACK, 'wall')
        for u, v, y in posts: pipe(k, [(u, v, y), (u, v, y + 0.98)], 0.017, 5, BLACK, 'wall')
    q = [(b + 0.1, WG - 0.06, P), (CU - 0.05, WG - 0.06, P)]; m = 6; rail(q, [(q[0][0] + (q[1][0] - q[0][0]) * i / m, WG - 0.06, P) for i in range(m + 1)])
    for u in (a + 0.06, b - 0.06): rail([(u, WG - 1.2, P), (u, WG - 0.12, 0.12)], [(u, WG - 1.2, P), (u, WG - 0.66, 0.37), (u, WG - 0.12, 0.12)])
    q = [(WE + 0.06, CV + 0.5, P), (WE + 0.06, WG - 0.36, P)]; rail(q, [(WE + 0.06, CV + 0.5 + (4.14) * i / 3, P) for i in range(4)])
    # its name on the beam, to Lai and to the side street
    for g, x in ((n, 0.5), (w, w.len - 4.6)):
        for text, size, y, off in (('DUO', 0.62, G - 0.6, 0.0), ('LOFTID', 0.34, G - 0.58, 1.75)):
            before = len(k.parts['lit']); letters(k, text, 0.0, 0.0, 0.0, size, 0xf3ead2, 0.05)
            for i in range(before, len(k.parts['lit'])):
                kind, qs, col, out = k.parts['lit'][i]; k.parts['lit'][i] = (kind, [[g.at(x + off + u, v + 0.002, y + h) for u, v, h in p] for p in qs], col, g.out(*out))


def ty_side(k):
    """The side street's wall, its two lower rows ending where the stair is."""
    k.at, k.low, k.floor = (-14.0, 9.0, -9.0), -1.4, FLOOR
    f = Face((U0, VB), (U0, VF)); L = f.len; r = L - 13.1
    H = [(r, L - 0.13, *ROWS[0]), (r, L - 0.13, *ROWS[1]), (0.35, L - 0.13, *ROWS[2])]
    render(k, f, H, 'ts')
    for i, h in enumerate(H): band(k, f, *h, ('tsb', i), 0.35 if i == 2 else 0.0, 0.1); f.rect(k, 'wall', L - 0.13, L, h[2], h[3], 0.003, FRAME)
    k.parts['wall'].append(('quads', [[(U0, CV, G), (WE + 0.02, CV, G), (WE + 0.02, VB, G), (U0, VB, G)]], shade(LIME, 0.72), (0, 0, -1)))
    g = Face((WE, VB), (WE, CV)); door = (g.len - 2.5, g.len - 1.1, 0.1, 2.75); gate = (1.2, 4.0, 0.0, 2.9)
    plain(k, g, 0, g.len, -1.4, G, 0, shade(LIME, 1.02), [door, gate], tone=0.05, seed='tsg', more=(0.4,), step=3.2)
    for h, c, n in ((door, BLACK, 1), (gate, 0x6d6b74, 4)):
        hollow(k, g, *h, 0.0, 0.2, shade(LIME, 0.9), sill=PLINTH); g.rect(k, 'wall', *h, -0.2, c)
        for i in range(1, n): x = h[0] + (h[1] - h[0]) * i / n; g.block(k, 'wall', x - 0.02, x + 0.02, -0.2, -0.17, h[2], h[3], shade(c, 0.8), 0.004)
        if n > 1:
            for j in range(1, 4): y = h[2] + (h[3] - h[2]) * j / 4; g.block(k, 'wall', h[0], h[1], -0.2, -0.17, y - 0.02, y + 0.02, shade(c, 0.8), 0.004)
    g.rect(k, 'lit', door[0] + 0.25, door[1] - 0.25, 1.1, 2.45, -0.19, 0xc79a74)
    mould(k, [(WE, VB), g.at(door[0], 0, 0)[:2]], [(0.03, -1.4), (0.03, 0.34), (0.0, 0.36)], PLINTH)


def ty_yard(k):
    """The yard's side: the same bands, up to the stair's tower."""
    k.at, k.low, k.floor = (-5.5, 9.0, VB), -1.4, FLOOR
    f = Face((9.4, VB), (U0, VB)); L = f.len; H = [(0.3, L - 6.6, *ROWS[0]), (0.3, L - 6.6, *ROWS[1]), (0.3, L - 0.35, *ROWS[2])]; low = [(1.5 + 3.4 * i, 3.2 + 3.4 * i, 1.0, 2.7) for i in range(6)]
    plain(k, f, 0, L, -1.4, TOP, 0, shade(LIME, 1.05), H + low, tone=0.03, seed='ty', more=(0.4, TOP - 0.3), step=3.4)
    for i, h in enumerate(H): band(k, f, *h, ('tyb', i), 0.35, 0.12)
    for i, h in enumerate(low): hollow(k, f, *h, 0.0, 0.13, LIME); panes_on(k, f, [h[0], (h[0] + h[1]) / 2, h[1]], [h[2], h[3]], -0.13, FRAME, sky(('tyl', i), 0.2, tone=0x55648a), w=0.06, t=0.05)


def ty_roof(k, half):
    """The flat roof with its rim, the stair's tower, vents and pipes; the half by the side street, or the other."""
    M = -1.0; a, b = (U0, M) if half == 0 else (M, 20.6); k.at, k.low = ((a + b) / 2, 20.0, -9.0), -40.0; k.floor = [[(U0, VF, DECK), (U1, VF, DECK), (U1, VB, DECK), (U0, VB, DECK)]]
    here = lambda u: (u < M) == (half == 0); e = M if half == 0 else U1
    for i in range(5):
        for j in range(5):
            p, q, c, d = a + (e - a) * i / 5, a + (e - a) * (i + 1) / 5, VB + (VF - VB) * j / 5, VB + (VF - VB) * (j + 1) / 5
            quad(k, 'wall', [(p, d, DECK), (q, d, DECK), (q, c, DECK), (p, c, DECK)], shade(ROOF, 0.95 + 0.1 * rnd('tr', half, i, j)), (0, 0, 1))
    rim = [(0, TOP - 0.1), (0.05, TOP - 0.1), (0.05, TOP + 0.02), (-0.32, TOP + 0.04), (-0.32, DECK)]
    for way in ([[(M, VB), (U0, VB), (U0, VF), (M, VF)]] if half == 0 else [[(M, VF), (U1, VF)], [(U1, VB), (M, VB)]]): mould(k, way, rim, CAP)
    if half:                                                      # the stair's tower, white, with a roof of its own
        A, B, C, D, T = 9.3, 20.6, -4.4, VB - 0.03, 21.6
        f, g = Face((A, C), (B, C)), Face((A, D), (A, C)); w = [(1.2, 1.9, 19.4, 20.5), (4.2, 7.4, 19.9, 21.1)]
        plain(k, f, 0, f.len, DECK, T, 0, LIME, [(0.9, 1.9, DECK + 0.05, DECK + 2.1)], seed='tt', more=(T - 0.3,)); f.rect(k, 'wall', 0.9, 1.9, DECK + 0.05, DECK + 2.1, -0.02, 0x6d6b74)
        plain(k, g, 0, g.len, DECK, T, 0, LIME, w, seed='tu', more=(T - 0.3,))
        for i, h in enumerate(w): hollow(k, g, *h, 0.0, 0.1, LIME); panes_on(k, g, [h[0], h[1]] if i == 0 else [h[0], (h[0] + h[1]) / 2, h[1]], [h[2], h[3]], -0.1, FRAME, sky(('tv', i), 0.0, tone=0x55648a))
        quad(k, 'wall', [(A, C, T - 0.05), (B, C, T - 0.05), (B, D, T - 0.05), (A, D, T - 0.05)], ROOF, (0, 0, 1)); mould(k, [(A, D), (A, C), (B, C)], [(0, T - 0.1), (0.05, T - 0.1), (0.05, T + 0.03), (-0.25, T + 0.04), (-0.25, T - 0.05)], CAP)
        for i, (u, v) in enumerate(((11.0, -6.2), (12.0, -5.8), (13.1, -6.4), (14.4, -5.7), (15.4, -6.3), (16.6, -5.9), (17.6, -6.5), (18.6, -6.0), (17.9, -8.2), (18.7, -9.6), (18.2, -11.2), (18.8, -12.6), (12.8, -13.6), (13.6, -14.2))): vent(k, u, v, 1.0 + 0.9 * rnd('tw', i), 0.13, T - 0.05)
        bar(k, 5.0, 9.2, -9.95, -9.55, DECK + 0.35, DECK + 0.65, 0xc9cbd3, 0.03, 'wall')                  # (a cable tray on its feet)
        for u in (5.4, 7.1, 8.8): k.box('wall', u - 0.05, u + 0.05, -9.95, -9.55, DECK, DECK + 0.36, CAP)
    for i, (u, v) in enumerate(((-8.5, -9.4), (-7.6, -9.9), (-6.9, -9.2), (-6.4, -10.2), (-1.4, -9.0), (-0.7, -9.7), (0.2, -9.1), (4.4, -9.5), (5.6, -9.6), (-18.6, -16.8), (-17.8, -17.2), (-16.8, -16.6), (-17.3, -8.2), (-12.7, -4.3))):
        if here(u): vent(k, u, v, 0.6 + 0.5 * rnd('tv', i))
    for u in (-19.2, -14.6, -9.9, -5.2, -0.6, 4.1, 8.8, 13.4, 17.6):
        if here(u): pipe(k, [(u, -0.35, DECK), (u, -0.35, DECK + 0.5)], 0.035, 5, 0x55545c, 'wall')


def vent(k, u, v, h, r=0.16, y=DECK, col=0xd8d8dc): turned(k, [(r, y), (r, y + h - 0.14), (r * 1.45, y + h - 0.13), (r * 1.45, y + h - 0.02), (r * 0.5, y + h)], 8, col, u, v, to='wall')


UNITS = [('bands', ['bands'], lambda k: ty_bands(k, 0), PIECES), ('bands2', ['bands2'], lambda k: ty_bands(k, 1), PIECES), ('ground', ['ground'], ty_ground, PIECES), ('corner', ['corner'], ty_corner, PIECES),
         ('side', ['side'], ty_side, PIECES), ('yard', ['yard'], ty_yard, PIECES), ('roof', ['roof'], lambda k: ty_roof(k, 0), PIECES), ('roof2', ['roof2'], lambda k: ty_roof(k, 1), PIECES)]
if __name__ == '__main__': S.main(UNITS, 'lm-tyymian')
