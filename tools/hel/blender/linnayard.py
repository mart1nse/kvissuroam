"""Linnanmäki's middle yard: the food court with its terrace, the blue sweet shop with its shingled tower, Kirnu's station, the round building with the Kehrä wheel on its
roof, the bumper cars' hall under the big wheel, the witches' hotel, Taiga's station under its grass roof and the small carousels between them. Sizes from the city's 3D
houses and the air photos, looks from open photographs (Mapillary, Wikimedia Commons) and the park's own, which are only looked at; no other firm's name on anything.
    <Blender python> tools/hel/blender/linnayard.py          (its panes get their rooms from src/world/landrooms.js)"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BLACK, BLUE, BULB, CREAM, FONT, GOLD, GREEN, GREY, IRON, ORANGE, PINK, RAINBOW, RED, SCRIPT, TAU, TEAL, VIOLET, WARM, WHITE, WOOD, YELLOW, G, around, bench, blob,  # noqa: E402
                   bulbring, bulbs, carpet, ceiling, crate, dim, disc, done, dots, flag, flat, front, gabled, gy, hoop, house, lamppost, mixed, outline, planter, pole, posy, rail, skin, slab, stall, swag, table, tent, toycar, treebench, word, zone)

Z = zone('linnayard', (-255.0, 7855.0)); S, O = Z.S, Z.o; T = Z.at(*O); F = T.small(); R = random.Random(7)
for base, x, q in ((3174, -288.3, 7810.7), (3227, -303.1, 7829.9), (3570, -297.3, 7848.0), (3665, -250.9, 7839.0), (3672, -256.8, 7855.3), (3687, -231.6, 7828.8), (3703, -205.2, 7812.4),
                   (3711, -213.6, 7840.8), (3741, -230.4, 7842.9), (3821, -234.9, 7858.6), (3060, -304.6, 7878.0)): S.house(base, x, q, hide=True)
L = lambda x, q: (x - O[0], q - O[1])
DARK, TIMBER, SEDUM, SOFFIT = 0x3c3a3e, 0x54443a, 0x5a5c3e, 0xd8b88a


# ---------------------------------------------------------------- the food court
def foodcourt():
    """A block with the waffle bakery under a glazed room on a terrace, its one-pitch roof grown over; the paved court with its glass canopy; the grill's block."""
    BL, YL = 0x2f5fa6, 0xf0c640; x0, x1, z0, z1 = -215.2, -199.6, 7797.4, 7805.8; y, ye = 41.35, lambda z: 46.0 - (z - 7796.4) * 0.16
    def shops(W, l, g):
        W.zone(g - 0.5, g + 0.5, 0xb9b0a0, 'paint'); n = max(1, round(l / 3.4))
        for i in range(n):
            s = l * (i + 0.5) / n; W.shop(s, l / n - 0.7, g, 40.0, 3, BL, 0.14, 0.5, None, 0.8, False); W.awning(s - l / n / 2 + 0.3, s + l / n / 2 - 0.3, 40.35, (0xe8b43a, 0xf0e4c6)[0], 0.9, 0.5, 0xf4efe2)
    house([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], 40.8, 0xece2c8, 'panels', {0: shops, 1: shops}, None, 0.1)
    slab(T, [L(*p) for p in ((x0 - 2.0, z0 - 0.4), (x0 - 2.0, z1 + 2.0), (x1 + 0.4, z1 + 2.0), (x1 + 0.4, z0 - 0.4))], 40.9, y, 0xb8b2a8, 0xf0e6cc, SOFFIT)
    rail(Z.at(*O), [L(x0 - 1.9, z0 - 0.3), L(x0 - 1.9, z1 + 1.9), L(x1 + 0.3, z1 + 1.9), L(x1 + 0.3, z0)], 1.05, WHITE, 1.7, 2, y=y, pick=0.17, stop=True); q = [L(x0 - 1.92, z0 - 0.3), L(x0 - 1.92, z1 + 1.92), L(x1 + 0.3, z1 + 1.92)]
    for a, b in zip(q, q[1:]): T.bar('paint', (*a, y + 1.05), (*b, y + 1.05), 0.07, 0.07, WHITE, 'az')
    X0, X1, Z0, Z1 = x0 + 0.4, x1, z0, z1 - 0.6                                                      # (the glazed room)
    for a, b in (((X0, Z0), (X0, Z1)), ((X0, Z1), (X1, Z1)), ((X1, Z1), (X1, Z0)), ((X1, Z0), (X0, Z0))):
        l = math.dist(a, b); W = front(Z, a, b, [(0, ye(a[1])), (l, ye(b[1]))], BL, 'paint', foot=y - 0.1); n = round(l / 1.7); top = min(ye(a[1]), ye(b[1])) - 0.35
        if a[0] == X1: done(W); continue
        for i in range(n): s = l * (i + 0.5) / n; W.win(s, l / n - 0.16, y + 0.35, top, (1, 1), frame=BL, fw=0.07, depth=0.12, sill=None, lit=False, trans=0.62)
        W.box('paint', 0, l, 0.0, 0.05, y + 0.35 + (top - y - 0.35) * 0.62 - 0.05, y + 0.35 + (top - y - 0.35) * 0.62 + 0.16, YL); done(W)
    C = [(X0 - 1.5, Z0 - 0.9), (X0 - 1.5, Z1 + 1.5), (X1 + 0.5, Z1 + 1.5), (X1 + 0.5, Z0 - 0.9)]; P = [(*L(*p), ye(p[1])) for p in C]; up = lambda h: [(p[0], p[1], p[2] + h) for p in P]
    T.face('concrete', up(0.42), SEDUM, (0, 0.16, 1)); ceiling(T, up(0.0), (*L((X0 + X1) / 2, (Z0 + Z1) / 2), ye((Z0 + Z1) / 2)), 0xf0e6d2, 0.62, 0.95)
    for i in range(4): a, b = up(0.0)[i], up(0.0)[(i + 1) % 4]; c, d = up(0.46)[i], up(0.46)[(i + 1) % 4]; T.face('paint', [a, b, d, c], 0xf2efe6, ((-1, 0, 0), (0, 1, 0), (1, 0, 0), (0, -1, 0))[i])
    for x in (X0 + 0.5, X1 - 6.0): t = Z.at(x, Z1 + 1.2).small(); bulbs(t, [(q * 0.9, 0, ye(Z1 + 1.2) - 0.08) for q in range(6)], WARM, 0.08)
    # its stair along the west side, cream boards under it
    st = Z.at(x0 - 3.1, z0 + 0.2, 90.0); g = gy(st, 0, 0) - 0.2; n = 16; ln = 7.4
    for i in range(n): u0, u1 = ln * i / n, ln * (i + 1) / n; h = 37.35 + (y - 37.35) * (i + 1) / n; st.box('concrete', u0, u1, -1.05, 0.95, h - 0.28, h, 0xb0aca4, 'be')
    for v in (-1.05, 0.95): st.face('panels', [(0, v, g), (ln, v, g), (ln, v, y - 0.25), (0, v, 37.4)], 0xeadfc2, (0, 1 if v > 0 else -1, 0))
    st.face('panels', [(ln, -1.05, g), (ln, 0.95, g), (ln, 0.95, y - 0.25), (ln, -1.05, y - 0.25)], 0xeadfc2, (1, 0, 0)); sf = st.small(); st.box('paint', ln, ln + 1.0, -1.05, 0.95, y - 0.3, y, 0xeadfc2, '')
    for v in (-1.0, 0.9):
        for h in (1.05, 0.55): st.bar('paint', (0, v, 37.4 + h), (ln, v, y + h), 0.06, 0.06, WHITE, 'az')
        for i in range(0, n + 1, 2): f = i / n; sf.bar('paint', (ln * f, v, 37.4 + (y - 37.4) * f), (ln * f, v, 38.45 + (y - 37.4) * f), 0.05, 0.05, WHITE, 'az')
    S.solid(x0 - 3.05, z0 + 4.2, 90.0, 4.4, 1.0, 41.0)
    # signs, poles with banners
    e = Z.face_to(x0 - 2.05, (z0 + z1) / 2 + 2.6, x0 - 20, (z0 + z1) / 2 + 2.6); e.box('paint', -2.7, 2.7, 0.0, 0.12, y + 0.18, y + 0.92, 0x8a3b2c); word(e, 'VOHVELITEHDAS', 0, 0.14, y + 0.33, 0.42, 0xffe3a0)
    e = Z.face_to(-207.0, z1 + 2.05, -207.0, 7830); e.box('paint', -1.5, 1.5, 0.0, 0.12, y + 0.18, y + 0.92, 0xb8322c); word(e, 'HODARIT', 0, 0.14, y + 0.33, 0.44, 0xffe08a)
    for x, z in ((-218.6, 7808.4), (-219.6, 7815.5), (-215.4, 7821.6)):
        t = Z.at(x, z, 60.0); g = gy(t); t.tube('paint', [(0, 0, g - 0.2), (0, 0, g + 9.4)], 0.07, WHITE, 6); Z.post(x, z, 0.12, 9)
        for i in range(4): a, b = g + 9.1 - 0.85 * i, g + 9.1 - 0.85 * (i + 1); t.face('sheet', [(0.08, 0, a), (0.95 - 0.1 * i, 0.05 * i, a), (0.95 - 0.1 * (i + 1), 0.05 * (i + 1), b), (0.08, 0, b)], (0xf2d23a, 0xf0c62e)[i % 2], (0, 1, 0))
    # the court: paving, glass canopy, tables, tubs, the dark fence
    carpet(Z, [(-216.4, 7808.0), (-198.4, 7808.0), (-198.2, 7813.2), (-209.2, 7823.0), (-216.0, 7813.4)], (0xa9a49a, 0x9a958c), 1.2, 0.0)
    C = [(-216.0, 7808.2), (-216.8, 7813.2), (-209.6, 7823.0), (-206.8, 7820.6), (-211.6, 7813.6), (-211.4, 7808.2)]; yc = 40.55
    for a, b, c, d in ((C[0], C[1], C[4], C[5]), (C[1], C[2], C[3], C[4])):
        m = 4
        for i in range(m): p = lambda f, s: (lambda A, B: (*L(A[0] + (B[0] - A[0]) * s, A[1] + (B[1] - A[1]) * s), yc + 0.35 * s))(tuple(a[j] + (b[j] - a[j]) * f for j in (0, 1)), tuple(d[j] + (c[j] - d[j]) * f for j in (0, 1))); T.face('glass', [p(i / m, 0), p((i + 1) / m, 0), p((i + 1) / m, 1), p(i / m, 1)], 0x9ab0bc, (0, 0, 1)); T.bar('paint', p(i / m, 0), p(i / m, 1), 0.07, 0.14, 0xd9d8d2, 'az')
        T.bar('paint', p(0, 0), p(1, 0), 0.12, 0.2, 0xe4e2da, 'az'); T.bar('paint', p(0, 1), p(1, 1), 0.12, 0.2, 0xe4e2da, 'az'); swag(T, p(0, 0.5), p(1, 0.5), 0.25, 0.5, WARM)
        for f in (0.04, 0.5, 0.96): a_ = p(f, 0.06); T.tube('paint', [(a_[0], a_[1], G(a_[0] + O[0], a_[1] + O[1]) - 0.2), a_], 0.07, 0xe4e2da, 6)
    for x, z in ((-214.4, 7810.2), (-213.0, 7812.6), (-214.6, 7814.2), (-211.6, 7816.4), (-209.8, 7818.8), (-208.6, 7811.0), (-206.0, 7812.8), (-203.4, 7810.6), (-209.0, 7814.8), (-201.4, 7812.0)): table(x, z)
    for x, z, d in ((-218.6, 7811.0, 95), (-218.0, 7814.8, 120), (-214.0, 7820.8, 145), (-211.4, 7824.2, 145)): bench(x, z, d)
    for x, z in ((-217.6, 7806.4), (-216.6, 7817.6), (-212.6, 7822.8), (-205.8, 7819.2)): planter(x, z)
    # the grill's block: cream, a brown edge, grown over along the court
    A, B, C, D = (-209.0, 7823.5), (-202.8, 7832.4), (-190.6, 7823.9), (-197.9, 7813.6)
    def counter(W, l, g): W.zone(g - 0.5, 40.3, 0x9a4b34, 'boards'); W.shop(l / 2, l - 1.6, g, 39.9, 5, 0x4a3a34, 0.2, 1.0, 0x9a4b34, 0.85, False); W.awning(0.6, l - 0.6, 40.4, 0xc23a34, 1.3, 0.6, 0xf4efe2)
    def side(W, l, g):
        for s in (l * 0.22, l * 0.5, l * 0.78): W.win(s, 1.7, 41.1, 42.6, (2, 1), frame=0xf1eee6, sill=None, lit=False)
    house([A, B, C, D], 43.7, 0xebdfc0, 'plaster', {0: lambda W, l, g: (counter(W, l, g), side(W, l, g)), 1: side, 3: lambda W, l, g: (counter(W, l, g), side(W, l, g))}, 0x77787a, 0.35, 0x6a4636)
    v = Z.at(-203.45, 7818.55, math.degrees(math.atan2(9.9, -11.1))); v.box('concrete', -7.1, 7.1, -3.2, -0.6, 43.72, 43.86, SEDUM); f = v.small()
    for i in range(4): f.box('metal', -5.6 + 3.2 * i, -3.6 + 3.2 * i, -7.6, -5.6, 43.7, 44.9, 0xb4b7ba); f.lathe('metal', -4.6 + 3.2 * i, -6.6, [(0.7, 44.9), (0.7, 45.05), (0.0, 45.05)], 0x6a6d72, 9, False)
    for w, s, c in (('GRILLI', -3.4, 0xffd27a), ('JÄDEPAJA', 2.9, 0xffb0cc)): v.box('paint', s - 2.0, s + 2.0, 0.12, 0.24, 40.75, 41.6, 0x6a2c26 if s < 0 else 0x2f5f86); word(v, w, s, 0.26, 40.92, 0.48, c)


# ---------------------------------------------------------------- the sweet shop with its tower
def bonbon():
    BL, OR = 0x2f6cbe, 0xcf4a2a; c = (-215.3, 7834.0); t = Z.at(*c); f = t.small(); r = 3.15; g = 36.8
    for i in range(8):
        a, b = math.pi / 8 + TAU * (i + 1) / 8, math.pi / 8 + TAU * i / 8; p, q = (c[0] + r * math.cos(a), c[1] + r * math.sin(a)), (c[0] + r * math.cos(b), c[1] + r * math.sin(b)); W = front(Z, p, q, 43.2, BL, 'boards'); l = W.L
        if i not in (0, 1):
            for h in (39.95, 41.6): W.win(l / 2, 0.95, h, h + 1.25, (2, 2), 'round', 0.3, frame=0xf0c838, case=0.12, cc=0xf4efe2, sill=0xf4efe2, lit=False)
            W.shop(l / 2, 1.7, g, 38.9, 2, 0xf0c838, 0.12, 0.5, None, 0.8, False)
        for s in (0.05, l - 0.05): W.box('paint', s - 0.07, s + 0.07, 0, 0.05, g, 43.2, 0x24549a, 'bt')
        done(W)
    a0 = math.pi / 8; SH = (0x4a4650, 0x545058, 0x423e48)
    for (r0, y0), (r1, y1) in zip(((3.75, 43.0), (2.6, 44.3), (1.55, 45.7), (0.7, 46.9)), ((2.6, 44.3), (1.55, 45.7), (0.7, 46.9), (0.05, 47.7))): hoop(t, 'paint', 0, 0, r0, y0, r1, y1, 8, SH if y0 != 44.3 else SH[1:] + SH[:1], a0)
    ceiling(t, [(3.75 * math.cos(a0 + TAU * i / 8), 3.75 * math.sin(a0 + TAU * i / 8), 43.0) for i in range(8)], (0, 0, 43.1), 0x9ab4e0); t.lathe('paint', 0, 0, [(0.05, 47.6), (0.28, 47.95), (0.0, 48.25)], GOLD, 8, False); t.tube('paint', [(0, 0, 48.2), (0, 0, 49.1)], 0.03, GOLD, 4)
    HOOD = (0x7a4a34, 0x86543a, 0x70442f)
    for i in range(3): hoop(t, 'paint', 0, 0, 4.15 - 0.33 * i, 39.05 + 0.24 * i, 3.85 - 0.33 * i, 39.33 + 0.24 * i, 16, HOOD[i:] + HOOD[:i], a0)
    ceiling(t, [(4.15 * math.cos(a0 + TAU * i / 8), 4.15 * math.sin(a0 + TAU * i / 8), 39.05) for i in range(8)], (0, 0, 39.1), WARM); bulbring(f, 0, 0, 4.2, 39.0, 30, (0xffe0a0, 0xffb0c8), 0.07)
    P = [(-217.3, 7836.9), (-217.9, 7846.0), (-213.8, 7846.4), (-212.0, 7848.7), (-209.7, 7847.0), (-207.1, 7847.1), (-206.8, 7842.6), (-210.9, 7837.7)]
    def wall(W, l, g):
        W.zone(g - 0.5, 39.55, BL, 'boards'); n = max(1, round(l / 1.7)); W.box('paint', 0, l, 0, 0.09, 39.5, 39.7, 0xf4efe2)
        for i in range(n):
            s = l * (i + 0.5) / n; W.win(s, l / n - 0.12, 41.3, 42.6, (1, 2), frame=0xf4efe2, fw=0.09, sill=None, lit=False)
            if l > 4: W.shop(s, min(1.5, l / n - 0.3), g, 38.8, 2, 0xf0c838, 0.12, 0.5, None, 0.8, False)
        if l > 4: W.awning(0.3, l - 0.3, 39.4, 0x2f6cbe, 0.95, 0.45, 0xf4efe2)
        for s in (0.08, l - 0.08): W.box('paint', s - 0.08, s + 0.08, 0, 0.05, 39.7, 43.2, 0xf4efe2, 'bt')
    house(P, 43.2, OR, 'boards', {i: wall for i in range(8)}, None, 0.0); top = [L(*p) for p in P]; m = L(-212.4, 7842.3)
    for i in range(8): a, b = top[i], top[(i + 1) % 8]; k = 1.07; e = lambda p: (m[0] + (p[0] - m[0]) * k, m[1] + (p[1] - m[1]) * k); T.face('paint', [(*e(a), 43.1), (*e(b), 43.1), (*m, 45.0)], (0x5c5a62, 0x66646c)[i % 2], (a[0] + b[0] - 2 * m[0], a[1] + b[1] - 2 * m[1], 4)); T.face('paint', [(*e(a), 43.1), (*e(b), 43.1), (*b, 42.95), (*a, 42.95)], 0xf4efe2, (a[0] + b[0] - 2 * m[0], a[1] + b[1] - 2 * m[1], -3))
    e = Z.face_to(-218.05, 7841.4, -230.0, 7841.0); e.box('paint', -2.2, 2.2, 0.0, 0.14, 39.75, 40.75, 0xb8326a); word(e, 'BonBon', 0, 0.16, 39.98, 0.68, 0xfff0d0, font=SCRIPT); bulbs(e, [(-2.1 + 0.42 * i, 0.16, y) for i in range(11) for y in (39.82, 40.68)], BULB, 0.05, (0, 1, 0))
    for x, z in ((-219.0, 7838.0), (-219.4, 7845.0)): planter(x, z, 0.6)


# ---------------------------------------------------------------- Kirnu's station, its sign, the two kiosks
def kirnu():
    """Two low roofs beside the track, red rails under them, a small blue tower house; the sign with the dancing cow on the portal's leg."""
    t = Z.at(-236.7, 7841.6, 75.0); f = t.small(); g = 37.0                                             # (u along the track, to the south)
    for s in (-1, 1):
        v0, v1 = 1.35 * s, 4.7 * s; e = 5.4; t.box('boards', -e, e, min(v0, v1), max(v0, v1), g - 0.4, g + 0.75, 0x9a6a4a, 'b'); q = lambda v, y: [(-e - 0.4, v, y), (e + 0.4, v, y)]
        a, b = q(1.15 * s, 40.55), q(5.2 * s, 39.75); t.face('paint', [a[0], a[1], b[1], b[0]], 0x8a4a34, (0, 0.2 * s, 1)); ceiling(t, [(p[0], p[1], p[2] - 0.16) for p in (a[0], a[1], b[1], b[0])], (0, 3.0 * s, 40.0), 0xe0a878)
        for i in range(9): u = -e - 0.4 + (2 * e + 0.8) * i / 8; f.bar('paint', (u, 1.15 * s, 40.6), (u, 5.2 * s, 39.8), 0.07, 0.07, 0x6e3828, 'az')
        t.face('paint', [(b[0][0], b[0][1], 39.75), (b[1][0], b[1][1], 39.75), (b[1][0], b[1][1], 39.52), (b[0][0], b[0][1], 39.52)], 0x2f57b0, (0, s, 0)); t.face('paint', [(a[0][0], a[0][1], 40.55), (a[1][0], a[1][1], 40.55), (a[1][0], a[1][1], 40.36), (a[0][0], a[0][1], 40.36)], 0x2f57b0, (0, -s, 0))
        for u in (-1, 1): t.face('paint', [(u * (e + 0.4), a[0][1], 40.55), (u * (e + 0.4), b[0][1], 39.75), (u * (e + 0.4), b[0][1], 39.52), (u * (e + 0.4), a[0][1], 40.36)], 0x2f57b0, (u, 0, 0))
        for u in (-5.1, -1.7, 1.7, 5.1): t.tube('paint', [(u, 4.8 * s, G(*[t.P(u, 4.8 * s)[j] + O[j] for j in (0, 1)]) - 0.2), (u, 4.8 * s, 39.7)], 0.09, 0x2f57b0, 6)
        rail(t, [(-e, 1.4 * s), (e, 1.4 * s)], 1.0, RED, 1.8, 2, y=g + 0.75); rail(t, [(-e, 4.6 * s), (-1.4, 4.6 * s)], 1.0, RED, 1.6, 2, y=g + 0.75, pick=0.2); rail(t, [(1.4, 4.6 * s), (e, 4.6 * s)], 1.0, RED, 1.6, 2, y=g + 0.75, pick=0.2)
        t.face('paint', [(5.3, v0, g + 0.7), (5.3, v1, g + 0.7), (5.3, v1, 39.6), (5.3, v0, 39.9)], YELLOW, (-1, 0, 0)); t.face('paint', [(5.34, v0, g - 0.3), (5.34, v1, g - 0.3), (5.34, v1, 39.6), (5.34, v0, 39.9)], RED, (1, 0, 0))
        for j in range(3): disc(f, 'paint', (5.28, (2.0 + 1.0 * j) * s, g + 1.7 + 0.3 * (j % 2)), (-1, 0, 0), 0.36, (RED, BLUE, 0xf4efe2)[j], 10)
    S.solid(-236.7, 7841.6, 75.0, 5.6, 4.9, 41.0)
    def w(W, l, g): W.win(l / 2, 1.1, 38.7, 40.0, (2, 2), frame=0xf4efe2, case=0.1, lit=False); [W.box('paint', s - 0.08, s + 0.08, 0, 0.05, g, 41.0, 0xf0c838, 'bt') for s in (0.1, l - 0.1)]
    P = [(-232.6, 7841.55), (-231.6, 7845.9), (-227.8, 7844.9), (-229.0, 7840.5)]; house(P, 41.0, 0x2f57b0, 'boards', {i: w for i in range(4)}, None, 0.0); m = L(-230.25, 7843.2)
    for i in range(4): a, b = L(*P[i]), L(*P[(i + 1) % 4]); e = lambda p: (m[0] + (p[0] - m[0]) * 1.2, m[1] + (p[1] - m[1]) * 1.2); n = (a[0] + b[0] - 2 * m[0], a[1] + b[1] - 2 * m[1]); T.face('paint', [(*e(a), 40.8), (*e(b), 40.8), (*m, 44.2)], (0x5c5f68, 0x676a73)[i % 2], (*n, 2.4)); T.face('paint', [(*e(a), 40.8), (*e(b), 40.8), (*b, 40.75), (*a, 40.75)], 0xf0c838, (0, 0, -1))
    # the sign: letters in a bow over a cow in dotted overalls, on the leg of the northern portal
    s = Z.face_to(-244.55, 7833.3, -262.0, 7834.0); y = 43.4; s.bar('metal', (-1.0, -0.12, y - 0.6), (1.0, -0.12, y - 0.6), 0.1, 0.1, IRON, ''); s.bar('metal', (-1.0, -0.12, y + 1.4), (1.0, -0.12, y + 1.4), 0.1, 0.1, IRON, '')
    for i, ch in enumerate('KIRNU'):
        a = math.radians(90 - (i - 2) * 24); e = (1.95 * math.cos(a), 2.0 + 1.35 * math.sin(a)); word(s, ch, e[0], 0.0, y + e[1] - 0.05, 1.05, 0xb8461e, False, font=FONT); word(s, ch, e[0], 0.05, y + e[1], 0.95, 0xffd23e)
    D = lambda p, r, col, m=12, o=0.0, part='paint': disc(s, part, (p[0], o, y + p[1]), (0, 1, 0), r, col, m)
    D((0, 2.05), 0.52, 0xf4f0ea); D((-0.5, 2.3), 0.2, 0xe8a0b4, 8, -0.02); D((0.5, 2.3), 0.2, 0xe8a0b4, 8, -0.02); D((0, 1.86), 0.33, 0xf2a0b8, 10, 0.02); D((-0.2, 2.24), 0.09, BLACK, 6, 0.02); D((0.2, 2.24), 0.09, BLACK, 6, 0.02); D((-0.1, 1.88), 0.05, 0x9a4a5c, 5, 0.04); D((0.1, 1.88), 0.05, 0x9a4a5c, 5, 0.04); D((0, 2.62), 0.24, RED, 8, -0.02)
    for q in (-1, 1): s.bar('paint', (q * 0.35, -0.01, y + 1.45), (q * 1.15, -0.01, y + 2.15), 0.03, 0.26, 0x3aa89a, ''); D((q * 1.22, 2.24), 0.17, 0xf4f0ea, 8); s.bar('paint', (q * 0.3, -0.01, y + 0.6), (q * 0.95, -0.01, y - 0.05), 0.03, 0.34, 0x3a8ec0, ''); D((q * 1.12, -0.05), 0.24, 0xf08aa4, 8, 0.01)
    s.face('paint', [(-0.5, 0, y + 1.55), (0.5, 0, y + 1.55), (0.62, 0, y + 0.5), (-0.62, 0, y + 0.5)], 0x3aa8b4, (0, 1, 0)); [D((u, v), 0.09, 0xf4efd0, 6, 0.02) for u, v in ((-0.3, 1.3), (0.25, 1.15), (-0.1, 0.9), (0.4, 0.75), (-0.42, 0.7))]


def kiosks():
    """Kioski Vekkula with its blue stripes, the popcorn house with its coloured rounds and the bucket on its roof."""
    t = Z.at(-250.95, 7838.9, 13.4 + 180.0); g = 36.7; f = t.small(); w, d, h = 3.2, 2.5, 39.75
    for i in range(14):
        for s in (-1, 1): a, b = -w + 2 * w * i / 14, -w + 2 * w * (i + 1) / 14; c = 0x3a78c4 if i % 2 else 0xf2f0ea; t.face('paint', [(a, d * s, g - 0.3 if s < 0 else g + 1.0), (b, d * s, g - 0.3 if s < 0 else g + 1.0), (b, d * s, h), (a, d * s, h)] if s < 0 else [(a, d, g - 0.3), (b, d, g - 0.3), (b, d, g + 1.0), (a, d, g + 1.0)], c, (0, s, 0))
    for i in range(10):
        for s in (-1, 1): a, b = -d + 2 * d * i / 10, -d + 2 * d * (i + 1) / 10; t.face('paint', [(w * s, a, g - 0.3), (w * s, b, g - 0.3), (w * s, b, h), (w * s, a, h)], 0x3a78c4 if i % 2 else 0xf2f0ea, (s, 0, 0))
    t.face('lamp', [(-w, d - 1.4, g + 0.9), (w, d - 1.4, g + 0.9), (w, d - 1.4, h - 0.2), (-w, d - 1.4, h - 0.2)], lambda u, v, y: 0xc98f58 if y < g + 1.2 else 0xf0c78e, (0, 1, 0), True); t.box('paint', -w - 0.05, w + 0.05, d - 0.4, d + 0.22, g + 1.0, g + 1.08, WHITE, ''); t.face('paint', [(-w, d - 1.4, g + 1.0), (w, d - 1.4, g + 1.0), (w, d, g + 1.0), (-w, d, g + 1.0)], 0xb88a5a, (0, 0, 1))
    for u in (-w, -1.05, 1.05, w): t.box('paint', u - 0.07, u + 0.07, d - 0.1, d + 0.04, g + 1.0, h, WHITE, 'bt')
    t.box('paint', -w, w, d - 0.06, d, h - 0.55, h, 0x3a78c4, 'nt'); slab(t, [(-w - 0.35, -d - 0.35), (w + 0.35, -d - 0.35), (w + 0.35, d + 0.35), (-w - 0.35, d + 0.35)], h, h + 0.28, 0x6a6d72, 0xf2f0ea, SOFFIT)
    n = 12
    for i in range(n): a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n; c = 0x3a78c4 if i % 2 else 0xf4f0e6; f.face('sheet', [(a, d + 0.05, h - 0.1), (b, d + 0.05, h - 0.1), (b, d + 1.35, h - 0.65), (a, d + 1.35, h - 0.65)], c, (0, 1, 2)); f.face('sheet', [(a, d + 1.35, h - 0.65), (b, d + 1.35, h - 0.65), ((a + b) / 2, d + 1.35, h - 0.95)], c, (0, 1, 0))
    for i, c in enumerate((0xf2a0c4, 0xa0d0f0, 0xf6e08a, 0xf2a0c4)): u = -2.1 + 1.4 * i; blob(f, 'paint', (u, d - 0.7, g + 2.05), (0.27, 0.27, 0.36), c, 7, 4); f.tube('paint', [(u, d - 0.7, g + 1.1), (u, d - 0.7, g + 1.8)], 0.02, WHITE, 3)
    t.box('paint', -2.5, 2.5, d + 0.0, d + 0.12, h + 0.3, h + 1.0, 0xc23a5a, ''); word(t, 'KIOSKI VEKKULA', 0, d + 0.14, h + 0.45, 0.36, 0xfff0c0); bulbs(f, [(-2.4 + 0.4 * i, d + 0.14, y) for i in range(13) for y in (h + 0.36, h + 0.94)], BULB, 0.045, (0, 1, 0))
    t = Z.at(-230.85, 7828.9, 90.0); g = 36.9; f = t.small(); stall(t, 5.2, 5.0, 3.1, 0xc4382e, 0xf4efe2, 0xc4382e, 0xf4efe2, 'POPPARITEHDAS', 0xffdc6a, goods=False); h = g + 3.25
    for s in (-1, 1):
        for i in range(5):
            for j in range(3): disc(f, 'paint', (2.61 * s, -2.0 + 0.95 * i + 0.4 * (j % 2), g + 0.55 + 0.95 * j), (s, 0, 0), 0.3, (0xf2cc38, 0xf0a0bc, 0xa6d4ec)[(i + j) % 3], 9)
    t.lathe('paint', 0, -0.4, [(0.85, h), (1.25, h + 1.9)], RED, 12, False); hoop(t, 'paint', 0, -0.4, 0.87, h, 1.27, h + 1.9, 12, (RED, 0xf6f1e4)); hoop(t, 'paint', 0, -0.4, 1.32, h + 1.85, 1.32, h + 2.0, 12, 0xf6f1e4)
    for i in range(15): a = 2.4 * i; r = 0.98 * math.sqrt((i + 0.5) / 15); blob(f if i % 2 else t, 'paint', (r * math.cos(a), -0.4 + r * math.sin(a), h + 2.2 + 0.55 * (1 - r)), (0.34, 0.34, 0.28), (0xf8efc8, 0xf3e2a4)[i % 2], 6, 3)
    for i in range(3): e = f; q = -1.3 + 1.3 * i; e.lathe('paint', q, 1.9, [(0.16, g + 1.08), (0.24, g + 1.5)], (RED, 0xf6f1e4)[i % 2], 7, False); blob(e, 'paint', (q, 1.9, g + 1.52), (0.24, 0.24, 0.16), 0xf6e8b4, 6, 3)


# ---------------------------------------------------------------- the round building and Kehrä on it
def kehra():
    """Shops under a teal band on dark blue columns, red boards over it, the deck with its railing; the wheel of twenty cabins raised on its arm."""
    c = (-256.3, 7859.4); t = Z.at(*c); f = t.small(); r = 17.6; Y = 41.4; a0, a1 = math.radians(163), math.radians(377); n = 44; RB, TL, NV = 0xb03a30, 0x2f9a9c, 0x26386e
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; P = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y); g = lambda a, r: G(c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    for i in range(n):
        a, b = A[i], A[i + 1]; m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0); ga, gb = g(a, r), g(b, r); q = r - 0.9
        t.face('boards', [P(a, r, 39.0), P(b, r, 39.0), P(b, r, Y + 0.1), P(a, r, Y + 0.1)], dim(RB, 0.94 + 0.12 * (i % 2)), o)
        if max(ga, gb) < 39.0:                                                                         # (its ground floor, set back: shop windows, doors, boards between)
            y0 = min(ga, gb) - 0.4; k = i % 4; t.face('paint', [P(a, q, y0), P(b, q, y0), P(b, q, y0 + 0.9), P(a, q, y0 + 0.9)], NV, o); w = y0 + 0.9
            if k in (1, 2): t.face('glass', [P(a, q - 0.12, w), P(b, q - 0.12, w), P(b, q - 0.12, 38.95), P(a, q - 0.12, 38.95)], 0x56687a, o); f.bar('paint', P(a, q - 0.05, w), P(a, q - 0.05, 39.0), 0.08, 0.08, YELLOW, 'az'); f.bar('paint', P(a, q - 0.05, w + 1.35), P(b, q - 0.05, w + 1.35), 0.06, 0.06, YELLOW, 'az')
            else: t.face('boards', [P(a, q, w), P(b, q, w), P(b, q, 39.0), P(a, q, 39.0)], (0xe8b43a, 0xe6dcc0)[k // 3], o)
            t.face('lamp', [P(a, q - 0.1, 39.02), P(b, q - 0.1, 39.02), P(b, r, 39.02), P(a, r, 39.02)], 0xd9a868, (0, 0, -1), True)
        if min(ga, gb) < 39.6:
            t.face('paint', [P(a, r + 0.55, 38.95), P(b, r + 0.55, 38.95), P(b, r + 0.55, 39.6), P(a, r + 0.55, 39.6)], TL, o); t.face('paint', [P(a, r, 39.62), P(b, r, 39.62), P(b, r + 0.55, 39.6), P(a, r + 0.55, 39.6)], dim(TL, 0.85), (0, 0, 1)); t.face('lamp', [P(a, r, 38.95), P(b, r, 38.95), P(b, r + 0.55, 38.95), P(a, r + 0.55, 38.95)], 0xb8a070, (0, 0, -1), True)
            if i % 4 == 0 and ga < 38.4: t.lathe('paint', *P(a, r - 0.05, 0)[:2], [(0.24, ga - 0.3), (0.24, ga + 0.15), (0.17, ga + 0.2), (0.17, 38.7), (0.27, 38.95)], NV, 9, False)
        t.face('paint', [P(a, r + 0.08, Y - 0.05), P(b, r + 0.08, Y - 0.05), P(b, r + 0.08, Y + 0.16), P(a, r + 0.08, Y + 0.16)], 0xf0e6cc, o)
        for h in (0.55, 1.1): (t if h > 1 else f).bar('paint', P(a, r - 0.05, Y + h), P(b, r - 0.05, Y + h), 0.06, 0.06, RED, 'az')
        t.bar('paint', P(a, r - 0.05, Y), P(a, r - 0.05, Y + 1.1), 0.07, 0.07, RED, 'az')
        for e in range(1, 5): x = a + (b - a) * e / 5; f.bar('paint', P(x, r - 0.05, Y + 0.12), P(x, r - 0.05, Y + 1.08), 0.045, 0.02, (0xe0506a, RED)[e % 2], 'az')
        if i % 2 == 0: bulbs(f, [P(m, r + 0.6, 39.28)], BULB, 0.1, [(o[0], o[1], 0.0)])
    ring = [P(a, r, 0)[:2] for a in A]; slab(t, ring, Y - 0.1, Y, 0xa79a88, None, None, toppart='boards')
    for x, w, col in ((205, 'INFO', 0xfff2c4), (252, 'LINNANMÄKI', 0xffe08a), (300, 'PELISALI', 0xffc0d0), (338, 'KEHRÄ', 0xfff2c4)): around(t, w, 0, 0, r + 0.58, 39.08, 0.4, col, x - 360)
    # the ride: its arm raised out of the deck's north side
    p = (-257.2, 7846.6); d = math.degrees(math.atan2(7855.4 - 7846.6, -263.8 + 257.2)); q = Z.at(*p, d); e = q.small(); th = math.radians(47.0); co, si = math.cos(th), math.sin(th); ln = 11.0; H = (ln * co, 0.0, Y + 1.3 + ln * si); XA, YA, NA = (co, 0.0, si), (0.0, 1.0, 0.0), (-si, 0.0, co); AR = 0x2a3f9c
    q.box('metal', -2.4, 1.6, -1.9, 1.9, Y, Y + 0.75, 0x5c6070); q.box('paint', -1.0, 1.0, -1.5, -0.95, Y + 0.7, Y + 2.0, AR); q.box('paint', -1.0, 1.0, 0.95, 1.5, Y + 0.7, Y + 2.0, AR)
    q.bar('paint', (0, 0, Y + 1.3), (H[0] - 0.2, 0, H[2] - 0.2), 1.35, 1.0, AR, 'z'); q.tube('metal', [(3.4, 0.0, Y + 0.6), (ln * 0.62 * co, 0.0, Y + 1.0 + ln * 0.62 * si)], 0.2, 0xc4c8cc, 7); bulbs(e, [(ln * (0.12 + 0.08 * i) * co - 0.56 * si * s * 0, 0.7 * s, Y + 1.3 + ln * (0.12 + 0.08 * i) * si) for i in range(11) for s in (-1, 1)], 0x9fc4ff, 0.11, [(0, s, 0) for i in range(11) for s in (-1, 1)])
    W3 = lambda a, r, h: tuple(H[j] + XA[j] * r * math.cos(a) + YA[j] * r * math.sin(a) + NA[j] * h for j in range(3)); m = 20; COL = (0xd43a8c, 0xd23c3c, 0xee8a2e, 0xf2cc38, 0x55a84c, 0x3a86c8, 0x6a5cc0)
    skin(q, 'paint', [[W3(TAU * i / 12, r_, h) for r_, h in ((1.25, -0.3), (1.25, 0.6), (0.7, 1.1), (0.02, 1.25))] for i in range(12)], 0xe8e4da, lambda i, j: tuple(W3(TAU * i / 12, 1.0, 0.4 * j)[z] - H[z] for z in range(3)), True); bulbs(q, [W3(TAU * i / 10, 0.85, 1.05) for i in range(10)], WARM, 0.12, NA)
    for i in range(m):
        a = TAU * i / m; b = TAU * (i + 1) / m; q.tube('paint', [W3(a, 1.1, 0.25), W3(a, 7.7, 0.1)], 0.075, AR, 4); e.tube('paint', [W3(a, 2.4, -0.55), W3(a, 7.7, 0.0)], 0.055, AR, 3); q.tube('paint', [W3(a, 6.6, 0.1), W3(b, 6.6, 0.1)], 0.07, AR, 4); e.tube('paint', [W3(a, 3.9, 0.15), W3(b, 3.9, 0.15)], 0.045, AR, 3)
        for k in range(1, 6): bulbs(e, [W3(a, 1.6 + k, 0.36)], (0xffd48a, 0xff9ac8, 0x9ad0ff)[(i + k) % 3], 0.085, NA)
        X = tuple(XA[j] * math.cos(a) + YA[j] * math.sin(a) for j in range(3)); V = tuple(-XA[j] * math.sin(a) + YA[j] * math.cos(a) for j in range(3)); col = COL[int(i * 7 / m)]
        crate(q, 'paint', W3(a, 8.45, 0.35), X, V, NA, (0.85, 1.12, 0.42), col); crate(q, 'paint', W3(a, 8.4, 1.05), X, V, NA, (0.62, 1.0, 0.3), 0x2c3440, 'b'); crate(q, 'paint', W3(a, 8.38, 1.42), X, V, NA, (0.72, 1.08, 0.1), mixed(col, 0xffffff, 0.25))
        bulbs(e, [W3(a, 9.32, 0.35)], BULB, 0.13, [X])
    q.box('metal', -4.6, -2.8, 2.4, 4.6, Y, Y + 2.5, 0xe8e2d2); q.box('paint', -4.8, -2.6, 2.2, 4.8, Y + 2.5, Y + 2.7, NV); q.face('glass', [(-2.79, 2.6, Y + 1.0), (-2.79, 4.4, Y + 1.0), (-2.79, 4.4, Y + 2.2), (-2.79, 2.6, Y + 2.2)], 0x5a6a78, (1, 0, 0))
    C = Z.at(-263.6, 7855.2); rail(C, [(10.6 * math.cos(TAU * i / 16), 9.0 * math.sin(TAU * i / 16)) for i in range(11, 21)], 1.05, TEAL, 2.0, 2, y=Y)
    for x, z in ((-246.0, 7850.4), (-243.4, 7853.6), (-246.8, 7855.0), (-249.6, 7847.4), (-243.0, 7857.8), (-247.6, 7859.6)): table(x, z, 0xd8b06a, Y, 4, RED); tent(Z.at(x, z), 0, 0, 1.5, Y + 2.3, Y + 2.85, (RED, 0xf4efe2), 8, 0.2, part='sheet') if int(x * 10) % 2 == 0 else None
    for x, z in ((-240.8, 7862.6), (-250.0, 7863.4), (-257.5, 7863.6), (-270.6, 7862.0)): planter(x, z, 0.7, y=Y)


# ---------------------------------------------------------------- the cart wheel on the deck's edge
def carts():
    """Vankkuripyörä: eight covered wagons on a small wheel."""
    t = Z.at(-240.5, 7861.2, 90.0); f = t.small(); g = 41.4; h, r = g + 5.6, 4.1; BR, GN = 0x6a4028, 0x3f8f4a; ring = lambda q, r, v: (r * math.cos(q), v, h + r * math.sin(q)); m = 8
    for v in (-0.75, 0.75):
        s = 1 if v > 0 else -1; t.tube('paint', [ring(TAU * i / 24, r, v) for i in range(25)], 0.13, BR, 5); disc(t, 'paint', (0, v * 1.2, h), (0, s, 0), 1.0, BR, 14); disc(t, 'paint', (0, v * 1.22, h), (0, s, 0), 0.6, 0xd8a24a, 12); bulbs(f, [ring(TAU * i / 32, r, v + 0.15 * s) for i in range(32)] + [ring(TAU * i / 10, 0.82, v * 1.24) for i in range(10)], WARM, 0.09, (0, s, 0))
        for i in range(m): t.bar('paint', ring(TAU * i / m, 0.9, v), ring(TAU * i / m, r, v), 0.14, 0.16, GN, 'az')
        for u in (-2.4, 2.4): t.bar('paint', (u, v * 2.4, g), (0, v * 1.5, h), 0.26, 0.26, BR, 'z')
    t.tube('paint', [(0, -1.3, h), (0, 1.3, h)], 0.2, IRON, 7); t.box('boards', -4.6, 4.6, -2.1, 2.1, g, g + 0.3, 0x8a6444)
    for i in range(m):
        u, _, y = ring(TAU * i / m, r, 0); t.bar('paint', (u, -0.75, y), (u, 0.75, y), 0.1, 0.1, IRON, 'az'); y -= 1.55; t.box('boards', u - 0.72, u + 0.72, -0.5, 0.5, y, y + 0.5, (0x8a5a36, 0x7c4e30)[i % 2], '')
        N = [[(u + x, 0.56 * math.cos(math.pi * j / 5), y + 0.45 + 0.95 * math.sin(math.pi * j / 5)) for x in (-0.72, 0.72)] for j in range(6)]
        for j in range(5): t.face('sheet', [N[j][0], N[j][1], N[j + 1][1], N[j + 1][0]], dim(0xf4ead0, 0.9 + 0.1 * (j % 2)), (0, math.cos(math.pi * (j + 0.5) / 5), math.sin(math.pi * (j + 0.5) / 5)))
        for q in (-1, 1):
            t.face('lamp', [(u + 0.6 * q, 0.5, y + 0.5), (u + 0.6 * q, -0.5, y + 0.5), (u + 0.6 * q, -0.4, y + 1.1), (u + 0.6 * q, 0.4, y + 1.1)], 0xd9a64a, (q, 0, 0), True)
            for w in (-0.45, 0.45): disc(f, 'paint', (u + w, 0.56 * q, y + 0.05), (0, q, 0), 0.27, 0xd8b06a, 9); disc(f, 'paint', (u + w, 0.575 * q, y + 0.05), (0, q, 0), 0.09, BR, 6)
        t.tube('paint', [(u, 0, y + 1.38), (u, 0, y + 1.6)], 0.05, IRON, 4)
    e = Z.face_to(-238.6, 7861.2, -225.0, 7861.0); e.box('paint', -2.2, 2.2, 0.0, 0.1, g + 1.2, g + 1.75, BR); word(e, 'VANKKURIPYÖRÄ', 0, 0.12, g + 1.33, 0.27, 0xffdc9a)


# ---------------------------------------------------------------- the bumper cars' hall under the wheel, its canopy and its name
def autorata():
    """The red boarded round under the big wheel, its terrace; the way in through a painted road; the cars on their floor; the glass gables with the name in lamps."""
    c = (-279.4, 7877.1); t = Z.at(*c); f = t.small(); r, Y = 12.0, 41.45; P = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y); g = lambda a, r=12.0: G(c[0] + r * math.cos(a), c[1] + r * math.sin(a)); a0, a1 = math.radians(186), math.radians(348); n = 34; D0, D1 = 296.0, 330.0
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; m = (a + b) / 2; o = (math.cos(m), math.sin(m), 0); y0 = min(g(a), g(b)) - 0.5
        if D0 < math.degrees(m) < D1: y0 = 41.0
        t.face('boards', [P(a, r, y0), P(b, r, y0), P(b, r, Y + 0.05), P(a, r, Y + 0.05)], (0xb23a30, 0xa83428)[i % 2], o)
        for q in range(2): x = a + (b - a) * (q + 0.5) / 2; f.bar('paint', P(x, r + 0.04, max(y0, g(x) - 0.2)), P(x, r + 0.04, Y), 0.1, 0.08, 0xc8483c, 'az')
        t.bar('paint', P(a, r - 0.02, Y + 1.08), P(b, r - 0.02, Y + 1.08), 0.07, 0.07, RED, 'az'); f.bar('paint', P(a, r - 0.02, Y + 0.55), P(b, r - 0.02, Y + 0.55), 0.05, 0.05, RED, 'az'); t.bar('paint', P(a, r - 0.02, Y), P(a, r - 0.02, Y + 1.1), 0.07, 0.07, RED, 'a')
        bulbs(f, [P(m, r + 0.07, Y - 0.12)], WARM, 0.09, [(o[0], o[1], 0.0)])
    ring = [P(a0 + (a1 - a0) * i / n, r, 0)[:2] for i in range(n + 1)]; slab(t, ring, Y - 0.12, Y, 0xa59c90, 0xf0e6cc, None, toppart='pavers')
    S.wall(*[(c[0] + r * math.cos(a0 + (a1 - a0) * i / 10), c[1] + r * math.sin(a0 + (a1 - a0) * i / 10)) for i in range(11)], top=Y + 1.0, both=True)
    # the hall's front, built out before the round (the hill fills what lies behind it): a dark shining floor on a step, the ceiling's lamps, the painted town on the wall, the cars
    m = math.radians((D0 + D1) / 2); q = Z.at(c[0] + (r + 2.1) * math.cos(m), c[1] + (r + 2.1) * math.sin(m), math.degrees(m) - 90.0); qs = q.small(); w = 3.5; fl = 38.82; ce = 41.2; B = -2.05
    q.box('paint', -w - 0.9, w + 0.9, B - 0.1, 0.5, 36.9, fl, 0x4a4c56, 'bt'); q.face('paint', [(-w, 0.5, fl), (w, 0.5, fl), (w, B, fl), (-w, B, fl)], 0x30323c, (0, 0, 1)); q.box('paint', -w - 0.95, w + 0.95, 0.46, 0.56, fl - 0.16, fl, YELLOW, 'b')
    for i in range(3): q.box('concrete', -1.6, 1.6, 0.5 + 0.34 * i, 0.84 + 0.34 * i, 37.2, fl - 0.24 * (i + 1), 0x9a948c, 'bn')
    for k_ in range(7): u0, u1 = -w + k_, -w + k_ + 1; q.face('lamp', [(u0, B, fl), (u1, B, fl), (u1, B, ce), (u0, B, ce)], lambda u, v, y, k_=k_: dim((0x4a3a8a, 0x2f5a9a)[k_ % 2] if y < fl + 1 else (0x8a3a7c, 0xa84a5a)[k_ % 2], 0.8), (0, 1, 0), True)
    for i in range(12): u0 = -w + 0.05 + 0.58 * i; qs.face('lamp', [(u0, B + 0.03, fl + 0.25), (u0 + 0.2, B + 0.03, fl + 0.25), (u0 + 0.38, B + 0.03, fl + 0.5), (u0 + 0.2, B + 0.03, fl + 0.75), (u0, B + 0.03, fl + 0.75), (u0 + 0.18, B + 0.03, fl + 0.5)], 0xf0eaf4, (0, 1, 0), True)
    for u, y, n_, col in ((-2.4, 1.6, 4, 0xffb62e), (-0.9, 1.75, 3, 0xff5a3a), (0.5, 1.6, 9, 0xff4a4a), (2.0, 1.7, 4, 0xffb62e)): disc(qs, 'lamp', (u, B + 0.03, fl + y), (0, 1, 0), 0.42, col, n_, True); disc(qs, 'lamp', (u, B + 0.04, fl + y), (0, 1, 0), 0.27, (0xfff0d8, 0x2a2430)[n_ == 4], n_, True)
    for s in (-1, 1): q.face('lamp', [(w * s, 0, fl), (w * s, B, fl), (w * s, B, ce), (w * s, 0, ce)], lambda u, v, y: 0x5a3a78, (-s, 0, 0), True); q.face('boards', [((w + 0.85) * s, -0.3, 36.9), ((w + 0.85) * s, B - 0.6, 36.9), ((w + 0.85) * s, B - 0.6, Y), ((w + 0.85) * s, -0.3, Y)], 0xa83428, (s, 0, 0))
    q.face('lamp', [(-w, 0, ce), (w, 0, ce), (w, B, ce), (-w, B, ce)], 0x24222c, (0, 0, -1), True); q.face('concrete', [(-w - 0.88, -0.2, Y - 0.03), (w + 0.88, -0.2, Y - 0.03), (w + 0.88, B - 1.6, Y - 0.03), (-w - 0.88, B - 1.6, Y - 0.03)], 0x8a8684, (0, 0, 1))
    for i in range(5):
        for j in range(2): disc(qs, 'lamp', (-2.8 + 1.4 * i, -0.6 - 0.9 * j, ce - 0.03), (0, 0, -1), 0.17, (0xfff0c8, 0xff8ab8, 0x8ac8ff, 0xffd060)[(i + j) % 4], 6, True)
    for u, v, d, col, dot in ((-2.35, -0.95, 62, ORANGE, None), (-0.1, -1.0, 118, 0x38a8a0, None), (2.25, -0.95, 75, 0xf0eee6, RED)): toycar(q, u, v, fl, d, col, 1.9, 1.15, BLACK, IRON, dot); qs.bar('paint', (u, v, fl + 0.5), (u, v, ce), 0.05, 0.05, 0xd8d8dc, 'az')
    toycar(q, 3.0, 2.1, gy(q, 3.0, 2.1), 205, 0xf0c22e, 1.9, 1.15, BLACK, IRON, None); S.solid(*[q.P(0, -0.8)[k_] + O[k_] for k_ in (0, 1)], math.degrees(m) - 90.0, 4.4, 1.4, 42.0)
    # the way in: a frame like a road, the town's skyline over it, red letters, a traffic light
    q.box('paint', -w - 0.9, -w, -0.3, 0.5, 37.0, 42.4, 0x6e7078); q.box('paint', w, w + 0.9, -0.3, 0.5, 37.0, 42.4, 0x6e7078); q.box('paint', -w - 0.9, w + 0.9, -0.3, 0.5, 41.0, 42.4, 0x6e7078)
    for s in (-1, 1):
        for i in range(5): y = 37.9 + 0.75 * i; qs.face('paint', [(s * (w + 0.45) - 0.06, 0.515, y), (s * (w + 0.45) + 0.06, 0.515, y), (s * (w + 0.45) + 0.06, 0.515, y + 0.4), (s * (w + 0.45) - 0.06, 0.515, y + 0.4)], WHITE, (0, 1, 0))
    word(q, 'AUTORATA', 0, 0.53, 41.3, 0.86, 0xff4a3a); bulbs(qs, [(-4.2 + 0.6 * i, 0.54, y) for i in range(15) for y in (41.12, 42.3)], BULB, 0.07, (0, 1, 0)); x = -4.2; rr = random.Random(4)
    while x < 4.0:
        d = rr.uniform(0.7, 1.15); h = rr.uniform(0.9, 2.1); col = rr.choice((0xf0c640, 0x3a86c8, 0xe77f2c, 0x4aa89a, 0xd65a9a, 0xf0e4c6)); q.box('paint', x, x + d, -0.1, 0.25, 42.4, 42.4 + h, col, 'b')
        if rr.random() < 0.6: q.face('paint', [(x - 0.05, 0.26, 42.4 + h), (x + d + 0.05, 0.26, 42.4 + h), (x + d / 2, 0.26, 42.95 + h)], rr.choice((0xb23a30, 0x6a4a8a)), (0, 1, 0))
        for i in range(int(h / 0.5)):
            for j in (0.28, 0.72): qs.face('lamp', [(x + d * j - 0.1, 0.262, 42.55 + 0.5 * i), (x + d * j + 0.1, 0.262, 42.55 + 0.5 * i), (x + d * j + 0.1, 0.262, 42.83 + 0.5 * i), (x + d * j - 0.1, 0.262, 42.83 + 0.5 * i)], 0xffe6a0, (0, 1, 0), True)
        x += d + 0.03
    e = q.turn((-4.95, 0.9), 0.0); e.tube('paint', [(0, 0, gy(q, -4.95, 0.9) - 0.2), (0, 0, 40.2)], 0.07, IRON, 5); e.box('paint', -0.2, 0.2, -0.14, 0.14, 40.1, 41.15, BLACK, '')
    for y, col in ((40.95, 0xff4a3a), (40.63, 0xffc83a), (40.31, 0x58e070)): disc(e, 'lamp', (0, 0.15, y), (0, 1, 0), 0.11, col, 7, True)
    # the glass gables over the terrace's front, the name in lamps
    k = Z.at(-281.9, 7864.3, 168.5); ks = k.small(); ST, CR = 0x9fb0b4, 0xefe6cf; hw, ev, rd = 5.1, 45.0, 47.6; V = [0.0, -2.7, -5.4, -8.1, -10.6]
    for i, v in enumerate(V):
        for s in (-1, 1): y0 = max(gy(k, s * hw, v) - 0.3, 36.0); k.tube('paint', [(s * hw, v, y0), (s * hw, v, ev)], 0.13, CR, 7); k.bar('paint', (s * hw, v, ev), (0, v, rd), 0.13, 0.18, ST, 'az')
        k.bar('paint', (-hw, v, ev), (hw, v, ev), 0.09, 0.12, ST, 'az')
        for s in (-1, 1): ks.bar('paint', (s * hw * 0.5, v, ev), (s * hw * 0.5, v, (ev + rd) / 2), 0.07, 0.07, ST, 'az')
    for s in (-1, 1):
        for j in range(4):
            x0, x1 = s * hw * (1 - j / 4), s * hw * (1 - (j + 1) / 4); y0, y1 = ev + (rd - ev) * j / 4, ev + (rd - ev) * (j + 1) / 4
            for v0, v1 in zip(V, V[1:]): k.face('glass', [(x0, v0, y0 + 0.16), (x0, v1, y0 + 0.16), (x1, v1, y1 + 0.16), (x1, v0, y1 + 0.16)], 0x90a8b8, (s * (rd - ev), 0, hw))
            ks.bar('paint', (x0, V[0], y0 + 0.08), (x0, V[-1], y0 + 0.08), 0.05, 0.08, ST, 'az')
    k.bar('paint', (0, 0.2, rd + 0.1), (0, V[-1] - 0.2, rd + 0.1), 0.14, 0.14, ST, '')
    for i in range(1, 4): swag(k, (-hw, V[i], ev - 0.1), (hw, V[i], ev - 0.1), 0.4, 0.55, WARM)
    for o, col in (((0.07, 0.22, -0.07), 0xe83a86), ((-0.05, 0.24, 0.05), 0xe83a86)): word(k, 'Rinkeli', o[0], o[1], ev - 0.35 + o[2], 1.75, col, font=SCRIPT)
    word(k, 'Rinkeli', 0, 0.3, ev - 0.35, 1.75, 0xfff6e4, font=SCRIPT); bulbs(ks, [(s * hw * (1 - i / 11), 0.12, ev + 0.12 + (rd - ev) * i / 11) for i in range(12) for s in (-1, 1)], (0xffe9b8, 0xff9ac8), 0.085, (0, 1, 0))
    for s in (-1, 1): p = k.P(s * hw, 0); Z.post(p[0] + O[0], p[1] + O[1], 0.2, 7)
    # the cream walls of the stair on the west side
    e = Z.at(-289.6, 7866.4, 62.0); n = 14
    for i in range(n): y = 37.0 + (41.2 - 37.0) * (i + 1) / n; e.box('concrete', 0.55 * i, 0.55 * (i + 1), -1.0, 1.0, y - 0.4, y, 0xb4b0a8, 'be')
    for v in (-1.12, 1.12): e.face('plaster', [(-0.2, v, 35.6), (7.9, v, 35.6), (7.9, v, 42.1), (-0.2, v, 38.0)], CREAM, (0, 1 if v > 0 else -1, 0)); e.face('plaster', [(-0.2, v * 0.92, 36.5), (7.9, v * 0.92, 39.6), (7.9, v * 0.92, 42.1), (-0.2, v * 0.92, 38.0)], CREAM, (0, -1 if v > 0 else 1, 0)); e.bar('paint', (-0.25, v * 0.96, 38.02), (7.95, v * 0.96, 42.12), 0.24, 0.1, 0xc8483c, '')


# ---------------------------------------------------------------- the witches' hotel
def hotel():
    """Hotelli Kyöpelinvuori: crooked weathered boards in violet light, shingled gables, two witches' hats on turrets, trees for its porch's pillars."""
    h = Z.at(-284.7, 7847.0, -90.0); f = h.small(); g = 36.5; rr = random.Random(13); LV, MG = 0x9a6ae0, 0xe07ad8; WD = (0x8a7a86, 0x7c6c7a, 0x96868e); SH = (0x56647e, 0x4a5870, 0x64728c, 0x505e78)
    def planks(t, u0, u1, y0, y1, v, a=LV, b=MG, k=1.0, part='lamp', holes=(), row=0.27, gable=None):
        """Loose boards, each a little askew and in its own light; holes: (u0, u1, top) left open; gable: (peak u, peak y) they are cut to."""
        n = max(1, round((y1 - y0) / row))
        for j in range(n):
            ya, yb = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n - 0.025; m = (ya + yb) / 2; e0, e1 = u0, u1
            if gable and m > gable[2]: q = (m - gable[2]) / (gable[1] - gable[2]); e0, e1 = u0 + (gable[0] - u0) * q, u1 - (u1 - gable[0]) * q
            u = e0
            while u < e1 - 0.05:
                w = min(e1 - u, rr.uniform(0.7, 2.2)); w = e1 - u if e1 - u - w < 0.35 else w; p0, p1 = u, u + w
                for a_, b_, t_ in holes:
                    if m < t_ and p0 < b_ and p1 > a_: p0, p1 = (p0, a_) if p0 < a_ else (b_, max(b_, p1))
                if p1 - p0 > 0.06:
                    s0, s1 = rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03); lum = rr.uniform(0.62, 1.0) * k * (0.62 + 0.38 * math.exp(-((m - y0) / 2.6) ** 2)); q = mixed(a, b, min(1.0, max(0.0, 0.5 + 0.5 * math.sin(u * 0.9 + 1.3)))); q = mixed(q, 0xf0d8e8, rr.uniform(0.05, 0.4))
                    t.face(part, [(p0, v + 0.02, ya + s0), (p1, v + 0.02, ya + s1), (p1, v + 0.02, yb + s1), (p0, v + 0.02, yb + s0)], dim(q, lum * 0.62), (0, 1, 0), part == 'lamp')
                u += w
    def shingles(t, a, b, c, d, rows, cols, out):
        """A roof of shingles over a, b (its eave) and d, c (its ridge): rows of short pieces in their own greys, each row a little over the one under it."""
        P = lambda s, q: tuple((a[j] + (b[j] - a[j]) * s) * (1 - q) + (d[j] + (c[j] - d[j]) * s) * q for j in range(3)); l = math.sqrt(sum(x * x for x in out)); o = tuple(x / l for x in out)
        for j in range(rows):
            for i in range(cols):
                s0, s1 = i / cols, (i + 1) / cols; q0 = max(0.0, (j - 0.12 - 0.12 * ((i * 7 + j * 3) % 3) / 2) / rows); q1 = (j + 1) / rows; p = [P(s0, q0), P(s1, q0), P(s1, q1), P(s0, q1)]; e = 0.05 + 0.02 * ((i + j) % 2)
                t.face('paint', [tuple(p[z][x] + o[x] * (e if z < 2 else 0.0) for x in range(3)) for z in range(4)], dim(SH[(i * 5 + j * 3 + (i * j) % 3) % 4], 0.9 + 0.16 * rr.random()), out)
    # its body: grey sides and the flat roof behind
    house([(-289.0, 7835.9), (-306.4, 7835.7), (-306.4, 7839.2), (-308.9, 7839.2), (-308.9, 7855.1), (-306.7, 7855.2), (-306.7, 7860.7), (-287.5, 7860.8), (-287.5, 7857.0), (-289.0, 7857.0)], 41.6, 0x6a5f62, 'boards', None, 0x5a5e66, 0.3, 0x4a4448)
    h.box('boards', -10.0, 11.0, -4.6, -0.25, g - 0.6, 40.4, 0x4a4050, 'bt'); DOOR = (1.5, 2.9, 39.0); planks(h, -10.0, 11.0, g + 0.05, 40.2, -0.24, holes=((DOOR[0] - 0.1, DOOR[1] + 0.1, 39.1), (-8.7, -7.7, 38.9), (-0.9, 0.3, 38.8), (6.6, 7.8, 38.8)))
    for u in (-9.95, -6.9, -4.0, -1.2, 1.15, 3.3, 5.9, 8.4, 10.95): f.bar('paint', (u, -0.16, g - 0.2), (u + rr.uniform(-0.1, 0.1), -0.16, 40.2), 0.2, 0.12, dim(0x9a7ab0, 0.8), 'az')
    for a, b in ((-8.7, -7.7), (-0.9, 0.3), (6.6, 7.8)):                                              # (broken windows, a green light behind)
        f.face('lamp', [(a, -0.23, g + 0.95), (b, -0.23, g + 0.95), (b, -0.23, 38.85), (a, -0.23, 38.85)], lambda u, v, y: 0x6a8a2a if y > 38 else 0x3a5a22, (0, 1, 0), True); planks(f, a - 0.05, b + 0.05, g + 0.05, g + 0.98, -0.24)
        for s in range(3): f.bar('paint', (a - 0.15, -0.15, g + 1.15 + 0.6 * s), (b + 0.15, -0.14, g + 1.0 + 0.6 * s + 0.3 * (s % 2)), 0.03, 0.17, 0x9a7ab0, '')
    a, b, t_ = DOOR; h.face('lamp', [(a, -0.8, g), (b, -0.8, g), (b, -0.8, t_), (a, -0.8, t_)], lambda u, v, y: 0x3a2a5a if y > 38 else 0x6a4a2a, (0, 1, 0), True); swag(h, (a, 0.0, t_ + 0.1), (b, 0.0, t_ + 0.1), 0.1, 0.18, WARM, 0.05, False)
    for u in (a - 0.12, b + 0.12): h.box('paint', u - 0.12, u + 0.12, -0.8, 0.05, g - 0.1, t_ + 0.15, 0x8a6a3a, 'b'); bulbs(f, [(u, 0.07, g + 0.3 + 0.28 * i) for i in range(9)], 0xffd070, 0.055, (0, 1, 0))
    for s in (-1, 1): h.face('paint', [((a + b) / 2, 1.1, 40.1), ((a + b) / 2 + 1.35 * s, 1.1, 39.35), ((a + b) / 2 + 1.35 * s, -0.2, 39.35), ((a + b) / 2, -0.2, 40.1)], SH[1], (0.75 * s, 0, 1.35)); h.bar('paint', ((a + b) / 2, 1.12, 40.08), ((a + b) / 2 + 1.35 * s, 1.12, 39.32), 0.1, 0.16, 0x6a4a34, '')
    word(h, 'SISÄÄN', (a + b) / 2, 1.0, 39.24, 0.34, 0x7af04a); h.box('paint', (a + b) / 2 - 0.95, (a + b) / 2 + 0.95, 0.85, 0.98, 39.14, 39.68, 0x33243c); f.box('paint', 3.7, 4.7, -0.2, -0.12, g + 0.9, g + 2.5, 0xe8c23a); [f.box('paint', 3.85, 4.55, -0.12, -0.1, g + 1.1 + 0.2 * i, g + 1.16 + 0.2 * i, 0x5a4420) for i in range(6)]
    # the balcony over it with its rail and the branches under, the signboard
    h.box('boards', -10.2, 11.1, -4.6, 1.45, 40.25, 40.5, 0x5a4a56, 'b'); ceiling(h, [(-10.2, -0.2, 40.24), (11.1, -0.2, 40.24), (11.1, 1.45, 40.24), (-10.2, 1.45, 40.24)], (0.4, 0.6, 40.24), 0x9a62c8, 0.3, 0.62)
    n = 42
    for i in range(n + 1): u = -10.1 + 21.1 * i / n; f.lathe('paint', u, 1.38, [(0.04, 40.5), (0.075, 40.72), (0.035, 40.95), (0.06, 41.15), (0.04, 41.3)], dim(0xb8a0c8, 0.85 + 0.15 * (i % 2)), 5, False)
    h.bar('paint', (-10.2, 1.38, 41.34), (11.1, 1.38, 41.34), 0.13, 0.1, 0xa88ab8, ''); swag(h, (-10.1, 1.5, 41.2), (0.4, 1.5, 41.2), 0.5, 0.45, 0xffb050); swag(h, (0.4, 1.5, 41.2), (11.0, 1.5, 41.2), 0.5, 0.45, 0xffb050)
    BK, MS = 0x5a4634, 0x6a7a34
    for u in (-6.2, -0.4, 6.6):                                                                       # (gnarled trunks, their boughs under the balcony)
        y0 = gy(h, u, 1.5) - 0.3; net = [[(u + 0.22 * math.sin(y * 1.7 + u) + r_ * (1 + 0.16 * math.sin(3 * TAU * i / 9 + y)) * math.cos(TAU * i / 9), 1.35 + 0.12 * math.cos(y * 2.1) + r_ * (1 + 0.16 * math.sin(3 * TAU * i / 9 + y)) * math.sin(TAU * i / 9), y) for y, r_ in ((y0, 0.72), (y0 + 0.5, 0.46), (y0 + 1.4, 0.36), (y0 + 2.4, 0.33), (y0 + 3.2, 0.4), (y0 + 3.9, 0.62))] for i in range(9)]
        skin(h, 'paint', net, lambda i, j: (BK, dim(BK, 1.25), MS)[(i * 2 + j) % 3 if j > 2 else (i % 2)], lambda i, j: (math.cos(TAU * i / 9), math.sin(TAU * i / 9), 0.0), True); p = h.P(u, 1.35); Z.post(p[0] + O[0], p[1] + O[1], 0.5, 4)
        for i in range(7): s = rr.uniform(-1, 1); b_ = rr.uniform(1.4, 3.0); h.tube('paint', [(u + 0.1 * s, 1.5, y0 + 3.0), (u + 0.5 * b_ * s, 1.7 + 0.1 * i, 39.85 + 0.2 * rr.random()), (u + b_ * s, 1.75 + 0.08 * i, 40.0 + 0.5 * rr.random())], 0.1 - 0.008 * i, (BK, MS)[i % 2], 4)
        bulbs(f, [(u + 0.5, 2.0, g + 0.15), (u - 0.5, 2.0, g + 0.15)], 0xd8ff8a, 0.1); f.face('glow', [(u - 0.7, 1.9, g + 0.1), (u + 0.7, 1.9, g + 0.1), (u + 0.35, 1.75, 39.6), (u - 0.35, 1.75, 39.6)], lambda u_, v, y: 0x5a6a1a if y < 38 else 0x101404, (0, 1, 0), True)
    h.box('boards', -5.9, -0.8, 1.5, 1.62, 39.5, 40.35, 0x3a2a4a, ''); word(h, 'HOTELLI KYÖPELINVUORI', -3.35, 1.64, 39.75, 0.33, 0xb8f04a)
    # the upper floor: its long roof, the gabled house, two dormers, the tall gable, the turrets
    v0 = -1.3; h.box('boards', -9.6, 10.6, -4.6, v0, 40.5, 42.8, 0x54465a, 'bt'); planks(h, -9.6, 10.6, 40.5, 42.75, v0 + 0.02, k=0.8); W_ = lambda u: 0.16 * math.sin(u * 0.8) + 0.08 * math.sin(u * 2.1)
    for i in range(6): a, b = -9.9 + 20.8 * i / 6, -9.9 + 20.8 * (i + 1) / 6; shingles(h, (a, v0 + 0.55, 42.55), (b, v0 + 0.55, 42.55), (b, -3.9, 44.35 + W_(b)), (a, -3.9, 44.35 + W_(a)), 7, 5, (0, 1.8, 2.7)); h.face('paint', [(a, -3.9, 44.35 + W_(a)), (b, -3.9, 44.35 + W_(b)), (b, -6.2, 41.9), (a, -6.2, 41.9)], SH[1], (0, -1, 1))
    for e in (-9.9, 10.9): h.face('boards', [(e, v0 + 0.5, 42.5), (e, -6.2, 41.9), (e, -3.9, 44.3 + W_(e))], 0x54465a, (e, 0, 0)); h.face('boards', [(e * 0.97, v0, 40.4), (e * 0.97, -4.7, 40.4), (e * 0.97, -4.7, 42.6), (e * 0.97, v0, 42.6)], 0x54465a, (e, 0, 0))
    def gable(u0, u1, eave, peak, pu, vf, back, foot=40.5, win=None, trim=0xc89ad0, over=0.3, sag=0.25, cols=5):
        planks(h, u0, u1, foot, peak - 0.05, vf, k=0.95, gable=(pu, peak, eave)); h.face('boards', [(u0, vf - 0.02, foot), (u1, vf - 0.02, foot), (u1, vf - 0.02, eave), (pu, vf - 0.02, peak), (u0, vf - 0.02, eave)], 0x43364c, (0, 1, 0))
        for s, e in ((-1, u0), (1, u1)):
            h.face('boards', [(e, vf, foot), (e, back, foot), (e, back, eave), (e, vf, eave)], 0x54465a, (s, 0, 0)); d = peak - eave; w = abs(e - pu); x, y = e + s * over, eave - over * d / w; m = ((x + pu) / 2, (y + peak) / 2 - sag)
            rows = max(2, round(math.hypot(d, w) / 0.75)); shingles(h, (x, vf + 0.45, y), (x, back, y), (m[0], back, m[1]), (m[0], vf + 0.45, m[1]), rows, cols, (s * d, 0, w)); shingles(h, (m[0], vf + 0.45, m[1]), (m[0], back, m[1]), (pu, back, peak + 0.06), (pu, vf + 0.45, peak + 0.06), rows, cols, (s * d, 0, w))
            for p, q in (((x, y), m), (m, (pu, peak + 0.1))): h.bar('paint', (p[0], vf + 0.47, p[1] - 0.06), (q[0], vf + 0.47, q[1] - 0.06), 0.09, 0.2, trim, '')
        if win: a, b, c, d, col = win; h.face('lamp', [(a, vf + 0.05, c), (b, vf + 0.05, c), (b, vf + 0.05, d - 0.35), ((a + b) / 2, vf + 0.05, d), (a, vf + 0.05, d - 0.35)], col, (0, 1, 0), True); [f.bar('paint', p, q, 0.05, 0.09, trim, '') for p, q in (((a, vf + 0.07, c), (a, vf + 0.07, d - 0.35)), ((b, vf + 0.07, c), (b, vf + 0.07, d - 0.35)), ((a, vf + 0.07, c), (b, vf + 0.07, c)), (((a + b) / 2, vf + 0.07, c), ((a + b) / 2, vf + 0.07, d)), ((a, vf + 0.07, d - 0.35), ((a + b) / 2, vf + 0.07, d)), ((b, vf + 0.07, d - 0.35), ((a + b) / 2, vf + 0.07, d)))]
    gable(-6.4, -2.9, 43.2, 45.6, -4.95, -0.35, -3.9, win=(-5.35, -4.4, 40.9, 42.9, 0xd8a040)); gable(-2.4, -0.9, 42.2, 43.2, -1.6, -0.7, -2.6, win=(-2.05, -1.25, 41.1, 42.3, 0x8a7ae0), cols=2, sag=0.08); gable(-0.5, 1.0, 42.1, 43.1, 0.3, -0.7, -2.6, win=(-0.15, 0.65, 41.1, 42.2, 0x8a7ae0), cols=2, sag=0.08)
    gable(1.0, 6.2, 41.3, 46.7, 3.3, -0.1, -4.4, win=(2.5, 4.3, 40.7, 42.5, 0xe8a84a), sag=0.5, cols=6); f.lathe('paint', 3.3, 0.3, [(0.12, 46.6), (0.16, 47.0), (0.05, 47.4), (0.02, 48.3)], 0x6a4a4a, 5, False)
    for a, b in ((2.6, 3.1), (3.5, 4.0)): f.face('lamp', [(a, -0.03, 43.5), (b, -0.03, 43.5), (b, -0.03, 44.3), (a, -0.03, 44.3)], 0xf0c24a, (0, 1, 0), True)
    bulbs(f, [(2.6 + 0.2 * (i % 9), -0.02, 41.7 + 0.25 * (i // 9) + 0.06 * (i % 2)) for i in range(27)], 0xffc060, 0.05, (0, 1, 0))
    for u, o, k in ((-8.3, -1, 1.0), (8.9, 1, 1.12)):                                                 # (the witches' hats)
        w = 0.98; y1 = 43.3 if o < 0 else 43.6; v = -0.65
        for q in range(4): e = h.turn((u, v), 90.0 * q); e.face('boards', [(-w, w, 40.5), (w, w, 40.5), (w, w, y1), (-w, w, y1)], 0x4c3e54, (0, 1, 0)); planks(e, -w, w, 40.5, y1, w + 0.01, k=0.7) if q in (1, 3) else None
        for j in range(8):
            for i in range(4): a = -0.62 + 0.31 * i + 0.155 * (j % 2); y = 40.75 + 0.33 * j; f.face('lamp', [(u + a - 0.02, v + w + 0.05, y), (u + a + 0.3, v + w + 0.05, y), (u + a + 0.3, v + w + 0.05, y + 0.22), (u + a + 0.14, v + w + 0.05, y + 0.31), (u + a - 0.02, v + w + 0.05, y + 0.22)], (0xf0b23a, 0xd8922a, 0xffcc58)[(i + j) % 3], (0, 1, 0), True)
        for s in (-1, 1): h.box('paint', u + s * w * 0.86 - 0.12, u + s * w * 0.86 + 0.12, v + w, v + w + 0.1, 40.5, y1, 0xb8862e, 'b')
        N_ = 14; prof = ((1.95, y1 - 0.25, 0.0), (1.3, y1 + 0.35, 0.0), (0.86, y1 + 1.1, 0.03), (0.55, y1 + 1.9, 0.1), (0.3, y1 + 2.7, 0.27), (0.14, y1 + 3.4, 0.55), (0.02, y1 + 4.0, 1.0))
        net = [[(u + s_ * -o * k * 0.9 + r_ * k * math.cos(TAU * i / N_), v + r_ * k * math.sin(TAU * i / N_), y) for r_, y, s_ in prof] for i in range(N_)]; skin(h, 'paint', net, lambda i, j: (0x6a5240, 0x57412f, 0x7a624c)[(i + (j > 2)) % 3], lambda i, j: (math.cos(TAU * i / N_), math.sin(TAU * i / N_), 0.55), True); ceiling(h, [net[i][0] for i in range(N_)], (u, v, y1), 0x9a6ad0, 0.4, 0.7)
    # stones and benches of logs before it
    for i in range(16):
        u = -9.4 + 1.25 * i
        if 0.6 < u < 4.0: continue
        blob(f, 'paint', (u, 0.35 + 0.2 * (i % 3), g + 0.1), (0.5, 0.35, 0.34), (0x7a7680, 0x68646e, 0x8a868e)[i % 3], 6, 3, -0.4)
    for u in (-3.4, 5.2, 9.2): e = f.turn((u, 3.6), 4.0); e.tube('paint', [(-1.2, 0, gy(e) + 0.42), (1.2, 0, gy(e) + 0.42)], 0.2, 0x7a5a40, 7); [e.tube('paint', [(a, 0, gy(e) - 0.1), (a, 0, gy(e) + 0.3)], 0.16, 0x5a4230, 6) for a in (-0.8, 0.8)]


# ---------------------------------------------------------------- Taiga
def taiga():
    """The launch's long shed, the shop of dark timber, the round station under its grown roof with the name in orange."""
    BT = (0x4a3c34, 0x574740, 0x3f342e)
    def battens(W, l, g, y1, step=0.45):
        for i in range(int(l / step)): s = step * (i + 0.5); W.box('paint', s - 0.05, s + 0.05, 0, 0.07, g - 0.2, y1, BT[i % 3], 'bt')
    house([(-270.9, 7813.4), (-303.9, 7799.2), (-306.5, 7805.4), (-273.6, 7819.5)], 36.2, TIMBER, 'boards', None, 0x6a6e74, 0.3, 0x3a3230)
    def lit(W, l, g):
        n = max(1, round(l / 3.2)); W.zone(g - 0.5, g + 0.4, 0x4a4a4e, 'paint')
        for i in range(n): W.shop(l * (i + 0.5) / n, l / n - 0.9, g, g + 2.7, 2, 0x2c2826, 0.15, 0.4, None, 0.85, False)
        for i in range(n): W.win(l * (i + 0.5) / n, l / n - 1.2, g + 3.6, g + 4.7, (3, 1), frame=0x2c2826, sill=None, lit=False)
        W.box('paint', 0, l, 0, 0.12, g + 3.0, g + 3.25, ORANGE)
    house([(-300.4, 7827.4), (-309.2, 7825.4), (-310.7, 7834.1), (-307.0, 7834.1), (-307.0, 7835.7), (-295.8, 7835.7), (-295.2, 7830.6), (-296.4, 7828.3)], 42.3, TIMBER, 'boards', {0: lit, 7: lit, 6: lit}, 0x64686e, 0.35, 0x3a3230)
    c = (-276.5, 7826.4); t = Z.at(*c); f = t.small(); Y = 42.45; FL = 38.15
    out = [L(*p) for p in ((-270.9, 7813.4), (-267.7, 7815.2), (-264.6, 7818.4), (-262.9, 7822.6), (-262.5, 7826.6), (-263.4, 7831.2), (-265.1, 7835.2), (-267.1, 7837.0), (-270.0, 7838.6), (-275.8, 7839.6), (-280.1, 7838.4), (-283.0, 7836.2), (-291.4, 7832.4), (-285.8, 7822.9), (-281.1, 7825.5), (-274.6, 7829.4), (-274.3, 7823.4), (-273.4, 7819.3))]
    slab(T, out, Y, Y + 0.12, 0x5e6040, None, 0xb8946a); m = len(out)
    for i in range(m):                                                                               # (its edge of upright battens)
        a, b = out[i], out[(i + 1) % m]; l = math.dist(a, b); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); o = o if (o[0] * ((a[0] + b[0]) / 2 - L(*c)[0]) + o[1] * ((a[1] + b[1]) / 2 - L(*c)[1]) > 0 or i in (11, 12, 13, 14)) else o
        s = 1 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else -1; o = (o[0] * s, o[1] * s); e = lambda p, d: (p[0] + o[0] * d, p[1] + o[1] * d)
        T.face('boards', [(*e(a, 0.02), Y - 0.35), (*e(b, 0.02), Y - 0.35), (*e(b, 0.02), Y + 0.35), (*e(a, 0.02), Y + 0.35)], TIMBER, (*o, 0)); T.face('boards', [(*a, Y - 0.35), (*b, Y - 0.35), (*b, Y + 0.35), (*a, Y + 0.35)], TIMBER, (-o[0], -o[1], 0)); k = max(1, round(l / 0.5))
        for j in range(k): p = (a[0] + (b[0] - a[0]) * (j + 0.5) / k, a[1] + (b[1] - a[1]) * (j + 0.5) / k); F.bar('paint', (*e(p, 0.07), Y - 0.5), (*e(p, 0.07), Y + 0.45), 0.09, 0.09, BT[j % 3], 'az')
    n = 26; r = 12.6; A = [math.radians(-62 + 160 * i / n) for i in range(n + 1)]; q = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y)
    for i in range(n):
        a, b = A[i], A[i + 1]; d = math.degrees((a + b) / 2); o = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0); y0 = min(G(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in (a, b)) - 0.4; door = 2 < d < 22 or 62 < d < 74
        t.face('boards', [q(a, r, y0), q(b, r, y0), q(b, r, FL + (0.0 if door else 1.1)), q(a, r, FL + (0.0 if door else 1.1))], TIMBER, o)
        t.face('lamp', [q(a, r - 2.4, FL), q(b, r - 2.4, FL), q(b, r - 2.4, Y), q(a, r - 2.4, Y)], lambda u, v, y: 0x5a3a20 if y < 39 else 0xa86e34, o, True)
        for j in range(3): x = a + (b - a) * (j + 0.5) / 3; f.bar('paint', q(x, r + 0.05, FL + (1.1 if not door else 2.7)), q(x, r + 0.05, Y - 0.3), 0.07, 0.07, BT[j], 'az'); f.bar('paint', q(x, r + 0.05, y0), q(x, r + 0.05, FL + (1.1 if not door else 0)), 0.07, 0.07, BT[(j + i) % 3], 'az')
        t.face('paint', [q(a, r - 2.4, FL), q(b, r - 2.4, FL), q(b, r, FL), q(a, r, FL)], 0x6a5a4c, (0, 0, 1))
    around(t, 'TAIGA', 0, 0, 14.25, Y + 0.55, 1.45, 0xff8a2a, 40.0, 6.6); around(t, 'TAIGA', 0, 0, 14.15, Y + 0.5, 1.5, 0x8a3a10, 40.0, 6.6, False)
    for d in (28, 34, 40, 46, 52): a = math.radians(d); t.tube('paint', [q(a, 14.05, Y + 0.3), q(a, 14.05, Y + 1.7)], 0.05, IRON, 4)
    for u, v in ((-287.6, 7826.6), (-291.0, 7832.0), (-283.6, 7836.0), (-280.2, 7826.4)): p = L(u, v); T.tube('paint', [(*p, G(u, v) - 0.3), (*p, Y)], 0.16, 0x3a3230, 6)
    S.wall(*[(c[0] + 12.8 * math.cos(math.radians(-66 + 17 * i)), c[1] + 12.8 * math.sin(math.radians(-66 + 17 * i))) for i in range(11)], (-283.0, 7836.4), (-291.4, 7832.6), top=41.5, both=True)
    k = Z.at(-259.1, 7828.7, 112.0); g = gy(k); w = 2.1; kb = 1.75; k.box('boards', -w, w, -kb, kb, g - 0.4, g + 2.9, TIMBER, 'bt'); slab(k, [(-w - 0.5, -kb - 0.5), (w + 0.5, -kb - 0.5), (w + 0.5, kb + 0.5), (-w - 0.5, kb + 0.5)], g + 2.9, g + 3.2, 0x5e6040, BT[0], SOFFIT)
    k.face('lamp', [(-w + 0.3, kb + 0.02, g + 1.1), (w - 0.3, kb + 0.02, g + 1.1), (w - 0.3, kb + 0.02, g + 2.5), (-w + 0.3, kb + 0.02, g + 2.5)], 0xe0a860, (0, 1, 0), True); k.box('paint', -w + 0.2, w - 0.2, kb - 0.1, kb + 0.35, g + 1.02, g + 1.1, 0x8a6a4e, ''); word(k, 'PELIT', 0, kb + 0.53, g + 2.93, 0.2, 0xffb060); S.solid(-259.1, 7828.7, 112.0, w, kb, g + 3)


# ---------------------------------------------------------------- the small ones
def smallcarousel():
    """Pienoiskaruselli: a square red tent set askew on four striped posts, small cars and motorcycles under it."""
    t = Z.at(-260.1, 7877.6, 45.0); f = t.small(); g = 40.65; w = 3.4; t.lathe('concrete', 0, 0, [(3.7, g - 0.6), (3.7, g + 0.18), (0.0, g + 0.2)], 0x8c8a90, 20, False)
    C = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0); l = 8; pole(t, *a, g - 0.3, g + 3.1, 0.13, (BLUE, WHITE, RED), 7, 0.3); p = t.P(*a); Z.post(p[0] + O[0], p[1] + O[1], 0.16, 3)
        for j in range(l):
            e = lambda s, k, y: ((a[0] + (b[0] - a[0]) * s) * k, (a[1] + (b[1] - a[1]) * s) * k, y); s0, s1 = j / l, (j + 1) / l; c = (0x3a7ac0, 0xf4f1e8)[j % 2]
            t.face('paint', [e(s0, 1.2, g + 3.05), e(s1, 1.2, g + 3.05), e(s1, 1.02, g + 3.75), e(s0, 1.02, g + 3.75)], c, (*[q for q in o[:2]], 0.8)); bulbs(f, [e((s0 + s1) / 2, 1.215, g + 3.1)], BULB, 0.07, [o])
        k = lambda q: ((a[0] * q, a[1] * q), (b[0] * q, b[1] * q))
        for q0, y0, q1, y1 in ((1.02, 3.72, 0.55, 4.7), (0.55, 4.7, 0.2, 6.0), (0.2, 6.0, 0.02, 7.0)): (p, q), (r_, s_) = k(q0), k(q1); t.face('paint', [(*p, g + y0), (*q, g + y0), (*s_, g + y1), (*r_, g + y1)], (0xc8362c, 0xd2443a)[i % 2], (*o[:2], 3.0))
    ceiling(t, [(p[0] * 1.2, p[1] * 1.2, g + 3.05) for p in C], (0, 0, g + 3.5), WARM); t.lathe('paint', 0, 0, [(0.12, g + 6.9), (0.2, g + 7.2), (0.02, g + 7.6)], GOLD, 7, False)
    pole(t, 0, 0, g + 0.2, g + 3.6, 0.42, (0xf4f1e8, 0x3a7ac0, 0xc8362c), 10, 0.5)
    for i, col in enumerate((GREEN, ORANGE, BLUE, RED, 0xf0c22e, 0x4ab0b0, PINK, 0x6a5cc0)): a = TAU * i / 8; toycar(t, 2.4 * math.cos(a), 2.4 * math.sin(a), g + 0.22, math.degrees(a) + 90.0, col, 1.15, 0.62, BLACK, IRON); f.tube('paint', [(2.4 * math.cos(a), 2.4 * math.sin(a), g + 0.8), (2.4 * math.cos(a), 2.4 * math.sin(a), g + 3.2)], 0.03, GOLD, 4)
    n = 28
    for i in range(n):
        if 5 < i < 9: continue
        a, b = TAU * i / n, TAU * (i + 1) / n; q = lambda a, y: (4.7 * math.cos(a), 4.7 * math.sin(a), y); f.bar('paint', q(a, g), q(a, g + 1.0), 0.06, 0.06, BLUE, 'a'); [f.bar('paint', q(a, g + h), q(b, g + h), 0.05, 0.05, BLUE, 'az') for h in (0.5, 1.0)]
    e = Z.face_to(-263.9, 7873.6, -272.0, 7866.0); word(e, 'PIENOISKARUSELLI', 0, 0, g + 3.9, 0.3, 0xfff0c0); S.solid(-260.1, 7877.6, 0.0, 2.6, 2.6, g + 1.0)


def poppis():
    """Poppis: pea pods swinging from a star of lattice arms round a green and pink stem, tulips on top."""
    t = Z.at(-275.9, 7893.6); f = t.small(); g = 40.75; GR, PK, YE = 0x58a844, 0xe25a94, 0xf0c62e
    slab(t, [(6.6 * math.cos(TAU * i / 20), 6.6 * math.sin(TAU * i / 20)) for i in range(20)], g - 0.6, g + 0.2, 0xb8b0a4, 0xd2cabc, None, 'concrete'); t.lathe('paint', 0, 0, [(1.7, g + 0.2), (1.75, g + 1.3), (1.2, g + 1.5)], YE, 14, False); [hoop(t, 'paint', 0, 0, 1.78, g + y, 1.78, g + y + 0.16, 14, PK) for y in (0.35, 0.75, 1.12)]
    n = 10
    for i in range(n): a, b = TAU * i / n, TAU * (i + 0.9) / n; y0, y1 = g + 1.4, g + 6.2; hoop(t, 'paint', 0, 0, 0.62, y0, 0.52, y1, 1, PK if i % 2 else GR, a, False, False, TAU / n); bulbs(f, [((0.63 - 0.02 * j) * math.cos(a), (0.63 - 0.02 * j) * math.sin(a), y0 + 0.4 + 0.8 * j) for j in range(6)], WARM, 0.07, (math.cos(a), math.sin(a), 0))
    t.lathe('paint', 0, 0, [(0.9, g + 6.1), (1.1, g + 6.5), (0.7, g + 6.9)], YE, 12, False); blob(t, 'paint', (0, 0, g + 7.5), (0.8, 0.8, 0.8), lambda i, j: (PK, GR, YE)[(i + j) % 3], 9, 6)
    for i in range(6): a = TAU * i / 6; f.face('paint', [(0, 0, g + 8.1), (0.3 * math.cos(a - 0.5), 0.3 * math.sin(a - 0.5), g + 8.6), (0.75 * math.cos(a), 0.75 * math.sin(a), g + 9.3), (0.3 * math.cos(a + 0.5), 0.3 * math.sin(a + 0.5), g + 8.6)], YE, (math.cos(a), math.sin(a), 0.4))
    for i in range(6):
        a = 60.0 * i + 12; e = t.turn((0, 0), a); s = e.small(); y = g + 6.45
        for v in (-0.35, 0.35): e.bar('paint', (0.6, v, y), (4.9, v * 0.5, y + 0.25), 0.1, 0.12, PK, 'az')
        e.bar('paint', (0.6, 0, y + 0.75), (4.9, 0, y + 0.35), 0.1, 0.1, PK, 'az')
        for j in range(6): u = 0.7 + 0.7 * j; s.tube('paint', [(u, -0.35, y), (u + 0.35, 0, y + 0.72 - 0.05 * j), (u + 0.7, 0.35, y + 0.05)], 0.035, PK, 3)
        bulbs(s, [(0.9 + 0.5 * j, 0, y + 0.86 - 0.05 * j) for j in range(9)], (WARM, 0xff9ac8), 0.07, (0, 0, 1))
        s.lathe('paint', 4.85, 0, [(0.06, y + 0.3), (0.3, y + 0.75), (0.34, y + 1.05), (0.2, y + 1.35)], PK if i % 2 else GR, 7, False)
        e.tube('paint', [(4.8, 0, y + 0.25), (5.3, 0, y - 0.6), (5.35, 0, y - 2.4), (5.2, 0, g + 2.2)], 0.09, YE, 5)
        for w, q in ((-0.72, 1), (0.72, -1)): c = e.turn((5.2, w), 90.0); blob(c, 'paint', (0, 0, g + 1.55), (0.62, 0.62, 0.5), GR, 9, 4, -math.pi / 2, 0.35); blob(c.small(), 'paint', (0, 0, g + 1.5), (0.5, 0.45, 0.42), 0x9ad24a, 7, 3, -0.2, 0.9); [disc(c.small(), 'paint', (0.62 * math.cos(z) * 0.98, 0.62 * math.sin(z) * 0.98, g + 1.45), (math.cos(z), math.sin(z), -0.2), 0.09, WHITE, 6) for z in (0.4, 1.3, 2.2, 3.1, 4.0, 4.9, 5.8)]
        e.bar('paint', (5.2, -0.72, g + 2.15), (5.2, 0.72, g + 2.15), 0.08, 0.08, YE, '')
    rail(t, [(7.3 * math.cos(TAU * i / 20), 7.3 * math.sin(TAU * i / 20)) for i in range(20)], 1.05, 0xc23a7c, 1.6, 2, pick=0.28, close=True, y=g, stop=True); e = Z.face_to(-268.4, 7891.0, -258.0, 7888.0); word(e, 'POPPIS', 0, 0.06, g + 2.7, 0.8, (0x8af05a, 0xff7ab8)); e.box('paint', -2.0, 2.0, -0.08, 0.04, g + 2.5, g + 3.5, 0x6a2a5a); [e.tube('paint', [(u, -0.02, gy(e, u) - 0.2), (u, -0.02, g + 2.5)], 0.07, YE, 5) for u in (-1.7, 1.7)]
    S.solid(-275.9, 7893.6, 0.0, 6.9, 3.6, g + 1.0); S.solid(-275.9, 7893.6, 90.0, 6.9, 3.6, g + 1.0); [S.solid(-275.9, 7893.6, d, 5.2, 5.2, g + 1.0) for d in (45.0,)]


def orangehouses():
    """The three small tiled houses down by Tulireki and the low sheds behind the hotel."""
    for i in range(3): u = -4.1 + 4.1 * i; e = Z.at(-304.4, 7878.6, 45.0).turn((u, -0.9 + 0.45 * i), 0.0); g = min(gy(e, a, b) for a in (-2, 2) for b in (-2.5, 2.5)); gabled(e, -1.95, 1.95, -2.5, 2.5, g - 0.4, g + 2.6, g + 4.1, (0xe8d8b4, 0xd8c8c0, 0xc8d4c0)[i], 0xd2783a, 'plaster', 'pantiles', 0.35, 0xf2ece0, 'v', lambda W, w: (W.door(W.L * 0.5, 1.1, W.yg(1), W.yg(1) + 2.05, col=0x7a3a2c, leaves=1), W.win(W.L * 0.5, 0.8, W.yg(1) + 2.5, W.yg(1) + 3.2, (2, 1), lit=False)) if w in 'ns' else (W.win(W.L * 0.5, 1.2, W.yg(1) + 0.95, W.yg(1) + 2.1, (2, 2), lit=False) if w in 'we' else None))
    house([(-308.9, 7855.2), (-313.8, 7856.5), (-315.0, 7866.0), (-314.9, 7869.9), (-309.8, 7875.2), (-306.0, 7871.2), (-306.7, 7860.8)], 36.4, 0x5f5a5a, 'boards', None, 0x55585e, 0.25, 0x4a4448)


# ---------------------------------------------------------------- between them
def between():
    """Arches of bulbs over the path along the tank, benches, tubs, lamps, the paving before the hotel."""
    for i, (x, z, d) in enumerate(((-223.0, 7865.6, 12), (-216.6, 7868.6, 32), (-210.8, 7872.8, 46), (-205.6, 7878.2, 58), (-201.2, 7884.4, 72))):
        t = Z.at(x, z, d + 90.0); w = 2.7; g = [gy(t, s * w) for s in (-1, 1)]; y = max(g); m = 14
        for s in (0, 1): t.tube('paint', [((2 * s - 1) * w, 0, g[s] - 0.3), ((2 * s - 1) * w, 0, y + 1.2)], 0.1, BLACK, 6); p = t.P((2 * s - 1) * w, 0); Z.post(p[0] + O[0], p[1] + O[1], 0.14, 4)
        A = [(-w * math.cos(math.pi * j / m), 0, y + 1.2 + 3.3 * math.sin(math.pi * j / m)) for j in range(m + 1)]; t.tube('paint', A, 0.09, WHITE, 6); bulbs(t, [(p[0] * 1.05, 0, y + 1.2 + (p[2] - y - 1.2) * 1.045) for p in A], WARM, 0.15)
        if i == 2:
            for s in (-1, 1): q = [(0.75 * a, 0.12 * s, y + 4.62 + b) for a, b in ((-1, 0), (-0.45, 0.3), (0, 0.18), (0.45, 0.3), (1, 0), (0.4, -0.32), (-0.4, -0.32))]; t.face('paint', [q[0], q[1], q[2], q[6]], RED, (0, s, 0)); t.face('paint', [q[2], q[3], q[4], q[5], ], RED, (0, s, 0)); t.face('paint', [q[2], q[5], q[6]], 0xe04a4a, (0, s, 0))
    carpet(Z, [(-284.4, 7838.4), (-271.0, 7841.8), (-270.6, 7847.6), (-274.6, 7853.6), (-275.0, 7860.0), (-279.0, 7862.6), (-284.0, 7861.0)], (0x8f8d90, 0x9c9a9c), 1.5, 20.0, part='setts')
    for x, z in ((-271.4, 7842.4), (-238.4, 7822.8), (-224.6, 7834.0), (-222.6, 7850.0), (-283.2, 7863.0), (-262.6, 7871.4), (-267.0, 7886.4), (-246.4, 7833.8), (-226.0, 7858.0), (-254.0, 7821.4)): lamppost(Z, x, z)
    for x, z, d in ((-276.6, 7846.0, 60), (-277.4, 7858.6, 100), (-227.0, 7838.6, 90), (-222.8, 7842.6, 100), (-241.6, 7824.2, 80), (-256.6, 7831.6, 10), (-266.4, 7882.4, 70), (-265.6, 7889.6, 80), (-228.6, 7862.4, 200)): bench(x, z, d, (0x3f6fb8, 0x3f8f7a, 0xb8504a)[int(abs(x)) % 3])
    for x, z in ((-223.8, 7829.4), (-225.6, 7846.8), (-248.6, 7825.8), (-274.4, 7844.0), (-267.8, 7873.8)): planter(x, z, 0.8)
    for x, z in ((-226.4, 7822.4), (-227.6, 7852.6), (-246.6, 7815.6)): treebench(x, z)
    a = [(-250.0, 7823.0, 41.0), (-238.4, 7822.8, 41.2), (-224.6, 7834.0, 41.2), (-222.6, 7850.0, 41.6), (-226.0, 7858.0, 42.4)]
    for p, q in zip(a, a[1:]): swag(T, (*L(*p[:2]), p[2]), (*L(*q[:2]), q[2]), 1.0, 0.7, (0xffe9b8, 0xff9a8a, 0x9ad0ff, 0xffd060))
    for x, z, col in ((-219.8, 7828.6, 0xd23c8c), (-220.8, 7836.0, 0x3a86c8), (-246.8, 7846.4, 0xf2cc38), (-277.8, 7843.2, 0x7a5cb4), (-276.8, 7850.6, 0xd23c8c)): t = Z.at(x, z, 40.0); flag(t, 0, 0, gy(t) - 0.2, 6.2, col, 0.8, 2.4); Z.post(x, z, 0.1, 5)


foodcourt(); bonbon(); kirnu(); kiosks(); kehra(); carts(); autorata(); hotel(); taiga(); smallcarousel(); poppis(); orangehouses(); between()
S.clear((-314.0, 7796.0), (-270.0, 7811.0), (-240.0, 7812.0), (-219.6, 7796.0), (-199.0, 7795.0), (-190.0, 7824.0), (-203.0, 7834.0), (-206.0, 7850.0), (-222.0, 7852.0), (-222.0, 7862.0), (-197.0, 7884.0), (-201.0, 7888.0),
        (-226.0, 7868.6), (-244.0, 7872.0), (-257.0, 7893.0), (-266.0, 7902.0), (-284.0, 7902.0), (-292.0, 7884.0), (-302.0, 7886.0), (-316.0, 7872.0), (-316.0, 7836.0))
Z.save()
